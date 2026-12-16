"""The stationary, no-direction, area-8 D route. Local action 22 is neither a group nor a shot number."""

from itertools import product
from typing import NamedTuple

from assist_probe import document
from client import instructions, require, row, table
from client import single as f
from creation_ui import csv, witnesses
from jumper_draw import limits, resolve
from jumper_route import follow
from passing_dribble import zone
from passing_probe import CHAR, hx, indexed, slots
from passing_ranges import neighbor
from step_probe import reals
from step_turn import pivot

TABLES = {
    'assist-press': 'first20 second20 B1342 consumed hint C1480 points lastPC',
    'assist-area': 'C1428 near3 C1780 flag6AB4 base mark storeVA modified capped added effective',
    'assist-range': 'edge ulp xz area below3 below8 far52',
    'assist-22': 'K near3 C1780 mark C1480 C1524 C1528 rate pivot polls draws calls length',
    'assist-22-path': 'K near3 C1780 fn step pc op operand next',
}
ATTEMPT = 0x4BEBC0
GATE = 0x4CCEE0
FIRST = 0x4BF846
SECOND = 0x4C088C
MARK = {0: 0x4C1CB5, 1: 0x4C2147, 2: 0x4C3B38, 3: 0x4C2031}


class Attempt(NamedTuple):
    consumed: bool
    hint: bool
    saved: int
    points: int | None


def press(first, second, permit):
    """Given 1:1, no direction, v85(19) false. The second poll is a fresh read."""
    if not second:
        return Attempt(False, False, 40, None)
    if not permit:
        return Attempt(True, True, 40, None)
    return Attempt(True, False, 22, 2)


def middle(d, a=50, b=50, extra=0):
    """49D920 as passed at 4C1173. One final single-precision store, not a spill per product."""
    d, a, b, extra = map(f, (d, a, b, extra))
    require(zone(d) == 8, 'area 8 only')
    left = (6.25 - d) * (a * f(0.4) + f(55.4))
    right = (d - 2) * ((a + b) * 0.5 * f(0.4) + 25)
    return f((left + right) / 4.25 + extra)


class Adjustment(NamedTuple):
    mark: int
    modified: float
    capped: float
    added: float


def adjust(base, position, near, bonus, *, flag=False, extra=0):
    """Local 22 only. Near = the 3.0 query found a player. The 1.8 cone is empty in BOTH cases.

    Distance <8, area 8, turn code 0, switches 6A78/68A4/69A4 off. 549CA0 +84=+60.
    `extra` is the C+2176 reading (only loaded on one arm). No arbitrary defender model.
    """
    require(position in range(7) and bonus in (0, 1, 2), 'fixture position/bonus')
    h = f(base)
    if near:
        mark = 2 if bonus else 0
        if bonus and position in (1, 4):
            h = f(h * 1.75) if flag else 100.0
        elif bonus and position:
            h = f(h * f(1.2))
    elif bonus:
        mark = 3
        if position in (1, 4):
            h = 100.0
        elif position:
            h = f(h * f(1.3 if position in (3, 5) else 1.4))
    else:
        mark = 1
        if position in (1, 4, 6):
            h = f(h * f(1.2))
    cap = min(88.0, h)
    return Adjustment(mark, h, cap, cap if near else f(cap + f(extra)))


def entrance(c, first, second, permit):
    # C1868=0, 6A34 off. 1:1, C1384=1, mask 0. No direction even if 20 is present.
    take = {
        0x4BEBEE,
        0x4BEC02,
        0x4BEC99,
        0x4BECF1,
        0x4BEFAD,
        0x4BF330,
        0x4BF764,
        0x4BF872 if first else 0x4BF84D,
    }
    if not second:
        take.add(0x4C0893)
    elif permit:
        take.update((0x4C08BB, 0x4C0917, 0x4C0A93, 0x4C0AD0, 0x4C0B37, 0x4C0B53, 0x4C0B9B))
    if not second:
        take.update((0x4C0A80, 0x4C3F86))  # stop before dispatch if no 20; 6AEC off here
    stop = 0x4C0D15 if second and permit else 0x4C3FF0 if not second else 0x4C526E
    seq = tuple(follow(c.asm(ATTEMPT), ATTEMPT, stop, take))
    pcs = {p for p, *_ in seq}
    a = press(first, second, permit)
    require(
        {FIRST, SECOND, 0x4BF2D0} <= pcs and (0x4BF86B in pcs) == bool(first),
        'two polls and optional direction',
    )
    require(
        (0x4C08A1 in pcs, 0x4C08C9 in pcs, 0x4C0B7A in pcs, 0x4C0904 in pcs)
        == (a.consumed, a.hint, a.saved == 22, a.points == 2),
        'press stores',
    )
    return seq


def selection(c, k, near, bonus):
    # Two separate (local - 22) jump tables. Don't replace the second by motion number 22.
    take = {0x4C10E7, 0x4C1B0F, 0x4C1B8F, 0x4C3B60, 0x4C3C74, 0x4C3D07, 0x4C3D5D, 0x4C3DB6}
    if k == 2:
        take.update((0x4C3BE6, 0x4C3C3E, 0x4C3FAC))
    if near:
        take.update((0x4C1CD3, 0x4C21FE))
        if bonus:
            if bonus == 1:
                take.add(0x4C3783)
            take.update((0x4C3816, 0x4C38B5, 0x4C38CC, 0x4C391F, 0x4C394B, 0x4C3980, 0x4C39E4))
        else:
            take.add(0x4C3792)
    else:
        take.update((0x4C1D07, 0x4C1D99, 0x4C2192))
        if bonus:
            if bonus == 1:
                take.add(0x4C1DAE)
            take.update((0x4C1DEB, 0x4C1E02, 0x4C1E7B, 0x4C1EAD, 0x4C1ECA, 0x4C1EFC))
        else:
            take.update((0x4C1DBD, 0x4C2077))
    return take


def drive(c, k, near, bonus):
    """PC walk for the supplied readings, no calls inlined. P+84=P+88=50, C+1428=0, no cap."""
    require(k in (1, 2), 'reviewed K')
    code = c.asm(ATTEMPT)
    seq = list(entrance(c, True, True, True))
    for pc, jump, stop, choices in (
        (0x4C0D15, 0x4C5274, 0x4C3FF0, selection(c, k, near, bonus)),
        (0x4C3FF0, 0x4C52F0, 0x4C526E, {0x4C4081, 0x4C422D, 0x4C5050}),
    ):
        start = indexed(c, jump, 22 - 22)
        seq.append((*next(x for x in code if x[0] == pc), start))
        seq.extend(follow(code, start, stop, choices))
    pcs = [p for p, *_ in seq]
    calls = [p for p, op, _, _ in seq if op == 'call']
    marks = [p for p in pcs if p in MARK.values()]
    a = adjust(middle(3.75), 0, near, bonus)
    require(marks == [MARK[0]] + ([MARK[a.mark]] if a.mark else []), '22 marker writes')
    require(
        [
            p
            for p in pcs
            if p in (0x4C3F59, 0x4C3F76, 0x4C40F3, 0x4C4110, 0x4C4157, 0x4C4164, 0x4C4239, 0x4C42AB)
        ]
        == [0x4C3F59, 0x4C3F76, 0x4C4157, 0x4C4164, 0x4C4239, 0x4C42AB],
        'one draw, then pivot',
    )
    require(
        [p for p in pcs if p in (0x4C1173, 0x4C3C7C, 0x4C215B, 0x4C3C46, 0x4C3FBF)]
        == [0x4C1173] + ([] if near else [0x4C215B]) + ([0x4C3C46, 0x4C3FBF] if k == 1 else []),
        'which additions and reads',
    )
    return a.mark, seq, calls


def verify(c):
    slots(c, CHAR, {40: 0x47CCC0, 83: 0x4D44F0, 85: 0x4D4460, 97: 0x4CBED0})
    instructions(
        c,
        {
            0x485273: 'call 0xb40ec0',
            0x4853F0: 'cmp dword ptr [ebp - 0xc8], 2',
            0x4853F7: 'jne 0x4854a0',
            0x48541B: 'call 0x4ccee0',
            0x4854AD: 'call 0x4ccee0',
            0x485507: 'call 0x4ce300',
            0x4859C3: 'call 0x4e4270',
            0x485BA3: 'fstp dword ptr [edx + 0x720]',
            0x485BB5: 'fcomp qword ptr [0x111e330]',
            0x485BC0: 'jne 0x485bfb',
            0x485BD6: 'mov dword ptr [edx + 0x6f4], 0',
            0x485BF4: 'mov byte ptr [ecx + 0x898], 0',
            0x4CCEF2: 'cmp dword ptr [ecx + 0x4f8], 1',
            0x4CCEF9: 'jne 0x4cd03d',
            0x4CCF11: 'cmp dword ptr [ebp - 8], 4',
            0x4CCF15: 'je 0x4cd02c',
            0x4CCF24: 'movzx ecx, byte ptr [eax + 0x53a]',
            0x4CCF2D: 'jne 0x4cd02a',
            0x4CCF3F: 'cmp dword ptr [ebp - 0xc], 1',
            0x4CCF43: 'je 0x4ccf5a',
            0x4CCF5D: 'cmp dword ptr [ecx + 0x5f4], 0x2a',
            0x4CCF69: 'cmp dword ptr [edx + 0x5f4], 0x2b',
            0x4CCF75: 'call 0x4bebc0',
            0x4BEBD6: 'cmp dword ptr [eax + 0x568], 1',
            0x4BEBEB: 'and edx, 1',
            0x4BECCD: 'fld dword ptr [ecx + 0x74c]',
            0x4BECF1: 'jne 0x4bef8a',
            0x4BEF90: 'cmp dword ptr [eax + 0x5dc], 1',
            0x4BEFAA: 'cmp edx, 1',
            0x4BEFAD: 'je 0x4bf2b7',
            0x4BF2C3: 'mov dword ptr [ebp - 0x20], 0x28',
            0x4BF2D0: 'mov dword ptr [edx + 0x5c8], 0x28',
            0x4BF313: 'push 0x13',
            0x4BF323: 'mov edx, dword ptr [eax + 0x154]',
            0x4BF329: 'call edx',
            0x4BF330: 'je 0x4bf757',
            0x4BF830: 'push 0x14',
            0x4BF840: 'mov eax, dword ptr [edx + 0x154]',
            0x4BF846: 'call eax',
            0x4BF84D: 'je 0x4c0876',
            0x4BF865: 'mov eax, dword ptr [edx + 0x14c]',
            0x4BF86B: 'call eax',
            0x4BF872: 'je 0x4c0876',
            0x4C0876: 'push 0x14',
            0x4C0886: 'mov eax, dword ptr [edx + 0x154]',
            0x4C088C: 'call eax',
            0x4C0893: 'je 0x4c0a7c',
            0x4C0899: 'push 0x14',
            0x4C08A1: 'call 0x541b60',
            0x4C08B2: 'movzx ecx, byte ptr [eax + 0x53e]',
            0x4C08BB: 'jne 0x4c08d3',
            0x4C08BD: 'push 0',
            0x4C08BF: 'push 3',
            0x4C08C1: 'push 3',
            0x4C08C9: 'call 0x49b2a0',
            0x4C08D9: 'mov dword ptr [edx + 0x6e8], 0',
            0x4C08EB: 'cmp dword ptr [eax + 0x62c], 0xc',
            0x4C08F2: 'sete cl',
            0x4C08F5: 'add ecx, 2',
            0x4C0904: 'mov dword ptr [eax + 0x55c], ecx',
            0x4C09C9: 'cmp dword ptr [eax + 0x62c], 8',
            0x4C09D2: 'mov dword ptr [ebp - 0x20], 0x16',
            0x4C0A7C: 'cmp dword ptr [ebp - 0x20], 0x28',
            0x4C0A80: 'je 0x4c3f78',
            0x4C0A93: 'jne 0x4c0ab4',
            0x4C0B02: 'cmp dword ptr [ecx + 0x568], 1',
            0x4C0B11: 'call 0x5807f0',
            0x4C0B16: 'mov dword ptr [ebp - 0xf0], eax',
            0x4C0B30: 'cmp dword ptr [ebp - 0xf0], 0',
            0x4C0B37: 'jne 0x4c0b3e',
            0x4C0B4A: 'movzx eax, byte ptr [edx + 0x2bc]',
            0x4C0B77: 'mov edx, dword ptr [ebp - 0x20]',
            0x4C0B7A: 'mov dword ptr [ecx + 0x5c8], edx',
            0x4C0B86: 'call 0x53b480',
            0x4C0B8B: 'fstp dword ptr [ebp - 0xdc]',
            0x4C0B9B: 'jne 0x4c0cea',
            0x4C0CEA: 'mov edx, dword ptr [ebp - 0x20]',
            0x4C0CF9: 'sub eax, 0x16',
            0x4C0D02: 'cmp dword ptr [ebp - 0x378], 0x1e',
            0x4C0D15: 'jmp dword ptr [ecx*4 + 0x4c5274]',
            0x4C1136: 'cmp dword ptr [eax + 0x62c], 8',
            0x4C1146: 'fld dword ptr [ecx + 0xa8]',
            0x4C1150: 'fld dword ptr [ebp - 0xdc]',
            0x4C115F: 'fild dword ptr [edx + 0x58]',
            0x4C116C: 'fild dword ptr [eax + 0x54]',
            0x4C1173: 'call 0x49d920',
            0x4C117B: 'fstp dword ptr [ebp - 0xec]',
            0x49D924: 'fld dword ptr [ebp + 0x10]',
            0x49D927: 'fsubr qword ptr [0x107e430]',
            0x49D930: 'fmul qword ptr [0x107e618]',
            0x49D936: 'fadd qword ptr [0x107e610]',
            0x49D941: 'fsub qword ptr [0x111e350]',
            0x49D94A: 'fadd dword ptr [ebp + 0xc]',
            0x49D94D: 'fmul qword ptr [0x107ab40]',
            0x49D953: 'fmul qword ptr [0x107e618]',
            0x49D959: 'fadd qword ptr [0x107e478]',
            0x49D963: 'fdiv qword ptr [0x107e608]',
            0x49D969: 'fadd dword ptr [ebp + 0x14]',
            0x49D96C: 'fstp dword ptr [ebp - 4]',
            0x53A574: 'call 0x477f30',
            0x53A579: 'fldz',
            0x53A57B: 'fstp dword ptr [ebp - 8]',
            0x53A581: 'call 0x487d10',
            0x53AE74: 'call 0x581500',
            0x53AFD9: 'call 0x53a560',
            0x53AFF1: 'jnp 0x53b007',
            0x53B007: 'fld dword ptr [ebp - 0x48]',
            0x53B00A: 'fld dword ptr [ebp + 0xc]',
            0x53B00D: 'fcompp',
            0x53B011: 'test ah, 0x41',
            0x53B014: 'jne 0x53b01b',
            0x53B01B: 'xor eax, eax',
            0x4C1B4C: 'fld dword ptr [0x107e6f4]',
            0x4C1B55: 'push 0',
            0x4C1B58: 'fld dword ptr [0x107e6f0]',
            0x4C1B74: 'call 0x53ad80',
            0x4C1B79: 'mov dword ptr [ebp - 0xe8], eax',
            0x4C1B7F: 'cmp dword ptr [0x11b6930], 0',
            0x4C1B88: 'cmp dword ptr [0x11b6ad8], 0',
            0x4C1B8F: 'je 0x4c1c18',
            0x4C1C19: 'fld dword ptr [0x107e6f4]',
            0x4C1C22: 'push 1',
            0x4C1C25: 'fld dword ptr [0x107e41c]',
            0x4C1C41: 'call 0x53ad80',
            0x4C1C46: 'mov dword ptr [ebp - 0xf4], eax',
            0x4C1C58: 'add edx, 0x164',
            0x4C1C79: 'add eax, 0x4bc',
            0x4C1C99: 'call 0x53a560',
            0x4C1C9E: 'fstp dword ptr [ebp - 0xe0]',
            0x4C1CB5: 'mov byte ptr [ecx + 0xe19], 0',
            0x4C1CCC: 'cmp dword ptr [ebp - 0xf4], 0',
            0x4C1CD3: 'jne 0x4c21f7',
            0x4C1CD9: 'fld dword ptr [ebp - 0xe0]',
            0x4C1CDF: 'fcomp qword ptr [0x107ab28]',
            0x4C1CE7: 'test ah, 5',
            0x4C1CEA: 'jp 0x4c21f7',
            0x4C1CF0: 'cmp dword ptr [ebp - 0x20], 0x16',
            0x4C1D00: 'cmp dword ptr [edx + 0x62c], 8',
            0x4C1D7E: 'call 0x4d4690',
            0x4C1D89: 'cmp dword ptr [ebp - 0x110], 6',
            0x4C1D92: 'cmp dword ptr [ebp - 0x110], 3',
            0x4C1D99: 'jne 0x4c1da1',
            0x4C1DA7: 'cmp dword ptr [ecx + 0x6f4], 1',
            0x4C1DAE: 'je 0x4c1dc3',
            0x4C1DB6: 'cmp dword ptr [edx + 0x6f4], 2',
            0x4C1DBD: 'jne 0x4c203d',
            0x4C1E51: 'cmp dword ptr [ebp - 0x20], 0x16',
            0x4C1E74: 'cmp dword ptr [edx + 0x594], 3',
            0x4C1E83: 'fmul dword ptr [0x107e3e8]',
            0x4C1E97: 'cmp dword ptr [eax + 0x594], 4',
            0x4C1EA6: 'cmp dword ptr [ecx + 0x594], 1',
            0x4C1EAF: 'fld dword ptr [0x107e3ec]',
            0x4C1EC3: 'cmp dword ptr [edx + 0x594], 5',
            0x4C1ED2: 'fmul dword ptr [0x107e3f0]',
            0x4C1EE6: 'cmp dword ptr [eax + 0x594], 6',
            0x4C1EF5: 'cmp dword ptr [ecx + 0x594], 2',
            0x4C1F04: 'fmul dword ptr [0x107e3f4]',
            0x4C2031: 'mov byte ptr [ecx + 0xe19], 3',
            0x4C2052: 'cmp dword ptr [eax + 0x594], 4',
            0x4C2061: 'cmp dword ptr [ecx + 0x594], 1',
            0x4C2070: 'cmp dword ptr [edx + 0x594], 6',
            0x4C207F: 'fmul dword ptr [0x107e3f8]',
            0x4C2147: 'mov byte ptr [ecx + 0xe19], 1',
            0x4C215B: 'call 0x545460',
            0x4C2160: 'fld dword ptr [eax + 8]',
            0x4C2163: 'fstp dword ptr [ebp - 0xd8]',
            0x54546A: 'add eax, 0x878',
            0x54547C: 'mov edx, dword ptr [eax + 8]',
            0x54547F: 'mov dword ptr [ecx + 8], edx',
            0x4C217A: 'mov ecx, dword ptr [eax + 0x54]',
            0x4C2189: 'mov eax, dword ptr [edx + 0x3c]',
            0x4C2192: 'je 0x4c21d8',
            0x4C21F7: 'cmp dword ptr [ebp - 0xe8], 0',
            0x4C21FE: 'je 0x4c3776',
            0x4C373F: 'mov dword ptr [ecx + 0x6f4], 0',
            0x4C3751: 'fstp dword ptr [edx + 0x720]',
            0x4C377C: 'cmp dword ptr [eax + 0x6f4], 1',
            0x4C378B: 'cmp dword ptr [ecx + 0x6f4], 2',
            0x4C3792: 'jne 0x4c3b59',
            0x4C37FB: 'call 0x4d4690',
            0x4C3806: 'cmp dword ptr [ebp - 0x160], 6',
            0x4C380F: 'cmp dword ptr [ebp - 0x160], 3',
            0x4C3816: 'jne 0x4c381d',
            0x4C386B: 'call 0x53a560',
            0x4C3870: 'fstp dword ptr [ebp - 0x168]',
            0x4C387C: 'fcomp qword ptr [0x107ab28]',
            0x4C3887: 'jp 0x4c3b3f',
            0x4C391B: 'cmp dword ptr [ebp - 0x20], 0x16',
            0x4C3931: 'cmp dword ptr [ecx + 0x62c], 8',
            0x4C3944: 'cmp dword ptr [edx + 0x594], 3',
            0x4C3953: 'fmul dword ptr [0x107e3fc]',
            0x4C396A: 'cmp dword ptr [eax + 0x594], 4',
            0x4C3979: 'cmp dword ptr [ecx + 0x594], 1',
            0x4C3982: 'fld dword ptr [0x107e400]',
            0x4C398E: 'cmp dword ptr [0x11b6ab4], 0',
            0x4C3995: 'je 0x4c39ab',
            0x4C399D: 'fmul dword ptr [ebp - 0x16c]',
            0x4C39AB: 'fld dword ptr [0x107cf10]',
            0x4C39BF: 'cmp dword ptr [edx + 0x594], 6',
            0x4C39CE: 'cmp dword ptr [eax + 0x594], 5',
            0x4C39DD: 'cmp dword ptr [ecx + 0x594], 2',
            0x4C39EC: 'fmul dword ptr [0x107e404]',
            0x4C3B38: 'mov byte ptr [edx + 0xe19], 2',
            0x4C3B59: 'cmp dword ptr [0x11b6a78], 0',
            0x4C3B9D: 'call 0x4ba510',
            0x4BA513: 'fld dword ptr [0x107e9b0]',
            0x4C3BA2: 'fstp dword ptr [ebp - 0xd0]',
            0x4C3C2B: 'mov edx, dword ptr [ecx + 0x1298]',
            0x4C3C3E: 'jne 0x4c3c52',
            0x4C3C46: 'fmul dword ptr [ebp - 0xd4]',
            0x4C3C61: 'fld dword ptr [ebp - 0xec]',
            0x4C3C67: 'fld dword ptr [ebp - 0xd0]',
            0x4C3C6D: 'fcompp',
            0x4C3C74: 'jp 0x4c3c82',
            0x4C3C7C: 'fstp dword ptr [ebp - 0xec]',
            0x4C3CBA: 'fadd dword ptr [ebp - 0xd8]',
            0x4C3CC0: 'fstp dword ptr [ebp - 0xec]',
            0x4C3D07: 'jne 0x4c3d56',
            0x4C3D56: 'cmp dword ptr [0x11b68a4], 0',
            0x4C3DAF: 'cmp dword ptr [0x11b69a4], 1',
            0x4C3F40: 'fld dword ptr [ebp - 0xec]',
            0x4C3F59: 'call 0x4c8f20',
            0x4C3F70: 'mov edx, dword ptr [eax + 0x184]',
            0x4C3F76: 'call edx',
            0x4C3FC5: 'mov ecx, dword ptr [ebp - 0x20]',
            0x4C3FD4: 'sub edx, 0x16',
            0x4C3FDD: 'cmp dword ptr [ebp - 0x384], 0x1e',
            0x4C3FF0: 'jmp dword ptr [eax*4 + 0x4c52f0]',
            0x4C4059: 'call 0x4d4690',
            0x4C4064: 'cmp dword ptr [0x11b6a74], 0',
            0x4C4071: 'cmp dword ptr [ebp - 0x198], 6',
            0x4C407A: 'cmp dword ptr [ebp - 0x198], 3',
            0x4C4081: 'jne 0x4c4139',
            0x4C40F3: 'call 0x4c8f20',
            0x4C4110: 'call eax',
            0x4C4157: 'mov byte ptr [eax + 0x5f8], 0',
            0x4C4164: 'mov dword ptr [ecx + 0x5f4], 0xb',
            0x4C4212: 'call 0x4d4690',
            0x4C421D: 'cmp dword ptr [ebp - 0x1a0], 6',
            0x4C4226: 'cmp dword ptr [ebp - 0x1a0], 3',
            0x4C422D: 'jne 0x4c4239',
            0x4C4239: 'fld dword ptr [0x107e8f0]',
            0x4C423F: 'fstp dword ptr [ebp - 0x1a8]',
            0x4C4260: 'fld dword ptr [ebp - 0x1a8]',
            0x4C4266: 'fstp dword ptr [esp]',
            0x4C42AB: 'call 0x52b820',
            0x4C504D: 'and edx, 1',
            0x4C5050: 'je 0x4c526e',
        },
    )
    reals(
        c,
        {
            0x49D927: 6.25,
            0x49D930: f(0.4),
            0x49D936: f(55.4),
            0x49D941: 2,
            0x49D94D: 0.5,
            0x49D953: f(0.4),
            0x49D959: 25,
            0x49D963: 4.25,
            0x4C1B4C: -1,
            0x4C1B58: 1.8,
            0x4C1C25: 3,
            0x4C1CDF: 8,
            0x4C1E83: 1.3,
            0x4C1EAF: 100,
            0x4C1ED2: 1.3,
            0x4C1F04: 1.4,
            0x4C207F: 1.2,
            0x4C387C: 8,
            0x4C3953: 1.2,
            0x4C3982: 1.75,
            0x4C39AB: 100,
            0x4C39EC: 1.2,
            0x4BA513: 88,
            0x4C4239: 1.75,
        },
    )
    witnesses(
        c,
        {
            165755: '4760) == 2',
            165769: '4CCEE0',
            191976: '1480) = 40',
            192078: 'this, 20',
            192079: '&v259',
            192488: 'this, 20',
            192491: '1342',
            192523: 'v260 = 22;',
            193061: '1480) = v260',
            193099: '49D920',
            193148: '53AD80',
            193157: '3.0, 1, -1.0',
            193165: 'v218 = 3.0;',
            193166: '3609) = 0',
            193191: 'v184 = v185;',
            193229: '11B6AB4',
            193271: '3609) = 2',
            193837: '3609) = 3',
            193866: '3609) = 1',
            193870: '545460',
            193903: 'v220',
            193954: '4C8F20',
            192583: '1524) = 11',
            192599: '1.75',
            192600: '52B820',
            244645: '[1] = 0.0',
            245159: '487D10',
            250197: '544',
            175231: '6.25 - a3',
        },
    )
    require((c.u32(0x4C5274), c.u32(0x4C52F0)) == (0x4C10DA, 0x4C3FF7), 'first entries for local 22')
    gate = tuple(follow(c.asm(GATE), GATE, 0x4CCF7A, {0x4CCF43}))
    require([p for p, op, *_ in gate if op == 'call'] == [0x4CCF75], 'ordinary D call')


def report(c, record, check):
    verify(c)
    for x, y, ok in product(range(2), repeat=3):
        a = press(x, y, ok)
        path = entrance(c, x, y, ok)
        record('assist-press', x, y, ok, int(a.consumed), int(a.hint), a.saved, a.points, hx(path[-1][0]))
    base = middle(3.75)
    example = table('3 內有人', '+1780', 'S+3609', '位置 0', '位置 1/4', '位置 2', '位置 3', '位置 5', '位置 6')
    for near, b, flag in product(range(2), range(3), range(2)):
        values = []
        for pos in range(7):
            a = adjust(base, pos, near, b, flag=flag)
            record(
                'assist-area',
                pos,
                near,
                b,
                flag,
                base,
                a.mark,
                hx(MARK[a.mark]),
                a.modified,
                a.capped,
                a.added,
                limits(a.added).effective,
            )
            values.append(f'{a.added:.4f}')
        if not flag:
            require(values[1] == values[4], 'same positions in this slice')
            example.append(row(near, b, a.mark, *values[:4], *values[5:]))
    for d, delta in product((2.425, 3, 6.25, 8), (-1, 0, 1)):
        x = neighbor(f(d), delta)
        record('assist-range', d, delta, x, zone(x), int(x < 3), int(x < 8), int(x >= f(2.425)))
    for k, near, b in product((1, 2), range(2), range(3)):
        mark, path, calls = drive(c, k, near, b)
        record(
            'assist-22',
            k,
            near,
            b,
            mark,
            22,
            11,
            0,
            1.75,
            pivot(0, 0),
            csv(hx(p) for p in calls if p in (FIRST, SECOND)),
            calls.count(0x4C3F59),
            csv(map(hx, calls)),
            len(path),
        )
        for i, (pc, op, arg, nxt) in enumerate(path, 1):
            if (
                op.startswith('j')
                or op == 'call'
                or pc in (*MARK.values(), 0x4BF2D0, 0x4C0B7A, 0x4C09D2, 0x4C0904, 0x4C4157, 0x4C4164)
            ):
                record('assist-22-path', k, near, b, hx(ATTEMPT), i, hx(pc), op, arg, hx(nxt))
    require(
        [resolve(10000, base, iter([(False, r)])).final for r in (5000, 30000)] == [10000, 0],
        'sample D outcomes',
    )
    document(
        'shot',
        '從站姿按 D 到待辦 11:0：兩次問 20，兩個用 22 的跳表',
        [
            [
                '## 先讀 20，再讀一次',
                '',
                '取球 1、階段 1、B+1338=0、C+1444=1、非待辦 42/43。`48541B`（K=2）或 `4854AD`（另給 K=1）到 `4CCEE0 → 4CCF75`。例本機 1:1，C+1384=1、+1400=0、+1868=0、6A34 關。不是[被抄的 22:2](jumper-attempt.md)。',
                '',
                '1. `4BF2D0` 初始化 C+1480=40。v85(19) 假，`4BF846` 問 **20**；若真，另問 v83，給無方向。兩邊都到 `4C088C` 重問 20。`assist-press` 兩次結果分別給，沒說相鄰讀值通常不同。',
                '2. **第二次**有才 `4C08A1` 消耗 20。B+1342 零只交 3:3。否則清 +1768、區 8 寫 B+1372=2、`4C09D2` 取局部碼 **22**。`5807F0` 取得人、P+700 零，`4C0B7A` 存入 C+1480。',
                '3. `4C0D15` 和 `4C3FF0` 各以碼減 22 作索引。前一個的第零格去 `4C10DA`，後一個去 `4C3FF7`，中間還有機率式與 `v97`。不是把 22 當成 `11:22`。',
            ],
            [
                '## 區 8，三公尺那次有沒有人',
                '',
                '兩處 C 顯示 `v218=3.0`、`v184=v185`，不能照抄。`4C1C99` 和 `4C386B` 都是 `53A560` 回來**立即 fstp**，向量差的 Y 已歸零。和 8 比的是這次存下的平面長度。3.0 是 `4C1C41` 查人的半徑，不是持球秒。',
                '',
                '* 只取 6930/6AD8 關、角碼 0、區 8、離框 3.75、1.8f 那次沒人。`53AD80` 的末比較是嚴格小於，a4=1 查 3 時需看 `581500`。只給該函式有無回人；另一路 1.8 也有人的修正不在表內。',
                '* `4C1CB5` 先置 0。查 3 回空、距離 <8：+1780 是 1/2 寫 3，否則寫 1。回人而 1.8 仍空：+1780 是 1/2 才寫 2，否則留 0。**都不以 +2200 為條件**。',
                f'* `49D920` 取 a=P+84、b=P+88、d=平面長、e=P+168。`((6.25−d)(a×.4f+55.4f)+(d−2)((a+b)×.5×.4f+25))/4.25+e` 存 float。a=b=50、e=0，基值 **{base:.8f}**。',
                '* 下表是交給 `4C8F20` 的輸入，不是投中率。6A78、68A4、69A4、6AB4 都關，`549CA0` 的 +84=+60，K=1 那次乘 1。`4BA510` 上限 88 後才加額外值：查 3 空時 `545460` 第三格 C+2176，這裡給 0；查 3 有人這一路沒取該格。',
                *example,
                '',
                '`assist-area` 也給 6AB4 開，僅這裡的 3 內有人、+1780 有、位置 1/4 從置 100 改乘 1.75。`assist-range` 試 float 鄰值，欄位是不同函式的孤立比較，不是所有區域都走同一式。',
            ],
            [
                '## 得到值，也還沒離手',
                '',
                '位置 0，`4C3F59 → 4C3F76` 做一次[抽值和寫入](jumper-draw.md)，6AF4 關、偶、r=5000 會過，30000 不過。`assist-22-path` 走到 `4C526E` 前，K=1 開計次、K=2 關，兩者皆 6AEC 開。穩定角碼 0、6A74 關，所以沒經過另抽的 `4C40F3`。',
                '',
                '`4C4157 / 4164` 寫待辦 **11:0**，再取 1.75 交 `52B820`，C+1776 非 3 取 [33:17](step-turn.md)。[下一個分支](assist-turn.md)要重新讀待辦、距離，並不是立刻換成出手。',
            ],
        ],
        check,
    )
