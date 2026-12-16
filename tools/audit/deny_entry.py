"""One local D poll. Do not bypass v71 just because a particular motion has a 4C6CE0 arm."""

from itertools import product
from typing import NamedTuple

from alley_probe import GROUPS
from assist_probe import display
from block_drive import DRIVE
from block_probe import EMPTY, ENTRY, SHORT
from block_route import dispatch
from board_context import Candidate, select
from board_gate import entrance, poll
from client import instructions, require, row, table
from creation_ui import csv
from deny_probe import RECEIVE, TIP, document
from jumper_route import follow
from opening_probe import census
from passing_probe import CHAR, hx, slots

TABLES = {
    'deny-door': 'B1272 B1349 B1338 group no mask local callVA fn readVA clearVA nextVA',
    'deny-door-path': 'B1272 B1349 B1338 callVA taken',
    'deny-select': 'case order key reason group no armed inner class callVA fn route aimKey',
}


class Pick(NamedTuple):
    person: Candidate | None
    why: str
    route: tuple

    @property
    def key(self):
        return self.person.key if self.person else None


def first(people, book):
    """7 local, F=0, 69A8 off, snapshots identified by unique keys. No sort by distance."""
    require(len({p.key for p in people}) == len(people), 'distinct keys')
    key, why = select(people, 7, 1)
    person = next((p for p in people if p.key == key), None)
    return Pick(person, why, dispatch(person, book.classes))


def run(book, player, b, *, other=False, mask=0, own=(1, 19)):
    gate = poll(entrance(b, 3, own, other=other), own, mask=mask)
    return gate, first((player,), book) if gate.target == 0x53A9F0 else None


def branches(state, other, tipped):
    if state == 1:
        return {0x4CCF2D if tipped else 0x4CCF4F}
    jumps = {0x4CCEF9}
    if state == 3:
        return jumps | {0x4CD069}
    jumps.add(0x4CD04D)
    if state == 4:
        return jumps | {0x4CD134, 0x4CD3C1}
    require(state == 2, 'four states')
    jumps.update([0x4CD150, 0x4CD27A, 0x4CD35A, 0x4CD375])
    if not other:
        jumps.add(0x4CD3A1)
    return jumps


def verify(c):
    slots(c, CHAR, {71: 0x53A9F0, 85: 0x4D4460})
    census(c, {ENTRY: (0x4CD025, 0x4CD11A, 0x4CD3A6, 0x4CD407), RECEIVE: (0x4C6F41,)})
    instructions(
        c,
        {
            0x485335: 'cmp dword ptr [eax + 0x80], 1',
            0x485369: 'jne 0x48550c',
            0x485384: 'jne 0x48550c',
            0x4853F0: 'cmp dword ptr [ebp - 0xc8], 2',
            0x48541B: 'call 0x4ccee0',
            0x4CCEF2: 'cmp dword ptr [ecx + 0x4f8], 1',
            0x4CCF11: 'cmp dword ptr [ebp - 8], 4',
            0x4CCF24: 'movzx ecx, byte ptr [eax + 0x53a]',
            0x4CCF4B: 'cmp dword ptr [ebp - 0xc], 3',
            0x4CD046: 'cmp dword ptr [eax + 0x4f8], 3',
            0x4CD12D: 'cmp dword ptr [ecx + 0x4f8], 2',
            0x4CD398: 'movzx edx, byte ptr [ecx + 0x545]',
            0x4CD3BA: 'cmp dword ptr [eax + 0x5a4], 1',
            0x4CD3FB: 'cmp dword ptr [edx + 0x5a4], 3',
            0x4CD402: 'jne 0x4cd40c',
            0x4C6CFE: 'and edx, 4',
            0x4C6D94: 'cmp dword ptr [ecx + 0x5dc], 1',
            0x4C6DC8: 'push 0x14',
            0x4C6DD2: 'mov eax, dword ptr [edx + 0x154]',
            0x4C6DD8: 'call eax',
            0x4C6DDF: 'je 0x4c7149',
            0x4C6DEA: 'call 0x541b60',
            0x4C6DF2: 'mov byte ptr [edx + 0x571], 0',
            0x4C6E42: 'call eax',
            0x4C6E52: 'je 0x4c7119',
            0x4C6E7C: 'call 0x4cc0a0',
            0x4CC0AA: 'mov al, byte ptr [eax + 0x6c9]',
            0x4C6E8C: 'cmp dword ptr [ebp - 0x14], 0x12',
            0x4C6E92: 'mov dword ptr [ebp - 4], 2',
            0x4C6E9B: 'mov dword ptr [ebp - 4], 1',
            0x4C6EA4: 'cmp dword ptr [ebp - 0x14], 7',
            0x4C6EAE: 'cmp eax, 0x12',
            0x4C6EB7: 'cmp ecx, 0x13',
            0x4C6EC0: 'cmp edx, 0x14',
            0x4C6EC5: 'mov dword ptr [ebp - 4], 2',
            0x4C6EDA: 'mov dword ptr [ebp - 4], 3',
            0x4C6EEB: 'jne 0x4c6f3a',
            0x4C6F1B: 'call 0x4ffd50',
            0x4C6F29: 'call 0x5060c0',
            0x4C6FE2: 'call 0x43e000',
            0x4C7009: 'call 0x4e89b0',
            0x4C7017: 'call 0x4f80f0',
            0x4C708B: 'call 0x4e89b0',
            0x4C7098: 'call 0x4e89b0',
            0x4C711C: 'call 0x4e89b0',
            0x4C7147: 'mov byte ptr [edx], cl',
            0x4E89D2: 'mov dword ptr [ecx + 0x5dc], 0x13',
            0x4E89DF: 'mov dword ptr [edx + 0x590], 0',
            0x4E8B44: 'call eax',
        },
    )


def examples():
    for g in (7, 11, 18):
        for n, armed in product(GROUPS[g], (False, True)):
            yield f'{g}:{n}/{int(armed)}', (Candidate(2, g, n, armed),)
    a = Candidate(2, 7, 19)
    b = Candidate(2, 11, 142, True)
    for name, p in [
        ('已出', Candidate(3, 11, 55)),
        ('跨組', Candidate(1, 9, 20)),
        ('同隊', Candidate(8, 7, 19)),
        ('未備', Candidate(3, 18, 22)),
        ('三分前', Candidate(3, 7, 42)),
    ]:
        for q in a, b:
            yield f'{name}先/{q.no}', (p, q)
            yield f'{name}後/{q.no}', (q, p)


def report(c, book, record, check):
    verify(c)
    code = c.asm(0x4CCEE0)
    for state, other, tipped in product((1, 2, 3, 4), range(2), range(2)):
        jumps = branches(state, other, tipped)
        path = tuple(follow(code, 0x4CCEE0, 0x4CD40C, jumps))
        e = entrance(state, 3, (1, 19), other=other, tipped=tipped)
        require(
            [(pc, a) for pc, o, a, _ in path if o == 'call'] == ([(e.site, hex(e.fn))] if e.site else []),
            'role 3 standing',
        )
        record('deny-door-path', state, other, tipped, hx(e.site), csv(map(hx, sorted(jumps))))
        for pair, mask, local in product(((1, 19), (4, 32), (4, 38), (19, 10)), (0, 2, 4), range(2)):
            q = poll(entrance(state, 3, pair, other=other, tipped=tipped), pair, local=local, mask=mask)
            record('deny-door', state, other, tipped, *pair, mask, local, *map(hx, q))
    rows = []
    for name, people in examples():
        pick = first(people, book)
        p, why, route = pick
        k = book.classes[p.no] if p and p.group == 11 and route.path == 1 else None
        pair = (p.group, p.no, int(p.armed)) if p else (None,) * 3
        aim = 0 if route.target == EMPTY else pick.key
        seq = csv(f'{x.key}={x.group}:{x.no}/{int(x.armed)}' for x in people)
        record(
            'deny-select',
            name,
            seq,
            pick.key,
            why,
            *pair,
            route.path,
            k,
            hx(route.site),
            hx(route.target),
            route.reason,
            aim,
        )
        if len(people) == 1:
            x = people[0]
            expected = EMPTY
            if x.group == 7 and x.no != 42 and not x.armed:
                expected = RECEIVE
            if x.group == 11 and x.no == 142 and x.armed:
                expected = SHORT
            if x.group == 18 and x.armed:
                expected = DRIVE if x.no < 28 else TIP
            require(route.target == expected and (not k or x.no not in book.mapping), f'route {name}')
        if name in (
            '7:19/0',
            '7:19/1',
            '7:42/0',
            '7:20/0',
            '11:55/1',
            '11:142/1',
            '11:142/0',
            '18:22/0',
            '18:22/1',
            '18:28/1',
            '跨組先/19',
            '已出先/142',
            '已出後/142',
            '三分前先/19',
        ):
            rows.append(row(seq, why, display(route.path), route.reason, hx(route.site), hx(route.target), aim))
    document(
        'entry',
        '球 4 也問 20，問完才選對手',
        [
            [
                '7 本機、角色 3、1:19，階段 1，K=2、F=0、69A8 關。UI+324、P+836 不擋。`deny-door-path` 從 `4CCEE0` 依 PE 跳轉走到 `4CD40C`，核路上所有 call。只改 B+1272、1349、1338，後兩欄不是同一個旗。',
                '* 球 1：+1338 零到 `4CD025`；球 3：`4CD11A`。球 4 不合 1、3、2，**預設支**仍驗角色，`4CD407`。不是角色 1 的 `4CD3E4` 直接改球。',
                '* 球 2：先過[防方名單](board-gate.md)，+1349 非零 `4CD3A6`，否則 `4CD3B0` 查籃板。`deny-door` 再換動作、遮罩及本機讀值。4:32 可過火鍋名單卻過不了球 2 外層，4:38 則相反。',
                '* 前四個火鍋入口同呼 `4C6CE0`。C+1384=1、遮罩 4 不擋、自己組號過、`4C6DD8` 問到 20，`4C6DEA` 先清 20，再清 +1393。不是等選到人才消耗。籃板支用遮罩 2，另給 +1678=0、動作 11 不按。',
            ],
            [
                '## 第一個就停',
                '',
                '以 `鍵=組:號/1737` 表示一次讀值。`deny-select` 先走 [53A9F0](board-context.md)，才按[內分、表與類](block-route.md)分派。末欄是各函式給的次鍵；給定可查、獨立一次，不含其後其他人改寫。',
                *table('名單順序', '取人依據', '內分', '理由', '呼點', '去處', '次鍵'),
                *rows,
                '',
                '`4E89B0` 選空判號、改組 19、清次鍵，送第五值 0。`7:42` 未備時甚至不是人選；`7:19` **已備**反而進另一條空判。額外名單是交換次序的讀點，不保證同場同時形成。',
            ],
        ],
        check,
    )
