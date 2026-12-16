"""Fixed six-person probes starting after PassIn. Stop scanning at the first in-range entry."""

from functools import partial
from typing import NamedTuple

from client import instructions, require, row, table
from creation_ui import csv, witnesses
from opening_pairs import SIX
from opening_probe import compact
from opening_toss import permitted
from passing_dribble import zone
from passing_example import positions
from passing_finish import finish, select
from passing_inputs import extras
from passing_notices import window
from passing_probe import hx
from passing_ranges import horizontal
from step_apply import apply, repair
from step_bounce import cycle
from step_bounds import clamp, index, rectangles
from step_contact import path, reach, same, space
from step_dash import Dash, late
from step_drop import loose, received, snapshots
from step_energy import Energy, bonus
from step_frame import seconds, visit
from step_heading import heading, initial, vector
from step_keys import transition
from step_meter import Meter, update
from step_odds import verdict
from step_probe import document
from step_rate import playback
from step_render import Visual
from step_render import update as visual_update
from step_result import resolve
from step_spatial import diff, fmt, follow, length
from step_speed import Stats, move
from step_speed import path as pipeline
from step_start import hand

TABLES = {
    'step-six': 'key team atPass localHere start skip581500',
    'step-scan': 'sample tick index key skip distance limit first',
    'step-walk': 'sample tick K key units dt no T56 m before delta candidate first d angle back separated',
    'step-branches': 'sample option tick key Ogroup Ono role path raw B1342 arg callVA L41 Jorder outGroup outNo position C1444 queue B1272 B1284 pos1072 vel1144',
    'step-scene': 'sample tick T56 stepNo position J Dage Dno progress events requested followLimited Dposition',
}
FIELDS = extras(4, True)
DT = seconds(125)
STATS = Stats()


class Run(NamedTuple):
    direction: int
    k: int = 2
    dash: bool = False


RUNS = {'向2': Run(5), '向6': Run(6), '空側': Run(3), '加速': Run(5, 2, True), '版1': Run(5, 1)}


class Option(NamedTuple):
    group: int
    no: int
    raw: tuple = ()
    flag: int = 1


# At contact. Nothing here assigns these extra motions during the earlier pass.
FACE = Option(29, 1, (3604,))
OTHERS = {
    '再過': Option(29, 1, (3605, 3604)),
    '清旗': Option(29, 1, (3605, 3604), 0),
    '兩次未過': Option(29, 1, (3605, 3605)),
    '一般': Option(1, 19, (0, 0)),
    '特例': Option(1, 23),
    '肩': Option(53, 1, (98,)),
    '肩未過': Option(53, 1, (99, 99, 99)),
}


class Step(NamedTuple):
    tick: int
    no: int
    active: bool
    m: float
    before: tuple
    delta: tuple
    direction: tuple
    candidate: tuple
    key: int | None
    jobs: tuple


class Outcome(NamedTuple):
    arm: str
    arg: int | None
    site: int
    requests: tuple
    jobs: tuple
    position: tuple
    role: int = 1


def start(run):
    allowed = permitted(0, False, 0, False, 1, False, True)
    _, _, held = transition((), run.direction, True)
    direction = select(allowed, held)
    end = finish(7, 10, 1, direction is not None, FIELDS[3])
    require(end.before and end.slot == 108, 'pre-write at 51B2A5')
    arm, pc, group, no = apply(end.state, end.no, 1, run.k, 1, end.state, end.no)
    require((arm, pc, group, no) == ('套用', 0x4DB9DC, 2, 16) and hand(group, no, FIELDS) == 2, '7:10 to 2:16')
    _, view, _ = initial(False, False, 0, run.k, 1)
    return no, heading(direction, view, 1, run.k, 1)


def scan(coords, x, k, record):
    """Record only the examined prefix. This probe ends even where the real loop can continue."""
    for i, key in enumerate(SIX, 1):
        if same(0, False, 7, 7, key):
            record(i, key, 1, '', '', 0)
            continue
        d = length(diff(x, coords[key]))
        # The baseline is 1:19 or 29:1. For the two group-53 comparisons we verify the prefix again below.
        limit = reach(29 if key == 2 else 1, k, horizontal(x), 4, 4)
        record(i, key, 0, compact(d), compact(limit), int(d < limit))
        if d < limit:
            return key
    return None


def walk(run, rect, record):
    coords = positions(0, 4.05)
    no, units = start(run)
    d = Dash(2, no, Energy(3, 3))
    meter = Meter()
    x = coords[7]
    u = vector(units)
    for tick in range(1, 12):
        jobs = ((2, no),) if tick == 1 else ()
        active = d.energy.active
        arm = pipeline(d.no, FIELDS)
        require(arm == '持' and repair(2, d.no, FIELDS) == d.no, 'uninterrupted run')
        meter = update(meter, run.k, 4, 1, d.no in FIELDS[4:], DT)
        require(not meter.raised, 'stop before K=1 promotion')
        v = move(x, u, DT, arm, STATS, run.k, bonus(1, 4, active), meter.multiplier)
        u = v.direction
        key = scan(coords, v.position, run.k, partial(record, tick))
        old = d.no
        if key is None:
            require(clamp(rect, v.position) == v.position, 'no boundary before first contact')
            if run.k == 2:
                d, _, commands, *_ = late(d, run.dash, True, DT)
                require(not d.pending and commands in ((), (0,)), 'only enter dash')
                if commands:
                    jobs += ((2, d.no),)
        yield Step(tick, old, active, meter.multiplier, x, v.delta, u, v.position, key, jobs)
        if key is not None:
            return
        x = v.position


def options(key):
    if key == 6:
        return {'同隊': Option(1, 19)}
    require(key == 2, 'opponent 2')
    return {'首過': FACE, **OTHERS}


def decide(s, o):
    """At the first contact, assuming the role-1 arm and stable lookups. Only C sends locally."""
    hit = space(s.candidate, positions(0, 4.05)[s.key], s.direction)
    role = 2 if s.key == 6 else 3
    arm = path(o.group, o.no, role, hit.angle)
    if arm == '角色2退':
        return Outcome(arm, None, 0x490BB7, (30,), (('C', 1, FIELDS[1]),), hit.back)
    if arm == '分離':
        require((o.group, o.no) == (1, 23), 'only the stand exception is sampled here')
        return Outcome(arm, None, 0x49015B, (25,), (), hit.separated)
    v = verdict(arm, [(False, a) for a in o.raw])
    require(len(v.trials) == len(o.raw), 'draws used')
    if v.code == 25:
        return Outcome(arm, None, v.site, (25,), (), hit.separated)
    result = resolve(v.code, o.flag, 2)
    return Outcome(
        arm, v.code, v.site, result.own, tuple((j.who, 4, j.no) for j in result.jobs), hit.back, result.role
    )


def label(jobs):
    return csv(f'{g}:{n}' for g, n in jobs)


def compare(name, run, steps, rect, record):
    s = steps[-1]
    if s.key is None:
        return None, []
    point = positions(0, 4.05)[s.key]
    rows = []
    main = None
    for alternative, o in options(s.key).items():
        for prior in steps:
            if not o.flag:
                require(zone(horizontal(prior.before)) != 12, 'v63 could set B+1342 before contact')
            r = reach(o.group, run.k, horizontal(prior.candidate), 4, 4)
            gap = length(diff(prior.candidate, point))
            require((gap < r) == (prior.tick == s.tick), 'variant must have the same first contact')
        result = decide(s, o)
        if main is None:
            main = result
        group, no = next(((g, n) for owner, g, n in reversed(result.jobs) if owner == 'C'), (2, s.no))
        jobs = csv(f'{owner}{g}:{n}' for owner, g, n in result.jobs)
        end = clamp(rect, result.position)
        role = 2 if s.key == 6 else 3
        ball = list(snapshots(result.arg)) if result.arg else [received()]
        require(result.role == ball[-1].role, 'role at last store')
        queue = ball[1].queued if len(ball) > 1 else ''
        outputs = tuple(map(fmt, loose(run.k, result.position, point))) if queue else ('', '')
        record(
            'step-branches',
            name,
            alternative,
            s.tick,
            s.key,
            o.group,
            o.no,
            role,
            result.arm,
            csv(o.raw),
            o.flag,
            result.arg,
            hx(result.site),
            csv(result.requests),
            jobs,
            group,
            no,
            fmt(end),
            result.role,
            queue,
            ball[-1].state,
            ball[-1].owner,
            *outputs,
        )
        rows.append(
            row(
                alternative,
                f'{o.group}:{o.no}',
                csv(o.raw) or '—',
                o.flag,
                result.arg or '—',
                csv(result.requests),
                jobs or '—',
                f'{end[2]:.6f}',
                ball[-1].state,
            )
        )
    return main, rows


def scene(name, run, steps, main, clips, rect, record):
    """D consumes after the Game loop. Only track the last run clip of the first frame, before any hit J."""
    require(visit(True, DT, 0, 0, 0, 0)[2], 'actor consumes J')
    display = steps[0].before
    vis = Visual()
    events_at = []
    first = steps[0].jobs[-1][1]
    clip = clips[2, first, 'M']
    speed = playback(1, run.k, STATS.run, run.dash)[3]
    w = window(clip.frames, clip.rate, speed, 0.1, True, True)
    t = w.start
    for s in steps:
        events = []
        if s.tick > 1:
            for sub in cycle(w, t, DT, clip.events):
                events.extend(sub.notices)
                t = sub.next
        if 'SnBounce' in events:
            events_at.append(s.tick)
        contact = main if s.key is not None else None
        point = clamp(rect, contact.position if contact else s.candidate)
        jobs = s.jobs + (tuple((g, n) for who, g, n in contact.jobs if who == 'C') if contact else ())
        vis, attempts = visual_update(vis, DT, jobs)
        limited, display = follow(display, point, 6, DT)
        record(
            'step-scene',
            name,
            s.tick,
            int(s.active),
            s.no,
            fmt(point),
            label(jobs),
            s.tick - 1,
            first,
            compact(t),
            csv(events),
            label(attempts),
            int(limited),
            fmt(display),
        )
    return events_at


def report(c, sc, step_clips, record, check):
    instructions(
        c,
        {
            0x51B2A5: 'call 0x52cf00',
            0x51B2F1: 'call eax',
            0x4DF3E6: 'push 1',
            0x4DF3EB: 'call 0x541d90',
            0x541D9B: 'jne 0x541daa',
            0x541DAD: 'mov al, byte ptr [ecx + 0x81d]',
            0x4DF3F9: 'call 0x52cf00',
            0x4DF40A: 'mov eax, dword ptr [edx + 0x18c]',
            0x4DF410: 'call eax',
            0x4852A0: 'call edx',
            0x4855B4: 'call eax',
            0x4855DA: 'call 0x48f5c0',
            0x48613E: 'call 0x486d40',
            0x4861CF: 'call 0x4842e0',
            0xA16EEA: 'call eax',
            0x9198AE: 'call 0xb8ff30',
        },
    )
    witnesses(
        c,
        {
            230785: '332',
            230787: '316',
            230791: '52CF00',
            230793: '432',
            171012: '30',
            171020: '412',
            205801: '541D90',
            205802: '52CF00',
            205803: '396',
        },
    )
    coords = positions(0, 4.05)
    for key in SIX:
        record(
            'step-six',
            key,
            int(key >= 6),
            int(key == 1),
            int(key == 7),
            fmt(coords[key]),
            int(same(0, False, 7, 7, key)),
        )
    rows = []
    cases = []
    rects = rectangles(sc)
    for name, run in RUNS.items():
        rect = rects[index(run.k)]
        steps = list(walk(run, rect, partial(record, 'step-scan', name)))
        _, units = start(run)
        for s in steps:
            hit = space(s.candidate, coords[s.key], s.direction) if s.key else None
            out = (
                (compact(hit.distance), compact(hit.angle), fmt(hit.back), fmt(hit.separated))
                if hit
                else ('',) * 4
            )
            record(
                'step-walk',
                name,
                s.tick,
                run.k,
                run.direction,
                units,
                DT,
                s.no,
                int(s.active),
                compact(s.m),
                fmt(s.before),
                fmt(s.delta),
                fmt(s.candidate),
                s.key,
                *out,
            )
        main, variants = compare(name, run, steps, rect, record)
        events = scene(name, run, steps, main, step_clips, rect, record)
        s = steps[-1]
        rows.append(
            row(
                name,
                run.k,
                run.direction,
                len(steps),
                s.no,
                s.key or '—',
                f'{s.candidate[0]:.4f}',
                f'{s.candidate[2]:.6f}',
                csv(events) or '—',
            )
        )
        if name == '向2':
            cases = variants
        elif name == '向6':
            cases.extend(variants)
    document(
        'example',
        '六人再走一步：同一輪能先掉球，再有 SnBounce 嗎？',
        [
            [
                '## 持球人與本機條件都改成 7',
                '',
                '承接[傳球通過例](passing-example.md)的六個座標、[球更新後](passing-events.md)鍵 7/1、狀態 1/4。**另設本機** +104=7、隊 1，不假設傳球使同一台的本機鍵改變。K=2、房型 F=0、非回放、階段 1、+1384=1、+1428=4、角色 1、+1540 非零、+836=0。方向已按住，7:10 在第一輪收到片尾。`11B6AA8` 開、v83 可取，L+792=2、視角資料 byte V=1。',
                '',
                '按[更新順序](step-frame.md)，每輪 125 ms，P52/56/68=50/40/50，P596=0，起始 T56 關、體力與上限 3。只推 7，其他人固定；沒有其他輸入、插隊、校正或額外回呼改寫。向 2 用 ←，向 6 用 →，另以 ↑ 往空側。加速例只在[後段](step-dash.md)再給 43 持續按住，版 1 例只改 K。',
                *table('例', 'K', '方向', '末輪', '該步號', '首位', '候選 X', '候選 Z', '拍球輪'),
                *rows,
                '',
                '只查 `48F5C0` 角色 1 到**第一個進距離門**為止，空側查 11 輪，不代表函式一定就此返回。`step-scan` 僅列已查的前綴。碰 2 的基準是 29:1、角色 3；6 是 1:19、角色 2，**同隊不等於略過**。R=.45，+836 都是零。L+356 參考點取原點供計算，非宣稱本版實際籃架座標。',
            ],
            [
                '## 改一次條件，分清本機號和呼叫引數',
                '',
                '以下只代向 2 與向 6 的末步。碰撞能力四值 50、S61/F9/F58 關、`11B68A4` 關、未配對、[每次測試都給偶數時鐘](step-odds.md)。肩例另給 O 位置 4、測試時 C+2248≤1。引數是 `4DCCC0` 收到的號；v41 是本機門通過時交 L 的號，**不等於收到的號**。J 順序含另一人的寫入。球欄只推到處理排入的整數。',
                *table('例', '對方組:號', 'raw', 'B1342', '引數', 'v41', 'J 順序', '末 Z', '球'),
                *cases,
                '',
                '清旗例把 B+1342=0 當作輸入，不是由碰撞清掉。逐輪以起步前座標比原點，均未達[區域 12](step-drop.md) 的設旗條件；改遠參考點就不一定。',
                '',
                '給定無其他人改寫。向 2 的首過例，7 的位置退 .1，C+1444 改 2；到 B.v23 取出 2 才改 B+1272。鍵仍是 7。特例卻直接拉到 Z=5.85，僅交 25。向 6 交 30，`4DF3EB` 取 +2077，排的是 1:14。',
            ],
            [
                '## 第五輪兩件事都能發生',
                '',
                '只看每條路的基準例。M 清單，D 已登記且能取 J，第一輪視作有前段、以 .1 過渡掛入新段，後續無靜音、偏移、額外通知寫入。`step-scene` 的 Dage 是**掛入後**已更新輪數，progress 是該段這輪的末值（若有換段，取換段前）；requested 列 D 此次的選名嘗試。',
                '',
                '向 2 在第 5 輪先有[碰撞與排球](step-drop.md)，B 先處理狀態，之後 D 仍能更新上一段 2:16 第 4 次、過 [SnBounce](step-bounce.md)，**然後**才取 4:10。此例沒有用音效當碰撞原因，也沒假定 4:10 播完。加速例第 1 輪可排兩個跑步號，這裡只追當輪末段。',
            ],
        ],
        check,
    )
