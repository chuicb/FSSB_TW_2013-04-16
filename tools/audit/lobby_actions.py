"""Room-view selection, refresh or filter actions, and the control updates that are not clicks."""

import lobby_switches
from client import instructions, publish, require, row, table
from creation_ui import received, witnesses
from lobby_panel import CAPTIONS, PAGES
from lobby_queries import ALT, PRACTICE, QUERIES, ROOM, TEAM, call_sites
from lobby_ui import CLASSIC, SHOWTIME, calls, panel, screen, sends

TABLES = {
    **lobby_switches.TABLES,
    'lobby-setup': 'pending old4760 old5713 G4760 G5713 G4764',
    'lobby-views': 'via caller group radio caption tab saved title callVA function mode page direction',
    'lobby-toggles': 'slot child caption tab G5708 m a filter callVA function mode page direction',
    'lobby-refresh': 'G5708 m a clickVA v50VA fillVA',
}
# Each tuple is indexed by L+644, not radio index. C and PE both checked via call_sites.
VIEWS = {
    0x6EE640: ('v41', (0x6EF210, 0x6EF1D2, 0x6EF24E, 0x6EF12D, 0x6EF150)),
    0x6F6950: ('8281', (0x6F6AC5, 0x6F6A93, 0x6F6AF7, 0x6F6A12, 0x6F6A2F)),
    0x701D30: ('v13', (0x701FBE, 0x701FFB, 0x702038, 0x702106, 0x7021AA)),
    0x7083E0: ('3008', (0x708A19, 0x708A63, 0x708AAA)),
    0x708AE0: ('8006', (0x70958D, 0x7095E0, 0x709630)),
}


def setup(pending, current, old):
    """Only G+4760/+5713/+4764 on the local v41 entry path."""
    if pending == -1:
        return current, old, pending
    return pending, {0: 0, 1: 0, 2: 1}.get(pending, old), -1


def change(radio, current, g5708, club=False):
    """Successful branch of v13 for already-resolved radio values; None means no switch."""
    if club:
        return (4 if radio else 3) if g5708 == 1 else None
    require(radio in range(3), 'room-view child')
    tab = (1, 0, 2)[radio]
    return None if g5708 == 1 or current == tab else tab


def refresh(m, a, g5708, *, tick=False):
    if g5708 == 1:
        if a in (1, 3):
            return ALT
    elif m in (2, 6, 10) or (not tick and m in (4, 8, 12)):
        return (ROOM, TEAM, PRACTICE)[(m - 1) // 4]
    return None


def filter_target(m, value):
    if value == 4 and m in (1, 2, 5, 6, 9, 10):
        return m + 2
    if value == 0 and m in (3, 4, 7, 8, 11, 12):
        return m - 2
    return None


def opening(c, routes, record):
    screen(c, 2, 'Lobby', {13: 0x701D30, 41: 0x6EE640, 50: 0x6F37B0, 56: 0x6F6950})
    for op, fn in ((8280, 0x6F67F0), (8281, 0x6F6950)):
        received(c, routes, 'Lobby', op, fn, [])
    instructions(
        c,
        {
            0x6EE68E: 'mov dword ptr [ecx + 0x164c], 0',
            0x6EE6B1: 'mov dword ptr [eax + 0x1284], 0',
            0x6EE6BB: 'cmp dword ptr [0x11b6840], 0',
            0x6EE6CA: 'mov dword ptr [ecx + 0xbc], 1',
            0x6EE6DC: 'mov dword ptr [edx + 0xbc], 0',
            0x6EE720: 'mov edx, dword ptr [ecx + 0x129c]',
            0x6EE729: 'cmp dword ptr [ebp - 0x18], -1',
            0x5A79DD: 'mov dword ptr [eax + 0x1298], ecx',
            0x5A79FD: 'mov dword ptr [eax + 0x129c], ecx',
            0x6EE7C2: 'mov byte ptr [eax + 0x1651], 0',
            0x6EE7F6: 'mov byte ptr [ecx + 0x1651], 0',
            0x6EE82A: 'mov byte ptr [eax + 0x1651], 1',
            0x6EE831: 'push -1',
            0x6EE892: 'mov dword ptr [eax + 0x584], 0xffffffff',
            0x6EEB93: 'mov dword ptr [ecx + 0x288], 0',
            0x6F6818: 'mov byte ptr [0x11b140f], 0',
            0x6F6854: 'mov dword ptr [eax + 0x288], 0',
            0x6F6959: 'mov byte ptr [0x11b140f], 1',
            0x6F69A1: 'mov edx, dword ptr [ecx + 0x164c]',
            0x6F69AA: 'cmp dword ptr [ebp - 0x10], 0',
            0x6EF0A4: 'mov edx, dword ptr [ecx + 0x164c]',
            0x6EF0B0: 'cmp dword ptr [ebp - 0x42b4], 0',
            0x6EF18A: 'mov edx, dword ptr [ecx + 0x294]',
            0x6F6A5A: 'mov edx, dword ptr [ecx + 0x294]',
        },
    )
    calls(
        c,
        {
            0x5A79D0: (0x6EE769, 0x701E84, 0x701EAE, 0x701F63),
            0x5A79F0: (0x6EE854,),
            0x7263E0: (0x6F6828, 0x6F6844),
            0x7265E0: (0x6F6836,),
            0x7178C0: (0x6F684C,),
            0x71F650: (0x6EEC0A, 0x6F68AD),
            0x7206B0: (0x6EEBF0, 0x6F6899),
            0xC47E90: (0x6EF197, 0x6F6A64),
            0xC47E10: (0x6EF108, 0x6EF1A2, 0x6F69F3, 0x6F6A6C),
        },
    )
    witnesses(
        c,
        {
            452076: '11B6840',
            452086: 'v171',
            452090: '== (char *)1',
            452095: '== (char *)2',
            452108: '-1',
            452113: '1412',
            452222: 'button_roomview_radio',
            452223: 'button_clubview_radio',
            455388: 'T_MSG_NET_045',
        },
    )
    for pending in (-1, 0, 1, 2, 3):
        for current, old in ((2, 1), (0, 0)):
            record('lobby-setup', pending, current, old, *setup(pending, current, old))
    return [
        '## 進畫面與重開不相同',
        '',
        '以下 t / m / a 是 L+644 / +648 / +652，G 是共用物件。v41 `6EE640` 起頭先清 G+5708、+4740，把 `11B6840` 非零與否寫 L+188（用於[短值轉換](lobby-lists.md)）。讀到 G+4764 非 −1，才用 `5A79D0` 存 G+4760 並把 G+4764 設 −1。其中 0、1 清 G+5713，2 設 1。另有 G+1412=−1。這是本地讀寫，不表示上個[頻道分支](lobby-replies.md)決定所有初值。',
        '',
        'v41 後段先設 m=0 並更新一輪按鈕。另查 `8280 → 6F67F0`：清三表、叫 `7178C0`，再設 m=0 和更新按鈕；`8281 → v56 6F6950` 則有以下選頁查詢。不能僅由這兩個 ID 的相鄰性斷定連續觸發。',
    ]


def tabs(c, routes, sites, record):
    instructions(
        c,
        {
            0x701DDD: 'mov ecx, dword ptr [eax + 0x164c]',
            0x701DF0: 'je 0x70203d',
            0x701E0C: 'cmp dword ptr [edx + 0x284], 1',
            0x701E15: 'jmp 0x7027f9',
            0x701E4A: 'mov dl, byte ptr [ecx + 0x1651]',
            0x701EEB: 'cmp dword ptr [eax + 0x284], 0',
            0x701EF4: 'jmp 0x7027f9',
            0x701F30: 'cmp dword ptr [eax + 0x284], 2',
            0x701F39: 'jmp 0x7027f9',
            0x701EC9: 'mov dword ptr [edx + 0x294], 0',
            0x701F11: 'mov dword ptr [edx + 0x294], 1',
            0x701F7E: 'mov dword ptr [edx + 0x294], 2',
            0x702086: 'mov edx, dword ptr [ecx + 0x164c]',
            0x702099: 'jne 0x70223f',
            0x7020C0: 'mov dword ptr [eax + 0x284], 3',
            0x7020D2: 'mov dword ptr [ecx + 0x284], 4',
            0x6F72DA: 'cmp ecx, 3',
            0x6F731B: 'mov ecx, dword ptr [eax + 0x164c]',
            0x6F7328: 'je 0x6f73cd',
            0x6F73B2: 'mov byte ptr [edx + 0x29b], 1',
            0x6F73BD: 'movsx ecx, word ptr [ebp - 8]',
            0x70898A: 'cmp dword ptr [ebp - 0xc], 0',
            0x708994: 'cmp dword ptr [ebp - 8], 1',
            0x7089A4: 'movzx eax, byte ptr [edx + 0x29b]',
            0x708AC6: 'mov byte ptr [eax + 0x29b], 0',
            0x7094EF: 'cmp dword ptr [ebp - 0x20], 0',
            0x7094F9: 'cmp dword ptr [ebp - 0x18], 1',
            0x709509: 'movzx ecx, byte ptr [eax + 0x29b]',
            0x70964C: 'mov byte ptr [ecx + 0x29b], 0',
        },
    )
    calls(
        c,
        {
            0xC47E10: (0x701DF9, 0x701EDB, 0x701F20, 0x7020B1),
            0x718A90: (0x701FAD, 0x701FEA, 0x702027, 0x7020F5, 0x702199),
            0x715470: (0x6F73C8,),
        },
    )
    sends(c, {0x715518: (7107, 8)})
    for op, fn, widths in [
        (7077, 0x6F7270, ['2', '2', '4']),
        (3008, 0x7083E0, ['4'] * 4),
        (8006, 0x708AE0, ['4', '4', '4', '1']),
    ]:
        received(c, routes, 'Lobby', op, fn, widths)
    witnesses(
        c,
        {
            460741: '!= 1',
            460771: 'v41',
            460785: '165',
            460817: '== 1',
            460830: 'T_MSG_CHAT_004',
            460845: 'T_MSG_CHAT_005',
            455673: '== 3',
            455699: '715470',
            464100: 'v51 != 1',
            464443: 'v83 != 1',
        },
    )
    lines = table('單選', '序號', '圖文', 't', '寫 L+660', '說明圖', 'v13 函式', '模式', '頁', '方向')
    for caller, (tag, pcs) in VIEWS.items():
        for tab, pc in enumerate(pcs):
            fn, dest, args = sites[pc]
            require(fn == caller and dest == (ROOM, TEAM, PRACTICE, ALT, ALT)[tab], 'tab destination')
            radio = (1, 0, 2, 0, 1)[tab]
            group = 'roomview' if tab <= 2 else 'clubview'
            caption = PAGES[radio] if tab <= 2 else None
            saved = radio if caller == 0x701D30 and tab <= 2 else None
            title = (1, 0, 2, 0, 0)[tab]
            record(
                'lobby-views',
                tag,
                f'{caller:X}',
                group,
                radio,
                caption,
                tab,
                saved,
                title,
                f'{pc:X}',
                f'{dest:X}',
                *args,
            )
            if caller == 0x701D30:
                lines.append(
                    row(
                        group,
                        radio,
                        caption or '未見',
                        tab,
                        '–' if saved is None else saved,
                        title,
                        f'{dest:X}',
                        *args,
                    )
                )
    return [
        '## 頁籤的 0 並非 t=0',
        '',
        '這張表只列 v13 `701D30` 已決定轉頁的臂。方向是送入[查詢函式](lobby-queries.md)的參數，尚未改寫。',
        *lines,
        '',
        '- `roomview`：G+5708 ≠ 1，若 t 已相同直接返回。切到團體賽時 G+5713 非零／零分別設 G+4760 為 2／0；切練習設 0。切普通賽未見相同寫點。',
        '- `clubview`：G+5708=1，子值非零都走 t=4；表取 1 為例。這個名稱在[本機介面](lobby-panel.md)未見。',
        '- v41 後段與 8281 查 G+5708 **是否非零**，為零時用 L+660 要求單選，再讀回子值。兩者對普通、練習都傳 L+572，團體傳 L+580；不像 v13 固定傳頁 0。另兩支傳入 (a,頁,方向) 為 (0,0,0)、(2,0,1)。',
        '',
        '另見 `7077 → 6F7270` 讀 2、2、4。首值 3 且 G+5708 ≠ 1 時，第二值 0、1、2 可同時改 t 和 L+660；接著置 L+667 並叫 `715470`，將第二值有號擴成 4 與末欄用於 7107。',
        '',
        '到達 `3008` 尾段 L464100 時要第 4 欄非零且第 3 欄 ≠ 1；到達 `8006` 尾段 L464443 時則要第 2 欄非零且第 1 欄 ≠ 1。都還需 L+667 非零，才依 t=0、1、2 回到上表前三個查詢目標。兩者各有清 L+667 的寫點，不推定 `7077`、`7107` 或兩個回覆必然成對。',
    ]


def actions(c, sites, record):
    instructions(
        c,
        {
            0x6FC17A: 'cmp dword ptr [edx + 0x284], 0',
            0x6FC19C: 'cmp dword ptr [eax + 0x284], 2',
            0x6FC1D6: 'cmp dword ptr [edx + 0x284], 0',
            0x6FC1F8: 'cmp dword ptr [eax + 0x284], 2',
            0x6FC25B: 'mov ecx, dword ptr [eax + 0x164c]',
            0x6FC276: 'cmp dword ptr [edx + 0x284], 3',
            0x6FC298: 'cmp dword ptr [eax + 0x284], 4',
            0x6FC30E: 'mov ecx, dword ptr [eax + 0x164c]',
            0x6FC329: 'cmp dword ptr [edx + 0x284], 3',
            0x6FC34B: 'cmp dword ptr [eax + 0x284], 4',
            0x6FA243: 'call 0xc49590',
            0x6FA248: 'cmp eax, 4',
            0x6FA302: 'call 0xc49590',
            0x6FA307: 'test eax, eax',
        },
    )
    lines = table('子項', '圖文', 't', 'G+5708', '查詢函式', '模式參數', '取鍵時看 L+')
    for child, tab, g, pc in [
        (24, 0, None, 0x6FC18F),
        (25, 0, None, 0x6FC1EB),
        (24, 2, None, 0x6FC1B1),
        (25, 2, None, 0x6FC20D),
        (23, None, 0, 0x6FC2C0),
        (22, None, 0, 0x6FC373),
        (23, 3, 1, 0x6FC28B),
        (22, 3, 1, 0x6FC33E),
        (23, 4, 1, 0x6FC2AD),
        (22, 4, 1, 0x6FC360),
    ]:
        caller, dest, args = sites[pc]
        label = CAPTIONS[child][0]
        require(caller == 0x6FA610 and args[1:] == ('0', '1'), 'toggle arguments')
        record('lobby-toggles', 10, child, label, tab, g, None, None, None, f'{pc:X}', f'{dest:X}', *args)
        lines.append(
            row(
                child,
                label,
                tab if tab is not None else '–',
                g if g is not None else '–',
                f'{dest:X}',
                args[0],
                QUERIES[dest][2],
            )
        )
    for value, modes, pcs in [
        (4, (6, 2, 10, 5, 1, 9), (0x6FA266, 0x6FA285, 0x6FA2A1, 0x6FA2BD, 0x6FA2D9, 0x6FA2F5)),
        (0, (8, 4, 12, 7, 3, 11), (0x6FA324, 0x6FA343, 0x6FA35F, 0x6FA37B, 0x6FA397, 0x6FA3B3)),
    ]:
        for m, pc in zip(modes, pcs, strict=True):
            caller, dest, args = sites[pc]
            require(caller == 0x6FA220 and args == (str(filter_target(m, value)), '0', '1'), 'filter arguments')
            record(
                'lobby-toggles',
                12,
                None,
                'Filter_new',
                None,
                None,
                m,
                None,
                value,
                f'{pc:X}',
                f'{dest:X}',
                *args,
            )
    return [
        '## 點全部和點待機',
        '',
        'v10 `6FA610` 中的四個比較，呼叫參數的頁和方向都是 0、1。– 是該臂沒按這個條件分，G+5708 的 0 代表非 1 的例子。',
        *lines,
        '',
        '例：練習頁的 #25 給 `713B10` 模式 10，而 **練習翻頁** 給 `713560`。即使最後都是 3001，不能把取鍵表合併。另列的 v12 `button_Filter_new` 只在控制項 +164 為 4／0 時分別嘗試開／關篩選，在 `1↔3、2↔4、5↔7、6↔8、9↔11、10↔12` 之間切換。',
    ]


def updates(c, sites, record):
    instructions(
        c,
        {
            0x6F3850: 'movzx edx, byte ptr [ecx + 0x2b5]',
            0x6F38A4: 'mov byte ptr [eax + 0x2b5], 0',
            0x6F38D0: 'mov edx, dword ptr [ecx + 0x164c]',
            0x6F38E9: 'cmp dword ptr [eax + 0x288], 2',
            0x6F3924: 'cmp dword ptr [edx + 0x288], 6',
            0x6F395F: 'cmp dword ptr [ecx + 0x288], 0xa',
            0x6F39EB: 'cmp dword ptr [eax + 0x28c], 1',
            0x6F3A23: 'cmp dword ptr [edx + 0x28c], 3',
            0x6FC3C1: 'mov ecx, dword ptr [eax + 0x164c]',
            0x6FC3E0: 'cmp dword ptr [edx + 0x288], 2',
            0x6FC3EF: 'cmp dword ptr [eax + 0x288], 4',
            0x6FC42A: 'cmp dword ptr [edx + 0x288], 6',
            0x6FC439: 'cmp dword ptr [eax + 0x288], 8',
            0x6FC471: 'cmp dword ptr [edx + 0x288], 0xa',
            0x6FC480: 'cmp dword ptr [eax + 0x288], 0xc',
            0x6FC4B8: 'cmp dword ptr [edx + 0x28c], 1',
            0x6FC4F0: 'cmp dword ptr [ecx + 0x28c], 3',
        },
    )
    calls(c, {0x715610: (0x6F39A6,), 0x7158A0: (0x6F39C2,), 0x716540: (0x6F39DE,)})
    click = {ROOM: 0x6FC41A, TEAM: 0x6FC464, PRACTICE: 0x6FC4AB}
    tick = {ROOM: 0x6F3914, TEAM: 0x6F394F, PRACTICE: 0x6F398A}
    for g in (0, 1):
        for i in range(4) if g else range(1, 13):
            m, a = (0, i) if g else (i, 0)
            via = []
            for table_by_fn, alt_pcs in [
                (click, {1: 0x6FC4E3, 3: 0x6FC51B}),
                (tick, {1: 0x6F3A16, 3: 0x6F3A4E}),
            ]:
                fn = refresh(m, a, g, tick=table_by_fn is tick)
                pc = alt_pcs[a] if fn == ALT else table_by_fn.get(fn)
                if pc:
                    require(sites[pc][1] == fn and sites[pc][2][2] == '0', 'refresh action')
                via.append(f'{pc:X}' if pc else None)
            record('lobby-refresh', g, m, a, *via, {1: '715610', 5: '7158A0', 9: '716540'}.get(m))
    return [
        '## 重新整理和 v50',
        '',
        'v10 的 #26 在 G+5708 ≠ 1 時按 m 分：2/4 給 `713B10`，6/8 給 `714170`，10/12 給 `713560`。v50 `6F37B0` L453878–453914 的這一段另需 L+693 非零，清掉該值後只有 2、6、10 走上述查詢；1、5、9 分別呼叫[三支補位](lobby-updates.md)。',
        '',
        'G+5708=1 時，這兩個來源都是 a=1 或 3 才交 `7146F0`。查詢的方向入參都為 0；這不表示最後送點一定保留 0。`lobby-refresh.tsv` 給每一個實體呼叫點，可回接 `lobby-callers.tsv`。',
    ]


def report(c, sc, routes, record, check):
    lines = [
        '# 大廳頁籤與按鈕｜單選值、模式和查詢',
        '',
        '[頻道與大廳](../lobby.md) · [面板](lobby-panel.md) · [清單操作](lobby-selection.md) · [查詢](lobby-queries.md) · [頁數](lobby-pages.md)',
        '',
    ]
    sites = {pc: (caller, dest, args) for caller, pc, _, dest, args in call_sites(c)}
    for section in (
        opening(c, routes, record),
        tabs(c, routes, sites, record),
        lobby_switches.audit(c, panel(sc, CLASSIC), panel(sc, SHOWTIME), record),
        actions(c, sites, record),
        updates(c, sites, record),
    ):
        lines.extend([*section, ''])
    publish('lobby-actions.md', lines, check)
