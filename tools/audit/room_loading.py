"""6076, deferred entry into Loading and its choice of BMLs. Loading is not itself a game layer."""

from typing import NamedTuple

from client import instructions, require, row, table
from creation_gates import initial
from creation_ui import csv, witnesses
from lobby_ui import screen
from room_entry import lookup, resource
from room_probe import dispatch, document
from ui_calls import (
    EVENT_LOADING,
    FLAT,
    LOADING,
    RANDOM_LOADING,
    check_exceptions,
    panel_at,
)

TABLES = {
    'room-6076': 'case dispatchVA reader field5708 flagA18 active4 value16 value20 flagA14 flagAC4 old4812 writeVA write4812 command1 entry4812',
    'room-loading-flags': 'flag initializer last consumers',
    'room-loading-sites': 'loadVA line condition source alternatives present',
    'room-loading-switch': 'key armVA field4760 loadVA basenames',
    'room-loading': 'case field5708 field4812 field4740 layout4760 field4736 event7252 flag6980 flag6958 flag6A1C effective4812 loads files hits after42',
}
ENTER = 0x6E76A0
DIR = 'ui_loading/'
PREMIUM = 0x6E9533
# Indexed by I+4812, not the filename suffix. Case 10 has two different load sites.
BY_ID = {0: 0x6E83BC, 1: 0x6E846F, 4: 0x6E8522, 5: 0x6E85D5, 6: 0x6E8688, 7: 0x6E873B, 8: 0x6E87EE, 9: 0x6E88A1}


class Loading(NamedTuple):
    group: int = 0
    key: int = 4
    room_type: int = 0
    layout: int = 0
    kind: int = 0
    event: int = -1
    alternate: int = 0
    prefix: int = 0
    premium: int = 0


def setting(group, priority, active, value, second, other, extra):
    """Room 817690, assuming both lookups succeed. Return (PC, write), not a default state."""
    if group == 1:
        return None, None
    if priority == 1:
        return 0x817764, 10
    if active:
        if value <= 0:
            return 0x817865, 4
        if second == 2:
            return 0x81780D, 10
        return 0x81783E, value + 5
    if other == 1:
        return (0x8178D7, 5) if extra == 1 else (0x817902, 4)
    return 0x81795B, 4


def numbered(key, layout):
    if key == 10:
        return RANDOM_LOADING if layout == 1 else 0x6E8A9C
    return BY_ID.get(key, 0x6E8B4F)


def select(p):
    """Ordered panel *calls*, not what remains visible. Select one site, not a random result."""
    result = []
    n = p.key
    if p.group == 1:
        result.append(0x6E785E if p.alternate else {0: 0x6E7963, 1: 0x6E7A16}.get(n, 0x6E7AC9))
    elif p.alternate:
        result.append({2: 0x6E7CE0, 3: 0x6E7C2D}.get(n, 0x6E7D93))
    elif p.room_type == 64:
        result.append(0x6E7E7E)
    else:
        if p.prefix:
            result.append(0x6E8098 if n == 4 else 0x6E814B)
        if p.event != -1:
            result.append(EVENT_LOADING)
        else:
            if p.kind == 2:
                n = 10
            result.append(numbered(n, p.layout))
    if p.room_type != 64 and p.premium:
        result.append(PREMIUM)
    return n, tuple(result)


def leave(key):
    return 1 if key == 1 else 2


def open_layer(c, routes, record):
    screen(c, 4, 'Loading', {40: 0x6EB7A0, 41: ENTER, 42: 0x6EACC0, 50: 0x6EAD60})
    pc, _ = dispatch(c, routes, 6076, 0x817690, ())
    require(resource(c, 0x8176BA, 1, 9) == 'dword ptr [ebp - 4]', 'Task 1')
    require(lookup(c, 0x8176E8, 4, 0x81796E, 1) == 'dword ptr [ebp - 8]', 'Loading 4')
    witnesses(
        c,
        {
            580680: '+ 36))(v4, 1)',
            580682: '+ 44))(v3, 4)',
            580683: 'v8 != nullptr && v7 != 0',
            580685: '11B6A18 == 1',
            580687: '+ 5708) != 1',
            580690: 'sub_44AF40() + 4',
            580692: '+ 5708) != 1',
            580694: '+ 16)',
            580695: 'v6 <= 0',
            580699: ' + 20) == 2',
            580705: '+ 4812) = v6 + 5',
            580709: '11B6A14 == 1',
            580711: '+ 5708) != 1',
            580713: '11B6AC4 == 1',
            580719: '+ 5708) != 1',
            580723: '(v8, 1, v7)',
        },
    )
    instructions(
        c,
        {
            0x8176FA: 'cmp dword ptr [ebp - 4], 0',
            0x8176FE: 'je 0x817985',
            0x817704: 'cmp dword ptr [ebp - 8], 0',
            0x817708: 'je 0x817985',
            0x81770E: 'cmp dword ptr [0x11b6a18], 1',
            0x817715: 'jne 0x817773',
            0x817736: 'mov edx, dword ptr [ecx + 0x164c]',
            0x81773F: 'cmp dword ptr [ebp - 0x14], 1',
            0x817743: 'je 0x81776e',
            0x817764: 'mov dword ptr [ecx + 0x12cc], 0xa',
            0x81776E: 'jmp 0x817965',
            0x817773: 'call 0x44af40',
            0x81777E: 'mov eax, dword ptr [edx + 4]',
            0x817784: 'cmp dword ptr [ebp - 0x28], 0',
            0x817788: 'je 0x817874',
            0x8177AD: 'mov edx, dword ptr [ecx + 0x164c]',
            0x8177B6: 'cmp dword ptr [ebp - 0x30], 1',
            0x8177BA: 'je 0x81786f',
            0x8177C0: 'call 0x44af40',
            0x8177CB: 'mov ecx, dword ptr [eax + 0x10]',
            0x8177D1: 'cmp dword ptr [ebp - 0xc], 0',
            0x8177D5: 'jle 0x817846',
            0x8177D7: 'call 0x44af40',
            0x8177E2: 'mov eax, dword ptr [edx + 0x14]',
            0x8177E8: 'cmp dword ptr [ebp - 0x4c], 2',
            0x8177EC: 'jne 0x817819',
            0x81780D: 'mov dword ptr [ecx + 0x12cc], 0xa',
            0x817838: 'add eax, 5',
            0x81783E: 'mov dword ptr [ecx + 0x12cc], eax',
            0x817865: 'mov dword ptr [eax + 0x12cc], 4',
            0x817874: 'cmp dword ptr [0x11b6a14], 1',
            0x81787B: 'jne 0x81790e',
            0x8178A0: 'mov edx, dword ptr [ecx + 0x164c]',
            0x8178A9: 'cmp dword ptr [ebp - 0x60], 1',
            0x8178AD: 'je 0x81790c',
            0x8178AF: 'cmp dword ptr [0x11b6ac4], 1',
            0x8178B6: 'jne 0x8178e3',
            0x8178D7: 'mov dword ptr [ecx + 0x12cc], 5',
            0x817902: 'mov dword ptr [eax + 0x12cc], 4',
            0x81792D: 'mov edx, dword ptr [ecx + 0x164c]',
            0x817936: 'cmp dword ptr [ebp - 0x70], 1',
            0x81793A: 'je 0x817965',
            0x81795B: 'mov dword ptr [ecx + 0x12cc], 4',
            0x81796B: 'mov ecx, dword ptr [ebp - 4]',
            0x81796E: 'call 0x596190',
        },
    )
    lines = table('例', '5708', 'A18', 'X+4', 'X+16', 'X+20', 'A14 / AC4', '寫點', '寫 4812', '提命令時')
    seen = set()
    for name, group, flag, active, value, second, other, extra in (
        ('base', 0, 0, 0, 0, 0, 0, 0),
        ('alt', 0, 0, 0, 0, 0, 1, 0),
        ('plus', 0, 0, 0, 0, 0, 1, 1),
        ('zero', 0, 0, 1, 0, 2, 1, 1),
        ('one', 0, 0, 1, 1, 0, 1, 1),
        ('two', 0, 0, 1, 1, 2, 1, 1),
        ('five', 2, 0, 1, 5, 0, 0, 0),
        ('six', 0, 0, 1, 6, 0, 0, 0),
        ('priority', 0, 1, 1, 1, 0, 0, 0),
        ('club', 1, 1, 1, 1, 0, 0, 0),
    ):
        addr, write = setting(group, flag, active, value, second, other, extra)
        site = f'{addr:X}' if addr else ''
        after = 1 if write is None else write
        seen.add(addr)
        record(
            'room-6076',
            name,
            f'{pc:X}',
            '817690',
            group,
            flag,
            active,
            value,
            second,
            other,
            extra,
            1,
            site,
            write,
            '81796E',
            after,
        )
        lines.append(
            row(
                name,
                group,
                flag,
                active,
                value,
                second,
                f'{other}/{extra}',
                site or '–',
                write if write is not None else '–',
                after,
            )
        )
    require(len(seen) == 8, 'seven writes or unchanged')
    return [
        '## 進場不是 Loading.v40 的命令 1',
        '',
        f'Room 收 6076，`{pc:X} → 817690`。和[接收缺口](receive-gaps.md)一樣，未辨識到直接取用本文，**不能證明長度為零**。Task 1 與 Interface 4 都取得才進入下表，最後 `81796E` 提 **Interface 命令 1**，能否呼 Loading.v41 另看[命令列](room-entry.md)。',
        '',
        'X 表 `44AF40()` 的結果，A18、A14、AC4 表 `11B6A18`、`11B6A14`、`11B6AC4`，不是實際執行值。原先 I+4812 取 1。',
        *lines,
        '',
        '1. I+5708=1 的各臂都保留舊值，仍提命令。其他組先查 A18 是否恰為 1。',
        '2. 未命中才看 X+4。非零時先判 X+16≤0，才看 X+20 是否 2。表中 `one` 和 `two` 只差這個欄位。',
        '3. X+4 為零才輪到 A14、AC4。兩者都為 1 才寫 5，否則寫 4。',
    ]


def sites(c, sc, record):
    check_exceptions(c)
    witnesses(
        c,
        {
            311721: '+ 1813',
            449403: '+ 248) = 0',
            449404: '+ 249) = 0',
            449409: '+ 6760) = 1',
            449412: 'v207 == 1',
            449414: '11B6980 != 0',
            449432: '+ 4812)',
            449491: 'v108 == 2',
            449542: '+ 4740) == 64',
            449574: '11B6958 != 0',
            449577: '+ 4812)',
            449609: 'sub_5B9520(',
            449610: 'v277 == -1',
            449613: '+ 4736) == 2',
            449616: '+ 4812) = 10',
            449734: 'case 10:',
            449736: '+ 4760)',
            449737: 'v154 == 1',
            449740: 'rand() % 4',
            449741: 'v275 + 14',
            449770: 'default:',
            450042: '+ 4740) != 64 && dword_11B6A1C != 0',
            450614: '+ 4812) != 1',
            450615: '+ 4812) = 2',
            450616: '+ 6760) = 0',
        },
    )
    instructions(
        c,
        {
            0x5B952A: 'mov eax, dword ptr [eax + 0x1c54]',
            0x6E76E6: 'mov byte ptr [ecx + 0xf8], 0',
            0x6E76F3: 'mov byte ptr [edx + 0xf9], 0',
            0x6E7764: 'mov byte ptr [eax + 0x1a68], 1',
            0x6E7796: 'mov edx, dword ptr [ecx + 0x164c]',
            0x6E77A2: 'cmp dword ptr [ebp - 0x3d0], 1',
            0x6E77A9: 'jne 0x6e7b2c',
            0x6E77AF: 'cmp dword ptr [0x11b6980], 0',
            0x6E77B6: 'je 0x6e786f',
            0x6E789A: 'mov edx, dword ptr [ecx + 0x12cc]',
            0x6E78A6: 'cmp dword ptr [ebp - 0x664], 0',
            0x6E78AD: 'je 0x6e78c1',
            0x6E78AF: 'cmp dword ptr [ebp - 0x664], 1',
            0x6E78B6: 'je 0x6e7974',
            0x6E78BC: 'jmp 0x6e7a27',
            0x6E7B27: 'jmp 0x6e8b5b',
            0x6E7B2C: 'cmp dword ptr [0x11b6980], 0',
            0x6E7B33: 'je 0x6e7da4',
            0x6E7B64: 'mov ecx, dword ptr [eax + 0x12cc]',
            0x6E7B70: 'cmp dword ptr [ebp - 0x68c], 2',
            0x6E7B77: 'je 0x6e7c3e',
            0x6E7B7D: 'cmp dword ptr [ebp - 0x68c], 3',
            0x6E7B84: 'je 0x6e7b8b',
            0x6E7B86: 'jmp 0x6e7cf1',
            0x6E7D9F: 'jmp 0x6e8b5b',
            0x6E7DCF: 'cmp dword ptr [eax + 0x1284], 0x40',
            0x6E7DD6: 'jne 0x6e7fa4',
            0x6E7F9F: 'jmp 0x6e8b5b',
            0x6E7FA4: 'cmp dword ptr [0x11b6958], 0',
            0x6E7FAB: 'je 0x6e8157',
            0x6E7FDC: 'mov ecx, dword ptr [eax + 0x12cc]',
            0x6E7FE8: 'cmp dword ptr [ebp - 0x6c0], 4',
            0x6E7FEF: 'je 0x6e7ff6',
            0x6E7FF1: 'jmp 0x6e80a9',
            0x6E80A4: 'jmp 0x6e8157',
            0x6E8178: 'call 0x5b9520',
            0x6E8183: 'cmp dword ptr [ebp - 0x110], -1',
            0x6E818A: 'je 0x6e8260',
            0x6E8197: 'push 0x1093308',
            0x6E825B: 'jmp 0x6e8b5b',
            0x6E828B: 'cmp dword ptr [eax + 0x1280], 2',
            0x6E8292: 'jne 0x6e82c9',
            0x6E82BF: 'mov dword ptr [ecx + 0x12cc], 0xa',
            0x6E82F4: 'mov ecx, dword ptr [eax + 0x12cc]',
            0x6E8300: 'cmp dword ptr [ebp - 0x6e8], 0xa',
            0x6E8307: 'ja 0x6e8aad',
            0x6E8313: 'jmp dword ptr [edx*4 + 0x6e97c0]',
            0x6E88DD: 'mov ecx, dword ptr [eax + 0x1298]',
            0x6E88E9: 'cmp dword ptr [ebp - 0x4d8], 1',
            0x6E88F0: 'jne 0x6e89fa',
            0x6E8910: 'call 0xfe0dfc',
            0x6E8915: 'and eax, 0x80000003',
            0x6E892D: 'add eax, 0xe',
            0x6E8931: 'push 0x1093268',
            0x6E946E: 'cmp dword ptr [eax + 0x1284], 0x40',
            0x6E9475: 'je 0x6e95b3',
            0x6E947B: 'cmp dword ptr [0x11b6a1c], 0',
            0x6E9482: 'je 0x6e95b3',
            0x6EACCC: 'call 0xc1efb0',
            0x6EACF0: 'cmp dword ptr [ecx + 0x12cc], 1',
            0x6EACF7: 'je 0x6ead22',
            0x6EAD18: 'mov dword ptr [eax + 0x12cc], 2',
            0x6EAD41: 'mov byte ptr [ecx + 0x1a68], 0',
            0x6EAD4B: 'call 0x5e6f50',
        },
    )
    init = []
    for addr, path, pcs in initial(
        c, {0x11B6980: (0x6E77AF, 0x6E7B2C), 0x11B6958: (0x6E7FA4,), 0x11B6A1C: (0x6E947B,)}
    ):
        record(
            'room-loading-flags',
            f'{addr:X}',
            csv(f'{a:X}:{b}' for a, b in path),
            path[-1][1],
            csv(f'{a:X}' for a in pcs),
        )
        init.append(f'`{addr:X}`：' + '→'.join(str(b) for _, b in path))
    entries = (
        (449426, '5708=1，A 開', 'club_4'),
        (449477, '5708=1，A 關，N=0', 'club_1'),
        (449447, '同，N=1', 'club_2'),
        (449461, '同，N 其餘', 'club_3'),
        (449520, '5708≠1，A 開，N=3', '4'),
        (449503, '同，N=2', '3'),
        (449534, '同，N 其餘', '5'),
        (449554, '5708≠1，A 關，4740=64', 'vslobby'),
        (449590, 'B 開，N=4，前置', '5'),
        (449604, 'B 開，N≠4，前置', '5'),
        (449799, '7252≠−1', 'event'),
        (449633, 'N=0', '1'),
        (449647, 'N=1', '2'),
        (449661, 'N=4', '5'),
        (449675, 'N=5', '7'),
        (449689, 'N=6', '8'),
        (449703, 'N=7', '9'),
        (449717, 'N=8', '10'),
        (449731, 'N=9', '11'),
        (449752, 'N=10，4760=1', 'random'),
        (449766, 'N=10，4760≠1', '12'),
        (449781, '其他 N', '3'),
        (450055, '4740≠64 且 C 開，附加', 'premium'),
    )
    paths = {}
    lines = table('條件（依分支）', '載入點', 'C 行', '檔名或模板', '命中')
    code = c.asm(ENTER)
    loads = [pc for pc, op, arg in code if (op, arg) == ('call', hex(FLAT))]
    for pc, (line, condition, key) in zip(loads, entries, strict=True):
        path = panel_at(c, ENTER, pc)
        if pc in LOADING:
            fmt, n = LOADING[pc]
            require(n == line and not path, 'template association')
            file = fmt
            names = tuple(fmt % i for i in range(14, 18)) if pc == RANDOM_LOADING else ()
            require(not any(p.startswith(DIR + 'ui_event_loading_') for p in sc.interfaces), 'event files')
        else:
            file = 'ui_premiumslot_loading.bml' if key == 'premium' else f'ui_loading_{key}.bml'
            require(
                path == DIR + file
                and any(f'"{file}"' in s for s in c.lines[line - 6 : line])
                and 'sub_5E73C0(' in c.lines[line],
                f'{pc:X}: literal',
            )
            names = (file,)
        hits = sum(DIR + n in sc.interfaces for n in names)
        paths[pc] = file, hits
        record('room-loading-sites', f'{pc:X}', line, condition, DIR + file, csv(names), hits)
        lines.append(row(condition, f'{pc:X}', line, file, hits))
    require(
        {k for k, v in paths.items() if not v[1]} == {0x6E785E, 0x6E7C2D, EVENT_LOADING}, 'unresolved paths'
    )
    for key in range(11):
        arm = c.u32(0x6E97C0 + 4 * key)
        first = next(pc for pc in loads if pc >= arm)
        require(first == numbered(key, 1), '4812 jump table')
        for layout in (0, 1):
            pc = numbered(key, layout)
            record('room-loading-switch', key, f'{arm:X}', layout, f'{pc:X}', paths[pc][0])
    return paths, [
        '## 4812 不是檔名尾數',
        '',
        'D 表工廠 4 Loading。v41 `6E76A0` 先清 D+248、249，寫 I+6760=1。下表 N 是 I+4812，A、B、C 依序指三個非零檢查。`AE8E10` 的直線初始寫入是 '
        + '；'.join(init)
        + '。不代表執行時都沒再改。',
        '',
        '1. I+5708=1 優先走 club。否則 A 開另查 N，A 關才看 I+4740 是否 64。',
        '2. 其餘分支 B 開時不論 N 是否 4，都先載 `ui_loading_5.bml`，但位置不同。**不是到此停止**，仍查 `5B9520 → I+7252`，非 −1 取活動模板。',
        '3. 只有 −1 才走數字表，I+4736=2 先改 N=10。跳表鍵 2、3 指向同一 default。N=10 且 I+4760=1 用 `rand()%4+14`，列四個可選檔，不當成四次呼叫。最後一列可另外追加。',
        *lines,
        '',
        '按 PE 排列 23 個呼叫點；兩個[動態模板](../ui.md)與 C 次序相反。命中依這批解析的 `ui_loading` 定義檔計，0 不是已觀測到載入失敗，13 有檔也不等於亂數會選到。',
    ]


def examples(paths, record):
    lines = table('例', '入 N', '查表時 N', '呼叫', '檔名尾（依序）', '到 v42 後 N')
    for name, p in (
        ('ordinary', Loading()),
        ('club', Loading(1, 1)),
        ('clubA', Loading(1, 1, alternate=1)),
        ('alt3', Loading(key=3, alternate=1)),
        ('six', Loading(key=11)),
        ('double', Loading(prefix=1)),
        ('both', Loading(premium=1)),
        ('random', Loading(key=4, kind=2, layout=1, prefix=1, premium=1)),
        ('event', Loading(kind=2, event=7, premium=1)),
        ('vs', Loading(room_type=64, premium=1)),
        ('default', Loading(key=2)),
    ):
        n, calls = select(p)
        files = [paths[u][0] for u in calls]
        us = csv(f'{x:X}' for x in calls)
        record('room-loading', name, *p, n, us, csv(files), csv(paths[u][1] for u in calls), leave(n))
        lines.append(
            row(
                name,
                p.key,
                n,
                us,
                csv(x.removeprefix('ui_loading_').removesuffix('.bml') for x in files),
                leave(n),
            )
        )
    return [
        '## 一次 v41 可以提兩次同名檔',
        '',
        '假設欄位不被其他函式改動。除明列外 A、B、C 關、非 club、I+7252=−1、I+4736=0。`six` 承第一張表，`double` 開 B；`both` 開 C。`random` 開 B、C，I+4736=2、4760=1；`event` 開 C、I+4736=2、7252=7。',
        *lines,
        '',
        '`double` 兩次都指向 5。`random` 先 5，再 14…17 選一，另有 premium。`event` 不改成 10。這裡只排呼叫點，沒有推斷後者覆蓋前者。',
        '',
        '若之後走 v42 `6EACC0`，N=1 才保留，其他寫 2；另清 I+6760。**非零開局結果**呼的是 [Loading.v40(2)](room-complete.md)，不是在 Room 直接執行 v42。進度另見 [7303、7304](room-progress.md)。',
    ]


def report(c, sc, routes, record, check):
    opening = open_layer(c, routes, record)
    paths, panels = sites(c, sc, record)
    document(
        'loading', 'Loading｜6076、畫面命令和 23 個載入點', [opening, panels, examples(paths, record)], check
    )
