"""One standstill 11:1. Play the two C timelines, then consume the ball jobs exactly once per step."""

from typing import NamedTuple

import block_draw as draws
from block_apply import Change, receive
from block_ball import Pass, Velocity, expiry, knock, step
from block_host import Host, Reply, accept
from block_notices import effect, event, fields, finish, initial, stats
from block_prior import Snapshot, test, text
from block_probe import CATCH, SHORT, document
from block_range import band, gate, place
from block_relay import quantize, shift
from block_second import Follow, attempt, entrance
from block_start import TOKEN
from block_vector import Shot, proposal
from board_context import Candidate
from board_input import Keys, consume, cycle
from board_live import STAND
from board_relay import NEGATIVE
from client import instructions, require, row, single, table
from creation_ui import csv, witnesses
from jumper_ball import DT, Clocks
from jumper_curve import show
from jumper_expiry import Decision, decide
from jumper_pool import lookup
from jumper_release import Clock, notify, tick
from opening_probe import string
from passing_probe import hx, indexed
from pick_notices import sweep
from steal_clips import candidates
from steal_event import State, apply
from steal_probe import number
from step_probe import reals

TABLES = {
    'block-react': 'group no list Cva name clip frames rate events end',
    'block-orders': 'case order press t tag swap short rNear near rHeight height C2180 no value again rAgain U21 cause sent next first second hostReplies H188 H101 phase65C0 mark',
    'block-replies': 'case n send due no value reply H120 H124 N296 N4 H188 flag65C0 turnVA write356 before C1744 C1844 playVA J20 C2write1744 tookVectors B1360',
    'block-round': 'case step v14 U C2events C2pair C2value C1737 C1738 C1828 Cprobe expire C7clip push C7events C7pair C7value C1844 site7034 B1360 B1339 B1341 B1345',
    'block-possession': 'case step before roles B1284 B1288 mid1272 mid1276 pending causes B1272 B1276 B1280 B1312 B1320 fromVA writer B1072 B1144 source B1212 contacts',
    'block-chain': 'case release blockIn blockOut catchIn clearVA queue2 grantVA award sent7034 end2 end7 expiry final2 final7 roles B1284 B1288 B1272 B1276',
}


class Case(NamedTuple):
    name: str
    first: int = 3  # v14 visits, absolute step numbers
    second: int | None = None  # None means no second down
    tag: str = 'M'  # shooter's list always M
    swap: bool = True  # 68A8, not a side change
    short: bool = False
    near: int = 0
    height: int = 0
    add: int = 0
    follow: int = 0
    seven: bool = False  # 7 updates before 2 throughout this example
    candidate: int = 8
    initial_time: float = 0.0

    @property
    def press(self):
        return 2 + int(self.seven)

    @property
    def order(self):
        return (7, 2) if self.seven else (2, 7)


CASES = (
    Case('封八'),
    Case('封八關', swap=False),
    Case('封八短', short=True),
    Case('封八F', tag='F'),
    Case('改九', height=32767),
    Case('原九', candidate=9),
    Case('初敗', near=32767),
    Case('連按', second=4),
    Case('連按F', second=4, tag='F'),
    Case('改九再按', height=32767, second=4),
    Case('初敗再按', near=32767, second=4),
    Case('仍為零', near=32767, swap=False, second=4),
    Case('另給負一', second=4, add=-1, follow=32767),
    Case('保有半秒', second=4, initial_time=0.5),
    Case('未回先按', 4, 5),
    Case('換段前', 3, 6),
    Case('換段後', 3, 7),
    Case('到期封', 8),
    Case('先封', 8, seven=True),
    Case('隔步封', 9),
    Case('到期接', 8, 9),
    Case('先接', 8, 9, seven=True),
    Case('隔步接', 9, 10),
)


class Data(NamedTuple):
    route: object
    shooters: dict
    clips: object
    pool: dict
    targets: dict
    keys: dict
    reaction: tuple


class Order(NamedTuple):
    send: int
    due: int
    no: int
    value: int
    answer: Reply


class Arrival(NamedTuple):
    message: Order
    pair: tuple
    value: int
    elapsed: float
    change: Change


class Trial(NamedTuple):
    time: float
    near: float
    height: float
    shot: Shot
    special: bool


class Frame(NamedTuple):
    step: int
    arrival: Arrival | None
    batch: tuple
    enemy: tuple  # C2 after both characters
    shooter_value: int
    clock: Clock
    events: tuple
    probe: float | None
    expired: Decision | None  # what *local 2* would read here
    clear: int | None
    grant: int | None
    clip: int | None  # C7, before advancing the slot. None if not a block clip.
    push: int | None
    notices: tuple
    pair: tuple
    value: int
    elapsed: float
    sent: int | None
    b1360: int
    b1339: bool
    b1341: bool
    b1345: bool
    before: int
    mid: State
    writes: tuple
    after: Pass


class Run(NamedTuple):
    case: Case
    trial: Trial
    again: Follow | None
    messages: tuple
    turns: tuple

    def frame(self, n):
        require(1 <= n <= len(self.turns), 'step numbering')
        return self.turns[n - 1]

    def when(self, atom):
        return next((s.step for s in self.turns if atom in s.notices), None)

    @property
    def last(self):
        return self.turns[-1]

    @property
    def jobs(self):
        return tuple(s for s in self.turns if s.writes)

    @property
    def expired(self):
        return next((s for s in self.turns if s.expired), None)


def select(data, case, at):
    """One candidate from [8,9,10]. In these tests no extra skills or rotation."""
    route = data.route
    who = test(at, route.classes)
    require(
        who.target == SHORT
        and who.key == 2
        and who.gate.clear
        and gate(place(), band(1), at.t).draw == 0x4F9296,
        '11:1 near attempt',
    )
    n = case.candidate
    require(n in draws.pool(), 'base pool')
    near = draws.rate(False, draws.Stats(c2180=case.add)).final
    h = draws.weight()
    x = proposal(
        data.shooters,
        data.clips,
        data.pool,
        data.targets,
        data.keys,
        n,
        tag=case.tag,
        t=at.t,
        passed=draws.roll(near, case.near).passed,
        second=draws.roll(h, case.height).passed,
        swap=case.swap,
    )
    return Trial(at.t, near, h, x[0], x[-1].set1339)


def send(messages, j, when, no, value):
    """A supplied visit to A50180 for each send, in order, no other changes to these fields."""
    require(when > j and (not messages or when > messages[-1].due), 'distinct future arrivals')
    h = messages[-1].answer.after if messages else Host()
    reply = accept(h, 7, value, code=no)
    require(reply.value is not None, 'node 7')
    return Order(j, when, no, value, reply)


def play(data, case, count=20):
    """Prescribe v14 arrivals, U edges and a fixed list order. No other writes to the inspected fields.

    Coordinates at the D poll are inputs, not integrated poses. Exclude old-slot callbacks, other
    players and D/V overwrites of the solution. Time starts when C2 first advances the 11:1 slot.
    """
    require(case.first > case.press and count >= case.first, 'first delivery')
    item = lookup(data.pool, 13, True, 0)
    anchor = data.targets[1, 'M'].anchor
    actors = initial(1)
    clocks = Clocks(1, case.initial_time)
    source = Velocity()
    u = Keys()
    enemy = (11, 1)
    clock = Clock()
    c2value = 0
    actions = iter(sweep(data.shooters[1, 'M'])[1])
    steps = None
    pair = STAND
    value = backup = 0
    elapsed = 0.0
    clip = push = None
    b1360 = TOKEN
    special = marked = live = False
    outcomes = []
    messages = []
    again = trial = wire = None
    for j in range(1, count + 1):
        before = actors.ball.state
        arrival = None
        # v14: in these examples at most one 1008 is present. No switch by a later proposal alone.
        message = next((x for x in messages if x.due == j), None)
        if message:
            n = message.no
            r = receive(n, message.answer.value, b1360=b1360, backup=backup, swap=case.swap)
            arrival = Arrival(message, pair, value, elapsed, r)
            b1360, backup = r.b1360, r.backup
            marked |= r.set1341
            special |= r.set1339
            if r.other is not None:
                c2value = r.other
            pair, value, elapsed = (19, n), r.me, 0.0
            clip, push = n, 0
            steps = iter(sweep(data.clips.logic[clip, case.tag])[1])
        # U notification precedes C.v62. 21 can change the logical pair before the old clip advances.
        edge = '+' if j == case.press else ('-+' if case.second else '-') if j == case.press + 1 else ''
        batch = cycle(u, DT, edge)
        u = batch.keys
        if 21 in batch.deliver:
            require(entrance(21, pair[0], role=actors.roles[4])[0] == CATCH and case.second, '21 with S7')
            again = attempt(
                data.route, 21, pair[1], value, elapsed, enemy, draw=(case.follow, False), add=case.add
            )
            if again.clear:
                elapsed = 0.0
            if again.site:
                pair = 19, again.code
                messages.append(send(messages, j, case.second, again.code, again.value))
        # Character pass. Only 11:1 and its possible 35:1 replacement for C2; 19 for C7.
        probe = expired = clear = grant = recorded = None
        writes = []
        for k in case.order:
            if k == 2:
                e2 = next(actions, None)
                names = e2.notices if e2 else ()
                if 'ShootOut' in names:
                    require(enemy == (11, 1) and clock.armed, 'start shot')
                    clock = notify(clock, item.duration)
                    live = True
                    actors = actors._replace(ball=actors.ball._replace(state=3), roles=(2, 2, 2, 3, 3, 3))
                if 'AnimEnd' in names:
                    if enemy == (11, 1):
                        c2value = 0
                    else:
                        require(enemy == (35, 1), 'after reaction')
                    enemy = STAND
                clock, probe, passed = tick(clock, DT)
                if passed:
                    require(enemy == STAND and actors.ball.key == 2, 'ordinary expiry')
                    expired = decide(b1360, TOKEN)
                    actors = apply(actors, 2, expired.request)
                    source = expiry(item)
                    writes.append('到期')
                continue
            playing = clip
            if steps is not None:
                push += 1
                notices = next(steps).notices
            else:
                notices = ()
            index = push
            for atom in notices:
                if atom == 'AnimEnd':
                    require(pair[0] == 19, '19 end')
                    g, n, _, _, reset = finish(pair[1], value)
                    require(reset, 'non-6 ending')
                    pair = (g, n)
                    value = backup = 0
                    elapsed = 0.0
                    clip = push = steps = None
                    continue
                e = event(pair, atom, value)
                require(not e.retry and e.mine is None and e.other is None, 'only ordinary 0/1/3')
                pc, logs = stats(atom, value, True, 1, 0)
                if logs:
                    recorded = pc
                if e.clear:
                    clock = Clock(False)
                    clear = e.clear
                if e.plays:
                    (enemy,) = e.plays
                    require(enemy == (35, 1), 'ordinary reaction')
                    actions = iter(data.reaction)
                if e.queue:
                    actors = effect(actors, e)
                    if e.queue == 2:
                        source = knock(wire)
                        writes.append('封阻')
                    else:
                        grant = e.issue
                        writes.append('截球')
            if u.first:
                require(j == case.press and not messages and pair == STAND, 'one initial D')
                at = Snapshot(
                    j,
                    Candidate(2, *enemy, clock.armed),
                    clock.active,
                    clock.elapsed,
                    None,
                    actors.ball.state,
                    pair,
                    notices,
                )
                trial = select(data, case, at)
                shot = trial.shot
                wire = quantize(shot, case.short)
                pair = (19, pair[1])
                value = shot.value
                special |= trial.special
                marked |= bool(value)
                messages.append(send(messages, j, case.first, shot.code, value))
                u = consume(u)
            if pair[0] == 19:
                elapsed = single(elapsed + DT)
        mid = actors
        require(tuple(1 if x == '截球' else 2 for x in writes) == mid.ball.pending, 'FIFO')
        after = step(mid.ball, clocks._replace(state=mid.ball.state), source, item, anchor)
        if 1 in mid.ball.pending:
            live = False
        clocks = after.time
        actors = actors._replace(ball=after.ball)
        outcomes.append(
            Frame(
                j,
                arrival,
                batch.deliver,
                enemy,
                c2value,
                clock,
                names,
                probe,
                expired,
                clear,
                grant,
                playing,
                index,
                notices,
                pair,
                value,
                elapsed,
                recorded,
                b1360,
                special,
                marked,
                live,
                before,
                mid,
                tuple(writes),
                after,
            )
        )
    return Run(case, trial, again, tuple(messages), tuple(outcomes))


def verify(c, idx, motions, record):
    require(
        indexed(c, 0x486334, 18, 0x4863C4) == 0x485629
        and indexed(c, 0x539E94, 34, 0x539EDC) == 0x535063
        and indexed(c, 0x539F14, 17, 0x539F1C) == 0x535762,
        'C19,35 and 1:19',
    )
    instructions(
        c,
        {
            0xA16869: 'call eax',
            0xA1689F: 'call eax',
            0xA16A30: 'call 0x57b3c0',
            0xA16A41: 'call 0x57b3e0',
            0xA16A70: 'call eax',
            0xA16D29: 'jmp 0xa16a3a',
            0xA16EEA: 'call eax',
            0x485273: 'call 0xb40ec0',
            0x48541B: 'call 0x4ccee0',
            0x485636: 'call 0x50da60',
            0x485648: 'call 0x4870e0',
            0x4859C3: 'call 0x4e4270',
            0x4C7017: 'call 0x4f80f0',
            0x4F81B6: 'mov dword ptr [eax + 0x5dc], 0x13',
            0x4F81F3: 'mov dword ptr [edx + 0x590], ecx',
            0x4F92A8: 'mov dword ptr [ecx + 0x6d0], 1',
            0x4FC516: 'mov byte ptr [eax + 0x53d], 1',
            0x4FC5DB: 'call eax',
            0x4E8C94: 'call 0x52cf00',
            0x4E8E19: 'call eax',
            0x4E8F72: 'call eax',
            0x4E90DB: 'fstp dword ptr [ecx + 0x734]',
            0x50D30B: 'fstp dword ptr [edx + 0x734]',
            0x50D319: 'call 0x49da90',
            0x50D63B: 'fstp dword ptr [ecx + 0x734]',
            0x50D694: 'call 0x49da90',
            0x50DA46: 'call 0x49da90',
            0x50DAB2: 'call 0xb3ae20',
            0x50DACD: 'fstp dword ptr [edx + 0x734]',
            0x50DE0B: 'call 0x52cf00',
            0x50DE26: 'call eax',
            0x50DE2E: 'call 0x53a3d0',
            0x50DE4E: 'call 0x480650',
            0x50E22A: 'fstp dword ptr [ecx + 0x734]',
            0x50E233: 'mov dword ptr [edx + 0x6d0], 0',
            0x50E240: 'mov dword ptr [eax + 0x894], 0',
            0x4E2FDB: 'mov byte ptr [ecx + 0x53b], 0',
            0x4E3014: 'mov byte ptr [ecx + 0x543], 0',
            0x4E6A8C: 'call 0x53a290',
            0x4E6AA4: 'mov dword ptr [edx + 0x5a4], 2',
            0x4E8994: 'mov dword ptr [ecx + 0x6d0], 0',
            0x4E42D8: 'je 0x4e5e8d',
            0x4E42F3: 'fstp dword ptr [ecx + 0x724]',
            0x4E4318: 'jp 0x4e5c8a',
            0x4E4324: 'mov byte ptr [ecx + 0x6ca], 0',
            0x4E4369: 'mov byte ptr [ecx + 0x539], 1',
            0x4E43E5: 'cmp eax, dword ptr [edx + 0x560]',
            0x4E4E20: 'call 0xa37650',
            0x4E57BC: 'call 0xa37650',
            0x4E59C6: 'call 0x480650',
            0x4E5ECE: 'fstp dword ptr [ecx + 0x724]',
        },
    )
    instructions(
        c,
        {
            0x443E3C: 'call 0x4459c0',
            0x49BB52: 'push 0',
            0x49BB55: 'fld dword ptr [0x1079ee4]',
            0x49BB5F: 'fld1',
            0x49BB93: 'call edx',
            0x49BB95: 'cmp dword ptr [ebp + 8], 1',
            0x49BBAB: 'call 0x5493e0',
            0x535063: 'push 0',
            0x535072: 'call 0x43e550',
            0x5350BE: 'push 0',
            0x5350C1: 'fld dword ptr [0x1079ee4]',
            0x5350CB: 'fld1',
            0x5350E6: 'push 0',
            0x5350F6: 'mov edx, dword ptr [eax + 0x2c]',
            0x5350F9: 'call edx',
            0x535670: 'sub ecx, 2',
            0x535693: 'jmp dword ptr [eax*4 + 0x539f14]',
            0x535762: 'jmp 0x539e73',
            0x52F6FE: 'call 0x4dc080',
            0x4DC09C: 'mov eax, dword ptr [edx + 0x14c]',
            0x4DC106: 'push 0x13',
            0x4DC108: 'push 1',
            0x4DC10D: 'call 0x52cf00',
            0x4DC11C: 'mov eax, dword ptr [edx + 0x18c]',
            0x4DC122: 'call eax',
        },
    )
    reals(c, {0x49BB55: 0.1, 0x5350C1: 0.1})
    witnesses(
        c,
        {
            174582: 'ORD, _DWORD, _DWORD, _DWORD, _DWORD))(*(_DWORD *)this + 312))(',
            174586: '1.0,',
            174587: '0.1f,',
            174589: 'if ( a2 != 1 && sub_5813C0(v8, (int)this) )',
            204369: 'sub_52CF00((int)this, 1, 19);',
            224703: 'sub_52CF00(*(_DWORD *)(v20 + 40), 35, 1);',
            224704: 't))(**(_DWORD **)(v20 + 40) + 396))(*(_DWORD *)(v20 + 40), 1);',
            224706: 'sub_53A3D0(*(_DWORD *)(v20 + 40));',
            224708: 'sub_480650(*(int **)(this + 1488), 2);',
            216494: '*(_DWORD *)(this + 1500) = 19;',
            216497: '*(_DWORD *)(this + 1424) = *(_DWORD *)a2;',
            217788: '*(_BYTE *)(*(_DWORD *)(this + 1488) + 1341) = 1;',
            209823: 'sub_52CF00(this, 19, 4);',
            207387: '*(_BYTE *)(*(_DWORD *)(this + 1488) + 1339) = 0;',
            207396: '*(_BYTE *)(this + 2024) = 0;',
            208931: '*(_DWORD *)(this + 1444) = 2;',
            207991: 'v61[457] = v61[457] + a2;',
            207992: 'if ( v61[431] >= (double)v61[457] )',
            208040: '*((_BYTE *)v61 + 1738) = 0;',
            208052: '+ 372) + 1360) != *(_DWORD *)(*((_DWORD *)v61 + 372) + 1376) )',
            209609: 'sub_52CF00((int)this, 1, 19);',
        },
    )
    (m,) = motions[35, 1]
    require(m.va == 0x443E3C and m.name == string(c, m.va - 8) == 'N_SHOOT_AFTER_1', 'react 35:1')
    for tag in 'MF':
        (q,), chosen = candidates(idx, tag, m.name)
        require(q is chosen and not q.events and q.frames == 41, 'no notices before end')
        ticks = sweep(q)[1]
        record(
            'block-react',
            35,
            1,
            tag,
            hx(m.va),
            m.name,
            q.key,
            q.frames,
            number(q.rate),
            len(q.events),
            len(ticks),
        )
        if tag == 'M':
            reaction = ticks
    return reaction


def emit(r, record):
    q, t, again = r.case, r.trial, r.again
    s = t.shot
    h = r.messages[-1].answer.after
    record(
        'block-orders',
        q.name,
        csv(q.order),
        q.press,
        number(t.time),
        q.tag,
        int(q.swap),
        int(q.short),
        q.near,
        number(t.near),
        q.height,
        number(t.height),
        q.add,
        s.code,
        s.value,
        int(bool(again)),
        q.follow if again and again.value in (3, 5) else None,
        q.press + 1 if again else None,
        again.cause if again else None,
        again.value if again else None,
        again.code if again else None,
        q.first,
        q.second if again and again.site else None,
        csv(o.answer.value for o in r.messages),
        h.key,
        h.h101,
        h.flag,
        h.node(7).mark,
    )
    i = 0
    for f in r.turns:
        recv = None
        if f.arrival:
            m, old, v, time, arm = f.arrival
            i += 1
            h = m.answer.after
            recv = m.answer.value
            via, changed, goal = shift(7, recv)
            require(goal == NEGATIVE, 'same side throughout')
            record(
                'block-replies',
                q.name,
                i,
                m.send,
                m.due,
                m.no,
                m.value,
                recv,
                h.h120,
                h.h124,
                h.node(7).mark,
                h.node(7).credit,
                h.key,
                h.flag,
                hx(via),
                int(changed),
                text(old),
                v,
                number(time),
                hx(arm.start),
                arm.history,
                arm.other,
                int(arm.vectors),
                arm.b1360,
            )
        a = f.clock
        record(
            'block-round',
            q.name,
            f.step,
            recv,
            csv(f.batch),
            csv(f.events),
            text(f.enemy),
            f.shooter_value,
            int(a.armed),
            int(a.active),
            number(a.elapsed),
            number(f.probe),
            int(bool(f.expired)),
            f.clip,
            f.push,
            csv(f.notices),
            text(f.pair),
            f.value,
            number(f.elapsed),
            hx(f.sent),
            f.b1360,
            int(f.b1339),
            int(f.b1341),
            int(f.b1345),
        )
        p = f.after
        src = p.origin
        record(
            'block-possession',
            q.name,
            f.step,
            f.before,
            *fields(f.mid),
            csv(f.writes),
            p.ball.state,
            p.ball.backup,
            *p.time[1:],
            csv(hx(x.site) for x in p.stages),
            src.writer,
            show(src.point),
            show(src.speed),
            p.method,
            show(p.wrote),
            len(p.hits),
        )
    require(i == len(r.messages), 'all replies delivered')

    def first(test):
        return next((x.step for x in r.turns if test(x)), None)

    release = first(lambda x: 'ShootOut' in x.events)
    record(
        'block-chain',
        q.name,
        release,
        r.when('BlockIn'),
        r.when('BlockOut'),
        r.when('CatchIn'),
        csv(hx(f.clear) for f in r.turns if f.clear),
        first(lambda x: '封阻' in x.writes),
        csv(hx(f.grant) for f in r.turns if f.grant),
        first(lambda x: x.grant),
        csv(x.step for x in r.turns if x.sent),
        first(lambda x: 'AnimEnd' in x.events),
        r.when('AnimEnd'),
        r.expired.step if r.expired else None,
        text(r.last.enemy),
        text(r.last.pair),
        *fields(r.last.mid)[:3],
        r.last.after.ball.state,
        r.last.after.ball.backup,
    )
    require(release == 4, 'same 11:1 release')


def report(c, route, shooters, clips20, pool, targets, keys, idx, motions, record, check):
    data = Data(route, shooters, clips20, pool, targets, keys, verify(c, idx, motions, record))
    cases = {q.name: play(data, q) for q in CASES}
    rows = table(
        '例', '提案 號/值 @套用步', '7 首次 In／Out／接', '7 呼 v89', '排球步與原因', '末主／備', '持球鍵'
    )
    detail = table(
        '例',
        '步',
        'v14 值',
        '交 U',
        '2 推段',
        '2 +1737/38，秒',
        '7 推段',
        '7 組號／值',
        '鍵',
        '球與待辦 → 主/備',
    )
    for r in cases.values():
        emit(r, record)
        noun = csv(f'{m.no}/{m.value}@{m.due}' for m in r.messages)
        tasks = '、'.join(f'{f.step} {csv(f.writes)}' for f in r.jobs)
        b = r.last.after.ball
        rows.append(
            row(
                r.case.name,
                noun,
                '/'.join(str(r.when(k) or '—') for k in ('BlockIn', 'BlockOut', 'CatchIn')),
                csv(f.step for f in r.turns if f.sent) or '—',
                tasks,
                f'{b.state}/{b.backup}',
                b.key,
            )
        )
        if r.case.name in ('封八', '連按'):
            for f in r.turns:
                if f.step > 7 and 'AnimEnd' not in (*f.notices, *f.events):
                    continue
                b = f.after.ball
                old = f.mid.ball
                t = f.clock
                detail.append(
                    row(
                        r.case.name,
                        f.step,
                        f.arrival.message.answer.value if f.arrival else '—',
                        csv(f.batch) or '—',
                        csv(f.events) or '—',
                        f'{int(t.armed)}/{int(t.active)}，{number(t.elapsed)}',
                        f'{f.clip} 第{f.push} {csv(f.notices)}'.strip() if f.clip else '—',
                        f'{text(f.pair)}／{f.value}',
                        b.key,
                        f'{old.state} [{csv(old.pending)}] → {b.state}/{b.backup}',
                    )
                )
    document(
        'example',
        '同一球 11:1，7 只按一下或再按一次',
        [
            [
                '## 第 6 步的兩種結果',
                '',
                '從[另給的 1007](block-start.md)起算，2 的 M 首推是步 1。各步 .125，v14 先套用，U 才發通知；下表 2、7 依次推段和做決策，最後 B 一次。7 由 `1:19`、角色 3 起，第二步按 D，第三步放，第二例同時再按。每筆提案先各自交 [A50180](block-host.md) 處理，指定下步套用。**沒有先假設 CatchIn 與 BlockOut 同步**。',
                *detail,
                '',
                '* 第 2 步，C2 已加兩次，讀 .25。`4F81B6` 只改組，7 的現號仍 19。兩例都提 `19:8`、值 1。第 3 步才套用，清 B+1360，開播。',
                '* 連按在第 3 步 **U** 已改邏輯號 4，+1744 仍是 1；`485273` 推的還是剛裝進去的 8。`19:4` 的回覆 3 到第 4 步才開播，替掉 8。第 6 步 **4 的第 3 推** `CatchIn` 換鍵，`BlockOk` 另記錄。',
                '* 不連按，第 6 步是 **8 的第 4 推**。`BlockIn` 不排球，`BlockOut` 才清 2 的鐘、排 2；第 7 步 `BlockOk`。兩例第 4 步都能 `ShootOut`，都沒等到 +1738 的[嚴格到期](block-race.md)。',
            ],
            [
                '## 改哪些輸入',
                '',
                '`block-orders` 是提案／預設抵達，`block-replies` 按 v14 列，`block-round` 與 `block-possession` 依例、步合讀。前者 v14 空不等於 0。+1744 指各人的現值。後者 +1212 只列 B **這一步**最後寫入，+1072/1144 自已知寫入保留，沒補持球骨點。',
                *rows,
                '',
                '* 都是 [近例](block-range.md)，整數 40、身高 180、一般偶數抽值 r=0，餘數 0 選 8。原九改餘 1；改九在身高、初敗與仍為零在近式給 32767。68A8 除「封八關」「仍為零」外開；短用 6A68，F 只換防守清單。+2180 初零；另給負一是[非九筆的測試](block-adjust.md)，另給連按 r=32767。',
                '* 改九 `BlockOut` 還換投者為 `35:1`。`49BB93` 用倍率 1，`535063` 選 `N_SHOOT_AFTER_1`，41 格無檔內通知。給同樣過渡，12 推才到 `4DC080` 無方向回站姿，不照 11:1 清 +1744。1:19 的 C.v78 查 `539F14` 直接走 `535762`；不造一段站姿的通知。',
                '* 所有指定 `1008` 先後抵達、每次 v14 最多取一筆，第一筆在第二次按以前沒到也能有[第二提案](block-second.md)。從換段前起及到期例見[次序對照](block-race.md)。7 先者改第 3 步按，維持 t=.25。各例列 20 步，不再撿球或進下一攻。',
                '* 假設六人、兩人可查，+1396、+2196 初零，+1384=1、旗和技能同各入口例，S7 開，按鍵以外無動作，不換參考側。初主／備 1/1，鍵 2/7，三鐘零（保有半秒另給 +1280=.5）。取原先兩人各有舊段、沒有額外通知或壓制。第一次按 D 時讀指定的位置與朝向，C2 的解 +88 固定在 [7 寫入後](block-predict.md)的值。未合併繪圖回寫、碰撞或其他更新。',
            ],
        ],
        check,
    )
    return data, cases
