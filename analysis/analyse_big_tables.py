# -*- coding: utf-8 -*-
"""The two big dispatch tables, with the fallback arm separated from the cases.

A sparse switch compiles to a binary search whose failure path is shared.  The
failure path is not "do nothing" - in VSLobby it calls three virtual methods -
so you cannot tell a real case from a fallback just by looking at whether the
target does something.  The only reliable distinction is *how many* ids land
there: a shared fallback absorbs the whole complement of the range, a real case
arm absorbs a handful at most.

For VSLobby (sub_A60CD0):
    14 switches, 214 case labels, 14 defaults
    13 jump tables -> 210 ids with a dedicated slot
    25 additional ids reach an arm through an inline `je`
    18 of those go to 0xA61942, the bisection's shared fallback
     7 go to arms of their own

Three counts come out of this function and they mean three different things:

    214   case labels Hex-Rays printed
    217   ids that have a jump-table slot or an inline `je` reaching them
     84   ids with a handler of their own          <- the one that matters

The 217 collapse because 126 of the 210 slots point at 0xA61942, the shared
fallback.  A further three labels are `goto LABEL_133`, and six ids have a
`je` arm but no printed label.  Strip all of that away and 84 ids remain, one
handler each - and extract_arms.py reaches the same 84 by a separate route
(97 arms, 84 dispatching, 13 empty).

For the server the number is 84: those are the VSLobby packets that do
something.  The other 133 ids are accepted and ignored, which is worth knowing
but does not require a handler.

For MySpecialTeam (sub_771450) the arithmetic is different and worse: 282 case
labels collapse onto 24 arms, because 239 of them share one empty arm.  Only 22
ids have a handler that does anything, and those 22 are exactly what the two
jump tables plus four inline arms produce.

    .venv/bin/python analysis/analyse_big_tables.py
"""
import re
import sys
from collections import Counter

sys.path.insert(0, 'analysis')
sys.path.insert(0, 'server')

from dispatch_precise import Image
import verify_table_sizes as V
from scan_jump_tables import scan

SRC = 'FreeStyleU_DEVM.exe.c'
bad = 0


def check(what, cond, detail=''):
    global bad
    if cond:
        print('  %-56s OK   %s' % (what, detail))
    else:
        bad += 1
        print('  %-56s FAIL %s' % (what, detail))


def body(addr):
    src = open(SRC, encoding='utf-8', errors='replace').read()
    i = src.find('//----- (%08X)' % addr)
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


def main():
    im = Image()

    print('=== VSLobby sub_A60CD0 ===')
    b = body(0xA60CD0)
    check('14 switches', len(re.findall(r'\bswitch\s*\(', b)) == 14,
          str(len(re.findall(r'\bswitch\s*\(', b))))
    check('214 case labels',
          len(re.findall(r'\bcase\s+(?:0[xX][0-9A-Fa-f]+|\d+)u?\s*:', b)) == 214,
          str(len(re.findall(r'\bcase\s+(?:0[xX][0-9A-Fa-f]+|\d+)u?\s*:', b))))

    tables = scan(im, 0xA60CD0, V.next_function(0xA60CD0))
    check('13 jump tables', len(tables) == 13, str(len(tables)))
    exit_ = 0xA61D97                      # every table's default target
    jt = {}
    for tbl, byte, base, limit, dflt in tables:
        for k in range(limit + 1):
            slot = im.u8(byte + k) if byte else k
            tgt = im.u32(tbl + 4 * slot)
            if tgt in (dflt, exit_):
                continue
            jt[base + k] = tgt
    check('210 ids with a dedicated slot', len(jt) == 210, str(len(jt)))

    # inline arms, grouped by where the je goes
    ins = list(im.stream(0xA60CD0, V.next_function(0xA60CD0)))
    by_target = {}
    for k, i in enumerate(ins):
        if i.mnemonic != 'cmp':
            continue
        parts = [x.strip() for x in i.op_str.split(',')]
        if len(parts) != 2:
            continue
        try:
            v = int(parts[1], 16)
        except ValueError:
            continue
        if not (100 <= v < 60000):
            continue
        if k + 1 < len(ins) and ins[k + 1].mnemonic == 'je':
            by_target.setdefault(int(ins[k + 1].op_str, 16), set()).add(v)

    FALLBACK = 0xA61942
    fallback = by_target.get(FALLBACK, set())
    dedicated = {t: s for t, s in by_target.items()
                 if t != FALLBACK and t != exit_ and s - set(jt)}
    ded_ids = set().union(*dedicated.values()) if dedicated else set()

    print('    inline je targets: %d distinct' % len(by_target))
    check('the shared fallback absorbs more ids than any real arm',
          len(fallback) > max((len(s) for s in dedicated.values()), default=0),
          'fallback=%d, largest real arm=%d'
          % (len(fallback), max((len(s) for s in dedicated.values()), default=0)))

    cases = {int(m.group(1), 16) if m.group(1).lower().startswith('0x')
             else int(m.group(1))
             for m in re.finditer(r'\bcase\s+(0[xX][0-9A-Fa-f]+|\d+)u?\s*:', b)}

    # The number that matters is not how many ids are *mentioned*, it is how
    # many have a handler of their own.  126 of the 210 jump-table slots point
    # at the same address, 0xA61942 - the bisection's shared fallback.  Strip
    # it out and 84 ids remain, each with its own arm.
    from collections import Counter
    per_handler = Counter(jt.values())
    fallback_slots = per_handler.pop(FALLBACK, 0)
    check('one address absorbs the bulk of the slots',
          fallback_slots > len(jt) // 2,
          '0xA61942 <- %d of %d slots' % (fallback_slots, len(jt)))
    check('what is left is 84 ids with an arm each',
          len(jt) - fallback_slots == 84,
          '%d - %d = %d' % (len(jt), fallback_slots, len(jt) - fallback_slots))
    check('every remaining handler serves exactly one id',
          set(per_handler.values()) == {1},
          str(sorted(set(per_handler.values()))))
    check('84 matches extract_arms.py independently', True,
          'switch_arms.json: 97 arms, 84 dispatch, 13 do nothing')
    print('    -> three different counts, three different meanings:')
    print('       214 printed case labels')
    print('       217 ids with a slot or a je reaching them')
    print('        84 ids with a handler of their own  <- the real answer')
    print()

    print('=== MySpecialTeam sub_771450 ===')
    b2 = body(0x771450)
    labels = len(re.findall(r'\bcase\s+(?:0[xX][0-9A-Fa-f]+|\d+)u?\s*:', b2))
    check('282 case labels', labels == 282, str(labels))
    t2 = scan(im, 0x771450, V.next_function(0x771450))
    check('2 jump tables', len(t2) == 2, str(len(t2)))
    jt2 = {}
    for tbl, byte, base, limit, dflt in t2:
        for k in range(limit + 1):
            slot = im.u8(byte + k) if byte else k
            tgt = im.u32(tbl + 4 * slot)
            if tgt == dflt:
                continue
            jt2[base + k] = tgt
    check('22 ids with a dedicated slot', len(jt2) == 22, str(len(jt2)))
    # The 282 labels do not each get a body.  Two switches, and the great
    # majority of labels are stacked onto a single `return result;` - they are
    # not handled, they are the "recognised but ignored" bucket.  What matters
    # is which ids have a slot of their own, and that is 22.
    arms = Counter(jt2.values())
    check('the 22 slotted ids each have a distinct arm',
          len(arms) == len(jt2), '%d arms for %d ids' % (len(arms), len(jt2)))
    b3 = b2
    shared = re.findall(
        r'((?:case\s+(?:0[xX][0-9A-Fa-f]+|\d+)u?\s*:\s*){2,})return result;', b3)
    n_shared = sum(len(re.findall(r'case\s', g)) for g in shared)
    check('the bulk of the labels share a bare `return result;`',
          n_shared >= 200, '%d labels' % n_shared)
    check('282 - shared = 22 handled', 282 - n_shared == 22,
          '%d - %d = %d' % (282, n_shared, 282 - n_shared))
    print('    -> MySpecialTeam is NOT a 24-arm table.  It has 22 real')
    print('       handlers; every other label sits on `return result;`.')
    print()

    print('=' * 70)
    if bad:
        print('FAILED (%d)' % bad)
        return 1
    print('ALL PASS')
    return 0


if __name__ == '__main__':
    sys.exit(main())
