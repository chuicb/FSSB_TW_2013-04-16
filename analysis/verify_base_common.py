# -*- coding: utf-8 -*-
"""sub_5ECE70, layer one of the dispatch: 61 ids, derived and bounded.

This function is the trap that the whole "count the cmp immediates" method
falls into.  It has three jump tables which index 568 values between them
(174 + 144 + 250), but 545 of those map to the same target - 0x5ED759,
`mov esp, ebp / pop ebp / ret 0xc` - which is also where `ja 0x5ed759` goes.
Those 545 are not handled; they leave the function untouched, exactly like an
unmatched id.

Counting them as ids is how you get 606, and 606 is wrong.  Counting only the
inline `cmp/je` pairs is how you get 38, and 38 is also wrong - it misses the
23 ids that the jump tables genuinely route to a handler.

The truth is 38 + 23 = 61, and 61 is what the decompiled case labels say too.

    .venv/bin/python analysis/verify_base_common.py
"""
import re
import sys

sys.path.insert(0, 'analysis')
sys.path.insert(0, 'server')

from dispatch_precise import Image
import verify_table_sizes as V
from fssb import base_common_ids

FUNC = 0x5ECE70
EMPTY_EXIT = 0x5ED759           # shared "do nothing" target
# (pointer table, byte remap table, first id, last index)
TABLES = (
    (0x5ED760, 0x5ED780, 5032, 0xAD),
    (0x5ED830, 0x5ED848, 6758, 0x8F),
    (0x5ED8D8, 0x5ED908, 8302, 0xF9),
)

bad = 0


def check(what, cond, detail=''):
    global bad
    if cond:
        print('  %-58s OK   %s' % (what, detail))
    else:
        bad += 1
        print('  %-58s FAIL %s' % (what, detail))


def main():
    im = Image()

    print('=== the shared exit target really does nothing ===')
    ins = []
    p = EMPTY_EXIT
    for _ in range(3):          # three instructions; a nop may follow, ignore it
        i = im.insn(p)
        ins.append((i.mnemonic, i.op_str))
        p = i.address + i.size
    check('0x5ED759 is mov esp,ebp / pop ebp / ret',
          [m for m, _ in ins] == ['mov', 'pop', 'ret'],
          ' / '.join('%s %s' % x for x in ins))
    check('it returns without touching the payload',
          ins[1][0] == 'pop' and ins[2][1] == '0xc', str(ins[2]))

    print()
    print('=== jump tables: 565 indices, only some reach a handler ===')
    reached = {}
    indexed = 0
    for tbl, btab, base, span in TABLES:
        for k in range(span + 1):
            indexed += 1
            slot = im.u8(btab + k)
            tgt = im.u32(tbl + 4 * slot)
            if tgt != EMPTY_EXIT:
                reached[base + k] = tgt
    # 0xAD+1 = 174, 0x8F+1 = 144, 0xF9+1 = 250 -> 568, not 565.  I had
    # written 565 by adding the spans instead of span+1.
    check('indices across the three tables', indexed == 568, str(indexed))
    check('indices that reach a real handler', len(reached) == 23,
          str(len(reached)))
    check('the rest fall straight out', indexed - len(reached) == 545,
          '%d' % (indexed - len(reached)))

    print()
    print('=== 38 inline + 23 jump-table = 61 ===')
    inline = set(V.inline_ids(im, FUNC, V.next_function(FUNC)))
    check('inline cmp/je arms', len(inline) == 38, str(len(inline)))
    check('inline and jump-table ids do not overlap',
          not (inline & set(reached)), str(sorted(inline & set(reached))))
    union = inline | set(reached)
    check('union', len(union) == 61, str(len(union)))

    print()
    print('=== the decompiler agrees, id for id ===')
    src = open('FreeStyleU_DEVM.exe.c', encoding='utf-8', errors='replace').read()
    i0 = src.find('//----- (005ECE70)')
    j0 = src.find('{', i0)
    depth = 0
    body = ''
    for k in range(j0, len(src)):
        if src[k] == '{':
            depth += 1
        elif src[k] == '}':
            depth -= 1
            if depth == 0:
                body = src[i0:k + 1]
                break
    dec = {int(m.group(1), 16) if m.group(1).lower().startswith('0x')
           else int(m.group(1))
           for m in re.finditer(r'\bcase\s+(0[xX][0-9A-Fa-f]+|\d+)u?\s*:', body)}
    dec |= {int(m.group(1)) for m in re.finditer(r'a2 == (\d+)', body)}
    check('decompiled case labels', len(dec) == 61, str(len(dec)))
    check('machine code == decompiled',
          union == dec,
          'mc_only=%s dec_only=%s'
          % (sorted(union - dec), sorted(dec - union)))

    print()
    print('=== the model matches all of the above ===')
    model = set(base_common_ids.ALL)
    check('base_common_ids.ALL', len(model) == 61, str(len(model)))
    check('model == machine code', model == union,
          'model_only=%s mc_only=%s'
          % (sorted(model - union), sorted(union - model)))
    check('every id has a named handler',
          all(base_common_ids.HANDLERS[v].startswith('sub_')
              for v in model),
          str(sum(1 for v in model
                  if base_common_ids.HANDLERS[v].startswith('sub_'))))

    print()
    print('=' * 70)
    if bad:
        print('FAILED (%d)' % bad)
        return 1
    print('ALL PASS')
    return 0


if __name__ == '__main__':
    sys.exit(main())
