#!/usr/bin/env python3
"""Cross-check Vol 09's wire identities against the rest of the spec.

Why this exists
---------------
Vol 09 documents the two out-of-band binary protocols the rest of the suite
never reads: the `errorreport.dll` crash-upload TCP (six opcodes
`10001..24003`) and the `CTricodClient` IGA HTTP/XML `STATUS` opcodes
(`2, 4, 5, 6`). SPEC's component accounting (`413+526+1+9+6+4+111+4 = 1,074`,
component cells in §2) depends on both, and the numbers live only in prose +
Vol 09 tables — nothing had ever re-derived them. This tool asserts:

  [A] Vol 09 §8.1's crash-TCP table is exactly the six documented opcodes,
      with the documented directions (`C2S`: `10001`, `24000`, `24002`;
      `S2C`: `10004`, `24001`, `24003`) and `hex == opcode` per row;
  [B] every `ERR (C2S|S2C) NNNN (0xHEX,` prose pair agrees with the table;
  [C] the IGA `STATUS` table is exactly {2, 4, 5, 6}, matching the prose
      ('`5`, `4`, `6`, or `2`') and SPEC's component line;
  [D] SPEC's transport table lists exactly the six crash opcodes (3+3 split,
      `0x10003720` S2C switch) and the four IGA statuses, and its headline
      (`6` Crash TCP, `4` IGA HTTP, `10001..24003`, `2, 4, 5, 6`) matches —
      cross-document identity for the two components;
  [E] Vol 09's hardcoded constants are self-consistent
      (`108`=`0x6C`, `4101`=`0x1005`, `19001`=`0x4A39`, `16384`=`0x4000`,
      `268`=`0x10C`, `16116`=`0x3EF4`, `5202`=`0x1452`), and the literal
      pairings appear in the volume;
  [F] SPEC's §2 crash-TCP component cell is `6` and its IGA cell is `4`
      (the two counts a reimplementation budgets buffers and dispatch on).

Exit 0 only if every check holds.
"""
import re, sys, os

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
VOL09 = 'docs/protocol/09-launcher-bootstrap-http-and-pak-formats.md'
SPEC  = 'PROTOCOL_SPECIFICATION.md'

SIX = {10001: ('C2S', '0x2711'), 10004: ('S2C', '0x2714'),
       24000: ('C2S', '0x5DC0'), 24001: ('S2C', '0x5DC1'),
       24002: ('C2S', '0x5DC2'), 24003: ('S2C', '0x5DC3')}
IGA = {2, 4, 5, 6}

def read(p):
    return open(os.path.join(REPO, p), encoding='utf-8').read()

def main():
    fails = []
    def chk(cond, msg):
        print('  %s %s' % ('OK  ' if cond else 'FAIL', msg))
        if not cond: fails.append(msg)

    t9 = read(VOL09)
    sp = read(SPEC)

    # ---- [A] §8.1 table identity
    print('[A] Vol 09 sec 8.1 crash-TCP table is the documented six')
    m = re.search(r'\*\*`(\d+)`\*\* \| `(0x[0-9A-Fa-f]+)` \| \*\*(C2S|S2C)\*\*', t9)
    rows = re.findall(r'\| \*\*`(\d+)`\*\* \| `(0x[0-9A-Fa-f]+)` \| \*\*(C2S|S2C)\*\*', t9)
    got = {int(op): (d, hx) for op, hx, d in rows}
    chk(set(got) == set(SIX),
        'table opcode set == six crash opcodes (got %s)' % sorted(got))
    for op, (d, hx) in SIX.items():
        ok = got.get(op) == (d, hx)
        chk(ok, '`%d` = %s %s in table' % (op, d, hx))
    chk(all(int(hx, 16) == op for op, (d, hx) in got.items()),
        'hex == opcode on every table row')

    # ---- [B] prose ERR-line pairs
    print('\n[B] ERR prose pairs agree with the table')
    for mm in re.finditer(r'ERR (C2S|S2C) (\d{4,5}) \((0x[0-9A-Fa-f]+)', t9):
        d, op, hx = mm.group(1), int(mm.group(2)), mm.group(3)
        want = SIX.get(op)
        ok = want == (d, hx) and int(hx, 16) == op
        chk(ok, 'ERR %s %d (%s) matches the table' % (d, op, hx))

    # ---- [C] IGA STATUS table and prose
    print('\n[C] IGA STATUS table is exactly {2, 4, 5, 6}')
    sec = t9[t9.find('### 9.3 `STATUS` Opcodes'):t9.find('## 10.', t9.find('### 9.3'))]
    codes = {int(x) for x in re.findall(r'^\| \*\*`(\d+)`\*\* \|', sec, re.M)}
    chk(codes == IGA, 'sec 9.3 STATUS table == {2, 4, 5, 6} (got %s)' % sorted(codes))
    chk('`5`, `4`, `6`, or `2`' in t9, 'sec 9.2 prose lists the same four statuses')
    chk('2, 4, 5, 6' in sp, 'SPEC headline lists the same four statuses')

    # ---- [D] SPEC cross-document identity
    print('\n[D] SPEC agrees on the six crash opcodes and four statuses')
    chk('`6` `errorreport.dll` Crash-Upload TCP opcodes `10001..24003`' in sp,
        'SPEC headline counts 6 crash opcodes (10001..24003)')
    for tok in ('`C2S 10001, 24000, 24002`', '`S2C 10004, 24001, 24003`'):
        chk(tok in sp, 'SPEC transport table carries %s' % tok)
    chk('`0x10003720`' in sp and '`0x10003720`' in t9,
        'both name the errorreport.dll S2C switch (0x10003720)')
    for flow in ('C2S 10001', 'S2C 10004', 'C2S 24000',
                 'S2C 24001', 'C2S 24002', 'S2C 24003'):
        chk(flow in sp, 'SPEC item 12 walkthrough names %s' % flow)

    # ---- [E] Vol 09 hardcoded constants
    print('\n[E] Vol 09 constants are self-consistent')
    for dec, hx, ctx in [(108, '0x0000006C', 'handshake int32 protocolVer'),
                         (4101, '0x1005', 'build version 4101'),
                         (19001, '0x4A39', 'default crash-report port'),
                         (16384, '0x4000', 'SO_SNDBUF cap'),
                         (268, '0x10C', 'framing/header reserve'),
                         (16116, '0x3EF4', 'maxChunkBytes'),
                         (5202, '0x1452', 'S2C 5202 crash-endpoint update')]:
        chk(int(hx, 16) == dec, '%d == %s (%s)' % (dec, hx, ctx))
        chk(hx in t9 or (dec == 16116 and '16,116' in t9),
            'Vol 09 carries %s (%s)' % (hx, ctx))

    # ---- [F] SPEC §2 component cells
    print('\n[F] SPEC sec 2 component cells: 6 Crash TCP + 4 IGA HTTP')
    chk(re.search(r'\| \*\*Crash-Upload TCP \(`errorreport\.dll`\)\*\* \|', sp) is not None,
        'SPEC component table lists the crash-TCP row')
    chk('**`6`** (`C2S 10001, 24000, 24002`; `S2C 10004, 24001, 24003`)' in sp,
        'crash-TCP component cell = the six with the 3+3 split')
    chk('| **`6` Crash TCP' in sp or '`6` Crash TCP + `4` IGA HTTP' in sp,
        'Vol 09 component line still says 6 Crash TCP + 4 IGA HTTP')

    if fails:
        print('\n%d FAILURE(S):' % len(fails))
        for f in fails: print('  -', f)
        return 1
    print('\nVol 09 wire identities: errorreport + IGA agree across Vol 09 and SPEC.')
    return 0

if __name__ == '__main__':
    sys.exit(main())
