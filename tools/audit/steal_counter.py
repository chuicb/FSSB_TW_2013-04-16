"""22:2: check 20 BEFORE adding dt. The one-second test is not a one-second deadline in wall time."""

from itertools import product
from typing import NamedTuple

from client import instructions, require, row, single, table
from creation_ui import witnesses
from opening_probe import census
from passing_dribble import zone
from passing_probe import CHAR, hx, indexed, slots
from passing_ranges import neighbor
from steal_pop import interrupt
from steal_probe import distance, document, number
from step_probe import reals
from step_spatial import fmt, vec

TABLES = {
    'steal-response': 'time no C1580 near held20 B1342 outcome clear1868 reset1480 v85 consume20 viaVA',
    'steal-near': 'hoopX x z distance area side square veto90 veto130 result site',
    'steal-reset': 'checks round before afterD afterS afterDt',
    'steal-intervene': 'label Rpos hoop dist area R1868 access U52 B1342 path search21 otherNo target updated21',
}


class Near(NamedTuple):
    length: float
    side: bool
    square: bool
    first: bool
    second: bool


def near(position, hoop):
    """World X sign test, not the player's facing direction. Finite, stable poses throughout."""
    a, b = vec(position), vec(hoop)
    x, _, z = a
    bx, _, bz = b
    r = single(0.3)
    side = single(bx + r) >= x if bx > 0 else single(bx - r) < x
    box = bx - r <= x <= bx + r and bz - r <= z <= bz + r
    d = distance(a, b)
    return Near(d, side, box, box or not side and d < single(1.6), not side and 1.5 < d < single(2.425))


class Response(NamedTuple):
    path: str
    poll: bool = False
    consumed: bool = False
    via: int | None = None


def shot(no, time, area, blocked, held, enabled):
    """After reaching 4BECCD for group 22 only; held is a successful v85(20)."""
    if no != 2 or single(time) >= 1:
        return Response('非此支')
    if area == 12 or area == 6 and blocked:
        return Response('區退')
    if not held:
        return Response('讀零', True)
    if not enabled:
        return Response('3,3,0', True, True, 0x4BEDE4)
    return Response('11:3', True, True, 0x4BEF80)


def ticks(dt, d_test, s_test, rounds=10):
    """Only these two reset sites and the 51F900 update, no successful input, always 22:2."""
    t = 0.0
    for i in range(1, rounds + 1):
        d = 0.0 if d_test and t < 1 else t
        s = 0.0 if s_test and d < 1 else d
        nxt = single(s + single(dt))
        yield i, t, d, s, nxt
        t = nxt


def verify(c):
    census(c, {0x4A2290: (0x4D71A9,)})
    for code, va, entry in ((19, 0xA19F3A, 0x4D71A6), (20, 0xA19F57, 0x4D71EC), (21, 0xA19F91, 0x4D7239)):
        require(
            indexed(c, 0xA1A13C, code - 1, 0xA1A1A4) == va
            and indexed(c, 0x4D74E0, code - 11, 0x4D7568) == entry,
            'D dispatch',
        )
    instructions(
        c,
        {
            0xA19F3A: 'push 0x13',
            0xA19F4A: 'mov eax, dword ptr [edx + 0x104]',
            0xA19F50: 'call eax',
            0xA19F57: 'push 0x14',
            0xA19F67: 'mov eax, dword ptr [edx + 0x104]',
            0xA19F6D: 'call eax',
            0xA19F91: 'push 0x15',
            0xA19FA1: 'mov eax, dword ptr [edx + 0x104]',
            0xA19FA7: 'call eax',
            0x4D7146: 'cmp dword ptr [ebp - 0x28], 0x30',
            0x4D714A: 'ja 0x4d715d',
            0x4D714F: 'movzx edx, byte ptr [ecx + 0x4d7568]',
            0x4D7156: 'jmp dword ptr [edx*4 + 0x4d74e0]',
            0x4D71A9: 'call 0x4a2290',
            0x4D71EF: 'call 0x53ec60',
            0x4D720C: 'mov byte ptr [ecx + 0x70d], 1',
            0x4D7218: 'mov byte ptr [edx + 0x70d], 0',
            0x4D7222: 'call 0x4d1cb0',
            0x4D723C: 'call 0x4d1da0',
            0x4D1CBC: 'mov dword ptr [eax + 0x6e8], 0',
            0x4D1D1A: 'cmp dword ptr [0x11b68a4], 0',
            0x4D1D32: 'mov dword ptr [ecx + 0x77c], eax',
            0x4A22A2: 'cmp dword ptr [ecx + 0x4f8], 1',
            0x4A22B4: 'cmp dword ptr [eax + 0x80], 4',
            0x4A22C0: 'mov edx, dword ptr [ecx + 0x5a4]',
            0x4A22D4: 'mov ecx, dword ptr [eax + 0x4e8]',
            0x4CD3C6: 'cmp dword ptr [ecx + 0x5dc], 1',
            0x4CD3D2: 'cmp dword ptr [edx + 0x5dc], 2',
            0x4CD3D9: 'jne 0x4cd3f6',
            0x4CD3F1: 'call 0x4bebc0',
            0x4BEEA9: 'mov edx, dword ptr [eax + 0x184]',
            0x4BEEDA: 'mov eax, dword ptr [edx + 0x184]',
            0x4BEF0B: 'mov edx, dword ptr [eax + 0x184]',
            0x4CBEF1: 'mov edx, dword ptr [edx + 0x560]',
            0x4CBEF7: 'mov dword ptr [ecx + 0x550], edx',
            0x4CBF08: 'mov dword ptr [ecx + 0x550], 0',
        },
    )
    witnesses(
        c,
        {
            202230: 'case 19:',
            202231: 'sub_4A2290(a1, result);',
            202233: 'case 20:',
            202234: '*((_BYTE *)a1 + 1805) = !sub_53EC60((int)a1) || *((_BYTE *)a1 + 1789) == 0;',
            202235: 'sub_4D1CB0(a1);',
            202237: 'case 21:',
            202238: 'sub_4D1DA0((int)a1);',
            199920: '*(this + 442) = 0;',
            199933: 'if ( *(this + 361) == 1 && dword_11B68A4 != 0 )',
            199936: '*(this + 479) = result;',
            177089: '&& a1[361] == 1',
            177090: '&& *(_BYTE *)(a1[314] + 711) != 0',
            177091: '&& !sub_53E090((int)a1, a2)',
            177092: '&& dword_11B6998 == 0 )',
            177094: 'sub_4BEBC0((int)a1);',
            197232: '*(_DWORD *)(*(this + 372) + 1360) = *(_DWORD *)(*(this + 372) + 1376);',
            197234: '*(_DWORD *)(*(this + 372) + 1360) = 0;',
        },
    )
    census(c, {0x4BEBC0: (0x4A2300, 0x4CCF75, 0x4CD3F1)})
    slots(c, CHAR, {62: 0x484EC0, 63: 0x486410, 65: 0x4D6F50, 76: 0x53D100, 85: 0x4D4460, 97: 0x4CBED0})
    slots(c, 0x10BA3D8, {4: 0xB2B2E0, 5: 0xB2B330, 6: 0xB2B380, 9: 0xB2B430})
    reals(
        c,
        {
            0xB2CE2D: 0,
            0xB2CE5B: single(0.2),
            0x4BECD3: 1,
            0x4868D0: 2.425,
            0x4868F5: single(2.425),
            0x486905: 6.25,
            0x53BE38: single(0.3),
            0x53BE7C: single(-0.3),
            0x53E0B0: 0.3,
            0x53E0BA: 0.3,
            0x53E0F5: single(1.6),
            0x53E150: 1.5,
            0x53E165: single(2.425),
        },
    )
    instructions(
        c,
        {
            0xB2BD59: 'push 0xd',
            0xB2BD5B: 'push 0xc',
            0xB2BD6D: 'call 0xb2cb60',
            0xB2BD96: 'cmp dword ptr [ecx + 0x1284], 0x40',
            0xB2BD9D: 'jne 0xb2beb3',
            0xB2BEC0: 'and edx, 0x80',
            0xB2BEC9: 'mov byte ptr [eax + 0x2d], dl',
            0xB2BECF: 'movzx edx, byte ptr [ecx + 0x2d]',
            0xB2BED5: 'je 0xb2bee1',
            0xB2BEDA: 'call 0xb2ce20',
            0xB2BEE4: 'call 0xb2ce90',
            0xB2CE2A: 'fld dword ptr [eax + 0x78]',
            0xB2CE2D: 'fcomp qword ptr [0x111e340]',
            0xB2CE38: 'jp 0xb2ce55',
            0xB2CE3D: 'mov byte ptr [ecx + 0x80], 1',
            0xB2CE44: 'push 0x14',
            0xB2CE4E: 'mov edx, dword ptr [eax + 0x14]',
            0xB2CE51: 'call edx',
            0xB2CE5B: 'fcomp qword ptr [0x107ddb8]',
            0xB2CE66: 'jp 0xb2ce89',
            0xB2CE68: 'push 0x15',
            0xB2CE75: 'call eax',
            0xB2CE7C: 'fstp dword ptr [ecx + 0x78]',
            0xB2CE82: 'mov byte ptr [edx + 0x80], 0',
            0xB2CE97: 'push 0xd',
            0xB2CEA4: 'call eax',
            0xB2CEA6: 'push 0x14',
            0xB2CEB3: 'call eax',
            0xB2B2FD: 'mov byte ptr [eax + 0x20], 0',
            0xB2B34D: 'mov byte ptr [eax + 0x20], 1',
            0xB2B39D: 'movzx eax, byte ptr [eax + 0x20]',
            0x4D4494: 'call 0x581170',
            0x4D449E: 'jne 0x4d44a4',
            0x4D44B8: 'mov eax, dword ptr [edx + 0x3c]',
            0x4D44BB: 'call eax',
            0x4D44CC: 'mov edx, dword ptr [eax + 0x18]',
            0x4D44CF: 'call edx',
            0x541B6C: 'cmp dword ptr [eax + 0x568], 1',
            0x541B73: 'jne 0x541be9',
            0x541BC3: 'jne 0x541bd6',
            0x541BE2: 'mov edx, dword ptr [eax + 0x10]',
            0x541BE5: 'call edx',
            0x485273: 'call 0xb40ec0',
            0x4852A0: 'call edx',
            0x48541B: 'call 0x4ccee0',
            0x48542D: 'call 0x4cd420',
            0x48543F: 'call 0x4d18a0',
            0x4854AD: 'call 0x4ccee0',
            0x4854BF: 'call 0x4cd420',
            0x4854D1: 'call 0x4d18a0',
            0x485676: 'call 0x51f900',
            0x51F7B1: 'fstp dword ptr [eax + 0x74c]',
            0x51F98A: 'fld dword ptr [edx + 0x74c]',
            0x51F990: 'fadd dword ptr [ebp + 8]',
            0x51F996: 'fstp dword ptr [eax + 0x74c]',
            0x4A22DA: 'movzx edx, byte ptr [ecx + 0x2c7]',
            0x4A22E8: 'call 0x53e090',
            0x4A22F4: 'cmp dword ptr [0x11b6998], 0',
            0x4A2300: 'call 0x4bebc0',
            0x4CCEF2: 'cmp dword ptr [ecx + 0x4f8], 1',
            0x4CCEF9: 'jne 0x4cd03d',
            0x4CCF11: 'cmp dword ptr [ebp - 8], 4',
            0x4CCF15: 'je 0x4cd02c',
            0x4CCF24: 'movzx ecx, byte ptr [eax + 0x53a]',
            0x4CCF2D: 'jne 0x4cd02a',
            0x4CCF36: 'mov eax, dword ptr [edx + 0x5a4]',
            0x4CCF3F: 'cmp dword ptr [ebp - 0xc], 1',
            0x4CCF43: 'je 0x4ccf5a',
            0x4CCF5D: 'cmp dword ptr [ecx + 0x5f4], 0x2a',
            0x4CCF64: 'je 0x4ccf7a',
            0x4CCF69: 'cmp dword ptr [edx + 0x5f4], 0x2b',
            0x4CCF70: 'je 0x4ccf7a',
            0x4CCF75: 'call 0x4bebc0',
            0x4BEBD6: 'cmp dword ptr [eax + 0x568], 1',
            0x4BEBE5: 'mov edx, dword ptr [ecx + 0x578]',
            0x4BEBEB: 'and edx, 1',
            0x4BEBF0: 'jmp 0x4c526e',
            0x4BEBFB: 'cmp dword ptr [eax + 0x5dc], 7',
            0x4BEC02: 'jne 0x4bec92',
            0x4BEC92: 'cmp dword ptr [0x11b6a34], 0',
            0x4BEC99: 'je 0x4becc7',
            0x4BECA1: 'movzx eax, byte ptr [edx + 0x7d5]',
            0x4BECAA: 'je 0x4becc7',
            0x4BECC0: 'call eax',
            0x4BECC2: 'jmp 0x4c526e',
            0x4BECCD: 'fld dword ptr [ecx + 0x74c]',
            0x4BECD3: 'fcomp qword ptr [0x111e330]',
            0x4BECDB: 'test ah, 5',
            0x4BECDE: 'jp 0x4bef8a',
            0x4BECEA: 'cmp dword ptr [edx + 0x5dc], 0x16',
            0x4BECF1: 'jne 0x4bef8a',
            0x4BECFD: 'movzx ecx, byte ptr [eax + 0x5e5]',
            0x4BED04: 'cmp ecx, 2',
            0x4BED07: 'jne 0x4bef8a',
            0x4BED13: 'cmp dword ptr [edx + 0x62c], 6',
            0x4BED1A: 'jne 0x4bed47',
            0x4BED22: 'call 0x53e090',
            0x4BED2C: 'jne 0x4bed40',
            0x4BED34: 'call 0x53e130',
            0x4BED3E: 'je 0x4bed45',
            0x4BED40: 'jmp 0x4c526e',
            0x4BED45: 'jmp 0x4bed5b',
            0x4BED4D: 'cmp dword ptr [edx + 0x62c], 0xc',
            0x4BED54: 'jne 0x4bed5b',
            0x4BED56: 'jmp 0x4c526e',
            0x4BED68: 'fldz',
            0x4BED6A: 'fstp dword ptr [eax + 0x74c]',
            0x4BED82: 'mov dword ptr [ecx + 0x5c8], 0x28',
            0x4BED91: 'push 0x14',
            0x4BEDA1: 'mov edx, dword ptr [eax + 0x154]',
            0x4BEDA7: 'call edx',
            0x4BEDAE: 'je 0x4bef85',
            0x4BEDB4: 'push 0x14',
            0x4BEDBC: 'call 0x541b60',
            0x4BEDCD: 'movzx eax, byte ptr [edx + 0x53e]',
            0x4BEDD6: 'jne 0x4bedee',
            0x4BEDD8: 'push 0',
            0x4BEDDA: 'push 3',
            0x4BEDDC: 'push 3',
            0x4BEDE4: 'call 0x49b2a0',
            0x4BEDE9: 'jmp 0x4c526e',
            0x4BEDF4: 'mov dword ptr [ecx + 0x6e8], 0',
            0x4BEE06: 'cmp dword ptr [edx + 0x62c], 0xc',
            0x4BEE0D: 'sete al',
            0x4BEE10: 'add eax, 2',
            0x4BEE1F: 'mov dword ptr [edx + 0x55c], eax',
            0x4BEE92: 'call 0x4c8f20',
            0x4BEEAF: 'call edx',
            0x4BEEC3: 'call 0x4c8f20',
            0x4BEEE0: 'call eax',
            0x4BEEF4: 'call 0x4c8f20',
            0x4BEF11: 'call edx',
            0x4BEF4C: 'call 0x53b400',
            0x4BEF76: 'push 3',
            0x4BEF78: 'push 0xb',
            0x4BEF80: 'call 0x4e2e80',
            0x4BEF85: 'jmp 0x4c526e',
            0x4E2EFE: 'mov dword ptr [ecx + 0x5f4], edx',
            0x4E2F0D: 'mov byte ptr [eax + 0x5f8], cl',
            0x4E2FC8: 'mov byte ptr [edx + 0x538], 1',
            0x4E367E: 'cmp dword ptr [ebp + 8], 0xb',
            0x4E3682: 'jne 0x4e36f1',
            0x4E3688: 'cmp ecx, 3',
            0x4E368B: 'jne 0x4e36f1',
            0x4E369B: 'mov edx, dword ptr [eax + 0x130]',
            0x4E36A1: 'call edx',
            0x4E36A6: 'cmp dword ptr [ebp - 0x28], 0',
            0x4E36AA: 'je 0x4e36f1',
            0x4E36DE: 'push 0',
            0x4E36E0: 'push 0',
            0x4E36E2: 'push 4',
            0x4E36E4: 'push 0x15',
            0x4E36EC: 'call 0x51e890',
            0x4E3702: 'movzx eax, byte ptr [edx + 0x5f8]',
            0x4E3710: 'mov edx, dword ptr [ecx + 0x5f4]',
            0x4E371D: 'call 0x52cf00',
            0x4E372A: 'call 0x49bdc0',
        },
    )
    instructions(
        c,
        {
            0x48687E: 'add ecx, 0x4bc',
            0x4868A5: 'add eax, 0x164',
            0x4868C5: 'call 0x53a560',
            0x4868CA: 'fstp dword ptr [ebp - 0x10]',
            0x4868D0: 'fcomp qword ptr [0x107e440]',
            0x4868DB: 'jp 0x4868f2',
            0x4868E3: 'mov dword ptr [ecx + 0x62c], 6',
            0x4868F5: 'fcomp qword ptr [0x107e438]',
            0x486905: 'fcomp qword ptr [0x107e430]',
            0x486910: 'jp 0x486927',
            0x486918: 'mov dword ptr [edx + 0x62c], 8',
            0x4869BE: 'mov byte ptr [ecx + 0x53e], 1',
            0x486A76: 'mov byte ptr [edx + 0x53e], 1',
            0x486AF0: 'mov dword ptr [edx + 0x62c], 0xc',
            0x53B492: 'add ecx, 0x164',
            0x53B4A0: 'add ecx, 0x4bc',
            0x53B4A6: 'call 0x477f30',
            0x53B4AB: 'fldz',
            0x53B4AD: 'fstp dword ptr [ebp - 8]',
            0x53B4B3: 'call 0x487d10',
            0x53BE28: 'fcomp qword ptr [0x111e340]',
            0x53BE33: 'jne 0x53be79',
            0x53BE38: 'fadd qword ptr [0x107e420]',
            0x53BE3E: 'fstp dword ptr [ebp - 0x10]',
            0x53BE52: 'call 0x477f30',
            0x53BE5A: 'fcomp qword ptr [0x111e340]',
            0x53BE65: 'jp 0x53be6d',
            0x53BE6D: 'mov byte ptr [ebp - 0x45], 1',
            0x53BE7C: 'fadd qword ptr [0x107f628]',
            0x53BE82: 'fstp dword ptr [ebp - 0x10]',
            0x53BE96: 'call 0x477f30',
            0x53BE9E: 'fcomp qword ptr [0x111e340]',
            0x53BEA9: 'jp 0x53beb1',
            0x53BEAB: 'mov byte ptr [ebp - 0x46], 1',
            0x53E09C: 'call 0x53b480',
            0x53E0A1: 'fstp dword ptr [ebp - 8]',
            0x53E0A7: 'call 0x53bdf0',
            0x53E0B0: 'fld dword ptr [0x107e4c0]',
            0x53E0BA: 'fld dword ptr [0x107e4c0]',
            0x53E0EA: 'call 0x53e7a0',
            0x53E0F2: 'fld dword ptr [ebp - 8]',
            0x53E0F5: 'fcomp qword ptr [0x107f690]',
            0x53E100: 'jp 0x53e10a',
            0x53E108: 'je 0x53e11b',
            0x53E110: 'jne 0x53e11b',
            0x53E112: 'mov dword ptr [ebp - 0x14], 0',
            0x53E11B: 'mov dword ptr [ebp - 0x14], 1',
            0x53E13C: 'call 0x53bdf0',
            0x53E146: 'jne 0x53e17b',
            0x53E14B: 'call 0x53b480',
            0x53E150: 'fcomp qword ptr [0x107e428]',
            0x53E15B: 'jne 0x53e17b',
            0x53E160: 'call 0x53b480',
            0x53E165: 'fcomp qword ptr [0x107e438]',
            0x53E170: 'jp 0x53e17b',
            0x53E172: 'mov dword ptr [ebp - 8], 1',
            0x53E17B: 'mov dword ptr [ebp - 8], 0',
            0x53E7BC: 'fadd dword ptr [ebp + 0x14]',
            0x53E7C2: 'fld dword ptr [ecx + 0x4c4]',
            0x53E7CF: 'jne 0x53e7d7',
            0x53E7DA: 'fadd dword ptr [ebp + 0x18]',
            0x53E7E0: 'fld dword ptr [edx + 0x4bc]',
            0x53E7ED: 'jne 0x53e7f5',
            0x53E7F8: 'fsub dword ptr [ebp + 0x14]',
            0x53E7FE: 'fld dword ptr [eax + 0x4c4]',
            0x53E80B: 'jp 0x53e813',
            0x53E816: 'fsub dword ptr [ebp + 0x18]',
            0x53E81C: 'fld dword ptr [ecx + 0x4bc]',
            0x53E829: 'jp 0x53e82f',
            0x53E84D: 'je 0x53e858',
        },
    )
    witnesses(
        c,
        {
            165739: 'DActor::sub_B40EC0((char *)this, *(float *)&a3);',
            165741: '(*(void (__thiscall **)(int, int))(*(_DWORD *)this + 252))(this, a3);',
            165758: 'sub_4CCEE0(this, a3);',
            165760: 'sub_4D18A0((int *)this, *(float *)&a3);',
            165769: 'sub_4CCEE0(this, a3);',
            165771: 'sub_4D18A0((int *)this, *(float *)&a3);',
            166285: '*(_DWORD *)(a1 + 1580) = 12;',
            166289: '*(_DWORD *)(a1 + 1580) = 8;',
            166294: '*(_DWORD *)(a1 + 1580) = 6;',
            191917: 'if ( *(_DWORD *)(this + 1384) == 1 && (*(_DWORD *)(this + 1400) & 1) != 0 )',
            191929: 'if ( dword_11B6A34 != 0 && *(_BYTE *)(this + 2005) != 0 )',
            191934: '_DWORD *)(this + 1500) != 22 || *(_BYTE *)(this + 1509) != 2 )',
            194160: 'if ( *(_DWORD *)(this + 1580) == 6 )',
            194162: 'if ( sub_53E090(this, *(float *)(this + 1868)) || sub_53E130(this, v1) )',
            194165: 'else if ( *(_DWORD *)(this + 1580) == 12 )',
            194170: '*(float *)(this + 1868) = 0.0;',
            194173: '*(_DWORD *)(this + 1480) = 40;',
            194177: 'sub_541B60(this, 0x14u);',
            194178: 'if ( *(_BYTE *)(*(_DWORD *)(this + 1488) + 1342) != 0 )',
            194181: ')(this + 1488) + 1372) = (*(_DWORD *)(this + 1580) == 12) + 2;',
            194200: 'sub_4E2E80(',
            194202: '11,',
            194203: '3u,',
            194217: 'sub_49B2A0((_DWORD *)this, 3, 3, 0);',
            197779: '28) != 4 && *(_BYTE *)(*(_DWORD *)(this + 1488) + 1338) == 0 )',
            197785: 'if ( *(_DWORD *)(this + 1524) != 42 && *(_DWORD *)(this + 1524) != 43 )',
            197786: 'sub_4BEBC0(this);',
            201061: 'if ( !sub_581170(v5, *(_DWORD *)(this + 1256)) )',
            201064: 'return (*(int (__thiscall **)(int, int))(*(_DWORD *)v3 + 24))(v3, a2) != 0;',
            207372: '*(_DWORD *)(this + 1524) = a2;',
            207373: '*(_BYTE *)(this + 1528) = a3;',
            207386: '*(_BYTE *)(*(_DWORD *)(this + 1488) + 1336) = 1;',
            207505: 'if ( a2 == 11 && a3 == 3 )',
            207507: 'v63 = (*(int (__thiscall **)(int))(*(_DWORD *)this + 304))(this);',
            207511: 'sub_51E890(*(_DWORD *)(v63 + 40), 21, 4, 0, 0, *v19, v19[1], v19[2]);',
            207515: 'sub_52CF00(this, *(_DWORD *)(this + 1524), *(_BYTE *)(this + 1528));',
            245157: '(this + 1212), v1, (float *)(*(_DWORD *)(this + 1484) + 356));',
            245158: 'v1[1] = 0.0;',
            245159: 'sub_487D10(v1);',
            245429: 'if ( *(float *)(*(_DWORD *)(this + 1484) + 356) <= 0.0 )',
            245433: 'return v4[0] < 0.0;',
            245439: 'return v5[0] >= 0.0;',
            246461: 'v6 = a2;',
            246470: 'return v6 < 1.600000023841858 && !v5 || v7;',
            246482: 'if ( a2 > 1.5 )',
            246485: 'if ( a2 < 2.424999952316284 )',
            246647: 'if ( *(this + 305) <= (double)a4 + a5 )',
            246653: 'if ( *(this + 303) < (double)a2 - a6 )',
            246670: 'return v9[0] != 0 && v9[1] != 0 && v9[2] != 0 && v9[3] != 0;',
            248189: 'thiscall **)(int, unsigned int))(*(_DWORD *)v3 + 16))(v3, a2);',
            946750: 'if ( *(this + 30) > 0.0 )',
            946752: 'if ( *(this + 30) <= 0.20000000298023224 )',
            946754: '(*(void (__thiscall **)(float *, int))(*(_DWORD *)this + 20))(this, 21);',
            946761: '*((_BYTE *)this + 128) = 1;',
            946762: '(*(void (__thiscall **)(float *, int))(*(_DWORD *)this + 20))(this, 20);',
        },
    )


def report(c, record, check):
    verify(c)
    for t, n, area, block, held, enabled in product(
        (0, neighbor(1, -1), 1), range(1, 4), (6, 8, 12), range(2), range(2), range(2)
    ):
        a = shot(n, t, area, block, held, enabled)
        record(
            'steal-response',
            number(t),
            n,
            area,
            block,
            held,
            enabled,
            a.path,
            int(a.poll),
            40 if a.poll else None,
            int(a.poll),
            int(a.consumed),
            hx(a.via),
        )
    for bx in (0, 6, -6):
        for x in (bx - 1, single(bx - single(0.3)), bx, single(bx + single(0.3)), bx + 1):
            for z in (0, 0.3, 1.5, 1.6, 2.425, neighbor(2.425, 1), 6.25, neighbor(6.25, 1)):
                b = near((x, 0, z), (bx, 0, 0))
                a = shot(2, 0, zone(b.length), b.first or b.second, True, True)
                record(
                    'steal-near',
                    bx,
                    number(x),
                    number(z),
                    number(b.length),
                    zone(b.length),
                    *map(int, b[1:]),
                    a.path,
                    hx(a.via),
                )
    times = table('輪', 'D、S 均未清', '只有 D 支', '只有 S 支', '兩支都走到')
    for i, states in enumerate(
        zip(*(ticks(0.125, d, s) for d, s in ((0, 0), (1, 0), (0, 1), (1, 1))), strict=True), 1
    ):
        for name, state in zip(('無', 'D', 'S', 'DS'), states, strict=True):
            record('steal-reset', name, *state)
        if i in (1, 2, 7, 8, 9, 10):
            times.append(row(i, *(number(t[4]) for t in states)))
    rows = table('條件', '2 的位置', '參考點', '區', '問 20', '清 20', '交付', '被改鍵')
    for label, x, z, bx, t, can, held, enabled, old in (
        ('原位', 0, 6.75, 0, 0, 1, 1, 1, 3),
        ('移參考點', 0, 6.75, 3, 0, 1, 1, 1, 3),
        ('中距', 0, 6, 0, 0.875, 1, 1, 1, 3),
        ('旗零', 0, 6, 0, 0.875, 1, 1, 0, 3),
        ('恰一秒', 0, 6, 0, 1, 1, 1, 1, 3),
        ('已改號', 0, 6, 0, 0.5, 1, 1, 1, 5),
        ('非本機', 0, 6, 0, 0, 0, 1, 1, 3),
        ('未按', 0, 6, 0, 0, 1, 0, 1, 3),
        ('圈內', 0, 1, 0, 0, 1, 1, 1, 3),
        ('另一側', -1, 1, 0, 0, 1, 1, 1, 3),
        ('等號', -0.3, 1, 0, 0, 1, 1, 1, 3),
    ):
        p = (x, 0, z)
        hoop = (0, 0, bx)
        b = near(p, hoop)
        k = zone(b.length)
        a = shot(2, t, k, b.first or b.second, can and held, enabled)
        hit = interrupt(((7, (21, old)),)) if a.via == 0x4BEF80 else None
        record(
            'steal-intervene',
            label,
            fmt(p),
            fmt(hoop),
            number(b.length),
            k,
            t,
            can,
            held,
            enabled,
            a.path,
            int(a.via == 0x4BEF80),
            old,
            hit,
            5 if hit else None,
        )
        rows.append(row(label, fmt(p), fmt(hoop), k, int(a.poll), int(a.consumed), a.path, hit or '—'))
    document(
        'counter',
        '2 被抄到 22:2，能不能按 D 把 7 的 21:3 中斷？',
        [
            [
                '## 有一條 11:3，但不在每個位置都能問',
                '',
                '只看 `1082624` 這張表。已過[逐員入口](pick-gates.md)，球 1、階段 1、+1338 零、2 仍角色 1、待播非 42/43。`4CCEE0 → 4CCF75` 到 `4BEBC0`；kind=1 時 +1400 的 0x01 位未設，`11B6A34` 和 +2005 不同時為真。只問目前 22:2 的專支，不否定別的進入點。',
                '',
                '1. **+1868 嚴格小於 1**。v63 先用 XZ 距 L+356 寫 +1580：小於 double 2.425 為 6，至 6.25 為 8，再外為 12。[區 12](step-drop.md) 可把 B+1342 置 1，這條反而直接退。區 6 另有兩關。',
                '2. 通過就先清 +1868、寫 +1480=40，**再**問 v85(20)。沿[按鍵表](passing-keys.md)，F≠64、D 新按、U+120≤0：先寫 U+45 高位，`B2CE44` 排 20，U+52=1。v85 另有 `581170(P)`；給 2 本機的輸入，不是用 7 的 D。',
                '3. 有 20 先 `541B60(20)`，kind=1 清 U+52。**B+1342 零**只交 `49B2A0(3,3,0)`。非零到 `4BEF80 → 4E2E80(11,3,…)`，這條還清 +1768、寫 B+1372（區 12 為 3，否則 2；不變區則 2），另有 v97 寫 B+1360；`4E2FC8` 另置 B+1336。到 `4E36A1` 用 v76 找[首個 21:3](steal-pop.md)，有才直呼 21:4 值 0，對方寫 21:5。這裡不問其 +1752。',
                '',
                '另兩個直呼點：`4CD3F1` 要現組 1/2。`4A2300` 是 v65 收 **19**，要 P+711、`53E090` 假和 `11B6998` 零；上面新按給的是 **20**，v65 走 `4D7222 → 4D1CB0`，清 +1768 且可加 +1916，並非當場呼 `4BEBC0`。若 U+120>0 且 ≤.2f，`B2CE68` 排的是 21。表中的 U52 只給讀取瞬間值。',
                '',
                '以下獨立給定時間和旗，假定到達上述比較且未被別的呼叫改寫。「已改號」給 7 在 21:5，其餘只有 7 在 21:3。原位沿用 2 的座標，L+356 另設原點。',
                *rows,
                '',
                '區 6：`53E090` 先 `53B480`，**距離不是 IDA C 寫的 +1868**。令 d 為水平距，b 為 L+356 的 X，x 為人物 X。若 b>0，側測試是 `f(b+.3f) ≥ x`，否則 `f(b−.3f) < x`。在中心 XZ ±.3f 閉框內，或側測試假且 d<1.6f，就退。否則 `53E130` 再算距，側假且 `1.5 < d < 2.425f` 也退。`steal-near` 最後兩欄前的兩關獨立算，程式前真就不再問後。',
            ],
            [
                '## 一秒不等於只有進段後第一秒',
                '',
                '進 22 清 +1868；此表只維持 22:2，dt=.125、不成功出手。每輪先 `4CCEE0` 的 D 支，再 `4D18A0` 的 [S 支](steal-pass.md)，到 `485676 → 51F900` 才加 dt。欄名指有走到該清零點，**不必有按鍵**。列本輪末值。',
                *times,
                '',
                '若兩處都未清，第 9 次先讀到 1，不能走專支；只要每輪有一處清零，末值可一直是 .125。前提仍是沒有先經片尾、[StealIn](steal-event.md) 或其他處理換角色／換段。',
            ],
        ],
        check,
    )
