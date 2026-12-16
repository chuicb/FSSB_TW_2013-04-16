"""Match room selectors, clock commands and the actual digits in the Game panels."""

import wire
from abilities import FULLCOURT, hud_lookups
from client import instructions, publish, require, row, single, table
from clocks import number
from dispatch import walk
from scoring import GAME_LOADS
from ui_calls import FLAT, GROUP, bound_lookup, literal, literal_lookups, panel_at

TABLES = {
    'room-controls': 'source child id factory load lookup uiOffset consumer action opcode',
    'clock-widgets': 'source child id load uiOffset gameLookup practiceLookup setVA tick atlas textures first last targets',
}
ARROWS = tuple('button_matchroommode_time_score_' + n for n in ('prev', 'next', 'detail_prev', 'detail_next'))
LABELS = ('text_time_score_type', 'text_time_score_detail')
DIGITS = tuple('s_vartexture_time_' + k for k in ('min10', 'min1', 'sec10', 'sec1'))
ALERTS = ('s_vartexture_timeoff', 's_vartexture_timeoff_top')
TARGETS = ('vartexgroup_target_score', 'vartexgroup_half_target_score')
ROOMS = (
    (3, 0x805797, 'ui_room/ui_room_freecourt_2e.bml'),
    (3, 0x805842, 'ui_room/ui_room_2e_twn.bml'),
    (3, 0x8058E6, 'ui_room/ui_room_2e.bml'),
    (62, 0xA7FCDE, 'ui_vslobby/ui_vslobby_match_room.bml'),
)


def room_choice(command, step, rule, mode, index, enabled=1):
    """Only the two click handlers. None means the send helper isn't reached in this slice."""
    require(command in (8724, 8726) and step in (-1, 1), 'room arrow')
    if enabled != 1:
        return None
    if command == 8724:
        return ((rule & 255) + step + 2) % 2
    if rule == 0:
        return None
    if rule != 1:
        return index & 255
    candidate = (index + step) & 255
    lo, hi = (4, 6) if mode == 2 else (1, 3)
    if candidate > hi:
        return lo
    return hi if candidate < lo else candidate


def verify_room(c):
    for op, pc, line in ((8724, 0x5EE3F4, 339749), (8726, 0x5EE6A4, 339826)):
        site = wire.describe_write(c, pc, wire.SEND)
        require(
            site.op == op and site.fields == '1' and site.length == wire.ida_length(c, site.fn, line) == 1,
            f'room click {op}',
        )
    instructions(
        c,
        {
            0x8060AA: 'call 0x8056b0',
            0xA7FCE9: 'mov dword ptr [ecx + 0x300], eax',
            0xA800EA: 'call 0xa80430',
            0x5EE2E8: 'movzx edx, byte ptr [ecx + 0x1ad0]',
            0x5EE2EF: 'cmp edx, 1',
            0x5EE2F4: 'jmp 0x5ee365',
            0x5EE321: 'mov al, byte ptr [edx + 0x244]',
            0x5EE32A: 'mov dword ptr [ebp - 8], 0xffffffff',
            0x5EE337: 'mov dword ptr [ebp - 8], 1',
            0x5EE345: 'lea eax, [ecx + edx + 2]',
            0x5EE349: 'and eax, 0x80000001',
            0x5EE360: 'call 0x5ee370',
            0x5EE4F8: 'movzx edx, byte ptr [ecx + 0x1ad0]',
            0x5EE4FF: 'cmp edx, 1',
            0x5EE504: 'jmp 0x5ee60f',
            0x5EE550: 'mov cl, byte ptr [eax + 0x14c8]',
            0x5EE55D: 'mov dword ptr [ebp - 4], 0xffffffff',
            0x5EE56A: 'mov dword ptr [ebp - 4], 1',
            0x5EE574: 'cmp dword ptr [edx + 0x244], 0',
            0x5EE57D: 'jmp 0x5ee60f',
            0x5EE587: 'cmp dword ptr [eax + 0x244], 1',
            0x5EE58E: 'jne 0x5ee602',
            0x5EE594: 'add ecx, dword ptr [ebp - 4]',
            0x5EE597: 'mov byte ptr [ebp - 9], cl',
            0x5EE5B9: 'mov ecx, dword ptr [eax + 0x1298]',
            0x5EE5C2: 'cmp dword ptr [ebp - 0x20], 2',
            0x5EE5CC: 'cmp edx, 6',
            0x5EE5D1: 'mov byte ptr [ebp - 9], 4',
            0x5EE5DB: 'cmp eax, 4',
            0x5EE5E0: 'mov byte ptr [ebp - 9], 6',
            0x5EE5EA: 'cmp ecx, 3',
            0x5EE5EF: 'mov byte ptr [ebp - 9], 1',
            0x5EE5F9: 'cmp edx, 1',
            0x5EE5FE: 'mov byte ptr [ebp - 9], 3',
            0x5EE60A: 'call 0x5ee620',
            0x840AFE: 'call 0x840b30',
            0x840B1A: 'call 0x840c30',
            0xAB2C7E: 'call 0xab2ce0',
            0xAB2DDA: 'call 0xab2e00',
            0x840BFB: 'mov ecx, dword ptr [edx + 0x7f4]',
            0x840E22: 'mov ecx, dword ptr [ecx + 0x7f8]',
            0xAB2D9F: 'mov ecx, dword ptr [ecx + 0x574]',
            0xAB2FE3: 'mov ecx, dword ptr [eax + 0x580]',
            0x840CD4: 'mov eax, dword ptr [ecx + 0x24c]',
            0x840CDB: 'mov ecx, 0x3c',
            0x840CE0: 'idiv ecx',
            0x840D26: 'mov edx, dword ptr [ecx + 0x250]',
            0x840D6A: 'mov ecx, dword ptr [eax + 0x254]',
            0x840DBD: 'mov eax, dword ptr [edx + 0x258]',
            0x840DC3: 'push eax',
            0x840DC7: 'mov edx, dword ptr [ecx + 0x254]',
            0x840DCD: 'push edx',
        },
    )


def controls(c, sc, record):
    verify_room(c)
    bindings = {}
    lines = table('ID', '台版 DOM', 'Room 查找 → +位移', 'Room 呼叫', 'VS 查找 → +位移', 'VS 呼叫')
    for factory, name, fn, vtable, base, texts, offsets in (
        (
            3,
            'Room',
            0x806050,
            (0x81BD40, 0x840AC0, 0x840B10),
            0x81CCA3,
            (0x840C01, 0x840E28),
            (2044, 2048, 2052, 2056, 2036, 2040),
        ),
        (
            62,
            'VSLobby',
            0xA80430,
            (0xA95C90, 0xAB2C40, 0xAB2DD0),
            0xA99018,
            (0xAB2DA5, 0xAB2FE9),
            (1388, 1392, 1400, 1404, 1396, 1408),
        ),
    ):
        vt = c.vt['CInterfaceLayer_' + name]
        require(tuple(c.u32(vt + 4 * i) for i in (10, 31, 32)) == vtable, f'{name} v10/v31/v32')
        clicks = {p: (op, arg) for p, op, arg in c.asm(vtable[0])}
        for i, (key, offset) in enumerate(zip(ARROWS + LABELS, offsets, strict=True)):
            lookup = bound_lookup(c, fn, key, offset)
            if i < 4:
                pc = base + 39 * i
                require(
                    clicks[pc - 29][0] == 'push'
                    and literal(c, clicks[pc - 29][1]) == key
                    and clicks[pc - 20] == ('call', '0xfe0dc6')
                    and clicks[pc - 8] == ('push', str(i % 2))
                    and clicks[pc] == ('call', '0x5ee2c0' if i < 2 else '0x5ee4d0'),
                    key,
                )
                action, op = ('next' if i % 2 else 'prev'), (8724 if i < 2 else 8726)
            else:
                pc = texts[i - 4]
                instructions(c, {pc: 'call 0xc440e0'})
                action, op = 'v' + str(i + 27), (8725 if i == 4 else 8727)
            bindings[factory, key] = (f'{lookup:X}', offset, f'{pc:X}', action, op)
    for factory, load, src in ROOMS:
        target = FLAT if factory == 3 else GROUP
        require(panel_at(c, c.fn_at(load), load, target) == src, src)
        hits = [
            (i, n.findtext('id'), n.tag)
            for i, n in enumerate(sc.interfaces[src])
            if n.findtext('id') in ARROWS + LABELS
        ]
        expected = ARROWS if load == 0x805797 else ARROWS + LABELS
        require(len(hits) == len(expected) and {k for _, k, _ in hits} == set(expected), src)
        for child, key, tag in hits:
            require(tag == key.split('_')[0], key)
            record('room-controls', src, child, key, factory, f'{load:X}', *bindings[factory, key])
            if load == 0x805842:
                a, b = bindings[3, key], bindings[62, key]
                lines.append(row(key, child, f'{a[0]} → +{a[1]}', a[2], f'{b[0]} → +{b[1]}', b[2]))
    return lines


def labels(c, sc):
    lines = table('Text.txt 行', '鍵', '原文', 'Room 使用', '例')
    for i, (key, value, fn, source, args) in enumerate(
        (
            ('T_MSG_SCORESYSTEM', '分數制', 0x840B30, 'R+580=1', ()),
            ('T_MSG_TIMESYSTEM', '時間制', 0x840B30, 'R+580=0', ()),
            ('T_FORM_SCORESYSTEM_3ON3', '%d分', 0x840C30, 'R+592 為 1…3；+596', (21,)),
            ('T_FORM_SCORESYSTEM_5ON5', '%d(%d)分', 0x840C30, 'R+592 為 4…6；+596 和 +600', (21, 10)),
            ('T_FORM_TIMESYSTEM', '%d分', 0x840C30, 'R+588 / 60（例 300）', (5,)),
        ),
        2054,
    ):
        for f in (fn, 0xAB2CE0 if fn == 0x840B30 else 0xAB2E00):
            require(sum(op == 'push' and literal(c, s) == key for _, op, s in c.asm(f)) == 1, key)
        require(sc.strings.get(key) == [(i, value)], key)
        lines.append(row(i, key, value, source, value % args))
    return lines


def mmss(seconds):
    m, s = divmod(max(seconds, 0), 60)
    return m // 10 % 10, m % 10, s // 10, s % 10


def alert(cmd, value):
    """Visibility request and immediate texture index; None is no call, not false or a reset."""
    require(cmd in (3, 4), 'timeoff command')
    if value == -1:
        return 0, None
    return (1, value) if 0 <= value < (10 if cmd == 3 else 4) else (None, None)


def pulse(value, tick):
    """Texture changes after the timer conversion. tick is the integer, not the frame number."""
    if 0 <= value <= 3:
        return value if tick % 2 else value + 10
    return None


def verify_commands(c, rx):
    routes = {
        (6604, 'Game'): (0xA35DF0, 'i'),
        (6605, 'Game'): (0xA361A0, 'i'),
        (6604, 'GamePractice'): (0x9A2840, 'i,d,d'),
        (6605, 'GamePractice'): (0x9A28F0, 'i'),
        (6629, 'Game'): (0xA364C0, '—'),
        (6630, 'Game'): (0xA36F70, '—'),
        (6631, 'Game'): (0xA367C0, 'i'),
    }
    require({(i, k): (f, w) for i, k, f, w in rx if (i, k) in routes} == routes, 'clock receivers')
    for layer, fn, cmds in (
        (
            'Game',
            0x685F30,
            {2: (0x686279,), 3: (0x68628F,), 4: (0x6862A5,), 27: (0x6862E7,), 28: (0x6862FD,)},
        ),
        ('GamePractice', 0x937D00, {2: (0x937FE2, 0x9380D4), 3: (0x937FF5, 0x9380EA)}),
    ):
        require(c.u32(c.vt['CInterfaceLayer_' + layer] + 160) == fn, layer)
        for cmd, handler in ((2, 0x69D060), (3, 0x69D270), (4, 0x69D320), (27, 0x69D5D0), (28, 0x69D690)):
            calls, _ = walk(c, fn, 1 << cmd)
            require(
                tuple(
                    sorted(
                        pc
                        for (pc, dst, arg), mask in calls.items()
                        if dst == handler and arg == 1 and mask == 1 << cmd
                    )
                )
                == cmds.get(cmd, ()),
                f'{layer}:{cmd}',
            )
    for pc, cmd in ((0xA35EA7, 2), (0xA36228, 3), (0xA3684D, 4), (0x9A28A3, 2), (0x9A2939, 3)):
        instructions(c, {pc - 6: 'push 4', pc: f'push {cmd}', pc + 10: 'mov edx, dword ptr [eax + 0xa0]'})
    instructions(
        c,
        {
            0xA35E47: 'and eax, 0x10',
            0xA35E89: 'push 5',
            0xA35EBC: 'cmp dword ptr [eax + 0x244], 0',
            0xA35ED2: 'mov dword ptr [ecx + 0x308], edx',
            0xA361D7: 'and eax, 0x10',
            0xA36210: 'push 5',
            0xA367F7: 'and eax, 0x10',
            0xA36835: 'push 5',
            0x9A288B: 'push 0x34',
            0x9A2921: 'push 0x34',
            0x9A28BB: 'mov dword ptr [eax + 0x308], ecx',
            0xA34A03: 'mov dword ptr [ebp - 0x2024], 0xffffffff',
            0xA34A53: 'push 3',
            0xA34A6E: 'push 4',
            0xA34A86: 'push 2',
            0xA37085: 'push 5',
            0xA3709D: 'mov dword ptr [ebp - 0x2018], 0',
            0xA370B3: 'push 4',
            0xA370B5: 'lea edx, [ebp - 0x2018]',
            0xA370C3: 'call 0xfe0cc4',
            0xA370F0: 'push 0x1b',
            0xA370FA: 'mov edx, dword ptr [eax + 0xa0]',
            0xA36504: 'push 5',
            0xA3653E: 'push 0x1c',
            0xA36548: 'mov edx, dword ptr [eax + 0xa0]',
            0x69D0C3: 'cmp dword ptr [eax + 0x244], 0',
            0x69D0CA: 'jne 0x69d25e',
            0x69D1BD: 'cmp dword ptr [ebp - 0xc], 0',
            0x69D1C1: 'jge 0x69d1ca',
            0x69D1C3: 'mov dword ptr [ebp - 0xc], 0',
            0x69D1CE: 'mov ecx, 0x3c',
            0x69D1DC: 'mov ecx, 0x3c',
            0x69D2A0: 'mov dword ptr [ecx + 0x168], edx',
            0x69D2AB: 'fstp dword ptr [eax + 0x16c]',
            0x69D2B1: 'cmp dword ptr [ebp - 8], -1',
            0x69D2B7: 'push 0',
            0x69D2D4: 'cmp dword ptr [ebp - 8], 0xa',
            0x69D2D8: 'jge 0x69d30d',
            0x69D2DE: 'jl 0x69d30d',
            0x69D2E0: 'push 1',
            0x69D32C: 'cmp dword ptr [eax + 0x170], 0',
            0x69D33A: 'cmp dword ptr [0x11b6804], 0',
            0x69D36F: 'mov dword ptr [edx + 0x174], eax',
            0x69D37A: 'fstp dword ptr [ecx + 0x178]',
            0x69D380: 'cmp dword ptr [ebp - 8], -1',
            0x69D386: 'push 0',
            0x69D3A3: 'cmp dword ptr [ebp - 8], 4',
            0x69D3A7: 'jge 0x69d3dc',
            0x69D3AD: 'jl 0x69d3dc',
            0x69D3AF: 'push 1',
            0x69D611: 'mov dword ptr [edx + 0x174], eax',
            0x69D626: 'jle 0x69d657',
            0x69D657: 'push 0',
            0x69D67F: 'call 0xc407f0',
            0x69D6A5: 'push 0',
            0x69D6CB: 'call 0xc407f0',
            0x69036D: 'cmp dword ptr [edx + 0x168], -1',
            0x690383: 'call 0x6933f0',
            0x69038E: 'cmp dword ptr [eax + 0x174], -1',
            0x6903A4: 'call 0x693490',
            0x693411: 'cmp dword ptr [edx + 0x168], 3',
            0x69341D: 'cmp dword ptr [eax + 0x168], 0',
            0x69342F: 'fdiv qword ptr [0x107dda8]',
            0x693435: 'call 0xfe0cf0',
            0x693440: 'and edx, 0x80000001',
            0x69344F: 'je 0x69346b',
            0x693474: 'add ecx, 0xa',
            0x693481: 'call 0xc407f0',
            0x6934C2: 'cmp dword ptr [eax + 0x174], 3',
            0x6934CE: 'cmp dword ptr [ecx + 0x174], 0',
            0x6934E0: 'fdiv qword ptr [0x107dda8]',
            0x6934E6: 'call 0xfe0cf0',
            0x6934F1: 'and eax, 0x80000001',
            0x6934FF: 'je 0x69351b',
            0x693524: 'add edx, 0xa',
            0x693531: 'call 0xc407f0',
        },
    )
    steps = [(op, s) for pc, op, s in c.asm(0x69D060) if pc >= 0x69D1CA]
    require(
        number(c, 0x107DDA8) == single(0.1)
        and steps.count(('idiv', 'ecx')) == 8
        and steps.count(('mov', 'ecx, 0xa')) == 6
        and steps.count(('push', 'edx')) == 4,
        'clock divisions',
    )


def atlas(node, count, targets):
    require(
        node.tag == ('spritevartexgroup' if targets > 1 else 'spritevartexture')
        and node.findtext('type') == 'normal',
        'clock widget type',
    )
    src = node.find('source')
    require(src is not None and [n.tag for n in src] == ['texture', 'rect'] * count, 'clock sources')
    names = {n.text for n in src.findall('texture')}
    rects = [n.text for n in src.findall('rect')]
    dest = [n.text for n in node.findall('target/rect')]
    require(
        len(names) == 1
        and len(set(rects)) == count
        and len(set(dest)) == len(dest) == targets
        and all(rects + dest),
        'clock rectangles',
    )
    return names.pop(), rects, dest


def widgets(c, sc, record):
    instructions(
        c,
        {
            0x689585: 'mov edx, dword ptr [ecx + 0x1298]',
            0x68958E: 'cmp dword ptr [ebp - 0x40], 2',
            0x689592: 'jne 0x68964b',
            0x68B59F: 'movzx eax, byte ptr [edx + 0x101]',
            0x68B5AC: 'jmp 0x68dc44',
            0x68B624: 'cmp dword ptr [eax + 0x244], 0',
            0x68B62B: 'jne 0x68b641',
            0x68B637: 'call 0x6a9f60',
            0x68B6F3: 'mov edx, dword ptr [ecx + 0x258]',
            0x68B6FD: 'mov ecx, dword ptr [eax + 0x254]',
            0x68B70E: 'call 0x6a9ea0',
            0x6A9EF9: 'cmp dword ptr [ebp + 8], 2',
            0x68B846: 'mov dword ptr [ecx + 0x168], 0xffffffff',
            0x68B856: 'mov dword ptr [edx + 0x174], 0xffffffff',
        },
    )
    offsets = (196, 200, 204, 208, 356, 368)
    sites = (0x69D203, 0x69D21D, 0x69D23F, 0x69D259, 0x69D308, 0x69D3D7)
    info = {}
    for i, (key, off, setter) in enumerate(zip(DIGITS + ALERTS, offsets, sites, strict=True)):
        game, practice = hud_lookups(c, key, off)
        instructions(c, {setter - 6: f'mov ecx, dword ptr [edx + {off:#x}]', setter: 'call 0xc407f0'})
        info[key] = (
            off,
            f'{game:X}',
            f'{practice:X}',
            f'{setter:X}',
            ('6933F0', '693490')[i - 4] if i >= 4 else '',
        )
    for key, (_, pc, found), start in zip(
        TARGETS, literal_lookups(c, 0x6A9EA0), (0x6A9EC3, 0x6A9F19), strict=True
    ):
        require(key == found, key)
        for i in (0, 1):
            at = start + 29 * i
            instructions(
                c,
                {
                    at: 'mov ecx, 0xa',
                    at + 5: 'idiv ecx',
                    at + 7: 'push edx' if not i else 'push eax',
                    at + 8: f'push {i}',
                    at + 13: 'call 0xc41690',
                    at + 20: 'call 0xc407f0',
                },
            )
        info[key] = ('', f'{pc:X}', '', f'{start + 20:X},{start + 49:X}', '')
    lines = table(
        'Game 定義', 'DOM', 'ID', 'UI+', 'Game / Practice 查找', '設定點', '貼圖', '來源數', '目的矩形'
    )
    alerts = set()
    for src, load in GAME_LOADS.items():
        require(panel_at(c, 0x6894B0, load) == src, src)
        found = set()
        for child, node in enumerate(sc.interfaces[src]):
            key = node.findtext('id')
            if key not in info:
                continue
            require(key not in found, src + key)
            found.add(key)
            name, rects, dest = atlas(node, 20 if key in ALERTS else 10, 2 if key in TARGETS else 1)
            require(name.removeprefix('./').lower() in sc.digests, name)
            if key in ALERTS:
                alerts.add((name, tuple(rects)))
            off, ga, pr, pcs, tick = info[key]
            record(
                'clock-widgets',
                src,
                child,
                key,
                f'{load:X}',
                off,
                ga,
                pr,
                pcs,
                tick,
                name,
                len(rects),
                rects[0],
                rects[-1],
                ';'.join(dest),
            )
            lines.append(
                row(
                    f'{load:X}',
                    child,
                    key,
                    off or '—',
                    ga + (' / ' + pr if pr else ''),
                    pcs,
                    name.split('/')[-1],
                    len(rects),
                    '; '.join(dest),
                )
            )
        require(found == set(info) - (set() if src == FULLCOURT else {TARGETS[1]}), src)
    require(len(alerts) == 1, 'timeoff atlas variants')
    ((name, rects),) = alerts
    require(name == './ui_game/game_02.png', 'timeoff texture')
    lines += [
        '',
        f'四個 timeoff 控制項的 20 格順序完全相同。例 3 與 13 在 `{name}` 是 `{rects[3]}`、`{rects[13]}`；兩個控制項的**目的**位置卻不同。',
    ]
    return lines


def examples():
    lines = table('制式 U', 'M', '原索引', '切換制式：前／後', '切換細項：前／後')
    for u, m, j in ((0, 2, 4), (1, 1, 1), (1, 1, 3), (1, 2, 4), (1, 2, 6), (2, 1, 3)):
        choices = []
        for op in (8724, 8726):
            vals = [room_choice(op, d, u, m, j) for d in (-1, 1)]
            choices.append(' / '.join('—' if n is None else str(n) for n in vals))
        lines.append(row(u, m, j, *choices))
    return lines


def warnings():
    lines = table('輸入', '命令 2（U=0）', '3 立即', '4 立即（已過門）', '更新路徑：奇／偶')
    for value in (-1, 0, 3, 5, 10, 65, 150, 6001):
        nums = ''.join(map(str, mmss(value)))
        now = []
        for cmd in (3, 4):
            visible, idx = alert(cmd, value)
            now.append('—' if visible is None else f'顯示 {idx}' if visible else '隱藏')
        blink = '—' if pulse(value, 0) is None else f'{pulse(value, 1)} / {pulse(value, 0)}'
        lines.append(row(value, nums[:2] + ':' + nums[2:], *now, blink))
    return lines


def report(c, sc, rx, record, check):
    verify_commands(c, rx)
    publish(
        'clock-hud.md',
        [
            '# 房間裡的「分」和球場上的兩個警示',
            '',
            '[讀秒到結果頁](../match.md) · [Host 計時](clocks.md) · [違例](restarts.md) · [場上比分](scoring.md) · [Room 分支](../ui.md)',
            '',
            '## Room 與 VSLobby：切換時間制／分數制',
            '',
            '下表取工廠 3 Room 與 62 VSLobby。按鈕列取 v10 比對字串後傳 0／1 的呼叫；文字列取 v31、v32 所到的 `C440E0`。位移是各 UI 的 byte，不是設定區或內容的位移。DOM 從 0 數，包含非控制項節點。',
            *controls(c, sc, record),
            '',
            '`room-controls.tsv` 另列 805797、805842、8058E6 和 A7FCDE 的逐檔同名對照。Room 台版是 805842；8058E6 位於常數跳過臂；freecourt 只有四個按鈕。VS 在 A7FCDE 以群組方式載入，A7FCE9 存 +768；A800EA 呼叫 A80430 由容器查找。這不等於已證明實際接收者是該群組。',
            '',
            '兩個點擊處理都先查共用物件 +6864 的 byte 為 1。令 R 從該物件 +4728 起算，U=R+580，M=R+32。以下是過門後的局部算例，不表示按鈕一定開放。例 L592901–592921 的 Room 啟用路徑還看 +6604、Room+1228 等。',
            '',
            '- `5EE2C0 → 5EE370 → 5EE3F4`（8724）：取 U 的低 byte，加方向 −1／+1 再加 2，除 2 取餘數。兩鍵在這裡給出相同值。',
            '- `5EE4D0 → 5EE620 → 5EE6A4`（8726）：U=0 直接離開；=1 用 R+592 的低 byte 加方向，**先回存 byte 再比較**。M=2 在 4…6 環繞，其他 M 用 1…3；U 非 0、1 則送原 byte。兩個送點都是 1 B，並非直接送分鐘或目標分。',
            *examples(),
            '',
            '另一路 [Common 8725、8727 的寫入](clocks.md) 再呼叫 v31、v32。Room 的 `840AC0 → 840B30`、`840B10 → 840C30` 和 VS 的 `AB2C40 → AB2CE0`、`AB2DD0 → AB2E00` 有下列鍵。**時間和分數都可以只寫「分」**；3ON3／5ON5 是鍵名，不是此處做了人數檢查。',
            *labels(c, sc),
            '',
            'L598807–598854 以制式分流；分數兩臂還要 R+596 正值。PE 840DBD–DCD 先推 +600 再推 +596，格式第一個值是 +596。不能僅由 8726 索引查出 8727 第二值，亦不要求送、收兩兩配對。',
            '',
            '## 場上訊息到畫面命令',
            '',
            '下表是 [場上分派](restarts.md) 到 v40 的部分路徑。Game 的 6604、6605、6631 先查 `F & 0x10` 為 0；GamePractice 另有命令入口。命令號以各畫面為範圍，例 13.Result 的命令 4 並非此處的命令 4。',
            *table(
                '場上 ID',
                'Game 函式 → 5 的命令',
                'GamePractice → 52',
                'v40 內直接呼叫（Game；Practice）',
                '接收端',
            ),
            row(6604, 'A35DF0 → 2', '9A2840 → 2', '686279；937FE2、9380D4', '69D060 比賽鐘'),
            row(6605, 'A361A0 → 3', '9A28F0 → 3', '68628F；937FF5、9380EA', '69D270 timeoff'),
            row(6631, 'A367C0 → 4', '—', '6862A5', '69D320 timeoff_top'),
            row(6630, 'A36F70 → 27，局部 4 B 的 0', '—', '6862E7', '69D5D0 同一 top'),
            row(6629, 'A364C0 → 28', '—', '6862FD', '69D690 同一 top'),
            '',
            '- 6604：Game 轉交後 U=0 才寫邏輯層 +776。Practice 另讀兩個 `d`，仍只轉交第一值 4 B，也寫 +776；不能認定 Host 只見 `i` 的那一支就足夠（[逐分支](../peer.md)）。',
            '- 69D060 L416673–416711：U 非 0 跳過數字更新。U=0 的 F=0／128 有其他事件呼叫，再將負值按 0 分解。分、秒各只用十位和個位；不是把整分鐘當圖集索引。',
            '- 6894B0 L408742–408761 在 UI+257 的提前返回後查四格。U 非 0 會要求隱藏四格與冒號；`6A9EA0` 取 R+596，M=2 再取 +600。兩組皆第 0 格用餘數、1 格用除以十的商，**後者沒再取餘數**。U=0 的 6A9F60 反向隱藏目標元件。',
            '',
            '## 立即顯示不等於持續更新',
            '',
            'Game 起始將兩個提示值設 −1。命令 3 記值在 UI+360、清 +364 的 float；命令 4 要先有 UI+368 指標且 `11B6804≠0`，記值在 +372、清 +376。−1 要求隱藏。其餘只有 0…9／0…3 要求顯示並設定索引，**超界不等於要求隱藏**。',
            '',
            'Game `68FC20` L410505–410515 各查值不是 −1，分別進 6933F0／693490。累加 Δ，值在 0…3 才按 `FE0CF0(累加量 / 0.10000000149…)` 的奇偶切索引，不是每幀減秒。每次重收會清掉各自累加量。表內各欄是獨立輸入到各命令，不是同時發生；— 表這一步不設圖。',
            *warnings(),
            '',
            'Game `6601 → A32A90` L830774–830779 有一路先給 3、4 各一個 −1，再給 2。6630 的命令 27 則會把 top 值存 **0**，要求隱藏、設圖 0，與 4 收到 0 的效果不同；28 有隱藏與設圖 0，未見同處重寫 +372。後續改索引和是否可見分開看。',
            '',
            '## 實包與指令',
            '',
            '6896ED 是 `ui_game/ui_game.bml`，68963A 是 `ui_game/ui_game_fullcourt.bml`。查找位址列 5 和 52 的同位移存入；不據此推定 52 也載這兩檔。`ui_3secviolation.bml` 另有 `sprite_3sec` 等群組；命令 4 的接收者是 **timeoff_top**，不是按檔名猜的群組。',
            *widgets(c, sc, record),
            '',
            '`clock-widgets.tsv` 以 `source + child` 連 [完整 UI 表](ui-assets.md)；tick 是更新函式，非網路時間或呼叫次數。工具：[clock_hud.py](../../tools/audit/clock_hud.py)。',
        ],
        check,
    )
