# -*- coding: utf-8 -*-
"""Regenerate server/fssb/lobby_ids.py.

    python3 analysis/dispatch_table.py 5ECE70
    python3 analysis/dispatch_table.py 6F4690
    python3 analysis/build_lobby_ids.py

`dispatch_table.py` decodes the jump tables; this also folds in the literal
`case 0xNNNNu:` arms that have no jump table (see analysis/09).
"""
import sys

sys.path.insert(0, 'analysis')

import json

from dispatch_table import build_lobby_ids, merge_into

OVERRIDES = 'analysis/handler_overrides.json'


def merge_into_overrides():
    """Fold the hand-verified table into inline_cases before generating."""
    return apply_overrides()


def apply_overrides():
    """Re-apply the hand-verified handlers after a table rebuild.

    `dispatch_table.py` rewrites inline_cases from scratch, which throws away
    anything found by hand.  Those live in handler_overrides.json instead so a
    rebuild cannot lose them.
    """
    try:
        data = json.load(open(OVERRIDES))
    except IOError:
        return 0
    dump = json.load(open('analysis/dispatch_6F4690.json'))
    inline = dump.setdefault('inline_cases', {})
    added = 0
    for key, info in data.items():
        if key.startswith('_'):
            continue
        if key not in inline:
            inline[key] = info['handler']
            added += 1
    json.dump(dump, open('analysis/dispatch_6F4690.json', 'w'),
              indent=1, sort_keys=True)
    return added


def main():
    merge_into('analysis/dispatch_6F4690.json', 'sub_6F4690')
    merge_into('analysis/dispatch_5ECE70.json', 'sub_5ECE70')
    # hand-verified additions come last so they win
    fixed = merge_into_overrides()
    ids = build_lobby_ids()
    print('hand-verified handlers re-applied: %d' % fixed)
    print('6011 present: %s' % (6011 in ids))
    print('6077 present: %s' % (6077 in ids))
    print('6167 present: %s (expected False - one-way)' % (6167 in ids))
    print('7415 present: %s (expected False - one-way)' % (7415 in ids))
    print('3450 present: %s (expected False - one-way)' % (3450 in ids))
    print('3460 present: %s (expected False - one-way)' % (3460 in ids))


if __name__ == '__main__':
    main()
