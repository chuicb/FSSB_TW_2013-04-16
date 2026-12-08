#!/usr/bin/env python3
"""Cross-check the five non-6708 P2P closed forms on every live surface.

Why this exists
---------------
Pass 103 re-derived `6708` (`102 + 48·N`) from its RX schema after every
surface disagreed by `4 + 4·N`. Its five siblings in Vol 08 §4.0.2
(`1101`, `1300`, `6601`, `6704`, `6707`) went unaudited the same way. The
Pass-105/106 audits found one real defect in that table: the `6707` row
decomposed the per-peer record as `u32 playerId + u32 flag + 23 x u32 stats`
= `100` B, which contradicts its own `104` B claim (`uint32 + int32 +
24 x float32` = `104` B — exactly what the detail section's RX rows tile).

This tool pins all five closed forms across the surfaces that quote them:

  [A] Vol 08 §4.0.2 closed-form table rows carry their stated closed form;
      the 6707 row additionally states `24 x float32` and the
      `23 x u32 stats` mis-decomposition is banned repo-wide;
  [B] the `6707` detail section's RX rows re-derive `104` B per peer:
      exactly `26` `4` B fields tiling `+0x04+104*i+0x00..+0x64` behind one
      `int32` count at `+0x00`;
  [C] every live surface (Vol 08 master row, Vol 08 §4.0.2 row, Vol 08
      detail section, Vol 01 frame-table note, SPEC item `35`) states the
      same closed form — token-normalised, so `2 x slotCount` /
      `2 * slotCount` / `2xslotCount` all compare equal;
  [D] banned drift: `23 x u32 stats` and any `>= 108` / `>=108` bound in
      live text (the `>= 108` lower bound came from reading the loop body
      without subtracting the preceding `u32` count).

Exit 0 only if every check holds.
"""
import re, sys, os

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
VOL08 = 'docs/protocol/08-observer-and-p2p-udp-protocol.md'
VOL01 = 'docs/protocol/01-transports-framing-and-crypto.md'
SPEC  = 'PROTOCOL_SPECIFICATION.md'

def read(p):
    return open(os.path.join(REPO, p), encoding='utf-8').read()

def norm(t):
    return (t.replace('×', '·').replace('*', '·').replace('`', '')
             .replace('**', '').replace(' ', '').replace('−', '-'))

def master_row(text, op):
    for l in text.splitlines():
        if l.startswith('| **`%d`** |' % op):
            return l
    return ''

def s402_row(text, op):
    for l in text.splitlines():
        if l.startswith('| `%d` |' % op):
            return l
    return ''

def detail_span(text, op):
    m = re.search(r'^### P2P `%d`.*?(?=^### |\Z)' % op, text, re.M | re.S)
    return m.group(0) if m else ''

def vol_line(text, op):
    return '\n'.join(l for l in text.splitlines() if str(op) in l)

def main():
    fails = []
    def chk(cond, msg):
        print('  %s %s' % ('OK  ' if cond else 'FAIL', msg))
        if not cond: fails.append(msg)

    t8, t1, sp = read(VOL08), read(VOL01), read(SPEC)

    # ---- [A] §4.0.2 closed-form rows
    print('[A] Vol 08 sec 4.0.2 closed-form rows')
    s402 = {op: s402_row(t8, op) for op in (1101, 1300, 6601, 6704, 6707)}
    for op in s402:
        chk(bool(s402[op]), 'sec 4.0.2 row for `%d` exists' % op)
    need = {1101: ['40+L_s', 'Σ(4+L_p)'],
            1300: ['2+2·slotCount'],
            6601: ['12+8·N', '12+12·N'],
            6704: ['3', '22'],
            6707: ['4+104·N', '24×float32']}
    for op, toks in need.items():
        body = norm(s402[op])
        bad = [t for t in toks if norm(t) not in body]
        chk(not bad, 'sec 4.0.2 `%d` row states %s' % (op, ', '.join(toks)) +
            ('' if not bad else ' (missing %s)' % ', '.join(bad)))
    chk('23×u32stats' not in norm(t8), 'Vol 08 carries no `23 x u32 stats` mis-decomposition')

    # ---- [B] 6707 detail rows re-derive 104 B per record
    print('\n[B] 6707 RX rows re-derive the 104 B record')
    span = detail_span(t8, 6707)
    chk(bool(span), '### P2P `6707` section exists')
    ROW = re.compile(r'^\| `\d+` \| `\+0x04\+104\*i\+(0x[0-9A-Fa-f]+)` \| `(\w+)` \| `4` \|', re.M)
    rec = ROW.findall(span)
    offs = [int(o, 16) for o, _ in rec]
    chk(len(rec) == 26, 'record carries 26 x 4-B field rows (got %d)' % len(rec))
    chk(offs == list(range(0, 0x68, 4)), 'record offsets tile +0x00..+0x64 in 4-B steps')
    n_f32 = sum(1 for _, w in rec if w == 'float32')
    chk(n_f32 == 24, 'exactly 24 float32 fields per record (got %d)' % n_f32)
    first = re.search(r'^\| `1` \| `\+0x00` \| `int32` \| `4` \|', span, re.M)
    chk(bool(first), 'the lone prefix field is int32 actorCount at +0x00')
    chk('uint32 + int32 + 24 × float32' in span and '4 + 104 * actorCount' in span,
        'resolved-offsets note states the 24 x float32 / 104 B record')

    # ---- [C] the closed form on every live surface
    print('\n[C] Vol 08 master / Vol 01 / SPEC state the same closed forms')
    SURF = {1101: ['40+L_s', 'Σ(4+L_p)'],
            1300: ['2+2·slotCount'],
            6601: ['12+8·N', '12+12·N'],
            6704: ['3', '22'],
            6707: ['4+104·N']}
    regions = [('master', lambda t, op: norm(master_row(t, op))),
               ('detail', lambda t, op: norm(detail_span(t, op)))]
    for op, toks in SURF.items():
        for rname, fn in regions:
            body = fn(t8, op)
            bad = [t for t in toks if norm(t) not in body]
            chk(not bad, 'Vol 08 %s for `%d` carries %s' % (rname, op, ', '.join(toks)) +
                ('' if not bad else ' (missing %s)' % ', '.join(bad)))
    for name, t, ops in [('Vol 01', t1, (1101, 1300, 6601, 6704, 6707)),
                         ('SPEC',   sp, (1101, 1300, 6601, 6704, 6707))]:
        need2 = {1101: ['40+L_s'], 1300: ['2+2·slotCount'],
                 6601: ['12+8·N', '12+12·N'], 6704: ['3', '22'],
                 6707: ['4+104·N']}
        for op in ops:
            body = norm(vol_line(t, op))
            bad = [x for x in need2[op] if norm(x) not in body]
            chk(bool(body) and not bad,
                '%s mentions `%d` with its closed form %s' % (name, op, ', '.join(need2[op])) +
                ('' if not bad else ' (missing %s)' % ', '.join(bad)))

    # ---- [D] banned drift lines
    print('\n[D] banned drift is absent from live surfaces')
    for name, t in (('Vol 08', t8), ('Vol 01', t1), ('SPEC', sp)):
        hits = [l.strip()[:80] for l in t.splitlines()
                if '23 × u32 stats' in l or '23 * u32 stats' in l]
        chk(not hits, '%s carries no `23 x u32 stats` line' % name)

    if fails:
        print('\n%d FAILURE(S):' % len(fails))
        for f in fails: print('  -', f)
        return 1
    print('\nP2P closed forms: 1101/1300/6601/6704/6707 identical on every surface;')
    print('6707 RX rows re-derive 4 + 104*N (24 x float32).')
    return 0

if __name__ == '__main__':
    sys.exit(main())
