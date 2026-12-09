#!/usr/bin/env python3
"""Census-check the S2C §1 master tables against the Vol 10 §9.2 accounting.

Why this exists
---------------
Vol 10 §9.2 publishes a closed accounting of every Primary TCP S2C handler:
`526` distinct handlers in `7` classes, a width-distribution table, a sum of the
sample widths (including three string fixed parts), an explicit list of the `38` header-only opcodes, and counts of `41` B cells (`4` pure + `28` with var rows). A shared width does not prove a shared layout.
Nothing in the suite verified ANY of it. A wrong number here is what a server
author sizes re-assembly buffers against, so it gets a tool.

This tool reads the three §1 master tables (Vol 05/06/07), classifies the
`Payload` cell of every row, and asserts every number above against the
measurements. It also:
   * parses Vol 10's own class table and distribution table, so Vol 10 and the
     master tables cannot drift apart in either direction;
   * checks `hex == opcode` for every row (the `0x03EC`-style transcription);
   * checks every master-table opcode has a detail section and the only
     duplicated (`### S2C`) opcode is the whitelisted `6030`;
   * checks the `Opcodes in this Volume: NNN` header line against the table.

The three `N\u2009B + NUL-terminated string` cells (`6212`, `9157`, `9158`) are
counted as their fixed width: `4` B (`100` distribution rows), `20` B (`8`),
and contribute `4 + 20 + 20 = 44` to the `3,950` B sum; pure `N` B cells alone
sum to `3,906` B and non-zero fixed cells number `293`, so
`293 + 3 string cells = 296` (the Pass-94 defect-30 double-add is `296 + 38 = 334`,
not `372`).

Exit 0 only if every check holds.
"""
import re, sys, os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
VOLS = ['docs/protocol/05-tcp-s2c-opcodes-00010-06299.md',
        'docs/protocol/06-tcp-s2c-opcodes-06300-07999.md',
        'docs/protocol/07-tcp-s2c-opcodes-08000-40003.md']
VOL10 = 'docs/protocol/10-canonical-session-and-match-wire-schemas.md'

ROW = re.compile(r'^\| \*\*`(\d+)`\*\* \| `(0x[0-9A-Fa-f]+)` \|')
HEADING = re.compile(r'^### S2C `(\d+)`', re.M)

def master_table(path):
    s = open(os.path.join(REPO, path), encoding='utf-8').read()
    m = re.search(r'^## 1\. Master Opcode Summary Table\n(.*?)(?=^## |\Z)', s, re.S | re.M)
    if not m:
        raise SystemExit('no §1 master table in %s' % path)
    rows = []
    for line in m.group(1).splitlines():
        rm = ROW.match(line)
        if not rm: continue
        payload = line.rstrip().split('|')[-2].strip()
        rows.append((int(rm.group(1)), rm.group(2), payload, line))
    return s, rows

def classify(cell):
    if re.fullmatch(r'`\d+` B', cell):
        n = int(cell.split()[0].strip('`'))
        return ('header-only', 0) if n == 0 else ('fixed', n)
    m = re.fullmatch(r'`(\d+)` B \+ var rows \([^)]*\)', cell)
    if m: return ('var-prefix', int(m.group(1)))
    if re.fullmatch(r'`a[34]` B \*\(var\)\*', cell): return ('length-param', None)
    if re.fullmatch(r'`4 \+ N·\(53…59\)` B', cell): return ('conditional', None)
    if re.fullmatch(r'`2 \+ 4·N`( B)?', cell): return ('formula', None)
    m = re.fullmatch(r'`(\d+)` B \+ NUL-terminated string .*', cell)
    if m: return ('string-tail', int(m.group(1)))
    return (None, None)

def main():
    fails = []
    def chk(cond, msg):
        print('  %s %s' % ('OK  ' if cond else 'FAIL', msg))
        if not cond: fails.append(msg)

    rows = []
    for v in VOLS:
        s, rs = master_table(v)
        n = re.search(r'Opcodes in this Volume[^`]*`(\d+)` wire opcodes', s)
        declared = int(n.group(1)) if n else None
        print('  %-58s %4d rows (header says %s)' % (v.split('/')[-1], len(rs), declared))
        chk(declared == len(rs),
            '%s header count matches its table (%s vs %d)' % (v.split('/')[-1][:2], declared, len(rs)))
        rows += rs

    print('\n[A] census identity')
    chk(len(rows) == 526, 'master-table rows = 526 (got %d)' % len(rows))
    ops = [r[0] for r in rows]
    chk(len(set(ops)) == 526, 'distinct opcodes = 526 (got %d)' % len(set(ops)))

    hex_ok = all(int(hx, 16) == op for op, hx, _, _ in rows)
    chk(hex_ok, 'hex == opcode for every row')

    detail = []
    for v in VOLS:
        detail += [int(x) for x in HEADING.findall(open(os.path.join(REPO, v), encoding='utf-8').read())]
    from collections import Counter
    hc = Counter(detail)
    dup = sorted(o for o, c in hc.items() if c > 1)
    chk(len(detail) == 527, 'detail S2C headings = 527 (got %d)' % len(detail))
    chk(dup == [6030], 'duplicated detail opcode = [6030] (got %s)' % dup)
    chk(set(detail) == set(ops), 'detail opcode set equals the master-table opcode set')

    print('\n[B] class counts (Vol 10 §9.2)')
    cls = {}
    dist = {}
    string_cells = []
    pure_fixed_sum = 0
    fixed_sum = 0
    for op, hx, cell, _ in rows:
        kind, n = classify(cell)
        if kind is None:
            print('       unclassifiable cell: op %d  %s' % (op, cell))
            fails.append('opcode %d has an unclassifiable payload cell: %s' % (op, cell))
            continue
        cls[kind] = cls.get(kind, 0) + 1
        if kind in ('fixed', 'string-tail', 'header-only'):
            w = n
            dist[w] = dist.get(w, 0) + 1
            fixed_sum += w
            if kind == 'fixed': pure_fixed_sum += w
        if kind == 'string-tail': string_cells.append((op, n))
    chk(cls.get('fixed') == 293, 'pure non-zero `N` B cells = 293 (got %s)' % cls.get('fixed'))
    chk(sorted(o for o, _ in string_cells) == [6212, 9157, 9158],
        'string-tail cells = [6212, 9157, 9158] (got %s)' % sorted(o for o, _ in string_cells))
    chk(cls.get('fixed', 0) + len(string_cells) == 296,
        'historical nonzero test-width bucket = 296 (got %s)' % (cls.get('fixed', 0) + len(string_cells)))
    chk(cls.get('header-only') == 38, 'header-only = 38 (got %s)' % cls.get('header-only'))
    chk(cls.get('var-prefix') == 186, 'fixed prefix + var rows = 186 (got %s)' % cls.get('var-prefix'))
    chk(cls.get('length-param') == 4, 'length-parameterised = 4 (got %s)' % cls.get('length-param'))
    chk(cls.get('conditional') == 1, 'conditional = 1 (got %s)' % cls.get('conditional'))
    chk(cls.get('formula') == 1, 'formula = 1 (got %s)' % cls.get('formula'))
    chk(sum(cls.values()) == 526, 'classes sum to 526 (got %d)' % sum(cls.values()))

    print('\n[C] distribution table (Vol 10 §9.2)')
    want_dist = {4: 100, 8: 42, 0: 38, 12: 23, 1: 14, 16: 11, 2: 9,
                 19: 8, 20: 8, 6: 8, 5: 7, 15: 7}
    for w, n in sorted(want_dist.items()):
        chk(dist.get(w) == n, '`%d` B  -> %d opcodes (got %s)' % (w, n, dist.get(w)))
    chk(len(dist) == 44, '44 distinct widths (got %d)' % len(dist))
    chk(len([w for w in dist if w]) == 43, '43 distinct non-zero widths (got %d)' % len([w for w in dist if w]))
    chk(fixed_sum == 3950, 'sum of nonzero test widths (incl. string fixed parts) = 3,950 B (got %d)' % fixed_sum)
    chk(pure_fixed_sum == 3906, 'sum of pure `N` B non-zero = 3,906 B (got %d)' % pure_fixed_sum)

    print('\n[D] named landmarks')
    zero = sorted(op for op, hx, cell, _ in rows if cell == '`0` B')
    want_zero = [1302,1503,3018,3052,3514,6055,6060,6076,6086,6171,6360,6453,6877,
                 7013,7071,7095,7101,8017,8064,8107,8280,8281,8302,8352,8405,8408,
                 8431,8610,8803,9191,9201,9256,9265,9322,9450,12002,20000,20001]
    chk(zero == want_zero, 'header-only opcode list matches Vol 10 §9.2 rule 1 (%d ops)' % len(zero))
    u41 = sorted(op for op, hx, cell, _ in rows if cell == '`41` B')
    chk(u41 == [6174, 6314, 6315, 6712], 'pure `41` B cells = [6174, 6314, 6315, 6712] (got %s)' % u41)
    v41 = sum(1 for op, hx, cell, _ in rows
              if re.fullmatch(r'`41` B \+ var rows \([^)]*\)', cell))
    chk(v41 == 28, '`41` B + var rows cells = 28 (got %d)' % v41)

    print('\n[E] Vol 10 §9.2 agrees with the master tables')
    v10 = open(os.path.join(REPO, VOL10), encoding='utf-8').read()
    for cell, want in (('Exact fixed', 296), ('Fixed prefix + variable rows', 186),
                       ('Proven header-only', 38), ('Length-parameterised', 4),
                       ('Conditional', 1), ('Formula', 1), ('**Total**', 526)):
        m = re.search(re.escape(cell) + r'\s*\|\s*(?:\*\*)?`?(\d+)`?(?:\*\*)?\s*\|', v10)
        got = int(m.group(1)) if m else None
        chk(got == want, 'Vol 10 class %-32s = %s (got %s)' % (cell, want, got))
    for w, n in sorted(want_dist.items()):
        if w == 0: continue
        m = re.search(r'\|\s*`%d` B\s*\|\s*`(\d+)`' % w, v10)
        got = int(m.group(1)) if m else None
        chk(got == n, 'Vol 10 distribution `%d` B = %d (got %s)' % (w, n, got))
    chk(all(str(z) in v10 for z in want_zero), 'Vol 10 rule 1 names every header-only opcode verbatim')
    m = re.search(r'`3,950` B', v10)
    chk(bool(m), 'Vol 10 still states the 3,950 B fixed-payload sum')

    print('\n[F] scope and semantic counterexamples (Pass 140)')
    # The header is a claim about the same entry as its master cell.
    # Do not treat a section with a nonzero or variable cell as header-only.
    bad = []
    for v in VOLS:
        source, rs = master_table(v)
        for op, _, cell, _ in rs:
            if cell == '`0` B':
                continue
            headings = re.findall(r'^### S2C `%d`[^\n]*' % op, source, re.M)
            bad += [(op, h) for h in headings if 'Header-Only' in h]
    chk(not bad, 'no nonzero/variable master cell has a Header-Only heading (got %s)' % bad)

    section = v10.split('### 9.2 ', 1)[1].split('\n### ', 1)[0]
    for phrase in ('`293` plain nonzero', '`3` string-tail cells',
                   'not necessarily valid full payloads', 'individual read widths',
                   '`6314`, `6315` and `6712` read `u8 + char[15] + char[21] + u32`',
                   'not a maximum body length'):
        chk(phrase in section, 'Vol 10 states scope: %s' % phrase)
    spec = open(os.path.join(REPO, 'PROTOCOL_SPECIFICATION.md'), encoding='utf-8').read()
    t11 = open(os.path.join(REPO, 'docs/protocol/11-executable-reference-encode-decode-harness.md'), encoding='utf-8').read()
    chk('this test does **not** execute client handlers' in t11, 'Vol 11 states framing test is not handler validation')
    chk('that bucket is **not** `296` complete exact lengths' in spec, 'SPEC does not equate bucket with exact sizes')
    # Independent decompiler listing corroborates the counterexamples. Scope
    # each test to a function, not a substring somewhere in the listing.
    listing = open(os.path.join(REPO, 'FreeStyleU_DEVM.exe.c'), encoding='cp936', errors='replace').read()
    for address, fragments in [
        ('0083B980', ['v20 = *a2;', 'v18 = a2[1];', 'memcpy(Source, a2 + 2, 0x21u);']),
        ('004597E0', ['v9 = *a2;', 'memcpy(Source, a2 + 1, 0xFu);', 'memcpy(v11, a2 + 16, 0x15u);']),
        ('005EEA30', ['v8 = *(_BYTE *)a2;', 'memcpy(Source, (const void *)(a2 + 1), 0xFu);', 'memcpy(v10, (const void *)(a2 + 16), 0x15u);']),
        ('0063CA90', ['v8 = *(_BYTE *)a2;', 'memcpy(Source, (const void *)(a2 + 1), 0xFu);', 'memcpy(v10, (const void *)(a2 + 16), 0x15u);']),
        ('00A68BA0', ['Src = a2 + 20;', 'if ( v26 != 0 )', 'Src = (char *)Src + 4;', 'strcpy(Destination, (const char *)Src);'])]:
        match = re.search(r'//----- \(%s\).*?(?=\n//----- \(|\Z)' % address, listing, re.S)
        chk(bool(match) and all(f in match.group() for f in fragments),
            'listing function %s retains branch/layout evidence' % address)
    vol7, r7 = master_table(VOLS[2])
    row9157 = next(row for op, _, _, row in r7 if op == 9157)
    chk('only when `v26 == 0`: extra `4` B' in row9157, '9157 master cell states conditional extra width')
    sec9157 = re.search(r'^### S2C `9157`.*?(?=^### |\Z)', vol7, re.S | re.M)
    chk(bool(sec9157) and 'at `+0x18` (`24 + strlen + 1` B)' in sec9157.group(),
        '9157 section documents conditional string offset and length')

    if fails:
        print('\n%d FAILURE(S):' % len(fails))
        for f in fails: print('  -', f)
        return 1
    print('\nS2C §1 census: Vol 05–07 master tables match Vol 10 §9.2 exactly.')
    return 0

if __name__ == '__main__':
    sys.exit(main())
