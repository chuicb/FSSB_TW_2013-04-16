"""Game G.v66: reconstruct requested indices, including the shared clocks behind two score panels."""

from itertools import product
from math import tau
from typing import NamedTuple

from assist_probe import display
from client import instructions, require, row, single, table
from creation_ui import csv, witnesses
from gauge_atlas import BIG, DESC, OPERATORS, SMALL
from gauge_clock import timer
from gauge_meter import Meter
from gauge_points import Points, result, save
from gauge_probe import document
from gauge_space import ask
from lobby_ui import screen
from opening_probe import sites
from steal_probe import number
from step_probe import reals

TABLES = {
    'gauge-bars': 'total rem stock D percent fraction lit desc text notify ball1 ball3 group11 part clock',
    'gauge-notify': 'case step dt stock D angleBefore angleAfter before advanced index after',
    'gauge-art': 'enabled team Dsave b2 b3 b4 sum open point type guage_value score blink expression equals',
    'gauge-blink': 'case step dt entries side phase old1778 old1774 old1770 local scale intensity score blink plus next nextLocal new1778 new1774 new1770',
}


class Bars(NamedTuple):
    percent: tuple
    lit: tuple
    desc: tuple
    prompt: bool


def bars(m):
    """Normal consistent states only, A4 on and A84=0. All three descriptions start at 3."""
    require(0 <= m.total <= 300 and m.tier in range(4), 'bar sample')
    q = m.stock
    pct = tuple(100 if i < q else m.rem if i == q else 0 for i in range(3))
    desc = tuple(min(m.tier + i, 3) if i < q else 3 for i in range(3))
    return Bars(pct, tuple(range(1, q + 1)), desc, q > 0 and m.tier < 3)


class Cycle(NamedTuple):
    angle: float = 0.0
    space: float = 0.0

    def advance(self, dt, eligible):
        dt = single(dt)
        angle = single(self.angle + dt * tau / single(0.6))
        if angle >= tau:
            angle = 0.0
        if not eligible:
            return Cycle(angle, self.space), None, 0
        t = single(self.space + dt)
        return Cycle(angle, 0.0 if t > single(0.6) else t), t, 1 if t < single(0.4) else 2


class Art(NamedTuple):
    point: int
    kind: int
    value: int
    score: int
    blink: int

    @property
    def expression(self):
        return SMALL[self.point] + OPERATORS[self.kind] + SMALL[self.value]

    @property
    def agrees(self):
        return self.score == (self.point * self.value if self.kind else self.point + self.value)


def art(points: Points, *, enabled=True):
    """69C910, given the UI command. No effect code ⇒ no setup, not 'hide any prior display'."""
    if not enabled or not points.code:
        return None
    require(points.code in (1, 2, 3) and points.base in (2, 3) and 0 <= points.total < len(BIG), 'art sample')
    return Art(points.base, int(points.code == 2), 1 if points.code == 1 else 2, points.total, points.total)


class Side(NamedTuple):
    phase: int = 0
    local: float = 0.0


class Changes(NamedTuple):
    scale: float | None = None
    intensity: int | None = None
    score: int | None = None
    blink: int | None = None
    plus: int | None = None


class Pulse(NamedTuple):
    enter: float = 0.0  # 11B1778
    hold: float = 0.0  # 11B1774
    flip: int = 0  # 11B1770

    def visit(self, side, dt):
        """Exactly one k. The next k starts with the returned globals. No fallthrough from 1 to 2."""
        dt = single(dt)
        if side.phase == 1:
            t = single(self.enter + dt)
            if t >= 0.5:
                return self._replace(enter=0.0), side._replace(phase=2), Changes(1.0, 255)
            scale = single(3 - t * 2 * single(2.2))
            return self._replace(enter=t), side, Changes(scale, min(255, int(t * 204 + 153)))
        if side.phase == 2:
            t = single(self.hold + dt)
            local = single(side.local + dt)
            changes = Changes()
            flip = self.flip
            if local > 0.5:
                local = 0.0
                changes = Changes(score=flip, blink=1 - flip, plus=1 - flip)
                flip = 1 - flip
            if t > 2:
                return self._replace(hold=0.0, flip=0), Side(0, local), changes
            return self._replace(hold=t, flip=flip), Side(2, local), changes
        return self, side, Changes()


def verify(c):
    screen(c, 5, 'Game', {41: 0x6894B0, 50: 0x68FC20, 65: 0x688A30, 66: 0x68F270})
    require(
        sites(c, 0x69C910, 0xC407F0) == (0x69CABB, 0x69CAF6, 0x69CB30, 0x69CB79, 0x69CB98, 0x69CBD8, 0x69CC00),
        'score indices',
    )
    instructions(
        c,
        {
            0x68A1B3: 'mov edx, dword ptr [eax + 0x104]',
            0x68A1B9: 'call edx',
            0x68A1C1: 'mov dword ptr [eax + 0x398], 0',
            0x68A1D1: 'mov dword ptr [ecx + 0x39c], 0',
            0x68A1E3: 'fstp dword ptr [edx + 0x3a0]',
            0x68A1F1: 'fstp dword ptr [eax + 0x3a4]',
            0x68FD99: 'call 0x549ca0',
            0x68FDAA: 'mov edx, dword ptr [ecx + 4]',
            0x68FDBA: 'je 0x68fdd9',
            0x68FDBD: 'fld dword ptr [ebp + 8]',
            0x68FDD1: 'mov eax, dword ptr [edx + 0x108]',
            0x68FDD7: 'call eax',
            0x68F289: 'call 0x549ca0',
            0x68F29A: 'mov ecx, dword ptr [eax + 4]',
            0x68F2AA: 'jne 0x68f2b1',
            0x68F2AC: 'jmp 0x68fc0b',
            0x68F2C2: 'mov eax, dword ptr [edx + 0x54]',
            0x68F2D1: 'mov edx, dword ptr [ecx + 0x30]',
            0x68F2D4: 'xor edx, dword ptr [ebp - 0xa8]',
            0x68F2E0: 'fild dword ptr [ebp - 0x10c]',
            0x68F2E9: 'push 0',
            0x68F2F1: 'mov ecx, dword ptr [eax + 0x324]',
            0x68F2F7: 'call 0xc407f0',
            0x68F30E: 'cmp dword ptr [ebp - 0x44], 3',
            0x68F312: 'jge 0x68f391',
            0x68F323: 'mov ecx, dword ptr [eax + edx*4 + 0x318]',
            0x68F32A: 'call 0xc4e880',
            0x68F345: 'call 0xc4e920',
            0x68F34A: 'push 3',
            0x68F355: 'mov ecx, dword ptr [ecx + eax*4 + 0x328]',
            0x68F35C: 'call 0xc407f0',
            0x68F361: 'push 0',
            0x68F36C: 'mov ecx, dword ptr [eax + edx*4 + 0x334]',
            0x68F38A: 'call edx',
            0x68F3A2: 'mov ecx, dword ptr [eax + 0x54]',
            0x68F3B1: 'mov eax, dword ptr [edx + 0x3c]',
            0x68F3B4: 'xor eax, dword ptr [ebp - 0xb8]',
            0x68F3CE: 'mov edx, dword ptr [ecx + 0x34]',
            0x68F3D1: 'mov dword ptr [ebp - 0xc], edx',
            0x68F3E3: 'fadd dword ptr [0x11b1780]',
            0x68F3E9: 'fstp dword ptr [0x11b1780]',
            0x68F3EF: 'fld dword ptr [0x11b1780]',
            0x68F3FD: 'test ah, 1',
            0x68F400: 'jne 0x68f40a',
            0x68F404: 'fstp dword ptr [0x11b1780]',
            0x68F41F: 'cmp ecx, dword ptr [ebp - 0xc]',
            0x68F422: 'jge 0x68f4da',
            0x68F442: 'call 0xc4e880',
            0x68F461: 'call 0xc4e920',
            0x68F466: 'push 1',
            0x68F481: 'mov ecx, dword ptr [ecx + eax*4 + 0x334]',
            0x68F48D: 'call eax',
            0x68F490: 'fld dword ptr [0x11b1780]',
            0x68F4A9: 'call 0xc46350',
            0x68F4B1: 'add eax, dword ptr [ebp - 4]',
            0x68F4B4: 'cmp eax, 3',
            0x68F4B7: 'jg 0x68f4d5',
            0x68F4BC: 'add ecx, dword ptr [ebp - 4]',
            0x68F4D0: 'call 0xc407f0',
            0x68F4DA: 'cmp dword ptr [ebp - 0xc], 3',
            0x68F4DE: 'jge 0x68f4fc',
            0x68F4E1: 'fld dword ptr [ebp - 0x14]',
            0x68F4F0: 'mov ecx, dword ptr [edx + ecx*4 + 0x318]',
            0x68F4F7: 'call 0xc4e880',
            0xC4E895: 'jne 0xc4e8a2',
            0xC4E8B0: 'jp 0xc4e8b7',
            0xC4E8C3: 'fstp dword ptr [eax + 0xac]',
            0xC4E963: 'fstp dword ptr [eax + 0xac]',
            0x68F4FC: 'cmp dword ptr [ebp - 0xc], 0',
            0x68F500: 'jle 0x68f57e',
            0x68F502: 'cmp dword ptr [ebp - 4], 3',
            0x68F506: 'jge 0x68f57e',
            0x68F508: 'fld dword ptr [0x11b177c]',
            0x68F50E: 'fadd dword ptr [ebp + 8]',
            0x68F511: 'fstp dword ptr [0x11b177c]',
            0x68F525: 'test ah, 5',
            0x68F528: 'jp 0x68f53f',
            0x68F52A: 'push 1',
            0x68F538: 'call 0xc407f0',
            0x68F54E: 'jnp 0x68f57e',
            0x68F550: 'push 2',
            0x68F55E: 'call 0xc407f0',
            0x68F571: 'test ah, 0x41',
            0x68F574: 'jne 0x68f57e',
            0x68F578: 'fstp dword ptr [0x11b177c]',
            0x69CA41: 'movzx edx, byte ptr [ebp - 0x1a]',
            0x69CA45: 'movzx eax, byte ptr [ebp - 0x19]',
            0x69CA49: 'add edx, eax',
            0x69CA4E: 'call 0x549ca0',
            0x69CA59: 'mov edx, dword ptr [ecx + 4]',
            0x69CA63: 'jne 0x69ca6a',
            0x69CA65: 'jmp 0x69cc37',
            0x69CA6A: 'movzx eax, byte ptr [ebp - 9]',
            0x69CA70: 'jle 0x69cc37',
            0x69CA7E: 'mov eax, dword ptr [edx + ecx*4 + 0x360]',
            0x69CA9F: 'mov dword ptr [ecx + eax*4 + 0x398], 1',
            0x69CAB4: 'mov ecx, dword ptr [ecx + eax*4 + 0x368]',
            0x69CAC0: 'push 1',
            0x69CAEF: 'mov ecx, dword ptr [edx + ecx*4 + 0x370]',
            0x69CAFB: 'push 1',
            0x69CB29: 'mov ecx, dword ptr [eax + edx*4 + 0x380]',
            0x69CB5C: 'cmp eax, 1',
            0x69CB5F: 'je 0x69cb6a',
            0x69CB65: 'cmp ecx, 3',
            0x69CB68: 'jne 0x69cb80',
            0x69CB6A: 'push 0',
            0x69CB72: 'mov ecx, dword ptr [eax + edx*4 + 0x388]',
            0x69CB84: 'cmp ecx, 2',
            0x69CB87: 'jne 0x69cb9d',
            0x69CB89: 'push 1',
            0x69CB91: 'mov ecx, dword ptr [eax + edx*4 + 0x388]',
            0x69CBC4: 'cmp eax, 1',
            0x69CBC7: 'jne 0x69cbdf',
            0x69CBC9: 'push 1',
            0x69CBD1: 'mov ecx, dword ptr [edx + ecx*4 + 0x390]',
            0x69CBE3: 'cmp eax, 2',
            0x69CBE6: 'je 0x69cbf1',
            0x69CBEC: 'cmp ecx, 3',
            0x69CBEF: 'jne 0x69cc05',
            0x69CBF1: 'push 2',
            0x69CBF9: 'mov ecx, dword ptr [eax + edx*4 + 0x390]',
            0x69CC30: 'fstp dword ptr [ecx + eax*4 + 0x3a0]',
            0x68F8B6: 'mov dword ptr [ebp - 0x68], 0',
            0x68F8C2: 'add eax, 1',
            0x68F8C8: 'cmp dword ptr [ebp - 0x68], 2',
            0x68F8CC: 'jge 0x68fc0b',
            0x68F919: 'mov edx, dword ptr [ecx + eax*4 + 0x398]',
            0x68F926: 'cmp dword ptr [ebp - 0x118], 1',
            0x68F92D: 'je 0x68f941',
            0x68F92F: 'cmp dword ptr [ebp - 0x118], 2',
            0x68F936: 'je 0x68fa8a',
            0x68F941: 'fld dword ptr [0x11b1778]',
            0x68F947: 'fadd dword ptr [ebp + 8]',
            0x68F94A: 'fstp dword ptr [0x11b1778]',
            0x68F95E: 'test ah, 5',
            0x68F961: 'jp 0x68fa20',
            0x68F97F: 'fstp dword ptr [ebp - 0x70]',
            0x68F999: 'call 0xc4a400',
            0x68F9BD: 'or eax, 0xc00',
            0x68F9CE: 'fistp qword ptr [ebp - 0x128]',
            0x68F9E3: 'cmp dword ptr [ebp - 0x74], 0xff',
            0x68F9EA: 'jbe 0x68f9f3',
            0x68FA19: 'mov edx, dword ptr [eax + 0x3c]',
            0x68FA22: 'fstp dword ptr [0x11b1778]',
            0x68FA31: 'mov dword ptr [ecx + eax*4 + 0x398], 2',
            0x68FA3C: 'push 0xff',
            0x68FA6B: 'fld1',
            0x68FA80: 'call 0xc4a400',
            0x68FA85: 'jmp 0x68fc06',
            0x68FA8A: 'fld dword ptr [0x11b1774]',
            0x68FA90: 'fadd dword ptr [ebp + 8]',
            0x68FA93: 'fstp dword ptr [0x11b1774]',
            0x68FAA2: 'fld dword ptr [eax + edx*4 + 0x3a0]',
            0x68FAA9: 'fadd dword ptr [ebp + 8]',
            0x68FAB5: 'fstp dword ptr [edx + ecx*4 + 0x3a0]',
            0x68FAD4: 'test ah, 0x41',
            0x68FAD7: 'jne 0x68fba5',
            0x68FAE8: 'fstp dword ptr [eax + edx*4 + 0x3a0]',
            0x68FAEF: 'movzx ecx, byte ptr [0x11b1770]',
            0x68FB00: 'mov ecx, dword ptr [eax + edx*4 + 0x368]',
            0x68FB1E: 'call edx',
            0x68FB20: 'movzx eax, byte ptr [0x11b1770]',
            0x68FB2B: 'add eax, 1',
            0x68FB38: 'mov eax, dword ptr [edx + ecx*4 + 0x370]',
            0x68FB54: 'call edx',
            0x68FB56: 'movzx eax, byte ptr [0x11b1770]',
            0x68FB5F: 'je 0x68fb7a',
            0x68FB61: 'push 0',
            0x68FB6C: 'mov ecx, dword ptr [edx + ecx*4 + 0x378]',
            0x68FB73: 'call 0xc407f0',
            0x68FB7A: 'push 1',
            0x68FB85: 'mov ecx, dword ptr [ecx + eax*4 + 0x378]',
            0x68FB8C: 'call 0xc407f0',
            0x68FB9F: 'mov byte ptr [0x11b1770], dl',
            0x68FBA5: 'fld dword ptr [0x11b1774]',
            0x68FBB3: 'test ah, 0x41',
            0x68FBB6: 'jne 0x68fc06',
            0x68FBBA: 'fstp dword ptr [0x11b1774]',
            0x68FBC0: 'mov byte ptr [0x11b1770], 0',
            0x68FBD0: 'mov dword ptr [ecx + eax*4 + 0x398], 0',
            0x68FBDB: 'push 0',
            0x68FBE6: 'mov ecx, dword ptr [eax + edx*4 + 0x360]',
            0x68FC04: 'call edx',
            0x68FC06: 'jmp 0x68f8bf',
        },
    )
    reals(
        c,
        {
            0x68F3D7: tau,
            0x68F3DD: single(0.6),
            0x68F3F5: tau,
            0x68F429: 100,
            0x68F448: 100,
            0xC4E88A: 100,
            0xC4E8A5: 0,
            0xC4E8BA: 100,
            0xC4E95A: 100,
            0x68F51D: single(0.4),
            0x68F569: single(0.6),
            0x68F956: 0.5,
            0x68F96D: 2,
            0x68F973: single(2.2),
            0x68F979: 3,
            0x68F9A4: 204,
            0x68F9AA: 153,
            0x68FACC: 0.5,
            0x68FBAB: 2,
        },
    )
    witnesses(
        c,
        {
            408432: '260',
            408436: '932',
            410423: '264',
            410090: '^',
            410096: '202), 3',
            410100: '60',
            410101: '52',
            410105: 'j < v50',
            410112: 'v52 + j',
            410115: 'v48',
            410116: 'v52 < 3',
            410119: '0.4000',
            410124: '0.6000',
            410210: 'k < 2',
            410219: '230',
            410223: '>= 0.5',
            410232: '2.200',
            410235: '204.0',
            410246: '> 0.5',
            410259: '== 0',
            410261: '> 2.0',
            410266: '216',
            416484: '968',
            416491: '+ v6',
            416496: 'v9 != 0',
            416501: '920',
            416502: '872',
            416506: '880',
            416510: '896',
            416514: 'v9 == 3',
            416520: '904',
            416531: '912',
            416536: '928',
            1085660: '/ 100.0',
            1085685: '/ 100.0',
        },
    )


def controls(record):
    for total, tier in product(
        (0, 1.75, 99.875, 100, 101.4228, 194, 199.875, 200, 201.4228, 299, 300), range(4)
    ):
        m = Meter(total, tier)
        b = bars(m)
        part, clock = timer(0, tier)
        desc = tuple(DESC[i] for i in b.desc)
        choices = ask(m), ask(m, ball=3), ask(m, group=11)
        record(
            'gauge-bars',
            number(single(total)),
            m.rem,
            m.stock,
            tier,
            csv(b.percent),
            csv(number(single(x / 100)) for x in b.percent),
            csv(b.lit),
            csv(b.desc),
            csv(desc),
            int(b.prompt),
            *map(number, choices),
            part,
            csv(clock),
        )
        if (total, tier) in (
            (99.875, 0),
            (194, 0),
            (194, 1),
            (201.4228, 0),
            (299, 2),
            (300, 0),
            (300, 1),
            (300, 2),
            (300, 3),
        ):
            yield row(
                number(total),
                tier,
                csv(b.percent),
                display(b.lit),
                csv(b.desc),
                int(b.prompt),
                *map(display, choices[:2]),
            )


def prompt(record):
    for case, dt, ticks in [
        ('連', 0.125, [(2, 1)] * 7),
        ('停', 0.125, [(2, 1)] * 3 + [(0, 1), (2, 3)] + [(1, 1)] * 3),
        ('邊', 0.1, [(1, 1)] * 8),
    ]:
        state = Cycle()
        for i, (stock, tier) in enumerate(ticks, 1):
            old = state
            state, probe, index = old.advance(dt, bars(Meter(100 * stock, tier)).prompt)
            record(
                'gauge-notify',
                case,
                i,
                dt,
                stock,
                tier,
                number(old.angle),
                number(state.angle),
                number(old.space),
                number(probe),
                index,
                number(state.space),
            )
            if case == '停' or (case == '邊' and i >= 4):
                yield row(
                    case, i, stock, tier, number(old.space), number(probe) or '—', index, number(state.space)
                )


def panels(record):
    for enabled, team, base, old, now in product(range(2), range(2), (2, 3), range(4), range(4)):
        p = result(base, save(1007, base, old), now)
        a = art(p, enabled=enabled)
        record(
            'gauge-art',
            enabled,
            team,
            old,
            *p,
            p.total,
            int(a is not None),
            *(a or ('',) * 5),
            a.expression if a else '',
            int(a.agrees) if a else '',
        )
        if (
            enabled
            and not team
            and ((base == 2 and old <= 1 and now <= 1) or (base == 3 and (now == old or old == 3 and now == 2)))
        ):
            yield row(base, old, now, p.extra, p.total, a.expression if a else '—', a.score if a else '—')


def loop(dt, events, until):
    # Sides get separate setup and local blink ages; the two other times and the toggle are shared.
    sides = [Side(), Side()]
    pulse = Pulse()
    for i in range(1, until + 1):
        entries = events.get(i, ())
        for k in entries:
            sides[k] = Side(1)
        for k in range(2):
            before, old = pulse, sides[k]
            pulse, sides[k], changes = before.visit(old, dt)
            yield i, entries, k, old, before, changes, sides[k], pulse


def blink(record):
    for name, dt, events, n in [
        ('單', 0.125, {1: (0,)}, 23),
        ('雙', 0.125, {1: (0, 1)}, 36),
        ('重', 0.125, {1: (0,), 3: (0,), 12: (0,)}, 36),
        ('十分', 0.1, {1: (1,)}, 28),
    ]:
        for i, entries, k, old, before, changes, after, pulse in loop(dt, events, n):
            record(
                'gauge-blink',
                name,
                i,
                dt,
                csv(entries),
                k,
                old.phase,
                *map(number, before),
                number(old.local),
                *map(number, changes),
                after.phase,
                number(after.local),
                *map(number, pulse),
            )
            if old.phase and after.phase == 0 or (name == '單' and k == 0 and i in (1, 3, 4, 8, 9, 14, 20)):
                yield row(
                    name,
                    i,
                    k,
                    old.phase,
                    number(changes.scale) or '—',
                    display(changes.intensity),
                    display(changes.plus),
                    after.phase,
                    number(pulse.hold),
                )


def report(c, record, check):
    verify(c)
    document(
        'hud',
        '三條、Space 提示和兩個得分容器',
        [
            [
                '## 哪個圓寫多少',
                '',
                'Game G.v41 在 `68A1B9` 交 [v65 配件](gauge-atlas.md)後清 +920…932。G.v50 `68FD99` 看 A4 再交 G.v66 `68F270`，後者又看一次。以下給兩次都開、[重設後 A84=0](gauge-start.md)。',
                '',
                '先給提示 0、三條清零、三個說明設 3、三個滿格關掉。餘數讀 A84 XOR A48，D 讀 A84 XOR A60，**格 q 讀原 A52**。前 q 條給 100、開滿格、交角度；j 從 0 起，D+j ≤3 才覆寫第 j 個說明為 D+j。q<3 才另給第 q 條餘數。',
                *table('+68', 'D', '三條百分數', '滿格件', '說明圖', '提示門', '球1問', '球3問'),
                *controls(record),
                '',
                '`C4E880` 夾到 0…100 再除以 100 存條 +172，`C4E920` 也存相同比例。圖 0…3 依次為 '
                + '、'.join(DESC)
                + '。**3 也是起始預設，不代表已用到作用 3**。倒數片另查 [v67](gauge-clock.md)，名字文字另看 [A36](gauge-relay.md)，不是這三個說明。',
            ],
            [
                '## 提示開著不代表按了能用',
                '',
                '只測 q>0 且 D<3。上表另給 [43 已分派](gauge-space.md)、本人、組 1；球 3 仍不能問。角度 `11B1780` 每次加 dt×2π/.6f，存回後 ≥2π 歸零。提示 `11B177C` 只有過門才累加，低於 .4f 取 1，否則取 2，**超過** .6f 才清。關門時圖歸 0，時間沒在這裡歸零。',
                '',
                '以提示時間 0 起，停例給 .125，中間兩次不符；邊例給 .1。表中的零是值，— 表示沒推。',
                *table('例', '次', 'q', 'D', '前', '加後', '圖', '留'),
                *prompt(record),
            ],
            [
                '## 另一張圖：算式和大字可以不相等',
                '',
                '給 [6603 的畫面命令 1](gauge-points.md)。`69C910` 已寫總分相關欄位才驗 A4 和第八欄非零。成立才開該側容器、設狀態 1、score/blink 都開，清該側 +928 或 +932。**不成立不是要求關掉舊圖**。',
                '',
                '小字點數看第 2 欄，type、guage_value 看第 8 欄；兩個大字索引都取第 2+7 欄。下表給成功的 1007 例、A4 開，第 8 欄直接給到期 D。',
                *table('第2', '記時 D', '第8', '第7', '和', '小字', '大字'),
                *panels(record),
                '',
                '例 [套用 t=2](gauge-series.md)：小字圖組成 **2+1**，大字兩片索引卻都是 **2**。反過來記時 1、到期 0，和 3 仍不呼這組圖。只證明交給圖件的值，未觀測實際同幀可讀性。',
            ],
            [
                '## 開、換亮、關不是同一個計時器',
                '',
                'G+920/924 各有狀態；`68F8B6` 依序 k=0（home）、1（away）。每個 k 的狀態只取一次。',
                '',
                '* 1：共用 `11B1778` 加 dt，存回 t<.5 給 `C4A400` 比例 3−2t×2.2f，v15 給截整的 153+204t（至多 255）。≥.5 清此共用值、給 1 和 255、換狀態 2。',
                '* 2：共用 `11B1774` 加 dt；同時**各自** G+928/932 加 dt。各自 >.5 則清該側時間，score 取 `11B1770`、blink 和 plus 圖取反，再反轉共用 byte。最後才看共用時間，>2 才清它和 byte、把該側設 0 並關容器。',
                '',
                '全從零起。單、雙、重各給 dt=.125，第 1 次更新前已開 0、同開兩側、或開 0 並在第 3 和 12 次前重開 0；十分例給 .1 只開 1。只列單例部分步與各次關閉。這是直接給進入狀態的測例，不指實戰會同時給兩側。',
                *table('例', '次', 'k', '舊狀態', '比例', 'v15', 'plus', '新狀態', '1774 留'),
                *blink(record),
                '',
                '`gauge-blink` 每次兩列，空欄代表未發出那個呼叫；k=0 改過的共用值 k=1 同一次就可讀。不要用「固定 2.5 秒」換算格數或比分。',
            ],
        ],
        check,
    )
