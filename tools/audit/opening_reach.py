"""Read ST(0) across 53A560, not the apparent 3.0 in the decompiler's first condition at L225657."""

from itertools import product
from math import sqrt

from client import instructions, require, row, single, table
from clocks import number
from creation_ui import witnesses
from opening_probe import compact, document
from shot_inputs import formula, sites

TABLES = {
    'opening-reach-calls': 'helper source site line a1 load1 a2 load2 expression',
    'opening-reach-state': 'pass5813C0 B1360 B1272 write1500 next returned',
    'opening-reach': 'jump56 rebound72 reach height high dx dz distance y vy side reachOK under over sideOK down firstFailure a3',
    'opening-x': 'target356 character1212 shifted difference accepted',
}


def next_call(allowed, blocked, state):
    if not allowed:
        return None, None, 0
    if blocked or state in (1, 3):
        return 17, '510D40', 0
    return 17, '510240', 1


def limits(jump, rebound):
    """Use the constants as widened single literals. Round the loads and both stored results."""
    a, b = single(jump), single(rebound)
    radius = single(((b * single(2.3) + a) / 4.5 * single(0.015) + single(1.06)) * single(1.04))
    height = single(((b * 3 + a) / 4 * single(0.015) + single(2.8)) * single(1.03))
    return radius, max(single(3.1), height)


def facing(target, x):
    positive = single(target) > 0
    moved = single(single(target) + single(0.3 if positive else -0.3))
    delta = single(moved - single(x))
    return moved, delta, int(delta >= 0 if positive else delta < 0)


def checks(radius, height, distance, y, vy, side):
    values = (radius > distance, y < height + single(0.6), y > 3, bool(side), vy <= 0)
    stop = next(
        (
            pc
            for pc, ok in zip(('510129', '51013E', '51014D', '51015C', '51016C'), values, strict=True)
            if not ok
        ),
        None,
    )
    return *map(int, values), stop, int(stop is None)


def verify(c):
    require((c.u32(0x107E0E4 + 4 * 35), c.u32(0x107E0E4 + 4 * 46)) == (0x47C800, 0x47C990), 'B samples')
    literals = {
        0x107F3D8: 2.3,
        0x107E528: 4.5,
        0x107F3D0: 0.015,
        0x107F3C8: 1.06,
        0x107F218: 1.04,
        0x111E348: 3,
        0x107AB58: 4,
        0x107F3E0: 2.8,
        0x107F420: 1.03,
        0x107E420: 0.3,
        0x107F628: -0.3,
        0x107F3C0: 3.1,
        0x107E940: 0.6,
        0x111E340: 0,
    }
    require(
        all(number(c, a) == single(x) for a, x in literals.items())
        and number(c, 0x107E41C, 'f') == 3
        and number(c, 0x107F3B8, 'f') == single(3.1),
        'reach constants',
    )
    instructions(
        c,
        {
            0x50FF90: 'call 0x5813c0',
            0x50FF9A: 'jne 0x50ffa3',
            0x50FF9C: 'xor al, al',
            0x50FFAD: 'mov dword ptr [eax + 0x5dc], 0x11',
            0x50FFDF: 'fstp dword ptr [ebp - 0x20]',
            0x51000A: 'fstp dword ptr [ebp - 0x1c]',
            0x510016: 'cmp dword ptr [ecx + 0x550], 0',
            0x51001D: 'jne 0x510043',
            0x510028: 'cmp dword ptr [eax + 0x4f8], 3',
            0x51002F: 'je 0x510043',
            0x51003A: 'cmp dword ptr [edx + 0x4f8], 1',
            0x510041: 'jne 0x510056',
            0x510043: 'push 0',
            0x510045: 'push 1',
            0x51004A: 'call 0x510d40',
            0x51004F: 'xor al, al',
            0x51006E: 'mov eax, dword ptr [edx + 0x8c]',
            0x510074: 'call eax',
            0x51007E: 'mov dword ptr [ebp - 0x2c], edx',
            0x47C80A: 'add eax, 0x4bc',
            0x51009F: 'mov eax, dword ptr [edx + 0xb8]',
            0x5100A5: 'call eax',
            0x5100AF: 'mov dword ptr [ebp - 0xc], edx',
            0x47C99A: 'add eax, 0x498',
            0x5100BB: 'fcomp qword ptr [0x107f3c0]',
            0x5100C6: 'jp 0x5100d1',
            0x5100C8: 'fld dword ptr [0x107f3b8]',
            0x5100CE: 'fstp dword ptr [ebp - 0x1c]',
            0x5100D1: 'fld dword ptr [0x107e6f0]',
            0x5100D7: 'fstp dword ptr [ebp - 4]',
            0x5100DA: 'fld dword ptr [0x107e41c]',
            0x5100E0: 'fstp dword ptr [ebp - 4]',
            0x5100E6: 'add ecx, 0x4bc',
            0x510106: 'mov eax, dword ptr [ebp - 0x30]',
            0x51011A: 'call 0x53a560',
            0x51011F: 'fld dword ptr [ebp - 0x20]',
            0x510122: 'fcompp',
            0x510126: 'test ah, 0x41',
            0x510129: 'jne 0x51019c',
            0x51012B: 'fld dword ptr [ebp - 0x1c]',
            0x51012E: 'fadd qword ptr [0x107e940]',
            0x510134: 'fld dword ptr [ebp - 0x2c]',
            0x510137: 'fcompp',
            0x51013B: 'test ah, 5',
            0x51013E: 'jp 0x51019c',
            0x510140: 'fld dword ptr [ebp - 0x2c]',
            0x510143: 'fld dword ptr [ebp - 4]',
            0x510146: 'fcompp',
            0x51014A: 'test ah, 5',
            0x51014D: 'jp 0x51019c',
            0x510152: 'call 0x53bdf0',
            0x51015C: 'je 0x51019c',
            0x51015E: 'fld dword ptr [ebp - 0xc]',
            0x510161: 'fcomp qword ptr [0x111e340]',
            0x510169: 'test ah, 0x41',
            0x51016C: 'jp 0x51019c',
            0x510171: 'add edx, 0x64c',
            0x51018D: 'fstp dword ptr [ecx + 0x4c0]',
            0x510193: 'mov dword ptr [ebp - 0x14], 1',
            0x51019A: 'jmp 0x5101a3',
            0x51019C: 'mov dword ptr [ebp - 0x14], 0',
            0x5101A3: 'mov edx, dword ptr [ebp - 0x14]',
            0x5101A6: 'push edx',
            0x5101A7: 'mov eax, dword ptr [ebp - 0x24]',
            0x5101AA: 'push eax',
            0x5101AE: 'call 0x510240',
            0x5101B3: 'mov al, 1',
            0x5101E8: 'fstp dword ptr [ebp - 4]',
            0x510228: 'fstp dword ptr [ebp - 4]',
            0x51070C: 'call 0x5813c0',
            0x51072C: 'mov dword ptr [eax + 0x5dc], 0x11',
            0x51081E: 'call 0x510d40',
        },
    )
    instructions(
        c,
        {
            0x53A569: 'lea eax, [ebp + 0x14]',
            0x53A56D: 'lea ecx, [ebp - 0xc]',
            0x53A571: 'lea ecx, [ebp + 8]',
            0x53A574: 'call 0x477f30',
            0x53A579: 'fldz',
            0x53A57B: 'fstp dword ptr [ebp - 8]',
            0x53A581: 'call 0x487d10',
            0x53A589: 'ret 0x18',
            0x477F41: 'fsubr dword ptr [ecx]',
            0x477F4F: 'fsubr dword ptr [eax + 4]',
            0x477F5E: 'fsubr dword ptr [edx + 8]',
            0x487D1C: 'fld dword ptr [eax]',
            0x487D21: 'fmul dword ptr [ecx]',
            0x487D26: 'fld dword ptr [edx + 4]',
            0x487D2C: 'fmul dword ptr [eax + 4]',
            0x487D2F: 'faddp st(1)',
            0x487D34: 'fld dword ptr [ecx + 8]',
            0x487D3A: 'fmul dword ptr [edx + 8]',
            0x487D3D: 'faddp st(1)',
            0x487D42: 'fstp qword ptr [esp]',
            0x487D45: 'call 0xb33bf0',
            0x487D4D: 'fstp dword ptr [ebp - 8]',
            0x487D50: 'fld dword ptr [ebp - 8]',
            0x487D56: 'ret',
            0xB33BFC: 'call 0xfe0dc0',
            0x53BE02: 'add ecx, 0x164',
            0x53BE22: 'fld dword ptr [eax + 0x164]',
            0x53BE30: 'test ah, 0x41',
            0x53BE33: 'jne 0x53be79',
            0x53BE38: 'fadd qword ptr [0x107e420]',
            0x53BE3E: 'fstp dword ptr [ebp - 0x10]',
            0x53BE44: 'add ecx, 0x4bc',
            0x53BE52: 'call 0x477f30',
            0x53BE62: 'test ah, 5',
            0x53BE65: 'jp 0x53be6d',
            0x53BE6D: 'mov byte ptr [ebp - 0x45], 1',
            0x53BE7C: 'fadd qword ptr [0x107f628]',
            0x53BE82: 'fstp dword ptr [ebp - 0x10]',
            0x53BE88: 'add ecx, 0x4bc',
            0x53BE96: 'call 0x477f30',
            0x53BEA6: 'test ah, 5',
            0x53BEA9: 'jp 0x53beb1',
            0x53BEAB: 'mov byte ptr [ebp - 0x46], 1',
            0x53BEB1: 'mov byte ptr [ebp - 0x46], 0',
        },
    )
    witnesses(
        c,
        {
            225630: '5101C0',
            225633: '510200',
            225638: '510D40',
            225653: '3.099',
            225655: '3.0',
            225656: '53A560',
            225657: 'v15 > 3.0',
            225662: '304',
            225667: 'v18 = 0',
            225669: 'v14, v18',
            225670: 'return 1',
            244640: 'void',
            244645: 'v6[1] = 0.0',
            244646: '487D10',
            166808: 'B33BF0',
            950385: 'sqrt',
            245429: '356',
            245433: '< 0.0',
            245439: '>= 0.0',
            161482: '304',
            161566: '295',
            225914: '1348',
            225926: '1744',
        },
    )


def inputs(c, record):
    lines = [
        '## 先分出沒有這次比較的路',
        '',
        '沿 [50FF30](opening-toss.md)，以 P 和 C 互指為例。沒有通過 `5813C0` 不在這裡寫 C+1500。通過才寫 17，再取兩個計算值。',
        *table('人選通過', 'B+1360', '球狀態', '寫 1500', '去向', '本函式回值'),
    ]
    for case in product(range(2), range(2), (1, 2, 3, 4)):
        rec = (*case, *next_call(*case))
        record('opening-reach-state', *rec)
        if case == (0, 0, 2) or case[0] and (not case[1] or case[2] == 2):
            lines.append(row(*[v if v is not None else '—' for v in rec]))
    lines.extend(
        [
            '',
            '`510D40(1,0)` 是另一個動作處理，不是這裡的條件 0。走到 `5101AE` 的例子，無論給 `510240` 的末參數是 0 或 1，`50FF30` 自己都回 1。',
            '',
            '## 兩條算式，兩組相同的實參',
            '',
            '重用 [出手算式的比對方法](shot-inputs.md)，從 x87 堆疊和 C 分別讀式，保留實參的順序。a1=P+56 是彈跳力、a2=P+72 是籃板球（[能力表](abilities.md)）。',
            *table('函式', '呼叫者', '點', 'a1 讀點', 'a2 讀點', '算式（約）'),
        ]
    )
    helpers = {0x5101C0: 2, 0x510200: 2}
    methods = list(sites(c, helpers))
    require(
        len(methods) == 4 and {(a, b) for a, b, *_ in methods} == set(product(helpers, (0x50FF30, 0x5106B0))),
        'formula calls',
    )
    for target, caller, pc, (a, b), (line,) in methods:
        require((a.name, b.name) == ('P+56', 'P+72'), 'jump and rebound order')
        stmt = formula(c, target)
        record(
            'opening-reach-calls',
            f'{target:X}',
            f'{caller:X}',
            f'{pc:X}',
            line,
            a.name,
            f'{a.load:X}',
            b.name,
            f'{b.load:X}',
            stmt,
        )
        lines.append(row(f'{target:X}', f'{caller:X}', f'{pc:X}', f'{a.load:X}', f'{b.load:X}', stmt))
    lines.extend(
        [
            '',
            '下面把兩值叫 **r**、**h**，h 還要至少 3.1f。`5106B0` 也取這兩式，但另查 B+1304、+1348、C+2240、其他角色 +1744 等，不把後面的條件套給它。',
        ]
    )
    return lines


def geometry(record):
    lines = [
        '## 不是 r 大於 3',
        '',
        '反編譯 C L225656–225657 把 `53A560` 寫成沒有回值，接著是 `v15 > 3.0`。執行檔在這裡其實比較 **r > 水平距離**：',
        '',
        '1. 球 v35 `47C800` 取 B+1212 三分量，v46 `47C990` 取 B+1176 三分量。第二分量記為 y、vy。這不是 [剛拋球](opening-start.md) 寫的 B+1072、1144。',
        '2. `51011A → 53A560` 以球位置減 C+1212 的位置，`53A57B` 把中間分量清零，`487D10` 經 `B33BF0` 取平方和的平方根；末段 `487D4D / 50` 存回再載回，`53A589` 返回時結果在 ST(0)。',
        '3. `51011F` 載入 r，`510122 fcompp` 比的是 r 與上一個浮點結果。`510126` 的 `test ah,41h`、`510129 jne` 排除小於、等於或無序。**3.0 是下界 3 < y**，`5100DA / E0` 已覆寫同局部較早存的 1.8。',
        '',
        '另須 `53BDF0` 為真。取 L+356 的 x=t，C+1212 首分量 x。t>0 先加 0.3 再減 x，看差 ≥0；t≤0 先減 0.3 再減 x，看差 <0。**等於邊界只過一邊**。',
        *table('t', 'x', '位移後', '差', '通過'),
    ]
    for target in (-6, 0, 6):
        shifted, _, _ = facing(target, 0)
        for x in (shifted - 0.5, shifted, shifted + 0.5):
            s, d, a = facing(target, x)
            rec = (*map(compact, (target, x, s, d)), a)
            record('opening-x', *rec)
            lines.append(row(*rec))
    lines.extend(
        [
            '',
            '## 同樣的彈跳力，改哪一個值會翻面？',
            '',
            '依次問 **r>d**、**y<h+0.6f**、**3<y**、**53BDF0**、**vy≤0**。d 用球與角色的 x,z 差。為了單獨比較距離，表內側別當成給定；失敗列只給第一個分支點，TSV 五項則各自算，不當作都執行過。',
            *table('彈跳', '籃板', 'r', 'h', 'd', 'y', 'vy', '側', '先停點', '末參數'),
        ]
    )
    inputs = ((0, 0), (25, 25), (25, 50), (50, 25), (50, 50))
    cases = (
        (0, 0.7, 3.5, 0, 1),
        (1.5, 0, 3.5, 0, 1),
        (0.7, 0, 3, 0, 1),
        (0.7, 0, 4, 0, 1),
        (0.7, 0, 3.5, 0.1, 1),
        (0.7, 0, 3.5, 0, 0),
        (0.7, 0.7, 3.5, -1, 1),
    )
    for (a, b), (dx, dz, y, vy, side) in product(inputs, cases):
        r, h = limits(a, b)
        dx, dz, y, vy = map(single, (dx, dz, y, vy))
        d = single(sqrt(dx**2 + dz**2))
        result = checks(r, h, d, y, vy, side)
        record(
            'opening-reach',
            a,
            b,
            *map(compact, (r, h, single(h + single(0.6)), dx, dz, d, y, vy)),
            side,
            *result,
        )
        if (a, b) == (25, 25) or (dx, dz, y, vy, side) == (1.5, 0, 3.5, 0, 1):
            lines.append(
                row(
                    a,
                    b,
                    compact(r),
                    compact(h),
                    compact(d),
                    compact(y),
                    compact(vy),
                    side,
                    result[-2] or '—',
                    result[-1],
                )
            )
    lines.extend(
        [
            '',
            '在 25、25 那組，r 還不到 3；d=0.7 的第一例仍能給 **1**。此時先抄球的當前位置到 C+1612 並清 C+1216。給 0 也會呼 `510240`，它會[重寫那組位置](opening-tip.md)。這個值只是一個待傳的條件，不能當成取得球權。',
            '表：`opening-reach-state`、`opening-reach-calls`、`opening-x`、`opening-reach`。輸入依單精度存值；`high` 列出上界的單精度近似，實際比較前 `51012E` 未另存成單精度。',
        ]
    )
    return lines


def report(c, record, check):
    verify(c)
    document('reach', '跳球的距離：反編譯那個 3.0 在比什麼？', [inputs(c, record), geometry(record)], check)
