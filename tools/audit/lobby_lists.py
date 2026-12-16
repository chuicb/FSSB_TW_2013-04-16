"""Lobby list readers: one branch at a time, separate input offsets from the local list nodes."""

from typing import NamedTuple

from client import instructions, publish, require, row, table
from creation_ui import csv, witnesses
from lobby_ui import calls, copies, screen

ROUTE = {
    (3002, 'Lobby'): 0x709E00,
    (8002, 'Lobby'): 0x719430,
    (8002, 'VSLobby'): 0xA8B1B0,
    (8002, 'ClubLobby'): 0x649F70,
}
WIDTHS = {
    3002: (4, 4, 4, 4, 4, 4, 33, 17, 4, 4, 4, 4, 4, 1, 4, 4, 4, 2, 2, 4, 2, 4, 4),
    8002: (4, 4, 4, 4, 4, 4, 4, 33, 17, 4, 2, 2, 4, 4, 2, 1, 4, 4),
}
LOOPS = {3002: range(19, 22), 8002: range(10, 12)}
# Relative to the first byte of the local row. The offsets of the two shorts differ in ClubLobby.
ROOM = {
    0: '狀態圖／單選',
    4: '房名',
    37: '第二字串／18',
    56: '列鍵／房號',
    60: '人數 n',
    64: '容量圖分支',
    68: '',
    168: '練習圖分支',
    156: '觀戰圖',
    160: '練習圖號',
    164: '',
    76: '',
    72: '',
    74: '',
    80: '側',
    84: '',
    88: '位置圖號',
}
TEAM = {
    0: '列鍵／房號',
    4: '所屬比對',
    8: '房名',
    41: '第二字串／18',
    88: '',
    68: '位置圖號 A',
    58: '短值 B',
    84: '狀態圖／單選',
    80: '位置圖條件',
    98: '模式／觀戰圖',
    96: '觀戰圖',
    92: '觀戰圖',
}
TABLES = {
    'lobby-reads': 'id scope viaVA function index pc Cline width arm start stride base offset rowOffset step use',
    'lobby-list-modes': 'id tab mode alt G5708 list first third fourth tabAfter modeAfter altAfter page readBytes',
    'lobby-lengths': 'id tab list case n indices copies bytes',
    'lobby-team-values': 'L188 input firstPass rowValue',
}


class State(NamedTuple):
    tab: int  # L+644
    mode: int  # L+648
    alt: int  # L+652


def enabled(op, tab):
    require(op in WIDTHS, 'list id')
    return tab != (1 if op == 3002 else 0)


def header(op, old, first, third, fourth=0, g5708=0):
    """Case 0 only. first/third/fourth are 1-based physical DWORDs; first is 0 for 8002 case 0.

    Return (state after header, list cleared, page destination or None). An unmatched case can
    retain a previous state and then still test it to choose whether to read the page.
    """
    t, m, a = old
    require(enabled(op, t), 'header outside selected arm')
    if op == 3002:
        if first not in (0, 1):
            return old, None, None
        if third in range(4):
            m = 1 + 8 * first + third
        return State(t, m, a), 368 + 24 * first, None if m == 2 + 8 * first else 572
    require(first == 0, 'team header case')
    if g5708 == 1 and third >= 0:
        if third in range(4):
            t, a = 3 + third // 2, third
    elif fourth in range(4):
        m = 5 + fourth
    return State(t, m, a), 380, None if m == 6 else 580


def path(op, tab, case, *, first=0, page=False, n=0):
    """Ordered copy indices for one complete example, not a parser or a validation rule."""
    if not enabled(op, tab):
        return ()
    base = (0, 1) if op == 3002 else (0,)
    if case == 0:
        if op == 3002:
            require(not page or first in (0, 1), 'no page for other list')
            return (*base, 2, 4 - first) if page else (*base, 2)
        return (0, 1, 2, 3, 4) if page else (0, 1, 2, 3)
    if case in (1, 2):
        if op == 3002:
            require(0 <= n <= 6, 'six-position example')
            return (*base, *range(5, 19), *(tuple(LOOPS[op]) * n))
        return (*base, *range(5, 10), *(tuple(LOOPS[op]) * 5), *range(12, 17))
    if case == 3:
        return (*base, len(WIDTHS[op]) - 1)
    return base


def size(op, indices):
    return sum(WIDTHS[op][i] for i in indices)


def team_value(local, v):
    first = {20: 18, 30: 18, 21: 19, 31: 19}.get(v, v) if local == 1 else v
    return first, 7 if first == 17 else first


def locations(op, which):
    """First occurrence on a chosen branch and repeat stride; no summing across the switch."""
    if which < 5:
        common = which < (2 if op == 3002 else 1)
        if op == 3002 and which in (3, 4):
            return f'0:{4 - which}', 12, 0
        return '*' if common else '0', 4 * which, 0
    if which == len(WIDTHS[op]) - 1:
        return '3', 8 if op == 3002 else 4, 0
    steps = path(op, 2, 1, n=1)
    at = steps.index(which)
    return '1/2', size(op, steps[:at]), sum(WIDTHS[op][j] for j in LOOPS[op]) if which in LOOPS[op] else 0


def layouts(c, routes, record):
    screen(c, 2, 'Lobby', {43: 0x6F4690})
    instructions(
        c,
        {
            0x709E3D: 'cmp dword ptr [eax + 0x284], 1',
            0x709E46: 'jmp 0x70b5fb',
            0x709E97: 'cmp dword ptr [ebp - 0x8488], 4',
            0x709EAA: 'jmp dword ptr [eax*4 + 0x70b618]',
            0x719451: 'cmp dword ptr [eax + 0x284], 0',
            0x71945A: 'jmp 0x71a05e',
            0x719496: 'cmp dword ptr [ebp - 0x220], 4',
            0x7194A9: 'jmp dword ptr [eax*4 + 0x71a070]',
            0x70A20E: 'cmp eax, dword ptr [ebp - 0xa0]',
            0x70A214: 'jae 0x70a293',
            0x71974C: 'cmp dword ptr [ebp - 0x94], 5',
            0x726BBD: 'mov ecx, 0x2b',
            0x726C7D: 'mov ecx, 0x19',
            0x70A697: 'mov ecx, 0x2b',
            0x719AE5: 'mov ecx, 0x19',
            0x64A3DF: 'mov ecx, 0x19',
            0xA8B632: 'mov ecx, 0x19',
        },
    )
    for jt, entries in [
        (0x70B618, [0x709EB1, 0x70A043, 0x70A043, 0x70B0C1, 0x70B45E]),
        (0x71A070, [0x7194B0, 0x7196A1, 0x7196A1, 0x719CFD, 0x719EEA]),
    ]:
        require([c.u32(jt + 4 * i) for i in range(5)] == entries, 'list cases')
    witnesses(
        c,
        {
            464801: 'switch ( v111 )',
            464901: 'v109[15]',
            470910: 'switch ( v53 )',
            470990: 'i < 5',
            476558: 'a3, 172',
            476587: 'a3, 100',
            381834: 'i < 5',
            870659: 'i < 5',
        },
    )
    lines = table('ID', '讀 VA', '輸入位移', '寬', '列+', 'Lobby 畫面用法')
    for (op, scope), fn in ROUTE.items():
        (r,) = [r for r in routes if r.op == op and r.scope == scope]
        require(r.fn == fn and r.arg == 1, f'{scope} {op} list reader')
        sites = copies(c, fn, WIDTHS[op], LOOPS[op])
        base = sites[5].offset
        meaning = ROOM if op == 3002 else TEAM
        offsets = [p.offset - base for p in sites[5:-1]]
        expected = list(meaning)
        if scope == 'ClubLobby':
            expected[5:7] = [70, 60]
        require(
            offsets == expected and all(p.base == 'EBP' for p in sites[5:]), f'{scope} {op}: row projection'
        )
        pages = [p.offset for p in sites if p.base == scope]
        require(
            pages == ([572, 572] if op == 3002 else [{'Lobby': 580, 'ClubLobby': 300, 'VSLobby': 1268}[scope]]),
            'page member',
        )
        for i, p in enumerate(sites):
            part, start, stride = locations(op, i)
            require(p.step == ((12 if op == 3002 else 2) if stride else 0), f'{scope} {op}: indexed stores')
            offset = note = None
            if part == '1/2':
                offset = p.offset - base
                if scope == 'Lobby':
                    note = meaning[offset]
                    lines.append(
                        row(
                            op,
                            f'{p.pc:X}',
                            str(start) + (f'+{stride}i' if stride else ''),
                            p.width,
                            str(offset) + (f'+{p.step}i' if p.step else ''),
                            note or '未定',
                        )
                    )
            record(
                'lobby-reads',
                op,
                scope,
                f'{r.pc:X}',
                f'{fn:X}',
                i,
                f'{p.pc:X}',
                p.line,
                p.width,
                part,
                start,
                stride,
                p.base,
                p.offset,
                offset,
                p.step,
                note,
            )
    return [
        '## 兩種列，不是一串房間',
        '',
        'L 是工廠 2 Lobby，G 為共用基址。`6F4B35 → 709E00` 在 L+644 ≠ 1 時才讀 3002；`6F4C71 → 719430` 在 L+644 ≠ 0 時才讀 8002。**L+644 是 2、3 或 4 時兩者的入口檢查都可通過。**',
        '',
        '3002 的第二欄和 8002 的第一欄才是 case。兩張跳表 `70B618 / 71A070` 都把 1、2 送往同一目標。下表只列這一支，位移由輸入開頭算，含已讀的 8 或 4 B。i 從 0 起。',
        *lines,
        '',
        '- 3002：列的 +60 是 n，輸入 `99+10n` B，最後 n 組各讀 4、2、4。本機每組步長 **12**，整個列資料複製 172 B。+56 是列鍵，不是列首值。',
        '- 8002：**五次各讀兩個短值**，不是先讀五個 A 再讀五個 B。末五欄從 86 起，讀 4、4、2、1、4 到 101 B。列鍵在 +0。列資料複製 100 B，不含節點前 8 B。',
        '- `lobby-reads.tsv` 是全部分支的實體索引。arm 的 * 是共用頭，`0:1 / 0:0` 是 3002 case 0 首值 1 / 0 的互斥頁欄。base 為 EBP 時 offset 是負位移，非 EBP 才是畫面成員；rowOffset 是相對於列起點。未知用途留空。',
    ]


def modes(c, record):
    instructions(
        c,
        {
            0x709ECC: 'cmp dword ptr [ebp - 0x24], 1',
            0x709F88: 'cmp dword ptr [ebp - 0x24], 0',
            0x709F3A: 'cmp dword ptr [edx + 0x288], 0xa',
            0x709F41: 'je 0x709f67',
            0x709FF6: 'cmp dword ptr [ecx + 0x288], 2',
            0x709FFD: 'je 0x70a022',
            0x709F6D: 'add ecx, 0x188',
            0x70A028: 'add ecx, 0x170',
            0x71952C: 'mov edx, dword ptr [ecx + 0x164c]',
            0x719538: 'cmp dword ptr [ebp - 0x158], 1',
            0x719545: 'cmp dword ptr [ebp - 0x1c], -1',
            0x719549: 'jle 0x7195ef',
            0x719653: 'cmp dword ptr [eax + 0x288], 6',
            0x71965A: 'je 0x719680',
            0x719686: 'add ecx, 0x17c',
        },
    )
    for start, base in [(0x709EDE, 9), (0x709F9A, 1), (0x7195F7, 5)]:
        # Four stores 24 bytes apart. Keep the actual destination register independent.
        check_modes(c, start + 4, 24, 648, range(base, base + 4))
    check_modes(c, 0x71955B, 40, 644, [3, 3, 4, 4])
    check_modes(c, 0x71956B, 40, 652, range(4))
    calls(
        c,
        {
            0x7263E0: (0x709F73, 0x70A02E),
            0x7265E0: (0x71968C,),
            0x715B30: (0x709F7E,),
            0x7167F0: (0x70A039,),
            0x7178C0: (0x719697,),
        },
    )
    witnesses(c, {464831: '572', 464862: '572', 470921: 'v48 > -1', 470972: '580'})
    lines = table('ID', 'L+644/648/652 原值', 'G+5708', '第 1、3、4 欄', '新值', '清 L+', '頁 L+', '讀到 B')
    for op, before, first, g, thirds, fourths in [
        (3002, State(0, 1, 0), 0, 0, range(5), [None]),
        (3002, State(2, 9, 0), 1, 0, range(5), [None]),
        (3002, State(2, 9, 0), 2, 0, [0], [None]),
        (8002, State(1, 5, 0), 0, 0, [-1, 0], range(5)),
        (8002, State(3, 6, 1), 0, 1, range(-1, 5), (0, 1)),
        (8002, State(3, 5, 1), 0, 1, range(4), [1]),
    ]:
        for third in thirds:
            for fourth in fourths:
                after, cleared, page = header(op, before, first, third, fourth, g)
                length = size(op, path(op, before.tab, 0, first=first, page=page is not None))
                record('lobby-list-modes', op, *before, g, cleared, first, third, fourth, *after, page, length)
                if (op == 3002 and third in (0, 1)) or (op == 8002 and third in (-1, 2) and fourth == 1):
                    lines.append(
                        row(
                            op,
                            csv(before),
                            g,
                            csv((first, third, fourth if fourth is not None else '–')),
                            csv(after),
                            cleared or '–',
                            page or '–',
                            length,
                        )
                    )
    return [
        '## case 0：讀頁碼要看哪個狀態',
        '',
        '欄號從 1 起，3002 表中的第 4 欄是未列值的可選頁碼。8002 另有可選第 5 欄。L+644/648/652 分別簡記 t、m、a，**不是三份頁碼**。',
        *lines,
        '',
        '- 3002：首 0 / 1 時，第三欄 0…3 分別改 m 為 1…4 / 9…12；不在這四值時未見改 m。再比 **改後** 的 m，分別不是 2 / 10 才讀 L+572，然後清對應表並畫一次。首值非 0、1 仍有讀第三欄。',
        '- 8002：G+5708=1 且第三欄非負，第三欄 0、1、2、3 各令 (t,a) 為 (3,0)、(3,1)、(4,2)、(4,3)，不改 m。其他路才以第四欄 0…3 改 m 為 5…8。兩路都是 **m ≠ 6** 才讀 L+580，清 +380 再畫。`lobby-list-modes.tsv` 也試了原 m 不同的情況。',
    ]


def check_modes(c, start, step, off, values):
    code = {p: z for p, o, z in c.asm(c.fn_at(start)) if o == 'mov'}
    for i, v in enumerate(values):
        pc = start + i * step
        expect = hex(v) if v > 9 else str(v)
        require(
            code[pc].startswith('dword ptr [e') and code[pc].endswith(f' + {off:#x}], {expect}'),
            f'{pc:X}: mode store',
        )


def shapes(record):
    lines = table('ID', '分派值', '條件', '複製次數', 'bytes')
    for op, t, first in [(3002, 0, 0), (3002, 2, 1), (8002, 1, 0), (3002, 1, 0), (8002, 0, 0)]:
        active = enabled(op, t)
        for case in (1, 2, 3, 4, 5) if active else (1,):
            loop = case in (1, 2) and op == 3002 and active
            for n in range(7) if loop else (None,):
                indices = path(op, t, case, n=n or 0)
                amount = size(op, indices)
                record(
                    'lobby-lengths',
                    op,
                    t,
                    368 + 24 * first if active and op == 3002 else 380 if active else None,
                    case,
                    n,
                    csv(indices),
                    len(indices),
                    amount,
                )
                if not first and case in (1, 3, 4) and n in (None, 0, 2, 6):
                    lines.append(
                        row(
                            op,
                            case,
                            ('n=' + str(n) if loop else '本支') if active else f't={t} 不進入',
                            len(indices),
                            amount,
                        )
                    )
    return [
        '## 讀取量與去向',
        '',
        '本機例只取 0…6 人。0 B 指未進讀者主體，不推定輸入為空。`lobby-lengths.tsv` 以 indices 重複引用 `lobby-reads` 的 index；case 0 另見前表。',
        *lines,
        '',
        'case 3 在共用頭後只讀一個鍵，case 4 不多取欄。預設臂例 5 也不多取欄，卻沒有 case 4 的補位、重畫。兩者都要另查 switch 外的[按鈕和頁數](lobby-pages.md)。',
    ]


def paired(c, record):
    instructions(
        c,
        {
            0x719781: 'cmp dword ptr [eax + 0xbc], 1',
            0x719790: 'movsx edx, word ptr [ebp + ecx*2 - 0x4c]',
            0x719795: 'cmp edx, 0x1e',
            0x7197A5: 'cmp ecx, 0x14',
            0x7197AA: 'mov edx, 0x12',
            0x7197B5: 'mov word ptr [ebp + eax*2 - 0x4c], dx',
            0x7197C7: 'cmp edx, 0x1f',
            0x7197D7: 'cmp ecx, 0x15',
            0x7197DC: 'mov edx, 0x13',
            0x7197E7: 'mov word ptr [ebp + eax*2 - 0x4c], dx',
            0x7198C9: 'cmp ecx, 0x11',
            0x7198CE: 'mov edx, 7',
            0x7198D9: 'mov word ptr [ebp + eax*2 - 0x4c], dx',
            0xA8B1D1: 'cmp dword ptr [eax + 0x42c], 2',
            0xA8B2A8: 'cmp dword ptr [eax + 0x504], 2',
            0xA8B3CD: 'cmp dword ptr [0x11b6840], 0',
            0x64A184: 'cmp dword ptr [ecx + 0x164], 1',
            0x64A03C: 'cmp dword ptr [ebp - 0x14], 0',
        },
    )
    witnesses(
        c,
        {
            381836: 'v24[17] + i + 1',
            381849: 'v24[15] + i',
            381864: '== 17',
            870661: 'v38[17] + i',
            870689: '== 17',
            870641: '317',
            381816: '300',
        },
    )
    values = (-1, 7, 17, 18, 19, 20, 21, 30, 31)
    lines = table('Lobby+188', *values)
    for local in (0, 1, 2):
        for v in values:
            record('lobby-team-values', local, v, *team_value(local, v))
        lines.append(row(local, *(team_value(local, v)[1] for v in values)))
    return [
        '## 同樣讀 101 B，短值卻不在同一格',
        '',
        '8002 的三支 case 1/2 各有 18 個實體複製點中的 13 個（含首欄），展開五次後共 21 次。下表是 Lobby 的第一短值 A 存入後的改寫，欄標是原有號短值。',
        *lines,
        '',
        '- L+188 等於 1 時，20、30 改 18，21、31 改 19；之後再走五格，17 一律改 7。B 不套此式。',
        '- VSLobby `A8B1B0` 要 +1068=2。A、B 在列 +68、+58，前一組轉換看 `11B6840`；case 0 的可選頁欄看 +1284 ≠ 2，寫 +1268。',
        '- ClubLobby `649F70` 的 A、B 在列 **+70、+60**，前一組轉換看 +356。case 0 第四欄為零才另讀頁到 +300。不要把三者的模式、頁欄或節點成員互相代換。',
    ]


def report(c, sc, routes, record, check):
    lines = [
        '# 大廳列表｜3002 和 8002',
        '',
        '[頻道與大廳](../lobby.md) · [清單異動](lobby-updates.md) · [畫列](lobby-rows.md) · [分頁](lobby-pages.md)',
        '',
    ]
    for section in (layouts(c, routes, record), modes(c, record), shapes(record), paired(c, record)):
        lines.extend([*section, ''])
    publish('lobby-lists.md', lines, check)
