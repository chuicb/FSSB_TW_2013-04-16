# -*- coding: utf-8 -*-
"""The TypeScript id table must equal the Python oracle's.

src/ids.ts is generated, but a stale generated file is still stale.  This
compares the transport constants and the handler table against server/fssb.

    .venv/bin/python analysis/verify_ts_ids.py
"""
import re
import sys

sys.path.insert(0, 'server')

from fssb import base_common_ids, base_ids, interfaces, lobby_ids, room_ids

bad = 0


def check(what, cond, detail=''):
    global bad
    if cond:
        print('  %-52s OK   %s' % (what, detail))
    else:
        bad += 1
        print('  %-52s FAIL %s' % (what, detail))


def main():
    import fssb.ids as ids
    src = open('ts/src/ids.ts', encoding='utf-8').read()

    print('transport constants')
    for name in ('TCP_CONNECT', 'KEY_EXCHANGE', 'KEY_CONFIRM', 'CHANNEL_GAME'):
        m = re.search(r'^export const %s = (\d+);' % name, src, re.M)
        want = getattr(ids, name)
        check('ids.ts %s' % name, m is not None, '' if m else 'missing')
        if m:
            check('  value matches ids.py', int(m.group(1)) == want,
                  'ts=%s py=%s' % (m.group(1), want))
    print()

    print('handler tables are present')
    for name in ('BASE_HANDLERS', 'BASE_COMMON_HANDLERS', 'LOBBY_HANDLERS',
                 'ROOM_HANDLERS', 'TOURNAMENT_HANDLERS'):
        ok = re.search(r'export const %s' % name, src) is not None
        check('ids.ts exports %s' % name, ok, '' if ok else 'missing')
    print()

    # count entries in each generated map and compare with the oracle
    def ts_count(name):
        m = re.search(r'export const %s[^=]*= new Map\(\[(.*?)\]\);' % name,
                      src, re.S)
        if m:
            return len(re.findall(r'^\s*\[\d+,', m.group(1), re.M))
        m = re.search(r'export const %s[^=]*= new Set\(\[(.*?)\]\);' % name,
                      src, re.S)
        if m:
            body = m.group(1).strip()
            return 0 if not body else len([x for x in body.split(',') if x.strip()])
        return None

    print('table sizes')
    for ts_name, oracle in (
        ('BASE_HANDLERS', base_ids.HANDLERS),
        ('BASE_COMMON_HANDLERS', base_common_ids.HANDLERS),
        ('LOBBY_HANDLERS', lobby_ids.HANDLERS),
        ('ROOM_HANDLERS', room_ids.HANDLERS),
        ('LOBBY_ALL', lobby_ids.ALL_SET),
        ('ROOM_ALL', room_ids.ALL),
        ('LOBBY_TABLE_ONLY', set(lobby_ids.TABLE_LAYER) - set(lobby_ids.HANDLERS)),
        ('LOBBY_INLINE_ONLY', set(lobby_ids.INLINE_LAYER) - set(lobby_ids.HANDLERS)),
    ):
        got = ts_count(ts_name)
        check('%s size' % ts_name, got == len(oracle),
              'ts=%s py=%d' % (got, len(oracle)))

    print()
    # spot-check that every oracle value appears in the generated file
    missing = []
    for k, v in base_ids.HANDLERS.items():
        if "'%s'" % v not in src and '"%s"' % v not in src:
            missing.append((k, v))
    check('every BASE_IDS value is in ids.ts', not missing, str(missing[:3]))

    print()
    print('%s' % ('ALL PASS' if bad == 0 else 'FAILED (%d)' % bad))
    return 0 if bad == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
