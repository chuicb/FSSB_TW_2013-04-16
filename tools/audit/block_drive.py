"""4FFD50 against group 11, class 5. A different clock window, two optional draws and a temporary 19:6."""

from itertools import product
from math import acos, sin
from typing import NamedTuple

from block_draw import interval, pool, roll
from block_probe import document
from block_route import dispatch
from block_second import strength
from board_context import Candidate
from client import instructions, require, row, table
from client import single as f
from creation_ui import csv, witnesses
from opening_probe import string
from origins import checked_sample
from passing_probe import hx, indexed
from passing_ranges import neighbor
from passing_timing import LISTS
from pick_notices import at, sweep
from releases import query_time
from steal_clips import candidates
from steal_probe import number
from step_probe import reals
from step_spatial import fmt

TABLES = {
    'block-drive': 'no list name clip frames rate QBlock lower upper ticks BlockStart Block ShootOut',
    'block-drive-key': 'no list clip marker offset ratio key rootOffset origin ballOffset ball',
    'block-lane': 'trial center delta K C1768 dot side d t C1803 reason passVA',
    'block-power': 'own60 other60 B1356 position K C2240 add minus base scale h tail retry fail',
    'block-extra': 'type pc odd h low high count',
    'block-dunk': 'case pass P811 P818 main extra flavor h75 P774 P817 index asks code value tail site send1242 after',
}
DRIVE = 0x4FFD50


class Window(NamedTuple):
    q: float
    low: float
    high: float

    def allows(self, t):
        return max(self.low, f(0.2)) < f(t) < self.high


def window(raw):
    # Q already contains the additional .1. Do not collapse the three stores.
    q = query_time(raw)
    r = f(f(q - f(0.1)) - f(0.4))
    return Window(q, f(r - f(0.3)), r)


def reach(jump=40, block=40, extra=0, bonus=0):
    side = f((3 * block + jump) / 4 * f(0.008) + f(0.52))
    outer = f((1.5 * block + 1.5 * jump) / 4 * f(0.012) + f(1.1) + f(extra))
    return side, f(outer + f(bonus))


class Lane(NamedTuple):
    back: bool
    side: float
    reason: str
    active: bool


def lane(w, t, d=1, cosine=1, *, k=2, locked=False, limits=None):
    """The two horizontal readings of the distance agree here. Keep the actual signed sine test."""
    d, cosine = f(d), f(cosine)
    require(-1 <= cosine <= 1 and d >= 0, 'finite example')
    back = k == 1 and cosine < 0
    side = f(f(sin(f(acos(cosine)))) * d)
    a, b = limits if limits is not None else reach()
    for reject, label in (
        (locked, '1768'),
        (k != 1 and cosine < 0, '方向'),
        (not 0 <= side <= a, '側距'),
        (not w.allows(t), '秒'),
        (not d < b, '總距'),
    ):
        if reject:
            return Lane(back, side, label, bool(locked))
    return Lane(back, side, '過', True)


class Rate(NamedTuple):
    base: float
    factor: float
    main: float
    tail: float
    retry: float
    fail: float


def rate(own=40, other=40, *, state=0, position=0, k=2, weak=False, add=0, p392=0, other116=0, minus=False):
    require(own > 0 and other > 0, 'positive P+60')
    x = min(65.0, max(5.0, f((own + 100 - other) * 0.5 - 15)))
    m = f(0.4) if state in (1, 2) and position in (0, 1, 3, 4) else 1.0
    v = f(f(f(x * m) - 5 * minus) + f(add) + f(p392) - f(other116))
    if weak:
        v = f(v * f(0.3))
    if k == 1:
        v = min(f(v * f(1.2)), 90.0)
    return Rate(
        x,
        m,
        v,
        strength(own, other),
        f(other / (5 * own) + 13),
        f(min(50, max(15, (other + 50 - own) * f(0.58)))),
    )


class Call(NamedTuple):
    code: int
    value: int
    tail: int
    site: int
    draws: tuple


def decide(
    test,
    r,
    *,
    power=False,
    ultimate=False,
    index=0,
    will=False,
    rescue=False,
    first=0,
    main=0,
    extra=0,
    flavor=0,
    odd=False,
):
    """Group 11. Flags combine the global switch AND the skill. 4CBF20 calls only, same parity per row."""
    if test.reason == '1768':
        return Call(10, 0, -1, 0x50065F, ())
    options = pool(test.back, power, ultimate, 1)
    code = options[index % len(options)]
    if test.reason != '過':
        return Call(code, 0, -1, 0x502723, ())
    draws = []

    def passes(site, h, raw):
        draws.append(site)
        return roll(h, raw, odd).passed

    tail = int(not passes(0x500726, r.tail, first) or test.back)
    if not passes(0x500ACC, r.main, main):
        if rescue and passes(0x501E84, r.fail, extra):
            return Call(code, 2, 2, 0x5021C8, tuple(draws))
        return Call(code, 0, -1, 0x50244F, tuple(draws))
    if will and passes(0x500B82, r.retry, extra):
        return Call(code, 7, -1, 0x501078, tuple(draws))
    if code == 18:
        site = 0x501236
    else:
        site = 0x5018ED if passes(0x50124F, 75, flavor) else 0x501E23
    return Call(code, 2, tail, site, tuple(draws))


def verify(c):
    require(
        [p for p, o, a in c.asm(DRIVE) if (o, a) == ('call', '0x4cbf20')]
        == [0x500726, 0x500ACC, 0x500B82, 0x50124F, 0x501E84],
        'draw sites',
    )
    require(
        indexed(c, 0x539F60, 4, 0x539F8C) == 0x537B88 and indexed(c, 0x444E54, 5) == 0x440869,
        '11:6 in both tables',
    )
    instructions(
        c,
        {
            0x440871: 'call 0x4459c0',
            0x440876: 'mov dword ptr [ebp - 0x1c], 1',
            0x440886: 'mov edx, dword ptr [ebp - 0x1c]',
            0x440889: 'mov dword ptr [ecx], edx',
            0x537B9F: 'call 0x43e550',
            0x537BAE: 'mov ecx, dword ptr [ebp - 0x2ec]',
            0x537BB4: 'mov dword ptr [ebp - 0x2e8], ecx',
            0x537BBA: 'cmp dword ptr [ebp - 0x2e8], 0',
            0x537BC1: 'jne 0x537cec',
            0x537CEC: 'cmp dword ptr [ebp - 0x2e8], 1',
            0x537CF3: 'jne 0x537fde',
            0x537F9B: 'fld dword ptr [0x1079ee4]',
            0x537FA5: 'fld1',
            0x537FD0: 'mov edx, dword ptr [eax + 0x2c]',
            0x537FD3: 'call edx',
            0x537FD9: 'jmp 0x538472',
            0x4FFDA9: 'cmp dword ptr [ecx + 0x568], 1',
            0x4FFDB0: 'jne 0x4ffdbf',
            0x4FFDB5: 'call 0x5807f0',
            0x4FFDBA: 'mov dword ptr [ebp - 0x80], eax',
            0x4FFDC5: 'mov eax, dword ptr [edx + 0x4e8]',
            0x4FFDCB: 'mov dword ptr [ebp - 0x80], eax',
            0x4FFDCE: 'cmp dword ptr [ebp - 0x80], 0',
            0x5807FC: 'mov ecx, dword ptr [eax + 0x68]',
            0x580806: 'call 0x5852e0',
        },
    )
    witnesses(
        c,
        {
            134531: 'sub_4459C0((int)v5, "B_RUN_DRIVEIN_DUNK_RIGHT_1");',
            134533: '*a4 = 1;',
            243585: 'sub_43E550(v405, a2, a3, &v403);',
            243587: 'v404 = v403;',
            243590: 'if ( v404 == 1 )',
            243619: '_DWORD, _DWORD, _DWORD, _DWORD, _DWORD, _DWORD))(*this + 44))(',
            243624: '1.0,',
            243625: '0.1f,',
            219356: 'v203 = v2;',
        },
    )
    require(string(c, 0x4FFF58) == 'Block', 'not ShootOut')
    instructions(
        c,
        {
            0x4FFDD2: 'jne 0x4ffdd9',
            0x4FFDF9: 'call 0x4cc180',
            0x4FFDFE: 'fstp dword ptr [ebp - 0x34]',
            0x4FFE0C: 'mov dword ptr [edx + 0x590], ecx',
            0x4FFE18: 'mov ecx, dword ptr [eax + 0x5dc]',
            0x4FFE27: 'mov cl, byte ptr [eax + 0x5e5]',
            0x4FFE56: 'add eax, 0x164',
            0x4FFE7D: 'call 0x53a510',
            0x4FFE93: 'lea eax, [ebp - 0x38]',
            0x4FFEB3: 'add eax, 0x4bc',
            0x4FFEDA: 'call 0x53a510',
            0x4FFF06: 'fstp dword ptr [ebp - 0x18]',
            0x4FFF12: 'call 0xfe0eb6',
            0x4FFF1A: 'fstp dword ptr [ebp - 0x3f8]',
            0x4FFF32: 'call 0xfe0e98',
            0x4FFF3A: 'fstp dword ptr [ebp - 0x3fc]',
            0x4FFF52: 'fmul dword ptr [ebp - 0x38]',
            0x4FFF55: 'fstp dword ptr [ebp - 0x58]',
            0x4FFF99: 'call 0x534cf0',
            0x4FFFA4: 'fstp dword ptr [ebp - 0x20]',
            0x4FFFCA: 'cmp dword ptr [ebp - 0x5c], 0x12',
            0x4FFFCE: 'jne 0x4ffff0',
            0x4FFFF9: 'fstp dword ptr [ebp - 0x20]',
            0x500005: 'fstp dword ptr [ebp - 0x64]',
            0x50000E: 'mov byte ptr [edx + 0x70b], 1',
            0x500021: 'fild dword ptr [ecx + 0x4c]',
            0x500034: 'fild dword ptr [eax + 0x38]',
            0x50003B: 'call 0x502750',
            0x500043: 'fstp dword ptr [ebp - 0x88]',
            0x500056: 'fld dword ptr [edx + 0x140]',
            0x500085: 'call 0x502780',
            0x500099: 'call 0x549020',
            0x50009E: 'fadd qword ptr [ebp - 0x40c]',
            0x5000A4: 'fstp dword ptr [ebp - 0x94]',
            0x5000BF: 'mov eax, dword ptr [edx + 0x8c]',
            0x500105: 'mov edx, dword ptr [eax + 0x8c]',
            0x500128: 'call 0x53a560',
            0x50012D: 'fstp dword ptr [ebp - 0x90]',
            0x500186: 'mov edx, dword ptr [ecx + 0x1298]',
            0x500192: 'cmp dword ptr [ebp - 0x330], 1',
            0x500199: 'jne 0x5001be',
            0x50019B: 'mov dword ptr [ebp - 0x1c], 1',
            0x5001A5: 'fcomp qword ptr [0x111e340]',
            0x5001B0: 'jp 0x5001bc',
            0x5001B2: 'mov dword ptr [ebp - 0x84], 1',
            0x5001C1: 'fcomp qword ptr [0x111e340]',
            0x5001CC: 'jne 0x5001d5',
            0x5001CE: 'mov dword ptr [ebp - 0x1c], 1',
            0x5004CB: 'mov eax, dword ptr [edx + 0x6e8]',
            0x5004DE: 'je 0x500666',
            0x5004EA: 'mov dword ptr [ecx + 0x6d0], 0',
            0x500622: 'push 0xa',
            0x50065F: 'call eax',
            0x500661: 'jmp 0x502725',
            0x500666: 'cmp dword ptr [ebp - 0x1c], 0',
            0x50066A: 'je 0x502456',
            0x500670: 'fld dword ptr [ebp - 0x58]',
            0x500673: 'fcomp qword ptr [0x111e340]',
            0x50067B: 'test ah, 1',
            0x50067E: 'jne 0x502456',
            0x500684: 'fld dword ptr [ebp - 0x58]',
            0x500687: 'fld dword ptr [ebp - 0x88]',
            0x50068D: 'fcompp',
            0x500691: 'test ah, 1',
            0x500694: 'jne 0x502456',
            0x50069A: 'fld dword ptr [ebp - 0x64]',
            0x50069D: 'fld dword ptr [ebp - 0x34]',
            0x5006A0: 'fcompp',
            0x5006A4: 'test ah, 0x41',
            0x5006A7: 'jne 0x502456',
            0x5006AD: 'fld dword ptr [ebp - 0x34]',
            0x5006B0: 'fld dword ptr [ebp - 0x20]',
            0x5006B3: 'fcompp',
            0x5006B7: 'test ah, 0x41',
            0x5006BA: 'jne 0x502456',
            0x5006C0: 'fld dword ptr [ebp - 0x34]',
            0x5006CB: 'test ah, 0x41',
            0x5006CE: 'jne 0x502456',
            0x5006D4: 'fld dword ptr [ebp - 0x90]',
            0x5006DA: 'fld dword ptr [ebp - 0x94]',
            0x5006E0: 'fcompp',
            0x5006E4: 'test ah, 0x41',
            0x5006E7: 'jne 0x502456',
            0x5006F9: 'fild dword ptr [edx + 0x3c]',
            0x5006FF: 'fidiv dword ptr [eax + 0x3c]',
            0x500730: 'je 0x50073e',
            0x500732: 'mov dword ptr [ebp - 0xa0], 0',
            0x50073E: 'mov dword ptr [ebp - 0xa0], 1',
            0x50074F: 'je 0x50075b',
            0x500751: 'mov dword ptr [ebp - 0xa0], 1',
            0x500767: 'fild dword ptr [eax + 0x3c]',
            0x500773: 'fisub dword ptr [ecx + 0x3c]',
            0x500799: 'jp 0x5007a9',
            0x5007BA: 'jne 0x5007c8',
            0x5007C8: 'cmp dword ptr [ebp - 0x5c], 0x12',
            0x5007CC: 'jne 0x500835',
            0x500841: 'cmp dword ptr [eax + 0x54c], 1',
            0x500848: 'je 0x500863',
            0x500856: 'cmp dword ptr [edx + 0x54c], 2',
            0x50085D: 'jne 0x50092c',
            0x500866: 'cmp dword ptr [eax + 0x29c], 0',
            0x50086D: 'jne 0x5008a0',
            0x5008A3: 'cmp dword ptr [ecx + 0x29c], 3',
            0x5008AA: 'jne 0x5008e6',
            0x5008E9: 'cmp dword ptr [edx + 0x29c], 1',
            0x5008F0: 'je 0x5008fe',
            0x5008F5: 'cmp dword ptr [eax + 0x29c], 4',
            0x5008FC: 'jne 0x50092a',
            0x500946: 'cmp dword ptr [0x11b6a78], 0',
            0x50094D: 'je 0x500976',
            0x50095B: 'cmp dword ptr [edx + 0x548], 7',
            0x500962: 'jne 0x500976',
            0x50097C: 'fstp dword ptr [ebp - 0xa4]',
            0x500997: 'call 0x545460',
            0x50099C: 'fld dword ptr [eax + 0xc]',
            0x5009DB: 'fld dword ptr [edx + 0x188]',
            0x5009EA: 'fld dword ptr [eax + 0x74]',
            0x5009F9: 'fadd dword ptr [ebp - 0xa8]',
            0x5009FF: 'fadd dword ptr [ebp - 0x98]',
            0x500A05: 'fsub dword ptr [ebp - 0x9c]',
            0x500A0B: 'fstp dword ptr [ebp - 0xac]',
            0x500A17: 'movzx edx, byte ptr [ecx + 0x8c0]',
            0x500A20: 'je 0x500a34',
            0x500A5F: 'mov edx, dword ptr [ecx + 0x1298]',
            0x500A6B: 'cmp dword ptr [ebp - 0x360], 1',
            0x500A72: 'jne 0x500aa5',
            0x500A97: 'jne 0x500aa5',
            0x500AD6: 'je 0x501e2a',
            0x500B2F: 'je 0x50108e',
            0x500B41: 'je 0x50108e',
            0x500B4A: 'fild dword ptr [edx + 0x3c]',
            0x500B59: 'fild dword ptr [ecx + 0x3c]',
            0x500B62: 'fdivp st(1)',
            0x500B6A: 'fstp dword ptr [ebp - 0xc8]',
            0x500F99: 'push 1',
            0x500FC0: 'push 0',
            0x500FC2: 'push 0',
            0x500FC4: 'push -1',
            0x5010DE: 'jne 0x50123d',
            0x50117D: 'mov ecx, dword ptr [ebp - 0xa0]',
            0x501240: 'fld dword ptr [ebp - 0xa4]',
            0x501259: 'je 0x5018f4',
            0x501832: 'mov eax, dword ptr [ebp - 0xa0]',
            0x5018EA: 'mov eax, dword ptr [edx + 0x74]',
            0x5018ED: 'call eax',
            0x5018EF: 'jmp 0x501e25',
            0x501D6A: 'mov edx, dword ptr [ebp - 0xa0]',
            0x501E20: 'mov eax, dword ptr [edx + 0x74]',
            0x501E23: 'call eax',
            0x501E25: 'jmp 0x502451',
            0x501E34: 'cmp dword ptr [0x11b6af8], 0',
            0x501E3B: 'je 0x501e9a',
            0x501E49: 'movzx eax, byte ptr [edx + 0x332]',
            0x501E52: 'je 0x501e9a',
            0x501E62: 'fild dword ptr [edx + 0x3c]',
            0x501E6C: 'fild dword ptr [eax + 0x3c]',
            0x501E73: 'call 0x5027c0',
            0x501E8E: 'je 0x501e9a',
            0x501EA1: 'je 0x5021cf',
            0x501EF9: 'call 0x545d00',
            0x501F61: 'mov dword ptr [edx + 0x6d0], 2',
            0x5020EB: 'call 0x546c20',
            0x502112: 'push 2',
            0x5021C8: 'call eax',
            0x5021D5: 'mov byte ptr [ecx + 0x70b], 0',
            0x5021FB: 'mov dword ptr [eax + 0x6d0], 0',
            0x50238A: 'call 0x546c20',
            0x502399: 'push -1',
            0x50244F: 'call eax',
            0x502451: 'jmp 0x502725',
            0x50245C: 'mov byte ptr [ecx + 0x70b], 0',
            0x502469: 'mov dword ptr [edx + 0x6d0], 0',
            0x502660: 'call 0x546c20',
            0x502723: 'call eax',
            0x502725: 'push 6',
            0x502727: 'push 0x13',
            0x50272F: 'call 0x52cf00',
        },
    )
    reals(
        c,
        {
            0x537F9B: f(0.1),
            0x4FFF9E: f(0.1),
            0x4FFFF3: f(0.4),
            0x4FFFFF: f(0.3),
            0x5006C3: f(0.2),
            0x502757: 3,
            0x502760: 4,
            0x502766: f(0.008),
            0x50276C: f(0.52),
            0x502787: 1.5,
            0x502790: 1.5,
            0x502798: 4,
            0x50279E: f(0.012),
            0x5027A4: f(1.1),
            0x500702: 37.5,
            0x500708: 12.5,
            0x50076A: 100,
            0x500776: 0.5,
            0x50077C: 15,
            0x50078E: 5,
            0x50079B: 5,
            0x5007AF: 65,
            0x5007BC: 65,
            0x500875: f(0.4),
            0x5008AC: f(0.4),
            0x500904: f(0.4),
            0x50096A: 5,
            0x500976: 75,
            0x500A28: f(0.3),
            0x500A7A: f(1.2),
            0x500A8C: 90,
            0x500A99: 90,
            0x500B5C: 5,
            0x500B64: 13,
            0x5027C9: 50,
            0x5027D2: f(0.58),
            0x5027D8: 50,
            0x502801: 15,
        },
    )
    witnesses(
        c,
        {
            219352: 'if ( *(_DWORD *)(this + 1384) == 1 )',
            219353: 'v2 = sub_5807F0(v214);',
            219355: 'v2 = *(_DWORD *)(this + 1256);',
            219360: 'v219 = sub_4CC180((float *)*(_DWORD *)(a2 + 40));',
            219361: '*(_DWORD *)(this + 1424) = *(_DWORD *)a2;',
            219388: 'ouble)v205 * v216 + (double)v204 * v215 + (double)v206 * v217;',
            219392: '*(float *)&v213 = v80 * v218;',
            219395: 'b_534CF0((int *)this, v212, v228, *v79) - 0.10000000149011612;',
            219406: '*(float *)&v224 = *(float *)&v224 - 0.4000000059604645;',
            219407: 'v210 = *(float *)&v224 - 0.30000001192092896;',
            219409: '*(_BYTE *)(this + 1803) = 1;',
            219411: 'X_4 = (float)*(int *)(*(_DWORD *)(this + 1256) + 56);',
            219415: 'v78 = sub_502780(X, X_4a, *(float *)(*(_DWORD *)(this + 1256) + 320));',
            219416: 'v5 = sub_549020(this) + v78;',
            219428: ')(this + 1404) + 92))(*(_DWORD *)(this + 1404)) + 4760) == 1 )',
            219431: 'if ( *(float *)&v226 < 0.0 )',
            219434: 'else if ( *(float *)&v226 >= 0.0 )',
            219504: 'if ( *(_DWORD *)(*(_DWORD *)(a2 + 40) + 1768) != 0 )',
            219506: '*(_DWORD *)(this + 1744) = 0;',
            219537: 'LOBYTE(v2) = sub_52CF00(this, 19, 6);',
            219540: 'if ( v225 == 0',
            219541: '|| *(float *)&v213 < 0.0',
            219542: '|| v201 < (double)*(float *)&v213',
            219543: '|| v219 <= (double)v210',
            219544: '|| *(float *)&v224 <= (double)v219',
            219545: '|| v219 <= 0.20000000298023224',
            219546: '|| v198 <= (double)v199 )',
            219595: '(this + 1256) + 60) / (double)*(int *)(a2 + 60) * 37.5 - 12.5;',
            219596: 'v195 = sub_4CBF20(v192, 1) == 0;',
            219598: 'v195 = true;',
            219599: '1256) + 60) + 100.0 - (double)*(int *)(a2 + 60)) * 0.5 - 15.0;',
            219622: '6) == 1 || *(_DWORD *)(*(_DWORD *)(this + 1488) + 1356) == 2 )',
            219648: '78 != 0 && *(_DWORD *)(*(_DWORD *)(this + 1488) + 1352) == 7 )',
            219652: 'v193 = sub_545460((_DWORD *)this, v146)[3];',
            219658: 'v192 = (double)v192 + *(float *)&v193 + v197 - v196;',
            219660: 'v192 = v192 * 0.30000001192092896;',
            219663: 'v192 = v192 * 1.2000000476837158;',
            219669: 'if ( sub_4CBF20(v192, 1) == 0 )',
            219672: '6AF8 != 0 && *(_BYTE *)(*(_DWORD *)(this + 1256) + 818) != 0 )',
            219676: 'X_4d = sub_5027C0(Xb, X_4c);',
            219684: 'd *)this, a2, (float *)(this + 1612), (float *)(this + 1624));',
            219687: '*(_DWORD *)(this + 1744) = 2;',
            219710: 'v161 = sub_546C20(*(_DWORD *)(this + 1256), 0, 1);',
            219727: '2,',
            219733: '*(_BYTE *)(this + 1803) = 0;',
            219736: '*(_DWORD *)(this + 1744) = 0;',
            219786: '|| *(_BYTE *)(a2 + 811) == 0',
            219787: '(double)*(int *)(*(_DWORD *)(this + 1256) + 60) * 5.0) + 13.0,',
            219790: '*(_DWORD *)(this + 1744) = 2;',
            219792: 'v190 = sub_546C20(v203, v202, 1);',
            219818: 'else if ( sub_4CBF20(v194, 1) != 0 )',
            220145: 'LOBYTE(v2) = sub_52CF00(this, 19, 6);',
            220166: '* 3.0 + a1) / 4.0 * 0.00800000037997961 + 0.5199999809265137);',
            220172: '* 1.5) / 4.0 * 0.012000000104308128 + 1.100000023841858 + a3);',
            220178: 'if ( (a1 + 50.0 - a2) * 0.5799999833106995 > 50.0 )',
            220180: 'if ( (a1 + 50.0 - a2) * 0.5799999833106995 <= 15.0 )',
            252058: 'BYTE *)(this + 1509) == 38 || *(_BYTE *)(this + 1509) == 39) )',
        },
    )


def inspect(route, idx, motions, drive_tracks, record):
    require(motions[11, 6][-1].aux == 1, '11:6 aux')
    stages = {}
    for n in sorted(k for k, t in route.classes.items() if t == 5):
        require(
            n in route.seventeen and dispatch(Candidate(2, 11, n, True), route.classes).target == DRIVE,
            'class and alternate',
        )
        name = motions[11, n][-1].name
        for tag in LISTS:
            q = None
            if idx.get(tag, name):
                options, q = candidates(idx, tag, name)
                require(len(options) == 1, 'one name per list')
            require((n == 21) == (q is None), 'only 21 missing')
            w = window(q.event_time('Block') if q else None)
            ticks = [i for i in range(1, 11) if w.allows(i * 0.125)]
            events = (None,) * 3
            if q:
                steps = sweep(q)[1]
                events = tuple(at(steps, k) for k in ('BlockStart', 'Block', 'ShootOut'))
                for k in ('BlockStart', 'Block'):
                    a = checked_sample(q, drive_tracks[k][q.source, q.index], k)
                    require(a is not None, 'explicit marker')
                    record(
                        'block-drive-key',
                        n,
                        tag,
                        q.key,
                        k,
                        a.event_offset,
                        number(a.fraction),
                        a.key,
                        a.origin.offset,
                        fmt(a.origin.xyz),
                        a.ball.offset,
                        fmt(a.ball.xyz),
                    )
                    if n == 6:
                        stages[tag, k] = a
                if n == 6:
                    require(events == (6, 9, 10) and ticks == [2, 3, 4], '11:6 schedule')
                    stages[tag] = q
            record(
                'block-drive',
                n,
                tag,
                name,
                q.key if q else '',
                q.frames if q else None,
                number(q.rate if q else None),
                *map(number, w),
                csv(ticks),
                *events,
            )
    return stages


def report(c, route, idx, motions, drive_tracks, record, check):
    verify(c)
    stages = inspect(route, idx, motions, drive_tracks, record)
    w = window(stages['M'].event_time('Block'))
    limits = reach()
    for name, center in zip(
        ('低', '高', '秒底', '側', '遠', '正', '背'), (w.low, w.high, f(0.2), *limits, 0, -1), strict=True
    ):
        for sign, k, locked in product((-1, 0, 1), (1, 2), range(2)):
            if center == 0:
                x = sign * 2.0**-149
            else:
                x = neighbor(center, sign) if center > 0 else -neighbor(-center, -sign)
            if abs(x) > 1 and name == '背':
                continue
            d = x if name in ('側', '遠') else 1
            t = x if name in ('低', '高', '秒底') else 0.25
            cosine = x if name in ('正', '背') else 0 if name == '側' else 1
            a = lane(w, t, d, cosine, k=k, locked=locked)
            record(
                'block-lane',
                name,
                number(center),
                sign,
                k,
                locked,
                *map(number, (cosine, a.side, d, t)),
                int(a.active),
                a.reason,
                '500726' if a.reason == '過' else '',
            )
    for (u, v), state, pos, k, weak, add, minus in product(
        ((40, 40), (70, 10), (10, 70)), (0, 1, 2), range(6), (1, 2), range(2), (0, 5), range(2)
    ):
        r = rate(u, v, state=state, position=pos, k=k, weak=weak, add=add, minus=minus)
        record('block-power', u, v, state, pos, k, weak, add, minus, *map(number, r))
    r = rate()
    rows = []
    for label, pc, h in (
        ('尾欄', 0x500726, r.tail),
        ('主抽', 0x500ACC, r.main),
        ('重投', 0x500B82, r.retry),
        ('補救', 0x501E84, r.fail),
        ('分向', 0x50124F, 75),
    ):
        for odd in (0, 1):
            a, b, count = interval(h, odd)
            record('block-extra', label, hx(pc), odd, number(h), a, b, count)
            if not odd:
                rows.append(row(hx(pc), label, number(h), f'{a}…{b}', count))
    cases = {'一般': lane(w, 0.25), '未到': lane(w, 0.125), '鎖定': lane(w, 0.25, locked=True)}
    for name, will, rescue, main, extra, flavor, p, u in product(
        cases, range(2), range(2), *((0, 32767),) * 3, range(2), range(2)
    ):
        for i in range(1 + p + u):
            t = decide(
                cases[name],
                r,
                power=p,
                ultimate=u,
                index=i,
                will=will,
                rescue=rescue,
                main=main,
                extra=extra,
                flavor=flavor,
            )
            record(
                'block-dunk',
                name,
                int(cases[name].reason == '過'),
                will,
                rescue,
                main,
                extra,
                flavor,
                number(75) if 0x50124F in t.draws else '',
                p,
                u,
                i,
                csv(map(hx, t.draws)),
                t.code,
                t.value,
                t.tail,
                hx(t.site),
                int(t.value == 7),
                '19:6',
            )
    document(
        'drive',
        '另一種出手：11:6 能擋的不是 ShootOut 那一刻',
        [
            [
                '**換例，不延長 11:1。** 另給 2 已在 11:6、+1737=1、+1768=0、鍵 7 通過[讀鍵](block-route.md)；2 先、每步 .125、沒有先加一步，兩人相距 1，7 在 2 和 L+356 之間。`4C704F → 4FFD50`。能力整數取 40，修正全零，K=2。',
                '',
                '## 先看 2 的 +1828，時刻卻由 7 查',
                '',
                f'* `4FFDF9` 取對方時間，`4FFF99` 用本人的清單查對方組號的 `Block`。先 Q={number(w.q)}，接著扣 .1f、扣 .4f 得上界 {number(w.high)}、再扣 .3f 得下界 {number(w.low)}。每次存回單精度。**兩端都不含**，還要 >.2f。適合的讀數是第 2、3、4 步。',
                '* 動畫並非當場播到 `Block`。兩清單各一段 71 格、30 格/秒。C.v78 路徑 `537B88`，`43E550` 第四參數回 1，`537CEC` 走[另算縮放](block-contact.md)的臂，`537FD3` 仍給倍率 1、轉場 .1f。若原段不被打斷， `BlockStart` 第 6 推、`Block` 第 9 推，`ShootOut` 第 10 推。前兩個名字本身不下達封阻。',
                '* `block-drive` 對[25 個類 5](block-route.md)各查 M/F，都是[25 指令](block-second.md)對手名單內的號。21 兩列未對到，依查時缺鍵代入 Q=.1f，**不補動作或骨點**。ticks 只列 1…10 次讀數落在窗內的序號，未代入各號的播速與其他條件。`block-drive-key` 每個有段的組合列兩個鍵。',
                f'* `53A510` 兩個 XZ 方向從投者出發，分別指向 L+356 和防守者。K≠1 要點積 ≥0；K=1 可負，另記背後。`sin(acos(dot))×距離` 要在 [0,{number(limits[0])}]，重讀兩人水平距離卻要 **< {number(limits[1])}**。保留 `4FFF1A` 等單精度捨入，正背後 −1 的側距甚至會略負。',
                '* `502750` 側限 `(3×P76+P56)/4×.008f+.52f`；`502780` 距限 `(P76+P56)×1.5/4×.012f+1.1f+P320`，另加 `549020`（本例角色 3、1:19 為零）。對手 +1768 非零先送 10/0，不看這些門，也不走 `50245C` 清自己 +1803。',
                '* C 的 L219417、219424 都記 v5。PE `500128 → 50012D` 確有**第二個**距離結果，`5006D4` 起比兩欄，不能當兩者永遠相等。方向用 C7+1212 對 C2.v35，最後距離是兩人的 v35；例中兩個位置讀數一致。',
            ],
            [
                '## 先抽尾欄，後抽值',
                '',
                '下表是各自到該點的偶數輸入，非抽數分布或五抽全做。[比較式](block-draw.md)相同，`block-extra` 也列奇數。',
                *table('呼叫點', '用途', '傳入', '過的 r', '個數'),
                *rows,
            ],
            [
                '* 先抽 `自己P60/對P60×37.5−12.5`，過記 0、敗記 1，背後強置 1。主抽起值 `(自己P60+100−對P60)×.5−15` 夾到 5…65。B+1356 為 1/2 且對 P+668 是 0/1/3/4 才乘 .4f；6A78 開且 B+1352=7 扣 5，再加 [C+2180](block-adjust.md) 和 P+392、扣對 P+116。+2240 非零乘 .3f；K=1 乘 1.2f 再封頂 90。`block-power` 的 add 是 +2180，另兩項為零。',
                '* 主抽過，6A48 與**對方** P+811 同開才試 `對P60/(自己P60×5)+13`；過先送 [1242](block-retry.md)，再送 7、尾 −1。沒試或沒過送 2，帶原尾。非 18 才抽 75 決定[方向](block-contact.md)。組 18 另有時窗和主抽，**不套本表**。',
                '* 主抽敗，6AF8 與**己方** P+818 同開才試 `(對P60+50−自己P60)×.58f` 夾到 15…50；過走 `545D00`、值 2、尾 **2**，第六欄由其回值決定。不過值 0。技能見[位元表](block-second.md)。',
                '* `546C20` 第三參數為 1：從 10 開始，+774 加 13，+817 加 18；不因背後改成 19。`block-dunk` 掃這些選項（index 為取餘後，兩個技能欄代表各自兩旗都開，第一抽 r=0）。`50065F` 固定 10 不用池。送後 `501084` 或 `50272F` 才設自己 `19:6`；不是播送出的號。',
            ],
        ],
        check,
    )
    return stages
