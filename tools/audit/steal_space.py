"""Trace six x87 returns. BALL in a character's pose is not B.v35 and is not the actor origin."""

from itertools import product
from math import isfinite, pi
from typing import NamedTuple

from client import instructions, require, row, single, table
from creation_ui import witnesses
from opening_probe import compact, sites, string
from passing_probe import CHAR, hx, slots
from passing_ranges import neighbor
from steal_probe import TRY, distance, document, flat, number
from step_probe import reals
from step_spatial import ZERO, degrees, diff, fmt, unit, vec

TABLES = {
    'steal-distance': 'route point sourceVA callVA saveVA compareVA skipVA',
    'steal-geometry': 'route player carrier ball reference xz actorToBALL hoopXZ degrees code flag2340 source tested status',
    'steal-angle': 'limit ulp degrees band sector',
    'steal-reach': 'route sector flag2340 hoopXZ distance ulp status C1394',
}
# Separate the backdown screen from the subsequent radius calculation.
TESTS = {
    '過三': ('人', 0x51B541, 0x51B5AB, 0x51B5B0, 0x51B5C6, 0x51B69A),
    '背框前置': ('L+356', 0x51BA72, 0x51BA93, 0x51BA98, 0x51BAFF, None),
    '背框': ('BALL', 0x51BB70, 0x51BBF9, 0x51BBFE, 0x51BC04, 0x51C32E),
    '假動作': ('BALL', 0x51C798, 0x51C821, 0x51C826, 0x51C832, 0x51CE87),
    '滑停': ('人', 0x51D1FC, 0x51D244, 0x51D249, 0x51D255, 0x51D40F),
    '一般': ('人', 0x51D623, 0x51D6A2, 0x51D6A7, 0x51D759, 0x51E185),
}


class Geometry(NamedTuple):
    source: str
    gap: float | None
    angle: float | None
    sector: int | None
    result: str
    flag: int


def sector(angle):
    return 14 if 0 <= angle <= 90 else 15 if 90 < angle <= 180 else 0


def band(angle):
    x = single(angle)
    require(isfinite(x), 'finite angle')
    return 30 <= x <= 180


def allow(route, code, hoop, extra):
    if route == '背框':
        return code != 0 or single(hoop) > 10.8 or bool(extra)
    if route == '假動作':
        return code == 14 or bool(extra)
    return True


def evaluate(route, gap, *, angle=None, code=None, hoop=0, extra=False):
    """angle for regular play is supplied only after a near result. 'code' is a separate classification."""
    if route not in TESTS:
        return Geometry('', None, None, None, '略過', 0)
    require(route != '背框前置', 'not a request route')
    if route in ('背框', '假動作'):
        require(code in (14, 15, 0), '4D3E00 code')
        if not allow(route, code, hoop, extra):
            return Geometry('', None, angle, code, '方位外', 0)
    d = single(gap)
    require(isfinite(d) and d >= 0, 'stored distance')
    near = d < 1.5
    if route == '一般' and not near:
        angle = None
    return Geometry(TESTS[route][0], d, angle, code, '近' if near else '遠', int(near and route != '過三'))


def measure(route, player, carrier, *, hoop=None, ball=None, forward=None, axis=None, extra=False):
    """Caller provides character joint or orientation samples rather than deriving them from a name."""
    if route in ('背框', '假動作'):
        h = distance(hoop, carrier)
        angle = degrees(flat(unit(diff(hoop, carrier))), flat(diff(player, carrier)))
        code = sector(angle)
        d = distance(player, ball) if allow(route, code, h, extra) else None
        return evaluate(route, d, angle=angle, code=code, hoop=h, extra=extra)
    if route in ('滑停', '過三', '一般'):
        d = distance(player, carrier)
        angle = degrees(unit(vec(forward)), vec(axis)) if route == '一般' and d < 1.5 else None
        return evaluate(route, d, angle=angle)
    return evaluate(route, None)


def verify(c):
    slots(c, CHAR, {35: 0x47C800, 36: 0x47C830})
    require(sites(c, TRY, 0x53A560) == tuple(x[2] for x in TESTS.values()), 'all distances')
    require([string(c, p) for p in (0x51BB31, 0x51C759)] == ['BALL'] * 2, 'target bone')
    instructions(
        c,
        {
            0x47C80A: 'add eax, 0x4bc',
            0x47C83A: 'add eax, 0x448',
            0x53A574: 'call 0x477f30',
            0x53A579: 'fldz',
            0x53A57B: 'fstp dword ptr [ebp - 8]',
            0x53A581: 'call 0x487d10',
            0x51B53B: 'mov eax, dword ptr [edx + 0x8c]',
            0x51B541: 'call eax',
            0x51B566: 'mov eax, dword ptr [edx + 0x90]',
            0x51B56C: 'call eax',
            0x51B5AB: 'call 0x53a560',
            0x51B5B0: 'fstp dword ptr [ebp - 0x20]',
            0x51B5C3: 'fld dword ptr [ebp - 0x20]',
            0x51B5C6: 'fcomp qword ptr [0x107e428]',
            0x51B5CC: 'fnstsw ax',
            0x51B5CE: 'test ah, 5',
            0x51B5D1: 'jp 0x51b69a',
            0x51BA16: 'mov eax, dword ptr [edx + 0x8c]',
            0x51BA1C: 'call eax',
            0x51BA32: 'add ecx, 0x164',
            0x51BA38: 'call 0x477f30',
            0x51BA40: 'call 0x487d60',
            0x51BA4B: 'add edx, 0x4bc',
            0x51BA72: 'add ecx, 0x164',
            0x51BA93: 'call 0x53a560',
            0x51BA98: 'fstp dword ptr [ebp - 0x60]',
            0x51BAA1: 'add edx, 0x4bc',
            0x51BAEE: 'call 0x4d3e00',
            0x51BAF6: 'cmp dword ptr [ebp - 0x7c], 0',
            0x51BAFA: 'jne 0x51bb21',
            0x51BAFF: 'fcomp qword ptr [0x107f4d8]',
            0x51BB07: 'test ah, 0x41',
            0x51BB0A: 'je 0x51bb21',
            0x51BB12: 'movzx eax, byte ptr [edx + 0x924]',
            0x51BB1B: 'je 0x51c4c3',
            0x51BB3C: 'call 0xb323e0',
            0x51BB6A: 'mov eax, dword ptr [ebp - 0x10]',
            0x51BB6D: 'mov ecx, dword ptr [eax + 0x28]',
            0x51BB70: 'call 0xb3ae20',
            0x51BBF9: 'call 0x53a560',
            0x51BBFE: 'fstp dword ptr [ebp - 0x80]',
            0x51BC01: 'fld dword ptr [ebp - 0x80]',
            0x51BC04: 'fcomp qword ptr [0x107e428]',
            0x51BC0A: 'fnstsw ax',
            0x51BC0C: 'test ah, 5',
            0x51BC0F: 'jp 0x51c32e',
            0x51C68D: 'mov eax, dword ptr [edx + 0x8c]',
            0x51C693: 'call eax',
            0x51C6AF: 'add ecx, 0x164',
            0x51C6B5: 'call 0x477f30',
            0x51C6C0: 'call 0x487d60',
            0x51C6CB: 'add ecx, 0x4bc',
            0x51C72A: 'call 0x4d3e00',
            0x51C72F: 'cmp eax, 0xe',
            0x51C732: 'je 0x51c749',
            0x51C73A: 'movzx edx, byte ptr [ecx + 0x924]',
            0x51C743: 'je 0x51d01c',
            0x51C764: 'call 0xb323e0',
            0x51C792: 'mov edx, dword ptr [ebp - 0x10]',
            0x51C795: 'mov ecx, dword ptr [edx + 0x28]',
            0x51C798: 'call 0xb3ae20',
            0x51C821: 'call 0x53a560',
            0x51C826: 'fstp dword ptr [ebp - 0xf0]',
            0x51C82C: 'fld dword ptr [ebp - 0xf0]',
            0x51C832: 'fcomp qword ptr [0x107e428]',
            0x51C838: 'fnstsw ax',
            0x51C83A: 'test ah, 5',
            0x51C83D: 'jp 0x51ce87',
            0x51D1F6: 'mov eax, dword ptr [edx + 0x8c]',
            0x51D1FC: 'call eax',
            0x51D244: 'call 0x53a560',
            0x51D249: 'fstp dword ptr [ebp - 0x148]',
            0x51D24F: 'fld dword ptr [ebp - 0x148]',
            0x51D255: 'fcomp qword ptr [0x107e428]',
            0x51D25B: 'fnstsw ax',
            0x51D25D: 'test ah, 5',
            0x51D260: 'jp 0x51d40f',
            0x51D61D: 'mov eax, dword ptr [edx + 0x8c]',
            0x51D623: 'call eax',
            0x51D654: 'mov eax, dword ptr [edx + 0x90]',
            0x51D65A: 'call eax',
            0x51D6A2: 'call 0x53a560',
            0x51D6A7: 'fstp dword ptr [ebp - 0x168]',
            0x51D6C2: 'mov eax, dword ptr [edx + 0x90]',
            0x51D6C8: 'call eax',
            0x51D6D0: 'call 0x487d60',
            0x51D753: 'fld dword ptr [ebp - 0x168]',
            0x51D759: 'fcomp qword ptr [0x107e428]',
            0x51D75F: 'fnstsw ax',
            0x51D761: 'test ah, 5',
            0x51D764: 'jp 0x51e185',
            0x51D798: 'add eax, 0x454',
            0x51D7B7: 'mov edx, dword ptr [ebp - 0x1a0]',
            0x51D7D7: 'call 0x53b6d0',
            0x51D7DC: 'fstp dword ptr [ebp - 0x1a8]',
            0x51D7F8: 'fcomp qword ptr [0x107e498]',
            0x51D800: 'test ah, 1',
            0x51D803: 'jne 0x51da26',
            0x51D80F: 'fcomp qword ptr [0x107ec60]',
            0x51D817: 'test ah, 0x41',
            0x51D81A: 'jp 0x51da26',
            0x4D3E14: 'call 0x477f30',
            0x4D3E1B: 'fstp dword ptr [ebp - 0x10]',
            0x4D3E21: 'call 0x487d60',
            0x4D3E28: 'fstp dword ptr [ebp + 0xc]',
            0x4D3E2E: 'call 0x487d60',
            0x4D3E4A: 'call 0x4cc790',
            0x4D3E4F: 'fstp dword ptr [ebp - 8]',
            0x4D3E5B: 'call 0xfe0eb6',
            0x4D3E63: 'fstp dword ptr [ebp - 0x50]',
            0x4D3E6F: 'fmul qword ptr [0x107ec60]',
            0x4D3E75: 'fdiv qword ptr [0x107ec58]',
            0x4D3E7B: 'fstp dword ptr [ebp - 4]',
            0x4D3E81: 'fcomp qword ptr [0x111e340]',
            0x4D3E89: 'test ah, 1',
            0x4D3E8C: 'jne 0x4d3ea7',
            0x4D3E91: 'fcomp qword ptr [0x107e558]',
            0x4D3E99: 'test ah, 0x41',
            0x4D3E9C: 'jp 0x4d3ea7',
            0x4D3E9E: 'mov eax, 0xe',
            0x4D3EAA: 'fcomp qword ptr [0x107e558]',
            0x4D3EB2: 'test ah, 0x41',
            0x4D3EB5: 'jne 0x4d3ece',
            0x4D3EBA: 'fcomp qword ptr [0x107ec60]',
            0x4D3EC2: 'test ah, 0x41',
            0x4D3EC5: 'jp 0x4d3ece',
            0x4D3EC7: 'mov eax, 0xf',
            0x4D3ECE: 'xor eax, eax',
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
    reals(
        c,
        {
            **{v[4]: 10.8 if k == '背框前置' else 1.5 for k, v in TESTS.items()},
            0x4D3E6F: 180,
            0x4D3E75: single(pi),
            0x4D3E81: 0,
            0x4D3E91: 90,
            0x4D3EAA: 90,
            0x4D3EBA: 180,
            0x53B715: 180,
            0x53B71B: single(pi),
            0x51D7F8: 30,
            0x51D80F: 180,
        },
    )
    witnesses(
        c,
        {
            159188: 'v4 = *this - *a3;',
            161481: '*a2 = *(this + 303);',
            161491: '*a2 = *(this + 274);',
            200875: 'sub_477F30(&a7, v12, &a4);',
            200876: 'v12[1] = 0.0;',
            200881: 'v13 = sub_4CC790(v12, &a1);',
            200882: 'v10 = acos(v13);',
            200884: 'if ( v14 >= 0.0 && v14 <= 90.0 )',
            200886: 'if ( v14 <= 90.0 || v14 > 180.0 )',
            230994: 'sub_53A560(',
            231001: 'v113 = v2;',
            231012: '13 > 10.8) || *(_BYTE *)(*((_DWORD *)v128 + 10) + 2340) != 0 )',
            231015: 'v31 = sub_B323E0(&v40, "BALL");',
            231023: ')(a1 + 1212), *(_DWORD *)(a1 + 1216), *(_DWORD *)(a1 + 1220));',
            231025: 'if ( v109 >= 1.5 )',
            231258: '*(_DWORD *)(a1 + 1220)) == 14',
            231259: '|| *(_BYTE *)(*((_DWORD *)v128 + 10) + 2340) != 0 )',
            231262: 'v26 = sub_B323E0(&v37, "BALL");',
            231270: ')(a1 + 1212), *(_DWORD *)(a1 + 1216), *(_DWORD *)(a1 + 1220));',
            231272: 'if ( v90 >= 1.5 )',
            231474: 'sub_53A560(',
            231482: 'if ( v73 >= 1.5 )',
            231565: ')(a1 + 1212), *(_DWORD *)(a1 + 1216), *(_DWORD *)(a1 + 1220));',
            231568: 'sub_487D60(v60);',
            231584: 'if ( v67 >= 1.5 )',
            231627: '*(float *)(a1 + 1108),',
            231632: 'if ( v58 < 30.0 || v58 > 180.0 )',
            231887: ')(a1 + 1212), *(_DWORD *)(a1 + 1216), *(_DWORD *)(a1 + 1220));',
            231890: 'if ( v124 >= 1.5 )',
            244645: 'v6[1] = 0.0;',
            244646: 'sub_487D10(v6);',
            245238: 'v8 = sub_4CC790(&a1, &a4);',
            245239: 'v7 = acos(v8);',
        },
    )


def report(c, record, check):
    verify(c)
    for route, (source, *pcs) in TESTS.items():
        record('steal-distance', route, source, *map(hx, pcs))
    for limit, ulp in product((30, 90, 180), (-1, 0, 1)):
        a = neighbor(limit, ulp)
        record('steal-angle', limit, ulp, compact(a), int(band(a)), sector(a))
    for route in ('背框', '假動作', '滑停', '一般', '過三'):
        cases = (
            product((0, 14, 15), range(2), (neighbor(10.8, -1), single(10.8)))
            if route in ('背框', '假動作')
            else [(None, 0, 0)]
        )
        for code, extra, h in cases:
            for delta in (-1, 0, 1):
                gap = neighbor(1.5, delta)
                result = evaluate(route, gap, code=code, hoop=h, extra=extra)
                record(
                    'steal-reach',
                    route,
                    code,
                    extra,
                    compact(h),
                    compact(gap),
                    delta,
                    result.result,
                    result.flag,
                )
    rows = table('支', '自己 Z', '對方 Z', '對方 BALL Z', '角', '碼', '取樣', 'd', '結果')
    reference = (0, 0, 10)
    for route, (z, k), extra in product(
        ('一般', '滑停', '背框', '假動作', '過三'), ((1, 1.6), (1.6, 1), (-1, -0.9)), range(2)
    ):
        player, ball = vec((0, 0, z)), vec((0, 2, k))
        r = measure(
            route, player, ZERO, hoop=reference, ball=ball, forward=(0, 0, 1), axis=(1, 0, 0), extra=extra
        )
        record(
            'steal-geometry',
            route,
            fmt(player),
            fmt(ZERO),
            fmt(ball),
            fmt(reference),
            compact(distance(player, ZERO)),
            compact(distance(player, ball)),
            10,
            number(r.angle),
            r.sector,
            extra,
            r.source,
            number(r.gap),
            r.result,
        )
        if not extra:
            rows.append(
                row(
                    route,
                    compact(z),
                    0,
                    compact(k),
                    number(r.angle),
                    r.sector or '',
                    r.source,
                    number(r.gap),
                    r.result,
                )
            )
    document(
        'space',
        '1.5 量到人，還是量到手邊的球？',
        [
            [
                '## 六個回傳，五個範圍判斷',
                '',
                '每次 `53A560` 都把向量差 Y 清零，取 XZ 長度。C 列為 void，`v2` 看起來還是 +1332；PE **每次另存 ST(0)**。`steal-distance` 從來源、呼叫、保存到比較逐一核對。以下 R 是對方角色，L+356 是本例的參考點。',
                '',
                '* 過三、滑停、一般：R.v35 取 R+1212；過三和一般另有 v36，但不是測距點。',
                '* 背框、假動作：先 `4D3E00`，取 `自己−對方` 和 `參考點−對方` 的平面角（後者送入前已先三軸正規化）。0…90° 回 14，>90…180° 回 15。**假動作**要 14 或 R+2340 非零。**背框**要非零碼、另量參考點到 R 的 dXZ > double 10.8、R+2340 非零，三者任一即可。`float(10.8)` 已略大於 10.8。',
                '* 過了才從 R 取 `BALL` 節點和自己量，不是 B+1212，也不是 R+1212。五支都要 dXZ **嚴格 < 1.5** 才近。背框前置的第六次距離不是這個半徑。',
            ],
            [
                '## 固定角色位置，另給節點',
                '',
                'R 在原點，參考點 (0,0,10)，自己 (0,0,Z)，BALL=(0,2,Z)，R+2340=0。一般支另外給 R+1096=(0,0,1)、自己 +1108=(1,0,0)。數值獨立給定，不是從 SAP 推世界座標。',
                *rows,
                '',
                '一般支近時 `51D7D7 → 53B6D0` 比 R.v36 的 **R+1096**（先正規化）與 **自己 +1108**，兩者再正規化。不清 Y，也不是用兩人連線。30°、180° 都在[同一欄](steal-odds.md)。`steal-angle` 用相鄰 float 分開驗這個範圍和前置 14/15。只算有限值，不把 acos 域外補成 0°。',
            ],
        ],
        check,
    )
