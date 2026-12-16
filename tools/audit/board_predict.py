"""Trace the result of 50E260 up to (not through) the call to 50ED70."""

from itertools import product
from typing import NamedTuple

from board_direction import Facing, facing
from board_probe import SEND, TRY, document
from board_reach import Check, Opponent, Stats, Tests, measure, opponent, reach
from client import instructions, require, row, single, table
from creation_ui import csv, witnesses
from jumper_curve import Sample, sample, show
from jumper_origin import GOAL, reflect
from jumper_pool import lookup
from opening_probe import direct, string
from passing_probe import hx, slots
from passing_ranges import neighbor
from passing_timing import LISTS
from pick_probe import BALL
from releases import query_time
from steal_counter import near
from steal_probe import distance, number
from step_probe import reals
from step_spatial import fmt, vec

TABLES = {
    'board-calls': 'target caller callVA',
    'board-plan': 'sector list index tag air duration clock clip query t delta status world',
    'board-approach': 'case local F kind C2240 B1272 B1276 B1360 B1338 B1339 B1346 B1347 sector index B1212 C1212 path ret write16 query t status forecast use chosen direction flag C1612 codes sendVA',
    'board-tipped': 'goalX selfX gap y D Y side flag',
}


class Actor(NamedTuple):
    point: tuple
    team: int = 0
    role: int = 2
    forward: tuple = (-1, 0, 0)
    stats: Stats = Stats()
    turned: tuple | None = None  # only for 30→16
    kind: int = 1
    blocked: bool = False  # C2240


class Read(NamedTuple):
    point: tuple
    clock: float  # B+1312 double
    state: int = 2
    backup: int = 3
    value: int = 0  # B+1360
    f1338: int = 0
    f1339: int = 0
    f1346: int = 0
    f1347: int = 0
    f1348: int = 0


class Prediction(NamedTuple):
    q: float
    time: float
    result: Sample


def query(clips, tag):
    return query_time(clips[16, 1, tag][0].event_time('TipIn'))


def forecast(item, clock, q, mirror):
    """A nonnegative loose clock and a positive query offset. This path asks beyond the curve."""
    require(clock >= 0 and q > 0, 'rebound time inputs')
    limit = single(item.duration)
    t = single(limit + clock + single(q))
    require(t > limit, 'extrapolation only')
    return Prediction(single(q), t, sample(item, t, mirror=mirror))


def tipped(goal, player, point, limit):
    side = near(player, goal).side
    cap = single(limit.radius * single(0.6))
    top = max(limit.height, single(3.1)) + single(0.6)  # no intervening spill
    gap = distance(player, point)
    ok = gap < cap and single(3.4) < single(point[1]) < top and side
    return gap, cap, top, side, ok


class Attempt(NamedTuple):
    path: str
    ret: int
    site: int | None = None
    direction: int | None = None
    flag: int | None = None
    probe: Prediction | None = None
    source: str = ''
    point: tuple | None = None
    facing: Facing | None = None
    other: Check | None = None
    angle: float | None = None
    gap: float | None = None
    tests: Tests | None = None

    @property
    def wrote16(self):
        return self.source != ''

    @property
    def saved(self):
        return self.point if self.flag else None

    @property
    def codes(self):
        if self.other and self.other.blocked:
            return (7,)
        return self.tests.codes if self.tests else ()


def attempt(actor, b, goal, item, q, *, mirror=True, others=(), local=True, mode=0):
    """F is 'mode'. Require stable reads of actor, ball, manager and the old solution."""
    if not local:
        return Attempt('非本機', 0)
    if not b.f1347 and (item is None or b.value or b.state in (1, 3)):
        return Attempt('先退', 0, 0x50E505, 1, 0)
    if actor.blocked:
        return Attempt('2240', 0, 0x50E52C, 0, 0)
    extra = bool((item and item.air) or b.f1339)
    limit = reach(actor.stats, extra)
    current = vec(actor.point)
    if b.f1338 == 1:
        p = vec(b.point)
        _, _, _, _, ok = tipped(goal, current, p, limit)
        face = facing(current, p, actor.forward, actor.turned)
        return Attempt('撥出', 1, 0x50E710, face.direction, int(ok), source='當下', point=p, facing=face)
    # With 1347 set, a null solution can get this far without a defined sample in the reviewed code.
    require(item is not None, 'no point defined in the ordinary arm')
    probe = forecast(item, b.clock, q, mirror)
    return judge(actor, b, goal, probe, limit, extra, others, mode)


def judge(actor, b, goal, probe, limit, extra, others=(), mode=0):
    """From 50E7D8; a supplied in-curve return is a separate branch test, not a generated forecast."""
    now = bool(extra or (b.backup == 1 and b.state == 2) or b.f1346)
    p = vec(b.point) if now else probe.result.point
    require(p is not None and probe.result.ok is not None, 'defined sample')
    face = facing(actor.point, p, actor.forward, actor.turned)
    base = Attempt(
        '普通',
        1,
        0x50EC98,
        face.direction,
        0,
        probe,
        '當下' if now else '外推' if not probe.result.ok else '段內',
        p,
        face,
    )
    if mode == 0x40002 and not actor.kind:
        return base._replace(path='模式', site=0x50E916)
    if probe.result.ok:
        return base._replace(path='回非零', site=0x50E958)
    other = opponent(actor.team, others, actor.point, goal, p)
    if other.blocked:
        return base._replace(path='卡位', site=0x50EAC9, ret=0, other=other)
    a, gap, tests = measure(actor.point, goal, p, limit)
    return base._replace(other=other, angle=a, gap=gap, tests=tests, flag=int(all(tests)))


def verify(c, record):
    slots(c, BALL, {35: 0x47C800})
    direct(
        c,
        'board-calls',
        {
            SEND: (
                0x50E4F4,
                0x50E505,
                0x50E52C,
                0x50E6FB,
                0x50E710,
                0x50E916,
                0x50E943,
                0x50E958,
                0x50EAB6,
                0x50EAC9,
                0x50EC83,
                0x50EC98,
                0x973E85,
            )
        },
        record,
    )
    require(string(c, 0x50E71A) == 'TipIn', 'query atom')
    require(
        [p for p, op, s in c.asm(TRY) if s.startswith('byte ptr [ebp - 0x29],')] == [0x50E473], 'constant arm'
    )
    instructions(
        c,
        {
            0x50E2EE: 'call 0x5813c0',
            0x50E2F8: 'jne 0x50e301',
            0x50E2FA: 'xor al, al',
            0x50E2FC: 'jmp 0x50ec9f',
            0x50E470: 'fstp dword ptr [ebp - 0x24]',
            0x50E473: 'mov byte ptr [ebp - 0x29], 0',
            0x50E483: 'cmp dword ptr [eax + 0x518], 0',
            0x50E48A: 'je 0x50e4cb',
            0x50E498: 'cmp dword ptr [edx + 0x550], 0',
            0x50E49F: 'jne 0x50e4cb',
            0x50E4AD: 'cmp dword ptr [ecx + 0x4f8], 3',
            0x50E4B4: 'je 0x50e4cb',
            0x50E4C2: 'cmp dword ptr [eax + 0x4f8], 1',
            0x50E4C9: 'jne 0x50e511',
            0x50E4D7: 'movzx eax, byte ptr [edx + 0x543]',
            0x50E4DE: 'test eax, eax',
            0x50E4E0: 'jne 0x50e511',
            0x50E4E2: 'movzx ecx, byte ptr [ebp - 0x29]',
            0x50E4E6: 'test ecx, ecx',
            0x50E4E8: 'je 0x50e4fb',
            0x50E4FB: 'push 0',
            0x50E4FD: 'push 1',
            0x50E50A: 'xor al, al',
            0x50E517: 'movzx eax, byte ptr [edx + 0x8c0]',
            0x50E520: 'je 0x50e538',
            0x50E522: 'push 0',
            0x50E524: 'push 0',
            0x50E531: 'xor al, al',
            0x50E545: 'mov dword ptr [ecx + 0x5dc], 0x10',
            0x50E55B: 'movzx ecx, byte ptr [eax + 0x53a]',
            0x50E562: 'cmp ecx, 1',
            0x50E565: 'jne 0x50e71a',
        },
    )
    instructions(
        c,
        {
            0x50E58B: 'mov eax, dword ptr [edx + 0x8c]',
            0x50E591: 'call eax',
            0x50E5A7: 'fcomp qword ptr [0x107f3c0]',
            0x50E5BA: 'fstp dword ptr [ebp - 0x24]',
            0x50E5FA: 'call 0x53a560',
            0x50E5FF: 'fstp dword ptr [ebp - 0x40]',
            0x50E605: 'fmul qword ptr [0x107e940]',
            0x50E60B: 'fstp dword ptr [ebp - 0x30]',
            0x50E611: 'cmp dword ptr [ecx + 0xc], 0x40002',
            0x50E620: 'cmp dword ptr [edx + 0x568], 0',
            0x50E629: 'mov dword ptr [ebp - 0x14], 0',
            0x50E630: 'fld dword ptr [ebp - 0x40]',
            0x50E633: 'fld dword ptr [ebp - 0x30]',
            0x50E636: 'fcompp',
            0x50E638: 'fnstsw ax',
            0x50E63A: 'test ah, 0x41',
            0x50E63D: 'jne 0x50e69c',
            0x50E63F: 'fld dword ptr [ebp - 0x24]',
            0x50E642: 'fadd qword ptr [0x107e940]',
            0x50E648: 'fld dword ptr [ebp - 0x38]',
            0x50E64B: 'fcompp',
            0x50E64D: 'fnstsw ax',
            0x50E64F: 'test ah, 5',
            0x50E652: 'jp 0x50e69c',
            0x50E654: 'fld dword ptr [ebp - 0x38]',
            0x50E657: 'fcomp qword ptr [0x107f3b0]',
            0x50E65D: 'fnstsw ax',
            0x50E65F: 'test ah, 0x41',
            0x50E66A: 'call 0x53bdf0',
            0x50E67C: 'add ecx, 0x64c',
            0x50E693: 'mov dword ptr [ebp - 0x14], 1',
            0x50E69C: 'mov dword ptr [ebp - 0x14], 0',
            0x50E6DF: 'call 0x53ba50',
            0x50E6E7: 'movzx eax, byte ptr [ebp - 0x29]',
            0x50E709: 'push eax',
            0x53BE28: 'fcomp qword ptr [0x111e340]',
            0x53BE38: 'fadd qword ptr [0x107e420]',
            0x53BE52: 'call 0x477f30',
            0x53BE5A: 'fcomp qword ptr [0x111e340]',
            0x53BE62: 'test ah, 5',
            0x53BE7C: 'fadd qword ptr [0x107f628]',
            0x53BE96: 'call 0x477f30',
            0x53BE9E: 'fcomp qword ptr [0x111e340]',
            0x53BEA6: 'test ah, 5',
        },
    )
    instructions(
        c,
        {
            0x50E71A: 'push 0x107f3a8',
            0x50E722: 'call 0xb323e0',
            0x50E749: 'push 1',
            0x50E74B: 'push 0x10',
            0x50E753: 'call 0x534cf0',
            0x50E758: 'fstp dword ptr [ebp - 0x28]',
            0x534D2E: 'call 0x43e550',
            0x534D65: 'call 0xb3b450',
            0x534D6A: 'fstp dword ptr [ebp - 0x20]',
            0x534D70: 'fadd qword ptr [0x107dda8]',
            0x534D76: 'fstp dword ptr [ebp - 0x24]',
            0x50E762: 'mov byte ptr [ebp - 0x41], 0',
            0x50E772: 'cmp dword ptr [edx + 0x518], 0',
            0x50E78D: 'call 0x5de810',
            0x5DE81A: 'fld dword ptr [eax + 4]',
            0x50E792: 'fstp dword ptr [ebp - 0x20]',
            0x50E799: 'fld dword ptr [ebp - 0x20]',
            0x50E7A8: 'fadd qword ptr [ecx + 0x520]',
            0x50E7AE: 'fadd dword ptr [ebp - 0x28]',
            0x50E7B1: 'fstp dword ptr [ebp - 0x9c]',
            0x50E7B7: 'fld dword ptr [ebp - 0x9c]',
            0x50E7BE: 'fstp dword ptr [esp]',
            0x50E7D3: 'call 0x5de030',
            0x50E7D8: 'mov byte ptr [ebp - 0x41], al',
            0x50E7E7: 'cmp dword ptr [edx + 0x518], 0',
            0x50E800: 'movzx edx, byte ptr [ecx + 0x53b]',
            0x50E809: 'jne 0x50e86a',
            0x50E81D: 'call 0x5ded00',
            0x50E827: 'jne 0x50e86a',
            0x50E835: 'cmp dword ptr [ecx + 0x4fc], 1',
            0x50E84A: 'cmp dword ptr [eax + 0x4f8], 2',
            0x50E85F: 'movzx eax, byte ptr [edx + 0x542]',
            0x50E868: 'je 0x50e8a1',
            0x50E888: 'mov eax, dword ptr [edx + 0x8c]',
            0x50E88E: 'call eax',
            0x50E890: 'mov ecx, dword ptr [eax]',
            0x50E892: 'mov dword ptr [ebp - 0x3c], ecx',
            0x50E895: 'mov edx, dword ptr [eax + 4]',
            0x50E898: 'mov dword ptr [ebp - 0x38], edx',
            0x50E89B: 'mov eax, dword ptr [eax + 8]',
            0x50E89E: 'mov dword ptr [ebp - 0x34], eax',
            0x50E8A7: 'add ecx, 0x448',
            0x50E8DE: 'call 0x53ba50',
            0x50E8E9: 'cmp dword ptr [ecx + 0xc], 0x40002',
            0x50E8F8: 'cmp dword ptr [edx + 0x568], 0',
            0x50E901: 'mov dword ptr [ebp - 0x14], 0',
            0x50E91B: 'jmp 0x50ec9d',
            0x50E920: 'movzx edx, byte ptr [ebp - 0x41]',
            0x50E924: 'test edx, edx',
            0x50E926: 'je 0x50e962',
            0x50E928: 'mov dword ptr [ebp - 0x14], 0',
            0x50E92F: 'movzx eax, byte ptr [ebp - 0x29]',
            0x50E933: 'test eax, eax',
            0x50E935: 'je 0x50e94a',
            0x50E951: 'push eax',
            0x50E95D: 'jmp 0x50ec9d',
            0x50EAA4: 'movzx eax, byte ptr [ebp - 0x29]',
            0x50EAC2: 'push ecx',
            0x50EACE: 'xor al, al',
            0x50EC68: 'mov dword ptr [ebp - 0x14], 0',
            0x50EC6F: 'movzx ecx, byte ptr [ebp - 0x29]',
            0x50EC91: 'push ecx',
            0x50EC9D: 'mov al, 1',
        },
    )
    instructions(
        c,
        {
            0x5DE03F: 'fld dword ptr [ebp + 8]',
            0x5DE048: 'fld dword ptr [eax + 4]',
            0x5DE052: 'jp 0x5de127',
            0x5DE061: 'fsub dword ptr [ecx + 4]',
            0x5DE06C: 'fld dword ptr [0x1079e80]',
            0x5DE080: 'add edx, 0x28',
            0x5DE09F: 'add ecx, 0x34',
            0x5DE0A2: 'call 0x487c60',
            0x5DE0B6: 'fmul qword ptr [0x107ab40]',
            0x5DE0BC: 'fmul dword ptr [ebp - 0x20]',
            0x5DE0D6: 'call 0x4e0eb0',
            0x5DE0E0: 'call 0x487cb0',
            0x5DE0E7: 'call 0x487cb0',
            0x5DE108: 'call 0x5544c0',
            0x5DE112: 'jne 0x5de120',
            0x5DE119: 'fchs',
            0x5DE120: 'xor al, al',
            0x5DE5FB: 'mov al, 1',
            0x5DE62B: 'xor al, al',
        },
    )
    reals(
        c,
        {
            0x50E5A7: single(3.1),
            0x50E605: single(0.6),
            0x50E642: single(0.6),
            0x50E657: single(3.4),
            0x53BE38: single(0.3),
            0x53BE7C: single(-0.3),
            0x534D70: single(0.1),
            0x5DE06C: -9.8,
            0x5DE0B6: 0.5,
        },
    )
    witnesses(
        c,
        {
            224888: 'if ( !sub_5813C0(v41, this) )',
            224909: 'if ( (*(_DWORD *)(*(_DWORD *)(this + 1488) + 1304) == 0',
            224910: '|| *(_DWORD *)(*(_DWORD *)(this + 1488) + 1360) != 0',
            224911: '|| *(_DWORD *)(*(_DWORD *)(this + 1488) + 1272) == 3',
            224912: '|| *(_DWORD *)(*(_DWORD *)(this + 1488) + 1272) == 1)',
            224913: '&& *(_BYTE *)(*(_DWORD *)(this + 1488) + 1347) == 0 )',
            224915: 'sub_50ED70((void *)this, 1, 0);',
            224920: 'sub_50ED70((void *)this, 0, 0);',
            224924: '*(_DWORD *)(this + 1500) = 16;',
            224925: 'if ( *(_BYTE *)(*(_DWORD *)(this + 1488) + 1338) == 1 )',
            224950: '000238418579 && v33 > 3.4000000953674316 && sub_53BDF0(this) )',
            224975: 'v19 = sub_B323E0(&v23, "TipIn");',
            224977: 'v4 = sub_534CF0((int *)this, 16, 1u, *v19);',
            224984: 'v18 = v40 + *(double *)(*(_DWORD *)(this + 1488) + 1312) + v38;',
            224986: 'WORD *)(*(_DWORD *)(this + 1488) + 1304), v18, (float *)&v32);',
            224991: '276) == 1 && *(_DWORD *)(*(_DWORD *)(this + 1488) + 1272) == 2',
            225009: 'if ( *(_DWORD *)(v42 + 12) == 262146 && *(_DWORD *)(this + 1384) == 0 )',
            225015: 'if ( v30 != 0 )',
            225021: 'sub_50ED70((void *)this, v44, v43);',
            225056: 'return 0;',
            225099: 'sub_50ED70((void *)this, v44, v43);',
            225100: 'return 1;',
            330658: 'v56 = a2 - *(float *)(this + 4);',
            330660: '*(float *)&v57[1] = -9.8f;',
            330666: 'v5 = sub_487CB0(v4, v35, (float *)(this + 40));',
            330671: '*a3 = -*a3;',
            330672: 'return 0;',
            330777: 'return *(this + 1);',
            330937: 'return *(this + 8);',
            245433: 'return v4[0] < 0.0;',
            245439: 'return v5[0] >= 0.0;',
        },
    )


def report(c, pool, board_clips, record, check):
    verify(c, record)
    count = 0
    for sector, items in pool.items():
        for item, tag in product(items, LISTS):
            clip = board_clips[16, 1, tag][0]
            probe = forecast(item, 0.0, query(board_clips, tag), True)
            v = probe.result
            require(v.kind == '外推' and not v.ok, 'positive TipIn lookahead')
            record(
                'board-plan',
                sector,
                item.tag,
                item.index,
                tag,
                int(item.air),
                item.duration,
                0,
                clip.key,
                number(probe.q),
                number(probe.time),
                number(v.u),
                int(v.ok),
                show(v.point),
            )
            count += 1
    require(count == 822, 'forecast inventory')
    goal = reflect(GOAL, True)
    item = lookup(pool, 13, 0, 0)
    a = Actor((-9.25, 0, 0))
    b = Read((-9.0, 3.0, 0.1), 0.125)
    q = query(board_clips, 'M')
    rows = table('例', '分路', '回', '先寫 16', '位置來源', '方向', '交旗', '交給 50ED70')
    for label, who, ball, s, options in (
        ('早一輪', a, b._replace(state=3), 13, {}),
        ('無解', a, b, None, {}),
        ('已中', a, b._replace(value=10000), 13, {}),
        ('非本機', a, b, 13, {'local': False}),
        ('受限', a._replace(blocked=True), b, 13, {}),
        ('普通', a, b, 13, {}),
        ('遠', a._replace(point=(-6.75, 0, 0)), b, 13, {}),
        ('他人', a, b, 13, {'others': (Opponent(7, 1, 30, (-9.75, 0, 0)),)}),
        ('模式', a._replace(kind=0), b, 13, {'mode': 0x40002}),
        ('前態1', a, b._replace(backup=1), 13, {}),
        ('1339', a, b._replace(f1339=1), 13, {}),
        ('1346', a, b._replace(f1346=1), 13, {}),
        ('air', a, b, 5, {}),
        ('撥出', a._replace(kind=0), b._replace(f1338=1, point=(-9.4, 3.5, 0)), 13, {'mode': 0x40002}),
        ('保護', a, b._replace(state=1, f1347=1), 13, {}),
    ):
        sol = lookup(pool, 5, 0, 7) if s == 5 else item if s is not None else None
        if s == 5:
            require(sol.air, 'air example')
        t = attempt(who, ball, goal, sol, q, **options)
        probe = t.probe
        record(
            'board-approach',
            label,
            int(options.get('local', True)),
            options.get('mode', 0),
            who.kind,
            int(who.blocked),
            *ball[2:8],
            ball.f1347,
            s,
            sol.index if sol else None,
            fmt(ball.point),
            fmt(who.point),
            t.path,
            t.ret,
            int(t.wrote16),
            number(q) if probe else None,
            number(probe.time) if probe else None,
            int(probe.result.ok) if probe else None,
            show(probe.result.point) if probe else '',
            t.source,
            show(t.point),
            t.direction,
            t.flag,
            show(t.saved),
            csv(t.codes),
            hx(t.site),
        )
        rows.append(
            row(
                label,
                t.path,
                t.ret,
                int(t.wrote16),
                t.source or '—',
                t.direction if t.site else '—',
                t.flag if t.site else '—',
                hx(t.site) or '—',
            )
        )
    for flip, x, y in product((0, 1), (9.5, 10.8, 11.0), (3.4, neighbor(3.4, 1), 3.8, 4.2)):
        gx = reflect(GOAL, flip)
        here = reflect((x, 0, 0), flip)
        gap, d, h, side, ok = tipped(gx, here, (here[0], y, 0.25), reach(Stats()))
        record('board-tipped', gx[0], here[0], number(gap), number(y), number(d), h, int(side), int(ok))
    document(
        'predict',
        '回 0 才繼續：用 16:1 問未來的球',
        [
            [
                '## `50E260` 到哪個呼叫點',
                '',
                '只看[4C71D0](board-gate.md)來的這一支。`50E473` 清區域 byte `[ebp−29h]`，按這個值列實行臂；`board-calls` 包含全部直接呼叫點，另有 `973C10`，不當成這裡的流程。**回**是 50E260 的 AL；**交旗**是送入 50ED70 的末參數，兩者可以相反。',
                *rows,
                '',
                '分支算例非逐步資料。通常 C=(-9.25,0,0) 朝 −X，J=R=50、修正零。另給 B=(-9,3,.1)、+1312=.125、解 13 fail 0、反 X、L+356=(-10.5,2.9f,0)。他人列給異隊組 30 在 (−9.75,0,0)；air 改 5 fail 7。C1612 只列**本次寫入**，不寫不表示原值為零。',
                '* 非本機在 `5813C0` 退。+1347 零且無解、+1360 非零、球 3 或球 1 任一成立，先交 (1,0)。再看 C+2240，非零交 (0,0)。**都還沒寫 16**。之後才寫 C+1500=16，沒有一併選新號。+1347 開而缺解，若落普通臂未定取樣，不填座標。',
                '* +1338 **恰為 1** 直接用當下球。D 改 f(D×.6f)，上限 max(Y,3.1f)+.6f，距離嚴格小於 D、球高嚴格在 3.4f 與上限之間，另過 `53BDF0`（目標 X 非正時自己 X > 目標 X−.3f；正時 ≤ 目標 X+.3f）。`50E629` 的模式清零在此可被 `50E693` 蓋回 1。`board-tipped` 含界外輸入，僅測比較。',
            ],
            [
                '## 一份查詢，三個不同的時間',
                '',
                '`50E749/74B` 固定推 1 和 16。用**提案人**清單取 [TipIn](board-clips.md)，Q=f(f(原秒)+.1f)。M 約 .2，F 約 .23333335。`50E78D` 取 T=解+4，`t=f(T+B[+1312]雙精度+Q)`，不是 B+1280 或 C+1848。',
                '* 全 411 筆解 × 兩份清單，另給 B+1312=0 已全數 t>T；同 T、Q 下非負時鐘不會令 t 變小。這只證明取樣臂，**不說每條解都能越過上面的門**。`5DE030` 回 0 但按 `u=f(t−T)`，從 fin 和末速加重力外推，最後按當次管理器決定翻 X。不處理地板，與[球的剛體更新](pick-ground.md)不同。',
                '* 有解且 air／+1339／（備份 1 且球 2）／+1346 任一成立，覆取 B.v35。`50E7D8` 存下的 AL 沒被取代。先[定方向](board-direction.md)，F=0x40002 且 kind=0 或 AL 非零分別交 0，不跑[兩關](board-reach.md)。上表不偽造非零命中。',
                '* [選碼時仍可把 0 改 1 或 1 改 0](board-style.md)。到這裡還沒見 Host 或通知。',
            ],
        ],
        check,
    )
