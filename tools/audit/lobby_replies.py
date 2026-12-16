"""Resolve jumps and message labels for the channel list readers, without assuming a request/reply pair."""

import re

from client import BASE, instructions, publish, require, row, table
from creation_ui import csv, received, witnesses
from lobby_ui import calls, screen, sends
from shop_fields import message
from ui_calls import literal

TABLES = {
    'channel-results': 'id scope viaVA function first branch copyVA widths bytes effect key textLine',
    'channel-switch': 'scope value caseLine branchVA default pushVA Cline key textLine text',
    'channel-popups': 'id scope first pushVA Cline key textLine text',
}


def indices(op, scope, first):
    """Indices into the PE-ordered copy sites. The last two copies for 6009 are -4 then -5."""
    if op == 6009:
        require(scope in ('Channel', 'VSLogic'), '6009 list reader')
        base = (0, 1, 2, 3)
        extra = {-42: 4, -41: 5, -4: 6, -5: 7} if scope == 'Channel' else {-41: 4, -4: 5, -5: 6}
        return (*base, extra[first]) if first in extra else base
    if op == 9185:
        require(scope in ('Channel', 'Shared'), '9185 list reader')
        return (0, 1, 2) if first == 0 else (0,)
    require((op, scope) == (9199, 'VSLobby'), '9199 reader')
    return (0, 1, 2) if first == 0 else (0, 3) if first in (-41, -42) else (0,)


def branch(op, scope, first):
    if op == 6009:
        if not first:
            return '5A7D80 → ' + ('5E9130' if scope == 'Channel' else '6121')
        if first == -42 and scope == 'Channel':
            return '暫存，提案 200'
        return '19，6331E0(1)'
    if op == 9185:
        if not first:
            return 'G+5708=2，5A7E40 → 5E9130'
        if scope == 'Shared' and first == 1:
            return 'A8DE30 → 9190'
        return 'G+1412=−2，提示'
    if not first:
        return '62+1068=2，另見 8001、8412'
    return '201 B → 19' if first in (-41, -42) else '提示'


def switch(c, sc, record, scope, fn, byte, jump, default):
    """Decode the two-stage switch and pair each arm with the C label within that case only."""
    labels = {}
    cases = {}
    for n in range(c.line[fn], c.stops[fn]):
        if m := re.fullmatch(r'case (-\d+):', c.lines[n].strip()):
            case = int(m[1])
            cases[case] = n
        if 'sub_42FF80(' in c.lines[n]:
            require(case not in labels, f'{fn:X} duplicate case message')
            labels[case] = n
    targets = {j - 38: c.u32(jump + 4 * c.pe[byte - BASE + j]) for j in range(38)}
    require(
        labels.keys() == cases.keys() == {x for x, va in targets.items() if va != default},
        f'{scope}: PE vs C cases',
    )
    ordered = sorted(targets.values())
    raw = c.asm(fn)
    result = {}
    for x, va in targets.items():
        push = n = key = line = text = None
        if va != default:
            end = ordered[ordered.index(va) + 1]
            (push,) = [
                p for p, o, z in raw if va <= p < end and o == 'push' and (literal(c, z) or '').startswith('T_')
            ]
            n = labels[x]
            key, line, text = message(c, sc, push, n)
            result[x] = (key, line, text)
        record(
            'channel-switch',
            scope,
            x,
            cases.get(x),
            f'{va:X}',
            int(va == default),
            f'{push:X}' if push else None,
            n,
            key,
            line,
            text,
        )
    return result


def switches(c, sc, record):
    instructions(
        c,
        {
            0x61FF60: 'add edx, 0x26',
            0x61FF69: 'cmp dword ptr [ebp - 0x65c], 0x25',
            0x61FF70: 'ja 0x62063c',
            0x61FF7C: 'movzx ecx, byte ptr [eax + 0x620738]',
            0x61FF83: 'jmp dword ptr [ecx*4 + 0x6206dc]',
            0xA72796: 'add edx, 0x26',
            0xA7279F: 'cmp dword ptr [ebp - 0x2544], 0x25',
            0xA727A6: 'ja 0xa72e72',
            0xA727B2: 'movzx ecx, byte ptr [eax + 0xa72f68]',
            0xA727B9: 'jmp dword ptr [ecx*4 + 0xa72f0c]',
        },
    )
    a = switch(c, sc, record, 'Channel', 0x61FB00, 0x620738, 0x6206DC, 0x62063C)
    b = switch(c, sc, record, 'VSLogic', 0xA72440, 0xA72F68, 0xA72F0C, 0xA72E72)
    require(a == b and len(a) == 22 and len(set(a.values())) == 21, '6009 text switch')
    return a


def show6009(c, routes, labels, record):
    calls(
        c,
        {
            0x5A7D80: (0x61FBC3, 0xA72505, 0x61AE1F),
            0x5E9130: (0x61FBCE, 0x61AE2A),
            0x7855F0: (0x61FD1B, 0x61FE59),
            0x6331E0: (0x61FEBC, 0x6206BA, 0xA72709, 0xA72EF5, 0x61AEA4),
        },
    )
    sends(c, {0x5E92D7: (6121, 0), 0xA72556: (6121, 0)})
    screen(c, 1, 'Channel', {40: 0x618C30})
    instructions(
        c,
        {
            0x61FB47: 'lea edx, [ebp - 0x20]',
            0x61FB62: 'lea edx, [ebp - 0x30]',
            0x61FB9C: 'lea edx, [ebp - 0x30]',
            0xA7248B: 'lea edx, [ebp - 0x20]',
            0xA724A6: 'lea edx, [ebp - 0x30]',
            0x5A7D8E: 'add ecx, 0x254',
            0x5A7DA3: 'mov dword ptr [edx + 0x354], eax',
            0x61FBD8: 'cmp dword ptr [ebp - 0xc], -0x2a',
            0x61FD44: 'cmp dword ptr [ebp - 0xc], -0x29',
            0xA7259B: 'cmp dword ptr [ebp - 0xc], -0x29',
            0x61FC29: 'cmp edx, 0x111c4bc',
            0x61FC40: 'add ecx, 0x130',
            0x61FC58: 'mov dword ptr [edx + 0x140], eax',
            0x61FD09: 'push 0xc8',
            0x61FD95: 'cmp edx, 0x111c4bc',
            0x61AD9D: 'cmp dword ptr [ebp + 8], 0xc8',
            0x61ADB3: 'push 1',
            0x61ADE3: 'je 0x61ae31',
            0x61ADEB: 'mov edx, dword ptr [ecx + 0x140]',
            0x61ADF8: 'add eax, 0x130',
            0x61AE50: 'mov dword ptr [edx + 0x140], 0',
            0x61AE9C: 'push 1',
        },
    )
    witnesses(
        c,
        {
            362702: 'Source[16]',
            362717: '304',
            362725: '200',
            362743: '7855F0',
            360620: 'case 200:',
            360629: '5A7D80',
            360634: '0x10u',
            336981: '10027',
            336995: '6121',
            859071: '== -41',
            859326: '6121',
        },
    )
    lines = table('首值', 'Channel 讀到 B', 'VSLogic 讀到 B', 'Channel 分支', 'VSLogic 分支')
    for first in (0, -42, -41, *range(-38, 0)):
        counts = []
        effects = []
        for scope, fn, widths in [
            ('Channel', 0x61FB00, [4, 15, 16, 4, 201, 201, 4, 4]),
            ('VSLogic', 0xA72440, [4, 15, 16, 4, 201, 4, 4]),
        ]:
            length, effect = outcome(c, routes, record, 6009, scope, fn, first, widths, labels.get(first))
            counts.append(length)
            effects.append(effect)
        if first in (0, -42, -41, -5, -4, -1):
            lines.append(row(first, *counts, *effects))
    words = table('首值', '取字鍵', 'L', '台版內容')
    for x, (key, n, text) in labels.items():
        words.append(row(x, key, n, text))
    return [
        '## 6009：同樣的 39 B 起點',
        '',
        '限 `61FB00 / A72440`。前四段為 4、15、16、4；有一支讀到 240 B，也有一支 39 B 便不再複製。IDCheck 的 `6AE570` 另有讀法，不套此表。',
        *lines,
        '',
        '- 首零：`5A7D80` 取的是 16 B 段起址的字串及第四欄，存 G+596、+852。Channel 再呼 `5E9130`，它有兩個錦標賽提示（第二個帶本地命令 10027），另一臂見 6121（0 B）。VSLogic 本支則直接有 `A72556`。沒有在此判定實際連線。',
        '- −41：多讀一段 201 B，彈窗路徑有 `6331E0(1)`。Channel 的 −42 也多讀 201 B，彈窗路徑卻存 C+304、+320，`61FD1B` 帶本地命令 200。`61FC29 / 61FD95` 是位址比較，不是量這段文字是否為空。',
        '- 工廠 1 的 v40 `618C30` 的 case 200 L360620–360638 取 1 B，非零時取暫存交 `5A7D80 → 5E9130`，零則清 16 B 和後一個值、呼 `6331E0(1)`。這是本機的分支證據，不是額外的網路回覆。',
        '',
        '### 兩份跳表，二十二個明列分支',
        '',
        '在上述特例之外，以首值 +38 無號比 37。`620738 / A72F68` 先各取一個 byte，再由 `6206DC / A72F0C` 查目標。`channel-switch.tsv` 保留 −38…−1 的所有格；每張表有 16 格走預設臂，**不是每格都有文案**。',
        *words,
        '',
        '−38、−26 取同一個鍵。−5、−4 多讀 4 B，對到有 `%d` 的字串；兩個讀點的 PE 排列是 −4 再 −5，C 分支次序相反。台版表能確認的是取字，不是線上限制值。',
    ]


def outcome(c, routes, record, op, scope, fn, first, widths, words):
    via, pcs = received(c, routes, scope, op, fn, list(map(str, widths)))
    sites = indices(op, scope, first)
    effect = branch(op, scope, first)
    lengths = [widths[i] for i in sites]
    record(
        'channel-results',
        op,
        scope,
        f'{via:X}',
        f'{fn:X}',
        first,
        sites[-1],
        csv(f'{pcs[i]:X}' for i in sites),
        csv(lengths),
        sum(lengths),
        effect,
        *(words[:2] if words else (None, None)),
    )
    return sum(lengths), effect


def visual(c, sc, routes, record):
    calls(
        c,
        {
            0x5A7E40: (0x61797F, 0x5FC0BF),
            0x5E9130: (0x61798A, 0x5FC0CA),
            0xA8DE30: (0x5FC11F,),
            0xA722D0: (0xA8DEC7,),
            0x5A79D0: (0xA8AEAC, 0xA8AF08),
            0xA8C8F0: (0xA8AF87,),
            0xA99430: (0xA8AF98,),
            0xA8AAA0: (0xA8AFA3,),
        },
    )
    sends(c, {0xA7235F: (9190, 4), 0xA8AB00: (8412, 0)})
    instructions(
        c,
        {
            0x6178DE: 'mov byte ptr [ecx + 0x128], 0',
            0x5FC01E: 'mov byte ptr [ecx + 0x128], 0',
            0x61794A: 'mov dword ptr [eax + 0x164c], 2',
            0x5FC08A: 'mov dword ptr [eax + 0x164c], 2',
            0x5FC0D9: 'cmp dword ptr [ebp - 0x10], 1',
            0xA8DE89: 'mov ecx, dword ptr [eax + 0x584]',
            0x5A7E4E: 'add ecx, 0x45c',
            0x5A7E63: 'mov dword ptr [edx + 0x55c], eax',
            0x617999: 'cmp dword ptr [ebp - 0x10], 0xa',
            0x5FC129: 'cmp dword ptr [ebp - 0x10], 0xa',
            0xA8AE3B: 'mov byte ptr [0x11b140f], 1',
            0xA8AE83: 'cmp dword ptr [ebp - 0xc], 0',
            0xA8AEDC: 'mov byte ptr [ecx + 0x1651], 0',
            0xA8AF38: 'mov byte ptr [ecx + 0x1651], 1',
            0xA8AF45: 'mov dword ptr [edx + 0x42c], 2',
            0xA8AFD3: 'mov dword ptr [edx + 0x20], eax',
            0x5A79DD: 'mov dword ptr [eax + 0x1298], ecx',
            0xA8AFDB: 'cmp dword ptr [ebp - 8], -0x29',
            0xA8AFE1: 'cmp dword ptr [ebp - 8], -0x2a',
            0xA8B107: 'cmp dword ptr [ebp - 8], -2',
        },
    )
    instructions(
        c, {p: 'mov dword ptr [ecx + 0x584], 0xfffffffe' for p in (0x6179C4, 0x617A37, 0x5FC154, 0x5FC1C7)}
    )
    witnesses(
        c,
        {
            346720: ', 63)',
            359408: ', 63)',
            870545: '5A79D0',
            870553: '5A79D0',
            870561: '1, 0, 0',
            870564: '44AF40',
            876829: '8001',
        },
    )
    lines = table('ID', '分派層', '首值例', '讀到 B', '本支觀察', '提示')
    for op, scope, fn, widths, values, labels in [
        (
            9185,
            'Channel',
            0x617820,
            [4, 16, 4],
            (0, 1, 10, -1),
            {10: (0x6179DC, 359420), '*': (0x617A4F, 359432)},
        ),
        (
            9185,
            'Shared',
            0x5FBF60,
            [4, 16, 4],
            (0, 1, 10, -1),
            {10: (0x5FC16C, 346738), '*': (0x5FC1DF, 346750)},
        ),
        (
            9199,
            'VSLobby',
            0xA8ADF0,
            [4, 4, 4, 201],
            (0, -42, -41, -2, -1),
            {-2: (0xA8B11E, 870520), '*': (0xA8B165, 870527)},
        ),
    ]:
        messages = {}
        for value, (pc, n) in labels.items():
            words = message(c, sc, pc, n)
            messages[value] = words
            record('channel-popups', op, scope, value, f'{pc:X}', n, *words)
        for first in values:
            words = messages.get(first, messages['*']) if '提示' in branch(op, scope, first) else None
            size, effect = outcome(c, routes, record, op, scope, fn, first, widths, words)
            lines.append(row(op, scope, first, size, effect, words[2] if words else '–'))
    return [
        '## 9185 和 9199：先看分派層',
        '',
        '提示來自 `text_data.pak/text.txt`，`channel-popups.tsv` 的 * 只指其餘走提示的分支。',
        *lines,
        '',
        '- `9185` 兩支都在首欄後清 63+296。首 0 再讀 16、4，`5A7E40` 存 G+1116、+1372，**不是** `6009` 的兩個位置。首 1 在 Shared 才有 `A8DE30` 取 G+1412 給 `A722D0`；兩個提示分支都先寫 −2。',
        '- `9199` 首 0 再讀兩個 DWORD。第二欄零／非零透過 `5A79D0` 寫 G+4760 為 0／2，G+5713 為 0／1；第三欄寫到 `44AF40()` 回傳基址 +32。另有 `A99430(1,0,0)`、`A8AAA0`，不要因此把 62 的頁資料當作 Lobby 清單。',
        '- `9199` 的 −41、−42 共用一處 201 B；沒有前面 15、16、4 的前導。VSLogic 的 `UI62` 轉派不是新的讀點。',
    ]


def report(c, sc, routes, record, check):
    lines = [
        '# 頻道結果｜同一個首值在不同畫面',
        '',
        '[頻道與大廳](../lobby.md) · [選鍵與本地命令](lobby-choice.md) · [轉接證據](../flows.md)',
        '',
        '`channel-results.tsv` 每列是一條分支示例；branch 是最後複製點的實體索引（0 起），bytes 是走到這裡已複製的總量，不是完整長度。不假定與前一畫面的請求成對。',
        '',
    ]
    labels = switches(c, sc, record)
    lines.extend(show6009(c, routes, labels, record))
    lines.append('')
    lines.extend(visual(c, sc, routes, record))
    publish('lobby-replies.md', lines, check)
