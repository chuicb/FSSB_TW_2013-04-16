"""From the steal-example's delayed take to a two-point attempt. No clock, input or transport replay."""

from itertools import product
from typing import NamedTuple

import jumper_score as score
import steal_example as steal
from client import instructions, require, row, table
from creation_ui import csv, witnesses
from jumper_attempt import attempt, notify
from jumper_ball import DT, carry
from jumper_curve import show
from jumper_draw import limits, resolve
from jumper_edges import GOAL
from jumper_expiry import decide
from jumper_flight import together
from jumper_notices import dispatch, finish, timing
from jumper_order import append, first_window
from jumper_origin import CENTER, UNIT, world
from jumper_pool import choose, nearest, prefer
from jumper_probe import SHOT, document
from jumper_relay import delivery
from jumper_release import actions
from jumper_shared import alias
from jumper_side import GIVEN, entry, poses, shift, target
from jumper_view import release, stand_delay
from opening_pairs import SIX
from passing_dribble import zone
from passing_probe import CHAR, hx, slots
from passing_records import stores
from passing_skills import draw
from pick_notices import at
from pick_view import source as position
from solutions import Solution
from steal_apply import action
from steal_counter import near, shot
from steal_event import State, change, event
from steal_finish import finish as end7
from steal_host import Board
from steal_notices import sweep
from steal_probe import distance, number
from step_bounds import index, rectangles
from step_spatial import fmt, vec

TABLES = {
    'jumper-contest': 'order held20 D7prev Sround Sreply step C1868 role path change C7no C7step StealIn request key D7step DStealIn relink pose gap',
    'jumper-choice': 'case D7prev D2prev match D7steps actor Dstep Dwrite firstV anchor C1916 area points input flag6AF4 h odd raw x value sector near prefer choose list index time pose mirror',
    'jumper-series': 'case step C2pair C2role C2atom C7pair C7atoms C7request C1828 check expiry B1284 B1288 B1272 B1276 B1280 source node88 B1212',
    'jumper-screen': 'case step D2shoot D7link V1812 V1916 mode V2064 names keys source V18 afterMode',
    'jumper-points': 'case value k C1395 step6703 H6081 step6702 site6702 b2 b3 H104 gate H208 H212 after6081 after6084 send6603 Lscore L128 UI257 UIscore UI968',
    'jumper-outcome': 'case Cshoot Dshoot actor Cend expire goal list index b2 keys gate Hscore Lscore UIscore',
}


class Case(NamedTuple):
    label: str
    raw: int = 1606
    pick: int = 0
    damp: bool = False  # 6AF4, L997 = 0
    prev7: bool = False  # blend on the OLD D7 21:3
    prev2: bool = True  # blend on the NEW D2 11:3
    match: bool = True  # type matches on D2 ShootOut
    enabled: bool = True  # C1395 on expiry
    equal: bool = True  # H104 still matches the token from 6602
    blocked: bool = False  # screen+257


CASES = (
    Case('接續'),
    Case('不重連', prev7=True),
    Case('碰框', pick=1),
    Case('未中', 1639),
    Case('只板', 1639, 1),
    Case('晚一拍', 1639, 2),
    Case('先乘', damp=True),
    Case('早一拍', prev2=False),
    Case('漏通知', match=False),
    Case('未送', enabled=False),
    Case('對不上', equal=False),
    Case('畫面擋', blocked=True),
)
ON_COURT = (Case('新側中'), Case('新側失', 1639))
TOKEN = 10000


def contest(info, steal_clips, pairs, pose, record):
    """Recompute 延取 at supplied positions. The pickup itself uses the original positions."""

    def omit(*_):
        pass

    pickup, outcome = info[:2]
    center = pose.center
    reply = outcome.replies[0]
    owner = steal.first(zip(SIX, outcome.roles, strict=True))
    t = next(t for t in steal.CASES if t.label == '延取')
    m = steal.timeline(info, pairs, omit)[t.tick, t.early, t.marked]
    p = steal.propose(t, m, owner, center, pairs, omit, player=pose.other)
    r = steal.relay(t, Board(reply.gate, reply.flag), center, p, omit, player=pose.other)
    a = action(p.no, r.value)
    s = change(State(outcome.ball, outcome.roles, m.opened), a)
    require(
        (pickup, owner, p.route, a.no, a.other, r.value, r.distance) == (CENTER, 2, '過三', 3, 2, 1, 1)
        and not s.ball.pending,
        'branch after 1009',
    )
    old = sweep(steal_clips[21, 3, 'M'])[1]
    new = sweep(steal_clips[21, 5, 'M'])[1]
    step = at(old, 'StealIn')
    require(step == 13 and step < len(sweep(steal_clips[22, 2, 'M'], 22)[1]), 'replacement step')
    side = shift(1, r.value)
    require(
        pose == GIVEN or (pose.reference, pose.mirror) == (side.reference, not side.positive),
        'reference after 1009',
    )
    gate = entry(pose, rounds=step - 1)
    elapsed = gate.elapsed
    admitted = {}
    for order, held, prev in product(((2, 7), (7, 2)), range(2), range(2)):
        drawing = sweep(steal_clips[21, 3, 'M'], previous=prev)[1]
        q = steal.race(s, order, held, elapsed, old, new, drawing, step, area=gate.area, blocked=gate.blocked)
        record(
            'jumper-contest',
            csv(order),
            held,
            prev,
            m.tick,
            r.value,
            step,
            elapsed,
            *q,
            pose.name,
            number(r.distance),
        )
        if q.interrupted:
            require(
                order == (2, 7) and held and q.step == 1 and q.key == owner and q.queue is None, '7 in 21:5'
            )
            admitted[prev] = q
        else:
            require((q.no, q.cue, q.queue, q.key) == (3, 1, 1, 7), '7 still gets the ball')
    if gate.result.via == 0x4BEF80:
        require(len(admitted) == 2 and admitted[0].relink and not admitted[1].relink, 'only old D changes link')
    else:
        require(not admitted and gate.area == 12, 'no shot at original coordinates')
    return s, elapsed, admitted, new


class Pick(NamedTuple):
    value: int
    sector: int
    item: Solution
    points: int
    actor: int
    step: int
    write: int | None
    point: tuple
    mirror: bool


def proposal(t, pool, origin, clip, role, elapsed, relink, record, *, pose=GIVEN):
    q = near(pose.center, pose.reference)
    area = zone(q.length)
    require(role == 1 and shot(2, elapsed, area, q.first or q.second, True, True).via == 0x4BEF80, '22:2 entry')
    trial = attempt(area, notify(-1, True, role=role), True)
    h = limits(trial.limit, t.damp).effective
    value = resolve(TOKEN, trial.limit, iter(((0, t.raw),)), enabled=t.damp).final
    yaw, _, result = target(pose, origin)
    sec = result.index
    radii = {1: 4, 2: 0, 3: 5, 6: 6, 7: distance(pose.center, pose.other), 8: 3}
    _, _, selected = nearest(((key, key == 2, radii[key]) for key in SIX), radii)
    _, mode = prefer(area, selected is not None, q.length, None)
    item = choose(pool, sec, value, mode, t.pick)
    require(
        (area, sec, selected, mode) == (8, 28 if pose == GIVEN else 13, 7, 0) and not item.air,
        'stable geometry',
    )
    # C and D both read from the same list and the same J. Q is only needed on another peer.
    node = value, sec, item.index
    require(all(alias(pool, True, node, node)) and not delivery(0, 0, 1, 1, True)[1], 'one local history')
    d = timing(clip, t.prev2, DT).shoot
    w = first_window(append(SIX, (0,) * 7), relink, d)
    accept = dispatch('D', t.match, False, 'ShootOut') is not None
    if accept:
        require(release(True, 0, False, False, True, w.target).actor == w.target, 'D link')
    x, _, z = pose.other
    point = world(pose.center, yaw, UNIT, origin[1].ball.xyz) if w.target == 2 else vec((x, 1, z))
    record(
        'jumper-choice',
        t.label,
        int(t.prev7),
        int(t.prev2),
        int(t.match),
        w.completed,
        w.target,
        d,
        d if accept else None,
        w.start if accept else None,
        fmt(point) if accept else None,
        trial.counter,
        area,
        trial.points,
        number(trial.limit),
        int(t.damp),
        number(h),
        0,
        t.raw,
        number(draw(t.raw)),
        value,
        sec,
        selected,
        mode,
        t.pick,
        item.tag,
        item.index,
        item.duration,
        pose.name,
        int(pose.mirror),
    )
    return Pick(value, sec, item, trial.points, w.target, d, d if accept else None, point, pose.mirror)


def scores(t, value, points):
    """One independent, ordered Host slice with successful delivery wherever a call is made."""
    h = score.Host()
    require(all(actions(True, True, 0, 1, value)), '6703 outside the armed test')
    h = score.request(h)
    if not t.equal:
        h = h._replace(key=h.key + 1)
    d = decide(value, TOKEN, enabled=t.enabled, points=points)
    result = (
        score.award(h, d.points, value) if d.site is not None else score.Outcome('未送', False, False, False, h)
    )
    copies = (
        score.copies(result.after.totals, blocked=t.blocked)
        if result.ok
        else score.Copies(h.totals, 1, h.totals, False)
    )
    return d, h, result, copies


def timeline(t, s, p, new, times, record):
    _, _, _, start = list(carry(0))[-1]
    require((s.ball.state, start.state, s.ball.key, start.total) == (1, 1, 2, 0.5), 'held after pickup')
    done7 = at(new, 'AnimEnd') - 1  # new C7 advances on the press step itself
    after7 = end7(21, 0, False)[:2]
    after2 = finish(False)[2:4]
    require(after7 == after2 == (1, 19), 'both stationary')
    goal = None
    keys = []
    mode = 0
    clear7 = done7 + stand_delay(DT)
    for j in together(p.item, p.sector, times, start.total, p.write, p.point, mirror=p.mirror):
        b, v = j.ball, j.drawing
        i = b.step
        notes = new[i].notices if i <= done7 else ()
        request = event((21, 5), matching='StealIn' in notes).queue
        require(request is None, 'no 7 award')
        pair2 = SHOT if i < times.end else after2
        pair7 = (21, 5) if i < done7 else after7
        role = 1 if i < times.shoot else 2
        record(
            'jumper-series',
            t.label,
            i,
            steal.code(pair2),
            role,
            b.atom,
            steal.code(pair7),
            csv(notes),
            request,
            b.elapsed,
            b.probe,
            int(b.queued),
            s.ball.key,
            s.ball.prev,
            b.after.state,
            b.before.state if b.queued else s.ball.backup,
            b.after.total,
            b.source,
            fmt(j.origin),
            show(b.point),
        )
        # Before the first D call, V has no solution. Its ordinary mode-0 source is the attached D.
        if v:
            source, via, after = v.choice[:3]
            keys.extend(v.keys)
            if GOAL in v.names:
                goal = i
        else:
            source, via, after = position(b.after.state, mode, True)[:3]
        record(
            'jumper-screen',
            t.label,
            i,
            int(i == p.write),
            int(p.actor == 7 and i < clear7),
            p.actor,
            int(bool(v)),
            2 if i == p.write else mode,
            v.now if v else None,
            csv(v.names) if v else None,
            csv(v.keys) if v else None,
            source,
            hx(via),
            after,
        )
        mode = after
    require(b.queued and b.after.state == 2 and b.source == '剛體', 'expiry before final V check')
    return b.step, goal, csv(keys)


def verify(c):
    slots(c, CHAR, {99: 0x49B900})
    j = stores([r for r in c.asm(0x49B900) if 0x49BAF6 <= r[0] <= 0x49BB93], 0x4C)
    require(
        {k: v[0] for k, v in j.items()} == {0: 1496, 4: 1500, 12: 1508, 13: 1509, 48: None, 52: 1544},
        'stand leaves J20 clear',
    )
    instructions(
        c,
        {
            0x4BEF80: 'call 0x4e2e80',
            0x4E36EC: 'call 0x51e890',
            0x4E36F7: 'call 0x53a3d0',
            0x4E371D: 'call 0x52cf00',
            0x4E372A: 'call 0x49bdc0',
            0x4E3735: 'mov byte ptr [eax + 0x6c9], 1',
            0x49B6BC: 'mov dword ptr [eax + 0x14], 0',
            0x49BAF3: 'lea ecx, [ebp - 0x4c]',
            0x49BAF6: 'call 0x49b630',
            0x49BB93: 'call edx',
            0x49BB95: 'cmp dword ptr [ebp + 8], 1',
            0x49BB99: 'jne 0x49bbbc',
            0x49BB9B: 'lea eax, [ebp - 0x4c]',
            0x49BBA5: 'add ecx, 0x4d0',
            0x49BBAB: 'call 0x5493e0',
            0x49BBB7: 'jmp 0x49bca0',
            0xA16A70: 'call eax',
            0xA16EEA: 'call eax',
            0x595A53: 'call 0xb39150',
            0x480CF7: 'call 0x5de030',
            0x915D6F: 'call 0x5dde50',
            0x915605: 'call 0x5de030',
            0x4E4E20: 'call 0xa37650',
            0x4E57BC: 'call 0xa37650',
            0x4E59C6: 'call 0x480650',
            0xA484E7: 'call 0xa47360',
        },
    )
    witnesses(
        c,
        {
            207511: 'sub_51E890(*(_DWORD *)(v63 + 40), 21, 4, 0, 0, *v19, v19[1], v19[2]);',
            207514: 'sub_53A3D0(this);',
            207517: '*(_BYTE *)(this + 1737) = 1;',
            174478: '*(this + 5) = 0;',
            174574: 'sub_49B630(v9);',
            174577: 'v9[1] = *((_DWORD *)this + 375);',
            174579: 'v11 = *(this + 1509);',
            174589: 'if ( a2 != 1 && sub_5813C0(v8, (int)this) )',
            174604: 'return sub_5493E0((_DWORD *)this + 308, v9);',
            208931: '*(_DWORD *)(this + 1444) = 2;',
            208976: ')(this + 1256), *(_DWORD *)(*(_DWORD *)(this + 1488) + 1372));',
            839694: 'dword_11B6084 = 5;',
            839697: 'sub_A47360(this, v5, v6, v9, v10);',
            163709: '*((_DWORD *)this + 319) = *((_DWORD *)this + 318);',
            163710: '*((_DWORD *)this + 318) = 2;',
        },
    )


def report(c, sc, run_clips, pickup_clips, steal_clips, pairs, play, pool, origin, record, check):
    verify(c)
    info = steal.reprise(rectangles(sc)[index(2)], run_clips, pickup_clips)
    places = {pose.name: pose for pose in poses(1)}
    _, _, blocked, _ = contest(info, steal_clips, pairs, places['原位'], record)
    require(not blocked, 'reference from 7, original position')
    clip = play['M']
    times = timing(clip, True, DT)
    rows = table(
        '例',
        '位置／區',
        'r',
        '另抽',
        '串／序',
        'D2 寫步',
        '取 D',
        '到期',
        'GoalIn',
        '聲音鍵',
        'b2',
        'Host',
        'H',
        'L',
        '畫面',
    )
    for pose, cases in ((places['新側'], ON_COURT), (GIVEN, CASES)):
        s, elapsed, admitted, new = contest(info, steal_clips, pairs, pose, record)
        for t in cases:
            race = admitted[t.prev7]
            p = proposal(t, pool, origin, clip, race.role, elapsed, race.relink, record, pose=pose)
            expiry, goal, keys = timeline(t, s, p, new, times, record)
            d, h, result, copies = scores(t, p.value, p.points)
            totals = tuple(':'.join(map(str, x)) for x in (result.after.totals, copies.logic, copies.ui))
            record(
                'jumper-points',
                t.label,
                p.value,
                TOKEN,
                int(t.enabled),
                times.shoot,
                h.pending,
                expiry if d.site else None,
                hx(d.site),
                d.points,
                0 if d.site else None,
                h.key,
                result.gate,
                *result.after.totals,
                result.after.pending,
                result.after.phase,
                int(result.ok),
                totals[1],
                copies.phase,
                int(t.blocked),
                totals[2],
                int(copies.changed),
            )
            actor = p.actor if p.write else None
            record(
                'jumper-outcome',
                t.label,
                times.shoot,
                p.write,
                actor,
                times.end,
                expiry,
                goal,
                p.item.tag,
                p.item.index,
                d.points,
                keys,
                result.gate,
                *totals,
            )
            rows.append(
                row(
                    t.label,
                    f'{pose.name}／{p.sector}',
                    t.raw,
                    t.pick,
                    f'{p.item.tag}／{p.item.index}',
                    p.write or '—',
                    actor or '—',
                    expiry,
                    goal or '—',
                    keys or '—',
                    d.points if d.site else '—',
                    result.gate,
                    *totals,
                )
            )
    document(
        'example',
        '2 先按 D，為什麼一球第 12 步到期，另一球第 18 步？',
        [
            [
                '## 「延取」回 1，先看 2 是否能進 11:3',
                '',
                '重算[2 卡位撿球](pick-example.md)、[7 第 26 輪按 S](steal-example.md)。球員鍵 1、2、3、6、7、8。球的現鍵／前鍵為 2／7，狀態／備份為 1／1。7 提號 3、回值 1，故 7 是 `21:3`、2 是 `22:2`。Game、F=0、K=2、階段 1，dt=.125。另給三組[位置與參考點](jumper-side.md)，各重算提案與回覆，距離都是 1。`jumper-contest` 每組再換兩人先後、是否按鍵、7 舊繪圖段過渡與否。',
                '1. 2 本機，2 隊 0、7 隊 1。**原位** (0,0,6.75)、(0,0,5.75)，由 7 更新 L+356，區 12。前十二步 S 路可清秒，D 路不可。第 13 步即使 2 先按 D 也不讀 20，八列都由 7 觸發授球。',
                '2. **新側**改兩人在 X=−6.75、−5.75，Y=Z=0，L+356 仍取 7，反 X。**另給**則回到原位，但另設 L+356=(0,0,3)、不反 X。兩者皆區 8，兩個清秒點都到。+1868=.125、B+1342=1、U+52 有值，**2 先、有按**才走到 `4BEF80`，首個 21:3 為 7。自這裡把第 13 步改稱第 0 步。',
                '3. 68A4 開，+1916 從 −1 經一次通知得 0。[輸入 5](jumper-attempt.md)，偶，首個 r=1606，即 x≈4.90127。+2412/13 零，不再抽。H+104 與 B+1376 同為 k=10000。單位縮放、模板側目標 (10.5,2.9,0)，[第 15 鍵 ORIGIN](jumper-origin.md) 選 13 或 28。其餘人距 2 分別 4、5、6、3，[7 與 2 相距 1](jumper-pool.md) 不抽偏好。另抽表中 0、1、2 選解。',
                '4. [M 段](jumper-play.md)。7 的舊 D 無過渡，能[改連](jumper-view.md)。2 的 C、D 新段都過渡；7 的 C 當輪先跑新段第 1 步，兩個 D 當輪都先跑舊再讀 J。兩邊後續各只有片尾一筆 1:19，沒有其他插隊。給 [D 按上述鍵序新建，V 在後](jumper-order.md)，各指標有效、解 [共用](jumper-shared.md)。',
            ],
            [
                '## 新側兩例、另給十二例',
                '',
                '沿 C2、C7、B、D2、D7、V 的相關步驟。**另抽不是首個 r 的重用**。「取 D」指 `915D4C` 的 this，不是球權。[形狀算例](jumper-curve.md)給 D2 靜態第 15 鍵或另給 D7 的 XZ、Y=1，不是繪圖實測。`jumper-choice.anchor` 是世界點，`jumper-series.node88` 是模板側三值。',
                *rows,
                '',
                '* 新側中：13 success 0，T=.969211，2 片尾回 1:19 的第 12 步就以 1 超時。新側失：13 fail 0，T=1.003991，下一步才過。後十二列只做**另給**條件的對照。',
                '* 不重連只讓 7 舊 D 有過渡。碰框改選解。未中、只板、晚一拍給 r=1639；先乘則保留 1606，只讓 6AF4 開、L+997 零，乘後補 4.9f。**未中也已經打斷 7**。',
                '* 早一拍給 D2 無過渡；漏通知只測 D2 類別不合，V+1916 原空。`jumper-choice.actor` 是當時 V 回指的人，只有 Dwrite 非空才是實取對象。`jumper-screen` 在未啟動前不列 V+2064，不代表它沒在加。`jumper-series` 組號取當步通知與輸入處理後，B 欄取 B.v23 後；`node88` 是當步 B 更新前的節點欄，持球時不查它。',
                '* [到期](jumper-expiry.md)前 +2024=0，+1395=1，B+1284 仍為 2。未送只把 +1395 給 0。對不上只在 6702 處另給 H+104=10001。畫面擋僅改 UI+257。這些反例不推定寫入來源。',
            ],
            [
                '## 分數是另一組觀察點',
                '',
                '假設 [1007](jumper-relay.md) 的非例外臂、6703、若有 6702 各自依序進入[同一個 Host 的處理段](jumper-score.md)，階段穩定為 1 直到加分、H+264=0、G 另給正、H+100/101=0、隊 0、無修正。若有 6603，另給 Game 收到。H、L、UI 初值都給 8:7。**不推定回覆到達的是哪一步**，沒有把分數寫回前面的逐步表。',
                '「接續」第 5 步 C2 換角色 2，B 讀 .625，D2 才寫起點，V 讀 .125。7 第 9 步、2 第 12 步各回 1:19。第 18 步 C2 到期、B 已從 fin 起步，V 再問 CollBoard、GoalIn，取位卻走 B+1212。若 7 舊 D 有過渡，解的起點可以不同，**到期步和本例三份分數不變**。',
            ],
        ],
        check,
    )
