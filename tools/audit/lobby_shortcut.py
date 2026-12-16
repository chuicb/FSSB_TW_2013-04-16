"""The lobby number field and the separate 7108 reader: do not reuse a 3002 or 8002 cursor."""

from client import instructions, publish, require, row, table
from creation_ui import csv, received, witnesses
from lobby_lists import LOOPS as LIST_LOOPS
from lobby_lists import WIDTHS as LIST_WIDTHS
from lobby_menu import kind
from lobby_ui import CLASSIC, SHOWTIME, calls, copies, panel, screen, sends
from shop_fields import message
from ui_calls import arguments

WIDTHS = (4, 4, 4, 33, 17, 4, 4, 4, 4, 4, 1, 4, 2, 2, 4, 2, 4, 4, 4, 33, 17, 2, 2, 2, 2, 2, 2, 4, 4)
LOOPS = (14, 15, 16)
# first two fields, ordinary/practice detail, team detail
FIELDS = (
    None,
    None,
    0,
    4,
    37,
    56,
    60,
    64,
    68,
    168,
    156,
    76,
    72,
    74,
    80,
    84,
    88,
    0,
    4,
    8,
    41,
    68,
    58,
    70,
    60,
    72,
    62,
    84,
    80,
)
LABELS = (
    ('button', 0x6FC76C, 458059, 'MATCH_039'),
    ('button', 0x6FC955, 458030, 'CLUB_022'),
    ('room/3', 0x71A5E5, 471404, 'MATCH_042'),
    ('room/2', 0x71A690, 471429, 'MATCH_043'),
    ('room/range', 0x71A789, 471479, 'MATCH_037'),
    ('room/-1', 0x71A977, 471503, 'MATCH_044'),
    ('room/-20', 0x71A9F5, 471518, 'TOURNAMENT_014'),
    ('team/-1', 0x71AE41, 471539, 'MATCH_045'),
    ('team/-5', 0x71AF6B, 471561, 'CLUB_023'),
    ('team/-20', 0x71AFF7, 471574, 'TOURNAMENT_014'),
    ('team/state-1', 0x71ABC2, 471610, 'MATCH_042'),
    ('team/state2', 0x71AC69, 471627, 'MATCH_045'),
)
TABLES = {
    'lobby-numbers': 'tab G5708 G4256 sample prefix result kind number callsClear',
    'lobby-lookup': 'viaVA function index pc Cline arm start stride width EBP localOff localStep',
    'lobby-details': 'first second n state nonempty tolerance center G4236 indices copies bytes next',
    'lobby-number-text': 'branch function pushVA Cline key textLine value',
}


def shortcut(t, s, g5708=0, g4256=0):
    """Restricted to ASCII examples with known digit classification. No emulated UI truncation."""
    k = kind(t)
    require(s.isascii() and '\x00' not in s, 'ASCII example')
    prefix = s[:4]
    if not prefix:
        return '', 'empty', None, None
    if not prefix.isdigit():
        return prefix, 'MATCH_039', None, None
    if k == 1 and g5708 == 1 and not g4256:
        return prefix, 'CLUB_022', None, None
    return prefix, '715470', k, int(prefix)


def path(first, second, n=0):
    if second != 0:
        return (0, 1)
    if first in (0, 2):
        require(n in range(7), '7108 room example')
        return (*range(14), *(LOOPS * n))
    if first == 1:
        return (0, 1, *range(17, 29))
    return (0, 1)


def outcome(first, second, state, nonempty, tolerance, center, level):
    """Known small values only. Return the inspected branch, not the result of joining."""
    if first in (0, 2):
        if second:
            return {-1: 'MATCH_044', -20: 'TOURNAMENT_014'}.get(second, '–')
        if state in (3, 2):
            return 'MATCH_042' if state == 3 else 'MATCH_043'
        if tolerance != -1 and abs(center - level) > tolerance:
            return 'MATCH_037'
        return '18:2' if nonempty else '7127C0'
    if first == 1:
        if second:
            return {-1: 'MATCH_045', -5: 'CLUB_023', -20: 'TOURNAMENT_014'}.get(second, '–')
        if state in (-1, 2):
            return 'MATCH_042' if state == -1 else 'MATCH_045'
        return '18:5' if nonempty else '712AE0'
    return '–'


def numbers(c, sc, record):
    screen(c, 2, 'Lobby', {10: 0x6FA610, 17: 0x702D30})
    for file in (CLASSIC, SHOWTIME):
        items = panel(sc, file)
        require(
            items['button_teamshortcut'].index == 16
            and items['textinput_teamshortcut'].index == 15
            and sc.interfaces[file][15].findtext('target/maxchar') == '4',
            'shortcut entry',
        )
    code = c.asm(0x6FA610)
    i = next(j for j, z in enumerate(code) if z[0] == 0x6FC654)
    require(arguments(c, code, i, 1) == ('textinput_teamshortcut',), 'number field')
    callers = [0x6F73C8, 0x6FC7E5, 0x6FC80D, 0x6FCA02, 0x705F33, 0x7060F7]
    calls(
        c,
        {
            0xC4A190: (0x6FC654,),
            0xC59880: (0x6FC665,),
            0xFE0CAC: (0x6FC689,),
            0xFE0E6E: (0x6FC6EC,),
            0xFE1106: (0x6FC73D,),
            0xFE0E80: (0x6FC7AC,),
            0x715470: callers,
        },
    )
    require(c.u32(0x111C4BC) == 0, 'empty field argument')
    require(c.xrefs({0x715470})[0x715470] == callers, 'number query callers')
    sends(c, {0x715518: (7107, 8)})
    instructions(
        c,
        {
            0x6FC633: 'call 0xfe0dc6',
            0x6FC64E: 'mov ecx, dword ptr [ecx + 0xe8]',
            0x6FC69E: 'je 0x6fca07',
            0x6FC6C4: 'cmp dword ptr [ebp - 0xe4], 4',
            0x6FC6CB: 'jle 0x6fc6d7',
            0x6FC6CD: 'mov dword ptr [ebp - 0xe4], 4',
            0x6FC726: 'cmp edx, dword ptr [ebp - 0xe4]',
            0x6FC753: 'cmp edx, dword ptr [ebp - 0xe4]',
            0x6FC759: 'je 0x6fc7a5',
            0x6FC7BA: 'cmp dword ptr [ebp - 0x108], 0',
            0x6FC7C1: 'jl 0x6fca07',
            0x6FC7CD: 'cmp dword ptr [edx + 0x284], 0',
            0x6FC7DD: 'push 0',
            0x6FC7F5: 'cmp dword ptr [ecx + 0x284], 2',
            0x6FC805: 'push 2',
            0x6FC81D: 'cmp dword ptr [eax + 0x284], 1',
            0x6FC82C: 'cmp dword ptr [ecx + 0x284], 3',
            0x6FC83B: 'cmp dword ptr [edx + 0x284], 4',
            0x6FC873: 'mov edx, dword ptr [ecx + 0x164c]',
            0x6FC87F: 'cmp dword ptr [ebp - 0x3b8], 1',
            0x6FC8B7: 'cmp dword ptr [ecx + 0x10a0], 0',
            0x6FC9FA: 'push 1',
            0x6FC9EE: 'jmp 0x6fcc47',
            0x6FCA07: 'push 0x111c4bc',
            0x6FCA1A: 'mov eax, dword ptr [edx + 0x88]',
            0x6FCA20: 'call eax',
            0x7154B3: 'lea ecx, [ebp + 8]',
            0x7154D7: 'lea ecx, [ebp + 0xc]',
        },
    )
    witnesses(
        c,
        {
            457983: 'button_teamshortcut',
            457985: 'textinput_teamshortcut',
            457989: 'strlen',
            457998: 'strncpy',
            458000: 'isdigit',
            458004: 'atoi',
            458044: '715470',
            458064: '136',
            469472: 'Src',
            469473: 'a2',
        },
    )
    lines = table('t', '試值', '取到', '結果', '給 715470')
    for t in range(5):
        for g, h in ((0, 0), (1, 0), (1, 7)):
            for sample in ('', '0000', '0024', '3a', '01234', '1234a', ' 42'):
                prefix, result, k, v = shortcut(t, sample, g, h)
                record('lobby-numbers', t, g, h, sample, prefix, result, k, v, int(result != 'CLUB_022'))
                if not g and (t == 0 or sample == '0024'):
                    lines.append(
                        row(
                            t,
                            f'`{sample}`' if sample else '空',
                            f'`{prefix}`' if prefix else '–',
                            result,
                            '–' if k is None else f'{k}, {v}',
                        )
                    )
    return [
        '## 左下「入場」用輸入值，不用選框',
        '',
        '兩份[面板](lobby-panel.md)的 #15 `textinput_teamshortcut` 都寫 maxchar=4。v10 命中 #16 `button_teamshortcut` 時在群組查 #15，先看長度，超過 4 只複製前 4 B，再逐 byte 查 `isdigit`，通過才 `atoi`，還要結果非負。下表只用 ASCII，長例測函式，不推定實際打得進第 5 碼。',
        *lines,
        '',
        '- t 是 L+644。團體分支（1、3、4）另有 G+5708=1 且 G+4256=0 的 022 提示。`715470 → 715518` 以兩個 4 B 交 7107。與[右鍵檢查](lobby-selection.md)的 6044 同樣是 4、4，卻不是同一個 ID，也不用名單取鍵。',
        '- `6FCA20` 傳空字串給輸入框 +136；空輸入、數字不合、到達 `715470` 後都有這個呼叫。球隊的 022 提示路徑則在 `6FC9EE` 直接跳過。`lobby-numbers.tsv` 的 callsClear 記的是有無該呼叫。',
    ]


def other_callers(c, sc):
    """Check the chat command and its argument independently of the four-byte button examples."""
    code = c.asm(0x702D30)
    for pc, name in ((0x702D6F, 'textinput_chat'), (0x705B01, 'go')):
        i = next(j for j, z in enumerate(code) if z[0] == pc)
        require(code[i][1:] == ('call', '0xfe0dc6') and arguments(c, code, i, 2) == (None, name), name)
    key, line, label = message(c, sc, 0x705B18, 462670)
    require(key == 'T_INFO_DATA_239' and label == '直接進入', 'chat command label')
    instructions(
        c,
        {
            0x70464E: 'push 0x20',
            0x704654: 'call 0xfe0f9e',
            0x7051C4: 'cmp ecx, 0xe',
            0x7051FA: 'call 0xfe0e6e',
            0x705B46: 'call 0xfe0dc6',
            0x705C93: 'add edx, 1',
            0x705C97: 'call 0xfe0cac',
            0x705CA5: 'cmp dword ptr [ebp - 0x6184], 0x31',
            0x705CAC: 'jle 0x705cc2',
            0x705CDA: 'call 0xfe0e6e',
            0x705D1D: 'cmp eax, 0x30',
            0x705D30: 'cmp edx, 0x39',
            0x705EFA: 'call 0xfe0e80',
            0x705F0F: 'jl 0x7060fc',
            0x705F2B: 'push 0',
            0x7060EF: 'push 1',
        },
    )
    witnesses(
        c,
        {
            461662: 'textinput_chat',
            462182: 'strchr(Str, 32)',
            462460: 'v520 - Str - 1 <= 14',
            462668: 'strcmp(v493, "go")',
            462715: 'strlen(v520 + 1)',
            462716: '<= 49',
            462721: 'String[i] < 48 || String[i] > 57',
            462790: 'atoi(String)',
            462795: '715470(0, v492)',
            462826: '715470(1, v492)',
        },
    )
    return [
        '### 同一個查詢的另外三個入口',
        '',
        '`715470` 有六個直接呼叫。#16 占三個；`6F73C8` 來自 [7077](lobby-actions.md)，用第二、三欄，不讀輸入框。另兩個在聊天欄 v17 `702D30`。',
        '',
        f'聊天欄先比 `textinput_chat`，命令名則比 `go` 或 `{key}` 對應的文字（台版 L{line}「{label}」）。L462460 的 14 是命令名的長度限制；L462715–462721 對空格後的字串另比 **49 B**，超過就不走這條數字分支，不會像 #16 那樣只取前 4 B。',
        '',
        '逐 byte 比 48…57，`atoi` 後還查非負。`705F33 / 7060F7` 給的第一值分別是 0、1，未見這段程式給 2 的呼叫。不能由 49 推出整個聊天欄的上限或有效房號的範圍。',
    ]


def fields(c, routes, record):
    pc, _ = received(
        c, routes, 'Lobby', 7108, 0x71A320, [('↻' if i in LOOPS else '') + str(v) for i, v in enumerate(WIDTHS)]
    )
    instructions(
        c,
        {
            0x71A39C: 'cmp dword ptr [ebp - 0x24], 0',
            0x71A3A2: 'cmp dword ptr [ebp - 0x24], 2',
            0x71A3AC: 'cmp dword ptr [ebp - 0x20], 0',
            0x71A3BC: 'call 0x5a5f90',
            0x71A527: 'mov dword ptr [ebp - 0xe0], 0',
            0x71A548: 'cmp edx, dword ptr [ebp - 0xa0]',
            0x71A54E: 'jae 0x71a5cd',
            0x71A5C8: 'jmp 0x71a533',
            0x71AA2E: 'cmp dword ptr [ebp - 0x24], 1',
            0x71AA32: 'jne 0x71b02b',
            0x71AA38: 'cmp dword ptr [ebp - 0x20], 0',
            0x71AA3C: 'jne 0x71ae2c',
        },
    )
    data = copies(c, 0x71A320, WIDTHS, LOOPS)
    # The same relative destinations in automatic storage, *not* evidence that a node was inserted.
    offsets = {}
    for op, fn, repeat in [(3002, 0x709E00, 1), (8002, 0x719430, 5)]:
        records = copies(c, fn, LIST_WIDTHS[op], LIST_LOOPS[op])
        offsets[op] = {
            r.offset - records[5].offset + d * r.step: r.width
            for r in records[5:-1]
            for d in range(repeat if r.step else 1)
        }
    lines = table('首值', '合併前的 index', '固定部分（寬）', '每人', '讀到 B', '列表中的對照')
    for i, (r, local) in enumerate(zip(data, FIELDS, strict=True)):
        arm = '*' if i < 2 else '0/2' if i < 17 else '1'
        steps = path(int(i >= 17), 0, 1)
        start = sum(WIDTHS[j] for j in steps[: steps.index(i)])
        if local is not None:
            base = 2 if i < 17 else 17
            op = 3002 if base == 2 else 8002
            require(r.offset - data[base].offset == local and offsets[op][local] == r.width, f'7108/row {i}')
        record(
            'lobby-lookup',
            f'{pc:X}',
            '71A320',
            i,
            f'{r.pc:X}',
            r.line,
            arm,
            start,
            10 if i in LOOPS else 0,
            r.width,
            r.offset,
            local,
            r.step,
        )
    require(set(offsets[3002]) - set(FIELDS[2:17]) == {160, 164}, '7108 first room iteration')
    require(
        set(offsets[8002]) - set(FIELDS[17:]) == {88, 74, 64, 76, 66, 98, 96, 92}, '7108 missing team fields'
    )
    lines.append(row('0、2', '0…16', csv(WIDTHS[:14]), '4,2,4', '91+10n', '3002 的 99+10n'))
    lines.append(row('1', '0,1,17…28', csv(WIDTHS[:2] + WIDTHS[17:]), '–', 86, '8002 的 101'))
    return [
        '## 另讀 7108：相同位移，少了哪些欄',
        '',
        '`7108` 有多個接收層。這裡限定 Lobby `6F4CB3 → 71A320`。先讀兩個 4 B，首值選分支，只有次值 0 才會有下表的後續複製。index 是 `lobby-lookup.tsv` 按 VA 從零編，並非同一路徑。',
        *lines,
        '',
        '以兩個分支各自的第一個細節目的地為 +0，對齊[列表的列位移](lobby-lists.md)。只對照位置和寬，不代表插入列表。',
        '',
        '- 首 0、2：輸入 +62 到列 +56 是鍵；+66 到列 +60 是 n。**少了列 +160、+164 的兩個 4 B**，人員組從輸入 91 開始而非 99。本機仍步進 12；例 n=2，`91+20=111`，不是 119。',
        '- 首 1：多一個 4 B 頭，但沒有 +88（4 B），只複製三對短值而非五對，最後沒有 +98、+96、+92。多讀 4 B，少讀 4、8、7 B，故 `101+4−4−8−7=86`。狀態在輸入 +78、列 +84。',
        '- `lobby-details.tsv` 展開 n=0…6，`71A548 / 71A54E` 是無號比較及離開條件，回跳在 `71A5C8`。六人是測例選擇，不是由跳轉推得的界限。',
    ]


def decisions(c, sc, record):
    instructions(
        c,
        {
            0x71A5CD: 'cmp dword ptr [ebp - 0xdc], 3',
            0x71A678: 'cmp dword ptr [ebp - 0xdc], 2',
            0x71A71E: 'movsx edx, word ptr [ebp - 0x94]',
            0x71A725: 'cmp edx, -1',
            0x71A728: 'je 0x71a817',
            0x71A753: 'movsx ecx, word ptr [ebp - 0x92]',
            0x71A760: 'sub ecx, dword ptr [edx + 0x108c]',
            0x71A767: 'call 0xfe1118',
            0x71A76F: 'movsx ecx, word ptr [ebp - 0x94]',
            0x71A776: 'cmp eax, ecx',
            0x71A778: 'jle 0x71a817',
            0x71A828: 'jne 0x71a876',
            0x71A82A: 'mov edx, dword ptr [ebp - 0xa4]',
            0x71A90E: 'push 2',
            0x71A966: 'cmp dword ptr [ebp - 0x20], -1',
            0x71A9DE: 'cmp dword ptr [ebp - 0x20], -0x14',
            0x71ABAA: 'cmp dword ptr [ebp - 0x100], -1',
            0x71AC51: 'cmp dword ptr [ebp - 0x100], 2',
            0x71AD04: 'jne 0x71ad44',
            0x71AD06: 'push 0',
            0x71AD08: 'mov eax, dword ptr [ebp - 0x154]',
            0x71ADDC: 'push 5',
            0x71AE2C: 'cmp dword ptr [ebp - 0x20], -1',
            0x71AED0: 'cmp dword ptr [ebp - 0x20], -5',
            0x71AFE0: 'cmp dword ptr [ebp - 0x20], -0x14',
        },
    )
    calls(
        c,
        {
            0xFE0CAC: (0x71A81E, 0x71ACFA),
            0x7127C0: (0x71A843,),
            0x712AE0: (0x71AD15,),
            0x847FF0: (0x71A916, 0x71ADE4),
            0x848030: (0x71A92F, 0x71ADFD),
        },
    )
    witnesses(
        c,
        {
            471451: 'v89 == -1',
            471453: 'labs',
            471455: 'strlen',
            471462: 'v79, 2',
            471469: '7127C0',
            471607: '== -1',
            471643: 'strlen',
            471650: 'v72, 5',
            471656: '712AE0',
        },
    )
    captions = {}
    for condition, pc, n, tag in LABELS:
        key, line, value = message(c, sc, pc, n)
        require(key == 'T_MSG_' + tag, 'shortcut text key')
        record('lobby-number-text', condition, f'{c.fn_at(pc):X}', f'{pc:X}', n, key, line, value)
        captions[tag] = value
    lines = table('首值', '次值', '狀態', '非空', '+72', 'G+4236', 'B', '去向或文案')
    for first in (0, 2, 1, 3):
        room = first in (0, 2)
        for second in (0, -1, -5, -20):
            if second or first == 3:
                cases = [(None,) * 4]
            elif room:
                cases = [
                    (state, b, d, l)
                    for state in (0, 1, 2, 3)
                    for b in (0, 1)
                    for d, l in ((-1, 6), (3, 16), (3, 15))
                ]
            else:
                cases = [(state, b, None, None) for state in (-1, 0, 1, 2) for b in (0, 1)]
            for state, nonempty, d, level in cases:
                for n in range(7) if level is not None else (None,):
                    steps = path(first, second, n or 0)
                    width = sum(WIDTHS[j] for j in steps)
                    require(
                        width == (91 + 10 * n if n is not None else 86 if state is not None else 8),
                        'shortcut length',
                    )
                    center = 19 if level is not None else None
                    result = outcome(first, second, state, nonempty, d, center, level)
                    record(
                        'lobby-details',
                        first,
                        second,
                        n,
                        state,
                        nonempty,
                        d,
                        center,
                        level,
                        csv(steps),
                        len(steps),
                        width,
                        result,
                    )
                    if (
                        (n == 2 and state == 1 and d == 3 and (first == 2 or not nonempty))
                        or (first == 1 and state in (1, 2) and not nonempty)
                        or (first in (0, 1) and second == -1)
                    ):
                        lines.append(
                            row(
                                first,
                                second,
                                *('–' if v is None else v for v in (state, nonempty, d, level)),
                                width,
                                captions.get(result, result),
                            )
                        )
    return [
        '## 狀態 2 有兩種文案',
        '',
        '下表房間例取 n=2、列 +74=19，非空指第二字串非空。`18:n` 是提案開 18 並給 +188 值 n。',
        *lines,
        '',
        '- 首 0、2 且次 0 時先看列首狀態 3／2，分別給 042／043。否則列 +72 為 −1，或 `abs(列+74 − G+4236) ≤ 列+72` 才續查字串；未過給 037。首 2 的這一支也給 `7127C0` 或 18:2，不是[練習列雙擊](lobby-selection.md)的 `7131B0` 或 18:7。',
        '- 首 1 且次 0 看列 +84，−1／2 給 042／045，其餘才看字串。**狀態 1** 在這一支仍可能叫 `712AE0`，但 `706E70` 用選列指標時先擋了 1。',
        '- `lobby-number-text.tsv` 列 12 個提示位置。勿混淆次值 −1 和列狀態 −1。首值 0、1、2 的次值 −20 都有錦標賽提示；首值 1 的 −5 則是不同球隊。沒有假定每次送 7107 都收到 7108。',
    ]


def report(c, sc, routes, record, check):
    lines = [
        '# 直接輸入球局號碼｜7107 的入口與 7108 的兩種細節',
        '',
        '[頻道與大廳](../lobby.md) · [按格](lobby-selection.md) · [按鈕](lobby-quick.md) · [列表欄位](lobby-lists.md)',
        '',
    ]
    for section in (
        numbers(c, sc, record),
        other_callers(c, sc),
        fields(c, routes, record),
        decisions(c, sc, record),
    ):
        lines.extend([*section, ''])
    publish('lobby-shortcut.md', lines, check)
