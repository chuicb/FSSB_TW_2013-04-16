"""Game character pass followed by B.v23. B+1280 is not another name for C+1828."""

from itertools import product
from typing import NamedTuple

from client import instructions, require, row, single, table
from creation_ui import witnesses
from jumper_curve import marker, sample, show
from jumper_notices import timing
from jumper_origin import reflect
from jumper_pool import lookup
from jumper_probe import document
from jumper_release import simulate
from opening_probe import census
from passing_probe import indexed, slots
from pick_ground import samples
from pick_probe import BALL
from steal_probe import flat, number
from step_spatial import ZERO, diff, fmt, scale

TABLES = {
    'jumper-carry': 'start step before1272 queue after1272 before1280 B1280 B1312 B1320',
    'jumper-ball': 'sector list index carry step atom C1828 compare expired beforeB request state B1280 source return sampleTime cache76 B1212',
    'jumper-launch': 'sector list index mirror input88 lastT air cache76 v56first v55 v56last B1072 B1144',
    'jumper-loose': 'sector list index step sinceLoose B1312 B1072 B1144 B1212 velocity contacts key3',
}
DT = 0.125


class Launch(NamedTuple):
    first: tuple  # fin is written even on the air arm
    position: tuple | None
    velocity: tuple | None


def launch(item, anchor=ZERO, cache=None, mirror=False):
    """4E59E4. Finite in this library. The caller supplies a world R and canonical +76 cache, if known."""
    p = reflect(item.finish, mirror)
    if not item.air:
        return Launch(p, p, reflect(item.exit_velocity, mirror))
    if cache is None:
        return Launch(p, None, None)
    t = single(item.duration)
    require(t > 0, 'positive air time')
    adjusted = reflect(cache, mirror)
    return Launch(p, adjusted, flat(scale(diff(adjusted, anchor), single(1 / t))))


class Clocks(NamedTuple):
    state: int
    total: float = 0.0  # 1280 (float)
    loose: float = 0.0  # 1312 (double)
    held: float = 0.0  # 1320 (double)


def advance(old, dt, request=None):
    """Effects on these four fields only. One or no request. ShootOut writes state directly, not request 3."""
    x = old
    if request == 1:
        x = x._replace(state=1, loose=0.0)
    elif request == 2:
        x = Clocks(2, loose=old.loose)
    else:
        require(request in (None, 3), 'unsupported ball transition')
    dt = single(dt)
    if x.state == 1:
        return x._replace(held=x.held + dt)
    require(x.state in (2, 3), 'state 1, 2 or 3')
    return x._replace(total=single(x.total + dt), loose=x.loose + (dt if x.state == 2 else 0))


def carry(initial):
    # Drop in round 5. The sample READ by 2 in round 8 is the one taken at the *end of 7*.
    old = Clocks(1, initial)
    for i in range(5, 10):
        job = {5: 2, 9: 1}.get(i)
        new = advance(old, DT, job)
        yield i, job, old, new
        old = new


class Turn(NamedTuple):
    step: int
    atom: str
    elapsed: float
    probe: float | None
    queued: bool
    before: Clocks
    after: Clocks
    source: str
    ok: bool | None
    cache: tuple | None
    point: tuple | None


def turn(item, state, frame, dt, anchor, cache, *, mirror=False):
    """One C pass (from simulate) and B.v23. A caller can interleave D/V writes between passes."""
    step, atom, _, clock, probe, expired = frame
    before = state._replace(state=3) if atom == 'ShootOut' else state
    state = advance(before, dt, 2 if expired else None)
    via, ok, point = '持球', None, None
    if state.state == 3:
        result = sample(item, state.total, anchor, mirror)
        via, ok, point = result.kind, result.ok, result.point
        if result.cache76 is not None:
            cache = result.cache76
    if expired:
        q = launch(item, anchor, cache, mirror)
        via = '未給76' if q.position is None else '剛體'
        if q.position is not None:
            point = next(samples(q.position, q.velocity, [dt])).result.point
    return Turn(step, atom, clock.elapsed, probe, expired, before, state, via, ok, cache, point)


def path(item, times, initial, dt=DT, anchor=ZERO):
    """No other jobs or changes to R; expiry always queues 2. An unknown air cache stops the probe."""
    state = Clocks(1, initial)
    cache = None
    for frame in simulate(times, item.duration, dt):
        b = turn(item, state, frame, dt, anchor, cache)
        yield b
        state, cache = b.after, b.cache


def verify(c):
    slots(c, BALL, {23: 0x480B30, 48: 0x47CA70, 53: 0x47CBB0, 55: 0x47CC10, 56: 0x47CC40})
    census(
        c,
        {
            0x4811A0: (),
            0x4812D0: (),
            0x480520: (
                0x52CE40,
                0x986009,
                0x994DA0,
                0x99C5F9,
                0x99CACF,
                0x99D438,
                0x99F066,
                0x9A63D7,
                0xA02BA4,
                0xA0C7FF,
            ),
            0xA3A220: (0xA255E6,),
        },
    )
    require(
        [indexed(c, 0x480FF0, i) for i in range(4)] == [0x480BBF, 0x480BD9, 0x480BE6, 0x480BCC],
        'B request dispatch',
    )
    instructions(
        c,
        {
            0x48052C: 'fstp dword ptr [eax + 0x500]',
            0x480569: 'fstp qword ptr [eax + 0x520]',
            0x4806AC: 'fstp qword ptr [eax + 0x520]',
            0x4806D2: 'mov dword ptr [edx + 0x4f8], 1',
            0x480763: 'fstp qword ptr [ecx + 0x528]',
            0x480771: 'fstp dword ptr [edx + 0x500]',
            0x4807FD: 'mov dword ptr [edx + 0x4f8], 2',
            0x48080D: 'add eax, 0x430',
            0x48083B: 'call eax',
            0x480843: 'add ecx, 0x478',
            0x480872: 'call edx',
            0x480AB0: 'push ebp',
            0x480AB1: 'mov ebp, esp',
            0x480AB3: 'push ecx',
            0x480AB4: 'mov dword ptr [ebp - 4], ecx',
            0x480AB7: 'mov esp, ebp',
            0x480AB9: 'pop ebp',
            0x480ABA: 'ret',
            0x480B87: 'call 0x481bd0',
            0x480BB8: 'jmp dword ptr [eax*4 + 0x480ff0]',
            0x480BC5: 'call 0x4806a0',
            0x480BDF: 'call 0x480730',
            0x480BEC: 'call 0x480ab0',
            0x480BFD: 'call 0x481d90',
            0x480C02: 'jmp 0x480b5e',
            0x480C6D: 'cmp dword ptr [edx + 0x4f8], 1',
            0x480C7F: 'fadd qword ptr [eax + 0x528]',
            0x480C8B: 'fstp qword ptr [ecx + 0x528]',
            0x480C91: 'jmp 0x480fdc',
            0x480C9C: 'cmp dword ptr [edx + 0x4f8], 3',
            0x480CA3: 'jne 0x480d01',
            0x480CAB: 'fld dword ptr [eax + 0x500]',
            0x480CB1: 'fadd dword ptr [ebp + 8]',
            0x480CBA: 'fstp dword ptr [ecx + 0x500]',
            0x480CC6: 'cmp dword ptr [edx + 0x518], 0',
            0x480CCD: 'je 0x480cfc',
            0x480CD5: 'add eax, 0x4bc',
            0x480CE2: 'fld dword ptr [ecx + 0x500]',
            0x480CF1: 'mov ecx, dword ptr [edx + 0x518]',
            0x480CF7: 'call 0x5de030',
            0x480CFC: 'jmp 0x480fdc',
            0x480D07: 'cmp dword ptr [eax + 0x4f8], 2',
            0x480D1A: 'fld dword ptr [ecx + 0x500]',
            0x480D20: 'fadd dword ptr [ebp + 8]',
            0x480D29: 'fstp dword ptr [edx + 0x500]',
            0x480D38: 'fadd qword ptr [eax + 0x520]',
            0x480D44: 'fstp qword ptr [ecx + 0x520]',
            0x480DC5: 'call 0x5ce950',
            0x480DFD: 'call eax',
            0x481201: 'fstp dword ptr [eax + 0x500]',
            0x481292: 'fstp dword ptr [ecx + 0x500]',
            0x48135E: 'fstp dword ptr [ecx + 0x500]',
            0xA3A87D: 'fstp dword ptr [edx + 0x500]',
            0x53A35B: 'mov dword ptr [edx + 0x4f8], 3',
        },
    )
    instructions(
        c,
        {
            0x4E59B8: 'push 2',
            0x4E59C6: 'call 0x480650',
            0x4E59D7: 'cmp dword ptr [edx + 0x518], 0',
            0x4E59DE: 'je 0x4e5c8a',
            0x4E59E4: 'push 0',
            0x4E59FF: 'call 0x5de720',
            0x4E5A33: 'mov eax, dword ptr [edx + 0xe0]',
            0x4E5A39: 'call eax',
            0x4E5A4D: 'call 0x5ded00',
            0x4E5A57: 'je 0x4e5c35',
            0x4E5A76: 'call 0x5ddea0',
            0x4E5A9C: 'call 0x5544c0',
            0x4E5AA6: 'jne 0x4e5ab6',
            0x4E5AAE: 'fchs',
            0x4E5AB6: 'push 1',
            0x4E5AD1: 'call 0x5de720',
            0x4E5AD6: 'push 1',
            0x4E5AF1: 'call 0x5de720',
            0x4E5B08: 'fsubr dword ptr [eax]',
            0x4E5B0A: 'fstp dword ptr [ebp - 0x4388]',
            0x4E5B1C: 'fsubr dword ptr [ecx + 4]',
            0x4E5B31: 'fsubr dword ptr [edx + 8]',
            0x4E5B70: 'call 0x5de810',
            0x4E5B86: 'call 0x4781f0',
            0x4E5BA5: 'fldz',
            0x4E5BA7: 'fstp dword ptr [ebp - 0x40b8]',
            0x4E5BE8: 'mov eax, dword ptr [edx + 0xdc]',
            0x4E5BEE: 'call eax',
            0x4E5C2B: 'mov eax, dword ptr [edx + 0xe0]',
            0x4E5C31: 'call eax',
            0x4E5C4E: 'call 0x5de6a0',
            0x4E5C82: 'mov eax, dword ptr [edx + 0xdc]',
            0x4E5C88: 'call eax',
            0x4E5C8A: 'cmp dword ptr [0x11b6aa8], 0',
            0x4E5C91: 'je 0x4e5e8d',
            0x4E5E93: 'movzx eax, byte ptr [edx + 0x6c9]',
            0x4E5E9C: 'je 0x4e5eef',
            0x4E5EF5: 'cmp dword ptr [ecx + 0x5dc], 0xb',
            0x4E5EFC: 'jne 0x4e629b',
            0x4E62A1: 'cmp dword ptr [edx + 0x5dc], 0xc',
            0x4E62A8: 'jne 0x4e63c9',
            0x4E63CF: 'movzx ecx, byte ptr [eax + 0x6c8]',
            0x4E63D8: 'je 0x4e64b4',
        },
    )
    instructions(
        c,
        {
            0x480660: 'add ecx, 0x57c',
            0x480666: 'call 0x481c60',
            0x47CC1A: 'add eax, 0x478',
            0x47CC4A: 'add eax, 0x430',
            0x4781F9: 'fld dword ptr [ebp + 0xc]',
            0x4781FC: 'fld1',
            0x4781FE: 'fdivrp st(1)',
            0x478200: 'fstp dword ptr [ebp - 4]',
            0x478209: 'fmul dword ptr [eax]',
            0x478220: 'fmul dword ptr [edx + 8]',
            0x5DDEAA: 'add eax, 0x58',
            0x5DE6AF: 'call 0x5544c0',
            0x5DE6BE: 'add edx, 0x34',
            0x5DE6D5: 'fchs',
            0x5DE6F6: 'add edx, 0x34',
            0x5DE72F: 'call 0x5544c0',
            0x5DE739: 'jne 0x5de794',
            0x5DE741: 'je 0x5de75c',
            0x5DE746: 'add eax, 0x4c',
            0x5DE75F: 'add ecx, 0x28',
            0x5DE776: 'fchs',
            0x5DE79A: 'je 0x5de7ba',
            0x5DE79F: 'add edx, 0x4c',
            0x5DE7BD: 'add eax, 0x28',
        },
    )
    witnesses(
        c,
        {
            163602: '*(float *)(this + 1280) = 0.0;',
            163660: 'return sub_481C60(this + 351, &a2);',
            163672: '*(double *)(this + 1312) = 0.0;',
            163675: '*(_DWORD *)(this + 1272) = 1;',
            163702: '*(this + 165) = 0.0;',
            163703: '*((float *)this + 320) = 0.0;',
            163823: 'sub_4806A0(this);',
            163826: 'sub_480730((double *)this);',
            163851: '*(double *)(this + 1320) = a2 + *(double *)(this + 1320);',
            163854: '*(float *)(this + 1280) = *(float *)(this + 1280) + a2;',
            163856: 'his + 1304), *(float *)(this + 1280), (float *)(this + 1212));',
            163859: '*(float *)(this + 1280) = *(float *)(this + 1280) + a2;',
            163860: '*(double *)(this + 1312) = a2 + *(double *)(this + 1312);',
            163964: '*((float *)this + 320) = a9;',
            163972: '*((float *)this + 320) = a9;',
            163999: '*(this + 320) = a8;',
            833367: '*(float *)(*(_DWORD *)(this + 136) + 1280) = v54;',
            244545: '*(_DWORD *)(*(_DWORD *)(this + 1488) + 1272) = 3;',
            208325: 'v29 = sub_5DE720(*(_DWORD *)(*((_DWORD *)v61 + 372) + 1304), v128, 0);',
            208331: 'if ( unknown_libname_164(*(_BYTE **)(*((_DWORD *)v61 + 372) + 1304)) != 0 )',
            208336: 'v143[0] = -v143[0];',
            208338: 'v62 = sub_5DE720(*(_DWORD *)(*((_DWORD *)v61 + 372) + 1304), v127, 1);',
            208345: 'b_5DE810((float *)*(_DWORD *)(*((_DWORD *)v61 + 372) + 1304));',
            208346: 'v30 = sub_4781F0(v126, v125, *(float *)&v40);',
            208350: 'v140 = 0.0;',
            208356: 'nt, _DWORD, _DWORD, _DWORD))(**((_DWORD **)v61 + 372) + 224))(',
            208364: 'v31 = sub_5DE6A0(*(_DWORD *)(*((_DWORD *)v61 + 372) + 1304), v124);',
            159281: 'v7 = 1.0 / a3;',
            330703: '*a2 = *(float *)(this + 52);',
            330711: 'v4 = -*(float *)(this + 52);',
            330731: '*a2 = *(float *)(this + 76);',
            330737: '*a2 = *(float *)(this + 40);',
            330757: 'v6 = -v5;',
        },
    )


def report(c, play, pool, origin, record, check):
    verify(c)
    for start in (0, 1):
        for i, job, x, y in carry(start):
            record('jumper-carry', start, i, x.state, job, y.state, x.total, y.total, y.loose, y.held)
    times = timing(play['M'], True, DT)
    carried = list(carry(0))[-1][-1].total
    require(carried == 0.5, '4 loose ticks')
    rows = table('步', 'C 比較', '排', '球', 'B+1280', '走法', '回', 'B+1212')
    for sector, items in ((28, pool[28]), (20, (lookup(pool, 20, 0, 10),))):
        for item in items:
            key = sector, item.tag, item.index
            for initial in (0, carried):
                for r in path(item, times, initial):
                    queue = 2 if r.queued else None
                    result = None if r.ok is None else int(r.ok)
                    moment = r.after.total if r.after.state == 3 else None
                    record(
                        'jumper-ball',
                        *key,
                        initial,
                        r.step,
                        r.atom,
                        number(r.elapsed),
                        number(r.probe),
                        int(r.queued),
                        r.before.state,
                        queue,
                        r.after.state,
                        number(r.after.total),
                        r.source,
                        result,
                        number(moment),
                        show(r.cache),
                        show(r.point),
                    )
                    if key == (28, 'success', 0) and initial and r.step in (4, 5, 12, 13, 14, 17, 18):
                        rows.append(
                            row(
                                r.step,
                                number(r.probe) or '—',
                                queue or '—',
                                r.after.state,
                                r.after.total,
                                r.source,
                                '—' if r.ok is None else result,
                                show(r.point) or '—',
                            )
                        )
            for mirror, anchor in product(range(2), (ZERO, marker(origin))):
                a = reflect(anchor, mirror)
                for t in (None, 0.5, single(item.duration)):
                    cached = None if t is None else sample(item, t, a, mirror).cache76
                    p = launch(item, a, cached, mirror)
                    record(
                        'jumper-launch',
                        *key,
                        mirror,
                        fmt(a),
                        number(t),
                        int(item.air),
                        show(cached),
                        fmt(p.first),
                        show(p.velocity),
                        show(p.position) if item.air else '',
                        show(p.position),
                        show(p.velocity),
                    )
            # Uncontested loose trajectory. For 20:fail:10 only, assume a B flight from time zero.
            v = list(path(item, times, 0))[-1]
            p = launch(item, cache=v.cache)
            for n, x in enumerate(samples(p.position, p.velocity, [DT] * 12)):
                record(
                    'jumper-loose',
                    *key,
                    v.step + n,
                    x.total,
                    x.clock,
                    fmt(p.position),
                    fmt(p.velocity),
                    fmt(x.result.point),
                    fmt(x.result.velocity),
                    len(x.new),
                    sum(abs(h.incoming) > 0.5 for h in x.new),
                )
                if not n:
                    require(v.point == x.result.point, 'same loose tick')
    document(
        'ball',
        '離手第一步，B 已用 .625 秒查曲線',
        [
            [
                '## 舊的半秒從哪來？',
                '',
                '`jumper-carry` 重走[第 5 輪掉球](../pickup.md)：這次排 2 使 `480730` 清 +1280 與 double +1320，第 5 到 8 輪每次 B 加 .125。2 **讀到**的是第 7 輪末 .375 的球，不影響第 8 輪 B 再加一次。',
                '* 第 9 輪消化排 1，`4806A0` 清的是 **double +1312**，不是 float +1280。狀態 1 加 double +1320；`53A290` 直接改 3；`480B30` 見 3 已用 `480CBA` **先加** +1280，有解才呼 [5DE030](jumper-curve.md)，`480CFC` 跳尾不問回值。待辦代號 3 本身到空的 `480AB0`，不要拿它置 3。',
                '* 假設中間無其他寫入。`480520` 會清，有十個直接呼叫點；[觀戰](../peer.md) `A3A87D` 可寫入。`4811A0`、`4812D0` 也可寫，但 E8 直呼各零，不把它們接到 11:3。',
                '下表給 28 success 0、解 +88 三值初置零且**不另改**，C 在前，B 在後。升到 3 和排 2 都在 B 更新之前。C 比較是到期清欄前的值，球欄是 B 更新後。`jumper-ball` 另從 +1280=0 起算，對照五解與一條 air。',
                *rows,
            ],
            [
                '## 掉回 2 時，從哪裡開始？',
                '',
                '1. [到期](jumper-expiry.md)且未提前退：`4E59C6` **先排 2**，有解才從 `4E59FF` 用 `5DE720(0)`、B.v56 把 fin 位置給 B+1072；非 air 用 `5DE6A0`、B.v55 把 fin 速度給 +1144。**不是**從前一步外推的點繼續。`4E5C8A` 後給 6AA8=0、+1737=0、已回組 1、+1736=0 即跳尾。',
                '2. air 改用 `5DE720(1)` 的 +76 覆寫 +1072，初速取 `(該點−起點)×f(1/T)` 再清 Y。兩個輸入都翻回世界側。`jumper-launch` 另給上次成功取樣 t=.5 或 T 和兩種起點；空白表示**未給**。例如 20 fail 10，T=.562996，若 +1280 帶 .5，四次球 3 查詢已全超時，不能從這幾次推出 +76；若 V 指同一解也可能寫它。',
                '3. B 這次消化時 `480730` 重清 +1280，B.v48/v53 抄發射向量，之後球 2 **本輪**就用 .125 做[剛體取樣](pick-ground.md)再交位置。`jumper-loose` 各給 12 步不被取代的條件例；皆由 +1280 零起飛，故 air 有 .5 的 +76。key3 是這步新接地中超速的筆數，不是播出聲數。沒有假設 [6603](jumper-score.md) 何時返回或會否重設。',
            ],
        ],
        check,
    )
