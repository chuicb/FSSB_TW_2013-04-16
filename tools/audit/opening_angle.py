"""Character v79 and v80. Decode outer and compact inner jump tables and match all angle stores to C."""

import math
import re
from itertools import product
from typing import NamedTuple

from client import instructions, require, row, single, table
from creation_ui import csv, witnesses
from opening_probe import compact, document, float32
from opening_vectors import value

TABLES = {
    'opening-angle-map': 'direction entryVA mask jumpTable view792 case targetVA',
    'opening-angle': 'direction branch views predicate pc line literal radians piOver4',
    'opening-turn': 'direction view792 type1384 layout4760 field756 branch writeVA piOver4',
}
JUMP = 0x4D97F0
# Each physical angle assignment has a different index in the decompiler's listing.
GROUPS = ((1, 3), (2, 4), (5, 6), (8, 9, 10, 11, 12), (7,))
ORDER = ((2, 0, 1), (6, 5, 3, 4), (8, 7), (11, 9, 10), ())
RULES = (
    'K!=0 V=1',
    'K!=0 V!=1',
    'K=0',
    'C!=0 K!=0 V=1',
    'C!=0 K!=0 V!=1',
    'C!=0 K=0',
    'C=0',
    'C!=0',
    'C=0',
    'C!=0 V!=0',
    'C!=0 V=0',
    'C=0',
)


class Write(NamedTuple):
    pc: int
    line: int
    literal: str
    radians: float
    units: int


def branch(view, kind, layout, side):
    if view in (1, 3):
        return 2 if not layout else int(side != 1)
    if view in (2, 4):
        return 3 + branch(1, kind, layout, side) if kind else 6
    if view in (5, 6):
        return 7 if kind else 8
    if view in (8, 9, 10, 11, 12):
        return (9 if side else 10) if kind else 11
    return None


def units(radians):
    result = round(radians * 4 / math.pi)
    require(result in range(8) and single(result * math.pi / 4) == radians, 'turn angle')
    return result


def parse(c, d, record, *, slot=79):
    """Within one of the eight outer entries, sort addresses only AFTER following the jump table."""
    # v79 uses an output argument. v80 uses the same switches but writes to this+1064.
    if slot == 79:
        fn, jump, first, prefix = 0x4D8360, JUMP, 202809, 'opening'
        field, base, dest = r'\*a4', 'ebp + 0x10', ''
    else:
        require(slot == 80, 'turn slot')
        fn, jump, first, prefix = 0x4D9910, 0x4DB0B4, 203402, 'step'
        field, base, dest = r'\(this \+ 1064\)', 'ebp - 0x168', r' \+ 0x428'
    code = c.asm(fn)
    start = c.u32(jump + 4 * (d - 3))
    i = next(i for i, (pc, _, _) in enumerate(code) if pc == start)
    arms = code[i : i + 12]
    require(
        arms[2][2].endswith('[eax + 0x318]')
        and arms[5][1:] == ('sub', 'edx, 1')
        and arms[7][2].endswith(', 0xb')
        and arms[8][1] == 'ja',
        'view selector',
    )
    end = int(arms[8][2], 0)
    m = re.fullmatch(r'ecx, byte ptr \[eax \+ (0x\w+)\]', arms[10][2])
    t = re.fullmatch(r'dword ptr \[ecx\*4 \+ (0x\w+)\]', arms[11][2])
    require(m and t and arms[10][1] == 'movzx' and arms[11][1] == 'jmp', 'compact switch')
    mask, table_va = int(m[1], 0), int(t[1], 0)
    blocks = [c.u32(table_va + 4 * k) for k in range(5)]
    require(blocks[4] == end and len(set(blocks)) == 5 and min(blocks) == code[i + 12][0], f'view entries {d}')
    for group, views in enumerate(GROUPS):
        for v in views:
            require(c.u32(mask + v - 1) & 255 == group, f'{d}/{v} case')
            record(
                f'{prefix}-angle-map',
                d,
                f'{start:X}',
                f'{mask:X}',
                f'{table_va:X}',
                v,
                group,
                f'{blocks[group]:X}',
            )
    line = first + 71 * (d - 3)
    witnesses(
        c,
        {
            line: f'case {d}:',
            line + 1: '792',
            line + 6: '4760',
            line + 9: '756) == 1',
            line + 21: '1384',
            line + 24: '4760',
            line + 27: '756) == 1',
            line + 44: '1384',
            line + 54: '1384',
            line + 57: '756) != 0',
        },
    )
    store_pattern = re.compile(field + r' = ([0-9.]+)f?;')
    c_stores = [
        (n, single(float(hit[1]))) for n in range(line, line + 71) if (hit := store_pattern.search(c.lines[n]))
    ]
    require(len(c_stores) == 12, f'{d}: C angles')
    writes = {}
    for group, begin in enumerate(blocks[:4]):
        stop = min(pc for pc in blocks if pc > begin)
        region = [ins for ins in code if begin <= ins[0] < stop]
        tests = [op for _, op, _ in region if op.startswith('j') and op != 'jmp']
        require(
            tuple(tests) == (('jne', 'jne'), ('jne', 'jne', 'jne'), ('jne',), ('jne', 'je'))[group],
            f'{begin:X} guard order',
        )
        for field, count in ((0x568, int(group != 0)), (0x1298, int(group < 2)), (0x2F4, int(group != 2))):
            require(sum(f'+ {field:#x}]' in z for _, _, z in region) == count, f'{begin:X} {field}')
        found = []
        for j, (pc, op, z) in enumerate(region):
            match = re.fullmatch(rf'dword ptr \[(e.x){dest}\]', z)
            if op == 'fstp' and match:
                require(
                    j >= 2 and region[j - 2][1:] == ('mov', match[1] + f', dword ptr [{base}]'),
                    f'v{slot} angle destination',
                )
                found.append((pc, *value(c, region[j - 1])))
        for (pc, x, literal), k in zip(found, ORDER[group], strict=True):
            n, expected = c_stores[k]
            require(x == expected, f'{pc:X} vs L{n}')
            writes[k] = Write(pc, n, literal, x, units(x))
            record(
                f'{prefix}-angle',
                d,
                k,
                csv(GROUPS[group]),
                RULES[k],
                f'{pc:X}',
                n,
                literal,
                compact(x),
                units(x),
            )
    require(set(writes) == set(range(12)), f'12 physical v{slot} leaves')
    return writes


def verify(c):
    require(float32(c.u32(0x107E6F4)) == -1, 'rotation source')
    instructions(
        c,
        {
            0x510274: 'cmp dword ptr [ebp + 8], 0',
            0x510278: 'je 0x510508',
            0x51027E: 'lea eax, [ebp - 0x20]',
            0x510282: 'mov ecx, dword ptr [ebp + 8]',
            0x510286: 'lea edx, [ebp - 0x40]',
            0x510298: 'mov eax, dword ptr [edx + 0x13c]',
            0x51029E: 'call eax',
            0x5102A3: 'call 0x487d60',
            0x4D83A2: 'mov edx, dword ptr [ebp + 0xc]',
            0x4D83B1: 'sub eax, 3',
            0x4D83BA: 'cmp dword ptr [ebp - 0x16c], 7',
            0x4D83C1: 'ja 0x4d97a9',
            0x4D83CD: 'jmp dword ptr [ecx*4 + 0x4d97f0]',
            0x4D83DA: 'mov eax, dword ptr [edx + 0x5cc]',
            0x4D83E0: 'mov ecx, dword ptr [eax + 0x318]',
            0x4D83F2: 'sub edx, 1',
            0x4D83FB: 'cmp dword ptr [ebp - 0x170], 0xb',
            0x4D840E: 'movzx ecx, byte ptr [eax + 0x4d9824]',
            0x4D8415: 'jmp dword ptr [ecx*4 + 0x4d9810]',
            0x4D8422: 'cmp dword ptr [edx + 0x568], 0',
            0x4D8469: 'mov ecx, dword ptr [eax + 0x1298]',
            0x4D84AA: 'mov dl, byte ptr [ecx + 0x2f4]',
            0x4D84B7: 'cmp eax, 1',
            0x4D8531: 'mov ecx, dword ptr [eax + 0x1298]',
            0x4D8572: 'mov dl, byte ptr [ecx + 0x2f4]',
            0x4D857F: 'cmp eax, 1',
            0x4D85F7: 'mov cl, byte ptr [eax + 0x2f4]',
            0x4D8604: 'test edx, edx',
            0x4D8606: 'je 0x4d8615',
            0x4D97A9: 'mov edx, dword ptr [ebp + 0x10]',
            0x4D97AD: 'fld dword ptr [edx]',
            0x4D97BC: 'call 0xb3bac0',
            0xB3BAD3: 'fldz',
            0xB3BAD8: 'fldz',
            0xB3BADD: 'fld dword ptr [0x107e6f4]',
            0xB3BAE6: 'fldz',
            0xB3BAEC: 'fld dword ptr [ebp + 0xc]',
            0xB3BAF6: 'call 0xb1a320',
            0xB3BB07: 'call 0xb1a31a',
            0xB3BB24: 'fstp dword ptr [ecx]',
            0xB3BB2C: 'fstp dword ptr [edx + 4]',
            0xB3BB35: 'fstp dword ptr [eax + 8]',
        },
    )
    witnesses(
        c,
        {
            225714: '316',
            225715: '487D60',
            202807: 'a3',
            203381: 'B3BAC0',
            954415: '-1.0',
            954417: 'D3DXMatrixRotationY',
            954418: 'D3DXVec4Transform',
        },
    )


def report(c, record, check):
    verify(c)
    stores = {n: parse(c, n, record) for n in range(3, 11)}
    lines = [
        '## 方向 7 不是視角 7',
        '',
        '`51029E` 用 C.v79。`4D8360` 以 [v83 或餘數](opening-toss.md) 得到的方向碼減 3 查 `4D97F0`，再以 **L+792** 減 1 查各自的小表。下表是八組各 12 次寫角度；同一欄對同一組分支。',
        'C 表 C+1384，V 是系統 v14 所得物件的 +756 byte。K=I+4760。v 表 L+792，可從 [v12 的八個分支](opening-player.md) 回查其中一些寫點。數值為 **π/4 的倍數**，欄 3…10 是方向碼。',
        *table('支', 'v', '條件', *range(3, 11)),
    ]
    for k, rule in enumerate(RULES):
        group = next(g for g, order in enumerate(ORDER) if k in order)
        lines.append(row(k, csv(GROUPS[group]), rule, *(w[k].units for w in stores.values())))
    lines.extend(
        [
            '',
            'PE 的方向 9 分支實體排在 7 前面，不能跟 C 的 7、8、9 排序直接配。每組再解 12 個 byte 及五個位址，依分支配 `fstp` 和 C 的 `*a4`。',
            'L+792=7 在各小表都選第 4 號出口，跟超出 1…12 一樣沒有在這裡找到給角度指標的寫入。**不是 0 度**。方向等於 0 則 `510278` 已經走另一條路。',
        ]
    )
    outputs = [
        '## 同方向換一個條件',
        '',
        '下表看方向碼 3、7。取 V=2 是為了區分「恰為 1」和「非零」，不假定實際能取到 2。',
        *table('方向', 'v', 'C', 'K', 'V', '支', '寫點', '角度單位'),
    ]
    examples = (
        (1, 0, 0, 0),
        (1, 0, 1, 1),
        (1, 0, 1, 2),
        (2, 0, 1, 1),
        (5, 1, 1, 1),
        (8, 1, 1, 2),
        (7, 0, 1, 1),
    )
    for d, (view, kind, layout, side) in product(stores, product(range(1, 13), range(2), range(2), range(3))):
        k = branch(view, kind, layout, side)
        w = stores[d].get(k)
        rec = (d, view, kind, layout, side, k, f'{w.pc:X}' if w else None, w.units if w else None)
        record('opening-turn', *rec)
        if d in (3, 7) and rec[1:5] in examples:
            outputs.append(row(*[x if x is not None else '—' for x in rec]))
    outputs.extend(
        [
            '',
            '`B3BAC0` 取 `(0,0,−1,0)`，呼 Y 軸旋轉和向量轉換，再由 `5102A3 → 487D60` 正規化。這裡只列進入轉換的**單精度參數**，不把名義上的直角直接換成分量恰等於 0。',
            '下一步是 [按輸出符號挑選 17 組子碼](opening-tip.md)。`opening-angle-map` 每列一個小表值，`opening-angle` 每列一個寫點，`opening-turn` 是給定條件的回查；支號按每個方向的 C 賦值次序編，資料中以方向和支號合查。',
        ]
    )
    document('angle', 'v79：八個方向如何按視角換角度', [lines, outputs], check)
