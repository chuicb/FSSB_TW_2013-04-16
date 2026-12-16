"""The two TW room-list groups: load, retained pointers, click comparisons, art and geometry."""

from client import instructions, publish, require, row, table
from creation_ui import comparisons, csv, witnesses
from lobby_ui import CLASSIC, SHOWTIME, calls, panel, screen
from ui_assets import widgets
from ui_calls import FIND_GROUP, GROUP, arguments, literal_lookups, panel_at

LOADS = {CLASSIC: 0x6ED93C, SHOWTIME: 0x6ED8B0}
HANDLERS = {0: 0x6FA5D0, 1: 0x6FA3C0, 6: 0x702B30, 10: 0x6FA610, 12: 0x6FA220, 13: 0x701D30, 16: 0x702820}
# Labels transcribed from PNG crops in this version. Keep both the art and the ordering pinned.
ART = {
    'lobby_base02.png': 'b144caafce47c91198e1e60659ac18b4f50503748c54e12b15e5cbc1a36ef0ac',
    'lobby_infobase02.png': 'ad92c726005cfdac4f146e262ee419406af3f703ee2666cdf468ba9c99740121',
    'lobby_roomlist.png': 'e3c31057ab29e026a900b64419d12520412b7d342dcb4f7be1e5b84be51f8ee8',
    'lobby_roomlist2.png': '0091c19458b5525c3a5d50f7c224157c978eab954aaec609f32a00360e66f6dc',
}
PAGES = ('團體賽', '普通賽', '練習')
POS = (
    'C',
    'F',
    'G',
    'PF',
    'SF',
    'PG',
    'SG',
    'All',
    '叉',
    'VS',
    '灰 C',
    '灰 F',
    '灰 G',
    '灰 PF',
    '灰 SF',
    '灰 PG',
    '灰 SG',
    '灰格',
    'SG/SF',
    'PF/C',
)
CAPTIONS = {
    7: PAGES,
    10: ('3 on 3', '人形', '星'),
    11: ('待機', '鎖＋待機', '搜尋中', '比賽中'),
    12: ('觀戰',),
    13: POS,
    16: ('入場',),
    17: ('團體戰／3對3', '一般對戰／1對1或2對2', '練習模式'),
    18: ('立即開戰',),
    19: ('立即對戰設定',),
    20: ('創造隊伍',),
    21: ('開設房間',),
    22: ('查看待機隊伍',),
    23: ('查看全部隊伍',),
    24: ('查看全部房間',),
    25: ('查看待機房',),
    26: ('重新整理',),
    34: ('normal', 'rebound', 'block', 'shoot', '星'),
    35: ('設定',),
    36: ('組隊',),
    37: ('3 on 3 直接開始',),
    38: ('星 直接開始',),
}
# Root child indices of the retained controls, not group-relative ordinals for sub-buttons.
CHILDREN = (
    6,
    4,
    5,
    8,
    9,
    10,
    13,
    11,
    12,
    34,
    30,
    31,
    32,
    33,
    24,
    23,
    25,
    22,
    26,
    21,
    20,
    36,
    18,
    37,
    38,
    19,
    35,
    27,
)
TABLES = {
    'lobby-panel': 'source loadVA child id tag kind radio sources targets lookupVA Cline member firstRect',
    'lobby-controls': 'slot function compareVA Cline id child member definitions',
    'lobby-icons': 'child member id index path sourceRect label sha256',
    'lobby-targets': 'child member id target index slot col x y w h',
}


def bindings(c):
    """C4A190 group lookups followed by a member store, not C3B7F0 container lookups."""
    code = c.asm(0x6ED7D0)
    result = {}
    for i, (pc, op, arg) in enumerate(code):
        if (op, arg) != ('call', hex(FIND_GROUP)):
            continue
        (name,) = arguments(c, code, i, 1)
        member = 236 + 4 * len(result)
        line = 451657 + len(result)
        require(
            name and name not in result and code[i - 1][1:] == ('mov', 'ecx, dword ptr [edx + 0xe8]'),
            f'{pc:X}: group receiver',
        )
        require(code[i + 2][1:] == ('mov', f'dword ptr [ecx + {member:#x}], eax'), f'{pc:X}: group binding')
        require(
            'sub_C4A190' in c.lines[line]
            and f'"{name}"' in c.lines[line]
            and f'this + {member}' in c.lines[line + (member == 344)],
            f'{pc:X}: C group store',
        )
        result[name] = (pc, line, member)
    require(len(result) == len(CHILDREN), 'group bindings')
    return result


def compare_groups(w, z):
    require(list(w) == list(z) and len(w) == 37, 'TW room-list IDs')
    changed = []
    for name, item in w.items():
        other = z[name]
        require(item._replace(targets=other.targets) == other, f'{name}: unexpected TW group difference')
        if item.targets != other.targets:
            changed.append(item.index)
    require(changed == [35, 36, 37, 38], 'TW layout exceptions')
    return changed


def groups(c, sc, bind, record):
    screen(c, 2, 'Lobby', {41: 0x6EE640, 42: 0x6F09B0, **HANDLERS})
    calls(c, {0x6EDE30: (0x6EE8A6,), 0x6ED7D0: (0x6EE04E,), 0x6ED5D0: (0x6F0C16,)})
    require(panel_at(c, 0x6EDE30, 0x6EE03C) == 'ui_lobby/ui_lobby_main.bml', 'Lobby main')
    instructions(
        c,
        {
            0x6ED7FB: 'cmp dword ptr [eax + 0xe8], 0',
            0x6ED802: 'je 0x6ed809',
            0x6ED804: 'jmp 0x6edc61',
            0x6ED81D: 'mov eax, dword ptr [edx + 0x5c]',
            0x6ED828: 'add ecx, 0x1278',
            0x6ED834: 'cmp dword ptr [edx + 8], 2',
            0x6ED838: 'jne 0x6ed8ca',
            0x6ED8B8: 'mov dword ptr [ecx + 0xe8], eax',
            0x6ED944: 'mov dword ptr [ecx + 0xe8], eax',
            0x6ED5E7: 'mov dword ptr [ecx + 0xe8], 0',
        },
    )
    witnesses(
        c,
        {451630: '232', 451634: '4736', 451643: '5E71C0', 451653: '5E71C0', 451815: '6ED7D0', 452726: '6ED5D0'},
    )
    versions = []
    for path, pc in LOADS.items():
        require(panel_at(c, 0x6ED7D0, pc, GROUP) == path, f'{pc:X}: list group')
        page = panel(sc, path)
        versions.append(page)
        require(tuple(page[key].index for key in bind) == CHILDREN, 'member to child map')
        for name, item in page.items():
            site, line, member = bind.get(name, (None, None, None))
            record(
                'lobby-panel',
                path,
                f'{pc:X}',
                item.index,
                name,
                item.tag,
                item.kind,
                item.children,
                len(item.sources),
                len(item.targets),
                f'{site:X}' if site else None,
                line,
                member,
                item.targets[0][1],
            )
    classic, showtime = versions
    changed = compare_groups(classic, showtime)
    lines = table('子項', 'L+', '圖文簡記', 'Classic 的 x y w h', 'ShowTime 的 x y w h')
    for name, w in classic.items():
        if w.index in changed:
            lines.append(
                row(w.index, bind[name][2], CAPTIONS[w.index][0], w.targets[0][1], showtime[name].targets[0][1])
            )
    return classic, [
        '## 兩份群組，座標不同的只有四鍵',
        '',
        '工廠 2 的 v41 `6EE640 → 6EDE30` 先載 `ui_lobby_main.bml`，再呼叫 `6ED7D0`。後者在 L+232 為零時依 G+4736 是否為 2，分別從 `6ED8B0 / 6ED93C` 載入 ShowTime / Classic 版 `ui_lobby_roomlist_TWN_*.bml`。v42 經 `6ED5D0` 把 L+232 清零。',
        '',
        '兩份各 37 個控制項。按 ID 對齊後，本表核對的順序、標籤、類型、單選子項數和來源圖矩形相同。目標矩形只有下列差異。BML 子項從根的 version=0、type=1 算起。',
        *lines,
        '',
        '兩個「直接開始」都有來源圖，但同一份檔中只有一個目標寬高非零。**按鈕開關、BML 尺寸、實際可點是三個問題。**',
        '',
        '群組查找走 `C4A190`。`lobby-panel.tsv` 逐項列出其中 28 個結果在 `6ED7D0` 存入的 L+236…344，各有 C 行及呼叫 VA。沒填 member 不表示沒有其他查找。',
    ]


def controls(c, sc, w, bind, record):
    ids = {node.findtext('id') for path, root in sc.interfaces.items() for _, node in widgets(path, root)}
    missing = {'button_Filter_new', 'button_clubview_radio'}
    require(ids.isdisjoint(missing), 'unexpected static Lobby control')
    lookups = {name: pc for _, pc, name in literal_lookups(c, 0x6EE640)}
    require(
        [lookups[k] for k in ('button_roomview_radio', 'button_clubview_radio', 'button_Filter_new')]
        == [0x6EEEB0, 0x6EEEC6, 0x6EEFFA],
        'Lobby container',
    )
    seen = set()
    absent = set()
    lines = table('槽', '方法', '檔內命中子項', '另見比較，未見 ID')
    for slot, fn in HANDLERS.items():
        hits = []
        other = []
        for site in comparisons(c, 2, fn):
            name = site.name
            if name not in w and name not in missing:
                continue
            require(not site.prefix, 'room-list control name')
            child = w[name].index if name in w else None
            if child:
                hits.append(child)
                seen.add(name)
            else:
                other.append(name)
                absent.add(name)
            record(
                'lobby-controls',
                slot,
                f'{fn:X}',
                f'{site.call:X}',
                site.line,
                name,
                child,
                bind.get(name, (None, None, None))[2],
                int(name in ids),
            )
        lines.append(row(slot, f'{fn:X}', csv(hits) or '–', csv(other) or '–'))
    require(
        seen == {name for name in w if name.startswith('button_') or name == 'scroll_room_list'}
        and absent == missing,
        'room button coverage',
    )
    return [
        '## 哪些方法會比較這些名字',
        *lines,
        '',
        '`lobby-controls.tsv` 只取這兩份面板命中的按鈕、捲軸及另外兩個比較。v0 與 v1 都比捲軸，v6、v13 與 v16 都比清單單選鈕，不能只保留一處。',
        '',
        f'`6EE640` 在 `6EEEC6 / 6EEFFA` 查 `button_clubview_radio / button_Filter_new`；在 {len(sc.interfaces):,} 份靜態介面元件中未見這兩個 ID。不能當作已知使用者入口。下游分支仍可[單獨核對](lobby-actions.md)。',
    ]


def icons(c, sc, w, bind, record):
    require(
        sc.digests[CLASSIC] == 'bfbb4c361ba8cd821264e484b9db49266be77f708c26c2a81dbcab923cdb5014',
        'caption order',
    )
    calls(c, {0xC4A190: (0x718C63,), 0xC407F0: (0x718C7C, 0x718CAC, 0x718CC4)})
    instructions(
        c,
        {
            0x718B2C: 'cmp dword ptr [ebp - 8], 0xa',
            0x718C1E: 'cmp dword ptr [ebp - 0xc], 6',
            0x718C77: 'push 1',
            0x718CA7: 'push 0',
            0x718CBF: 'push 2',
        },
    )
    witnesses(c, {470654: 's_vartexture_roomlist_title', 470657: '== 4', 470663: 'v9, 2', 470668: 'v9, 1'})
    lines = table('子項', 'L+', '來源組', '圖號順序（由 0 起）')
    for name, item in w.items():
        child = item.index
        if child not in CAPTIONS:
            continue
        member = bind[name][2] if name in bind else None
        sources = [
            (path, rect) for part, path, rect in item.sources if part == 'source' or part.endswith('/normal')
        ]
        labels = CAPTIONS[child]
        for i, (label, (source, rect)) in enumerate(zip(labels, sources, strict=True)):
            path = source.removeprefix('./').lower()
            file = path.removeprefix('ui_lobby/')
            require(sc.digests[path] == ART[file], f'{child} art SHA')
            x, y, b, h = map(int, rect.split())
            width, height = sc.images[path]
            require(x >= 0 and y >= 0 and x + b <= width and y + h <= height and b * h > 0, f'{path} crop')
            record('lobby-icons', child, member, name, i, path, rect, label, ART[file])
        if len(labels) > 1 or child == 12:
            lines.append(row(child, member or '–', name.removeprefix('vartexgroup_'), '、'.join(labels)))
    return [
        '## 材質順序不是畫面座標順序',
        '',
        '圖文是直接讀這版 PNG 的簡記，不是 text.txt 的鍵。`lobby-icons.tsv` 保留兩版共同的圖號、來源矩形、圖片 SHA-256；按鈕只列 normal。',
        *lines,
        '',
        '例：`+260` 的 0 是 C（x=144），1 是 F（x=72），2 才是 G（x=0）；5、6 是 PG、SG（x=24、48）；7、8 分別是 All、叉，不是空白。`+264` 的第 2 張「搜尋中」在另一排。`+268` 的「觀戰」是獨立一組。',
        '',
        '`718A90` 清十列後另查 #17，L+644=1、3、4 選說明 0，值 0 選說明 1，值 2 選說明 2。這不是 `button_roomview_radio` 的子項序號直接等於 L+644。',
    ]


def target(child, i):
    require(child in (6, 8, 9, 10, 11, 12, 13, 34) and 0 <= i < (60 if child == 13 else 10), 'room target')
    return divmod(i, 6) if child == 13 else (i, None)


def rect(w, x, y):
    return f'{x} {y} {w[2]} {w[3]}'


def geometry(c, w, bind, record):
    calls(
        c,
        {
            0x718500: (0x701D7C,),
            0xC47E10: (0x718512,),
            0xC47E30: (0x718523,),
            0xC486D0: (0x71856E,),
            0xC48670: (0x7185C0,),
            0xC63F20: (0xC48715,),
        },
    )
    instructions(
        c,
        {
            0x718575: 'je 0x7186e2',
            0xC48726: 'mov eax, dword ptr [edx + 0x40]',
            0x718606: 'add ecx, 0x78',
            0x71869F: 'add eax, 0x78',
            0x718644: 'mov eax, dword ptr [edx + 0x5c]',
            0x7186DD: 'mov eax, dword ptr [edx + 0x5c]',
        },
    )
    witnesses(
        c,
        {
            470475: '240',
            470476: '244',
            470487: 'v5 + 124',
            470494: 'v5 + 124',
            1082311: 'C63F20',
            1082324: '64',
        },
    )
    lines = table('子項', 'L+', '用途', '格數', '目標 0', '末格目標')
    for name, item in w.items():
        child = item.index
        if child not in (6, 8, 9, 10, 11, 12, 13, 34):
            continue
        member = bind[name][2]
        require(len(item.targets) == (60 if child == 13 else 10), name)
        first = tuple(map(int, item.targets[0][1].split()))
        for i, (key, box) in enumerate(item.targets):
            j, col = target(child, i)
            require(box == rect(first, first[0] + 25 * (col or 0), first[1] + 32 * j), f'{name} {i}: row step')
            record('lobby-targets', child, member, name, key, i, j, col, *box.split())
        lines.append(
            row(
                child,
                member,
                name.removeprefix('vartexgroup_'),
                len(item.targets),
                item.targets[0][1],
                item.targets[-1][1],
            )
        )
    require(
        w['button_roomlist_radio'].children == 10 and w['button_roomview_radio'].children == 3,
        'Lobby radio counts',
    )
    return [
        '## 十個選項，六十個位置圖',
        *lines,
        '',
        '`lobby-targets.tsv` 列共同目標。由零起算，位置組索引 `6j+k` 在 `x=303+25k, y=135+32j`，23×23。第 j 個單選鈕的上緣則是 `130+32j`。',
        '',
        'v13 命中 #6 時只見 `701D7C → 718500` 就返回。它讀出目前單選值，先關兩段選框。`C486D0` 用數字 ID 查子項，存在且 +64 非零才重開兩段，取 `C48670` 回傳子項的 +124 作為共同 y；各段保留自己的 x 和寬高。例：j=4 的 BML 上緣為 258，非位置圖的 263。**這不是進房命令。** 另兩支看[清單操作](lobby-selection.md)。',
    ]


def report(c, sc, record, check):
    bind = bindings(c)
    items, load = groups(c, sc, bind, record)
    lines = [
        '# 大廳的兩份房間清單｜圖號與選框',
        '',
        '[頻道與大廳](../lobby.md) · [畫列](lobby-rows.md) · [模式與按鈕](lobby-actions.md) · [呼叫索引](ui-calls.md)',
        '',
    ]
    for section in (
        load,
        controls(c, sc, items, bind, record),
        icons(c, sc, items, bind, record),
        geometry(c, items, bind, record),
    ):
        lines.extend([*section, ''])
    publish('lobby-panel.md', lines, check)
