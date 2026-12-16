"""Two local D presses, one Host order, two delivered replies. A finite prefix, no transport timing."""

from itertools import product
from typing import NamedTuple

from board_apply import Change, receive
from board_host import Host, Reply, initial, race
from board_input import cycle
from board_live import PEOPLE, POSITIONS, STAND, Trial, trial
from board_predict import query
from board_probe import document
from board_relay import NEGATIVE, shift, vectors
from board_shape import shape
from board_touch import MISSED, event, timing
from client import instructions, require, row, table
from creation_ui import csv, witnesses
from jumper_ball import DT, Clocks, advance
from jumper_curve import show
from jumper_pool import lookup
from origins import checked_sample
from passing_probe import hx
from pick_award import drain
from steal_event import State, apply
from steal_example import code
from steal_probe import number
from step_relay import first
from step_spatial import fmt

TABLES = {
    'board-contest': 'case press pose lists hostOrder visits short L840 lag previous request2 request7 reply2 reply7 H140 H188 node2 node7 L356 firstPush tip2 tip7 awardStep winner atAward roles B1284 B1288 B1272 B1276',
    'board-pair': 'case key list role pressed center direction no input target why reply shiftVA changed pairBefore pairAfter Q12 Q36 write1612 clip keyframe C1432 scale tipStep awardVA',
    'board-round': 'case step U2 U7 v14 L356 before1212 pair2 pair7 C1748_2 C1748_7 tip2 tip7 grant roles B1284 B1288 mid1272 pending after1272 after1276 after1280 after1312 after1212',
    'board-arrival': 'press list key previous lag no value firstPush tipStep target Q36 atTip diffY contactsBefore awardVA',
}


class Case(NamedTuple):
    label: str
    press: int = 18
    pose: str = '近框'
    tags: str = 'MM'
    order: tuple = PEOPLE
    visits: int = 9
    short: bool = False
    held: bool = False
    lag: int = 0  # additional complete C passes before v14 can deliver BOTH replies
    previous: bool = True

    @property
    def begin(self):
        return self.press + 1 + self.lag


CASES = (
    Case('2先'),
    Case('7先', order=(7, 2)),
    Case('未退', visits=8),
    Case('沿用', pose='沿用'),
    Case('同換F', tags='FF'),
    Case('2換F', tags='FM'),
    Case('無過渡', previous=False),
    Case('晚一步', lag=1),
    Case('晚兩步', lag=2),
    Case('短值', short=True),
    Case('不換側', held=True),
    Case('早按', press=14),
    Case('再晚按', press=19),
)


class Entry(NamedTuple):
    tag: str
    press: Trial
    answer: Reply
    point: tuple | None  # second vector on receipt; None means unknown, not an omitted field
    change: Change
    shift: int | None
    written: bool
    tip: int


class Contest(NamedTuple):
    case: Case
    players: dict[int, Entry]
    goal: tuple
    host: Host

    @property
    def winner(self):
        keys = [k for k, p in self.players.items() if p.change.value]
        require(len(keys) <= 1, 'at most one 1011 kept in this example')
        return keys[0] if keys else None


def compete(case, live, item, board_clips):
    """No second D here. 6702(0) for the old attempt already delivered. Each player found at both stages."""
    require(set(case.order) == set(PEOPLE) and len(case.order) == 2 and case.lag >= 0, 'two 1011s')
    tags = dict(zip(PEOPLE, case.tags, strict=True))
    attempts = {
        k: trial(k, POSITIONS[case.pose][k], live[case.press].before, item, query(board_clips, t))
        for k, t in tags.items()
    }
    require(all(p.op == 1011 and p.decision.wrote16 for p in attempts.values()), 'two prewrites')
    proposals = {first(False, 0, p.actor.kind, k, k): p.proposal.value for k, p in attempts.items()}
    h = initial([DT] * case.visits)._replace(flag=2)
    answers = {k: r for k, _, r in race(h, proposals, case.order)}
    goal = NEGATIVE
    players = {}
    for k in case.order:
        u = attempts[k]
        p = u.proposal
        answer = answers[k]
        call, w, goal = shift(k, answer.value, held=case.held, before=goal)
        x, y = vectors(u.actor.point, p.target, case.short)
        received = receive((16, STAND[1]), p.no, answer.value, x, y, live[case.begin].before)
        tip, _ = timing(board_clips[16, p.no, tags[k]][-1], case.previous, DT)
        players[k] = Entry(tags[k], u, answer, y, received, call, w, case.begin + tip - 1)
    return Contest(case, players, goal, answers[case.order[-1]].after)


class Step(NamedTuple):
    step: int
    who: int | None
    mid: State
    end: State
    clock: Clocks
    point: tuple


def sequence(r, live):
    """Stop once BOTH would have seen TipIn. Ball.v23 consumes a pending 1 after all C callbacks."""
    s = MISSED
    c = r.case
    z = live[c.press]
    clock = Clocks(s.ball.state, z.total, z.before.clock)
    point = z.before.point
    for i in range(c.press, max(p.tip for p in r.players.values()) + 1):
        who = None
        for k in PEOPLE:
            a = r.players[k]
            if i == a.tip:
                t = event(a.change.new[0], 'TipIn', a.change.value)
                if t.award:
                    require(who is None and k == r.winner, 'one award')
                    s = apply(s, k, t.queue)
                    who = k
        mid = s
        request = mid.ball.pending
        for _, b in drain(mid.ball):
            s = s._replace(ball=b)
        clock = advance(clock, DT, request[0] if request else None)
        require(clock.state == s.ball.state, 'discrete and timed states')
        if clock.state == 2:
            x = live[i]
            require(
                (x.next_total, x.after.clock, x.before.point) == (clock.total, clock.loose, point),
                'until claimed',
            )
            point = x.after.point
        yield Step(i, who, mid, s, clock, point)


def verify(c):
    instructions(
        c,
        {
            0xA25D0C: 'call 0xa1e4e0',
            0xA25D17: 'cmp dword ptr [edx + 0x458], 0',
            0xA25D1E: 'je 0xa25d3d',
            0xA25D38: 'call 0xa17310',
            0xA25D53: 'call 0x549600',
            0xA17CE6: 'cmp dword ptr [eax + 0x2c], 0',
            0xA17CF2: 'jne 0xa19ceb',
            0xA17D08: 'call 0x5494f0',
            0xA17D31: 'call 0x57b2b0',
            0xA17D3C: 'cmp dword ptr [ebp - 0x2050], 0',
            0xA18A50: 'call 0x50f470',
            0xA18A55: 'jmp 0xa19cd1',
            0xA19CDA: 'call 0x549550',
            0xA19CE6: 'jmp 0xa17cde',
            0xA16869: 'call eax',
            0xA1689F: 'call eax',
            0xA16A70: 'call eax',
            0x485273: 'call 0xb40ec0',
            0x48541B: 'call 0x4ccee0',
            0x50E545: 'mov dword ptr [ecx + 0x5dc], 0x10',
            0x50F452: 'call eax',
            0x485512: 'mov ecx, dword ptr [eax + 0x5dc]',
            0x48568D: 'call 0x50f930',
            0x50F982: 'call 0xb3ae20',
            0x50F991: 'add ecx, 0x4bc',
            0x50F9C0: 'fld dword ptr [edx + 0x738]',
            0x50F9C6: 'fadd dword ptr [ebp + 8]',
            0x50F9CC: 'fstp dword ptr [eax + 0x738]',
            0x50F6AF: 'mov dword ptr [edx + 0x6d4], eax',
            0x50F7AE: 'mov dword ptr [ecx + 0x6d4], 0',
            0x50F90C: 'call 0x49dbc0',
            0x4D6A2F: 'call 0x480650',
            0x4D6A67: 'mov dword ptr [edx + 0x508], eax',
            0x4D6A7E: 'mov dword ptr [edx + 0x504], ecx',
            0xA16EEA: 'call eax',
            0x480BC5: 'call 0x4806a0',
            0x4806AC: 'fstp qword ptr [eax + 0x520]',
            0x4806C9: 'mov dword ptr [edx + 0x4fc], ecx',
            0x4806D2: 'mov dword ptr [edx + 0x4f8], 1',
            0x480C6D: 'cmp dword ptr [edx + 0x4f8], 1',
            0x480C74: 'jne 0x480c96',
            0x480C7F: 'fadd qword ptr [eax + 0x528]',
            0x480C8B: 'fstp qword ptr [ecx + 0x528]',
            0x480C91: 'jmp 0x480fdc',
            0x480DFD: 'call eax',
        },
    )
    witnesses(
        c,
        {
            819159: 'result = a1;',
            819160: 'if ( *(_DWORD *)(a1 + 44) == 0 )',
            819163: 'v223 = 2;',
            819860: 'sub_549550((_DWORD *)(a1 + 28));',
            225472: '*(this + 303) = v6[0];',
            225476: '*(this + 462) = *(this + 462) + a2;',
            202035: 'sub_480650(*(int **)(this + 1488), 1);',
            202038: ' 1488) + 1288) = *(_DWORD *)(*(_DWORD *)(this + 1488) + 1284);',
            202039: '*(_DWORD *)(*(_DWORD *)(this + 1488) + 1284) = *Src;',
            163672: '*(double *)(this + 1312) = 0.0;',
            163674: '*(_DWORD *)(this + 1276) = *(_DWORD *)(this + 1272);',
            163675: '*(_DWORD *)(this + 1272) = 1;',
            163823: 'sub_4806A0(this);',
            163851: '*(double *)(this + 1320) = a2 + *(double *)(this + 1320);',
        },
    )


def record_pair(r, k, tracks, board_clips, record):
    e = r.players[k]
    p = e.press.proposal
    a = e.change
    clips = board_clips[16, p.no, e.tag]
    q = clips[0]
    sample = checked_sample(q, tracks[q.source, q.index], 'TipIn')
    shape16 = shape(p.no, a.value, a.point, a.target, sample)
    site = event(16, 'TipIn', a.value).award
    record(
        'board-pair',
        r.case.label,
        k,
        e.tag,
        e.press.actor.role,
        r.case.press,
        fmt(e.press.actor.point),
        e.press.decision.direction,
        p.no,
        p.value,
        show(p.target),
        e.answer.cause,
        e.answer.value,
        hx(e.shift),
        int(e.written),
        code(a.old),
        code(a.new),
        fmt(a.point),
        show(e.point),
        show(a.target),
        clips[-1].key,
        sample.key if a.value else None,
        show(shape16.point),
        fmt(shape16.scale),
        e.tip,
        hx(site),
    )


def record_steps(r, live, record):
    c = r.case
    a, b = (r.players[k] for k in PEOPLE)
    z = live[c.press].before.point
    award = None
    for step in sequence(r, live):
        i = step.step
        mid = step.mid.ball
        after = step.end.ball
        if step.who:
            require(award is None, 'no second award')
            award = i
        deliveries = []
        for t in (a, b):
            u = t.press.after
            deliveries.append(
                '20' if i == c.press else csv(cycle(u, DT, '-').deliver) if i == c.press + 1 else ''
            )
        ready = i >= c.begin
        record(
            'board-round',
            c.label,
            i,
            *deliveries,
            csv(c.order) if i == c.begin else '',
            fmt(r.goal if ready else NEGATIVE),
            fmt(z),
            *(code(t.change.new if ready else t.change.old) for t in (a, b)),
            *(t.change.value if ready else 0 for t in (a, b)),
            int(i == a.tip),
            int(i == b.tip),
            step.who,
            csv(step.mid.roles),
            mid.key,
            mid.prev,
            mid.state,
            csv(mid.pending),
            after.state,
            after.backup,
            number(step.clock.total),
            number(step.clock.loose),
            fmt(step.point),
        )
        z = step.point
    require(bool(award) == bool(r.winner), 'award exactly for retained nonzero')
    return award, step.end


def arrival(live, item, board_clips, record):
    rows = table('多等步數', '首推', 'TipIn', '當下 B+1212', '和預測相差的 Y', '接地次數')
    for press, tag, k, prev, lag in product(range(14, 19), 'MF', PEOPLE, range(2), range(4)):
        u = trial(k, POSITIONS['近框'][k], live[press].before, item, query(board_clips, tag))
        p = u.proposal
        start = press + 1 + lag
        t = start + timing(board_clips[16, p.no, tag][-1], prev, DT)[0] - 1
        ball = live[t].before
        target = p.target
        dy = None if target is None else ball.point[1] - target[1]
        site = event(16, 'TipIn', p.value).award
        n = sum(len(z.contacts) for i, z in live.items() if i < t)
        record(
            'board-arrival',
            press,
            tag,
            k,
            prev,
            lag,
            p.no,
            p.value,
            start,
            t,
            show(u.decision.point),
            show(target),
            fmt(ball.point),
            number(dy),
            n,
            hx(site),
        )
        if (press, tag, k, prev) == (18, 'M', 2, 1):
            rows.append(row(lag, start, t, fmt(ball.point), number(dy), n))
    return rows


def report(c, live, pool, tracks, board_clips, record, check):
    verify(c)
    item = lookup(pool, 13, 0, 0)
    rows = table(
        '例',
        '按鍵步',
        '提值 2／7',
        'Host 順序',
        '回值 2／7',
        '框 X',
        '兩人首推',
        '授球步：人',
        '球後鍵／前鍵',
        '狀態／備份',
    )
    cases = {}
    for case in CASES:
        r = compete(case, live, item, board_clips)
        cases[case.label] = r
        a, b = (r.players[k] for k in PEOPLE)
        for key in PEOPLE:
            record_pair(r, key, tracks, board_clips, record)
        award, s = record_steps(r, live, record)
        after = s.ball
        h = r.host
        start = a.press.proposal.value, b.press.proposal.value
        end = a.answer.value, b.answer.value
        position = live[award].before.point if award else None
        record(
            'board-contest',
            case.label,
            case.press,
            case.pose,
            case.tags,
            csv(case.order),
            case.visits,
            int(case.short),
            int(case.held),
            case.lag,
            int(case.previous),
            *start,
            *end,
            h.h140,
            h.key,
            h.node(2),
            h.node(7),
            fmt(r.goal),
            case.begin,
            a.tip,
            b.tip,
            award,
            r.winner,
            show(position),
            csv(s.roles),
            after.key,
            after.prev,
            after.state,
            after.backup,
        )
        rows.append(
            row(
                case.label,
                case.press,
                csv(start),
                csv(case.order),
                csv(end),
                r.goal[0],
                case.begin,
                f'{award}：{r.winner}' if award else '—',
                f'{after.key}/{after.prev}',
                f'{after.state}/{after.backup}',
            )
        )
    times = arrival(live, item, board_clips, record)
    document(
        'example',
        '兩人都提 1，誰在第 20 步拿到？',
        [
            [
                '## 這裡只按一下',
                '',
                '接[投失](board-live.md)。第 18 步**近框**，兩台的本機鍵各給 2、7，讀同一份球況。兩人都 M，方向 4、P+781 關，**都送 16:7，第四值都是 1**。各自鬆開，不再按。假設 [1007 及投失 6702](jumper-score.md) 已到本機 Host，65C0=2，+116 這段走過九次 .125、其餘五項清，2、7 節點都有。兩筆 1011 連續處理，無其他寫入。',
                '* 兩台都收到兩筆[回覆](board-relay.md)，順序同 Host，L+840=0。給在按鍵後下一步 `A16869` 前入列。`A17CE6` 開始的迴圈按順序處理，`A18A50` 回來移除，`A19CE6` 還會再問。**這是給定的交付窗**，不把 F=0 當成本機立即往返。',
                '* `board-pair`、`board-round` 各取該人本機。C+1748、+1848 初值給 0。第 18 步 `485273` 已推過舊段，`50E545` 預寫 **16:19**（只寫組），`48568D` 當步已能加 .125；此刻還沒播新段。第 19 步套用 16:7 才開始推。假設[單槽](passing-notices.md)有過渡。',
                '* `board-contest` 每列單獨重算。`未退` 只到第八次；`沿用` 用上一球的座標；`同換F`／`2換F` 只換這次的清單；`短值` 開 6A68；`不換側` 給 L+840 非零。回得晚時，到首推前都沒人改組或碰球。',
                *rows,
            ],
            [
                '## 拿到時的球在哪裡',
                '',
                '只看 2 的提案，按在第 18 步，M、過渡開，給通過且無人先拿。預測 `(-9.574748,1.8137469,.77034765)`。下面是 **B+1212**，不是動畫手部、[C+1432](board-shape.md) 或畫面 D 的 BALL。差值用當時 Y 減去交給角色的預測 Y。',
                *times,
                '',
                '* 第 20 步 `TipIn` 發生時，B 仍是第 19 步末留下的點。`52FDD1 → 4D6650` 直接換角色與鍵，**不把預測點寫到 B**。此時狀態 2，待辦 1。這一步 `4806A0` 才改主狀態；`480C8B` 累計持球秒、略過 `480DFD`，這個分支不再寫 XYZ。',
                '* `board-arrival` 把每人**單獨**從第 14 至 18 步各試一次，假設 Host 通過原值；不是兩人都拿。`Q36` 沒有已知寫入時留空。沒拿到也列 TipIn 當下。若讓動作持續，晚兩步時球已碰地，這次[通知](board-touch.md)沒看到重比距離或高度。',
                '* `board-round` 到兩人都已觸發 TipIn 為止。若第 19 步改成放開再按，不能沿用這條時間線，另查[連按](board-chain.md)。',
            ],
        ],
        check,
    )
    return cases
