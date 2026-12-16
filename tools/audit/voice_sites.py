"""PE anchors for the two sound atoms in 91B7D0. Do not infer a missing arm from a merged C call."""

from typing import NamedTuple
from xml.etree import ElementTree as ET

from client import ROOT, instructions, require
from wardrobe import pushes

EVENTS = ('SnYell', 'SnGroaning')
DECOR = {14: ('garcia', 'mask'), 15: ('lisa', 'cabesa'), 16: ('coco', 'headphones')}
YELL = 0x91E280
GROAN = 0x91E2BC
# Ordered by the value read from +2408 (2..16), not by target address or decompiler block order.
JUMPS = {
    YELL: (
        0x91CC75,
        0x91D04F,
        0x91CCD7,
        0x91CD39,
        0x91CD9B,
        0x91CEB4,
        0x91CF16,
        0x91CFD7,
        0x91CF78,
        0x91D04F,
        0x91D04F,
        0x91D04F,
        0x91D036,
        0x91D03F,
        0x91D048,
    ),
    GROAN: (
        0x91D764,
        0x91DB65,
        0x91D7C9,
        0x91D82E,
        0x91D893,
        0x91D9B2,
        0x91DA17,
        0x91DAE1,
        0x91DA7C,
        0x91DB65,
        0x91DB65,
        0x91DB65,
        0x91DB43,
        0x91DB4F,
        0x91DB5B,
    ),
    0x94230C: (
        0x941EA2,
        0x942013,
        0x941EAE,
        0x941EBA,
        0x941EC6,
        0x941FDF,
        0x941FDF,
        0x941FF1,
        0x941FE8,
        0x942013,
        0x942013,
        0x942013,
        0x941FFA,
        0x942003,
        0x94200C,
    ),
    0x6A96D8: (0x6A965C, 0x6A96D2, 0x6A9667, 0x6A9672, 0x6A967D, 0x6A96B3, 0x6A96B3, 0x6A96C9, 0x6A96BE),
}
# Also index the two arms of 6 and the common exits. In the PE, 10 precedes 9 in both blocks.
BRANCHES = {
    '2': 'usb',
    '4': 'NIN_mv1',
    '5': 'NIN_gv1',
    '6a': 'NIN_mv1',
    '6b': 'NIN_gv1',
    '7': 'geko',
    '8': 'geko',
    '10': 'nyan',
    '9': 'wan',
    'face': '',
    'A': 'mv1',
    'B': 'mv2',
    'C': 'gv1',
}


def suffix(event):
    require(event in EVENTS, 'two exact sound atoms only')
    return '_yell' if event == EVENTS[0] else '_groaning'


def literal(event, arm):
    ending = suffix(event)
    if arm == 'face':
        return ''
    if event == EVENTS[1] and arm in ('4', '5', '6a', '6b', '7', '8', '9', '10'):
        ending = '_Groaning'
    return BRANCHES[arm] + ending


def config(c):
    pushes(
        c,
        {
            0x598B32: r'.\game.cfg',
            0x7281A4: r'.\game.cfg',
            0x5B1689: 'notspecialvoice',
            0x5B37FB: 'true',
            0x5B385E: 'false',
            0x5B6ED9: 'game.cfg',
        },
    )
    pushes(c, {0x5ABD86: 'root/notspecialvoice'}, wide=True)
    instructions(
        c,
        {
            0x598B4B: 'mov eax, dword ptr [edx + 0x5c]',
            0x598B52: 'call 0x5aa590',
            0x7281C3: 'mov eax, dword ptr [edx + 0x5c]',
            0x7281CA: 'call 0x5aa590',
            0x5AA710: 'mov byte ptr [ecx + 0x12b9], 1',
            0x5AAB81: 'call 0xfdff20',
            0x5ABDD0: 'call 0x47f540',
            0x5ABE26: 'je 0x5abe91',
            0x5ABE4E: 'call 0x47f370',
            0x5ABE6F: 'call 0x589a20',
            0x5ABE7A: 'mov byte ptr [ecx + 0x12b9], al',
            0x589A4E: 'cmp ecx, 0xb',
            0x589A9F: 'push 0xb',
            0x589AAB: 'call dword ptr [0x106d6c0]',
            0x589AC7: 'cmp edx, -1',
            0x589ACA: 'sete al',
            0x5B37D3: 'movzx eax, byte ptr [edx + 0x12b9]',
            0x5B37DC: 'je 0x5b3841',
            0x5B6EE4: 'call 0x9aed90',
            0x776C4C: 'mov al, byte ptr [edx + 0x12b9]',
            0x776C52: 'mov byte ptr [ecx + 0xdb], al',
        },
    )
    text = (ROOT / 'game.cfg').read_bytes().decode('gb2312')
    require('<!DOCTYPE' not in text.upper(), 'unexpected DTD in game.cfg')
    root = ET.fromstring(text)
    require(root.tag == 'root' and len(root.findall('notspecialvoice')) == 1, 'game.cfg voice field')
    setting = root.findtext('notspecialvoice')
    require(setting in ('true', 'false'), 'game.cfg voice literal')
    return setting


def player(c):
    pushes(
        c,
        {
            0xB1056D: 'specialcharacter_info',
            0xB115E1: 'CharacterString.bml',
            0xB11758: 'FaceID',
            0xB117B7: 'CharacterName',
        },
    )
    pushes(c, {0xB1165D: './CharacterList/Character'}, wide=True)
    instructions(
        c,
        {
            0xA129B8: 'call 0x579380',
            0x57947B: 'mov dword ptr [ecx + 0x28], edx',
            0x579998: 'mov dword ptr [edx + 0x4e8], eax',
            0xA12B14: 'mov edx, dword ptr [ecx + 0x1c]',
            0xA12B17: 'mov dword ptr [eax + 4], edx',
            0xA12D06: 'mov edx, dword ptr [ecx + 0x724]',
            0xA12D21: 'mov dword ptr [ecx + 0x968], edx',
            0x97DA41: 'call 0x90d4d0',
            0x97DA4F: 'mov dword ptr [edx + 0x968], eax',
            0x98909B: 'call 0x90d4d0',
            0x9890A9: 'mov dword ptr [ecx + 0x968], eax',
            0xA12D92: 'call 0x90d4d0',
            0xA12DA0: 'mov dword ptr [edx + 0x968], eax',
            0xA12E8C: 'mov eax, dword ptr [edx + 0x28]',
            0xA12E9A: 'mov ecx, dword ptr [edx + 0x2c]',
            0xA12E9D: 'call 0x917350',
            0x9173B6: 'mov ecx, dword ptr [ebp + 0xc]',
            0x9173B9: 'mov dword ptr [eax + 0x1ad4], ecx',
            0x54062A: 'mov eax, dword ptr [eax + 0x968]',
            0x90C5BA: 'mov eax, dword ptr [eax + 0x714]',
            0xB1058B: 'call 0xb11540',
            0xB11589: 'add ecx, 0xf8',
            0xB116A7: 'call 0x47f450',
            0xB1179F: 'call 0x47f540',
            0xB117FE: 'call 0x47f540',
            0xB118A4: 'call 0x58dfc0',
            0xB1191C: 'call 0x57f100',
            0xB11978: 'call 0x552140',
            0xB119C5: 'call 0xb18550',
            0xB119DD: 'add eax, 0x14',
            0xB119F5: 'call 0x7eacd0',
            0xB11A08: 'call 0x7ea4c0',
            0xB13C84: 'add ecx, 0x14',
            0xB13C87: 'call 0x7e8410',
            0xB13C8F: 'mov eax, dword ptr [edx + 0x18]',
            0xB13CB5: 'je 0xb13cdc',
            0xB13CBA: 'add eax, 0x10',
            0xB13CD0: 'call 0x424830',
            0xB13CD5: 'mov eax, 1',
            0xB13CDC: 'xor eax, eax',
            0x445937: 'call 0xb32b80',
            0x44593F: 'add eax, 1',
            0x44595D: 'mov dword ptr [ecx + 4], edx',
            0x69C0D7: 'mov ecx, dword ptr [eax + 4]',
            0x69C0DA: 'sub ecx, 1',
            0x69C0F7: 'cmp edx, 0x41',
            0x69C100: 'cmp eax, 0x5a',
            0x69C109: 'add ecx, 0x20',
        },
    )


def other_uses(c):
    refs = c.xrefs({0x540620, 0x6A9630})
    require(
        refs[0x540620] == [0x6980B8, 0x69813E, 0x91CC41, 0x91D730, 0x93E818, 0x93E87E, 0x941E6E],
        'group getter call sites',
    )
    require(refs[0x6A9630] == [0x69814A, 0x93E88A], 'number mapping call sites')
    instructions(
        c,
        {
            0x697EC3: 'movzx edx, byte ptr [ecx + 0x12b9]',
            0x697ECA: 'cmp edx, 1',
            0x697F30: 'call 0xb13c70',
            0x6980A5: 'mov dword ptr [ebp - 0x834], 0x64',
            0x6980B8: 'call 0x540620',
            0x698122: 'lea ecx, [ebp - 0x834]',
            0x69812F: 'mov eax, dword ptr [edx + 0x24]',
            0x698132: 'mov ecx, dword ptr [eax]',
            0x69813E: 'call 0x540620',
            0x69814A: 'call 0x6a9630',
            0x93E623: 'movzx ecx, byte ptr [eax + 0x12b9]',
            0x93E62A: 'cmp ecx, 1',
            0x93E690: 'call 0xb13c70',
            0x93E805: 'mov dword ptr [ebp - 0x82c], 0x64',
            0x93E818: 'call 0x540620',
            0x93E862: 'lea eax, [ebp - 0x82c]',
            0x93E86F: 'mov edx, dword ptr [ecx + 0x24]',
            0x93E872: 'mov eax, dword ptr [edx]',
            0x93E87E: 'call 0x540620',
            0x93E88A: 'call 0x6a9630',
            0x6A9642: 'sub ecx, 2',
            0x6A9648: 'cmp dword ptr [ebp - 8], 8',
            0x6A964C: 'ja 0x6a96d2',
            0x6A9655: 'jmp dword ptr [edx*4 + 0x6a96d8]',
            0x6A965F: 'mov dword ptr [eax], 0x66',
            0x6A966A: 'mov dword ptr [ecx], 0xc9',
            0x6A9675: 'mov dword ptr [edx], 0xca',
            0x6A9681: 'je 0x6a968f',
            0x6A9687: 'je 0x6a968f',
            0x6A968D: 'jne 0x6a969c',
            0x6A9692: 'mov dword ptr [eax], 0xc9',
            0x6A96A0: 'je 0x6a96a8',
            0x6A96A6: 'jne 0x6a96b3',
            0x6A96AB: 'mov dword ptr [ecx], 0xca',
            0x6A96B6: 'mov dword ptr [edx], 0x12d',
            0x6A96C1: 'mov dword ptr [eax], 0x191',
            0x6A96CC: 'mov dword ptr [ecx], 0x1f5',
            0x941C4A: 'movzx ecx, byte ptr [eax + 0x12b9]',
            0x941C51: 'cmp ecx, 1',
            0x941CD7: 'call 0xb13c70',
            0x941E6E: 'call 0x540620',
            0x941E7F: 'sub ecx, 2',
            0x941E88: 'cmp dword ptr [ebp - 0x1d8], 0xe',
            0x941E8F: 'ja 0x942013',
            0x941E9B: 'jmp dword ptr [edx*4 + 0x94230c]',
            0x941EF6: 'je 0x941f60',
            0x941F2A: 'je 0x941f60',
            0x941F5E: 'jne 0x941f6e',
            0x941FA0: 'je 0x941fd6',
            0x941FD4: 'jne 0x941fdf',
        },
    )
    for i, (a, b) in enumerate(
        zip(
            (0x6A967D, 0x6A9683, 0x6A9689, 0x6A969C, 0x6A96A2),
            (0x941EF3, 0x941F27, 0x941F5B, 0x941F9D, 0x941FD1),
            strict=True,
        ),
        1,
    ):
        instructions(c, {a: f'cmp dword ptr [ebp + 0xc], {i}', b: f'cmp dword ptr [ecx], {i}'})
    for i, pc in enumerate((0x941EA2, 0x941EAE, 0x941EBA, 0x941F60, 0x941FD6, 0x941FDF, 0x941FF1, 0x941FE8)):
        n = (102, 201, 202, 201, 202, 301, 501, 401)[i]
        instructions(c, {pc: f'mov dword ptr [ebp - 0x20], {n:#x}'})
    for i in range(3):
        instructions(
            c,
            {
                0x6980C3 + i * 9: f'cmp dword ptr [ebp - 0xf84], {14 + i:#x}',
                0x6980E0 + i * 12: f'mov dword ptr [ebp - {0x85C - 8 * i:#x}], 1',
                0x93E823 + i * 9: f'cmp dword ptr [ebp - 0xf4c], {14 + i:#x}',
                0x93E840 + i * 12: f'mov dword ptr [ebp - {0x854 - 8 * i:#x}], 1',
                0x941FFA + i * 9: f'mov dword ptr [ebp - {0x2C - 4 * i:#x}], 1',
            },
        )


def atoms(c):
    pushes(c, {0x91CBA6: EVENTS[0], 0x91D689: EVENTS[1]})
    instructions(
        c,
        {
            0xB323EB: 'call 0xb32410',
            0xB324F1: 'call 0xb32bc0',
            0xB32BDB: 'call 0xfe0dc6',
            0x91B818: 'movzx ecx, byte ptr [eax + 0x1b60]',
            0x91B81F: 'test ecx, ecx',
            0x91B821: 'je 0x91b828',
            0x91B823: 'jmp 0x91e230',
            0x91B828: 'mov edx, dword ptr [ebp + 8]',
            0x91B82D: 'cmp edx, dword ptr [0x11ed7b0]',
            0x91B833: 'sete al',
            0x91B836: 'movzx ecx, al',
            0x91B839: 'test ecx, ecx',
            0x91B83B: 'je 0x91e230',
            0x91B84D: 'mov ecx, dword ptr [ebp + 0xc]',
            0x91B850: 'mov edx, dword ptr [ecx]',
            0x91B852: 'mov dword ptr [ebp - 0x10], edx',
            0x91CBB1: 'call 0xb323e0',
            0x91CBC7: 'cmp edx, dword ptr [ecx]',
            0x91CBC9: 'sete al',
            0x91CBDB: 'je 0x91d689',
            0x91CBF6: 'mov byte ptr [ebp - 0x21], 0',
            0x91CC14: 'mov edx, dword ptr [eax + 0x5c]',
            0x91CC25: 'movzx ecx, byte ptr [eax + 0x12b9]',
            0x91CC2C: 'cmp ecx, 1',
            0x91CC2F: 'jne 0x91d536',
            0x91CC3B: 'mov ecx, dword ptr [edx + 0x1ad4]',
            0x91CC41: 'call 0x540620',
            0x91CC52: 'sub eax, 2',
            0x91CC5B: 'cmp dword ptr [ebp - 0x860], 0xe',
            0x91CC62: 'ja 0x91d04f',
            0x91CC6E: 'jmp dword ptr [ecx*4 + 0x91e280]',
            0x91CDA9: 'je 0x91cdcb',
            0x91CDB9: 'je 0x91cdcb',
            0x91CDC9: 'jne 0x91ce32',
            0x91CE40: 'je 0x91ce52',
            0x91CE50: 'jne 0x91ceb4',
            0x91D04F: 'movzx ecx, byte ptr [ebp - 0x21]',
            0x91D055: 'jne 0x91d536',
            0x91D061: 'mov eax, dword ptr [edx + 0x1ad4]',
            0x91D067: 'mov ecx, dword ptr [eax + 0x4e8]',
            0x91D06D: 'mov edx, dword ptr [ecx + 4]',
            0x91D0B2: 'call 0xb13c70',
            0x91D0BE: 'je 0x91d522',
            0x91D0EB: 'call 0x445920',
            0x91D536: 'movzx ecx, byte ptr [ebp - 0x21]',
            0x91D53C: 'jne 0x91d684',
            0x91D550: 'je 0x91d562',
            0x91D560: 'jne 0x91d5c0',
            0x91D5CE: 'jne 0x91d62b',
            0x91D684: 'jmp 0x91e218',
            0x91D694: 'call 0xb323e0',
            0x91D6AA: 'cmp edx, dword ptr [ecx]',
            0x91D6AC: 'sete al',
            0x91D6BE: 'je 0x91e218',
            0x91D6C4: 'mov byte ptr [ebp - 0x8d], 0',
            0x91D703: 'mov edx, dword ptr [eax + 0x5c]',
            0x91D714: 'movzx ecx, byte ptr [eax + 0x12b9]',
            0x91D71B: 'cmp ecx, 1',
            0x91D71E: 'jne 0x91e08e',
            0x91D72A: 'mov ecx, dword ptr [edx + 0x1ad4]',
            0x91D730: 'call 0x540620',
            0x91D741: 'sub eax, 2',
            0x91D74A: 'cmp dword ptr [ebp - 0x8f0], 0xe',
            0x91D751: 'ja 0x91db65',
            0x91D75D: 'jmp dword ptr [ecx*4 + 0x91e2bc]',
            0x91D8A1: 'je 0x91d8c3',
            0x91D8B1: 'je 0x91d8c3',
            0x91D8C1: 'jne 0x91d92d',
            0x91D93B: 'je 0x91d94d',
            0x91D94B: 'jne 0x91d9b2',
            0x91DB65: 'movzx ecx, byte ptr [ebp - 0x8d]',
            0x91DB6E: 'jne 0x91e08e',
            0x91DB7A: 'mov eax, dword ptr [edx + 0x1ad4]',
            0x91DB80: 'mov ecx, dword ptr [eax + 0x4e8]',
            0x91DB86: 'mov edx, dword ptr [ecx + 4]',
            0x91DBDD: 'call 0xb13c70',
            0x91DBEF: 'je 0x91e077',
            0x91DC25: 'call 0x445920',
            0x91E08E: 'movzx ecx, byte ptr [ebp - 0x8d]',
            0x91E097: 'jne 0x91e218',
            0x91E0AB: 'je 0x91e0c1',
            0x91E0BB: 'jne 0x91e154',
            0x91E162: 'jne 0x91e1bf',
            0x91E1BD: 'jmp 0x91e218',
        },
    )
    for t, arms in JUMPS.items():
        require(tuple(c.u32(t + 4 * n) for n in range(len(arms))) == arms, f'{t:X}: group jump table')
    for j, (lo, hi) in enumerate([(0x91CC75, 0x91D684), (0x91D764, 0x91E218)]):
        require(
            not any(op == 'call' and z == '0xb13df0' for pc, op, z in c.asm(0x91B7D0) if lo <= pc < hi),
            'CharacterOption lookup inside event arm',
        )
        comparisons = [
            pc for pc, op, val in c.asm(0x91B7D0) if lo <= pc < hi and op == 'call' and val == '0x90c5b0'
        ]
        for pc, v in zip(comparisons, [1, 2, 3, 4, 5, 1, 2, 3], strict=True):
            instructions(c, {pc + 5: f'cmp eax, {v}'})
        initial = (0x91CBE1, 0x91D6CB)[j]
        ending = (0x91D475, 0x91DFC1)[j]
        pushes(c, {ending: '%s' + suffix(EVENTS[j])})
        instructions(c, {ending - 38: 'call 0x69c060', ending + (9, 12)[j]: 'call 0xfe0cb2'})
        for i, (choice, (name, extra)) in enumerate(DECOR.items()):
            slot = (0x30, 0x9C)[j] - i * 4
            word = f'dword ptr [ebp - {slot:#x}]'
            start = JUMPS[(YELL, GROAN)[j]][choice - 2]
            a = (0x91D130, 0x91DC6A)[j] + i * (0x11B, 0x121)[j]
            b = (0x91D1D9, 0x91DD16)[j] + i * (0x11B, 0x121)[j]
            pushes(c, {a: name, b: '%s' + extra + suffix(EVENTS[j])})
            instructions(
                c,
                {
                    initial + i * (7, 10)[j]: f'mov {word}, 0',
                    start: f'mov {word}, 1',
                    a - 47: 'call 0x69c060',
                    a + 5: 'call 0xfe0dc6',
                    a + 13: 'test eax, eax',
                    a + 15: f'jne {a + (35, 38)[j]:#x}',
                    a + 17: f'cmp {word}, 1',
                    a + (21, 24)[j]: f'jne {a + (35, 38)[j]:#x}',
                    b - 38: 'call 0x69c060',
                    b + (9, 12)[j]: 'call 0xfe0cb2',
                },
            )


class Site(NamedTuple):
    event: str
    arm: str
    start: int
    call: int
    line: int
    key_line: int
    key: str


def sites(c):
    code = c.asm(0x91B7D0)
    points = [i for i, (_, op, arg) in enumerate(code) if op == 'call' and arg == '0x560270']
    require(len(points) == 26, 'two groups of thirteen E8 calls')
    for j, (event, t, extra, lines, call_lines) in enumerate(
        [
            (
                EVENTS[0],
                YELL,
                (0x91CDCB, 0x91CE52, 0x91D4A6, 0x91D562, 0x91D5D0, 0x91D62B),
                (77, 99, 121, 147, 173, 198, 220, 264, 242, 411, 445, 467, 489),
                (82, 104, 126, 153, 179, 203, 225, 269, 247, 416, 450, 472, 494),
            ),
            (
                EVENTS[1],
                GROAN,
                (0x91D8C3, 0x91D94D, 0x91DFF5, 0x91E0C1, 0x91E164, 0x91E1BF),
                (527, 550, 573, 600, 626, 651, 674, 720, 697, 868, 908, 932, 941),
                (533, 556, 579, 606, 632, 657, 680, 726, 703, 874, 913, 947, 947),
            ),
        ]
    ):
        more = iter(extra)
        for i, (arm, key_at, call_at) in enumerate(zip(BRANCHES, lines, call_lines, strict=True)):
            begin = JUMPS[t][int(arm) - 2] if arm.isdecimal() else next(more)
            call = code[points[j * 13 + i]][0]
            key = literal(event, arm)
            block = [(pc, op, z) for pc, op, z in code if begin <= pc < call]
            require(
                block[:2] == [(begin, 'push', '0'), (begin + 2, 'push', '0')]
                and not any(op.startswith('j') for _, op, _ in block),
                f'{call:X}: sound arm',
            )
            key_line = 699711 + key_at
            line = 699711 + call_at
            require(
                'sub_560270(' in c.lines[line]
                and (f'"{key}"' in c.lines[key_line] if key else 'sub_42FF80(' in c.lines[key_line]),
                f'{call:X}: C literal',
            )
            if key:
                ((pc, _, _),) = [ins for ins in block if ins[1] == 'push' and ins[2].startswith('0x1')]
                pushes(c, {pc: key})
                require(
                    any(
                        op == 'call' and z == ('0x423b80' if key == 'mv1_groaning' else '0x42ff80')
                        for _, op, z in block
                    ),
                    f'{call:X}: build key',
                )
            else:
                buf = ('0x80', '0xe8')[j]
                require(
                    [x[1:] for x in block[5:8]]
                    == [('lea', f'edx, [ebp - {buf}]'), ('push', 'edx'), ('call', '0x42ff80')],
                    'dynamic key buffer',
                )
            if arm != 'face':
                require(any(x[1:] == ('sub', 'esp, 0x1c') for x in block), 'literal key width')
            if i < 10:
                mark = (0x21, 0x8D)[j]
                instructions(c, {call + 5: f'mov byte ptr [ebp - {mark:#x}], 1'})
                if i < 9:
                    require(
                        code[points[j * 13 + i] + 2][1:] == ('jmp', f'{JUMPS[t][1]:#x}'),
                        f'{call:X}: skip face lookup',
                    )
            yield Site(event, arm, begin, call, line, key_line, key)
