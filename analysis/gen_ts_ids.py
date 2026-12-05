# -*- coding: utf-8 -*-
"""Generate ts/src/ids.ts from the Python id tables.

The Python tables are the audited ones (23 test sections pin them), so the TS
port must not be hand-typed - a single transposed digit would produce a server
that silently ignores a packet.  This script writes the file wholesale.

    .venv/bin/python analysis/gen_ts_ids.py
"""
import os
import sys

sys.path.insert(0, 'server')

from fssb import (base_common_ids, base_ids, interfaces, lobby_ids,
                  room_ids, tournament_ids)

OUT = os.path.join('ts', 'src', 'ids.ts')
HEADER = '''/**
 * Packet id tables.  GENERATED - do not edit by hand.
 *
 * Regenerate with:  .venv/bin/python analysis/gen_ts_ids.py
 *
 * Every number here is pinned by the Python test suite (23 sections) and by
 * the disassembly checks in analysis/.  The dispatch structure matters:
 *
 *   layer 1  sub_5ECE70  base_common  38 ids   (inherited by every layer)
 *   layer 2  per layer, vtable slot 43 (+0xAC)
 *              lobby       sub_6F4690   96 ids   (48 jump table + 48 inline)
 *              room        sub_80D250  107 ids   (74 jump table + 33 inline)
 *              tournament  sub_8A9510   30 ids   (4 compares + 64-entry table)
 *   base     sub_5EB290  22 ids, of which 3 forward to interface 76
 *
 * The counter-intuitive part, and the thing most likely to be "fixed" wrongly
 * by someone reading the code: sub_5EB290 looks like it has 66 cases but only
 * 22 are real.  A `cmp` is only a case when a `je` follows it; the rest are
 * binary-search pivots.
 */

'''

def footer():
    """Transport numbers, read from the oracle rather than typed in.

    Earlier this block was a literal and said CHANNEL_GAME = 13.  The real
    value is 32118 (0x7D76), which is why it looks like a typo rather than a
    frame number - and it silently made every framed packet unparseable
    because the dispatcher compared against the wrong constant.
    """
    import fssb.ids as _ids
    return '''
/** Transport-level frame numbers, not packet ids. */
export const TCP_CONNECT = %d;
export const KEY_EXCHANGE = %d;
export const KEY_CONFIRM = %d;
export const CHANNEL_GAME = %d;   // 0x%04X - looks like a bad constant, is not

/** Interface numbers used by the client's vfn[44] switch. */
export const IFACE_LOBBY = 2;
export const IFACE_ROOM = 3;
export const IFACE_USERLIST = 28;
export const IFACE_TOURNAMENT = 76;
''' % (_ids.TCP_CONNECT, _ids.KEY_EXCHANGE, _ids.KEY_CONFIRM,
       _ids.CHANNEL_GAME, _ids.CHANNEL_GAME)


def ts_map(name, mapping, comment):
    lines = [comment, 'export const %s: ReadonlyMap<number, string> = new Map([' % name]
    for k in sorted(mapping):
        lines.append('  [%d, %r],' % (k, mapping[k]))
    lines.append(']);')
    return '\n'.join(lines)


def ts_set(name, values, comment):
    vals = ', '.join(str(v) for v in sorted(values))
    return '%s\nexport const %s: ReadonlySet<number> = new Set([%s]);' % (comment, name, vals)


def main():
    parts = [HEADER]
    parts.append(ts_map('BASE_COMMON_HANDLERS', base_common_ids.HANDLERS,
                        '/** Layer 1: CInterfaceLayer::sub_5ECE70 (base-class common). */'))
    parts.append('')
    parts.append(ts_map('LOBBY_HANDLERS', lobby_ids.HANDLERS,
                        '/** Layer 2, lobby: CInterfaceLayer_Lobby::sub_6F4690. */'))
    parts.append('')
    parts.append(ts_map('ROOM_HANDLERS', room_ids.HANDLERS,
                        '/** Layer 2, room: CInterfaceLayer_Room::sub_80D250. */'))
    parts.append('')
    parts.append(ts_map('TOURNAMENT_HANDLERS', tournament_ids.SERVER_TO_CLIENT,
                        '/** Layer 3: CInterfaceLayer_Tournament::sub_8A9510. */'))
    parts.append('')
    parts.append(ts_map('BASE_HANDLERS', base_ids.HANDLERS,
                        '/** Base records layer: CInterfaceLayer::sub_5EB290 (22 cases). */'))
    parts.append('')
    parts.append(ts_set('BASE_FORWARDED', base_ids.FORWARDED,
                        '/** Of the 22, only these reach interface 76 via sub_5EB9C0. */'))
    parts.append('')
    parts.append(ts_set('TOURNAMENT_REQUESTS', tournament_ids.REQUESTS,
                        '/** Tournament ids the client sends.  None has a handler here. */'))
    parts.append('')
    parts.append(ts_set('TOURNAMENT_DROPPED', tournament_ids.DROPPED,
                        '/** Tournaments ids the dispatcher sends to the do-nothing arm. */'))
    parts.append('')
    parts.append(ts_set('BASE_COMMON_ALL', base_common_ids.ALL,
                        '/** Union of layer-1 ids. */'))
    parts.append('')
    # The *named* handler tables are smaller than the sets the dispatchers can
    # reach: some arms have no symbol in the client, so the model records them
    # positionally.  A server that dispatched only from HANDLERS would silently
    # ignore 8 lobby ids (5202, 6030, 6084, 6420, 6421, 6835, 7112, 8281).
    parts.append(ts_set('LOBBY_ALL', lobby_ids.ALL_SET,
                        '/** Every lobby id the dispatcher can route, named or not. */'))
    parts.append('')
    parts.append(ts_set('ROOM_ALL', room_ids.ALL,
                        '/** Every room id the dispatcher can route. */'))
    parts.append('')
    parts.append(ts_set('LOBBY_TABLE_ONLY', set(lobby_ids.TABLE_LAYER) - set(lobby_ids.HANDLERS),
                        '/** Reached through the jump table but have no handler symbol. */'))
    parts.append('')
    parts.append(ts_set('LOBBY_INLINE_ONLY', set(lobby_ids.INLINE_LAYER) - set(lobby_ids.HANDLERS),
                        '/** Reached through an inline `je`, no handler symbol. */'))
    # --- interfaces discovered in round 5 (analysis/17 section 17.12) ----
    # These are arm-level results: only ids whose arm actually dispatches
    # somewhere are listed.  MySpecialTeam's 282 case labels collapse to 22
    # arms, so a label-count list would be 260 entries of noise.
    import json as _json
    try:
        arms = {r['addr']: r for r in
                _json.load(open('analysis/switch_arms.json'))}
    except (OSError, ValueError):
        arms = {}

    known = (set(lobby_ids.ALL_SET) | set(room_ids.ALL) | set(base_ids.ALL)
             | set(base_common_ids.ALL)
             | set(tournament_ids.SERVER_TO_CLIENT))
    for addr, const, doc in (
        ('00771450', 'MY_SPECIAL_TEAM_IDS',
         '/** MySpecialTeam ids with a real handler (22 of 282 case labels). */'),
        ('00A60CD0', 'VS_LOBBY_IDS',
         '/** VSLobby ids that reach a handler (all 214; 96 were unknown before). */'),
    ):
        r = arms.get(addr)
        if not r:
            parts.append('export const %s: ReadonlySet<number> = new Set();' % const)
            continue
        ids_ = sorted(r['active_ids'])
        parts.append(ts_set(const, set(ids_), doc))
        parts.append('/** Of those, not present in any table before round 5. */')
        parts.append(ts_set(const + '_NEW', set(ids_) - known,
                            '/** %s: %d ids newly discovered. */'
                            % (const, len(set(ids_) - known))))
        parts.append('')
    parts.append(footer())

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', encoding='utf-8') as f:
        f.write('\n'.join(parts))
    n = (len(base_common_ids.HANDLERS) + len(lobby_ids.HANDLERS)
         + len(room_ids.HANDLERS) + len(tournament_ids.SERVER_TO_CLIENT)
         + len(base_ids.HANDLERS))
    print('wrote %s (%d handler entries)' % (OUT, n))


if __name__ == '__main__':
    main()
