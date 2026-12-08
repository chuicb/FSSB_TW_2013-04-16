#!/usr/bin/env python3
"""`/ASRY` evidence pin — the HackShield self-recovery relaunch switch (Pass 114).

Vols 02/09 and `AUDIT-inventory.md` §3.2 document that `/ASRY` occurs at
`0x00CCEF45`–`0x00CCEF68` as six consecutive `movb $imm8,-0xNNN(%ebp)`
instructions (never as a contiguous byte string anywhere), i.e.:

    0x00CCEF45  c6 85 cc fa ff ff 2f   movb $0x2F,-0x534(%ebp)  '/'
    0x00CCEF4C  c6 85 cd fa ff ff 41   movb $0x41,-0x533(%ebp)  'A'
    0x00CCEF53  c6 85 ce fa ff ff 53   movb $0x53,-0x532(%ebp)  'S'
    0x00CCEF5A  c6 85 cf fa ff ff 52   movb $0x52,-0x531(%ebp)  'R'
    0x00CCEF61  c6 85 d0 fa ff ff 59   movb $0x59,-0x530(%ebp)  'Y'
    0x00CCEF68  c6 85 d1 fa ff ff 00   movb $0x00,-0x52F(%ebp)  '\\0'

vA `0x00CCEF45` sits in `sub_CCD686` (entry `0x00CCD686`) — the HackShield
self-recovery driver, reached from `0x005C87D0` init via `0xCCFEE1`/`0xCCD018`.
`AUDIT-inventory.md` §6 (current-state table) still claimed "`0` occurrences
anywhere" — the \$imm8 immediates concern was resolved in Pass 57 but this row
never picked the fix up; it is now defect 74.

This tool checks, mechanically:
  1. The image has `sub_CCD686` at `0x00CCD686` (listing tag present).
  2. The listing's recovery-driver body contains the source line
     `strcpy(v33, "/ASRY");` exactly once.
  3. The instruction run at the pinned VAs decodes to exactly the six
     expected instructions: opcode `C6 85 <disp32> <imm8>`, disp32 =
     -0x534..-0x52F, imm8 = `2F 41 53 52 59 00`.
  4. NO contiguous byte string of `/ASRY\0` or `ASRY` exists anywhere in the
     file (the immediates only exist as instruction operands — confirming
     that a data scan yields `-1` and why it must).

Exit 0 only if all four hold.
"""
import struct, sys

EXE = 'FreeStyleU_DEVM.exe'
LIST = 'FreeStyleU_DEVM.exe.c'

# (VA, expected imm8, expected disp (raw little-endian bytes at +2..+5))
EXPECT = [
    (0x00CCEF45, 0x2F, b'\xcc\xfa\xff\xff'),
    (0x00CCEF4C, 0x41, b'\xcd\xfa\xff\xff'),
    (0x00CCEF53, 0x53, b'\xce\xfa\xff\xff'),
    (0x00CCEF5A, 0x52, b'\xcf\xfa\xff\xff'),
    (0x00CCEF61, 0x59, b'\xd0\xfa\xff\xff'),
    (0x00CCEF68, 0x00, b'\xd1\xfa\xff\xff'),
]
FUNC_VA   = 0x00CCD686
FUNC_TAG  = '//----- (00CCD686)'
SRC_LINE  = 'strcpy(v33, "/ASRY");'

fails = []

def chk(cond, label):
    print('  %s %s' % ('OK  ' if cond else 'FAIL', label))
    if not cond:
        fails.append(label)

def main():
    data = open(EXE, 'rb').read()

    print('[1] section map (text: va == fileoff + ImageBase)')
    lfanew, = struct.unpack_from('<I', data, 0x3C)
    coff = lfanew + 4
    numsec, = struct.unpack_from('<H', data, coff + 2)
    opt = coff + 20
    imagebase, = struct.unpack_from('<I', data, opt + 28)
    optlen, = struct.unpack_from('<H', data, coff + 16)
    sec_off = opt + optlen
    sects = []
    for i in range(numsec):
        off = sec_off + i * 40
        name = data[off:off + 8].rstrip(b'\0').decode('ascii', 'replace')
        raw = data[off + 8:off + 40]
        vsz, va, rsz, fo = struct.unpack_from('<IIII', raw, 0)
        sects.append((name, imagebase + va, vsz, fo, rsz))
    def fo_of(va):
        for _, vma, vsz, fo, rsz in sects:
            if vma <= va < vma + max(vsz, rsz):
                return fo + (va - vma)
        return None
    text = next(s for s in sects if s[0] == '.text')
    fo = fo_of(FUNC_VA)
    chk(fo is not None and fo == FUNC_VA - imagebase,
        'sub_CCD686 maps to .text (entry 0x00CCD686 -> fileoff 0x%X)' % (fo or 0))

    print('[2] the listing recovery driver is sub_CCD686 and builds /ASRY on the stack')
    src = open(LIST, encoding='utf-8', errors='replace').read()
    j = src.find(FUNC_TAG)
    chk(j != -1, 'listing contains %s' % FUNC_TAG)
    if j != -1:
        body = src[j:j + 30000]
        i = body.find('//----- (', 10)
        chk(body.count(SRC_LINE) == 1, 'body contains `%s` exactly once' % SRC_LINE)

    print('[3] the six instructions decode to movb $imm8,-0xNNN(%ebp) (imm = 2F 41 53 52 59 00)')
    for va, imm, disp in EXPECT:
        fo = fo_of(va)
        got = data[fo:fo + 7] if fo is not None else b''
        ok = (len(got) == 7 and got[0] == 0xC6 and got[1] == 0x85
              and got[2:6] == disp and got[6] == imm)
        print('    0x%08X  %-20s -> %s' % (va, got.hex(' '),
              'imm 0x%02X disp %s' % (imm, disp.hex())))
        chk(ok, 'instruction at 0x%08X is movb $0x%02X with disp %s' % (va, imm, disp.hex()))

    print('[4] no contiguous byte string of "/ASRY\\0" or "ASRY" exists in the file')
    for probe in (b'/ASRY\x00', b'ASRY'):
        chk(data.find(probe) == -1, 'byte string %r absent' % probe)

    print()
    if fails:
        print('%d FAILURE(S)' % len(fails))
        for f in fails:
            print('  -', f)
        return 1
    print('asry-check: the /ASRY immediates evidence is intact and the data scan is vacuous by construction')
    return 0

if __name__ == '__main__':
    sys.exit(main())
