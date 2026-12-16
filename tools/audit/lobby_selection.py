"""Follow Lobby row indices to list keys, local prompts or writers, not a live input or join path."""

from typing import NamedTuple

import lobby_join
import lobby_menu
from client import instructions, publish, require, row, table
from creation_ui import csv, witnesses
from lobby_rows import badges, place, status
from lobby_ui import calls
from shop_fields import message

ORDINARY = 0x706C00
PRACTICE = 0x7076C0
TEAM = 0x706E70
WATCH = 0x7070F0
CLUB = 'T_MSG_CLUB_022'
OTHER = 'T_MSG_CLUB_023'
TABLES = {
    **lobby_menu.TABLES,
    **lobby_join.TABLES,
    'lobby-pick': 'tab mode page slot keys method joinMethod joinKey infoMethod infoKey shownAll shownSkip20',
    'lobby-enter': 'tab state second byte hasPointer radio statusIcon outcome',
    'lobby-double': 'tab observer flag G5708 G4256 next',
    'lobby-team': 'function pointer state second row92 row98 G5708 G4256 row4 G5713 radio observerRequest outcome write4760',
    'lobby-prompts': 'caller pushVA Cline key textLine value',
}


def double(tab, observer, flag, g5708, g4256):
    """v6: existing observer widget +68, not the mouse position or a predicted permission."""
    require(tab in range(5), 'double-click tab')
    if observer and flag == 1 and tab == 1:
        return WATCH
    if tab == 0:
        return ORDINARY
    if tab == 2:
        return PRACTICE
    return CLUB if g5708 == 1 and not g4256 else TEAM


def room_key(tab, mode, page, slot, keys, *, info=False):
    """Normal/practice example. None is not the default -1 passed by some info paths."""
    require(tab in (0, 2) and 0 <= slot < 10 and page >= 0 and all(k >= 0 for k in keys), 'room lookup')
    base = 1 if tab == 0 else 9
    require(mode in range(base, base + 4), 'room mode')
    if mode == base:
        k = 10 * page + slot
        return 'key', k if k in keys else None
    if info and mode != base + 1:
        return 'default', -1
    if info:
        require(slot < len(keys), 'only model existing ordinal for inspection')
    return 'order', keys[slot] if slot < len(keys) else None


def enter(tab, state, second, byte, pointer):
    """Known modes, index resolved and nonnegative key. L+444 test still precedes the lookup."""
    require(tab in (0, 2), 'ordinary/practice')
    if tab == 0 and byte and not pointer:
        return 'pointer'
    if state in (0, 3):
        return 'state'
    if second:
        return '18:2' if tab == 0 else '18:7'
    return '7127C0' if tab == 0 else '7131B0'


class Team(NamedTuple):
    pointer: bool = True
    state: int = 0
    second: bool = False
    row92: int = 0
    row98: int = 0
    g5708: int = 0
    g4256: int = 0
    row4: int = 0
    g5713: int = 0


def team(fn, x):
    """Two functions below their callers; illustrate failure branches independently."""
    require(fn in (TEAM, WATCH), 'team action')
    if not x.pointer:
        return 'pointer', None
    if fn == TEAM and x.state in (1, 2, -1):
        return 'state', None
    if fn == WATCH and x.row92 in (-1, -2, -3, -4):
        return 'row92', None
    write = {0: 0, 6: 1}.get(x.row98) if fn == WATCH and not x.g5713 else None
    if x.g5708 == 1 and x.row4 != x.g4256:
        return OTHER, write
    if fn == WATCH:
        return '712F50', write
    return ('18:5' if x.second else '712AE0'), None


def placed_keys(tab, mode, page, keys, *, empty=()):
    """One draw, 11B69B4=1. Return keys per slot, not a filtered list for the next click."""
    require(tab in (0, 2), 'room or practice placement')
    which = 368 if tab == 0 else 392
    shown = {}
    counter = 0
    for key in keys:
        _, _, slot, counter = place(which, mode, 0, 1, page, counter, key, key not in empty)
        if slot is not None:
            require(slot not in shown, 'example requires unique slots')
            shown[slot] = key
    return shown


def pick(c, record):
    instructions(
        c,
        {
            0x706C09: 'movzx eax, byte ptr [0x11b6a99]',
            0x706C1A: 'cmp dword ptr [edx + ecx*4 + 0x1bc], 0',
            0x706C22: 'jne 0x706c29',
            0x706C24: 'jmp 0x706e5e',
            0x706C3A: 'cmp dword ptr [eax + 0x288], 1',
            0x706C4A: 'mov edx, dword ptr [ecx + 0x170]',
            0x706CAE: 'mov ecx, dword ptr [eax + 0x23c]',
            0x706CB4: 'imul ecx, ecx, 0xa',
            0x706CBD: 'cmp dword ptr [edx + 0x40], ecx',
            0x706CE2: 'cmp dword ptr [edx + 0x288], 2',
            0x706CEE: 'cmp dword ptr [eax + 0x288], 3',
            0x706CFA: 'cmp dword ptr [ecx + 0x288], 4',
            0x706D06: 'mov eax, dword ptr [edx + 0x174]',
            0x706D15: 'ja 0x706d1c',
            0x706D6F: 'mov eax, dword ptr [edx + 0x40]',
            0x7076DA: 'cmp dword ptr [eax + 0x288], 9',
            0x7076EA: 'mov edx, dword ptr [ecx + 0x188]',
            0x70774E: 'mov ecx, dword ptr [eax + 0x23c]',
            0x707754: 'imul ecx, ecx, 0xa',
            0x70775D: 'cmp dword ptr [edx + 0x40], ecx',
            0x707782: 'cmp dword ptr [edx + 0x288], 0xa',
            0x70778E: 'cmp dword ptr [eax + 0x288], 0xb',
            0x70779A: 'cmp dword ptr [ecx + 0x288], 0xc',
            0x7077A6: 'mov eax, dword ptr [edx + 0x18c]',
            0x7077B5: 'ja 0x7077bc',
            0x70780F: 'mov eax, dword ptr [edx + 0x40]',
            0x71F3A6: 'mov dword ptr [ebp - 8], 0xffffffff',
            0x71F3B7: 'cmp dword ptr [eax + 0x288], 1',
            0x71F431: 'imul ecx, ecx, 0xa',
            0x71F43A: 'cmp dword ptr [edx + 0x40], ecx',
            0x71F452: 'jmp 0x71f63f',
            0x71F45C: 'cmp dword ptr [edx + 0x288], 2',
            0x71F463: 'jne 0x71f4be',
            0x71F4B8: 'mov ecx, dword ptr [eax + 0x40]',
            0x71F4DF: 'cmp dword ptr [edx + ecx*4 + 0x194], 0',
            0x71F4F6: 'mov eax, dword ptr [edx]',
            0x71F51A: 'mov dword ptr [ebp - 0x18], 0xffffffff',
            0x71F52B: 'cmp dword ptr [eax + 0x288], 9',
            0x71F5A5: 'imul ecx, ecx, 0xa',
            0x71F5AE: 'cmp dword ptr [edx + 0x40], ecx',
            0x71F5C6: 'jmp 0x71f63f',
            0x71F5CD: 'cmp dword ptr [edx + 0x288], 0xa',
            0x71F5D4: 'jne 0x71f62f',
            0x71F629: 'mov ecx, dword ptr [eax + 0x40]',
        },
    )
    calls(c, {0x713470: (0x71F4C9, 0x71F506, 0x71F63A)})
    witnesses(
        c,
        {
            463172: '<= a3',
            463175: 'for ( i = 0; i < a3; ++i )',
            463187: '10 *',
            463487: '<= a3',
            463490: 'for ( i = 0; i < a3; ++i )',
            463502: '10 *',
            473337: '-1',
            473340: '== 2',
            473347: '713470',
            473367: '713470',
            473370: '-1',
            473389: '== 10',
            473396: '713470',
        },
    )
    lines = table('t', 'm', 'j', '畫列：都有人', '畫列：20 空', '參加取法', '參加鍵', '檢查取法', '檢查鍵')
    keys = (20, 24, 26)
    for t, fn, modes in [(0, ORDINARY, range(1, 5)), (2, PRACTICE, range(9, 13))]:
        for m in modes:
            all_rows = placed_keys(t, m, 2, keys)
            gap = placed_keys(t, m, 2, keys, empty=(20,))
            for j in (0, 1, 2, 4, 6, 9):
                if m in (2, 10) and j >= len(keys):
                    continue
                results = [room_key(t, m, 2, j, keys, info=x) for x in (False, True)]
                shown = all_rows.get(j), gap.get(j)
                record('lobby-pick', t, m, 2, j, csv(keys), f'{fn:X}', *results[0], *results[1], *shown)
                if (m, j) in ((1, 1), (1, 4), (2, 0), (2, 1), (3, 1), (9, 4), (10, 1), (12, 1)):
                    values = (*shown, *results[0], *results[1])
                    lines.append(row(t, m, j, *('–' if v is None else v for v in values)))
    return [
        '## 同格的檢查和參加不一定取同一鍵',
        '',
        '`lobby-pick.tsv` 固定節點順序 20、24、26，頁欄 L+572=2，未做補位。取 `11B69B4=1`，分別畫一次三列都有人和只有 20 為空的情況。畫列欄是該格要畫的鍵；後四欄另以相同 j 查串列。`–` 是沒畫或沒取到，**不是**傳 −1。',
        *lines,
        '',
        '- 普通 `706C00` 用 L+368；練習 `7076C0` 用 L+392。m=1 / 9 找節點 +64 等於 `10×頁+j`。m=2…4 / 10…12 先比筆數，再從表頭走 j 步讀 +64。只有普通頁在 byte `11B6A99` 非零時先看 L+444 的第 j 個指標，不是直接用這個指標取鍵。',
        '- 檢查 `71F390`：m=1 / 9 也比鍵，沒找到便不交 `713470`。但只有 2 / 10 按順序找（表只試存在的序位）；3、4、11、12 改傳初值 −1。隊伍頁則查 L+404 的第 j 個指標，有列才給列首值。',
        '- 順序指**節點**，不是跳過空列後的畫格。若 20 為空而 24 有人，m=2、`11B69B4=1` 時，24 可畫在第 0 格。此例 j=0 從串列頭會先取到 20，j=1 畫 26 卻取到 24。還要查取到的列的狀態，不能據此推論一定會進錯房。',
    ]


def ordinary(c, record):
    instructions(
        c,
        {
            0x706D78: 'cmp dword ptr [ecx + 8], 3',
            0x706D86: 'cmp dword ptr [edx + 8], 0',
            0x706D9D: 'add ecx, 0x25',
            0x706DAB: 'jne 0x706dc7',
            0x706E11: 'push 0x12',
            0x706E35: 'push 2',
            0x707818: 'cmp dword ptr [ecx + 8], 3',
            0x707826: 'cmp dword ptr [edx + 8], 0',
            0x70783D: 'add ecx, 0x25',
            0x70784B: 'jne 0x70786b',
            0x707856: 'push -1',
            0x707858: 'push -1',
            0x7078B5: 'push 0x12',
            0x7078D9: 'push 7',
            0x70709B: 'push 0x12',
            0x7070BF: 'push 5',
            0x84803D: 'mov dword ptr [eax + 0xc4], ecx',
            0x848050: 'add eax, 0xc8',
            0x848056: 'call 0xfe0da8',
        },
    )
    calls(
        c,
        {
            0xFE0CAC: (0x706DA1, 0x707841, 0x707032),
            0x596190: (0x706E2C, 0x7078D0, 0x7070B6),
            0x847FF0: (0x706E3A, 0x7078DE, 0x7070C4),
            0x848030: (0x706E59, 0x7078FD, 0x7070E1),
            0x7127C0: (0x706DBD,),
            0x7131B0: (0x707861,),
        },
    )
    witnesses(
        c,
        {
            463197: '!= 3',
            463199: '+ 45',
            463206: '847FF0',
            463211: '7127C0',
            463512: '!= 3',
            463514: '+ 45',
            463521: '847FF0',
            463526: '-1, -1',
            602147: '188',
            602159: '196',
            602161: '200',
        },
    )
    for t in (0, 2):
        for state in (-1, 0, 1, 2, 3):
            for second in (0, 1):
                for byte, pointer in ((0, 0), (1, 1), (1, 0)):
                    radio, icon = status(368 if t == 0 else 392, state, second)
                    record(
                        'lobby-enter',
                        t,
                        state,
                        second,
                        byte,
                        pointer,
                        int(radio),
                        icon,
                        enter(t, state, second, byte, pointer),
                    )
    return [
        '## 有單選不等於能參加',
        '',
        '普通與練習取到列之後，比列首狀態。**3 仍能開單選、畫「比賽中」，但這兩支和狀態 0 一樣停下。** 其他狀態看第二字串（列 +37，節點 +45）。',
        '',
        '- 空：普通到 `7127C0`，練習到 `7131B0`，後兩參數 −1、−1。',
        '- 非空：兩支都提案開工廠 18 RoomJoin，`847FF0` 給 +188 的值分別是 2、7，`848030` 寫 +196 鍵、+200 字串。隊伍的普通加入另給 5。這條路停在本機視窗，不直接併到下方送點。',
        '',
        '`lobby-enter.tsv` 只試存在且鍵非負的列。`hasPointer` 指普通頁另查的 L+444，`18:n` 是工廠與 +188 值。',
    ]


def doubles(c, sc, record):
    instructions(
        c,
        {
            0x702B64: 'mov ecx, dword ptr [edx + 0x10c]',
            0x702B75: 'mov ecx, dword ptr [eax + 0x44]',
            0x702B7F: 'je 0x702bb5',
            0x702B81: 'cmp dword ptr [0x11b69b4], 1',
            0x702B88: 'jne 0x702bb5',
            0x702B9B: 'cmp dword ptr [eax + 0x284], 1',
            0x702BB8: 'cmp dword ptr [edx + 0x284], 0',
            0x702BD5: 'cmp dword ptr [ecx + 0x284], 2',
            0x702C0E: 'mov edx, dword ptr [ecx + 0x164c]',
            0x702C17: 'cmp dword ptr [ebp - 0x20], 1',
            0x702C40: 'cmp dword ptr [ecx + 0x10a0], 0',
            0x702C47: 'jne 0x702d11',
        },
    )
    calls(
        c,
        {
            0xC41690: (0x702B6A,),
            ORDINARY: (0x702BC8,),
            TEAM: (0x702D18,),
            PRACTICE: (0x702BE5,),
            WATCH: (0x702BAB,),
        },
    )
    witnesses(c, {461081: '11B69B4', 461083: '7070F0', 461089: '7076C0', 461099: '706E70', 461123: '706C00'})
    prompts = {}
    for pc, line, n in [
        (0x702CB7, 461111, CLUB),
        (0x895018, 636366, CLUB),
        (0x706FC4, 463289, OTHER),
        (0x7072E2, 463375, OTHER),
    ]:
        key, txt, caption = message(c, sc, pc, line)
        require(key == n, 'club notice')
        record('lobby-prompts', f'{c.fn_at(pc):X}', f'{pc:X}', line, key, txt, caption)
        prompts[key] = caption
    for t in range(5):
        for observer, flag in ((1, 1), (0, 1), (1, 0), (0, 0)):
            for g, k in ((0, 0), (1, 0), (1, 7)):
                result = double(t, observer, flag, g, k)
                record(
                    'lobby-double',
                    t,
                    observer,
                    flag,
                    g,
                    k,
                    result if isinstance(result, str) else f'{result:X}',
                )
    return [
        '## 雙擊先查觀戰圖',
        '',
        '`702B30` 由 j 找 L+268 的圖項，再看該項 +68。此值非零、`11B69B4=1`、t=1 三者同時成立，先走 `7070F0`。不是用點擊 x、y 判斷有沒有點到「觀戰」文字。**普通頁即使畫出觀戰圖，也不會走這一臂。**',
        '',
        '否則 t=0、2 分別到 `706C00`、`7076C0`。隊伍頁則在 G+5708=1 且 G+4256=0 時提示 022，其餘交 `706E70`。這層和下一層各有提示：',
        '',
        *(f'- `{key}`：{v}' for key, v in prompts.items()),
    ]


def teams(c, record):
    instructions(
        c,
        {
            0x706E82: 'cmp dword ptr [ecx + eax*4 + 0x194], 0',
            0x706E9E: 'cmp dword ptr [ecx + 0x54], 1',
            0x706EB6: 'cmp dword ptr [ecx + 0x54], 2',
            0x706ECE: 'cmp dword ptr [ecx + 0x54], -1',
            0x706F0A: 'mov edx, dword ptr [ecx + 0x164c]',
            0x706F13: 'cmp dword ptr [ebp - 0x20], 1',
            0x706F49: 'mov edx, dword ptr [eax + 4]',
            0x706F4C: 'cmp edx, dword ptr [ecx + 0x10a0]',
            0x706F52: 'je 0x707021',
            0x70702E: 'add edx, 0x29',
            0x70703E: 'push 0',
            0x7070FF: 'cmp dword ptr [ecx + eax*4 + 0x194], 0',
            0x70711B: 'cmp dword ptr [ecx + 0x5c], -1',
            0x70712E: 'cmp dword ptr [ecx + 0x5c], -2',
            0x707141: 'cmp dword ptr [ecx + 0x5c], -3',
            0x707154: 'cmp dword ptr [ecx + 0x5c], -4',
            0x707190: 'mov dl, byte ptr [ecx + 0x1651]',
            0x70719F: 'jne 0x707209',
            0x7071AE: 'movsx ecx, word ptr [eax + 0x62]',
            0x7071BB: 'cmp dword ptr [ebp - 0x6c], 6',
            0x7071C3: 'push 0',
            0x7071E7: 'push 1',
            0x707228: 'mov edx, dword ptr [ecx + 0x164c]',
            0x707231: 'cmp dword ptr [ebp - 0x20], 1',
            0x707267: 'mov edx, dword ptr [eax + 4]',
            0x70726A: 'cmp edx, dword ptr [ecx + 0x10a0]',
            0x707270: 'je 0x70733c',
        },
    )
    calls(c, {0x5A79D0: (0x7071E0, 0x707204), 0x712AE0: (0x707047,), 0x712F50: (0x707343,)})
    witnesses(
        c,
        {
            463262: '4256',
            463264: '+ 41',
            463272: '848030',
            463276: '712AE0',
            463341: '49',
            463361: '4256',
            463363: '712F50',
        },
    )
    lines = table(
        '狀態',
        '第二字串',
        '+92',
        '+98',
        'G+5708',
        'G+4256',
        '+4',
        '觀戰圖',
        '706E70',
        '7070F0',
        '後者寫 G+4760',
    )
    base = Team()
    cases = [
        base,
        Team(second=True),
        Team(state=1),
        Team(state=2, row98=3),
        Team(row92=-1),
        Team(row98=6, g5708=1, g4256=7, row4=8),
        Team(row98=6, g5708=1, g4256=7, row4=7),
    ]
    extra = [
        Team(pointer=False),
        Team(state=-1),
        Team(state=3),
        Team(row98=6, g5713=1),
        *(Team(row92=k) for k in (-5, -4, -3, -2, 1)),
        *(Team(row98=k) for k in (3, 4, 6)),
    ]
    for x in [*cases, *extra]:
        radio, _ = status(380, x.state, x.second)
        shown, _ = badges(380, x.state, 1, 0, 0, 0, 0, 1, x.row92, x.row98)
        targets = []
        for fn in (TEAM, WATCH):
            result, write = team(fn, x)
            targets.append(result)
            record(
                'lobby-team',
                f'{fn:X}',
                int(x.pointer),
                x.state,
                int(x.second),
                *x[3:],
                int(radio),
                int(shown),
                result,
                write,
            )
        if x in cases:
            lines.append(
                row(x.state, int(x.second), *x[3:-1], int(shown), *targets, write if write is not None else '–')
            )
    return [
        '## 同一個隊伍列的兩條路',
        '',
        '兩者都要 L+404 第 j 個指標存在，取列 +0 當鍵。以下是**個別函式**的反例，並非先後呼叫。觀戰圖欄另外套[畫列](lobby-rows.md)公式，假設已畫、`11B69B4=1`、G+4760=0、列 +96=1。G+5713 為 0。',
        *lines,
        '',
        '- `706E70` 先擋列 +84 狀態 1、2、−1。通過所屬比對後，第二字串 +41 非空則到 18，否則到 `712AE0`。',
        '- `7070F0` 先擋列 +92 的 −1…−4，不是看 +84。G+5713=0 才按 +98 是 0 或 6 寫 G+4760 為 0 或 1。再比所屬，通過則到 `712F50`。表中 +92 非零的例子即使函式有結果，也不表示新畫的觀戰圖會開。',
        '- 所屬比對都是 G+5708=1 時要求列 +4 等於 G+4256，否則提示 023。注意第六例在提示前就有 G+4760 寫點。`lobby-team.tsv` 的 radio / observerRequest 是獨立畫面試算，不是由函式倒推。',
    ]


def report(c, sc, routes, record, check):
    lines = [
        '# 大廳選一列｜選框、雙擊和右鍵選單',
        '',
        '[頻道與大廳](../lobby.md) · [列資料](lobby-lists.md) · [畫列](lobby-rows.md) · [按鈕](lobby-actions.md) · [快速加入](lobby-quick.md)',
        '',
    ]
    for section in (
        lobby_menu.events(c, sc, record),
        lobby_menu.menus(c, sc, record),
        pick(c, record),
        ordinary(c, record),
        doubles(c, sc, record),
        teams(c, record),
        lobby_join.writers(c, record),
        lobby_join.inspect(c, routes, record),
    ):
        lines.extend([*section, ''])
    publish('lobby-selection.md', lines, check)
