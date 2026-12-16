"""PE branch-specific evidence for list actions. Only offsets and scalar examples, no wire encoding."""

from client import instructions, require, row, table
from creation_ui import csv, received, witnesses
from lobby_ui import calls, screen
from wire import SEND, describe_write, reads

# A repeated op and length need the *branch*, not physical C order (especially for 3007).
# (function, id, key guard, arm start, send site, C line, widths, EBP offsets, value descriptions)
WRITES = (
    (
        0x7127C0,
        3007,
        '!= -1',
        0x7127FC,
        0x712919,
        468399,
        (4,) * 5,
        (-16, -4, 8, -8, -12),
        ('t==2', 0, 'key', -1, -1),
    ),
    (
        0x7127C0,
        3007,
        '== -1',
        0x712952,
        0x712A87,
        468382,
        (4,) * 5,
        (-16, -4, 8, -8, -12),
        ('t==2', 1, 'key', -1, -1),
    ),
    (
        0x7131B0,
        3007,
        '!= -1',
        0x7131DE,
        0x7132DC,
        468597,
        (4,) * 5,
        (-8, -4, 8, 12, 16),
        (1, 0, 'key', 'arg2', 'arg3'),
    ),
    (
        0x7131B0,
        3007,
        '== -1',
        0x713315,
        0x71341C,
        468581,
        (4,) * 5,
        (-8, -4, 8, 12, 16),
        (1, 1, 'key', 'arg2', 'arg3'),
    ),
    (0x712AE0, 8005, '!= -1', 0x712B70, 0x712C02, 468464, (4, 4), (-64, 8), (0, 'key')),
    (
        0x712AE0,
        8005,
        '== -1',
        0x712C3B,
        0x712D8E,
        468451,
        (4, 1, 4, 4, 1),
        (-64, -108, -96, -88, 12),
        (1, 'G+6776', 'G+6788+4i', 'G+6796+4i', 'arg2'),
    ),
    (0x712F50, 8065, '!= -1', 0x712F7E, 0x713009, 468522, (4, 4), (-4, 8), (0, 'key')),
    (0x713470, 6044, '*', 0x713470, 0x713518, 468620, (4, 4), (8, 12), ('kind', 'key')),
)
TABLES = {
    'lobby-join-sites': 'function id keyTest start sendVA Cline index copyVA bytes stackSource stride value optional',
    'lobby-inspect': 'id viaVA reader target command index pc Cline start stride width',
}


def team_sources(flag, first):
    """Extra source offsets in G for the -1 arm only, excluding the final caller byte."""
    if not flag:
        return ()
    delta = 4 if first == 6 else 0
    return 6776, 6788 + delta, 6796 + delta


def copies(c, fn, start, send):
    code = c.asm(fn)
    for j, (pc, o, arg) in enumerate(code):
        if start <= pc < send and (o, arg) == ('call', '0xfe0cc4'):
            _, op, expr = code[j - 4]
            reg, _, mem = expr.partition(', ')
            size = j - 5
            if pc in (0x712D06, 0x712D31):
                index = 'edx' if pc == 0x712D06 else 'eax'
                require(code[size][1:] == ('mov', f'{index}, dword ptr [ebp - 0x4090]'), '8005 index')
                size -= 1
            require(
                op == 'lea' and code[j - 3][1:] == ('push', reg) and code[size][1] == 'push',
                f'{pc:X}: writer source',
            )
            yield pc, int(code[size][2], 0), mem


def writers(c, record):
    instructions(
        c,
        {
            0x7127E4: 'mov dword ptr [ebp - 8], 0xffffffff',
            0x7127EB: 'mov dword ptr [ebp - 0xc], 0xffffffff',
            0x7127F2: 'cmp dword ptr [ebp + 8], -1',
            0x7127F6: 'je 0x712952',
            0x7127FC: 'mov dword ptr [ebp - 4], 0',
            0x712809: 'cmp dword ptr [eax + 0x284], 2',
            0x712952: 'mov dword ptr [ebp - 4], 1',
            0x712977: 'cmp dword ptr [eax + 0x284], 2',
            0x7131CD: 'mov dword ptr [ebp - 8], 1',
            0x7131D4: 'cmp dword ptr [ebp + 8], -1',
            0x7131D8: 'je 0x713315',
            0x7131DE: 'mov dword ptr [ebp - 4], 0',
            0x713315: 'mov dword ptr [ebp - 4], 1',
            0x712F6D: 'mov dword ptr [ebp - 4], 0',
            0x712F74: 'cmp dword ptr [ebp + 8], -1',
            0x712F78: 'je 0x71306f',
            0x6FCC85: 'add esi, 0x1a78',
            0x6FCC8B: 'mov ecx, 0xb',
            0x712B4B: 'call 0x6fcc70',
            0x712B5C: 'mov ecx, 0xb',
            0x712B61: 'lea edi, [ebp - 0x6c]',
            0x712B66: 'cmp dword ptr [ebp + 8], -1',
            0x712B6A: 'je 0x712c3b',
            0x712B70: 'mov dword ptr [ebp - 0x40], 0',
            0x712C3B: 'mov dword ptr [ebp - 0x40], 1',
            0x712C90: 'cmp dword ptr [0x11b6a84], 0',
            0x712C97: 'je 0x712d6c',
            0x712CC1: 'mov dword ptr [ebp - 0x4090], 0',
            0x712CE6: 'jne 0x712cf2',
            0x712CDF: 'movzx ecx, byte ptr [ebp - 0x6c]',
            0x712CE3: 'cmp ecx, 6',
            0x712CE8: 'mov dword ptr [ebp - 0x4090], 1',
        },
    )
    witnesses(
        c,
        {
            468371: 'a2 == -1',
            468374: '== 2',
            468390: '== 2',
            468395: '= 0',
            468434: '6FCC70',
            458119: '6776',
            468442: '11B6A84',
            468446: 'v6 + 3',
            468447: 'v6 + 5',
            468448: 'a3',
            468516: 'a2 != -1',
            468570: 'Src = 1',
            468571: 'a1 == -1',
            468577: '= 1',
            468593: '= 0',
            468618: 'Src',
            468619: 'a2',
        },
    )
    lines = table('函式', '鍵', '送點', 'C 臂行', 'ID', '讀源（每欄 4 B，例外見下）', '合計 B')
    for fn, op, guard, start, pc, line, widths, offsets, labels in WRITES:
        tx = describe_write(c, pc, SEND)
        require(
            tx.fn == fn == c.fn(line) and tx.op == op and f'C6E600({op},' in c.lines[line], f'{pc:X}: writer'
        )
        extra = pc == 0x712D8E
        if extra:
            require(tx.length is None and tx.alternatives == '4 / 4,1,4,4,1', 'alternate 8005')
        else:
            require(tx.length == sum(widths), f'{pc:X} length')
        for j, ((copy, width, src), size, d, value) in enumerate(
            zip(copies(c, fn, start, pc), widths, offsets, labels, strict=True)
        ):
            index = {0x712D06: ' + edx*4', 0x712D31: ' + eax*4'}.get(copy, '')
            num = abs(d) if abs(d) < 10 else hex(abs(d))
            require(width == size and src == f'[ebp{index} {"+" if d > 0 else "-"} {num}]', f'{copy:X}: {src}')
            record(
                'lobby-join-sites',
                f'{fn:X}',
                op,
                guard,
                f'{start:X}',
                f'{pc:X}',
                line,
                j,
                f'{copy:X}',
                width,
                d,
                4 if index else 0,
                value,
                int(extra and j > 0),
            )
        lines.append(row(f'{fn:X}', guard, f'{pc:X}', line, op, csv(labels), tx.length or '4 或 14'))
    return [
        '## 同長度不能用 C 行順序配對',
        '',
        '下面的 C 臂行按分支比對；[原送點索引](primary-send.md)的同 ID 同長度 C 行只作候選。例：`7131D8` 相等才跳 `713315`，因此較早的 `7132DC` 對應較後的 L468597（非 −1）。兩支 3007 都是這種反序。`lobby-join-sites.tsv` 從各臂逐次核對 `FE0CC4` 的寬與 EBP 來源。',
        *lines,
        '',
        '- 雙擊或「參加」例只取非負鍵。普通頁 t=0；練習頁呼叫 `7131B0` 的另兩參數都是 −1。`712F50` 收到 −1 時不走表中送點。',
        '- `712D8E` 為例外：首 4 B 後若 `11B6A84` 非零再取 1、4、4、1。`6FCC70` 從 G+6776 取 44 B 作為副本；首 byte 為 6 時 i=1，否則 0。最後 1 B 是呼叫者參數，不在這份副本內。詳見[快速加入](lobby-quick.md)。',
        '- `6044` 的 kind 是 `71F390` 的第一參數（0、1、2），不是本機命令 7、8、32。',
    ]


def inspect(c, routes, record):
    pc, _ = received(c, routes, 'Lobby', 6045, 0x70B630, [])
    screen(c, 18, 'RoomJoin', {40: 0x84B4F0})
    calls(c, {0x847FF0: (0x70B6A0,), 0x596190: (0x70B6C9,), 0x84CE80: (0x84B576,), 0x84CF10: (0x84B617,)})
    instructions(
        c,
        {
            0x70B685: 'push 0x12',
            0x70B69B: 'push 3',
            0x70B6A5: 'movzx ecx, word ptr [ebp + 0xc]',
            0x70B6AE: 'push 1',
            0x70B6B8: 'mov eax, dword ptr [edx + 0xa0]',
            0x70B6BE: 'call eax',
            0x84B509: 'cmp dword ptr [ebp + 8], 1',
            0x84B555: 'lea edx, [ebp - 0xc]',
            0x84B570: 'add ecx, 0x114',
            0x84B57B: 'mov dword ptr [ebp - 0x14], 0',
            0x84B590: 'cmp edx, dword ptr [ebp - 0xc]',
            0x84B593: 'jge 0x84b621',
            0x84B61C: 'jmp 0x84b584',
            0x847FFD: 'mov dword ptr [eax + 0xbc], ecx',
        },
    )
    witnesses(
        c,
        {
            465332: ', 18)',
            465333: 'v7, 3, 0, 0',
            465334: ', 1, a2, a3',
            603460: '84CE80',
            603461: 'i < v75',
            603470: '84CF10',
        },
    )
    sites = [(p, w) for p, w in reads(c, 0x84B4F0, 2) if p < 0x84B626]
    for i, ((va, width), n, part, start, size) in enumerate(
        zip(
            sites,
            (603454, 603456, 603458, 603463, 603465),
            ('*a3', 'a3[1]', 'a3[2]', '0xFu', '*(_DWORD *)Src'),
            (0, 4, 8, 12, 27),
            (4, 4, 4, 15, 4),
            strict=True,
        )
    ):
        require(
            width == ('↻' if i >= 3 else '') + str(size) and part in c.lines[n], f'{va:X}: RoomJoin command 1'
        )
        record(
            'lobby-inspect',
            6045,
            f'{pc:X}',
            '70B630',
            '84B4F0',
            1,
            i,
            f'{va:X}',
            n,
            start,
            19 if i >= 3 else 0,
            size,
        )
    return [
        '## 另有 6045 交給 18',
        '',
        '`6045` 在 Lobby 的 `70B630` 沒有直接複製。它找工廠 18，先設該畫面 +188=3，再交 v40 `84B4F0` **命令 1**。此臂讀三個 4 B，依第 3 值 n，清 +276 的表後每次再讀 15、4。n 非負時讀到 `12+19n` B；例 2 筆讀到 50 B。',
        '',
        '同一畫面還會收[覆寫列後的命令 3](lobby-updates.md)。畫面 +188 的 3、命令 3、3002 的 case 3 是三個不同來源。`6044` 與 `6045` 只按兩端分列，沒有由 ID 相鄰推斷必有回覆。',
    ]
