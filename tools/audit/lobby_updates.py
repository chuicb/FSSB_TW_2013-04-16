"""Key operations and conditional gap filling on Lobby's three independent lists."""

from typing import NamedTuple

from client import instructions, publish, require, row, table
from creation_gates import initial
from creation_ui import csv, witnesses
from lobby_ui import calls, screen

# list offset -> key offset, node payload bytes, page field, gap mode, fill helper, renderer
LISTS = {
    368: (56, 172, 572, 1, 0x715610, 0x7167F0),
    392: (56, 172, 572, 9, 0x716540, 0x715B30),
    380: (0, 100, 580, 5, 0x7158A0, 0x7178C0),
}
FLAGS = {
    0x11B6840: ((0xA8B3CD,), 'VSLobby 短值分支'),
    0x11B6868: ((0x632A81, 0xA7BDA9), '頻道徽章'),
    0x11B6874: ((0x631164, 0x631509), '頻道箭頭'),
    0x11B68B8: ((0x632DBA, 0x632DED, 0x632E3B, 0x632EAD), '選鍵 5/6、步數'),
    0x11B6904: ((0x70A2C2, 0x70A99C, 0x719928, 0x70B24E, 0x70B40F, 0x719EA2), '插入與置空'),
    0x11B6964: ((0x631285,), '頻道頁 2'),
    0x11B6974: ((0x784EB7,), '工廠 19 提示參數的目的地'),
    0x11B69B4: ((0x716E3A, 0x71814F), '觀戰圖、+368 位置與計數'),
    0x11B6A84: ((0x6FA94D, 0x6FAF22, 0x6FB261, 0x6FB5C8), 'Lobby 操作'),
    0x11B6A99: ((), '3005 寬度、+368 的列指標與觀戰圖'),
    0x11B6B1C: ((0x6F6FB6,), '建立隊伍'),
    0x11B6B20: ((0x6FAEBB, 0x6FB1FA, 0x6FB561), '快速加入'),
}
TABLES = {
    'lobby-flags': 'global width stores last uses note',
    'lobby-updates': 'list countMember rowBytes keyOffset mode page case callerVA fillVA drawVA',
    'lobby-traces': 'example step list mode alt flag case key before action removed filled after',
    'lobby-echo': 'list flag compare copyVA activeVA keyVA lengthVA commandVA v40VA',
}


class Entry(NamedTuple):
    key: int
    rev: int | None  # synthetic identity only; None marks an empty entry


def fill_enabled(which, m, a):
    if which == 380:
        return (m == 5 or a == 2) and m not in (1, 2, 6) and a not in (1, 3)
    return m == LISTS[which][3]


def fill(rows):
    """Only model ordered, nonnegative keys from one page. Stop at the last existing key."""
    if not rows:
        return []
    start = rows[0].key // 10 * 10
    result = []
    for r in rows:
        pos = r.key - start
        require(start >= 0 and len(result) <= pos < 10, 'ordered single-page fill example')
        result.extend(Entry(start + i, None) for i in range(len(result), pos))
        result.append(r)
    return result


def update(rows, which, m, a, flag, case, key=None, rev=1):
    """Apply one selected reader arm, not a whole stream. Return a new list and its operations."""
    require(which in LISTS and case in range(5), 'list arm')
    current = list(rows)
    removed = None
    if case == 0:
        return [], 'clear', removed, ()
    action = 'draw'
    if case in (1, 2, 3):
        require(key is not None, 'keyed arm')
        action = 'miss'
        prev = -1
        for i, r in enumerate(current):
            if key == r.key:
                if case != 3:
                    current[i] = Entry(key, rev)
                    action = 'replace'
                elif flag:
                    current[i] = Entry(key, None)
                    action = 'empty'
                else:
                    removed = current.pop(i).key
                    action = 'empty+erase'
                break
            if not flag and case != 3 and prev < key < r.key:
                current.insert(i, Entry(key, rev))
                action = 'insert'
                break
            prev = r.key
        if case != 3:
            if action == 'miss':
                current.append(Entry(key, rev))
                action = 'append'
            if len(current) > 10:
                removed = current.pop().key
    inserted = ()
    if case in (1, 2, 4) and fill_enabled(which, m, a):
        result = fill(current)
        inserted = tuple(r.key for r in result if r not in current)
        current = result
    return current, action, removed, inserted


def flags(c, record):
    byte = 0x11B6A99
    instructions(
        c,
        {
            0x716C6E: 'movzx ecx, byte ptr [0x11b6a99]',
            0x7177C1: 'movzx edx, byte ptr [0x11b6a99]',
            0x712312: 'movzx ecx, byte ptr [0x11b6a99]',
        },
    )
    lines = table('位址', '寬', '初始化寫序', '此處用途')
    for addr, stores, uses in initial(c, {k: v[0] for k, v in FLAGS.items()}, (byte,), starts_on=(0x11B6B20,)):
        if addr == byte:
            uses = (0x716C6E, 0x7177C1, 0x712312)
        desc = FLAGS[addr][1]
        width = 1 if addr == byte else 4
        order = csv(f'{p:X}:{v}' for p, v in stores)
        record('lobby-flags', f'{addr:X}', width, order, stores[-1][1], csv(f'{p:X}' for p in uses), desc)
        lines.append(row(f'{addr:X}', width, order, desc))
    return [
        '## 不把初始化當成執行時常數',
        '',
        '同[建立鍵](creation-gates.md)的 `AE8E10`：核對基址、位移、寬度和寫入順序。`lobby-flags.tsv` 只列本輪覆核的用點。注意最後一項是先 1 再 0，並非所有位置都由 0 開始。',
        *lines,
        '',
        'last 只是該初始化函式結尾的值。工廠 19 的例子見[提示參數](lobby-quick.md)。分支算例仍分開試，不用 game.cfg 或檔案零填區當遊戲中讀值。',
    ]


def mutations(c):
    calls(
        c,
        {
            0x7266F0: (0x70A54C, 0x70A5AC, 0x70A8D7, 0x70A937, 0x70AC26, 0x70AC86, 0x70AFB0, 0x70B003),
            0x726830: (0x719BF1, 0x719C44),
            0x726D20: (0x70A825, 0x70AF03),
            0x726DB0: (0x719B5C,),
            0x726300: (0x70A963,),
            0x726340: (0x726331, 0x70B08B, 0x70B27D, 0x70B43E),
            0x726540: (0x719CBF, 0x719ED1),
            0x5A5F90: (0x70B1BC, 0x70B37D),
        },
    )
    instructions(
        c,
        {
            0x70A293: 'mov dword ptr [ebp - 0xe8], 0xffffffff',
            0x7198E0: 'mov dword ptr [ebp - 0x24], 0xffffffff',
            0x70A7D0: 'cmp ecx, dword ptr [eax + 0x40]',
            0x70A7D3: 'jge 0x70a85f',
            0x70A7E5: 'jle 0x70a85f',
            0x70AEAD: 'jge 0x70af45',
            0x70AEBF: 'jle 0x70af45',
            0x719B0F: 'cmp eax, dword ptr [edx + 8]',
            0x719B12: 'jge 0x719b8a',
            0x719B1D: 'jle 0x719b8a',
            0x726FD7: 'mov ecx, 0x2b',
            0x727017: 'mov ecx, 0x19',
            0x70A94E: 'cmp dword ptr [ebp - 0x83a0], 0xa',
            0x70A955: 'jbe 0x70a968',
            0x70B01A: 'cmp dword ptr [ebp - 0x8424], 0xa',
            0x70B021: 'jbe 0x70b090',
            0x719C5B: 'cmp dword ptr [ebp - 0x1dc], 0xa',
            0x719C62: 'jbe 0x719cc4',
            0x72631A: 'mov ecx, dword ptr [eax + 4]',
            0x70B062: 'mov edx, dword ptr [ecx + 4]',
            0x719C96: 'mov eax, dword ptr [edx + 4]',
            0x70B1AD: 'cmp ecx, dword ptr [eax + 0x40]',
            0x70B36E: 'cmp ecx, dword ptr [eax + 0x40]',
            0x719DD5: 'cmp eax, dword ptr [edx + 8]',
        },
    )
    instructions(
        c, {pc: 'mov ecx, 0x2b' for pc in (0x70A3B0, 0x70A697, 0x70AA8A, 0x70AD71, 0x70B241, 0x70B402)}
    )
    instructions(c, {pc: 'mov ecx, 0x19' for pc in (0x7199EF, 0x719AE5, 0x719E95)})
    witnesses(
        c,
        {
            465018: '> v106',
            465163: '> v106',
            471074: '> v46',
            476266: '726340',
            476281: '- 1',
            476349: '- 1',
            476410: 'v5',
            476453: 'v5',
            476621: 'v5',
            476637: 'v5',
            476688: '172',
            476699: '100',
            465230: '12',
            465266: '12',
            471132: '-1',
            471136: '-1',
            471137: 'v38',
        },
    )
    return [
        '## 不是收到一列就增加一間房',
        '',
        '以下只看 [Lobby](lobby-lists.md) 已進入的分支。L+368、+392 的資料鍵在節點 +64，L+380 在節點 +8；三者是各自串列，不是三份要串接的片段。',
        '',
        '1. case 0 清對應表。case 1、2 共用程式；鍵相等就覆寫節點內 172 或 100 B，並非 1 只新增、2 只能更新。',
        '2. `11B6904` 非零時找不到才尾插。為零時在掃描中也測「前鍵 < 新鍵 < 現鍵」，前鍵初值 −1；成立就在現鍵之前插。未命中才尾插。**不是整張表重排。**',
        '3. 1、2 處理後筆數大於 10 就刪一次尾節點（`70B08B / 70A963 / 719CBF`）。這一步早於補位，不能等同「固定回傳十筆」。',
        '4. case 3 找同鍵，先放一筆空列，鍵保留。172 B 列的 +60…+71 清零，100 B 列的兩組短值和 +84 設 −1 等；不能假設整筆清零。只有旗標為零才另刪節點。此支沒有下方補位呼叫。',
        '',
        '插入可回查 `7266F0 / 726830 / 726D20 / 726DB0`；刪除看 `726340 / 726540`。`726300` 取表頭的前一個節點交 `726340`。',
    ]


def filling(c, record):
    rows = {
        368: ((0x70A039, None), (0x70B0B0, 0x70B0A5), (0x70B457, None), (0x70B4B1, 0x70B4A6)),
        392: ((0x709F7E, None), (0x70A988, 0x70A97D), (0x70B296, None), (0x70B484, 0x70B479)),
        380: ((0x719697, None), (0x719CF3, 0x719CE8), (0x719EE3, None), (0x719F19, 0x719F0E)),
    }
    instructions(
        c,
        {
            0x70B096: 'cmp dword ptr [eax + 0x288], 1',
            0x70B497: 'cmp dword ptr [edx + 0x288], 1',
            0x70A96E: 'cmp dword ptr [edx + 0x288], 9',
            0x70B46A: 'cmp dword ptr [ecx + 0x288], 9',
            0x719CCA: 'cmp dword ptr [ecx + 0x288], 5',
            0x719CD9: 'cmp dword ptr [edx + 0x28c], 2',
            0x719EF0: 'cmp dword ptr [ecx + 0x288], 5',
            0x719EFF: 'cmp dword ptr [edx + 0x28c], 2',
            0x715738: 'mov ecx, 0xa',
            0x716690: 'mov ecx, 0xa',
            0x7159D7: 'mov ecx, 0xa',
            0x715780: 'jge 0x715878',
            0x7166D8: 'jge 0x7167d0',
            0x7159C5: 'cmp dword ptr [ebp - 4], 9',
            0x7157F5: 'imul eax, eax, 0xa',
            0x71674D: 'imul eax, eax, 0xa',
            0x715A83: 'imul eax, eax, 0xa',
            0x715842: 'add ecx, 0x170',
            0x71679A: 'add ecx, 0x188',
            0x715AE2: 'add ecx, 0x17c',
        },
    )
    calls(c, {0x726D20: (0x715848, 0x7167A0), 0x726DB0: (0x715AE8,)})
    witnesses(
        c,
        {
            469536: '/ 10',
            469537: '% 10',
            469553: '10 * v15',
            469889: '10 * v15',
            469598: '!= 3',
            469595: '!= 1',
            469614: '> 9',
            469638: '10 * v22',
        },
    )
    lines = table('L+', '筆數 L+', '列寬', '鍵+', '頁 L+', '候選模式 m', '補位', '重畫')
    for which, sites in rows.items():
        key, width, page, m, helper, draw = LISTS[which]
        for case, (redraw, caller) in zip(('0', '1/2', '3', '4'), sites, strict=True):
            calls(c, {draw: (redraw,)})
            if caller:
                calls(c, {helper: (caller,)})
            record(
                'lobby-updates',
                which,
                which + 4,
                width,
                key,
                m,
                page,
                case,
                f'{caller:X}' if caller else None,
                f'{helper:X}' if caller else None,
                f'{redraw:X}',
            )
        lines.append(
            row(
                which,
                which + 4,
                width,
                key,
                page,
                m if which != 380 else '5 或 a=2',
                f'{helper:X}',
                f'{draw:X}',
            )
        )
    return [
        '## 索引空位也佔一個節點',
        *lines,
        '',
        '條件只列 case 1/2、4 的呼叫點。L+380 的 `7158A0` 內部另排除 m=2、6、1 或 a=1、3。m、a 指 L+648、+652。實際重畫還有[畫面條件](lobby-rows.md)。',
        '',
        '以下只驗非負、同一頁且鍵遞增的補位例。比較 `鍵 % 10` 與從零起的格號。相同才前進到下一節點；少了就先插入 `10 × (鍵整除10) + 格號`。**補到既有鍵為止，不補滿頁尾**。+380 還檢格號是否大於 9。其他順序不在這組推演內。',
    ]


def describe(rows):
    return csv(f'{r.key}:{r.rev if r.rev is not None else "_"}' for r in rows)


def examples(record):
    lines = table('情境', 'case:鍵', '動作', '補鍵', '結果（鍵:版號）')
    seq = [(1, 24), (2, 21), (1, 21), (3, 21), (4, None), (3, 99), (0, None)]
    end = [(1, x) for x in range(21, 31)] + [(2, 20), (3, 25), (1, 30)]
    for name, which, m, a, keep, events in [
        ('rooms', 368, 1, 0, 0, seq),
        ('practice', 392, 9, 0, 0, seq),
        ('teams', 380, 5, 0, 0, seq),
        ('alt', 380, 7, 2, 0, seq),
        ('ordered', 368, 2, 0, 0, end),
        ('append', 368, 2, 0, 1, end),
        ('held', 392, 10, 0, 1, seq),
        ('alt-off', 380, 5, 1, 1, seq),
    ]:
        items = []
        for step, (case, key) in enumerate(events, 1):
            before = describe(items)
            items, action, lost, added = update(items, which, m, a, keep, case, key, step)
            after = describe(items)
            record(
                'lobby-traces',
                name,
                step,
                which,
                m,
                a,
                keep,
                case,
                key,
                before,
                action,
                lost,
                csv(added),
                after,
            )
            if name in ('rooms', 'held') and step <= 5:
                lines.append(
                    row(
                        name,
                        f'{case}:{key if key is not None else "–"}',
                        action,
                        csv(added) or '–',
                        after or '–',
                    )
                )
            if name in ('append', 'ordered') and step == 11:
                require(lost == (20 if keep else 30), 'tail example')
    return [
        '## 例：case 3 之後再來 case 4',
        '',
        '版號用本例步數，`_` 表示空列。rooms 是 +368、m=1、旗標 0；held 是 +392、m=10、旗標非零。每列先做本次動作才記結果，並非捕捉到的先後。',
        *lines,
        '',
        'rooms 第 4 步刪掉 21，第 5 步因 22 還在而補回一筆**空的** 21。held 留下 21 節點並保持 24 在前。兩例都不能把節點數直接當有人的房間數。',
        '',
        '`lobby-traces.tsv` 的 ordered / append 固定 m=2，先依序存 21…30，再給 20。旗標 0 時插在 21 前，刪掉 30；旗標非零時自己排在尾端又被刪。',
    ]


def echo(c, record):
    screen(c, 18, 'RoomJoin', {40: 0x84B4F0})
    instructions(
        c,
        {
            0x5F7F2A: 'movzx eax, byte ptr [eax + 0x94]',
            0x84807A: 'mov eax, dword ptr [eax + 0xc4]',
            0x70A435: 'push 0x12',
            0x70A45D: 'je 0x70a4d3',
            0x70A46A: 'cmp eax, dword ptr [ebp - 0xa4]',
            0x70A470: 'jne 0x70a4d3',
            0x84B6C5: 'cmp dword ptr [ebp + 8], 3',
            0x84B6D5: 'push 0x11',
            0x84B6F6: 'cmp dword ptr [eax + 0xbc], 2',
            0x84B705: 'cmp dword ptr [ecx + 0xbc], 5',
            0x84B764: 'push 3',
            0x84B769: 'call 0x596190',
        },
    )
    witnesses(
        c,
        {
            603481: 'case 3',
            603483: '0x11u',
            603487: 'strlen',
            603495: ', 3,',
            464949: '3,',
            465011: '3,',
            465076: 'v109[14]',
            465138: 'v109[14]',
        },
    )
    for which, flag, compare, copy, active in [
        (392, 1, 0x70A39E, 0x70A3B0, 0x70A456),
        (392, 0, 0x70A685, 0x70A697, 0x70A73D),
        (368, 1, 0x70AA78, 0x70AA8A, 0x70AB30),
        (368, 0, 0x70AD5F, 0x70AD71, 0x70AE17),
    ]:
        key, length, command = active + 15, active + 40, active + 101
        calls(c, {0x5F7F20: (active,), 0x848070: (key,)})
        instructions(
            c,
            {
                length: 'push 0x11',
                length + 2: 'lea edx, [ebp - 0xb7]',
                command: 'push 3',
                command + 16: 'mov edx, dword ptr [eax + 0xa0]',
            },
        )
        record(
            'lobby-echo',
            which,
            flag,
            f'{compare:X}',
            f'{copy:X}',
            f'{active:X}',
            f'{key:X}',
            f'{length:X}',
            f'{command:X}',
            '84B4F0',
        )
    return [
        '## 同鍵覆寫還會檢查另一畫面',
        '',
        '3002 的兩張表、兩種旗標共四處：覆寫後查工廠 18 RoomJoin 的 +148，非零且 `848070` 讀到的 +196 等於這個鍵，才傳列 +37 的 17 B 給其 +160（v40），本地命令 3。',
        '',
        '`84B4F0` L603481–603498 的 case 3 在自身 +188 為 2 或 5 時另看字串是否空，空則提案關閉 18。**這不是 3002 的 case 3**，也不是房間已加入的證據。',
    ]


def report(c, sc, record, check):
    lines = [
        '# 大廳清單異動｜同鍵、尾端和空列',
        '',
        '[頻道與大廳](../lobby.md) · [輸入欄位](lobby-lists.md) · [十個格](lobby-rows.md) · [按鈕](lobby-actions.md)',
        '',
    ]
    for section in (mutations(c), filling(c, record), examples(record), echo(c, record), flags(c, record)):
        lines.extend([*section, ''])
    publish('lobby-updates.md', lines, check)
