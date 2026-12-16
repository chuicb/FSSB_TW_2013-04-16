"""Identify the x87 numerator at each copy, tracking its spill through the speed call."""

from itertools import product
from math import isfinite
from typing import NamedTuple

from client import instructions, require, row, single, table
from creation_ui import witnesses
from opening_probe import compact, sites
from passing_probe import CHAR, document, hx, literal, slots
from passing_ranges import FAR, LONG, MIDDLE, SHORT, route
from room_probe import at

TABLES = {
    'passing-distance': 'caller phase lookupVA keyLocal passVA bonusVA spillVA spill speedVA denominator scaleVA divVA addVA timeVA',
    'passing-time': 'target layout p d replaced D bonus flash denominator multiplier afterDiv seconds',
    'passing-length': 'target layout p d y threeD score3 k1First k1Second',
}


class Frame(NamedTuple):
    this: int
    key: int
    status: int
    delay: int | None
    combined: int
    flight: int
    out: int
    take: int


# Positive numbers denote the magnitude of a negative EBP offset.
FRAMES = {
    SHORT: Frame(0x338, 0x2C, 0x3C, 0x44, 0x30, 0x10, 0x18, 0x14),
    MIDDLE: Frame(0x1A8, 0x30, 0x3C, 0x44, 0x34, 0x10, 0x18, 0x14),
    LONG: Frame(0x228, 0x40, 0x4C, 0x50, 0x44, 0x20, 0x28, 0x24),
    FAR: Frame(0x2D0, 0x44, 0x50, 0x54, 0x48, 0x20, 0x28, 0x24),
}


def local(n):
    return f'dword ptr [ebp - {n:#x}]'


def speed(fn, layout, p, bonus, replaced, flash=False):
    require(fn in FRAMES and isfinite(p) and isfinite(bonus), 'pass inputs')
    if flash:
        require(fn in (SHORT, MIDDLE) and (fn != MIDDLE or not replaced), 'unobserved 4A47F0 branch')
        return single(single(p) * single(0.1) + 11.0), 1.0, 0.0
    denom = single(single(p) * single(0.1) + 8.5 + (0 if replaced else single(bonus)))
    scale = single(0.88) if fn == FAR and layout == 1 and not replaced else 1.0
    post = single(0.1) if replaced and fn in (SHORT, MIDDLE) else 0.0
    return denom, scale, post


def seconds(distance, parameters):
    denom, scale, post = parameters
    require(denom * scale > 0 and isfinite(distance) and distance >= 0, 'pass quotient')
    return single(single(distance) / (denom * scale) + post)


def long_value(p, length):
    return single(single(p) * 1.25 - single(p) - single(length) + 40.0)


def far_limits(p):
    return tuple(max(0.0, single(n - single(p) * single(0.3))) for n in (55, 35))


def verify(c):
    slots(c, CHAR, {35: 0x47C800})
    instructions(
        c,
        {
            0x47C80A: 'add eax, 0x4bc',
            0x53B30E: 'call 0x57b2b0',
            0x53B32A: 'mov eax, dword ptr [edx + 0x8c]',
            0x53B330: 'call eax',
            0x53B33D: 'add ecx, 0x4bc',
            0x53B343: 'call 0x477f30',
            0x53B348: 'fldz',
            0x53B34A: 'fstp dword ptr [ebp - 8]',
            0x53B350: 'call 0x487d10',
            0x53B358: 'ret 4',
            0x4A3E07: 'fmul qword ptr [0x107dda8]',
            0x4A3E0D: 'fadd qword ptr [0x107e688]',
            0x4A3E13: 'fadd dword ptr [ebp + 0xc]',
            0x4A3E16: 'fstp dword ptr [ebp - 4]',
            0x4A47F7: 'fmul dword ptr [ebp + 0xc]',
            0x4A47FA: 'fadd dword ptr [ebp + 0x10]',
            0x4A47FD: 'fstp dword ptr [ebp - 4]',
            0x4A648C: 'call 0x5813c0',
            0x4A6513: 'call 0x53a510',
            0x4A656E: 'call 0x53c7a0',
            0x4A6592: 'fcompp',
            0x4A6599: 'jne 0x4a65e2',
            0x4A6633: 'mov edx, dword ptr [ebp + 8]',
            0x4A6638: 'mov dword ptr [ebp - 0x2c], eax',
            0x4A6656: 'jne 0x4a66a9',
            0x4A6960: 'cmp dword ptr [ebp + 0xc], 7',
            0x4A6964: 'jne 0x4a6d8f',
            0x4AEADC: 'call 0x5813c0',
            0x4AEB63: 'call 0x53a510',
            0x4AEB7E: 'fld1',
            0x4AEB80: 'fstp dword ptr [ebp - 0x20]',
            0x4AEBC3: 'call 0x53c7a0',
            0x4AF97C: 'cmp dword ptr [ebp + 0xc], 7',
            0x4AF9AD: 'mov byte ptr [ebp - 0x7d], 0x58',
            0x4A9F4C: 'call 0x5813c0',
            0x4A9FD3: 'call 0x53a510',
            0x4A9FF4: 'add ecx, 0x4bc',
            0x4AA002: 'call 0x477f30',
            0x4AA00A: 'call 0x487d10',
            0x4AA00F: 'fstp dword ptr [ebp - 0x10]',
            0x4AA025: 'fild dword ptr [ecx + 0x40]',
            0x4AA02C: 'call 0x4ac920',
            0x4AA037: 'fld1',
            0x4AA039: 'fstp dword ptr [ebp - 0x30]',
            0x4AA073: 'cmp dword ptr [ebp - 0x294], 1',
            0x4AA07A: 'jne 0x4aa085',
            0x4AA07C: 'fld dword ptr [0x107e6b8]',
            0x4AA082: 'fstp dword ptr [ebp - 0x30]',
            0x4AA0C6: 'call 0x53c7a0',
            0x4AA554: 'fild dword ptr [eax + 0x40]',
            0x4AA557: 'fmul qword ptr [0x107e420]',
            0x4AA55D: 'fsubr qword ptr [0x107e6a0]',
            0x4AA604: 'call 0x4cbf20',
            0x4AA758: 'fild dword ptr [ecx + 0x40]',
            0x4AA75B: 'fmul qword ptr [0x107e420]',
            0x4AA761: 'fsubr qword ptr [0x107e548]',
            0x4AA78E: 'call 0x4cbf20',
            0x4AC9AC: 'call 0x5813c0',
            0x4ACA33: 'call 0x53a510',
            0x4ACA54: 'add ecx, 0x4bc',
            0x4ACA62: 'call 0x477f30',
            0x4ACA6A: 'call 0x487d10',
            0x4ACA6F: 'fstp dword ptr [ebp - 0x10]',
            0x4ACA8C: 'call 0x4ac920',
            0x4ACAD8: 'call 0x53c7a0',
            0x4AC927: 'fmul qword ptr [0x107e6c0]',
            0x4AC92D: 'fsub dword ptr [ebp + 8]',
            0x4AC930: 'fsub dword ptr [ebp + 0xc]',
            0x4AC933: 'fadd qword ptr [0x107d9c8]',
            0x4AC939: 'fstp dword ptr [ebp - 4]',
        },
    )
    witnesses(
        c,
        {
            161481: '303',
            179347: '4A3E00',
            179436: '4A47F0',
            181065: '0.88',
            182034: '1.25',
            182173: '4AC920',
            183457: '4A47F0',
            245099: '53B2E0',
        },
    )
    require(
        [
            literal(c, k)[3]
            for k in (0x4A3E07, 0x4A3E0D, 0x4AA07C, 0x4AA557, 0x4AA55D, 0x4AA75B, 0x4AA761, 0x4AC927, 0x4AC933)
        ]
        == [single(0.1), 8.5, single(0.88), single(0.3), 55, single(0.3), 35, 1.25, 40],
        'timing constants',
    )


def trace(c, fn, n, pc, *, frame=None):
    """Match one uninterrupted length→spill→speed→fdivr→store sequence in this image."""
    # fn selects the arithmetic profile. The two quick passes have the SHORT math and a smaller frame.
    if frame is None:
        frame = FRAMES[fn]
    code, i = at(c, pc)
    flash = n == 4
    changed = n < 2
    tag = hx(pc)
    reg = code[i - 2][2]
    require(
        [a[1:] for a in code[i - 3 : i]]
        == [('mov', f'{reg}, {local(frame.key)}'), ('push', reg), ('mov', f'ecx, {local(frame.this)}')],
        tag,
    )
    j = next(k for k in range(i + 1, i + 18) if code[k][1] == 'call')
    spill, op, slot = code[j - 1]
    require(
        op == 'fstp'
        and slot.startswith('qword ptr [ebp - ')
        and code[j][2] == ('0x4a47f0' if flash else '0x4a3e00'),
        tag,
    )
    args = [(p, o, a) for p, o, a in code[i + 1 : j - 1] if o.startswith('f')]
    loads = [(p, o, a) for p, o, a in args if o != 'fstp']
    require(
        len(loads) == (3 if flash else 2)
        and len(args) == 2 * len(loads)
        and all(o == 'fstp' and a == 'dword ptr [esp]' for _, o, a in args[1::2]),
        tag,
    )
    pva, op, load = loads[-1]
    require(op == 'fild' and load.endswith('+ 0x40]'), tag)
    if flash:
        require([literal(c, p)[3] for p, _, _ in loads[:2]] == [11, single(0.1)], tag)
    elif changed:
        require(loads[0][1] == 'fldz', tag)
    else:
        require(loads[0][1] == 'fld' and loads[0][2].endswith('+ 0x120]'), tag)
    k = j + 2
    scale = None
    if not (changed or flash) and fn in (MIDDLE, FAR):
        scale = code[k][0]
        require(code[k][1:] == ('fmul', local(0x20 if fn == MIDDLE else 0x30)), tag)
        k += 1
    div = code[k][0]
    require(code[k][1:] == ('fdivr', slot), tag)
    k += 1
    addition = None
    if changed and fn in (SHORT, MIDDLE):
        addition = code[k][0]
        require(code[k][1] == 'fadd' and literal(c, addition)[3] == single(0.1), tag)
        k += 1
    require(code[k][1:] == ('fstp', local(frame.flight)), tag)
    return (
        tag,
        hex(frame.key),
        hx(pva),
        hx(None if flash or changed else loads[0][0]),
        hx(spill),
        slot[10:],
        hx(code[j][0]),
        hx(int(code[j][2], 0)),
        hx(scale),
        hx(div),
        hx(addition),
        hx(code[k][0]),
    )


def details(c, record):
    for fn in FRAMES:
        lookups = sites(c, fn, 0x53B2E0)
        require(len(lookups) == 4 + int(fn in (SHORT, MIDDLE)), hx(fn))
        for i, pc in enumerate(lookups):
            phase = ('換>', '換≤', '原>', '原≤', '7重算')[i]
            record('passing-distance', hx(fn), phase, *trace(c, fn, i, pc))
        yield row(
            hx(fn),
            ' / '.join(map(hx, lookups[:2])),
            ' / '.join(map(hx, lookups[2:4])),
            hx(lookups[4]) if len(lookups) == 5 else '—',
        )


def examples(record):
    for layout, p, d in product((1, 2), (35, 50, 80), (6.75, 8, 8.5, 9.5, 12, 15, 18, 20)):
        fn = route(layout, p, d, 4)
        if fn in (LONG, FAR):
            for y in (0, 3):
                length = single((d * d + y * y) ** 0.5)
                record(
                    'passing-length',
                    hx(fn),
                    layout,
                    p,
                    d,
                    y,
                    compact(length),
                    compact(long_value(p, length)) if layout != 1 else '',
                    *(map(compact, far_limits(p)) if layout == 1 else ('', '')),
                )
        for changed, bonus in product((0, 1), (0, 2)):
            distance = single((d - 0.5 if layout == 1 and d >= 8 else 4.05) if changed else d)
            params = speed(fn, layout, p, bonus, changed)
            record(
                'passing-time',
                hx(fn),
                layout,
                p,
                d,
                changed,
                compact(distance),
                bonus,
                0,
                *map(compact, params),
                compact(seconds(distance, params)),
            )
            if 5 <= d <= 12 and (fn == SHORT or (fn == MIDDLE and not changed)):
                params = speed(fn, layout, p, bonus, changed, True)
                record(
                    'passing-time',
                    hx(fn),
                    layout,
                    p,
                    d,
                    changed,
                    compact(distance),
                    bonus,
                    1,
                    *map(compact, params),
                    compact(seconds(distance, params)),
                )


def report(c, record, check):
    verify(c)
    examples(record)
    document(
        'flight',
        '四條時間式：追到 x87 的分子，再看哪裡重算',
        [
            [
                '## 不是把兩倍長度拿去除',
                '',
                '`53B2E0` L245099–245113 在 `57B2B0` 用鍵重找，v35 取位置，與 C+1212 相減、第二軸清零。`53B350` 量出的 XZ 長度 D 留在 x87。以下在四個函式內逐處核對鍵的區域變數、`fstp qword`、分母呼叫、同槽 `fdivr` 與回存。',
                *table('函式', '換鍵後 D', '原鍵 D', '另算 D'),
                *details(c, record),
                '',
                '前兩欄各有兩處，左為 **d>2ℓ**、右為 **d≤2ℓ**（該函式自身重算的 d）。這一對算式相同。若位置、設定都不變，依[上游](passing-ranges.md)的條件，不是每處都走得到。',
            ],
            [
                '## 原值 T 和查事件前的改寫',
                '',
                'p=傳者 P+64（整數），b=[傳者 P+288](passing-matrix.md)（float），s=8.5+0.1p。以下限正分母，常數近似。',
                *table('函式', '換鍵', '未換', '型 7 的額外改寫'),
                row('4A6430', 'D/s + 0.1', 'D/(s+b)', '兩臂都改成 D/(11+0.1p)'),
                row('4AEA80', 'D/s + 0.1', 'D/(s+b)', '只在正值臂改成 D/(11+0.1p)'),
                row('4AC950', 'D/s', 'D/(s+b)', '—'),
                row('4A9EF0', 'D/s', 'D/((s+b)×m)', '—'),
                '',
                '`4AA037…82` 令 m 在 K1 為約 0.88，其他為 1；`4AEA80` 的對應乘數始終是 1。`passing-time.tsv` 先列一般初值，再在 d=5…12 的相關欄舉型 7 的局部算例，非檢查 [F74 的所有門](passing-skills.md)。',
                '',
                '兩個較遠函式另有 `477F30 → 487D10 → 4AC920`，沒有清高度，用**原目標三軸**距離 h 算 `0.25p − h + 40`。K1 的 `4A9EF0` 算了它卻略過該測試，未換鍵另用 `max(0,55−0.3p)`、失敗再用 `max(0,35−0.3p)`。這些是[欄位和選段](passing-outcomes.md)的測試值，不是 T。',
            ],
        ],
        check,
    )
