"""One local shooter's clock from PassIn. Explicitly order animation, D, 4E4270, two timers and B.v23."""

from itertools import product
from typing import NamedTuple

from assist_aim import TOKEN, pick, verdict
from assist_ball import Ball, boundary, clear
from assist_clock import Steps, checks, pushes, steps
from assist_extra import seconds, walk
from assist_pass import DT, X7, support
from assist_probe import display, document
from assist_records import Due, Out, Shot, due, game, release
from assist_shot import press
from assist_turn import change, hand
from assist_turn import pick as pivot
from client import instructions, require, row, single, table
from creation_ui import csv, witnesses
from jumper_ball import Clocks, advance
from jumper_expiry import labels
from jumper_release import Clock, notify, tick
from jumper_route import follow
from passing_dribble import Timers
from passing_dribble import tick as later
from passing_probe import hx
from passing_timing import LISTS
from pick_award import Possession
from steal_probe import number

TABLES = {
    'assist-series': 'case K list x7 receiveRaw shotRaw dt wait blend down13 inputStep C2200 C1780 S3609 B1360 at2 at1 shoot end due held label v88 Tstart Tfinish b2 body7070 clock',
    'assist-run': 'case step event before1272 pending key prev held flag C2200 C2204 C1780 C1824 S3609 at1007 C1737 C1738 C1828 C1724 probe expired launch mid1272 after1272 after1276 newHeld newFlag next2200 next1780',
    'assist-wait': 'K list x7 receiveRaw shotRaw blend wait short bonus mark at2 at1 heldD shoot end due heldDue label arg7030 Tstart Tfinish',
    'assist-last': 'list dt blend firstNo2200 firstNo1780 turn fake shoot end adds lastD before firstD after',
    'assist-full': 'K machine mark B1360 held length label tagVA v88 T peer v110 side clockVA seconds queueVA',
}


class Case(NamedTuple):
    wait: int = 1  # D step relative to PassIn=0, not the number of extra idle steps
    k: int = 1
    tag: str = 'M'
    x: float = 4.05
    receive: int = 16383
    raw: int = 5000
    dt: float = DT
    blend: bool = True
    down: bool = True


CASES = {
    '即投': Case(),
    '女表': Case(tag='F'),
    '未抽中': Case(receive=16384),
    '空三': Case(x=3.75),
    '空三無值': Case(x=3.75, receive=16384),
    '短窗後': Case(3),
    '一秒': Case(8),
    '一秒後': Case(9),
    '窗內': Case(18),
    '恰三': Case(19),
    '免過渡': Case(19, blend=False),
    '短步男': Case(38, dt=0.0625),
    '短步女': Case(38, tag='F', dt=0.0625),
    '投失': Case(raw=30000),
    '只假': Case(down=False),
    '二版': Case(k=2),
}


def start(value):
    require(value in (0, 1, 2), 'pass result')
    return Timers(value, 0, int(bool(value)), 0, 0, 0)


def timers(value, dt, count):
    t = start(value)
    for _ in range(count):
        t = later(t, False, dt)
    return t


def deadline(s, dt):
    """First closed short/long reads (successful receipt), first D delay losing the 6:19 window."""
    require(s.shoot is not None, 'no ShootOut')
    first, second = None, None
    n = boundary(dt)
    state = start(2)
    for i in range(1, n + 1):
        state = later(state, False, dt)
        if not state.flag and first is None:
            first = i
        if not state.bonus:
            second = i
            break
    require(first is not None and second is not None and n > s.shoot, 'boundaries in sample')
    return first, second, n - s.shoot


class Frame(NamedTuple):
    step: int
    events: tuple
    before: Ball
    timer: Timers
    mark: int
    copy: tuple
    clock: Clock
    probe: float | None
    out: Out | None
    result: Due | None
    mid: Ball
    after: Ball
    next: Timers


def finish(mode, shot, local, former, ball, mark):
    return due(mode, shot, local, ball.keys.key == 2, ball.keys.prev, former, ball.held, ball.flag, mark)


def tag(shot, ball, local=True):
    """Normally 1:19 here, no modifier and a non-air solution. P+32=0."""
    return labels(shot.value == shot.reference, 0, False, ball.flag, ball.held, local, ball.keys.key == 2)[0]


def simulate(case, mid, s, value, mark, token, duration):
    """`mid` starts just after PassIn and before this step's B pass. Stops at due or the paired end.

    No interrupting inputs. K=1/2 in Game, +1395 set, 6A24/6A78/6AA8 off, prev=1 not local.
    `s` uses first push after D as step 1. At both handoffs assume a valid lookup; use the last T only.
    """
    dt = single(case.dt)
    require(
        case.wait >= 1 and mid.keys == (2, 1, 4, 1, (1,)) and mid.held == 0 and mid.flag, 'after N=1, before B'
    )
    require(s.turn <= s.fake <= s.end and case.down == (s.shoot is not None), 'paired sequence')
    require(not case.down or s.fake < s.shoot <= s.end and duration is not None, 'terminal clip')
    shot = Shot(token, TOKEN)
    mode = game(case.k)
    t, b = start(value), mid
    clock = Clock(armed=False)
    current = 0
    dual = Clocks(1)
    for i in range(case.wait + 513):
        j = i - case.wait
        old = b
        events = []
        copy = []
        if not i:
            events.append('PassIn')
        if not j:
            require(b.keys.state == 1 and not b.keys.pending, 'D after B drain')
            events.append('D')
            current = mark
        if j == s.turn:
            events.append('33尾')
            clock = Clock()
            copy.append(t.bonus)
        if j == s.fake:
            events.append('FakeEnd')
            clock = Clock(armed=case.down)
            if case.down:
                copy.append(t.bonus)
        if j == s.other:
            events.append('SFakeEnd')
        out = None
        if j == s.shoot:
            events.append('ShootOut')
            require(clock.armed and clear(11, 1, b.held) is None, 'armed, flag retained')
            out = release(mode, shot, True, current, armed=clock.armed)
            b = b.shoot()
            dual = dual._replace(state=3)
            clock = notify(clock, duration)
        if j == s.end:
            events.append('1:19' if case.down else '1:6')
            if not case.down:
                clock = Clock(armed=False)
        clock, probe, expired = tick(clock, dt)
        result = None
        if expired:
            require(j >= s.end and old.keys.state == 3, '1:19 before same-step expiry')
            events.append('到期')
            result = finish(mode, shot, True, False, b, current)
            require(result.queue == 2 and result.tag == (tag(shot, b) == 19), 'independent label and queue')
            b = b.queue(result.queue)
        nxt = later(t, False, dt)
        after = b.advance(dt)
        dual = advance(dual, dt, b.keys.pending[0] if b.keys.pending else None)
        require((dual.state, dual.held) == (after.keys.state, after.held), 'clock and queue agree')
        yield Frame(i, tuple(events), old, t, current, tuple(copy), clock, probe, out, result, b, after, nxt)
        if expired or (not case.down and j == s.end):
            return
        b, t = after, nxt
    raise ValueError('no terminal event')


class Story(NamedTuple):
    case: Case
    event: int  # PassIn step, at this receiver, under assist-schedule's convention
    timing: Steps
    shot: Shot
    duration: float | None
    frames: tuple

    @property
    def d(self):
        return self.frames[self.case.wait]

    @property
    def out(self):
        return next((f.out for f in self.frames if f.out), None)

    @property
    def end(self):
        return self.frames[-1]

    @property
    def label(self):
        return tag(self.shot, self.end.before) if self.end.result else None

    @property
    def copies(self):
        return tuple(v for f in self.frames for v in f.copy)


def story(case, mid, timing, lane, foci, book, at, *, crosscheck=False):
    bonus = support(True, case.receive).value
    before = timers(bonus, case.dt, case.wait)
    _, mark, token = verdict(lane, before.bonus, case.raw)
    solution = None
    for no in (2, 1) if case.down else (2,):
        x = foci[case.tag, no].data.index
        solution = pick(book, x, lane, token, 0, 3).item
        require(not solution.air and solution.index == 0, 'same first nonair row')
    duration = single(solution.duration) if case.down else None
    a = Story(
        case,
        at,
        timing,
        Shot(token),
        duration,
        tuple(simulate(case, mid, timing, bonus, mark, token, duration)),
    )
    require(a.d.timer == before and a.d.before.held == case.wait * single(case.dt), 'D snapshot')
    if case.down:
        after = a.end.before
        require(a.out.launch and after.held == (case.wait + timing.shoot) * single(case.dt), 'last state 1')
        require(a.end.after == Ball(after.keys._replace(state=2, backup=3)), 'due drain')
        if crosscheck:
            for y, f in zip(checks(timing, case.dt, duration), a.frames[case.wait + 1 :], strict=True):
                require(
                    (y.after, y.probe, y.resets, y.expired) == (f.clock, f.probe, len(f.copy), bool(f.result)),
                    'two ways to count',
                )
    else:
        require(a.end.after.keys.state == 1 and not a.out and not a.end.result, 'no delayed score')
    return a


def paths(c, k, me, shot, held, mark):
    """1:19, +1395 given one on every machine, aux absent, not in 18, nonair."""
    require(me in (1, 2, 7), 'machine')
    b = Ball(Possession(2, 1, 3, 4), held, True)
    t = walk(c, k, shot, me == 2, me == 1, b, mark)
    r = t.result
    return (
        len(t.pcs),
        t.sub,
        hx(t.site),
        int(r.v88),
        csv(r.stores),
        hx(r.peer),
        hx(r.v110),
        int(0x4E4BB1 in t.pcs),
        hx(t.clock),
        t.seconds,
        hx(t.pcs[-1]),
    )


def verify(c, block):
    require(press(True, True, True) == (True, False, 22, 2) and pivot(3.75, 8, 0, 0, 0).no == 2, 'D to 2')
    require(
        change(block.mapping, 2, True, True).no == 1 and not change(block.mapping, 2, True, False).no,
        'two fake exits',
    )
    paired = tuple(follow(c.asm(0x4E6EB0), 0x4E6EB0, 0x4E899E, {0x4E708A, 0x4E7B37}))
    require({0x4E7CB2, 0x4E7CCD, 0x4E7CD5} <= {p for p, *_ in paired}, 'paired no direction')
    # If the positive-token comparison fails, skip both +1738 questions in the K=1 end path.
    ((_, match),) = [(fn, seq) for fn, seq in hand(c, 1, True, 1) if fn == 0x4E6EB0]
    take = {p for p, op, arg, to in match if op.startswith('j') and op != 'jmp' and int(arg, 0) == to}
    miss = tuple(follow(c.asm(0x4E6EB0), 0x4E6EB0, 0x4E899E, (take - {0x4E823C, 0x4E82B5}) | {0x4E81FD}))
    require(
        [p for p, op, *_ in miss if op == 'call'] == [p for p, op, *_ in match if op == 'call'],
        'miss returns 1:19 too',
    )
    instructions(
        c,
        {
            0x4D675B: 'cmp dword ptr [ecx + 0x80], 1',
            0x4D676E: 'cmp dword ptr [edx + 0x5a4], 3',
            0x4D67F0: 'mov ecx, dword ptr [eax + 0x1298]',
            0x4D67FC: 'cmp dword ptr [ebp - 0x2050], 0',
            0x4D6803: 'jne 0x4d68f4',
            0x4D684D: 'mov byte ptr [edx + 0x53e], 0',
            0x4D6A2F: 'call 0x480650',
            0x4D6A40: 'cmp dword ptr [ecx + 0x80], 9',
            0x4D6A67: 'mov dword ptr [edx + 0x508], eax',
            0x4D6A7E: 'mov dword ptr [edx + 0x504], ecx',
            0x485273: 'call 0xb40ec0',
            0x48541B: 'call 0x4ccee0',
            0x4854AD: 'call 0x4ccee0',
            0x4859C3: 'call 0x4e4270',
            0x485BA3: 'fstp dword ptr [edx + 0x720]',
            0x485BC0: 'jne 0x485bfb',
            0x485BD6: 'mov dword ptr [edx + 0x6f4], 0',
            0x485FAB: 'fstp dword ptr [eax + 0x89c]',
            0x485FC8: 'jne 0x485fe5',
            0x485FDE: 'mov byte ptr [eax + 0x898], 0',
            0xA16869: 'call eax',
            0xA16A70: 'call eax',
            0xA16EEA: 'call eax',
            0x4E7B08: 'call 0x53ec60',
            0x4E7B2A: 'mov edx, dword ptr [eax + 0x14c]',
            0x4E7B30: 'call edx',
            0x4E7B37: 'je 0x4e7ca8',
            0x4E7CA8: 'push 6',
            0x4E7CAA: 'push 1',
            0x4E7CB2: 'call 0x52cf00',
            0x4E7CB7: 'push 1',
            0x4E7CC7: 'mov edx, dword ptr [eax + 0x18c]',
            0x4E7CCD: 'call edx',
            0x4E7CD5: 'call 0x53a3d0',
            0x4E7CDA: 'jmp 0x4e898e',
            0x4E81F1: 'mov eax, dword ptr [eax + 0x550]',
            0x4E81F7: 'cmp eax, dword ptr [edx + 0x560]',
            0x4E81FD: 'jne 0x4e84ed',
            0x4E8509: 'cmp ecx, 1',
            0x4E850C: 'je 0x4e854c',
            0x4E854C: 'jmp 0x4e8713',
            0x4E8732: 'je 0x4e87cc',
            0x4E8971: 'call 0x52cf00',
            0x4E439B: 'je 0x4e43c7',
            0x4E43E5: 'cmp eax, dword ptr [edx + 0x560]',
            0x4E43EB: 'jne 0x4e568c',
            0x4E4434: 'jne 0x4e464b',
            0x4E4446: 'call 0x49b2a0',
            0x4E46AB: 'call 0x53e870',
            0x4E4774: 'push 0xf',
            0x4E477E: 'call 0x49b2a0',
            0x4E487B: 'push 0xe',
            0x4E4885: 'call 0x49b2a0',
            0x4E4A91: 'mov byte ptr [ebp - 0x2041], 0',
            0x4E4B38: 'je 0x4e4b5c',
            0x4E4BB1: 'call 0x5d8dd0',
            0x4E5130: 'je 0x4e53ae',
            0x4E53CF: 'je 0x4e550b',
            0x4E5511: 'movzx edx, byte ptr [ecx + 0x573]',
            0x4E553D: 'je 0x4e5586',
            0x4E560B: 'call edx',
            0x4E5613: 'cmp dword ptr [eax + 0x5dc], 0x12',
            0x4E565C: 'mov edx, dword ptr [ecx + 0x1298]',
            0x4E5668: 'cmp dword ptr [ebp - 0x4348], 2',
            0x4E566F: 'jne 0x4e567d',
            0x4E5671: 'mov dword ptr [0x1188620], 0x18',
            0x4E567D: 'mov dword ptr [0x1188620], 0x14',
            0x4E56D3: 'call 0x49b2a0',
            0x4E57BC: 'call 0xa37650',
            0x4E58BF: 'call eax',
            0x4E593C: 'call eax',
            0x4E5944: 'cmp dword ptr [ecx + 0x5dc], 0x12',
            0x4E598D: 'mov edx, dword ptr [ecx + 0x1298]',
            0x4E5999: 'cmp dword ptr [ebp - 0x4378], 2',
            0x4E59A0: 'jne 0x4e59ae',
            0x4E59A2: 'mov dword ptr [0x1188620], 0x18',
            0x4E59AE: 'mov dword ptr [0x1188620], 0x14',
            0x4E59B8: 'push 2',
            0x4E59C6: 'call 0x480650',
        },
    )
    witnesses(
        c,
        {
            165905: '4E4270',
            165949: '1780',
            166043: '2204',
            201989: '1444',
            201993: '4760',
            201997: '1342',
            208101: '= 24',
            208103: '= 20',
            208317: '= 24',
            208319: '= 20',
            208322: '480650',
            208553: '53E870',
            209460: '1, 6',
            209461: '396',
            209462: '53A3D0',
            209477: '1360',
            246676: '== 11',
            246677: '== 1',
        },
    )


def detail(record, name, a):
    x = a.case
    d = a.d
    at = a.end
    s = a.timing
    end = at.result
    out = a.out
    copy = a.copies
    finish = at.step - x.wait if end else None
    held = at.before.held if end else None
    start = csv(out.stores) if out else ''
    stop = csv(end.stores) if end else ''
    record(
        'assist-series',
        name,
        x.k,
        x.tag,
        x.x,
        x.receive,
        x.raw,
        number(x.dt),
        x.wait,
        int(x.blend),
        int(x.down),
        a.event + x.wait,
        d.timer.flag,
        d.timer.bonus,
        d.mark,
        a.shot.value,
        copy[0],
        copy[1] if x.down else None,
        s.shoot,
        s.end,
        finish,
        held,
        a.label,
        end.arg if end else None,
        start,
        stop,
        end.points if end else None,
        csv(end.body) if end else '',
        seconds(x.k) if end else None,
    )
    for f in a.frames:
        b, t, clock = f.before, f.timer, f.clock
        record(
            'assist-run',
            name,
            f.step,
            csv(f.events),
            b.keys.state,
            csv(f.mid.keys.pending),
            b.keys.key,
            b.keys.prev,
            b.held,
            int(b.flag),
            t.flag,
            number(t.short),
            t.bonus,
            number(t.elapsed),
            f.mark,
            csv(f.copy),
            int(clock.armed),
            int(clock.active),
            number(clock.elapsed),
            number(clock.limit),
            number(f.probe),
            int(bool(f.result)),
            int(bool(f.out)),
            f.mid.keys.state,
            f.after.keys.state,
            f.after.keys.backup,
            f.after.held,
            int(f.after.flag),
            f.next.flag,
            f.next.bonus,
        )
    return row(
        name,
        x.wait,
        d.timer.flag,
        d.timer.bonus,
        d.mark,
        csv(copy),
        display(s.shoot),
        display(finish),
        display(held),
        display(a.label),
        display(end.arg if end else None),
        start or '—',
        stop or '—',
    )


def report(c, block, clips, plans, layouts, foci, book, record, check):
    verify(c, block)
    for k, me, mark, value, held in product((1, 2), (1, 2, 7), range(4), (TOKEN, 0), (2.875, 3)):
        record('assist-full', k, me, mark, value, held, *paths(c, k, me, Shot(value), held, mark))
    caps = table('表', 'dt', '過渡', '短窗關', '長窗關', '轉', '假', '出', '尾', '最後 W', '秒', '下一 W', '秒')
    motion = {}
    for h, dt, blend in product(LISTS, (DT, 0.1, 0.0625, 1 / 60, 0.01), range(2)):
        s = steps(tuple(pushes(clips[h], dt, blend=blend)))
        motion[h, dt, blend, True] = s
        short, long, first = deadline(s, dt)
        total = first + s.shoot
        before = (total - 1) * single(dt)
        after = total * single(dt)
        require(before < 3 <= after, 'hold boundary')
        vals = h, number(dt), blend, short, long, s.turn, s.fake, s.shoot, s.end
        edge = first - 1, before, first, after
        record('assist-last', *vals, total, *edge)
        if blend or dt == DT:
            caps.append(row(*vals, *edge))
    motion['M', DT, True, False] = steps(tuple(pushes(clips['M'], DT, held=False)))

    def make(x, crosscheck=False):
        s, seq = plans['M', x.tag, '讀回', x.dt]
        require(s.capture + x.wait >= s.earliest, 'first standing D')
        return story(
            x,
            seq[s.capture].mid,
            motion[x.tag, x.dt, x.blend, x.down],
            layouts[x.k, x.x],
            foci,
            book,
            s.capture,
            crosscheck=crosscheck,
        )

    rows = table('例', 'W', '短', '長', '格', '兩問', '出', '到', '秒', '6:', '前鍵', '離手 T+', '到期 T+')
    stories = {}
    for name, x in CASES.items():
        a = make(x, True)
        stories[name] = a
        rows.append(detail(record, name, a))
    for k, h, x, r, raw, m, w in product(
        (1, 2), LISTS, X7, (16383, 16384), (5000, 30000), range(2), range(1, 25)
    ):
        a = make(Case(w, k, h, x, r, raw, blend=bool(m)))
        d, e = a.d, a.end
        require(e.result.v88 == (raw == 5000 and w < 19 + int(not m)), 'last W dt=.125')
        record(
            'assist-wait',
            k,
            h,
            x,
            r,
            raw,
            m,
            w,
            d.timer.flag,
            d.timer.bonus,
            d.mark,
            *a.copies,
            d.before.held,
            a.timing.shoot,
            a.timing.end,
            e.step - w,
            e.before.held,
            a.label,
            e.result.arg,
            csv(a.out.stores),
            csv(e.result.stores),
        )
    document(
        'series',
        '按 D 還差五步：2.375 秒按下，為什麼不交前鍵？',
        [
            [
                '## 把各次讀值放回各自的步',
                '',
                '取[傳接表](assist-pass.md)的傳 M、接者端「讀回」、dt=.125。自己的 `PassIn` 那一步重新叫 **0**，W 是哪一步按 D。這裡 W **不是按鍵**。第一次 `B.v23` 在 0 的末尾，故 W=1 按下前，B+1320 已有 .125。',
                '',
                '* `485273` 推動作、片尾、回呼；`48541B / 4854AD` 才可能讀 D。`4859C3` 比出手鐘，再往後才加 +1824 和 +2204。整批角色後 `A16EEA` 更新球。`4D6650` 內 `4D684D` 清 B+1342 另限 K=0 等，這裡只給 K=1/2、讀 D 時非零。',
                '* W=3 已看不到 +2200，W=8 在 +1824 恰 1 時仍看得到 +1780=2。這次後段才清，**兩次** `1007` 都讀 0。`4C3B38` 寫下的 [S+3609](assist-kind.md) 卻仍是 2。W=9 才連按鍵讀的 +1780 也是 0。',
                '* 欄短、長、格是按鍵時的 +2200、+1780 和這次寫入的 S+3609，兩問是 v28 讀的 +1780。出、到是**相對按 D**的步（TSV 的 end 同樣從 D 起算）；秒是到期時球的持球秒。6: 是 `49B2A0` 子碼。前鍵只列問 v88 時的實參。',
                *rows,
            ],
            [
                '## 同一個 19，三種意思',
                '',
                '1. `11:1` 片尾無方向 → `1:19`。`4E81FD` 在 K=1 投失可略兩問 +1738，仍走 `4E8971`。「只假」則是 `11:2` 片尾另讀 v83 假，`4E7CA8` 交 `1:6`、v99(1)、清鐘，**沒有離手或到期**。',
                '2. 相等、+1344 非零且秒 <3，才排 `6:19`。在本文 1:19、無輔助物件時，超窗走 `6:14`；不等、非 air 是 `6:17`。這個 19 和站姿號沒有換算關係。',
                '3. W=19 按下前僅 **2.375**。按鍵本步到離手前一步還有五次球更新，最後 **3.0**，不再交 1；若免過渡只加四次，又變 **2.875**。直寫 3 之後不再加，排 2 才會清；不能把飛行秒再加進去。',
                '',
                '主例 K=1，F=0，6AEC 開、有 T，計次沿用 [Game v1](play-modes.md)；+1395=1、+2024=0、+1736=0，6A24/6A78/6AA8 關。接球給 16383，按鍵給 5000，兩次重測旗都關、[兩個解](assist-aim.md)各取第一筆。另換版、換表、X=3.75、接球 16384、出手 30000 或不換 11:1，見 `assist-series` 輸入。',
                '',
                '`assist-run` 從已排 1、還沒推球的那一步列起；pending 是角色後、到期排 2 也含。C+1828 是 `4859C3` 後，probe 是清鐘前。`assist-full` 另從 `4E4392` 走到 `4E59C6` 核兩臂，+1395 都給 1，K=1 固定偶、餘 4 非零。**1188620** 寫 20，K=2 寫 24。這不是加進球鐘的秒數。',
            ],
            [
                '## 最後哪一步還算',
                '',
                '沒有介入或卡掉推進時，判斷的是完成 **W + 出** 次狀態 1 更新的 double。下表的「關」是按鍵前已失效的首步，給接球測試過。「轉、假、出、尾」從按 D 數。「最後」只看本機、正值相等、+1344=1、現鍵符、種類 1。取能按 D 的 W，並非所有位置都能等這麼久。',
                *caps,
                '',
                'dt=1/16，W=38：M 已出，F 還差一步。dt=.01，300 次仍小於 3；`assist-last` 另核精度與過渡。`assist-wait` 固定 .125，W=1…24。[其他端](assist-sides.md)不由這裡的 W 倒算。',
            ],
        ],
        check,
    )
    return stories
