"""53BA50 stores the cross product before a possible change of facing. Do not re-use the rim angle."""

from itertools import product
from typing import NamedTuple

from board_probe import document
from client import instructions, require, row, single, table
from creation_ui import witnesses
from opening_probe import direct
from passing_probe import CHAR, slots
from passing_ranges import neighbor
from steal_probe import flat, number
from step_probe import reals
from step_spatial import ZERO, degrees, diff, fmt, unit, vec

TABLES = {
    'board-facing-sites': 'target caller callVA',
    'board-facing': 'case origin point original replace ray newForward crossY degrees direction',
    'board-direction': 'bound delta angle crossY direction',
}


class Facing(NamedTuple):
    ray: tuple
    cross: float
    angle: float
    direction: int


def classify(angle, cross):
    a = single(angle)
    if 0 <= a <= 45:
        return 1
    if 135 <= a < 180:
        return 2
    return 4 if single(cross) > 0 else 3


def facing(current, point, forward, turned=None):
    """Supply turned only for previous=30, now=16: the actual B3BAC0 result is an input."""
    old = vec(forward)
    ray = unit(flat(diff(point, current)))
    y = single(old[2] * ray[0] - old[0] * ray[2])
    a = degrees(old if turned is None else vec(turned), ray)
    return Facing(ray, y, a, classify(a, y))


def verify(c, record):
    slots(c, CHAR, {40: 0x47CCC0})
    direct(
        c,
        'board-facing-sites',
        {0x53BA50: (0x4A1F12, 0x4B56A8, 0x50E6DF, 0x50E8DE, 0x511BF0, 0x973E71, 0x973F50)},
        record,
    )
    instructions(
        c,
        {
            0x53A524: 'call 0x477f30',
            0x53A529: 'fldz',
            0x53A531: 'call 0x487d10',
            0x53A53E: 'call 0x487d60',
            0x53BA98: 'call 0x53a510',
            0x53BA9D: 'lea edx, [ebp - 0x24]',
            0x53BAA0: 'push edx',
            0x53BAA1: 'lea eax, [ebp - 0x30]',
            0x53BAA4: 'push eax',
            0x53BAA5: 'lea ecx, [ebp + 0x14]',
            0x53BAA8: 'call 0x4d3ee0',
            0x4D3F0F: 'fmul dword ptr [edx]',
            0x4D3F19: 'fmul dword ptr [ecx + 8]',
            0x4D3F1C: 'fsubrp st(1)',
            0x4D3F1E: 'fstp dword ptr [ebp - 8]',
            0x4D3F4A: 'fstp dword ptr [ecx + 4]',
            0x53BAB0: 'cmp dword ptr [ecx + 0x5d8], 0x1e',
            0x53BAC0: 'cmp dword ptr [edx + 0x5dc], 0x10',
            0x53BAD6: 'add ecx, 0x164',
            0x53BAF9: 'mov edx, dword ptr [eax + 0xa0]',
            0x53BAFF: 'call edx',
            0x53BB01: 'fstp dword ptr [ebp - 8]',
            0x53BB08: 'fld dword ptr [eax + 0x428]',
            0x53BB18: 'call 0xb3bac0',
            0x53BB31: 'add eax, 0x448',
            0x53BB39: 'mov dword ptr [eax], ecx',
            0x53BB3E: 'mov dword ptr [eax + 4], edx',
            0x53BB44: 'mov dword ptr [eax + 8], ecx',
            0x53BB4A: 'mov dword ptr [ebp + 0x14], edx',
            0x53BB50: 'mov dword ptr [ebp + 0x18], eax',
            0x53BB56: 'mov dword ptr [ebp + 0x1c], ecx',
            0x53BB88: 'call 0x53b6d0',
            0x53BB93: 'fcomp qword ptr [0x111e340]',
            0x53BB9B: 'test ah, 1',
            0x53BBA3: 'fcomp qword ptr [0x107e910]',
            0x53BBAB: 'test ah, 0x41',
            0x53BBB0: 'mov eax, 1',
            0x53BBBC: 'fcomp qword ptr [0x107ecb0]',
            0x53BBC4: 'test ah, 1',
            0x53BBC7: 'jne 0x53bbe2',
            0x53BBCC: 'fcomp qword ptr [0x107ec60]',
            0x53BBD4: 'test ah, 5',
            0x53BBD7: 'jp 0x53bbe2',
            0x53BBD9: 'mov eax, 2',
            0x53BBE2: 'fld dword ptr [ebp - 0x2c]',
            0x53BBE5: 'fcomp qword ptr [0x111e340]',
            0x53BBEB: 'fnstsw ax',
            0x53BBED: 'test ah, 0x41',
            0x53BBF0: 'jp 0x53bbfb',
            0x53BBF2: 'mov eax, 3',
            0x53BBFB: 'mov eax, 4',
        },
    )
    instructions(
        c,
        {
            0x53B6DC: 'call 0x487d60',
            0x53B6E4: 'call 0x487d60',
            0x53B6F0: 'call 0x4cc790',
            0x53B6F5: 'fstp dword ptr [ebp - 8]',
            0x53B701: 'call 0xfe0eb6',
            0x53B709: 'fstp dword ptr [ebp - 0x20]',
            0x53B715: 'fmul qword ptr [0x107ec60]',
            0x53B71B: 'fdiv qword ptr [0x107ec58]',
            0x53B721: 'fstp dword ptr [ebp - 4]',
        },
    )
    reals(c, {0x53BB93: 0, 0x53BBA3: 45, 0x53BBBC: 135, 0x53BBCC: 180, 0x53BBE5: 0})
    witnesses(
        c,
        {
            159188: 'v4 = *this - *a3;',
            244628: 'sub_477F30(&a2, (float *)&v10, &a5);',
            244629: 'v11 = 0.0;',
            244632: 'sub_487D60((float *)&v10);',
            200899: 'v5 = (double)*a3 * *(this + 2) - (double)a3[2] * *this;',
            245341: '303), *((_DWORD *)this + 304), *((_DWORD *)this + 305), &v13);',
            245342: 'sub_4D3EE0(&a5, v11, v12);',
            245343: 'if ( *((_DWORD *)this + 374) == 30 && *((_DWORD *)this + 375) == 16 )',
            245350: 'v7 = sub_B3BAC0(v10, *((float *)this + 266));',
            245354: '*((float *)this + 274) = v14;',
            245357: 'a5 = v14;',
            245361: 'v18 = sub_53B6D0(a5, a6, a7, v12[0], SLODWORD(v12[1]), SLODWORD(v12[2]));',
            245362: 'if ( v18 >= 0.0 && v18 <= 45.0 )',
            245364: 'if ( v18 >= 135.0 && v18 < 180.0 )',
            245366: 'if ( v11[1] > 0.0 )',
            245236: 'sub_487D60(&a1);',
            245237: 'sub_487D60(&a4);',
            245238: 'v8 = sub_4CC790(&a1, &a4);',
            245239: 'v7 = acos(v8);',
        },
    )


def report(c, record, check):
    verify(c, record)
    rows = table('例', '採用點', '舊朝向', '換後', '叉積 Y', '角度', '交方向')
    old = (0, 0, -1)
    for label, point, turned in (
        ('前', (0, 3, -1), None),
        ('正後', (0, 3, 1), None),
        ('斜後', (0.1, 3, 1), None),
        ('正X', (1, 3, 0), None),
        ('負X', (-1, 3, 0), None),
        ('同點', (0, 3, 0), None),
        ('換向', (1, 3, 0), (0, 0, 1)),
        ('改前', (1, 3, 0), (1, 0, 0)),
    ):
        f = facing(ZERO, point, old, turned)
        new = '' if turned is None else fmt(turned)
        record(
            'board-facing',
            label,
            fmt(ZERO),
            fmt(point),
            fmt(old),
            int(bool(turned)),
            fmt(f.ray),
            new,
            number(f.cross),
            number(f.angle),
            f.direction,
        )
        rows.append(row(label, fmt(point), fmt(old), new or '—', number(f.cross), number(f.angle), f.direction))
    for x, d, cross in product((45, 135, 180), (-1, 0, 1), (-1, 0, 1)):
        a = neighbor(x, d)
        record('board-direction', x, d, number(a), cross, classify(a, cross))
    require(facing(ZERO, (0, 3, 1), old).direction == 3, 'antipodal sample')
    document(
        'direction',
        '面對正後方不一定交方向 2',
        [
            [
                '## `53BA50` 的兩份朝向',
                '',
                '1. `53A510` 把「採用點 − 自己」的 Y 清零再規一，得 r。先用傳入的 f（C+1096 起）作 `4D3EE0`，保留 Y=`f.z×r.x − f.x×r.z`。',
                '2. 若 C+1496=30 **且** +1500=16，對 L+356 調 v40，再以 **+1064** 呼 `B3BAC0`，換掉 +1096 和角度用的 f。這裡不把 v40 的返回直接當成 f，也不重算叉積。表中另給換後向量，不推哪一次能寫前組 30。',
                '3. `53B6D0` 規一兩份輸入後求夾角，0…45° 含兩端為 1，135…180° **不含 180** 為 2；其餘舊叉積 Y>0 為 4，否則 3。不是以[籃框為頂點](board-reach.md)的判準。',
                *rows,
                '',
                '`board-direction` 直接給比較處的相鄰 float，含超過 180 的邊界試值；並非幾何上可到。`board-facing` 假定人位原點，正後在這組有限輸入角度恰存 180、叉積零。方向只決定[號與再判入口](board-style.md)，不是球權。',
            ],
        ],
        check,
    )
