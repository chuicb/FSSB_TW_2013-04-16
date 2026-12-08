#!/usr/bin/env python3
"""Verify vol 07 §8002's transcribed listing lines against the listing.

Every `READ`/`ADV`/`*branch*` row in the two handler schema tables under
`### S2C 8002` quotes a line of decompiler output. This checks each quoted
line actually appears in the listing inside the cited function
(`00649F70`/`00719430` for Schema 1, `00A8B1B0` for Schema 2).

Prints rows whose quoted line was not found inside the cited function.
"""
import re, sys

LIST = 'FreeStyleU_DEVM.exe.c'
DOC = 'docs/protocol/07-tcp-s2c-opcodes-08000-40003.md'
SECT = '### S2C `8002`'
END = '### S2C `8004`'

def body(lines, va):
    start = None
    for i, l in enumerate(lines):
        if l.startswith('//----- (%s)' % va):
            start = i
            break
    if start is None:
        raise SystemExit('function %s not found' % va)
    end = len(lines)
    for j in range(start + 1, len(lines)):
        if lines[j].startswith('//----- ('):
            end = j
            break
    return normalize('\n'.join(lines[start:end]))

def normalize(t):
    t = re.sub(r'/\*.*?\*/', ' ', t)   # doc inserts its own /* .. */ annotations inside quotes
    t = t.replace('\\|', '|')          # doc escapes pipes inside quotes
    t = re.sub(r'\s+', ' ', t)         # listing puts a trailing ` {` on its own line
    return t

def main():
    lines = open(LIST, encoding='utf-8', errors='replace').read().splitlines()
    doc = open(DOC, encoding='utf-8').read()
    i = doc.index(SECT)
    j = doc.index(END, i)
    sec = doc[i:j]

    schema_fns = {'Schema 1': ('00649F70', '00719430'),
                  'Schema 2': ('00A8B1B0',)}
    bodies = {va: body(lines, va) for fns in schema_fns.values() for va in fns}

    cur = None
    bad = []
    total = 0
    for raw in sec.splitlines():
        m = re.match(r'#### Handler (Schema \d)', raw)
        if m:
            cur = m.group(1)
            continue
        m = re.match(r'\| `?(?:READ|ADV|ACTION|SUB_CALL)`? \|[^|]*\| `(.+?)`(?: \*\*\[(?:ABS|DYN|STEP)\]\*\*)? \|', raw) or \
            re.match(r'\| \*branch\* \|[^|]*\| `(.+?)` \|', raw)
        if not m:
            continue
        quote_c = normalize(m.group(1)).rstrip(';').strip()
        if not quote_c:
            continue
        total += 1
        fns = schema_fns.get(cur)
        if fns is None:
            continue
        if not any(quote_c in bodies[va] for va in fns):
            bad.append((cur, quote_c))
    print('quoted rows checked: %d' % total)
    if bad:
        print('NOT FOUND in cited function: %d' % len(bad))
        for cur, q in bad:
            print('  [%s] %s' % (cur, q))
        return 1
    print('all quoted lines are verbatim in the cited function(s)')
    return 0

if __name__ == '__main__':
    sys.exit(main())
