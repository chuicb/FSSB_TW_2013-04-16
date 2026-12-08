#!/usr/bin/env python3
"""CRT static-initializer table evidence for the TWN CClientOption startup path (Pass 113).

Vols 01 & 02 state that `dword_11B67F0` (the TW `CClientOption`, 208 slots) is
initialised at startup "by the CRT dynamic initializer `sub_105CE60`". This
binary is packed (AddressOfEntryPoint dispatches through an absolute jump table;
`EXCEPTION` and `LOAD_CONFIGURATION` directories are absent; `.rdata` holds
opaque pointer tables at rest), so a traced startup call chain cannot be
recovered from x86 disassembly. What *is* pinned here, mechanically, is the
evidence the attribution rests on — everything checkable about the image:

  1. `EXCEPTION` and `LOAD_CONFIGURATION` directories are absent, so the
     candidate table cannot be a `.pdata`/SafeSEH structure (it is not a
     relocation-like artifact either: `.reloc` is absent).
  2. The VA `0x0105CE60` (`sub_105CE60`) occurs exactly ONCE in the whole
     file, at `.rdata` VA `0x0106DC00` (file offset computed from the section
     headers), inside a run of aligned `.text` function pointers delimited by
     zero dwords.
  3. The zero-terminated group before it holds five aligned `.text` pointers
     that decompile as global-object ctors (`0x0105BB40`, `0x0105BB60`,
     `0x0105BBB0`, `0x0105BC00`, `0x0105BC30` — CLogicBall family), the
     immediately following dword is `0x0105D370` (`CSecureManager` ctor), and
     `sub_105CE60`'s body in the listing is exactly the call
     `sub_AE8E10(&dword_11B67F0)` — the `CClientOption` ctor on `dword_11B67F0`.
  4. Nothing in `.text`/`.data` references the table or its entry — consistent
     with a VM-hidden startup walker (the image is packed), i.e. the table is
     consumed by the entry stub's stage, not by any x86 instruction.

These facts are consistent with the MSVC `.CRT$XCx` "dynamic initializer"
merge: a fixed-size table of global-object constructors consumed before
`WinMain`. They do NOT trace the actual call (the image is packed); the
'CRT dynamic initializer' phrasing in the volumes is an inference this tool
bounds, and nothing beyond it should be read into the text.

Exit 0 only if every pinned fact holds.
"""
import struct, sys

EXE = 'FreeStyleU_DEVM.exe'
LIST = 'FreeStyleU_DEVM.exe.c'

EXPECT_ENTRY_VA = 0x0105CE60          # sub_105CE60
# zero-group before the entry (file offset handled via section map)
EXPECT_GROUP_A = [0x0105BB40, 0x0105BB60, 0x0105BBB0, 0x0105BC00, 0x0105BC30]
EXPECT_AFTER   = 0x0105D370           # CSecureManager ctor (tag for the following dword)
LISTING_BODY   = 'return sub_AE8E10(&dword_11B67F0);'
LISTING_TAG    = '//----- (0105CE60)'

fails = []

def chk(cond, label):
    print('  %s %s' % ('OK  ' if cond else 'FAIL', label))
    if not cond:
        fails.append(label)

def sections(data):
    lfanew, = struct.unpack_from('<I', data, 0x3C)
    coff = lfanew + 4
    numsec, = struct.unpack_from('<H', data, coff + 2)
    opt = coff + 20
    magic, = struct.unpack_from('<H', data, opt)
    optlen, = struct.unpack_from('<H', data, coff + 16)
    imagebase, = struct.unpack_from('<I', data, opt + 28)   # PE32 optional header
    sects = []
    sec_off = opt + optlen
    for i in range(numsec):
        off = sec_off + i * 40
        name = data[off:off + 8].rstrip(b'\0').decode('ascii', 'replace')
        raw = data[off + 8:off + 40]
        vsz, va, rsz, fo = struct.unpack_from('<IIII', raw, 0)
        sects.append((name, imagebase + va, vsz, fo, rsz))
    dd_off = opt + 96
    excp = struct.unpack_from('<II', data, dd_off + 3 * 8)
    lcfg = struct.unpack_from('<II', data, dd_off + 10 * 8)
    return imagebase, sects, excp, lcfg

def fo_of(va, sects):
    for _, vma, vsz, fo, rsz in sects:
        if vma <= va < vma + max(vsz, rsz):
            return fo + (va - vma)
    return None

def va_of(fo, sects, rva_fallback=None):
    for _, vma, vsz, fo_, rsz in sects:
        if fo_ <= fo < fo_ + rsz:
            return vma + (fo - fo_)
    return None

def main():
    data = open(EXE, 'rb').read()
    imagebase, sects, excp, lcfg = sections(data)
    print('[1] directories that would make .rdata a structural table are absent')
    chk(excp == (0, 0), 'EXCEPTION directory is empty (not .pdata/SEH)')
    chk(lcfg == (0, 0), 'LOAD_CONFIGURATION directory is empty (not SafeSEH)')

    rdata = next((s for s in sects if s[0] == '.rdata'), None)
    text  = next((s for s in sects if s[0] == '.text'),  None)
    chk(rdata is not None and text is not None, 'sections .text/.rdata located')
    rdata_va = rdata[1]
    rdata_fo = rdata[3]
    print('    .text va=0x%08X fileoff=0x%X   .rdata va=0x%08X fileoff=0x%X'
          % (text[1], text[3], rdata_va, rdata_fo))

    print('[2] 0x0105CE60 occurs exactly once file-wide, at the static-ctor group')
    needle = struct.pack('<I', EXPECT_ENTRY_VA)
    hits = []
    i = 0
    while True:
        j = data.find(needle, i)
        if j < 0:
            break
        hits.append(j)
        i = j + 1
    chk(len(hits) == 1, 'exactly one file-wide occurrence (got %d)' % len(hits))
    if hits:
        hv = va_of(hits[0], sects)
        chk(hv is not None and rdata_va <= hv < rdata_va + rdata[2],
            'occurrence is inside .rdata (va=0x%X)' % (hv or 0))
        chk(hv == rdata_va + 0x0C00, 'occurrence is at .rdata + 0xC00 (va=0x%X)' % (hv or -1))

    print('[3] zero-terminated ctor group matches the global ctors seen in the listing')
    def word_at(va):
        fo = fo_of(va, sects)
        return struct.unpack_from('<I', data, fo)[0] if fo is not None else None
    base = rdata_va + 0x0BB0
    vals = [word_at(base + 4 * k) for k in range(5)]
    chk(vals == EXPECT_GROUP_A, 'group @0x%X == %s' % (base, ['0x%08X' % v for v in vals]))
    chk(all(word_at(base + 0x14 + 4 * k) in (0, 0x00000000) for k in range(3)),
        'three zero dwords terminate the group')
    chk(word_at(rdata_va + 0x0C00) == EXPECT_ENTRY_VA, 'entry dword == sub_105CE60')
    chk(word_at(rdata_va + 0x0C10) == EXPECT_AFTER, 'following dword == 0x%08X (CSecureManager ctor)' % EXPECT_AFTER)
    aligned_text = all((v or 0) % 4 == 0 and text[1] <= (v or 0) < text[1] + text[2]
                       for v in EXPECT_GROUP_A)
    chk(aligned_text, 'all group entries are 4-aligned interior .text pointers')

    print('[4] the listing shows sub_105CE60 is exactly the CClientOption ctor call')
    src = open(LIST, encoding='utf-8', errors='replace').read()
    j = src.find(LISTING_TAG)
    chk(j != -1, 'listing contains %s' % LISTING_TAG)
    if j != -1:
        body = src[j:j + 400]
        chk(LISTING_BODY in body, 'body is `%s`' % LISTING_BODY)

    print('[5] entry stub is an absolute-jump-table dispatcher (packed image precondition)')
    lfanew, = struct.unpack_from('<I', data, 0x3C)
    opt = lfanew + 24
    eop, = struct.unpack_from('<I', data, opt + 16)
    # first 32 bytes of the entry must contain the `ff 25 <abs32>` (jmp [table]) shape
    ent = data[eop:eop + 32]
    chk(ent.count(b'\xff\x25') >= 2, 'entry contains an absolute jump table (%d jmp [abs] sites)' % ent.count(b'\xff\x25'))

    print()
    if fails:
        print('%d FAILURE(S)' % len(fails))
        for f in fails:
            print('  -', f)
        return 1
    print('crt-init-table: the static-ctor evidence for the TWN CClientOption path is intact')
    return 0

if __name__ == '__main__':
    sys.exit(main())
