"""Result: v40 delivery vs queue, v41 panel choices, v50 clock and v10 button order."""

from collections import Counter, defaultdict

import result_records
import result_values
import ui_assets
import wire
from client import instructions, publish, require, row, single, table
from clocks import number
from ui_calls import bound_lookup, literal, literal_lookups, panel_at

TABLES = {
    **result_records.TABLES,
    **result_values.TABLES,
    'result-widgets': 'source child id tag loads lookupVAs uiOffset textures targetRects firstTexture firstRect firstTarget zeroSizeTargets',
}
BEGIN = 0x7F1EB0
EX = 0x8021A0
HALF = 'ui_game/ui_halftime.bml'
FULL = 'ui_result/ui_result_fullcourt.bml'
BASE = 'ui_result/ui_result.bml'
TWO = 'ui_result/ui_resultex.bml'
FAME = result_values.FAME
COUNT = 'ui_result/ui_resultex_fame_count.bml'
PANELS = {
    HALF: (37, (0x7F2211, 0x802495)),
    FULL: (57, (0x7F25B5,)),
    BASE: (42, (0x7F2D87,)),
    TWO: (42, (0x802DA1,)),
    FAME: (52, (0x8028C9,)),
    COUNT: (4, (0x802977,)),
}


def panels(marker, variant, court, tag, fame):
    """v41 only. v50 checks court again even on the Ex side."""
    if marker == variant == 1:
        if tag == 0:
            return (HALF,)
        return (FAME, COUNT) if fame else (TWO,)
    if court != 2:
        return (BASE,)
    return (FULL,) if tag else (HALF,)


def wait_step(old, delta):
    """692FF0 while the wait flag is set. True means a request, not a successful push."""
    if single(single(old) / 7) < 1:
        return single(single(old) + single(delta)), False
    return 0.0, True


def score_tiles(value, half):
    """Result has two different score layouts; None means that slot is not set by this call."""
    tens, units = divmod(abs(value) % 100, 10)
    if half:
        return tens, units
    return (None, tens + 1, units + 1) if tens else (units + 1, None, None)


def countdown(limit, elapsed, *, latched=False, restricted=False, has_control=True):
    """Ordinary positive display range of the Ex timer; FE0CF0 truncating conversion arm."""
    elapsed, limit = single(elapsed), single(limit)
    left = int(limit - abs(elapsed))
    require(0 <= left < 99, 'countdown display example')
    tens, units = divmod(left + 1, 10)
    tiles = (tens + 1 if tens else 0, units + 1) if has_control else None
    enable = has_control and not restricted and not latched and left < 6
    timeout = elapsed > limit and not latched
    return tiles, enable, timeout


def transition(c):
    vt = c.vt['CInterfaceLayer_Result']
    require(
        vt == 0x109E324
        and [c.u32(vt + n * 4) for n in (10, 13, 40, 41, 50)]
        == [0x7F7B80, 0x7F7AC0, 0x7FE1C0, BEGIN, 0x7F9A60],
        'Result slots',
    )
    require(
        c.xrefs({0x692FF0})[0x692FF0] == [0x69033F, 0x9330A7, 0x93C7F7] and c.u32(0x596F88) == 0x596A10,
        'Result queue',
    )
    require(number(c, 0x107E6E8) == 7 and number(c, 0x111E330) == 1, 'Result wait')
    instructions(
        c,
        {
            0x69F22A: 'mov byte ptr [ecx + 0x110], 1',
            0x69F234: 'mov byte ptr [edx + 0x111], 0',
            0x69F240: 'fstp dword ptr [eax + 0x114]',
            0x69F26C: 'call 0x8033b0',
            0x69F313: 'mov dx, word ptr [ecx + 0x4ea]',
            0x69F324: 'jne 0x69f353',
            0x69F32A: 'push 1',
            0x69F32F: 'call 0x596190',
            0x69F337: 'mov byte ptr [edx + 0x110], 0',
            0x69F341: 'mov byte ptr [eax + 0x111], 1',
            0x69F34D: 'fstp dword ptr [ecx + 0x114]',
            0x9424FB: 'fldz',
            0x9424FD: 'fstp dword ptr [ecx + 0x114]',
            0x942506: 'mov byte ptr [edx + 0x110], 1',
            0x942510: 'mov byte ptr [eax + 0x111], 0',
            0x69033F: 'call 0x692ff0',
            0x9330A7: 'call 0x692ff0',
            0x93C7F7: 'call 0x692ff0',
            0x692FFC: 'movzx ecx, byte ptr [eax + 0x110]',
            0x69300F: 'fld dword ptr [edx + 0x114]',
            0x693015: 'fdiv qword ptr [0x107e6e8]',
            0x69301B: 'fstp dword ptr [ebp - 4]',
            0x693021: 'fcomp qword ptr [0x111e330]',
            0x693029: 'test ah, 1',
            0x69302C: 'jne 0x6930cc',
            0x69308B: 'push 0xd',
            0x6930A1: 'push 1',
            0x6930A6: 'call 0x596190',
            0x6930AE: 'mov byte ptr [edx + 0x110], 0',
            0x6930B8: 'mov byte ptr [eax + 0x111], 1',
            0x6930C4: 'fstp dword ptr [ecx + 0x114]',
            0x6930D5: 'fadd dword ptr [ebp + 8]',
            0x596199: 'push 0xc',
            0x5961BB: 'mov dword ptr [ecx + 4], edx',
            0x5961C4: 'mov dword ptr [eax + 8], ecx',
            0x5961E5: 'cmp dword ptr [edx + 0xbc], 8',
            0x5961EC: 'jge 0x596219',
            0x5961FD: 'mov dword ptr [edx + ecx*4 + 0x9c], eax',
            0x596A09: 'jmp dword ptr [ecx*4 + 0x596f88]',
            0x596A13: 'cmp dword ptr [edx + 0xe0], 8',
            0x596A1A: 'jge 0x596b59',
            0x596B20: 'cmp dword ptr [eax + 0x3c], 0',
            0x596B24: 'je 0x596b57',
            0x596B4F: 'mov eax, dword ptr [edx + 0xa4]',
            0x596B55: 'call eax',
        },
    )


def verify_panels(c):
    instructions(
        c,
        {
            0x7F1EE9: 'cmp dword ptr [eax + 0x630], 1',
            0x7F1EF0: 'jne 0x7f1f0f',
            0x7F1EF2: 'cmp dword ptr [0x11b6890], 1',
            0x7F1EF9: 'jne 0x7f1f0f',
            0x7F1F05: 'call 0x8021a0',
            0x7F2141: 'mov ecx, dword ptr [eax + 0x1298]',
            0x7F214D: 'cmp dword ptr [ebp - 0x218], 2',
            0x7F2154: 'jne 0x7f2cc8',
            0x7F2160: 'movsx eax, word ptr [edx + 0x4ea]',
            0x7F2169: 'jne 0x7f2503',
            0x8023DC: 'movsx ecx, word ptr [eax + 0x4ea]',
            0x8023E5: 'jne 0x802789',
            0x8027AE: 'push 0x4f',
            0x8027DC: 'push 1',
            0x8027E1: 'call 0x596190',
            0x80281A: 'cmp dword ptr [0x11b6a90], 0',
            0x802821: 'je 0x802cff',
            0x802EC0: 'call 0x8033d0',
            0x802ECB: 'call 0x803fe0',
            0x7F5943: 'add eax, 0x4a8',
            0x7F597A: 'add ecx, 0x4c9',
            0x7F7B23: 'call 0x803720',
            0x7F7B30: 'call 0x803890',
            0x7F7B35: 'push 0',
            0x7F7B3A: 'call 0x804570',
            0x7F7B41: 'push 0x109ea5c',
            0x7F7B65: 'call 0xc47e10',
            0x7F7B70: 'push edx',
            0x7F7B74: 'call 0x804570',
            0x8038D6: 'cmp dword ptr [ebp - 0x4c], 6',
            0x8038DC: 'push 0x111c4bc',
            0x8038E4: 'imul edx, edx, 6',
            0x8038E7: 'add edx, 5',
            0x8038EE: 'call 0xc41f80',
            0x80392F: 'cmp dword ptr [ebp - 0x50], 6',
            0x803935: 'push 0x111c4bc',
            0x80393D: 'imul edx, edx, 6',
            0x803940: 'add edx, 5',
            0x803947: 'call 0xc41f80',
        },
    )
    for pc, arg in ((0x7F2225, 1), (0x7F25C9, 0), (0x8024A9, 1), (0x802EB5, 0)):
        instructions(c, {pc - 8: f'push {arg}', pc: 'call 0x7f5910'})
    expected = {p for _, pcs in PANELS.values() for p in pcs}
    require(
        expected == {pc for fn in (BEGIN, EX) for pc, op, s in c.asm(fn) if (op, s) == ('call', '0x5e73c0')},
        'Result panel calls',
    )
    for src, (_, pcs) in PANELS.items():
        for pc in pcs:
            require(panel_at(c, c.fn_at(pc), pc) == src, src)


# Subset used below. Compare actual DOM nodes, not the spelling of a widget's prefix.
# Each key's tuple is (texture nodes, target rectangles, number of panel definitions).
SHAPES = {
    'vartexgroup_score': (10, 4, 1),
    'vartexture_timeoff1': (10, 1, 1),
    'vartexture_timeoff2': (10, 1, 1),
    'sprite_hometeam_win': (1, 1, 1),
    'sprite_awayteam_win': (1, 1, 1),
    'vartexture_winlose': (2, 1, 2),
    'vartexture_hometeam_score': (11, 3, 1),
    'vartexture_awayteam_score': (11, 3, 1),
    'vartexture_myteam_winlose': (2, 1, 1),
    'vartexture_home_winlose': (2, 1, 2),
    'vartexture_away_winlose': (2, 1, 2),
    'textgroup_hometeam_record': (0, 30, 4),
    'textgroup_awayteam_record': (0, 30, 4),
    'vartexture_hometeam_rank_record': (22, 5, 1),
    'vartexture_awayteam_rank_record': (22, 5, 1),
    'vartexgroup_record': (12, 10, 2),
    'vartexture_rank': (7, 1, 2),
    'vartexgroup_point': (12, 6, 2),
    'vartexgroup_exp': (12, 6, 2),
    'text_exp': (0, 1, 4),
    'text_fame': (0, 1, 1),
    'progressbar_exp': (2, 2, 3),
    'progressbar_exp0': (2, 2, 1),
    'progressbar_exp1': (2, 2, 1),
    'progressbar_fame': (2, 2, 1),
    'vartexgroup_record_acquisition': (1, 24, 1),
    'textgroup_totalrecord': (0, 3, 1),
    'textgroup_acquisition_value': (0, 24, 1),
    'vartexgroup_groupbattle_buff_icon': (6, 10, 1),
    'text_groupbattle_point': (0, 1, 1),
    'text_groupbattle_resultbonus': (0, 1, 1),
    'button_mypage_radio': (16, 16, 1),
    'button_resultcomment_radio': (8, 8, 1),
    'textgroup_mypage_title': (0, 4, 1),
    'textgroup_mypage_record': (0, 20, 1),
    'button_goroom': (4, 4, 1),
    'button_golobby': (4, 4, 1),
    'vartexture_goback_countdown': (11, 2, 1),
}


def zero_size_targets(src, node, targets):
    """Report empty extents in the definition, not run-time visibility or missing controls."""
    key = node.findtext('id')
    rects = [rect for _, rect in targets]
    if node.tag == 'textgroup':
        require(result_values.text_targets(node) == rects, f'textgroup order: {key}')
    sizes = [tuple(map(int, rect.split()[2:])) for rect in rects]
    require(all(len(size) == 2 for size in sizes), f'target extents: {key}')
    zeros = [i for i, size in enumerate(sizes) if size == (0, 0)]
    if key in ('textgroup_hometeam_record', 'textgroup_awayteam_record'):
        require(node.tag == 'textgroup' and len(rects) == 30, 'team DOM')
        if src == FAME:
            sixth = '0 0 0 0' if key == 'textgroup_hometeam_record' else '78 0 0 0'
            require(rects[5::6] == [sixth] * 5 and zeros == list(range(5, 30, 6)), 'Fame sixth column')
        else:
            require(sizes == [(40, 15)] * 30, 'team text sizes')
    else:
        require(not zeros, f'unreviewed zero-sized Result target: {key}')
    return ','.join(map(str, zeros))


def widgets(c, sc, record):
    verify_panels(c)
    # Only the offsets explicitly saved by the load paths; no back-filling by ID alone.
    slots = {
        HALF: {'vartexture_timeoff1': 188, 'vartexture_timeoff2': 192},
        TWO: {'progressbar_exp0': 196, 'progressbar_exp1': 200},
        FAME: {
            'progressbar_exp': 196,
            'progressbar_fame': 200,
            'vartexgroup_groupbattle_buff_icon': 208,
            'text_groupbattle_point': 212,
            'text_groupbattle_resultbonus': 216,
        },
    }
    lookups = defaultdict(list)
    for fn in (
        BEGIN,
        0x7F5910,
        0x7F7AC0,
        0x7FBBC0,
        0x7FBDD0,
        0x7FC770,
        0x7FCA60,
        0x7FCC50,
        0x7FCE40,
        EX,
        0x803890,
        0x803CA0,
        0x803E80,
        0x803FE0,
        0x804260,
        0x804570,
    ):
        for _, pc, key in literal_lookups(c, fn):
            lookups[key].append(pc)
    coverage = Counter()
    lines = table('載入 VA', '包與檔名', '控制項', '本文核對', '條件（v41）')
    notes = (
        '一般 M=2、T=0；或 Ex T=0',
        '一般 M=2、T≠0',
        '一般 M≠2，不查 T',
        'Ex T≠0、11B6A90=0',
        'Ex T≠0、11B6A90≠0',
        '接上列再載入',
    )
    for (src, (count, loads)), note in zip(PANELS.items(), notes, strict=True):
        items = list(ui_assets.widgets(src, sc.interfaces[src]))
        require(len({w.findtext('id') for _, w in items}) == len(items) == count, src)
        selected = 0
        for child, node in items:
            key = node.findtext('id')
            if key not in SHAPES:
                continue
            sites = lookups[key]
            textures = list(ui_assets.textures(node.find('source')))
            targets = list(ui_assets.layout(node.find('target')))
            require(sites and (len(textures), len(targets)) == SHAPES[key][:2], f'{src} {key}')
            require(all(ui_assets.suffix_key(t) in sc.digests for _, t, _ in textures), key)
            offset = slots.get(src, {}).get(key, '')
            if offset:
                for load in loads:
                    require(bound_lookup(c, c.fn_at(load), key, offset) in sites, key)
            _, tex, rect = textures[0] if textures else ('', '', '')
            if key in (
                'vartexgroup_point',
                'vartexgroup_exp',
                'vartexgroup_record',
                'vartexture_goback_countdown',
                'vartexture_hometeam_score',
                'vartexture_awayteam_score',
            ):
                require(rect.split()[-2:] == ['0', '0'], key + ' zero slot')
            record(
                'result-widgets',
                src,
                child,
                key,
                node.tag,
                ','.join(f'{p:X}' for p in loads),
                ','.join(f'{p:X}' for p in sites),
                offset,
                len(textures),
                len(targets),
                tex,
                rect,
                targets[0][1],
                zero_size_targets(src, node, targets),
            )
            coverage[key] += 1
            selected += 1
        lines.append(row(' / '.join(f'{pc:X}' for pc in loads), src, count, selected, note))
    require(coverage == {k: n for k, (_, _, n) in SHAPES.items()}, 'Result widget coverage')
    return lines


def scores(c, rx):
    require(
        [(op, fn, w) for op, layer, fn, w in rx if op in (6610, 6611) and layer == 'Game']
        == [(6610, 0xA360C0, 'i'), (6611, 0xA34AC0, 'i')],
        'Result halftime routes',
    )
    require(c.xrefs({0x803E80})[0x803E80] == [0x7F6383], 'Result score helper')
    instructions(
        c,
        {
            0xA36104: 'push 0xd',
            0xA36123: 'call 0xc6f1a0',
            0xA3613A: 'push 4',
            0xA36147: 'call 0xfe0cc4',
            0xA36174: 'push 4',
            0xA3617E: 'mov eax, dword ptr [edx + 0xa0]',
            0x801811: 'cmp dword ptr [ebp + 8], 4',
            0x80181D: 'movzx eax, byte ptr [edx + 0x94]',
            0x801826: 'je 0x80185d',
            0x801831: 'push 4',
            0x801840: 'add eax, 0x650',
            0x801846: 'call 0xfe0cc4',
            0xA34B21: 'push 5',
            0xA34B83: 'push 7',
            0xA34BBC: 'push 0xd',
            0xA34C1E: 'call 0x596fa0',
            0xA34C31: 'push 3',
            0xA34C36: 'call 0x596190',
            0x7F9B2E: 'cmp dword ptr [ebp - 0x5c], 2',
            0x7F9B32: 'jne 0x7f9c0a',
            0x7F9B3E: 'movsx ecx, word ptr [eax + 0x4ea]',
            0x7F9B47: 'jne 0x7f9c0a',
            0x7FA784: 'cmp dword ptr [ebp - 0x20cc], 2',
            0x7FA78B: 'jne 0x7fa863',
            0x7FA797: 'movsx ecx, word ptr [eax + 0x4ea]',
            0x7FA7A0: 'jne 0x7fa863',
            0x7F2603: 'mov edx, dword ptr [eax + 0x624]',
            0x7F2609: 'cmp edx, dword ptr [ecx + 0x628]',
            0x7F260F: 'jle 0x7f2646',
            0x7F261A: 'push 1',
            0x7F2635: 'push 0',
            0x7F264F: 'push 0',
            0x7F266A: 'push 1',
            0x7F2695: 'movzx edx, byte ptr [ecx + 0x620]',
            0x7F269E: 'je 0x7f26b8',
            0x7F26A9: 'push 0',
            0x7F26C1: 'push 1',
            0x7FF9C6: 'mov dword ptr [edx + 0xdc], 1',
            0x7FFD62: 'call 0xfe0dc6',
            0x7FFD78: 'mov dword ptr [eax + 0xdc], 0',
            0x800817: 'je 0x800828',
            0x80081F: 'mov byte ptr [eax + 0x620], 1',
            0x80082E: 'mov byte ptr [ecx + 0x620], 0',
            0x80403C: 'movzx ecx, byte ptr [eax + 0x620]',
            0x804052: 'cmp dword ptr [edx + 0xdc], 0',
            0x804059: 'sete al',
            0x804065: 'sete cl',
            0x8040EB: 'call 0xc407f0',
            0x804107: 'call 0xc407f0',
            0x804113: 'call 0xc407f0',
            0x7F6383: 'call 0x803e80',
            0x803EDC: 'jg 0x803f08',
            0x803F74: 'jg 0x803fa0',
        },
    )
    for base in (0x7F9B62, 0x7FA7BB):
        for i in (0, 1):
            p = base + 0x53 * i
            instructions(
                c,
                {
                    p: 'cmp dword ptr [ecx + 0x650], 0' if i else 'cmp dword ptr [eax + 0x650], 0',
                    p + 7: f'jle {p + 62:#x}',
                    p + 15: 'cmp dword ptr [edx + 0x650], 0x29' if i else 'cmp dword ptr [ecx + 0x650], 0x29',
                    p + 22: f'jge {p + 62:#x}',
                    p + 37: 'mov ecx, 0xa',
                    p + 42: 'idiv ecx',
                    p + 44: 'push edx' if i else 'push eax',
                    p + 51: f'mov ecx, dword ptr [edx + {188 + 4 * i:#x}]',
                    p + 57: 'call 0xc407f0',
                },
            )
    for fn, start, stop, cells in (
        (BEGIN, 0x7F2369, 0x7F240E, [0, 1, 2, 3]),
        (EX, 0x8025EF, 0x802694, [0, 1, 2, 3]),
        (0x803E80, 0x803EB6, 0x803FD4, [0, 1, 2] * 2),
    ):
        code = [(op, s) for pc, op, s in c.asm(fn) if start <= pc <= stop]
        calls = [i for i, v in enumerate(code) if v == ('call', '0xc415f0')]
        require(
            [code[i - 2] for i in calls] == [('push', str(j)) for j in cells]
            and all(
                code[i - 4][0] == 'add' and code[i - 4][1].endswith(', 1') for i in calls if fn == 0x803E80
            ),
            'Result score cells',
        )
        require(
            code.count(('idiv', 'ecx')) == code.count(('mov', 'ecx, 0xa')) == len(cells) + 2
            and code.count(('call', '0xfe1118')) == len(cells),
            'Result score digits',
        )
    lines = table('Q+1572 或 +1576', '中場的兩格', 'Fame 的三格：0 / 1 / 2')

    def show(value, half):
        return ' / '.join('—' if v is None else str(v) for v in score_tiles(value, half))

    for value in (0, 9, 12, 105, -17):
        lines.append(row(value, show(value, True), show(value, False)))
    return lines


def exits(c):
    require([number(c, a, 'f') for a in (0x1184100, 0x1184104, 0x1079EA0)] == [5, 11, 9], 'Result limits')
    require(
        literal(c, '0x109ea9c') == 'button_goroom' and literal(c, '0x109ea8c') == 'button_golobby', 'exit IDs'
    )
    refs = c.xrefs({0x5EC500, 0x8043B0, 0x52CDF0})
    require(
        refs[0x5EC500] == [0x7F7BA7, 0x7F7BD0, 0x7F9CF6, 0x7FA8C5]
        and refs[0x8043B0] == [0x7F7BE2]
        and not refs[0x52CDF0],
        'Result send callers',
    )
    instructions(
        c,
        {
            0x7F272E: 'fstp dword ptr [eax + 0x718]',
            0x7F27F7: 'mov byte ptr [ecx + 0x71c], 0',
            0x7F33E2: 'fstp dword ptr [eax + 0x718]',
            0x7F346F: 'mov byte ptr [ecx + 0x71c], 0',
            0x80338D: 'fstp dword ptr [edx + 0x718]',
            0x802ED6: 'mov byte ptr [ecx + 0x71c], 0',
            0x7F9A75: 'cmp dword ptr [eax + 0x630], 1',
            0x7F9A7E: 'cmp dword ptr [0x11b6890], 1',
            0x7F9A94: 'call 0x7fa6b0',
            0x7F9C8E: 'mov edx, dword ptr [ecx + 0x1298]',
            0x7F9C97: 'cmp dword ptr [ebp - 0x64], 2',
            0x7F9C9B: 'jne 0x7f9ca9',
            0x7F9C9D: 'fld dword ptr [0x1079ea0]',
            0x7F9CA3: 'fstp dword ptr [0x1184100]',
            0x7F9CB5: 'fadd dword ptr [ebp + 8]',
            0x7F9CBE: 'fstp dword ptr [ecx + 0x718]',
            0x7FA86F: 'fadd dword ptr [ebp + 8]',
            0x7FA878: 'fstp dword ptr [ecx + 0x718]',
            0x7FA87F: 'fld dword ptr [0x1184104]',
            0x7FA88E: 'call 0x804260',
            0x8029BA: 'push 0',
            0x8029CA: 'mov edx, dword ptr [eax + 0x20]',
            0x8029EE: 'push 0',
            0x8029FE: 'mov eax, dword ptr [edx + 0x20]',
            0x802A2E: 'mov dl, byte ptr [ecx + 0x19cc]',
            0x802AAC: 'mov edx, dword ptr [ecx + 0x164c]',
            0x802AB8: 'cmp dword ptr [ebp - 0x114], 2',
            0x80427D: 'je 0x8043a0',
            0x804286: 'fld dword ptr [eax + 0x718]',
            0x80429E: 'call 0xfe0e92',
            0x8042AC: 'fsubr qword ptr [ebp - 0x2c]',
            0x8042AF: 'call 0xfe0cf0',
            0x8042BA: 'add eax, 1',
            0x8042CE: 'mov dword ptr [ebp - 0x34], 0xffffffff',
            0x8042EF: 'call 0xc415f0',
            0x80430B: 'call 0xc415f0',
            0x80432F: 'mov cl, byte ptr [eax + 0x19cc]',
            0x804342: 'cmp dword ptr [ebp - 0xc], 6',
            0x804346: 'jge 0x8043a0',
            0x80434B: 'movzx ecx, byte ptr [eax + 0x71c]',
            0x804354: 'jne 0x8043a0',
            0x80436C: 'push 1',
            0x804391: 'push 1',
            0x7F7B87: 'push 0x109ea9c',
            0x7F7B90: 'call 0xfe0dc6',
            0x7F7B9A: 'jne 0x7f7bb8',
            0x7F7B9F: 'call 0x5ec450',
            0x7F7BA7: 'call 0x5ec500',
            0x7F7BAF: 'mov byte ptr [ecx + 0x71c], 1',
            0x7F7BB8: 'push 0x109ea8c',
            0x7F7BC1: 'call 0xfe0dc6',
            0x7F7BCB: 'jne 0x7f7be7',
            0x7F7BD0: 'call 0x5ec500',
            0x7F7BD8: 'mov byte ptr [eax + 0x71c], 1',
            0x7F7BE2: 'call 0x8043b0',
            0x5EC51D: 'mov dword ptr [ebp - 0x2014], 1',
            0x8043CD: 'mov dword ptr [ebp - 0x2014], 0',
            0x8043D7: 'mov dword ptr [ebp - 0x201c], 0',
            0x804430: 'cmp dword ptr [ecx + 0x12d8], 1',
            0x804437: 'jne 0x8044e0',
            0x80443F: 'lea edx, [ebp - 0x201c]',
            0x804466: 'lea edx, [ebp - 0x2014]',
            0x8044E2: 'lea edx, [ebp - 0x2014]',
        },
    )
    for pc, limit in ((0x7F9CCA, 0x1184100), (0x7FA899, 0x1184104)):
        instructions(
            c,
            {
                pc: 'fld dword ptr [edx + 0x718]',
                pc + 6: f'fld dword ptr [{limit:#x}]',
                pc + 12: 'fcompp',
                pc + 14: 'fnstsw ax',
                pc + 16: 'test ah, 5',
                pc + 19: f'jp {pc + 73:#x}',
                pc + 27: 'movzx ecx, byte ptr [eax + 0x71c]',
                pc + 36: f'jne {pc + 73:#x}',
                pc + 44: 'call 0x5ec500',
                pc + 55: 'mov byte ptr [edx + 0x71c], 1',
                pc + 68: 'call 0x5ec450',
            },
        )
    for op, pc, line, size in (
        (6200, 0x5EC4B0, 338879, 0),
        (7012, 0x5EC591, 338899, 4),
        (4001, 0x8044AA, 572813, 8),
        (8007, 0x804526, 572821, 4),
    ):
        call = wire.describe_write(c, pc, wire.SEND)
        require(call.op == op and call.length == wire.ida_length(c, call.fn, line) == size, f'exit {pc:X}')
    lines = table('累加後', '轉整數後', '倒數圖集 0 / 1', '要求啟用', '進逾時呼叫')
    for elapsed in (0.25, 5, 5.25, 10.25, 11, 11.25):
        tiles, enable, expired = countdown(11, elapsed)
        lines.append(
            row(
                elapsed,
                int(11 - elapsed),
                ' / '.join(map(str, tiles)),
                '是' if enable else '否',
                '是' if expired else '否',
            )
        )
    return lines


def report(c, sc, rx, layouts, record, check):
    transition(c)
    waited, _ = wait_step(6.75, 0.25)
    require(wait_step(waited, 0.25) == (0.0, True), 'Result wait example')
    publish(
        'result-ui.md',
        [
            '# Result 的畫面：中場、個人列、比較表與離開',
            '',
            '[讀秒到結果頁](../match.md) · [兩支讀取器](result-layouts.md) · [比賽鐘 HUD](clock-hud.md) · [UI 工廠與命令佇列](../ui.md)',
            '',
            '## 命令 1 不等於佇列操作 1',
            '',
            '`Q` 是 13.Result（虛表 109E324）。`+` 一律是十進位 byte，M 是共用物件 +4760，T 是 Q+1258 的首個 word。下文「Ex」指載入函式 8021A0 或更新函式 7FA6B0，不是另一種封包。',
            '',
            '1. `69F1C0` L417716–417742 設 Game 畫面 +272、273、276 為 1、0、0，`8033B0` 接上管理指標，才用 Q 的 v40 交命令 2（M=2）或 1。**命令 2 回來且 T=0** 才在 69F32F 立即要求將 Q 排到後端，三欄改 0、1、0。另一路 `942450` L718143–718147 交命令 9 後設 1、0、0。',
            f'2. `692FF0` 有三個直接呼叫點 69033F、9330A7、93C7F7。+272 非零時，先以**舊的** +276 除 7 存 float，再和 1 比。未到才加本次 Δ，例如 6.75 加 0.25 存 {waited:.2f}，要下次再進來才到 6930A6。到時要求排入 Q 並改回 0、1、0。',
            '3. `596190` 的操作 1 是 PUSH_BACK：申請 12 B，+4 放操作、+8 放目標。命令數 +188 小於 8 才入 +156 起的佇列。另看 `5969A0` L292796–292828：畫面數 +224 也要小於 8，重複者移到後端，+60 非零才經 596B4F 呼叫目標 v41。**有資料、要求排入和實際初始化是三件事**。',
            '',
            '## v41：七個定名載入點，六份 BML',
            '',
            'Q+1584 和 `11B6890` **都等於 1** 才 7F1F05 → 8021A0，否則留在 7F1EB0。一般路徑先查 M，Ex 先查 T。',
            *widgets(c, sc, record),
            '',
            f'例 M=1、T=0：一般選 `{panels(0, 1, 1, 0, 0)[0]}`，Ex 選 `{panels(1, 1, 1, 0, 0)[0]}`。但兩支 v50 的**中場數字更新**都還要求 M=2 且 T=0，不從檔名反推模式一定可達。',
            '',
            '一般中場及 Ex 中場呼叫 `7F5910(1)`；fullcourt、Ex 非中場呼叫 `7F5910(0)`，一般 ui_result.bml 那臂未見此呼叫。Ex 非中場還在 8027E1 對工廠 79 PopupLevelup 提出操作 1，不表示一定發生升級。',
            '',
            '`result-widgets.tsv` 按 `source + child` 接 [UI 清單](ui-assets.md)。`lookupVAs` 列本文選定函式中對同一字面 ID 的容器查找，跨分支列出，不認定同時生效。`uiOffset` 只標載入臂核到的回傳值儲存處；Ex 的 +196、200 在不同檔代表不同進度條。`zeroSizeTargets` 只列目的矩形寬、高同為 0 的索引。位置、來源和目標序號均由 0 起算。',
            '',
            '## 三個容易混用的數字',
            '',
            '- **中場比分**：L565696–565709、572254–572267 將 Q+1572、1576 的絕對十位、個位寫入 `vartexgroup_score` 第 0、1 與 2、3 格。此處索引不加 1。',
            '- **中場倒數**：場上 `6610 → A360C0` 取一個 i，交 **13:4**。`7FE1C0` 對命令 4 也會設 Q+1584=1 再轉 7FF510；`80181D–46` 要 Q+148 非零才複製 4 B 到 Q+1616。兩支 v50 僅在 1…40 以商、餘數改 Q+188、192 指向的 `vartexture_timeoff1/2`。例如 3 給 0、3，0 不做此更新。不是 Game 命令 4 的警示。',
            '- **Fame 比分**：`7F5910 → 803E80` L572648–572678 查 `vartexture_hometeam_score` 與客方同型控制項。十位非零才用第 1、2 格，否則用居中的第 0 格。圖集**索引 0** 的來源矩形是零尺寸，數字索引加 1。下表 — 是沒有要求寫該格。',
            *scores(c, rx),
            '',
            '場上 6611 則到 `A34AC0` L830804–830817，交 **5:7**；另查 13 是否在畫面列，有才要求操作 3 移除。不是把 6610 的數字設 0。',
            '',
            '### 勝負圖不只看比分',
            '',
            '- fullcourt L565474–565498 只有主分**嚴格大於**客分才向 `sprite_hometeam_win` 要求顯示，否則取客方圖。獨立的 `vartexture_winlose` 看 Q+1568：非 0 取索引 0，否則 1。',
            '- Ex `803FE0` L572698–572726：`myteam_winlose` 同樣看 Q+1568。`home_winlose` 取 `[Q+220=0]`，`away_winlose` 取相反值。主線 T=1 在主／客名比中時分別寫 Q+220=1／0（7FF9C6、7FFD78）；Q+1568 卻取自 T 非零段第一個 word 是否非零。不能把三個圖示都當作比分重算的結果。',
            *result_records.summary(c, sc, layouts, record),
            *result_values.summary(c, sc, layouts, record),
            '',
            '`v13 → 7F7AC0` 的 `button_mypage_radio` 分支把 `C47E10` 回傳帶入 804570；`button_resultcomment_radio` 分支重設選取為 0，還經 803720、803890 切換。',
            '',
            '### 為何會有第 35 格的請求？',
            '',
            '1. `textgroup` 由 `C1DF48 / C1EA26 → C312F0` 處理。L1069677–1069778 取 `./target/child`，節點數除以 2，依序看 `2i`、`2i+1`，到 `C32877 → C41C20`。本次核到的 12 組文字都是相鄰的 `content、rect`。矩形用原檔數值；`C3C460` 另有改第一值的條件。',
            '2. 中場、fullcourt、Ex 非 Fame 的主客隊伍紀錄各有 30 個 `40×15` 目的格。Fame #34、35 也各有 30 對，但 `5,11,17,23,29` 在主方是 `0 0 0 0`、客方是 `78 0 0 0`，寬高都為 0。這是每列的**第六格文字**，不是另一個有 22 個來源的排名圖集。',
            '3. `803890` L572471–572479 清第六格時用 `6i+5`，i=0…5，多要求一次 35。文字群組 +644 在 `C41C20` 成功加入時才加 1。`C41F80` L1078764–1078770 先查索引非負且小於該計數，通過並找到元件才交 `C440E0`。若 30 對全加入且無增刪，35 會直接回傳 false，不是一隊六人的證據。',
            '',
            '## v50 倒數及 v10 按鈕',
            '',
            'v50 在 7F9A75 再查一次兩個 Ex 條件。非中場初始化可見 Q+1816（float 累加量）、+1820（byte 旗）歸零。以下只討論進入非中場更新的一臂。',
            '',
            '- 一般 `1184100` 的 PE 初值為 5，M=2 時 7F9CA3 另寫 9；這個位置是共用的，不保證換回別的模式就變回 5。Ex 取 `1184104`，初值 11。兩支都是先加 Δ，再以**嚴格超過**門檻且旗為 0 才走逾時。',
            '- Ex 還在比較前呼叫 `804260`。找到 `vartexture_goback_countdown` 才算 `k = 轉整數(門檻 − abs(累加量))`，顯示 k+1。只列向零截斷、正常顯示範圍的例子。十位為零時索引 0，其餘兩格按數字加 1。',
            '- 載入 Fame 倒數時先對兩個按鈕要求停用；共用 +6604 非零另隱藏，+5708=2 也有隱藏 golobby、移動 goroom 的分支。更新時檢查的是**加 1 前**的 k<6、共用 +6604=0、旗=0 才要求啟用。下例設 +6604、+5708 及旗都為 0，控制項都在，各列獨立。',
            *exits(c),
            '',
            '按鈕走 `7F7B80` L567848–567861。**回房和逾時的順序相反**。下表以到達各分支為前提，只記客戶端的呼叫順序，不代表線上送達次序。',
            *table('觸發', '第一步', '第二步', '第三步'),
            row('一般逾時', '7F9CF6 → 7012', '7F9D01 置旗', '7F9D0E → 6200'),
            row('Ex 逾時', '7FA8C5 → 7012', '7FA8D0 置旗', '7FA8DD → 6200'),
            row('button_goroom', '7F7B9F → 6200', '7F7BA7 → 7012', '7F7BAF 置旗'),
            row('button_golobby', '7F7BD0 → 7012', '7F7BD8 置旗', '7F7BE2 → 8043B0'),
            '',
            '`5EC500 → 5EC591` 為 7012（4 B 的 1），`5EC450 → 5EC4B0` 為 6200（0 B）。`8043B0` 在共用 +4824=1 到 8044AA 送 4001（兩個 4 B 的 0），否則到 804526 送 8007（一個 4 B 的 0）。[主線送點](primary-send.md)另有同 ID 的其他函式，尤其 [Host 階段 13](periods.md) 不用這兩個幫手。旗只在此處阻止重走逾時臂，不保證全域只送一次。',
            '',
            '工具：[result_ui.py](../../tools/audit/result_ui.py) · [result_records.py](../../tools/audit/result_records.py) · [result_values.py](../../tools/audit/result_values.py)。證據止於此版客戶端的條件、資料與控制項，不是實測的切畫面時間、獎勵算法或帳戶狀態。',
        ],
        check,
    )
