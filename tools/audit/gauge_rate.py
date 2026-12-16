"""Separate the optional position multiplier from the earlier support, base cap and final addition."""

from bisect import bisect_left
from itertools import product
from typing import NamedTuple

from assist_shot import ATTEMPT, MARK, adjust, middle
from client import instructions, require, row, table
from client import single as f
from creation_ui import csv, witnesses
from gauge_probe import document
from jumper_draw import compare, limits
from jumper_route import follow
from passing_probe import hx
from passing_ranges import neighbor
from passing_skills import draw
from steal_probe import number
from step_probe import reals

TABLES = {
    'gauge-rate': 'K near3 C1428 C1780 D flag6A78 C1784 C2176 mark modified pre multiply product cap capped plus added even21000 sites',
    'gauge-tail': 'K area near3 distance position D modified load2176 multiply product cap capped plus added',
    'gauge-roll': 'position near3 D raw x threshold pass',
}


class Rate(NamedTuple):
    pre: float
    multiplier: float
    product: float
    cap: int
    capped: float
    plus: float
    added: float


def tail(modified, position, tier, *, near=False, dist=3.75, k=1, area=8, flag=False, kind=7, extra=0):
    """4C3B59..4C3CC0 using the two earlier locals. modified is v215 AFTER ordinary modifiers."""
    require(area in (8, 12), 'reviewed caps')
    free = not near and f(dist) < 8
    bonus = f(1.3) if free and tier and position in (5, 6) else 1.0
    plus = f(extra) if free else 0.0
    pre = f(f(modified) + (5 if flag and kind == 7 else 0))
    scaled = f(pre * bonus) if k == 1 else pre
    cap = 88 if area == 8 else 75 if k == 1 else 77
    limited = min(scaled, float(cap))
    return Rate(pre, bonus, scaled, cap, limited, plus, f(limited + plus))


def shot(position, tier, near, bonus, **kw):
    a = adjust(middle(3.75), position, near, bonus)
    return a, tail(a.modified, position, tier, near=near, **kw)


def even_cut(threshold):
    """First failing raw at this even comparison. Search the actual stored draws, not a percentage of 32768."""
    h = f(threshold)
    require(0 < h < 100, 'interior even threshold')
    raw = bisect_left(range(32768), h, key=draw)
    require(compare(h, False, raw - 1) and not compare(h, False, raw), 'bracket even threshold')
    return raw


# Select branches from C+1428 comparisons at 4C1E74 (empty with support), 4C2052
# (empty without support) and 4C3944 (near with support). No write for position 0.
def positions(pos, near, bonus):
    if near and not bonus:
        return set()
    if not bonus:
        return {4: {0x4C2059}, 1: {0x4C2068}, 6: set()}.get(pos, {0x4C2077})
    if near:
        return {
            0: {0x4C394B, 0x4C3980, 0x4C39E4},
            1: {0x4C394B, 0x4C3995},
            2: {0x4C394B, 0x4C3980},
            3: set(),
            4: {0x4C394B, 0x4C3971, 0x4C3995},
            5: {0x4C394B, 0x4C3980, 0x4C39D5},
            6: {0x4C394B, 0x4C3980, 0x4C39C6},
        }[pos]
    return {
        0: {0x4C1E7B, 0x4C1EAD, 0x4C1ECA, 0x4C1EFC},
        1: {0x4C1E7B},
        2: {0x4C1E7B, 0x4C1EAD, 0x4C1ECA},
        3: set(),
        4: {0x4C1E7B, 0x4C1E9E},
        5: {0x4C1E7B, 0x4C1EAD},
        6: {0x4C1E7B, 0x4C1EAD, 0x4C1ECA, 0x4C1EED},
    }[pos]


FACTORS = {
    0x4C1E83: 1.3,
    0x4C1EAF: 100,
    0x4C1ED2: 1.3,
    0x4C1F04: 1.4,
    0x4C207F: 1.2,
    0x4C3953: 1.2,
    0x4C39AB: 100,
    0x4C39EC: 1.2,
}


def walk(c, k, near, pos, bonus, tier, flag, kind, a, r):
    take = positions(pos, near, bonus) | {0x4C3D07, 0x4C3D5D, 0x4C3DB6}
    if near:
        take.update((0x4C1CD3, 0x4C21FE))
        if bonus:
            take.update((0x4C3816, 0x4C38B5, 0x4C38CC, 0x4C391F))
            if bonus == 1:
                take.add(0x4C3783)
        else:
            take.add(0x4C3792)
    else:
        take.update((0x4C1D07, 0x4C1D99))
        if bonus:
            take.update((0x4C1DEB, 0x4C1E02))
            if bonus == 1:
                take.add(0x4C1DAE)
        else:
            take.add(0x4C1DBD)
        if not tier:
            take.add(0x4C2192)
        elif pos == 6:
            take.add(0x4C21A1)
        elif pos != 5:
            take.add(0x4C21B0)
    if not flag:
        take.add(0x4C3B60)
    elif kind != 7:
        take.add(0x4C3B6F)
    if k != 1:
        take.update((0x4C3BE6, 0x4C3C3E))
    if r.product <= 88:
        take.add(0x4C3C74)
    sites = [pc for pc, *_ in follow(c.asm(ATTEMPT), 0x4C1CB5, 0x4C3F5E, take)]
    check = {
        0x4C215B: not near,
        0x4C2169: not near,
        0x4C21B8: r.multiplier != 1,
        0x4C3B77: flag and kind == 7,
        0x4C3C46: k == 1,
        0x4C3C7C: r.product > 88,
        0x4C3CBA: True,
        0x4C3F59: True,
    }
    require(
        all((site in sites) == v for site, v in check.items()), 'rate: conditional loads, factors and writes'
    )
    require(
        [p for p in sites if p in MARK.values()] == [MARK[0]] + ([MARK[a.mark]] if a.mark else []), 'support'
    )
    v = middle(3.75)
    for p in sites:
        if p in FACTORS:
            value = f(FACTORS[p])
            v = value if value == 100 else f(v * value)
    require(v == a.modified, 'ordinary position modifier and load order')
    return csv(hx(p) for p in sites if p in check or p in FACTORS)


def verify(c):
    instructions(
        c,
        {
            0x4C1C41: 'call 0x53ad80',
            0x4C1C46: 'mov dword ptr [ebp - 0xf4], eax',
            0x4C1C99: 'call 0x53a560',
            0x4C1C9E: 'fstp dword ptr [ebp - 0xe0]',
            0x4C1CBC: 'fldz',
            0x4C1CBE: 'fstp dword ptr [ebp - 0xd8]',
            0x4C1CC4: 'fld1',
            0x4C1CC6: 'fstp dword ptr [ebp - 0xd4]',
            0x4C1CCC: 'cmp dword ptr [ebp - 0xf4], 0',
            0x4C1CD3: 'jne 0x4c21f7',
            0x4C1CDF: 'fcomp qword ptr [0x107ab28]',
            0x4C1CE7: 'test ah, 5',
            0x4C1CEA: 'jp 0x4c21f7',
            0x4C215B: 'call 0x545460',
            0x54546A: 'add eax, 0x878',
            0x54547C: 'mov edx, dword ptr [eax + 8]',
            0x54547F: 'mov dword ptr [ecx + 8], edx',
            0x4C2160: 'fld dword ptr [eax + 8]',
            0x4C2163: 'fstp dword ptr [ebp - 0xd8]',
            0x4C2169: 'call 0x549ca0',
            0x4C217A: 'mov ecx, dword ptr [eax + 0x54]',
            0x4C2189: 'mov eax, dword ptr [edx + 0x3c]',
            0x4C218C: 'xor eax, dword ptr [ebp - 0x268]',
            0x4C2192: 'je 0x4c21d8',
            0x4C219A: 'cmp dword ptr [ecx + 0x594], 6',
            0x4C21A1: 'je 0x4c21b2',
            0x4C21A9: 'cmp dword ptr [edx + 0x594], 5',
            0x4C21B0: 'jne 0x4c21d8',
            0x4C21B2: 'fld dword ptr [0x107eb40]',
            0x4C21B8: 'fstp dword ptr [ebp - 0xd4]',
            0x4C21F2: 'jmp 0x4c3b59',
            0x4C3B59: 'cmp dword ptr [0x11b6a78], 0',
            0x4C3B60: 'je 0x4c3b9d',
            0x4C3B68: 'cmp dword ptr [eax + 0x6f8], 7',
            0x4C3B6F: 'jne 0x4c3b9d',
            0x4C3B77: 'fadd qword ptr [0x107a3b8]',
            0x4C3B7D: 'fstp dword ptr [ebp - 0xec]',
            0x4C3B9D: 'call 0x4ba510',
            0x4C3BA2: 'fstp dword ptr [ebp - 0xd0]',
            0x4C3BD3: 'mov edx, dword ptr [ecx + 0x1298]',
            0x4C3BDF: 'cmp dword ptr [ebp - 0x320], 1',
            0x4C3BE6: 'jne 0x4c3bf5',
            0x4C3BE8: 'call 0x4b71f0',
            0x4C3BF5: 'call 0x4b71e0',
            0x4C3C2B: 'mov edx, dword ptr [ecx + 0x1298]',
            0x4C3C37: 'cmp dword ptr [ebp - 0x328], 1',
            0x4C3C3E: 'jne 0x4c3c52',
            0x4C3C46: 'fmul dword ptr [ebp - 0xd4]',
            0x4C3C4C: 'fstp dword ptr [ebp - 0xec]',
            0x4C3C58: 'cmp dword ptr [eax + 0x62c], 8',
            0x4C3C5F: 'jne 0x4c3c84',
            0x4C3C67: 'fld dword ptr [ebp - 0xd0]',
            0x4C3C74: 'jp 0x4c3c82',
            0x4C3C7C: 'fstp dword ptr [ebp - 0xec]',
            0x4C3C8A: 'cmp dword ptr [ecx + 0x62c], 0xc',
            0x4C3C99: 'fld dword ptr [ebp - 0xf8]',
            0x4C3CA6: 'jp 0x4c3cb4',
            0x4C3CAE: 'fstp dword ptr [ebp - 0xec]',
            0x4C3CBA: 'fadd dword ptr [ebp - 0xd8]',
            0x4C3CC0: 'fstp dword ptr [ebp - 0xec]',
            0x4C3D07: 'jne 0x4c3d56',
            0x4C3D56: 'cmp dword ptr [0x11b68a4], 0',
            0x4C3DAF: 'cmp dword ptr [0x11b69a4], 1',
            0x4C3F59: 'call 0x4c8f20',
        },
    )
    reals(
        c,
        {
            **FACTORS,
            0x4C1C25: 3,
            0x4C1CDF: 8,
            0x4C21B2: 1.3,
            0x4C3B77: 5,
            0x4BA513: 88,
            0x4B71F3: 75,
            0x4B71E3: 77,
        },
    )
    witnesses(
        c,
        {
            193169: 'v213 != nullptr',
            193870: '545460',
            193872: '84)',
            193873: '1428)',
            193875: '1.3f',
            193880: '1784',
            193893: 'v215 * v221',
            193903: 'v220',
        },
    )


def report(c, record, check):
    verify(c)
    rows = table('查 3 有人', '位置', '接球值', '作用', '一般後', '乘後', '限後', '偶、21000')
    for k, near, p, b, d, (flag, kind) in product(
        (1, 2), range(2), range(7), range(3), range(4), ((0, 7), (1, 7), (1, 0))
    ):
        extra = 3 if flag else 0
        a, r = shot(p, d, near, b, k=k, flag=flag, kind=kind, extra=extra)
        sites = walk(c, k, near, p, b, d, flag, kind, a, r)
        passed = compare(limits(r.added).effective, False, 21000)
        if not (d or flag):
            require(r.added == a.added, 'zero tier agrees with assist')
        record(
            'gauge-rate',
            k,
            near,
            p,
            b,
            d,
            flag,
            kind,
            extra,
            a.mark,
            number(a.modified),
            *map(number, r),
            int(passed),
            sites,
        )
        if k == 1 and p in (0, 3, 5, 6) and b != 1 and not flag and d in (0, 1) and (p == 5 or not (near or b)):
            rows.append(
                row(near, p, b, d, *map(number, (a.modified, r.product, r.capped)), '過' if passed else '否')
            )
    for k, area, near, dist, p, d, raw in product(
        (1, 2), (8, 12), range(2), (3.75, neighbor(8, -1), 8, neighbor(8, 1)), (5, 6), range(4), (60, 80)
    ):
        r = tail(raw, p, d, near=near, k=k, area=area, dist=dist, extra=3)
        record(
            'gauge-tail',
            k,
            area,
            near,
            number(dist),
            p,
            d,
            raw,
            int(not near and dist < 8),
            *map(number, r[1:]),
        )
    for p, near, d in product(range(7), range(2), range(4)):
        _, r = shot(p, d, near, 0)
        threshold = limits(r.added).effective
        cut = even_cut(threshold)
        for raw in sorted({cut - 1, cut, cut + 1, 21000}):
            record(
                'gauge-roll',
                p,
                near,
                d,
                raw,
                number(draw(raw)),
                number(threshold),
                int(compare(threshold, False, raw)),
            )
    document(
        'rate',
        '作用非零，投籃那次一定會乘 1.3？',
        [
            [
                '## 先分兩個 1.3',
                '',
                '只看站姿 D、區 8 的[本地 22](assist-shot.md)。3.75、兩項能力 50、角碼 0、1.8f 查空，6AB4、68A4、69A4、6AF4 關，K=1、C2176=0、6A78 關。接球值是 C1780。作用 D 是**按 D 當步**的 A84 XOR A60，這個讀點不再看 A4。',
                '',
                '一般後依 C1428、接球值和 `53AD80` 的 3.0 查人，與 [S+3609](assist-kind.md) 同一段。表尾只算 `4C3F59` 首次偶比較，給 raw 21000 得 64.0888671875，不保證後來的解。',
                *rows,
                '',
                '* 位置 5、查空、沒有接球值：62.882355 → 81.747055 能改首測。作用 1、2、3 在這裡效果相同。查 3 有人就**不讀這一次作用**。',
                '* 同一位置、查空、接球值 2，`4C1ED2` 本來就乘 1.3。若有作用還能再乘一次，到約 106.27 先限 88。位置 3 只有前一種。',
                '* `gauge-rate` 逐列重走 `4C1CB5…4C3F59`，以實際到達的常數重建一般修正、核乘法、封頂及最後加值呼點。K=2 且作用非零僅試比較，不說能由[開局](gauge-start.md)得到。',
                '* `gauge-roll` 固定沒有接球值。按 `f(f(raw / 32767) × 100)` 找首次不過的整數和前後兩個鄰值，另列 21000。限到 88，28834 還過，28835 已不過。這是[偶比較](jumper-draw.md)的界線，不是中籃率。',
            ],
            [
                '## 乘法的位置',
                '',
                '1. `4C1CBC` 初始化額外值 0、倍率 1。`4C1C41` 無人且 `4C1C99` 距離存回 **<8** 才 `4C215B` 取 C+2176，`4C2192` 作用非零且位置 5 或 6 才把 `1.3f` 存倍率。',
                '2. `4C3B77` 另看 6A78 非零且 C1784=7，先加 5。版型 K=1 才 `4C3C46` 乘倍率。接著區 8 上限 88；區 12 上限 K=1 取 75、否則 77。',
                '3. `4C3CBA` 最後加額外值。例位置 5 無接球值，若先加 5、乘 1.3f，88.247055 限到 88，再加 3 得 **91**。`gauge-tail` 只給進入這截的值，不處理區 12 後續 1.2 查人等修正。',
                '',
                'W=18、19 的[同一球](gauge-series.md)恰是位置 0、查 3 回人。即使之後[加分](gauge-points.md)，也不是靠這個倍率。',
            ],
        ],
        check,
    )
