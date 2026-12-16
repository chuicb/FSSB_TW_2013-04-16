"""Read the nine rows installed by Game. Connect the fourth component to 4CBF20, not to the style roll."""

import re
from collections import Counter
from itertools import product
from typing import NamedTuple

from block_draw import Stats, interval, rate, roll
from block_probe import document
from block_second import attempt
from client import instructions, require, row, table
from creation_ui import csv, witnesses
from opening_probe import census
from passing_probe import hx, ins, literal
from steal_adjust import consult, find, standing
from steal_probe import number

TABLES = {
    'block-defaults': 'row line callVA kind tLo tHi gapLo gapHi C2168 C2172 C2176 C2180 loads',
    'block-bonus': 'callVA fn loadVA fromCopy fromRow fromC',
    'block-margin': 'kind clock gap row C2168 C2172 C2176 C2180',
    'block-keep': 'order L752 L756 code t allow consult row writeVA active values near x passed second',
    'block-hundred': 'source C2180 callVA h odd count lo hi firstMiss follow',
}
MAX = 0xFFFFFFFF
ZERO = (0.0,) * 4


class Bonus(NamedTuple):
    kind: int
    low: int
    high: int
    first: int
    last: int
    values: tuple


class Setting(NamedTuple):
    active: bool = False
    values: tuple = ZERO


def extract(c):
    """One straight-line constructor. Read all nine arguments from both inputs, in argument order."""
    args = []
    reads = []
    i = 0
    for pc, op, z in c.asm(0xB0A580):
        if op == 'fld':
            _, _, ty, v = literal(c, pc)
            require(
                ty == 'f'
                and ins(c, pc, -1)[1:] == ('push', 'ecx')
                and ins(c, pc, 1)[1:] == ('fstp', 'dword ptr [esp]'),
                'real push',
            )
            reads.append(pc)
            args.append(v)
        elif op == 'push' and z not in ('ecx', 'ebp'):
            args.append(int(z, 0))
        elif op == 'call':
            line = 929769 + i
            m = re.fullmatch(r'\s*(?:return )?sub_B0A880\(this, (.*)\);', c.lines[line])
            require(m and z == '0xb0a880' and len(reads) == 4 and len(args) == 9, 'nine arguments')
            values = tuple(reversed(args))
            require(values == tuple(map(float, m[1].split(', '))), 'C and PE')
            yield line, pc, tuple(reversed(reads)), Bonus(*values[:4], values[4] & MAX, values[5:])
            i += 1
            reads = []
            args = []
        else:
            require(not op.startswith('j'), 'no conditional rules')
    require(i == 9 and not args, 'nine defaults')


def uses(c):
    slots = ['dword ptr [eax]', 'dword ptr [eax + 4]', 'dword ptr [eax + 8]', 'dword ptr [eax + 0xc]']
    for p in sorted(c.xrefs({0x545460})[0x545460]):
        q, op, z = ins(c, p, 1)
        require(op == 'fld' and z in slots and ins(c, p, 2)[1] == 'fstp', 'first use of copy')
        off = 4 * slots.index(z)
        yield p, c.fn_at(p), q, off, 20 + off, 2168 + off


def refresh(old, rules, a, b, code, clock, *, enabled=True):
    """Team 1, small scores, 6604 with the other gates open. Consult is not a clear."""
    if not consult(standing(1, a, b), enabled=enabled):
        return False, None, None, old
    i = find(rules, code, clock, abs(a - b))
    if i is not None:
        return True, i, 0xA3D67C, Setting(True, rules[i - 1].values)
    return (True, None, 0xA3D6BB, Setting()) if old.active else (True, None, None, old)


def verify(c):
    require(c.vt['CLogicLayer_Game'] == 0x10B00D4, 'Game')
    census(
        c,
        {
            0xB0A350: (0xA0B3BE,),
            0xB0A580: (0xB0A3BE,),
            0xB0A880: (
                0xB0A5C2,
                0xB0A602,
                0xB0A63F,
                0xB0A67C,
                0xB0A6B6,
                0xB0A6F0,
                0xB0A72A,
                0xB0A764,
                0xB0A79E,
            ),
            0xB0A7B0: (),
            0xB0AAA0: (0xB0A85E, 0xB0A957),
            0xB0A970: (0xA3D63C,),
            0xB0A320: (0xB0AA1D,),
        },
    )
    instructions(
        c,
        {
            0xA0A517: 'mov dword ptr [ecx], 0x10b00d4',
            0xA0B39B: 'push 8',
            0xA0B3B6: 'je 0xa0b3cb',
            0xA0B3BE: 'call 0xb0a350',
            0xA0B3F1: 'mov dword ptr [edx + 0x3fc], eax',
            0xB0A395: 'call 0xb0aa40',
            0xB0A3B9: 'mov dword ptr [ecx], edx',
            0xB0A3BE: 'call 0xb0a580',
            0xB0A8A8: 'push 0x24',
            0xB0A8C5: 'call 0xb0a150',
            0xB0A8ED: 'je 0xb0a95c',
            0xB0A8EF: 'mov edx, dword ptr [ebp + 0x18]',
            0xB0A8F2: 'push edx',
            0xB0A8F3: 'mov eax, dword ptr [ebp + 0x14]',
            0xB0A8F6: 'push eax',
            0xB0A8F7: 'mov ecx, dword ptr [ebp + 0x10]',
            0xB0A8FA: 'push ecx',
            0xB0A8FB: 'mov edx, dword ptr [ebp + 0xc]',
            0xB0A8FE: 'push edx',
            0xB0A8FF: 'movzx eax, word ptr [ebp + 8]',
            0xB0A903: 'push eax',
            0xB0A904: 'mov ecx, dword ptr [ebp - 0x10]',
            0xB0A907: 'call 0xb0a200',
            0xB0A90D: 'fld dword ptr [ebp + 0x28]',
            0xB0A914: 'fld dword ptr [ebp + 0x24]',
            0xB0A91B: 'fld dword ptr [ebp + 0x20]',
            0xB0A922: 'fld dword ptr [ebp + 0x1c]',
            0xB0A92B: 'call 0xb0a270',
            0xB0A933: 'mov edx, dword ptr [ecx]',
            0xB0A93B: 'mov ecx, dword ptr [eax]',
            0xB0A94C: 'lea ecx, [ebp - 0x10]',
            0xB0A953: 'push edx',
            0xB0A957: 'call 0xb0aaa0',
            0xB0A20E: 'mov word ptr [eax], cx',
            0xB0A217: 'mov dword ptr [edx + 4], eax',
            0xB0A220: 'mov dword ptr [ecx + 8], edx',
            0xB0A229: 'mov dword ptr [eax + 0xc], ecx',
            0xB0A232: 'mov dword ptr [edx + 0x10], eax',
            0xB0A27D: 'fstp dword ptr [eax + 0x14]',
            0xB0A286: 'fstp dword ptr [ecx + 0x18]',
            0xB0A28F: 'fstp dword ptr [edx + 0x1c]',
            0xB0A298: 'fstp dword ptr [eax + 0x20]',
            0xB0AAB6: 'mov eax, dword ptr [edx + 4]',
            0xB0AAC1: 'call 0xb0abf0',
            0xB0AC3B: 'mov dword ptr [eax], ecx',
            0xB0AC43: 'mov dword ptr [edx + 4], eax',
            0xB0AC4D: 'add edx, 8',
            0xB0AC58: 'call 0xb0acc0',
            0xB0ACE0: 'mov dword ptr [edx], ecx',
            0xB0AB0C: 'mov dword ptr [ecx + 4], eax',
            0xB0AB15: 'mov dword ptr [edx + 4], eax',
            0xB0AB1B: 'mov edx, dword ptr [ecx + 4]',
            0xB0AB27: 'mov dword ptr [eax], ecx',
        },
    )
    instructions(
        c,
        {
            0xA3607F: 'cmp dword ptr [0x11b6abc], 0',
            0xA3608E: 'movzx ecx, byte ptr [eax + 0x3b3]',
            0xA3609F: 'call 0xa3d560',
            0xA3D5BC: 'call 0xa3d4a0',
            0xA3D5CE: 'mov eax, dword ptr [edx + 0x3fc]',
            0xA3D5E4: 'call 0xa3d470',
            0xA3D607: 'call 0x5bba90',
            0xA3D62E: 'call 0xa3d6d0',
            0xA3D63C: 'call 0xb0a970',
            0xB0A979: 'mov dword ptr [ebp - 0x10], 0',
            0xB0A993: 'mov edx, dword ptr [ecx]',
            0xB0A9C6: 'mov edx, dword ptr [ecx]',
            0xB0A9F0: 'mov eax, dword ptr [edx + 8]',
            0xB0AA0C: 'call 0xb0a2b0',
            0xB0AA1D: 'call 0xb0a320',
            0xB0AA22: 'mov dword ptr [ebp - 0x10], 1',
            0xB0AA29: 'jmp 0xb0aa2d',
            0xB0AA2D: 'mov eax, dword ptr [ebp - 0x10]',
            0xB0A2C1: 'cmp eax, edx',
            0xB0A2C3: 'jne 0xb0a30f',
            0xB0A2CB: 'cmp ecx, dword ptr [eax + 0xc]',
            0xB0A2CE: 'jb 0xb0a30f',
            0xB0A2D6: 'cmp eax, dword ptr [edx + 0x10]',
            0xB0A2D9: 'ja 0xb0a30f',
            0xB0A2E3: 'jne 0xb0a308',
            0xB0A2EB: 'cmp ecx, dword ptr [eax + 4]',
            0xB0A2EE: 'jb 0xb0a304',
            0xB0A2F6: 'cmp eax, dword ptr [edx + 8]',
            0xB0A2F9: 'ja 0xb0a304',
            0xB0A32A: 'add eax, 0x14',
            0xB0A332: 'mov dword ptr [ecx], edx',
            0xB0A337: 'mov dword ptr [ecx + 4], edx',
            0xB0A33D: 'mov dword ptr [ecx + 8], edx',
            0xB0A343: 'mov dword ptr [ecx + 0xc], eax',
            0xA3D67C: 'call 0x5827b0',
            0xA3D684: 'mov dword ptr [edx + 4], 1',
            0xA3D690: 'mov ecx, dword ptr [eax + 4]',
            0xA3D6BB: 'call 0x582810',
            0xA3D6C3: 'mov dword ptr [ecx + 4], 0',
            0xA375E2: 'mov edx, dword ptr [ecx + 0x3fc]',
            0xA37603: 'call 0x582810',
            0xA3760B: 'mov dword ptr [eax + 4], 0',
            0x5827D5: 'call 0x5827e0',
            0x582800: 'call 0x545430',
            0x582839: 'call 0x5454a0',
            0x54543D: 'add ecx, 0x878',
            0x545453: 'mov eax, dword ptr [eax + 0xc]',
            0x545456: 'mov dword ptr [ecx + 0xc], eax',
            0x5454AC: 'add eax, 0x878',
            0x5454D0: 'fstp dword ptr [ecx + 0xc]',
            0x54546A: 'add eax, 0x878',
            0x545474: 'mov dword ptr [ecx], edx',
            0x545479: 'mov dword ptr [ecx + 4], edx',
            0x54547F: 'mov dword ptr [ecx + 8], edx',
            0x545485: 'mov dword ptr [ecx + 0xc], eax',
        },
    )
    instructions(
        c,
        {
            0x4F91D8: 'call 0x545460',
            0x4F91DD: 'fld dword ptr [eax + 0xc]',
            0x4F9234: 'fadd dword ptr [ebp - 0x158]',
            0x4F9296: 'call 0x4cbf20',
            0x4F96B5: 'call 0x545460',
            0x4F96BA: 'fld dword ptr [eax + 0xc]',
            0x4F9711: 'fadd dword ptr [ebp - 0x184]',
            0x4F9773: 'call 0x4cbf20',
            0x4E8D0F: 'cmp dword ptr [ecx + 0x6d0], 1',
            0x4E8D28: 'call 0x545460',
            0x4E8D2D: 'fld dword ptr [eax + 0xc]',
            0x4E8D47: 'fld dword ptr [ebp - 0x14]',
            0x4E8D4A: 'fadd dword ptr [ebp - 0x1c]',
            0x4E8D65: 'fld dword ptr [ebp - 0x14]',
            0x4E8D6E: 'call 0x4cbf20',
            0x4E8D78: 'je 0x4e8e20',
            0x4E8E19: 'call eax',
            0x4E8F72: 'call eax',
        },
    )
    witnesses(
        c,
        {
            813084: "*v49 = &CLogicLayer_Game::`vftable';",
            813437: 'v84 = operator new(8u);',
            813440: 'v41 = sub_B0A350((int **)v84);',
            813445: 'v49[255] = v41;',
            929719: 'sub_B0A580(this);',
            929837: 'sub_B0A200(v14, a2, a3, a4, a5, a6);',
            929838: 'sub_B0A270(v14, a7, a8, a9, a10);',
            929839: 'return (float *)sub_B0AAA0(*this, **this, &v14);',
            929677: '*(this + 5) = a2;',
            929680: '*(this + 8) = a5;',
            929893: 'v5 = sub_B0ABF0(this, a2, *(_DWORD *)(a2 + 4), a3);',
            929897: '*(_DWORD *)(a2 + 4) = v5;',
            929899: '*result = v5;',
            929948: 'sub_B0ACC0((int)v6 + 9, (_DWORD *)v7 + 2, a4);',
            929963: '*a2 = *a3;',
            929687: ' || a4 < *((_DWORD *)this + 3) || a4 > *((_DWORD *)this + 4) )',
            929691: 'return a3 >= *((_DWORD *)this + 1) && a3 <= *((_DWORD *)this + 2);',
            929858: 'if ( v7 != nullptr && sub_B0A2B0(v7, a2, a3, a4) )',
            929860: 'sub_B0A320(v7, a5);',
            929703: 'a2[3] = result;',
            834607: 'result = *(float **)(this + 1020);',
            834620: 'v7 = sub_B0A970((_DWORD ***)v11, v9, v3, v4, v6);',
            834628: 'result = (float *)sub_5827B0(v10, v6);',
            834629: '*((_DWORD *)v11 + 1) = 1;',
            834635: 'if ( *((_DWORD *)v11 + 1) == 1 )',
            834638: 'result = sub_582810(v10);',
            831993: 'sub_582810(result);',
            250188: 'v2[3] = result;',
            250198: 'a2[3] = *(this + 545);',
            250208: '*(this + 545) = 0.0;',
            216869: 'v278 = sub_545460((_DWORD *)this, v220)[3];',
            216972: 'v289 = sub_545460((_DWORD *)this, v225)[3];',
            209840: 'v7 = sub_545460((_DWORD *)this, v4)[3];',
            209842: 'v9 = v9 + *(float *)&v7;',
            209845: 'if ( sub_4CBF20(v9, 1) != 0 )',
        },
    )


def report(c, route, record, check):
    verify(c)
    parts = tuple(extract(c))
    rules = tuple(r[-1] for r in parts)
    grid = table('序', '呼叫', '類', 't 閉區間', '分差閉區間', '+2168', '+2172', '+2176', '+2180')
    for i, (line, pc, loads, r) in enumerate(parts, 1):
        record('block-defaults', i, line, hx(pc), *r[:5], *map(number, r.values), csv(map(hx, loads)))
        label = f'{r.first}…{r.last}' if r.last != MAX else f'≥{r.first}'
        grid.append(
            row(i, hx(pc), r.kind, f'{r.low}…{r.high}' if not r.kind else '不問', label, *map(number, r.values))
        )
    unbounded = '、'.join(str(i) for i, r in enumerate(rules, 1) if r.last == MAX)
    sites = list(uses(c))
    require(Counter(s[-1] for s in sites) == {2168: 1, 2172: 3, 2176: 5, 2180: 15}, 'direct copy reads')
    for p, fn, q, copy, source, to in sites:
        record('block-bonus', hx(p), hx(fn), hx(q), copy, source, to)
    for kind, t, gap in product(
        (0, 1, 2, 65536), (-1, 0, 1, 89, 90, 91, 179, 180, 181, 360, 361), (*range(4, 17), MAX)
    ):
        i = find(rules, kind, t, gap)
        record('block-margin', kind, t, gap, i, *(map(number, rules[i - 1].values) if i else ('',) * 4))
    keep = table('次', '比分', '類', 't', '查表', '序', '新寫處', '四欄結果', '近式', 'r=24000', '連按式')
    state = Setting()
    for j, (a, b, code, t, allow) in enumerate(
        (
            (8, 7, 0, 90, 1),
            (12, 7, 0, 90, 1),
            (12, 12, 0, 89, 1),
            (15, 7, 0, 89, 0),
            (15, 7, 0, 89, 1),
            (12, 7, 0, 91, 1),
            (12, 7, 1, 0, 1),
            (8, 7, 1, 0, 1),
        ),
        1,
    ):
        yes, i, site, state = refresh(state, rules, a, b, code, t, enabled=allow)
        d = state.values[3]
        near = rate(False, Stats(c2180=d)).final
        x = roll(near, 24000)
        a4 = csv(map(number, state.values))
        record(
            'block-keep',
            j,
            a,
            b,
            code,
            t,
            allow,
            int(yes),
            i,
            hx(site),
            int(state.active),
            a4,
            number(near),
            number(x.x),
            int(x.passed),
            number(100 + d),
        )
        keep.append(
            row(
                j,
                f'{a}:{b}',
                code,
                t,
                int(yes),
                i or '—',
                hx(site) or '—',
                a4,
                number(near),
                '過' if x.passed else '敗',
                number(100 + d),
            )
        )
    available = sorted({r.values[3] for r in rules} | {0})
    require(available == [0, 5, 7, 9], 'default fourth components plus zero')
    for d, odd in product((*available, -1), range(2)):
        h = 100 + d
        for pc, inp in (
            (0x4F9296, rate(False, Stats(c2180=d)).final),
            (0x4F9773, rate(True, Stats(c2180=d)).final),
            (0x4E8D6E, h),
        ):
            lo, hi, n = interval(inp, odd)
            miss = (0 if odd else hi + 1) if n < 32768 else None
            out = None
            if pc == 0x4E8D6E:
                raw = miss if miss is not None else 0 if odd else 32767
                out = attempt(route, 21, 8, 1, 0, (11, 1), draw=(raw, odd), add=d).value
                require((n, out) == ((32768, 3) if d >= 0 else (32440, 5)), 'second roll')
            record(
                'block-hundred',
                '另給' if d < 0 else '清零' if not d else '內建',
                number(d),
                hx(pc),
                number(inp),
                odd,
                n,
                lo,
                hi,
                miss,
                out,
            )
    document(
        'adjust',
        '第二下 D 能抽到 5 嗎？先查 +2180 從哪裡來',
        [
            [
                '## 這次不用合成規則',
                '',
                '[抄截](steal-adjust.md)追過 `6604` 尾端的查表，當時另給三筆。這次從 Game 的建構路 `A0A517` 往下：`A0B3BE → B0A350` 建表，`A0B3F1` 存 L+1020。`B0A580` 有九次 `B0A880`，每次建 36 B，`B0A200` 寫條件，`B0A270` 寫四個 float。`B0AAA0` 插到哨兵以前。逐筆從 PE 重取五個立即數及四個常數，按呼叫順序對 C 的 L929769…929777。只取分配成功、沒另改過的表。',
                *grid,
                '',
                f'`B0A7B0` 也會插列，但沒看到直接呼入。第 {unbounded} 列的分差上限 −1 按 `B0A2D9` 的無號比較是 {MAX}。`block-margin` 另試類別低 16 位、上下界，空白不等於清零。`block-bonus` 核 `545460` 的 24 個直接呼叫，返回後第一個 fld 取 [2168](passing-weights.md)／[2172](steal-adjust.md)／2176／2180 各 1／3／5／15 處。不是每處都讀第四欄。',
            ],
            [
                '## 平手不必然歸零',
                '',
                '**八次獨立給比分和 t，保留上次四格與標記**。7 是隊 1、本機、查到物件；初值及表物件 +4 另給零。F=0，L+947 零、I+6744 非 1、回放測試非 2，6ABC 僅第 4 次關。`t=L[+776]+L[+856]×(L[+860]−L[+852])`，類別取 I+5308 低 16 位。',
                *keep,
                '',
                '`A3D4A0` 要本機落後；平手輸出 2，**不去查表**，保留四格。進表找不到且原標記為 1 才走 `A3D6BB` 清。命中 `B0A320` 從列 +20…32 取值，`A3D67C → 5827B0 → 5827E0 → 545430` 一起寫到本機 C。另有 `A37603` 清，不插在這八次裡。',
            ],
            [
                '## 同一格，三次不同的比較',
                '',
                '* `4F91DD`、`4F96BA`、`4E8D2D` 都取返回值 +12。整數項全 40、其餘加減零的[近式](block-draw.md)是 70.5 加第四欄。偶數、r=24000，x=73.24442，原本不過、加 5 就過；身高式沒加。',
                '* [21](block-second.md) 已經在 19、原值 1、號和對手名單等都過時，`4E8D6E` 比的是 **100 加第四欄**。從清零或這九筆取得，只會是 100、105、107、109。偶數的等百例外和奇數的反向比較，讓 **兩種各 32768 個 r 全過**，都交 3，不到 `4E8F72` 的 5。',
                '* `block-hundred` 保留另一個輸入 −1 作分支測試：此時各有 328 個不過，可交 5。**不是內建九筆之一**。這不排除別的來源、不同輸入或 [25 的另一抽](block-second.md)，更不保證第一下、回覆和 CatchIn。',
            ],
        ],
        check,
    )
    return rules
