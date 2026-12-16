"""Continuation of pick-example. Each S press, Host snapshot and delivery is an independent alternative."""

from itertools import product
from typing import NamedTuple

import pick_example as pickup
import pick_finish
import pick_gates
import pick_held
import pick_notices
import steal_event
import steal_host
import steal_keys
from client import instructions, require, row, table
from creation_ui import csv
from opening_pairs import SIX
from opening_toss import permitted
from passing_dribble import zone
from passing_probe import hx
from pick_award import drain
from pick_relay import coordinates
from pick_view import source
from steal_apply import action
from steal_calls import ARMS, select
from steal_clock import opening, pass_through
from steal_counter import near, shot, ticks
from steal_draw import decide
from steal_finish import finish
from steal_history import flagged
from steal_modes import initial
from steal_notices import sweep
from steal_odds import cuts
from steal_pop import interrupt, pop, received
from steal_probe import document, number
from steal_sounds import keys
from steal_space import measure
from steal_targets import first, route
from steal_view import actors
from step_bounds import index, rectangles
from step_example import DT
from step_relay import first as origin
from step_spatial import fmt

TABLES = {
    'steal-six': 'start1328 since1336 round Bsteps Rpair Cpair U44 read12 clearVA tryVA before1328 B1343 before1332 route',
    'steal-proposals': 'case round Rpair B1343 B1332 route sample d angle test result raw3 F39 callVA key no target value',
    'steal-rolls': 'case step callVA limit odd raw x threshold passed',
    'steal-handoff': 'case actor target point Rpos H144 H128 before188 value distance result Q88 after188 after128 flag65C0 sideVA putVA popVA',
    'steal-sequence': 'case step stage Cpair Rpair value request B1284 B1288 B1272 B1276 pending roles',
    'steal-outcome': 'case no value Q88 action Cpair Rpair Cqueue Cstep StealIn B1284 B1288 B1272 B1276 roles Cend nextIfStill21 J20 Jlink Dlink V1812 source sounds',
    'steal-race': 'order held20 Dprevious round start1868 Rrole shot interrupted Cno Cstep Cin request key Dstep Din relink',
    'steal-break': 'case step Rpos L356 area R1868 held20 B1342 shot Rcall changes Cpair atIn Cqueue',
}
PLAYER = (0, 0, 5.75)
BALL = (0, 1, 6.5)
ZERO = (0, 0, 0)


class Moment(NamedTuple):
    tick: int
    target: tuple
    player: tuple
    elapsed: float
    opened: int
    counted: float
    call: int | None


class Case(NamedTuple):
    label: str
    tick: int = 26
    early: bool = False
    marked: bool = False
    opponent: tuple | None = None
    height: int = 0
    raw: int = 1000
    f39: int | None = None
    repeat: int | None = None


CASES = (
    Case('剛起', 12),
    Case('早開', 12, early=True),
    Case('等號', 25),
    Case('首敗', raw=32767),
    Case('再抽', raw=32767, f39=1, repeat=0),
    Case('撥掉'),
    Case('驗距', height=2),
    Case('假動作', opponent=(11, 73)),
    Case('閃電', opponent=(11, 73), f39=1),
    Case('延取', marked=True),
    Case('延取零', marked=True, height=2),
    Case('延撥', marked=True, raw=32767),
    Case('延撥高', marked=True, raw=32767, height=2),
)


class Offer(NamedTuple):
    route: str
    result: str
    no: int
    target: int
    value: int


def reprise(rect, run_clips, pickup_clips):
    start = pickup.start(rect)
    ball = pickup.windows(start)[8].result.point
    ask = pickup.attempt(2, 8, pickup.box_pair(), start.players[2], ball)
    outcome = pickup.settle((ask,))
    require(ask.no == 1 and outcome.winner == 2 and outcome.jobs == ((2, 1, 1),), 'ordinary pickup')
    _, no, flag = outcome.jobs[0]
    # Schedule: proposal 8, v14 before the next character pass, old 4:10 and new 23:1 uninterrupted.
    finish2 = pick_finish.finish(no, flag, 1, False, 16)
    still = pick_finish.resume(finish2, no, outcome.roles[SIX.index(2)], 2, 1)[:2]
    end2 = ask.tick + pick_notices.at(pick_notices.sweep(pickup_clips[no, 'M'])[1], 'AnimEnd')
    end7 = start.tick + pick_notices.at(pick_notices.sweep(run_clips[4, 10, 'M'])[1], 'AnimEnd')
    require((end2, end7, still) == (15, 12, (1, 6)), 'actor recovery')
    return start.players[2], outcome, ask.tick + 1, end2, still, end7


def press(pair, role):
    """New S, no directions, 7 local. The two reads see the same U byte."""
    access = permitted(0, False, 0, False, 1, False, True)
    _, actions, held = pick_held.cycle(pick_held.State(), DT, (True,))
    require(actions == (30,) and pick_gates.before(2, True, 1, False, False), 'input before character')
    require(steal_keys.entry(1, role, s8=True) == (False, False, None, 0x4D1956), 'role 3')
    p = steal_keys.poll(pair, bool(held.u44), False, local=access)
    _, after, _, _ = pick_held.consume(held, 1, access, bool(p.clear))
    require(bool(after.u44) == (not p.clear), 'clear U+44 only on accepted input')
    return held.u44, p, steal_keys.branch(p)[0]


def timeline(info, pairs, record):
    _, outcome, begin, end2, still, end7 = info
    moments = {}
    role = outcome.roles[SIX.index(7)]
    for prior, marked in ((0, False), (1.875, False), (0, True)):
        # B switches to 1 in the first round. A separate writer is supplied before the first C of round 22.
        counts = (
            {lap + 21: age for lap, _, k, age, *_ in pass_through(True, (), SIX) if k == 7} if marked else {}
        )
        for lap, elapsed, opened, *_ in opening(prior, DT, 18):
            tick = begin + lap - 1
            player = pick_gates.recover(4, 10, tick >= end7, False)
            target = (23, 1) if tick < end2 else still
            u, p, pc = press(player, role)
            m = Moment(tick, target, player, elapsed, opened, counts.get(tick, 0), pc)
            moments[tick, bool(prior), marked] = m
            path = route(target, opened, m.counted, pairs) if pc else None
            record(
                'steal-six',
                prior,
                22 if marked else None,
                tick,
                lap - 1,
                code(target),
                code(player),
                u,
                p.reads,
                hx(p.clear),
                hx(pc),
                elapsed,
                opened,
                m.counted,
                path,
            )
    return moments


def code(pair):
    return f'{pair[0]}:{pair[1]}'


def propose(t, m, owner, carrier, pairs, record, *, player=PLAYER):
    require(m.call == 0x4B5B86 and m.player == (1, 19), 'stationary 7')
    target = t.opponent or m.target
    path = route(target, m.opened, m.counted, pairs)
    geo = measure(path, player, carrier, forward=(0, 0, -1), axis=(1, 0, 0), hoop=ZERO, ball=BALL)
    result = geo.result
    trials = ()
    if result == '近':
        thresholds = cuts(path, target, angle=geo.angle, code=geo.sector, mode=initial(2), flag=1)
        result, trials = decide(path, thresholds, iter(((0, t.raw), (1, 32767))))
        for j, q in enumerate(trials, 1):
            record(
                'steal-rolls',
                t.label,
                j,
                hx(q.site),
                number(q.value),
                q.odd,
                q.raw,
                number(q.x),
                number(q.threshold),
                int(q.passed),
            )
    # A further independent sample for %3, NOT the last 4CBF20 result.
    raw = 7 if result in ('撥', '次未過') else None
    value = (5 if result == '撥' else 2) + raw % 3 if raw is not None else int(result in ('取', '雙過'))
    no, pc = select(path, result, t.f39)
    arm = ARMS[path, '近' if no in (3, 9) else result]
    opponent = owner if arm.target else 0
    rep = origin(False, False, 1, 7, 7)
    record(
        'steal-proposals',
        t.label,
        m.tick,
        code(target),
        m.opened,
        m.counted,
        path,
        geo.source,
        number(geo.gap),
        number(geo.angle),
        csv(q.raw for q in trials),
        result,
        raw,
        t.f39,
        hx(pc),
        rep,
        no,
        opponent,
        value,
    )
    return Offer(path, result, no, opponent, value)


def relay(t, board, carrier, p, record, *, player=PLAYER):
    point = coordinates(player, False)
    pos = (carrier[0], t.height, carrier[2])
    r = steal_host.resolve(board, 7, p.target, p.value, point, pos)
    side, _, put = received('Game', 0, r.value)
    visit, take, remove = pop('Game', 0, 1, True)
    require(visit and take and remove, 'first item, Game')
    record(
        'steal-handoff',
        t.label,
        7,
        p.target,
        fmt(point),
        fmt(pos),
        board.wait,
        board.latch.locked,
        board.latch.key,
        p.value,
        number(r.distance),
        r.cause,
        r.value,
        r.after.latch.key,
        r.after.latch.locked,
        r.after.flag,
        hx(side),
        hx(put),
        hx(take),
    )
    return r


def settle(t, m, o, p, r, clips, record):
    """No intervening mutation and no other queue entries. First C step is *after* v14 takes the reply."""
    a = action(p.no, r.value, t.repeat)
    self_pair = 21, a.no
    victim = (22, a.other) if a.other else (t.opponent or m.target)
    q = clips[21, a.no, 'M']
    _, ticks = sweep(q)
    at = pick_notices.at(ticks, 'StealIn')
    cue = steal_event.event(self_pair, matching=bool(at))
    s = steal_event.change(steal_event.State(o.ball, o.roles, m.opened), a)

    def note(i, stage, request=None):
        record(
            'steal-sequence',
            t.label,
            i,
            stage,
            code(self_pair),
            code(victim),
            r.value,
            request,
            *s.ball[:4],
            csv(s.ball.pending),
            csv(s.roles),
        )

    note(0, '套用', a.queue)
    for i in range(1, (at or 1) + 1):
        if i == at:
            s = steal_event.apply(s, 7, cue.queue)
            note(i, 'StealIn', cue.queue)
        for pc, b in drain(s.ball):
            s = s._replace(ball=b)
            note(i, pc)
    note(at or 1, 'B後')
    j, d = actors(a, r.value, bool(at))
    actor = d or j or o.actor
    v = source(s.ball.state, o.mode, bool(actor))
    flag = flagged(21, r.value)
    end = finish(21, r.value, False)
    after = code((end.group, end.no))
    record(
        'steal-outcome',
        t.label,
        p.no,
        p.value,
        r.value,
        a.name,
        code(self_pair),
        code(victim),
        a.queue,
        at,
        cue.queue,
        *s.ball[:4],
        csv(s.roles),
        len(ticks),
        after,
        flag,
        j,
        d,
        actor,
        v.source,
        csv(keys(q, flag)),
    )
    return (a, s, at, cue.queue, after, actor)


def counter(carrier, step, record):
    """2 has the input now. Stop just after the potential direct interruption; no shot simulation."""
    rows = table('改條件', '區', 'D 支', '中斷', '7 當前', '若此號收到 StealIn')
    for label, hoop, held, enabled in (
        ('原距', ZERO, 1, 1),
        ('改參考點', (0, 0, 3), 1, 1),
        ('改點未按', (0, 0, 3), 0, 1),
        ('改點旗零', (0, 0, 3), 1, 0),
    ):
        g = near(carrier, hoop)
        k = zone(g.length)
        trial = shot(2, DT, k, g.first or g.second, held, enabled)
        changed = trial.path == '11:3' and interrupt(((7, (21, 3)),)) == 7
        pair = (21, action(4, 0).no if changed else 3)
        q = steal_event.event(pair).queue
        record(
            'steal-break',
            label,
            2,
            fmt(carrier),
            fmt(hoop),
            k,
            DT,
            held,
            enabled,
            trial.path,
            hx(trial.via),
            int(changed),
            code(pair),
            None if changed else step,
            q,
        )
        rows.append(row(label, k, trial.path, '有' if changed else '無', code(pair), q or '—'))
    return rows


class Race(NamedTuple):
    role: int
    shot: str
    interrupted: int
    no: int
    step: int
    cue: int
    queue: int | None
    key: int
    draw_step: int
    draw_cue: int
    relink: int


def race(state, order, press_d, timer, old, replacement, drawing, step, *, area=8, blocked=False):
    """Only the two C slots on the first StealIn round. Stop at the previous D slot, before reading J."""
    require(
        set(order) == {2, 7} and len(order) == 2 and 1 < step <= len(old) and step - 1 <= len(drawing),
        'two players',
    )
    pair = (21, 3)
    for who in order:
        if who == 2:
            role = state.roles[SIX.index(who)]
            result = shot(2, timer, area, blocked, press_d, True).path if role == 1 else '非角色1'
            if result == '11:3' and interrupt(((7, pair),)) == 7:
                pair = (21, action(4, 0).no)
        else:
            current = step if pair[1] == 3 else 1
            tick = (old if pair[1] == 3 else replacement)[current - 1]
            cue = 'StealIn' in tick.notices
            request = steal_event.event(pair, matching=cue).queue
            state = steal_event.apply(state, who, request)
    # Even if C has switched, D's flag is from the original value 1, not C+1752 on this step.
    d_cue = 'StealIn' in drawing[step - 2].notices
    _, link = actors(action(3, 1), 1, d_cue)
    return Race(
        role,
        result,
        int(pair[1] == 5),
        pair[1],
        current,
        int(cue),
        request,
        state.ball.key,
        step - 1,
        int(d_cue),
        int(link == 7),
    )


def crossing(outcome, clips, step, record):
    old = sweep(clips[21, 3, 'M'])[1]
    new = sweep(clips[21, 5, 'M'])[1]
    r = sweep(clips[22, 2, 'M'], 22)[1]
    require(len(r) > step and pick_notices.at(old, 'StealIn') == step, '22:2 before end, 21:3 at event')
    # No D/S action on earlier rounds. Both time-reset sites are reached by the holder each time.
    timer = list(ticks(DT, True, True, step - 1))[-1][-1]
    state = steal_event.State(outcome.ball, outcome.roles, 1)
    rows = table('先更新', '2 按 D', '2 當時角色', '這條投籃路', '7 的號／步', '7 獲授球', '7 繪圖重連')
    for order, held, previous in product(((2, 7), (7, 2)), range(2), range(2)):
        drawing = sweep(clips[21, 3, 'M'], previous=previous)[1]
        w = race(state, order, held, timer, old, new, drawing, step)
        record('steal-race', csv(order), held, previous, step, timer, *w)
        if not previous:
            rows.append(row(order[0], held, w.role, w.shot, f'{w.no}／{w.step}', int(w.queue == 1), w.relink))
    return rows


def report(c, sc, run_clips, pickup_clips, steal_clips, pairs, record, check):
    instructions(
        c,
        {
            0xA16869: 'call eax',
            0xA16A70: 'call eax',
            0xA16EEA: 'call eax',
            0x485273: 'call 0xb40ec0',
            0x48543F: 'call 0x4d18a0',
            0x48565F: 'call 0x51f550',
            0x485676: 'call 0x51f900',
            0x4B5B86: 'call 0x51b390',
            0xA18FCD: 'call 0x51e890',
            0x4E36EC: 'call 0x51e890',
        },
    )
    info = reprise(rectangles(sc)[index(2)], run_clips, pickup_clips)
    carrier, outcome = info[:2]
    owner = first(zip(SIX, outcome.roles, strict=True))
    accepted = outcome.replies[0]
    require(owner == 2 and accepted.node and accepted.flag == 1, '1013 to 1009')
    board = steal_host.Board(accepted.gate, accepted.flag)
    moments = timeline(info, pairs, record)
    rows = table('例', '輪', '2 當前', '路', '計算', '交號', '對象', '提值', '回值')
    end = table('例', '動作 7 / 2', '套用排', 'In 步', 'In 排', '鍵/前鍵', '球/備', 'V 連', '若 7 到片尾')
    step = None
    for t in CASES:
        m = moments[t.tick, t.early, t.marked]
        p = propose(t, m, owner, carrier, pairs, record)
        r = relay(t, board, carrier, p, record)
        a, s, at, q, after, actor = settle(t, m, outcome, p, r, steal_clips, record)
        if t.label == '延取':
            step = at
        rows.append(
            row(
                t.label,
                m.tick,
                code(t.opponent or m.target),
                p.route,
                p.result,
                p.no,
                p.target,
                p.value,
                r.value,
            )
        )
        b = s.ball
        end.append(
            row(
                t.label,
                f'21:{a.no} / ' + (f'22:{a.other}' if a.other else '—'),
                a.queue or '—',
                at or '—',
                q or '—',
                f'{b.key}/{b.prev}',
                f'{b.state}/{b.backup}',
                actor,
                after,
            )
        )
    require(step == 13, '21:3 first StealIn')
    changes = counter(carrier, step, record)
    order = crossing(outcome, steal_clips, step, record)
    document(
        'example',
        '2 拿回球，7 在第 12 輪、第 25 輪、第 26 輪各按一次會怎樣？',
        [
            [
                '## 三個輪次各試一次 S，不是在同一局連按',
                '',
                '從[掉球算例](pick-example.md)的「卡位」重算：第 5 輪 7 進 4:10；第 8 輪 2 提 23:1，給定回 1。另排回覆在第 9 輪逐員前 `v14` 套用，B 更新後鍵 2/7、狀態 1/1。鍵序 **1、2、3、6、7、8**，角色 **2、1、2、3、3、3**。Game、F=0、K=2、階段 1、dt=.125。',
                '',
                '1. M 表，原槽有段、.1f 過渡。每輪 C 先推進再測鍵。`4:10` 第 6 輪起、`23:1` 第 9 輪起，各第七步正常片尾。無方向，7 在 **12** 轉 1:19，2 在 **15** 轉 1:6。給 2 的 +1744=0，不另授球。無佇列插入、移位或再換段。',
                '2. [B+1328](steal-clock.md) 從零算，9…24 共 16 次 B 更新，恰 2；**25 輪先測鍵，後開 +1343；26 輪才讀到開**。「早開」只改起點為 1.875，12 輪已開，但 2 還在 23。`steal-six` 每列獨立試一次，不傳遞輸入或結果。',
                '3. +1336 取零。延取與延撥四列另給第 22 輪首人前已置 1，保持到提案，六人皆載入並經加點。到 26 輪首人前 3、7 之前 **3.5**。這是測分支的旗，不杜撰實際投籃或上籃經過。',
            ],
            [
                '## 鍵與提案',
                '',
                '換看 7 本機，M+104=7、C+1384=1、+1400=0；同前例角色更新門與操作門通過，B+1338=0。新 S 排 30，U+44=128，無方向。7 角色 3，兩讀皆有，`4B5B86`。用[首個角色 1](steal-targets.md)得鍵 2。2 在 (0,0,6.75)，7 另設 (0,0,5.75)，2 的 +1096=(0,0,−1)、7 的 +1108=(1,0,0)，兩向量 90°。',
                '',
                '* 一般：P+80=對方 P+68=50、三個加減欄及 +2240 為零、6049 沿 K=2 為 1。首值 **7.5000005**，次值 **0**。假動作與閃電改 2 為 11:73，參考點原點、BALL=(0,1,6.5)，方位 14、距 .75，首值 30.000002、次值 50。過三給 `698C=1`，只比 25。',
                '* 若有測，首偶、raw=1000；首敗、再抽、兩列延撥改 32767。次奇、32767，另取 7 作 `%3`。F39 只在閃電與再抽開，餘 1；再抽未中回來另給餘 0。見 `steal-rolls`。',
                '* [Host](steal-host.md) 給定承接 1013 的 65C0、節點、H+188，凍結 +128，+144=0；不是用回合數推 Host.v3 次數。用 float 座標。驗距、延取零、延撥高三列在此另給 2 的 Y=2，d3≈2.236；5…7 沒重測距。',
                *rows,
            ],
            [
                '## 另給回覆，角色 7 可見哪些不同的結果',
                '',
                '令 [Game 第一筆](steal-pop.md) 找到人、`v14` 成功取出，原槽有段，21 倍率 1.02。每步先 C 後 B。列 7 的第一次 `StealIn` 步（從這筆回覆重編）、排入及該步 **B 後**。動作是剛套用的寫入，— 不改 2。無插隊，V 另取兩邊 J 及 D 的同名事件都已走過時的連結；片尾另問若 7 仍在 21、值沒變且無方向。',
                *end,
                '',
                '撥掉與延撥都會讓 2 的角色先成 2，鍵卻還是 2；[起點及初速](steal-drop.md)分別看值 3、6。球 2 時 [V 取球自身](steal-view.md)。延取零即使 7 被授球，V 也可連 2，無方向片尾也會寫 1:19。`steal-sequence` 分開列角色、鍵與狀態；`steal-outcome` 的聲音只列 7 的鍵。',
                '',
                '## 在延取的第 2 步插入一次檢查',
                '',
                '獨立換看 2 本機，給 2 在 22:2、+1868=.125，7 是唯一 21:3。[D 專支](steal-counter.md)其餘門通過，B+1342=1，另給 U+52=1。改參考點是 L+356 從原點改 (0,0,3)；再比較不按或旗零。只算這次直呼及對現碼的事件測試，不接後續出手或其他改寫。',
                *changes,
                '',
                '中斷後的 M 段 21:5 本身也有 `StealIn`，卻沒有該授球分支；[原段第 13 步](steal-notices.md)不能搬過來。若是 S，[這個入口](steal-pass.md)不能把 9:50 接回來。',
            ],
            [
                '## 如果直到第 13 步才按 D',
                '',
                '從「延取」值 1 的回覆另起，維持改參考點後的區 8 和 B+1342=1。此前 2 每次都到 D、S 清 +1868 的地方，沒有按。第 13 步前已過 12×.125=1.5 秒，但 +1868 仍為 .125，22:2 未到片尾。第 13 步兩人的 C 各更新一次，只交換**這一步**的先後。維持 B+1347 零；若改角色，不繼續推其他動作。',
                '',
                '這裡 **7 的繪圖槽不給過渡**，而且晚一步。第二欄指按鍵，末欄看 7 的繪圖角色 D.v25 有沒有因舊事件重連。',
                *order,
                '',
                '2 先且有按：7 的 C 已推新號 5 的第一步，舊繪圖段卻正到第十二步，仍可按舊旗重連。若 7 先推，`5339D5` 已改角色；2 本次看到 3，不能再套角色 1 的 `4CCF75`。改為繪圖也有過渡，這一步四列都還沒有該重連。`steal-race` 到舊 D 的判斷為止，不推新投籃、其他寫入或 V 最後位置。',
            ],
        ],
        check,
    )
