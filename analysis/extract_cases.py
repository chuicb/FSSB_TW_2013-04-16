# -*- coding: utf-8 -*-
"""Case labels, hex or decimal, with the dispatch shape they belong to.

The bug this exists to prevent: an earlier extractor matched only
`case 123:` and silently dropped `case 0x5DDu:` - 94 of the 107 room ids are
written in hex by Hex-Rays, so that extractor reported a fraction of the real
table and nobody noticed for three rounds.

    .venv/bin/python analysis/extract_cases.py [--check]
"""
import json
import re
import sys

SRC = 'FreeStyleU_DEVM.exe.c'
CASE = re.compile(r'\bcase\s+(0[xX][0-9A-Fa-f]+|\d+)u?\s*:')


def parse_case(tok):
    return int(tok, 16) if tok.lower().startswith('0x') else int(tok)


def functions(src):
    lines = src.split('\n')
    starts = []
    for i, ln in enumerate(lines):
        m = re.match(r'^//----- \(([0-9A-F]{8})\) ', ln)
        if m:
            starts.append((int(m.group(1), 16), i))
    starts.sort()
    idx = {a: i for i, (a, _) in enumerate(starts)}
    for a, i in starts:
        j = idx[a]
        end = starts[j + 1][1] if j + 1 < len(starts) else len(lines)
        yield a, '\n'.join(lines[i:end])


def main():
    src = open(SRC, encoding='utf-8', errors='replace').read()

    dec = re.compile(r'\bcase\s+(\d+)u?\s*:')
    total_hex = total_dec = 0
    rows = []
    for addr, body in functions(src):
        cases = [parse_case(m.group(1)) for m in CASE.finditer(body)]
        if not cases:
            continue
        n_hex = sum(1 for m in dec.finditer(body) if m.group(1).isdigit())
        hexish = len(cases) - len(dec.findall(body))
        total_hex += hexish
        total_dec += len(dec.findall(body))
        rows.append({'addr': '%08X' % addr, 'cases': sorted(set(cases)),
                     'n': len(set(cases)),
                     'n_hex_form': max(0, hexish)})

    rows.sort(key=lambda r: -r['n'])
    print('functions with case labels: %d' % len(rows))
    print('case labels written in hex  : %d' % total_hex)
    print('case labels written decimal : %d' % total_dec)
    print()
    print('largest tables:')
    for r in rows[:12]:
        cs = r['cases']
        print('  %s  %3d cases  %s..%s  (hex-form %d)'
              % (r['addr'], r['n'], cs[0], cs[-1], r['n_hex_form']))

    json.dump(rows, open('analysis/case_labels.json', 'w'), indent=1)
    print()
    print('wrote analysis/case_labels.json')

    if '--check' in sys.argv:
        # The two dispatch tables the whole ledger rests on.
        #
        #   Room::sub_80D250  -> 107 switch cases, nothing else
        #   Lobby::sub_6F4690 -> 84 switch cases PLUS 12 binary-search
        #                        comparisons (`a2 == N`), so 96 total.
        #
        # An earlier version asserted 96 cases for the lobby and failed,
        # which is what surfaced the split in the first place: the two
        # dispatch shapes are mixed in one function and only their union is
        # the reachable id set.
        bad = 0
        for addr, want_cases, want_eq, want_total in (
            (0x80D250, 107, 0, 107),
            (0x6F4690, 84, 12, 96),
        ):
            row = next((r for r in rows if r['addr'] == '%08X' % addr), None)
            got_cases = row['n'] if row else 0
            body_text = next((b for a, b in functions(src) if a == addr), '')
            eqs = {int(x) for x in re.findall(r'a2 == (\d+)', body_text)}
            total = len(set(row['cases']) | eqs) if row else 0
            ok = (got_cases == want_cases and len(eqs) == want_eq
                  and total == want_total)
            detail = 'cases=%d (want %d)  a2==N=%d (want %d)  union=%d (want %d)' % (
                got_cases, want_cases, len(eqs), want_eq, total, want_total)
            if ok:
                print('  %08X  %s   OK' % (addr, detail))
            else:
                bad += 1
                print('  %08X  %s   FAIL' % (addr, detail))
        return 0 if bad == 0 else 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
