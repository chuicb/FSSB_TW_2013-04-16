"""Follow the two v85(12) tests in 4B57F0. Directional play can consume S without trying group 21."""

from itertools import product
from typing import NamedTuple

from client import instructions, require, row, single, table
from creation_ui import witnesses
from opening_probe import compact, direct, slot
from passing_probe import CHAR, hx, slots
from pick_dive import entrance
from pick_held import State, consume, cycle
from steal_probe import TRY, distance, document, flat
from step_heading import heading, vector
from step_probe import reals
from step_spatial import diff, fmt, unit

TABLES = {
    'steal-entry-sites': 'callee caller callVA',
    'steal-entry': 'state phase B1338 role S8 notification4B5400 pass4B14C0 diveVA guardVA',
    'steal-keys': 'group no kind mask local edges issued actions U44 poll12 ask83 second12 consumeVA after44 tryVA write21',
    'steal-alternate': 'direction otherNo closer dSelf dOther vector crossY C1688 send26 tryVA',
}


class Poll(NamedTuple):
    reads: int = 0
    direction: bool = False
    clear: int | None = None
    lookup: int | None = None


def entry(state, role, phase=1, b1338=0, s8=False):
    """Already delivered 12/30 to 4A20F0; already reached 4D18A0. Model only states 1…4."""
    require(state in range(1, 5), 'ball 1…4')
    basic = state == 1 and phase != 4 and not b1338
    dive = entrance(state, role, s8, phase=phase, b1338=b1338)
    return (
        basic and role == 2,
        basic and role == 1,
        (0x4D1906 if state == 1 else 0x4D19D4) if dive else None,
        0x4D1956 if basic and role == 3 else None,
    )


def poll(pair, first, moving, *, local=True, kind=1, mask=0, second=None):
    group, no = pair
    if not local or kind == 1 and mask & 32:
        return Poll()
    if not (group in (1, 2) or group == 26 and no in (7, 12) or group == 4 and no in (35, 36)):
        return Poll()
    if first and moving:
        return Poll(1, True, 0x4B590A, 0x4B591C)
    return Poll(2, bool(first), 0x4B5B7E if (first if second is None else second) else None)


def branch(p, target=None, *, closer=False, cross=0.0):
    """Return direct site, C+1688 write and L.v40 site. 51B390 has its own group 26 guard."""
    if not p.clear:
        return None, None, None
    if not p.lookup:
        return 0x4B5B86, None, None
    if not target:
        return 0x4B5B59, None, None
    if target[0] != 27:
        return 0x4B5B4F, None, None
    if not closer:
        return None, None, None
    return None, 3 if cross > 0 else 4, 0x4B5B48 if target[1] in (5, 7) else None


def compare(pos, target, hoop, direction):
    ray = unit(flat(diff(target, pos)))
    cross = single(direction[2] * ray[0] - direction[0] * ray[2])
    return distance(hoop, pos), distance(hoop, target), cross


def verify(c, record):
    slots(c, CHAR, {80: 0x4D9910, 83: 0x4D44F0, 85: 0x4D4460})
    slot(c, 'Game', 40, 0xA203B0)
    direct(c, 'steal-entry-sites', {0x4B57F0: (0x4D1956,), TRY: (0x4B5B4F, 0x4B5B59, 0x4B5B86)}, record)
    instructions(
        c,
        {
            0x4D71B6: 'call 0x4a20f0',
            0x4D71C3: 'call 0x4a2160',
            0x4A2102: 'cmp dword ptr [ecx + 0x4f8], 1',
            0x4A2109: 'jne 0x4a214d',
            0x4A2114: 'movzx ecx, byte ptr [eax + 0x53a]',
            0x4A211D: 'jne 0x4a214d',
            0x4A2128: 'cmp dword ptr [eax + 0x80], 4',
            0x4A212F: 'je 0x4a214d',
            0x4A213D: 'cmp dword ptr [ebp - 8], 2',
            0x4A2141: 'je 0x4a2145',
            0x4A2148: 'call 0x4b5400',
            0x4D18B2: 'cmp dword ptr [ecx + 0x4f8], 1',
            0x4D18B9: 'jne 0x4d196e',
            0x4D18C8: 'mov ecx, dword ptr [eax + 0x80]',
            0x4D18D1: 'cmp dword ptr [ebp - 8], 4',
            0x4D18D5: 'je 0x4d195d',
            0x4D18E4: 'movzx ecx, byte ptr [eax + 0x53a]',
            0x4D18ED: 'je 0x4d190d',
            0x4D1906: 'call 0x4c86c0',
            0x4D1910: 'mov eax, dword ptr [edx + 0x5a4]',
            0x4D1919: 'cmp dword ptr [ebp - 0xc], 1',
            0x4D191D: 'je 0x4d1927',
            0x4D191F: 'cmp dword ptr [ebp - 0xc], 3',
            0x4D1923: 'je 0x4d1953',
            0x4D194A: 'call 0x4b14c0',
            0x4D1956: 'call 0x4b57f0',
            0x4D19D4: 'call 0x4c86c0',
            0x4B581E: 'call 0x5813c0',
            0x4B5828: 'jne 0x4b582f',
            0x4B582A: 'jmp 0x4b5b8b',
            0x4B5832: 'cmp dword ptr [eax + 0x568], 1',
            0x4B5839: 'jne 0x4b584e',
            0x4B583E: 'mov edx, dword ptr [ecx + 0x578]',
            0x4B5844: 'and edx, 0x20',
            0x4B5847: 'je 0x4b584e',
            0x4B5849: 'jmp 0x4b5b8b',
            0x4B5851: 'cmp dword ptr [eax + 0x5dc], 1',
            0x4B5858: 'je 0x4b58c2',
            0x4B585D: 'cmp dword ptr [ecx + 0x5dc], 2',
            0x4B5864: 'je 0x4b58c2',
            0x4B5869: 'cmp dword ptr [edx + 0x5dc], 0x1a',
            0x4B5870: 'jne 0x4b5890',
            0x4B587C: 'cmp ecx, 7',
            0x4B587F: 'je 0x4b58c2',
            0x4B588B: 'cmp eax, 0xc',
            0x4B588E: 'je 0x4b58c2',
            0x4B5893: 'cmp dword ptr [ecx + 0x5dc], 4',
            0x4B589A: 'jne 0x4b5b8b',
            0x4B58AA: 'cmp eax, 0x24',
            0x4B58AD: 'je 0x4b58c2',
            0x4B58B9: 'cmp edx, 0x23',
            0x4B58BC: 'jne 0x4b5b8b',
            0x4B58C9: 'push 0xc',
            0x4B58D3: 'mov eax, dword ptr [edx + 0x154]',
            0x4B58D9: 'call eax',
            0x4B58E0: 'je 0x4b5b60',
            0x4B58F2: 'mov eax, dword ptr [edx + 0x14c]',
            0x4B58F8: 'call eax',
            0x4B58FF: 'je 0x4b5b60',
            0x4B5905: 'push 0xc',
            0x4B590A: 'call 0x541b60',
            0x4B5912: 'mov eax, dword ptr [edx + 0x590]',
            0x4B591C: 'call 0x57b2b0',
            0x4B5928: 'je 0x4b5b56',
            0x4B5940: 'mov eax, dword ptr [edx + 0x8c]',
            0x4B5946: 'call eax',
            0x4B5957: 'cmp dword ptr [ebp - 0x40], 0x1b',
            0x4B595B: 'jne 0x4b5b4c',
            0x4B5978: 'call 0x477f30',
            0x4B599A: 'call 0x477f30',
            0x4B59A1: 'fstp dword ptr [ebp - 0x2c]',
            0x4B59A6: 'fstp dword ptr [ebp - 0x20]',
            0x4B59AC: 'call 0x487d10',
            0x4B59B4: 'fstp qword ptr [ebp - 0x68]',
            0x4B59B7: 'call 0x487d10',
            0x4B59BC: 'fcomp qword ptr [ebp - 0x68]',
            0x4B59BF: 'fnstsw ax',
            0x4B59C1: 'test ah, 5',
            0x4B59C4: 'jp 0x4b5b4a',
            0x4B59DA: 'mov eax, dword ptr [edx + 0x140]',
            0x4B59E0: 'call eax',
            0x4B5A2E: 'call 0x53b780',
            0x4B5A33: 'cmp eax, 3',
            0x4B5A36: 'jne 0x4b5a47',
            0x4B5A3B: 'mov dword ptr [eax + 0x698], 4',
            0x4B5A93: 'call 0x53b780',
            0x4B5A98: 'cmp eax, 4',
            0x4B5A9B: 'jne 0x4b5aac',
            0x4B5AA0: 'mov dword ptr [eax + 0x698], 3',
            0x4B5AAF: 'mov dword ptr [ecx + 0x698], 0',
            0x4B5ACC: 'cmp edx, 5',
            0x4B5ACF: 'je 0x4b5ae9',
            0x4B5AE4: 'cmp eax, 7',
            0x4B5AE7: 'jne 0x4b5b4a',
            0x4B5AEC: 'mov edx, dword ptr [ecx + 0x698]',
            0x4B5B03: 'add ecx, 0x4bc',
            0x4B5B1E: 'push 7',
            0x4B5B20: 'push 0x1a',
            0x4B5B42: 'mov eax, dword ptr [edx + 0xa0]',
            0x4B5B48: 'call eax',
            0x4B5B60: 'push 0xc',
            0x4B5B6A: 'mov eax, dword ptr [edx + 0x154]',
            0x4B5B70: 'call eax',
            0x4B5B77: 'je 0x4b5b8b',
            0x4B5B79: 'push 0xc',
            0x4B5B7E: 'call 0x541b60',
            0x53B7C0: 'call 0x53a510',
            0x53B7D0: 'call 0x4d3ee0',
            0x53B7D5: 'fld dword ptr [ebp - 0x18]',
            0x53B7D8: 'fcomp qword ptr [0x111e340]',
            0x53B7DE: 'fnstsw ax',
            0x53B7E0: 'test ah, 0x41',
            0x53B7E3: 'jp 0x53b7ee',
            0x53B7E5: 'mov eax, 3',
            0x53B7EE: 'mov eax, 4',
            0x51B3C4: 'cmp dword ptr [eax + 0x5dc], 0x1a',
            0x51B3CB: 'jne 0x51b3d2',
            0x51B3CD: 'jmp 0x51e7f5',
            0x51B425: 'mov byte ptr [edx + 0x572], 0',
            0x51B432: 'mov dword ptr [eax + 0x5dc], 0x15',
        },
    )
    reals(c, {0x53B7D8: 0})
    witnesses(
        c,
        {
            177033: 'if ( result[32] != 4 && *(this + 361) == 2 )',
            177034: 'return (int *)sub_4B5400((int)this);',
            199795: 'if ( *(_BYTE *)(*(this + 372) + 1338) != 0 )',
            199807: 'sub_4B14C0((int)this);',
            199809: 'else if ( v3 == 3 )',
            199811: 'sub_4B57F0((int)this);',
            186541: 'if ( sub_5813C0((int)v13, this)',
            186542: '&& (*(_DWORD *)(this + 1384) != 1 || (*(_DWORD *)(this + 1400) & 0x20) == 0)',
            186545: '*(_BYTE *)(this + 1509) == 7 || *(_BYTE *)(this + 1509) == 12',
            186546: '*(_BYTE *)(this + 1509) == 36 || *(_BYTE *)(this + 1509) == 35',
            186549: '(*(_DWORD *)this + 340))(this, 12) != 0',
            186552: 'sub_541B60(this, 0xCu);',
            186553: 'v11 = sub_57B2B0(v13, *(_DWORD *)(this + 1424));',
            186557: 'if ( *(_DWORD *)(*(_DWORD *)(v11 + 40) + 1500) == 27 )',
            186564: 'if ( sub_487D10(v7) < v1 )',
            186578: '*(_DWORD *)(this + 1688) = 4;',
            186591: '*(_DWORD *)(this + 1688) = 3;',
            186597: ' 1509) == 5 || *(_BYTE *)(*(_DWORD *)(v11 + 40) + 1509) == 7 )',
            186601: '26,',
            186620: '(*(_DWORD *)this + 340))(this, 12) != 0',
            186623: 'sub_51B390(this);',
            230962: 'if ( *(_DWORD *)(a1 + 1500) != 26 )',
            230968: '*(_DWORD *)(a1 + 1500) = 21;',
            245264: 'if ( v10[1] > 0.0 )',
            200899: 'v5 = (double)*a3 * *(this + 2) - (double)a3[2] * *this;',
        },
    )


def report(c, record, check):
    verify(c, record)
    for s, role, stage, b, d in product(range(1, 5), range(1, 4), (1, 4), range(2), range(2)):
        a, p, v, g = entry(s, role, stage, b, d)
        record('steal-entry', s, stage, b, role, d, int(a), int(p), hx(v), hx(g))
    pairs = (
        (1, 19),
        (2, 25),
        (4, 10),
        (4, 35),
        (4, 36),
        (4, 41),
        (21, 1),
        (23, 4),
        (26, 7),
        (26, 12),
        (26, 8),
        (29, 1),
        (30, 20),
    )
    for pair, (kind, mask, local), edges in product(
        pairs, ((1, 0, 1), (1, 32, 1), (0, 32, 1), (1, 0, 0)), ((True,), (True, False), ())
    ):
        issued, actions, state = cycle(State(), 0.125, edges)
        p = poll(pair, state.u44, False, local=local, kind=kind, mask=mask)
        used, new, _, _ = consume(state, kind, local, p.reads)
        require(used == bool(p.clear), 'stable U+44')
        call, _, _ = branch(p)
        record(
            'steal-keys',
            *pair,
            kind,
            mask,
            local,
            ('無', '按', '按放')[len(edges)],
            issued,
            ','.join(map(str, actions)),
            state.u44,
            int(p.reads != 0),
            int(p.direction),
            int(p.reads == 2),
            hx(p.clear),
            new.u44,
            hx(call),
            int(call is not None and pair[0] != 26),
        )
    rows = table('方向', 'v80 向量', '叉積 Y', '寫 +1688', '呼叫')
    for d, n, z in product(range(3, 11), (4, 5, 7), (0, 1, 2)):
        v = vector(heading(d, 2, 1, 2, 1, 80))
        x, y, cross = compare((0, 0, 1), (0, 0, z), (0, 0, 0), v)
        site, write, other = branch(poll((1, 19), True, True), (27, n), closer=x < y, cross=cross)
        record(
            'steal-alternate',
            d,
            n,
            int(x < y),
            compact(x),
            compact(y),
            fmt(v),
            compact(cross),
            write,
            hx(other),
            hx(site),
        )
        if n == 5 and z == 2:
            rows.append(row(d, fmt(v), compact(cross), write, hx(other)))
    document(
        'keys',
        '按 S，誰會問兩次 12？',
        [
            [
                '## 按下和逐員不是同一條',
                '',
                '沿[上一輪](pick-held.md)新 S，F≠64，排 30、U+44=128。階段 1 的 `30 → 4A2160 → 4A20F0` 和 `12 → 4A20F0` 都看球 1、B+1338 零、階段非 4、角色欄 **2** 才到 `4B5400`。不是防守者的 `4B57F0`。',
                '',
                '已過[逐員的門](pick-gates.md)，`4D18A0` 看同樣的球、旗和階段。角色欄 1 到 `4B14C0`，**3** 才 `4D1956 → 4B57F0`。球 1 但 +1338 非零或球 2 可另查 S8，見[撲球](pick-dive.md)；進 `4C86C0` 不保證內層球狀態合。`steal-entry` 單獨給兩個入口，不推階段 4 一定有按下。',
                '',
                '1. `5813C0` 要通過，C+1384=1 還要 C+1400 的 0x20 未設。限組 1、2，或 4:35/36、26:7/12。',
                '2. `4B58D9` 問 v85(12)，真才問 v83 方向。兩者都真先 `4B590A` 消耗，再用 **C+1424** 查人。查空走 `4B5B59`，非組 27 走 `4B5B4F`。',
                '3. 若起先沒讀到或沒方向，`4B5B70` **再問一次** v85(12)，有才 `4B5B7E` 消耗、`4B5B86` 直呼。`steal-keys` 固定無方向、兩次讀值一致；兩個本機門同值。按放都已到則兩次都為零。',
                '4. 三處都呼 `51B390`。原組 26 在 `51B3CD` 直接離開；其他組先清 +1394、改 **組** 21，舊號未動，才[另找持球人](steal-targets.md)。',
            ],
            [
                '## 有方向且先查到組 27',
                '',
                '比較到 L+356 的兩個 XZ 長度，自己必須嚴格較近。過了才算 `v80 方向 × 水平單位向量(對方−自己)` 的 Y。正值 `53B780` 回 4，寫 3；否則回 3，寫 4。即使沒有交動作也可能寫 +1688。對方號 5、7 才走 `4B5B48 → L.v40(26,7,…)`；**整支都不再試 21**。',
                '',
                '表取自己 (0,0,1)、對方 (0,0,2) 號 5、參考點原點，沿[方向示例](step-heading.md) view=2、K=2、kind=1、side=1。僅示意旋轉，小量正負不能當作外部矩陣函式保證。',
                *rows,
            ],
        ],
        check,
    )
