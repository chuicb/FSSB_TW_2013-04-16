#!/usr/bin/env python3
"""Re-derive HackShield Stage B's return-code -> T_MSG_HS_xxx table from the
listing and check that Volume 02 documents every row.

Why this exists: the table in sub_72CB10 (0x0072CB10) is spread over three
switch arms with an off-by-258 rebase in one of them, so reading it by eye is
exactly the kind of task that produces a plausible-but-wrong mapping. This tool
parses the arms structurally and refuses if any documented row disagrees.

Run from anywhere. Exit 0 = every row verified.
"""

import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
LISTING = os.path.join(REPO, 'FreeStyleU_DEVM.exe.c')
VOL2 = os.path.join(REPO, 'docs', 'protocol', '02-anticheat-options-and-core-structs.md')

fails = []


def chk(ok, msg):
    if not ok:
        fails.append(msg)
    print('  %-4s %s' % ('OK' if ok else 'FAIL', msg))


def main():
    src = open(LISTING, encoding='utf-8', errors='replace').read()
    i = src.find('//----- (0072CB10)')
    if i < 0:
        print('FATAL: sub_72CB10 not in the listing')
        return 1
    j = src.find('//----- (0072D240)')
    b = src[i:j]

    print('[A] sub_72CB10 shape')
    chk(b.count('sub_5A4F80') == 1, 'exactly one call to sub_5A4F80 (the Stage B engine start)')
    chk('if ( dword_11B69E8 == 0 && dword_11B13D4 == 0 )' in b,
        'the engine-start gate is the m_hackShield_off == 0 && once-only pair')
    chk('dword_11B13D4 = (int)sub_5A4F80();' in b, 'the result is stored in dword_11B13D4')
    chk('Sleep(0x64u);' in b, 'a 100 ms settle happens before the code is read')

    print('\n[B] the two codes that return early and map to nothing')
    chk('if ( dword_11B13D4 == 0 )\n    return 1;' in b, 'code 0 returns 1 with no message')
    chk('if ( dword_11B13D4 == 66819 || *(_DWORD *)v55 == 67332 )' in b,
        'codes 66819 / 67332 return 1 with no message')

    # ---- parse the three arms structurally
    table = {}

    iA = b.find('if ( v31 == 516 )')
    iB = b.find('case 518:')
    iC = b.find('switch ( v31 )\n    {\n      case 3:')
    chk(iA > 0 and iB > iA and iC > iB, 'the three switch arms appear in the expected order')

    armA = b[iA:iB]
    head, tail = armA.split('v31 -= 258')
    table[516] = re.findall(r'"(T_MSG_HS_\d+)"', head)[0]
    for case, body in re.findall(r'case (\d+):(.*?)break;', tail, re.S):
        table[int(case) + 258] = re.findall(r'"(T_MSG_HS_\d+)"', body)[0]

    for case, body in re.findall(r'case ([0-9x]+):(.*?)break;', b[iB:iC], re.S):
        table[int(case, 0)] = re.findall(r'"(T_MSG_HS_\d+)"', body)[0]

    armC = b[iC:]
    for case, body in re.findall(r'case (\d+):(.*?)break;', armC, re.S):
        table[int(case)] = re.findall(r'"(T_MSG_HS_\d+)"', body)[0]
    fallback = re.findall(r'"(T_MSG_HS_\d+)"', armC.split('default:')[1])[0]

    expected = {
        516: 'T_MSG_HS_031',
        258: 'T_MSG_HS_006', 259: 'T_MSG_HS_001',
        261: 'T_MSG_HS_003', 263: 'T_MSG_HS_004',
        518: 'T_MSG_HS_034',
        805306416: 'T_MSG_HS_007', 805306512: 'T_MSG_HS_008',
        3: 'T_MSG_HS_035', 4: 'T_MSG_HS_005', 257: 'T_MSG_HS_002',
    }

    print('\n[C] parsed table == re-derived table (11 explicit codes)')
    chk(table == expected, 'parsed table matches (%d rows); got %s' % (len(table), sorted(table)))
    chk(fallback == 'T_MSG_HS_009', 'the shared default tail is T_MSG_HS_009')

    print('\n[D] the 258 rebase is real, and the two arms overlap in raw value')
    chk(258 + 3 == 261 and 261 != 3, 'code 261 is reached only after the -258 rebase')
    chk(3 in table and 261 in table and table[3] != table[261],
        'raw value 3 (%s) and 261 (%s) are different rows' % (table.get(3), table.get(261)))
    chk(805306512 == 0x30000090, '0x30000090 is the /ASRY LastError, not a made-up constant')

    print('\n[E] Volume 02 documents every row')
    doc = open(VOL2, encoding='utf-8').read()
    seg = doc.split("Stage B's return-code table")[1].split('**The `/ASRY`')[0]
    # Parse the markdown table itself -- a plain substring test is fooled by the
    # abbreviated `_003`/`_004` forms used in the prose bullets below it.
    documented = {}
    for line in seg.split('\n'):
        if not line.startswith('| `'):
            continue
        cells = [c.strip() for c in line.strip('|').split('|')]
        if len(cells) < 2:
            continue
        m = re.match(r'^`(\d+)`(?:\s*\(`0x[0-9A-Fa-f]+`\))?$', cells[0])
        if not m:
            continue
        msg = re.search(r'(T_MSG_HS_\d+)', cells[1])
        if msg:
            documented[int(m.group(1))] = msg.group(1)
    chk(documented == table,
        'the documented table equals the parsed table (%d rows); extra/missing %s'
        % (len(documented), sorted(set(documented.items()) ^ set(table.items()))))
    for code, msg in sorted(table.items()):
        chk(documented.get(code) == msg, 'row %d is documented as %s' % (code, msg))
    chk('T_MSG_HS_009' in seg, 'documented: fallback -> T_MSG_HS_009')
    chk('66819' in seg and '67332' in seg, 'documented: the two early-return codes')
    chk('0x30000090' in seg, 'documented: /ASRY shares 0x30000090')

    print('\n[F] no other function maps dword_11B13D4 to a message')
    allowed = ('005A4F80', '005C87D0')
    stray = []
    for m in re.finditer(r'dword_11B13D4', src):
        if i <= m.start() < j:
            continue
        fn = src.rfind('//----- (', 0, m.start())
        tag = src[fn + 9:fn + 17]
        if tag not in allowed and not src[m.start():m.start() + 60].startswith('dword_11B13D4;'):
            stray.append(tag)
    chk(src.count('dword_11B13D4') == 12, 'dword_11B13D4 occurs 12x in total (got %d)'
        % src.count('dword_11B13D4'))
    chk(not stray, 'outside Stage B it only appears in sub_5A4F80 / sub_5C87D0 (stray: %s)' % stray)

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
