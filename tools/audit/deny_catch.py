"""Two ordered 1008 replies in 11:142. Check the playing clip, the logical pair and the key change separately."""

from collections import Counter
from typing import NamedTuple

from assist_probe import display
from block_apply import receive
from block_clips import MARKS
from block_host import Host, accept
from block_notices import event, stats
from block_prior import text
from block_probe import SHORT
from client import instructions, require, row, table
from creation_ui import csv
from deny_clock import advance
from deny_draw import temporary
from deny_game import Body, intervene, settle, update
from deny_probe import DT, document
from deny_second import Reading
from passing_probe import hx

TABLES = {
    'deny-catch-host': 'sequence old124 old120 op value before296 reason reply H120 H124 node296 node4 H188 clock flag',
    'deny-chain': 'order D gap first second case atU afterOut beforePop firstOut fire knock grant ok1 ok3 Bnow Bbackup owner prev',
    'deny-twin': 'case step pop play push beforeU at1744 at1844 down nowPair C1744 C1844 events7 v89 C2 events2 release old1738 now1738 clearVA B1360 entry1272 first1272 afterBoth pending awardVA afterKey afterPrev end1272 end1276',
}


class Plan(NamedTuple):
    order: int
    press: int
    gap: int
    first: int
    second: int

    @property
    def again(self):
        return self.press + self.gap

    @property
    def actors(self):
        require(self.order in (2, 7), 'C order')
        return (2, 7) if self.order == 2 else (7, 2)

    @property
    def key(self):
        return self.order, self.press, self.gap, self.first - self.press if self.first <= self.again else 0


PICKS = {
    Plan(2, 16, 1, 17, 18): '快接',
    Plan(2, 16, 1, 18, 19): '未回先按',
    Plan(2, 16, 1, 17, 24): '同入',
    Plan(2, 16, 1, 17, 25): '同出',
    Plan(2, 16, 1, 17, 26): '先封',
    Plan(2, 16, 1, 17, 27): '兩個Ok',
    Plan(7, 19, 3, 20, 23): '出後按',
    Plan(7, 19, 3, 23, 33): '最晚',
}


def sequence(values, h):
    for value in values:
        require(value in (1, 3), 'two proposals')
        a = accept(h, 7, value, code=8 if value == 1 else 4)
        yield value, h, a
        h = a.after


def host(record):
    for seq in ((1, 3), (3, 1)):
        for a, b in ((0, 0), (0, 1), (1, 0)):
            for op, (v, h, r) in enumerate(sequence(seq, Host(h124=a, h120=b)), 1):
                z = r.after
                record(
                    'deny-catch-host',
                    csv(seq),
                    a,
                    b,
                    op,
                    v,
                    h.node(7).mark,
                    r.reason,
                    r.value,
                    z.h120,
                    z.h124,
                    z.node(7).mark,
                    z.node(7).credit,
                    z.key,
                    r.clock,
                    z.flag,
                )


def plans(hits):
    # No pop yet is a real U reading, not a time of receipt. Allow the first to arrive after D2.
    for order, i, gap in sorted({key[:3] for key in hits}):
        for first in range(i + 1, i + 5):
            for second in range(max(i + gap, first) + 1, first + 11):
                yield Plan(order, i, gap, first, second)


class Result(NamedTuple):
    fire: int
    knock: int | None
    grant: int
    ok1: int | None
    ok3: int
    keys: tuple


def play(s, d, t, q, starts, record=None):
    """1 then 3 at H and at L. Re-run U and both C passes through 4's BlockOk, then stop."""
    require(q.press < q.first < q.second and q.press < q.again < q.second, 'positive delays, FIFO')
    w = d.sent
    z = t.result
    require(
        (s.goal, d.fn, w.code, w.value, z.code, z.value) == ((11, 142), SHORT, 8, 1, 4, 3), 'two D gestures'
    )
    a1, a2 = tuple(a.value for _, _, a in sequence((w.value, z.value), Host()))
    require((a1, a2) == (1, 3), 'node mark formed then used')
    arrivals = {q.first: (w.code, a1), q.second: (z.code, a2)}
    m, n = starts[w.code, 'M'], starts[z.code, 'M']
    until = n.at(q.second, 'BlockOk')
    require(until < s.due and q.second < m.at(q.first, 'AnimEnd') and n.ok < n.end, 'short horizon')
    x = s.at(q.press).before
    b = Body(x.pair, x.clock, x.ball)
    me = Reading((1, 19), 0, 0.0)
    token = s.token
    clip = start = fire = knock = grant = ok1 = ok3 = None
    for i in range(q.press, until + 1):
        item = arrivals.get(i)
        if item:
            no, v = item
            r = receive(no, v, b1360=token)
            require(r.me == r.other == v, '1/3 also write C2+1744')
            me = Reading((19, no), r.me, 0.0)
            token = r.b1360
            start = i
            clip = starts[no, 'M']
        before = me
        if i == q.again:
            require(before == t.at and b.pair == s.goal and z.clear, 'same input as independent U probe')
            me = Reading((19, z.code), before.value, 0.0)
        prior = b
        f = s.at(i)
        push = i - start + 1 if clip else None
        atoms = tuple(k for k in MARKS if clip and clip.at(start, k) == i)
        clear = award = pc = None
        states = []
        for actor in q.actors:
            if actor == 2:
                b, u = update(s, b, f)
                if u.fired:
                    fire = i
                require(not u.due, 'shorter than 142')
            else:
                if i == q.press:
                    x = f.when(q.order)
                    require((x.pair, x.clock, x.ball) == b and x.clock.armed, 'first D read')
                    me = Reading(temporary(d.fn), w.value, 0.0)
                for mark in atoms:
                    e = event(me.pair, mark, me.value)
                    require(not e.plays and e.mine is None, 'no 35 reaction or 10/2')
                    pc = stats(mark, me.value, True, 1, 0)[0]
                    if pc:
                        if me.value == 1:
                            ok1 = i
                        else:
                            ok3 = i
                    if e.queue:
                        clear = e.clear
                        b = intervene(b, e)
                        if e.queue == 2:
                            knock = i
                        else:
                            grant, award = i, e.issue
                me = me._replace(timer=advance(me.timer, DT))
            states.append(b.ball.keys.state)
        mid = b.ball.keys
        after = settle(b.ball)
        if record:
            record(
                'deny-twin',
                PICKS[q],
                i,
                item[1] if item else None,
                clip.code if clip else None,
                push,
                text(before.pair),
                before.value,
                before.timer,
                20 if i == q.press else 21 if i == q.again else None,
                text(me.pair),
                me.value,
                me.timer,
                csv(atoms),
                hx(pc),
                text(prior.pair),
                csv(u.atoms),
                hx(u.fired),
                int(prior.clock.active),
                int(b.clock.active),
                hx(clear),
                token,
                prior.ball.keys.state,
                *states,
                csv(mid.pending),
                hx(award),
                mid.key,
                mid.prev,
                after.keys.state,
                after.keys.backup,
            )
        b = b._replace(ball=after)
    require(not (b.clock.active or b.clock.armed or token), 'cleared clock, zero B1360')
    return Result(fire, knock, grant, ok1, ok3, after.keys)


def check_bounds(s, q, m, n, x):
    out = m.at(q.first, 'BlockOut')
    old = m.at(q.first, 'BlockOk')
    require(
        x.knock == (out if out < q.second else None) and x.ok1 == (old if old < q.second else None), 'old clip'
    )
    require(
        x.fire == s.out < x.grant == n.at(q.second, 'CatchIn') and x.ok3 == n.at(q.second, 'BlockOk'),
        'new clip',
    )
    k = x.keys
    require(
        (k.key, k.prev, k.state, k.backup, k.pending) == (7, 2, 1, 2 if x.knock else 3, ()),
        'FIFO through the grant',
    )
    return out


def verify(c):
    instructions(
        c,
        {
            0xA502DE: 'cmp edx, 3',
            0xA502E1: 'je 0xa502f3',
            0xA502F9: 'cmp dword ptr [ecx + 0x78], 0',
            0xA50305: 'cmp dword ptr [edx + 0x128], 0',
            0xA5030C: 'jne 0xa5031a',
            0xA5037D: 'mov dword ptr [0x11b65c0], 1',
            0xA5038D: 'mov dword ptr [eax + 0x78], 1',
            0xA5039A: 'mov dword ptr [ecx + 4], 1',
            0xA503AE: 'mov dword ptr [eax + 0xbc], edx',
            0xA503BA: 'mov dword ptr [ecx + 0x128], 0',
            0xA5053D: 'cmp dword ptr [edx + 0x7c], 0',
            0xA50549: 'cmp dword ptr [eax + 0x78], 0',
            0xA5055C: 'mov dword ptr [ecx + 0x128], 0',
            0xA50697: 'mov dword ptr [ecx + 0x7c], 1',
            0xA506BA: 'mov dword ptr [ecx + 0x128], 1',
            0xA16869: 'call eax',
            0xA1689F: 'call eax',
            0xA16A70: 'call eax',
            0xA18914: 'call 0x50cec0',
            0x50D319: 'call 0x49da90',
            0x50D629: 'mov dword ptr [eax + 0x6d0], 3',
            0x50D63B: 'fstp dword ptr [ecx + 0x734]',
            0x50D673: 'call 0x52d2e0',
            0x52D2ED: 'mov dword ptr [eax + 0x6d0], ecx',
            0x50D687: 'call 0x52cf00',
            0x50D694: 'call 0x49da90',
            0x49DB35: 'cmp dword ptr [edx + 0x6d0], 3',
            0x4F4617: 'jne 0x4f4aeb',
            0x4F4B0E: 'jne 0x4f4d17',
            0x50DC45: 'cmp dword ptr [eax + 0x6d0], 1',
            0x50DE2E: 'call 0x53a3d0',
            0x50DE4E: 'call 0x480650',
            0x5300C3: 'cmp dword ptr [ecx + 0x6d0], 3',
            0x53011B: 'cmp dword ptr [eax + 0x568], 1',
            0x530144: 'call eax',
            0x53014E: 'cmp dword ptr [ecx + 0x6d0], 1',
            0x530195: 'cmp dword ptr [eax + 0x568], 1',
            0x5301BE: 'call eax',
            0x530206: 'call 0x4f4300',
            0x530211: 'cmp dword ptr [edx + 0x6d0], 3',
            0x530218: 'jne 0x530373',
            0x530248: 'mov edx, dword ptr [ecx + 0x590]',
            0x530252: 'call 0x57b2b0',
            0x53025E: 'je 0x530373',
            0x53026A: 'call 0x53a3d0',
            0x530282: 'call 0x4d6650',
            0x4D6A2F: 'call 0x480650',
            0x4D6A67: 'mov dword ptr [edx + 0x508], eax',
            0x4D6A7E: 'mov dword ptr [edx + 0x504], ecx',
        },
    )


def report(c, scenes, trials, starts, hits, record, check):
    verify(c)
    host(record)
    s = scenes['續142']
    m, n = starts[8, 'M'], starts[4, 'M']
    totals = Counter()
    observed = {}
    for q in plans(hits):
        t = hits[q.key]
        x = play(s, trials['續142', q.order][q.press], t, q, starts, record if q in PICKS else None)
        out = check_bounds(s, q, m, n, x)
        k = x.keys
        past = int(s.at(q.again).before.clock.active)
        early = int(q.again < q.first)
        record(
            'deny-chain',
            *q,
            PICKS.get(q, ''),
            q.again,
            past,
            early,
            out,
            *x[:-1],
            k.state,
            k.backup,
            k.key,
            k.prev,
        )
        if q in PICKS:
            observed[q] = x
        totals['直接' if x.knock is None else '先封'] += 1
        totals['兩碼'] += bool(x.ok1)
    require(observed.keys() == PICKS.keys(), 'all examples in sweep')
    rows = []
    for q, name in PICKS.items():
        x = observed[q]
        rows.append(
            row(
                name,
                q.order,
                q.press,
                q.again,
                q.first,
                q.second,
                x.fire,
                display(x.knock),
                x.grant,
                display(x.ok1),
                x.ok3,
                text((x.keys.state, x.keys.backup)),
            )
        )
    document(
        'catch',
        '從 11:142 到鍵 7：兩次 D 和兩次 BlockOk',
        [
            [
                '## 3 的前面要先有什麼',
                '',
                '只接[第二下確有 4/3](deny-second.md)的續 142。第一下是 8/1。給兩筆都以 7 為首鍵，H+120/124 初零、節點 +296 初零，1007 已處理，階段 1、65C0=3。只算兩次 `A50180`，中間沒有其他改寫。',
                '* **1 → 3**：保留 1，立 +124、7 節點 +296。`A502F9/A50305` 比的是 +120 和節點 +296，**沒有再拿 +124 擋 3**。保留 3，+120 及 7 節點 +4 置 1，+296 清零，H+188 改 7。',
                '* **3 → 1**：先看 3 時節點還沒立，回 0；再看 1 才立。`deny-catch-host` 也獨立改兩個初值。倒序只比 H；不套到已看到首筆回覆才按第二下的例子。',
            ],
            [
                '## 換掉 8 的那一步',
                '',
                '以下都用正序；Game 也是先後各取一次。7 本機。M，1/16，抽與首選同前，無其他人取球、無碰撞、不換側。`deny-twin` 從首按到 4 的 BlockOk。取欄按**開播步**，出指 2 的 ShootOut，封指 8 的 BlockOut 真排球 2，授指 4 的 CatchIn 真給 7。末兩個 Ok 只記 v89 呼點。',
                *table('例', '先', '首按', '再按', '取 1', '取 3', '出', '封', '授', '8 Ok', '4 Ok', '末球:備'),
                *rows,
                '',
                '* 步 17 取 1 再按：剛換播 8，`4E8C94` 又把現號改成 4，+1744 仍 1，沒有換掉正在播的 8。「未回先按」則先改到 4，步 18 才被首筆覆寫回 8。只有第二筆 `50D694` 真正改播 4。',
                '* 步 25 取 3，消失的是原定這一步的 Out，**不是**取消 2 的離手。晚一步取，步 25 已排 2、球先成 2/3。再晚一步，8 的 Ok 也到。M 的 4 從取回當步數第 5 推 CatchIn，`530211` 看 3、查到 2、`53026A` 清鐘、`530282` 授球排 1；若已封過，就再清一次。第 6 推再問 `530144`，不再授球。',
                '* `deny-chain`：六個首按步次、相隔 1…3 步，第一筆給首按後 1…4 步，第二筆從晚於再按和第一筆的第一步試到第一筆後 10 步。',
                f'  共 {totals["直接"] + totals["先封"]} 組；{totals["直接"]} 組直接接、{totals["先封"]} 組先封再接，後者中 {totals["兩碼"]} 組兩個 Ok 都到。只在這段範圍內，最晚仍早於原到期步 39。**不是實測成功率**，也不是看到 Ok 就等於多得一次球。',
            ],
        ],
        check,
    )
