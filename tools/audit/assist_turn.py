"""33:17 -> pending 11:0 -> 11:2, then optionally 11:1. Do not run the real shot twice."""

from itertools import product
from typing import NamedTuple

from assist_probe import display, document
from block_start import END
from client import instructions, require, row, single, table
from creation_ui import csv, witnesses
from jumper_probe import APPLY, CHOOSE
from jumper_route import choices, follow
from opening_probe import string
from passing_dribble import zone
from passing_probe import CHAR, hx, indexed, slots
from passing_ranges import neighbor
from step_probe import reals

TABLES = {
    'assist-turn': 'distance area C1428 flag6AA8 position slot raw adjusted number callVA',
    'assist-fake': 'pending local down13 mate type polls consume reset face callVA next',
    'assist-handoff': 'K local no fn length pair origin query tryAgain assign lookup play1007 v28 putJ set1737 calls',
    'assist-turn-path': 'case fn step pc op operand next',
}
TURN = 0x52BC60
FAKE = 0x4E64D0


class Pick(NamedTuple):
    slot: int | None  # 929D50 argument, not a motion
    raw: int | None
    adjusted: bool
    no: int
    site: int


def pick(distance, area, profile, flag, position, draw=None):
    """At 52C06E, +1524=11, +1528=0. `draw` supplies the observed byte *if* queried."""
    d = single(distance)
    require(d >= 0 and area in (6, 8, 12) and profile in range(7), 'turn inputs')
    special = position in (4, 5)
    high = profile in (2, 5, 6)

    def given(n, pc):
        return Pick(None, None, False, n, pc)

    def choose(slot, pc, change=None):
        require(draw is not None and 0 <= draw <= 255, 'need one 929D50 reading')
        sub = bool(flag and special and draw == change)
        return Pick(slot, draw, sub, 2 if sub else draw, pc)

    if d < single(2.425):
        if not profile:
            return choose(2, 0x52C111)
        if high:
            return given(156 if flag else 16, 0x52C1B5)
        return choose(26, 0x52C233)
    if not profile:
        return given(167 if flag and not special else 2, 0x52C2FC if area == 12 else 0x52C60A)
    if area == 12:
        if high:
            return choose(12, 0x52C3E0, 163)
        if profile == 4:
            return choose(11, 0x52C4AA, 165)
        return given(165 if flag and not special else 2, 0x52C552)
    return choose(13, 0x52C6EC, 163) if high else choose(10, 0x52C7A6, 165)


class Change(NamedTuple):
    polls: int
    consume: bool
    reset: bool
    face: bool
    site: int | None
    no: int | None


def change(pairs, no, local, held):
    """4E64D0 through 4E663C. reset means 4E6623 only. No fabricated 11:0 on failure."""
    if not local:
        return Change(0, False, False, False, None, None)
    if not held:
        return Change(1, False, True, False, None, None)
    mate, flag = pairs.get(no, (None, -1))
    return Change(1, True, False, flag == 1, {1: 0x4E65B4, 0: 0x4E660F}.get(flag), mate)


def fake_walk(c, pairs, no, local, held):
    t = change(pairs, no, local, held)
    take = set()
    if not local:
        take.add(0x4E6508)
    elif not held:
        take.add(0x4E6525)
    elif not t.face:
        take.add(0x4E654F)
        if not t.site:
            take.add(0x4E65D4)
    code = tuple(follow(c.asm(FAKE), FAKE, 0x4E663C, take))
    pcs = [p for p, *_ in code]
    require(
        (pcs.count(0x4E651E), 0x4E6530 in pcs, 0x4E6623 in pcs, 0x4E6583 in pcs) == t[:4]
        and [p for p in pcs if p in (0x4E65B4, 0x4E660F)] == ([t.site] if t.site else []),
        'FakeEnd paths',
    )
    return t, code


def transition(c):
    """Ordinary AnimEnd dispatch into 52BC60 only. Pending 11:0 with stable distance 3.75 and flag off."""
    take = {0x52BC73, 0x52BCFA, 0x52BF01, 0x52BFA8, 0x52C03C, 0x52C084, 0x52C247, 0x52C573}
    seq = tuple(follow(c.asm(TURN), TURN, 0x52C938, take))
    require([p for p, op, *_ in seq if op == 'call'] == [0x52C05B, 0x52C06E, 0x52C5DA, 0x52C60A], 'turn calls')
    require(0x52C5A3 in {p for p, *_ in seq}, '2 immediate')
    return seq


def hand(c, no, local, k):
    """4E2E80 up to +1737, separately its nested 49BDC0(0), and the unpaired 11:1 end only.

    6049 set, C+1384=1, +2244 different. For 11:1 end, no direction, token equal, owner,
    C+1738 still on. A remote 11:* starts *at* application; don't synthesize it from its own FakeEnd.
    """
    require(k in (1, 2) and no in (1, 2), 'two handoffs')
    a, b = choices(local, True)
    a.add(0x4E368B)
    if no == 2:
        a.remove(0x4E30A6)
        a.update((0x4E308A, 0x4E34E2))
        b.update((0x49C0D7, 0x49C204))
    if k == 1:
        b.discard(0x49BE71)
        b.add(0x49BE5B)
    apply = tuple(follow(c.asm(APPLY), APPLY, 0x4E373C, a))
    choose = tuple(follow(c.asm(CHOOSE), CHOOSE, 0x49D7D7, b))
    pcs = {p for p, *_ in (*apply, *choose)}
    require(
        {0x4E36F7, 0x4E371D, 0x4E372A, 0x4E3735, 0x49D5B1, 0x49D5C2, 0x49D6A7, 0x49D7BD} <= pcs,
        'clear, switch, look up, play, arm',
    )
    require((0x49BE7F in pcs) == (bool(local) and k == 2), 'optional 6612')
    for p in (0x4E3632, 0x49C166, 0x49C1E3):
        require((p in pcs) == (no == 1), 'unpaired only')
    for p in (0x49CF59, 0x49CF71, 0x49CFF1, 0x49D7A8):
        require((p in pcs) == bool(local), 'local only')
    require(not {0x4E36A1, 0x4E36EC} & pcs, 'not 11:3')
    yield APPLY, apply
    yield CHOOSE, choose
    if no == 1:
        d = {0x4E708A, 0x4E7B12, 0x4E7D14, 0x4E850C, 0x4E8732, 0x4E87D9}
        if not local:
            d.add(0x4E811B)
        elif k == 2:
            d.add(0x4E81D3)
        else:
            d.update((0x4E823C, 0x4E82B5))
        end = tuple(follow(c.asm(END), END, 0x4E899E, d))
        calls = {arg for _, op, arg, _ in end if op == 'call'}
        require(
            '0x53a3d0' not in calls and '0x5d8dd0' not in calls and any(p == 0x4E8971 for p, *_ in end),
            'end while active',
        )
        yield END, end


def verify(c, book, motions):
    slots(c, CHAR, {25: 0x52EF50, 78: 0x534ED0, 85: 0x4D4460})
    require(
        all(n not in book.mapping for n in (0, 1))
        and book.mapping[2] == (1, 1)
        and book.mapping[58] == (57, 0),
        'pairing witnesses',
    )
    require(book.classes[1] == book.classes[2] == 1, '43E000 for both states')
    require(
        indexed(c, 0x5346F4, 32, 0x534774) == 0x52F6CE
        and indexed(c, 0x539E94, 32, 0x539EDC) == 0x539D81
        and indexed(c, 0x539F60, 0, 0x539F8C) == 0x536317,
        '33 ending and playback',
    )
    require(string(c, 0x52F779) == 'FakeEnd' and string(c, 0x52F801) == 'SFakeEnd', 'two different keys')
    for pair, copy in (((33, 17), 0x44415C), ((11, 2), 0x440826), ((11, 1), 0x4407FF)):
        (s,) = motions[pair]
        require(s.va == copy and string(c, copy - 8) == s.name, 'motion literal')
    instructions(
        c,
        {
            0x4C4157: 'mov byte ptr [eax + 0x5f8], 0',
            0x4C4164: 'mov dword ptr [ecx + 0x5f4], 0xb',
            0x4C4239: 'fld dword ptr [0x107e8f0]',
            0x4C42AB: 'call 0x52b820',
            0x52B885: 'cmp dword ptr [eax + 0x6f0], 3',
            0x52B928: 'mov dword ptr [edx + 0x6f0], 1',
            0x52B94E: 'mov dword ptr [eax + 0x5dc], 0x21',
            0x52B973: 'jmp dword ptr [eax*4 + 0x52bb04]',
            0x52BAC2: 'fstp dword ptr [ecx + 0x608]',
            0x52BADA: 'call 0x4a0c20',
            0x4A0CEB: 'call edx',
            0x539D8A: 'cmp byte ptr [ebp - 0xf88], 0',
            0x539D97: 'cmp byte ptr [ebp - 0xf88], 0x17',
            0x539DB7: 'call 0x43e550',
            0x539E09: 'fldz',
            0x539E15: 'fld dword ptr [ecx + 0x608]',
            0x539E34: 'push 0',
            0x539E44: 'mov eax, dword ptr [edx + 0x2c]',
            0x539E47: 'call eax',
            0x52F4FA: 'call eax',
            0x52F513: 'mov eax, dword ptr [edx + 0x5dc]',
            0x52F525: 'sub ecx, 1',
            0x52F541: 'movzx eax, byte ptr [edx + 0x534774]',
            0x52F548: 'jmp dword ptr [eax*4 + 0x5346f4]',
            0x52F6D4: 'call 0x52bc60',
            0x52F6D9: 'jmp 0x52f769',
            0x52F76F: 'call 0x52d7c0',
            0x52BC6C: 'cmp dword ptr [eax + 0x5f4], 0x2a',
            0x52BC73: 'jne 0x52bcf0',
            0x52BCF3: 'cmp dword ptr [ecx + 0x5f4], 0xc',
            0x52BCFA: 'jne 0x52bed5',
            0x52BED8: 'cmp dword ptr [edx + 0x5f4], 0xb',
            0x52BEEF: 'cmp ecx, 0xc',
            0x52BEFE: 'cmp eax, 0xd',
            0x52BF01: 'jne 0x52bf7c',
            0x52BF96: 'cmp ecx, 0xe',
            0x52BFA5: 'cmp eax, 0xf',
            0x52BFA8: 'jne 0x52c023',
            0x52C039: 'cmp ecx, 0xa',
            0x52C03C: 'jne 0x52c048',
            0x52C04B: 'cmp dword ptr [edx + 0x5f4], 0xb',
            0x52C05B: 'call 0x53ec60',
            0x52C065: 'jne 0x52c7b0',
            0x53EC6C: 'cmp dword ptr [eax + 0x5f4], 0xb',
            0x53EC7C: 'movzx eax, byte ptr [edx + 0x5f8]',
            0x53EC84: 'call 0x43e160',
            0x53EC8C: 'cmp eax, -1',
            0x53EC8F: 'je 0x53ec95',
            0x53EC95: 'xor al, al',
            0x52C06E: 'call 0x53b480',
            0x52C073: 'fstp dword ptr [ebp - 4]',
            0x52C076: 'fld dword ptr [ebp - 4]',
            0x52C079: 'fcomp qword ptr [0x107e438]',
            0x52C081: 'test ah, 5',
            0x52C084: 'jp 0x52c23d',
            0x53B48C: 'mov ecx, dword ptr [eax + 0x5cc]',
            0x53B492: 'add ecx, 0x164',
            0x53B4A0: 'add ecx, 0x4bc',
            0x53B4A6: 'call 0x477f30',
            0x53B4AB: 'fldz',
            0x53B4AD: 'fstp dword ptr [ebp - 8]',
            0x53B4B3: 'call 0x487d10',
            0x53B4BB: 'ret',
            0x52C08D: 'cmp dword ptr [ecx + 0x594], 0',
            0x52C09A: 'push 2',
            0x52C0A5: 'call 0x929d50',
            0x52C111: 'call 0x4e2e80',
            0x52C11E: 'cmp dword ptr [ecx + 0x594], 6',
            0x52C12A: 'cmp dword ptr [edx + 0x594], 5',
            0x52C136: 'cmp dword ptr [eax + 0x594], 2',
            0x52C13F: 'cmp dword ptr [0x11b6aa8], 0',
            0x52C148: 'mov byte ptr [ebp - 6], 0x9c',
            0x52C14E: 'mov byte ptr [ebp - 6], 0x10',
            0x52C1B5: 'call 0x4e2e80',
            0x52C1BC: 'push 0x1a',
            0x52C1C7: 'call 0x929d50',
            0x52C233: 'call 0x4e2e80',
            0x52C240: 'cmp dword ptr [ecx + 0x62c], 0xc',
            0x52C247: 'jne 0x52c55c',
            0x52C250: 'cmp dword ptr [edx + 0x594], 0',
            0x52C26F: 'mov edx, dword ptr [ecx + 0x24]',
            0x52C272: 'cmp dword ptr [edx], 4',
            0x52C283: 'cmp dword ptr [edx], 5',
            0x52C288: 'mov byte ptr [ebp - 8], 2',
            0x52C28E: 'mov byte ptr [ebp - 8], 0xa7',
            0x52C294: 'mov byte ptr [ebp - 8], 2',
            0x52C2FC: 'call 0x4e2e80',
            0x52C32E: 'push 0xc',
            0x52C339: 'call 0x929d50',
            0x52C370: 'cmp edx, 0xa3',
            0x52C378: 'mov byte ptr [ebp - 9], 2',
            0x52C3E0: 'call 0x4e2e80',
            0x52C3FA: 'push 0xb',
            0x52C405: 'call 0x929d50',
            0x52C43C: 'cmp eax, 0xa5',
            0x52C443: 'mov byte ptr [ebp - 0xa], 2',
            0x52C4AA: 'call 0x4e2e80',
            0x52C4DF: 'mov byte ptr [ebp - 0xb], 2',
            0x52C4E5: 'mov byte ptr [ebp - 0xb], 0xa5',
            0x52C4EB: 'mov byte ptr [ebp - 0xb], 2',
            0x52C552: 'call 0x4e2e80',
            0x52C55F: 'cmp dword ptr [eax + 0x594], 0',
            0x52C56C: 'cmp dword ptr [0x11b6aa8], 0',
            0x52C573: 'je 0x52c5a3',
            0x52C581: 'cmp dword ptr [eax], 4',
            0x52C592: 'cmp dword ptr [eax], 5',
            0x52C597: 'mov byte ptr [ebp - 0xc], 2',
            0x52C59D: 'mov byte ptr [ebp - 0xc], 0xa7',
            0x52C5A3: 'mov byte ptr [ebp - 0xc], 2',
            0x52C5A7: 'push 0',
            0x52C5A9: 'push 0',
            0x52C5AB: 'push 0',
            0x52C5AD: 'push 0',
            0x52C5AF: 'push 0',
            0x52C5B1: 'push 0',
            0x52C5DA: 'call 0x53b400',
            0x52C5E0: 'fstp dword ptr [esp]',
            0x52C5E6: 'add eax, 0x4bc',
            0x52C600: 'movzx ecx, byte ptr [ebp - 0xc]',
            0x52C605: 'push 0xb',
            0x52C60A: 'call 0x4e2e80',
            0x52C617: 'cmp dword ptr [edx + 0x594], 6',
            0x52C623: 'cmp dword ptr [eax + 0x594], 5',
            0x52C62F: 'cmp dword ptr [ecx + 0x594], 2',
            0x52C63C: 'push 0xd',
            0x52C647: 'call 0x929d50',
            0x52C67E: 'cmp eax, 0xa3',
            0x52C685: 'mov byte ptr [ebp - 0xd], 2',
            0x52C6EC: 'call 0x4e2e80',
            0x52C6F6: 'push 0xa',
            0x52C701: 'call 0x929d50',
            0x52C738: 'cmp eax, 0xa5',
            0x52C73F: 'mov byte ptr [ebp - 0xe], 2',
            0x52C7A6: 'call 0x4e2e80',
            0x52F779: 'push 0x107f5cc',
            0x52F7AE: 'je 0x52f801',
            0x52F7B6: 'cmp dword ptr [edx + 0x5dc], 0x19',
            0x52F7BD: 'je 0x52f7cc',
            0x52F7C5: 'call 0x4e64d0',
            0x52F801: 'push 0x107f5c0',
            0x52F838: 'cmp dword ptr [0x11b6aac], 0',
            0x52F847: 'call 0x544580',
            0x4E64FE: 'call 0x5813c0',
            0x4E6508: 'je 0x4e663c',
            0x4E650E: 'push 0xd',
            0x4E6518: 'mov eax, dword ptr [edx + 0x154]',
            0x4E651E: 'call eax',
            0x4E6525: 'je 0x4e6620',
            0x4E652B: 'push 0xd',
            0x4E6530: 'call 0x541b60',
            0x4E653C: 'movzx ecx, byte ptr [eax + 0x5f8]',
            0x4E6544: 'call 0x43e160',
            0x4E654C: 'cmp eax, 1',
            0x4E654F: 'jne 0x4e65bb',
            0x4E6551: 'push 0',
            0x4E6553: 'push 0',
            0x4E6555: 'push 0',
            0x4E6557: 'push 0',
            0x4E6559: 'push 0',
            0x4E655B: 'push 0',
            0x4E6583: 'call 0x53b400',
            0x4E6589: 'fstp dword ptr [esp]',
            0x4E658F: 'add ecx, 0x4bc',
            0x4E65AA: 'movzx edx, byte ptr [ebp - 8]',
            0x4E65AF: 'push 0xb',
            0x4E65B4: 'call 0x4e2e80',
            0x4E65CA: 'call 0x43e160',
            0x4E65D4: 'jne 0x4e6614',
            0x4E65E3: 'fldz',
            0x4E660F: 'call 0x4e2e80',
            0x4E6617: 'mov byte ptr [edx + 0x700], 0',
            0x4E6623: 'call 0x53a3d0',
            0x4E6632: 'call 0xaeaa00',
            0x4E68A7: 'mov byte ptr [ecx + 0x6cd], 0',
            0xB2BEC0: 'and edx, 0x80',
            0xB2BEC9: 'mov byte ptr [eax + 0x2d], dl',
            0xB2CE44: 'push 0x14',
            0xB2CE97: 'push 0xd',
            0xB2CEA6: 'push 0x14',
            0x4D4494: 'call 0x581170',
            0x4D44CC: 'mov edx, dword ptr [eax + 0x18]',
            0x4D44CF: 'call edx',
            0xB2B39D: 'movzx eax, byte ptr [eax + 0x20]',
            0x541BBF: 'cmp dword ptr [ebp + 8], 0xd',
            0x541BC5: 'push 0xd',
            0x541BCF: 'mov eax, dword ptr [edx + 0x10]',
            0x541BD2: 'call eax',
            0xB2B2FD: 'mov byte ptr [eax + 0x20], 0',
            0x4E2EFE: 'mov dword ptr [ecx + 0x5f4], edx',
            0x4E2F0D: 'mov byte ptr [eax + 0x5f8], cl',
            0x4E3080: 'call 0x53ec20',
            0x4E308A: 'jne 0x4e30b3',
            0x4E34D8: 'call 0x53ec20',
            0x4E34E2: 'jne 0x4e367e',
            0x4E368B: 'jne 0x4e36f1',
            0x4E36F7: 'call 0x53a3d0',
            0x4E3702: 'movzx eax, byte ptr [edx + 0x5f8]',
            0x4E3710: 'mov edx, dword ptr [ecx + 0x5f4]',
            0x4E371D: 'call 0x52cf00',
            0x52CF6E: 'mov dword ptr [eax + 0x5dc], ecx',
            0x52CF7A: 'mov byte ptr [edx + 0x5e5], al',
            0x4E372A: 'call 0x49bdc0',
            0x4E3735: 'mov byte ptr [eax + 0x6c9], 1',
            0x49BE5B: 'jne 0x49be84',
            0x49C0CD: 'call 0x53ec60',
            0x49C0D7: 'jne 0x49c1f7',
            0x49C166: 'call 0x534dc0',
            0x49C1E3: 'call 0x534cf0',
            0x49C204: 'jne 0x49c31f',
            0x49CE98: 'call 0x53ee00',
            0x49CEAA: 'call 0x53ece0',
            0x49CF59: 'call 0x53f300',
            0x49CF71: 'call 0x540830',
            0x49CFF1: 'call 0x553d10',
            0x49D5B1: 'call 0x5542e0',
            0x49D5C2: 'mov dword ptr [edx + 0x518], eax',
            0x49D6A1: 'mov eax, dword ptr [edx + 0x138]',
            0x49D6A7: 'call eax',
            0x49D7A5: 'mov eax, dword ptr [edx + 0x70]',
            0x49D7A8: 'call eax',
            0x49D7BD: 'call 0x5493e0',
            0x5362EA: 'sub ecx, 2',
            0x5362FD: 'ja 0x537b88',
            0x536309: 'movzx eax, byte ptr [edx + 0x539f8c]',
            0x536310: 'jmp dword ptr [eax*4 + 0x539f60]',
            0x536329: 'call 0x43e550',
            0x53637B: 'fldz',
            0x536381: 'fld1',
            0x5363AC: 'mov edx, dword ptr [eax + 0x2c]',
            0x5363AF: 'call edx',
            0x537CA9: 'fld dword ptr [0x1079ee4]',
            0x537CB3: 'fld1',
            0x537CDE: 'mov eax, dword ptr [edx + 0x2c]',
            0x537CE1: 'call eax',
            0x4E8233: 'movzx ecx, byte ptr [eax + 0x6ca]',
            0x4E823C: 'jne 0x4e82a6',
            0x4E82AC: 'movzx eax, byte ptr [edx + 0x6ca]',
            0x4E82B5: 'jne 0x4e84ed',
            0x4E82F3: 'call 0x5d8dd0',
            0x4E850C: 'je 0x4e854c',
            0x4E8967: 'push 0x13',
            0x4E8969: 'push 1',
            0x4E8971: 'call 0x52cf00',
            0x4E8994: 'mov dword ptr [ecx + 0x6d0], 0',
        },
    )
    reals(c, {0x52C079: single(2.425), 0x537CA9: 0.1, 0x4C4239: 1.75})
    witnesses(
        c,
        {
            237433: '1509) = 17',
            237500: '386) = a7;',
            244375: '386)',
            239809: 'case 0x21:',
            239810: '52BC60',
            237716: '53EC60',
            237771: '53B480',
            237773: '>= 2.424999952',
            237991: '4E2E80',
            239849: 'FakeEnd',
            239862: '4E64D0',
            208729: '13)',
            208731: '541B60',
            208739: '4E2E80',
            208757: '== 0',
            208777: '53A3D0',
            174821: '53EC60',
            175158: '312',
            207517: '1737',
            243162: '2u:',
            243178: '0.0',
            209487: '1738) == 0',
            209490: '5D8DD0',
        },
    )


def trace(record, key, fn, path):
    for i, (pc, op, arg, next_) in enumerate(path, 1):
        if op.startswith('j') or op == 'call' or pc in (0x52C5A3, 0x52C073, 0x4E3735, 0x49D5C2, 0x4E8994):
            record('assist-turn-path', key, hx(fn), i, hx(pc), op, arg, hx(next_))


def report(c, book, motions, record, check):
    verify(c, book, motions)
    trace(record, '33', TURN, transition(c))
    rows = table('平面距離', '區', '+1428', '6AA8', '位置碼', '問槽', '給回值', '交 11:', '呼址')
    sites = set()
    for d, profile, flag, position in product(
        (neighbor(2.425, -1), single(2.425), 3.75, 6.75), range(7), range(2), (0, 4, 5)
    ):
        for draw in (2, 163, 165):
            a = pick(d, zone(d), profile, flag, position, draw)
            record(
                'assist-turn',
                d,
                zone(d),
                profile,
                flag,
                position,
                a.slot,
                a.raw,
                int(a.adjusted),
                a.no,
                hx(a.site),
            )
            if (
                (position, flag) in ((0, 0), (4, 1))
                and profile in (0, 2, 4)
                and (a.raw is None or a.adjusted or d < single(2.425) and draw == 2)
            ):
                rows.append(
                    row(
                        f'{d:.8g}',
                        zone(d),
                        profile,
                        flag,
                        position,
                        display(a.slot),
                        display(a.raw),
                        a.no,
                        hx(a.site),
                    )
                )
            sites.add(a.site)
            if a.slot is None:
                break
    require(len(sites) == 10, '52BC60 distance choices')
    for n, local, held in product(range(256), range(2), range(2)):
        mate, res = book.mapping.get(n, (None, -1))
        result, code = fake_walk(c, book.mapping, n, local, held)
        record(
            'assist-fake',
            n,
            local,
            held,
            mate,
            res,
            result.polls,
            int(result.consume),
            int(result.reset),
            int(result.face),
            hx(result.site),
            result.no,
        )
        if n == 2 or local and held and n in (0, 58):
            trace(record, f'Fake{n}/{local}/{held}', FAKE, code)
    calls = table('K', '本機', '號', 'ORIGIN', '查秒', '53F300', '選解', '查解', 'v78', 'v28', 'J')
    for k, local, n in product((1, 2), range(2), (1, 2)):
        for fn, path in hand(c, n, local, k):
            at = [p for p, op, *_ in path if op == 'call']
            places = [
                p if p in at else None
                for p in (0x49C166, 0x49C1E3, 0x49CF59, 0x49CFF1, 0x49D5B1, 0x49D6A7, 0x49D7A8, 0x49D7BD)
            ]
            record(
                'assist-handoff',
                k,
                local,
                n,
                hx(fn),
                len(path),
                int(n in book.mapping),
                *map(hx, places),
                int(any(p == 0x4E3735 for p, *_ in path)),
                csv(map(hx, at)),
            )
            if fn == CHOOSE and k == 1:
                calls.append(row(k, local, n, *(hx(p) or '—' for p in places)))
            trace(record, f'11:{n}/{k}/{local}', fn, path)
    document(
        'turn',
        '待辦 11:0 怎麼變成 11:2，又怎麼才有 11:1',
        [
            [
                '## 片尾不是把待辦號原封交出',
                '',
                '接[站姿 22](assist-shot.md)。`52B820` 經 `4A0C20` 交 v78，`539E15` 用 +1544 的倍率 **1.75**，過渡 0。本機先給 33:17，**仍留待辦 11:0**。取一般 `AnimEnd`，非 hold 特例、沒有介入或 C+1260 待套列。`52F513` 重讀組 33，跳 `52F6CE → 52F6D4`，回來還會查 `52D7C0`。',
                '',
                '`52BC60` 先分掉待辦 42、12、11 的 12…15 或 10。`53EC60` 問 `43E160(0)` 回 −1，故 `52C06E → 53B480`。C 寫 void，PE 末呼 `487D10`，回來立刻存 float，讀的是角色與 L+356 的平面距離。`52C079` 門檻卻是 **float(2.425) 延長**，恰好時 `486410` 還給區 6，這裡已進 ≥ 支。',
                *rows,
                '',
                '位置碼是 `**(P+36)`，不是 +1428。問槽是 `929D50` 參數，回值是另給的 byte；固定給號時沒有這次查詢。`assist-turn` 的每筆都另給待辦 11:0，不拿表中其他區域倒推 `4BEBC0` 入口。',
                '',
                '主例距離 3.75、區 8、+1428=0、6AA8 關。`52C5A3` 直接給 **2**，`53B400` 後 `52C60A → 4E2E80(11,2,…)`，改寫待辦也正式改組。',
            ],
            [
                '## 13 與 20 不同格',
                '',
                '`11:2` 有 `FakeEnd`，沒有 `ShootOut`。`52F7C5 → 4E64D0` 先看 `5813C0`；過了才問 v85(**13**)，非再問 20。新按 D 時 `B2BEC9` 的 U+45 高位，和排 20 的 U+52 不同。兩處都取讀點條件，不由先前消耗 20 推定 13 已放開或必定還有。',
                '',
                '* 13 無：`4E6623 → 53A3D0` 重設，沒這次轉 1。13 有：`4E6530` 先消耗，才查 +1528。2 配 1、回 1，`4E6583` 轉向，`4E65B4` 再呼 `4E2E80`。',
                '* [配對](court-events.md)回 0 如 58 配 57，會重問再從 `4E660F` 交角參數零。回 −1 也可能已消耗。`assist-fake` 只走到 `4E663C`，face 指這個角參數來源，不是掃完尾部所有轉向。`SFakeEnd` 另看 6AAC，並非這條路。',
            ],
            [
                '## 兩次都置 +1737，只有第二段有出手鍵',
                '',
                '按[11:1 的原有路徑](block-start.md)逐支換號、另核 K=1。C+1384=1、+2244 不符、6049 開；兩次都先 `4E36F7` 清鐘、`4E371D` 套組號、`4E372A` 進下表 `49BDC0(0)`，回來才 `4E3735` 置 1。表內為呼址。',
                *calls,
                '',
                '1. `11:2` 有配對，跳過 ORIGIN、查秒，沒有跳過本機 `53F300`、`553D10` 與 `v28`；`11:1` 無配對，會重新取。**兩次都可能改 +1360，更會各寫 +1304**。例中 +2412/2413 關，第一份解不能拿來當後一份。',
                '2. 本機才有 `49D7A8` 問 L.v28；非本機列是另給套用，不是自己的 `FakeEnd` 自動換號或已收到對方紀錄。`11:1` 片尾若球主對、相等、+1738 還開且無方向，K=1 在 `4E82B5` 跳過 `5D8DD0`，也可回 1:19，不另清鐘。',
                '3. `assist-handoff` 將兩層呼叫與 1 號片尾分列。`assist-turn-path` 的 case 是 33、Fake號/本機/13 或 11:號/K/本機，step 在各函式內從 1 數。並見[換段與剩餘時間](assist-clock.md)。',
            ],
        ],
        check,
    )
