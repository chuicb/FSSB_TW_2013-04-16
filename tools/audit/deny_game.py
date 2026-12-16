"""A single positive D on 7. Reapply the selected C2 callbacks; do not splice in unopposed ball states."""

from typing import NamedTuple

from assist_ball import Ball
from assist_probe import display
from block_apply import receive
from block_host import Host, accept
from block_notices import Effect, effect, event
from block_prior import text
from block_probe import SHORT
from board_touch import event as touch
from client import instructions, require, row, table
from creation_ui import csv
from deny_draw import Call
from deny_probe import DT, document
from deny_reply import Start, choose, launch
from jumper_expiry import decide
from jumper_release import Clock, notify, tick
from passing_probe import hx
from pick_award import drain
from steal_event import State
from steal_probe import number

TABLES = {
    'deny-game': 'case source first D pop pick H124 blockFirst proposal no reply start expectedOut expectedDue limit In Out clear fire due decision endStep lastB backup owner prev',
    'deny-round': 'case step queue C2 atoms2 before1737 before1738 before1828 fired probe due current1737 current1738 current1828 fourth atoms7 clearVA oldPair change pair C2first afterFirst1272 afterFirstPending afterBoth1272 backup pending end1272 end1276 end1344 endHeld owner prev',
    'deny-order': 'case step op actor reason callVA prior1360 now1360 prior1341 now1341 C2196 C1744',
    'deny-drain': 'case step job request writer entry1272 priorBackup next1272 next1276',
}


class Case(NamedTuple):
    route: str
    first: int  # first C, not the first pop
    press: int
    pop: int
    pick: int = 0  # 0/1/2 for the normal 8/9/10 pool
    held: int = 0  # H124 at the 1008 visit
    reverse: bool = False  # if two items at the same v14, apply 1008 before 1007

    @property
    def actors(self):
        require(self.first in (2, 7), 'one order')
        return (2, 7) if self.first == 2 else (7, 2)


CASES = {
    '提早': Case('補28', 2, 18, 21),
    '換九': Case('補28', 2, 18, 21, 1),
    '出後清': Case('補28', 2, 18, 22),
    '清後出': Case('補28', 7, 18, 22),
    '改九先': Case('補28', 7, 18, 22, 1),
    '晚一推': Case('補28', 7, 18, 23),
    '對照零': Case('補28', 7, 18, 22, held=1),
    '灌極早': Case('補22', 2, 16, 17),
    '灌對調': Case('補22', 7, 17, 18),
    '灌可早': Case('補25', 7, 17, 18),
    '同灌先出': Case('補25', 2, 18, 20),
    '同灌先封': Case('補25', 7, 18, 20),
    '短灌': Case('補23', 2, 16, 17),
    '清再套': Case('續55', 2, 9, 10),
    '套再清': Case('續55', 2, 9, 11),
    '同框先出': Case('續55', 2, 10, 16),
    '同框先封': Case('續55', 7, 10, 16),
    '回先': Case('續56', 2, 12, 19, reverse=True),
    '回後': Case('續56', 2, 12, 19),
    '長接': Case('續64', 2, 11, 12),
    '三早封': Case('續142', 2, 16, 17),
    '三分回零': Case('續142', 2, 16, 17, held=1),
    '三分尾': Case('續142', 2, 17, 19),
    '三分期先': Case('續142', 2, 17, 31),
    '三分封先': Case('續142', 7, 17, 31),
    '補期先': Case('補28', 2, 18, 43),
    '補封先': Case('補28', 7, 18, 43),
}


class Fields(NamedTuple):
    token: int  # B+1360; not the selected B+1304 object
    mark: bool = False  # B+1341
    saved: int = 0  # C7+2196
    value: int = 0  # C7+1744, not C2+1748


class Change(NamedTuple):
    who: int
    cause: str
    site: int
    before: Fields
    after: Fields


class Body(NamedTuple):
    pair: tuple
    clock: Clock
    ball: Ball


class Update(NamedTuple):
    atoms: tuple
    fired: int | None = None
    probe: float | None = None
    due: bool = False


class Frame(NamedTuple):
    i: int
    before: Body
    steps: tuple  # after each character, before B
    changes: tuple
    two: Update
    seven: tuple
    cut: Effect | None
    fields: Fields
    end: Ball

    @property
    def mid(self):
        return self.steps[-1]


class Run(NamedTuple):
    case: Case
    sent: Call
    reply: int
    motion: Start
    frames: tuple

    @property
    def cut(self):
        return next((f for f in self.frames if f.cut), None)

    @property
    def fire(self):
        return next((f for f in self.frames if f.two.fired), None)

    @property
    def due(self):
        return next((f for f in self.frames if f.two.due), None)

    @property
    def end(self):
        return self.frames[-1].end.keys

    def at(self, i):
        require(self.case.press <= i <= self.frames[-1].i, 'inside observed steps')
        return self.frames[i - self.case.press]


def when(frame):
    return frame.i if frame is not None else None


def update(s, b, f):
    """2's actual push and clock pass. Keep +1748=1 stable for the positive 1016 fixtures."""
    pair, t, ball = b
    g = pair[0]
    if g in (20, 35):
        # Old push cannot be delivered. End here or explicitly reinstall 1007 next step.
        require(not (t.armed or t.active), 'reaction without clock')
        return b, Update(())
    require(f.before.pair == pair, 'actual shot slot')
    if g == 7:
        if 'PassIn' in f.atoms:
            ball = ball.catch(2, s.n)
        require(ball == f.after.ball and t == f.before.clock, 'unopposed until release of pass')
        return Body(pair, f.after.clock, ball), Update(f.atoms)
    require(g in (1, 11, 18), 'bounded replay')
    site = None
    for name in f.atoms:
        if name == 'BallIn' and touch(g, name, 1, up=ball.lob).award:
            ball = ball.give(2)
        if name == 'ShootOut':
            site = launch(g, t.armed, int(g == 18))
            if site:
                t = notify(t._replace(armed=True), s.limit)
                ball = ball.shoot()
        if name == 'AnimEnd':
            pair = (1, 19)
    t, probe, expired = tick(t, DT)
    if expired:
        require(f.due, 'same solution duration, possibly shorter hold')
        ball = ball.queue(2)
    return Body(pair, t, ball), Update(f.atoms, site, probe, expired)


def intervene(b, e):
    """Two writes to the main/backup pair must not be collapsed. Keep the same owner on a 2."""
    require(e.queue in (1, 2) and not e.retry, 'no 143 in these traces')
    k = b.ball.keys
    x = effect(State(k, (2, 2, 2, 3, 3, 3), 0), e)
    if e.queue == 2:
        require(x.ball.key == k.key and x.ball.prev == k.prev, 'no handoff on a block')
    old = b._replace(pair=e.plays[-1] if e.plays else b.pair, clock=Clock(False) if e.clear else b.clock)
    return old._replace(ball=b.ball._replace(keys=x.ball))


def pops(s, f, q, w, value, fields):
    """At most two items in v14. H processing order is a separate input, not derived here."""
    order = [k for k, step in ((2, s.start), (7, q.pop)) if step == f.i]
    if q.reverse:
        order.reverse()
    for key in order:
        if key == 2:
            new = Fields(s.token, False if f.pop == 1007 else fields.mark, fields.saved, fields.value)
            op = Change(2, str(f.pop), 0xA187B0 if f.pop == 1007 else 0xA18C42, fields, new)
        else:
            a = receive(w.code, value, b1360=fields.token, backup=fields.saved, reaction=w.tail)
            new = Fields(a.b1360, fields.mark or a.set1341, a.backup, a.me)
            op = Change(7, '1008', 0xA18914, fields, new)
        yield op
        fields = new


def settle(b):
    after = b.advance(DT)
    if b.keys.pending:
        last = list(drain(b.keys))[-1][1]
        require(last == after.keys, 'rolling backup agrees with 480B30')
    return after


def play(s, d, starts, q):
    """Only 7 local. One standing D. Stop after the first expiry or decisive interruption, including B."""
    require(s.out and s.due and d.value in (1, 2), 'an actual positive poll and selected solution')
    require(q.press < q.pop <= s.due and (not q.reverse or q.pop == s.start), 'arrival range')
    w = choose(d, q.pick)
    a = accept(Host(h124=q.held), 7, w.value, code=w.code, k=s.k)
    require(a.value in (0, 1, 2) and not w.back and w.tail in (-1, 0), 'single front block')
    m = starts[w.code, 'M']
    labels = [(m.at(q.pop, k), k) for k in ('BlockIn', 'BlockOut', 'BlockOk')]
    require(m.inside <= m.out <= m.ok < m.end, 'marker order')
    frames = []
    p = s.at(q.press).before
    b = Body(p.pair, p.clock, p.ball)
    fields = Fields(s.token if s.start < q.press else 0)
    prior = None
    for i in range(q.press, s.due + 1):
        f = s.at(i)
        if i == s.start:
            # The supplied 1016 grant is already included in the entry snapshot when i == press.
            require(f.pop == 1007 or f.pop == 1016 and i == q.press, 'installation phase')
            b = Body(f.before.pair, Clock(), b.ball)
        changes = list(pops(s, f, q, w, a.value, fields))
        if changes:
            fields = changes[-1].after
        before = b
        bodies = []
        seven = tuple(k for j, k in labels if j == i)
        cut = None
        for actor in q.actors:
            if actor == 2:
                b, u = update(s, b, f)
            else:
                if i == q.press:
                    p = f.when(q.first)
                    require(
                        b == Body(p.pair, p.clock, p.ball) and d.pick.person.key == 2, 'match the poll instant'
                    )
                    new = fields._replace(value=w.value, mark=fields.mark or d.fn == SHORT)
                    changes.append(Change(7, 'D', w.site, fields, new))
                    fields = new
                for name in seven:
                    e = event((19, w.code), name, fields.value, tail=w.tail, k=s.k)
                    if e.queue:
                        require(e.clear and not prior and not cut, 'one block effect')
                        cut = e
                        b = intervene(b, e)
                    if e.mine is not None:
                        fields = fields._replace(value=e.mine)
                if i == q.pop + m.end - 1:
                    fields = fields._replace(value=0, saved=0)
            bodies.append(b)
        after = settle(b.ball)
        if not prior and not cut:
            require(
                (b.pair, b.clock, b.ball, after) == (f.after.pair, f.after.clock, f.after.ball, f.end),
                'no effect before the marker',
            )
        x = Frame(i, before, tuple(bodies), tuple(changes), u, seven, cut, fields, after)
        frames.append(x)
        b = b._replace(ball=after)
        if cut:
            prior = x
        if u.due or (cut and i >= s.start and (cut.plays or u.fired and not b.clock.active or i > s.out)):
            break
    return Run(q, w, a.value, m, tuple(frames))


def verdict(s, r):
    """Compare the stateful execution to independent boundaries in the unopposed schedule."""
    q = r.case
    stop, fire, due = map(when, (r.cut, r.fire, r.due))
    when_clear = None
    if r.reply:
        when_clear = r.motion.at(q.pop, 'BlockIn' if r.reply == 2 else 'BlockOut')
    prior = when_clear is not None and when_clear < s.start
    if not r.reply:
        reason = '回零'
    elif when_clear > s.due:
        reason = '期先'
    elif prior:
        reason = '清再套'
    elif when_clear == s.due and q.first == 2:
        reason = '雙排'
    elif when_clear < s.out or when_clear == s.out and q.first == 7:
        reason = '再出' if s.goal[0] == 18 and r.sent.code == 8 else '換段先'
    else:
        reason = '出後清'
    want = (
        None if not r.reply or when_clear > s.due else when_clear,
        None if reason == '換段先' else s.out,
        None if reason in ('換段先', '出後清') else s.due,
    )
    require((stop, fire, due) == want, 'independent comparison of marker and expiry')
    if due:
        written = not r.reply or q.pop < s.start or (q.pop == s.start and q.reverse)
        require(r.due.fields.token == (s.token if written else 0), 'last write before expiry')
        require(decide(r.due.fields.token, 10000, local=False).site is None, '7 does not report a goal')
    if reason == '雙排':
        require(r.cut.mid.ball.keys.pending == (2, 2) and r.end.backup == 2, 'two requests')
    require(r.end.key == 2, 'never a grant to 7')
    return reason


def emit(record, name, s, r, reason):
    q, m = r.case, r.motion
    k = r.end
    record(
        'deny-game',
        name,
        *q[:-1],
        int(q.reverse),
        r.sent.value,
        r.sent.code,
        r.reply,
        s.start,
        s.out,
        s.due,
        number(s.limit),
        m.at(q.pop, 'BlockIn'),
        m.at(q.pop, 'BlockOut'),
        when(r.cut),
        when(r.fire),
        when(r.due),
        reason,
        r.frames[-1].i,
        k.state,
        k.backup,
        k.key,
        k.prev,
    )
    for f in r.frames:
        first = f.steps[0].ball.keys
        last = f.mid.ball.keys
        after = f.end.keys
        t = f.before.clock
        u = f.mid.clock
        record(
            'deny-round',
            name,
            f.i,
            csv(x.cause for x in f.changes),
            text(f.before.pair),
            csv(f.two.atoms),
            int(t.armed),
            int(t.active),
            t.elapsed,
            hx(f.two.fired),
            number(f.two.probe),
            int(f.two.due),
            int(u.armed),
            int(u.active),
            u.elapsed,
            1 if s.goal[0] == 18 else None,
            csv(f.seven),
            hx(f.cut.clear if f.cut else None),
            text(f.before.pair if q.first == 7 else f.steps[0].pair),
            csv(map(text, f.cut.plays)) if f.cut else '',
            text(f.mid.pair),
            int(q.first == 2),
            first.state,
            csv(first.pending),
            last.state,
            last.backup,
            csv(last.pending),
            after.state,
            after.backup,
            int(f.end.flag),
            f.end.held,
            after.key,
            after.prev,
        )
        for j, o in enumerate(f.changes, 1):
            record(
                'deny-order',
                name,
                f.i,
                j,
                o.who,
                o.cause,
                hx(o.site),
                o.before.token,
                o.after.token,
                int(o.before.mark),
                int(o.after.mark),
                o.after.saved,
                o.after.value,
            )
        prev = last
        for j, (site, x) in enumerate(drain(last), 1):
            record(
                'deny-drain', name, f.i, j, prev.pending[0], site, prev.state, prev.backup, x.state, x.backup
            )
            prev = x
    return row(
        name,
        q.route,
        q.first,
        q.press,
        q.pop,
        f'{r.sent.code}/{r.reply}',
        display(when(r.cut)),
        display(when(r.fire)),
        display(when(r.due)),
        reason,
        f'{k.state}/{k.backup}',
    )


def verify(c):
    instructions(
        c,
        {
            0xA16869: 'call eax',
            0xA1689F: 'call eax',
            0xA16A70: 'call eax',
            0xA16EEA: 'call eax',
            0x485273: 'call 0xb40ec0',
            0x4859C3: 'call 0x4e4270',
            0x4E42CF: 'movzx edx, byte ptr [ecx + 0x6ca]',
            0x4E42D8: 'je 0x4e5e8d',
            0x4E42F3: 'fstp dword ptr [ecx + 0x724]',
            0x4E4311: 'fcompp',
            0x4E4315: 'test ah, 5',
            0x4E4324: 'mov byte ptr [ecx + 0x6ca], 0',
            0x4E4386: 'fstp dword ptr [eax + 0x724]',
            0x4E43E5: 'cmp eax, dword ptr [edx + 0x560]',
            0x4E59C6: 'call 0x480650',
            0x4E5E93: 'movzx eax, byte ptr [edx + 0x6c9]',
            0x4E5ECE: 'fstp dword ptr [ecx + 0x724]',
            0x50F6AF: 'mov dword ptr [edx + 0x6d4], eax',
            0x5126A9: 'mov dword ptr [edx + 0x6d4], eax',
            0x5127ED: 'call 0x4d6650',
            0x530045: 'cmp dword ptr [eax + 0x6d4], 0',
            0x53004C: 'je 0x53007d',
            0x530063: 'jne 0x53007d',
            0x530078: 'call 0x4d6650',
            0x51356C: 'cmp dword ptr [eax + 0x6d4], 0',
            0x51357C: 'call 0x53a290',
            0x513584: 'mov dword ptr [ecx + 0x5a4], 2',
            0x513591: 'mov byte ptr [edx + 0x6c9], 0',
            0x51359D: 'fstp dword ptr [eax + 0x724]',
            0x5137B8: 'call 0x52cf00',
            0x52F96C: 'call 0x4e6960',
            0x52F979: 'call 0x513560',
            0x4E6A7E: 'movzx edx, byte ptr [ecx + 0x6c9]',
            0x4E6A8C: 'call 0x53a290',
            0x4E6AB1: 'mov byte ptr [eax + 0x6c9], 0',
            0x53A29A: 'mov byte ptr [eax + 0x6ca], 1',
            0x53A35B: 'mov dword ptr [edx + 0x4f8], 3',
            0xA187B0: 'call 0x4e2e80',
            0xA18914: 'call 0x50cec0',
            0x4E2F38: 'mov dword ptr [edx + 0x550], eax',
            0x4E2FEE: 'mov byte ptr [eax + 0x53d], 0',
            0x4E36F7: 'call 0x53a3d0',
            0x4E3735: 'mov byte ptr [eax + 0x6c9], 1',
            0x50D36F: 'mov dword ptr [eax + 0x894], ecx',
            0x50D381: 'mov dword ptr [eax + 0x550], 0',
            0x50E240: 'mov dword ptr [eax + 0x894], 0',
            0x480BC5: 'call 0x4806a0',
            0x480BDF: 'call 0x480730',
            0x480BFD: 'call 0x481d90',
            0x480C02: 'jmp 0x480b5e',
            0x4806C9: 'mov dword ptr [edx + 0x4fc], ecx',
            0x4806D2: 'mov dword ptr [edx + 0x4f8], 1',
            0x480717: 'mov byte ptr [edx + 0x544], 0',
            0x480721: 'mov byte ptr [eax + 0x545], 0',
            0x4807F1: 'mov dword ptr [edx + 0x4fc], ecx',
            0x4807FD: 'mov dword ptr [edx + 0x4f8], 2',
            0x480A30: 'cmp dword ptr [ecx + 0x518], 0',
            0x480A57: 'movzx edx, byte ptr [ecx + 0x53d]',
            0x480C6D: 'cmp dword ptr [edx + 0x4f8], 1',
            0x480C9C: 'cmp dword ptr [edx + 0x4f8], 3',
            0x480D07: 'cmp dword ptr [eax + 0x4f8], 2',
        },
    )
    for fn in (0x4806A0, 0x480730, 0x50CEC0, 0x53A3D0, 0x50DC30):
        require(
            not any(' + 0x518],' in arg for _, op, arg in c.asm(fn) if op == 'mov'),
            'no direct solution replacement in this function',
        )


def report(c, scenes, trials, starts, record, check):
    verify(c)
    runs = {}
    rows = []
    for name, q in CASES.items():
        s = scenes[q.route]
        r = play(s, trials[q.route, q.first][q.press], starts, q)
        rows.append(emit(record, name, s, r, verdict(s, r)))
        runs[name] = r
    view = []
    for name in ('提早', '換九', '出後清', '清後出', '改九先', '灌極早', '同灌先封', '同框先出'):
        r = runs[name]
        f = r.cut
        a = f.steps[0].ball.keys
        b = f.mid.ball.keys
        u = f.mid.clock
        view.append(
            row(
                name,
                f.i,
                r.case.first,
                a.state,
                csv(a.pending) or '—',
                text(f.mid.pair),
                b.state,
                csv(b.pending),
                f'{int(u.armed)}/{int(u.active)}',
                number(u.elapsed),
                f'{f.end.keys.state}/{f.end.keys.backup}',
            )
        )
    document(
        'game',
        '先清鐘，再離手：第 30 步的兩個順序',
        [
            [
                '## 按鍵、取回覆、清鐘不是同一步',
                '',
                '沿用 [M 逐步例](deny-steps.md)，只有 7 本機、只按一次。列「號/回」；回零兩例仍提 1，另給 H+124 擋。補 28 的換九、改九先只把 `546C20` 候選餘數從 0 換 1。套用步是第 1 推，`deny-game` 的 In、Out 為若續播的名義步，**清、出、期才是本例到達的步**。',
                '只跟 2 的指定片段、7 的一次回覆及 B 整數列。到首次到期、或已換掉出手／離手後清鐘就停，包含該步 B；若先清原 7 段，仍另給稍後的 1007。沒再按、沒換掉指定解，回覆與逐員次序是輸入，**不假定兩台同時收到或同樣起算**。',
                *table('例', '基線', '先', 'D', '取', '號/回', '清', '出', '期', '止因', '末球/備'),
                *rows,
                '',
                '* 清再套：18 清的是 7:19，另給 19 套 11:55，重新備球。套再清：只把 1008 晚取一推，清的變成剛套的 11。回先／回後指同一步的 1008 排在 1007 前／後，見 `deny-order`，不是 Host 次序。',
                '* 期先：只算到期，不把後面的名義通知當成已交。雙排：到期與封阻各排 2。換段先：已改對手段，沒有原段的離手。出後清：已離手，清掉 +1738。再出：離手前清過 +1737，18 的 +1748 仍非零，原解仍在。',
            ],
            [
                '## 第一次排球 2，未必是最後一次',
                '',
                '取 `deny-round` 清鐘步。中間欄是第一人之後的主狀態及待辦。兩人之後仍未消化，最右才是一趟 B。`deny-drain` 逐項列主／備變化；此處不算剛體、移動或繪圖。',
                *table(
                    '例', '步', '先', '中間球', '已排', '兩人後 2', '球', '待辦', '1737/38', '1828', 'B 後/備'
                ),
                *view,
                '',
                '「出後清」和「清後出」在第 30 步結束都是球 **2/3**。前者清掉剛啟動的投籃鐘；後者先排 2，2 才直寫 3，球消化時才備 3 改 2，**+1738 還在**。無人再動它時，第 44 步回站姿，仍要到第 51 步才嚴格超過解 T，排第二次 2。',
                '「提早」在 29 已排 2、步末 2/1，30 才出手，沒有那項待辦了。光改號為 9，29 一樣排 2，卻先令 2 改 35:1。見[清的是哪欄](deny-reply.md)。這些球員鍵都還是 2，**不是 7 得球**。',
            ],
        ],
        check,
    )
    return runs
