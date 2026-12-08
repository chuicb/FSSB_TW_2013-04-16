#!/usr/bin/env python3
"""ADV-row convention census for Volumes 03-07 (Pass 112).

Every `| `ADV` | ... |` detail-table row carries one of three semantics,
decided mechanically from the *quoted* assignment's left-hand side (the
rule stated in the "Two `ADV` conventions coexist" note at the top of
Vols 03-07):

  ABS   the row assigns `Src` (the payload byte cursor) with a
        compile-time-constant increment -- `→ +0xNN` is the new absolute
        position of the cursor.
  DYN   the row assigns `Src` but the increment contains a runtime value
        (`strlen(...)`, `vNN`, `Size`, `result`) -- `→ +0xNN` is the
        position implied by the constant tail only; the true position is
        runtime-dependent. These rows are *labelled*, not validated.
  STEP  the row assigns some other variable (`v144`, `Source`, `Srca`,
        ...) -- `→ +0xNN` is the step or the new value of THAT variable,
        i.e. a second cursor is in play; offsets within the same `case`
        arm are relative to that arm's start.

The quote used for LHS detection is the FIRST backtick group in the LAST
non-empty table cell of the row (a trailing parenthetical there may contain
further backticks, e.g. Vol 07 `Src = a2 + 1;` (`a2` is `const void **`,
...)`, and must not win).

Exit 0 only if EVERY ADV row is classifiable, the pinned totals hold, and every
row carries the inline ` **[ABS]**` / ` **[DYN]**` / ` **[STEP]**` marker at the
end of its last cell, matching the class the row was assigned by the classifier
(the markers are part of the volume text since Pass 121, so a reader sees the
class without running this tool). Prints every DYN and STEP row so the
runtime-dependent limit and the second-cursor rows are both visible.
"""
import re, sys, collections

VOLS = ('docs/protocol/03-tcp-c2s-opcodes-00002-07099.md',
        'docs/protocol/04-tcp-c2s-opcodes-07100-40002.md',
        'docs/protocol/05-tcp-s2c-opcodes-00010-06299.md',
        'docs/protocol/06-tcp-s2c-opcodes-06300-07999.md',
        'docs/protocol/07-tcp-s2c-opcodes-08000-40003.md')
# pinned at Pass 112 from the audited tree; any drift fails loudly and must be
# re-audited deliberately (that is the point of the pin).
EXPECT = {'ABS': 4229, 'DYN': 47, 'STEP': 151, 'UNCLASSIFIED': 0, 'TOTAL': 4427}
RUNTIME = re.compile(r'\b(strlen\w*|v\d+|[Ss]ize|result)\b')
ASSIGN = re.compile(r'^\s*([A-Za-z_][A-Za-z0-9_]*)\s*(\+=|-=|\*=|=)\s*(.*)$')
ADV_LABEL = '| `ADV` |'
MARK = re.compile(r'\*\*\[(ABS|DYN|STEP)\]\*\*\s*\|\s*$')

def classify(quote):
    m = ASSIGN.match(quote)
    if not m:
        return 'UNCLASSIFIED', quote
    lhs, rhs = m.group(1), m.group(3)
    if lhs != 'Src':
        return 'STEP', quote
    if RUNTIME.search(rhs):
        return 'DYN', quote
    return 'ABS', quote

def main():
    rows = []  # (file, lineno, tag, quote)
    for path in VOLS:
        for i, line in enumerate(open(path, encoding='utf-8'), 1):
            if not line.startswith(ADV_LABEL):
                continue
            rest = line.split(ADV_LABEL, 1)[1]
            # annotation cell = last non-empty |…|-cell; its FIRST backtick
            # group is the code quote (a trailing parenthetical may contain
            # further backticks, e.g. Vol 07 `Src = a2 + 1;` (`a2` is ...)`).
            cells = [c for c in rest.split('|') if c.strip()]
            m = re.search(r'`([^`]+)`', cells[-1]) if cells else None
            if not m:
                rows.append((path, i, 'UNCLASSIFIED', '<no quote>'))
                continue
            tag, _ = classify(m.group(1))
            mm = MARK.search(line.rstrip('\n'))
            marker = mm.group(1) if mm else None
            if marker != tag:
                rows.append((path, i, 'MARKER_MISMATCH', m.group(1)))
                continue
            rows.append((path, i, tag, m.group(1)))

    by_file = collections.Counter(r[0].split('/')[-1] for r in rows)
    for f, n in sorted(by_file.items()):
        print('%-46s %5d ADV rows' % (f, n))

    counts = collections.Counter(r[2] for r in rows)
    total = len(rows)
    print('\nconvention census: ABS=%d  DYN=%d  STEP=%d  UNCLASSIFIED=%d'
          % (counts['ABS'], counts['DYN'], counts['STEP'], counts['UNCLASSIFIED']))
    print('\nDYN rows (constant-tail advance; position is runtime-dependent):')
    for f, i, tag, q in rows:
        if tag == 'DYN':
            print('  %s:%d  %s' % (f.split('/')[-1], i, q[:95]))
    print('\nSTEP rows (second variable stepped; offsets are arm-relative):')
    for f, i, tag, q in rows:
        if tag == 'STEP':
            print('  %s:%d  %s' % (f.split('/')[-1], i, q[:95]))
    mm = [r for r in rows if r[2] == 'MARKER_MISMATCH']
    for f, i, tag, q in mm:
        print('  MARKER MISMATCH %s:%d  %s' % (f.split('/')[-1], i, q[:80]))
    un = [r for r in rows if r[2] == 'UNCLASSIFIED']
    for f, i, tag, q in un:
        print('  UNCLASSIFIED %s:%d  %s' % (f.split('/')[-1], i, q[:95]))

    ok = True
    for k, want in EXPECT.items():
        got = counts[k] if k != 'TOTAL' else total
        if got != want:
            print('\nFAIL: %s = %d, pinned %d' % (k, got, want))
            ok = False
    print('\ntotal ADV rows classifiable: %d%s' % (total, '' if ok else '  (FAIL)'))
    return 0 if ok else 1

if __name__ == '__main__':
    sys.exit(main())
