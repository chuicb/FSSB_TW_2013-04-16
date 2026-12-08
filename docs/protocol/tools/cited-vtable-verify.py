#!/usr/bin/env python3
"""Every `.rdata` address cited on a line that mentions a vtable must hold a .text function pointer.

Pass 84 closed the bare-hex-citation gap for code addresses. Pass 85 closes the matching gap
for `.rdata`/`.data` citations that ride on a vtable line: the VSLobby row cited
`0x010B3C24` (whose dwords read as ASCII — "Char…") as the vtable for
`CLogicLayer_VSLobby`, and nothing failed, because every check so far verified the *name*
or the *code* address, never the data bytes at a cited pointer site.

Rule (uniform): for every bare `0x0106XXXX`-and-above hex address that appears in the books
on a line matching /vtable|vtbl|vftable/i (case-insensitive), excluding only `file offset`
lines. (Vol `09` was exempted from this check before Pass 86; its handful of vtable-line
citations — it describes FSLauncher.exe for its launcher material — are all game-side
`CReplayDataHandle` sites and are verified like any other.) Launcher-context citations
without any `vtable` word are the business of `cited-launcher-classify.py`.

  ANNOTATED  — the same line carries an explicit escape hatch (`+0xNN`, the words
               `ASCII`, `not a vtable`, `non-vtable`): the cite is documented as *not a
               vtable* (these records cite the mis-typed address to correct it)          (OK)
  .TEXT      — the dword at the address lies in `.text` (`0x00401000`–`0x0106D000`):
               the site holds a code pointer. Covers vtable bases (slot 0 is a function
               pointer — even a single-slot table like CMacroChat's whose slot 0 is
               `sub_AE9DA0`), vtable slot cites (`vtable+432` / `slot N`), and the IAT.   (OK)
  BSS        — the address lies in `.data`'s virtual extension beyond its raw bytes
               (the `0x60000`-byte BSS tail, `0x011A9000`–`0x01209000`): the file holds no
               bytes to judge, and these lines cite storage, not tables                 (counted,
               not failed)
  BAD        — the address is in a raw-readable section and the dword there is NOT a
               `.text` pointer (e.g. ASCII), or the address lies outside every section.  Hard fail

Exit 0 = every vtable-line data citation is annotated, a `.text` pointer site, or BSS
storage. Any other bytes fail loudly with file:line.
"""
import glob, os, re, struct, sys

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
EXE  = os.path.join(REPO, 'FreeStyleU_DEVM.exe')

IMG_BASE = 0x400000
TEXT_LO, TEXT_HI = 0x00401000, 0x0106D000
DATA_VA  = IMG_BASE + 0x00D81000
SECTIONS = None  # filled by parse()

SKIP_VOLUMES = set()  # vol 09 joined in Pass 86: its few vtable-line citations are all game-side
ANNOTATION = re.compile(r'(\+0x[0-9A-Fa-f]+|ascii|not a vtable|non-vtable)', re.I)
VTABLISH   = re.compile(r'vtable|vtbl|vftable', re.I)


def parse_sections():
    pe = open(EXE, 'rb').read()
    pe_off = struct.unpack_from('<I', pe, 0x3c)[0]
    assert pe[pe_off:pe_off+4] == b'PE\0\0', 'not a PE'
    nsec = struct.unpack_from('<H', pe, pe_off + 6)[0]
    sec_off = pe_off + 24 + struct.unpack_from('<H', pe, pe_off + 20)[0]
    secs = []
    for i in range(nsec):
        o = sec_off + i * 40
        name = pe[o:o+8].rstrip(b'\0').decode('ascii', 'replace')
        vsize, va, rawsize, rawoff = struct.unpack_from('<IIII', pe, o + 8)
        secs.append({'name': name, 'va': IMG_BASE + va, 'vsize': vsize,
                     'rawsize': rawsize, 'rawoff': rawoff})
    return secs


def location(secs, va):
    """-> ('raw', index) | ('bss', index) | (None, None)"""
    for i, s in enumerate(secs):
        if s['va'] <= va < s['va'] + s['vsize']:
            return (('raw', i) if va - s['va'] < s['rawsize'] else ('bss', i))
    return (None, None)


def main():
    if not os.path.exists(EXE):
        print('missing image'); return 2
    secs = parse_sections()
    pe = open(EXE, 'rb').read()
    text = [s for s in secs if s['name'] == '.text'][0]
    assert text['va'] == TEXT_LO and TEXT_LO + text['vsize'] == TEXT_HI, '.text map changed?'

    files = sorted(glob.glob(os.path.join(REPO, 'docs', 'protocol', '*.md')))
    spec = os.path.join(REPO, 'PROTOCOL_SPECIFICATION.md')
    if os.path.exists(spec):
        files.append(spec)
    files.sort(key=lambda f: (os.path.basename(f) != '09-launcher-bootstrap-http-and-pak-formats.md', f))
    skipped, citations = [], []
    for f in files:
        base = os.path.basename(f)
        if base in SKIP_VOLUMES:
            skipped.append(base); continue
        for i, ln in enumerate(open(f, encoding='utf-8'), 1):
            if re.search(r'file offset', ln, re.IGNORECASE):
                continue
            if not VTABLISH.search(ln):
                continue
            for m in re.finditer(r'0x[0-9A-Fa-f]{8}\b', ln):
                v = int(m.group(0), 16)
                if v >= TEXT_HI:
                    citations.append((f, i, v, ln.rstrip()))
    for b in skipped:
        print('skipping %s (citations describe FSLauncher.exe, a different PE)' % b)

    ok = annotated = bss = 0
    bad = []
    for f, i, v, ln in citations:
        if ANNOTATION.search(ln):
            annotated += 1; continue
        if v % 4:
            bad.append((f, i, v, 'not 4-byte aligned')); continue
        kind, idx = location(secs, v)
        if kind is None:
            bad.append((f, i, v, 'lies outside every section')); continue
        if kind == 'bss':
            bss += 1; continue
        dword = int.from_bytes(pe[secs[idx]['rawoff'] + (v - secs[idx]['va']):
                                     secs[idx]['rawoff'] + (v - secs[idx]['va']) + 4], 'little')
        if TEXT_LO <= dword < TEXT_HI:
            ok += 1; continue
        bad.append((f, i, v, 'dword 0x%08X is not a .text pointer (ASCII or data)' % dword))

    print('vtable-line data citations: %d' % len(citations))
    print('.text pointer sites        : %d' % ok)
    print('annotated (documented non-vtable): %d' % annotated)
    print('BSS storage cites          : %d' % bss)
    for f, i, v, why in bad:
        print('  BAD %s:%d 0x%08X  %s' % (os.path.basename(f), i, v, why))
    if bad:
        print('\nFAIL: %d cited vtable-line data site(s) do not hold a code pointer' % len(bad))
        return 1
    print('\nEvery vtable-line data citation is a .text pointer site, BSS storage, or annotated.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
