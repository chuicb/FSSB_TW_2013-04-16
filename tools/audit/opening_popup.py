"""4132: follow the same pointer into PopupRelax. Compare UI copy strides with display and tick sites."""

from client import instructions, require, row, single, table
from creation_ui import witnesses
from lobby_ui import panel, screen
from opening_probe import document, sites, string
from room_probe import at, destination, translated
from wire import reads

PANEL = 'ui_game/ui_relax.bml'
READ = 0x7C1170
ON = 0x7BFAC0
TABLES = {
    'opening-4132': 'section field start step width base offset stride copyVA line viewVA setVA',
    'opening-relax-rows': 'n home away tail end',
    'opening-relax-view': 'team role source child id lookupVA i position readVA drawVA clearVA target',
    'opening-countdown': 'elapsed digitBefore dt newTime t digitAfter tens ones command close',
    'opening-relax-digits': 'source child id lookupVA offset callVA i path rect target',
}


def starts(n):
    """Counting example in the range shared by the two ctor loops and the view."""
    require(0 <= n <= 3, 'PopupRelax sample n')
    return 8, 8 + 35 * n, 8 + 70 * n, 27 + 70 * n


def tick(time, remain, dt):
    """Positive timer samples and the truncating conversion in v50."""
    require(time >= 0 and dt >= 0, 'PopupRelax example')
    total = single(single(time) + single(dt))
    t = int(total)
    if t < 26:
        remain = 25 - t
    digits = divmod(remain, 10) if remain > 0 else (None, None)
    return total, t, remain, *digits, int(remain <= 0)


def verify(c):
    screen(c, 72, 'PopupRelax', {40: READ, 41: ON, 50: 0x7C0F80})
    require((string(c, 0x7BFB5A) + '/' + string(c, 0x7BFB78)) == PANEL, 'popup layout')
    instructions(
        c,
        {
            0x7BF920: 'mov dword ptr [ebp - 0x14], 3',
            0x7BF92A: 'add ecx, 0x108',
            0x7BF941: 'call 0x7bf9c0',
            0x7BF949: 'add eax, 0x40',
            0x7BF951: 'mov dword ptr [ebp - 0x1c], 3',
            0x7BF95B: 'add ecx, 0x1c8',
            0x7BF972: 'call 0x7bf9c0',
            0x7BF97A: 'add eax, 0x40',
            0x7C119B: 'mov dword ptr [ebp - 0x9bc], ecx',
            0x7C11AA: 'cmp dword ptr [ebp - 0x9c0], 0',
            0x7C11B1: 'je 0x7c11c5',
            0x7C11B3: 'cmp dword ptr [ebp - 0x9c0], 1',
            0x7C11BA: 'je 0x7c14c5',
            0x7C11DA: 'mov ecx, dword ptr [ebp + 0xc]',
            0x7C121E: 'mov dword ptr [ebp - 0x20], 0',
            0x7C122A: 'add edx, 1',
            0x7C1239: 'cmp ecx, dword ptr [eax + 0xcc]',
            0x7C123F: 'jge 0x7c134c',
            0x7C1347: 'jmp 0x7c1227',
            0x7C134C: 'mov dword ptr [ebp - 0x24], 0',
            0x7C1358: 'add edx, 1',
            0x7C1367: 'cmp ecx, dword ptr [eax + 0xcc]',
            0x7C136D: 'jge 0x7c147a',
            0x7C1475: 'jmp 0x7c1355',
            0x7C14C0: 'jmp 0x7c1f67',
            0x7C14CB: 'cmp dword ptr [edx + 0xd4], 0',
            0x7C14D2: 'jne 0x7c14d9',
            0x7BFBC0: 'call 0x5e73c0',
            0x7BFCFC: 'mov dword ptr [edx + 0x100], eax',
            0x7BFD18: 'mov dword ptr [ecx + 0x104], eax',
            0x7BFD55: 'add eax, 0xfd9',
            0x7BFD61: 'add ecx, 0xf0',
            0x7BFD68: 'call 0xfe0dc6',
            0x7BFD72: 'jne 0x7bfe06',
            0x7BFD8F: 'mov ecx, dword ptr [eax + 0xc8]',
            0x7BFD95: 'push ecx',
            0x7BFDC9: 'call 0xfe0cb2',
            0x7BFE01: 'call 0xc3ce70',
            0x7BFE0C: 'mov dword ptr [ecx + 0xc4], 0x19',
            0x7BFE1E: 'fstp dword ptr [edx + 0xbc]',
            0x7BFE3A: 'push 0',
            0x7BFE4D: 'call eax',
            0x7BFE65: 'push 0',
            0x7BFE78: 'call eax',
            0x7BFE90: 'mov dword ptr [ecx + 0xe0], eax',
            0x7BFEAC: 'mov dword ptr [edx + 0xe4], eax',
            0x7BFEC8: 'mov dword ptr [ecx + 0xe8], eax',
            0x7BFEE4: 'mov dword ptr [edx + 0xec], eax',
            0x7BFEFC: 'cmp dword ptr [ebp - 0x4c], 5',
            0x7BFF00: 'jge 0x7c05bc',
            0x7BFF0F: 'cmp edx, dword ptr [ecx + 0xcc]',
            0x7BFF15: 'jge 0x7c0449',
            0x7BFF59: 'lea ecx, [eax + edx + 0x108]',
            0x7BFF6B: 'jne 0x7bff8c',
            0x7BFF6D: 'push 0xff02ffe4',
            0x7BFF82: 'call 0xc42850',
            0x7BFFCA: 'lea ecx, [eax + edx + 0x1c8]',
            0x7BFFDC: 'jne 0x7bfffa',
            0x7BFFF3: 'call 0xc42850',
            0x7C000C: 'call 0xc42850',
            0x7C0023: 'call 0xc42850',
            0x7C008C: 'cmp dword ptr [ebp - 0x50], 5',
            0x7C0090: 'jge 0x7c01c0',
            0x7C00E8: 'push 0xff02ffe4',
            0x7C0103: 'call 0xc42850',
            0x7C015F: 'push 0xff02ffe4',
            0x7C017A: 'call 0xc42850',
            0x7C0199: 'call 0xc42850',
            0x7C01B6: 'call 0xc42850',
        },
    )
    instructions(
        c,
        {
            0x7C0FA3: 'fld dword ptr [eax + 0xbc]',
            0x7C0FA9: 'fadd dword ptr [ebp + 8]',
            0x7C0FB2: 'fstp dword ptr [ecx + 0xbc]',
            0x7C0FC4: 'call 0xfe0cf0',
            0x7C0FC9: 'cmp eax, 0x1a',
            0x7C0FCC: 'jge 0x7c1018',
            0x7C0FEC: 'cmp dword ptr [edx + 0xc4], ecx',
            0x7C0FF2: 'je 0x7c1018',
            0x7C1000: 'call 0xfe0cf0',
            0x7C1005: 'mov ecx, 0x19',
            0x7C100A: 'sub ecx, eax',
            0x7C1012: 'mov dword ptr [edx + 0xc4], ecx',
            0x7C101E: 'cmp dword ptr [eax + 0xc4], 0',
            0x7C1025: 'jg 0x7c10ec',
            0x7C108D: 'push 5',
            0x7C10C7: 'push 0x2f',
            0x7C10D1: 'mov edx, dword ptr [eax + 0xa0]',
            0x7C10D7: 'call edx',
            0x7C10E0: 'push 3',
            0x7C10E5: 'call 0x596190',
            0x7C10F2: 'cmp dword ptr [ecx + 0x100], 0',
            0x7C1108: 'mov ecx, 0xa',
            0x7C110D: 'idiv ecx',
            0x7C110F: 'push eax',
            0x7C1116: 'mov ecx, dword ptr [edx + 0x100]',
            0x7C111C: 'call 0xc407f0',
            0x7C1127: 'cmp dword ptr [eax + 0x104], 0',
            0x7C113D: 'mov ecx, 0xa',
            0x7C1142: 'idiv ecx',
            0x7C1144: 'push edx',
            0x7C114B: 'mov ecx, dword ptr [edx + 0x104]',
            0x7C1151: 'call 0xc407f0',
        },
    )
    witnesses(
        c,
        {
            542233: '3',
            542234: '66',
            542236: '3',
            542237: '114',
            542350: '5E73C0',
            542352: 'textrect_chatlist',
            542363: 'vartexture_timeoff1',
            542364: 'vartexture_timeoff2',
            542367: '4057',
            542370: 'float',
            542372: 'RELAX_005',
            542380: 'C3CE70',
            542382: '25',
            542383: '0.0',
            542396: '< 5',
            542398: 'v20[51]',
            542416: '+ 66',
            542423: '+ 114',
            542435: '< 5',
            542801: '< 26',
            542802: '25 - (int)',
            542806: '/ 10',
            542809: '% 10',
            542817: '47, v6',
            542818: '3, this',
            542919: 'a3',
            542924: '< v44[51]',
            542939: '< v44[51]',
            542960: 'v44[53]',
        },
    )


def fields(c, sc, record):
    calls = sites(c, ON, 0xC41F80)
    require(len(calls) == 24, 'PopupRelax view pairs')
    textures = panel(sc, PANEL)
    key, line_no, text = translated(c, sc, 0x7BFD9E)
    lines = [
        '## 首值算一次，兩隊分開讀',
        '',
        '在 [4132 的零分支](opening-rest.md)，UI72 `7C1170` 的命令 0 從同一塊的開頭重讀。W 指彈窗本身；下表以第一列為例，**每列讀 35 B、物件內走 64 B**。先讀完主隊才讀客隊。',
        *table('段', '欄', '首位移', '寬', '目的', '位移', '步', '讀點', '畫面用點'),
    ]
    pieces = [(pc, w) for pc, w in reads(c, READ, 2) if pc < 0x7C14C0]
    require(len(pieces) == 16, '4132 copy count')
    spec = [
        ('head', 'status', 0, 4, -24, 542920, None, None, None),
        ('head', 'n', 4, 4, 204, 542922, None, None, None),
    ]
    load = (
        (0x7C01D2, 0x7C0210, 0x7C0251, 0x7C0292, 0x7C02D3, 0x7C0034),
        (0x7C0314, 0x7C0352, 0x7C0393, 0x7C03D4, 0x7C0415, 0x7C005D),
    )
    for side, team in enumerate(('home', 'away')):
        for col in range(6):
            name = col == 5
            field = 'userid' if name else f'record{col}'
            role = field if name else 'record'
            group = side + 2 * int(not name)
            lookup = (0x7BFE7A, 0x7BFE96, 0x7BFEB2, 0x7BFECE)[group]
            widget = string(c, lookup)
            require(widget == f'textgroup_{team}team_{role}', widget)
            w = textures[widget]
            require(len(w.targets) == (5 if name else 25), widget)
            dst = 192 * side + (264 if name else 308 + 4 * col)
            view = load[side][col]
            code, j = at(c, view)
            require(
                code[j][2].endswith(f'+ {dst:#x}]') and code[j][1] == ('lea' if name else 'mov'),
                'popup view field',
            )
            idx = side if name else 2 + side * 5 + col
            draw, blank = calls[idx], calls[idx + 12]
            spec.append(
                (
                    team,
                    field,
                    4 * col,
                    15 if name else 4,
                    dst,
                    542926 + 15 * side + (10 if name else 2 * col),
                    view,
                    draw,
                    side,
                )
            )
            for i in range(5):
                pos = i if name else 5 * i + col
                record(
                    'opening-relax-view',
                    team,
                    field,
                    PANEL,
                    w.index,
                    widget,
                    f'{lookup:X}',
                    i,
                    pos,
                    f'{view:X}',
                    f'{draw:X}',
                    f'{blank:X}',
                    w.targets[pos][1],
                )
    spec.extend(
        [
            ('tail', 'user', 0, 15, 240, 542954, 0x7BFD61, None, None),
            ('tail', 'value', 15, 4, 200, 542956, 0x7BFD8F, None, None),
        ]
    )
    for (pc, got), (part, field, off, size, dst, line, view, draw, side) in zip(pieces, spec, strict=True):
        code, j = at(c, pc)
        sym, addr, stride = destination(code, j, {0x9BC: ('W', 0)})
        require(
            (addr, stride) == (dst, 64 if side is not None else 0)
            and got == ('↻' if stride else '') + str(size),
            f'{pc:X}: {part}.{field}',
        )
        require(c.fn(line) == READ and ('a3' in c.lines[line] or 'Src' in c.lines[line]), f'{pc:X}: C mirror')
        if stride:
            require(code[j - 5][2].endswith(f'[ebp - {0x20 + 4 * side:#x}]'), 'team loop index')
        start = {'head': str(off), 'home': str(8 + off), 'away': f'{8 + off}+35n', 'tail': f'{8 + off}+70n'}[
            part
        ]
        a, b = (f'{v:X}' if v else '' for v in (view, draw))
        record(
            'opening-4132',
            part,
            field,
            start,
            35 if stride else 0,
            size,
            sym,
            addr,
            stride,
            f'{pc:X}',
            line,
            a,
            b,
        )
        lines.append(row(part, field, start, size, sym, addr, stride, f'{pc:X}', a))
    lines.extend(
        [
            '',
            f'尾段名字與 I+4057 相同才走 `7BFD89`。最後 4 B 雖在 C L542370 顯示成 float，PE 取 W+200 後直接 push DWORD，台版 `{key}`（文字表 {line_no}）是「{text}」。不是比賽計時。',
            *table('n', '主隊起', '客隊起', '尾段起', '總讀量'),
        ]
    )
    for n in range(4):
        values = starts(n)
        record('opening-relax-rows', n, *values)
        lines.append(row(n, *values))
    lines.extend(
        [
            '',
            '這是零結果的 `27+70n`，不是 [主線索引](primary-receive.md) 所見 4 再加上這個數。非零結果不走這份讀法。',
            '## 名字、數字和聊天',
            '',
            f'`7BFAC0` 載 `{PANEL}`。名字按列 i、數字按 5i+j，j=0…4，欄名不強指得分或其他統計。兩隊都是五格名字、25 格數字，等級位置另呼 v9(0)。',
            '- 顯示迴圈限 i<5。i≥n 的列填空，否則把五值各作十進位轉換。名字、數字都先比主隊名字再比客隊名字，命中給該邊 `FF02FFE4`，兩邊都不符才對兩邊給 −1。',
            '- `7BF8E0` 兩次初始化迴圈各 **3** 列；跟 BML 的 **5**、資料帶的 **n** 是三種數字。範例只取 0…3，不推測服務端允許的隊伍大小。',
            '- UI5 的 G+1076 非零可以把內容交到這裡的**命令 1**。`7C14CB` 另查 W+212（`textrect_chatlist`），不是再讀一次兩隊紀錄。',
        ]
    )
    return lines, textures


def digits(c, widgets, record):
    lines = [
        '## 25 的計時與兩個圖號',
        '',
        'v41 初始 W+188=0、+196=25。v50 `7C0F80` 先加 Δ，按 `FE0CF0` 的正值截斷例取整數 t。只有 t<26 且 25−t 與原值不同才改 +196。下列為獨立算例，假設兩件都在。',
        *table('舊時間', '原值', 'Δ', '新時間', 't', '+196', '十位', '個位', 'UI5', '排移除'),
    ]
    for initial, before, dt in (
        (0, 25, 0),
        (0, 25, 0.875),
        (0.875, 25, 0.125),
        (14, 11, 1),
        (15, 10, 1),
        (24.75, 1, 0.25),
        (24.75, 1, 1.25),
        (25, 0, 1),
    ):
        total, t, value, tens, ones, done = tick(initial, before, dt)
        rec = (initial, before, dt, total, t, value, tens, ones, 47 if done else None, 3 if done else None)
        record('opening-countdown', *rec)
        lines.append(row(*[x if x is not None else '—' for x in rec]))
    lines.extend(
        [
            '',
            '正值才呼 `C407F0`。非正則直接給 UI5 命令 47，再呼 `596190(3, W)` [排移除](room-complete.md)。例中若從 24.75 一次跨到 26，會沿用 1，不是無條件截到 0。',
            *table('圖', '欄', '用點', '目標', '圖 0', '圖 2', '圖 5'),
        ]
    )
    for j, (p, pc) in enumerate(((0x7BFCE6, 0x7C111C), (0x7BFD02, 0x7C1151))):
        name = string(c, p)
        w = widgets[name]
        offset = 256 + j * 4
        require(len(w.sources) == 10 and name == f'vartexture_timeoff{j + 1}', name)
        for i, (_, source, rect) in enumerate(w.sources):
            record(
                'opening-relax-digits',
                PANEL,
                w.index,
                name,
                f'{p:X}',
                offset,
                f'{pc:X}',
                i,
                source,
                rect,
                w.targets[0][1],
            )
        lines.append(row(name, offset, f'{pc:X}', w.targets[0][1], *(w.sources[i][2] for i in (0, 2, 5))))
    lines.extend(
        [
            '',
            '`opening-4132`、`opening-relax-rows`、`opening-relax-view` 分開列讀點、條件長度和實際目標格。`opening-countdown`、`opening-relax-digits` 是倒數與圖集。畫面倒數不是 [Host](opening-rest.md) 的 +240 或 +204。',
        ]
    )
    return lines


def report(c, sc, record, check):
    verify(c)
    lines, widgets = fields(c, sc, record)
    document('popup', 'PopupRelax：同一個 4132 還有多少資料？', [lines, digits(c, widgets, record)], check)
