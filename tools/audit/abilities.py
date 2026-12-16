"""Tie the 12-row display to XML/text, two local layouts and narrowly defined player reads."""

import re
import struct
from collections import Counter, defaultdict
from typing import NamedTuple

from client import BASE, counts, instructions, publish, require, row, table
from dispatch import walk
from ui_calls import arguments, bound_lookup, literal, panel_at
from ui_registry import registry

PANEL = 'ui_lobby/ui_userinfo_ability.bml'
FULLCOURT = 'ui_game/ui_game_fullcourt.bml'
PRACTICE_EVENT = 'ui_game/ui_ingame_event.bml'
HUD = ('bar_stamina', 'bar_stamina_red', 'bar_str')
TABLES = {
    'abilities': 'index tag tutorialLine matchLine oldRow old newRow new widget itemCaseVA itemKey itemRow itemLabel A B C roomOff playerOff reads',
    'stat-widgets': 'index id field Cline callVA child type textures',
    'player-reads': 'array index playerOff function startLine saveVA baseVA ptrVA readVA instruction operand',
}
LINKS = '[判讀](../gameplay.md) · [能力值](abilities.md) · [技能位元](skill-flags.md) · [單人設定](npc.md) · [訓練與加成](bonuses.md)'


class Display(NamedTuple):
    total: int
    bars: tuple[int, int, int]
    digits: tuple[int, int]


def display(a, b, c):
    """Arguments *before* C4E920 / C407F0, not a gameplay cap or a model of accepted stats."""
    require(
        -32768 <= c <= 32767 and all(-(1 << 31) <= x < 1 << 31 for x in (a, b, a + b, b + c, a + c, a + b + c)),
        'display example outside signed range',
    )
    delta = b + c
    t = a + delta
    q = abs(t) // 10 * (-1 if t < 0 else 1)  # IDIV truncates toward zero, including a negative remainder.
    shift = 10 if delta > 0 else 20 if delta < 0 else 0
    return Display(t, (a if delta >= 0 else a + c, t, a + b), (q if q == 10 else q + shift, t - 10 * q + shift))


def stat_tags(c):
    readers = []
    for fn, root in ((0x6FE7A0, './root/'), (0x953790, './')):
        result = []
        pattern = re.compile(r'sub_47EF40\(\w+, \(OLECHAR \*\)L"' + re.escape(root) + r'stat_(\w+)"\)')
        for n in range(c.line[fn], c.stops[fn]):
            if m := pattern.search(c.lines[n]):
                result.append((m[1], n))
        readers.append(result)
    tags = [(t, i, j) for (t, i), (u, j) in zip(*readers, strict=True) if t == u]
    require(len(tags) == len(readers[0]) == 14 and len({t for t, _, _ in tags}) == 14, 'NPC stat paths')
    return tags


def item_keys(c):
    """Recover the small switch in the inventory option renderer (not the set-item message)."""
    instructions(
        c,
        {
            0x74DF06: 'cmp dword ptr [ecx + eax*4 + 0x9c], 0',
            0x74DF5D: 'mov eax, dword ptr [edx + ecx*4 + 0x6c]',
            0x74DF67: 'cmp dword ptr [ebp - 0x74c], 0x1f',
            0x74DF6E: 'ja 0x74e3d7',
            0x74DF7A: 'movzx edx, byte ptr [ecx + 0x74eda4]',
            0x74DF81: 'jmp dword ptr [edx*4 + 0x74ed68]',
        },
    )
    code = c.asm(0x74C330)
    pos = {va: i for i, (va, _, _) in enumerate(code)}
    arms = [c.u32(0x74ED68 + 4 * i) for i in range(15)]
    require(arms == sorted(set(arms)) and arms[-1] == 0x74E3D7, 'option case table')
    result = {}
    for value in range(32):
        i = c.pe[0x74EDA4 - BASE + value]
        if i == 14:
            continue
        start = arms[i]
        texts = [
            literal(c, arg)
            for _, op, arg in code[pos[start] : pos[arms[i + 1]]]
            if op == 'push' and literal(c, arg) is not None
        ]
        (key,) = texts
        result[value] = (start, key)
    require(
        set(result) == {*range(12), 30, 31} and result[30][1] == '' and result[31][1] == 'T_INFO_STAT_015',
        'inventory extra cases',
    )
    for value in range(12):
        key = result[value][1]
        require(
            key.startswith('T_INFO_DATA_')
            and f'case {value}:' in c.lines[493975 + 7 * value]
            and f'"{key}"' in c.lines[493978 + 7 * value],
            f'option label {value}',
        )
    return result


def panel_ids(tag):
    base = {'power': 'str', 'drivein': 'drive'}.get(tag, tag)
    return [
        f's_vartexture_stat_{base}_10',
        f's_vartexture_stat_{base}_1',
        f'bar_{base}',
        f'bar_add{base}',
        f'bar_minus{base}',
    ]


def widget_rows(c, sc, tags, record):
    xml = sc.interfaces[PANEL]
    code = c.asm(0x7801C0)
    lookup = [(i, va) for i, (va, op, arg) in enumerate(code) if (op, arg) == ('call', '0xc3b7f0')]
    require(len(lookup) == 60, 'PopAbility lookup count')
    digit_sets = set()
    rows = []
    for i, (tag, _, _) in enumerate(tags[:12]):
        calls = []
        children = []
        ids = panel_ids(tag)
        for j, name in enumerate(ids):
            field = 49 + 7 * i + j
            n = 515615 + i * 5 + j
            at, pc = lookup[5 * i + j]
            require(
                f'v4[{field}] = (void *)sub_C3B7F0((_DWORD **)v4, (size_t *)"{name}");' in c.lines[n],
                f'PopAbility C L{n}',
            )
            require(
                arguments(c, code, at, 1) == (name,)
                and code[at + 2][1] == 'mov'
                and re.fullmatch(rf'dword ptr \[e\w\w \+ {hex(4 * field)}\], eax', code[at + 2][2]),
                f'PopAbility PE {pc:X}',
            )
            ((child, node),) = ((k, x) for k, x in enumerate(xml) if x.findtext('id') == name)
            require(node.tag == ('spritevartexture' if j < 2 else 'progressbar'), f'{name}: widget')
            entries = list(node.iter('texture'))
            if j < 2:
                sources = tuple((t.tag, t.text) for t in node.find('source'))
                require([key for key, _ in sources] == ['texture', 'rect'] * 30, f'{name}: digit sheet')
                digit_sets.add(sources)
            record('stat-widgets', i, name, field, n, f'{pc:X}', child, node.tag, len(entries))
            children.append(str(child))
            calls.append(f'{pc:X}')
        rows.append(row(i, ids[2], f'{515615 + i * 5}–{515619 + i * 5}', ', '.join(calls), ', '.join(children)))
    require(len(digit_sets) == 1, 'different numeral sheets')
    return rows


class Read(NamedTuple):
    offset: int
    fn: int
    save: int
    base: int
    ptr: int
    pc: int
    op: str
    args: str


def scan_reads(fn, code):
    """Require a saved ECX and three adjacent instructions. Don't guess aliases or vtable receivers."""
    save = next(
        (
            (va, args.split(',')[0])
            for va, op, args in code[:24]
            if op == 'mov' and re.fullmatch(r'dword ptr \[ebp - \w+\], ecx', args)
        ),
        None,
    )
    if not save:
        return
    saved, local = save
    for j in range(1, len(code) - 1):
        ptr, op, args = code[j]
        if op != 'mov' or '0x4e8]' not in args:
            continue
        m = re.fullmatch(r'(e\w\w), dword ptr \[(e\w\w) \+ 0x4e8\]', args)
        base, get, src = code[j - 1]
        if not m or base <= saved or (get, src) != ('mov', f'{m[2]}, {local}'):
            continue
        pc, op, args = code[j + 1]
        if not (load := re.fullmatch(rf'(?:e\w\w, )?(dword|byte) ptr \[{m[1]} \+ (0x[\da-f]+)\]', args)):
            continue
        off = int(load[2], 0)
        if off in range(52, 108, 4):
            if load[1] != 'dword' or op not in ('fild', 'fidiv', 'fiadd', 'mov'):
                continue
        elif 672 <= off < 820:
            if load[1] != 'byte' or op != 'movzx':
                continue
        else:
            continue
        yield Read(off, fn, saved, base, ptr, pc, op, args)


def player_reads(c, record):
    reads = defaultdict(list)
    for fn in c.fns:
        if not 0x4842E0 <= fn < 0x549960:
            continue
        code = c.asm(fn)
        matches = list(scan_reads(fn, code))
        if not matches:
            continue
        save = matches[0].save
        local = next(args.split(',')[0] for va, _, args in code if va == save)
        require(
            sum(op == 'mov' and args.startswith(local + ',') for _, op, args in code) == 1,
            f'ECX local reused {fn:X}',
        )
        for r in matches:
            off = r.offset
            group, index = (
                ('stat', (off - 52) // 4) if off < 672 else ('S', off - 672) if off < 736 else ('F', off - 736)
            )
            reads[off].append(r)
            record(
                'player-reads',
                group,
                index,
                off,
                f'{fn:X}',
                c.line[fn],
                f'{r.save:X}',
                f'{r.base:X}',
                f'{r.ptr:X}',
                f'{r.pc:X}',
                r.op,
                r.args,
            )
    return reads


def verify(c):
    instructions(
        c,
        {
            # Two 6110 readers, one extra prefix dword in Common.
            0x5ED3C5: 'call 0x5f4120',
            0xA29542: 'call 0xa2a7f0',
            0x5F4148: 'add ecx, 0xfd8',
            0x5F417E: 'add ecx, 0xb4',
            0xA2A818: 'add ecx, 0xfd8',
            0x78028E: 'call 0x5e73c0',
            0x7807C5: 'call 0x7807e0',
            0x6DEA08: 'call 0x7807e0',
            0x750C28: 'call 0x7807e0',
            0x858335: 'call 0x780e90',
            0x780808: 'add ecx, 0xfd8',
            0x780EB8: 'add ecx, 0xfd8',
            0x780823: 'cmp dword ptr [ebp - 8], 0xc',
            0x780ED3: 'cmp dword ptr [ebp - 8], 0xc',
            0x780833: 'movsx edx, word ptr [ecx + eax*2 + 0x98]',
            0x780EE3: 'movsx edx, word ptr [ecx + eax*2 + 0x98]',
            0x780B55: 'cmp eax, 0xa',
            0x78122E: 'cmp eax, 0xa',
            0xC4E92A: 'fcomp qword ptr [0x107ddb0]',
            0xC4E945: 'fcomp qword ptr [0x111e340]',
            0xC4E95A: 'fdiv qword ptr [0x107ddb0]',
            0xC4E963: 'fstp dword ptr [eax + 0xac]',
            0xC40810: 'call 0xc409f0',
            # Room, player, actor and the separate stamina block.
            0x816E7A: 'cmp dword ptr [ebp - 0xc8], 0xe',
            0x816E95: 'lea ecx, [eax + edx*4 + 0x34]',
            0x816ED7: 'mov ecx, dword ptr [esi + ecx*4 + 0x34]',
            0x816EDB: 'mov dword ptr [eax + edx*4 + 0x28], ecx',
            0xA12B35: 'cmp dword ptr [ebp - 0x8304], 0xe',
            0xA12B53: 'mov eax, dword ptr [esi + eax*4 + 0x34]',
            0xA12B57: 'mov dword ptr [edx + ecx*4 + 0x34], eax',
            0xA2AA01: 'cmp dword ptr [ebp - 0x2038], 0xe',
            0xA2AA18: 'lea ecx, [eax + edx*4 + 0x34]',
            0x57944E: 'call 0x579810',
            0x57947B: 'mov dword ptr [ecx + 0x28], edx',
            0x579856: 'mov dword ptr [eax], 0x1082624',
            0x5798D3: 'call 0x47d7c0',
            0x579998: 'mov dword ptr [edx + 0x4e8], eax',
            0xA12C39: 'mov ecx, dword ptr [eax + 0x29c]',
            0xA12C46: 'fild dword ptr [edx + 0x64]',
            0xA12C60: 'add ecx, 0x508',
            0xA12C66: 'call 0x47d960',
            0xA12C71: 'fild dword ptr [eax + 0x68]',
            0xA12C87: 'call 0x47daa0',
            0xA12CA5: 'call 0x47da60',
            0x47D978: 'fstp dword ptr [eax + 0x24]',
            0x47D98A: 'fstp dword ptr [ecx + 0x28]',
            0x47D996: 'mov dword ptr [eax + 0x40], ecx',
            0x47D9A2: 'fstp dword ptr [edx + 0x34]',
            0x47DA6D: 'call 0x53f3e0',
            0x53F3EA: 'mov eax, dword ptr [eax + 0x594]',
            0x47DAAA: 'fmul qword ptr [0x107dda8]',
            0x47DAB3: 'fstp dword ptr [eax + 0x30]',
            0x484D59: 'call 0x47dc00',
            0x47DC8C: 'movzx eax, byte ptr [edx + 0x38]',
            0x47DCA0: 'fsubr dword ptr [edx + 0x24]',
            0x47DCAC: 'fmul qword ptr [0x107ddb8]',
            0x47DCB5: 'fsubr dword ptr [ecx + 0x28]',
            0x47DD03: 'fcomp qword ptr [0x111e330]',
            0x47DD19: 'fadd dword ptr [eax + 0x30]',
            0x47DD48: 'fstp dword ptr [eax + 0x50]',
            # One non-adjacent expression and one x87 result missing in the C listing.
            0x4DFFB0: 'mov eax, dword ptr [eax + 0x34]',
            0x4DFFB3: 'add eax, dword ptr [edx + 0x44]',
            0x4DFFC2: 'fmul qword ptr [0x107ee20]',
            0x4DFFC8: 'fmul qword ptr [0x107ee18]',
            0x4DFFCE: 'fadd qword ptr [0x107ee10]',
            0x4DFFF3: 'call 0x47dd60',
            0x4DFFF8: 'fadd qword ptr [ebp - 0x3b8]',
            0x53A574: 'call 0x477f30',
            0x53A57B: 'fstp dword ptr [ebp - 8]',
            0x53A581: 'call 0x487d10',
            0x487D45: 'call 0xb33bf0',
            0xB33BFC: 'call 0xfe0dc0',
            0x4C8ECB: 'call 0x53a560',
            0x4C8ED0: 'fstp dword ptr [ebp - 0x10]',
            0x4C8EDC: 'fild dword ptr [ecx + 0x50]',
            0x4C8EDF: 'fmul qword ptr [0x107ebf0]',
            0x4C8EEB: 'fld dword ptr [ebp - 0x14]',
            0x4C8EEE: 'fcompp',
            0x4C8EF2: 'test ah, 0x41',
            0x4C8EF5: 'jne 0x4c8f07',
            0x4C8EF7: 'push 1',
            0x4C8EF9: 'push 4',
            0x4C8EFB: 'push 0x17',
            0x4C8F07: 'push 0',
            0x4C8F00: 'call 0x4e1910',
            0x4C8F10: 'call 0x4e1910',
            0x4E1A5C: 'mov eax, dword ptr [edx + 0x68]',
        },
    )
    for addr, value in [
        (0x107DDB0, 100),
        (0x111E340, 0),
        (0x107DDA8, 0.10000000149011612),
        (0x107DDB8, 0.20000000298023224),
        (0x111E330, 1),
        (0x107EE20, 0.33000001311302185),
        (0x107EE18, 0.02199999988079071),
        (0x107EE10, 2.4749999046325684),
        (0x107EBF0, 0.03),
    ]:
        require(struct.unpack_from('<d', c.pe, addr - BASE) == (value,), f'constant {addr:X}')
    for start in (0x5F41DE, 0xA2A88D):
        for i, (n, width, dst) in enumerate([(12, 4, 40), (14, 4, 96), (14, 2, 152)]):
            pc = start + i * 0x3C
            instructions(
                c,
                {
                    pc: f'cmp dword ptr [ebp - 8], {n:#x}',
                    pc + 6: f'push {width}',
                    pc + 18: f'lea ecx, [eax + edx*{width} + {dst:#x}]',
                },
            )


def hud_bar(xml, key):
    """Match the progress bar's fill, not its zero-size background or another panel's ID."""
    hits = [(i, node) for i, node in enumerate(xml) if node.findtext('id') == key]
    require(len(hits) == 1, f'HUD ID {key}')
    i, node = hits[0]
    src = node.findtext('source/bar/rect')
    dst = node.findtext('target/bar/rect')
    require(
        node.tag == 'progressbar'
        and node.findtext('type') == 'horizontal'
        and node.findtext('source/bar/texture') == './ui_game/game_05.png'
        and src
        and dst,
        f'HUD bar {key}',
    )
    return i, src, dst


def verify_hud(c):
    """Check command 29 in the character and UI vtables, independently of PopAbility."""
    instructions(
        c,
        {
            0x483DCD: 'mov edx, dword ptr [eax + 0x260]',
            0x483DD8: 'mov dword ptr [ecx + 0x580], eax',
            0x483EDD: 'mov edx, dword ptr [eax + 0x260]',
            0x483EE8: 'mov dword ptr [ecx + 0x580], eax',
            0x968ADD: 'mov edx, dword ptr [eax + 0x260]',
            0x968AE8: 'mov dword ptr [ecx + 0x580], eax',
            0x48616E: 'mov edx, dword ptr [ecx + 0x1298]',
            0x48617A: 'cmp dword ptr [ebp - 0xd0], 2',
            0x4861CF: 'call 0x4842e0',
            0x969E9C: 'call 0x4842e0',
            0x484A1A: 'call 0x5813c0',
            0x484D61: 'cmp dword ptr [ebp - 4], 1',
            0x484D67: 'cmp dword ptr [ebp - 4], 2',
            0x484D6B: 'jne 0x484ea7',
            0x484D77: 'mov edx, dword ptr [ecx + 0x580]',
            0x484D8F: 'call 0x47dbc0',
            0x484DA6: 'call 0x47db90',
            0x47DB9C: 'fld dword ptr [eax + 0x28]',
            0x47DB9F: 'fdiv qword ptr [0x111e370]',
            0x47DBA5: 'fmul qword ptr [0x107ddb0]',
            0x47DBCC: 'fld dword ptr [eax + 0x24]',
            0x47DBE3: 'fdiv qword ptr [0x111e370]',
            0x47DBE9: 'fmul qword ptr [0x107ddb0]',
            0x484DB8: 'fld dword ptr [ebp - 0x408c]',
            0x484DBE: 'fcomp qword ptr [0x111e330]',
            0x484DC6: 'test ah, 0x41',
            0x484DC9: 'jne 0x484df1',
            0x484DD1: 'mov cl, byte ptr [eax + 0x550]',
            0x484DE6: 'jne 0x484df1',
            0x484DE8: 'mov byte ptr [ebp - 0x6091], 1',
            0x484DF1: 'mov byte ptr [ebp - 0x6091], 0',
            0x484E04: 'push 4',
            0x484E2B: 'push 4',
            0x484E52: 'push 1',
            0x484E8F: 'push 0x1d',
            0x484E9F: 'mov eax, dword ptr [edx + 0xa0]',
            0x484EA5: 'call eax',
            0x685F3C: 'movzx ecx, byte ptr [eax + 0x101]',
            0x685F45: 'je 0x68619c',
            0x686197: 'jmp 0x686838',
            0x689585: 'mov edx, dword ptr [ecx + 0x1298]',
            0x68958E: 'cmp dword ptr [ebp - 0x40], 2',
            0x68963A: 'call 0x5e73c0',
            0x689B85: 'cmp dword ptr [ebp - 0x40], 2',
            0x937D0C: 'cmp dword ptr [eax + 0x66c], 0',
            0x937D13: 'je 0x93804b',
            0x937D1C: 'cmp dword ptr [ecx + 0x66c], 0x80',
            0x937D26: 'je 0x93804b',
            0x938074: 'movzx eax, byte ptr [edx + 0x938764]',
            0x93807B: 'jmp dword ptr [eax*4 + 0x938684]',
            0x93882E: 'add ecx, 0x1278',
            0x938834: 'mov dword ptr [ebp - 0x18], ecx',
            0x938862: 'mov ecx, dword ptr [eax + 0x1298]',
            0x938868: 'mov dword ptr [ebp - 0x1c], ecx',
            0x93886E: 'cmp dword ptr [edx + 0xc], 0x80',
            0x938875: 'je 0x93901e',
            0x939021: 'cmp dword ptr [eax + 0xc], 0x80',
            0x939028: 'jne 0x93b135',
            0x9392B7: 'cmp dword ptr [ebp - 0x1c], 2',
            0x9392BB: 'jne 0x9394de',
            0x69706D: 'push 4',
            0x697088: 'push 4',
            0x6970A3: 'push 1',
            0x6970C1: 'cmp dword ptr [ecx + 0x4cc], 0',
            0x6970D1: 'cmp dword ptr [edx + 0x4d0], 0',
            0x6970E1: 'cmp dword ptr [eax + 0x4d4], 0',
            **dict.fromkeys([0x6970C8, 0x6970D8, 0x6970E8], 'je 0x6971a3'),
            0x6970EF: 'fld dword ptr [ebp - 0xc]',
            0x697104: 'fld dword ptr [ebp - 0xc]',
            0x697119: 'fld dword ptr [ebp - 0x10]',
            0x69712D: 'movzx ecx, byte ptr [ebp - 5]',
            0x697133: 'je 0x69716d',
            0x697135: 'push 0',
            0x697150: 'push 1',
            0x69716D: 'push 1',
            0x697188: 'push 0',
            **dict.fromkeys([0x69714B, 0x697166, 0x697183, 0x69719E], 'mov eax, dword ptr [edx + 0x24]'),
            0xC3CBAD: 'mov dword ptr [eax + 0x44], ecx',
            0xC4E454: 'mov ecx, dword ptr [eax + 0x44]',
            0xC4E45E: 'je 0xc4e488',
            0xC4E483: 'call 0xc50ac0',
            **dict.fromkeys([0x484E14, 0x484E3B, 0x484E62, 0x697077, 0x697092, 0x6970AD], 'call 0xfe0cc4'),
        },
    )
    require(struct.unpack_from('<d', c.pe, 0x111E370 - BASE) == (10.0,), 'stamina divisor')
    require(c.u32(0x686840 + 4 * c.pe[0x68689C + 29 - BASE]) == 0x686197, 'Game +257 skips 29')
    require(c.u32(0x10C13F4 + 36) == 0xC3CBA0 and c.u32(0x10C13F4 + 44) == 0xC4E440, 'progressbar slots')
    require(c.u32(0x938684 + 4 * c.pe[0x938764 + 29 - BASE]) == 0x9382AE, 'practice 29 remap')
    require(panel_at(c, 0x6894B0, 0x68963A) == FULLCOURT, 'Game fullcourt load')
    for pc in (0x939100, 0x939206):
        require(panel_at(c, 0x9387C0, pc) == PRACTICE_EVENT, 'GamePractice event load')
    screens = registry(c)
    for vt, init, update, picker, n, fn, setup, call in [
        (0x1082624, 0x483E70, 0x484EC0, 0x541740, 5, 0x685F30, 0x6894B0, 0x6864E3),
        (0x10ACCD4, 0x968A70, 0x968BD0, 0x978A00, 52, 0x937D00, 0x9387C0, 0x9382BA),
    ]:
        require(
            [c.u32(vt + off) for off in (236, 240, 248, 608)] == [init, 0x483DB0, update, picker]
            and [c.u32(screens[n].vt + off) for off in (160, 164)] == [fn, setup],
            f'stamina receiver {n}',
        )
        instructions(
            c,
            {
                picker + 0x0C: 'mov ecx, dword ptr [eax + 0x57c]',
                picker + 0x1F: 'mov eax, dword ptr [edx + 0x2c]',
                picker + 0x27: 'push 5' if n == 5 else 'push 0x34',
                picker + 0x31: 'mov eax, dword ptr [edx + 0x2c]',
            },
        )
        calls, _ = walk(c, fn, 1 << 29)
        require(calls.get((call, 0x697050, 1)) == 1 << 29, f'command 29 in {fn:X}')


def hud_lookups(c, key, off):
    """Check both v41 ID lookups and their destination at a shared byte offset."""
    for fn in (0x6894B0, 0x9387C0):
        yield bound_lookup(c, fn, key, off)


def hud_report(c, sc):
    verify_hud(c)
    xml = sc.interfaces[FULLCOURT]
    keys = {name: {node.findtext('id') for node in panel} for name, panel in sc.interfaces.items()}
    matches = [name for name, ids in keys.items() if ids.issuperset(HUD)]
    require(matches == [FULLCOURT] and keys[PRACTICE_EVENT].isdisjoint(HUD), 'HUD definition scope')
    out = [
        '',
        '## 場上 UI：本機命令 29',
        '',
        '`4842E0` 的一條分支以 4、4、1 傳到虛表 `+160`。Game / GamePractice 命令 29 的候選分別在 `6864E3` / `9382BA` 進 `697050`；後者讀兩個 float 和一個 byte，三個元件都不是空指標才更新。',
        '畫面鍵自 `角色+1408` 回追到 `541740` / `978A00` 的 5 / 52。按 `B1D780` 的 map 鍵比對 `59B7B0` 的工廠編號及 108 個建構點的虛表寫入。這是靜態對照，未驗證初始化和更新時機。',
        '下表以 Game 的 `ui_game/ui_game_fullcourt.bml` 核對，不假定練習模式載同一份。三列各取 `source/bar`，貼圖為 `./ui_game/game_05.png`。`bar_str` 與上面能力面板的衝撞力條同名，但這裡的輸入是第二個 float。',
    ] + table('ID', 'DOM', 'UI+', 'Game 查找', '練習查找', '輸入', '設定 VA', '來源矩形', '目的矩形')
    for i, (key, reg) in enumerate(zip(HUD, ('ecx', 'edx', 'eax'), strict=True)):
        off = 1228 + 4 * i
        pc = 0x6970FE + 21 * i
        instructions(c, {pc - 6: f'mov ecx, dword ptr [{reg} + {off:#x}]', pc: 'call 0xc4e920'})
        lookups = [f'{pc:X}' for pc in hud_lookups(c, key, off)]
        child, source, dest = hud_bar(xml, key)
        out.append(row(key, child, off, *lookups, 1 if i < 2 else 2, f'{pc:X}', source, dest))
    out += [
        '',
        f'在 {len(keys):,} 份 `interface` 中，只有上述檔案同時列出這三個 ID。`69712D` 按 byte 切換前兩者：非零開一般、關紅條，零則相反。',
        f'練習 `9387C0` 在 `info+4740 == 128` 的分支載入 `{PRACTICE_EVENT}`（`939100` 或 `939206`），`info+4760 == 2` 才查三個 ID。該定義一個都沒有；僅憑這次載入無法證實同一容器還有哪些元件。',
    ]
    return out


def report(c, sc, tags, reads, record, check):
    verify(c)
    widgets = widget_rows(c, sc, tags, record)
    keys = item_keys(c)
    for prefix, count in [('T_INFO_STAT_', 31), ('T_INFO_STAT_NEW_', 12)]:
        found = {key for key in sc.strings if re.fullmatch(prefix + r'\d+', key)}
        require(found == {f'{prefix}{i + 1:03}' for i in range(count)}, f'{prefix} label range')
    rows = []
    for i, (tag, tutorial, match) in enumerate(tags):
        ((old_n, old),) = sc.strings[f'T_INFO_STAT_{i + 1:03}']
        off = 52 + 4 * i
        if i < 12:
            ((new_n, new),) = sc.strings[f'T_INFO_STAT_NEW_{i + 1:03}']
            case, key = keys[i]
            ((item_n, item),) = sc.strings[key]
            va = f'{case:X}'
            widget = panel_ids(tag)[2]
            base = 40 + 4 * i
        else:
            new_n = item_n = base = None
            new = va = key = item = widget = ''
        offsets = (base, 96 + 4 * i, 152 + 2 * i)
        record(
            'abilities',
            i,
            tag,
            tutorial,
            match,
            old_n,
            old,
            new_n,
            new,
            widget,
            va,
            key,
            item_n,
            item,
            *offsets,
            off,
            off,
            len(reads[off]),
        )
        rows.append(
            row(
                i,
                tag,
                old,
                new or '–',
                widget or '–',
                f'{key[-3:]} {item}' if key else '–',
                ' / '.join(str(x) if x is not None else '–' for x in offsets),
                off,
                len(reads[off]),
            )
        )
    out = (
        [
            '# 能力值：欄位、顯示與讀取證據',
            '',
            LINKS,
            '',
            '按[兩個 NPC 讀取點及其寫入位置](npc.md)排列 `stat_`，對照 `T_INFO_STAT_` 前 14 鍵（共 31）、`T_INFO_STAT_NEW_` 全 12 鍵與 `74C330` 的 `T_INFO_DATA_` 訊息。不同訊息的編號不是全域列舉。',
            'A/B/C 以 `U = info+4056` 為基準，只列兩個 `6110` 迴圈**會寫**的位置。R／P 為名單與場上紀錄，兩者數值區偏移相同。下表讀點只計下述三指令形狀。',
        ]
        + table('i', 'stat_', '舊', 'NEW', '基條', '物品鍵尾與格式', 'U+ A/B/C', 'R+、P+', '讀點')
        + rows
    )
    out += (
        [
            '',
            '## PopAbility 逐項核對',
            '',
            '順序是十位、個位、基條、add、minus。`7801C0` 各自查 ID 並寫 DWORD 槽 `49+7i` 起連續五格。逐一核對 C、PE 參數與存入偏移、`ui_lobby/ui_userinfo_ability.bml` 直屬節點索引（從 0），而非固定切 XML。',
            '24 個數字元件各有完全相同的 30 對 texture/rect；共用 `ui_createchar/character_chargedinfo02.png`。數量不代表每格畫出的數字或顏色。',
        ]
        + table('i', '基條', 'C 行', '查找 VA', 'DOM 索引')
        + widgets
    )
    out += [
        '',
        '### 條與數字的輸入例',
        '',
        '自訂輸入，不是擷取值。條欄列 `C4E920` 之前的引數；實際會限制在 0…100 再除 100。數字為 `C407F0` 收到的索引，可能不在素材範圍，不推斷畫面。',
    ] + table('A', 'B', 'C', '合計', '基條', 'add', 'minus', '十位', '個位')
    for a, b, d in [(50, 0, 0), (50, 2, -2), (50, 5, -3), (50, 3, -5), (98, 4, -2), (3, 1, -9), (95, 18, 0)]:
        v = display(a, b, d)
        out.append(row(a, b, d, v.total, *v.bars, *v.digits))
    out += hud_report(c, sc)
    out += [
        '',
        '## 場上局部讀點',
        '',
        '只取 `4842E0 ≤ 函式界線 < 549960`，從前 24 條指令首個 ECX→EBP 負偏移暫存槽（僅一次 mov 寫入），尋找**相鄰**三條：取此槽、取 `+1256`、讀固定偏移。是靜態形狀，不檢查每條路徑的可達性、所有別名或 receiver 型別；不將一個函式或讀點等同一次使用。',
        '例外如 `4DFF9E…4DFFB3` 同時使用兩個基址、`A12C46/71` 直接從 P 取體力與恢復，均不在簡單讀點內。零不是沒有用途。詳表見 `player-reads.tsv`。',
    ] + table('區域', '不同偏移', '函式', '讀點', '操作')
    for name, span in [('數值', range(52, 108, 4)), ('S 旗標', range(672, 736)), ('F 旗標', range(736, 820))]:
        hits = [r for off in span for r in reads[off]]
        out.append(
            row(
                name,
                len({r.offset for r in hits}),
                len({r.fn for r in hits}),
                len(hits),
                counts(Counter(r.op for r in hits)),
            )
        )
    publish('abilities.md', out, check)
