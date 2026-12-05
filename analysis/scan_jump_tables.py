# -*- coding: utf-8 -*-
"""Find every jump table in a function from the machine code, not from a
hand-written list.

The reason this exists: sub_5ECE70 has three jump tables that nobody had
noticed, and the hand-written "which tables does this function have" list in
verify_table_sizes.py is exactly the kind of thing that goes stale.  This
scanner derives the same information from the instruction stream.

The shape it looks for, which is what MSVC emits for a switch on a sparse
range:

    cmp   <id>, <lo>            ; or an explicit range test elsewhere
    sub   reg, <base>
    cmp   reg, <limit>
    ja    <default>
    movzx eax, byte ptr [reg + <bytes>]     ; optional remap
    jmp   dword ptr [eax*4 + <table>]

A function with no such shape has no jump-table cases, and its id set must
come entirely from inline `cmp/je` arms.

    .venv/bin/python analysis/scan_jump_tables.py
"""
import sys

sys.path.insert(0, 'analysis')
sys.path.insert(0, 'server')

from dispatch_precise import Image
import verify_table_sizes as V

bad = 0


def check(what, cond, detail=''):
    global bad
    if cond:
        print('  %-56s OK   %s' % (what, detail))
    else:
        bad += 1
        print('  %-56s FAIL %s' % (what, detail))


def scan(im, lo, hi):
    """(ptr_table, byte_table_or_None, base, limit, default) per jump table."""
    ins = list(im.stream(lo, hi))
    by_addr = {i.address: k for k, i in enumerate(ins)}
    found = []
    for k, i in enumerate(ins):
        if not (i.mnemonic == 'jmp' and '*' in i.op_str and '[' in i.op_str):
            continue
        # jmp dword ptr [eax*4 + 0x6f5470]
        try:
            tbl = int(i.op_str.split('+')[-1].strip().rstrip(']'), 16)
        except ValueError:
            continue
        # walk backwards for `cmp reg, limit` then `sub reg, base`
        base = limit = None
        default = None
        for j in range(k - 1, max(-1, k - 12), -1):
            s = ins[j]
            if s.mnemonic == 'ja' and default is None:
                try:
                    default = int(s.op_str, 16)
                except ValueError:
                    pass
            if s.mnemonic == 'cmp' and limit is None:
                parts = [p.strip() for p in s.op_str.split(',')]
                if len(parts) == 2:
                    try:
                        limit = int(parts[1], 16)
                    except ValueError:
                        pass
            if s.mnemonic == 'sub' and base is None:
                parts = [p.strip() for p in s.op_str.split(',')]
                if len(parts) == 2:
                    try:
                        base = int(parts[1], 16)
                    except ValueError:
                        pass
            if base is not None and limit is not None and default is not None:
                break
        # optional byte remap: movzx eax, byte ptr [edx + 0x6f54ac] just before
        byte = None
        for j in range(max(0, k - 3), k):
            s = ins[j]
            if s.mnemonic == 'movzx' and 'byte ptr' in s.op_str and '+' in s.op_str:
                try:
                    byte = int(s.op_str.split('+')[-1].strip().rstrip(']'), 16)
                except ValueError:
                    pass
        if base is not None and limit is not None and default is not None:
            found.append((tbl, byte, base, limit, default))
    return found


def ids_from(im, tables):
    out = {}
    for tbl, byte, base, limit, default in tables:
        for k in range(limit + 1):
            slot = im.u8(byte + k) if byte else k
            tgt = im.u32(tbl + 4 * slot)
            if tgt == default:
                continue
            # a slot that lands on a bare `ret` returns without doing anything
            ins = im.insn(tgt)
            if ins and ins.mnemonic == 'mov' and 'esp' in ins.op_str:
                continue
            out[base + k] = tgt
    return out


def main():
    im = Image()

    for name, func, tables_const, want_tables in (
        ('lobby sub_6F4690', 0x6F4690, V.LOBBY_TABLES, 4),
        ('room sub_80D250', 0x80D250, V.ROOM_TABLES, 8),
        ('base sub_5ECE70', 0x5ECE70,
         [(0x5ED760, 0x5ED780, 5032, 0xAD, 0x5ED759),
          (0x5ED830, 0x5ED848, 6758, 0x8F, 0x5ED759),
          (0x5ED8D8, 0x5ED908, 8302, 0xF9, 0x5ED759)], 3),
    ):
        print('=== %s ===' % name)
        found = scan(im, func, V.next_function(func))
        check('jump tables found by scanning', len(found) == want_tables,
              str(len(found)))
        mine = {(t[0], t[2]) for t in found}
        theirs = {(t[0], t[2]) for t in tables_const}
        check('the scan found the same tables as the hand list',
              mine == theirs,
              'scan_only=%s list_only=%s'
              % (sorted(mine - theirs), sorted(theirs - mine)))

        a = ids_from(im, found)
        b = ids_from(im, [t if len(t) == 5 else (t[0], t[1], t[2], t[3],
                                                {'LOBBY': V.LOBBY_DEFAULT,
                                                 'ROOM': V.ROOM_DEFAULT}
                                                .get('LOBBY' if 'lobby' in name
                                                     else 'ROOM'))
                         for t in tables_const])
        check('scan-derived ids == list-derived ids', set(a) == set(b),
              'scan=%d list=%d' % (len(a), len(b)))
        print()

    # The two big tables.  Both DO have jump tables - the earlier assumption
    # that they were "pure cmp/je" was wrong, and this scan is what found it.
    for name, func, want_tables, want_slots in (
        ('MySpecialTeam sub_771450', 0x771450, 2, 22),
        ('VSLobby sub_A60CD0', 0xA60CD0, 13, 210),
    ):
        print('=== %s ===' % name)
        found = scan(im, func, V.next_function(func))
        check('jump tables found', len(found) == want_tables,
              '%d (want %d)' % (len(found), want_tables))
        ids = ids_from(im, found)
        check('ids with a dedicated slot', len(ids) == want_slots,
              '%d (want %d)' % (len(ids), want_slots))
        print()

    print('=' * 70)
    if bad:
        print('FAILED (%d)' % bad)
        return 1
    print('ALL PASS')
    return 0


if __name__ == '__main__':
    sys.exit(main())
