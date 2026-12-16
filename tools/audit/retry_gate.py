"""Reuse the actual role/ball gates, including the other shooter's still-visible pair at 7's poll."""

from itertools import product
from typing import NamedTuple

from block_probe import EMPTY
from block_route import dispatch
from board_context import Candidate, select
from board_gate import Path, entrance, poll
from board_input import Keys, consume, cycle
from board_predict import Read
from board_probe import TRY
from client import instructions, require, row, single, table
from creation_ui import csv, witnesses
from jumper_ball import DT
from passing_probe import CHAR, hx, indexed, slots
from retry_probe import STAND, document, text
from steal_probe import number
from step_probe import reals

TABLES = {
    'retry-gate': 'case step key role pair seen2 active2 B1272 B1276 B1337 pending site fn poll clear target v71 inner branch op',
    'retry-filter': 'case step key local mask C1678 held site poll clear target op',
    'retry-held': 'case key down release step edge timeout actions U45 U52 U53 timer pair B1272 poll clear op after52 next',
    'retry-poll': 'case key down release firstPoll sendStep op sent13 onlyAtEnd',
}

PEOPLE = (2, 7)


class Context(NamedTuple):
    step: int
    key: int
    role: int
    pair: tuple
    seen: tuple
    active: bool
    ball: Read
    b1337: bool
    pending: int | None


def context(x, group, j, key):
    """After own slot, before 48541B. No fresh input before j. Start AFTER the release step."""
    s = x.time
    require(s.release < j <= x.frames[-1].step and key in PEOPLE, 'two actors after release')
    b = group[j - 1].ball
    after2 = key == 7 and s.first == 2
    # If 7 goes first it has not yet seen the new C2 slot, even if C2 retires in this step.
    pair2 = s.actor(j - int(key == 7 and not after2))
    pair = pair2 if key == 2 else (19, x.no) if j < s.guard.end else STAND
    w = x.at(j if after2 else j - 1)
    pending = w.decision.request if after2 and w.decision else None
    require(not w.clock.armed, '1737 cleared')
    return Context(
        j, key, 2 if key == 2 else 3, pair, pair2, w.clock.active, b, w.step >= x.expiry.step, pending
    )


class Press(NamedTuple):
    gate: Path
    op: int | None = None
    candidate: int | None = None
    inner: int | None = None
    branch: int | None = None


def press(a, held=True, *, local=True, mask=0, locked=False):
    g = entrance(a.ball.state, a.role, a.pair, protected=a.ball.f1347, tipped=a.ball.f1338)
    p = poll(g, a.pair, held, local=local, mask=mask, blocked=locked)
    if p.target is None:
        return Press(p)
    if p.target == TRY:
        return Press(p, 1011)
    require(a.key == 7 and p.target == 0x53A9F0, 'one possible target, no 1349')
    z = Candidate(2, *a.seen)
    k, _ = select((z,), 7, 1)
    result = dispatch(z if k else None, {})  # +1737=0, hence no class lookup
    require(result.target == EMPTY, 'not a second dunk attempt')
    return Press(p, 1008, k, result.path, result.site)


def hold(sequence, down, up=None):
    """A single D down, with optional up before the first consumption. Ignore other input."""
    require(up is None or up > down, 'order of edges')
    k = Keys()
    for j, a in sequence.items():
        if j < down:
            continue
        edge = '+' if j == down else '-' if j == up else ''
        u = cycle(k, DT, edge)
        q = press(a, u.keys.first)
        k = consume(u.keys) if q.gate.clear else u.keys
        yield a, edge, u, q, k
        if q.gate.clear:
            break


def verify(c):
    slots(c, CHAR, {62: 0x484EC0, 65: 0x4D6F50, 71: 0x53A9F0, 85: 0x4D4460})
    require(indexed(c, 0x4D74E0, 9, 0x4D7568) == 0x4D71EC, '20 down')
    instructions(
        c,
        {
            0xA16869: 'call eax',
            0xA16A70: 'call eax',
            0x485273: 'call 0xb40ec0',
            0x48541B: 'call 0x4ccee0',
            0x4859C3: 'call 0x4e4270',
            0xA16EEA: 'call eax',
            0x4CD046: 'cmp dword ptr [eax + 0x4f8], 3',
            0x4CD056: 'mov edx, dword ptr [ecx + 0x5a4]',
            0x4CD069: 'je 0x4cd117',
            0x4CD077: 'cmp dword ptr [eax + 0x5dc], 4',
            0x4CD0EC: 'cmp dword ptr [eax + 0x5dc], 1',
            0x4CD0F8: 'cmp dword ptr [ecx + 0x5dc], 2',
            0x4CD104: 'cmp dword ptr [edx + 0x5dc], 0x36',
            0x4CD10B: 'jne 0x4cd115',
            0x4CD110: 'call 0x4c71d0',
            0x4CD11A: 'call 0x4c6ce0',
            0x4CD12D: 'cmp dword ptr [ecx + 0x4f8], 2',
            0x4CD13D: 'mov eax, dword ptr [edx + 0x5a4]',
            0x4CD1FD: 'cmp dword ptr [edx + 0x5dc], 1',
            0x4CD209: 'cmp dword ptr [eax + 0x5dc], 2',
            0x4CD215: 'cmp dword ptr [ecx + 0x5dc], 0x36',
            0x4CD230: 'movzx ecx, byte ptr [eax + 0x543]',
            0x4CD244: 'movzx ecx, byte ptr [eax + 0x53a]',
            0x4CD25C: 'call 0x4c71d0',
            0x4CD266: 'call 0x4c71d0',
            0x4CD273: 'cmp dword ptr [edx + 0x5dc], 4',
            0x4CD353: 'cmp dword ptr [eax + 0x5dc], 0x22',
            0x4CD36E: 'cmp dword ptr [eax + 0x5dc], 1',
            0x4CD37A: 'cmp dword ptr [ecx + 0x5dc], 2',
            0x4CD386: 'cmp dword ptr [edx + 0x5dc], 0x36',
            0x4CD398: 'movzx edx, byte ptr [ecx + 0x545]',
            0x4CD3B0: 'call 0x4c71d0',
            0x4C71DA: 'movzx ecx, byte ptr [eax + 0x68e]',
            0x4C71E3: 'jne 0x4c722c',
            0x4C71E5: 'push 0x14',
            0x4C71F5: 'call edx',
            0x4C7213: 'and eax, 2',
            0x4C721F: 'call 0x541b60',
            0x4C7227: 'call 0x50e260',
        },
    )
    instructions(
        c,
        {
            0x4C6D88: 'cmp dword ptr [eax + 0x5dc], 2',
            0x4C6D94: 'cmp dword ptr [ecx + 0x5dc], 1',
            0x4C6DA0: 'cmp dword ptr [edx + 0x5dc], 0x22',
            0x4C6DBB: 'cmp dword ptr [edx + 0x5dc], 0x36',
            0x4C6DC2: 'jne 0x4c7149',
            0x4C6DC8: 'push 0x14',
            0x4C6DD8: 'call eax',
            0x4C6DEA: 'call 0x541b60',
            0x4C6E42: 'call eax',
            0x4C6E7C: 'call 0x4cc0a0',
            0x4CC0AA: 'mov al, byte ptr [eax + 0x6c9]',
            0x4C6ECE: 'cmp dword ptr [ebp - 0x14], 0xb',
            0x4C6EDA: 'mov dword ptr [ebp - 4], 3',
            0x4C7098: 'call 0x4e89b0',
            0x4C711C: 'call 0x4e89b0',
            0x4E89D2: 'mov dword ptr [ecx + 0x5dc], 0x13',
            0x4E8B13: 'push 0x13',
            0x4E8B44: 'call eax',
            0x4D4494: 'call 0x581170',
            0x4D44CF: 'call edx',
            0x4D7115: 'call 0x486f40',
            0x4D71EF: 'call 0x53ec60',
            0x4D720C: 'mov byte ptr [ecx + 0x70d], 1',
            0x4D7222: 'call 0x4d1cb0',
            0x4D1CBC: 'mov dword ptr [eax + 0x6e8], 0',
            0x4D1CCF: 'cmp dword ptr [edx + 0x4f8], 1',
            0x4D1D51: 'cmp dword ptr [edx + 0x4f8], 3',
            0x4D1D71: 'cmp dword ptr [eax + 0x4f8], 2',
            0xB2B11B: 'fcomp qword ptr [0x107ddb8]',
            0xB2B126: 'jne 0xb2b183',
            0xB2B152: 'push 0xd',
            0xB2B15F: 'call edx',
            0xB2B2FD: 'mov byte ptr [eax + 0x20], 0',
            0xB2B34D: 'mov byte ptr [eax + 0x20], 1',
            0xB2B39D: 'movzx eax, byte ptr [eax + 0x20]',
            0xB2CE44: 'push 0x14',
            0xB2CE51: 'call edx',
            0xB2CEA6: 'push 0x14',
            0xB2CEB3: 'call eax',
            0x541BE5: 'call edx',
        },
    )
    reals(c, {0xB2B11B: single(0.2)})
    witnesses(
        c,
        {
            165739: 'DActor::sub_B40EC0((char *)this, *(float *)&a3);',
            165758: 'sub_4CCEE0(this, a3);',
            165905: 'sub_4E4270(this, *(float *)&a3);',
            197813: 'v3 = *(_DWORD *)(this + 1444);',
            197820: 'if ( *(_DWORD *)(this + 1500) == 4',
            197828: '|| *(_DWORD *)(this + 1500) == 1',
            197832: 'sub_4C71D0(this);',
            197836: 'v2 = *(_DWORD *)(this + 1444);',
            197854: '&& *(_DWORD *)(this + 1500) != 1',
            197860: 'if ( *(_BYTE *)(*(_DWORD *)(this + 1488) + 1349) == 0 )',
            197862: 'sub_4C71D0(this);',
            197866: 'sub_4C6CE0((_BYTE *)this);',
            197879: '|| *(_DWORD *)(this + 1500) == 1',
            197885: '47) == 0 || *(_BYTE *)(*(_DWORD *)(this + 1488) + 1338) != 0 )',
            197886: 'sub_4C71D0(this);',
            195009: 'if ( *((_DWORD *)this + 346) != 1 || (*((_DWORD *)this + 350) & 4) == 0 )',
            195020: '|| *((_DWORD *)this + 375) == 1',
            195024: 'thiscall **)(_BYTE *, int))(*(_DWORD *)this + 340))(this, 20);',
            195028: '*(this + 1393) = 0;',
            195038: 'v2 = sub_4CC0A0(*(_BYTE **)(v11 + 40));',
            195172: 'result = sub_4E89B0((int)this);',
            195195: 'result = sub_4E89B0((int)this);',
            197308: 'return *(this + 1737);',
            195220: 'if ( *(_BYTE *)(a1 + 1678) == 0 )',
            195222: '(int (__thiscall **)(int, int))(*(_DWORD *)a1 + 340))(a1, 20);',
            195225: 'sub_541B60(a1, 0x14u);',
            195226: 'LOBYTE(v1) = sub_50E260(a1);',
            201061: 'if ( !sub_581170(v5, *(_DWORD *)(this + 1256)) )',
            201064: 'return (*(int (__thiscall **)(int, int))(*(_DWORD *)v3 + 24))(v3, a2) != 0;',
            281767: 'return *(_DWORD *)(this + 104) == *(_DWORD *)a2;',
            209765: '19,',
            209767: '0,',
            202216: 'case 13:',
            202234: '*((_BYTE *)a1 + 1805) = !sub_53EC60((int)a1) || *((_BYTE *)a1 + 1789) == 0;',
            202235: 'sub_4D1CB0(a1);',
            199920: '*(this + 442) = 0;',
            199921: 'if ( *(_DWORD *)(*(this + 372) + 1272) == 1 )',
            199941: 'else if ( *(_DWORD *)(*(this + 372) + 1272) == 3 )',
            248189: 'thiscall **)(int, unsigned int))(*(_DWORD *)v3 + 16))(v3, a2);',
            945840: 'if ( *(this + i + 30) > 0.20000000298023224 )',
            945851: '(*(void (__thiscall **)(float *, int))(*(_DWORD *)this + 20))(this, 13);',
            945906: '*((_BYTE *)this + a2 + 32) = 0;',
            945923: '*((_BYTE *)this + a2 + 32) = 1;',
            945935: 'return *(this + a2 + 32);',
            946762: '(*(void (__thiscall **)(float *, int))(*(_DWORD *)this + 20))(this, 20);',
        },
    )


def report(c, data, flights, record, check):
    verify(c)
    book = {}
    choices = table('例', '步', '人', '自己', '所見 2', '+1738', '球', '+1337', '待排', '查 20', '找人後', '送')
    held = table('例', '人', '按', '放', '13', '首問', '消耗', '送')
    for name, x in data.items():
        s = x.time
        for k in PEOPLE:
            run = book[name, k] = {}
            for j in range(s.release + 1, x.frames[-1].step + 1):
                a = run[j] = context(x, flights[name], j, k)
                z = press(a)
                record(
                    'retry-gate',
                    name,
                    j,
                    k,
                    a.role,
                    text(a.pair),
                    text(a.seen),
                    int(a.active),
                    a.ball.state,
                    a.ball.backup,
                    int(a.b1337),
                    a.pending,
                    *[hx(t) for t in z.gate],
                    z.candidate,
                    z.inner,
                    hx(z.branch),
                    z.op,
                )
                if (name, j) in (
                    ('先備失', 16),
                    ('先備失', 17),
                    ('先備失', 18),
                    ('換段後', 12),
                    ('換段後', 13),
                    ('換段後', 17),
                    ('離手後', 17),
                    ('七先失', 16),
                ):
                    choices.append(
                        row(
                            name,
                            j,
                            k,
                            text(a.pair),
                            text(a.seen),
                            int(a.active),
                            a.ball.state,
                            int(a.b1337),
                            a.pending or '—',
                            hx(z.gate.poll) or '—',
                            hx(z.branch) or '—',
                            z.op or '—',
                        )
                    )
                if name in ('先備失', '換段後') and j in (12, 13, 17, 18):
                    for local, mask, lock, key in product(range(2), (0, 2, 4, 6), range(2), range(2)):
                        y = press(a, key, local=local, mask=mask, locked=lock)
                        g = y.gate
                        record(
                            'retry-filter',
                            name,
                            j,
                            k,
                            local,
                            mask,
                            lock,
                            key,
                            hx(g.site),
                            hx(g.poll),
                            hx(g.clear),
                            hx(g.target),
                            y.op,
                        )
            if name not in ('先備失', '失序1', '換段後', '離手後', '十三七先', '殘失退'):
                continue
            end = s.end if k == 2 else s.guard.end
            for down in range(s.release + 1, s.end + 2):
                for up in (None, down + 1):
                    first = sent = opcode = timeout = None
                    for a, edge, u, q, last in hold(run, down, up):
                        keys = u.keys
                        g = q.gate
                        record(
                            'retry-held',
                            name,
                            k,
                            down,
                            up,
                            a.step,
                            edge,
                            u.timeout,
                            csv(u.deliver),
                            keys.d,
                            keys.first,
                            keys.second,
                            number(keys.timer),
                            text(a.pair),
                            a.ball.state,
                            hx(g.poll),
                            hx(g.clear),
                            q.op,
                            last.first,
                            csv(last.pending),
                        )
                        if first is None and g.poll:
                            first = a.step
                        if u.timeout:
                            timeout = a.step
                        if g.clear:
                            sent, opcode = a.step, q.op
                    record('retry-poll', name, k, down, up, first, sent, opcode, timeout, int(sent == end))
                    if (
                        k == 2
                        and name in ('先備失', '失序1', '換段後')
                        and (down == 12 or up is None and down in (17, 18))
                    ):
                        held.append(
                            row(
                                name,
                                k,
                                down,
                                up or '—',
                                timeout or '—',
                                first or '—',
                                sent or '—',
                                opcode or '—',
                            )
                        )
    document(
        'gate',
        '搶板前，先確認這一步有問 D',
        [
            [
                '## 兩人各自按，不套回前一列',
                '',
                '每例從離手**下一步**起。2 由 `4E6960` 改角色 2；7 仍角色 3。只看[這兩個入口](board-gate.md)，另給 F=0、K=2、phase=1、各本人本機、一般輸入、kind=1、遮罩和 +1678 清、+1338/47/49 零。每列給全新 D。球是[上步末](retry-ball.md)，待排是 **2 的到期已跑完、B 還沒消化**的這一筆。',
                *choices,
                '',
                '* 2：`11:143` 不是可問組。`AnimEnd` 回 `1:19` **後**才到 `48541B`。球 3 亦可 `4CD110`，球 2 才 `4CD25C/266`；經 `4C71F5`。同一步 `4859C3` 還要更後面，不能把 B 末態或清完的 +1738 拿回來。',
                '* 7：球 3 直接進 `4C6CE0`，裡面再篩自己的組，`19:10/13` 不行。站姿時 `4C6E42` 依序，給只有 2 可能入選。見 `11:143` 仍能找到，卻早已清 +1737，內分 3；見 `1:19` 根本找不到。`4C7098` 和 `4C711C` 都是[空判](block-route.md)，**1008，不是 1011**。球 2 另走 `4CD3B0`。',
                '* `retry-gate` 的 active2 取輪到這個人時的 +1738，見到待排不使球先切 2。`七先失` 的 7 在步 16 還看得到 `11:143`，因 2 還沒有推槽。`retry-filter` 單獨改旗：`4C71DA` 先看 +1678，遮罩 2 在 v85 後；火鍋先看遮罩 4。',
            ],
            [
                '## 一直按住還有 20 嗎',
                '',
                '讓上次 D 早已放開且窗歸零，現在只按一次，另給期間沒有別人清鍵或換段。從按下列到首次消耗或 26。放是預定放開步，即使表提前停止。`retry-held` 是逐步，`retry-poll` 是每次試驗的摘要。',
                *held,
                '',
                '`4D7115 → 486F40(0)` 的持球臂不取這兩個角色。20 經 `4D71EF` 看預定、寫 +1805，`4D7222` 清 +1768。`B2B11B` 過 .2f 且仍按，交的是 13，**不會把原 +52 清掉**；短按放開才清。第一次真的讀到才在 `541B60(20)` 清 +52，另排 −20。這部分只算[按鍵](board-input.md)與本次消耗，1011 能否帶 1 還要[量球](retry-reach.md)。',
            ],
        ],
        check,
    )
    return book
