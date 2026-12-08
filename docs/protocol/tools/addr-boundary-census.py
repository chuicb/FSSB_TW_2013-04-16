#!/usr/bin/env python3
"""Census every `sub_XXXXXXX` address cited in the volumes against real function
boundaries in the listing.

The decompiler marks each function with `//----- (00XXXXXX)`. A cited address
that is not one of those marks is not automatically wrong — two legitimate kinds
exist, and both are explicitly annotated in the documents:

  * interior addresses, always written as `sub_X` next to `+0xNN of sub_Y` or in
    a `| sub_X | sub_Y | +0xNN |` vtable table;
  * synthetic names introduced by a mutation test, which say "synthetic".

Everything else is a phantom and must fail. Pass 128 found `sub_4F540` (outside
`.text` entirely) and `sub_479A20` (interior to a CRandomCardSlot method) cited
as a "node lookup" and a "BSTR converter" respectively.

Run from anywhere. Exit 0 = no unexplained phantom.
"""

import bisect
import glob
import os
import re
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
LISTING = os.path.join(REPO, 'FreeStyleU_DEVM.exe.c')
EXE = os.path.join(REPO, 'FreeStyleU_DEVM.exe')

fails = []


def chk(ok, msg):
    if not ok:
        fails.append(msg)
    print('  %-4s %s' % ('OK' if ok else 'FAIL', msg))


def text_sections():
    d = open(EXE, 'rb').read()
    e = struct.unpack_from('<I', d, 0x3C)[0]
    nsec = struct.unpack_from('<H', d, e + 6)[0]
    opt = e + 24
    base = struct.unpack_from('<I', d, opt + 28)[0]
    so = opt + struct.unpack_from('<H', d, e + 20)[0]
    out = []
    for i in range(nsec):
        o = so + i * 40
        name = d[o:o + 8].rstrip(b'\0').decode('latin1')
        va = struct.unpack_from('<I', d, o + 12)[0] + base
        sp = max(struct.unpack_from('<I', d, o + 8)[0],
                 struct.unpack_from('<I', d, o + 16)[0])
        out.append((name, va, sp))
    return out


# Addresses that are legitimately not function boundaries, each with the reason
# the documents already give. Anything not listed here fails the census.
ANNOTATED_INTERIOR = {
    # Vol 02 vtable method tables: "| sub_X | sub_Y | +0xNN |"
    '005B84B0', '005BD3E0', '00601DE0', '008EEFE0', '00953BE0',
    '00B0BE70', '00B0C140',
    # register §319 lists these as "+0xNN of sub_Y" interior sites
    '00C6E8F0', '00AE8040', '009815B6', '00AE8D1C', '00CD2000',
    # a mutation test's synthetic name, described as such in the text
    '00FADE00',
    # the phantom this pass corrected; now cited only inside the "Corrected
    # Pass 128" note that explains why it was wrong
    '00647E80',
    # interior address named by defect 94 itself, i.e. inside the register row
    # that records why it was wrong
    '00479A20',
}

# Other modules live in their own address spaces and are cited legitimately:
#   HSInst.dll / ehsvc.dll  ImageBase 0x10000000
#   (writer at 0x100044D5, .env string at 0x10014140, cipher at 0x10003640)
FOREIGN_IMAGEBASE = {'10': 'HSInst.dll / HackShield shim (ImageBase 0x10000000)'}

# Addresses the documents deliberately cite to say "this is NOT a function".
CITED_AS_ABSENT = {'0004F540'}


def main():
    src = open(LISTING, encoding='utf-8', errors='replace').read()
    bounds = {m.group(1) for m in re.finditer(r'//----- \(([0-9A-F]{8})\)', src)}
    ordered = sorted(int(b, 16) for b in bounds)
    print('[A] the listing exposes function boundaries')
    chk(len(bounds) > 50000, 'more than 50k boundaries (got %d)' % len(bounds))

    secs = text_sections()
    text = [(n, va, sp) for n, va, sp in secs if n == '.text'][0]
    print('     .text = 0x%08X..0x%08X' % (text[1], text[1] + text[2]))

    # collect citations, normalising the short forms the docs use (sub_5C87D0)
    cited = {}
    for f in sorted(glob.glob(os.path.join(REPO, 'docs', 'protocol', '*.md'))):
        t = open(f, encoding='utf-8', errors='replace').read()
        for m in re.finditer(r'\bsub_([0-9A-Fa-f]{5,8})(?![0-9A-Fa-f])', t):
            # `sub_A993AA0` is a *name*, not an address: the leading A is part of
            # an identifier pasted next to a real 0x00993AA0. Only accept runs of
            # hex digits that cannot be a longer identifier tail.
            run = m.group(1)
            # `sub_A993AA0` is the tail of an identifier pasted next to a real
            # 0x00993AA0 and is not an address. Addresses in these docs are either
            # 8 chars or 0-led short forms (sub_5C87D0 -> 005C87D0).
            if len(run) < 8 and run[0] not in '0123456789':
                continue
            cited.setdefault(run.upper().zfill(8), set()).add(os.path.basename(f))

    print('\n[B] every cited sub_ address resolves')
    # pinned count, re-audited when the volumes legitimately gain citations.
    # Pass 130 added five: the four empty base slots §4.1 now names
    # (00978B20, 009850D0, 009850E0, 009850F0) and 00985100 -- all five confirmed
    # function boundaries before the pin moved.
    chk(len(cited) == 1170, '1,170 distinct short-form addresses cited (got %d)' % len(cited))

    phantom = []
    interior = []
    outside = []
    foreign = []
    for v in sorted(cited):
        if v in bounds:
            continue
        a = int(v, 16)
        # only the main image is ours to police
        if not (0x00400000 <= a < 0x01400000):
            foreign.append(v)
            continue
        inside_text = text[1] <= a < text[1] + text[2]
        if not inside_text:
            outside.append(v)
            continue
        i = bisect.bisect_left(ordered, a)
        enclosing = ordered[i - 1] if i else None
        interior.append((v, enclosing))
        if v not in ANNOTATED_INTERIOR:
            phantom.append((v, enclosing, sorted(cited[v])))

    print('\n[C] interior addresses are all annotated')
    chk(not phantom,
        'no unannotated interior address (%d found)' % len(phantom))
    for v, enc, fs in phantom[:10]:
        print('       sub_%s inside sub_%08X  cited by %s' % (v, enc, fs))
    chk(len(interior) <= len(ANNOTATED_INTERIOR) + 4,
        'interior count stays near the annotated set (%d interior, %d annotated)'
        % (len(interior), len(ANNOTATED_INTERIOR)))

    print('\n[C2] out-of-image citations belong to the HackShield modules')
    chk(not outside, 'no main-image address falls outside .text (got %s)' % outside)
    chk(all(v.startswith('10') or v in CITED_AS_ABSENT for v in foreign),
        'the only out-of-image citations are the 0x1000xxxx HackShield ones plus the '
        'recorded sub_4F540 defect (got %s)' % foreign)

    print('\n[E] the specific defect this census found is recorded, not silently dropped')
    vol2 = open(os.path.join(REPO, 'docs', 'protocol',
                             '02-anticheat-options-and-core-structs.md'),
                encoding='utf-8').read()
    chk('`sub_4F540` is **not a function in the listing**' in vol2,
        'Vol 02 records that sub_4F540 does not exist')
    chk('`+0x140` into `sub_4798E0`' in vol2,
        'Vol 02 records that 479A20 is interior to sub_4798E0')
    chk('CRandomCardSlot' in vol2.split('Corrected Pass 128')[1][:800],
        'Vol 02 names what sub_4798E0 actually is')
    chk('sub_4F540` node lookup' not in vol2,
        'the old "sub_4F540 node lookup" claim is gone')

    print('')
    if fails:
        print('%d FAILURE(S)' % len(fails))
        for f in fails:
            print('  - %s' % f)
        return 1
    print('all checks passed')
    return 0


if __name__ == '__main__':
    sys.exit(main())
