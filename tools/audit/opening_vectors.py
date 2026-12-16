"""Decode the two sets of constant triples and independently pair the player writes with the 6707 destinations."""

import re
import struct
from typing import NamedTuple

from client import instructions, require, row, table
from creation_ui import csv, witnesses
from opening_probe import census, compact, document, float32, sites

TABLES = {
    'opening-constants': 'object fn firstVA addVA storeVA offset line xyz literals',
    'opening-vectors': 'pair flag11B6A6C offset key0 key1 set937 lookupVA addVA xyz',
    'opening-6707': 'order type start step readVA line P apply',
}
OFFSETS = (840, 888, 852, 900, 864, 912, 876, 924)
L = 0xA0A4D0
P = 0x57F470


class Vector(NamedTuple):
    first: int
    add: int
    write: int
    offset: int
    line: int
    xyz: tuple
    literals: tuple

    @property
    def coords(self):
        return csv(map(compact, self.xyz))


def value(c, load):
    _, op, arg = load
    if op == 'fldz':
        return 0.0, 'fldz'
    m = re.fullmatch(r'dword ptr \[(0x[0-9a-f]+)\]', arg)
    require(op == 'fld' and m, 'expected scalar constant')
    va = int(m[1], 0)
    return float32(c.u32(va)), f'{va:X}'


def triple(c, code, j, player):
    """Only fld[z] → three EBP locals → reg+offset → three stores. Check local and register continuity."""
    add, _, expr = code[j]
    base, field = expr.split(', ')
    k = j - (8 if player else 7)
    if player:
        require(
            code[j - 1][1] == 'mov'
            and re.fullmatch(base + r', dword ptr \[ebp \+ e.x\*4 - 8\]', code[j - 1][2]),
            'P base',
        )
    else:
        require(code[j - 1][1:] == ('mov', f'{base}, dword ptr [ebp - 0x2d0]'), 'L base')
    xyz = []
    labels = []
    for n in range(3):
        x, literal = value(c, code[k + 2 * n])
        xyz.append(x)
        labels.append(literal)
        _, store, tmp = code[k + 2 * n + 1]
        _, op, transfer = code[j + 1 + 2 * n]
        reg, src = transfer.split(', ')
        dest = f'[{base} + {4 * n}]' if n else f'[{base}]'
        require(
            (store, op) == ('fstp', 'mov')
            and tmp == src
            and src.startswith('dword ptr [ebp - ')
            and code[j + 2 + 2 * n][1:] == ('mov', f'dword ptr {dest}, {reg}'),
            f'{add:X} vector member',
        )
    return Vector(code[k][0], add, code[j + 2][0], int(field, 0), 0, tuple(xyz), tuple(labels))


def pe(c, fn):
    code = c.asm(fn)
    for j, (pc, op, a) in enumerate(code):
        if op != 'add' or not re.fullmatch(r'e.x, 0x[0-9a-f]+', a):
            continue
        off = int(a.split(', ')[1], 0)
        if (fn == L and 0xA0A95D <= pc < 0xA0B200 and 368 <= off < 752) or (fn == P and 840 <= off < 936):
            yield triple(c, code, j, fn == P)


def source_l(c):
    for i in range(813169, 813394):
        m = re.fullmatch(r'(v\d+) = \(float \*\)\(v49 \+ (\d+)\);', c.lines[i].strip())
        if not m:
            continue
        coords = []
        for n in range(3):
            name, rhs = c.lines[i - 3 + n].strip().removesuffix(';').split(' = ')
            target = f'{m[1]}[{n}] = {name}' if n else f'*((float *)v49 + {m[2]}) = {rhs}'
            require(c.lines[i + 1 + n].strip() == target + ';', f'L vector component {i}')
            coords.append(float(rhs.removesuffix('f')))
        yield i, 4 * int(m[2]), coords


def source_p(c):
    # Text order begins with case 1; PE starts with i=0. One C branch shares Y,Z across the flag test.
    ptr = {}
    arms = {}
    for i in range(281006, 281328):
        line = c.lines[i].strip()
        if m := re.fullmatch(r'v64\[(\w+)\] = sub_57B2B0\(this, 5 \* (\w+) \+ (\d)\);', line):
            require(m[1] == m[2], 'P group index')
            arms[m[1]] = int(m[3])
        if m := re.fullmatch(r'(v\d+) = \(float \*\)\(v64\[(\w+)\] \+ (\d+)\);', line):
            ptr[m[1]] = arms[m[2]], int(m[3])
        if m := re.fullmatch(r'\*(v\d+) = ([-.\df]+);', line):
            pair, off = ptr[m[1]]
            coords = [float(m[2].removesuffix('f'))]
            for n in (1, 2):
                prefix = f'{m[1]}[{n}] = '
                rhs = next(s.strip() for s in c.lines[i + 1 : i + 22] if s.strip().startswith(prefix))
                coords.append(float(rhs.removeprefix(prefix).rstrip(';f')))
            yield pair, i, off, coords


def compare(v, source):
    line, off, coords = source
    require(
        v.offset == off and struct.pack('<fff', *coords) == struct.pack('<fff', *v.xyz), f'{v.add:X} vs L{line}'
    )
    return v._replace(line=line)


def constants(c):
    logic = [compare(v, src) for v, src in zip(pe(c, L), source_l(c), strict=True)]
    require([v.offset for v in logic] == [*range(560, 752, 12), *range(368, 560, 12)], 'L vectors')
    players = {}
    groups = list(pe(c, P))
    for j, (vec, (pair, *rhs)) in enumerate(zip(groups, sorted(source_p(c)), strict=True)):
        within = j % 12
        expected = OFFSETS[within if within < 4 else within - 4]
        require(j // 12 + 1 == pair and vec.offset == expected, 'P vector order')
        v = compare(vec, rhs)
        for flag in (1, 0) if within >= 8 else (int(within < 4),):
            players[pair, flag, vec.offset] = v
    require(len(groups) == 60 and len(players) == 80, 'P vector writes')
    return {v.offset: v for v in logic}, players


def verify(c, rx, tx):
    census(c, {0xA31A50: (0x989EC3, 0xA25636)})
    expected = {(layer, 0xA31A50, 'i,d,i,f×24') for layer in ('Game', 'GamePractice')}
    require(
        {(layer, reader, s) for n, layer, reader, s in rx if n == 6707} == expected
        and not any(n == 6707 for n, *_ in tx),
        '6707 directions',
    )
    instructions(
        c,
        {
            0x57F491: 'cmp dword ptr [ebp - 0xc], 5',
            0x57F495: 'jge 0x5806d7',
            0x57F49B: 'cmp dword ptr [ebp - 0xc], 0',
            0x57F4B7: 'cmp dword ptr [ebp - 0x10], 2',
            0x57F4C4: 'imul edx, edx, 5',
            0x57F4CA: 'lea ecx, [eax + edx + 1]',
            0x57F4D5: 'call 0x57b2b0',
            0x57F4E4: 'cmp dword ptr [ebp + eax*4 - 8], 0',
            0x57F4F6: 'mov byte ptr [edx + 0x3a8], 1',
            0x57F504: 'mov byte ptr [ecx + 0x3a9], 1',
            0x57F50B: 'cmp dword ptr [0x11b6a6c], 0',
            0x57F512: 'je 0x57f5dd',
            0x57F7BF: 'cmp dword ptr [ebp - 0xc], 1',
            0x57F7DB: 'cmp dword ptr [ebp - 0x14], 2',
            0x57F7F9: 'call 0x57b2b0',
            0x57F81A: 'mov byte ptr [ecx + 0x3a8], 1',
            0x57F821: 'cmp dword ptr [0x11b6a6c], 0',
            0x57F828: 'je 0x57f94b',
            0x57FB85: 'cmp dword ptr [ebp - 0xc], 2',
            0x57FBA1: 'cmp dword ptr [ebp - 0x18], 2',
            0x57FBBF: 'call 0x57b2b0',
            0x57FBE0: 'mov byte ptr [ecx + 0x3a8], 1',
            0x57FBE7: 'cmp dword ptr [0x11b6a6c], 0',
            0x57FBEE: 'je 0x57fd11',
            0x57FF4B: 'cmp dword ptr [ebp - 0xc], 3',
            0x57FF67: 'cmp dword ptr [ebp - 0x1c], 2',
            0x57FF85: 'call 0x57b2b0',
            0x57FFA6: 'mov byte ptr [ecx + 0x3a8], 1',
            0x57FFAD: 'cmp dword ptr [0x11b6a6c], 0',
            0x57FFB4: 'je 0x5800d7',
            0x58032D: 'cmp dword ptr [ebp - 0x20], 2',
            0x58034B: 'call 0x57b2b0',
            0x58036C: 'mov byte ptr [ecx + 0x3a8], 1',
            0x580373: 'cmp dword ptr [0x11b6a6c], 0',
            0x58037A: 'je 0x58049d',
            0xA0A950: 'cmp dword ptr [0x11b6a6c], 0',
            0xA0A957: 'je 0xa0ad1a',
            0xA31A7E: 'call 0xc6f1a0',
            0xA31A98: 'cmp eax, dword ptr [ebp - 8]',
            0xA31A9B: 'jge 0xa31c85',
            0xA31AA8: 'call 0xc6f260',
            0xA31AB4: 'call 0x57b2b0',
            0xA31AC3: 'call 0xc6f1a0',
            0xA31AC8: 'cmp dword ptr [ebp - 4], 0',
            0xA31ACC: 'setg cl',
            0xA31AD2: 'mov byte ptr [edx + 0x3a9], cl',
            0xA31C80: 'jmp 0xa31a8c',
        },
    )
    witnesses(
        c,
        {
            281006: '< 5',
            281018: '+ 936',
            281020: '11B6A6C',
            281273: '936',
            281274: '937',
            281276: '11B6A6C',
            813084: 'CLogicLayer_Game',
            813167: '11B6A6C',
            829889: 'sub_C6F1A0',
            829893: '>= v7',
            829895: 'sub_C6F260',
            829896: 'sub_57B2B0',
            829898: 'v8 > 0',
        },
    )


def incoming(c, record):
    lines = [
        '## 6707 覆蓋的順序不是按位移排序',
        '',
        'Game `A25636`、Practice `989EC3` 都呼 `A31A50`。只見這兩個 [接收點](peer.md)，建構表沒有同號；不推定來源、到達或先後。',
        '先一個 i。若 n≥0 且每筆都查到 P，每人 d 查鍵、i 按 **有號 >0** 寫 P+937，再 24 個 f，這段合計 `4+104n` B。下表是第 i 人 104 B **內**的相對位移。',
        *table('向量序', '列內', 'P+', 'x/y/z 讀點', '行'),
    ]
    for index, typ, off, pc, line, dest, use in [
        (0, 'i', 0, 0xA31A7E, 829889, None, 'n'),
        (1, 'd', 4, 0xA31AA8, 829895, 0, '查鍵'),
        (2, 'i', 8, 0xA31AC3, 829897, 937, '>0'),
    ]:
        record('opening-6707', index, typ, off, 104 if index else 0, f'{pc:X}', line, dest, use)
    code = c.asm(0xA31A50)
    reads = [j for j, (_, op, a) in enumerate(code) if (op, a) == ('call', '0xc6f2c0')]
    require(len(reads) == 24, '6707 float count')
    for i, off in enumerate(OFFSETS):
        pcs = []
        for axis, n in enumerate(reads[3 * i : 3 * i + 3]):
            pc = code[n][0]
            line = 829899 + 3 * i + axis
            field = off + axis * 4
            require(
                code[n - 3][1] == 'add'
                and code[n - 3][2].endswith(f', {field:#x}')
                and f'v3 + {field}' in c.lines[line],
                '6707 destination',
            )
            pcs.append(f'{pc:X}')
            record(
                'opening-6707',
                3 + 3 * i + axis,
                'f',
                12 + 12 * i + axis * 4,
                104,
                pcs[-1],
                line,
                field,
                'xyz'[axis],
            )
        lines.append(row(i, 8 + 12 * i, off, csv(pcs), f'{line - 2}–{line}'))
    lines.extend(
        [
            '',
            '例如第二向量寫 **888**，第三個才寫 **852**。這裡還改 +937；不以 [6026 的兩個鍵](opening-pairs.md) 代入。`opening-6707.start` 從 n 之前算，個人欄再加 104i。',
            '表：`opening-constants`、`opening-vectors`、`opening-6707`。選座標見 [開場站位](opening-formation.md) 和 [6600](opening-full.md)。',
        ]
    )
    return lines


def report(c, rx, tx, record, check):
    verify(c, rx, tx)
    logic, players = constants(c)
    for name, fn, values in [('L', L, logic), ('P', P, players)]:
        for v in sorted(set(values.values())):
            record(
                'opening-constants',
                name,
                f'{fn:X}',
                f'{v.first:X}',
                f'{v.add:X}',
                f'{v.write:X}',
                v.offset,
                v.line,
                v.coords,
                csv(v.literals),
            )
    lookup = sites(c, P, 0x57B2B0)
    require(len(lookup) == 5, '57F470 player lookups')
    first = [
        '## 五個鍵對，每人兩排四組',
        '',
        '`57F470` 用 i=0…4，j=0,1，查鍵 `i+5j+1`，有 P 才寫 P+936=1。只有 i=0 再寫 +937=1，沒有在其餘四臂清 +937。呼叫條件見 [Game.v6](opening-roster.md)。',
        '每欄 x,y,z 為檔內浮點數的短表示。旗是 `11B6A6C`。前四組分兩條路，後四組共用；同一列的兩個人都寫下列全部候選。',
        *table('P 鍵', '旗', '+840', '+888', '+852', '+900'),
    ]
    last = table('P 鍵', '+864', '+912', '+876', '+924')
    for k, pc in enumerate(lookup, 1):
        for flag in (0, 1):
            coords = []
            for off in OFFSETS:
                v = players[k, flag, off]
                coords.append(v.coords)
                record(
                    'opening-vectors',
                    k,
                    flag,
                    off,
                    k,
                    k + 5,
                    1 if k == 1 else None,
                    f'{pc:X}',
                    f'{v.add:X}',
                    v.coords,
                )
            first.append(row(f'{k}/{k + 5}', flag, *coords[:4]))
        last.append(row(f'{k}/{k + 5}', *coords[4:]))
    first.extend(
        [
            *last,
            '',
            '驗證方式：依 PE 的 `fld/fldz → fstp → 三次搬移` 還原值與位移，另從 C 取直接常數。C 先列第二對，L281097 與 L281113 共用 Y、Z；按鍵對重新排回 PE 順序。',
            'P 有 60 組寫點，展開兩旗得 80 個候選；另有 Game 建構段 L 的 32 組。共 276 個座標分量逐一核對單精度位元。相同的位移數值要先分物件。',
        ]
    )
    document('vectors', '球員的八組向量：初值、旗標與 6707', [first, incoming(c, record)], check)
