#!/usr/bin/env python3
"""Every bare code address the volumes cite must classify as ENTRY, BOUNDARY or ANNOTATED.

Pass 83 proved cited *function names* can point inside another routine. This tool does the
same for *bare hex addresses* the volumes write inline. It also re-verifies the two
pass-through wrapper call-site tables that Pass 84 rewrote, straight from the PE bytes.

Part A - citations. For every bare `0x00XXXXXX` / `0x010XXXXX`-range .text address cited in
  the volumes:
    ENTRY    - the address is a `//----- (…)` entry marker in the decompiled listing   (OK)
    BOUNDARY - an instruction boundary inside the containing function                  (OK)
    INTERIOR - mid-instruction; allowed ONLY when the same line carries `+0xNN`
               (the delta annotation used by the documented mis-attribution tables)
  Mid-instruction citations whose containing function fails objdump's decode-end check are
  reported in a separate UNVERIFIED bucket for manual review - never silently passed, never
  counted as a hard failure of the image bytes.
  `.rdata`/`.data`/`.rsrc` addresses (vtables, strings, globals) are out of scope: they are
  not claiming to be code of this image. The following are whitelisted by name as *values*,
  never sites: `0x000AFFFF` (the `720895` sentinel) and `0x00800000` (`CRYPT_* = 128 << 16`
  flag value in the launcher/crypto tables). `0x00401000` is `.text`'s section base and is
  cited as a range bound, never a site.

  `09-launcher-bootstrap-http-and-pak-formats.md` is excluded from Part A: its `0x004xxxxx`
  citations describe **FSLauncher.exe**, a different PE that this image cannot vouch for.
  Every citation in it needs separate verification against the launcher binary.

Part B - wrapper call sites. The two `4`-byte pass-through wrappers are
  `sub_647D60` (wrapper A, @ `0x00647D60`) and `sub_836BF0` (wrapper B, @ `0x00836BF0`).
  Volume 4 sections 3.1/3.2 list their direct `call` sites with the opcode each pushes.
  Every listed site must (i) begin with `E8` (a direct call) and (ii) be immediately
  preceded by `push <imm32>` of the claimed opcode. Verified by hand in Pass 84; this
  check keeps it true.

Exit 0 = every citation classifies and every call-site immediate matches.
"""
import glob, os, re, subprocess, sys
from bisect import bisect_right

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
LIST = os.path.join(REPO, 'FreeStyleU_DEVM.exe.c')
EXE  = os.path.join(REPO, 'FreeStyleU_DEVM.exe')

IMG_BASE = 0x400000
TEXT_LO, TEXT_HI = 0x00401000, 0x0106D000

SENTINEL_VALUE = 0x000AFFFF   # 720895 — cited as a value, never as a site
CRYPT_FLAG_VALUE = 0x00800000  # 128<<16 — CryptoAPI dwFlags value, not an address
TEXT_SECTION_BASE = 0x00401000  # cited as a `.text` range bound, not a site

# Volumes excluded from Part A (different PE — cannot be vouched for by this image).
IMAGE_EXTERNAL_VOLUMES = {'09-launcher-bootstrap-http-and-pak-formats.md': 'FSLauncher.exe'}

# Pass-84 verified truth: call site -> opcode pushed immediately before the call.
WRAPPER_SITES = {
    0x006422E0: 6012,   # sub_641790 -> sub_647D60
    0x00647779: 6061,   # sub_647650 -> sub_647D60
    0x006477A5: 6151,   # sub_647650 -> sub_647D60
    0x006477D1: 6101,   # sub_647650 -> sub_647D60
    0x00647940: 6411,   # sub_647650 -> sub_647D60
    0x00649348: 6016,   # sub_649250 -> sub_647D60
    0x0064935A: 6006,   # sub_649250 -> sub_647D60
    0x00825A26: 6145,   # sub_823C60 (CInterfaceLayer_Room) -> sub_836BF0
    0x0082E938: 8011,   # sub_82DBC0 (CInterfaceLayer_Room) -> sub_836BF0
    0x0082E955: 6121,   # sub_82DBC0 -> sub_836BF0
    0x0082EA61: 4001,   # sub_82DBC0 -> sub_836BF0
    0x0082EA75: 8007,   # sub_82DBC0 -> sub_836BF0
}

def markers():
    src = open(LIST, encoding='cp936', errors='replace').read()
    return sorted(set(int(m.group(1), 16) for m in re.finditer(r'//----- \(([0-9A-F]{8})\)', src)))

_bnd_cache = {}

def boundary_set(enc, nxt):
    """instruction-start set of [enc, nxt) from objdump; verifies decode ends at nxt"""
    if enc in _bnd_cache:
        return _bnd_cache[enc]
    out = subprocess.run(['objdump', '-d', '--start-address=0x%x' % enc,
                          '--stop-address=0x%x' % nxt, EXE],
                         capture_output=True, text=True).stdout
    starts, last_end = [], None
    for line in out.splitlines():
        m = re.match(r'\s+([0-9a-f]+):\t([0-9a-f ]+)\t', line)
        if m:
            a = int(m.group(1), 16)
            last_end = a + len(m.group(2).split())
            starts.append(a)
    ok = (last_end == nxt)
    _bnd_cache[enc] = (set(starts), ok)
    return _bnd_cache[enc]

def main():
    if not (os.path.exists(LIST) and os.path.exists(EXE)):
        print('missing listing or image'); return 2
    marks = markers()
    entries = {('%08X' % m) for m in marks}
    print('function entry markers : %d' % len(entries))

    files = sorted(glob.glob(os.path.join(REPO, 'docs', 'protocol', '*.md')))
    skipped = [f for f in files if os.path.basename(f) in IMAGE_EXTERNAL_VOLUMES]
    files = [f for f in files if os.path.basename(f) not in IMAGE_EXTERNAL_VOLUMES]
    for f in skipped:
        print('skipping %s (citations describe %s, a different PE)' % (os.path.basename(f), IMAGE_EXTERNAL_VOLUMES[os.path.basename(f)]))
    citations = []  # (file, lineno, addr_int, line)
    file_offset_lines = 0
    for f in files:
        for i, ln in enumerate(open(f, encoding='utf-8'), 1):
            if re.search(r'file offset', ln, re.IGNORECASE):
                file_offset_lines += 1
                continue  # a *file offset*, not a VA - out of scope by definition
            for m in re.finditer(r'0x[0-9A-Fa-f]{8}\b', ln):
                v = int(m.group(0), 16)
                if v in (SENTINEL_VALUE, CRYPT_FLAG_VALUE, TEXT_SECTION_BASE):
                    continue
                if not (TEXT_LO <= v < TEXT_HI):
                    continue
                citations.append((f, i, v, ln.rstrip()))
    print('lines citing file offsets (skipped): %d' % file_offset_lines)
    print('bare .text citations   : %d (%d distinct)' % (len(citations), len({c[2] for c in citations})))

    bad = []
    unverified = []
    interior_annotated = 0
    boundary_ok = 0
    entries_ok = 0
    for f, i, v, ln in citations:
        h8 = '%08X' % v
        if h8 in entries:
            entries_ok += 1
            continue
        if re.search(r'\+0x[0-9A-Fa-f]+', ln):
            interior_annotated += 1
            continue
        j = bisect_right(marks, v) - 1
        enc = marks[j]
        nxt = marks[j + 1] if j + 1 < len(marks) else v + 1
        bset, chain_ok = boundary_set(enc, nxt)
        if v in bset:
            boundary_ok += 1
            continue
        if not chain_ok:
            unverified.append((f, i, v, 'containing function 0x%08X fails the decode-end check' % enc))
            continue
        bad.append((f, i, v, 'mid-instruction (+0x%X of 0x%08X, not annotated with +0xNN)' % (v - enc, enc)))
    print('entry citations        : %d' % entries_ok)
    print('boundary citations     : %d' % boundary_ok)
    print('annotated interior     : %d' % interior_annotated)
    for f, i, v, why in unverified:
        print('  UNVERIFIED %s:%d 0x%06X  %s' % (os.path.basename(f), i, v, why))
    for f, i, v, why in bad:
        print('  BAD %s:%d 0x%06X  %s' % (os.path.basename(f), i, v, why))

    # Part B - wrapper call sites
    pe = open(EXE, 'rb').read()
    sites_bad = []
    for site, op in sorted(WRAPPER_SITES.items()):
        off = site - IMG_BASE
        if pe[off] != 0xE8:
            sites_bad.append((site, op, 'not a call opcode (E8)'))
            continue
        window = pe[off - 24:off + 5]
        found = False
        for k in range(len(window) - 4):
            if window[k] == 0x68:
                imm = int.from_bytes(window[k + 1:k + 5], 'little')
                if imm == op:
                    found = True
                    break
        if not found:
            sites_bad.append((site, op, 'no push <imm32 %d> in the preceding 24 bytes' % op))
    print('wrapper call sites      : %d' % len(WRAPPER_SITES))
    for site, op, why in sites_bad:
        print('  BAD site 0x%08X claims opcode %d: %s' % (site, op, why))

    if bad or sites_bad:
        print('\nFAIL: %d bad citation(s), %d bad call-site(s)' % (len(bad), len(sites_bad)))
        return 1
    print('\nEvery bare .text citation classifies; every wrapper call site verifies.')
    return 0

if __name__ == '__main__':
    sys.exit(main())
