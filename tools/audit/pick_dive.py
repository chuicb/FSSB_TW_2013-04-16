"""Recover all 32 physical sites, including the zero-argument outcomes hidden behind C goto labels."""

from itertools import product

from client import instructions, require, row, single, table
from creation_ui import csv, witnesses
from loose_ball import DIVES, STEAL_TEST, dive_comparisons, dive_flag
from opening_probe import compact
from passing_probe import hx, ins
from passing_ranges import neighbor
from pick_box import SPECIAL
from pick_probe import arguments, document

TABLES = {
    'pick-skills': 'skill P mode bit testVA writeVA shopRow name reads',
    'pick-divers': 'ball role S8 group no C1516 C1520 reach4C86C0 poll12',
    'pick-dive': 'path F30 F43 divisor remainder no last callVA name',
    'pick-extent': 'flag1348 Y deltaY dXZ deltaD arm checkDistance last',
    'pick-alternate': 'P80 limit Y dXZ deltaD last',
}
SKILLS = {
    'S8': (0x4D18F8, 0x4D19C6),
    'S18': (0x4CCAFE, 0x4CCB48),
    'S63': (0x4A21CE,),
    'F6': (0x4E0D1D, 0x527053),
    'F30': (0x4C8841, 0x4C887B, 0x4C88EF, 0x4C895C, 0x4C8A32, 0x4C8A9F, 0x4C8B7E, 0x4C8BEB, 0x4C8C72, 0x4C8CDF),
    'F43': (0x4C8855, 0x4C888F, 0x4C8903, 0x4C8996, 0x4C8A46, 0x4C8AD9, 0x4C8B92, 0x4C8C25, 0x4C8C86, 0x4C8D19),
}
# In PE order: both skills (3), only F30 (2), only F43 (2), neither (1).
SITES = {
    '球3': (0x4C891D, 0x4C8933, 0x4C8949, 0x4C8976, 0x4C8986, 0x4C89B0, 0x4C89C0, 0x4C89D0),
    '過高': (0x4C8A60, 0x4C8A76, 0x4C8A8C, 0x4C8AB9, 0x4C8AC9, 0x4C8AF3, 0x4C8B03, 0x4C8B13),
    '範圍內': (0x4C8BAC, 0x4C8BC2, 0x4C8BD8, 0x4C8C05, 0x4C8C15, 0x4C8C3F, 0x4C8C4F, 0x4C8C5F),
    '太遠': (0x4C8CA0, 0x4C8CB6, 0x4C8CCC, 0x4C8CF9, 0x4C8D09, 0x4C8D33, 0x4C8D43, 0x4C8D53),
}


def entrance(ball, role, s8, *, phase=1, b1338=0):
    return bool(s8 and ((ball == 2 and role in (2, 3)) or (ball == 1 and phase != 4 and b1338)))


def poll(group, no, previous=0, subcode=0):
    if previous == 9 and 186 <= subcode <= 193:
        return False
    return group in (1, 2, 54) or group == 4 and no in SPECIAL


def options(f30, f43):
    return ((5,) if f30 else ()) + ((6,) if f43 else ()) + (4,)


def pick(f30, f43, raw=None):
    choices = options(f30, f43)
    if len(choices) == 1:
        return choices[0]
    require(raw is not None and 0 <= raw <= 32767, 'AEAA00 draw')
    return choices[raw % len(choices)]


def area(ball, y, distance, lowered=False):
    """State reread *inside* 4C86C0. Ball 3 here need not be reachable from the outer switch."""
    if ball == 3:
        return '球3', 0
    if ball != 2:
        return None, None
    last = dive_flag(DIVES, y, distance, lowered=lowered)
    if single(y) > single(0.9 if lowered else 1.2):
        return '過高', last
    return ('範圍內' if last else '太遠'), last


def verify(c):
    dive_comparisons(c)
    require(STEAL_TEST.to_bytes(4, 'little') not in c.pe, '4C8DF0 absolute VA')
    instructions(
        c,
        {
            0x4D18B2: 'cmp dword ptr [ecx + 0x4f8], 1',
            0x4D18D1: 'cmp dword ptr [ebp - 8], 4',
            0x4D18D5: 'je 0x4d195d',
            0x4D18E4: 'movzx ecx, byte ptr [eax + 0x53a]',
            0x4D18ED: 'je 0x4d190d',
            0x4D18F8: 'movzx ecx, byte ptr [eax + 0x2a8]',
            0x4D1906: 'call 0x4c86c0',
            0x4D1977: 'cmp dword ptr [ecx + 0x4f8], 3',
            0x4D197E: 'jne 0x4d1991',
            0x4D198C: 'jmp 0x4d1a5e',
            0x4D199A: 'cmp dword ptr [edx + 0x4f8], 2',
            0x4D19A1: 'jne 0x4d19de',
            0x4D19A6: 'mov ecx, dword ptr [eax + 0x5a4]',
            0x4D19AF: 'cmp dword ptr [ebp - 0x18], 2',
            0x4D19B3: 'jl 0x4d19d9',
            0x4D19B5: 'cmp dword ptr [ebp - 0x18], 3',
            0x4D19B9: 'jle 0x4d19bd',
            0x4D19C6: 'movzx ecx, byte ptr [eax + 0x2a8]',
            0x4D19CF: 'je 0x4d19d9',
            0x4D19D4: 'call 0x4c86c0',
            0x4C86CC: 'cmp dword ptr [eax + 0x5ec], 9',
            0x4C86D3: 'jne 0x4c876c',
            0x4C86DC: 'movzx edx, byte ptr [ecx + 0x5f0]',
            0x4C86E3: 'cmp edx, 0xba',
            0x4C86E9: 'je 0x4c8767',
            0x4C86F5: 'cmp ecx, 0xbb',
            0x4C86FB: 'je 0x4c8767',
            0x4C8707: 'cmp eax, 0xbc',
            0x4C870C: 'je 0x4c8767',
            0x4C8718: 'cmp edx, 0xbd',
            0x4C871E: 'je 0x4c8767',
            0x4C872A: 'cmp ecx, 0xbe',
            0x4C8730: 'je 0x4c8767',
            0x4C873C: 'cmp eax, 0xbf',
            0x4C8741: 'je 0x4c8767',
            0x4C874D: 'cmp edx, 0xc0',
            0x4C8753: 'je 0x4c8767',
            0x4C875F: 'cmp ecx, 0xc1',
            0x4C8765: 'jne 0x4c876c',
            0x4C8767: 'jmp 0x4c8d63',
            0x4C876F: 'cmp dword ptr [edx + 0x5dc], 1',
            0x4C8776: 'je 0x4c8811',
            0x4C877F: 'cmp dword ptr [eax + 0x5dc], 2',
            0x4C8786: 'je 0x4c8811',
            0x4C878F: 'cmp dword ptr [ecx + 0x5dc], 4',
            0x4C8796: 'jne 0x4c8801',
            0x4C87A2: 'cmp eax, 0x24',
            0x4C87A5: 'je 0x4c8811',
            0x4C87B1: 'cmp edx, 0x23',
            0x4C87B4: 'je 0x4c8811',
            0x4C87C0: 'cmp ecx, 0x1f',
            0x4C87C3: 'je 0x4c8811',
            0x4C87CF: 'cmp eax, 0x20',
            0x4C87D2: 'je 0x4c8811',
            0x4C87DE: 'cmp edx, 0x29',
            0x4C87E1: 'je 0x4c8811',
            0x4C87ED: 'cmp ecx, 0x2d',
            0x4C87F0: 'je 0x4c8811',
            0x4C87FC: 'cmp eax, 0x2e',
            0x4C87FF: 'je 0x4c8811',
            0x4C8804: 'cmp dword ptr [ecx + 0x5dc], 0x36',
            0x4C880B: 'jne 0x4c8d63',
        },
    )
    instructions(
        c,
        {
            0x4C8833: 'call 0x541b60',
            0x4C8841: 'movzx eax, byte ptr [edx + 0x2fe]',
            0x4C884A: 'je 0x4c8872',
            0x4C8855: 'movzx eax, byte ptr [edx + 0x30b]',
            0x4C885E: 'je 0x4c8872',
            0x4C8860: 'call 0xaeaa00',
            0x4C8866: 'mov ecx, 3',
            0x4C886B: 'idiv ecx',
            0x4C887B: 'movzx ecx, byte ptr [eax + 0x2fe]',
            0x4C8884: 'jne 0x4c889a',
            0x4C888F: 'movzx ecx, byte ptr [eax + 0x30b]',
            0x4C8898: 'je 0x4c88ae',
            0x4C889A: 'call 0xaeaa00',
            0x4C889F: 'and eax, 0x80000001',
            0x4C88AB: 'mov dword ptr [ebp - 4], eax',
            0x4C88CE: 'call eax',
            0x4C88D9: 'cmp dword ptr [edx + 0x4f8], 3',
            0x4C88E0: 'jne 0x4c89da',
            0x4C88F8: 'je 0x4c8953',
            0x4C890C: 'je 0x4c8953',
            0x4C890E: 'cmp dword ptr [ebp - 4], 0',
            0x4C8912: 'jne 0x4c8924',
            0x4C8924: 'cmp dword ptr [ebp - 4], 1',
            0x4C8928: 'jne 0x4c893a',
            0x4C893A: 'cmp dword ptr [ebp - 4], 2',
            0x4C893E: 'jne 0x4c894e',
            0x4C8965: 'je 0x4c898d',
            0x4C8967: 'cmp dword ptr [ebp - 4], 0',
            0x4C896B: 'jne 0x4c897d',
            0x4C899F: 'je 0x4c89c7',
            0x4C89A1: 'cmp dword ptr [ebp - 4], 0',
            0x4C89A5: 'jne 0x4c89b7',
            0x4C89D5: 'jmp 0x4c8d58',
            0x4C89E3: 'cmp dword ptr [ecx + 0x4f8], 2',
            0x4C89EA: 'jne 0x4c8d58',
            0x4C89F0: 'fld dword ptr [0x107e4a0]',
            0x4C8A02: 'movzx ecx, byte ptr [eax + 0x544]',
            0x4C8A0D: 'fld dword ptr [0x107ddc4]',
            0x4C8A1C: 'fcompp',
            0x4C8A20: 'test ah, 5',
            0x4C8A23: 'jp 0x4c8b1d',
        },
    )
    instructions(
        c,
        {
            0x4C8A3B: 'je 0x4c8a96',
            0x4C8A4F: 'je 0x4c8a96',
            0x4C8A51: 'cmp dword ptr [ebp - 4], 0',
            0x4C8A55: 'jne 0x4c8a67',
            0x4C8A67: 'cmp dword ptr [ebp - 4], 1',
            0x4C8A6B: 'jne 0x4c8a7d',
            0x4C8A7D: 'cmp dword ptr [ebp - 4], 2',
            0x4C8A81: 'jne 0x4c8a91',
            0x4C8AA8: 'je 0x4c8ad0',
            0x4C8AAA: 'cmp dword ptr [ebp - 4], 0',
            0x4C8AAE: 'jne 0x4c8ac0',
            0x4C8AE2: 'je 0x4c8b0a',
            0x4C8AE4: 'cmp dword ptr [ebp - 4], 0',
            0x4C8AE8: 'jne 0x4c8afa',
            0x4C8B18: 'jmp 0x4c8d58',
            0x4C8B1D: 'fldz',
            0x4C8B1F: 'fstp dword ptr [ebp - 0xc]',
            0x4C8B59: 'call 0x53a560',
            0x4C8B5E: 'fstp dword ptr [ebp - 0x18]',
            0x4C8B64: 'fcomp qword ptr [0x107ebe8]',
            0x4C8B6F: 'jp 0x4c8c69',
            0x4C8B87: 'je 0x4c8be2',
            0x4C8B9B: 'je 0x4c8be2',
            0x4C8B9D: 'cmp dword ptr [ebp - 4], 0',
            0x4C8BA1: 'jne 0x4c8bb3',
            0x4C8BB3: 'cmp dword ptr [ebp - 4], 1',
            0x4C8BB7: 'jne 0x4c8bc9',
            0x4C8BC9: 'cmp dword ptr [ebp - 4], 2',
            0x4C8BCD: 'jne 0x4c8bdd',
            0x4C8BF4: 'je 0x4c8c1c',
            0x4C8BF6: 'cmp dword ptr [ebp - 4], 0',
            0x4C8BFA: 'jne 0x4c8c0c',
            0x4C8C2E: 'je 0x4c8c56',
            0x4C8C30: 'cmp dword ptr [ebp - 4], 0',
            0x4C8C34: 'jne 0x4c8c46',
            0x4C8C64: 'jmp 0x4c8d58',
            0x4C8C7B: 'je 0x4c8cd6',
            0x4C8C8F: 'je 0x4c8cd6',
            0x4C8C91: 'cmp dword ptr [ebp - 4], 0',
            0x4C8C95: 'jne 0x4c8ca7',
            0x4C8CA7: 'cmp dword ptr [ebp - 4], 1',
            0x4C8CAB: 'jne 0x4c8cbd',
            0x4C8CBD: 'cmp dword ptr [ebp - 4], 2',
            0x4C8CC1: 'jne 0x4c8cd1',
            0x4C8CE8: 'je 0x4c8d10',
            0x4C8CEA: 'cmp dword ptr [ebp - 4], 0',
            0x4C8CEE: 'jne 0x4c8d00',
            0x4C8D22: 'je 0x4c8d4a',
            0x4C8D24: 'cmp dword ptr [ebp - 4], 0',
            0x4C8D28: 'jne 0x4c8d3a',
            0x4C8D5B: 'fldz',
            0x4C8D5D: 'fstp dword ptr [edx + 0x758]',
            0x4C8DFC: 'cmp dword ptr [eax + 0x5dc], 1',
            0x4C8E08: 'cmp dword ptr [ecx + 0x5dc], 2',
            0x4C8E25: 'call edx',
            0x4C8E37: 'call 0x541b60',
            0x4C8E6F: 'call 0x5106b0',
            0x4C8E82: 'cmp dword ptr [edx + 0x4f8], 2',
            0x4C8ECB: 'call 0x53a560',
            0x4C8EDC: 'fild dword ptr [ecx + 0x50]',
            0x4C8EDF: 'fmul qword ptr [0x107ebf0]',
            0x4C8EE5: 'fstp dword ptr [ebp - 0x14]',
            0x4C8EF5: 'jne 0x4c8f07',
            0x4C8F00: 'call 0x4e1910',
            0x4C8F10: 'call 0x4e1910',
        },
    )
    witnesses(
        c,
        {
            199797: '680',
            199816: 'case 3',
            199821: '680',
            199822: '4C86C0',
            195780: '1516',
            195788: '193',
            195799: '54',
            195800: '340',
            195802: '541B60',
            195803: '766',
            195805: '% 3',
            195809: '% 2',
            195812: '1272',
            195842: '1880',
            195846: '1348',
            195876: '53A560',
            195877: '0.0 >=',
            195912: '5u, 1',
            195934: '4u, 1',
            195971: '0.03',
            195972: '(float)0.0',
            195980: '5106B0',
        },
    )
    numbers = (5, 6, 4, 5, 4, 6, 4, 4)
    arguments(
        c,
        DIVES,
        {
            pc: (n, int(path == '範圍內'))
            for path, sites in SITES.items()
            for pc, n in zip(sites, numbers, strict=True)
        },
    )
    arguments(c, STEAL_TEST, {0x4C8F00: (4, 1), 0x4C8F10: (4, 0)})


def flags(c, shop, decoded, record):
    rows = table('槽', 'P+', '模式:位', '寫 1', '同號名稱', '首讀例')
    for label, reads in SKILLS.items():
        s = label[0] == 'S'
        slot = int(label[1:])
        p = slot + (672 if s else 736)
        mode = (3 if s else 0) + slot // 32
        bit = decoded[mode][slot]
        line, name = shop[2 if s else 3, slot]
        require(bit.bit == slot % 32 and all(ins(c, v)[2].endswith(f'+ {p:#x}]') for v in reads), label)
        record(
            'pick-skills', label, p, mode, bit.bit, hx(bit.test), hx(bit.op), line, name, csv(map(hx, reads))
        )
        rows.append(row(label, p, f'{mode}:{bit.bit}', hx(bit.op), name, hx(reads[0])))
    return rows


def report(c, shop, decoded, motions, record, check):
    verify(c)
    for b, r, s, (g, n), (prev, sub) in product(
        (1, 2, 3),
        range(1, 4),
        range(2),
        ((1, 19), (2, 25), (4, 10), (4, 31), (23, 4), (29, 1), (30, 20), (54, 1)),
        ((0, 0), (9, 185), (9, 186), (9, 193), (9, 194)),
    ):
        ok = entrance(b, r, s)
        record('pick-divers', b, r, s, g, n, prev, sub, int(ok), int(ok and poll(g, n, prev, sub)))
    rows = table('F30', 'F43', '餘數', '號', '球 3', '球 2 高', '球 2 近', '球 2 遠')
    i = 0
    for a, b in ((1, 1), (1, 0), (0, 1), (0, 0)):
        choices = options(a, b)
        ask = len(choices) > 1
        for rem, no in enumerate(choices):
            (anim,) = motions[23, no]
            require(pick(a, b, rem) == no, anim.name)
            for path, sites in SITES.items():
                record(
                    'pick-dive',
                    path,
                    a,
                    b,
                    len(choices) if ask else '',
                    rem if ask else '',
                    no,
                    int(path == '範圍內'),
                    hx(sites[i]),
                    anim.name,
                )
            rows.append(row(a, b, rem if ask else '不抽', no, *(hx(sites[i]) for sites in SITES.values())))
            i += 1
    for lower, dy, dd in product(range(2), (-1, 0, 1), (-1, 0, 1)):
        y = neighbor(0.9 if lower else 1.2, dy)
        d = neighbor(2.4, dd)
        path, last = area(2, y, d, lower)
        record('pick-extent', lower, compact(y), dy, compact(d), dd, path, int(path != '過高'), last)
    for value, dy, dd in product((40, 50, 80, 90), (-1, 0, 1), (-1, 0, 1)):
        limit = single(value * 0.03)
        d = neighbor(limit, dd)
        y = neighbor(1.8, dy)
        last = dive_flag(STEAL_TEST, y, d, steal=value)
        record(
            'pick-alternate',
            value,
            compact(limit),
            compact(y),
            compact(d),
            dd,
            last if last is not None else '',
        )
    document(
        'dive',
        '撲球：太高、太遠仍有動作嗎？',
        [
            [
                '## 先到技能入口，再清按鍵',
                '',
                '限 `4D18A0` 的球 2 分支。角色欄 C+1444 在 2…3，P+680 非零才呼 `4C86C0`。前置組號 C+1516:+1520 為 9:186…193 時擋下；當前組 1、2、54，或組 4 號 31/32/35/36/41/45/46 才問 [v85(12)](pick-held.md)。`4:10`、`29:1`、`30:20` 都不在裡面。命中先清，再決定抽不抽。',
                *flags(c, shop, decoded, record),
                '',
                '名稱是[技能旗](skill-flags.md)同號對讀，不表示同時持有或裝備合規。`pick-divers` 固定階段 1、B+1338=0。球 1 另有 +1338 非零、非階段 4、S8 到 `4D1906` 的支線；入口球 3 在 `4D198C` 離開。',
            ],
            [
                '## 八種組合，各有四個位置',
                '',
                'F30、F43 都開取 `AEAA00()%3`，只一個開取 `%2`，都沒開不抽。`4C88CE` 取得球座標後重讀球狀態。列出 32 處實際呼叫點，不數 C 的 goto。',
                *rows,
                '',
                '* **近**：球 2，B.y ≤ 1.2f（B+1348 非零改 .9f），且 XZ 距離 < 2.4f。只有這欄末參數 1。`4C8B59 → 53A560` 相減後把 Y 差也清零，再 `487D10`。L195877 的 0.0 不是實際回值。',
                '* 高度不過先到高欄，不算距離；距離等號屬遠。這兩欄**仍交同號，末參數 0**。若內部讀 3 亦交 0，但不據此聲稱前一站球 3 可直達。兩次讀值不變而為 1 時沒有這 32 呼。共用出口 `4C8D5D` 清 C+1880。',
                '* 末參數不是結果；見[角色先寫組](pick-request.md)、[Host 看什麼](pick-host.md)。',
            ],
            [
                '## 另一支的抄截欄不是主路撲球半徑',
                '',
                '`4C8DF0` 內限組 1、2，v85(12) 命中亦先清。球 Y>1.8f 另呼 `5106B0`；否則要球 2，XZ 距離 < `float(P+80×.03)` 交 `23:4,1`，等於或更遠交 0。`pick-alternate` 空格是沒有這兩呼。',
                '',
                '在此版本未找到指向 `4C8DF0` 的直接 E8，PE 也未見該 VA 的四 byte 小端常數。只核對函式內部，不以此排除所有間接路徑，更不拿它替換 `4D19D4`。',
            ],
        ],
        check,
    )
