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

from dispatch_table import build_lobby_ids, merge_into


def main():
    merge_into('analysis/dispatch_6F4690.json', 'sub_6F4690')
    merge_into('analysis/dispatch_5ECE70.json', 'sub_5ECE70')
    ids = build_lobby_ids()
    print('6011 present: %s' % (6011 in ids))
    print('6077 present: %s' % (6077 in ids))
    print('6167 present: %s (expected False - one-way)' % (6167 in ids))
    print('7415 present: %s (expected False - one-way)' % (7415 in ids))
    print('3450 present: %s (expected False - one-way)' % (3450 in ids))
    print('3460 present: %s (expected False - one-way)' % (3460 in ids))


if __name__ == '__main__':
    main()
