# -*- coding: utf-8 -*-
"""Re-derive the four dispatch-table sizes and prove they agree with the server
model.

This exists because the third audit round nearly "corrected" the lobby and room
numbers.  Counting only `cmp ... / je` gives 48 for the lobby and 33 for the
room, which looks like the ledger's 96 and 107 are wrong.  They are not: both
functions dispatch most ids through jump tables.  The ledger's numbers are
right, and the linear-scan method is what is wrong.

    lobby  : 48 in jump tables + 48 inline je  = 96   (disjoint)
    room   : 74 in jump tables + 33 inline je  = 107  (disjoint)

Same rule as everywhere else in this project: a `cmp` only counts when a `je`
follows, and a jump table only counts the slots whose target is not the
default arm.  Table gates come from the `sub reg, base / cmp reg, limit`
preamble in front of each indirect jump.

    .venv/bin/python analysis/verify_table_sizes.py
"""
import sys

sys.path.insert(0, 'analysis')
sys.path.insert(0, 'server')

bad = 0


def check(what, cond, detail=''):
    global bad
    if cond:
        print('  %-52s OK   %s' % (what, detail))
    else:
        bad += 1
        print('  %-52s FAIL %s' % (what, detail))


#: (ptr table, byte table or None, base id, last index) - read off the
#: `sub reg,base / cmp reg,limit` preamble before each `jmp [reg*4+ptr]`
LOBBY_TABLES = [
    (0x6F5470, 0x6F54AC, 0x1781, 0xCB),      # 6017..6220
    (0x6F5578, 0x6F55C4, 0x189E, 0x77),
    (0x6F563C, 0x6F5668, 0x1A46, 0xAA),
    (0x6F5714, 0x6F5730, 0x1F42, 0x4F),
]
ROOM_TABLES = [
    (0x80DF98, 0x80DFFC, 0x1785, 0xB2),      # 6021..6200
    (0x80E0B0, 0x80E0E4, 0x18A4, 0x2A),      # 6308..6374
    (0x80E110, 0x80E12C, 0x1A93, 0xDE),      # 6803..7025
    (0x80E20C, None,     0x1BB6, 0x07),      # 7094..7101
    (0x80E22C, 0x80E240, 0x1C85, 0x79),      # 7301..7422
    (0x80E2BC, 0x80E300, 0x1F48, 0x47),      # 8008..8079
    (0x80E348, 0x80E35C, 0x21FD, 0x32),      # 8701..8752
    (0x80E390, None,     0x7D6C, 0x06),      # 32108..32114
]
LOBBY_DEFAULT = 0x6F5469      # the `ja` target after each lobby gate
ROOM_DEFAULT = 0x80DF8F


def table_ids(im, tables, default):
    """ids whose jump-table slot does not point at the default arm."""
    out = {}
    for ptr, byte, base, last in tables:
        for k in range(last + 1):
            if byte:
                slot = im.u8(byte + k)
                tgt = im.u32(ptr + 4 * slot)
            else:
                tgt = im.u32(ptr + 4 * k)
            if tgt == default:
                continue
            out[base + k] = tgt
    return out


def next_function(addr, src='FreeStyleU_DEVM.exe.c'):
    """First `//----- (XXXXXXXX)` after `addr` in the decompilation.

    The function bounds used to be hand-guessed constants (0x6F6000 for lobby,
    0x80F000 for room).  They happened to be clean, but guessing is not a
    method: if a neighbouring function had ever compared the same immediates
    the inline scan would have silently imported foreign ids.  Bounds now come
    from the decompiler's own function listing.
    """
    import re
    txt = open(src, encoding='utf-8', errors='replace').read()
    best = None
    for m in re.finditer(r'//----- \(([0-9A-F]{8})\)', txt):
        a = int(m.group(1), 16)
        if a > addr and (best is None or a < best):
            best = a
    return best

def inline_ids(im, lo, hi):
    """ids from `cmp [ebp-0x10], imm` immediately followed by `je`."""
    ins = list(im.stream(lo, hi))
    out = {}
    for k, i in enumerate(ins):
        if i.mnemonic != 'cmp':
            continue
        parts = i.op_str.split(', ')
        if len(parts) != 2:
            continue
        try:
            v = int(parts[1], 0)
        except ValueError:
            continue
        if not (100 <= v < 60000):
            continue
        if k + 1 < len(ins) and ins[k + 1].mnemonic == 'je':
            out[v] = ins[k + 1].op_str
    return out


def main():
    from dispatch_precise import Image
    im = Image()

    print('=== lobby sub_6F4690 ===')
    lt = table_ids(im, LOBBY_TABLES, LOBBY_DEFAULT)
    li = inline_ids(im, 0x6F4690, next_function(0x6F4690))
    check('48 ids come from jump tables', len(lt) == 48, str(len(lt)))
    check('48 ids come from inline je', len(li) == 48, str(len(li)))
    check('the two sets are disjoint', not (set(lt) & set(li)),
          str(sorted(set(lt) & set(li))))
    check('union is 96', len(set(lt) | set(li)) == 96,
          str(len(set(lt) | set(li))))

    print()
    print('=== room sub_80D250 ===')
    rt = table_ids(im, ROOM_TABLES, ROOM_DEFAULT)
    ri = inline_ids(im, 0x80D250, next_function(0x80D250))
    check('74 ids come from jump tables', len(rt) == 74, str(len(rt)))
    check('33 ids come from inline je', len(ri) == 33, str(len(ri)))
    check('the two sets are disjoint', not (set(rt) & set(ri)),
          str(sorted(set(rt) & set(ri))))
    check('union is 107', len(set(rt) | set(ri)) == 107,
          str(len(set(rt) | set(ri))))

    print()
    print('=== the server model agrees with the machine ===')
    from fssb import lobby_ids, room_ids
    check('lobby_ids.ALL == 96', len(lobby_ids.ALL) == 96,
          str(len(lobby_ids.ALL)))
    check('room_ids.ALL == 107', len(room_ids.ALL) == 107,
          str(len(room_ids.ALL)))
    check('lobby model matches the decoded set',
          set(lobby_ids.ALL) == set(lt) | set(li),
          str(sorted(set(lobby_ids.ALL) ^ (set(lt) | set(li)))[:8]))
    check('room model matches the decoded set',
          set(room_ids.ALL) == set(rt) | set(ri),
          str(sorted(set(room_ids.ALL) ^ (set(rt) | set(ri)))[:8]))

    print()
    print('%s' % ('ALL PASS' if bad == 0 else 'FAILED (%d)' % bad))
    return 0 if bad == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
