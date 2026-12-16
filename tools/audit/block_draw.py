"""546C20 chooses a candidate. 4CBF20 is then asked different questions at different sites."""

from bisect import bisect_left
from itertools import product
from typing import NamedTuple

from block_probe import document
from block_range import SPIN
from client import instructions, require, row, table
from client import single as f
from creation_ui import csv, witnesses
from passing_probe import hx
from passing_skills import draw, test_limit
from steal_probe import number
from step_probe import reals

TABLES = {
    'block-pool': 'back P774 P817 a3 pool mod drawVA index no',
    'block-odds': 'far B1356 other668 flag6930 flag6AD8 cut5 spin F258 base factor afterFactor beforeAdd add adjusted reduced',
    'block-cut': 'name site h odd threshold count first last miss',
    'block-roll': 'name site h odd raw x threshold pass',
    'block-weight': 'jump defender1224 shooter1224 h even odd',
    'block-style': 'no swap passed tooLate P774 P817 stylePass askStyle qNo sendNo value write1341',
}


class Stats(NamedTuple):
    # Defender's P found via M or C, shooter's P from v71. All example lookups agree.
    jump: int = 40
    block: int = 40
    three: int = 40
    other84: int = 40
    other88: int = 40
    c2180: float = 0
    p308: float = 0
    other172: float = 0
    other200: float = 0


class Mod(NamedTuple):
    state: int = 0  # B1356
    position: int = 0  # other P668
    flag6930: bool = False
    flag6ad8: bool = False
    minus: bool = False  # 6A78 and B1352==7
    mode258: bool = False
    kind: int = 1
    weak: bool = False  # C2240


class Rate(NamedTuple):
    base: float
    factor: float
    scaled: float
    before: float
    add: float | None
    adjusted: float
    final: float


class Check(NamedTuple):
    raw: int
    odd: bool
    x: float
    threshold: float | None
    passed: bool


class Style(NamedTuple):
    query: int
    code: int
    value: int
    asked: bool


def pool(back=False, power=False, ultimate=False, a3=0):
    if back and a3 != 1:
        return (19,)
    seq = [10] if a3 == 1 else [8, 9, 10]
    if power:
        seq.append(13)
    if a3 != 2 and ultimate:
        seq.append(18)
    return tuple(seq)


DEFAULT, PLAIN = Stats(), Mod()


def rate(far, s=DEFAULT, m=PLAIN, no=1):
    j, b = s.jump, s.block
    if far:
        base = max(50.0, f(((j * 1.75 + b * 2.25 + s.three) / 4 + 85 - s.other88 * 0.25) * f(0.4) + 43))
    else:
        base = max(30.0, f(((b * 3 + j) / 4 + 100 - s.other84) * 0.5 + 20.5))
    factor = 1.0
    if m.state in (1, 2):
        changed = m.flag6930 or m.flag6ad8
        if far:
            if m.position in (5, 2, 4, 6):
                factor = f(0.8 if m.flag6930 else 0.85 if m.flag6ad8 else 0.9)
        elif m.position == 4:
            factor = f(0.5 if changed else 0.55)
        elif m.position in (1, 3, 6):
            factor = f(0.6 if changed else 0.65)
    scaled = f(base * factor)
    before = f(scaled - 5 * m.minus)
    if no in SPIN and not far:
        before = max(20.0, f(before * f(0.8)))
    if m.mode258 and m.kind == 1:
        before = 100.0
    add = None if far and m.mode258 else f(s.c2180) + f(s.p308) - f(s.other200 if far else s.other172)
    h = f(before + (add or 0.0))
    return Rate(base, factor, scaled, before, add, h, f(h * f(0.3)) if m.weak else h)


def weight(jump=40, defender=180, shooter=180):
    return f((min(f(shooter), 200) + 99 - (jump + min(f(defender), 200)) * 0.5) * f(0.8) - 80)


def roll(h, raw, odd=False):
    x = draw(raw)
    return Check(raw, odd, x, *test_limit(f(h), odd, x))


def interval(h, odd=False):
    """Accepted raw interval; ticks and consecutive draws are not assumed independent."""
    t = roll(h, 0, odd).threshold
    if t is None:
        return None, None, 0
    i = bisect_left(range(32768), t, key=draw)
    if odd:
        return i, 32767, 32768 - i
    n = 32768 if t == 100 else i
    return 0, n - 1, n


def fail(n, swap):
    return {8: 15, 9: 16}.get(n, n) if swap else n


def style(n, passed, too_late, second, swap=False):
    """Main window entered, including the failed long-angle branch. Not the 4FC049 path."""
    q = n if passed else fail(n, swap)
    candidate = fail(q, swap) if too_late else q
    asked = candidate != 18
    return Style(q, 9 if asked and not second else candidate, int(passed and not too_late), asked)


def verify(c):
    instructions(
        c,
        {
            0x4F839C: 'call 0x546c20',
            0x546C7F: 'cmp dword ptr [ebp + 0x10], 1',
            0x546C85: 'mov byte ptr [ebp - 0x26], 0xa',
            0x546C97: 'mov byte ptr [ebp - 0x27], 8',
            0x546CA7: 'mov byte ptr [ebp - 0x28], 9',
            0x546CB7: 'mov byte ptr [ebp - 0x29], 0xa',
            0x546CCA: 'movzx ecx, byte ptr [eax + 0x306]',
            0x546CD5: 'mov byte ptr [ebp - 0x2a], 0xd',
            0x546CE5: 'cmp dword ptr [ebp + 0x10], 2',
            0x546CEE: 'movzx ecx, byte ptr [eax + 0x331]',
            0x546CF9: 'mov byte ptr [ebp - 0x2b], 0x12',
            0x546D09: 'cmp dword ptr [ebp + 0xc], 0',
            0x546D0F: 'cmp dword ptr [ebp + 0x10], 1',
            0x546D1C: 'call 0x549e00',
            0x546D2D: 'call 0x549dd0',
            0x546D46: 'call 0x549e30',
            0x546D4B: 'mov byte ptr [ebp - 0x2c], 0x13',
            0x546D64: 'cmp dword ptr [ebp - 0x24], 1',
            0x546D68: 'jle 0x546d76',
            0x546D6A: 'call 0xaeaa00',
            0x546D70: 'idiv dword ptr [ebp - 0x24]',
            0x546DBA: 'mov al, byte ptr [ebp - 0x2d]',
            0x4F8E29: 'mov byte ptr [edx + 0x571], 1',
            0x54546A: 'add eax, 0x878',
            0x545482: 'mov eax, dword ptr [eax + 0xc]',
            0x545485: 'mov dword ptr [ecx + 0xc], eax',
        },
    )
    instructions(
        c,
        {
            0x4F8F5C: 'fild dword ptr [eax + 0x4c]',
            0x4F8F5F: 'fmul qword ptr [0x111e348]',
            0x4F8F68: 'fiadd dword ptr [ecx + 0x38]',
            0x4F8F6B: 'fdiv qword ptr [0x107ab58]',
            0x4F8F71: 'fadd qword ptr [0x107ddb0]',
            0x4F8F7A: 'fisub dword ptr [edx + 0x54]',
            0x4F8F7D: 'fmul qword ptr [0x107ab40]',
            0x4F8F83: 'fadd qword ptr [0x107eea8]',
            0x4F8F89: 'fstp dword ptr [ebp - 0x15c]',
            0x4F8F95: 'fcomp qword ptr [0x107e498]',
            0x4F8FBA: 'cmp dword ptr [ecx + 0x54c], 1',
            0x4F8FCF: 'cmp dword ptr [eax + 0x54c], 2',
            0x4F8FDF: 'cmp dword ptr [ecx + 0x29c], 4',
            0x4F8FE8: 'cmp dword ptr [0x11b6930], 0',
            0x4F8FF1: 'cmp dword ptr [0x11b6ad8], 0',
            0x4F8FFA: 'fld dword ptr [ebp - 0x15c]',
            0x4F9000: 'fmul qword ptr [0x107ab40]',
            0x4F900E: 'fld dword ptr [0x107a8e4]',
            0x4F9020: 'fmul dword ptr [ebp - 0x160]',
            0x4F9031: 'cmp dword ptr [edx + 0x29c], 1',
            0x4F903D: 'cmp dword ptr [eax + 0x29c], 3',
            0x4F9049: 'cmp dword ptr [ecx + 0x29c], 6',
            0x4F9052: 'cmp dword ptr [0x11b6930], 0',
            0x4F905B: 'cmp dword ptr [0x11b6ad8], 0',
            0x4F906A: 'fmul qword ptr [0x107e940]',
            0x4F908A: 'fmul qword ptr [0x107e958]',
            0x4F909E: 'fmul qword ptr [0x107e958]',
            0x4F90E0: 'cmp dword ptr [0x11b6a78], 0',
            0x4F90F5: 'cmp dword ptr [ecx + 0x548], 7',
            0x4F9104: 'fsub qword ptr [0x107a3b8]',
            0x4F9134: 'cmp edx, 0x73',
            0x4F914F: 'cmp edx, 0x76',
            0x4F915A: 'fmul qword ptr [0x107e950]',
            0x4F916C: 'fcomp qword ptr [0x107e488]',
            0x4F91A5: 'cmp dword ptr [eax + 0x568], 1',
            0x4F91AE: 'cmp dword ptr [ebp - 0x2c], 0x102',
            0x4F91B7: 'fld dword ptr [0x107cf10]',
            0x4F91D8: 'call 0x545460',
            0x4F91DD: 'fld dword ptr [eax + 0xc]',
            0x4F9213: 'fld dword ptr [edx + 0x134]',
            0x4F9222: 'fld dword ptr [eax + 0xac]',
            0x4F9234: 'fadd dword ptr [ebp - 0x158]',
            0x4F923A: 'fadd dword ptr [ebp - 0x150]',
            0x4F9240: 'fsub dword ptr [ebp - 0x154]',
            0x4F9252: 'movzx edx, byte ptr [ecx + 0x8c0]',
            0x4F9263: 'fmul qword ptr [0x107e420]',
            0x4F9284: 'push 1',
            0x4F9296: 'call 0x4cbf20',
            0x4F92A8: 'mov dword ptr [ecx + 0x6d0], 1',
            0x4F92BA: 'mov byte ptr [edx + 0x70b], 0',
            0x4F92D0: 'mov dword ptr [eax + 0x9b0], 4',
            0x4F92E0: 'mov dword ptr [ecx + 0x6d0], 0',
            0x4F92EA: 'cmp dword ptr [0x11b68a8], 0',
            0x4F92FC: 'mov byte ptr [ebp - 0x2d], 0xf',
            0x4F930B: 'mov byte ptr [ebp - 0x2d], 0x10',
        },
    )
    instructions(
        c,
        {
            0x4F94D4: 'je 0x4f97ee',
            0x4F94DD: 'fild dword ptr [ecx + 0x38]',
            0x4F94E0: 'fmul qword ptr [0x107f148]',
            0x4F94E9: 'fild dword ptr [edx + 0x4c]',
            0x4F94EC: 'fmul qword ptr [0x107f140]',
            0x4F94F7: 'fiadd dword ptr [eax + 0x58]',
            0x4F94FA: 'fdiv qword ptr [0x107ab58]',
            0x4F9500: 'fadd qword ptr [0x107ea30]',
            0x4F9509: 'fild dword ptr [ecx + 0x58]',
            0x4F950C: 'fmul qword ptr [0x107ea68]',
            0x4F9514: 'fmul qword ptr [0x107e618]',
            0x4F951A: 'fadd qword ptr [0x107f138]',
            0x4F952C: 'fcomp qword ptr [0x107e7f8]',
            0x4F9551: 'cmp dword ptr [eax + 0x54c], 1',
            0x4F9566: 'cmp dword ptr [edx + 0x54c], 2',
            0x4F9576: 'cmp dword ptr [eax + 0x29c], 5',
            0x4F9582: 'cmp dword ptr [ecx + 0x29c], 2',
            0x4F958E: 'cmp dword ptr [edx + 0x29c], 4',
            0x4F959A: 'cmp dword ptr [eax + 0x29c], 6',
            0x4F95A3: 'cmp dword ptr [0x11b6930], 0',
            0x4F95B2: 'fmul qword ptr [0x107e950]',
            0x4F95C0: 'cmp dword ptr [0x11b6ad8], 0',
            0x4F95CF: 'fmul qword ptr [0x107e598]',
            0x4F95E3: 'fmul qword ptr [0x107e5f0]',
            0x4F9625: 'cmp dword ptr [0x11b6a78], 0',
            0x4F963A: 'cmp dword ptr [edx + 0x548], 7',
            0x4F9649: 'fsub qword ptr [0x107a3b8]',
            0x4F9675: 'cmp dword ptr [eax + 0x568], 1',
            0x4F967E: 'cmp dword ptr [ebp - 0x2c], 0x102',
            0x4F9687: 'fld dword ptr [0x107cf10]',
            0x4F9693: 'cmp dword ptr [ebp - 0x2c], 0x102',
            0x4F969A: 'je 0x4f9729',
            0x4F96B5: 'call 0x545460',
            0x4F96BA: 'fld dword ptr [eax + 0xc]',
            0x4F96F0: 'fld dword ptr [edx + 0x134]',
            0x4F96FF: 'fld dword ptr [eax + 0xc8]',
            0x4F9711: 'fadd dword ptr [ebp - 0x184]',
            0x4F9717: 'fadd dword ptr [ebp - 0x17c]',
            0x4F971D: 'fsub dword ptr [ebp - 0x180]',
            0x4F972F: 'movzx edx, byte ptr [ecx + 0x8c0]',
            0x4F9740: 'fmul qword ptr [0x107e420]',
            0x4F9761: 'push 1',
            0x4F9773: 'call 0x4cbf20',
            0x4F9785: 'mov dword ptr [ecx + 0x6d0], 1',
            0x4F97BD: 'mov dword ptr [ecx + 0x6d0], 0',
            0x4F97C7: 'cmp dword ptr [0x11b68a8], 0',
            0x4F97D9: 'mov byte ptr [ebp - 0x2d], 0xf',
            0x4F97E8: 'mov byte ptr [ebp - 0x2d], 0x10',
            0x4F981D: 'mov byte ptr [ebp - 0x2d], 0xf',
            0x4F982C: 'mov byte ptr [ebp - 0x2d], 0x10',
        },
    )
    instructions(
        c,
        {
            0x4CBF29: 'call 0xb33c60',
            0x4CBF34: 'fstp dword ptr [ebp - 8]',
            0x4CBF51: 'call 0x49d800',
            0x4CBF68: 'call 0x49d800',
            0x4CBF86: 'call dword ptr [0x106d110]',
            0x4CBFA2: 'fstp dword ptr [ebp + 8]',
            0x4CBFB2: 'jne 0x4cbfc0',
            0x4CBFCF: 'jnp 0x4cbfe3',
            0x4CBFE1: 'jp 0x4cbfef',
            0x4F9FAF: 'mov dword ptr [ecx + 0x6d0], 0',
            0x4F9FE4: 'fld dword ptr [edx + 0x4c8]',
            0x4F9FF7: 'fld dword ptr [0x107eec0]',
            0x4FA01D: 'fld dword ptr [eax + 0x4c8]',
            0x4FA030: 'fld dword ptr [0x107eec0]',
            0x4FA056: 'fadd qword ptr [0x107e4e0]',
            0x4FA05F: 'fild dword ptr [eax + 0x38]',
            0x4FA062: 'fadd dword ptr [ebp - 0x948]',
            0x4FA068: 'fmul qword ptr [0x107ab40]',
            0x4FA070: 'fmul qword ptr [0x107e950]',
            0x4FA076: 'fsub qword ptr [0x107e4d8]',
            0x4FA07C: 'fstp dword ptr [ebp - 0x148]',
            0x4FA086: 'cmp ecx, 0x12',
            0x4FA089: 'jne 0x4fa119',
            0x4FA0B8: 'call 0x546dd0',
            0x4FA119: 'push 1',
            0x4FA12B: 'call 0x4cbf20',
            0x4FA135: 'je 0x4fbbfd',
            0x4FBBFD: 'mov byte ptr [ebp - 0x2d], 9',
            0x4FC501: 'cmp dword ptr [ecx + 0x6d0], 0',
            0x4FC508: 'jle 0x4fc51d',
            0x4FC516: 'mov byte ptr [eax + 0x53d], 1',
        },
    )
    reals(
        c,
        {
            0x4F8F5F: 3,
            0x4F8F6B: 4,
            0x4F8F71: 100,
            0x4F8F7D: 0.5,
            0x4F8F83: 20.5,
            0x4F8F95: 30,
            0x4F9000: 0.5,
            0x4F900E: 0.55,
            0x4F906A: f(0.6),
            0x4F908A: f(0.65),
            0x4F909E: f(0.65),
            0x4F9104: 5,
            0x4F915A: f(0.8),
            0x4F916C: 20,
            0x4F91B7: 100,
            0x4F9263: f(0.3),
            0x4F94E0: 1.75,
            0x4F94EC: 2.25,
            0x4F94FA: 4,
            0x4F9500: 85,
            0x4F950C: 0.25,
            0x4F9514: f(0.4),
            0x4F951A: 43,
            0x4F952C: 50,
            0x4F95B2: f(0.8),
            0x4F95CF: f(0.85),
            0x4F95E3: f(0.9),
            0x4F9649: 5,
            0x4F9687: 100,
            0x4F9740: f(0.3),
            0x4F9FF7: 200,
            0x4FA030: 200,
            0x4FA056: 99,
            0x4FA068: 0.5,
            0x4FA070: f(0.8),
            0x4FA076: 80,
        },
    )
    witnesses(
        c,
        {
            216823: 'v281 = (((double)*(int *)(v312 + 56) * 1.75',
            216833: '6) == 1 || *(_DWORD *)(*(_DWORD *)(this + 1488) + 1356) == 2 )',
            216859: '78 != 0 && *(_DWORD *)(*(_DWORD *)(this + 1488) + 1352) == 7 )',
            216866: 'if ( v325 != 258 )',
            216875: 'v281 = (double)v281 + *(float *)&v278 + v280 - v279;',
            216881: 'if ( sub_4CBF20(v281, 1) != 0 )',
            216923: '*(int *)(v312 + 76) * 3.0 + (double)*(int *)(v312 + 56)) / 4.0',
            216930: '6) == 1 || *(_DWORD *)(*(_DWORD *)(this + 1488) + 1356) == 2 )',
            216964: 'v288 = v288 * 0.800000011920929;',
            216978: 'v288 = (double)v288 + *(float *)&v289 + v291 - v290;',
            216983: 'if ( sub_4CBF20(v288, 1) != 0 )',
            217159: ')*(int *)(v312 + 56) + v53) * 0.5) * 0.800000011920929 - 80.0;',
            217160: 'if ( v324 == 18 )',
            217174: 'else if ( sub_4CBF20(v293, 1) != 0 )',
            217617: 'v324 = 9;',
            217788: '*(_BYTE *)(*(_DWORD *)(this + 1488) + 1341) = 1;',
            250198: 'a2[3] = *(this + 545);',
            250978: 'v15 = 13;',
            250981: 'if ( a3 != 2 && *(_BYTE *)(a1 + 817) != 0 )',
            250990: 'sub_549E30(&v22, &v5, v7, v9);',
            250996: 'v25 = sub_AEAA00() % v21;',
            252406: '*a2 = *this;',
            252413: '*a2 = *(this + 1);',
            252426: '*(this + 1) = &a3[v6 - (_DWORD)a4];',
        },
    )


def report(c, record, check):
    verify(c)
    for (back, power, ultimate), a3 in product(product(range(2), repeat=3), range(3)):
        seq = pool(back, power, ultimate, a3)
        for i, n in enumerate(seq):
            record(
                'block-pool',
                back,
                power,
                ultimate,
                a3,
                csv(seq),
                len(seq),
                '546D6A' if len(seq) > 1 else '',
                i,
                n,
            )
    stats = Stats(c2180=2.5, p308=1, other172=0.25, other200=5)
    for far, state, position, a, b, cut, spin, mode in product(
        range(2), (0, 1, 2), range(1, 7), *(range(2),) * 5
    ):
        if far and spin:
            continue
        m = Mod(state, position, a, b, cut, mode)
        s = rate(far, stats, m, 115 if spin else 1)
        record(
            'block-odds',
            far,
            state,
            position,
            a,
            b,
            cut,
            spin,
            mode,
            *map(number, (*s[:-1], rate(far, stats, m._replace(weak=True), 115 if spin else 1).final)),
        )
    odds = table('判斷', '呼叫點', '輸入', '偶數過的 r', '奇數過的 r')
    for label, pc, h in [
        ('近', 0x4F9296, rate(False).final),
        ('遠', 0x4F9773, rate(True).final),
        ('近受限', 0x4F9296, rate(False, m=Mod(weak=True)).final),
        ('身高', 0x4FA12B, weight()),
        ('非正', 0x4FA12B, weight(100, 201, 140)),
        ('小正', 0x4FA12B, weight(100, 200, 152)),
        ('恰百', 0x4F9296, 100.0),
        ('過百', 0x4F9296, 105.0),
    ]:
        spans = []
        for odd in range(2):
            lo, hi, n = interval(h, odd)
            spans.append(f'{lo}…{hi}' if n else '無')
            miss = ((lo - 1 if odd else hi + 1) if n else 0) if n != 32768 else None
            record(
                'block-cut', label, hx(pc), number(h), odd, number(roll(h, 0, odd).threshold), n, lo, hi, miss
            )
            for raw in sorted({0, 32767, lo, hi, miss} - {None}):
                t = roll(h, raw, odd)
                require(t.passed == (bool(n) and lo <= raw <= hi), 'roll edge')
                record(
                    'block-roll',
                    label,
                    hx(pc),
                    number(h),
                    odd,
                    raw,
                    number(t.x),
                    number(t.threshold),
                    int(t.passed),
                )
        odds.append(row(label, hx(pc), number(h), *spans))
    for j, d, s in product((0, 40, 100), (160, 180, 200, 220), (140, 152, 160, 180, 200, 220)):
        h = weight(j, d, s)
        record('block-weight', j, d, s, number(h), interval(h)[2], interval(h, True)[2])
    for power, ult in product(range(2), repeat=2):
        for n in (*pool(False, power, ult), 19):
            for swap, passed, late, b in product(range(2), repeat=4):
                v = style(n, passed, late, b, swap)
                if not v.asked and b:
                    continue
                record(
                    'block-style',
                    n,
                    swap,
                    passed,
                    late,
                    power,
                    ult,
                    b if v.asked else None,
                    int(v.asked),
                    v.query,
                    v.code,
                    v.value,
                    v.value,
                )
    document(
        'draw',
        '先抽號，再判值，還可能只把號換掉',
        [
            [
                '`4F839C → 546C20(P, 背後旗, 0)` 先放 8、9、10，P+774 添 13，+817 添 18。背後旗清整串，只剩 19。長度大於一才取 `%長度`。`block-pool` 另列第三參數 1（底為 10、不覆為 19）、2（不添 18），不表示同一入口。',
                '',
                '## 第一次 4CBF20：通過也可能被清掉',
                '',
                '只在[主門](block-range.md)及遠角成立時。J、B、T 是防守方所取 P+56、76、88，對方記 A。',
                '',
                '* 近 `4F9296`：`max(30, f(((3B+J)/4+100−A84)×.5+20.5))`。B球+1356 在 1/2：對方 +668=4 乘 .55f，1/3/6 乘 .65f；6930 或 6AD8 開則各用 .5、.6f。',
                '* 遠 `4F9773`：`max(50, f(((1.75J+2.25B+T)/4+85−.25A88)×.4f+43))`。同一球欄條件且 +668 是 5/2/4/6，乘 .9f；6930 開改 .8f，否則 6AD8 開改 .85f。',
                '* 各乘後存回。6A78 開且 B+1352=7 再減 5。近 115…118 再乘 .8f，至少 20。F=258 且 C+1384=1 覆成 100。再加 `C2180+P308−對方172`（遠改減對方 200，遠且 F=258 跳過整項）。+2240 非零最後才乘 .3f。`block-odds` 整數項全 40，加減項依序 2.5、1、.25、5，並列有無末乘。',
                '',
                '## 又一次 4CBF20：不改第五值',
                '',
                '過主門不論遠角、第一次抽值有沒有過，還會取 `Q(BlockIn)` 和 `Q(ShootOut)`。角或抽值敗，置 +1803=0、+1744=0，68A8 開時 8/9 改 15/16 **後**才問 Q。`t≥Q(ShootOut)` 又一次清 +1744、可改號。',
                '',
                '18 走 `546DD0`。其餘 `4FA12B` 問 `f((min(對方C1224,200)+99−(J+min(我C1224,200))×.5)×.8f−80)`，沒過換 9。**不重問 Q，不改 +1744**。正值送前還有 `4FC516` 置 B+1341，不等於 Host 通過。',
                '',
                '下表整數全 40、兩身高欄 180、無加減項、近受限另給 +2240。非正／小正另給 J=100、我 201/200、對方 140/152。`x=f(f(r/32767)×100)`，非正不過，正值抬到至少 4.9f。偶數要 x<h 或 h=100，奇數要 x≥f(100−h)。數的是輸入個數，不估實戰機率，也不把兩次時鐘奇偶綁在一起。',
                *odds,
            ]
        ],
        check,
    )
