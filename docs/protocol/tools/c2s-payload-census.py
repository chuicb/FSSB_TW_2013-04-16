#!/usr/bin/env python3
"""Census-check the C2S §1 master tables against Vol 11's 395-handler premise.

Why this exists
---------------
Vol 11 (the executable harness) round-trips exactly the C2S handlers whose
master-table cell is a plain `` `N` B `` — a set it advertises as `395`
entries (`413` total C2S senders), executed `395/395` exact. Nothing verified
that the cell classification it relies on is correct, so the `395` could not
outlive a single edited table row without anyone noticing.

This tool reads the two §1 master tables (Vol 03/04), classifies every
`Payload Size` cell, and asserts:

   * per-volume header counts (`247` / `166`) and the `413` rows / `413`
     distinct opcodes;
   * `hex == opcode` for every row (the `0x03EC`-style transcription);
   * every master-table opcode has a detail section (`### C2S`) and vice versa;
   * exactly `395` cells state a single numeric length, and exactly `18`
     are formula / variant cells — their opcode set pinned to
     {5001, 5509, 6035, 6143, 6147, 6211, 6310, 6316, 6382, 6440, 6444,
      6450, 7900, 8019, 9302, 10021, 32107, 32109};
   * every one of the `18` ops Vol 11 names is in that set;
   * `2`, `10`, `12` are plain cells with `0` B (the uncoded handshake
     frames — running them through the coder corrupts the session).
   * Vol 11’s worked numbers: the largest plain-length body is
     `2,049` B (`C2S 20002`, cell `0x801`), ⇒ `2,057` B frame;
     `2 == 0x2`, `0x801 = 2,049`.

Exit 0 only if every check holds.
"""
import re, sys, os
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
VOLS = ['docs/protocol/03-tcp-c2s-opcodes-00002-07099.md',
        'docs/protocol/04-tcp-c2s-opcodes-07100-40002.md']
VOL11 = 'docs/protocol/11-executable-reference-encode-decode-harness.md'
ROW = re.compile(r'^\| \*\*`(\d+)`\*\* \|')
HEADING = re.compile(r'^### C2S `(\d+)`', re.M)
PLAIN = re.compile(r'^`(\d+)` B')
VARIANT_SET = {5001, 5509, 6035, 6143, 6147, 6211, 6310, 6316, 6382, 6440,
               6444, 6450, 7900, 8019, 9302, 10021, 32107, 32109}
VOL11_NAMED = {5001, 5509, 6035, 6143, 6147, 6211, 6310, 6382, 7900, 8019,
               9302, 10021, 32107, 32109}

def master_table(path):
    s = open(os.path.join(REPO, path), encoding='utf-8').read()
    m = re.search(r'^## 1\. Master Opcode Summary Table\n(.*?)(?=^## |\Z)', s, re.S | re.M)
    if not m:
        raise SystemExit('no §1 master table in %s' % path)
    hdr = next(l for l in m.group(1).splitlines() if l.startswith('| Opcode'))
    hi = [c.strip() for c in hdr.split('|')]
    pi = next(i for i, c in enumerate(hi) if c.lower().startswith('payload'))
    hxi = next(i for i, c in enumerate(hi) if c.lower().startswith('hex'))
    rows = []
    for line in m.group(1).splitlines():
        rm = ROW.match(line)
        if not rm: continue
        parts = [c.strip() for c in line.rstrip().split('|')]
        rows.append((int(rm.group(1)), parts[hxi], parts[pi]))
    return s, rows

def main():
    fails = []
    def chk(cond, msg):
        print('  %s %s' % ('OK  ' if cond else 'FAIL', msg))
        if not cond: fails.append(msg)

    rows = []
    for v in VOLS:
        s, rs = master_table(v)
        m = re.search(r'Opcodes in this Volume[^`]*`(\d+)` wire opcodes', s)
        declared = int(m.group(1)) if m else None
        print('  %-58s %4d rows (header says %s)' % (v.split('/')[-1], len(rs), declared))
        chk(declared == len(rs),
            '%s header count matches its table (%s vs %d)' % (v.split('/')[-1][:2], declared, len(rs)))
        rows += rs

    print('\n[A] census identity')
    chk(len(rows) == 413, 'master-table rows = 413 (got %d)' % len(rows))
    ops = [r[0] for r in rows]
    chk(len(set(ops)) == 413, 'distinct opcodes = 413 (got %d)' % len(set(ops)))
    hex_ok = all(int(hx.strip('`'), 16) == op for op, hx, _ in rows)
    chk(hex_ok, 'hex == opcode for every row')
    detail = []
    for v in VOLS:
        detail += [int(x) for x in HEADING.findall(open(os.path.join(REPO, v), encoding='utf-8').read())]
    chk(len(detail) == 413, 'detail C2S headings = 413 (got %d)' % len(detail))
    chk(sorted(detail) == sorted(ops), 'detail opcode set equals the master-table opcode set')

    print('\n[B] Vol 11 395-handler premise')
    plain, variant = [], []
    for op, hx, cell in rows:
        body = cell.split('(')[0].strip()
        m = PLAIN.match(cell)
        (plain if re.fullmatch(r'`\d+` B', body) else variant).append((op, cell, int(m.group(1)) if m else None))
    chk(len(plain) == 395, 'plain `N` B cells = 395 (got %d)' % len(plain))
    chk(len(variant) == 18, 'variant/formula cells = 18 (got %d)' % len(variant))
    vset = {op for op, _, _ in variant}
    chk(vset == VARIANT_SET, 'variant opcode set matches (got %s)' % sorted(vset ^ VARIANT_SET))
    chk(VOL11_NAMED <= vset, 'every op Vol 11 names is a variant-cell op')
    zero_by_op = {op: n for op, _, n in plain if op in (2, 10, 12)}
    chk(zero_by_op == {2: 0, 10: 0, 12: 0},
        '2/10/12 are plain 0 B cells (got %s)' % zero_by_op)

    print('\n[C] Vol 11 names this set')
    v11 = open(os.path.join(REPO, VOL11), encoding='utf-8').read()
    missing = sorted(str(o) for o in VOL11_NAMED if str(o) not in v11)
    chk(not missing, 'Vol 11 names all `%d` excluded senders verbatim' % len(VOL11_NAMED))
    chk('395 / 395' in v11.replace('`', '').replace('*', ''), 'Vol 11 still advertises 395/395')

    print('\n[D] Vol 11 worked numbers')
    sizes = {op: n for op, _, n in plain}
    largest = max(sizes.values())
    biggest = sorted(op for op, n in sizes.items() if n == largest)
    chk(largest == 2049, 'largest plain-length body = 2049 B (got %d)' % largest)
    chk(biggest == [20002], 'largest op is C2S 20002 (got %s)' % biggest)
    c20002 = next(c for op, _, c in rows if op == 20002)
    chk('0x801' in c20002, 'C2S 20002 cell documents 0x801 (got %s)' % c20002)
    chk(largest + 8 == 2057, 'C2S 20002 frame = 2049 + 8 = 2057 B')
    v11txt = open(os.path.join(REPO, VOL11), encoding='utf-8').read()
    chk('2,049' in v11txt and '2,057' in v11txt and '8,960' in v11txt,
        'Vol 11 carries the 2,049 / 2,057 / 8,960 figures it is checked against')

    if fails:
        print('\n%d FAILURE(S):' % len(fails))
        for f in fails: print('  -', f)
        return 1
    print('\nC2S §1 census: Vol 03–04 master tables match Vol 11’s 395-handler premise exactly.')
    return 0

if __name__ == '__main__':
    sys.exit(main())
