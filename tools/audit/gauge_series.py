"""A single 43 before W. Reuse the measured clip/key schedule; vary one reader's update, not the shot."""

from itertools import product
from typing import NamedTuple

from assist_aim import TOKEN
from assist_clock import SHOT
from assist_extra import effects
from assist_pass import DT, support
from assist_probe import display
from assist_records import game
from assist_shot import drive
from assist_sides import account, by_key, remote, score
from assist_turn import hand
from client import instructions, require, row, table
from creation_ui import csv, witnesses
from gauge_clock import goal, tick
from gauge_cues import Later, first, later
from gauge_events import passing
from gauge_hud import art
from gauge_meter import Meter, sample
from gauge_points import Points, result, save, their_index
from gauge_probe import document
from gauge_rate import shot
from gauge_relay import Roster, View
from gauge_space import ask
from jumper_draw import compare
from jumper_notices import timing
from jumper_route import follow
from jumper_score import Host, award, copies, request
from steal_probe import number

TABLES = {
    'gauge-steps': 'W start echo t step event before68 beforeD phase role D A24 A68 stock elapsed dirty report ask1045',
    'gauge-series': 'W start echo ask held copyStep first868 second868 tag11 shoot due tag6 to7030 T609 b2 b3 b4 H208 H212 op tags3 scoreArt askClear afterD elapsed rivalIndex rival68 rival1046',
    'gauge-far': 'W echo me R readAt held tag11 tag6 T605 tag3 ownD keyed op points L752 L756 index after report',
}


class Frame(NamedTuple):
    t: int
    events: tuple
    old: View
    phase: int
    current: View
    report: int | None
    ask: int | None


class Run(NamedTuple):
    frames: tuple
    cache: tuple
    tag11: int
    tag6: int
    cues: Later
    values: Points
    totals: tuple
    rival_index: int
    rival: Meter
    report: int | None


def peer_meter(book, values, team):
    # Give this client its own L and own pre-existing 84.75. Compute A76 *before* giving it the 6603.
    meter = Meter(84.75)
    marker = their_index(values, team, 0)
    if marker is not None:
        meter = meter.credit(book, sample(40, (8, 7), team), marker)
    current, notice = meter.flush()
    return marker, current, notice


def run(a, book, initial, echo):
    """`a` is an M story, no support left at D, 1:19 at expiry. t=0 is W. None = still waiting."""
    w = a.case.wait
    require(
        w in (18, 19) and a.case.dt == DT and a.case.k == 1 and a.case.tag == 'M' and a.case.x == 4.05,
        'W sample',
    )
    require(
        len(a.frames) == w + 13
        and a.end.step == w + 12
        and a.out is not None
        and a.end.result is not None
        and a.shot.saved == 22
        and a.end.before.held == (w + 5) * DT
        and a.shot.points == 2
        and a.shot.value == a.shot.reference == TOKEN
        and a.end.result.peer == 0x4E4E20
        and a.end.result.points == 2,
        'one made attempt',
    )
    require(initial in range(3) and (echo is None or echo in range(14)), 'one scheduled application')
    state = View(Meter(194, initial), 0, Roster().set_acting(2, initial).set_stock(2, 1))
    hs = Host(key=TOKEN)
    frames = []
    cached = []
    phase = 1
    pressed = ask(state.meter, ball=a.frames[w - 1].before.keys.state)
    require(pressed == initial + 1, 'one eligible press')
    totals = hs.totals
    for t in range(-1, 14):
        f = a.frames[w + t] if t < 13 else None
        events = []
        old = state
        factors = sample(40, (8, 7), 0)
        signal = None
        if t == echo:
            events.append('套1045')
            state = state.apply(1045, 2, pressed, local=True)
        if t == 13:
            events.append('讀6603')
            phase = copies(totals).phase
            elapsed, clear = goal(state.elapsed, state.meter.tier, True)
            if clear:
                signal = 0
            state = state._replace(elapsed=elapsed)
        if t == -1:
            events.append('按43')
            signal = pressed
        state = state._replace(elapsed=tick(state.elapsed, state.meter.tier, DT, phase=phase).after)
        if t == 0:
            require('D' in f.events and f.timer.bonus == 0, 'no support')
            events.append('D')
            _, h = shot(0, state.meter.tier, True, f.timer.bonus)
            require(compare(h.added, False, a.case.raw), 'same first draw')
        if t == 1:
            require(f.copy == (0, 0) and f.events == ('33尾', 'FakeEnd'), 'two v28s on W+1')
            for no in (2, 1):
                events.append(f'1007:{no}')
                cached.append(save(1007, a.shot.points, state.meter.tier))
            keyed = state.roster.lookup(2)
            tag11 = 26 + keyed if keyed else 9
        if t == 5:
            require(f.out is not None and f.out.peer == 2, 'at release')
            events.append('6703')
            hs = request(hs)
        if t == 11:
            require(f.events == ('1:19',), 'ordinary ending')
            events.extend(f.events)
        if t == 12:
            require(f.result == a.end.result and len(cached) == 2, 'both 1007 before scoring')
            b = f.before
            short = b.flag and b.held < 3
            keyed = state.roster.lookup(2)
            tag6 = first(None, short, keyed)
            values = result(f.result.points, cached[-1], state.meter.tier)
            cues = later(values.base, state.meter.tier, keyed)
            events.append('6702')
            y = award(hs, values.base, a.shot.value, values.extra)
            require(hs.pending and y.ok, 'Host example')
            totals = y.after.totals
            if not values.extra:
                require(score(a, Host(key=TOKEN))[1] == y, 'same Host as assist')
            ops, _ = effects(a.shot, True, True, False, short, True, True, False)
            require(ops == (0, '另加'), 'no former effect for 2')
            for code in ops:
                events.append('加0' if code == 0 else code)
                state = state._replace(
                    meter=state.meter.credit(book, factors, None if code == '另加' else code)
                )
        m, notice = state.meter.flush()
        state = state._replace(meter=m)
        frames.append(Frame(t, tuple(events), old, phase, state, notice, signal))
    return Run(tuple(frames), tuple(cached), tag11, tag6, cues, values, totals, *peer_meter(book, values, 1))


def verify(c):
    instructions(
        c,
        {
            0x4E3702: 'movzx eax, byte ptr [edx + 0x5f8]',
            0x4E3710: 'mov edx, dword ptr [ecx + 0x5f4]',
            0x4E371D: 'call 0x52cf00',
            0x52CF6E: 'mov dword ptr [eax + 0x5dc], ecx',
            0x52CF7A: 'mov byte ptr [edx + 0x5e5], al',
            0x4E372A: 'call 0x49bdc0',
            0x4E3735: 'mov byte ptr [eax + 0x6c9], 1',
            0x4E3812: 'cmp dword ptr [ecx + 0x518], 0',
            0x4E3825: 'call 0x53ee00',
            0x4E382F: 'je 0x4e3924',
            0x4E392A: 'call 0x53f1d0',
            0x4E3934: 'je 0x4e3a07',
            0x4E3A0D: 'call 0x53f250',
            0x4E3A17: 'je 0x4e3aea',
            0x4E3AF0: 'cmp dword ptr [eax + 0x5dc], 0xb',
            0x4E3B06: 'cmp edx, 1',
            0x4E3B09: 'je 0x4e3b6d',
            0x4E3B7F: 'call 0x5ded00',
            0x4E3B89: 'jne 0x4e3d3d',
            0x4E3B9B: 'cmp dword ptr [ecx + 0x55c], 3',
            0x4E3BA2: 'jne 0x4e3c75',
            0x4E3C96: 'je 0x4e3d2c',
            0x4E3CB2: 'call 0x438f80',
            0x4E3CEC: 'call 0x49b2a0',
            0x4E3D25: 'call 0x49b2a0',
            0x49D6E9: 'mov eax, dword ptr [edx + 0x55c]',
            0x49D7A8: 'call eax',
            0x4E4E20: 'call 0xa37650',
            0x4E4F11: 'call 0x438e30',
            0x4E4F65: 'call 0x438ef0',
            0x4E6CBA: 'call 0xa37780',
            0x4E44E3: 'call eax',
            0x4E4640: 'mov byte ptr [edx + 0x25d], cl',
            0x4E5109: 'mov byte ptr [ecx + 0x261], al',
        },
    )
    witnesses(
        c,
        {207515: '52CF00', 207516: '49BDC0', 207617: '== 1', 207652: '438F80', 238276: '= a2', 238277: '= a3'},
    )
    for local in (0, 1):
        for no in (2, 1):
            pcs = [p for _, path in hand(c, no, local, 1) for p, *_ in path]
            require((0x49D7A8 in pcs) == bool(local), 'v28 at both local handoffs')
    # Given nonair solution, 11:2 vs 11:1. Stop on the latter at the variable keyed table.
    for no in (2, 1):
        end = 0x4E3D3D if no == 2 else 0x4E3CB2
        take = {0x4E382F, 0x4E3934, 0x4E3A17} | ({0x4E3B67} if no == 2 else {0x4E3B09, 0x4E3BA2})
        path = follow(c.asm(0x4E2E80), 0x4E3806, end, take)
        require(not any(op == 'call' and arg == '0x438f80' for _, op, arg, _ in path), 'no earlier keyed tag')
    # Six index-23 call sites in 4BEBC0, none on the actual local-22 path with these readings.
    _, path, _ = drive(c, 1, True, 0)
    require(
        len(path) == 530
        and not any(op == 'call' and target in ('0x438e30', '0x549ca0') for _, op, target, _ in path),
        'no direct gauge call on D',
    )
    require(all(passing(1, me == 1, me == 2) is None for me in (1, 2, 7)), 'pass N=1')


def local(a, book, z, echo, record):
    w = a.case.wait
    label = '未' if echo is None else echo
    y = run(a, book, z, echo)
    for step in y.frames:
        x = step.current
        record(
            'gauge-steps',
            w,
            z,
            label,
            step.t,
            w + step.t,
            csv(step.events),
            number(step.old.meter.total),
            step.old.meter.tier,
            step.phase,
            2,
            x.meter.tier,
            x.roster.lookup(2),
            number(x.meter.total),
            x.meter.stock,
            number(x.elapsed),
            int(step.report is not None),
            step.report,
            step.ask,
        )
    end = y.frames[-1]
    due = a.end.result
    record(
        'gauge-series',
        w,
        z,
        label,
        y.frames[0].ask,
        a.end.before.held,
        w + 1,
        *y.cache,
        y.tag11,
        w + 5,
        w + 12,
        y.tag6,
        due.arg,
        int(609 in due.stores),
        *y.values,
        *y.totals,
        y.cues.op,
        csv(y.cues.tags),
        int(art(y.values) is not None),
        end.ask,
        end.current.meter.tier,
        number(end.current.elapsed),
        y.rival_index,
        number(y.rival.total),
        y.report,
    )
    return y


def far(a, book, clips, plans, echo, y, record, rows):
    """Counterfactual reception times at the passer and one defender, not inferred from W or echo."""
    play = timing(clips['M'][SHOT], True, DT)
    for me, r in product((1, 7), (20, 21)):
        plan, seq = plans['M', 'M', '一先' if me == 1 else '讀回', DT]
        v = remote(seq[plan.capture].mid, game(1), me, a.shot, r, play, a.duration)
        groups = account(1, me, support(False, 16383).value, v)
        short = v.ball.flag and v.ball.held < 3
        require(
            not effects(a.shot, False, True, by_key(me, 1), short, True, True, False)[0] and not v.result.peer,
            'remote role',
        )
        for when in ('段前', '到期前', '未'):
            key = View(Meter(84.75))
            if when == '段前':
                key = key.apply(1045, 2, 1, local=False)
            tag = 27 if key.roster.lookup(2) else 9
            if when == '到期前':
                key = key.apply(1045, 2, 1, local=False)
            keyed = key.roster.lookup(2)
            hint = first(None, short, keyed)
            cues = later(2, key.meter.tier, keyed)
            totals = copies(y.totals).logic
            idx, stored, notice = peer_meter(book, y.values, int(me == 7))
            if me == 7:
                require((idx, stored, notice) == y[-3:], 'opposing meter')
            record(
                'gauge-far',
                a.case.wait,
                echo,
                me,
                r,
                when,
                v.ball.held,
                tag,
                hint,
                int(605 in groups[-1]),
                csv(cues.tags),
                key.meter.tier,
                keyed,
                cues.op,
                y.values.total,
                *totals,
                idx,
                number(stored.total),
                notice,
            )
            if a.case.wait == 18 and echo == 2 and (me == 1 or r == 21):
                rows.append(
                    row(
                        me,
                        r,
                        when,
                        tag,
                        hint,
                        int(605 in groups[-1]),
                        display(cues.tags),
                        display(idx),
                        number(stored.total),
                    )
                )


def report(c, book, clips, plans, stories, record, check):
    verify(c)
    rows = table(
        'W', '套入 t', '兩次差額', '11:1 的 6', '到期 6', '7030', 'b2,b3,b4', '主分', '對手 +68', '對手報格'
    )
    orders = table('套入 t', '本機報格 t:值', '得分問清', '末作用', '末 +68')
    others = table('本機', 'R', '套入', '11:1 的 6', '到期 6', '605', '追加 3', '得分索引', '末 +68')
    for name, z, t in product(('窗內', '恰三'), range(3), (*range(14), None)):
        a = stories[name]
        y = local(a, book, z, t, record)
        if z:
            continue
        w = a.case.wait
        if t in (1, 2):
            far(a, book, clips, plans, t, y, record, others)
        if t in (1, 2, 13, None):
            rows.append(
                row(
                    w,
                    t if t is not None else '未',
                    csv(y.cache),
                    y.tag11,
                    y.tag6,
                    display(a.end.result.arg),
                    csv(y.values),
                    y.totals[0],
                    number(y.rival.total),
                    display(y.report),
                )
            )
        if w == 18 and t in (1, 2, 12, 13, None):
            f = y.frames[-1]
            orders.append(
                row(
                    t if t is not None else '未',
                    csv(f'{v.t}:{v.report}' for v in y.frames if v.report is not None),
                    display(f.ask),
                    f.current.meter.tier,
                    number(f.current.meter.total),
                )
            )
    document(
        'series',
        '同一球，只把 1045 的套用往後移一步',
        [
            [
                '## 先固定投者那台的更新',
                '',
                '沿用[助攻窗](assist-series.md) M、每步 .125、1 傳 2、N=1、K=1、F=0、查 3 有人、位置 0、6A78 關。兩例 B1344 有、B1350 無、C1395 有、兩解非 air。以下刻意讓 A4 開、A84=0，**只再給 2 一次 43**。讀入和時間都是明給，不是送達順序觀測。',
                '',
                'W 從接球算，t 從按 D 算。W−1 才開始算 A，2 號 194、原作用 0，給按鍵門通過，站姿、球 1 問 1045(2,1)。t=0…13 一次或尚未在 [L.v62](gauge-order.md) 套用；無其他改動。給 L776、H192 都固定 40，起始 8:7，分差項本機 −1、對手 +1。',
                '',
                '* t=0 [局部 22](assist-shot.md) 的 530 條取路沒有走到 `4BEBC0` 內六個索引 23，也沒讀作用。t=1 的一次推進先過 33 尾再 FakeEnd。兩次 1007 的 x 都 2。`11:2` 不在後段查作用，`11:1` 給 `5DED00` 回零，才有[表中的 6](gauge-cues.md)。表另給兩次 57F3B0 都有。',
                '* t=5 離手、11 回 1:19、12 到期。給 H [通過](gauge-points.md)，t=13 另給 6603，若 1045 也在 13 則它先。看到的是第 2、7、8 三個值，不是把作用換成格數。',
                *rows,
                '',
                't=1 和 2：同一步內兩次都讀到同一個作用，兩例之間不同，**到期都讀到 1**。第二列主分只有 10，但第八欄仍令[畫面](gauge-hud.md)走加分圖。W=18 到期先排 19；W=19 才會改成 30。',
            ],
            [
                '## 2 號這一格何時報',
                '',
                '只列 W=18、初始作用 0。2 號到期依序問索引 0 和另加，A64 給 0，增量 7.4228。表內「得分問清」列問的值，不另給這個 0 的確認。',
                *orders,
                '',
                't=12 同步先扣後加，格 1→0→1，只報最後 1。t=13 先前已到 201.4228，扣後才回 101.422806，比 t=12 結果大一個相鄰 float 的間距。此列 **b4=0，仍能問清**。`gauge-steps` 保留每步；`dirty` 在步末報出之前取，未表示當下文字。另試初始 1、2，各自提出下一級；初始 2 在 t=1 套 3，得分前已走十二個 .125，再取剩餘一成。',
            ],
            [
                '## 換到前鍵和對手',
                '',
                'W=18、2 號 t=2 才套，另給 1、7 都取得同一個 6603。但[各自的 R](assist-sides.md) 與套用 1045 的時點獨立。段前＝兩個 11 之前、到期前＝兩段都已套才改，未＝到期前沒改。兩台從 84.75、作用 0 起。',
                *others,
                '',
                '1、7 只改投者的 A24 列；自己的 A60 仍為 0。1 即使沒見 1045，R=20 仍可能加 605；R=21 已不會。7 收和 2 得 99.8956，不報格。換成投者 t=1 套，和 3 得 111.1798，才報 1。`gauge-far` 不把 1 的 605 跟 2 的 7030 合成一筆。',
            ],
        ],
        check,
    )
