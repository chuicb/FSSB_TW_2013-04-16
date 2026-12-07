#!/usr/bin/env python3
"""Re-derive the `P2P 6708` (FullMatchStateSnapshot) closed form.

The specification carried `98 + 44*N` for this opcode in every surface table
(Vol 01, Vol 08 master/summary/detail headers, SPEC §14), against the volume's
own RX-decomposer schema, which sums to `102` B + `48` B per actor + an
`8`-B TW footer. This tool re-derives the closed form from the documented
RX rows (which the listing independently confirms — `sub_A3A220` reads
`4*int32 + 2*u8 + 2*u32 + 17*f32 + 4*int32` before the loop, twelve `4`-B
fields per actor at a `48`-B stride, and two `u32`s when `dword_11B6A6C != 0`),
and asserts that every surface states the corrected form and no stale one.

Exit 0 only if both gates hold.
"""
import re, sys, os

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
VOL08 = 'docs/protocol/08-observer-and-p2p-udp-protocol.md'
VOL01 = 'docs/protocol/01-transports-framing-and-crypto.md'
SPEC  = 'PROTOCOL_SPECIFICATION.md'

def read(p):
    return open(os.path.join(REPO, p), encoding='utf-8').read()

ROW = re.compile(r'^\| `(\d+)` \| `([^`]+)` \| `([^`]+)` \| `(\d+)` \|', re.M)

def main():
    fails = []
    def chk(cond, msg):
        print('  %s %s' % ('OK  ' if cond else 'FAIL', msg))
        if not cond: fails.append(msg)

    t8 = read(VOL08)
    m = re.search(r'^### P2P `6708`.*?(?=^### |\Z)', t8, re.M | re.S)
    sec = m.group(0) if m else ''
    print('[A] RX decomposer schema re-derives the closed form')
    rows = []
    for mm in ROW.finditer(sec):
        seq, off, wire, size = mm.groups()
        rows.append((int(seq), off, wire, int(size)))
    chk(len(rows) == 41, 'RX schema has 41 numbered rows (got %d)' % len(rows))
    fixed = [r for r in rows if '*' not in r[1]]
    loop  = [r for r in rows if '+0x66+48*i+' in r[1]]
    tail  = [r for r in rows if '+0x66+48*N+' in r[1]]
    chk(len(loop) == 12 and len(tail) == 2,
        '12 actor rows + 2 tail rows (got %d/%d)' % (len(loop), len(tail)))

    # fixed region must be cumulative and end at +0x66 = 102
    cursor, order_ok = 0, True
    for seq, off, wire, size in sorted(fixed, key=lambda r: r[0]):
        base = int(off, 16)
        if base != cursor:
            order_ok = False
            print('       row %2d: base %#x != cursor %#x' % (seq, base, cursor))
        cursor += size
    chk(order_ok, 'fixed rows are cumulative from +0x00')
    chk(cursor == 0x66, 'fixed prefix = %d B (expected 102)' % cursor)
    actor = [r for r in fixed if int(r[1], 16) == 0x62]
    chk(bool(actor) and actor[0][2] == 'int32' and actor[0][3] == 4,
        'actorCount int32 sits at +0x62 (the loop bound v50)')
    n_f32 = sum(1 for r in fixed if r[2] == 'float32')
    chk(n_f32 == 17, 'fixed region carries 17 float32 (got %d)' % n_f32)

    # loop rows: 12 x 4 B at a 48-B stride
    rel = sorted(int(r[1].split('+')[-1], 16) for r in loop)
    chk(rel == list(range(0, 48, 4)),
        'loop rows tile +0x00..+0x2C (got %s)' % rel)
    chk(all(r[3] == 4 for r in loop), 'every actor field is 4 B')
    chk('dword_11B6A6C' in sec, 'tail is gated on dword_11B6A6C')
    chk(all(r[3] == 4 and r[2] == 'uint32' for r in tail),
        'TW tail is 2 x uint32 = 8 B')
    chk('110 + 48 * actorCount' in sec,
        'resolved-offsets note states the 110 + 48 * actorCount total')

    print('\n[B] every live surface states the corrected closed form')
    surfaces = [(VOL08, t8), (VOL01, read(VOL01)), (SPEC, read(SPEC))]
    # the volumes may quote the superseded formula exactly once, explicitly
    # marked 'formerly documented' — the audit's own trail of the correction
    live = []
    for name, text in surfaces:
        live.append((name, '\n'.join(l for l in text.splitlines()
                                      if 'formerly documented' not in l)))
    for name, text in live:
        banned = [tok for tok in ('98 + 44', '98+44', '>= 118', '>=118') if tok in text]
        chk(not banned, '%s carries no stale formula/bound (%s)' % (name.split('/')[-1], banned))
    for name, text, need in [(VOL08, t8, '102 + 48'),
                             (VOL08, t8, '110 + 48'),
                             (VOL01, read(VOL01), '102 + 48'),
                             (SPEC, read(SPEC), '102 + 48'),
                             (SPEC, read(SPEC), '110 + 48')]:
        chk(need in text, '%s states `%s`' % (name.split('/')[-1], need))

    if fails:
        print('\n%d FAILURE(S):' % len(fails))
        for f in fails: print('  -', f)
        return 1
    print('\nP2P 6708: RX schema re-derives 102 + 48*N (110 + 48*N TW);')
    print('every surface agrees.')
    return 0

if __name__ == '__main__':
    sys.exit(main())
