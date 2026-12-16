"""The script rectangle is ordered maxZ,maxX,minZ,minX. Verify corner and single-axis stores."""

from itertools import product
from typing import NamedTuple

from client import instructions, require, row, single, table
from creation_ui import witnesses
from opening_probe import compact, slot, string
from passing_probe import CHAR, hx, slots
from passing_ranges import FILE, neighbor
from step_probe import document
from step_spatial import fmt, vec

TABLES = {
    'step-rect': 'index component key file value parseVA storeVA offset L',
    'step-bounds': 'index x z edgeX edgeZ writeX writeZ outX outZ',
}
STORES = (0x47EE33, 0x47EE46, 0x47EE59, 0x47EE6C)
# (sideX, sideZ): (store X, store Z)
WRITES = {
    (1, 1): (0x486DB9, 0x486DAD),
    (1, -1): (0x486DF4, 0x486E00),
    (-1, -1): (0x486E47, 0x486E3B),
    (-1, 1): (0x486E8E, 0x486E82),
    (0, 1): (None, 0x486EB4),
    (1, 0): (0x486ED7, None),
    (0, -1): (None, 0x486EFA),
    (-1, 0): (0x486F1D, None),
    (0, 0): (None, None),
}


class Rect(NamedTuple):
    high_z: float
    high_x: float
    low_z: float
    low_x: float


def index(k):
    return int(k not in (1, 2))


def clamp(rect, point):
    x, y, z = vec(point)
    return max(rect.low_x, min(rect.high_x, x)), y, max(rect.low_z, min(rect.high_z, z))


def sides(r, x, z):
    return int(x > r.high_x) - int(x < r.low_x), int(z > r.high_z) - int(z < r.low_z)


def rectangles(sc):
    root = sc.game_config[FILE]
    values = tuple(Rect(*map(single, item.text.split())) for item in root.findall('court_size/rect/pos'))
    require(
        values == (Rect(7.5, single(9.8), -7.5, single(-9.8)), Rect(7.5, 12, -7.5, 1)), 'LogicEdit rectangles'
    )
    return values


def verify(c):
    slot(c, 'Game', 1, 0xA0C6D0)
    slot(c, 'Game', 13, 0xA0B870)
    slots(c, CHAR, {59: 0x483E70})
    require(
        string(c, 0x47EB6D, True) == './root/court_size/rect'
        and string(c, 0x47ECCF, True) == './pos'
        and string(c, 0x47EE0E) == '%f %f %f %f',
        'pos columns',
    )
    instructions(
        c,
        {
            0xA0C892: 'add ecx, 0x8c',
            0xA0C898: 'call 0x47e030',
            0x47E03A: 'call 0x47e0b0',
            0x47ECB2: 'call 0x47f630',
            0x47ECD4: 'call 0x47ef40',
            0x47EE1C: 'call 0xfe0eaa',
            0x47EE27: 'shl edx, 4',
            0x47EE33: 'fstp dword ptr [eax + edx + 0x34]',
            0x47EE3A: 'shl ecx, 4',
            0x47EE46: 'fstp dword ptr [edx + ecx + 0x38]',
            0x47EE4D: 'shl eax, 4',
            0x47EE59: 'fstp dword ptr [ecx + eax + 0x3c]',
            0x47EE60: 'shl edx, 4',
            0x47EE6C: 'fstp dword ptr [eax + edx + 0x40]',
            0xA0BF54: 'add ecx, 0x8c',
            0xA0BF7F: 'mov edx, dword ptr [ecx + 0x28]',
            0xA0BF8A: 'mov eax, dword ptr [edx + 0xec]',
            0xA0BF90: 'call eax',
            0x483EA3: 'mov dword ptr [eax + 0x5d4], ecx',
            0xA0BFE8: 'mov edx, dword ptr [ecx + 0x1298]',
            0xA0BFF4: 'cmp dword ptr [ebp - 0x104], 1',
            0xA0BFFB: 'je 0xa0c041',
            0xA0C028: 'mov edx, dword ptr [ecx + 0x1298]',
            0xA0C034: 'cmp dword ptr [ebp - 0x10c], 2',
            0xA0C03B: 'jne 0xa0c148',
            0xA0C053: 'mov dword ptr [edx + 0x76c], 0',
            0xA0C15A: 'mov dword ptr [eax + 0x76c], 1',
            0x486131: 'mov eax, dword ptr [edx + 0x76c]',
            0x48613E: 'call 0x486d40',
            0x486D56: 'mov ecx, dword ptr [eax + 0x5d4]',
            0x486D5F: 'shl edx, 4',
            0x486D62: 'lea eax, [ecx + edx + 0x34]',
            0x486D66: 'mov ecx, dword ptr [eax]',
            0x486D6B: 'mov edx, dword ptr [eax + 4]',
            0x486D71: 'mov ecx, dword ptr [eax + 8]',
            0x486D77: 'mov edx, dword ptr [eax + 0xc]',
        },
    )
    instructions(
        c,
        {
            0x486D80: 'fld dword ptr [eax + 0x4c4]',
            0x486D86: 'fld dword ptr [ebp - 0x14]',
            0x486D8D: 'test ah, 5',
            0x486D90: 'jp 0x486dc4',
            0x486D95: 'fld dword ptr [ecx + 0x4bc]',
            0x486D9B: 'fld dword ptr [ebp - 0x10]',
            0x486DA2: 'test ah, 5',
            0x486DA5: 'jp 0x486dc4',
            0x486DAD: 'fstp dword ptr [edx + 0x4c4]',
            0x486DB9: 'fstp dword ptr [eax + 0x4bc]',
            0x486DD7: 'jp 0x486e0b',
            0x486DE9: 'test ah, 0x41',
            0x486DEC: 'jne 0x486e0b',
            0x486DF4: 'fstp dword ptr [eax + 0x4bc]',
            0x486E00: 'fstp dword ptr [ecx + 0x4c4]',
            0x486E1E: 'jne 0x486e52',
            0x486E33: 'jne 0x486e52',
            0x486E3B: 'fstp dword ptr [ecx + 0x4c4]',
            0x486E47: 'fstp dword ptr [edx + 0x4bc]',
            0x486E65: 'jne 0x486e99',
            0x486E7A: 'jp 0x486e99',
            0x486E82: 'fstp dword ptr [edx + 0x4c4]',
            0x486E8E: 'fstp dword ptr [eax + 0x4bc]',
            0x486EAC: 'jp 0x486ebc',
            0x486EB4: 'fstp dword ptr [edx + 0x4c4]',
            0x486ECF: 'jp 0x486edf',
            0x486ED7: 'fstp dword ptr [ecx + 0x4bc]',
            0x486EF2: 'jne 0x486f02',
            0x486EFA: 'fstp dword ptr [eax + 0x4c4]',
            0x486F15: 'jne 0x486f23',
            0x486F1D: 'fstp dword ptr [edx + 0x4bc]',
        },
    )
    witnesses(
        c,
        {
            162816: '%f %f %f %f',
            162817: '13',
            162820: '16',
            813811: '236',
            813825: '1900',
            813858: '1900',
            166397: '1492',
            166401: '1220',
            166454: '1212',
        },
    )


def around(low, high):
    return [
        *(-neighbor(-low, i) if low < 0 else neighbor(low, i) for i in (-1, 0, 1)),
        (low + high) / 2,
        *(neighbor(high, i) for i in (-1, 0, 1)),
    ]


def report(c, sc, record, check):
    verify(c)
    rows = []
    cases = []
    for i, r in enumerate(rectangles(sc)):
        for j, (name, x, pc) in enumerate(zip(('maxZ', 'maxX', 'minZ', 'minX'), r, STORES, strict=True)):
            off = 52 + 16 * i + 4 * j
            record('step-rect', i, j, name, FILE, compact(x), '47EE1C', hx(pc), off, 140 + off)
        rows.append(row(i, '1、2' if i == 0 else '其餘', 52 + i * 16, *map(compact, r)))
        touched = set()
        for x, z in product(around(r.low_x, r.high_x), around(r.low_z, r.high_z)):
            point = vec((x, 0, z))
            where = sides(r, point[0], point[2])
            px, pz = WRITES[where]
            out = clamp(r, point)
            touched.add(where)
            record(
                'step-bounds',
                i,
                compact(x),
                compact(z),
                *where,
                hx(px),
                hx(pz),
                compact(out[0]),
                compact(out[2]),
            )
        require(touched == set(WRITES), 'all corners and edges')
        for v in ((0, 0, 4.05), (10, 0, 8), (1, 0.005, -7.5), (-10, 0, -8)):
            p = vec(v)
            a, b = WRITES[sides(r, p[0], p[2])]
            cases.append(row(i, fmt(p), hx(a) or '—', hx(b) or '—', fmt(clamp(r, p))))
    document(
        'bounds',
        '場界四個數：先 Z 再 X，第二列 X 下限是正的',
        [
            [
                '## R+ 不是這張表的起點',
                '',
                '[Game.v1](passing-ranges.md) 以 L+140 交 `47E030 → 47E0B0`。`script.pak` 的 `LogicEdit.bml` 在 `court_size/rect` 逐列取 `pos`，`47EE1C` 讀四個 float。Game.v13 逐人交 C.v59，C+1492 指回這塊。`A0C053 / A0C15A` 依 K 設 **C+1900**，這一格才是 `486D40` 的索引。',
                *table('索引', 'K', '相對配置', 'Z 上', 'X 上', 'Z 下', 'X 下'),
                *rows,
                '',
                '這是 v13 當時的選法，不是說限場時重查 K。`486D62` 由指標 +52+16×索引取資料，不按畫面寬度、隊伍或球員半徑另減。',
            ],
            [
                '## 先查四角，再查四邊',
                '',
                '沿[角色更新](step-tick.md)比 +1220（Z）、+1212（X）；只有越過才寫，等於不寫，這一處不動 Y。輸入是進函式時的值，不是位移前的值。',
                *table('索引', '入 XYZ', '寫 X', '寫 Z', '出 XYZ'),
                *cases,
                '',
                '第一列可容納六人例，第二列連 x=0 都會推到 1。`step-bounds` 兩矩形各以低界、高界及其相鄰 float 加一內點，7×7 交叉；空白寫點代表這一軸沒有寫。不能把這次截回當成出界判罰。',
            ],
        ],
        check,
    )
