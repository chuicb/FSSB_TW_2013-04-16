"""Finite 5CE950 samples. Rebuild from launch, including old impacts, before filtering the contact list."""

from math import isfinite, sqrt
from typing import NamedTuple

from client import instructions, require, row, single, table
from creation_ui import witnesses
from opening_probe import compact, string
from passing_ranges import neighbor
from pick_probe import document
from pick_space import FLOOR, G, limits
from step_probe import reals
from step_spatial import ZERO, fmt, plus, scale, vec

TABLES = {
    'pick-roots': 'label a b c small large left chosen',
    'pick-impacts': 'cross elapsed beforeY beforeVy left trialY small large dt at xyz incoming outgoing stop',
    'pick-terminal': 'label y vy t endY endVy hits stopped',
    'pick-fold': 'K axis value speed min max steps inside resultSpeed',
}
BOUNCE = single(-0.64)
STOP = single(0.01)


class Contact(NamedTuple):
    # The comparison at 5CEFC8 is BEFORE the store to the node at 5CEFFA.
    moment: float
    point: tuple
    incoming: float
    outgoing: float

    @property
    def stopped(self):
        return abs(self.outgoing) < STOP


class Flight(NamedTuple):
    point: tuple
    velocity: tuple
    crossings: tuple


def roots(a, b, c):
    a, b, c = vec((a, b, c))
    if a == 0:
        return (single(-c / b),) * 2 if b else None
    d = single(b * b - 4 * a * c)
    if d < 0:
        return None
    s = single(sqrt(d))
    return tuple(sorted((single((-b - s) / (2 * a)), single((s - b) / (2 * a)))))


def choose(pair, left):
    # This call ignores the status from 5CF2B0. Never read through an unassigned output in a probe.
    require(pair is not None, 'no defined 5CF2B0 output')
    small, large = pair
    return small if left < large else large


def fold(p, v, lo, hi):
    p, v = single(p), single(v)
    require(lo < hi and isfinite(p) and isfinite(v), 'fold input')
    count = 0
    while p < lo or p > hi:
        edge = lo if p < lo else hi
        p, v = single((edge * 5 - p) / 4), single(-v / 5)
        count += 1
        require(count <= 128, 'probe fold limit')
    return p, v, count


def advance(p, v, t):
    half = single(t * t * 0.5)
    return plus(p, plus(scale(v, t), scale(G, half))), plus(v, scale(G, t))


def flight(position, velocity, elapsed, k=2, *, trace=None):
    p, v = vec(position), vec(velocity)
    left = total = single(elapsed)
    require(all(map(isfinite, (*p, *v, total))) and total >= 0, 'finite flight probe')
    if v == ZERO and p[1] == FLOOR:
        return Flight(p, v, ())
    crossings = []
    while True:
        trial, final = advance(p, v, left)
        if trial[1] >= FLOOR:
            p, v = trial, final
            break
        require(len(crossings) < 128, 'probe impact limit')
        pair = roots(G[1] * 0.5, v[1], single(p[1] - FLOOR))
        t = choose(pair, left)
        impact, speed = advance(p, v, t)
        contact = Contact(total - left + t, impact, speed[1], single(speed[1] * BOUNCE))
        crossings.append(contact)
        if trace is not None:
            trace(len(crossings), p, v, left, trial, pair, t, contact)
        p = impact
        v = speed[0], contact.outgoing, speed[2]
        left = single(left - t)
        if contact.stopped:
            p = (p[0], FLOOR, p[2])
            v = ZERO
            break
    x1, x2, z1, z2 = limits(k)
    x, vx, _ = fold(p[0], v[0], x1, x2)
    z, vz, _ = fold(p[2], v[2], z1, z2)
    return Flight((x, p[1], z), (vx, v[1], vz), tuple(crossings))


def verify(c):
    # Separate the fast return, trial point, impact point and final write. Several intermediates round to f32.
    instructions(
        c,
        {
            0x5CE987: 'call 0x483520',
            0x5CE991: 'fld dword ptr [0x11bb31c]',
            0x5CE99E: 'jp 0x5ce9d6',
            0x5CE9A6: 'fld dword ptr [0x11bb320]',
            0x5CE9B3: 'jp 0x5ce9d6',
            0x5CE9BB: 'fld dword ptr [0x11bb324]',
            0x5CE9C8: 'jp 0x5ce9d6',
            0x5CE9E9: 'je 0x5cea49',
            0x5CE9F7: 'fld dword ptr [edx + 0x18]',
            0x5CE9FA: 'fucompp',
            0x5CEA01: 'jp 0x5cea49',
            0x5CEA0C: 'add ecx, 0x28',
            0x5CEA28: 'add edx, 0x34',
            0x5CEA44: 'jmp 0x5cf29f',
            0x5CEA49: 'mov edx, dword ptr [ebp + 8]',
            0x5CEA5D: 'mov eax, dword ptr [ebp + 0xc]',
            0x5CEA71: 'fld dword ptr [ebp + 0x14]',
            0x5CEA74: 'fstp dword ptr [ebp - 0x1c]',
            0x5CEA87: 'fmul dword ptr [ebp - 0x40]',
            0x5CEA8A: 'fstp dword ptr [ebp - 0x118]',
            0x5CEA93: 'fmul dword ptr [ebp - 0x3c]',
            0x5CEA96: 'fstp dword ptr [ebp - 0x114]',
            0x5CEA9F: 'fmul dword ptr [ebp - 0x38]',
            0x5CEAA2: 'fstp dword ptr [ebp - 0x110]',
            0x5CEACC: 'add edx, 0x1c',
            0x5CEADB: 'fmul qword ptr [0x107ab40]',
            0x5CEAE1: 'fmulp st(1)',
            0x5CEAE3: 'fstp dword ptr [ebp - 0x128]',
            0x5CEB09: 'fmul dword ptr [ecx + 4]',
            0x5CEB0C: 'fstp dword ptr [ebp - 0x120]',
            0x5CEB54: 'fadd dword ptr [ebp - 0x74]',
            0x5CEB57: 'fstp dword ptr [ebp - 0x134]',
            0x5CEB9F: 'fadd dword ptr [ebp - 0x8c]',
            0x5CEBA5: 'fstp dword ptr [ebp - 0x140]',
            0x5CEBFF: 'add eax, 0x1c',
            0x5CEC22: 'fmul dword ptr [edx + 4]',
            0x5CEC25: 'fstp dword ptr [ebp - 0x14c]',
            0x5CEC73: 'fadd dword ptr [ebp - 0xa4]',
            0x5CEC79: 'fstp dword ptr [ebp - 0x15c]',
            0x5CECCD: 'fld dword ptr [ebp - 0x14]',
            0x5CECD6: 'fld dword ptr [ecx + 0x18]',
            0x5CECD9: 'fcompp',
            0x5CECDD: 'test ah, 0x41',
            0x5CECE0: 'jne 0x5cf13e',
        },
    )
    instructions(
        c,
        {
            0x5CECEC: 'fld dword ptr [edx + 0x20]',
            0x5CECEF: 'fmul qword ptr [0x107ab40]',
            0x5CECF5: 'fstp dword ptr [ebp - 0x44]',
            0x5CECF8: 'fld dword ptr [ebp - 0x3c]',
            0x5CECFB: 'fstp dword ptr [ebp - 0x4c]',
            0x5CED07: 'fsub dword ptr [eax + 0x18]',
            0x5CED0A: 'fstp dword ptr [ebp - 0x54]',
            0x5CED22: 'lea ecx, [ebp - 0x50]',
            0x5CED26: 'lea edx, [ebp - 0x58]',
            0x5CED2A: 'call 0x5cf2b0',
            0x5CED32: 'fld dword ptr [ebp - 0x58]',
            0x5CED38: 'fld dword ptr [ebp - 0x50]',
            0x5CED3B: 'fld dword ptr [ebp - 0x1c]',
            0x5CED3E: 'fcompp',
            0x5CED42: 'test ah, 1',
            0x5CED45: 'jne 0x5ced4f',
            0x5CED47: 'fld dword ptr [ebp - 0x50]',
            0x5CED4A: 'fstp dword ptr [ebp - 0x48]',
            0x5CED4F: 'fld dword ptr [ebp - 0x58]',
            0x5CED52: 'fstp dword ptr [ebp - 0x48]',
            0x5CED64: 'fmul dword ptr [ebp - 0x3c]',
            0x5CED67: 'fstp dword ptr [ebp - 0x170]',
            0x5CEDA3: 'add eax, 0x1c',
            0x5CEDB2: 'fmul qword ptr [0x107ab40]',
            0x5CEDBA: 'fstp dword ptr [ebp - 0x184]',
            0x5CEDE0: 'fmul dword ptr [edx + 4]',
            0x5CEDE3: 'fstp dword ptr [ebp - 0x17c]',
            0x5CEE3A: 'fadd dword ptr [ebp - 0xbc]',
            0x5CEE40: 'fstp dword ptr [ebp - 0x190]',
            0x5CEE8E: 'fadd dword ptr [ebp - 0xd4]',
            0x5CEE94: 'fstp dword ptr [ebp - 0x19c]',
            0x5CEEEE: 'add ecx, 0x1c',
            0x5CEF11: 'fmul dword ptr [eax + 4]',
            0x5CEF14: 'fstp dword ptr [ebp - 0x1a8]',
            0x5CEF62: 'fadd dword ptr [ebp - 0xec]',
            0x5CEF68: 'fstp dword ptr [ebp - 0x1b8]',
        },
    )
    instructions(
        c,
        {
            0x5CF2B6: 'fld dword ptr [ebp + 0x10]',
            0x5CF2BF: 'test ah, 0x44',
            0x5CF2C2: 'jp 0x5cf2fc',
            0x5CF2C4: 'fld dword ptr [ebp + 0x14]',
            0x5CF2D0: 'jp 0x5cf2d9',
            0x5CF2DE: 'fdiv dword ptr [ebp + 0x14]',
            0x5CF2E4: 'fstp dword ptr [eax]',
            0x5CF2EE: 'fstp dword ptr [ecx]',
            0x5CF2FF: 'fmul dword ptr [ebp + 0x14]',
            0x5CF305: 'fmul qword ptr [0x107ab58]',
            0x5CF30B: 'fmul dword ptr [ebp + 0x18]',
            0x5CF30E: 'fsubp st(1)',
            0x5CF310: 'fstp dword ptr [ebp - 4]',
            0x5CF316: 'fcomp qword ptr [0x111e340]',
            0x5CF31E: 'test ah, 5',
            0x5CF321: 'jp 0x5cf32a',
            0x5CF33B: 'call 0xb33bf0',
            0x5CF343: 'fstp dword ptr [ebp - 0x14]',
            0x5CF349: 'fsubr qword ptr [ebp - 0x10]',
            0x5CF34F: 'fmul qword ptr [0x111e350]',
            0x5CF355: 'fdivp st(1)',
            0x5CF35A: 'fstp dword ptr [eax]',
            0x5CF36D: 'call 0xb33bf0',
            0x5CF375: 'fstp dword ptr [ebp - 0x20]',
            0x5CF37B: 'fadd qword ptr [ebp - 0x1c]',
            0x5CF381: 'fmul qword ptr [0x111e350]',
            0x5CF387: 'fdivp st(1)',
            0x5CF38C: 'fstp dword ptr [ecx]',
            0x5CF398: 'fcompp',
            0x5CF39C: 'test ah, 5',
            0x5CF39F: 'jp 0x5cf3bb',
            0x5CF3B1: 'fstp dword ptr [edx]',
            0x5CF3B9: 'fstp dword ptr [ecx]',
        },
    )
    instructions(
        c,
        {
            0x5CEFBC: 'fld dword ptr [ebp + 0x14]',
            0x5CEFBF: 'fsub dword ptr [ebp - 0x1c]',
            0x5CEFC2: 'fadd dword ptr [ebp - 0x48]',
            0x5CEFC5: 'fld dword ptr [ebp + 0x10]',
            0x5CEFC8: 'fcompp',
            0x5CEFCC: 'test ah, 5',
            0x5CEFCF: 'jp 0x5cf0b7',
            0x5CEFE4: 'push 0x107e380',
            0x5CEFEC: 'call 0x4459c0',
            0x5CEFFA: 'fstp dword ptr [ebp - 0x6c]',
            0x5CEFFD: 'fld dword ptr [ebp - 0x3c]',
            0x5CF012: 'call 0xfe0e92',
            0x5CF026: 'fstp dword ptr [ebp - 0x5c]',
            0x5CF06B: 'lea edx, [ebp - 0x6c]',
            0x5CF07C: 'call 0x483b00',
            0x5CF0B7: 'fld dword ptr [ebp - 0x3c]',
            0x5CF0BA: 'fmul qword ptr [0x10866b0]',
            0x5CF0C0: 'fstp dword ptr [ebp - 0x3c]',
            0x5CF0C6: 'fsub dword ptr [ebp - 0x48]',
            0x5CF0C9: 'fstp dword ptr [ebp - 0x1c]',
            0x5CF0E1: 'call 0xfe0e92',
            0x5CF0F5: 'fcomp qword ptr [0x107e7f0]',
            0x5CF0FD: 'test ah, 5',
            0x5CF100: 'jp 0x5cf13c',
            0x5CF11A: 'fld dword ptr [edx + 0x18]',
            0x5CF11D: 'fstp dword ptr [ebp - 0x14]',
            0x5CF120: 'mov eax, dword ptr [0x11bb31c]',
            0x5CF128: 'mov ecx, dword ptr [0x11bb320]',
            0x5CF131: 'mov edx, dword ptr [0x11bb324]',
            0x5CF140: 'jmp 0x5cea77',
        },
    )
    instructions(
        c,
        {
            0x5CF15B: 'fld dword ptr [ecx + 8]',
            0x5CF162: 'test ah, 0x41',
            0x5CF165: 'jne 0x5cf192',
            0x5CF170: 'fmul qword ptr [0x107a3b8]',
            0x5CF176: 'fsub dword ptr [ebp - 0x18]',
            0x5CF179: 'fdiv qword ptr [0x107ab58]',
            0x5CF17F: 'fstp dword ptr [ebp - 0x18]',
            0x5CF185: 'fchs',
            0x5CF187: 'fdiv qword ptr [0x107a3b8]',
            0x5CF190: 'jmp 0x5cf145',
            0x5CF19B: 'fld dword ptr [eax + 4]',
            0x5CF1A2: 'test ah, 5',
            0x5CF1A5: 'jp 0x5cf1d5',
            0x5CF1B0: 'fmul qword ptr [0x107a3b8]',
            0x5CF1B6: 'fsub dword ptr [ebp - 0x18]',
            0x5CF1B9: 'fdiv qword ptr [0x107ab58]',
            0x5CF1C5: 'fchs',
            0x5CF1C7: 'fdiv qword ptr [0x107a3b8]',
            0x5CF1D0: 'jmp 0x5cf145',
            0x5CF1DE: 'fld dword ptr [edx + 0x10]',
            0x5CF1E5: 'test ah, 0x41',
            0x5CF1E8: 'jne 0x5cf218',
            0x5CF1F3: 'fmul qword ptr [0x107a3b8]',
            0x5CF1F9: 'fsub dword ptr [ebp - 0x10]',
            0x5CF1FC: 'fdiv qword ptr [0x107ab58]',
            0x5CF208: 'fchs',
            0x5CF20A: 'fdiv qword ptr [0x107a3b8]',
            0x5CF213: 'jmp 0x5cf145',
            0x5CF221: 'fld dword ptr [ecx + 0xc]',
            0x5CF228: 'test ah, 5',
            0x5CF22B: 'jp 0x5cf25b',
            0x5CF236: 'fmul qword ptr [0x107a3b8]',
            0x5CF23C: 'fsub dword ptr [ebp - 0x10]',
            0x5CF23F: 'fdiv qword ptr [0x107ab58]',
            0x5CF24B: 'fchs',
            0x5CF24D: 'fdiv qword ptr [0x107a3b8]',
            0x5CF256: 'jmp 0x5cf145',
            0x5CF268: 'add eax, 0x28',
            0x5CF26E: 'mov dword ptr [eax], ecx',
            0x5CF273: 'mov dword ptr [eax + 4], edx',
            0x5CF279: 'mov dword ptr [eax + 8], ecx',
            0x5CF282: 'add edx, 0x34',
            0x5CF288: 'mov dword ptr [edx], eax',
            0x5CF28D: 'mov dword ptr [edx + 4], ecx',
            0x5CF293: 'mov dword ptr [edx + 8], eax',
            0x5CF29C: 'add eax, 0x28',
            0x5CF2AD: 'ret 0x10',
        },
    )
    reals(
        c,
        {
            0x5CEADB: 0.5,
            0x5CECEF: 0.5,
            0x5CEDB2: 0.5,
            0x5CF305: 4,
            0x5CF316: 0,
            0x5CF34F: 2,
            0x5CF381: 2,
            0x5CF0BA: BOUNCE,
            0x5CF0F5: STOP,
            **dict.fromkeys(
                (0x5CF170, 0x5CF187, 0x5CF1B0, 0x5CF1C7, 0x5CF1F3, 0x5CF20A, 0x5CF236, 0x5CF24D), 5
            ),
            **dict.fromkeys((0x5CF179, 0x5CF1B9, 0x5CF1FC, 0x5CF23F), 4),
        },
    )
    require(string(c, 0x5CEFE4) == 'Coll_Ground', 'ground node tag')
    witnesses(
        c,
        {
            322482: 'v8 = flt_11BB31C == *a3 && qword_11BB320 == a3[1] && MEMORY[0x11BB324] == a3[2];',
            322483: '24)',
            322510: '0.5',
            322547: '<=',
            322552: '5CF2B0',
            322554: 'v105 <',
            322601: 'a4 <',
            322605: 'Coll_Ground',
            322618: '-0.639',
            322621: 'v6 <',
            322626: '24)',
            322642: '5.0',
            322658: '5.0',
            322666: '40',
            322689: '-a5 / a4',
            322696: '4.0',
            322700: 'v7',
            322702: 'v6',
            322703: '*a2 <',
        },
    )


def report(c, record, check):
    verify(c)
    rows = table('第幾次', '相對起點秒', '這段根', '撞前 Vy', '反彈後 Vy', '停')

    def trace(i, p, v, left, trial, pair, t, hit):
        when = compact(single(hit.moment))
        record(
            'pick-impacts',
            i,
            3,
            *map(compact, (p[1], v[1], left, trial[1], *pair, t)),
            when,
            fmt(hit.point),
            compact(hit.incoming),
            compact(hit.outgoing),
            int(hit.stopped),
        )
        rows.append(row(i, when, compact(t), compact(hit.incoming), compact(hit.outgoing), int(hit.stopped)))

    probe = flight((0, 1, 0), (0, -1, 0), 3, trace=trace)
    require(probe.velocity == ZERO and probe.point == (0, FLOOR, 0), 'stationary sample')
    for label, a, b, c0, left in (
        ('本例', G[1] * 0.5, -1, single(1 - FLOOR), 0.375),
        ('線性', 0, 2, -4, 3),
        ('兩根', 1, -3, 2, 3),
        ('恰大根', 1, -3, 2, 2),
        ('略小', 1, -3, 2, neighbor(2, -1)),
        ('重根', 1, -2, 1, 1),
        ('無實根', 1, 0, 1, 3),
        ('退化', 0, 0, 2, 1),
    ):
        pair = roots(a, b, c0)
        record(
            'pick-roots',
            label,
            *map(compact, (a, b, c0)),
            *(map(compact, pair) if pair else ('', '')),
            compact(left),
            compact(choose(pair, left)) if pair else '',
        )
    for label, y, vy, t in (
        ('靜止', FLOOR, 0, 0.25),
        ('等高', FLOOR, -1, 0),
        ('剛過', FLOOR, -1, 1e-6),
        ('略低', neighbor(FLOOR, -1), -1, 0),
        ('反彈', 1, -1, 0.375),
        ('略慢', FLOOR, -neighbor(1 / 64, -1), 0.001),
        ('恰門', FLOOR, -1 / 64, 0.001),
        ('略快', FLOOR, -neighbor(1 / 64, 1), 0.001),
        ('三秒', 1, -1, 3),
    ):
        r = flight((0, y, 0), (0, vy, 0), t)
        record(
            'pick-terminal',
            label,
            *map(compact, (y, vy, t, r.point[1], r.velocity[1])),
            len(r.crossings),
            int(r.velocity == ZERO and r.point[1] == FLOOR),
        )
    for k in (0, 1, 2):
        x1, x2, z1, z2 = limits(k)
        for axis, lo, hi in (('X', x1, x2), ('Z', z1, z2)):
            for val in (-1024, lo - 1, lo, hi, hi + 1, 1024):
                value, speed, steps = fold(val, 5, lo, hi)
                record('pick-fold', k, axis, val, 5, lo, hi, steps, compact(value), compact(speed))
    document(
        'flight',
        '5CE950：用總秒數重新飛，碰一次就重算餘段',
        [
            [
                '## 哪個時間進哪一步',
                '',
                '這支每次先清 W+64。若三速等於 `11BB31C…324` 且初始 Y 等於[地板 h](pick-space.md)，`5CEA44` 原樣返回，**連邊界也不折**。以下以該向量為零、有效有限值、普通向下重力作算例。`f` 表寫入單精度，保留各次暫存的順序。',
                '',
                '1. 一開始餘秒 t 是第 4 個參數（總秒）。每軸求 `p′=f(p+f(f(t·v)+f(f(.5·t²)·g)))`、`v′=f(v+f(t·g))`。`5CECDD` 測到 Y′ **≥ h** 就結束，等高不算穿地。',
                '2. 否則 `5CED2A` 解 `f(.5·gy)·s² + vy·s + f(y−h)=0`。`5CF2B0` 先存判別式，`B33BF0` 回來也存 float，再算並排序兩根。餘秒 **小於大根** 才取小根，否則取大根。不是固定取最小正根。`pick-roots` 也列線性、重根和無輸出；呼叫端沒有以返回旗作保護，算例遇無輸出即停止。',
                '3. 用 s 代入同一公式，到這個碰點才讀撞前 Vy。是否[追加接觸](pick-ground.md)不影響 `5CF0BA` 乘 `−.64f`，X、Z 速度此時不衰減。扣 s，**反彈後** `abs(Vy) < .01f` 才貼 h、三速一併歸零；否則用新起點和剩餘時間回 `5CEA77`。',
            ],
            [
                '## 一次問到 3 秒',
                '',
                '取 Y=1、Vy=−1，X、Z 及其速度為 0。以下列求解過程，**不是三秒內實際播音次數**。`pick-impacts` 保留餘秒、試算 Y、兩根與觸地 XYZ。',
                *rows,
                '',
                '`pick-terminal` 另取初始 Y=h、Vy=−1/64；零秒恰等不進，正秒可出現 s=0，反彈後恰 .01f **仍繼續**。初始略低那列是浮點邊界反例，不當作自然起點。',
            ],
            [
                '## 最後才折 X、Z',
                '',
                '每軸先測下界再上界，越界才做 `位置=f((5·界−位置)/4)`、`速度=f(−速度/5)`，仍越界就重測。例 K=2，X=13、速度 5 → X=11.75、速度 −1；X=12 則不變。**不是**在途中求碰牆時刻，也不是把折後值寫回起拋點。見 `pick-fold`。',
                '',
                '這裡只重算有限樣本，不假設所有異常輸入可解或迴圈必停。以 Python 的平方根和較寬中間值近似 x87，按 PE 的 float 寫點捨入；不保證實機控制字、極端值或貼界重根逐位相同。',
            ],
        ],
        check,
    )
