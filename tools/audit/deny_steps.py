"""Step-indexed counterfactuals on the defender's machine. Only one D per trial, no earlier intervention."""

from itertools import product
from typing import NamedTuple

from alley_clock import duration
from alley_clock import run as launch
from alley_finish import finish
from alley_link import jump, plan
from alley_score import play
from alley_window import cases
from assist_ball import Ball
from assist_probe import display
from block_prior import text
from block_probe import EMPTY, ENTRY, SHORT
from board_context import Candidate
from board_gate import Path
from client import instructions, require, row, table
from creation_ui import csv
from deny_clock import advance, read, touch
from deny_draw import Call, clean
from deny_entry import Pick, run
from deny_gate import Test, ask, check_at
from deny_keys import pushes
from deny_meter import Tally, add, empty_call
from deny_probe import DT, RECEIVE, TIP, document
from jumper_pool import lookup
from jumper_release import Clock
from passing_probe import hx
from play_modes import stage

TABLES = {
    'deny-state': 'case K N step pop events resetVA due preB prePending preKey prePrev preG preNo pre1737 pre1738 pre1828 B1349 postB pending postKey postPrev postG postNo post1737 post1738 post1828 endB endBackup endKey endPrev end1349 pre1720 pre1732 post1720 post1732',
    'deny-press': 'case order step K group no armed active clock B1272 B1349 B1284 pending entry clear next picked branch fn why Q u time space testVA diag C1393 code value tail sendVA',
    'deny-span': 'case K order first last install target out due route7 route11 route18 tested send2 send1 empty rebound',
    'deny-shift': 'm no dt prev reset order rx out first alley end beforePass onPass afterPass onAlley i',
}


class Snapshot(NamedTuple):
    pair: tuple
    clock: Clock
    ball: Ball
    other: bool = False  # +1349


class Tick(NamedTuple):
    i: int
    before: Snapshot  # after Game pops, before 2 updates
    after: Snapshot  # after 2, NOT after the B pass
    end: Ball
    atoms: tuple = ()
    pop: int | None = None
    reset: int | None = None
    due: bool = False

    def when(self, order):
        require(order in (2, 7), 'which character updates first')
        return self.after if order == 2 else self.before


class Scene(NamedTuple):
    k: int
    n: int | None
    start: int | None
    goal: tuple | None
    frames: tuple
    token: int | None = None
    limit: float | None = None

    def at(self, i):
        require(self.frames[0].i <= i <= self.frames[-1].i, 'outside scene')
        f = self.frames[i - self.frames[0].i]
        require(f.i == i, 'contiguous scene')
        return f

    @property
    def out(self):
        return next((x.i for x in self.frames if 'ShootOut' in x.atoms and x.before.clock.armed), None)

    @property
    def due(self):
        return next((x.i for x in self.frames if x.due), None)


class Trial(NamedTuple):
    gate: Path
    pick: Pick | None = None
    cause: str = '籃板'
    q: float | None = None
    u: float | None = None
    test: Test | None = None
    sent: Call | None = None
    meter: Tally | None = None

    @property
    def fn(self):
        return self.pick.route.target if self.pick else None

    @property
    def value(self):
        return self.sent.value if self.sent else None


def press(book, clips, mapping, s, frame, order):
    """Fixed front, distance 1, C1768=0. F0 K1/K2, 7 locally controlled, 2 the only opponent eligible."""
    z = frame.when(order)
    p = Candidate(2, *z.pair, z.clock.armed)
    gate, pick = run(book, p, z.ball.keys.state, other=z.other)
    if pick is None:
        require(gate.fn == 0x4C71D0, 'alternative is a rebound test')
        return Trial(gate)
    fn = pick.route.target
    v = u = test = None
    if fn == EMPTY:
        d = empty_call()
        why = pick.route.reason
    else:
        w = ask(clips, fn, *z.pair, 'M')
        v, u = w.q, w.read(z.clock.elapsed)
        test = check_at(fn, w, z.clock.elapsed, k=s.k)
        if fn != RECEIVE:
            require(z.clock.armed, 'armed at the read')
        if fn in (SHORT, TIP) and test.core:
            require(z.clock.elapsed < w.q, 'on time for second query')
        d = clean(fn, test, s.n, s.k)
        why = test.reason
    a = add(mapping, pick, test, d, stage(0, s.k, 0, 0, True, 0).count)
    return Trial(gate, pick, why, v, u, test, d, a)


def windup(b, p, m, n, clips, delta, until):
    """From PassOut (1 first), C2 has no locally controlled latch. One B pass after all Cs."""
    j = jump(m)
    series = pushes(clips[7, j, 'M'], 7)
    a = touch(n, delta)
    t = read(p.out, p, DT, False)
    require(p.rx < p.out < p.first < p.alley <= until < p.end_rx, 'event order')
    for i in range(p.out, until + 1):
        atoms = series[i - p.rx - 1].notices
        enter = 'PassIn' in atoms
        require(enter == (i == p.first) and ('Alleyoop' in atoms) == (i == p.alley), 'delayed playback offset')
        if i == p.out:
            b = b.queue(4)
        before = Snapshot((7, j), Clock(armed=False, elapsed=t), b)
        if enter:
            b = b.catch(2, n)
        pc = a.reset if enter else None
        t = advance(t, DT, pc)
        after = Snapshot((7, j), Clock(armed=False, elapsed=t), b)
        b = b.advance(DT)
        yield Tick(i, before, after, b, atoms, reset=pc)


def on_receive(clips, views, book, clock):
    """Start a fresh 1007 on 7. Only the ticks from ShootOut through expiry agree in +1828."""
    result = {}
    for no in (55, 56, 64, 142):
        q = lookup(book, views[no, 'M'].index, True, 0)
        marks = pushes(clips[11, no, 'M'], 11)
        series = tuple(launch(no, marks, DT, q.duration, on_pop=True))
        for new, old in zip(series, clock[no, 'M'][1:], strict=True):
            require(new._replace(clock=old.clock) == old, 'unchanged notices and strict expiry')
            lost = DT if new.clock.armed else 0
            # 4E6ABD/C8 clear +1828 and +1732 at ShootOut. +1720 survives until expiry.
            x = new.clock
            expected = x._replace(
                elapsed=x.elapsed + lost, extra=x.extra + lost, early=x.early + (0 if new.expired else DT)
            )
            require(old.clock == expected, 'one prior tick only on 2, two distinct reset points')
        result[no] = series, duration(no, q.duration)
    return result


def passing(clips, samples, pops, name, delta=(4.5, 0, 0), *, incoming=None, pos=0):
    m, n, dt, *_ = cases()[name]
    p, data = samples[name]
    require(dt == DT and plan(clips, m, dt)[1] == p, 'transfer steps')
    until = p.end_rx - 1 if incoming is None else incoming - 1
    series = list(windup(Ball(), p, m, n, clips, delta, until))
    for f, x in zip(series[: len(data)], data, strict=True):
        require((f.i, f.after.ball, f.end) == (x.i, x.before, x.after), 'same ball as unopposed pass')
    if incoming is None:
        return Scene(2, n, None, None, tuple(series))
    require(n == 1 and data[-1].begin, 'separate sender-side handoff example')
    j = jump(m)
    no = finish(j, pos, 6.5 if j == 42 else 1.5).no
    # Received 1007 *before* C2's first push. Never reuse the receiver's frame 0 (a mid-update switch).
    frames, limit = pops[no]
    balls = play(series[-1].end, frames, dt)
    old = Clock()
    pair = 11, no
    for f, b in zip(frames, balls, strict=True):
        i = incoming + f.step - 1
        before = Snapshot(pair, old, b.old)
        pair = pair if f.group == 11 else (1, 19)
        after = Snapshot(pair, f.clock, b.live)
        series.append(
            Tick(
                i,
                before,
                after,
                b.after,
                f.atoms,
                1007 if i == incoming else None,
                0x4E36F7 if i == incoming else None,
                f.expired,
            )
        )
        old = f.clock
    return Scene(2, n, incoming, (11, no), tuple(series), 10000, limit)


def lob(z, r):
    """On 7: 1011 implies 16:1, not the local key-21 proposal. 1016 comes before both updates."""
    at = z.next_step
    require(z.change.set1349 and z.change.new == (16, 1) and at == 15 and z.spec.dt == DT, 'waiting five')
    b = r.steps[0].before
    stand = Snapshot((1, 19), Clock(False), b)
    wait = Snapshot(z.change.new, Clock(False), b, True)
    series = [Tick(at - 1, stand, stand, b), Tick(at, wait, wait, b, pop=1011)]
    old = Clock(armed=bool(r.reply))
    pair = 18, r.no
    for x in r.steps:
        f = x.f
        install = f.step == 1
        prior = x.before
        if install and r.reply:
            require(f.award == 0x5127ED and not f.atoms, 'first award precedes updates')
            prior = prior.give(2)
            require(prior == x.mid, 'already granted on first 7-first read')
        before = Snapshot(pair, old, prior, x.before.lob)
        pair = pair if f.group == 18 else (1, 19)
        # assist_board.Step.mid is the read BEFORE the expiry request; the C2 exit includes it.
        mid = x.mid.queue(2) if f.expired else x.mid
        after = Snapshot(pair, f.clock, mid, x.before.lob)
        require(mid.keys.pending == f.mid.ball.pending, 'request visible after C2 update')
        series.append(
            Tick(
                at + f.step,
                before,
                after,
                x.after,
                f.atoms,
                1016 if install else None,
                0x51234B if install and r.reply else None,
                f.expired,
            )
        )
        old = f.clock
    return Scene(1, None, at + 1, (18, r.no), tuple(series), r.token, r.duration)


def scenes(clips, samples, pops, returns, replays):
    shots = {}
    for name, spec in [
        ('框旁', '末一步'),
        ('傳者遠', '末一步'),
        ('掉球', '正面'),
        ('長二', '長二'),
        ('鉤射', '鉤射'),
        ('三分', '三分'),
    ]:
        delta = (7, 4, 0) if name == '傳者遠' else (4.5, 0, 0)
        shots[name] = passing(clips, samples, pops, spec, delta)
    for n, prior, pos in [(55, '末一步', 0), (56, '末一步', 2), (64, '長二', 5), (142, '三分', 0)]:
        s = passing(clips, samples, pops, prior, incoming=samples[prior][0].alley + 1, pos=pos)
        require(s.goal == (11, n), 'matching sender shot')
        shots[f'續{n}'] = s
    for (name, _, raw, block), r in replays.items():
        if name not in ('等五灌', '等五補') or raw:
            continue
        shots['回零' if block else f'補{r.no}'] = lob(returns[name], r)
    require(len(shots) == 21, 'independent scenes')
    return shots


def verify(c):
    instructions(
        c,
        {
            0xA16869: 'call eax',
            0xA16A70: 'call eax',
            0xA16EEA: 'call eax',
            0x485273: 'call 0xb40ec0',
            0x4853F0: 'cmp dword ptr [ebp - 0xc8], 2',
            0x48541B: 'call 0x4ccee0',
            0x4854AD: 'call 0x4ccee0',
            0x4859C3: 'call 0x4e4270',
            0x4859E7: 'call 0x51a3e0',
            0x51AE78: 'push 0x107e5bc',
            0x51AEB1: 'call 0xb3ae20',
            0x51AEC3: 'add edx, 0x4bc',
            0x51AEE0: 'fld dword ptr [ecx + 0x724]',
            0x51AEEF: 'fstp dword ptr [edx + 0x724]',
            0x5303B5: 'call 0x4b5b90',
            0x4B5BA5: 'cmp dword ptr [eax + 0x6ec], 0',
            0x4B5BAC: 'je 0x4b71ce',
            0x4B5BB8: 'mov dword ptr [ecx + 0x6ec], 0',
            0x4B6BA0: 'call 0x4e2e80',
            0x4B71C9: 'call 0x4e2e80',
            0x49D7A8: 'call eax',
            0xA187B0: 'call 0x4e2e80',
            0x4E2F1D: 'call 0x5813c0',
            0x4E2F27: 'jne 0x4e2f7d',
            0x4E2F38: 'mov dword ptr [edx + 0x550], eax',
            0x4E2F4D: 'mov dword ptr [edx + 0x554], eax',
            0x4E2F62: 'mov dword ptr [edx + 0x558], eax',
            0x4E2F77: 'mov dword ptr [edx + 0x55c], eax',
            0x4E2FEE: 'mov byte ptr [eax + 0x53d], 0',
            0x4E306C: 'mov byte ptr [eax + 0x7e8], 0',
            0x4E36F7: 'call 0x53a3d0',
            0x4E371D: 'call 0x52cf00',
            0x4E372A: 'call 0x49bdc0',
            0x4E3735: 'mov byte ptr [eax + 0x6c9], 1',
            0xA18A50: 'call 0x50f470',
            0x50F683: 'mov byte ptr [edx + 0x545], 1',
            0x50F6EE: 'mov dword ptr [ecx + 0x5dc], edx',
            0x50F6FD: 'mov byte ptr [eax + 0x5e5], cl',
            0xA18C42: 'call 0x512230',
            0x51233B: 'cmp dword ptr [ebp + 0x10], 0',
            0x51233F: 'je 0x5127f7',
            0x51234B: 'call 0x53a3d0',
            0x512356: 'mov byte ptr [eax + 0x6c9], 1',
            0x512387: 'mov dword ptr [ecx + 0x550], edx',
            0x51239C: 'mov dword ptr [ecx + 0x554], edx',
            0x5123B1: 'mov dword ptr [ecx + 0x558], edx',
            0x5127ED: 'call 0x4d6650',
            0x512947: 'call 0x49ddc0',
            0x480717: 'mov byte ptr [edx + 0x544], 0',
            0x480721: 'mov byte ptr [eax + 0x545], 0',
            0x530045: 'cmp dword ptr [eax + 0x6d4], 0',
            0x530078: 'call 0x4d6650',
            0x52F96C: 'call 0x4e6960',
            0x52F979: 'call 0x513560',
            0x4E6A7E: 'movzx edx, byte ptr [ecx + 0x6c9]',
            0x4E6A87: 'je 0x4e6aae',
            0x4E6A8C: 'call 0x53a290',
            0x4E6ABD: 'fstp dword ptr [ecx + 0x724]',
            0x4E6AC8: 'fstp dword ptr [edx + 0x6c4]',
            0x51359D: 'fstp dword ptr [eax + 0x724]',
            0x5135A8: 'fstp dword ptr [ecx + 0x6c4]',
            0x4E4378: 'fstp dword ptr [edx + 0x6b8]',
            0x4E5EB3: 'fstp dword ptr [edx + 0x6b8]',
            0x4E5EE9: 'fstp dword ptr [eax + 0x6c4]',
            0x4E6AB1: 'mov byte ptr [eax + 0x6c9], 0',
            0x51356C: 'cmp dword ptr [eax + 0x6d4], 0',
            0x513573: 'je 0x51370f',
            0x51357C: 'call 0x53a290',
            0x513591: 'mov byte ptr [edx + 0x6c9], 0',
            0x53A35B: 'mov dword ptr [edx + 0x4f8], 3',
            0x4E42CF: 'movzx edx, byte ptr [ecx + 0x6ca]',
            0x4E42D8: 'je 0x4e5e8d',
            0x4E4324: 'mov byte ptr [ecx + 0x6ca], 0',
            0x4E4386: 'fstp dword ptr [eax + 0x724]',
            0x4E5E93: 'movzx eax, byte ptr [edx + 0x6c9]',
            0x4E5E9C: 'je 0x4e5eef',
            0x4E5ECE: 'fstp dword ptr [ecx + 0x724]',
            0x4E63CF: 'movzx ecx, byte ptr [eax + 0x6c8]',
            0x4E63D8: 'je 0x4e64b4',
        },
    )


def shift(clips, record):
    view = []
    for m, den, prev, reset, order in product((59, 63), (60, 30, 16, 8, 4), (0, 1), (0, 1), (2, 7)):
        dt = 1 / den
        p = plan(clips, m, dt, previous=prev)[1]
        w = ask(clips, RECEIVE, 7, jump(m), 'M')
        t = read(p.out, p, dt, False)
        slots = []
        for i in range(p.out, p.alley + 1):
            step = advance(t, dt, reset and i == p.first)
            u = step if order == 2 else t
            if w.allows(u):
                slots.append(i)
            t = step
        require(
            slots == [i for i in range(p.out, p.alley + 1) if w.allows(read(i + (order == 2), p, dt, reset))],
            'shifted reader order',
        )
        record(
            'deny-shift',
            m,
            jump(m),
            dt,
            prev,
            reset,
            order,
            p.rx,
            p.out,
            p.first,
            p.alley,
            p.end_rx,
            sum(i < p.first for i in slots),
            int(p.first in slots),
            sum(p.first < i < p.alley for i in slots),
            int(p.alley in slots),
            csv(slots),
        )
        if m == 59 and prev and reset:
            view.append(row(den, order, p.first, p.alley, csv(slots) or '—'))
    return view


def log_state(record, name, s, f):
    a, b = f.before, f.after
    x, y, z = a.ball.keys, b.ball.keys, f.end.keys
    shot = s.start is not None and f.i >= s.start and s.out is not None
    require(a.other == b.other and f.end == b.ball.advance(DT), 'end-of-step')
    record(
        'deny-state',
        name,
        s.k,
        s.n,
        f.i,
        f.pop,
        csv(f.atoms),
        hx(f.reset),
        int(f.due),
        x.state,
        csv(x.pending),
        x.key,
        x.prev,
        *a.pair,
        int(a.clock.armed),
        int(a.clock.active),
        a.clock.elapsed,
        int(b.other),
        y.state,
        csv(y.pending),
        y.key,
        y.prev,
        *b.pair,
        int(b.clock.armed),
        int(b.clock.active),
        b.clock.elapsed,
        z.state,
        z.backup,
        z.key,
        z.prev,
        int(b.other and f.end.lob),
        a.clock.early if shot else None,
        a.clock.extra if shot else None,
        b.clock.early if shot else None,
        b.clock.extra if shot else None,
    )


def log_d(record, name, s, f, order, a):
    x = f.when(order)
    gate, p, d, r, test = a.gate, a.pick, a.sent, a.meter, a.test
    b = x.ball.keys
    record(
        'deny-press',
        name,
        order,
        f.i,
        s.k,
        *x.pair,
        int(x.clock.armed),
        int(x.clock.active),
        x.clock.elapsed,
        b.state,
        int(x.other),
        b.key,
        csv(b.pending),
        hx(gate.site),
        hx(gate.clear),
        hx(gate.target),
        p.key if p else None,
        hx(p.route.site) if p else '',
        hx(a.fn),
        a.cause,
        a.q,
        a.u,
        int(test.time) if test else None,
        int(test.space) if test else None,
        hx(test.draw) if test else '',
        r.j if r else None,
        int(r.flag) if r else None,
        d.code if d else None,
        a.value,
        d.tail if d else None,
        hx(d.site) if d else '',
    )


def log_case(record, name, s, order, trials):
    def select(test):
        return [i for i, a in trials.items() if test(a)]

    route7 = select(lambda a: a.fn == RECEIVE)
    route11 = select(lambda a: a.fn == SHORT)
    route18 = select(lambda a: a.fn not in (None, EMPTY, RECEIVE, SHORT))
    empty = select(lambda a: a.fn == EMPTY)
    other = select(lambda a: a.gate.fn != ENTRY)
    draw = select(lambda a: a.test and a.test.draw)
    two = select(lambda a: a.value == 2)
    one = select(lambda a: a.value == 1)
    require(
        sorted(route7 + route11 + route18 + empty + other) == list(trials), 'partition by selected function'
    )
    record(
        'deny-span',
        name,
        s.k,
        order,
        min(trials),
        max(trials),
        s.start,
        text(s.goal) if s.goal else '',
        s.out,
        s.due,
        *map(csv, (route7, route11, route18, draw, two, one, empty, other)),
    )
    return row(
        name,
        order,
        display(s.start),
        display(s.out),
        display(s.due),
        csv(draw) or '—',
        csv(two) or '—',
        csv(one) or '—',
    )


def report(c, clips, book, mapping, samples, clock, views, pool, returns, replays, record, check):
    verify(c)
    pops = on_receive(clips, views, pool, clock)
    series = scenes(clips, samples, pops, returns, replays)
    view = []
    all_d = {}
    for name, s in series.items():
        for f in s.frames:
            log_state(record, name, s, f)
        for order in (2, 7):
            trials = {f.i: press(book, clips, mapping, s, f, order) for f in s.frames}
            for f in s.frames:
                log_d(record, name, s, f, order, trials[f.i])
            v = log_case(record, name, s, order, trials)
            if name in ('框旁', '傳者遠', '掉球', '長二', '三分', '續55', '續142', '補22', '補28', '回零'):
                view.append(v)
            all_d[name, order] = trials
    document(
        'steps',
        '在誰更新後，D 才看見那一段？',
        [
            [
                '## 每一步都重新試一次，不是連按',
                '',
                'M、dt=1/16，7 本機，2 是唯一可能選中者。從 `deny-state` 的 pre／post 分別取 **7 先／2 先**。前是已取 Game 列、2 還沒更新；後是 2 已更新、球還沒消化待辦。最後 end 另列。`deny-press` 每次給 7 站 1:19、角色 3、鍵 20 一次；`deny-span` 把步數依結果彙回。',
                '給正面距 1、P=40、身高欄 180、各加減旗與弱化關、+1768=0、偶支原數 0、取餘 0。142 另給 R=6.5。6AEC 開、E 依 K。空判選 1，時間未過仍可能送 0。走籃板便止於該入口。下表的「抽」指到 `4CBF20`，不含選號；掉球即使只抽尾也算。出、期只列基線實際啟動者。',
                *table('路', '先', '套出手', '出', '期', '抽', '提 2', '提 1'),
                *view,
                '',
                '* K2：1 先排 4，給[傳接例](alley-window.md)同一排程。框旁／傳者遠／掉球皆 59，前兩例 N1 給 (4.5,0,0)／(7,4,0)，掉球 N5。長二 63，鉤射 62，三分 92。從出傳數到原 7 片尾前一推。2 非本機，沒另外給 +1772，**不靠 7 的 D 接力**。框旁沒換段，第二段可問時間來自 PassIn 清鐘後又累積。',
                '* `續` 另給 2 端已交的 1007，於原接力通知**下一步** `A187B0` 取。沿用[出手鐘](alley-clock.md)第一條成功解，不帶那台在接力通知當步已加的 dt。套用後 2 還沒推時 t=0；當步就首推，推完仍未離手才加這筆 dt。`deny-state` 末四欄只接已套的出手正例。11 在 `4E6ABD/C8` 清 +1828、+1732，之後兩台這兩欄一致；**+1720 的差還在**，到 `4E4378` 才一起歸零。離手直接寫球 3，若同一步到期排 2，2 先時 7 會讀到 **3**，不是步末的 2。',
                '* K1：接[等五](alley-follow.md)。14 已掉球，15 取 1011 置 +1349，2 是 16:1。16 取 1016，第四值非零在兩人更新前先清鐘、置 +1737、排 1，球仍是 2，**+1349 還在**。球更新後才清。回零只給 18:22、+1737 初零，沒有啟動或第二次授球。',
            ],
            [
                '## 只看傳出到接力通知，改變步長',
                '',
                '另給 59，D=4.5、無額外延後、有過渡、N1、接球清鐘。分母為 dt 的倒數。`deny-shift` 也取 63、取消過渡及不清鐘；列的是純時間比較合格步，不聲稱換段之後仍能使用原時計。',
                *table('分母', '先', '接步', '通知', '過時間的步'),
                *shift(clips, record),
            ],
        ],
        check,
    )
    return series, all_d
