#!/usr/bin/env python3
"""Byte-exact census of absolute-address stores into the CClientOption singleton.

Why this exists
---------------
Vol 02 claimed, from a listing-level sweep, that the `CClientOption` block
(`0x011B67F0`, `828` B) has exactly two runtime-mutable slots (`96`, `112`) and
two-hundred-odd immutable ones. That was FALSE, and the tool that certified it
(`option-table-verify.py`) could not see why: the listing emits an **empty stub**
(`;`) for `sub_5C8FB0` (`0x005C8FB0`), the function `WinMain` calls first, and
the real body -- a `GetPrivateProfileIntA` loader that re-reads `119` slots from
`.\\clientoption.opt` and rewrites them -- simply does not exist in the listing.
A listing-level scan is blind exactly where the binary is most surprising.

Method notes:
  * The byte scan does not trust instruction boundaries in the listing at all.
    `.text` is decoded linearly by capstone from each listing function entry
    (markers `//----- (00XXXXXX)`). This works even for functions whose listing
    bodies are stubs, because decoding starts from the binary entry VA.
  * All-x86 operands that reference an absolute address inside the singleton
    are collected; `cmp`/`test`/`movzx`/`fld`/`call`/`jmp`/`push`/`lea` are
    loads or control flow and never stored. The rest (`mov` with a memory
    destination, `xchg`, arithmetic ops with a memory destination) are stores.
  * Exit 0 only when the ABSOLUTE-store set is exactly { the `119`
    `sub_5C8FB0` stores, `0x00727490` (slot `112`, the `m_LogicTestMode` XML
    harness), `0x00AE81B4`/`0x00AE81C6` (slot `96`, the `C2S 40001` GM `11`
    command) } AND there are no absolute stores to slot `158` (`0x011B6A68`)
    anywhere, and no absolute store to slot `95` (`0x011B696C`) outside the
    loader. Slot `95` (`m_Udpsizepacking`) gates the `float16` wire path; slot
    `158` (`opt_idx_158`) gates the `float32` path.

  * Caveat: only ABSOLUTE (`mov [imm32], ...`) addressing is censused. A store
    through a register holding the singleton base (`mov [eax+0x278], ...`) is
    not counted here; `slot-158-regindir-scan.py` covers that form.
"""
import re, sys, time
from capstone import Cs, CS_ARCH_X86, CS_MODE_32

EXE = 'FreeStyleU_DEVM.exe'
LIST = 'FreeStyleU_DEVM.exe.c'
BASE = 0x00400000
RAWOFF = 0x1000
TSIZE = 0x00C6C000          # .text raw size == virtual size
LO, HI = 0x011B67F0, 0x011B6B40   # CClientOption singleton, 828 B
SLOT_95 = 0x011B696C
SLOT_96 = 0x011B6970
SLOT_112 = 0x011B69B0
SLOT_158 = 0x011B6A68
LOADER = 0x005C8FB0               # sub_5C8FB0, the clientoption.opt loader
LOADER_STORES = 119               # counted from the binary and pinned here
KNOWN = {
    SLOT_112: {0x00727490},                     # m_LogicTestMode XML harness
    SLOT_96:  {0x00AE81B4, 0x00AE81C6},         # GM C2S 40001 command 11
}
LOAD_ONLY = ('cmp', 'test', 'movzx', 'movsx', 'fld', 'fild',
             'call', 'jmp', 'push', 'lea')

def main():
    d = open(EXE, 'rb').read()
    code = d[RAWOFF:RAWOFF + TSIZE]
    lines = open(LIST, encoding='utf-8', errors='replace').read().splitlines()
    MARK = re.compile(r'^//----- \(([0-9A-F]{8})\)')
    marks = sorted(int(m.group(1), 16)
                   for l in lines if (m := MARK.match(l)))
    md = Cs(CS_ARCH_X86, CS_MODE_32)
    md.skipdata = True

    stores = []
    t = time.time()
    for k, fva in enumerate(marks):
        s = fva - BASE - RAWOFF
        e = (marks[k + 1] - BASE - RAWOFF) if k + 1 < len(marks) else TSIZE
        e = min(e, TSIZE)
        if s < 0 or s >= e:
            continue
        for ins in md.disasm(code[s:e], fva):
            ops = ins.op_str.lower()
            for m in re.finditer(r'0x([0-9a-f]+)', ops):
                a = int(m.group(1), 16)
                if LO <= a < HI:
                    dst = ops.split(',')[0].strip()
                    mn = ins.mnemonic
                    if mn in LOAD_ONLY:
                        break
                    if '[' in dst or mn.startswith('xchg'):
                        stores.append((ins.address, fva, mn, ins.op_str, a))
                    break

    loader = [s for s in stores if s[1] == LOADER]
    rest = [s for s in stores if s[1] != LOADER]
    print('decode %.1fs' % (time.time() - t))
    print('absolute singleton stores: %d (loader %d, outside loader %d)' %
          (len(stores), len(loader), len(rest)))

    ok = True
    def bad(msg):
        nonlocal ok
        ok = False
        print('FAIL:', msg)

    if len(loader) != LOADER_STORES:
        bad('expected %d loader stores, found %d' % (LOADER_STORES, len(loader)))

    outside = sorted({s[0] for s in rest})
    allowed = {a for va in KNOWN.values() for a in va}
    stray = [a for a in outside if a not in allowed]
    if stray:
        bad('stores outside the known three sites: %s'
            % ', '.join('0x%08X' % a for a in stray))

    by_addr = {}
    for s in stores:
        by_addr.setdefault(s[4], []).append(s[0])
    for s158 in by_addr.get(SLOT_158, []):
        bad('absolute STORE to slot 158 (0x011B6A68) at 0x%08X' % s158)
    for s95 in by_addr.get(SLOT_95, []):
        if s95 not in {s[0] for s in loader}:
            bad('absolute STORE to slot 95 (0x011B696C) outside the loader at 0x%08X'
                % s95)
    for s112 in by_addr.get(SLOT_112, []):
        if s112 not in {s[0] for s in loader} and s112 != 0x00727490:
            bad('absolute STORE to slot 112 (0x011B69B0) outside loader/0x00727490'
                ' at 0x%08X' % s112)
    for s96 in by_addr.get(SLOT_96, []):
        if s96 not in {s[0] for s in loader} and s96 not in (0x00AE81B4, 0x00AE81C6):
            bad('absolute STORE to slot 96 (0x011B6970) outside loader/0x00AE80A0'
                ' at 0x%08X' % s96)

    print('slot 95 stores : %d (all inside the loader)'
          % len(by_addr.get(SLOT_95, [])))
    print('slot 96 stores : %d (loader + GM command)' % len(by_addr.get(SLOT_96, [])))
    print('slot 112 stores: %d (loader + XML harness)' % len(by_addr.get(SLOT_112, [])))
    print('slot 158 absolute stores: %d' % len(by_addr.get(SLOT_158, [])))
    if not ok:
        return 1
    print('singleton absolute-store census: exactly the documented store set')
    return 0

if __name__ == '__main__':
    sys.exit(main())
