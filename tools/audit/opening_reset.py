"""Reset messages 6600/6601: nine direct call sites, field sources and the separate tie decisions."""

from itertools import product

from client import instructions, require, row, table
from creation_ui import csv, witnesses
from opening_probe import census, document, sites, slot

TABLES = {
    'opening-resets': 'phase layout extra caller callVA line id code write220 slot receiver write912',
    'opening-reset-fields': 'id part offset name type writeVA readVA writeLines readLine',
    'opening-reset-compare': 'home208 away212 flag160 jump6A6C flag6604 side256 team32 field6600 field6601 lastVA rowBytes',
}
FULL = 0xA46110
HALF = 0xA468A0
WRITERS = {6600: FULL, 6601: HALF}
RECEIVERS = {6600: (92, 0xA31CB0, 0xA328DE), 6601: (93, 0xA32A90, 0xA34655)}
# one i/d item is 4 bytes; offset relative to header or to start of a row
HEADER = {
    6600: (
        ('code', 0xA46827, 0xA31D7A, 839014),
        ('clock', 0xA46839, 0xA31D86, 839015),
        ('team', 0xA4684B, 0xA31D95, 839016),
        ('comparison', 0xA4685A, 0xA31DA1, 839017),
    ),
    6601: (
        ('code', 0xA469DA, 0xA32B70, 839076),
        ('clock', 0xA469EC, 0xA32B7C, 839077),
        ('count', 0xA46A03, 0xA32B8B, 839079),
    ),
}
PLAYERS = (
    ('key', (0xA46C30,), 0xA32BD8, (839122,), 830367),
    ('selected', (0xA46D80,), 0xA32BE4, (839146,), 830368),
    ('group', (0xA46E24,), 0xA32C05, (839158,), 830371),
    ('index', (0xA46E46, 0xA46E7A, 0xA46E9D, 0xA46EC9, 0xA46EEC), 0xA32C14, (839162, 839173, 839176), 830372),
    ('comparison', (0xA46FF9, 0xA470FC), 0xA32C20, (839191, 839201, 839221), 830373),
)


def paths():
    for stage, code in ((7, 7), (8, 12), (9, 10), (10, 9), (15, 7)):
        yield stage, '=2', '', 0xA4A2E9, 840433, 6600, code
        yield stage, '!=2', '', 0xA4A2F8, 840435, 6601, 7
    yield 5, '=0', '', 0xA4A58A, 840480, 6601, 6
    yield 5, '=1', '', 0xA4A5EF, 840474, 6601, 6
    yield 12, '=2', '', 0xA4A6E4, 840493, 6600, 5
    yield 12, '!=2', '', 0xA4A6F3, 840495, 6601, 5
    yield 11, '=2', 'P=2 F&4', 0xA4B2E1, 840788, 6600, 2
    yield 11, '=2', 'P!=2', 0xA4B3D6, 840808, 6600, 8
    yield 11, '!=2', 'P=1 !(F&32) F&4', 0xA4B5A2, 840855, 6601, 2


def verdict(home, away, flag, jump, feature, side):
    # Both signed <= comparisons. Only the second packet tests the two extra flags and the saved byte.
    standard = int(home <= away)
    special = home == away and flag and jump and feature == 1
    return standard, (side or 2) if special else standard


def last(team, comparison):
    if team not in (0, 1):
        return None, None, 16
    return comparison, ('A46FF9' if not team else 'A470FC'), 20


def verify(c, rx, tx):
    require(
        [(n, f, s) for n, f, _, _, s in tx if n in WRITERS]
        == [(6600, FULL, 'i×4'), (6601, HALF, 'i,i,d,d,i×8')],
        'reset writers',
    )
    require(
        {(n, k, f, s) for n, k, f, s in rx if n in WRITERS}
        == {
            (6600, 'Game', 0xA31CB0, 'i×4'),
            (6601, 'Game', 0xA32A90, 'i×3,d,i×4'),
            (6601, 'GamePractice', 0x9A0FE0, 'i×3,d,i×4'),
            (6601, 'GamePlayGround', 0x97FB00, 'i×3,d,i×4'),
        },
        'reset read routes',
    )
    census(c, {fn: sorted({pc for _, _, _, pc, _, n, _ in paths() if n == op}) for op, fn in WRITERS.items()})
    for n, (v, fn, _) in RECEIVERS.items():
        slot(c, 'Game', v, fn)
        head = HEADER[n]
        more = PLAYERS if n == 6601 else ()
        require(
            sorted((*sites(c, WRITERS[n], 0xC6F780), *sites(c, WRITERS[n], 0xC6F800)))
            == [p for _, p, _, _ in head] + [p for _, pcs, *_ in more for p in pcs],
            f'{n} writes',
        )
        require(
            sorted((*sites(c, fn, 0xC6F1A0), *sites(c, fn, 0xC6F260))) == [p for _, _, p, *_ in (*head, *more)],
            f'{n} reads',
        )
    instructions(
        c,
        {
            0xA4A18A: 'cmp dword ptr [0x11b6084], 7',
            0xA4A193: 'cmp dword ptr [0x11b6084], 8',
            0xA4A19C: 'cmp dword ptr [0x11b6084], 9',
            0xA4A1A5: 'cmp dword ptr [0x11b6084], 0xa',
            0xA4A1AE: 'cmp dword ptr [0x11b6084], 0xf',
            0xA4A1BB: 'cmp dword ptr [0x11b6084], 8',
            0xA4A1C4: 'mov dword ptr [ebp - 0x4110], 0xc',
            0xA4A1D0: 'cmp dword ptr [0x11b6084], 9',
            0xA4A1D9: 'mov dword ptr [ebp - 0x4110], 0xa',
            0xA4A1E5: 'cmp dword ptr [0x11b6084], 0xa',
            0xA4A1EE: 'mov dword ptr [ebp - 0x4110], 9',
            0xA4A1FA: 'mov dword ptr [ebp - 0x4110], 7',
            0xA4A298: 'mov dword ptr [0x11b6084], 2',
            0xA4A2C7: 'mov edx, dword ptr [ecx + 0x1298]',
            0xA4A2D3: 'cmp dword ptr [ebp - 0x8180], 2',
            0xA4A2DA: 'jne 0xa4a2f0',
            0xA4A2DC: 'mov eax, dword ptr [ebp - 0x4110]',
            0xA4A2E2: 'push eax',
            0xA4A2F0: 'push 7',
            0xA4A4B7: 'cmp dword ptr [0x11b6084], 5',
            0xA4A563: 'mov edx, dword ptr [ecx + 0x1298]',
            0xA4A56F: 'cmp dword ptr [ebp - 0x81e4], 0',
            0xA4A576: 'jne 0xa4a591',
            0xA4A582: 'push 6',
            0xA4A5B6: 'mov edx, dword ptr [ecx + 0x1298]',
            0xA4A5C2: 'cmp dword ptr [ebp - 0x81ec], 1',
            0xA4A5C9: 'jne 0xa4a5f4',
            0xA4A5E7: 'push 6',
            0xA4A5F9: 'cmp dword ptr [0x11b6084], 0xc',
            0xA4A6C7: 'mov ecx, dword ptr [eax + 0x1298]',
            0xA4A6D3: 'cmp dword ptr [ebp - 0x81f8], 2',
            0xA4A6DC: 'push 5',
            0xA4A6EB: 'push 5',
            0xA4B264: 'mov ecx, dword ptr [eax + 0x1298]',
            0xA4B26D: 'cmp dword ptr [ebp - 0x1c], 2',
            0xA4B27A: 'cmp dword ptr [edx + 0xc8], 2',
            0xA4B2D7: 'and eax, 4',
            0xA4B2DC: 'push 2',
            0xA4B329: 'mov dword ptr [eax + 0xc8], edx',
            0xA4B3D1: 'push 8',
            0xA4B3EF: 'cmp dword ptr [edx + 0xc8], 1',
            0xA4B4A9: 'and edx, 0x20',
            0xA4B598: 'and edx, 4',
            0xA4B59D: 'push 2',
            0xA4614B: 'mov ecx, dword ptr [ebp + 8]',
            0xA4614E: 'mov dword ptr [eax + 0xdc], ecx',
            0xA4616B: 'call 0xa58ff0',
            0xA46806: 'push 0x19c8',
            0xA46811: 'call 0xc6f3e0',
            0xA4686E: 'call 0xa57890',
            0xA468DB: 'call 0xa58ff0',
            0xA468EF: 'mov dword ptr [eax + 0xdc], ecx',
            0xA469C4: 'call 0xc6f3e0',
            0xA469F7: 'call 0x580b80',
            0x580B8C: 'mov ecx, dword ptr [eax + 0x2c]',
            0xA47148: 'call 0xa57890',
            0xA31D66: 'mov dword ptr [edx + 0x80], 2',
            0xA31DAF: 'mov dword ptr [ecx + 0x398], edx',
            0xA328DE: 'mov dword ptr [eax + 0x390], ecx',
            0xA32AB3: 'movzx ecx, byte ptr [eax + 0x3bd]',
            0xA32ABC: 'je 0xa32ac3',
            0xA32ABE: 'jmp 0xa34aa8',
            0xA32AC9: 'mov dword ptr [edx + 0x80], 2',
            0xA32B96: 'call 0x5807f0',
            0xA32C25: 'cmp dword ptr [ebp - 0x2040], 0',
            0xA32C2C: 'je 0xa32c4d',
            0xA32C3C: 'jne 0xa32c4d',
            0xA32C47: 'mov dword ptr [eax + 0x398], ecx',
            0xA34655: 'mov dword ptr [ecx + 0x390], edx',
        },
    )
    instructions(
        c,
        {
            0xA467B6: 'mov eax, dword ptr [ecx + 0xd0]',
            0xA467BC: 'cmp eax, dword ptr [edx + 0xd4]',
            0xA467C2: 'jne 0xa467dc',
            0xA467CA: 'cmp dword ptr [ecx + 0xa0], 0',
            0xA467D1: 'je 0xa467dc',
            0xA467D3: 'mov dword ptr [ebp - 0x10], 1',
            0xA467EE: 'cmp ecx, dword ptr [eax + 0xd4]',
            0xA467F4: 'jle 0xa467ff',
            0xA467F6: 'mov dword ptr [ebp - 0x10], 0',
            0xA467FF: 'mov dword ptr [ebp - 0x10], 1',
            0xA46850: 'mov edx, dword ptr [ebp - 0x10]',
            0xA46F06: 'cmp dword ptr [ecx + 0x20], 0',
            0xA46F0A: 'jne 0xa47003',
            0xA46F1C: 'mov ecx, dword ptr [edx + 0xd0]',
            0xA46F22: 'cmp ecx, dword ptr [eax + 0xd4]',
            0xA46F28: 'jne 0xa46fbc',
            0xA46F34: 'cmp dword ptr [edx + 0xa0], 0',
            0xA46F3B: 'je 0xa46fbc',
            0xA46F3D: 'mov dword ptr [ebp - 0x406c], 1',
            0xA46F47: 'cmp dword ptr [0x11b6a6c], 0',
            0xA46F4E: 'je 0xa46fba',
            0xA46F75: 'mov dl, byte ptr [ecx + 0x19cc]',
            0xA46F88: 'cmp eax, 1',
            0xA46F8B: 'jne 0xa46fba',
            0xA46F93: 'cmp dword ptr [ecx + 0x100], 0',
            0xA46F9A: 'je 0xa46fb0',
            0xA46FA2: 'mov eax, dword ptr [edx + 0x100]',
            0xA46FB0: 'mov dword ptr [ebp - 0x406c], 2',
            0xA46FCE: 'cmp eax, dword ptr [edx + 0xd4]',
            0xA46FD4: 'jle 0xa46fe2',
            0xA46FD6: 'mov dword ptr [ebp - 0x406c], 0',
            0xA46FE2: 'mov dword ptr [ebp - 0x406c], 1',
            0xA46FF9: 'call 0xc6f780',
            0xA47009: 'cmp dword ptr [edx + 0x20], 1',
            0xA4700D: 'jne 0xa47101',
            0xA4701F: 'mov edx, dword ptr [eax + 0xd0]',
            0xA47025: 'cmp edx, dword ptr [ecx + 0xd4]',
            0xA4702B: 'jne 0xa470bf',
            0xA47037: 'cmp dword ptr [eax + 0xa0], 0',
            0xA4703E: 'je 0xa470bf',
            0xA47040: 'mov dword ptr [ebp - 0x406c], 1',
            0xA4704A: 'cmp dword ptr [0x11b6a6c], 0',
            0xA47051: 'je 0xa470bd',
            0xA47078: 'mov dl, byte ptr [ecx + 0x19cc]',
            0xA4708B: 'cmp eax, 1',
            0xA4708E: 'jne 0xa470bd',
            0xA47096: 'cmp dword ptr [ecx + 0x100], 0',
            0xA4709D: 'je 0xa470b3',
            0xA470A5: 'mov eax, dword ptr [edx + 0x100]',
            0xA470B3: 'mov dword ptr [ebp - 0x406c], 2',
            0xA470D1: 'cmp eax, dword ptr [edx + 0xd4]',
            0xA470D7: 'jle 0xa470e5',
            0xA470D9: 'mov dword ptr [ebp - 0x406c], 0',
            0xA470E5: 'mov dword ptr [ebp - 0x406c], 1',
            0xA470FC: 'call 0xc6f780',
            0xA47101: 'jmp 0xa46bfc',
        },
    )
    witnesses(
        c,
        {
            840410: '12;',
            840413: '10;',
            840416: '9;',
            840419: '7;',
            840432: '== 2',
            840468: '4760',
            840470: '4760',
            840492: '4760',
            840787: '& 4',
            840796: '200',
            840813: '200',
            840826: '0x20',
            840854: '& 4',
            838904: '220',
            838907: 'A58FF0',
            839010: '160',
            839011: '<=',
            839012: '6600',
            839055: 'A58FF0',
            839056: '220',
            839074: '6601',
            839078: '580B80',
            839178: 'i[8]',
            839180: 'i[8]',
            839182: '160',
            839185: '6A6C',
            839186: '6604',
            839188: '256',
            839194: '= 2;',
            839199: '<=',
            839206: '160',
            839209: '6A6C',
            839210: '6604',
            839212: '256',
            839214: '= 2;',
            839219: '<=',
            829996: '920',
            830246: '912',
            830354: '957',
            830374: 'v47',
            830375: '920',
            830724: '912',
        },
    )


def routes(c, record):
    lines = [
        '## 九處直呼，兩種復位',
        '',
        '沿 [違例及得分](restarts.md)、[節間](periods.md) 到 H+204 到期後的呼叫。這裡 **K=I+4760**（前兩篇作 M），P 是這張表的節碼 H+200，F=I+4740。表列選擇點，進入每個點仍要符合前段條件。',
        *table('Host 階段', 'K', '另查', '呼叫', 'C 行', 'ID', '首欄', 'Game 槽', 'Game 入口'),
    ]
    for phase, k, cond, pc, line, n, code in paths():
        fn = WRITERS[n]
        v, reader, store = RECEIVERS[n]
        witnesses(c, {line: f'sub_{fn:X}'})
        record(
            'opening-resets',
            phase,
            k,
            cond,
            f'{c.fn_at(pc):X}',
            f'{pc:X}',
            line,
            n,
            code,
            'A4614E' if n == 6600 else 'A468EF',
            v,
            f'{reader:X}',
            f'{store:X}',
        )
        lines.append(row(phase, k, cond, f'{pc:X}', line, n, code, v, f'{reader:X}'))
    lines += [
        '',
        '前五個階段共用兩處；`A4A2E9` 的參數依 `11B6084` 分四值，`A4A2F8` 固定 7。**不是每個接收分支都在這九處找到對應首值**。例如 Game 會判 6600(6)、6601(13)，前表的 6 卻只給 6601。',
        '在這兩支 Host 函式，首欄同時寫 H+220；次欄用 [A58FF0](opening-start.md)，不分成兩套計時。Game 兩支都能寫 L+128=2 和 L+912=首欄；6601 還先看 [L+957](opening-return.md)。',
    ]
    return lines


def columns(c, record):
    lines = [
        '## 6600 四欄一次讀完，6601 要拆迴圈',
        '',
        '`i` 指 `C6F780 / C6F1A0`，`d` 指 `C6F800 / C6F260`，都過 4 B。以下每列的位移從該段起點算，寫點有互斥，不能相加。',
        *table('ID', '段', '偏移', '欄', '寫／讀', '寫點', 'Game 讀點'),
    ]
    for n, header in HEADER.items():
        start = 829992 if n == 6600 else 830361
        for part, parts in (
            ('head', [(name, (wr,), rd, (line,), start + i) for i, (name, wr, rd, line) in enumerate(header)]),
            ('row', PLAYERS if n == 6601 else ()),
        ):
            for i, (name, pcs, read, lines_c, read_c) in enumerate(parts):
                w = 'd' if name in ('count', 'key') else 'i'
                r = 'd' if name == 'key' else 'i'
                instructions(
                    c,
                    {
                        **dict.fromkeys(pcs, 'call 0xc6f800' if w == 'd' else 'call 0xc6f780'),
                        read: 'call 0xc6f260' if r == 'd' else 'call 0xc6f1a0',
                    },
                )
                witnesses(
                    c,
                    {
                        **dict.fromkeys(lines_c, 'C6F800' if w == 'd' else 'C6F780'),
                        read_c: 'C6F260' if r == 'd' else 'C6F1A0',
                    },
                )
                data = (n, part, 4 * i, name, w + '/' + r, csv(f'{p:X}' for p in pcs), f'{read:X}')
                record('opening-reset-fields', *data, csv(lines_c), read_c)
                lines.append(row(*data))
    lines += [
        '',
        '6601 的 `count` 取 `580B80`（球員管理 +44），不是 I+4752。實際列舉另看迭代器。`index` 的 C 三處寫點對 PE 五個實體 call。每人段看 [先挑人再分組](opening-half.md)，接收站位看 [座標表](opening-spots.md)。',
    ]
    return lines


def comparisons(record):
    lines = [
        '## 同為平手，看到的末值可以不同',
        '',
        'H+208、212 用整個 DWORD 有號比較，不只 [6603 低 byte](scoring.md)。一般值是 `int(208 欄 ≤ 212 欄)`，6600 的相等且 H+160 非零臂也寫 1。',
        '6601 再看 `11B6A6C`、I+6604 和 [1244 寫的 H+256](opening-control.md)。表中隊是被列舉者的 P+32。',
        *table('208', '212', '160', '6A6C', '6604', '256', '隊', '6600', '6601', '寫點', '每人 B'),
    ]
    for (h, a), f, jump, feature, side, team in product(
        ((5, 4), (4, 5), (5, 5)), range(2), range(2), range(3), range(2), range(3)
    ):
        full, half = verdict(h, a, f, jump, feature, side)
        data = (h, a, f, jump, feature, side, team, full, *last(team, half))
        record('opening-reset-compare', *data)
        if (f, jump, feature, side, team) == (1, 1, 1, 0, 0) or (
            h == a
            and (f, jump, feature, side, team)
            in (
                (0, 1, 1, 0, 0),
                (1, 0, 1, 0, 0),
                (1, 1, 2, 0, 0),
                (1, 1, 1, 1, 0),
                (1, 1, 1, 0, 1),
                (1, 1, 1, 0, 2),
            )
        ):
            lines.append(row(*(x if x is not None else '—' for x in data)))
    lines += [
        '',
        '只有平手、H+160 非零、6A6C 開、I+6604 **等於 1** 時，6601 才用 H+256，零另換 2。這個算式不按隊別翻面；P+32 只是決定走哪個寫點。',
        '[6600](opening-full.md) 最後一欄直接寫 L+920；6601 在 `A32C47` 要 `5807F0` 找到的人與該筆同鍵才寫。若 P+32 取 0、1 以外值，Host 兩個末欄寫點都略過，Game 仍有 `A32C20`。這是[條件化寬度](peer-differences.md)，**未證實有這種隊別**。',
        '表：`opening-resets`、`opening-reset-fields`、`opening-reset-compare`。',
    ]
    return lines


def report(c, rx, tx, record, check):
    verify(c, rx, tx)
    document(
        'reset',
        '重新站位：選 6600 還是 6601，末值看什麼',
        [routes(c, record), columns(c, record), comparisons(record)],
        check,
    )
