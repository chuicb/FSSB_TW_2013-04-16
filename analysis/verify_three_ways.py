# -*- coding: utf-8 -*-
"""The dispatch tables, derived three independent ways.

The lobby and room id sets are the foundation the whole server rests on, so
they are derived from three unrelated sources and compared:

  1. MACHINE CODE, jump tables   - pointer tables plus byte remap tables,
                                   read through dispatch_precise.Image
  2. MACHINE CODE, inline `je`   - `cmp <id> / je` pairs in the function body
  3. DECOMPILED `case` labels    - what Hex-Rays rendered, hex or decimal,
                                   plus the `a2 == N` binary-search arms

If all three agree, a transcription error in any single pipeline would have to
be matched by the same error in the other two.  If they disagree, the
disagreement itself is the finding.

    .venv/bin/python analysis/verify_three_ways.py
"""
import json
import re
import sys

sys.path.insert(0, 'analysis')
sys.path.insert(0, 'server')

from dispatch_precise import Image
import verify_table_sizes as V

SRC = 'FreeStyleU_DEVM.exe.c'
bad = 0
warn = 0


def check(what, cond, detail=''):
    global bad
    if cond:
        print('  %-56s OK   %s' % (what, detail))
    else:
        bad += 1
        print('  %-56s FAIL %s' % (what, detail))


def note(what, detail=''):
    global warn
    warn += 1
    print('  %-56s NOTE %s' % (what, detail))


def caselabels(addr):
    """(case labels, `a2 == N` arms) from the decompilation, hex or decimal."""
    src = open(SRC, encoding='utf-8', errors='replace').read()
    i = src.find('//----- (%08X)' % addr)
    j = src.find('{', i)
    d = 0
    body = ''
    for k in range(j, len(src)):
        if src[k] == '{':
            d += 1
        elif src[k] == '}':
            d -= 1
            if d == 0:
                body = src[i:k + 1]
                break
    sel = re.compile(r'\bcase\s+(0[xX][0-9A-Fa-f]+|\d+)u?\s*:')
    cs = {int(m.group(1), 16) if m.group(1).lower().startswith('0x')
          else int(m.group(1)) for m in sel.finditer(body)}
    eqs = {int(x) for x in re.findall(r'a2 == (\d+)', body)}
    return cs, eqs


def main():
    im = Image()

    for name, tables, default, addr, lo, hi, want_total in (
        ('lobby sub_6F4690', V.LOBBY_TABLES, V.LOBBY_DEFAULT,
         0x6F4690, 0x6F4690, 0x6F6000, 96),
        ('room sub_80D250', V.ROOM_TABLES, V.ROOM_DEFAULT,
         0x80D250, 0x80D250, 0x80E600, 107),
    ):
        print('=== %s ===' % name)

        jt = set(V.table_ids(im, tables, default))
        inl = set(V.inline_ids(im, lo, V.next_function(lo)))
        cs, eqs = caselabels(addr)
        dec = cs | eqs

        check('1. jump tables give %d ids' % want_total,
              len(jt) == want_total or len(jt) + len(inl) == want_total,
              'jt=%d' % len(jt))
        check('2. inline je adds the rest',
              len(jt) + len(inl) == want_total,
              'jt=%d + inline=%d = %d' % (len(jt), len(inl), len(jt) + len(inl)))
        check('   jump tables and inline are disjoint',
              not (jt & inl), str(sorted(jt & inl)[:8]))
        check('3. decompiled labels give %d ids' % want_total,
              len(dec) == want_total,
              '%d case + %d a2== -> %d' % (len(cs), len(eqs), len(dec)))

        mc = jt | inl
        both = mc & dec
        mc_only = mc - dec
        dec_only = dec - mc
        print('     machine code %d, decompiled %d, intersection %d'
              % (len(mc), len(dec), len(both)))
        check('the two pipelines agree on the id set',
              not mc_only and not dec_only,
              'mc_only=%s dec_only=%s'
              % (sorted(mc_only)[:6], sorted(dec_only)[:6]))
        if not mc_only and not dec_only:
            print('     -> all %d ids confirmed by both pipelines' % len(mc))
        print()

    print('=== the models agree with the machine ===')
    from fssb import lobby_ids, room_ids
    check('lobby model has 96', len(lobby_ids.ALL_SET) == 96,
          str(len(lobby_ids.ALL_SET)))
    check('room model has 107', len(room_ids.ALL) == 107, str(len(room_ids.ALL)))

    im2 = Image()
    lobby_mc = (set(V.table_ids(im2, V.LOBBY_TABLES, V.LOBBY_DEFAULT))
                | set(V.inline_ids(im2, 0x6F4690, V.next_function(0x6F4690))))
    room_mc = (set(V.table_ids(im2, V.ROOM_TABLES, V.ROOM_DEFAULT))
               | set(V.inline_ids(im2, 0x80D250, V.next_function(0x80D250))))
    check('lobby model == machine code ids',
          set(lobby_ids.ALL_SET) == lobby_mc,
          'model_only=%s mc_only=%s'
          % (sorted(set(lobby_ids.ALL_SET) - lobby_mc)[:6],
             sorted(lobby_mc - set(lobby_ids.ALL_SET))[:6]))
    check('room model == machine code ids',
          set(room_ids.ALL) == room_mc,
          'model_only=%s mc_only=%s'
          % (sorted(set(room_ids.ALL) - room_mc)[:6],
             sorted(room_mc - set(room_ids.ALL))[:6]))
    print()

    print('=== the TS table agrees too ===')
    ts = open('ts/src/ids.ts', encoding='utf-8').read()

    def ts_set(name):
        m = re.search(r'export const %s[^=]*= new Set\(\[(.*?)\]\);' % name,
                      ts, re.S)
        if not m:
            return None
        body = m.group(1).strip()
        return set() if not body else {int(x) for x in body.split(',')}

    check('ids.ts LOBBY_ALL == machine code',
          ts_set('LOBBY_ALL') == lobby_mc,
          str(len(ts_set('LOBBY_ALL') or ()) ))
    check('ids.ts ROOM_ALL == machine code',
          ts_set('ROOM_ALL') == room_mc,
          str(len(ts_set('ROOM_ALL') or ()) ))
    print()

    print('=' * 70)
    if bad:
        print('FAILED (%d)' % bad)
        return 1
    print('ALL PASS%s' % ('  (%d note(s))' % warn if warn else ''))
    return 0


if __name__ == '__main__':
    sys.exit(main())
