"""Join static references to the ball, score counters, layer commands and digit widgets."""

import re
import struct
from typing import NamedTuple

import peer
import wire
from abilities import FULLCOURT, hud_lookups, panel_at
from client import BASE, instructions, publish, require, row, single, table
from dispatch import walk
from ui_registry import registry

TABLES = {
    'score-fields': 'id field kind bytes tx txCall txLine argument layer rx rxCall rxLine local ebpOff meaning',
    'score-widgets': 'source child id gameLoad uiOff gameCall practiceCall old current idivOld idivCurrent atlas count first last target',
}
# One composer per message. Only the evidence for the four score-related messages is expanded.
SCORE = {
    6602: (
        0xA47220,
        'iiif',
        ('A58FF0 回傳', 'H+104 → B+1376', '11B6078', '(餘數+12)/2'),
    ),
    6703: (0xA37780, 'bb', ('P 首值', 'B+1372')),
    6702: (
        0xA37650,
        'bbbbi',
        ('P 首值', '0 或 B+1372', 'L+868 低位元組', '當下修正碼低位元組', 'B+1360'),
    ),
    6603: (
        0xA47360,
        'bbbbbbbb',
        (
            '6702 第 1 欄',
            '6702 第 2 欄',
            '0',
            'H+208 低位元組',
            '1',
            'H+212 低位元組',
            '6702 第 3 欄',
            '6702 第 4 欄',
        ),
    ),
}
KEYS = tuple(f's_vartexture_{side}_score_{index}' for side in ('home', 'away') for index in (1, 0))
GAME_LOADS = {'ui_game/ui_game.bml': 0x6896ED, FULLCOURT: 0x68963A}


class Site(NamedTuple):
    pc: int
    line: int
    argument: str
    slot: str


def sites(c, fn, helpers, shape):
    """Only for the straight-line field lists here. Do not apply to alternative layouts."""
    require(not peer.branches(c, fn)[2], f'conditional field list {fn:X}')
    source = []
    for line in range(c.line[fn] + 2, c.stops[fn]):
        m = re.fullmatch(r'\s*sub_(C6F\w{3})\([^,]+, &?(\w+)\);', c.lines[line])
        if m and (dest := int(m[1], 16)) in helpers:
            source.append((line, dest, m[2]))
    code = c.asm(fn)
    calls = [i for i, (_, op, arg) in enumerate(code) if op == 'call' and wire.integer(arg) in helpers]
    for (line, dest, name), i, kind in zip(source, calls, shape, strict=True):
        pc, _, addr = code[i]
        require(int(addr, 16) == dest and helpers[dest] == kind, f'field {fn:X} L{line}')
        slot = ''
        if helpers is peer.READ:
            lea, push, base = code[i - 3 : i]
            reg, _, slot = lea[2].partition(', ')
            require(
                lea[1] == 'lea'
                and re.fullmatch(r'\[ebp - \w+\]', slot)
                and push[1:] == ('push', reg)
                and base[1:] == ('mov', 'ecx, dword ptr [ebp + 8]'),
                f'receiver local {pc:X}',
            )
        yield Site(pc, line, name, slot)


def score_fields(c, rx, tx, record):
    rows = []
    clients = {}
    for op, (fn, shape, notes) in SCORE.items():
        [(writer, direction, form)] = [(f, d, s) for n, f, _, d, s in tx if n == op]
        require(
            (writer, direction, form) == (fn, '→C' if op < 6700 else '→H', wire.compress(shape)),
            f'score writer {op}',
        )
        output = list(sites(c, fn, peer.WRITE, shape))
        routes = [(layer, f, s) for n, layer, f, s in rx if n == op]
        require(
            {layer for layer, _, _ in routes}
            == ({'Game', 'GamePlayGround', 'GamePractice'} if op < 6700 else {'Host'}),
            f'score receivers {op}',
        )
        for layer, target, read in routes:
            require(read == form, f'score layout {op}/{layer}')
            received = list(sites(c, target, peer.READ, shape))
            clients[target] = received
            pairs = zip(shape, output, received, notes, strict=True)
            for n, (kind, a, b, note) in enumerate(pairs, 1):
                slot = -int(b.slot.removeprefix('[ebp - ').removesuffix(']'), 0)
                record(
                    'score-fields',
                    op,
                    n,
                    kind,
                    peer.WIDTHS[kind],
                    f'{fn:X}',
                    f'{a.pc:X}',
                    a.line,
                    a.argument,
                    layer,
                    f'{target:X}',
                    f'{b.pc:X}',
                    b.line,
                    b.argument,
                    slot,
                    note,
                )
            rows.append(
                row(
                    op,
                    f'{fn:X}',
                    form,
                    layer,
                    f'{target:X}',
                    ', '.join(f'{s.pc:X}' for s in received),
                )
            )
    for reader, store in (
        (0xA35060, 0xA3531D),
        (0x981250, 0x981326),
        (0x9A2600, 0x9A26DF),
    ):
        code = c.asm(reader)
        i = next(i for i, e in enumerate(code) if e[0] == store)
        dest = code[i - 2][2].split(',')[0]
        reg = code[i - 1][2].split(',')[0]
        require(
            code[i - 2][1] == 'mov'
            and code[i - 2][2].endswith(' + 0x88]')
            and code[i - 1][1:] == ('mov', f'{reg}, dword ptr {clients[reader][1].slot}')
            and code[i][1:] == ('mov', f'dword ptr [{dest} + 0x560], {reg}'),
            f'6602 field 2 {reader:X}',
        )
    return rows, clients


def verify_selection(c):
    instructions(
        c,
        {
            0xAEAA2A: 'and edx, 0x7fff',
            0xA47255: 'call 0xaeaa00',
            0xA47260: 'cmp dword ptr [ebp - 0x4028], 0',
            0xA47267: 'jne 0xa47273',
            0xA47269: 'mov dword ptr [ebp - 0x4028], 0x2710',
            0xA4727F: 'mov dword ptr [eax + 0x68], ecx',
            0xA472E4: 'mov eax, dword ptr [ebp - 0x4028]',
            0xA472F1: 'call 0xc6f780',
            0x4E6AED: 'call 0x5813c0',
            0x4E6AF7: 'je 0x4e6cbf',
            0x4E6C9E: 'mov eax, dword ptr [edx + 0x55c]',
            0x4E6CAE: 'mov eax, dword ptr [edx]',
            0x4E6CBA: 'call 0xa37780',
            0x4859C3: 'call 0x4e4270',
            0x962A85: 'call 0x4e4270',
            0x969690: 'call 0x4e4270',
            0x4E42CF: 'movzx edx, byte ptr [ecx + 0x6ca]',
            0x4E42D8: 'je 0x4e5e8d',
            0x4E42EA: 'fadd dword ptr [ebp + 8]',
            0x4E42F3: 'fstp dword ptr [ecx + 0x724]',
            0x4E42FF: 'fld dword ptr [edx + 0x724]',
            0x4E430B: 'fld dword ptr [eax + 0x6bc]',
            0x4E4311: 'fcompp',
            0x4E4315: 'test ah, 5',
            0x4E4318: 'jp 0x4e5c8a',
            0x4E4324: 'mov byte ptr [ecx + 0x6ca], 0',
            0x4E4357: 'fstp dword ptr [edx + 0x6bc]',
            0x4E4369: 'mov byte ptr [ecx + 0x539], 1',
            0x4E4386: 'fstp dword ptr [eax + 0x724]',
            0x4E4392: 'movzx edx, byte ptr [ecx + 0x7e8]',
            0x4E43C2: 'jmp 0x4e64b4',
            0x4E43DF: 'mov eax, dword ptr [eax + 0x550]',
            0x4E43E5: 'cmp eax, dword ptr [edx + 0x560]',
            0x4E43EB: 'jne 0x4e568c',
            0x4E497D: 'call 0x5813c0',
            0x4E4987: 'je 0x4e510f',
            0x4E49A5: 'mov eax, dword ptr [eax + 0x504]',
            0x4E49AD: 'jne 0x4e510f',
            0x4E4DD0: 'movzx edx, byte ptr [ecx + 0x573]',
            0x4E4DD9: 'je 0x4e510f',
            0x4E4DEB: 'mov edx, dword ptr [ecx + 0x550]',
            0x4E4DFE: 'mov edx, dword ptr [ecx + 0x55c]',
            0x4E4E20: 'call 0xa37650',
            0x4E577C: 'call 0x5813c0',
            0x4E5786: 'je 0x4e58c1',
            0x4E5798: 'mov ecx, dword ptr [eax + 0x550]',
            0x4E579F: 'push 0',
            0x4E57BC: 'call 0xa37650',
            0x4E59C6: 'call 0x480650',
            0x4E59FF: 'call 0x5de720',
            0x4E5C4E: 'call 0x5de6a0',
            0x4E64A7: 'push 1',
            0x4E64AF: 'call 0x49bdc0',
            0xA1BE7C: 'mov dword ptr [ecx + 0x364], 0',
            0xA1BEA9: 'mov ecx, dword ptr [ebp + 0x34]',
            0xA1BEB4: 'call 0x439260',
            0xA1BEC5: 'sub edx, dword ptr [ebp + 0x34]',
            0xA1BECE: 'mov dword ptr [eax + 0x364], edx',
            0xA1EDBC: 'mov dword ptr [ecx + 0x364], 0',
            0xA1EDE9: 'push 2',
            0xA1EDF2: 'call 0x439260',
            0xA1EE03: 'sub ecx, 2',
            0xA1EE0C: 'mov dword ptr [edx + 0x364], ecx',
            0x99148B: 'mov dword ptr [eax + 0x364], 0',
            0x99249B: 'mov dword ptr [eax + 0x364], 0',
            0x439273: 'mov ecx, dword ptr [eax + 0x54]',
            0x43927C: 'mov eax, dword ptr [edx + 0x3c]',
            0x43927F: 'xor eax, dword ptr [ebp - 8]',
            0x439289: 'je 0x439299',
            0x43928F: 'je 0x4392a4',
            0x439295: 'je 0x4392ae',
            0x43929C: 'add ecx, 1',
            0x4392A7: 'shl edx, 1',
            0x4392B1: 'add eax, 2',
            0xA3769D: 'mov al, byte ptr [edx + 0x364]',
            0xA376B7: 'mov edx, dword ptr [ecx + 0x54]',
            0xA376C6: 'mov ecx, dword ptr [eax + 0x3c]',
            0xA376C9: 'xor ecx, dword ptr [ebp - 0x402c]',
            0xA376CF: 'mov byte ptr [ebp - 0xd], cl',
        },
    )
    refs = c.xrefs({0xA37650, 0xA37780})
    require(
        refs == {0xA37650: [0x4E4E20, 0x4E57BC], 0xA37780: [0x4E6CBA]},
        '6702 / 6703 callers',
    )


def verify_counters(c):
    instructions(
        c,
        {
            0xA47FE3: 'cmp dword ptr [eax + 0x108], 0',
            0xA47FEF: 'cmp dword ptr [ecx + 0xc0], 0',
            0xA48008: 'movzx eax, byte ptr [edx + 0x64]',
            0xA48010: 'mov byte ptr [0x11b6081], 1',
            0xA4803A: 'mov byte ptr [0x11b6081], 0',
            0xA48096: 'mov dword ptr [ecx + 0xb8], 1',
            0xA481FC: 'mov dword ptr [eax + 0x88], 0',
            0xA48209: 'mov dword ptr [ecx + 0x84], 0',
            0xA48213: 'cmp dword ptr [0x11b65c0], 2',
            0xA4821A: 'jne 0xa4824d',
            0xA4821F: 'movzx eax, byte ptr [edx + 0x65]',
            0xA48225: 'jne 0xa4824d',
            0xA48248: 'jmp 0xa485c3',
            0xA4829F: 'mov dword ptr [0x11b65c0], 2',
            0xA4832A: 'movzx ecx, byte ptr [ebp - 0xd]',
            0xA48330: 'jle 0xa48503',
            0xA48339: 'mov eax, dword ptr [ebp - 0xc]',
            0xA4833C: 'cmp eax, dword ptr [edx + 0x68]',
            0xA4833F: 'jne 0xa48503',
            0xA48345: 'cmp dword ptr [0x11b6084], 1',
            0xA4834C: 'jne 0xa48503',
            0xA48352: 'movzx ecx, byte ptr [0x11b6081]',
            0xA4835B: 'jne 0xa48389',
            0xA48360: 'cmp dword ptr [edx + 0x108], 1',
            0xA48367: 'je 0xa48389',
            0xA4836C: 'cmp dword ptr [eax + 0x108], 0',
            0xA48373: 'jne 0xa48503',
            0xA4837C: 'cmp dword ptr [ecx + 0xc0], 0',
            0xA48383: 'jle 0xa48503',
            0xA48389: 'movzx edx, byte ptr [ebp - 0xe]',
            0xA48391: 'call 0x57b2b0',
            0xA4839C: 'cmp dword ptr [eax + 0x20], 0',
            0xA483A0: 'jne 0xa483c0',
            0xA483C3: 'cmp dword ptr [eax + 0x20], 1',
            0xA483C7: 'jne 0xa483e5',
            0xA484AC: 'mov dword ptr [0x11b6084], 5',
            0xA484E7: 'call 0xa47360',
            0xA484FE: 'call 0xa489a0',
            0xA48538: 'mov byte ptr [0x11b6081], 0',
            0xA48542: 'mov dword ptr [ecx + 0xb8], 0',
            0xA4858D: 'cmp dword ptr [edx + 0x108], 1',
            0xA485AD: 'call 0xa59430',
            0xA485BE: 'call 0xa59150',
            0xA59465: 'mov ecx, dword ptr [eax + 0x10c]',
            0xA5946E: 'cmp dword ptr [ebp - 4], 2',
            0xA59477: 'cmp dword ptr [edx + 0xc8], 1',
            0xA59483: 'mov ecx, dword ptr [eax + 0x110]',
            0xA5948F: 'cmp edx, dword ptr [ebp + 8]',
            0xA59497: 'cmp eax, dword ptr [ebp + 0xc]',
            0xA59250: 'mov dword ptr [0x11b6084], 0xb',
            0xA59267: 'call 0xa47ca0',
            0xA47CD5: 'push 0x19cf',
            0xA47CF6: 'call 0xc6f780',
            0xA475A7: 'mov dl, byte ptr [ecx + 0xd0]',
            0xA475B9: 'mov cl, byte ptr [eax + 0xd4]',
        },
    )
    for pc, off in [(0xA483A2, 208), (0xA483C9, 212)]:
        instructions(
            c,
            {
                pc: 'movzx ecx, byte ptr [ebp - 0xd]',
                pc + 4: 'movzx edx, byte ptr [ebp - 2]',
                pc + 8: 'add ecx, edx',
                pc + 13: f'add ecx, dword ptr [eax + {off:#x}]',
                pc + 22: f'mov dword ptr [edx + {off:#x}], ecx',
            },
        )


def primary(c):
    for name in ('Game', 'GamePlayGround', 'GamePractice'):
        vt = c.vt['CLogicLayer_' + name]
        require(
            c.u32(vt + 344) == (0x9A77B0 if name == 'GamePractice' else 0xA2BED0)
            and c.u32(vt + 440) == 0xA2C000,
            f'stat slots {name}',
        )
    instructions(
        c,
        {
            0x4E6B55: 'mov eax, dword ptr [edx + 0x158]',
            0x4E6C83: 'mov eax, dword ptr [edx + 0x158]',
            0x513637: 'mov eax, dword ptr [edx + 0x158]',
            0x5136FD: 'mov eax, dword ptr [edx + 0x158]',
            0x4E4FF1: 'mov eax, dword ptr [edx + 0x1b8]',
            0x4E58B9: 'mov eax, dword ptr [edx + 0x1b8]',
            0xA2C027: 'call 0xa3d270',
        },
    )
    for op, pc, line, notes in (
        (7014, 0xA2BFAB, 827479, 'Game / PlayGround v86 (+344)，本例來源 B+1372'),
        (7014, 0x9A78BD, 761543, 'Practice v86，另看 L+104 所指 +12'),
        (7070, 0xA2C13B, 827511, 'v110 (+440)；0 或 B+1372、B+1372、A3D270(C+1480)'),
        (6028, 0xA48AB4, 839865, 'Host A481F0 → A489A0，6702 的前三欄各擴成 DWORD'),
    ):
        d = wire.describe_write(c, pc, wire.SEND)
        require(
            d.op == op
            and d.fn == c.fn(line)
            and f'sub_C6E600({op},' in c.lines[line]
            and d.length == (4 if op == 7014 else 12),
            f'primary {op}/{pc:X}',
        )
        yield row(op, f'{d.fn:X}', f'{pc:X}', line, d.fields, notes)


def local_copies(code, start, stop):
    """Follow FE0CC4 sizes and cursor advancement for one local display command."""
    base = '[ebp - 0x2018]'
    local = 'dword ptr [ebp - 0x2034]'
    i = code.index((start, 'lea', f'ecx, {base}'))
    require(code[i + 1][1:] == ('mov', f'{local}, ecx'), 'UI command start')
    i += 2
    while code[i][1] == 'push':
        width = code[i][2]
        ptr = code[i + 1][2].removeprefix('edx, ')
        require(
            width in ('1', '4')
            and re.fullmatch(r'\[ebp - \w+\]', ptr)
            and [v[1:] for v in code[i + 1 : i + 10]]
            == [
                ('lea', f'edx, {ptr}'),
                ('push', 'edx'),
                ('mov', f'eax, {local}'),
                ('push', 'eax'),
                ('call', wire.COPY),
                ('add', 'esp, 0xc'),
                ('mov', f'ecx, {local}'),
                ('add', f'ecx, {width}'),
                ('mov', f'{local}, ecx'),
            ],
            f'UI copy {code[i][0]:X}',
        )
        yield ptr, int(width), code[i + 5][0]
        i += 10
    require(
        [v[1:] for v in code[i : i + 7]]
        == [
            ('mov', f'edx, {local}'),
            ('lea', f'eax, {base}'),
            ('sub', 'edx, eax'),
            ('push', 'edx'),
            ('lea', f'ecx, {base}'),
            ('push', 'ecx'),
            ('push', '1'),
        ]
        and code[i + 10][1:] == ('mov', 'edx, dword ptr [eax + 0xa0]')
        and code[i + 11] == (stop, 'call', 'edx'),
        'UI command 1',
    )


def local_paths(c, clients):
    instructions(
        c,
        {
            0xA35857: 'and eax, 0x10',
            0xA3585C: 'jmp 0xa35dcc',
            0xA35944: 'call 0x57b2b0',
            0xA3595E: 'mov ecx, dword ptr [eax + 0x20]',
            0xA35961: 'mov dword ptr [ebp - 0x2028], ecx',
            0xA35B00: 'mov edx, dword ptr [ebp - 8]',
            0xA35B03: 'mov dword ptr [ecx + 0x2f0], edx',
            0xA35B0F: 'mov ecx, dword ptr [ebp - 0x202c]',
            0xA35B15: 'mov dword ptr [eax + 0x2f4], ecx',
            0xA35B40: 'push 5',
            0xA35DC2: 'mov dword ptr [ecx + 0x80], 5',
            0x99FC8B: 'mov ecx, dword ptr [ebp - 0xc]',
            0x99FC8E: 'mov dword ptr [eax + 0x2f0], ecx',
            0x99FC9A: 'mov eax, dword ptr [ebp - 0x202c]',
            0x99FCA0: 'mov dword ptr [edx + 0x2f4], eax',
            0x99FCCB: 'push 0x34',
            0x99FDB6: 'mov dword ptr [eax + 0x80], 5',
            0x685F3C: 'movzx ecx, byte ptr [eax + 0x101]',
            0x685F45: 'je 0x68619c',
            0x69C931: 'cmp dword ptr [ebp - 0x20], 2',
            0x69C945: 'call 0xfe0cc4',
            0x69C960: 'call 0xfe0cc4',
            0x69C983: 'mov dword ptr [edx + 0x3cc], ecx',
            0x69C98F: 'mov dword ptr [edx + 0x3d4], eax',
            0x69C9A9: 'mov dword ptr [ecx + 0x3d0], eax',
            0x69C9B5: 'mov dword ptr [ecx + 0x3d8], edx',
            0x69C9C3: 'mov byte ptr [eax + 0x3c8], 1',
            0x69C9CF: 'fstp dword ptr [ecx + 0x3dc]',
            0x69C9D5: 'push 4',
            0x69C9DF: 'call 0xfe0cc4',
            **dict.fromkeys([0x69C9F0, 0x69CA0B, 0x69CA26], 'push 1'),
            **dict.fromkeys([0x69C9FA, 0x69CA15, 0x69CA30], 'call 0xfe0cc4'),
            0x6903AF: 'movzx edx, byte ptr [ecx + 0x3c8]',
            0x6903C7: 'call 0x693540',
            0x93C846: 'movzx eax, byte ptr [edx + 0x3c8]',
            0x93C85E: 'call 0x693540',
        },
    )
    screens = registry(c)
    for fn, n, begin, end in (
        (0xA35800, 5, 0xA35B58, 0xA35CBC),
        (0x99FB30, 52, 0x99FCE3, 0x99FDAE),
    ):
        code = c.asm(fn)
        fields = clients[fn]
        i = code.index((fields[7].pc, 'call', '0xc6f0e0')) + 1
        expanded = []
        for field in fields[2:6]:
            load, save = code[i : i + 2]
            reg = load[2].split(',')[0]
            slot = save[2].split(',')[0].removeprefix('dword ptr ')
            require(
                load[1:] == ('movzx', f'{reg}, byte ptr {field.slot}')
                and save[1:] == ('mov', f'dword ptr {slot}, {reg}'),
                f'6603 widening {load[0]:X}',
            )
            expanded.append((slot, 4))
            i += 2
        if n == 5:
            expanded.extend([('[ebp - 0x2028]', 4), *((fields[j].slot, 1) for j in (1, 6, 7))])
        copies = list(local_copies(code, begin, end))
        require(
            [(arg, size) for arg, size, _ in copies] == expanded,
            f'command inputs {fn:X}',
        )
        handler = c.u32(screens[n].vt + 160)
        calls, _ = walk(c, handler, 1 << 1)
        targets = [
            pc for (pc, dst, arg), mask in sorted(calls.items()) if dst == 0x69C910 and arg == 1 and mask == 2
        ]
        require(targets, f'v40 command 1: {n}')
        yield row(
            f'{fn:X}',
            n,
            wire.compress(width for _, width, _ in copies),
            sum(width for _, width, _ in copies),
            f'{end:X}',
            f'{handler:X}',
            ', '.join(f'{pc:X}' for pc in targets),
        )


def digit_sources(node):
    require(
        node.tag == 'spritevartexture' and node.findtext('type') == 'normal',
        'score widget type',
    )
    src = node.find('source')
    require(
        src is not None and [e.tag for e in src] == ['texture', 'rect'] * 10,
        'score atlas pairs',
    )
    (atlas,) = {e.text for e in src.findall('texture')}
    rects = [e.text for e in src.findall('rect')]
    target = node.findtext('target/rect')
    require(atlas and len(set(rects)) == 10 and all(rects) and target, 'score rectangles')
    return atlas, rects, target


def widgets(c, sc, record):
    for src, pc in GAME_LOADS.items():
        require(panel_at(c, 0x6894B0, pc) == src, 'score panel ' + src)
    require(
        struct.unpack_from('<f', c.pe, 0x109048C - BASE)[0] == single(0.24),
        'score duration',
    )
    instructions(
        c,
        {
            0x69362E: 'fld dword ptr [0x109048c]',
            0x693751: 'mov byte ptr [eax + 0x3c8], 0',
            0x693760: 'fmul qword ptr [0x107ab40]',
            0x693928: 'fmul qword ptr [0x107ab40]',
            0x6936B7: 'mov ecx, dword ptr [eax + edx*4 + 0x3e0]',
            0x6936BE: 'call 0xc407f0',
            0x6937FF: 'call 0xc407f0',
            0x693916: 'call 0xc407f0',
            0x6939D7: 'call 0xc407f0',
            0x693B1B: 'call 0xc407f0',
            0xC40810: 'call 0xc409f0',
            0xC4081E: 'jge 0xc40826',
            0xC40824: 'jge 0xc4082d',
            0x93AD58: 'cmp dword ptr [edx + 0x66c], 0x80',
            0x93AD89: 'movsx ecx, word ptr [eax + 0x4c]',
            0x93ADCA: 'mov dword ptr [edx + 0x3d8], ecx',
            0x93ADDD: 'push 1',
            0x93ADE5: 'call 0x69f3d0',
            0x69F434: 'idiv ecx',
            0x69F43C: 'idiv ecx',
            0x69F44A: 'idiv ecx',
        },
    )
    for i, offset in enumerate((980, 980, 984, 984, 972, 972, 976, 976)):
        pc = 0x69357C + 23 * i
        reg = 'edx' if i % 2 else 'eax'
        instructions(
            c,
            {
                pc: f'mov eax, dword ptr [edx + {offset:#x}]',
                pc + 6: 'cdq',
                pc + 7: 'mov ecx, 0xa',
                pc + 12: 'idiv ecx',
                pc + 14: f'mov dword ptr [ebp - {0x64 - 4 * i:#x}], {reg}',
            },
        )
    lookups = [tuple(hud_lookups(c, key, 992 + 4 * i)) for i, key in enumerate(KEYS)]
    found = set()
    for src, panel in sorted(sc.interfaces.items()):
        hits = [(j, node.findtext('id'), node) for j, node in enumerate(panel) if node.findtext('id') in KEYS]
        if not hits:
            continue
        require(tuple(k for _, k, _ in hits) == KEYS, f'digits {src}')
        found.add(src)
        load = f'{GAME_LOADS[src]:X}' if src in GAME_LOADS else ''
        for i, (child, key, node) in enumerate(hits):
            atlas, rects, target = digit_sources(node)
            require(atlas.removeprefix('./').lower() in sc.digests, atlas)
            off = 992 + 4 * i
            old = 972 + 4 * (i // 2)
            current = 0x693588 + 23 * i
            calls = tuple(f'{pc:X}' for pc in lookups[i])
            record(
                'score-widgets',
                src,
                child,
                key,
                load,
                off,
                *calls,
                old,
                old + 8,
                f'{current + 92:X}',
                f'{current:X}',
                atlas,
                len(rects),
                rects[0],
                rects[-1],
                target,
            )
            yield row(src, child, key, load or '–', off, *calls, atlas, target)
    require(GAME_LOADS.keys() <= found and len(found) == 5, 'score panel coverage')


def report(c, sc, rx, tx, record, check):
    verify_selection(c)
    verify_counters(c)
    routes, clients = score_fields(c, rx, tx, record)
    out = (
        [
            '# 從出手記號到主客隊比分',
            '',
            '[完整例子與限制](../court.md) · [球狀態](ball-states.md) · [場上訊息](peer.md) · [工具](../../tools/audit/scoring.py)',
            '',
            '## 四種訊息，四件不同的事',
            '',
            '`H` 是 Host，`L` 是遊戲邏輯層，`B` 是球，`P` 是場上紀錄，`C` 是角色。由 `peer.py` 重新建立收送索引，再逐欄核對 C 的實參、PE 的直接呼叫及各接收暫存槽。`b / i / f` 是三種 helper，各處理 1 / 4 / 4 B。只計有走到且成功的讀寫，不是網路總長。',
        ]
        + table('ID', '建構', '形狀', '接收層', '處理', 'PE 讀取點（依次）')
        + routes
    )
    out += [
        '',
        '各欄在 `score-fields.tsv` 按接收層展開；`ebpOff` 是讀端暫存的有號 byte 位移，不是訊息位移。欄序從 1 起，表示上述建構函式內的來源。',
    ] + table('ID', '欄序', '讀寫', '來源或用途')
    for n, (fn, shape, notes) in SCORE.items():
        for i, (kind, note) in enumerate(zip(shape, notes, strict=True), 1):
            out.append(row(n, i, kind, note))
    out += (
        [
            '',
            '## 到期不代表加分',
            '',
            '- `A47220` L839255–839267 將第一個 `AEAA00` 的回傳值（0 改 10000）放 H+104，寫在 **6602 第二欄**。Game `A3531D`、PlayGround `981326`、Practice `9A26DF` 都將第二欄存進 B+1376。第四欄的餘數來自另一次 `AEAA00 % 5`。',
            '- `4E6CBA` 的 6703 是 `4E6960` 通過 `5813C0` 後的分支（L208937、208975–208976），非每次 `ShootOut` 都有；不在 L208927 的 +1737 判斷內。`A47FA0` L839548–839577：若 `(H+264=0 且 H+192≤0)` 或 H+100 非零，清 `11B6081`，否則置 1。這不是比分。',
            '- `4859C3 / 962A85 / 969690 → 4E4270`。C+1738 非零時累加 C+1828，嚴格超過 C+1724 才進 L208040 以下；C+2024 非零另有提前返回。`4E43E5` 比 B+1360 和 B+1376。',
            '- 不等：`4E57BC` 經 `5813C0` 可將 6702 第二欄設 0。相等：`4E4E20` L208465–208471 可帶 B+1372，還要看 `5813C0`、B+1284 與 P 首值、C+1395 等條件。`4E59C6` 的球狀態 2 入列是共用路徑，不代表一定投失。',
            '',
            '## 第二欄不是全部的加分量',
            '',
            '下文 `b1…b4, i` 是 **6702**。`A37650` L832020–832030 的 b3 取 L+868 低位元組；b4 另取當下 `549CA0()` 指向的 +84、+60 兩值異或結果的低位元組。b3、b4 不是同一個量。',
            '',
            '`A1BDA0` L820795–820801、`A1ECE0` L822126–822131 先清 L+868。若 `549CA0()` 所指 +4 非零，寫 `439260(x)−x`；1007 用 a13，1016 這裡用常數 2。Practice `991450 / 992460` 對照點只見清零。`439260` L130273–130283 看的是完整 DWORD 異或碼，不能用稍後的 b4 反推出當時的值。',
        ]
        + table('當時的碼', '439260(x)', '差值', 'x=2 時差值', 'x=3 時差值')
        + [
            row('1', 'x+1', '1', 1, 1),
            row('2', '2x', 'x', 2, 3),
            row('3', 'x+2', '2', 2, 2),
            row('其他', 'x', '0', 0, 0),
            '',
            '### Host 實際寫入的地方',
            '',
            '1. `A481F0` L839635–839646：先清 H+136、132。`11B65C0 ≠ 2` 或 H+101 非零才進讀取分支；讀完將 `11B65C0` 設 2，清 H+128。',
            '2. L839663–839676：b2 非零、i 等於 H+104、`11B6084=1`，且 `11B6081` 非零、H+264=1、或（H+264=0 且 H+192>0）至少一項成立。以 b1 查 `57B2B0`；紀錄 +32 為 0 時 `A483B8` 累加到 H+208，為 1 時 `A483DF` 到 H+212。兩者加的都是零擴展後的 **b2+b3**。',
            '3. L839678–839698 同一通過分支可查另一筆紀錄、將 `11B6084` 設 5，呼叫 `A47360`、`A489A0`。它們不在隊號 0 或 1 的兩個加法小分支內。再往下 `Home: %d , Away: %d!!` 提供比分順序旁證。',
            '4. `A48538` 清 `11B6081`。L839712–839713 的 H+264=1 才測 `A59430`：任一分數達 H+268；若 info+4760=2 且 H+200=1 則門檻改 H+272。達標進 `A59150`，另有 `A47CA0` 的 6607 路徑；見 [6607 讀寫差異](peer-differences.md)。這不是主線 Result 7052。',
            '',
            '## 另有主 TCP 呼叫，不混入 6603',
            '',
            '沿同一組邏輯層虛表核對；重用 `wire.describe_write` 由 PE 的游標增量判讀。`7014 / 7070` 在上述寫端看 `info+4740` 是否為 0、16、128，練習版 `7014` 另有條件，`6028` 的 `info+4740` 要為 0 或 128。這些是可能送出的統計相關資料，不是 Host 加法的回覆。',
        ]
        + table('主線 ID', '函式', '送點', 'C 行', '欄寬', '本例')
        + list(primary(c))
    )
    out += (
        [
            '',
            '## 6603 經本機命令 1 到介面',
            '',
            '`A47360` L839313–839326 發八個 byte；主客總分只取各自低位元組。下表「寬度」是接收端重新整理給畫面的本機資料，非場上讀入寬度。按第一參數為 1 追 v40 的可達呼叫候選。',
        ]
        + table('接收', '畫面', '寬度', '本機 B', 'v40 call', 'v40', '到 69C910')
        + list(local_paths(c, clients))
    )
    out += (
        [
            '',
            '- Game / PlayGround `A35800` L831170–831228 的 `info+4740 & 0x10` 必須為 0。以第 4、6 欄**覆寫** L+752、756；前四個 DWORD 來自第 3…6 欄，後接隊號候選及第 2、7、8 欄。Practice `99FB30` L758795–758821 同樣存兩個總分，但此處給畫面只見前四個 DWORD，不套用 Game 的附加顯示。',
            '- `685F3C` 的畫面 +257、Practice 的 +1644 等會影響分支。`69C910` L416465–416485 循環兩次，每次取第二個 DWORD 當新值；依迴圈次序，不靠傳入的 0/1 排序。舊值在 UI+972、976，新值在 UI+980、984。置 +968 並清時間 +988。`69C9D5…69CA30` 接著還有 4、1、1、1 的複製，L416486–416496 才檢查額外顯示條件。表中 16 B 的那條建構路徑未證明提供這些尾欄。',
            '- `6903C7 / 93C85E → 693540` L411820–411927 將四個數各做 `/10` 與 `%10`。不同的位在約 0.24 秒的前半用舊位、後半用新位，配合 cos / sin；結束後用新位。十位是商，**沒有再取 `%10`**。`C407F0` L1077848–1077851 會看索引範圍。另有 Practice 初始化 `93ADE5 → 69F3D0`，十位反而取 `/10 %10`（L417763）。兩位圖集不是比分上限的證據。',
            '',
            '## 用控制項反查圖集',
            '',
            '`6894B0` L408250–408273 的 `info+4760=2` 臂載 fullcourt，另一臂載 ui_game.bml。「載入」只標這兩次 Game 呼叫，橫列保留全部同名定義。兩欄查找 VA 只表示相同 ID 和指標位移，不代表每列都會綁到。每個控制項核對 10 對 texture / rect；`score-widgets.tsv` 可用 source + child 連 `ui-textures.tsv` 的 ordinal。',
        ]
        + table(
            '來源',
            'DOM',
            'ID',
            '載入',
            'UI+',
            'Game 查找',
            'Practice 查找',
            '圖集',
            '目的矩形',
        )
        + list(widgets(c, sc, record))
    )
    publish('scoring.md', out, check)
