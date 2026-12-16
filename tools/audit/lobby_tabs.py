"""Selector, graphic, data tag and scroll position are separate state."""

from client import instructions, publish, require, row, table
from creation_ui import comparisons, csv, witnesses
from lobby_channels import PANELS
from lobby_ui import calls, panel, screen, sends, viewport

TAB = 'button_channel_list_tab'
INFO = 'vartexgroup_channel_list_textinfo'
SCROLL = 'scroll_channel_list'
SELECT = 'button_channel_list_select_'
# Captions are visual readings of the indicated normal rectangles. Pin the two actual images.
POP_PNG = 'ui_pop_channel_list/channel_list_03.png'
VS_PNG = 'ui_vslobby/visuallobby_match_button.png'
IMAGES = {
    POP_PNG: 'bf31320d7b1e6e5bcf56466f18db77112d79429aedb5c32a50a40daf83be3fd0',
    VS_PNG: 'f050c351bcfce5d65a6a3228484ae9578d5bee20eebfd0ef6187a1f8d167e51b',
}
LABELS = {51: ('新手區', '大聯盟', '球團', 'ShowTime'), 62: ('配對', '新手', '大聯盟')}
HANDLERS = {
    51: {0: 0x632FF0, 1: 0x632FA0, 10: 0x632C50, 13: 0x632B60},
    62: {0: 0xA80C40, 1: 0xA80BF0, 10: 0xA95C90, 13: 0xA95140},
    63: {0: 0xA7C630, 1: 0xA7C5E0, 10: 0xA7C3D0},
}
TABLES = {
    'channel-tabs': 'factory source tabChild page normalPNG normalRect screenRect caption infoChild infoPNG infoRect imageOnClick id click refresh compare',
    'channel-open': 'factory function G4248 pageArg imageArg hasChild requestValue compareIfSet equalIfEcho',
    'channel-controls': 'factory source vslot function Cline compareVA literal prefix hits children',
    'channel-scroll': 'factory flag count current delta next first last',
}


def tab(layer, page):
    """v13 graphic argument (None = no call), v13 request, v10 refresh, read predicate RHS."""
    if layer == 51:
        compare = {2: 3, 3: 2}.get(page, page)
        return (
            page if page in (0, 1, 2, 4) else None,
            8 if page == 4 else compare,
            compare if 0 <= page <= 3 else 0,
            compare,
        )
    require(layer == 62, 'no selector for this layer')
    compare = {0: 2, 1: 0, 2: 1}.get(page, page)
    return page if page in (1, 2, 3) else None, compare, compare, compare


def opening(fn, g):
    """Arguments only. In particular A80430 retains values beyond 2, AAD550 does not."""
    if fn == 0x631060:
        return g, g, g
    if fn == 0xA80430:
        p = {0: 1, 1: 2, 2: 0}.get(g, g)
        return p, p if 0 <= p <= 2 else None, None
    require(fn == 0xAAD550, 'channel setup')
    p = {0: 1, 1: 2}.get(g, 0)
    return p, p, g


def scroll(count, current, delta):
    """C3EF60 for step 1, window 4. The zero-count path does not write +180."""
    return viewport(count, current, current + delta, 4)


def notify(c):
    require(c.u32(0xC3AAD8) == 0xC3A9B9 and c.u32(0xC3AAD8 + 12) == 0xC3AA04, 'widget jump table')
    for vt, methods in [
        (0x10C0F5C, {3: 0xC45490, 8: 0xC45740, 9: 0xC3CBA0, 32: 0xC452E0}),
        (0x10C10EC, {8: 0xC48430, 9: 0xC48550}),
    ]:
        require(all(c.u32(vt + 4 * i) == fn for i, fn in methods.items()), f'widget vtable {vt:X}')
    instructions(
        c,
        {
            0xC3A784: 'mov ecx, dword ptr [eax + 0x44]',
            0xC3A78E: 'je 0xc3a884',
            0xC3A7ED: 'mov eax, dword ptr [edx + 0x44]',
            0xC3A960: 'mov eax, dword ptr [edx + 0xc]',
            0xC3A99F: 'sub ecx, 1',
            0xC3A9B2: 'jmp dword ptr [edx*4 + 0xc3aad8]',
            0xC3A9C9: 'mov edx, dword ptr [eax + 0x28]',
            0xC3AA14: 'mov edx, dword ptr [eax + 0x34]',
            0xC3CBAD: 'mov dword ptr [eax + 0x44], ecx',
            0xC4574D: 'mov dword ptr [eax + 0x40], ecx',
            0xC45750: 'cmp dword ptr [ebp + 8], 1',
            0xC45759: 'cmp dword ptr [edx + 0xa4], 2',
            0xC44F4F: 'mov dword ptr [eax + 0xa4], ecx',
            0xC4529A: 'mov eax, dword ptr [eax + 0xa4]',
            0xC454C5: 'cmp dword ptr [ebp - 4], 1',
            0xC47E1A: 'mov eax, dword ptr [eax + 0xa8]',
            0xC47E5D: 'mov dword ptr [eax + 0xa8], ecx',
            0xC47EB9: 'cmp ecx, dword ptr [eax + 0xa4]',
            0xC47EBF: 'jl 0xc47ec9',
            0xC484CF: 'mov eax, dword ptr [edx + 0x20]',
            0xC485CF: 'mov eax, dword ptr [edx + 0x24]',
        },
    )
    calls(
        c,
        {
            0xC3A8D0: (0xC3A819, 0xC3A861),
            0xC43710: (0xC454B1,),
            0xC45290: (0xC454BD,),
            0xFE0DC6: (0xC3A978,),
            0xC47E50: (0xC47FD0,),
            0xC407F0: (0xC4165D,),
            0xC409F0: (0xC40810,),
        },
    )
    witnesses(
        c,
        {
            1074561: 'strcmp',
            1074565: 'case 1:',
            1074583: 'case 4:',
            1080796: 'a2 != 1',
            1080798: '!= 2',
            1082054: 'atoi(String)',
            1077850: 'C409F0',
        },
    )
    return [
        '## 兩個開關和一個狀態',
        '',
        '`C3A6A0 → C3A8D0` 這條介面路徑會看元件 +68、虛方法 +12 及名稱。跳表 `C3AAD8` 以類型減 1 索引，類型 1 交給畫面 +40（v10），4 交 +52（v13）。**不是看到相符名稱就一定收到點擊。**',
        '',
        '- 一般按鈕虛表 `10C0F5C`：+36 `C3CBA0` 寫元件 +68；+32 `C45740` 寫 +64。後者傳非 1 會置狀態 1；傳 1 且原狀態非 2 才置 0。`C45490` 還要通過 `C43710`，且 `C45290` 讀出的 +164 不能是 1。',
        '- 單選鈕不同。`C48470 / C48570` 依數字字串找子項，分別呼子項 +32 / +36；不能當作直接寫目前頁。`C47E90` 先比數量，再看子項名稱的數值，命中才由 `C47E50` 寫 +168，`C47E10` 取回。`C415F0 → C407F0` 對圖位和圖號另有範圍檢查。',
    ]


def controls(c, sc, record):
    lines = table('工廠', 'v10', 'v13', '實名或前綴命中的元件數', '本檔缺的比較')
    for k, methods in HANDLERS.items():
        screen(c, k, {51: 'ChannelList', 62: 'VSLobby', 63: 'VisualLobbyList'}[k], methods)
        path = PANELS[k]
        w = panel(sc, path)
        missing = []
        hits = set()
        for slot, fn in methods.items():
            override = {0xA983E9: 21} if fn == 0xA95C90 else None
            sites = comparisons(c, k, fn, partial=override)
            if k == 62:
                sites = [p for p in sites if p.name in w or p.name in (SELECT, 'button_channel_refresh')]
            require(sites, f'{k}.{slot}: channel comparisons')
            for site in sites:
                names = [
                    name for name in w if (name.startswith(site.name) if site.prefix else name == site.name)
                ]
                if not names:
                    missing.append(site.name.removeprefix('button_'))
                if site.prefix:
                    require(site.name == SELECT and len(names) == 4, 'VSLobby select prefix')
                hits.update(names)
                record(
                    'channel-controls',
                    k,
                    path,
                    slot,
                    f'{fn:X}',
                    site.line,
                    f'{site.call:X}',
                    site.name,
                    int(site.prefix),
                    csv(names),
                    csv(w[x].index for x in names),
                )
        require(
            set(hits)
            == {name for name in w if name.startswith('button_') or name == SCROLL}
            - {f'button_arrow_right_{i}' for i in range(1, 5)},
            f'{k}: covered list controls',
        )
        lines.append(
            row(
                k,
                f'{methods[10]:X}',
                f'{methods[13]:X}' if 13 in methods else '–',
                len(hits),
                csv(missing) or '–',
            )
        )
    return [
        '## 哪些鍵真的在面板內',
        '',
        '`channel-controls.tsv` 列 v0、v1 的捲軸比較及 v10、v13 的清單操作。62 還有其他畫面，只取本 BML 命中、選鍵前綴與刷新。',
        *lines,
        '',
        '51 的 `button_channel_list_select_5/6` 另看 `11B68B8`，`button_arrow_right_1…4` 有圖但不在上述名稱比較。51、62 都比較 `button_channel_refresh`，在這兩檔都沒有此 ID。62 的 `A97F47` 比選鍵前綴 27 B；同函式 `A983E9` 另比別的名稱 21 B，不能把所有 `strncmp` 都當完整名稱。',
    ]


def selectors(c, sc, record):
    calls(
        c,
        {
            0xC47E10: (0x632B85, 0x632F1E, 0x633350, 0xA953DF, 0xA990D6, 0xAB30F0),
            0x631400: (0x632C1B, 0x632F6C),
            0xAAD040: (0xA954B0, 0xA99149),
            0xC415F0: (0x632BBA, 0x632BC8, 0x632BD6, 0x632BE4, 0xA95433, 0xA9544A, 0xA95461),
        },
    )
    sends(c, {0x631484: (6008, 4), 0xAAD0C4: (9194, 4), 0xA7B850: (9180, 0)})
    for jt, va in [
        (0x632C34, [0x632BB3, 0x632BC1, 0x632BCF, 0x632BE9, 0x632BDD]),
        (0x632F84, [0x632F43, 0x632F4C, 0x632F55, 0x632F5E]),
        (0x6333A8, [0x63336E, 0x633377, 0x633380, 0x633389]),
    ]:
        require([c.u32(jt + 4 * n) for n in range(len(va))] == va, '51 channel jump table')
    instructions(
        c,
        {
            0x632BEF: 'mov dword ptr [ebp - 8], 3',
            0x632BFE: 'mov dword ptr [ebp - 8], 2',
            0x632C0D: 'mov dword ptr [ebp - 8], 8',
            0x632C23: 'mov dword ptr [ecx + 0x110], 0',
            0x632F26: 'mov dword ptr [ebp - 0x28], 0',
            0x632F74: 'mov dword ptr [eax + 0x110], 0',
            0x633393: 'cmp edx, dword ptr [ebp - 0xc]',
            0xA953F0: 'mov dword ptr [ecx + 0x4a0], 0',
            0xA990E7: 'mov dword ptr [eax + 0x4a0], 0',
            0xAB312E: 'cmp ecx, dword ptr [ebp - 0xc]',
        },
    )
    for base, dest, k in [(0x632F43, '0x28', 51), (0x63336E, '0xc', 51), (0xAB3112, '0xc', 62)]:
        instructions(
            c, {base + 9 * i: f'mov dword ptr [ebp - {dest}], {tab(k, i)[-1]}' for i in range(len(LABELS[k]))}
        )
    for pts, dest in [((0xA9546F, 0xA95484, 0xA95499), '0x124'), ((0xA9911A, 0xA99126, 0xA99132), '0x144c8')]:
        instructions(c, {pc: f'mov dword ptr [ebp - {dest}], {tab(62, i)[1]}' for i, pc in enumerate(pts)})
    witnesses(
        c,
        {
            371900: 'case 4:',
            371901: 'v6, 0, 4',
            371908: '631400(3)',
            371912: '631400(2)',
            874976: 'case 1:',
            874982: 'case 3:',
            874983: '1100',
            876569: 'button_channel_refresh',
            876494: 'strcmp(v259,',
        },
    )
    require(all(sc.digests[file] == sha for file, sha in IMAGES.items()), 'channel atlas captions')
    lines = table(
        '工廠',
        '頁',
        'normal 圖字',
        '畫面 x',
        '說明圖 y',
        '切頁時要求圖號',
        '送 ID',
        '切頁值',
        '刷新值',
        '比首值',
    )
    for k, names in LABELS.items():
        w = panel(sc, PANELS[k])
        radio, info = w[TAB], w[INFO]
        require(radio.children == len(names) and len(info.sources) == 4, 'channel tabs')
        op = 6008 if k == 51 else 9194
        for i, caption in enumerate(names):
            ((_, file, rect),) = [src for src in radio.sources if src[0] == f'source/child[{i}]/normal']
            target = dict(radio.targets)[f'target/child[{i}]/normal/rect']
            _, atlas, strip = info.sources[i]
            file, atlas = file.removeprefix('./').lower(), atlas.removeprefix('./').lower()
            require(file == (POP_PNG if k == 51 else VS_PNG) and atlas == POP_PNG, 'channel source')
            image, click, refresh, compare = tab(k, i)
            record(
                'channel-tabs',
                k,
                PANELS[k],
                radio.index,
                i,
                file,
                rect,
                target,
                caption,
                info.index,
                atlas,
                strip,
                image,
                op,
                click,
                refresh,
                compare,
            )
            lines.append(
                row(
                    k,
                    i,
                    caption,
                    target.split()[0],
                    strip.split()[1],
                    image if image is not None else '–',
                    op,
                    click,
                    refresh,
                    compare,
                )
            )
    return [
        '## 子項順序和點擊值',
        '',
        '頁是 BML 子項序（0 起），不是螢幕的左右順序。圖字為人工讀圖，重算核對圖檔 SHA-256 和裁切位置，不做文字辨識。51 用 `channel_list_03.png`，62 用 `visuallobby_match_button.png`。',
        *lines,
        '',
        '- 兩者的說明都用第一張 PNG 的 x=0、388×29。y=96/126/156 是新手、大聯盟、球團的文字；y=186 看不到同樣的字。大聯盟有「等級16以上」字樣，並不是下面選取分支寫死的數字。表列該頁索引對到的圖，**– 表示切頁時沒呼叫換圖**，不等於要求空白。',
        '- 51：v13 `632B60` 與 v10 刷新先呼 `631400`，再清 +272。比首值用 `633330`。程式另有頁 4，代入時圖號 4、切頁值 8、刷新值 0、比較值 4；本檔只有四頁、四張說明圖。',
        '- 62：`A95140` 與刷新分支先清 +1184，再呼 `AAD040`。`AB30D0` 比首值。`A95140` 另有 case 3 要求圖 3，面板卻沒有頁 3。63 沒有這個頁籤，`A7B560 → A7B7F0` 另見 `9180`（0 B）。',
    ]


def starts(c, record):
    calls(
        c,
        {
            0xC47E90: (0x6312A1, 0xA80AF5, 0xAAD66C),
            0xC48470: (0x631295, 0xA8056E),
            0xC48570: (0xA80580,),
            0x631400: (0x63133C,),
            0xAAD040: (0xAAD678,),
            0xA7B7F0: (0xA7B7C3,),
        },
    )
    instructions(
        c,
        {
            0x631256: 'mov edx, dword ptr [ecx + 0x1098]',
            0x631285: 'cmp dword ptr [0x11b6964], 0',
            0x63128E: 'push 2',
            0x631290: 'push 0',
            0x631332: 'mov edx, dword ptr [ebp - 0x1c]',
            0xA80561: 'push 0',
            0xA80563: 'push 0',
            0xA80573: 'push 0',
            0xA80575: 'push 0',
            0xA80AB4: 'mov edx, dword ptr [ecx + 0x1098]',
            0xA80AC3: 'mov dword ptr [ebp - 4], 1',
            0xA80AD2: 'mov dword ptr [ebp - 4], 2',
            0xA80AE1: 'mov dword ptr [ebp - 4], 0',
            0xAAD5CA: 'mov edx, dword ptr [ecx + 0x1098]',
            0xAAD5D6: 'mov dword ptr [eax + 0x4a0], 0',
            0xAAD604: 'mov dword ptr [ebp - 4], 0',
        },
    )
    witnesses(
        c,
        {
            371271: 'C47E90',
            371272: 'C415F0',
            371282: '631400',
            865643: 'v4 == 2',
            865645: 'C47E90',
            885580: '2308',
            885612: 'AAD040(Src)',
        },
    )
    lines = table('工廠', '函式', 'G+4248', '要求頁', '要求圖', '請求值', '若設成此頁，比對值')
    for k, fn in [(51, 0x631060), (62, 0xA80430), (62, 0xAAD550)]:
        for g in range(5):
            page, image, request = opening(fn, g)
            present = page < len(LABELS[k])
            rhs = tab(k, page)[-1] if present else None
            eq = int(request == rhs) if present and request is not None else None
            record('channel-open', k, f'{fn:X}', g, page, image, int(present), request, rhs, eq)
            if g in (1, 2, 3):
                lines.append(
                    row(k, f'{fn:X}', g, page, *[x if x is not None else '–' for x in (image, request, rhs)])
                )
    return [
        '## 開啟沒有重用切頁的全部轉換',
        '',
        '`channel-open.tsv` 以[共用欄 G+4248](lobby-entry.md) 代入三支。只比較提出的值，沒有假設收到原值，也沒有假定該頁必能點。',
        *lines,
        '',
        '51 `631060` 原值分別給 radio、說明圖和 `631400`。例如 2 若被設成頁 2，接著清單首值也是 2，`633330` **不相等**。`11B6964` 非零還會先對子項 2 呼 `C48470(0,2)`。',
        '',
        '62 `A80430` 在設定前對子項 0 傳兩個 0（`A8056E / A80580`），不可由可供設定反推使用者能點。此處沒有把 G 原值送給 `AAD040`；`AAD550` 在 +2308 非零的分支才有表中另一組呼叫，且 2 以外的較大值也會轉到頁 0。',
    ]


def scrolling(c, record):
    instructions(
        c,
        {
            0xC3EF0D: 'mov dword ptr [eax + 0xa8], ecx',
            0xC3EF2D: 'mov dword ptr [eax + 0xac], ecx',
            0xC3EF4D: 'mov dword ptr [eax + 0xb0], ecx',
            0xC3F01E: 'mov dword ptr [eax + 0xb4], ecx',
            0xC3F0EA: 'mov eax, dword ptr [eax + 0xb4]',
            0xC3FA9A: 'mov eax, dword ptr [eax + 0xb8]',
            0x632E3B: 'cmp dword ptr [0x11b68b8], 0',
            0x632EAD: 'cmp dword ptr [0x11b68b8], 0',
            0x632E47: 'sub eax, 6',
            0x632EB9: 'add ecx, 6',
            0x632E58: 'sub ecx, 1',
            0x632ECA: 'add edx, 1',
            0xA9807D: 'sub ecx, 1',
            0xA980F1: 'add ecx, 1',
            0xA7C558: 'sub edx, 1',
            0xA7C5B0: 'add eax, 1',
        },
    )
    calls(
        c,
        {
            0xC3FA90: (0x633021, 0xA80C67, 0xA7C661),
            0xC3EF60: (
                0x6312FA,
                0xA7B698,
                0x632E4E,
                0x632E5F,
                0x632EC0,
                0x632ED1,
                0xA9808D,
                0xA98101,
                0xA7C55F,
                0xA7C5B7,
            ),
            0xC3F730: (0x632480, 0xA80B87, 0xC3F027),
        },
    )
    witnesses(
        c,
        {
            371276: 'v24, 4',
            371277: 'v24, 1',
            863571: 'v23, 4',
            863572: 'v23, 1',
            865668: '1136',
            865669: '1136',
            1076945: '!= 0',
            1076947: 'ceil',
            1076952: 'a2 %',
            1076962: 'v4;',
        },
    )
    lines = table('工廠', '11B68B8', '筆數', '原起點', '增量', '新起點', '可取的列序')
    for k, flag in [(51, 0), (51, 1), (62, None), (63, None)]:
        for count, current in [(0, 2), (3, 0), (6, 0), (9, 2), (12, 0), (12, 8)]:
            for d in (-1, 1):
                delta = d * (6 if flag else 1)
                new = scroll(count, current, delta)
                first, last = (new, min(new + 3, count - 1)) if new < count else (None, None)
                record('channel-scroll', k, flag, count, current, delta, new, first, last)
                if (count, current, d) in ((9, 2, 1), (0, 2, -1)) and (count or k == 51 and not flag):
                    lines.append(
                        row(
                            k,
                            flag if flag is not None else '–',
                            count,
                            current,
                            delta,
                            new,
                            f'{first}…{last}' if count else '–',
                        )
                    )
    return [
        '## 捲軸和畫面起點',
        '',
        '捲軸 `C3EF00 / 20 / 40` 寫元件 +168/172/176（筆數、視窗、步距），這裡用 0、4、1。`C3EF60` L1076945–1076964 在筆數與步距非零才設 +180。步距 1 時，新起點介於 0 和 max(0,筆數−4)。`C3F730` 是另一支更新，不等於清起點。',
        *lines,
        '',
        '`channel-scroll.tsv` 的列序從 0 起。v10 上下鍵從捲軸取值、增減、交 `C3EF60` 再讀回。v0 先看捲軸 +184，v1 不見這一步。51、62、63 分別存於畫面 +272、+1184、+240。清畫面的起點也不等於呼叫捲軸設定函式。',
    ]


def report(c, sc, record, check):
    lines = [
        '# 頻道頁籤｜圖號、點選值與首值',
        '',
        '[頻道與大廳](../lobby.md) · [清單欄位](lobby-channels.md) · [選鍵](lobby-choice.md)',
        '',
    ]
    for section in (
        selectors(c, sc, record),
        starts(c, record),
        controls(c, sc, record),
        scrolling(c, record),
        notify(c),
    ):
        lines.extend([*section, ''])
    publish('lobby-tabs.md', lines, check)
