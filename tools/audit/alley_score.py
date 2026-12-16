"""Join one PassIn to one expiry. The earlier 6:19 test outranks the pair-specific 6:20 calls."""

from itertools import product
from typing import NamedTuple

from alley_aim import GOAL_ARM, choose_one
from alley_clock import run
from alley_finish import finish
from alley_link import jump, notices, step
from alley_probe import SHOTS, document
from alley_rate import rate
from alley_window import cases as windows
from assist_ball import Ball
from assist_extra import jumps
from assist_probe import display
from assist_records import Shot, due, game, release
from client import instructions, require, row, single, table
from court_queue import reset_exceptions
from creation_ui import csv, witnesses
from gauge_cues import first, style
from gauge_points import result, save
from jumper_ball import Clocks, advance
from jumper_draw import resolve
from jumper_probe import TICK
from jumper_route import follow
from jumper_score import Host, award, copies, request
from passing_probe import hx
from pick_award import Possession
from steal_probe import number
from step_probe import reals

TABLES = {
    'alley-judge': 'shot atGroup current B1344 held sign air me test site tag6 v88 previous points body7070 sec queue',
    'alley-score': 'case window m j pos passIn accept atAlley no rate raw first1360 redo value sector mode slot air T out end due group current held BafterOut tag6 v88 arg v86 peer6703 points body7070 lastState backup',
    'alley-run': 'case step dt events old1272 oldHeld 1737 1738 1828 1724 probe expired launch held flag group role pending mid1272 new1272 backup after1344 afterHeld',
    'alley-host': 'case at1007 at6702 H104 oldScore b2 b3 b4 decision pass nextScore delivered atUI',
}
LABELS = {0x4E4446: 19, 0x4E47B8: 20, 0x4E4885: 14, 0x4E56D3: 17}


def cue(pair, shot, b, *, air=False):
    if shot.value != shot.reference:
        return None if air else 17
    g, n = pair
    require((g == 11 and n in SHOTS) or pair == (1, 19), 'current group at expiry')
    return first(style(g, n, int(n == 142), shot.points), b.flag and b.held < 3, 0, enabled=False)


def judgment(c, pair, shot, b, air, me=2):
    """F=0, K=2, +1395 set, 6AEC on but S3616 off; no auxiliary. Stable reads up to 480650(2)."""
    local, former = me == 2, me == 1
    require(me in (1, 2, 7) and b.keys.key == 2 and b.keys.state == 3, 'owner and shot state at decision')
    _, n = pair
    tag = cue(pair, shot, b, air=air)
    # For K=2 the group-1/2/35 block behind 4E4B16 is skipped. Both 1 and 11 differ from 18.
    take = jumps(2, shot, local, former, b, 0, 1, True, False, False)
    if tag == 20:
        take.difference_update((0x4E47AA, 0x4E47E3))
        if n in GOAL_ARM:
            take.add(0x4E4798)
    if tag is None:
        take.add(0x4E56C1)
    direct = list(follow(c.asm(TICK), 0x4E4392, 0x4E59CB, take))
    seen = {p for p, *_ in direct}
    label = seen & LABELS.keys()
    require([LABELS[p] for p in label] == ([] if tag is None else [tag]), 'expiry label')
    q = due(game(2), shot, local, True, b.keys.prev, former, b.held, b.flag, 0)
    require(q.tag == (tag == 19) and q.v88 == (0x4E44E3 in seen) and q.queue == 2, 'assist gate')
    require(seen & {0x4E4E20, 0x4E57BC, 0x4E4FF7, 0x4E58BF} == {q.peer, q.v110} - {None}, 'points and counts')
    require(not seen & {0x4E4B31, 0x4E4B40, 0x4E4B4F} and direct[-1][0] == 0x4E59C6, 'non 18 and 480650')
    require(len({0x4E5671, 0x4E59A2} & seen) == 1, '24 seconds')
    return q, tag, hx(next(iter(label), None))


class Bookend(NamedTuple):
    old: Ball
    live: Ball
    after: Ball
    role: int


def play(start, series, dt):
    """start = before B on the handoff tick. Drain the expiry request *after* the direct state 3 store."""
    b = start
    dual = Clocks(1, held=start.held)
    require(start.keys.state == 1 and not start.keys.pending, 'holding at Alleyoop')
    role = 1
    for f in series:
        old = b
        if 'ShootOut' in f.atoms:
            b = b.shoot()
            role = 2
            dual = dual._replace(state=3)
        if f.expired:
            require(role == 2, 'release before expiry')
            b = b.queue(2)
        after = b.advance(dt)
        dual = advance(dual, dt, 2 if f.expired else None)
        require((after.keys.state, after.held) == (dual.state, dual.held), 'B clocks')
        yield Bookend(old, b, after, role)
        b = after


class Case(NamedTuple):
    name: str = '末一步'
    pos: int = 0
    raw: int = 0
    redraw: int | None = None
    choose: int = 0
    pref: int = 0


CASES = {
    '早按': Case('接按住'),
    '框點': Case(),
    '換投': Case(pos=2),
    '換投短': Case(pos=2, choose=3),
    '長二': Case('長二', 5),
    '鉤射': Case('鉤射', 3),
    '三分': Case('三分'),
    '三分失投': Case('三分', raw=32767),
    '三分氣球': Case('三分', raw=32767, pref=3),
    '框點失投': Case(raw=32767),
    '清後重測': Case(raw=32767, redraw=0),
    '步長倍': Case('無過渡'),
}


def join(c, name, case, clips, views, book, samples, clock, record):
    m, n, dt, *_ = windows()[case.name]
    plan, ticks = samples[case.name]
    k = ticks[-1]
    require(k.begin and n == 1 and k.before.keys == Possession(2, 1, 1, 4), 'entry and previous key')
    (armed,) = (x.i for x in ticks if x.used)
    j = jump(m)
    a = finish(j, case.pos, 6.5 if j == 42 else 1.5)
    view = views[a.no, 'M']
    power = rate(a.no, pos=case.pos, r=view.radius)
    probes = [(False, case.raw)]
    if case.redraw is not None:
        probes.append((False, case.redraw))
    selection = resolve(10000, power.result, iter(probes), again=case.redraw is not None)
    shot = Shot(selection.final, 10000, power.points, 40)
    _, mode, item = choose_one(
        view, book, shot.value, case.choose, raw20=None if a.no in GOAL_ARM else case.pref
    )
    pushes = notices(clips[11, a.no, 'M'], dt, transition=0)
    series = tuple(run(a.no, pushes, dt, item.duration))
    if item.tag == 'success' and not item.index and dt == 1 / 16:
        require(series == clock[a.no, 'M'], 'relative and joined clock')
    balls = tuple(play(k.before, series, dt))
    require(balls[0].after == k.after, 'same handoff step')
    for f, y in zip(series, balls, strict=True):
        u = f.clock
        record(
            'alley-run',
            name,
            k.i + f.step,
            dt,
            csv(f.atoms),
            y.old.keys.state,
            y.old.held,
            int(u.armed),
            int(u.active),
            number(u.elapsed),
            number(u.limit),
            number(f.probe),
            int(f.expired),
            int('ShootOut' in f.atoms),
            y.live.held,
            int(y.live.flag),
            f.group,
            y.role,
            csv(y.live.keys.pending),
            y.live.keys.state,
            y.after.keys.state,
            y.after.keys.backup,
            int(y.after.flag),
            y.after.held,
        )
    out = step(pushes, 'ShootOut')
    last = series[-1]
    b = balls[-1]
    pair = (11, a.no) if last.group == 11 else (1, 19)
    launch = release(game(2), shot, True, power.mark)
    q, sub, _ = judgment(c, pair, shot, b.live, item.air)
    held = b.live.held
    require(
        held == (k.i + out - plan.first) * single(dt) and held == balls[out].old.held,
        'hold through step before release',
    )
    require(
        launch.launch and q.tag == (item.tag == 'success') and b.after == Ball(Possession(2, 1, 2, 3)),
        'expiry and drain',
    )
    after = balls[out].after.keys.state
    record(
        'alley-score',
        name,
        case.name,
        m,
        j,
        case.pos,
        plan.first,
        armed,
        k.i,
        a.no,
        number(power.result),
        case.raw,
        selection.first,
        case.redraw,
        shot.value,
        view.index,
        mode,
        item.index,
        int(item.air),
        item.duration,
        k.i + out,
        k.i + len(pushes),
        k.i + last.step,
        *pair,
        held,
        after,
        sub,
        int(q.v88),
        q.arg,
        hx(launch.v86),
        launch.peer,
        q.points,
        csv(q.body),
        b.after.keys.state,
        b.after.keys.backup,
    )
    return (
        row(
            name,
            a.no,
            plan.first,
            k.i,
            k.i + out,
            held,
            after,
            k.i + last.step,
            ':'.join(map(str, pair)),
            display(sub),
            display(q.arg),
            csv(q.body),
        ),
        shot,
        q,
    )


def verify(c):
    require(not set(SHOTS) & set(reset_exceptions(c)), '1007 reset')
    instructions(
        c,
        {
            0x4B5BD3: 'mov dword ptr [edx + 0x5c8], 0x28',
            0x4E4392: 'movzx edx, byte ptr [ecx + 0x7e8]',
            0x4E439B: 'je 0x4e43c7',
            0x4E43DF: 'mov eax, dword ptr [eax + 0x550]',
            0x4E43E5: 'cmp eax, dword ptr [edx + 0x560]',
            0x4E43EB: 'jne 0x4e568c',
            0x4E4408: 'movzx eax, byte ptr [edx + 0x540]',
            0x4E4411: 'je 0x4e464b',
            0x4E4423: 'fld qword ptr [0x111e348]',
            0x4E4429: 'fcomp qword ptr [edx + 0x528]',
            0x4E4434: 'jne 0x4e464b',
            0x4E443A: 'push 0',
            0x4E443C: 'push 0x13',
            0x4E443E: 'push 6',
            0x4E4446: 'call 0x49b2a0',
            0x4E44E3: 'call eax',
            0x4E46AB: 'call 0x53e870',
            0x4E46B5: 'je 0x4e4788',
            0x4E478E: 'call 0x53ece0',
            0x4E4798: 'jne 0x4e47ac',
            0x4E47A0: 'call 0x53eca0',
            0x4E47AA: 'je 0x4e47c2',
            0x4E47AC: 'push 0',
            0x4E47AE: 'push 0x14',
            0x4E47B0: 'push 6',
            0x4E47B8: 'call 0x49b2a0',
            0x4E4879: 'push 0',
            0x4E487B: 'push 0xe',
            0x4E487D: 'push 6',
            0x4E4885: 'call 0x49b2a0',
            0x4E4B0F: 'cmp dword ptr [ebp - 0x41f0], 1',
            0x4E4B16: 'jne 0x4e4dca',
            0x4E4E20: 'call 0xa37650',
            0x4E4FAA: 'mov eax, dword ptr [edx + 0x5c8]',
            0x4E4FF7: 'call eax',
            0x4E561A: 'jne 0x4e5631',
            0x4E5671: 'mov dword ptr [0x1188620], 0x18',
            0x4E56B7: 'call 0x5ded00',
            0x4E56C1: 'jne 0x4e5754',
            0x4E56C7: 'push 0',
            0x4E56C9: 'push 0x11',
            0x4E56CB: 'push 6',
            0x4E56D3: 'call 0x49b2a0',
            0x4E57BC: 'call 0xa37650',
            0x4E5883: 'mov ecx, dword ptr [eax + 0x5c8]',
            0x4E58BF: 'call eax',
            0x4E594B: 'jne 0x4e5962',
            0x4E59A2: 'mov dword ptr [0x1188620], 0x18',
            0x4E59B8: 'push 2',
            0x4E59C6: 'call 0x480650',
        },
    )
    reals(c, {0x4E4423: 3})
    witnesses(
        c,
        {
            186711: '1480',
            208052: '1376',
            208057: '17',
            208109: '1320',
            208111: '19',
            208120: '1288',
            208587: '20',
            208605: '14',
            842631: '65C0 = 3',
        },
    )


def report(c, clips, views, book, samples, clock, record, check):
    verify(c)
    for n, retired, (flag, held), (v, air), me in product(
        SHOTS, (0, 1), ((1, 0.5), (1, 3), (0, 0.5)), ((10000, 0), (0, 0), (0, 1)), (2, 1, 7)
    ):
        pair = (1, 19) if retired else (11, n)
        shot = Shot(v, 10000, 2 + int(n == 142), 40)
        b = Ball(Possession(2, 1, 3, 4), held, bool(flag))
        q, tag, site = judgment(c, pair, shot, b, air, me)
        test = style(*pair, int(pair[1] == 142), shot.points) if v and tag != 19 else None
        record(
            'alley-judge',
            n,
            *pair,
            flag,
            held,
            int(bool(v)),
            air,
            me,
            hx(test),
            site,
            tag,
            int(q.v88),
            q.arg,
            q.points,
            csv(q.body or ()),
            24,
            q.queue,
        )
    rows = []
    hosts = []
    for name, case in CASES.items():
        cells, shot, q = join(c, name, case, clips, views, book, samples, clock, record)
        rows.append(cells)
        for (at, now), ref in product(((0, 0), (0, 1), (1, 0), (2, 2)), (10000, 9999)):
            v = result(q.points, save(1007, shot.points, at), now)
            a = award(request(Host(key=ref)), v.base, shot.value, v.extra)
            ui = copies(a.after.totals).ui if a.ok else (8, 7)
            record(
                'alley-host',
                name,
                at,
                now,
                ref,
                '8:7',
                *v,
                a.gate,
                int(a.ok),
                csv(a.after.totals),
                int(a.ok),
                csv(ui),
            )
            if name in ('框點', '三分', '三分氣球') and (ref == 10000 or not at and not now):
                hosts.append(row(name, at, now, ref, *v, a.gate, ':'.join(map(str, ui))))
    document(
        'score',
        '空接投進，多數例子先問的卻是助攻 19',
        [
            [
                '## 離手步，球先是 3，更新完可能只見 2',
                '',
                '從[實際趕上的步](alley-window.md)接[選號](alley-finish.md)與[到期鐘](alley-clock.md)。以下是各自獨立的 M 清單例。K=2，持球鍵/前鍵 2/1，投者本機，C+1384=1、+1395 有，+2024 無、+1480 保持 40，F=0，階段 1，隊 0。6A24/6AA8 關，無輔助物件與額外插入。',
                '',
                '另給[選解頁](alley-aim.md)的位置、尺度和[率式頁](alley-rate.md)能力，位置碼取 0（換投 2、長二 5、鉤射 3）。無人，全部偶比較、B+1376=10000；首測原數 0，失投、氣球、清後重測給 32767，重測才另給 +2412 與 0。偏好、序輸入 0，氣球偏好給 3，換投短取序 3。',
                *table(
                    '例',
                    '號',
                    '入',
                    '接力',
                    '出',
                    '持球秒',
                    '出後球',
                    '到期',
                    '現組號',
                    '6',
                    '前鍵給 v88',
                    '7070',
                ),
                *rows,
                '',
                '持球秒從 PassIn 當步起加，止於 ShootOut **前**一步，之後到期讀同一值。`53A35B` 直改 3，不排 3。`4E59C6` 排 2，稍後才[消化](assist-ball.md)。框點第 24 步：**當步既直寫 3，又排 2**，收尾 B+1276=3、+1272=2、+1320=0、+1344=0。不能用收尾旗代還未排 2 時的旗。',
            ],
            [
                '## 命中與聲音分開',
                '',
                'B+1360 與 +1376 相等，先問 B+1344 且 +1320<3；過則 `4E4446` 問 **6:19**。否則才看[八測](gauge-cues.md)。若仍在 11:53…56/64 就問 **6:20**，若 11:142 或已換 1:19 則問 14（無替代）。`alley-judge` 刻意另給剛好 3、清旗、不同現組，**不說正常接到這幾球會等三秒**。不等且非 air 問 17，air 略；不等兩例都可交 0。',
                '',
                '19 仍非傳者一定加次。表給投者自己，v88 交的是前鍵，v110 第三數按 `40 → 0`，不是依組 11 的號或 S+3609。按[本版計次](assist-records.md)，`game(2)` 正常初置的 S+3616 不開，列呼叫不算進 T。[聲音](alley-sound.md)還有 24 的入口與 SnAlleyoop。',
            ],
            [
                '## Host 另過一關',
                '',
                '六個號都不在 1007 的[重置例外](jumper-relay.md)。另給 Host 65C0=3，8:7、G=40、階段 1、H+100/101=0，6703 在 6702 前；通過且更新到畫面。保存與當下指[作用值](gauge-points.md)，不從 6:19/20 推得。',
                *table('例', '保存時', '當下', 'H104', 'b2', 'b3', 'b4', 'Host', '畫面'),
                *hosts,
                '',
                'Host 核的是 **H+104**。9999 只改 Host 比較讀值，不改已在投者端問過的 19。氣球即使 b3 已保存也先被 b2 零擋下。這裡只列靜態條件，無實際連線或交付假設以外的保證。',
            ],
        ],
        check,
    )
