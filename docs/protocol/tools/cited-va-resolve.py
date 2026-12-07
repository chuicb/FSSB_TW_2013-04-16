#!/usr/bin/env python3
"""Every `sub_XXXXXX` the volumes cite must be a real function ENTRY, not an interior address.

The volumes cite function names in prose and tables. Nobody had checked that those names
point at function boundaries rather than at an address inside some other routine. Doing so
found seven cases where an interior branch target had been written up as if it were a
function of its own.

Why this matters beyond tidiness: a re-implementation that copies `sub_B0C140` will look
for a routine at 0x00B0C140 and find the middle of `sub_B0BE80`. The behaviour it wants is
in that enclosing function, reached through a branch - not callable from outside.

Exit 0 = every cited name is a function entry marker in the listing.
"""
import re, glob, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
LIST = os.path.join(REPO, 'FreeStyleU_DEVM.exe.c')

# Seven interior addresses were found in Pass 83 and corrected in the volumes. They are
# listed here so the check FAILS if one is ever reintroduced.
KNOWN_INTERIOR_FIXED = {
    '5B84B0': 0x5B8380, '5BD3E0': 0x5BD390, '601DE0': 0x601480, '8EEFE0': 0x8EEFA0,
    '953BE0': 0x953790, 'B0BE70': 0xB0BE50, 'B0C140': 0xB0BE80,
}

def main():
    if not os.path.exists(LIST):
        print('missing', LIST); return 2
    src = open(LIST, encoding='cp936', errors='replace').read()
    entries = {m.group(1).upper()[-6:] for m in re.finditer(r'//----- \(([0-9A-F]{8})\)', src)}

    docs = ''
    files = sorted(glob.glob(os.path.join(REPO, 'docs', 'protocol', '0[3-8]*.md')))
    for f in files:
        docs += open(f, encoding='utf-8').read()
    cited = {m.group(1).upper() for m in re.finditer(r'sub_([0-9A-Fa-f]{6})\b', docs)}

    print('function entry markers : %d' % len(entries))
    print('distinct cited names   : %d' % len(cited))
    bad = sorted(cited - entries)
    print('cited but NOT an entry : %d %s' % (len(bad), bad))

    if bad:
        print('\nEach of these resolves to an address INSIDE another function:')
        marks = sorted(int(m.group(1), 16) for m in re.finditer(r'//----- \(([0-9A-F]{8})\)', src))
        for n in bad:
            v = int(n, 16)
            enc = max(a for a in marks if a <= v)
            note = KNOWN_INTERIOR_FIXED.get(n)
            extra = '  (already corrected once -- regression!)' if note else ''
            print('  sub_%-8s 0x%06X -> inside 0x%08X (+0x%X)%s' % (n, v, enc, v - enc, extra))
        return 1

    print('\nEvery cited function name is a real entry point.')
    return 0

if __name__ == '__main__':
    sys.exit(main())
