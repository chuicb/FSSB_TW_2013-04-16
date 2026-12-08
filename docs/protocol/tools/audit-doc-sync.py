#!/usr/bin/env python3
"""Keep the two historical audit files from silently rot.

`AUDIT-inventory.md` and `AUDIT-pass27.md` are *snapshots*: they record what was
known at the time they were written, and the register is the live document. That
split is fine, but it fails in a specific way -- a snapshot that hard-codes an
upper bound ("defects 17-76 are in the register") becomes false the moment the
register grows, and nothing notices.

Pass 128 found exactly that: the inventory said the register held defects
`17`-`76` while the register had reached `94`.

This tool checks three things:
  [A] the register's live tally is internally consistent with its defect rows
  [B] the inventory's summary cell carries snapshot wording, not a stale range
  [C] the inventory does not claim to be authoritative over the register

Run from anywhere. Exit 0 = the historical files are honest about being historical.
"""

import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
DOCS = os.path.join(REPO, 'docs', 'protocol')
REGISTER = os.path.join(DOCS, 'AUDIT-gap-register.md')
INVENTORY = os.path.join(DOCS, 'AUDIT-inventory.md')
PASS27 = os.path.join(DOCS, 'AUDIT-pass27.md')

fails = []


def chk(ok, msg):
    if not ok:
        fails.append(msg)
    print('  %-4s %s' % ('OK' if ok else 'FAIL', msg))


def main():
    reg = open(REGISTER, encoding='utf-8').read()
    inv = open(INVENTORY, encoding='utf-8').read()

    print('[A] the register is internally consistent')
    m = re.search(r'\*\*Tally: `(\d+)` fixed defects · `(\d+)` open defects · '
                  r'`(\d+)` live doubt · `(\d+)` mutation cases', reg)
    chk(m is not None, 'the register carries a parseable tally line')
    fixed, openn, doubt, cases = (int(x) for x in m.groups())
    # A row may cover several defect numbers (`| 82-84 |`), so sum the spans of
    # the rows the register marks `fixed` rather than counting lines.
    n_fixed = 0
    row_nums = []
    for line in reg.split('\n'):
        mm = re.match(r'^\| (\d+)(?:\u2013(\d+))? \| .* \| (fixed|retracted) \|$', line)
        if not mm:
            continue
        a = int(mm.group(1))
        b = int(mm.group(2)) if mm.group(2) else a
        row_nums.append((a, b))
        if mm.group(3) == 'fixed':
            n_fixed += b - a + 1
    chk(n_fixed == fixed,
        'fixed rows sum to the advertised count (%d vs %d)' % (n_fixed, fixed))
    chk(max(b for _, b in row_nums) >= fixed,
        'the highest defect number (%d) reaches the fixed count (%d)'
        % (max(b for _, b in row_nums), fixed))
    chk(openn == 0, 'the open-defect count is 0 (got %d)' % openn)

    print('\n[B] the inventory does not advertise a stale upper bound')
    cell = [l for l in inv.split('\n')
            if l.startswith('| **Confirmed defects** (fixed) |')]
    chk(len(cell) == 1, 'the summary row exists exactly once')
    cell = cell[0]
    chk('frozen snapshot' in cell,
        'the row calls itself a frozen snapshot')
    chk('not** the current figure' in cell,
        'the row says it is not the current figure')
    # any literal "1x-7x are recorded in the register" style bound must be gone
    stale = re.findall(r'defects `\d+`–`\d+` are recorded', cell)
    chk(not stale,
        'no stale "defects A-B are recorded" bound (found %s)' % stale)
    chk('Defects `17` onward' in cell,
        'the row uses open-ended wording ("17 onward") instead of a range')
    chk('will always rot' in cell,
        'the row records why a hard bound is wrong here')

    print('\n[C] the inventory defers to the register, and its frozen number is real')
    chk('authoritative figure is the register' in cell,
        'the cell names the register as authoritative')
    frozen = re.search(r'\*\*`(\d+)` as of Pass (\d+)\*\*', cell)
    chk(frozen is not None, 'the frozen figure and its pass are both named')
    if frozen:
        chk(int(frozen.group(1)) < fixed,
            'the frozen count (%s) is a past value, below the live count (%d)'
            % (frozen.group(1), fixed))
        chk(int(frozen.group(1)) == 74,
            'the frozen count is still the documented 74 (got %s)' % frozen.group(1))
    cur = re.search(r'currently `(\d+)`', cell)
    chk(cur is not None and int(cur.group(1)) == fixed,
        'the "currently N" note tracks the register tally (%s vs %d)'
        % (cur.group(1) if cur else None, fixed))

    print('\n[D] AUDIT-pass27 stays a dated record, not a live claim')
    p27 = open(PASS27, encoding='utf-8').read()
    chk('Pass 27' in p27, 'it identifies itself as Pass 27')
    chk('Tally:' not in p27, 'it does not carry a live tally line')
    # every address it cites must still exist as a boundary or be annotated
    src = open(os.path.join(REPO, 'FreeStyleU_DEVM.exe.c'),
               encoding='utf-8', errors='replace').read()
    bounds = {m2.group(1) for m2 in re.finditer(r'//----- \(([0-9A-F]{8})\)', src)}
    bad = []
    for mm in re.finditer(r'\bsub_([0-9A-Fa-f]{5,8})(?![0-9A-Fa-f])', p27):
        run = mm.group(1)
        if len(run) < 8 and run[0] not in '0123456789':
            continue
        v = run.upper().zfill(8)
        if v not in bounds and v not in {'00647E80', '00479A20', '00FADE00'}:
            bad.append(v)
    chk(not bad, 'every sub_ address it cites is still a boundary (bad: %s)' % bad[:5])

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
