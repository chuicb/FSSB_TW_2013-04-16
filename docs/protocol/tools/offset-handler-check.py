#!/usr/bin/env python3
"""Locate every non-zero `READ` offset against the bodies of the handlers its section names.

The volumes document handler field offsets (`+0xNN`). Pass 34 asked, for each such
offset, a model-free question: does the value appear in the decompiled bodies of the
handlers the owning section names? (`tools/` did not exist yet; the instrument was
ad-hoc and its 97.0 % figure lived only in AUDIT-pass27.md.) This tool commits that
instrument so the figure is re-checkable, with its scope explicit:

  * Only Volumes 05-07 (S2C) carry non-zero `READ` offset rows. Vols 03/04 (C2S)
    and Vol 08 (P2P) have none.
  * A cited VA is IN SCOPE iff its body contains a wire-reader call
    (`sub_C6F*`), a `Src` cursor, a `payload` pointer, or a raw-address parameter
    dereferenced as `*(_DWORD *)(aN + ...)`. Bare dispatchers with no frame access
    are skipped, but their count is printed.
  * An offset is LOCATED if it appears in an in-scope body as:
      (a) a scaled pointer term  - `a2 + N` (elem = sizeof(*a2), from the
          signature), `(char *)a2 + N` (elem 1), `a3 + N` (same model, second
          buffer), `a4 + N` when a4 is a by-value raw-address param (elem 1),
          `Src + N` (elem 1), `payload + N` (elem 1);
      (b) a value held by the `Src` cursor, computed by walking `Src = ...`
          assignments: `Src = a2;` (cursor 0), `Src = a2 + N` (cursor N*elem),
          `Src = (char *)a2 + N` (cursor N), `Src = (char *)Src + N` /
          `Src = (void *)Src + N` (cursor += N). Runtime-dependent increments
          (`strlen(...)`, `vNN`, second variables) poison the cursor to UNKNOWN;
          a row behind UNKNOWN can still be located by models (a)/(c);
      (c) a bare hex/decimal literal with word boundaries (weakest signal,
          reported separately).
  * Sections whose cited VAs resolve to ZERO in-scope bodies are counted and
    printed; they do not fail the run (the historical instrument had the same
    blind spot and the residual was attributed to multi-schema sections).

Exit 0 only if every non-zero READ offset row parses, the per-volume tested
counts match the pins, and the located totals do not regress below the pinned
floors (Pass 122 measured: `1,834` located incl. the weakest bare-literal hits;
`1,533` by the strong models alone; `15` rows in `10` opcodes remain unlocated). Unlocated rows and zero-body sections are
printed as reported-not-wrong. The bare-literal model is deliberately weakest:
for small offsets (`0x04`, `0x08`, ...) any bare decimal in the body matches.
"""
import re, sys, collections, os

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', '..', '..', 'FreeStyleU_DEVM.exe.c')
REPO = os.path.join(HERE, '..', '..', '..')
VOLS = tuple(os.path.join(REPO, v) for v in (
        'docs/protocol/05-tcp-s2c-opcodes-00010-06299.md',
        'docs/protocol/06-tcp-s2c-opcodes-06300-07999.md',
        'docs/protocol/07-tcp-s2c-opcodes-08000-40003.md'))
# pins: rescount from the shipped tables (731+452+666 = 1,849 non-zero READ
# offset rows; 248+189+546 = 983 zero rows, deliberately uninteresting).
EXPECT_TESTED = {'05': 731, '06': 452, '07': 666}
# floor for located offsets; set at the measured value when Pass 122 lands and
# pinned deliberately like every other pass. Lower it only by re-auditing.
EXPECT_LOCATED_MIN = 1533   # strong models only (excl. bare-literal hits); measured Pass 122
EXPECT_LOCATED_TOTAL_MIN = 1834   # all models incl. weakest literal signal; measured Pass 122
READOFF = re.compile(r'^\| `READ` \| `\+0x([0-9A-Fa-f]+)`', re.M)
HDR = re.compile(r'^###\s+(S2C|C2S|P2P)\s+`(\d+)`', re.M)
VA_HEX = re.compile(r'0x(00[0-9A-Fa-f]{6})\b')
VA_SUB = re.compile(r'\bsub_([0-9A-Fa-f]{6})\b')
READER = re.compile(r'sub_C6F[0-9A-Fa-f]{3}\s*\(')
RAWADDR = re.compile(r'\*\(_DWORD \*\)\(a\d+\s*\+\s*\d+\)')

def load_listing():
    src = open(SRC, encoding='cp936', errors='replace').read()
    markers = [m.start() for m in re.finditer(r'(?m)^//----- \(', src)]
    spans = {}
    for i, m in enumerate(markers):
        va = src[m:m + 21]
        mm = re.match(r'^//----- \(([0-9A-Fa-f]{8})\)', va)
        if mm:
            end = markers[i + 1] if i + 1 < len(markers) else len(src)
            spans[mm.group(1).upper()] = (m, end)
    return src, spans

def elem_size(body, param):
    sig_end = body.find('{')
    sig = body[:sig_end] if sig_end != -1 else body[:400]
    m = re.search(r'([A-Za-z_][\w ]*?)\s*\*+\s*' + param + r'\b', sig)
    if not m:
        m2 = re.search(r'\b(int|float|double|char|__int8|__int16|DWORD|_DWORD|void)\s+' + param + r'\b', sig)
        return 1 if m2 and m2.group(1) in ('int', 'float', 'double', 'DWORD', '_DWORD') else 4
    tok = m.group(1).strip().lstrip('_').upper()
    if tok in ('BYTE', 'CHAR', 'INT8', 'UINT8'): return 1
    if tok in ('WORD', 'SHORT', 'INT16', 'UINT16'): return 2
    return 4

def cursor_positions(body, elem_a2):
    """Values held by `Src`, following order of assignment. UNKNOWN poisons."""
    pos = set()
    cur = None
    for stmt in re.finditer(r'Src\s*=\s*[^;{}]+;', body):
        s = stmt.group(0)
        if re.match(r'Src\s*=\s*\(char\s*\*\)\s*a2\s*;', s) or re.match(r'Src\s*=\s*a2\s*;', s):
            cur = 0; continue
        if re.match(r'Src\s*=\s*\(char\s*\*\)\s*a3\s*;', s) or re.match(r'Src\s*=\s*a3\s*;', s):
            cur = 0; continue
        m = re.match(r'Src\s*=\s*a2\s*\+\s*(\d+)', s)
        if m: cur = int(m.group(1)) * elem_a2; pos.add(cur); continue
        m = re.match(r'Src\s*=\s*a3\s*\+\s*(\d+)', s)
        if m: cur = int(m.group(1)) * elem_size(body, 'a3'); pos.add(cur); continue
        m = re.match(r'Src\s*=\s*\(char\s*\*\)\s*a2\s*\+\s*(\d+)', s)
        if m: cur = int(m.group(1)); pos.add(cur); continue
        m = re.match(r'Src\s*=\s*\(char\s*\*\)\s*a3\s*\+\s*(\d+)', s)
        if m: cur = int(m.group(1)); pos.add(cur); continue
        m = re.match(r'Src\s*=\s*\(char\s*\*\)\s*a2\s*\+\s*(\d+)\s*;', s)
        if m: cur = int(m.group(1)); pos.add(cur); continue
        m = re.match(r'Src\s*=\s*\(char\s*\*\)\s*a3\s*\+\s*(\d+)\s*;', s)
        if m: cur = int(m.group(1)); pos.add(cur); continue
        # STEP-family base: `Src = (char *)vNN + C` where vNN already holds an
        # accumulated position is runtime-dependent -> poison; bare constant only
        m = re.match(r'Src\s*=\s*\(char\s*\*\)\s*v\d+\s*\+\s*\d+\s*;', s)
        if m: cur = None; continue
        m = re.match(r'Src\s*=\s*\((?:char|void)\s*\*\)\s*Src\s*\+\s*\d+', s)
        if m:
            mm = re.search(r'\+\s*(\d+)', s)
            if cur is not None:
                cur += int(mm.group(1)); pos.add(cur)
            continue
        # any other form: runtime-dependent or unknown — poison the cursor
        cur = None
    return pos

def located(body, off, elem_a2):
    """off: integer offset value. True if the body evidences it."""
    # (a) scaled / byte pointer terms
    for m in re.finditer(r'\ba2\s*\+\s*(\d+)', body):
        if int(m.group(1)) * elem_a2 == off: return 'a2', True
    for m in re.finditer(r'\(char\s*\*\)\s*a2\s*\+\s*(\d+)', body):
        if int(m.group(1)) == off: return 'a2-b', True
    elem_a3 = elem_size(body, 'a3')
    for m in re.finditer(r'\ba3\s*\+\s*(\d+)', body):
        if int(m.group(1)) * elem_a3 == off: return 'a3', True
    for m in re.finditer(r'\ba2\[(\d+)\]', body):
        if int(m.group(1)) * elem_a2 == off: return 'a2idx', True
    elem_a3b = elem_size(body, 'a3')
    for m in re.finditer(r'\ba3\[(\d+)\]', body):
        if int(m.group(1)) * elem_a3b == off: return 'a3idx', True
    for m in re.finditer(r'\(char\s*\*\)\s*a3\s*\+\s*(\d+)', body):
        if int(m.group(1)) == off: return 'a3-b', True
    for m in re.finditer(r'\b(?:a4|payload)\s*\+\s*(\d+)', body):
        if int(m.group(1)) == off: return 'raw', True
    for m in re.finditer(r'\b(?:v\d+|this)\s*=\s*\(char\s*\*\)\s*varP\s*\+\s*(\d+)', body):
        if int(m.group(1)) == off: return 'dyn', True
    # STEP/DYN cursor family:  vNN = (char *)vNN + N  — positions accumulate
    for m in cursor_positions(body, elem_a2):
        pass
    for name, off_end in dyn_cursor(body, off):
        return name, True
    for m in re.finditer(r'\bSrc\s*\+\s*(\d+)', body):
        if int(m.group(1)) == off: return 'src', True
    # (b) cursor accumulation
    if off in cursor_positions(body, elem_a2): return 'cursor', True
    # (c) bare literal with boundaries, decimal or hex
    if re.search(r'(?<![\w.])(?:0x%X|%d)u?(?![\w.])' % (off, off), body): return 'literal', True
    return None, False

def dyn_cursor(body, want, max_var=40):
    """Accumulate `vNN = (char *)vNN + N` / `vNN = (char *)a3 + C + N` chains.

    The listing documents runtime-bounded cursors (`(char *)a3 + v203 + 3`). The
    terminal position is runtime-dependent, but every constant *advance* and the
    initial constant are real hex values in the body. We return the set of
    positions reachable by the CONSTANT part only when base is a bare a3/a2 with
    elem 1 and no runtime term; otherwise we conservatively accept the advance
    constant as partial evidence by matching the offset directly against the
    accumulated constant part of the chain.
    """
    # constant-only chains
    cur = {}
    for stmt in re.finditer(r'(v\d+)\s*=\s*[^;{}]+;', body):
        s = stmt.group(0)
        var = stmt.group(1)
        m0 = re.match(re.escape(var) + r'\s*=\s*\(char\s*\*\)\s*(?:a2|a3|payload)\s*\+\s*(\d+)\s*;', s)
        if m0:
            cur[var] = int(m0.group(1)); continue
        m0 = re.match(re.escape(var) + r'\s*=\s*(?:a2|a3)\s*;', s)
        if m0:
            cur[var] = 0; continue
        m0 = re.match(re.escape(var) + r'\s*=\s*\(char\s*\*\)\s*' + re.escape(var) + r'\s*\+\s*(\d+)\s*;', s)
        if m0 and var in cur:
            cur[var] += int(m0.group(1)); continue
        # runtime-dependent: mark position unknown by deleting it
        cur.pop(var, None)
    for v, pos in cur.items():
        if pos == want:
            return [('dynconst', None)]
    return []

def main():
    src, spans = load_listing()
    if not spans:
        print('no function markers found in the listing'); return 2
    fails = []
    total_tested = total_located = 0
    via = collections.Counter()
    unresolved_sections = 0
    zero_body_sections = []
    unlocated_rows = []
    literal_only = 0
    sec_stats = []   # (secname, tested, located)
    for vol in VOLS:
        text = open(vol, encoding='utf-8').read()
        volid = vol.split('/')[-1][:2]
        # split into sections
        marks = list(HDR.finditer(text))
        if not marks:
            print('no sections parsed in', vol); return 2
        tested = located_n = 0
        for i, m in enumerate(marks):
            sec_located = 0
            sec = text[m.start():marks[i + 1].start() if i + 1 < len(marks) else len(text)]
            secname = '%s:%s' % (volid, m.group(2))
            # pass-34 scope: only NON-ZERO READ offsets (the 1,849 figure)
            rows = [int(r.group(1), 16) for r in READOFF.finditer(sec)]
            rows = [o for o in rows if o != 0]
            if not rows:
                continue
            # cited VAs
            vas = []
            for mm in VA_HEX.finditer(sec): vas.append(mm.group(1).upper())
            for mm in VA_SUB.finditer(sec): vas.append('00' + mm.group(1).upper())
            bodies = []
            for va in dict.fromkeys(vas):
                sp = spans.get(va.zfill(8))
                if not sp:
                    continue
                body = src[sp[0]:sp[1]]
                if READER.search(body) or re.search(r'\bSrc\b', body) or \
                   re.search(r'\bpayload\b', body) or RAWADDR.search(body) or \
                   re.search(r'\ba\d+\[\d+\]', body):
                    bodies.append((va, body))
            if not bodies:
                unresolved_sections += 1
                zero_body_sections.append(secname)
                sec_stats.append((secname, len(rows), 0))
                for off in rows:
                    unlocated_rows.append((secname, off))
                tested += len(rows)
                continue
            for off in rows:
                tested += 1
                found = False
                for va, body in bodies:
                    elem = elem_size(body, 'a2')
                    via_tag, ok = located(body, off, elem)
                    if ok:
                        via[via_tag] += 1; found = True; break
                if found:
                    located_n += 1
                    sec_located += 1
                    if via_tag == 'literal':
                        literal_only += 1
                else:
                    unlocated_rows.append((secname, off))
            sec_stats.append((secname, len(rows), sec_located))
        if tested != EXPECT_TESTED[volid]:
            fails.append('%s READ offset rows = %d, pinned %d' % (volid, tested, EXPECT_TESTED[volid]))
        print('vol %s: %d/%d non-zero READ offsets located' % (volid, located_n, tested))
        total_tested += tested; total_located += located_n
    secs_tested = len(sec_stats)
    secs_any = sum(1 for _, t, l in sec_stats if l > 0)
    secs_all = sum(1 for _, t, l in sec_stats if l == t)
    print('\nsections with >=1 non-zero READ offset: %d; with >=1 located: %d; fully located: %d'
          % (secs_tested, secs_any, secs_all))
    print('sections with zero in-scope handler bodies: %d' % unresolved_sections)
    for sec in zero_body_sections:
        print('  zero-body section:', sec)
    print('total: %d non-zero READ offsets tested, %d located (%.1f %%)'
          % (total_tested, total_located, 100.0 * total_located / max(1, total_tested)))
    print('located by model:', dict(via))
    print('located by strong models only (excl. weakest literal signal): %d' % (total_located - literal_only))
    print('\nunlocated rows (reported, not asserted wrong): %d' % len(unlocated_rows))
    by_sec = collections.Counter(s for s, _ in unlocated_rows)
    for sec, n in by_sec.most_common():
        offs = ['0x%02X' % o for s, o in unlocated_rows if s == sec]
        print('  %-14s %2d  %s' % (sec, n, ' '.join(offs)))
    strong = total_located - literal_only
    if strong < EXPECT_LOCATED_MIN:
        print('\n*** strong-model located %d < pinned floor %d ***' % (strong, EXPECT_LOCATED_MIN))
        fails.append('located regression (strong models)')
    if total_located < EXPECT_LOCATED_TOTAL_MIN:
        print('\n*** located %d < pinned floor %d ***' % (total_located, EXPECT_LOCATED_TOTAL_MIN))
        fails.append('located regression')
    print()
    if fails:
        for f in fails: print('FAIL:', f)
        return 1
    print('offset-handler-check: OK')
    return 0

if __name__ == '__main__':
    sys.exit(main())
