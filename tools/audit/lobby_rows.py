"""From one local Lobby entry to a slot and the requested art. Not a UI emulator."""

from client import instructions, publish, require, row, table
from creation_ui import csv, witnesses
from lobby_lists import team_value
from lobby_panel import CAPTIONS, POS
from lobby_ui import calls
from lobby_updates import LISTS

TABLES = {
    'lobby-placement': 'list function mode alt flag page ordinal key populated counter test candidate slot next',
    'lobby-cells': 'example list flag L188 G5714 capacity row80 side values col requests final caption',
    'lobby-status': 'list state second enable icon caption',
    'lobby-art': 'list state flag byte G4760 G6595 G6701 byteOn row92 row98 observer member256 caption',
}


def place(which, m, a, flag, page, ordinal, key, populated):
    """One iteration: test, pre-bounds value, actual slot (None = skip), next sequential counter."""
    require(which in LISTS, 'draw list')
    if m in ((1, 2) if which == 380 else (5, 6)):
        return 'mode', None, None, ordinal
    if not populated:
        return 'skip', None, None, ordinal
    keyed = m == LISTS[which][3] or (which == 380 and a == 2)
    candidate = key - 10 * page if keyed else ordinal
    if not 0 <= candidate < 10:
        return 'bounds', candidate, None, ordinal
    return 'key' if keyed else 'order', candidate, candidate, ordinal + int(which != 368 or flag == 1)


def positions(which, values, *, sides=(), capacity=0, flag=1, local=1, g5714=0, row80=1):
    """Image arguments by column, in order, for a row that made it through place()."""
    require(which in LISTS, 'cell list')
    writes = [[] for _ in range(6)]
    if which == 380:
        require(len(values) == 5 and any(v >= 0 for v in values), 'populated team row')
        if row80 and not g5714:
            for i, v in enumerate(values):
                writes[i].append(team_value(local, v)[1] if v >= 0 else 7)
    else:
        require(0 < len(values) <= 6 and 0 <= capacity <= 6, 'room cell example')
        if which == 392:
            for i, dest in enumerate(writes):
                dest.append(8)
                if i < capacity:
                    dest.append(7)
                if i < len(values):
                    dest.append(values[i])
        elif flag == 1 and capacity in (2, 4, 6):
            for dest in writes[:capacity]:
                dest.append(7)
            left = 0
            right = capacity - 1
            mid = capacity // 2
            for side, v in zip(sides, values, strict=True):
                if not side:
                    writes[left].append(v)
                    left = min(left + 1, mid - 1)
                else:
                    writes[right].append(v)
                    right = max(right - 1, mid)
    return tuple(tuple(x) for x in writes)


def status(which, state, second):
    require(which in LISTS, 'status list')
    if which == 380:
        return state != -1, {0: int(second), 1: 2, 2: 3}.get(state)
    return state != 0, 3 if state == 3 else int(second)


def badges(which, state, flag, byte, g4760, g6595, g6701, on, row92, mode):
    """Requests to show +268 (observer) and +256 (mode), isolated after clearing; not permissions."""
    require(which in LISTS, 'badge list')
    base = g4760 in (0, 1)
    if which == 380:
        show = flag == 1 and base and mode in (0, 3, 6) and row92 == 0 and on == 1
        return show, {0: 0, 4: 1, 6: 2}.get(mode) if base and g6701 else None
    if which == 368:
        allowed = (base and not g6595) if flag == 1 else byte == 1
        return allowed and state == 3 and on == 1, None
    return False, None


def placement(c, record):
    calls(
        c,
        {
            0xC41F80: (0x716928, 0x716945, 0x715C68, 0x715C85, 0x7179E0, 0x7179FD),
            0xC48470: (0x71695F, 0x715C9F, 0x717A17, 0x716CB0, 0x715FCC, 0x717DDF, 0x717E04),
            0x718500: (0x717892, 0x71651C, 0x7184EA),
        },
    )
    instructions(
        c,
        {
            0x716903: 'cmp dword ptr [ebp - 0x124], 0xa',
            0x716A99: 'cmp dword ptr [ebp - 0x128], 6',
            0x715C43: 'cmp dword ptr [ebp - 0x124], 0xa',
            0x715DD9: 'cmp dword ptr [ebp - 0x128], 6',
            0x7179BB: 'cmp dword ptr [ebp - 0x11c], 0xa',
            0x717B51: 'cmp dword ptr [ebp - 0x120], 6',
            0x716AEB: 'cmp dword ptr [ecx + 0x288], 6',
            0x716AFF: 'cmp dword ptr [edx + 0x288], 5',
            0x716BCA: 'cmp dword ptr [ebp - 0x1a0], 0',
            0x716BEC: 'cmp dword ptr [edx + 0x288], 1',
            0x716BFB: 'mov ecx, dword ptr [eax + 0x23c]',
            0x716C01: 'imul ecx, ecx, 0xa',
            0x715E2B: 'cmp dword ptr [ecx + 0x288], 6',
            0x715E3F: 'cmp dword ptr [edx + 0x288], 5',
            0x715F0A: 'cmp dword ptr [ebp - 0x1a0], 0',
            0x715F2C: 'cmp dword ptr [edx + 0x288], 9',
            0x715F3B: 'mov ecx, dword ptr [eax + 0x23c]',
            0x715F41: 'imul ecx, ecx, 0xa',
            0x717BBA: 'cmp dword ptr [eax + 0x288], 2',
            0x717BCE: 'cmp dword ptr [ecx + 0x288], 1',
            0x717CDC: 'cmp dword ptr [ebp - 0x198], 5',
            0x717CEB: 'movsx eax, word ptr [ebp + edx*2 - 0x14c]',
            0x717CF3: 'cmp eax, -1',
            0x717D1E: 'cmp dword ptr [edx + 0x288], 5',
            0x717D2D: 'cmp dword ptr [eax + 0x28c], 2',
            0x717D3C: 'mov edx, dword ptr [ecx + 0x244]',
            0x717D42: 'imul edx, edx, 0xa',
            0x716C1D: 'cmp dword ptr [ebp - 0x1e0], 0',
            0x716C24: 'jl 0x716c2f',
            0x716C26: 'cmp dword ptr [ebp - 0x1e0], 0xa',
            0x716C2D: 'jl 0x716c3b',
            0x715F5D: 'cmp dword ptr [ebp - 0x1e0], 0',
            0x715F64: 'jl 0x715f6f',
            0x715F66: 'cmp dword ptr [ebp - 0x1e0], 0xa',
            0x715F6D: 'jl 0x715f7b',
            0x717D5E: 'cmp dword ptr [ebp - 0x128], 0',
            0x717D65: 'jl 0x717d70',
            0x717D67: 'cmp dword ptr [ebp - 0x128], 9',
            0x717D6E: 'jle 0x717d75',
            0x716C6E: 'movzx ecx, byte ptr [0x11b6a99]',
            0x716C77: 'je 0x716c92',
            0x716C8B: 'mov dword ptr [ecx + eax*4 + 0x1bc], edx',
            0x717BA4: 'mov dword ptr [edx + ecx*4 + 0x194], 0',
            0x717DBA: 'mov dword ptr [ecx + eax*4 + 0x194], edx',
            0x716E41: 'jne 0x7177c1',
            0x7177B6: 'add ecx, 1',
            0x7177B9: 'mov dword ptr [ebp - 0x18], ecx',
            0x7177BC: 'jmp 0x71788c',
            0x71789E: 'jmp 0x716b52',
            0x71648D: 'add eax, 1',
            0x7184D9: 'add eax, 1',
            0x7184DF: 'jmp 0x717c49',
        },
    )
    witnesses(
        c,
        {
            470016: '172',
            469731: '172',
            470316: '100',
            470020: 'v59 = 0',
            470022: '10 *',
            469737: '10 *',
            470327: '10 *',
            470201: '++v66',
            469809: '++v35',
            470455: '++v33',
            470221: '718500',
            469828: '718500',
            470459: '718500',
        },
    )
    lines = table('L+', '函式', 'm', 'a', '11B69B4', '19', '20', '21 空', '24', '29', '30', '末計數')
    for which, m, a, flag in [
        (368, 1, 0, 1),
        (368, 2, 0, 1),
        (368, 2, 0, 0),
        (368, 5, 0, 1),
        (392, 9, 0, 0),
        (392, 10, 0, 0),
        (380, 5, 0, 1),
        (380, 6, 0, 1),
        (380, 6, 2, 1),
        (380, 2, 2, 1),
    ]:
        counter = 0
        slots = []
        fn = f'{LISTS[which][5]:X}'
        for i, key in enumerate((19, 20, 21, 24, 29, 30)):
            result = place(which, m, a, flag, 2, counter, key, key != 21)
            record('lobby-placement', which, fn, m, a, flag, 2, i, key, int(key != 21), counter, *result)
            counter = result[3]
            slots.append('–' if result[2] is None else result[2])
        lines.append(row(which, fn, m, a, flag, *slots, counter))
    return [
        '## 先清十列，再決定哪些列要畫',
        '',
        '三支都先清文字、停用單選子項、關閉狀態等圖與每列六個位置。再看 L+648（m）、+652（a）和資料。下表只算一次遍歷的格號，假設頁欄為 2、依序給鍵 19、20、21、24、29、30，只有 21 是空列。這是繪製測試，不是補位輸入。',
        *lines,
        '',
        '- 普通與練習 +368 / +392：m=5、6 清完就不遍歷。n=0 跳過；m 各為 1 / 9 時格號是 `鍵−10×L+572`，其他取計數。',
        '- 隊伍 +380：m=1、2 清完就不遍歷。五個 A（列 +68 起）全負則跳過；m=5 **或** a=2 時取 `鍵−10×L+580`，否則取計數。是否補位另查 `7158A0`。',
        '- PE 都有號檢查 `0 ≤ 格號 ≤ 9`。跳過、越界都不加計數。`7167F0` 的 `++v66` 在 `11B69B4=1` 臂內（`716E41 → 7177C1` 可跳過 `7177B6`），所以表中第三列多次指向 0。這不表示格 0 最後只留最後一筆的全部屬性。',
        '- `7178C0` 在清畫面時也清 L+404 的十個指標，再按格存列址。`7167F0` 在 byte `11B6A99` 非零時存入 L+444 起。`718500` 重取[選框](lobby-panel.md)：+368 在有效格內呼叫，+392、+380 在遍歷結束後。局部變數取首格不等於寫回單選值。',
    ]


def cells(c, record):
    instructions(
        c,
        {
            0x71700F: 'cmp dword ptr [ebp - 0x19c], 2',
            0x7171E6: 'cmp dword ptr [ebp - 0x19c], 4',
            0x71746F: 'cmp dword ptr [ebp - 0x19c], 6',
            0x717476: 'jne 0x7177b3',
            0x71715E: 'cmp dword ptr [ebp + edx - 0x18c], 0',
            0x717171: 'mov ecx, dword ptr [ebp + eax - 0x184]',
            0x7171FD: 'mov dword ptr [ebp - 0x200], 3',
            0x7173FA: 'cmp dword ptr [ebp - 0x1fc], 1',
            0x71744D: 'cmp dword ptr [ebp - 0x200], 2',
            0x717486: 'mov dword ptr [ebp - 0x20c], 5',
            0x717700: 'cmp dword ptr [ebp + edx - 0x18c], 0',
            0x717713: 'mov ecx, dword ptr [ebp + eax - 0x184]',
            0x717743: 'cmp dword ptr [ebp - 0x208], 2',
            0x717796: 'cmp dword ptr [ebp - 0x20c], 3',
            0x7163B1: 'cmp eax, dword ptr [ebp - 0x19c]',
            0x7163B9: 'push 7',
            0x716406: 'cmp ecx, dword ptr [ebp - 0x1a0]',
            0x716455: 'mov eax, dword ptr [ebp + edx - 0x184]',
            0x7164C6: 'cmp dword ptr [ebp - 0x134], 6',
            0x7164CF: 'push 4',
            0x7164EB: 'mov eax, dword ptr [ebp - 0x13c]',
            0x716417: 'movsx eax, word ptr [ebp + edx - 0x188]',
            0x716425: 'idiv ecx',
            0x716444: 'idiv ecx',
            0x717120: 'movsx eax, word ptr [ebp + ecx - 0x188]',
            0x71712E: 'idiv ecx',
            0x71714D: 'idiv ecx',
            0x717ED2: 'cmp dword ptr [ebp - 0x140], 0',
            0x717F0B: 'cmp dword ptr [ebp - 0x1a0], 5',
            0x717F43: 'mov dl, byte ptr [ecx + 0x1652]',
            0x717F58: 'jne 0x71800f',
            0x717FA0: 'movsx edx, word ptr [ebp + ecx*2 - 0x14c]',
            0x717FAC: 'push 7',
            0xC416A3: 'cmp dword ptr [ebp + 8], 0',
            0xC416B5: 'jg 0xc416bb',
            0xC4081E: 'jge 0xc40826',
            0xC40820: 'cmp dword ptr [ebp + 8], 0',
            0xC409FA: 'mov eax, dword ptr [eax + 0xe8]',
        },
    )
    for fn, v, count in [(0x7167F0, 7, 12), (0x715B30, 8, 6)]:
        require(sum((op, arg) == ('push', str(v)) for _, op, arg in c.asm(fn)) == count, 'position defaults')
    calls(
        c,
        {
            0xC407F0: (
                0x717085,
                0x71719C,
                0x7171D7,
                0x7173F5,
                0x717448,
                0x71773E,
                0x717791,
                0x7161AB,
                0x71638B,
                0x7163DE,
                0x716480,
                0x717FD1,
                0x71800A,
            ),
            0xC409F0: (0xC40810,),
        },
    )
    witnesses(
        c,
        {
            470093: 'case 2',
            470112: 'case 4',
            470138: 'v56 > 2',
            470146: 'v57 < 1',
            470151: 'case 6',
            470185: 'v53 > 3',
            470193: 'v54 < 2',
            469798: 'v30[16]',
            469803: 'v30[15]',
            469812: 'v30[42]',
            469815: 'v30[40]',
            470354: '144',
            470355: '5714',
            470368: 'v2, 7',
            1077850: 'C409F0',
        },
    )
    lines = table('情境', 'L+', '容量', '側', '原圖號或 A', *range(6))
    sides = (0, 1, 0)
    vals = (2, 4, 1)
    team = (20, -1, 17, 21, 0)
    for tag, which, capacity, side, values, flag, local, g, gate in [
        ('room4', 368, 4, sides, vals, 1, 1, 0, 1),
        ('room6', 368, 6, sides, vals, 1, 1, 0, 1),
        ('left', 368, 4, (0, 0, 0), vals, 1, 1, 0, 1),
        ('flag0', 368, 4, sides, vals, 0, 1, 0, 1),
        ('practice', 392, 4, sides, vals, 1, 1, 0, 1),
        ('team', 380, 0, (), team, 1, 1, 0, 1),
        ('hidden', 380, 0, (), team, 1, 1, 1, 1),
        ('row80', 380, 0, (), team, 1, 1, 0, 0),
        ('raw', 380, 0, (), team, 1, 0, 0, 1),
    ]:
        seq = positions(
            which, values, sides=side, capacity=capacity, flag=flag, local=local, g5714=g, row80=gate
        )
        out = []
        for col, writes in enumerate(seq):
            v = writes[-1] if writes else None
            caption = POS[v] if v is not None and 0 <= v < len(POS) else None
            record(
                'lobby-cells',
                tag,
                which,
                flag,
                local if which == 380 else None,
                g if which == 380 else None,
                capacity or None,
                gate if which == 380 else None,
                csv(side),
                csv(values),
                col,
                csv(writes),
                v,
                caption,
            )
            out.append(v if v is not None else '–')
        lines.append(row(tag, which, capacity or '–', csv(side) or '–', csv(values), *out))
    return [
        '## 同一批值，六個圖位怎麼排',
        '',
        '表中 0…5 是相對格，內容是最後交給換圖函式的**實參**。– 是沒送圖號。`lobby-cells.tsv` 的 requests 保留每格的全部寫序。',
        *lines,
        '',
        '1. 普通：`11B69B4=1` 且容量 2、4、6，先把容量內格子設 7。列 +80 是側，0 由左至中，非零由右至中，取 +88 的圖號；每人步進 12。同側游標到內緣就停，第三例的左側第 1 格收到 `7,4,1`。',
        '2. 練習：先六格 8，容量內改 7，再依人員次序從第 0 格覆寫，不按側分。練習組 +272 在列 +168=6 時選 4，否則取列 +160。普通的容量 2 和練習路徑還能在 PE 看到 +84 有號短值除 10；換圖實參仍取 +88。',
        '3. 隊伍：列 +80 非零且 G+5714 為零才指定前五格。負用 7，其他取[改寫後的 A](lobby-lists.md)。team 的六格依圖集為 `SG/SF、All、All、PF/C、C、–`。第六格沒有呼叫，不是填 7。',
        '',
        '`C41690` 檢目標索引，`C407F0` 另看有無圖和圖號範圍。raw 例的 20、21 超出本 BML 的 20 張圖，沒有對應圖文；不把最後一次要求當作已顯示。',
    ]


def status_art(c, record):
    calls(
        c,
        {
            0xC415F0: (
                0x716DAB,
                0x716E19,
                0x716E35,
                0x7160C7,
                0x716135,
                0x716151,
                0x718065,
                0x7180C0,
                0x71812E,
                0x71814A,
                0x7183F8,
                0x71844A,
                0x71849C,
            )
        },
    )
    instructions(
        c,
        {
            0x716C92: 'cmp dword ptr [ebp - 0x1dc], 0',
            0x716DB5: 'cmp dword ptr [ebp - 0x1dc], 3',
            0x717DC1: 'cmp dword ptr [ebp - 0x13c], -1',
            0x718014: 'cmp dword ptr [ebp - 0x13c], 2',
            0x718050: 'push 3',
            0x71806F: 'cmp dword ptr [ebp - 0x13c], 1',
            0x7180AB: 'push 2',
            0x7180CA: 'cmp dword ptr [ebp - 0x13c], 0',
            0x716E3A: 'cmp dword ptr [0x11b69b4], 1',
            0x716E72: 'mov cl, byte ptr [eax + 0x19c3]',
            0x716E87: 'jne 0x716fdc',
            0x716EB8: 'mov edx, dword ptr [ecx + 0x1298]',
            0x716F52: 'cmp dword ptr [ebp - 0x1dc], 3',
            0x716F5B: 'movzx eax, byte ptr [ebp - 0x140]',
            0x7177C8: 'cmp edx, 1',
            0x717804: 'cmp dword ptr [ebp - 0x1dc], 3',
            0x71780D: 'movzx eax, byte ptr [ebp - 0x140]',
            0x71814F: 'cmp dword ptr [0x11b69b4], 1',
            0x718187: 'mov ecx, dword ptr [eax + 0x1298]',
            0x7181E0: 'movsx edx, word ptr [ebp - 0x12e]',
            0x7181F2: 'cmp eax, 3',
            0x7181FE: 'cmp ecx, 6',
            0x718203: 'cmp dword ptr [ebp - 0x134], 0',
            0x71820C: 'movzx edx, byte ptr [ebp - 0x130]',
            0x718213: 'cmp edx, 1',
            0x7182E0: 'mov dl, byte ptr [ecx + 0x1a2d]',
            0x718395: 'cmp dword ptr [ebp - 0x22c], 4',
            0x71839E: 'cmp dword ptr [ebp - 0x22c], 6',
        },
    )
    witnesses(
        c,
        {
            469746: 'v30[0]',
            469759: '== 3',
            469769: 'strlen',
            470035: 'strlen',
            470038: 'itoa',
            470056: 'strlen',
            470342: 'strlen',
            470346: 'strlen',
            470402: 'SHIWORD',
            470404: 'LOBYTE',
            470422: '6701',
        },
    )
    lines = table('L+', '狀態', '單選開', '第二字串空', '非空')
    for which in LISTS:
        for state in (-1, 0, 1, 2, 3):
            pair = []
            for second in (0, 1):
                enabled, v = status(which, state, second)
                caption = CAPTIONS[11][v] if v is not None else None
                record('lobby-status', which, state, second, int(enabled), v, caption)
                pair.append(caption or '–')
            if which != 392:
                lines.append(row(which, state, int(enabled), *pair))
    for which, values in [
        (
            368,
            [
                (state, flag, byte, g, b, None, on, None, None)
                for (flag, byte) in ((1, 0), (0, 0), (0, 1))
                for (g, b) in ((0, 0), (1, 0), (0, 1), (2, 0))
                for state, on in ((1, 1), (3, 1), (3, 0))
            ],
        ),
        (
            380,
            [
                (2, flag, None, g, None, b, on, cnt, mode)
                for flag, g, b in ((1, 0, 1), (1, 1, 0), (1, 2, 1), (0, 0, 1))
                for on, cnt in ((1, 0), (0, 0), (1, 1))
                for mode in (0, 3, 4, 6)
            ],
        ),
    ]:
        for case in values:
            show, v = badges(which, *case)
            record('lobby-art', which, *case, int(show), v, CAPTIONS[10][v] if v is not None else None)
    return [
        '## 單選、狀態、觀戰是三件事',
        '',
        '已通過格號檢查，從剛清除的格開始算。房名空時房號不寫數字。下表的第二字串在普通／練習的 +37，隊伍的 +41；狀態各看列 +0 / +84。+392 的狀態同 +368。',
        *lines,
        '',
        '「鎖」只取圖意，不能從它推定是否能加入。以下另算 +268 的「觀戰」與 +256 的模式圖。`lobby-art.tsv` 只列部分旗標例，byte 指 `11B6A99`，flag 指 `11B69B4`。',
        '',
        '- 普通 flag=1：G+6595 為零、G+4760 是 0 或 1、狀態 3 且列 +156=1 才開觀戰圖。flag≠1 的另支需 byte=1，仍看狀態 3、+156=1，未見前兩個 G 檢查。練習沒有這段開圖。',
        '- 隊伍：G+4760 為 0 或 1 時，flag=1、列 +98 為 0／3／6、+92 為零且 +96=1 才開觀戰圖。另在 G+6701 非零且 G+4760 為 0 或 1 時，+98 的 0、4、6 選模式圖 0、1、2；**3 能通過觀戰圖條件，卻不在模式圖三值內**。',
    ]


def report(c, sc, record, check):
    lines = [
        '# 大廳畫列｜十列、六格與三種條件',
        '',
        '[頻道與大廳](../lobby.md) · [欄位](lobby-lists.md) · [空列](lobby-updates.md) · [圖文和座標](lobby-panel.md) · [分頁](lobby-pages.md)',
        '',
    ]
    for section in (placement(c, record), cells(c, record), status_art(c, record)):
        lines.extend([*section, ''])
    publish('lobby-rows.md', lines, check)
