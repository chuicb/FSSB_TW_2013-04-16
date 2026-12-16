"""Static tutorial and match rows. Interpret only the indices present in this build."""

import struct
from collections import Counter

from abilities import LINKS
from client import BASE, counts, instructions, publish, require, row, table
from wire import integer

TUTORIAL = 'ui_singleplay_npc/tutorial_npc_setting.bml'
MATCH = 'ui_singleplay_npc/match_npc_setting.bml'
TABLES = {
    'npc': 'source matchID position level chartype face height stats skill freestyle S0 S1 F0 F1 Sslots Fslots items',
    'npc-items': 'source matchID position ordinal code hint bml',
}


def verify(c):
    instructions(
        c,
        {
            0x6FE9E1: 'cmp dword ptr [ebp - 0x51c], 0xe',
            0x6FE9F0: 'mov dword ptr [ebp + edx*4 - 0x460], 0x32',
            0x6FEA34: 'call 0x5a7fd0',
            0x701288: 'lea eax, [ebp - 0x494]',
            0x70128E: 'push eax',
            0x7012B0: 'call 0x5a7fd0',
            0x958DE2: 'lea eax, [ebp - 0x4fc]',
            0x958DE8: 'push eax',
            0x958E0A: 'call 0x5a7fd0',
            0x5A80B4: 'call 0x5a8180',
            0x5A82E4: 'cmp dword ptr [ebp - 8], 0xe',
            0x5A82F9: 'mov edx, dword ptr [esi + edx*4 + 0x34]',
            0x5A82FD: 'mov dword ptr [ecx + eax*4 + 0x34], edx',
            0x5A8162: 'add ecx, 0x118c',
            0x5A8168: 'call 0x5be530',
            0x5A8B8E: 'mov eax, dword ptr [edx + 0x118c]',
            0x5A8BB1: 'add eax, 8',
            0x5A8BEF: 'mov edx, dword ptr [ecx + 0x118c]',
            0x5A8C3B: 'add eax, 8',
            0xA1296B: 'call 0x5a8b70',
            0xA1297C: 'call 0x5a8bc0',
            0x9597F3: 'call 0x6042d0',
            0x955D81: 'jg 0x955d9c',
            0x955D9A: 'jge 0x955e04',
        },
    )
    require(struct.unpack_from('<d', c.pe, 0x111E350 - BASE) == (2.0,), 'base two')
    # For each low/high word check the initializer, helper, conversion and OR destination.
    for init, word, pc, reg in [
        (0x7003FC, 0x4C4, 0x7005BC, 'eax'),
        (0x700406, 0x38, 0x7006CE, 'edx'),
        (0x7007D8, 0x4A4, 0x70098F, 'ecx'),
        (0x7007E2, 0x4C0, 0x700AA1, 'eax'),
        (0x955BF1, 0x6A0, 0x955D21, 'ecx'),
        (0x955BFB, 0x644, 0x955DC0, 'edx'),
        (0x955ED3, 0x680, 0x956003, 'edx'),
        (0x955EDD, 0x69C, 0x9560A2, 'eax'),
    ]:
        target = '0x6042d0' if pc < 0x800000 else '0x9597e0'
        instructions(
            c,
            {
                init: f'mov dword ptr [ebp - {word:#x}], 1',
                pc - 9: 'fld qword ptr [0x111e350]',
                pc: f'call {target}',
                pc + 0x38: f'or {reg}, dword ptr [ebp - {word:#x}]',
            },
        )
        ops = {v: op for v, op, _ in c.asm(c.fn_at(pc)) if pc < v < pc + 0x38}
        require(ops.get(pc + 0x26) == 'fistp' and 'call' not in ops.values(), f'x87 to int {pc:X}')
    for fn, n in [(0x6FE7A0, 1), (0x953790, 5)]:
        code = c.asm(fn)
        modes = []
        for i, (va, op, dst) in enumerate(code):
            if op == 'call' and dst == '0x5b9560':
                args = [int(arg, 0) for _, ins, arg in code[i - 20 : i] if ins == 'push' and arg.isdigit()]
                require(args, f'no mode at {va:X}')
                modes.append(args[-1])
        require(modes == [0, 1, 3, 4] * n, f'NPC mask sequence {fn:X}')


def stat_inputs(pe, code, tags, root, writer):
    """Between consecutive XPath calls, both the value and fallback must use the same local."""
    paths = {f'{root}stat_{t}\0'.encode('utf-16le'): t for t, _, _ in tags}
    calls = [i for i, (_, op, arg) in enumerate(code) if (op, arg) == ('call', '0x47ef40')]
    sources = {}
    for start, end in zip(calls, calls[1:] + [len(code)], strict=True):
        if not start:
            continue
        pc, op, arg = code[start - 1]
        address = integer(arg) if op == 'push' else None
        if not address or address < BASE:
            continue
        for path, tag in paths.items():
            if not pe.startswith(path, address - BASE):
                continue
            targets = [code[j - 1][1:] for j in range(start, end) if code[j][1:] == ('call', writer)]
            require(len(targets) == 2 and targets[0] == targets[1], f'{tag}: NPC value/default')
            action, receiver = targets[0]
            require(action == 'lea' and receiver.startswith('ecx, [ebp - ') and tag not in sources, tag)
            sources[tag] = (pc, receiver[5:])
    require(list(sources) == [t for t, _, _ in tags], 'NPC PE stat keys vs C')
    require(len({local for _, local in sources.values()}) == len(tags), 'NPC aliased locals')
    return sources


def stat_stores(code, sources, base, tutorial):
    """Check the stores into the actual R argument. File values alone (all 30) cannot detect swaps."""
    dest = {f'dword ptr [ebp - {base - 52 - 4 * i:#x}]': t for i, t in enumerate(sources)}
    hits = {t: [] for t in sources}
    for i, (pc, op, arg) in enumerate(code):
        dst, _, reg = arg.partition(', ')
        if op != 'mov' or dst not in dest:
            continue
        tag = dest[dst]
        _, local = sources[tag]
        if tutorial:
            ok = (
                i >= 9
                and code[i - 9][1:] == ('mov', f'ecx, dword ptr {local}')
                and code[i - 8][1:] == ('call', '0x552140')
                and code[i - 2][1:] == ('call', '0xfe0e80')
                and reg == 'eax'
            )
        else:
            ok = (
                i >= 3
                and code[i - 3][1:] == ('lea', f'ecx, {local}')
                and code[i - 2][1:] == ('call', '0x9605d0')
                and code[i - 1][1:] == ('mov', f'{reg}, dword ptr [eax]')
            )
        require(ok, f'NPC {tag} store at {pc:X}')
        hits[tag].append(f'{pc:X}')
    require(all(len(v) == (1 if tutorial else 5) for v in hits.values()), 'NPC stat store counts')
    return hits


def stat_report(c, tags):
    evidence = []
    for fn, root, writer, start, end, base in [
        (0x6FE7A0, './root/', '0x47f110', 0x700F69, 0x701288, 0x494),
        (0x953790, './', '0x47df50', 0x956981, 0x958DE2, 0x4FC),
    ]:
        code = c.asm(fn)
        sources = stat_inputs(c.pe, code, tags, root, writer)
        stores = stat_stores([x for x in code if start <= x[0] < end], sources, base, fn == 0x6FE7A0)
        evidence.append({t: (f'{pc:X}', ', '.join(stores[t])) for t, (pc, _) in sources.items()})
    out = [
        '',
        '## 從 XPath 到名單列 R',
        '',
        '兩份設定數值全相同，無法靠比值辨認順序。另在 PE 查 UTF-16 路徑的 push 與兩臂共用的暫存槽：教學經 `552140`、`atoi`，比賽經向量 `9605D0`。表列寫到傳給 `5A7FD0` 的結構內的 VA，僅比對分欄讀取，不含 `allstat` 或玩家分支。',
    ] + table('stat_', 'R+', '教學 push', '寫入', '比賽 push', '比賽五處寫入')
    for i, (t, _, _) in enumerate(tags):
        out.append(row(t, 52 + 4 * i, *evidence[0][t], *evidence[1][t]))
    return out


def masks(indices):
    words = [1, 1]
    for n in indices:
        # Our audit domain; NOT an assertion that the client's comparison enforces 0..63.
        require(0 <= n < 64, f'outside two-word audit range: {n}')
        words[n // 32] |= 1 << (n % 32)
    return tuple(words)


def slots(decoded, first, words):
    return [s for i, w in enumerate(words) for s, flag in decoded[first + i].items() if w & (1 << flag.bit)]


def csv(values):
    return ','.join(map(str, values))


def profiles(config):
    t = config[TUTORIAL]
    yield TUTORIAL, None, int(t.findtext('position')), t
    xml = config[MATCH]
    for group in xml.findall('matchchar'):
        match = int(group.get('id'))
        for i, position in enumerate(group.findall('position')):
            yield MATCH, match, i, position


def report(c, sc, tags, decoded, record, check):
    verify(c)
    rows = []
    configs = Counter()
    measures = Counter()
    seq = Counter()
    lookups = {}
    occurrences = Counter()
    for src, match, position, node in profiles(sc.game_config):
        configs[match] += 1
        require(node.find('allstat') is None, 'allstat override requires separate review')
        stats = tuple(int(node.findtext('stat_' + tag)) for tag, _, _ in tags)
        measures.update(stats)
        skill, free = (
            tuple(int(x.text) for x in node.findall(section + '/index')) for section in ('skill', 'freestyle')
        )
        seq[skill, free] += 1
        skills, freestyles = masks(skill), masks(free)
        s_slots = slots(decoded, 3, skills)
        f_slots = slots(decoded, 0, freestyles)
        words = [f'{v:08X}' for v in (*skills, *freestyles)]
        items = [x.text for x in node.findall('item/code')]
        for j, code in enumerate(items, 1):
            # The same conservative two-file criterion as the item catalog. No row for ambiguous choices.
            require(code in sc.selected_items, f'unresolved NPC item: {code}')
            hint, model = sc.selected_items[code]
            lookups[code] = hint
            occurrences[hint] += 1
            record('npc-items', src, match, position, j, code, hint, model)
        level, chartype, face, height = (int(node.findtext(k)) for k in ('level', 'chartype', 'face', 'height'))
        record(
            'npc',
            src,
            match,
            position,
            level,
            chartype,
            face,
            height,
            csv(stats),
            csv(skill),
            csv(free),
            *words,
            csv(s_slots),
            csv(f_slots),
            csv(items),
        )
        rows.append(
            row(
                match if match is not None else '教學',
                position,
                level,
                chartype,
                face,
                height,
                csv(items),
                words[0],
                csv(s_slots),
            )
        )
    require(configs == {None: 1, 2: 7, 3: 7, 6: 7, 7: 7, 8: 7}, 'NPC positions')
    out = [
        '# 教學與單人比賽：BML 逐列對照',
        '',
        LINKS + ' · [物品包查找](catalog.md)',
        '',
        '只讀 `ui_singleplay_npc` 內兩份 BML，按 `6FE7A0`／`953790` 的 XPath 列出。教學位置是 `<position>` 內的值；比賽位置為同一 `matchchar` 下的節點序號（從 0）。不代表位置名稱，也不保證該列會被選用。',
        f'共 {len(rows)} 列；沒有 `allstat` 節點。按兩處相同順序讀到 {sum(measures.values())} 個 `stat_` 值（值=次數：{counts(measures)}）。這裡不計本機玩家、初始 50 或其他資料源。',
    ]
    out += stat_report(c, tags)
    out += [
        '',
        '## 索引 → 預期位元（僅這兩份 XML）',
        '',
        '保留 XML 順序和重複。skill、freestyle 各有低、高兩字，四字都由 **1** 起算；對實際索引依序 OR `2^i` 或 `2^(i−32)`。表內字值為十六進位，S 用 `5B9560` mode 3/4，F 用 0/1，沒有 mode 2。列出的槽用 PE 中的測試還原，包含起始位 0、32。',
    ] + table('列數', 'skill', 'freestyle', 'S 低 / 高', 'F 低 / 高', 'S 槽', 'F 槽')
    for (skill, free), n in seq.items():
        a, b = masks(skill), masks(free)
        out.append(
            row(
                n,
                csv(skill),
                csv(free),
                ' / '.join(f'{x:08X}' for x in a),
                ' / '.join(f'{x:08X}' for x in b),
                csv(slots(decoded, 3, a)),
                csv(slots(decoded, 0, b)),
            )
        )
    out += (
        [
            '',
            '## 造型與道具',
            '',
            f'{sum(occurrences.values())} 次 item/code（{counts(occurrences)}），{len(lookups)} 個相異碼（{counts(Counter(lookups.values()))}）。沿用 [物品模型](item-models.md) 的單一包且圖示、BML 皆在準則；「尾1」只替換查表鍵，不改實際資源檔名。沒有從外觀換算數值。',
        ]
        + table('ID', '位置', 'level', 'chartype', 'face', 'height', '道具碼（原序）', 'S 低字', 'S 槽')
        + rows
    )
    publish('npc.md', out, check)
