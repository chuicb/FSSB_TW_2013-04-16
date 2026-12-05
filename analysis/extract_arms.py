# -*- coding: utf-8 -*-
"""Switch arms, not case labels.

A `switch` with 282 `case` labels can have 24 arms.  Counting labels inflates
the apparent coverage and hides the shape of the table:

  sub_771450 (CInterfaceLayer_MySpecialTeam)  282 labels -> 24 arms, and one
      arm swallows 239 consecutive ids.  Those 239 ids are NOT handled; they
      share an empty/default body.  Only 22 arms dispatch anywhere.

  sub_A60CD0 (CInterfaceLayer_VSLobby)        214 labels -> 97 arms, largest
      fall-through group 44 ids.

This matters for the server: an id in a big fall-through group behaves exactly
like an unhandled id, so it must not be treated as supported.

    .venv/bin/python analysis/extract_arms.py [--json]
"""
import json
import re
import sys

SRC = 'FreeStyleU_DEVM.exe.c'
CASE = re.compile(r'case\s+(0[xX][0-9A-Fa-f]+|\d+)u?\s*:')


def pc(t):
    return int(t, 16) if t.lower().startswith('0x') else int(t)


def find_def(src, marker):
    pos = 0
    while True:
        i = src.find(marker, pos)
        if i < 0:
            return -1
        j = src.find('\n{', i)
        if 0 <= j - i < 600:
            return i
        pos = i + 1


def body(src, i):
    j = src.find('{', i)
    d = 0
    for k in range(j, len(src)):
        if src[k] == '{':
            d += 1
        elif src[k] == '}':
            d -= 1
            if d == 0:
                return src[i:k + 1]
    return ''


def arms_of(text):
    """Group consecutive case labels that share one arm.

    Two labels share an arm when nothing but whitespace separates them:
    `case 1: case 2: stmt;` is one arm covering {1,2}.

    A function with several `switch` statements must be split first.  Without
    that split, the last label of one switch and the first label of the next
    are separated only by whitespace and get merged into a phantom arm -
    VSLobby has 14 switches in one body, so this mattered.
    """
    groups = []
    # split on `switch (` so labels from different switches never merge
    starts = [m.start() for m in re.finditer(r'\bswitch\s*\(', text)]
    spans = list(zip(starts, starts[1:] + [len(text)]))
    for lo, hi in spans:
        seg = text[lo:hi]
        ms = list(CASE.finditer(seg))
        if not ms:
            continue
        cur = [pc(ms[0].group(1))]
        for a, c in zip(ms, ms[1:]):
            if seg[a.end():c.start()].strip() == '':
                cur.append(pc(c.group(1)))
            else:
                groups.append(cur)
                cur = [pc(c.group(1))]
        groups.append(cur)
    return groups


def arm_is_empty(text, label_match_end):
    """An arm that handles nothing.

    Three shapes count as empty:

      break;            fall out of the switch
      return            leave the function
      return result;    leave with whatever was already there
      goto LABEL_n;     hand off to a shared label - the id was recognised
                        only so that it could be skipped

    The `goto` case matters: `case 0x7D64: case 0x7D66: case 0x7D6A: goto
    LABEL_133;` is three labels with no handler at all, and missing it made
    VSLobby look like it handled 32100/32102/32106 when it does not.
    """
    tail = text[label_match_end:label_match_end + 400]
    stripped = ' '.join(tail.split())
    return (stripped.startswith('break;') or stripped.startswith('return')
            or stripped.startswith('goto '))


def analyse(name, addr):
    src = open(SRC, encoding='utf-8', errors='replace').read()
    i = find_def(src, '//----- (%08X)' % addr)
    if i < 0:
        raise SystemExit('function %08X not found' % addr)
    b = body(src, i)
    proto = ' '.join(src[src.find('\n', i) + 1:src.find('\n{', i)].split())
    groups = arms_of(b)
    labels = sum(len(g) for g in groups)

    # classify each arm: does its body do anything?
    ms = list(CASE.finditer(b))
    idx_by_val = {}
    for m in ms:
        idx_by_val.setdefault(pc(m.group(1)), m)
    empty, active = [], []
    for g in groups:
        last = idx_by_val[g[-1]]
        (empty if arm_is_empty(b, last.end()) else active).append(g)

    return {
        'name': name,
        'addr': '%08X' % addr,
        'proto': proto[-120:],
        'case_labels': labels,
        'arms': len(groups),
        'active_arms': len(active),
        'empty_arms': len(empty),
        'largest_group': max((len(g) for g in groups), default=0),
        'active_ids': sorted(x for g in active for x in g),
        'grouped_ids': sorted(x for g in groups if len(g) > 1 for x in g),
    }


TARGETS = [
    ('CInterfaceLayer_MySpecialTeam', 0x771450),
    ('CInterfaceLayer_VSLobby', 0xA60CD0),
]


def main():
    as_json = '--json' in sys.argv
    out = [analyse(n, a) for n, a in TARGETS]

    if as_json:
        print(json.dumps(out, indent=2))
        return 0

    for r in out:
        print('%s  (%s)' % (r['name'], r['addr']))
        print('  case labels        %4d' % r['case_labels'])
        print('  arms               %4d' % r['arms'])
        print('  arms that dispatch %4d' % r['active_arms'])
        print('  arms that do nothing %2d' % r['empty_arms'])
        print('  largest fall-through %d ids' % r['largest_group'])
        print('  ids with a real handler: %d  %s'
              % (len(r['active_ids']), r['active_ids'][:12]))
        print()

    json.dump(out, open('analysis/switch_arms.json', 'w'), indent=1)
    print('wrote analysis/switch_arms.json')

    bad = 0
    want = {'00771450': (282, 24, 239), '00A60CD0': (214, 97, 44)}
    print()
    for r in out:
        labels, arms, largest = want[r['addr']]
        ok = (r['case_labels'] == labels and r['arms'] == arms
              and r['largest_group'] == largest)
        print('  %s  labels=%d/%d arms=%d/%d largest=%d/%d   %s'
              % (r['addr'], r['case_labels'], labels, r['arms'], arms,
                 r['largest_group'], largest, 'OK' if ok else 'FAIL'))
        if not ok:
            bad += 1
    return 0 if bad == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
