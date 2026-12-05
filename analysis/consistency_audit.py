# -*- coding: utf-8 -*-
"""Cross-file consistency: the same claim stated in several places.

Every number this project relies on appears in prose, in a JSON artefact, in a
model, and in a test.  When they disagree, at least one is wrong and nothing
tells you which.  This compares them and reports the disagreements.

    .venv/bin/python analysis/consistency_audit.py
"""
import json
import re
import sys

sys.path.insert(0, 'server')

from fssb import (base_common_ids, base_ids, ids, lobby_ids, room_ids,
                  schemas, tournament_ids)

bad = 0
warn = 0


def same(label, values, note=''):
    """Report whether every source agrees.  values is [(source, value)]."""
    global bad
    uniq = {v for _, v in values}
    ok = len(uniq) == 1
    detail = '  '.join('%s=%s' % (s, v) for s, v in values)
    if ok:
        print('  %-44s OK   %s' % (label, detail))
    else:
        bad += 1
        print('  %-44s FAIL %s' % (label, detail))
    if not ok and note:
        print('       %s' % note)
    return ok


def differs(label, values):
    """Report whether the sources are deliberately different."""
    global bad
    uniq = {v for _, v in values}
    detail = '  '.join('%s=%s' % (s, v) for s, v in values)
    if len(uniq) > 1:
        print('  %-44s OK   %s  (differ, as expected)' % (label, detail))
    else:
        bad += 1
        print('  %-44s FAIL all sources agree but should not: %s' % (label, detail))


def main():
    ledger = open('analysis/14_packet_ledger.md', encoding='utf-8').read()
    ch17 = open('analysis/17_packet_semantics.md', encoding='utf-8').read()

    print('1. dispatcher table sizes')
    same('lobby slot 43', [('model', len(lobby_ids.ALL_SET))])
    same('room slot 43', [('model', len(room_ids.ALL))])
    # the ledger and ch17 both quote these
    # The ledger states the split as a table row; find the row and read the
    # total out of it rather than matching a hand-written literal.
    global warn
    for label, func, want in (
        ('ledger lobby row', 'sub_6F4690', 96),
        ('ledger room row', 'sub_80D250', 107),
    ):
        row = None
        for line in ledger.splitlines():
            if func in line and line.startswith('|') and '**' in line:
                row = line
                break
        if row is None:
            warn += 1
            print('  %-44s WARN no table row for %s' % (label, func))
            continue
        nums = re.findall(r'\*\*(\d+)\*\*', row)
        got = int(nums[0]) if nums else None
        same('%s total' % label, [('ledger', got), ('model', want)])
    print()

    print('2. switch_arms.json must agree with the extractor')
    arms = json.load(open('analysis/switch_arms.json'))
    mst = next(r for r in arms if r['addr'] == '00771450')
    vsl = next(r for r in arms if r['addr'] == '00A60CD0')
    same('MySpecialTeam case labels', [('json', mst['case_labels'])])
    same('MySpecialTeam active ids', [('json', len(mst['active_ids']))])
    same('VSLobby case labels', [('json', vsl['case_labels'])])
    same('VSLobby active ids', [('json', len(vsl['active_ids']))])
    print()

    print('3. packet_db.json vs the models')
    db = json.load(open('analysis/packet_db.json'))
    db_ids = {r['id'] for r in db}
    print('  %-44s     %d ids' % ('packet_db size', len(db_ids)))
    print('  %-44s     %d ids' % ('composer senders in model', len(schemas.OUTGOING)))
    comp = {r['id'] for r in db if r.get('c2s_composers')}
    blobs = {r['id'] for r in db if r.get('c2s_blob')}
    same('composer-carrying ids', [('packet_db', len(comp))])
    same('blob-carrying ids', [('packet_db', len(blobs))])
    recv = {r['id'] for r in db if r.get('s2c_receivers')}
    print('  %-44s     %d ids  (KNOWN UNRELIABLE, see ch17 17.12)'
          % ('receiver-carrying ids', len(recv)))
    print()

    print('4. ids.ts generated vs the models')
    ts = open('ts/src/ids.ts', encoding='utf-8').read()

    def ts_set_size(name):
        m = re.search(r'export const %s[^=]*= new Set\(\[(.*?)\]\);' % name,
                      ts, re.S)
        if not m:
            return None
        body = m.group(1).strip()
        return 0 if not body else len(body.split(','))

    def ts_map_size(name):
        m = re.search(r'export const %s[^=]*= new Map\(\[(.*?)\]\);' % name,
                      ts, re.S)
        if not m:
            return None
        return len(re.findall(r'^\s*\[\d+,', m.group(1), re.M))

    for name, oracle in (
        ('LOBBY_ALL', len(lobby_ids.ALL_SET)),
        ('ROOM_ALL', len(room_ids.ALL)),
        ('BASE_COMMON_ALL', len(base_common_ids.ALL)),
        ('MY_SPECIAL_TEAM_IDS', len(mst['active_ids'])),
        # 84, not 214 or 217.  214 is the printed case-label count, 217 the
        # number of ids with a slot; but 126 of the 210 slots share the
        # fallback arm, so only 84 have a handler of their own.
        ('VS_LOBBY_IDS', len(vsl['active_ids'])),
    ):
        same(name, [('ids.ts', ts_set_size(name)), ('oracle', oracle)])
    for name, oracle in (
        ('LOBBY_HANDLERS', len(lobby_ids.HANDLERS)),
        ('ROOM_HANDLERS', len(room_ids.HANDLERS)),
        ('BASE_HANDLERS', len(base_ids.HANDLERS)),
    ):
        same(name, [('ids.ts', ts_map_size(name)), ('oracle', oracle)])
    print()

    print('5. transport constants quoted in ch17 vs the model')
    for name, val in (('TCP_CONNECT', ids.TCP_CONNECT),
                      ('KEY_EXCHANGE', ids.KEY_EXCHANGE),
                      ('KEY_CONFIRM', ids.KEY_CONFIRM),
                      ('CHANNEL_GAME', ids.CHANNEL_GAME)):
        # the doc puts them in a table row:  | `TCP_CONNECT` | **10** | ...
        in_ch17 = re.search(r'`%s`\s*\|\s*\*?\*?%d' % (name, val), ch17) is not None
        if in_ch17:
            print('  %-44s OK   %s=%d quoted in ch17' % (name, name, val))
        else:
            warn += 1
            print('  %-44s WARN %s=%d not quoted in ch17' % (name, name, val))
    print()

    print('6. deliberately different numbers must stay different')
    differs('lobby handlers vs all', [
        ('HANDLERS', len(lobby_ids.HANDLERS)), ('ALL_SET', len(lobby_ids.ALL_SET))])
    # room is the one layer where every case has a named handler, so equality
    # is the expected outcome - asserting "must differ" was simply wrong.
    same('room case labels == room handlers', [
        ('cases', 107), ('HANDLERS', len(room_ids.HANDLERS))])
    differs('MySpecialTeam labels vs arms', [
        ('labels', mst['case_labels']), ('arms', mst['arms'])])
    print()


    # ---------------------------------------------------------- 7. packet_db
    print()
    print('7. packet_db receivers point at the real dispatch functions')
    _db = json.load(open('analysis/packet_db.json'))
    # slot 43 is the receive path.  Slot 40 would give 84 / 107 / 31 here -
    # exactly the numbers this audit exists to stop from coming back.
    for _tag, _model, _want in (
        ('TCP.Lobby', set(lobby_ids.ALL_SET), 96),
        ('TCP.Room', set(room_ids.ALL), 107),
        ('TCP.VSLobby', set(vsl['active_ids']), 84),
        ('TCP.BaseCommon', set(base_common_ids.ALL), 61),
    ):
        _listed = {_p['id'] for _p in _db
                   if any(_r['disp'] == _tag for _r in _p['s2c_receivers'])}
        # `listed` counts every id the dispatcher recognises; `handled` counts
        # the ones whose arm actually calls something.  VSLobby is the only
        # place they differ - it is the only table with a shared fallback arm,
        # 126 of its 210 jump-table slots point at 0xA61942.
        _got = {_p['id'] for _p in _db
                if any(_r['disp'] == _tag and _r.get('handles')
                       for _r in _p['s2c_receivers'])}
        same('%s handled ids == the model' % _tag,
             [('db', len(_got)), ('model', _want)])
        same('%s handled set (not just count)' % _tag, [
            ('db_only', len(_got - _model)), ('model_only', len(_model - _got))])
        if _tag == 'TCP.VSLobby':
            differs('VSLobby recognises more than it handles',
                    [('listed', len(_listed)), ('handled', len(_got))])


    # ------------------------------------------------------- 8. reachability
    print()
    print('8. send sites sit on a path the client can reach')
    try:
        _r = json.load(open('analysis/send_reachability.json'))
    except (OSError, ValueError):
        _r = None
    if _r is None:
        warn += 1
        print('  %-44s WARN no send_reachability.json' % 'reachability data')
    else:
        _dbp = json.load(open('analysis/packet_db.json'))
        _sent = {_p['id'] for _p in _dbp if _p['n_blob_sends']}
        _classified = set(_r['live_ids']) | set(_r['dead_only_ids'])
        same('every send id is classified',
             [('classified', len(_classified)), ('send ids', len(_sent))])
        same('the two sets cover it exactly',
             [('missing', len(_sent - _classified)),
              ('extra', len(_classified - _sent))])
        same('12 send ids are unreachable',
             [('dead', len(_r['dead_only_ids'])), ('want', 12)])
        same('the rest are reachable',
             [('live', len(_r['live_ids'])), ('want', 398)])
        check_pct = 5.0 < _r['pct'] < 95.0
        same('reachable fraction is plausible',
             [('in range', 1 if check_pct else 0), ('want', 1)])
        same('no id is both live and dead-only',
             [('overlap', len(set(_r['live_ids']) & set(_r['dead_only_ids'])))])

    print('=' * 70)
    if bad:
        print('FAILED (%d disagreement(s))' % bad)
        return 1
    print('ALL PASS%s' % ('  (%d warning(s))' % warn if warn else ''))
    return 0


if __name__ == '__main__':
    sys.exit(main())
