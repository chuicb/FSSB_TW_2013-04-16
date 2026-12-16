"""Back up to the 11:3 witnesses. Recompute C2 before asking what a fresh or retained 20 sees on C7."""

from typing import NamedTuple

from block_probe import EMPTY, document
from block_route import dispatch, empty
from board_context import Candidate, select
from board_gate import entrance, poll
from board_input import Keys, consume, cycle
from board_live import STAND
from client import instructions, require, row, table
from creation_ui import csv, witnesses
from jumper_ball import DT
from jumper_notices import finish, timing
from jumper_pool import lookup
from jumper_release import simulate
from passing_probe import CHAR, hx, indexed, slots
from pick_notices import at
from steal_event import event
from steal_finish import finish as end7
from steal_notices import sweep
from steal_probe import number

TABLES = {
    'block-prior': 'order step C2pair C2event C1737 C1738 C1828 pending B1272 C7events C7pair gateVA pollVA U52after selected reason path site target key2 no value',
    'block-held': 'case step edge deliver pair first timer armed pollVA after52 reserved sendVA value',
}


class Snapshot(NamedTuple):
    step: int
    other: Candidate
    active: bool
    t: float
    request: int | None
    state: int
    pair: tuple
    marks: tuple


class Test(NamedTuple):
    gate: object
    key: int | None = None
    reason: str = '未輪詢'
    path: int | None = None
    site: int | None = None
    target: int | None = None


def text(pair):
    return ':'.join(map(str, pair))


def prior(item, jump, old, *, seven_first=False, stand=False):
    """Step 0 already finished. No D action is carried from one snapshot to the next."""
    times = timing(jump, True, DT)
    ticks = sweep(old)[1]
    require(
        (times.shoot, times.end, at(ticks, 'AnimEnd'), at(ticks, 'StealIn')) == (5, 12, 10, 10), 'three clocks'
    )
    require(event((21, 5)).queue is None and finish(False)[2:4] == end7(21, 0, False)[:2] == STAND, 'returns')
    for j, _, before, after, _, expired in simulate(times, item.duration, DT):
        if not j:
            continue
        index = j - int(seven_first)
        clock = before if seven_first else after
        g, n = (11, 3) if index < times.end else STAND
        marks = () if stand or j >= len(ticks) else ticks[j].notices
        pair = STAND if stand or j + 1 >= len(ticks) else (21, 5)
        x = Candidate(2, g, n, clock.armed)
        yield Snapshot(
            j,
            x,
            clock.active,
            clock.elapsed,
            2 if expired and not seven_first else None,
            1 if index < times.shoot else 3,
            pair,
            marks,
        )


def test(s, classes, held=True):
    p = poll(entrance(s.state, 3, s.pair), s.pair, held)
    if not p.target:
        return Test(p)
    require(p.target == 0x53A9F0, 'v71')
    key, reason = select([s.other], 7, 1)
    d = dispatch(s.other if key else None, classes)
    return Test(p, key, reason, d.path, d.site, d.target)


def retain(seq, classes, edges):
    keys = Keys()
    for s in seq:
        batch = cycle(keys, DT, edges.get(s.step, ''))
        k = batch.keys
        p = test(s, classes, bool(k.first))
        keys = consume(k) if p.gate.clear else k
        yield s, batch, p, keys
        if p.gate.clear:
            break


def verify(c):
    slots(c, CHAR, {62: 0x484EC0, 71: 0x53A9F0, 85: 0x4D4460})
    require(indexed(c, 0x5346F4, 20, 0x534774) == 0x52F5FE, 'steal end')
    instructions(
        c,
        {
            0x485273: 'call 0xb40ec0',
            0x48541B: 'call 0x4ccee0',
            0x48565F: 'call 0x51f550',
            0x4859C3: 'call 0x4e4270',
            0x4CD025: 'call 0x4c6ce0',
            0x4CD11A: 'call 0x4c6ce0',
            0x4C6DD8: 'call eax',
            0x4C6DEA: 'call 0x541b60',
            0x4C7009: 'call 0x4e89b0',
            0x4C7098: 'call 0x4e89b0',
            0x4C711C: 'call 0x4e89b0',
            0x4E3735: 'mov byte ptr [eax + 0x6c9], 1',
            0x4E42CF: 'movzx edx, byte ptr [ecx + 0x6ca]',
            0x4E42F3: 'fstp dword ptr [ecx + 0x724]',
            0x4E4324: 'mov byte ptr [ecx + 0x6ca], 0',
            0x4E4386: 'fstp dword ptr [eax + 0x724]',
            0x4E5E93: 'movzx eax, byte ptr [edx + 0x6c9]',
            0x4E5EBF: 'fld dword ptr [eax + 0x724]',
            0x4E5ECE: 'fstp dword ptr [ecx + 0x724]',
            0x4E6A7E: 'movzx edx, byte ptr [ecx + 0x6c9]',
            0x4E6A8C: 'call 0x53a290',
            0x4E6AB1: 'mov byte ptr [eax + 0x6c9], 0',
            0x4E6ABD: 'fstp dword ptr [ecx + 0x724]',
            0x4E8971: 'call 0x52cf00',
            0x4E898C: 'call eax',
            0x4E8994: 'mov dword ptr [ecx + 0x6d0], 0',
            0x52F5B4: 'call 0x4e6eb0',
            0x52F604: 'call 0x51f5e0',
            0x51F70F: 'call 0x52cf00',
            0x51F724: 'call eax',
            0x51F729: 'mov dword ptr [ecx + 0x6d8], 0',
            0x4D7222: 'call 0x4d1cb0',
        },
    )
    witnesses(
        c,
        {
            195009: 'if ( *((_DWORD *)this + 346) != 1 || (*((_DWORD *)this + 350) & 4) == 0 )',
            195022: '|| *((_DWORD *)this + 375) == 54 )',
            195024: 'thiscall **)(_BYTE *, int))(*(_DWORD *)this + 340))(this, 20);',
            197779: '28) != 4 && *(_BYTE *)(*(_DWORD *)(this + 1488) + 1338) == 0 )',
            197805: 'sub_4C6CE0((_BYTE *)this);',
            199920: '*(this + 442) = 0;',
            199933: 'if ( *(this + 361) == 1 && dword_11B68A4 != 0 )',
            201061: 'if ( !sub_581170(v5, *(_DWORD *)(this + 1256)) )',
            207989: 'if ( *((_BYTE *)v61 + 1738) != 0 )',
            208609: 'if ( *((_BYTE *)v61 + 1737) != 0 )',
            208927: 'if ( *(_BYTE *)(this + 1737) != 0 )',
            232407: 'sub_B3AE20((int)this, (float *)&v6, *v3);',
            239743: '*(_BYTE *)(a1 + 1904) = 0;',
        },
    )


def report(c, route, pool, play, steal_clips, live, record, check):
    verify(c)
    args = lookup(pool, 13, 0, 0), play['M'], steal_clips[21, 5, 'M']
    series = {}
    rows = table('C2 先：步', 'C2', '+1737/38', '+1828', '球／待排', 'C7', 'v85', 'v71 所取鍵', '呼叫點')
    for label, first, standing in [('2先', False, False), ('7先', True, False), ('另站', False, True)]:
        seq = tuple(prior(*args, seven_first=first, stand=standing))
        series[label] = seq
        for s in seq:
            p = test(s, route.classes)
            x = s.other
            g = p.gate
            require(p.target in (EMPTY, None), 'no specialized test')
            cue = {5: 'ShootOut', 12: 'AnimEnd'}.get(s.step - int(first), '')
            record(
                'block-prior',
                label,
                s.step,
                text(x[1:3]),
                cue,
                int(x.armed),
                int(s.active),
                number(s.t),
                s.request,
                s.state,
                csv(s.marks),
                text(s.pair),
                hx(g.site),
                hx(g.poll),
                int(not g.clear),
                p.key,
                p.reason,
                p.path,
                hx(p.site),
                hx(p.target),
                *((0, empty(0), 0) if p.target else (None,) * 3),
            )
            if label == '2先':
                rows.append(
                    row(
                        s.step,
                        text(x[1:3]),
                        f'{int(x.armed)}/{int(s.active)}',
                        number(s.t),
                        f'{s.state}／{s.request or "—"}',
                        text(s.pair),
                        hx(g.poll) or '—',
                        p.key or '—',
                        hx(p.site) or '—',
                    )
                )
    last = series['2先'][-1]
    b = live[13]
    require(
        (last.step, last.state, last.request, b.after.state) == (b.step, b.before.state, b.request, 2)
        and test(last, route.classes).site == 0x4C711C,
        'board handoff',
    )
    require(
        [test(series['另站'][i], route.classes).site for i in (0, 3, 4, 11)]
        == [0x4C7009] * 2 + [0x4C7098, 0x4C711C],
        'default or late',
    )
    require(test(series['7先'][11], route.classes).site == 0x4C7098, 'step 12 flips')
    hands = table('沿用 2 先', 'U 送出 13', '第一次問 20', '消耗步', '值')
    for label, edges in [
        ('步1按住', {1: '+'}),
        ('步1短按', {1: '+', 2: '-'}),
        ('步8放', {4: '+', 8: '-'}),
        ('步9才按', {9: '+'}),
        ('步13才按', {13: '+'}),
    ]:
        seen = None
        used = None
        thirteen = None
        for s, batch, p, k in retain(series['2先'], route.classes, edges):
            entry = p.gate
            if 13 in batch.deliver:
                thirteen = s.step
            if entry.poll:
                seen = seen or s.step
            if entry.clear:
                used = s.step
            record(
                'block-held',
                label,
                s.step,
                edges.get(s.step, ''),
                csv(batch.deliver),
                text(s.pair),
                batch.keys.first,
                number(k.timer),
                int(k.armed),
                hx(entry.poll),
                k.first,
                csv(k.pending),
                '4E8B44' if entry.clear else '',
                0 if entry.clear else None,
            )
        hands.append(row(label, thirteen or '—', seen, used or '—', 0 if used else '—'))
    document(
        'prior',
        '退回上一步：7 能趕在 2 出手前按 D 嗎？',
        [
            [
                '## 第 13 步讀的是球 3',
                '',
                '接[新側失](jumper-example.md)及[掉球起點](board-live.md)。步 0 已在 2 打斷 7 之後，C7 `21:5` 已推一次。M，dt=.125，`P+80=50`，F=0、K=2、無方向，其他人不是候選。站在 7 本機，假設看見相同兩段、+1384=1、&4 零。每列**獨立**給新的 20。下表的「待排」是已入球佇列、尚未套用，並非新狀態。',
                *rows,
            ],
            [
                '* `485273` 先推舊段，`48541B` 輪詢，`4859C3` 才更新該人的投籃鐘。C7 第 9 步先過 `StealIn`（21:5 不授），再 `AnimEnd → 51F70F` 回 1:19，**當步**就能問 20。',
                '* 第 9…11 步，2 還是 `11:3` 卻已清 +1737。改為 7 先更新，**第 12 步**也能找到 2；第 13 步兩種次序都找不到。2 先時，2 已排 2，球仍是 3。設 P+774、68A8、餘數皆零，`4E8B44` 送次鍵 0、19:1、值 0。',
                '* `另站` 反事實：只把 C7 每次輪詢時的動作另給站姿，步 1…4 就有對手、+1737=1；`11:3` 查類 0，走 `4C7009`。**不是**第 5 步以前都能按出實質判定。',
                '',
                '## 按住跟放開不同',
                '',
                '同一個 [U 鍵窗](board-input.md)，僅列 D 的邊緣與輪詢，另設期間沒有別的清鍵。`4D1CB0` 的加計數不取角色 3。`21:5` 沒輪詢，不代表清鍵；逾 .2f 送 13 也不清 +52。各列至首次消耗或第 13 步為止。',
                *hands,
            ],
        ],
        check,
    )
    return series
