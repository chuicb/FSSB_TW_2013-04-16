#!/usr/bin/env python3
"""Re-verify the Volume 11 harness accounting and the SPEC front-page counts.

Vol 11 was added without re-accounting for it, and every surface that reported
its numbers inflated them by the same slip: the `38` header-only `S2C` handlers
were counted twice. This tool re-derives the census from the three `S2C` master
tables (the same authority Vol 10 §9.2 derived it from) and then requires the
corrected figures everywhere they are stated. It does not read the binary —
these are documentation-accounting claims — but it is falsifiable end to end.

The authority:
  * Vol 10 §9.2 census table, re-derived from the master tables in Vols 05-07:
      `296` nonzero sample widths (including three string fixed parts) + `38` header-only = `334` sized bodies
      nonzero sample widths sum to `3,950`
      `186` prefix+var, `4` length-parameterised, `2` conditional/formula
  * hence `729/729` round-trips (`296` + `38` + `395`), `334` `.rep` records,
    `334 × 15 + 3,950 = 8,960` B synthetic `.rep`

Exit 0 only if every claim still holds.
"""
import glob, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
VOL = lambda f: os.path.join(REPO, 'docs', 'protocol', f)
SPEC = os.path.join(REPO, 'PROTOCOL_SPECIFICATION.md')
VOL01 = VOL('01-transports-framing-and-crypto.md')
VOL10 = VOL('10-canonical-session-and-match-wire-schemas.md')
VOL11 = VOL('11-executable-reference-encode-decode-harness.md')
INVENTORY = VOL('AUDIT-inventory.md')

def main():
    fails = []
    def chk(cond, msg):
        print('  %s %s' % ('OK  ' if cond else 'FAIL', msg))
        if not cond:
            fails.append(msg)

    # ---- A. the model's own identities -----------------------------------
    print('\n[A] arithmetic identities')
    chk(296 + 38 == 334, '296 + 38 == 334 sized S2C bodies')
    chk(334 * 15 + 3950 == 8960, '334 x 15 + 3,950 == 8,960 synthetic .rep bytes')
    # The executed run covered 395 C2S entries under the plain-cell premise as
    # it stood at run time; `9156` was reclassified formula/variant in
    # Pass 105 (cell `20 + msgLen` B), so the census now pins 394 plain +
    # 19 variant. The executed 395 / 729 figures are kept as the run record.
    chk(296 + 38 + 395 == 729, '296 + 38 + 395 == 729 total round-trips (executed run)')

    # ---- B. the census, re-derived from the master tables ----------------
    print('\n[B] master-table re-derivation (Vols 05-07)')
    rows = []
    for f in sorted(glob.glob(VOL('0[567]*.md'))):
        for line in open(f, encoding='utf-8'):
            if not line.startswith('| **`'):
                continue
            m = re.match(r'^\| \*\*`(\d+)`\*\* \|', line)
            if not m:
                continue
            cell = line.rstrip().rsplit('|', 2)[-2].strip().replace('`', '')
            rows.append((int(m.group(1)), cell))
    fixed = zero = var = lenparam = other = 0
    payload_sum = 0
    other_ops = []
    for op, cell in rows:
        m = re.match(r'^(\d+) B$', cell)
        mstring = re.match(r'^(\d+) B \+ NUL-terminated string', cell)
        if m or mstring:
            n = int((m or mstring).group(1))
            if n == 0:
                zero += 1
            else:
                fixed += 1
                payload_sum += n
        elif 'var rows' in cell:
            var += 1
        elif cell.startswith('a3') or cell.startswith('a4'):
            lenparam += 1
        else:
            other += 1
            other_ops.append(op)
    print('       rows=%d distinct=%d fixed=%d zero=%d var=%d lenparam=%d other=%s sum=%d'
          % (len(rows), len({op for op, _ in rows}), fixed, zero, var, lenparam,
             sorted(other_ops), payload_sum))
    chk(len(rows) == 526, 'master-table rows = 526 (got %d)' % len(rows))
    chk(len({op for op, _ in rows}) == 526, 'distinct opcodes = 526')
    chk(fixed == 296, 'nonzero sample widths = 296 (got %d)' % fixed)
    chk(zero == 38, 'header-only = 38 (got %d)' % zero)
    chk(var == 186, 'prefix + var rows = 186 (got %d)' % var)
    chk(lenparam == 4, 'length-parameterised = 4 (got %d)' % lenparam)
    chk(other == 2 and sorted(other_ops) == [6496, 8713],
        'conditional/formula = 6496 and 8713 (got %s)' % sorted(other_ops))
    chk(payload_sum == 3950, 'sum of nonzero sample widths = 3,950 B (got %d)'
        % payload_sum)

    # ---- C. Vol 10 states the census -------------------------------------
    print('\n[C] Vol 10 section 9.2 census table')
    t10 = open(VOL10, encoding='utf-8').read()
    def one(pat, name):
        m = re.search(pat, t10)
        chk(bool(m), '%s present' % name)
        return int(m.group(1)) if m else None
    a = one(r'\| Exact fixed \| `(\d+)` \|', 'Exact fixed = 296')
    b = one(r'\| Fixed prefix \+ variable rows \| `(\d+)` \|', 'Fixed prefix + variable = 186')
    c = one(r'\| Proven header-only \| `(\d+)` \|', 'Proven header-only = 38')
    d = one(r'\| Length-parameterised \| `(\d+)` \|', 'Length-parameterised = 4')
    e = one(r'\| Conditional \| `(\d+)` \|', 'Conditional = 1')
    f = one(r'\| Formula \| `(\d+)` \|', 'Formula = 1')
    tot = one(r'\| \*\*Total\*\* \| \*\*`(\d+)`\*\* \|', 'Total = 526')
    if None not in (a, b, c, d, e, f, tot):
        chk(a + b + c + d + e + f == tot == 526,
            'census classes sum to 526 (%d+%d+%d+%d+%d+%d)' % (a, b, c, d, e, f))
        chk(a + c == 334, 'historical nonzero widths + header-only = 334 synthetic bodies')
    chk('`334` sizes used by the historical framing test' in t10, 'Vol 10 states 334 historical test sizes')
    chk('`3,950` B' in t10, 'Vol 10 states the `3,950` B fixed-payload sum')

    # ---- D. Vol 11 reports the census ------------------------------------
    print('\n[D] Vol 11 harness numbers')
    t11 = open(VOL11, encoding='utf-8').read()
    for req in ('# 296 entries, Vol 10 sec 9.2',
                '| Non-zero opcodes exercised | `296` |',
                '**`296 / 296`**', '**`38 / 38`**', '**`395 / 395`**',
                '`334` sized `S2C` bodies (`296` non-zero + `38` header-only)',
                '| Records written | `334` |',
                '`8,960` B (= `334 × 15` B framing + `3,950` B summed payloads)',
                'The harness serves `334` `S2C` frames',
                '`334` records, `8,960` B'):
        chk(req in t11, 'Vol 11 contains %r' % req)
    for bad in ('# 334 entries', '`334 / 334`', '`334 non-zero',
                '`372` sized', 'Records written | `372`', '`9,530`',
                '`372` records', '`372` `S2C` frames', '`767`', '`730`'):
        chk(bad not in t11, 'Vol 11 does not contain %r' % bad)

    # ---- E. the SPEC front page and Vol-11 row ---------------------------
    print('\n[E] SPEC front page and Vol-11 accounting')
    spec = open(SPEC, encoding='utf-8').read()
    for req in ('across **11 modular volumes**',
                '| `729` opcode round-trips, `0` failures |',
                '`729/729` Executed:**',
                '**`296/296`** fixed, **`38/38`** header-only and **`395/395`**',
                '`334` sized `S2C` bodies', '`8,960` B',
                '(`334` `S2C` frames in the run'):
        chk(req in spec, 'SPEC contains %r' % req)
    for bad in ('across **10 modular volumes**', '`730` opcode', '`767/767`',
                '`334/334`', '`9,530`', '`372` sized',
                '(`372` `S2C` frames'):
        chk(bad not in spec, 'SPEC does not contain %r' % bad)
    n_vol_rows = len(re.findall(r'^\| \*\*Vol\. \d+\*\*', spec, re.M))
    n_files = len(glob.glob(os.path.join(REPO, 'docs', 'protocol', '[0-9][0-9]-*.md')))
    chk(n_vol_rows == 11, 'SPEC volume table lists 11 volumes (got %d)' % n_vol_rows)
    chk(n_files == 11, 'docs/protocol holds 11 numbered volumes (got %d)' % n_files)
    m = re.search(r'across \*\*(\d+) modular volumes\*\*', spec)
    chk(bool(m) and int(m.group(1)) == n_vol_rows == n_files,
        'front-page volume count matches the table and the tree')

    # ---- F. Vol 01 and Vol 10 harness references -------------------------
    print('\n[F] Vol 01 / Vol 10 harness references')
    t01 = open(VOL01, encoding='utf-8').read()
    chk('`729/729` round-trips' in t01, 'Vol 01 cites `729/729` round-trips')
    chk('`767/767`' not in t01 and '`372` `S2C` frames' not in t01,
        'Vol 01 carries no inflated harness frame count')
    chk('`296/296` fixed + `38/38` header-only + `395/395` `C2S`' in t10,
        'Vol 10 confidence table cites the census split')
    chk('`334` synthetic `.rep` records (`8,960` B)' in t10,
        'Vol 10 confidence table cites `334` records / `8,960` B')
    chk('`334/334`' not in t10 and '`372`' not in t10.split('Frame-layer harness')[1].split('\n')[0]
        and '`9,530`' not in t10,
        'Vol 10 confidence table carries no inflated totals')

    # ---- G. the inventory confidence ledger ------------------------------
    print('\n[G] inventory confidence ledger')
    t_inv = open(INVENTORY, encoding='utf-8').read()
    chk('`729/729` harness frames' in t_inv, 'inventory cites `729/729` harness frames')
    chk('`767/767`' not in t_inv, 'inventory carries no `767/767`')

    print()
    if fails:
        print('%d FAILURE(S):' % len(fails))
        for f_ in fails:
            print('  -', f_)
        return 1
    print('harness-accounting: every Vol-11 number re-verified against the census')
    return 0

if __name__ == '__main__':
    sys.exit(main())
