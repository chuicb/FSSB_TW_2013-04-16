"""One reproducible drop. Keep the pre-ball sample, requests, supplied Host order and v14 distinct."""

from itertools import product
from typing import NamedTuple

import pick_box as box
import pick_dive as dive
import pick_gates as gates
import pick_normal as ordinary
from client import instructions, require, row, table
from creation_ui import csv, witnesses
from opening_pairs import SIX
from opening_probe import compact
from opening_toss import permitted
from passing_example import positions
from passing_probe import hx
from passing_timing import LISTS
from pick_apply import action
from pick_award import Possession, apply, drain, dropped, roles
from pick_events import receive
from pick_ground import samples
from pick_held import State, consume, cycle
from pick_history import visual
from pick_host import Gate, Reply, drop, resolve
from pick_notices import at, sweep
from pick_pop import route
from pick_probe import document
from pick_receive import effects
from pick_request import request
from pick_view import source
from step_bounds import index, rectangles
from step_drop import loose
from step_example import DT, FACE, RUNS, decide, walk
from step_spatial import fmt, vec

TABLES = {
    'pick-six': 'key team afterContact role1444 actorAt5 resetIf2 resetIf7',
    'pick-rounds': 'groundTick BallStep B1280 ballAfter Y Vy newHits nextCtick dXZ2 d3to2 bandAt2 ifDive2',
    'pick-recovery': 'list previous clip frames blend step tick probe notices end C1500 C1509 canPoll',
    'pick-attempts': 'name key tick oldGroup oldNo actor XYZball U44 poll12 consumed normalVA dXZ d3 ifOrdinary viaVA no last provisional',
    'pick-contest': 'name seq key no last lockBefore H188before Q88 lockAfter H188after resetClock uiKey sideVA appendVA popVA Jflag Jno award',
    'pick-settle': 'name step event key B1284 B1288 B1272 B1276 pending roles',
    'pick-outcome': 'name tick H188 lock requestKeys flags clock resetBy allJ roles B1284 B1288 B1272 B1276 V1812 V1904 Vsource',
}


class Drop(NamedTuple):
    tick: int
    players: dict
    point: tuple
    velocity: tuple


class Attempt(NamedTuple):
    key: int
    tick: int
    pc: int | None
    no: int | None
    last: int | None
    after: tuple


class Outcome(NamedTuple):
    replies: tuple[Reply, ...]
    jobs: tuple
    winner: int | None
    roles: tuple
    ball: Possession
    actor: int
    mode: int
    source: str


def start(rect):
    """Replay step-example's heading, integration, contact and first draw. No decimal transcription."""
    hit = list(walk(RUNS['向2'], rect, lambda *_: None))[-1]
    result = decide(hit, FACE)
    require((hit.tick, hit.key, result.arg, result.role) == (5, 2, 10, 2), 'first contact')
    coords = positions(0, 4.05)
    coords[7] = result.position
    return Drop(hit.tick, coords, *loose(2, result.position, coords[2]))


def windows(begin, count=16):
    """Keys are the *reader's* tick, one greater than the B.v23 which produced each point."""
    return dict(enumerate(samples(begin.point, begin.velocity, (DT,) * count), begin.tick + 1))


def box_pair():
    require(box.admit(29, 1, 2, 3, True) == (0x4CCB56, True), 'W with S18')
    return 30, 20  # no direction at 526B90


def attempt(key, tick, pair, player, ball, *, press=False, roll=False, trace=None):
    """Separate local probes. S8 present; F6 off. roll supplies only F30 and a zero remainder."""
    role = 2 if key >= 6 else 3
    require(pair in ((4, 10), (29, 1), (30, 20), (1, 19)), 'fixed actor poses')
    if pair == (30, 20):
        _, player = box.step(20, player, (0, 0, -1), DT, 50, 40)
    reach = gates.before(2, True, 1, False, False) and dive.entrance(2, role, True) and dive.poll(*pair)
    access = permitted(0, False, 0, False, 1, False, True)
    _, _, held = cycle(State(), DT, (True,) if press else ())
    take = consume(held, 1, access, reach)[0]
    xz, d = ordinary.distances(player, ball)
    band = ordinary.zone(ball[1], d, ordinary.height(180)[0])
    handler = gates.normal(pair[0])
    pc = no = last = None
    after = pair
    if take:
        no = dive.pick(roll, False, 0 if roll else None)
        arm, last = dive.area(2, ball[1], xz)
        pc = dive.SITES[arm][3 if roll else 7]
    elif handler and gates.filter_exit(pair[0], 2, 0, 1, key, 0) is None:
        require(band != '高', 'fixed sample has no high ordinary draw')
        choice = ordinary.choose(band)
        if choice is not None:
            pc = ordinary.CALLS[handler][choice]
            no, last = ordinary.NUMBERS[choice], 1
    if pc is not None:
        group, old, flag, called, _ = request(pair, 0, no, last, access=access)
        require(called and not flag, 'local 4E1910')
        after = group, old
    if trace:
        trace(
            key,
            tick,
            *pair,
            fmt(player),
            fmt(ball),
            held.u44,
            int(reach),
            int(take),
            hx(handler),
            compact(xz),
            compact(d),
            band,
            hx(pc),
            no,
            last,
            f'{after[0]}:{after[1]}',
        )
    return Attempt(key, tick, pc, no, last, after)


def probes(begin, series, end_tick, record):
    """Do not use the no-award time series after changing the state in any individual branch."""

    def ask(name, key, tick, pair, point=None, **kw):
        def log(*a):
            record('pick-attempts', name, *a)

        return attempt(key, tick, pair, point or begin.players[key], series[tick].result.point, trace=log, **kw)

    still = begin.tick + 1
    stand = box_pair()
    released = box.release(*stand, False, False)
    require(ask('面對按S', 2, still, (29, 1), press=True).pc is None, '29 does not poll')
    require(ask('卡位按S', 2, still, stand, press=True).pc is None, '30 does not poll')
    require(ask('碰後按S', 7, still, (4, 10), press=True).pc is None, '4:10 does not poll')
    for i in series:
        normal = ask('卡位', 2, i, stand)
        if normal.pc:
            break
    else:
        raise ValueError('expected an ordinary attempt')
    require(normal.tick == 8 and normal.no == 1, 'first ordinary attempt')
    active = ask('放W按S', 2, still + 1, released, press=True)
    rolling = ask('另開F30', 2, still + 1, released, press=True, roll=True)
    far = ask('遠處', 6, still, (1, 19), press=True)
    late2 = ask('等到片尾', 2, end_tick, stand)
    late7 = ask('等到片尾', 7, end_tick, gates.recover(4, 10, True, False), (0, 0, 5.75), press=True)
    return {
        '卡位': (normal,),
        '撲球': (active,),
        '滾地': (rolling,),
        '遠處': (far,),
        '已鎖': (active,),
        '2先': (late2, late7),
        '7先': (late7, late2),
        '都未過': (late2, late7),
    }


def distribution(key=None):
    if key is None:
        return tuple(2 if k >= 6 else 3 for k in SIX)
    return tuple(t[3] for t in roles(key, False, False))


def settle(offers, locked=False, record=lambda *_: None):
    """One given order, all replies appended before v14. No clock tick or other queue items."""
    require(offers and all(p.pc and p.tick == offers[0].tick for p in offers), 'simultaneous example inputs')
    gate = Gate(1) if locked else drop(Gate(1))
    ball = dropped()
    start_gate, old_key = gate, ball.key
    jobs = []
    replies = []
    group = distribution()
    winner = None
    seq = 0

    def note(event, who=None):
        nonlocal seq
        seq += 1
        record('pick-settle', seq, event, who, *ball[:4], csv(ball.pending), csv(group))

    note('v14前')
    for p in offers:
        reply = resolve(gate, p.key, p.last)
        gate = reply.gate
        replies.append(reply)
    for i, (p, r) in enumerate(zip(offers, replies, strict=True), 1):
        prev = replies[i - 2].gate if i > 1 else start_gate
        ui, side, _, put = effects('Game', 0, 1013, p.key == old_key, r.fourth)
        _, _, pop, third, _, _ = route('Game', 1, 0, True, p.no, r.fourth, 0)
        a = action(p.no, third, 0)
        record(
            'pick-contest',
            i,
            p.key,
            p.no,
            p.last,
            prev.locked,
            prev.key,
            r.fourth,
            r.gate.locked,
            r.gate.key,
            r.clock,
            ui,
            hx(side),
            hx(put),
            hx(pop),
            a.flag,
            a.no,
            int(a.award),
        )
        if a.award:
            require(winner is None, 'at most one award in the probe')
            winner = p.key
            group = distribution(p.key)
        for pc, current in apply(ball, a, p.key, 1):
            ball = current
            note(pc, p.key)
        jobs.append((p.key, a.no, a.flag))
    note('逐員前')
    for pc, current in drain(ball):
        ball = current
        note(pc)
    actor, mode = 7, 3
    # For this illustration both Ds take their J before V. Only a nonzero J can relink here.
    for key, _, flag in jobs:
        view = visual('J', flag, False, actor, key)
        actor = view.owner
        if view.reset is not None:
            mode = view.reset
    choice = source(ball.state, mode, True)
    return Outcome(tuple(replies), tuple(jobs), winner, group, ball, actor, choice.mode, choice.source)


def verify(c):
    instructions(
        c,
        {
            0xA16869: 'call eax',
            0xA1689F: 'call eax',
            0xA168D0: 'call edx',
            0xA16A70: 'call eax',
            0xA16EEA: 'call eax',
            0x485273: 'call 0xb40ec0',
            0x48543F: 'call 0x4d18a0',
            0x485512: 'mov ecx, dword ptr [eax + 0x5dc]',
            0x485608: 'call 0x4e2710',
            0x485780: 'call 0x526ce0',
            0x485792: 'call 0x48a260',
            0x48A29D: 'call 0x5813c0',
            0x48A431: 'cmp dword ptr [ebp - 0x48], 1',
            0x48A435: 'je 0x48a441',
            0x48A437: 'cmp dword ptr [ebp - 0x48], 2',
            0x48A43B: 'jne 0x48a55b',
            0x48A55B: 'cmp dword ptr [ebp - 0x48], 0x1e',
            0x48A55F: 'jne 0x48aa59',
            0x4DE198: 'call 0x480650',
            0x4DE217: 'mov dword ptr [ecx + 0x5a4], 2',
            0x4DE244: 'call 0x53a3d0',
            0x4DE258: 'call 0x52cf00',
            0x4DE25D: 'push 0',
            0x4DE265: 'call 0x49b6f0',
            0x49B7AD: 'fld1',
            0x49B7B8: 'movzx ecx, byte ptr [eax + 0x5e5]',
            0x49B7C6: 'mov eax, dword ptr [edx + 0x5dc]',
            0x49B7DB: 'mov eax, dword ptr [edx + 0x138]',
            0x49B7E1: 'call eax',
            0x535072: 'call 0x43e550',
            0x5350C1: 'fld dword ptr [0x1079ee4]',
            0x5350CB: 'fld1',
            0x5350F9: 'call edx',
            0x52F6F1: 'call 0x4de840',
            0x526B90: 'call eax',
            0x527476: 'push 0x13',
            0x527478: 'push 1',
            0x52747D: 'call 0x52cf00',
            0x527492: 'call eax',
            0x5270AE: 'call 0x4e1910',
            0x4C8C05: 'call 0x4e1910',
            0x4C8C5F: 'call 0x4e1910',
            0x4C8D53: 'call 0x4e1910',
            0x4E1A5F: 'call eax',
            0x4D6A2F: 'call 0x480650',
            0x4D6A7E: 'mov dword ptr [edx + 0x504], ecx',
            0x4E2484: 'mov dword ptr [edx + 0x4f8], 1',
            0x4E2496: 'call 0x49bcc0',
            0x4E26F7: 'call 0x49bcc0',
            0x4806C9: 'mov dword ptr [edx + 0x4fc], ecx',
            0x4806D2: 'mov dword ptr [edx + 0x4f8], 1',
            0x4807FD: 'mov dword ptr [edx + 0x4f8], 2',
            0x480DC5: 'call 0x5ce950',
            0x480DFD: 'call eax',
            0x9154DF: 'cmp dword ptr [edx + 0x4f8], 2',
        },
    )
    witnesses(
        c,
        {
            818466: '56)',
            205328: '480650',
            205343: '52CF00',
            205344: '49B6F0',
            135755: 'B_STEAL_1',
            243000: '43E550',
            205608: '1, 19',
            235623: '1, 19',
            235516: '4E1910',
            165852: '526CE0',
            165853: '48A260',
            167773: 'v53 == 2',
            167800: 'v53 == 30',
            199822: '4C86C0',
            195934: '4E1910',
            202035: '480650',
            202039: '1284',
            207022: '49BCC0',
            163674: '1276',
            163675: '1272',
        },
    )


def report(c, sc, step_clips, pick_clips, record, check):
    verify(c)
    begin = start(rectangles(sc)[index(2)])
    for k, role, a, b in zip(SIX, distribution(), distribution(2), distribution(7), strict=True):
        record(
            'pick-six',
            k,
            int(k >= 6),
            fmt(vec(begin.players[k])),
            role,
            {7: '4:10', 2: '29:1'}.get(k, '1:19'),
            a,
            b,
        )
    series = windows(begin)
    table1 = table('B 輪', '總秒', 'Y', '新增碰地', 'C 讀取輪', '2 的 d3', '假如在卡位', '只看撲球範圍')
    for tick, w in series.items():
        p = w.result.point
        xz, d = ordinary.distances(begin.players[2], p)
        band = ordinary.zone(p[1], d, 180)
        condition = dive.area(2, p[1], xz)[1]
        record(
            'pick-rounds',
            tick - 1,
            tick - begin.tick,
            compact(w.total),
            fmt(p),
            compact(p[1]),
            compact(w.result.velocity[1]),
            len(w.new),
            tick,
            compact(xz),
            compact(d),
            band,
            condition,
        )
        if tick <= 13 or tick == 21:
            table1.append(
                row(tick - 1, compact(w.total), compact(p[1]), len(w.new), tick, compact(d), band, condition)
            )
    ends = set()
    for tag, previous in product(LISTS, range(2)):
        clip = step_clips[4, 10, tag]
        w, ticks = sweep(clip, previous, DT)
        for i, t in enumerate(ticks, 1):
            pair = gates.recover(4, 10, t.end, False)
            record(
                'pick-recovery',
                tag,
                previous,
                clip.key,
                clip.frames,
                compact(w.transition),
                i,
                begin.tick + i,
                compact(t.probe),
                csv(t.notices),
                int(t.end),
                *pair,
                int(dive.poll(*pair)),
            )
        ends.add(begin.tick + at(ticks, 'AnimEnd'))
    require(ends == {12}, '4:10 start after the progress update')
    cases = probes(begin, series, ends.pop(), record)
    table2 = table(
        '例', 'C 輪', '依序：鍵/號/入值', '回值', 'H+188', '重設秒', '授球給', '鍵/前鍵', '狀態/備份', 'V 取自'
    )
    for name, offers in cases.items():

        def save(k, *a, label=name):
            record(k, label, *a)

        result = settle(offers, name in ('已鎖', '都未過'), save)
        replies, jobs, owner, group, b, actor, mode, where = result
        gate = replies[-1].gate
        clock = next((x.clock for x in replies if x.clock), None)
        calls = csv(f'{p.key}/{p.no}/{p.last}' for p in offers)
        flags = csv(x.fourth for x in replies)
        # An In of a listed clip, if present, does not grant possession in this branch (+1744=0).
        for (key, no, _), tag in product(jobs, LISTS):
            for e in pick_clips[no, tag].events:
                if e.name in ('BallIn', 'CatchIn'):
                    require(not receive(e.name, no, int(key >= 6), 0, False, 2).award, 'no second award')
        record(
            'pick-outcome',
            name,
            offers[0].tick,
            gate.key,
            gate.locked,
            csv(p.key for p in offers),
            flags,
            clock,
            owner,
            csv(f'{k}:23:{n}:{f}' for k, n, f in jobs),
            csv(group),
            *b[:4],
            actor,
            mode,
            where,
        )
        table2.append(
            row(
                name,
                offers[0].tick,
                calls,
                flags,
                gate.key,
                clock or '—',
                owner or '—',
                f'{b.key}/{b.prev}',
                f'{b.state}/{b.backup}',
                where,
            )
        )
    document(
        'example',
        '第 7 輪球碰地，為何第 8 輪才進普通撿球範圍？',
        [
            [
                '## 第 5 輪就算了第一次球位',
                '',
                '重算[前篇](step-example.md) `向2／首過`，保留 float 而不用表格的近似值。鍵序 1、2、3、6、7、8，Game、F=0、K=2、階段 1，每輪 .125 秒。7 的 `4:10` 給起點 `'
                + fmt(begin.point)
                + '`、初速 `'
                + fmt(begin.velocity)
                + '`。鍵／前鍵 **7/1**，狀態／備份 **2/1**。',
                '',
                '**無人取球的基線**：每輪先人後球，無其他寫入。2 固定在 (0,0,6.75)，R=.45f，H=180。右兩欄只做[普通三軸](pick-normal.md)與[撲球平面加高度](pick-dive.md)測試，不把動作、技能和本機條件混進來。`pick-rounds` 保留到第 16 次 B 更新。',
                *table1,
                '',
                '所以第 7 輪 2 測到的是 .44375002 高的球，d3 還超過 .9。稍後 B 才重算過 [首次接地](pick-ground.md)。**第 8 輪**才見 d3 約 .8302；若沒取，第 9 輪又出界。這不是這輪一踏進就永久可取。',
            ],
            [
                '## 從 29:1 分兩路',
                '',
                '各自在提案者的本機觀察。M+104 等於該鍵，`581170`、`5813C0` 通過，C+1384=1、+1540 非零、+1524 非 42/43，G+324、P+836 均零，無待播 9:186…193。球 +1347、+1348 與 C+1738、+1744、+1748 都取零。無方向、無其他換段或校位。',
                '',
                '* **卡位**：2 另給第 6 輪新 [W 按下](pick-box.md)及 S18，進 `30:20`，不再放開。`485792` 還呼 `48A260`，其對手組 1/2、30 的分支不含 7 此時的 4。第 8 輪低帶、F6 關，`5270AE` 提 `23:1,1`；[實寫](pick-request.md)暫為 `23:20`。',
                '* **撲球**：同上到第 6 輪。第 7 輪讓 W 放開先到 `5273F0`，回 `1:19`，另給 S8 及新 [S 按下](pick-held.md)，F30、F43 關。`4C8C5F` 已能提 `23:4,1`，暫為 `23:19`。**滾地**只改 F30 開、餘數 0，給 5。未放 W 就按 S 不能套此路。另試鍵 6 在原處 `1:19`：S8 有、太遠，仍提 `23:4,0`。',
                '',
                '以上列指定邊緣，不推同時裝備規則，亦不主張新 W 可以取代所有先前按放。`pick-attempts` 的 ifOrdinary 是幾何對照，不表示已走普通分支。',
            ],
            [
                '## 等到 7 可以再撲',
                '',
                '另讓球一直沒人拿。7 在第 5 輪的 C 進度更新**之後**才呼 v78 選 [B_STEAL_1](step-clips.md)。兩表各 24 幀，倍率 1、無循環、無中斷。第 6 輪才是此段第一步。有無 .1f 過渡都在第 7 步，即**第 12 輪**才到片尾。`pick-recovery` 逐次列進度。',
                '',
                '這時另給 7 本機 S8 和本輪新按 S，無方向，令[片尾](pick-gates.md)先到 `1:19`，再問 v85(12)。明給測距位置 (0,0,5.75)，**不是**拿起拋點或檔內軌跡推導 `ORIGIN`。2 先前一直 `29:1`，這輪才另按 W。兩人的測試都用第 11 輪 B，7 較近。',
                '',
                '下面另設 [Host](pick-host.md) 收到所列提案，階段 1、H+188=7，有對應節點；除「已鎖、都未過」入口 +128=1，餘取已清鎖。沒有穿插解鎖。回覆都在一次 Game.v14 前依序[排入](pick-receive.md)，全數[套用](pick-apply.md)，之後 B 排空；各 D 取 J 後 V 才更新，V 原指 7、模式 3。列的是**提案輪**和**這批操作後**，不是測得當輪就收到。',
                *table2,
                '',
                '「已鎖」仍有 J、但沒授球；若根本沒讀到回覆，就連這筆 J 也沒有。2 先和 7 先的差別不靠距離排序。7 重新取到，鍵和前鍵都是 7。`pick-contest` 查每筆、`pick-settle` 看逐員前還有哪些球狀態待排、`pick-outcome` 看末值。V 先更新的另一例見[位置來源](pick-view.md)。',
                '',
                '此表停止在這次交接。M／F 若後來真的收到 [BallIn／CatchIn](pick-events.md)，按給定 +1744=0，不會在那兩處再授球。第二次按 S 則要另過[兩個時間窗](pick-quick.md)。',
            ],
        ],
        check,
    )
