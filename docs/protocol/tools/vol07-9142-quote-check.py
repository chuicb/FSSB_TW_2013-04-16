#!/usr/bin/env python3
"""Verify vol 07 §9142's transcribed listing lines against the listing.

Every `READ`/`ADV`/`*branch*` row in the S2C 9142 table quotes decompiler
output. This checks:

  * every quoted line actually appears in the listing inside one of the
    cited functions (`00A71950`, `00913140`, `00913210`, `00912E70`,
    `0043E550`), after normalising the listing's trailing-`{`-on-next-line
    convention, inline `/* .. */` annotations and `\\|` pipe escapes;
  * the multiset of quoted `case X:` labels under `0043E550` equals the
    multiset of case labels in its body exactly.

Prints rows whose quoted line was not found, or label multiset mismatch.
Exit 0 only if everything matches.
"""
import re, sys, collections

LIST = 'FreeStyleU_DEVM.exe.c'
DOC = 'docs/protocol/07-tcp-s2c-opcodes-08000-40003.md'
SECT = '### S2C `9142`'
SECTION_FNS = ('00A71950', '00913140', '00913210', '00912E70', '0043E550')
LABEL_FN = '0043E550'   # the nested a2/a3 switch tower

def normalize(t):
    t = re.sub(r'/\*.*?\*/', ' ', t)   # doc inserts its own /* .. */ annotations inside quotes
    t = t.replace('\\|', '|')          # doc escapes pipes inside quotes
    t = re.sub(r'\s+', ' ', t)         # listing puts a trailing ` {` on its own line
    return t

def bodies(lines):
    marks = [(int(m.group(1), 16), i)
             for i, l in enumerate(lines)
             if (m := re.match(r'^//----- \(([0-9A-F]{8})\)', l))]
    out = {}
    for k, (va, i) in enumerate(marks):
        end = marks[k + 1][1] if k + 1 < len(marks) else len(lines)
        out['%08X' % va] = normalize('\n'.join(lines[i:end]))
    return out

def main():
    lines = open(LIST, encoding='utf-8', errors='replace').read().splitlines()
    doc = open(DOC, encoding='utf-8').read()
    i = doc.index(SECT)
    j = doc.find('\n### ', i + 1)
    if j == -1:
        j = len(doc)
    sec = doc[i:j]

    fns = bodies(lines)
    missing = [va for va in SECTION_FNS if va not in fns]
    if missing:
        print('FAIL: cited functions not found in listing: %s' % missing)
        return 1

    # 1) every quoted line appears verbatim in a cited function
    rows = []
    for raw in sec.splitlines():
        m = re.match(r'\| `?(?:READ|ADV|ACTION|SUB_CALL)`? \|[^|]*\| `(.+?)`(?: \*\*\[(?:ABS|DYN|STEP)\]\*\*)? \|', raw) or \
            re.match(r'\| \*branch\* \|[^|]*\| `(.+?)` \|', raw)
        if not m:
            continue
        q = normalize(m.group(1)).rstrip(';').strip()
        if q:
            rows.append(q)
    bad = [q for q in rows
           if not any(q in fns[va] for va in SECTION_FNS)]
    print('quoted rows checked : %d' % len(rows))
    for q in bad:
        print('  NOT FOUND: %s' % q[:120])

    # 2) quoted case-label multiset == case-label multiset in LABEL_FN
    doc_cases = collections.Counter(
        normalize(m).strip()
        for m in re.findall(r'`(case [^`]+?)`', sec))
    body_cases = collections.Counter(
        re.findall(r'\b(case (?:\'.\'|\d+|0x[0-9A-Fa-f]+|[A-Za-z_]\w*)\s*:)', fns[LABEL_FN]))
    # normalize(cut) collapsed spaces; the body regex kept 'case X:' with single spaces.
    print('quoted case labels  : %d' % sum(doc_cases.values()))
    print('body case labels    : %d' % sum(body_cases.values()))
    dc = collections.Counter(v.replace(' ', '') for v in doc_cases.elements())
    bc = collections.Counter(v.replace(' ', '') for v in body_cases.elements())
    if dc != bc:
        print('  multiset mismatch:')
        for k, v in sorted((dc - bc).items()):
            print('   doc-only: %s x%d' % (k, v))
        for k, v in sorted((bc - dc).items()):
            print('   body-only: %s x%d' % (k, v))
        ok = False
    else:
        print('  multiset match: %d labels' % sum(dc.values()))
        ok = len(bad) == 0
    if bad or not ok:
        return 1
    print('all quoted lines are verbatim in the cited function(s)')
    return 0

if __name__ == '__main__':
    sys.exit(main())
