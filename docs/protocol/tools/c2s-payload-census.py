#!/usr/bin/env python3
"""Census-check the C2S §1 master tables against the detail sections they summarize.

Why this exists
---------------
Vol 11 (the executable harness) round-trips exactly the C2S handlers whose
master-table cell is a plain `` `N` B `` — a set it advertised as `395`
entries (`413` total C2S senders), executed `395/395` exact. Nothing verified
that the cell classification it relies on was correct, so Vol 11’s `395` could
not outlive a single edited table row without anyone noticing — and it had not:
Pass 105 found eight §1 cells ([E]) and one subsystem formula ([F]) that
contradicted their own detail sections. The executed `395` is retained as the
historical record of the run (see Vol 11 §3.2); the enforced census is now
`394` plain + `19` formula/variant cells, every literal section-covered.

This tool reads the two §1 master tables (Vol 03/04), classifies every
`Payload Size` cell, and asserts:

   * per-volume header counts (`247` / `166`) and the `413` rows / `413`
     distinct opcodes;
   * `hex == opcode` for every row (the `0x03EC`-style transcription);
   * every master-table opcode has a detail section (`### C2S`) and vice versa;
   * exactly `394` cells state a single numeric length, and exactly `19`
     are formula / variant cells — their opcode set pinned to
     {5001, 5509, 6035, 6143, 6147, 6211, 6310, 6316, 6382, 6440, 6444,
      6450, 7900, 8019, 9302, 9156, 10021, 32107, 32109}
     (`9156` joined the set in Pass 105 when its cell was corrected from
     the `15`/`19` B byte-offset transcription to `20 + msgLen` B — the
     executed Vol-11 run (`395` C2S handlers, `395 / 395`) is retained
     as the historical record; the plain set is now `394`);
   * every one of the `14` ops Vol 11 names is in that set;
   * `2`, `10`, `12` are plain cells with `0` B (the uncoded handshake
     frames — running them through the coder corrupts the session).
   * Vol 11’s worked numbers: the largest plain-length body is
     `2,049` B (`C2S 20002`, cell `0x801`), ⇒ `2,057` B frame;
     `2 == 0x2`, `0x801 = 2,049`.
   * every C2S detail section’s `Payload Length:` line(s) cover the
     master cell’s numbers (a master cell may not promise sizes the
     section cannot back; sections may document more sub-forms);
   * every detail section carries at least one `Payload Length:` line;
   * every formula parenthetical in a master row’s subsystem cell
     appears in its section outside the heading line (modulo the
     `N` ↔ `count`/`peerCount` alias used by the summaries).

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
               6444, 6450, 7900, 8019, 9302, 9156, 10021, 32107, 32109}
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

    print('\n[B] Vol 11 handler premise (Pass 105: 394 plain / 19 variant)')
    plain, variant = [], []
    for op, hx, cell in rows:
        body = cell.split('(')[0].strip()
        m = PLAIN.match(cell)
        (plain if re.fullmatch(r'`\d+` B', body) else variant).append((op, cell, int(m.group(1)) if m else None))
    chk(len(plain) == 394, 'plain `N` B cells = 394 (got %d)' % len(plain))
    chk(len(variant) == 19, 'variant/formula cells = 19 (got %d)' % len(variant))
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

    print('\n[F] subsystem formulas match their sections')
    ROW3 = re.compile(r'^\| \*\*`(\d+)`\*\* \|[^|]*\|([^|]*)\|', re.M)
    sec_pat_f = re.compile(r'^### C2S `(\d+)`(.*?)(?=^### C2S `|\Z)', re.M | re.S)
    sec_body = {}
    for v in VOLS:
        text = open(os.path.join(REPO, v), encoding='utf-8').read()
        for mm in sec_pat_f.finditer(text):
            body = mm.group(2)
            sec_body[int(mm.group(1))] = body.split('\n', 1)[1] if '\n' in body else ''

    def formula_re(f):
        f = f.strip().strip('`')
        f = re.sub(r'\bN\b', '\x00', f)   # `N` is the alias slot for count/peerCount
        f = re.sub(r'\s+', '', f)
        pat = re.escape(f).replace('\x00', '(?:count|peercount|slotcount)')
        return re.compile(pat, re.I)

    formula_fail = []
    n_form = 0
    for v in VOLS:
        text = open(os.path.join(REPO, v), encoding='utf-8').read()
        for m in ROW3.finditer(text):
            op = int(m.group(1))
            subsystem = m.group(2)
            for pm in re.finditer(r'\(([^()]*(?:\+|\*)[^()]*B[^()]*)\)', subsystem):
                cap = pm.group(1)

                def extract_formula(cap):
                    m = re.search(r'`([^`]*(?:\+|\*)[^`]*)`\s*B\s*$', cap)
                    if m:
                        return m.group(1)
                    seg = cap.split(',')[-1]
                    seg = seg.strip().strip('`').strip()
                    seg = re.sub(r'\s*B\s*$', '', seg)
                    return seg.strip('` ').strip()

                f = extract_formula(cap)
                if not re.search(r'\d', f):
                    continue
                n_form += 1
                body = sec_body.get(op, '')
                norm = re.sub(r'[\s`]+', '', body).lower()
                if not formula_re(f).search(norm):
                    formula_fail.append((op, f))
    print('  %d subsystem formula(s) checked' % n_form)
    chk(not formula_fail,
        'subsystem formula(s) present in the section outside the heading (%s)'
        % formula_fail)

    print('\n[E] detail sections cover the master cells')
    mcell = {op: cell for op, _, cell in rows}
    sec_pat = re.compile(r'^### C2S `(\d+)`(.*?)(?=^### C2S `|\Z)', re.M | re.S)
    uncovered = []
    missing = []
    n_sections = 0
    for v in VOLS:
        text = open(os.path.join(REPO, v), encoding='utf-8').read()
        for mm in sec_pat.finditer(text):
            op = int(mm.group(1))
            body = mm.group(2)
            n_sections += 1
            pl = re.findall(r'\*\*Payload Length:\*\*([^\n]*)', body)
            if not pl:
                missing.append(op)
                continue
            blob = re.sub(r'0x[0-9A-Fa-f]+', '', ' '.join(pl))
            sec_nums = set(int(x) for x in re.findall(r'\d+', blob))
            cell = mcell.get(op, '')
            m_clean = re.sub(r'0x[0-9A-Fa-f]+', '', cell)
            # master-cell length tokens are backtick-anchored decimals
            # (`246`, `7 + strLen`); annotation tokens like `cmd=2` or
            # `0` inside `0x..` never anchor a length
            m_nums = set(int(x) for x in re.findall(r'`(\d+)(?![\dA-Za-z])', m_clean))
            if not (m_nums <= sec_nums):
                uncovered.append((op, sorted(m_nums - sec_nums), sorted(m_nums)))
    print('  %d detail sections checked' % n_sections)
    chk(not missing, 'every detail section states a Payload Length (missing %s)' % missing)
    chk(not uncovered,
        'master-cell numbers all present in the section (%s)'
        % [(o, d) for o, d, _ in uncovered])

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
    print('\nC2S §1 census: Vol 03–04 master tables match: 394 plain cells + 19 formula/variant cells, all section-covered.')
    return 0

if __name__ == '__main__':
    sys.exit(main())
