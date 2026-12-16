"""Three separate B, C2, S, T and playback timelines. Never combine counters from different machines."""

from itertools import product
from typing import NamedTuple

from assist_aim import TOKEN
from assist_ball import Ball
from assist_clock import SHOT
from assist_pass import DT, support
from assist_paths import CELLS
from assist_probe import display, document
from assist_records import Due, Out, game, release
from assist_series import finish, tag
from block_records import Ledger, seeded, sparse
from client import instructions, require, row, table
from creation_ui import csv, witnesses
from jumper_notices import timing
from jumper_relay import delivery
from jumper_release import Clock, notify, tick
from jumper_route import follow
from jumper_score import Host, award, request
from opening_toss import permitted
from passing_filter import enqueue, test
from passing_probe import hx
from passing_support import increments
from play_modes import stage
from play_totals import nonzero, pages

TABLES = {
    'assist-receipt': 'K me round raw C1424 B1288 isShooter isSender beforeT testVA storeVA C1780 send1035 stores push1003 push1007',
    'assist-sides': 'case series me K passOrigin inStep raw C1780 setFirst shootStep dueStep held label self former Tpass Tin Tout Tdue local7014 local7030 local7070 peer6703 peer6702',
    'assist-delta': 'case me phase index p old new',
    'assist-totals': 'case me seed active T beforeChanges hypotheticalCode seenChanged collect items rows pageBytes',
    'assist-gap': 'K list wait R firstReal selfOut otherOut selfDue otherDue held2 held1 arg7030 T609 T605',
    'assist-score': 'series scenario state H104 G phase pending b2 i call7030 T609 gate read add H208 H212 nextPhase nextPending',
}
PEOPLE = (1, 2, 7)
PHASES = ('傳', '接', '離', '到')


class Example(NamedTuple):
    series: str
    passer: int | None  # R relative to its PassIn, both rows before the R-th 485273
    onlooker: int | None
    raw: int = 16383  # explicitly supplied on both remote machines


EXAMPLES = {
    '同窗': Example('即投', 3, 3),
    '兩端未過': Example('未抽中', 3, 3, 16384),
    '僅一測敗': Example('即投', 3, 3, 16384),
    '僅二測敗': Example('未抽中', 3, 3),
    '只一過時': Example('窗內', 21, 20),
    '只二過時': Example('恰三', 20, 20),
    '同界內': Example('窗內', 20, 20),
    '同界外': Example('恰三', 21, 21),
    '免過渡': Example('免過渡', 21, 20),
    '女表': Example('女表', 3, 3),
    '遠七': Example('空三', 3, 3),
    '投失': Example('投失', 3, 3),
    '只假': Example('只假', None, None),
    '關計次': Example('二版', 3, 3),
}


def person(me, key):
    return permitted(0, False, 0, False, 1, False, me == key)


def by_key(me, key):
    return test(0, False, 0, key in (1, 2, 3, 6, 7, 8), False, 1, False, me == key)


def catch_writes(mode, me, bonus, source=1):
    """`source` is C2+1424 here. A later 605 comparison does not use this argument."""
    return increments(person(me, 2), by_key(me, source), bonus) if mode.count else ()


def receipt(c, k, me, raw, plan, record):
    mode = game(k)
    assignment, frames = plan
    b = frames[assignment.capture].mid
    local = person(me, 2)
    source = 1
    first = by_key(me, source)
    r = support(local, raw)
    w = catch_writes(mode, me, r.value, source)
    take = set()
    if not mode.active:
        take.add(0x519E75)
    elif not local:
        take.add(0x519EA9)
        if not first:
            take.add(0x519F14)
        elif not r.value:
            take.add(0x519F2C)
    elif not r.value:
        take.add(0x519EDC)
    pcs = tuple(follow(c.asm(0x518D60), 0x519E44, 0x519F49, take))
    require(tuple(CELLS[p] for p, *_ in pcs if p in CELLS) == w, 'receipt reads and T')
    put = enqueue('Game', False, False, by_key(me, source))[1]
    apply = delivery(False, False, by_key(me, 2), 1, True)[3]
    require((put, apply) == (not person(me, 1), not local), 'no bypass')
    record(
        'assist-receipt',
        k,
        me,
        assignment.capture,
        raw,
        source,
        b.keys.prev,
        int(local),
        int(first),
        int(mode.count),
        hx(r.test),
        hx(r.store),
        r.value,
        hx(r.send),
        csv(w),
        int(put),
        apply,
    )


class View(NamedTuple):
    start: int | None
    shoot: int | None
    step: int | None
    ball: Ball
    out: Out | None
    result: Due | None


def remote(mid, mode, me, shot, r, play, duration, dt=DT):
    """Counterfactual: apply 11:2 then 11:1 before a single C push, both on a non-shooter.

    `play` uses 1 for the first C push (step R itself). No intermediate keys, 1035 intervention
    or writer to S+3609; give that byte zero on the non-shooter's machine.
    """
    require(me in (1, 7) and r >= 1 and play.shoot > 0 and play.end >= play.shoot, 'two received applications')
    require(mid.keys.pending == (1,) and mid.keys.key == 2, 'PassIn fixture')
    b = mid
    for _ in range(r):
        b = b.advance(dt)
    here = person(me, 2)
    require(not here and b.keys.state == 1, 'ordinary peer')
    clock = Clock()
    for j in range(1, 513):
        if j == play.shoot:
            out = release(mode, shot, here, 0, armed=clock.armed)
            require(out.launch and not out.peer and not out.v86, 'remote launch only')
            b = b.shoot()
            clock = notify(clock, duration)
        clock, _, expired = tick(clock, dt)
        if expired:
            require(j >= play.end and b.keys.state == 3, 'after release and 1:19')
            result = finish(mode, shot, here, by_key(me, b.keys.prev), b, 0)
            return View(r, r + play.shoot - 1, r + j - 1, b, out, result)
        b = b.advance(dt)
    raise ValueError('remote expiry outside sample')


def account(k, me, value, view):
    mode = game(k)
    throw = (603,) if mode.count and person(me, 1) else ()
    catch = catch_writes(mode, me, value)
    out = view.out.stores if view.out else ()
    end = view.result.stores if view.result else ()
    return throw, catch, out, end


def project(groups, state=None):
    """T from four phases. The later read is a separate comparison, never an actual v89 here."""
    if state is None:
        state = Ledger()
    changes = []
    for name, ps in zip(PHASES, groups, strict=True):
        for i, p in enumerate(ps, 1):
            old = state.data[p]
            state = state.change(p)
            changes.append((name, i, p, old, state.data[p]))
    code, after = state.read()
    return tuple(changes), state, code, after.seen != state.seen


def totals(name, k, me, groups, record):
    fixture = stage(0, k, 0, 0, True, False)
    for label, old in [('零', Ledger()), ('同格255', seeded({p: 255 for phase in groups for p in phase}, {}))]:
        changes, state, code, diff = project(groups, old)
        if label == '零':
            for event in changes:
                record('assist-delta', name, me, *event)
        else:
            require(not any(state.data), 'single increment wraps to 0')
        require(code == 0 and not diff, 'outside v89 watch set')
        active = nonzero(state.data)
        spans = pages(len(active)) if fixture.collect else ()
        record(
            'assist-totals',
            name,
            me,
            label,
            int(fixture.after),
            sparse(state.data),
            sparse(old.data),
            code,
            int(diff),
            int(fixture.collect),
            len(active),
            csv(':'.join(map(str, item)) for item in active),
            csv(p.length for p in spans),
        )
    return sum(map(len, groups))


def sides(name, sample, a, plans, clips, record, rows):
    x = a.case
    play = timing(clips[x.tag][SHOT], True, x.dt)
    for me in PEOPLE:
        origin = '一先' if me == 1 else '讀回'
        plan, seq = plans['M', x.tag, origin, x.dt]
        b = seq[plan.capture].mid
        local = person(me, 2)
        source = by_key(me, b.keys.prev)
        raw = x.receive if local else sample.raw
        value = support(local, raw).value
        if local:
            shoot = x.wait + a.timing.shoot if x.down else None
            v = View(
                x.wait + a.timing.turn, shoot, a.end.step if x.down else None, a.end.before, a.out, a.end.result
            )
        elif x.down:
            r = sample.passer if me == 1 else sample.onlooker
            require(plan.capture + r >= plan.earliest, 'remote no earlier than standing')
            v = remote(b, game(x.k), me, a.shot, r, play, a.duration, x.dt)
        else:
            v = View(None, None, None, b, None, None)
        out, res = v.out, v.result
        held = v.ball.held if res else None
        label = tag(a.shot, v.ball, local) if res else None
        groups = account(x.k, me, value, v)
        main = res.arg if res and res.main else None
        t = totals(name, x.k, me, groups, record)
        record(
            'assist-sides',
            name,
            sample.series,
            me,
            x.k,
            origin,
            plan.capture,
            raw,
            value,
            v.start,
            v.shoot,
            v.step,
            held,
            label,
            int(local),
            int(source),
            *map(csv, groups),
            out.main if out else None,
            main,
            csv(res.body) if res and res.body else '',
            out.peer if out else None,
            res.points if res else None,
        )
        if name in ('同窗', '僅一測敗', '僅二測敗', '只一過時', '只二過時', '關計次') and (
            name == '同窗' or me != 7
        ):
            rows.append(
                row(
                    name,
                    me,
                    raw,
                    v.start,
                    v.shoot,
                    v.step,
                    held,
                    label,
                    display(main),
                    *map(display, groups),
                    t,
                )
            )


def score(a, h, *, arrived=True):
    """Only the score gate, given readings immediately before 6703 and no intervening clock step."""
    end = a.end.result
    require(a.out and a.out.peer and end and end.peer, 'two shooting calls')
    if arrived:
        h = request(h)
    return h, award(h, end.points, a.shot.value)


def gaps(stories, clips, plans, record):
    # Distinct W and R even in the same row. R is not a measured latency or inferred from W.
    for name in ('即投', '女表', '窗內', '恰三', '二版'):
        a = stories[name]
        x = a.case
        plan, seq = plans['M', x.tag, '一先', DT]
        play = timing(clips[x.tag][SHOT], True, DT)
        for r in range(1, 25):
            v = remote(seq[plan.capture].mid, game(x.k), 1, a.shot, r, play, a.duration)
            own = a.end.result
            require(v.ball.held == v.shoot * DT and v.result.tag == (r <= 20), 'previous machine boundary')
            record(
                'assist-gap',
                x.k,
                x.tag,
                x.wait,
                r,
                play.shoot,
                x.wait + a.timing.shoot,
                v.shoot,
                a.end.step,
                v.step,
                a.end.before.held,
                v.ball.held,
                own.arg,
                int(609 in own.stores),
                int(605 in v.result.stores),
            )


def scores(stories, record):
    for name in ('即投', '窗內', '恰三', '投失', '二版'):
        a = stories[name]
        result = a.end.result
        normal = Host(key=TOKEN)
        for label, h, arrived in (
            ('通常', normal, True),
            ('不符', normal._replace(key=TOKEN + 1), True),
            ('已讀', normal._replace(state=2), True),
            ('改階段', normal._replace(phase=5), True),
            ('未收6703', normal, False),
            ('時間到', normal._replace(game=0), True),
        ):
            before, y = score(a, h, arrived=arrived)
            end = y.after
            record(
                'assist-score',
                name,
                label,
                h.state,
                h.key,
                h.game,
                h.phase,
                before.pending,
                result.points,
                a.shot.value,
                result.arg,
                int(609 in result.stores),
                y.gate,
                int(y.read),
                end.totals[0] - h.totals[0],
                *end.totals,
                end.phase,
                end.pending,
            )


def verify(c):
    instructions(
        c,
        {
            0x49E233: 'call 0x5813c0',
            0x49E23D: 'je 0x49e391',
            0x49E24A: 'je 0x49e2b0',
            0x49E270: 'je 0x49e2b0',
            0x49E293: 'je 0x49e2b0',
            0x49E29B: 'mov dl, byte ptr [ecx + 0x25b]',
            0x49E2A1: 'add dl, 1',
            0x49E2AA: 'mov byte ptr [eax + 0x25b], dl',
            0x49E38F: 'call eax',
            0x5198BC: 'call 0x4d6650',
            0x519C46: 'call 0x4cbf20',
            0x519C9A: 'call 0x5813c0',
            0x519CD6: 'call eax',
            0x519CDE: 'mov dword ptr [ecx + 0x6f4], 2',
            0x519E44: 'cmp dword ptr [0x11b6aec], 0',
            0x519E4B: 'je 0x519f49',
            0x519E62: 'mov edx, dword ptr [ecx + 0xe20]',
            0x519E75: 'je 0x519f49',
            0x519E9F: 'call 0x5813c0',
            0x519EA9: 'je 0x519efa',
            0x519EC9: 'mov byte ptr [eax + 0x25f], dl',
            0x519ED5: 'cmp dword ptr [ecx + 0x6f4], 0',
            0x519EF2: 'mov byte ptr [ecx + 0x260], al',
            0x519F00: 'mov eax, dword ptr [edx + 0x590]',
            0x519F0A: 'call 0x581290',
            0x519F14: 'je 0x519f49',
            0x519F25: 'cmp dword ptr [edx + 0x6f4], 0',
            0x519F43: 'mov byte ptr [edx + 0x25c], cl',
            0x4E4473: 'call 0x5813c0',
            0x4E447D: 'je 0x4e44f0',
            0x4E44BC: 'mov ecx, dword ptr [eax + 0x508]',
            0x4E44E3: 'call eax',
            0x4E4608: 'call 0x581290',
            0x4E4612: 'je 0x4e4646',
            0x4E4640: 'mov byte ptr [edx + 0x25d], cl',
            0x4E4E20: 'call 0xa37650',
            0x4E4FF7: 'call eax',
            0x4E5109: 'mov byte ptr [ecx + 0x261], al',
            0x4E57BC: 'call 0xa37650',
            0x4E58BF: 'call eax',
            0x4E6A8C: 'call 0x53a290',
            0x4E6AA4: 'mov dword ptr [edx + 0x5a4], 2',
            0x4E6AED: 'call 0x5813c0',
            0x4E6B5B: 'call eax',
            0x4E6CBA: 'call 0xa37780',
            0x53A35B: 'mov dword ptr [edx + 0x4f8], 3',
            0xA50117: 'mov byte ptr [ecx + 0x64], 0',
            0xA50121: 'mov byte ptr [edx + 0x65], 0',
            0xA50135: 'mov dword ptr [0x11b65c0], 3',
            0xA5014E: 'call 0xa57890',
        },
    )
    witnesses(
        c,
        {
            175489: '603',
            229946: '4D6650',
            229949: '1424',
            230001: '1288',
            230056: '607',
            230058: '608',
            230061: '1424',
            230063: '604',
            208120: '1288',
            208145: '1288',
            208150: '605',
            208540: '609',
        },
    )


def report(c, clips, plans, stories, record, check):
    verify(c)
    for k, me, raw in product((1, 2), PEOPLE, (16383, 16384)):
        receipt(c, k, me, raw, plans['M', 'M', '一先' if me == 1 else '讀回', DT], record)
    rows = table(
        '例',
        '本機',
        '接球測',
        '套 2',
        '離',
        '到',
        '持球秒',
        '6:',
        '7030 值',
        '傳',
        '接',
        '離手',
        '到期',
        '加幾格',
    )
    for name, x in EXAMPLES.items():
        sides(name, x, stories[x.series], plans, clips, record, rows)
    gaps(stories, clips, plans, record)
    scores(stories, record)
    document(
        'sides',
        '1 拿到 605，2 就一定問過 7030 嗎？',
        [
            [
                '## 三台分開算',
                '',
                '1 傳、2 投、7 旁觀這兩個動作。三人都能找到，非回放，F=0、K=1（「關計次」K=2）。+104 各為 1、2、7。`5813C0` 問角色，`581290` 先用鍵查人。沒有另開 687C 捷徑。當作各端有自己的球、角色、計時和 T。',
                '',
                '1. 1 端採[一先](assist-pass.md)；其餘採讀回，各自的 `PassIn` 叫 0。C2+1424 與 B+1288 恰巧都是 1。`519F00` 讀的是前者（T+604）；試 P+64、問 v88、加 605 用的是後者。偶、raw=16383 過，16384 不過。每台分別給值，沒有把 1035 當改寫其他端 +1780 的命令。',
                '2. 2 的本機照[各例](assist-series.md)。其他兩端**另給**步 R，在同一次 v14 先套 `11:2` 再套 `11:1`，中間不推段，R 當步已有 `11:1` 第一推。`套 2` 是 2 號假動作的套用步，不是幾秒。給 .1f 過渡，兩個遠端不自己按 D 或重選解。',
                '3. 下表所有步都相對各自接球。四個動作欄只列 T 位移；7030 值是本機到幫手的前鍵值，**不是別端收到**。',
                *rows,
            ],
            [
                '## 只差一次球更新',
                '',
                'M/F 每步 .125，讀回 `11:1` 的第 4 推離手，所以 1 端的持球秒是 **(R+3)/8**。R=20 還是 2.875，R=21 已到 3。2 的本機在本文有過渡的投籃則是 **(W+5)/8**。',
                '',
                '* 「只一過時」：W=18、R=21，2 問 7030(1)、加 609，1 不加 605。',
                '* 「只二過時」：W=19、R=20，2 沒問 7030，1 卻加 605。`assist-gap` 另列 R=1…24。這是兩個讀點的排列，**不保證這種到達次序會在實局出現，也沒有從 W 推算 R**。',
                '* `assist-sides` 把傳球時的 1003、1035 比較留在[接球路徑](passing-support.md)和 `assist-receipt`，欄位 7014、7030、7070 是主線，6703、6702 是另兩個呼點的分值，空白不等於 0。「只假」的非投者端只算到接球。',
            ],
            [
                '## 三台不合併 T，也不拿 7030 判分',
                '',
                '「同窗」各自從零起，1 加 603、604、605。2 按順序加 607、608、594、596、597、609。7 沒有這些寫入。`assist-delta` 逐次列出，`assist-totals` 按[彙總順序](play-totals.md)重排。若走到彙總，前兩台各一頁 **16、28 B**，不是一頁 40 B。各格原 255 時，這次都回零。',
                '',
                '表只納入這四階段所查寫點。即使另問一次 `A3E120`，初值一致的十四格仍不變；**沒有**據此加一條 7034。E 和 collect 另用 Game v1、6744=0、Q=0 推，不把 K=2 的空格當漏列。',
                '',
                '`assist-score` 獨立給 [Host 讀值](jumper-score.md)：H+264=0、隊 0、舊 8:7、b3=0、H+101=0。通常是兩次 1007 後 65C0=3，G=40，6703 先到，6702 再到。恰三也能變 10:7；若 H+104 另給不符，即投仍可問 7030 卻不加分。「已讀」改 65C0=2，連讀都略過。這不是主線認定的助攻數。另見[組 18 的前鍵](assist-board.md)。',
            ],
        ],
        check,
    )
