"""Crossed curve boundaries on the V clock. Status, assignment and consumption are separate."""

from collections import Counter
from typing import NamedTuple

from client import instructions, require, row, single, table
from creation_ui import csv, witnesses
from jumper_curve import axes, evaluate
from jumper_origin import reflect
from jumper_probe import EDGES, document
from opening_probe import census, string
from passing_ranges import neighbor
from solutions import render_tag
from steal_probe import number
from step_probe import reals
from step_spatial import diff, fmt, length, vec

TABLES = {
    'jumper-edge': 'sector list index segment mirror dt end x last air nominal tag derivative nextSpeed deltaV norm',
    'jumper-window': 'sector list index point old new limit low high count segments names',
    'jumper-cross': 'sector list index dt tick old new n segment tag norm',
    'jumper-frequency': 'dt solutions segments reported blanks doubles maxInTick CollRim CollBoard GoalIn DunkGoalIn DunkNoGoal',
}
DUNK = 'DunkGoalIn', 'DunkNoGoal'
GOAL = 'GoalIn'
RIM = 'CollRim'
BOARD = 'CollBoard'


def tag(sector, success, air, last, x):
    if last and sector == 0:
        return DUNK[0 if success else 1]
    if last and success:
        return GOAL
    if abs(single(single(x) - single(10.68))) < 0.02:
        return BOARD
    return '' if air else RIM


class Edge(NamedTuple):
    x: float
    before: tuple
    after: tuple
    delta: tuple
    name: str

    @property
    def norm(self):
        return length(self.delta)


def edge(sector, item, i, mirror=False):
    q = item.segments[i]
    dt = single(q.dt)
    last = i + 1 == len(item.segments)
    before = vec(2 * a * dt + b for a, b, _ in axes(q))
    after = reflect(item.exit_velocity, mirror) if last else vec(b for _, b, _ in axes(item.segments[i + 1]))
    x = evaluate(q, dt)[0]
    return Edge(x, before, after, diff(after, before), tag(sector, item.tag == 'success', item.air, last, x))


def window(item, old, now):
    """The range enumerated by the 5DE830 sequence (a6=0,1,…). The two end tests differ."""
    old, now = single(old), single(now)
    require(now >= old, 'ordered V times')
    if old > single(item.duration):
        return range(0)
    lo, hi = 0, len(item.segments)
    left = single(-0.0001)
    for i, q in enumerate(item.segments):
        right = q.total32
        if left <= old <= right:
            lo = i
        if left <= now < right:
            hi = i
            break
        left = right
    return range(lo, hi)


def advance(item, now, dt):
    # The old bound is recovered by subtraction, not taken directly from the previous V value.
    dt = single(dt)
    new = single(now + dt)
    old = single(new - dt)
    return old, new, window(item, old, new)


def sweep(item, dt):
    require(single(dt) > 0, 'positive V increment')
    now = 0.0
    for i in range(1, 1025):
        old, now, edges = advance(item, now, dt)
        if old > single(item.duration):
            return
        if edges:
            yield i, old, now, edges
    raise ValueError('finite V probe')


def boundaries(item):
    """Analytical windows, including exact end and gaps; not claiming these are rendered frame times."""
    limit = single(item.duration)
    total = item.segments[-1].total32 if item.segments else 0.0
    yield '全', 0, max(total, limit)
    yield '到T', 0, limit
    yield '從T', limit, single(limit + 0.125)
    yield '從S', total, single(total + 0.125)
    if total:
        yield '到S', neighbor(total, -1), total
        yield '過S', neighbor(total, 1), single(total + 0.125)
    if len(item.segments) > 1:
        s = item.segments[0].total32
        yield '到接縫', 0, s
        yield '從接縫', s, total


def verify(c):
    census(c, {EDGES: (0x914DB8,)})
    require(
        [string(c, a) for a in (0x5DEBBB, 0x5DEC08, 0x5DEC4A, 0x5DEC95, 0x5DECB6)] == [*DUNK, GOAL, BOARD, RIM],
        '5DE830 tags',
    )
    instructions(
        c,
        {
            0x914D33: 'fld dword ptr [eax + 0x810]',
            0x914D39: 'fadd dword ptr [ebp + 8]',
            0x914D42: 'fstp dword ptr [ecx + 0x810]',
            0x914D4E: 'cmp dword ptr [edx + 0x77c], 0',
            0x914D55: 'je 0x9154d3',
            0x914D5B: 'mov dword ptr [ebp - 0x54], 0',
            0x914D62: 'lea ecx, [ebp - 0x60]',
            0x914D65: 'call 0x44f120',
            0x914D71: 'mov eax, dword ptr [ebp - 0x54]',
            0x914D74: 'push eax',
            0x914D7C: 'fld dword ptr [ecx + 0x810]',
            0x914D8B: 'fld dword ptr [edx + 0x810]',
            0x914D91: 'fsub dword ptr [ebp + 8]',
            0x914D94: 'fstp dword ptr [ebp - 0x284]',
            0x914DA1: 'fstp dword ptr [esp]',
            0x914DA4: 'lea eax, [ebp - 0x6c]',
            0x914DA8: 'lea ecx, [ebp - 0x60]',
            0x914DAB: 'push ecx',
            0x914DB2: 'mov ecx, dword ptr [edx + 0x77c]',
            0x914DC2: 'je 0x9154b3',
            0x914E04: 'mov eax, dword ptr [ebp - 0x54]',
            0x914E07: 'add eax, 1',
            0x914E0A: 'mov dword ptr [ebp - 0x54], eax',
            0x9154AE: 'jmp 0x914d71',
            0x9154BF: 'call 0x4476b0',
            0x9154CE: 'call 0x447650',
            0x9154DF: 'cmp dword ptr [edx + 0x4f8], 2',
        },
    )
    instructions(
        c,
        {
            0x5DE83F: 'fld dword ptr [ebp + 0x10]',
            0x5DE848: 'fld dword ptr [eax + 4]',
            0x5DE84B: 'fcompp',
            0x5DE84F: 'test ah, 5',
            0x5DE852: 'jp 0x5de85b',
            0x5DE854: 'xor al, al',
            0x5DE875: 'fld dword ptr [0x1086ed0]',
            0x5DE885: 'mov dword ptr [ebp - 0xc], 0',
            0x5DE899: 'mov edx, dword ptr [ecx + 0x6c]',
            0x5DE8A8: 'mov dword ptr [ebp - 0x10], eax',
            0x5DE925: 'je 0x5de999',
            0x5DE936: 'fadd dword ptr [ecx]',
            0x5DE938: 'fstp dword ptr [ebp - 0x18]',
            0x5DE93B: 'fld dword ptr [ebp - 0x18]',
            0x5DE93E: 'fld dword ptr [ebp + 0x10]',
            0x5DE941: 'fcompp',
            0x5DE943: 'fnstsw ax',
            0x5DE945: 'test ah, 0x41',
            0x5DE948: 'jp 0x5de95f',
            0x5DE94A: 'fld dword ptr [ebp - 0x24]',
            0x5DE94D: 'fld dword ptr [ebp + 0x10]',
            0x5DE950: 'fcompp',
            0x5DE952: 'fnstsw ax',
            0x5DE954: 'test ah, 1',
            0x5DE957: 'jne 0x5de95f',
            0x5DE959: 'mov edx, dword ptr [ebp - 0x28]',
            0x5DE95C: 'mov dword ptr [ebp - 0xc], edx',
            0x5DE95F: 'fld dword ptr [ebp - 0x18]',
            0x5DE962: 'fld dword ptr [ebp + 0x14]',
            0x5DE965: 'fcompp',
            0x5DE967: 'fnstsw ax',
            0x5DE969: 'test ah, 5',
            0x5DE96C: 'jp 0x5de985',
            0x5DE96E: 'fld dword ptr [ebp - 0x24]',
            0x5DE971: 'fld dword ptr [ebp + 0x14]',
            0x5DE974: 'fcompp',
            0x5DE976: 'fnstsw ax',
            0x5DE978: 'test ah, 1',
            0x5DE97B: 'jne 0x5de985',
            0x5DE97D: 'mov eax, dword ptr [ebp - 0x28]',
            0x5DE980: 'mov dword ptr [ebp - 0x10], eax',
            0x5DE983: 'jmp 0x5de999',
            0x5DE988: 'add ecx, 1',
            0x5DE991: 'fstp dword ptr [ebp - 0x24]',
            0x5DE994: 'jmp 0x5de8d9',
            0x5DE999: 'mov edx, dword ptr [ebp - 0x10]',
            0x5DE99C: 'sub edx, dword ptr [ebp - 0xc]',
            0x5DE99F: 'cmp dword ptr [ebp + 0x18], edx',
            0x5DE9A2: 'jge 0x5decc9',
            0x5DE9A8: 'mov eax, dword ptr [ebp - 0xc]',
            0x5DE9AB: 'add eax, dword ptr [ebp + 0x18]',
            0x5DE9AE: 'mov dword ptr [ebp - 0x2c], eax',
            0x5DE9F5: 'jge 0x5dea13',
            0x5DEA1F: 'fld dword ptr [edx + 4]',
            0x5DEA25: 'fmul dword ptr [eax]',
            0x5DEA2A: 'fmul dword ptr [ecx]',
            0x5DEA2F: 'fld dword ptr [edx + 8]',
            0x5DEA35: 'fmul dword ptr [eax]',
            0x5DEA37: 'faddp st(1)',
            0x5DEA3C: 'fadd dword ptr [ecx + 0xc]',
            0x5DEA3F: 'fstp dword ptr [ebp - 0x44]',
            0x5DEA91: 'fld dword ptr [edx + 4]',
            0x5DEA94: 'fmul qword ptr [0x111e350]',
            0x5DEA9D: 'fmul dword ptr [eax]',
            0x5DEAA2: 'fadd dword ptr [ecx + 8]',
            0x5DEAA5: 'fstp dword ptr [ebp - 0x50]',
            0x5DEABF: 'fstp dword ptr [ebp - 0x4c]',
            0x5DEAD9: 'fstp dword ptr [ebp - 0x48]',
            0x5DEAEE: 'add ecx, 1',
            0x5DEAF1: 'cmp ecx, dword ptr [ebp - 0xa8]',
            0x5DEAF7: 'jl 0x5deb1b',
            0x5DEB03: 'call 0x5de6a0',
            0x5DEB41: 'fld dword ptr [eax + 8]',
            0x5DEB4A: 'fld dword ptr [ecx + 0x14]',
            0x5DEB53: 'fld dword ptr [edx + 0x20]',
            0x5DEB59: 'lea eax, [ebp - 0x50]',
            0x5DEB64: 'lea ecx, [ebp - 0x38]',
            0x5DEB67: 'call 0x477f30',
            0x5DEB71: 'mov dword ptr [edx], ecx',
            0x5DEB76: 'mov dword ptr [edx + 4], ecx',
            0x5DEB7C: 'mov dword ptr [edx + 8], eax',
        },
    )
    instructions(
        c,
        {
            0x5DEB85: 'cmp dword ptr [ecx + 0xc], 0',
            0x5DEB89: 'jne 0x5debcd',
            0x5DEB91: 'call 0x5ddfb0',
            0x5DEB9C: 'jne 0x5debcd',
            0x5DEBB6: 'cmp dword ptr [ebp - 0x2c], edx',
            0x5DEBB9: 'jne 0x5debcd',
            0x5DEBC3: 'call 0x4459c0',
            0x5DEBD3: 'cmp dword ptr [eax + 0xc], 0',
            0x5DEBDF: 'call 0x5ddfb0',
            0x5DEBE9: 'jne 0x5dec1a',
            0x5DEC06: 'jne 0x5dec1a',
            0x5DEC10: 'call 0x4459c0',
            0x5DEC20: 'call 0x5ddfb0',
            0x5DEC2B: 'jne 0x5dec59',
            0x5DEC45: 'cmp dword ptr [ebp - 0x2c], edx',
            0x5DEC48: 'jne 0x5dec59',
            0x5DEC52: 'call 0x4459c0',
            0x5DEC59: 'fld dword ptr [ebp - 0x44]',
            0x5DEC5C: 'fsub qword ptr [0x1086ea8]',
            0x5DEC62: 'fstp dword ptr [ebp - 0xe0]',
            0x5DEC74: 'call 0xfe0e92',
            0x5DEC7C: 'fstp dword ptr [ebp - 0xf0]',
            0x5DEC88: 'fcomp qword ptr [0x1086ea0]',
            0x5DEC90: 'test ah, 5',
            0x5DEC93: 'jp 0x5deca4',
            0x5DEC9D: 'call 0x4459c0',
            0x5DECAA: 'call 0x5ded00',
            0x5DECB4: 'jne 0x5decc3',
            0x5DECBE: 'call 0x4459c0',
            0x5DECC3: 'mov al, 1',
            0x5DECC9: 'xor al, al',
        },
    )
    reals(c, {0x5DE875: -0.0001, 0x5DEA94: 2, 0x5DEC5C: single(10.68), 0x5DEC88: 0.02})
    witnesses(
        c,
        {
            330816: 'if ( *(float *)(this + 4) < (double)a4 )',
            330822: 'v31 = -0.0001f;',
            330826: 'v36 = *(_DWORD *)(this + 108);',
            330835: 'v34 = v34 + *(float *)(LODWORD(v38) + 8);',
            330836: 'if ( a4 <= (double)v34 && a4 >= (double)v31 )',
            330838: 'if ( a5 < (double)v34 && a5 >= (double)v31 )',
            330849: 'if ( a6 >= v36 - v37 )',
            330851: 'v29 = a6 + v37;',
            330870: ' *(float *)(LODWORD(v38) + 8) + *(float *)(LODWORD(v38) + 16);',
            330873: 'if ( v29 + 1 < *(_DWORD *)(this + 108) )',
            330885: 'v7 = sub_5DE6A0(this, v16);',
            330890: 'v8 = sub_477F30(&v26, v15, v22);',
            330894: 'B0((_BYTE *)this) == 1 && v29 == *(_DWORD *)(this + 108) - 1 )',
            330910: 'if ( unknown_libname_164((_BYTE *)this) == 0 )',
            330923: 'return 1;',
            695547: '*((float *)this + 516) = *((float *)this + 516) + a2;',
            695657: 'v129 = 0;',
            695663: '9), (int)v127, v126, v42, *((float *)this + 516), v129) == 0 )',
            695680: '++v129;',
        },
    )


def report(c, pool, record, check):
    verify(c)
    deltas = (0.125, 0.0625, 0.016)
    stats = {dt: Counter() for dt in deltas}
    rows = table('28 的解', 'V 第幾次', '舊秒', '新秒', 'n', '段', '事件', 'ΔV 長')
    for sector, items in pool.items():
        for item in items:
            key = sector, item.tag, item.index
            edges = [edge(sector, item, i) for i in range(len(item.segments))]
            for i, q in enumerate(item.segments):
                last = i + 1 == len(edges)
                nominal = render_tag(sector, item.tag == 'success', item.air, last, q.end[0])
                for mirror in range(2):
                    e = edge(sector, item, i, mirror)
                    require(e.name == nominal, 'unshifted tag agreement')
                    record(
                        'jumper-edge',
                        *key,
                        i,
                        mirror,
                        q.dt,
                        number(q.total32),
                        number(e.x),
                        int(last),
                        int(item.air),
                        nominal,
                        e.name,
                        fmt(e.before),
                        fmt(e.after),
                        fmt(e.delta),
                        number(e.norm),
                    )
            for point, a, b in boundaries(item):
                w = window(item, a, b)
                record(
                    'jumper-window',
                    *key,
                    point,
                    number(a),
                    number(b),
                    number(single(item.duration)),
                    w.start,
                    w.stop,
                    len(w),
                    csv(w),
                    csv(edges[i].name or '未寫' for i in w),
                )
            for dt, stats_row in stats.items():
                stats_row['total'] += 1
                stats_row['segments'] += len(edges)
                seen = set()
                for tick, a, b, w in sweep(item, dt):
                    stats_row['max'] = max(stats_row['max'], len(w))
                    for n, i in enumerate(w):
                        e = edges[i]
                        stats_row['reported'] += 1
                        stats_row['doubles'] += i in seen
                        stats_row[e.name] += 1
                        seen.add(i)
                        record(
                            'jumper-cross', *key, dt, tick, number(a), number(b), n, i, e.name, number(e.norm)
                        )
                        if sector == 28 and dt == 0.125:
                            rows.append(
                                row(
                                    f'{item.tag} {item.index}',
                                    tick,
                                    number(a),
                                    number(b),
                                    n,
                                    i,
                                    e.name,
                                    number(e.norm),
                                )
                            )
                require(len(seen) == len(edges), 'uncovered curve in fixed sweeps')
    totals = table(
        'dt', '解', '段', '回 1', '未寫', '重複', '一步最多', '框', '板', 'GoalIn', 'DunkGoalIn', 'DunkNoGoal'
    )
    for dt, s in stats.items():
        values = [
            s[k] for k in ('total', 'segments', 'reported', '', 'doubles', 'max', RIM, BOARD, GOAL, *DUNK)
        ]
        record('jumper-frequency', dt, *values)
        totals.append(row(dt, *values))
    document(
        'edges',
        '第 14 次 V 更新，可以一次跨過三段',
        [
            [
                '## 一步有幾個事件？',
                '',
                '限 [V 普通路](jumper-view.md)，+1916 指定一解且不變，+2064 從 0 起每次加 .125。`914DB8` 在問位置**之前**，可從 n=0 把同一時間窗重問到回 0。以下不要求 [B 在 3](jumper-ball.md)、V 模式在 2，或 [6702](jumper-expiry.md) 有送。',
                *rows,
                '',
                '1. 新秒 `b=f(V+2064+dt)`，舊秒 `a=f(b−dt)`，**不是直接保留上一步**。`5DE830` 先問 a>T 才退，b 可以超過 T。',
                '2. `jumper-window`：low 初 0，high 初段數；首段下界 L=−.0001f，S 是逐段累加。順掃，L≤a≤S 覆寫 low，L≤b<S 寫 high 並停，否則下段 L=S。每次 n<high−low 才回 1，段號 low+n。故 b 在接縫已算前段，a 在內接縫則被下段覆寫。這跟[位置在接縫的取法](jumper-curve.md)不同。',
                '3. **末端例外**：a=S末 且 a≤T，沒有下一段覆寫，仍可再次報末段。若 S末<a≤T，low 反而停在 0。例如 12 success 2，給 `從T` 會從段 0 開始。這些是獨立比較例，不說每局都取得到。',
            ],
            [
                '## 回 1 不代表一定寫字串',
                '',
                '`jumper-edge` 用每段自身 dt 算末 x，不套 +88，ΔV 是下一段一次項（末段改取 `5DE6A0`）減本段末導數 `f(2a·dt+b)`。反側只見末段的 fin 速度反 X，不把整條 ΔV 反轉。標籤依 [sector、成功、末段和 x](solutions.md)，框板門用 `abs(f(x−10.68f)) < .02` 才是板。未平移 898 段與十進位標籤逐一相符。',
                '`jumper-cross` 對全庫每筆**獨立從零**、只算事件，固定一個 dt 到舊秒超過 T。未寫的 15 個是 air，均一段；`44F120` 在每輪窗外初始化一次空字串，不能當作另一種聲音。',
                *totals,
                '',
                '* .125 的最大窗是 25 fail 4 第 10 次，段 1…12。**.016 多一筆**是 1 fail 4 唯一的段。第 2 次 b 等於 T=.032f，第 3 次回算 a 是前一個 float，兩次都報 `CollRim`。不需兩次選解，也不表示有兩球。',
                '* 這些是回值和字串的計數，不是實播次數。[V 的三次字串比較與聲音鍵](jumper-sounds.md)只接其中一部分。',
            ],
        ],
        check,
    )
