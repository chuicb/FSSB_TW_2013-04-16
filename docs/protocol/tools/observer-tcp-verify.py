#!/usr/bin/env python3
"""Cross-check the Observer TCP plane (`9000`-`9009`) on every live surface.

Why this exists
---------------
The Observer plane is the only transport whose component accounting lives
entirely in prose + one Vol 08 table. SPEC's transport table claims `4`
`C2S` (`9000, 9002, 9004, 9009`) and `5` `S2C` (`9001, 9005..9008`);
`headings-hex-verify.py` pins the Vol 08 master-row hexes; nothing checks
the direction split, the reserved gap `9003`, the payload-size cells, or the
two constant identities in §2.2.1. This tool does all four:

  [A] Vol 08 sec 2.2's Observer table is exactly the documented nine
      (`9003` absent), `hex == opcode`, directions
      C2S {9000, 9002, 9004, 9009} / S2C {9001, 9005, 9006, 9007, 9008},
      and size cells {0/8/'5 + frameLen'/0} and {12/'5 + frameLen'/0/0/0};
  [B] SPEC's transport table lists exactly the same two sets (the `4`/`5`
      component cells), and SPEC's headline counts 4 Observer C2S and 5
      Observer S2C;
  [C] Vol 08 sec 2.2.1's `12 x 12` slot-clear constant identity
      (`720895` == `0x000AFFFF`, `FF FF 0A 00` little-endian);
  [D] the S2C switch cited for the Observer RX handlers in SPEC
      (`0x00B0BE80`) is the same dispatcher Vol 9 / Pass 37 evidence
      names, so the transport rows cannot drift into a different family.

Exit 0 only if every check holds.
"""
import re, sys, os

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
VOL08 = 'docs/protocol/08-observer-and-p2p-udp-protocol.md'
SPEC  = 'PROTOCOL_SPECIFICATION.md'

NINE = {9000: ('C2S', '0x2328', '0 B'),
        9001: ('S2C', '0x2329', '12 B'),
        9002: ('C2S', '0x232A', '8 B'),
        9004: ('C2S', '0x232C', '5 + frameLen'),
        9005: ('S2C', '0x232D', '5 + frameLen'),
        9006: ('S2C', '0x232E', '0 B'),
        9007: ('S2C', '0x232F', '0 B'),
        9008: ('S2C', '0x2330', '0 B'),
        9009: ('C2S', '0x2331', '0 B')}

def read(p):
    return open(os.path.join(REPO, p), encoding='utf-8').read()

def main():
    fails = []
    def chk(cond, msg):
        print('  %s %s' % ('OK  ' if cond else 'FAIL', msg))
        if not cond: fails.append(msg)

    t8, sp = read(VOL08), read(SPEC)

    # ---- [A] sec 2.2 table identity
    print('[A] Vol 08 sec 2.2 Observer table is the documented nine')
    rows = re.findall(r'^\| \*\*`(\d+)`\*\* \| `(0x[0-9A-Fa-f]+)` \| (C2S|S2C) \| ([^|]+) \|',
                      t8, re.M)
    got = {int(op): (d, hx, size.strip().replace('`', '')) for op, hx, d, size in rows}
    chk(set(got) == set(NINE),
        'table opcode set == nine Observer opcodes (got %s)' % sorted(got))
    chk(9003 not in got, 'reserved gap `9003` is not a table row')
    for op, (d, hx, size) in NINE.items():
        ok = got.get(op) == (d, hx, size)
        chk(ok, '`%d` = %s %s `%s`' % (op, d, hx, size))
    chk(all(int(hx, 16) == op for op, (d, hx, _) in got.items()),
        'hex == opcode on every row')
    c2s = {o for o, (d, _, _) in got.items() if d == 'C2S'}
    s2c = {o for o, (d, _, _) in got.items() if d == 'S2C'}
    chk(c2s == {9000, 9002, 9004, 9009}, 'C2S set == {9000, 9002, 9004, 9009}')
    chk(s2c == {9001, 9005, 9006, 9007, 9008}, 'S2C set == {9001, 9005-9008}')

    # ---- [B] SPEC transport table and headline
    print('\n[B] SPEC transport table and headline agree')
    chk('| **Observer Broadcast TCP** | `C2S` | **`4`** (`9000, 9002, 9004, 9009`) |' in sp,
        'C2S row lists exactly 9000, 9002, 9004, 9009')
    chk('| **Observer Broadcast TCP** | `S2C` | **`5`** (`9001, 9005..9008`) |' in sp,
        'S2C row lists exactly 9001, 9005..9008')
    chk('`4` Observer TCP `C2S`, `5` Observer TCP `S2C`' in sp,
        'SPEC headline counts 4 Observer C2S and 5 Observer S2C')
    chk('`9` Observer TCP + `4` UDP probes + `111` P2P opcodes' in sp,
        'SPEC Vol 08 component line still says 9 Observer TCP')

    # ---- [C] sec 2.2.1 constant identity
    print('\n[C] sec 2.2.1 slot-clear constant identity')
    chk(0x000AFFFF == 720895, '720895 == 0x000AFFFF')
    sec221 = t8[t8.find('### 2.2.1'):t8.find('### 2.3')]
    chk('720895' in sec221 and '0x000AFFFF' in sec221,
        'sec 2.2.1 states the constant in both spellings')
    chk('FF FF 0A 00' in sec221, 'sec 2.2.1 states the little-endian bytes')

    # ---- [D] SPEC / Vol 08 name the same Observer RX family
    print('\n[D] the Observer RX family is named consistently')
    chk('`0x00B0BE80`' in sp, 'SPEC transport table names 0x00B0BE80')
    chk('0x00B0BE80' in t8, 'Vol 08 documents 0x00B0BE80 (the S2C switch)')
    chk('0x00B0B290' in t8, 'Vol 08 documents the receive loop 0x00B0B290')

    if fails:
        print('\n%d FAILURE(S):' % len(fails))
        for f in fails: print('  -', f)
        return 1
    print('\nObserver TCP: nine opcodes, direction split, sizes, SPEC — all agree.')
    return 0

if __name__ == '__main__':
    sys.exit(main())
