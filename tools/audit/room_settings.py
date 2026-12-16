"""4010, 8024 and 6033: three readers with overlapping fields but different follow-up stores."""

from itertools import product

from client import instructions, require, row, table
from creation_ui import witnesses
from lobby_ui import calls
from room_probe import address, copied, dispatch, document, translated

TABLES = {
    'room-settings': 'id dispatchVA reader index readVA Cline width start step term base offset stride note',
    'room-settings-sizes': 'id n flag11B6A99 prefix repeated suffix bytes',
    'room-settings-layout': 'selector tag4828 limit1296 from4010 write4010 from6033 write6033',
    'room-types': 'mode tag4828 before4740 from4010 write4010 redrawWrite after4740',
    'room-labels': 'type4740 count4752 mode tag4828 team keyVA key textLine text',
}
# Prefix, repeated group (zero or more times), suffix. Last 4010 DWORD is conditional.
PARTS = {
    4010: ((4, 33, 17, 4, 4, 4, 4, 4, 1, 4, 4, 4, 2, 2), (4, 2, 4), (4, 4, 4, 4, 4, 4)),
    8024: ((4, 4, 33, 17, 4), (2, 2), (4, 4, 2, 1, 4, 4, 4)),
    6033: ((4, 4, 4), (), (4, 4, 4)),
}
LINES = {
    4010: (
        *range(578719, 578730),
        578736,
        578738,
        578740,
        578748,
        578750,
        578752,
        578755,
        0,
        578773,
        578775,
        578777,
        578781,
    ),
    8024: (
        578884,
        578886,
        578888,
        578890,
        578893,
        578905,
        578907,
        0,
        578980,
        578982,
        578985,
        578987,
        578989,
        578991,
    ),
    6033: (581593, 581594, 0, 581598, 581599, 581600),
}
NOTES = {
    4010: (
        '尾段比 5，非 M',
        '標題',
        '第二字串',
        'text_roomid',
        'n → I+4616',
        '比 6、10',
        '',
        '',
        '→ S+224',
        '→ I+7348',
        '→ I+7352',
        '參與 I+7240',
        '',
        '',
        '列首',
        '',
        '',
        '隨後覆寫',
        'PE 暫存',
        '格數',
        '選值 k',
        '',
        '11B6A99≠0',
    ),
    8024: (
        'text_roomid',
        '',
        '標題',
        '第二字串',
        '參與 I+7240',
        '位置候選 0…4',
        '',
        'PE 暫存',
        '異於 I+4752 才寫',
        '低 byte → I+4828',
        '',
        '',
        '',
        '',
    ),
    6033: ('比 1', '比 0', 'PE 暫存', '格數', '選值 k', ''),
}


def size4010(n, flag):
    require(n >= 0, '4010 row count')
    head, body, tail = PARTS[4010]
    return sum(head) + n * sum(body) + sum(tail if flag else tail[:-1])


def size6033(a, b):
    head, _, tail = PARTS[6033]
    return sum(head) + (sum(tail) if a == 1 and b == 0 else 0)


def set_layout(op, k, tag, limit):
    """Return the write to I+4760 and its call site. None means *no store*, not zero."""
    require(op in (4010, 6033), 'layout reader')
    if k == 0:
        if tag == 6:
            return 1, 0x812F8D if op == 4010 else 0x819D23
        return 0, 0x812FB7 if op == 4010 else 0x819D47
    if k == 1:
        if op == 4010 and tag == 6:
            return 1, 0x812FF2
        if limit == 6:
            return (0, 0x81302B) if op == 4010 else (1, 0x819D77)
        if limit == 10:
            return 2, 0x813064 if op == 4010 else 0x819DA7
    return None, None


def header_type(mode, tag):
    """4010 after the first overwrite, before 82BA60."""
    if mode == 5:
        return 16, 0x812E30
    if tag == 4:
        return 128, 0x812E53
    return 0, 0x812E5F


def redraw_type(mode, tag, before):
    if tag == 3:
        return 0, 0x82BABC
    if tag == 4:
        return 128, 0x82BAD4
    if tag == 0:
        return (16, 0x82BAFA) if mode == 5 else (0, 0x82BB06)
    return before, None


def positions(op):
    """Symbolic i for the current iteration, n for the total in 4010. 8024 is fixed at five."""
    head, group, tail = PARTS[op]
    pos = 0
    for width in head:
        yield pos, 0, ''
        pos += width
    for i, width in enumerate(group):
        yield pos + sum(group[:i]), sum(group), 'i'
    if op == 8024:
        pos += 5 * sum(group)
    for width in tail:
        yield pos, sum(group) if op == 4010 else 0, 'n' if op == 4010 else ''
        pos += width


def layouts(c, routes, record):
    instructions(
        c,
        {
            0x812943: 'mov dword ptr [ebp - 0x168], ecx',
            0x81297E: 'add ecx, 0x1278',
            0x812984: 'mov dword ptr [ebp - 0x14], ecx',
            0x812B6E: 'mov dword ptr [ecx + 0x1cb4], edx',
            0x812B80: 'mov dword ptr [eax + 0x1cb8], ecx',
            0x812C3E: 'mov dword ptr [eax + 0x1208], edx',
            0x812D65: 'cmp ecx, dword ptr [eax + 0x50c]',
            0x812D6B: 'jae 0x812e00',
            0x812DFB: 'jmp 0x812d4a',
            0x812F0D: 'movzx ecx, byte ptr [0x11b6a99]',
            0x812F16: 'je 0x812f3b',
            0x8130C7: 'mov eax, dword ptr [edx + 0x508]',
            0x8130E0: 'call 0xc440e0',
            0x813292: 'cmp dword ptr [edx + 0x4d0], 5',
            0x813303: 'mov dword ptr [ebp - 0x1c4], ecx',
            0x813342: 'add ecx, 0x1278',
            0x813348: 'mov dword ptr [ebp - 0x5c], ecx',
            0x813550: 'cmp dword ptr [ebp - 0x194], 5',
            0x813557: 'jge 0x813870',
            0x81386B: 'jmp 0x813541',
            0x8138C7: 'mov al, byte ptr [ebp - 0x78]',
            0x8138CA: 'mov byte ptr [edx + 0x64], al',
            0x813BA7: 'cmp edx, dword ptr [ecx + 0x1290]',
            0x813BAD: 'je 0x813bee',
            0x813BDD: 'mov dword ptr [ecx + 0x1290], edx',
            0x819C6F: 'add ecx, 0x1278',
            0x819C75: 'mov dword ptr [ebp - 8], ecx',
            0x819C78: 'cmp dword ptr [ebp - 0xc], 1',
            0x819C7C: 'jne 0x819dbc',
            0x819C82: 'cmp dword ptr [ebp - 0x14], 0',
            0x819C86: 'jne 0x819dbc',
        },
    )
    witnesses(
        c,
        {
            578742: '1388',
            578745: '7240',
            578746: '1292',
            578769: 'Src + 4',
            578818: '1288',
            578896: '7240',
            578903: '< 5',
            578979: 'Src + 4',
            578984: '100',
            579015: 'Value',
            581596: 'v9 == 0',
        },
    )
    calls(
        c,
        {
            0x82BA60: (0x81306F, 0x813BF4, 0x819DAF),
            0x829260: (0x81307A, 0x813BE9, 0x819DB7),
            0x831840: (0x81319C,),
        },
    )
    lines = [
        '## 三個讀取器',
        '',
        'S 是 Room，I 是共用資訊物件。EBP 為該函式暫存；欄位由接收複製點前的位址運算取得，非用輸入偏移倒推。i 從 0 起。C 無對應取值的三處保留 PE 複製，Cline 留空。',
    ]
    for op, fn, bases in (
        (4010, 0x812930, {0x168: ('S', 0), 0x14: ('I', 4728)}),
        (8024, 0x8132F0, {0x1C4: ('S', 0)}),
        (6033, 0x819BF0, {8: ('I', 4728)}),
    ):
        head, body, tail = PARTS[op]
        widths = head + body + tail
        pc, sites = dispatch(c, routes, op, fn, widths, range(len(head), len(head) + len(body)))
        observed = list(copied(c, sites, widths, LINES[op], bases))
        lines.extend(
            [
                '',
                f'### {op}：{pc:X} → {fn:X}',
                *table('輸入 +', '寬', '複製 VA', 'C 行', '直接目的', '用途或限制'),
            ]
        )
        for i, (p, (start, step, term), note) in enumerate(
            zip(observed, positions(op), NOTES[op], strict=True)
        ):
            if op == 6033 and i >= len(head):
                note = '首二值 1,0 才讀' + ('；' + note if note else '')
            record(
                'room-settings',
                op,
                f'{pc:X}',
                f'{fn:X}',
                i,
                f'{p.pc:X}',
                p.line or None,
                p.width,
                start,
                step,
                term,
                p.base,
                p.offset,
                p.step,
                note,
            )
            lines.append(
                row(
                    f'{start}+{step}{term}' if term else start,
                    p.width,
                    f'{p.pc:X}',
                    p.line or '–',
                    address(p),
                    note,
                )
            )
        if op == 4010:
            require(
                [p.offset for p in observed[14:17]] == [1312, 1316, 1320] and observed[17].offset == 4740,
                '4010 strides',
            )
            for n, flag in product((0, 1, 3, 5), (0, 1)):
                record(
                    'room-settings-sizes',
                    op,
                    n,
                    flag,
                    sum(head),
                    n * sum(body),
                    sum(tail) if flag else sum(tail[:-1]),
                    size4010(n, flag),
                )
            lines.extend(
                [
                    '',
                    '前 91 B，n 列**輸入步幅 10、本機步幅 12**，再 20 B，旗開另 4 B。n=3 為 '
                    + f'{size4010(3, 0)} / {size4010(3, 1)} B。`812E73` 在 C 只剩游標前進，不可漏算。S+1232 不是 M，S+1288 才接到 `text_roomid`。',
                ]
            )
        elif op == 8024:
            total = sum(head) + 5 * sum(body) + sum(tail)
            record('room-settings-sizes', op, 5, None, sum(head), 5 * sum(body), sum(tail), total)
            lines.extend(
                [
                    '',
                    f'五對短值共 20 B，全段 {total} B。`81387D` 之後才讀格數。I+4752 不同才改值、呼 `829260`，再到 `82BA60`。位置圖另見[畫面](room-panel.md)。',
                ]
            )
        else:
            lines.extend(
                [
                    '',
                    f'首兩欄非 1,0 也讀第三欄（`819C3F`），共 {size6033(0, 0)} B。命中讀到 {size6033(1, 0)} B，再呼 `82BA60 → 829260`，與 8024 順序不同。',
                ]
            )
    return lines


def selection(c, record):
    instructions(
        c,
        {
            0x812F47: 'cmp dword ptr [ebp - 0x174], 0',
            0x812F50: 'cmp dword ptr [ebp - 0x174], 1',
            0x812F65: 'cmp ecx, 6',
            0x812F6A: 'push 1',
            0x812F94: 'push 0',
            0x812FC8: 'cmp edx, 6',
            0x812FCD: 'push 1',
            0x812FFF: 'cmp dword ptr [ecx + 0x510], 6',
            0x813008: 'push 0',
            0x813038: 'cmp dword ptr [ecx + 0x510], 0xa',
            0x813041: 'push 2',
            0x819CE9: 'cmp dword ptr [ebp - 0x24], 0',
            0x819CEF: 'cmp dword ptr [ebp - 0x24], 1',
            0x819D01: 'cmp ecx, 6',
            0x819D06: 'push 1',
            0x819D2A: 'push 0',
            0x819D51: 'cmp dword ptr [ecx + 0x510], 6',
            0x819D5A: 'push 1',
            0x819D81: 'cmp dword ptr [ecx + 0x510], 0xa',
            0x819D8A: 'push 2',
            0x5A79DD: 'mov dword ptr [eax + 0x1298], ecx',
        },
    )
    calls(
        c,
        {0x5A79D0: (0x812F8D, 0x812FB7, 0x812FF2, 0x81302B, 0x813064, 0x819D23, 0x819D47, 0x819D77, 0x819DA7)},
    )
    lines = table('k', 'I+4828', 'S+1296', '4010 寫值', '6033 寫值')
    for k, tag, limit in product((0, 1, 2), (0, 6), (4, 6, 10)):
        a, pa = set_layout(4010, k, tag, limit)
        b, pb = set_layout(6033, k, tag, limit)
        record(
            'room-settings-layout', k, tag, limit, a, f'{pa:X}' if pa else None, b, f'{pb:X}' if pb else None
        )
        if k == 1 or (limit == 4 and k == 0):
            lines.append(row(k, tag, limit, f'{a} @ {pa:X}' if pa else '–', f'{b} @ {pb:X}' if pb else '–'))
    return [
        '## I+4760：同樣的選值 k 不等於同一筆寫入',
        '',
        '4010 的 k 在 +103+10n；6033 命中後的 k 在 +16。兩邊都交 `5A79D0`。– 是這段不寫，不代表清零。',
        *lines,
        '',
        'k=0 比 I+4828 是否為 6；k=1 時 **4010 先比它，6033 不比**。再比 S+1296 時遇到 6 兩者也不一致。k 非 0/1 的例子另見 `room-settings-layout.tsv`。',
    ]


def types(c, record):
    instructions(
        c,
        {
            0x812E24: 'cmp dword ptr [edx + 0x4cc], 5',
            0x812E30: 'mov dword ptr [eax + 0xc], 0x10',
            0x812E45: 'cmp byte ptr [ebp - 0x16c], 4',
            0x812E53: 'mov dword ptr [eax + 0xc], 0x80',
            0x812E5F: 'mov dword ptr [ecx + 0xc], 0',
            0x812E90: 'cmp dword ptr [ebp - 0x170], 0',
            0x812E99: 'cmp dword ptr [ebp - 0x170], 0x10',
            0x812EA2: 'cmp dword ptr [ebp - 0x170], 0x80',
            0x82BAA4: 'add ecx, 0x1278',
            0x82BAB4: 'cmp eax, 3',
            0x82BABC: 'mov dword ptr [ecx + 0xc], 0',
            0x82BACC: 'cmp eax, 4',
            0x82BAD4: 'mov dword ptr [ecx + 0xc], 0x80',
            0x82BAE6: 'jne 0x82bb0d',
            0x82BAEE: 'cmp dword ptr [ecx + 0x4cc], 5',
            0x82BAFA: 'mov dword ptr [edx + 0xc], 0x10',
            0x82BB06: 'mov dword ptr [eax + 0xc], 0',
        },
    )
    lines = table('M', 'I+4828', '4010 初覆寫', '82BA60 再寫', '兩段後')
    for mode, tag in product((0, 1, 2, 4, 5), (0, 3, 4, 6)):
        first, p = header_type(mode, tag)
        for before in (None, 0, 16, 128):
            last, q = redraw_type(mode, tag, first if before is None else before)
            record(
                'room-types',
                mode,
                tag,
                before,
                first if before is None else None,
                f'{p:X}' if before is None else None,
                f'{q:X}' if q else None,
                last,
            )
            if before is None and mode in (0, 5):
                lines.append(row(mode, tag, f'{first} @ {p:X}', f'{q:X}' if q else '–', last))
    return [
        '## I+4740：一次讀入、兩次本機決策',
        '',
        '`812E0D` 雖複製到 I+4740，緊接著就以 M 和 I+4828 **覆寫**。接 `82BA60` 時又有另一套優先序。`room-types.tsv` 中 before4740 留空才表示這兩段連用，另列單獨拿 0、16、128 進重畫的例子。',
        *lines,
        '',
        '例如 M=5、I+4828=4，先得到 16，再得到 128。I+4828=6 則重畫段**沿用**。這是控制流例，不保證可由實際房型湊出。開賽再讀同址，見[切層](room-transition.md)。',
    ]


def labels(c, sc, record):
    instructions(
        c,
        {
            0x82BBA4: 'cmp dword ptr [eax + 0xc], 0',
            0x82BBC4: 'mov edx, dword ptr [ecx + 0x18]',
            0x82BC9F: 'mov dl, byte ptr [ecx + 0x19cc]',
            0x82BCAE: 'cmp dword ptr [eax + 0x4cc], 0',
            0x82BD09: 'cmp ecx, 3',
            0x82BD54: 'cmp ecx, 6',
            0x82BF80: 'cmp dword ptr [ecx + 0xc], 0x10',
            0x82BFB9: 'call 0x5a8980',
            0x82BFE1: 'cmp dword ptr [edx + 0x10], 0',
            0x82C095: 'cmp dword ptr [eax + 0xc], 0x80',
            0x82C0C1: 'cmp dword ptr [ebp - 0x488], 6',
        },
    )
    lines = table('I+4740', 'I+4752', 'M', 'I+4828', 'R+16', '鍵 VA', '文字表', 'text_players')
    for kind, count, mode, tag, team, pc in (
        (0, 2, 0, 0, None, 0x82BC01),
        (0, 4, 0, 0, None, 0x82BC40),
        (0, 6, 0, 0, None, 0x82BCC2),
        (0, 6, 1, 0, None, 0x82BDA0),
        (0, 6, 1, 3, None, 0x82BD19),
        (0, 6, 1, 6, None, 0x82BD64),
        (0, 10, 1, 0, None, 0x82BECF),
        (16, None, 5, 0, 0, 0x82BFF2),
        (16, None, 5, 0, 1, 0x82C02E),
        (128, 6, 4, 4, None, 0x82C0D7),
    ):
        key, line, value = translated(c, sc, pc)
        record('room-labels', kind, count, mode, tag, team, f'{pc:X}', key, line, value)
        lines.append(
            row(
                kind,
                count or '–',
                mode,
                tag,
                team if team is not None else '–',
                f'{pc:X}',
                f'{key} L{line}',
                value,
            )
        )
    return [
        '## text_players 不只顯示人數',
        '',
        '取 `82BA60` 已進入對應 I+4740 畫法、I+6604=0 的例子；– 表此處不拿來分支。16 需 I+4057 查得到 R；示範隊 1 的實際條件是 R+16 非零。',
        *lines,
        '',
        '0 的六人格：M=0 用連寫的 `3on3`；M 非零還看 I+4828。I+6604 非零另有 `T_TOUR_GAMEMODE` 等分支。M=1、2 清 `text_map` 字串也不能當成 I+4756 被清除。',
    ]


def report(c, sc, routes, record, check):
    document(
        'settings',
        '房間設定｜三個讀取器、格數與顯示模式',
        (
            layouts(c, routes, record),
            selection(c, record),
            types(c, record),
            labels(c, sc, record),
        ),
        check,
    )
