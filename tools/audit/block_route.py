"""v71 can select a player without reaching a shot-specific test. Check all three switches in 4C6CE0."""

import re
from collections import Counter
from itertools import product
from typing import NamedTuple

import releases
from block_probe import EMPTY, SHORT, document
from board_context import Candidate, select
from client import instructions, require, row, table
from creation_ui import csv, witnesses
from opening_probe import census, slot
from passing_probe import CHAR, hx, indexed, slots

TABLES = {
    'block-classes': 'no name class classVA entryVA callVA target mapped result catch4 cmp4 catch17 cmp17',
    'block-dispatch': 'group no armed entryVA classSlot branchVA callVA target reason',
    'block-first': 'case order key reason group no armed path callVA target',
    'block-empty': 'P774 flag68A8 remainder divisor no name key2 value sendVA',
}
SHOTS = (EMPTY, SHORT, 0x4F1DA0, 0x5060C0, 0x504170, 0x4FFD50, 0x4F4EE0, 0x509320, 0x4FC680)
ARMS = (0x4C7006, 0x4C7010, 0x4C701E, 0x4C702C, 0x4C703A, 0x4C7048, 0x4C7056, 0x4C7064, 0x4C7072)
SPECIAL = {
    0x4C6F82: (0x4C6F89, 0x4E9590),
    0x4C6F90: (0x4C6F97, 0x4ECFF0),
    0x4C6F9E: (0x4C6FA5, 0x4EBFF0),
    0x4C6FAC: (0x4C6FB3, 0x509320),
    0x4C6FBA: (0x4C6FCC, 0x4EF640),
    0x4C6FCE: (None, None),
    0x4C6F14: (0x4C6F1B, 0x4FFD50),
    0x4C6F22: (0x4C6F29, 0x5060C0),
    0x4C6F30: (0x4C6F33, EMPTY),
}


class Book(NamedTuple):
    classes: dict
    mapping: dict
    four: dict
    seventeen: dict


class Route(NamedTuple):
    path: int | None
    branch: int | None
    site: int | None
    target: int | None
    reason: str


def kind(g, n, armed):
    if armed:
        return 2 if g == 18 else 1
    if g == 7 and n in (18, 19, 20):
        return 2
    return 3 if g in (11, 12) else 0


def special(g, n):
    if g == 18:
        if n == 14 or 22 <= n <= 27:
            return 0x4C6F14
        if 28 <= n <= 31:
            return 0x4C6F22
        return 0x4C6F30
    require(g == 12, 'second table')
    if n in (1, 21, 22):
        return 0x4C6F82
    if n == 2:
        return 0x4C6F90
    if n == 4:
        return 0x4C6F9E
    if 5 <= n <= 20 or n in (26, 27):
        return 0x4C6FAC
    return 0x4C6FBA if 23 <= n <= 25 else 0x4C6FCE


def dispatch(player, classes):
    if player is None:
        return Route(None, None, 0x4C711C, EMPTY, '無對象')
    _, g, n, armed = player
    path = kind(g, n, armed)
    if path == 1 and g == 11:
        k = classes.get(n, 0)
        b = ARMS[k]
        return Route(path, b, b + (3 if not k else 18 if k == 8 else 7), SHOTS[k], f'類{k}')
    if path == 1 and g == 12 or path == 2 and g == 18:
        b = special(g, n)
        s, t = SPECIAL[b]
        return Route(path, b, s, t, '無呼叫' if s is None else f'組{g}')
    if path == 2:
        return Route(path, 0x4C6F3A, 0x4C6F41, 0x502840, '組7')
    if path == 1:
        return Route(path, 0x4C7088, 0x4C708B, EMPTY, '他組')
    return Route(path, 0x4C7095, 0x4C7098, EMPTY, '已離手或未備' if path else '其餘')


def empty(raw, power=False, swap=False):
    require(0 <= raw <= 32767, 'rand range')
    return ((15, 16, 3, 14) if swap else (1, 2, 3, 14))[raw % (4 if power else 3)]


def members(c, fn, yes, no):
    nums = [int(m[1]) for s in c.body(fn) if (m := re.search(r'a1 == (\d+)', s))]
    code = c.asm(fn)
    got = {}
    for i, (pc, op, arg) in enumerate(code):
        if op != 'cmp':
            continue
        require(arg.startswith('dword ptr [ebp + 8], '), 'checked argument')
        n = int(arg.split(', ')[1], 0)
        require(
            n not in got and code[i + 1][1:] == (('jne', hex(no)) if n == nums[-1] else ('je', hex(yes))),
            'membership edge',
        )
        got[n] = pc
    require(nums == list(got), 'membership C and PE')
    instructions(c, {yes: 'mov al, 1', no: 'xor al, al'})
    return got


def recover(c):
    return Book(
        releases.classes(c, [(11, n) for n in range(1, 195)]),
        releases.mapping(c),
        members(c, 0x43DAE0, 0x43DE53, 0x43DE57),
        members(c, 0x43DE60, 0x43DFF7, 0x43DFFB),
    )


def verify(c):
    slots(c, CHAR, {71: 0x53A9F0, 121: 0x4EF640, 122: 0x4FC680})
    slot(c, 'Game', 29, 0xA1D400)
    census(
        c,
        {EMPTY: (0x4C6F33, 0x4C7009, 0x4C708B, 0x4C7098, 0x4C711C), SHORT: (0x4C7017,), 0x4E9590: (0x4C6F89,)},
    )
    for g, base, limit, tab, remap in ((12, 1, 27, 0x4C7170, 0x4C7188), (18, 14, 31, 0x4C7150, 0x4C715C)):
        for n in range(base, limit + 1):
            require(indexed(c, tab, n - base, remap) == special(g, n), 'secondary jump table')
    for k in range(1, 9):
        require(indexed(c, 0x4C71A4, k - 1) == ARMS[k], 'class jump table')
    for i, fn in enumerate(SHOTS[:-1]):
        instructions(c, {ARMS[i] + (7 if i else 3): f'call {fn:#x}'})
    for s, t in SPECIAL.values():
        if s and s != 0x4C6FCC:
            instructions(c, {s: f'call {t:#x}'})
    instructions(
        c,
        {
            0x4C6DD8: 'call eax',
            0x4C6DEA: 'call 0x541b60',
            0x4C6DF2: 'mov byte ptr [edx + 0x571], 0',
            0x4C6E3C: 'mov eax, dword ptr [edx + 0x11c]',
            0x4C6E42: 'call eax',
            0x4C6E47: 'mov dword ptr [ebp - 4], 0',
            0x4C6E52: 'je 0x4c7119',
            0x4C6E5E: 'mov eax, dword ptr [edx + 0x5dc]',
            0x4C6E6D: 'mov al, byte ptr [edx + 0x5e5]',
            0x4C6E7C: 'call 0x4cc0a0',
            0x4C6E8A: 'je 0x4c6ea4',
            0x4C6E8C: 'cmp dword ptr [ebp - 0x14], 0x12',
            0x4C6E92: 'mov dword ptr [ebp - 4], 2',
            0x4C6E9B: 'mov dword ptr [ebp - 4], 1',
            0x4C6EA4: 'cmp dword ptr [ebp - 0x14], 7',
            0x4C6EAE: 'cmp eax, 0x12',
            0x4C6EB7: 'cmp ecx, 0x13',
            0x4C6EC0: 'cmp edx, 0x14',
            0x4C6EC5: 'mov dword ptr [ebp - 4], 2',
            0x4C6ECE: 'cmp dword ptr [ebp - 0x14], 0xb',
            0x4C6ED4: 'cmp dword ptr [ebp - 0x14], 0xc',
            0x4C6EDA: 'mov dword ptr [ebp - 4], 3',
            0x4C6EE1: 'cmp dword ptr [ebp - 4], 2',
            0x4C6EE7: 'cmp dword ptr [ebp - 0x14], 0x12',
            0x4C6EF7: 'sub ecx, 0xe',
            0x4C6EFD: 'cmp dword ptr [ebp - 0x54], 0x11',
            0x4C6F01: 'ja 0x4c6f30',
            0x4C6F06: 'movzx eax, byte ptr [edx + 0x4c715c]',
            0x4C6F0D: 'jmp dword ptr [eax*4 + 0x4c7150]',
            0x4C6F41: 'call 0x502840',
            0x4C6F4B: 'cmp dword ptr [ebp - 4], 1',
            0x4C6F55: 'cmp dword ptr [ebp - 0x14], 0xc',
            0x4C6F65: 'sub edx, 1',
            0x4C6F6B: 'cmp dword ptr [ebp - 0x58], 0x1a',
            0x4C6F6F: 'ja 0x4c6fce',
            0x4C6F74: 'movzx ecx, byte ptr [eax + 0x4c7188]',
            0x4C6F7B: 'jmp dword ptr [ecx*4 + 0x4c7170]',
            0x4C6FC6: 'mov eax, dword ptr [edx + 0x1e4]',
            0x4C6FCC: 'call eax',
            0x4C6FCE: 'jmp 0x4c7090',
            0x4C6FD3: 'cmp dword ptr [ebp - 0x14], 0xb',
            0x4C6FE2: 'call 0x43e000',
            0x4C6FF0: 'sub edx, 1',
            0x4C6FF6: 'cmp dword ptr [ebp - 0x5c], 7',
            0x4C6FFA: 'ja 0x4c7006',
            0x4C6FFF: 'jmp dword ptr [eax*4 + 0x4c71a4]',
            0x4C707E: 'mov eax, dword ptr [edx + 0x1e8]',
            0x4C7084: 'call eax',
            0x4C708B: 'call 0x4e89b0',
            0x4C7098: 'call 0x4e89b0',
            0x4C711C: 'call 0x4e89b0',
        },
    )
    instructions(
        c,
        {
            0x4E89C5: 'mov dword ptr [eax + 0x9b0], 8',
            0x4E89D2: 'mov dword ptr [ecx + 0x5dc], 0x13',
            0x4E89DF: 'mov dword ptr [edx + 0x590], 0',
            0x4E89F9: 'movzx edx, byte ptr [ecx + 0x306]',
            0x4E8A04: 'call 0xaeaa00',
            0x4E8A09: 'and eax, 0x80000003',
            0x4E8A1A: 'call 0xaeaa00',
            0x4E8A20: 'mov ecx, 3',
            0x4E8A25: 'idiv ecx',
            0x4E8A30: 'cmp dword ptr [0x11b68a8], 0',
            0x4E8A39: 'mov byte ptr [ebp - 5], 0xf',
            0x4E8A3F: 'mov byte ptr [ebp - 5], 1',
            0x4E8A4B: 'cmp dword ptr [0x11b68a8], 0',
            0x4E8A54: 'mov byte ptr [ebp - 5], 0x10',
            0x4E8A5A: 'mov byte ptr [ebp - 5], 2',
            0x4E8A66: 'mov byte ptr [ebp - 5], 3',
            0x4E8A72: 'mov byte ptr [ebp - 5], 0xe',
            0x4E8AAD: 'push 0',
            0x4E8AAF: 'push 0',
            0x4E8AB1: 'push -1',
            0x4E8B0C: 'push 0',
            0x4E8B13: 'push 0x13',
            0x4E8B41: 'mov eax, dword ptr [edx + 0x74]',
            0x4E8B44: 'call eax',
        },
    )
    witnesses(
        c,
        {
            195027: 'sub_541B60((int)this, 0x14u);',
            195032: 'v11 = (*(int (__thiscall **)(_BYTE *))(*(_DWORD *)this + 284))(this);',
            195038: 'v2 = sub_4CC0A0(*(_BYTE **)(v11 + 40));',
            195046: 'else if ( v8 == 7 && ((v2 = v9, v9 == 18) || v9 == 19 || v9 == 20) )',
            195050: 'else if ( v8 == 11 || v8 == 12 )',
            195058: 'switch ( v9 )',
            195090: 'result = sub_4E9590((int)this, v11);',
            195095: 'case 3u:',
            195122: 'hiscall **)(_BYTE *, int))(*(_DWORD *)this + 484))(this, v11);',
            195131: 'switch ( sub_43E000(v9) )',
            195134: 'result = sub_4F80F0((int)this, v11);',
            195158: 'hiscall **)(_BYTE *, int))(*(_DWORD *)this + 488))(this, v11);',
            195172: 'result = sub_4E89B0((int)this);',
            195189: 'v10[7 * v7 + 7] = result;',
            195195: 'result = sub_4E89B0((int)this);',
            195199: '++v10[1];',
            195204: '++*v10;',
            197308: 'return *(this + 1737);',
            209725: '*(_DWORD *)(this + 1500) = 19;',
            209726: '*(_DWORD *)(this + 1424) = 0;',
            209728: 'v5 = sub_AEAA00() % 4;',
            209730: 'v5 = sub_AEAA00() % 3;',
            209765: '19,',
            209767: '0,',
        },
    )


def report(c, motions, record, check):
    verify(c)
    book = recover(c)
    classes, pairs, four, seventeen = book
    require(
        classes[3] == 0
        and 3 not in four
        and classes[1] == 1
        and 1 in four
        and not four.keys() & seventeen.keys(),
        'two examples',
    )
    counts = Counter(classes.values())
    rows = table('類', '1…194 有幾號', '有選名', '呼叫點', '目標', '21 名單', '25 名單')
    for k in range(9):
        seq = [n for n in classes if classes[n] == k]
        d = dispatch(Candidate(2, 11, seq[0], True), classes)
        rows.append(
            row(
                k,
                counts[k],
                sum((11, n) in motions for n in seq),
                hx(d.site),
                hx(d.target),
                sum(n in four for n in seq),
                sum(n in seventeen for n in seq),
            )
        )
    for n, k in classes.items():
        d = dispatch(Candidate(2, 11, n, True), classes)
        s = motions.get((11, n))
        record(
            'block-classes',
            n,
            s[-1].name if s else '',
            k,
            hx(indexed(c, 0x43E06C, n - 1, 0x43E090)),
            hx(d.branch),
            hx(d.site),
            hx(d.target),
            *pairs.get(n, (0, -1)),
            int(n in four),
            hx(four.get(n)),
            int(n in seventeen),
            hx(seventeen.get(n)),
        )
    for (g, n), armed in product(sorted(set(motions) | {(11, 4)}), range(2)):
        if g not in (7, 11, 12, 18) and n != 20:
            continue
        x = Candidate(2, g, n, armed)
        if select([x], 7, 1)[0] is None:
            continue
        q = dispatch(x, classes)
        record(
            'block-dispatch', g, n, armed, '4C6E42', q.path, hx(q.branch), hx(q.site), hx(q.target), q.reason
        )
    cases = table('按名單走', '選到', '依據', '內分', '呼叫點', '下一站')
    a = Candidate(2, 11, 1, True)
    z = Candidate(3, 1, 20)
    h = Candidate(1, 12, 3, True)
    own = Candidate(8, 11, 1, True)
    for label, seq in [
        ('無人', (Candidate(2, 1, 19),)),
        ('原投前', (a._replace(no=3),)),
        ('原投後', (a._replace(no=3, armed=False),)),
        ('跳投', (a,)),
        ('同隊在前', (own, a)),
        ('號20在前', (z, a)),
        ('換序', (a, z)),
        ('12:3在前', (h, a)),
        ('勾射', (h._replace(no=21),)),
        ('補灌', (h._replace(group=18, no=24),)),
        ('組7', (h._replace(group=7, no=18, armed=False),)),
        ('組7已備', (h._replace(group=7, no=18),)),
    ]:
        key, why = select(seq, 7, 1)
        candidate = next((x for x in seq if x.key == key), None)
        q = dispatch(candidate, classes)
        record(
            'block-first',
            label,
            csv(x.key for x in seq),
            key,
            why,
            *(candidate[1:3] if candidate else (None, None)),
            int(candidate.armed) if candidate else None,
            q.path,
            hx(q.site),
            hx(q.target),
        )
        cases.append(
            row(
                label,
                key if candidate else '—',
                why,
                q.path if candidate else '—',
                hx(q.site) or '—',
                hx(q.target) or '無',
            )
        )
    for power, swap in product(range(2), repeat=2):
        for r in range(3 + power):
            n = empty(r, power, swap)
            record('block-empty', power, swap, r, 3 + power, n, motions[19, n][-1].name, 0, 0, '4E8B44')
    document(
        'route',
        '先找人，再決定要不要量距離',
        [
            [
                '[讀鍵條件](board-gate.md)通過後，`4C6DEA` 已消耗 20，`4C6DF2` 清 C+1393。`4C6E42` 呼 v71，依[名單順序](board-context.md)取第一人，不是最近的人。下表 F=0、M+104=7、M+132=1，鍵 8 同隊。**選錯路也不找下一個。**',
                '',
                *cases,
            ],
            [
                '## 叫到哪一支',
                '',
                '`L195029–195204`。未選到直去 `4C711C`。選到後看對手當下 +1737：非零時組 18 內分 2，其餘 1；零時 `7:18/19/20` 內分 2，組 11/12 內分 3，其餘 0。0、3 都到 `4C7098`；3 有另計統計的路。**不是** 1008 的第五值。',
                '',
                '* 內分 2：組 7 交 `502840`。18 減 14，`4C715C → 4C7150`。14、22…27 交 `4FFD50`，28…31 交 `5060C0`，餘 `4C6F33`。',
                '* 內分 1：12 減 1，`4C7188 → 4C7170`。1、21、22 交[勾射例](court-events.md) `4E9590`；2、4 各有入口，5…20、26/27 同 `509320`，23…25 走 v121。**3 直接跳走**，連 `4E89B0` 也沒叫。非 11/12 交 `4C708B`。',
                '* 內分 1、組 11：`43E000` 的 `43E090 → 43E06C` 先按子碼回類，類減 1 再查 `4C71A4`。類 0 直接 `4C7009`，類 8 走 v122。全 194 格含沒有選名的 4，不把「有格」當「有段」。兩個連招名單見 [第二下](block-second.md)。',
                '',
                *rows,
            ],
            [
                '## 都是值零，但送了什麼',
                '',
                '五個 `4E89B0` 呼入點都寫 C+1500=19、+1424=0。P+774 零取 `%3`，非零取 `%4`；餘 0、1 在 68A8 關時為 1、2，開時 15、16；餘 2、3 為 3、14。`4E8B44` 交 L.v29：首鍵自己、次鍵 0、19、號、**0**，帶原位置、兩向量及 −1/0/0。這裡沒寫 +1509、+1744，沒有開始新段。回來才查[播放與通知](block-notices.md)。',
            ],
        ],
        check,
    )
    return book
