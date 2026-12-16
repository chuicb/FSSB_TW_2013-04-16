"""List tail, count projection, drag release, wheel and arrows on factory 2."""

from client import instructions, publish, require, row, table
from creation_ui import csv, received, witnesses
from lobby_queries import ALT, PRACTICE, QUERIES, ROOM, TEAM
from lobby_ui import calls, screen, sends, viewport
from ui_calls import FIND_GROUP, arguments

TABLES = {
    'lobby-tail': 'id mode alt G5708 afterVA argument prevNext32 scroll36 countId',
    'lobby-counts': 'id first sendVA byte result viaVA function copies current total',
    'lobby-pages': 'tab G5708 trigger pageField modeField source count old input cursor commit function direction',
    'lobby-wheel': 'step highWord count L360 before delta after next compare',
}


def page_target(tab, g):
    if tab in (1, 3, 4):
        return 580, 652 if g == 1 else 648, ALT if g == 1 else TEAM
    require(tab in (0, 2), 'Lobby page tab')
    return 572, 648, PRACTICE if tab == 2 else ROOM


def release(now, cursor, commit):
    if not commit or now == cursor:
        return None
    return 1 if cursor > now else -1


def wheel(counter, high, count, old):
    """One qualifying event on the list, not on a chat widget. high is already signed."""
    require(-32768 <= high <= 32767 and 0 <= counter <= 5, 'room wheel example')
    if counter:
        return None, old, (counter + 1) % 6
    delta = -(abs(high) // 120) if high >= 0 else abs(high) // 120
    return delta, viewport(count, old, old + delta, 1), 1


def tail(c, record):
    instructions(
        c,
        {
            0x70B4E1: 'mov edx, dword ptr [ecx + 0x164c]',
            0x719F49: 'mov edx, dword ptr [ecx + 0x164c]',
            0x70B4FC: 'mov ecx, dword ptr [eax + 0x28c]',
            0x70B516: 'mov eax, dword ptr [edx + 0x288]',
            0x70B560: 'cmp dword ptr [eax + 0x288], 2',
            0x70B56F: 'cmp dword ptr [ecx + 0x288], 6',
            0x70B57E: 'cmp dword ptr [edx + 0x288], 0xa',
            0x719FC8: 'cmp dword ptr [eax + 0x288], 2',
            0x719FD7: 'cmp dword ptr [ecx + 0x288], 6',
            0x719FE6: 'cmp dword ptr [edx + 0x288], 0xa',
            0x70B587: 'push 0',
            0x70B58F: 'mov ecx, dword ptr [eax + 0x158]',
            0x70B5A5: 'mov eax, dword ptr [edx + 0x24]',
            0x70B5B6: 'mov eax, dword ptr [edx + 0x20]',
            0x70B5C5: 'mov eax, dword ptr [edx + 0x20]',
            0x70B5CA: 'push 1',
            0x70B5E6: 'mov eax, dword ptr [edx + 0x24]',
            0x719FEF: 'push 0',
            0x719FF7: 'mov ecx, dword ptr [eax + 0x158]',
            0x71A00D: 'mov eax, dword ptr [edx + 0x24]',
            0x71A01E: 'mov eax, dword ptr [edx + 0x20]',
            0x71A02D: 'mov eax, dword ptr [edx + 0x20]',
            0x71A032: 'push 1',
            0x71A04E: 'mov eax, dword ptr [edx + 0x24]',
        },
    )
    calls(
        c,
        {
            0x7206B0: (0x70B509, 0x719F71),
            0x71F650: (0x70B523, 0x719F8B),
            0x709BA0: (0x70B5F6,),
            0x709D20: (0x71A059,),
        },
    )
    witnesses(
        c,
        {
            465301: '5708',
            465307: '== 10',
            465315: '344',
            465317: '709BA0',
            471165: '5708',
            471171: '== 10',
            471179: '344',
            471181: '709D20',
        },
    )
    for op, fn, sites, targets in [
        (3002, 0x709E00, (0x70B539, 0x70B552), (0x71F650, 0x7206B0)),
        (8002, 0x719430, (0x719FA1, 0x719FBA), (0x71F650, 0x7206B0)),
    ]:
        code = c.asm(fn)
        names = [
            arguments(c, code, i, 1)[0]
            for i, (pc, o, z) in enumerate(code)
            if pc in sites and (o, z) == ('call', hex(FIND_GROUP))
        ]
        require(names == ['button_room_prev', 'button_room_next'], 'page buttons')
        for m in range(1, 13):
            on = int(m not in (2, 6, 10))
            for g, a in ((0, None), (1, 0), (1, 1), (1, 2), (1, 3)):
                record(
                    'lobby-tail',
                    op,
                    m,
                    a,
                    g,
                    f'{targets[g]:X}',
                    a if g else m,
                    on or None,
                    on,
                    3450 if op == 3002 else 3460,
                )
    return [
        '## 頁數查詢不在 case 4 內',
        '',
        '進入 `709E00 / 719430` 的主體才有此段，見 L465301–465317 / L471165–471181。兩個 switch 都在前面結束。可走到這裡的臂不只 case 4，入口就返回的路則不在內。',
        '',
        '1. G+5708=1 叫 `7206B0(a)`，否則 `71F650(m)`。a=L+652，m=L+648。',
        '2. 查前／後鍵，再看的是 **m 原欄位**：2、6、10 只見捲軸 +36(0)；其餘對兩鍵 +32(1)，捲軸 +36(1)。`lobby-tail.tsv` 的 prevNext32 空白代表沒呼叫，不等於傳 0。',
        '3. 最後分別到 `70B5F6 → 709BA0`、`71A059 → 709D20`。**關捲軸不會單獨略過這兩個呼叫。** 即使[按鈕](lobby-actions.md)把 4、8、12 當成 2、6、10 畫，這裡仍按 4、8、12 走另一支。',
    ]


def counts(c, routes, record):
    sends(c, {0x709C2C: (3450, 1), 0x709DA8: (3460, 1)})
    calls(
        c,
        {
            0x718500: (0x709B75, 0x709CF5),
            0x7186F0: (0x709B91, 0x709D11),
            0xC3EF00: (0x718704,),
            0xC3EF20: (0x718714,),
            0xC3EF40: (0x718724,),
            0xC3EF60: (0x718736,),
            0xC3F730: (0xC3F027,),
        },
    )
    instructions(
        c,
        {
            0x70B5EB: 'movzx ecx, byte ptr [ebp - 0x24]',
            0x709BBD: 'mov al, byte ptr [ebp + 8]',
            0x709BC0: 'add al, 1',
            0x709BEB: 'lea edx, [ebp + 8]',
            0x709D3D: 'mov byte ptr [ebp - 9], 1',
            0x709D67: 'lea ecx, [ebp - 9]',
            0x709B34: 'add eax, 1',
            0x709B43: 'add edx, 0x240',
            0x709CB4: 'add eax, 1',
            0x709CC3: 'add edx, 0x248',
            0x709B7D: 'mov ecx, dword ptr [eax + 0x240]',
            0x709B87: 'mov eax, dword ptr [edx + 0x23c]',
            0x709CFD: 'mov ecx, dword ptr [eax + 0x248]',
            0x709D07: 'mov eax, dword ptr [edx + 0x244]',
            0x7186FE: 'mov ecx, dword ptr [ecx + 0x158]',
            0x718709: 'push 1',
            0x718719: 'push 1',
            0x718730: 'mov ecx, dword ptr [edx + 0x158]',
            0xC3EF8E: 'je 0xc3f024',
            0xC3EF9E: 'je 0xc3f024',
            0xC3F01E: 'mov dword ptr [eax + 0xb4], ecx',
        },
    )
    witnesses(
        c,
        {
            464630: 'a2 + 1',
            464646: 'Src + 1',
            464657: 'a2 + 1',
            464674: 'v0 = 1',
            470504: '86',
            470507: 'a2',
            1076948: 'v8',
            1076962: 'v4',
        },
    )
    lines = table('送 ID', '3002 首值', '送點', 'byte', '另查收 ID', '讀點 1、4', '頁 L+', '數量 L+')
    for op, first, pc, value, rx, fn, page in [
        (3450, 0, 0x709C2C, 1, 3451, 0x709B10, 572),
        (3450, 1, 0x709C2C, 2, 3451, 0x709B10, 572),
        (3460, None, 0x709DA8, 1, 3461, 0x709C90, 580),
    ]:
        via, sites = received(c, routes, 'Lobby', rx, fn, ['1', '4'])
        trace = csv(f'{n:X}' for n in sites)
        record('lobby-counts', op, first, f'{pc:X}', value, rx, f'{via:X}', f'{fn:X}', trace, page, page + 4)
        lines.append(row(op, first if first is not None else '–', f'{pc:X}', value, rx, trace, page, page + 4))
    return [
        '## 查詢一個 byte，收端是兩個讀點',
        *lines,
        '',
        '3450 用 3002 首欄低 byte 加一，3460 用常數 1。對應位置是依頁欄和用途並列，不假定伺服器回覆次序。3451、3461 的 Lobby 讀者在 C 只顯出 `a2+1` 的 DWORD；PE 各有先複製 1 B 到區域變數，再 4 B 到 L+576 / +584。未見用第一個 byte 挑頁欄。',
        '',
        '兩支都先 `718500` 更新選框，才 `7186F0(頁,數量)`。後者對同一個 L+344 捲軸設數量、視窗 1、步距 1、目標頁。`C3EF60` 在數量為 0 時不覆寫游標 +180；數量為正，限制到 0…數量−1。例：傳入頁 7、數量 3，游標取 2，**未見把 2 寫回頁欄**。',
    ]


def pages(c, record):
    instructions(
        c,
        {
            0xC3F0EA: 'mov eax, dword ptr [eax + 0xb4]',
            0xC3FA9A: 'mov eax, dword ptr [eax + 0xb8]',
            0x6FA3DC: 'push 0',
            0x6FA3E9: 'mov byte ptr [ecx + 0x16c], 1',
            0x6F8111: 'movzx ecx, byte ptr [eax + 0x16c]',
            0x6F811C: 'push 1',
            0x6F812F: 'mov byte ptr [edx + 0x16c], 0',
            0x6FA440: 'mov eax, dword ptr [edx + 0x23c]',
            0x6FA472: 'mov edx, dword ptr [ecx + 0x244]',
            0x6FA48C: 'mov edx, dword ptr [ecx + 0x23c]',
            0x6FA4B2: 'jmp 0x6fa5c6',
            0x6FA4B7: 'movzx eax, byte ptr [ebp + 8]',
            0x6FA4BF: 'jmp 0x6fa5c6',
            0x6FA4D3: 'mov dword ptr [ebp - 0xc], 0xffffffff',
            0x6FA4E4: 'mov dword ptr [ebp - 0xc], 1',
            0x6FA559: 'mov ecx, dword ptr [eax + 0x164c]',
            0x6FA562: 'cmp dword ptr [ebp - 0x14], 1',
            0x6FBD7D: 'mov ecx, dword ptr [eax + 0x164c]',
            0x6FBEDB: 'mov edx, dword ptr [ecx + 0x164c]',
        },
    )
    calls(
        c,
        {
            0xC3FA90: (0x6FA5F7,),
            0xC3F0E0: (0x6FA422,),
            0x6FA410: (0x6FA3E1, 0x6F8124, 0x6F8405),
            0xC3A6A0: (0x6F8106,),
            ROOM: (0x6FA50C, 0x6FBD17, 0x6FBE75),
            TEAM: (0x6FA599, 0x6FBDE3, 0x6FBF41),
            ALT: (0x6FA57D, 0x6FBDB7, 0x6FBF15),
            PRACTICE: (0x6FA5C1, 0x6FBE1E, 0x6FBF7C),
        },
    )
    witnesses(
        c,
        {
            457176: 'a2 != 0',
            457180: 'else',
            457181: '-1',
            457184: '== 4',
            457186: '5708',
            457774: 'button_room_prev',
            457797: 'button_room_next',
            456204: '364',
            456207: '364',
        },
    )
    lines = table('L+644', 'G+5708', '頁欄', '模式欄', '函式', 'ID')
    for t in range(5):
        for g in (0, 1):
            field, source, fn = page_target(t, g)
            lines.append(row(t, g, field, source, f'{fn:X}', QUERIES[fn][0]))
            for count, old, now, permit in [
                (0, 2, 0, 1),
                (3, 0, 7, 1),
                (5, 2, 2, 1),
                (4, 1, -1, 1),
                (5, 0, 1, 0),
            ]:
                cursor = viewport(count, old, now, 1)
                d = release(now, cursor, permit)
                record(
                    'lobby-pages',
                    t,
                    g,
                    'scroll',
                    field,
                    source,
                    '6FA410',
                    count,
                    old,
                    now,
                    cursor,
                    permit,
                    f'{fn:X}' if d else None,
                    d,
                )
            for now, d in [(0, -1), (2, 1)]:
                record(
                    'lobby-pages',
                    t,
                    g,
                    'prev' if d < 0 else 'next',
                    field,
                    source,
                    '6FA610',
                    None,
                    None,
                    now,
                    now + d,
                    None,
                    f'{fn:X}',
                    d,
                )
    return [
        '## 游標變了還不一定查詢',
        *lines,
        '',
        '- v0 `6FA5D0` 看捲軸 +184。v1 `6FA3C0` 呼叫 `6FA410(0)`，再設 L+364=1。v53 `6F7F50` 的 0x202 臂在 `C3A6A0` 後看 L+364，非零才呼 `6FA410(1)` 並清回 0。',
        '- `6FA410` 比較頁欄與捲軸 +180。相同或參數為零就不往下；否則游標較大取方向 1，較小取 −1。`lobby-pages.tsv` 的 scroll 例先代 `7186F0` 再獨立假設進這個比較，不表示前者直接呼叫後者。',
        '- v10 `button_room_prev / next` 則直接傳頁欄減／加 1。起點 0、按上一頁時，呼叫參數仍是 −1。但該參數[未必會用](lobby-queries.md)，也不代表按鈕當時可點。',
    ]


def wheels(c, record):
    screen(c, 2, 'Lobby', {0: 0x6FA5D0, 1: 0x6FA3C0, 53: 0x6F7F50})
    require(
        c.u32(0x6F9ED0 + 4) == 0x6F80BF and c.u32(0x6F9ED0 + 9 * 4) == 0x6F820E, 'Lobby pointer event table'
    )
    require(c.u32(0x10C0A9C + 28) == 0xC40030, 'scroll v7')
    instructions(
        c,
        {
            0xC3EC58: 'mov dword ptr [eax], 0x10c0a9c',
            0x6F7FC6: 'sub ecx, 0x201',
            0x6F7FE5: 'jmp dword ptr [edx*4 + 0x6f9ed0]',
            0x6EEE8E: 'mov dword ptr [eax + 0x168], 0',
            0x6F8353: 'cmp ecx, dword ptr [eax + 0xec]',
            0x6F8364: 'cmp eax, dword ptr [edx + 0x158]',
            0x6F83A0: 'cmp dword ptr [edx + 0x168], 0',
            0x6F83C5: 'movsx eax, word ptr [ebp - 0x18]',
            0x6F83CA: 'mov ecx, 0x78',
            0x6F83CF: 'idiv ecx',
            0x6F83D9: 'neg edx',
            0x6F83F8: 'mov eax, dword ptr [edx + 0x1c]',
            0x6F83FD: 'push 1',
            0x6F8410: 'cmp dword ptr [ecx + 0x168], 5',
            0x6F841F: 'mov dword ptr [edx + 0x168], 0',
            0x6F8437: 'add ecx, 1',
            0x6F8440: 'mov dword ptr [edx + 0x168], ecx',
        },
    )
    calls(
        c, {0xC4A190: (0x6F823B, 0x6F8254), 0xC3F0E0: (0xC4003C,), 0xC3EF60: (0xC4004E,), 0xC3F730: (0xC40056,)}
    )
    witnesses(
        c, {456241: 'case 9u', 456273: 'v222', 456278: '== 0', 456283: '-120', 456286: '< 5', 1077586: 'C3EF60'}
    )
    count = 4
    counter = 0
    pos = 2
    lines = table('合格事件', '高字', 'L+360 前', '捲動量', '游標前→後', 'L+360 後', '進比較')
    for step, high in enumerate([120] + [-240] * 6 + [120] * 5 + [60], 1):
        delta, new, next_counter = wheel(counter, high, count, pos)
        record('lobby-wheel', step, high, count, counter, pos, delta, new, next_counter, int(delta is not None))
        if step in (1, 2, 6, 7, 13):
            lines.append(
                row(
                    step,
                    high,
                    counter,
                    delta if delta is not None else '–',
                    f'{pos}→{new}',
                    next_counter,
                    '是' if delta is not None else '否',
                )
            )
        counter = next_counter
        pos = new
    return [
        '## 滾輪：只在計數為 0 時處理',
        '',
        'v53 的 0x20A 臂排除聊天等分支後，比對 L+236、+344、前／後鍵。命中時計數 L+360 從 0 加到 5，原為 5 就改 0。只有原為 0 的一步才將有號高字除 120、向零截斷、取負，送捲軸 +28 `C40030`，再進 `6FA410(1)`。下表固定數量 4，起始游標 2，未插入其他寫入。',
        *lines,
        '',
        '這裡數的是符合該分支的事件，不是毫秒或幀數。即使第 13 步捲動量為零，仍有進比較；比較的另一側是頁欄，不能只看捲軸是否有動。',
    ]


def report(c, sc, routes, record, check):
    lines = [
        '# 大廳分頁｜頁欄、數量和捲軸',
        '',
        '[頻道與大廳](../lobby.md) · [列表](lobby-lists.md) · [面板](lobby-panel.md) · [查詢值](lobby-queries.md) · [按鈕](lobby-actions.md)',
        '',
    ]
    for section in (tail(c, record), counts(c, routes, record), pages(c, record), wheels(c, record)):
        lines.extend([*section, ''])
    publish('lobby-pages.md', lines, check)
