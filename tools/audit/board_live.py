"""One unclaimed drop. Try a fresh D at each snapshot; no earlier trial is carried forward."""

from itertools import product
from typing import NamedTuple

from board_context import Candidate, select
from board_gate import Path, entrance, poll
from board_input import Keys, consume, cycle
from board_predict import Actor, Attempt, Read, attempt, query
from board_probe import TRY, document
from board_reach import measure, reach
from board_relay import NEGATIVE
from board_style import Proposal, propose
from board_touch import MISSED
from client import instructions, require, row, table
from creation_ui import csv, witnesses
from jumper_ball import DT, carry, launch
from jumper_curve import show
from jumper_flight import together
from jumper_notices import timing
from jumper_pool import lookup
from jumper_side import poses
from opening_pairs import SIX
from opening_probe import slot
from passing_probe import CHAR, hx, slots
from pick_flight import Contact
from pick_ground import samples
from pick_host import TEAMS
from pick_notices import at
from pick_probe import BALL
from steal_notices import sweep
from steal_probe import number
from step_spatial import fmt

TABLES = {
    'board-live': 'step before1272 before1276 before1280 before1312 B1212 pendingAfterC2 after1272 after1276 after1280 after1312 pointAfter contacts firstTime firstPoint',
    'board-trial': 'step pose list key role center U before52 after52 gateVA pollVA path opcode wrote16 query sampleTime forecast gap angle direction no value saved reason',
    'board-current': 'step pose list key distanceNow angleNow yNow testNow distanceUsed angleUsed yUsed testUsed diff',
}
PEOPLE = (2, 7)
POSITIONS = {'沿用': {2: -6.75, 7: -5.75}, '近框': {2: -9.25, 7: -9.75}}
STAND = 1, 19


class Frame(NamedTuple):
    step: int
    before: Read
    total: float
    request: int | None
    after: Read
    next_total: float
    contacts: tuple[Contact, ...]


def fall(pool, play, steal_clips):
    """Replay only the end of the prior witness and enough unclaimed loose steps for the latest probe."""
    prior = next(p for p in poses(1) if p.name == '新側')
    require(
        (prior.reference, prior.center[0], prior.other[0]) == (NEGATIVE, *POSITIONS['沿用'].values()),
        'old side',
    )
    item = lookup(pool, 13, 0, 0)
    t = timing(play['M'], True, DT)
    old = sweep(steal_clips[21, 5, 'M'])[1]
    require((t.shoot, t.end, at(old, 'AnimEnd') - 1) == (5, 12, 9), 'three notices')
    start = list(carry(0))[-1][-1]
    release = (prior.other[0], 1, prior.other[2])
    seq = tuple(together(item, 13, t, start.total, t.shoot, release, mirror=True))
    prev, last = seq[-2].ball, seq[-1].ball
    require(
        (prev.step, prev.after.state, last.step, last.queued, last.probe, last.after.state)
        == (12, 3, 13, True, 1.125, 2),
        'handoff from jumper',
    )
    b = Read(prev.point, prev.after.loose, 3, 1)
    total = prev.after.total
    start = launch(item, mirror=True)
    result = {}
    for i, w in enumerate(samples(start.position, start.velocity, [DT] * 11), 13):
        after = Read(w.result.point, w.clock)
        if i == 13:
            require(
                (last.point, last.after.loose, last.after.total) == (after.point, w.clock, w.total),
                'first loose point',
            )
        result[i] = Frame(i, b, total, 2 if i == 13 else None, after, w.total, w.new)
        b, total = after, w.total
    require([i for i, z in result.items() for _ in z.contacts] == [21], 'first ground pass')
    return result


class Trial(NamedTuple):
    actor: Actor
    gate: Path
    initial: Keys
    after: Keys
    op: int
    decision: Attempt | None = None
    proposal: Proposal | None = None


def trial(key, x, b, item, q, *, goal=NEGATIVE, boost=False):
    """F=0. Only the stationary 13..23 snapshots; identical facts on each local console."""
    role = MISSED.roles[SIX.index(key)]
    mirror = goal[0] < 0
    actor = Actor((x, 0, 0), TEAMS[key], role, (-1 if mirror else 1, 0, 0))
    u = cycle(Keys(), DT, '+')
    gate = poll(entrance(b.state, role, STAND), STAND, u.keys.first)
    require(u.deliver == (20,) and gate.clear is not None, 'one new D on each console')
    end = consume(u.keys)
    if gate.target == 0x53A9F0:
        require(not select([Candidate(k, *STAND) for k in SIX], key, TEAMS[key])[0], 'no block target')
        return Trial(actor, gate, u.keys, end, 1008)
    require(gate.target == TRY, '4C71D0 only')
    a = attempt(actor, b, goal, item, q, mirror=mirror)
    p = propose(actor, b, goal, a.direction, a.flag, first=a.saved, p781=boost, raw=1)
    return Trial(actor, gate, u.keys, end, 1011, a, p)


def explain(t):
    a = t.decision
    if not a:
        return '19:無候選'
    if a.tests is None:
        return a.path
    return csv(k for k, ok in zip(('角', '遠', '低', '高'), a.tests, strict=True) if not ok) or '過'


def verify(c):
    slot(c, 'Game', 14, 0xA179A0)
    slots(c, CHAR, {62: 0x484EC0})
    slots(c, BALL, {23: 0x480B30, 35: 0x47C800})
    instructions(
        c,
        {
            0xA16866: 'mov eax, dword ptr [edx + 0x38]',
            0xA16869: 'call eax',
            0xA16A6A: 'mov eax, dword ptr [edx + 0xf8]',
            0xA16A70: 'call eax',
            0xA16A78: 'mov eax, dword ptr [edx + 0x5a4]',
            0xA16A9C: 'mov ecx, dword ptr [edx + 0x504]',
            0xA16D29: 'jmp 0xa16a3a',
            0xA16E9D: 'call 0xa1aad0',
            0xA1AB0B: 'cmp dword ptr [eax + 0x80], 5',
            0xA1AB12: 'jne 0xa1ae46',
            0xA16ED3: 'mov edx, dword ptr [ecx + 0x88]',
            0xA16EDF: 'mov ecx, dword ptr [eax + 0x88]',
            0xA16EE7: 'mov eax, dword ptr [edx + 0x5c]',
            0xA16EEA: 'call eax',
            0x485273: 'call 0xb40ec0',
            0x48541B: 'call 0x4ccee0',
            0x485512: 'mov ecx, dword ptr [eax + 0x5dc]',
            0x48568D: 'call 0x50f930',
            0x4859C3: 'call 0x4e4270',
            0x4E59C6: 'call 0x480650',
            0x47C80A: 'add eax, 0x4bc',
            0x47C812: 'mov edx, dword ptr [eax]',
            0x47C814: 'mov dword ptr [ecx], edx',
            0x47C816: 'mov edx, dword ptr [eax + 4]',
            0x47C819: 'mov dword ptr [ecx + 4], edx',
            0x47C81C: 'mov eax, dword ptr [eax + 8]',
            0x47C81F: 'mov dword ptr [ecx + 8], eax',
            0x480B66: 'cmp dword ptr [eax + 0x58c], 0',
            0x480BC5: 'call 0x4806a0',
            0x480BDF: 'call 0x480730',
            0x480C6D: 'cmp dword ptr [edx + 0x4f8], 1',
            0x480C91: 'jmp 0x480fdc',
            0x480C9C: 'cmp dword ptr [edx + 0x4f8], 3',
            0x480CFC: 'jmp 0x480fdc',
            0x480D07: 'cmp dword ptr [eax + 0x4f8], 2',
            0x480D1A: 'fld dword ptr [ecx + 0x500]',
            0x480DC1: 'call eax',
            0x480DFD: 'call eax',
        },
    )
    witnesses(
        c,
        {
            163817: 'while ( *(_DWORD *)(this + 1420) != 0 )',
            163819: 'v15 = *(_DWORD *)sub_481BD0((_DWORD *)(this + 1404));',
            163826: 'sub_480730((double *)this);',
            163848: 'switch ( *(_DWORD *)(this + 1272) )',
            163850: 'case 1:',
            163851: '*(double *)(this + 1320) = a2 + *(double *)(this + 1320);',
            163854: '*(float *)(this + 1280) = *(float *)(this + 1280) + a2;',
            163856: 'his + 1304), *(float *)(this + 1280), (float *)(this + 1212));',
            163858: 'case 2:',
            163859: '*(float *)(this + 1280) = *(float *)(this + 1280) + a2;',
            163860: '*(double *)(this + 1312) = a2 + *(double *)(this + 1312);',
            163870: 'v3 = (int **)sub_5CE950(v2, v6, v7, *(float *)&Str1, v9);',
            163872: 'int *))(*(_DWORD *)this + 192))(this, v12[0], v12[1], v12[2]);',
            224909: 'if ( (*(_DWORD *)(*(_DWORD *)(this + 1488) + 1304) == 0',
            224910: '|| *(_DWORD *)(*(_DWORD *)(this + 1488) + 1360) != 0',
            224911: '|| *(_DWORD *)(*(_DWORD *)(this + 1488) + 1272) == 3',
            224913: '&& *(_BYTE *)(*(_DWORD *)(this + 1488) + 1347) == 0 )',
            224915: 'sub_50ED70((void *)this, 1, 0);',
            224924: '*(_DWORD *)(this + 1500) = 16;',
        },
    )


def report(c, pool, play, steal_clips, board_clips, record, check):
    verify(c)
    frames = fall(pool, play, steal_clips)
    item = lookup(pool, 13, 0, 0)
    grid = table(
        '按 D 步',
        '球／備份',
        '讀 B+1312',
        '讀 B+1212',
        '外推 Y（M／F）',
        '2 和 7 各送的號:值（M）',
        'F 值（2／7）',
    )
    for step, z in frames.items():
        seen = {}
        b = z.before
        record(
            'board-live',
            step,
            b.state,
            b.backup,
            number(z.total),
            number(b.clock),
            fmt(b.point),
            z.request,
            z.after.state,
            z.after.backup,
            number(z.next_total),
            number(z.after.clock),
            fmt(z.after.point),
            len(z.contacts),
            number(z.contacts[0].moment) if z.contacts else None,
            fmt(z.contacts[0].point) if z.contacts else None,
        )
        for (pose, place), tag, k in product(POSITIONS.items(), 'MF', PEOPLE):
            v = trial(k, place[k], b, item, query(board_clips, tag))
            a, p = v.decision, v.proposal
            known = a and a.probe
            record(
                'board-trial',
                step,
                pose,
                tag,
                k,
                v.actor.role,
                fmt(v.actor.point),
                20,
                v.initial.first,
                v.after.first,
                hx(v.gate.site),
                hx(v.gate.poll),
                a.path if a else '火鍋',
                v.op,
                int(a.wrote16) if a else None,
                number(a.probe.q if known else None),
                number(a.probe.time if known else None),
                show(a.point if a else None),
                number(a.gap if a else None),
                number(a.angle if a else None),
                a.direction if a else None,
                p.no if p else None,
                p.value if p else None,
                show(p.target if p else None),
                explain(v),
            )
            if known:
                angle, gap, tests = measure(v.actor.point, NEGATIVE, b.point, reach(v.actor.stats))
                record(
                    'board-current',
                    step,
                    pose,
                    tag,
                    k,
                    *map(number, (gap, angle, b.point[1])),
                    int(all(tests)),
                    *map(number, (a.gap, a.angle, a.point[1])),
                    a.flag,
                    int(all(tests) != bool(a.flag)),
                )
            if pose == '近框':
                seen[k, tag] = v
        y = '/'.join(number(seen[2, t].decision.point[1]) for t in 'MF') if step > 13 else '—'
        desc = []
        fs = []
        for k in PEOPLE:
            m = seen[k, 'M'].proposal
            desc.append(f'{m.no}:{m.value}' if m else '1008')
            f = seen[k, 'F'].proposal
            fs.append(str(f.value) if f else '—')
        grid.append(
            row(step, f'{b.state}/{b.backup}', number(b.clock), fmt(b.point), y, '、'.join(desc), '/'.join(fs))
        )
    document(
        'live',
        '晚一輪球還很高，交的卻已是 0',
        [
            [
                '## 接 11:3 的新側失',
                '',
                '重算[出手](jumper-example.md)：2、7 都 M，離手步 5，7 的 `21:5` 第 9 步結束，2 的 `11:3` 第 12 步結束。第 13 步開始兩人 **1:19**。鏡射 X，解 13 fail 0。此表每列只在指定步按 D，**前面都沒人碰球**，不把上一列的動作套入下一列。',
                '* `board-live` 的步以 C 讀時為準，`pointAfter` 才是這步末的 B。`A16A70` 逐人，`48541B` 早於 `4859C3`。第 13 步 2 的 +1738 仍開，+1828 計到 1.125，排 2；即使後面還有 7，`A16EEA` 未到，**兩邊仍讀球 3**。無人取球時，第一次接地在掉球後 1.0792471 秒，即**第 21 步末**的 (1,1.125]。第 22 步才首次讀到反彈後的位置。',
                '* 各在自己本機按 D；Game、F=0、K=2、階段 1、dt=.125。每次新交 20，+1678、遮罩、+2240 清。角色 2 和 3，異隊無組 30；第 13 步給 7 [v71 無目標](board-context.md)。此時 7 送 1008，2 走 1011 的方向 1、旗 0。此後無 +1338、39、46、47、48、49 改支。',
                '* 下表另給**近框**讀值：2 和 7 在 X=−9.25、−9.75，Y=Z=0，兩人都朝 −X。J=R=50、修正零、+781 關。列的只到[選號送值](board-style.md)。另換本次查時清單 F，不倒推上一球為 F。',
                *grid,
            ],
            [
                '## 不能拿眼前的高度代入',
                '',
                '第 18 步現位高約 2.701。兩人都是方向 4 → 號 7。M 查 16:1，外推 **1.8137469**，距與角也過；F 算得 **1.6277692**，少了高度。第 19 步現位仍超過 2，但兩份清單的外推都太低。`board-current` 把[同一套比較](board-reach.md)另套當下球，只作反例。',
                '* `board-trial` 還列「沿用」，即上篇**新側**那兩個 X（−6.75、−5.75），不是上篇名為「原位」的一列。兩人都太遠。每次給定讀值，不推演能否跑到，也不假設每步 ORIGIN 相同。',
                '* 上表過了不代表能拿到。再看[兩筆 1011](board-example.md)，從交付時點推回授球時 B 還在哪裡。',
            ],
        ],
        check,
    )
    return frames
