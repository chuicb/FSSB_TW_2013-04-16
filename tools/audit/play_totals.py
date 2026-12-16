"""54CC20 scans nonzeros, not differences. A2B7F0 uses the last count as its next starting index."""

import re
from typing import NamedTuple

from client import instructions, publish, require, row, table
from creation_ui import csv, witnesses
from opening_probe import census
from passing_probe import hx
from playdata import WATCH
from wire import SEND, describe_write, integer

TABLES = {
    'play-totals': 'tag offset rows cols fieldCount readVA tagVA storeVA testLine tagLine',
    'play-fields': 'offset tag row col watch',
    'play-pages': 'nonzero calls starts counts bodyBytes distinct',
}
SIZE = 752
# offset, rows, columns, first C test, C tag store; tag is the ordinal here.
RANGES = (
    (0, 1, 1, 253641, 253643),
    (1, 1, 1, 253648, 253650),
    (2, 83, 7, 253659, 253661),
    (583, 1, 5, 253670, 253672),
    (588, 1, 5, 253680, 253682),
    (593, 1, 1, 253690, 253692),
    (594, 1, 9, 253701, 253703),
    (603, 2, 4, 253714, 253716),
    (611, 34, 4, 253728, 253730),
    (747, 1, 3, 253742, 253744),
    (750, 1, 2, 253755, 253757),
)


def fields():
    for tag, (base, n, m, _, _) in enumerate(RANGES):
        for i in range(n):
            for j in range(m):
                yield base + i * m + j, tag, i, j


def nonzero(data):
    """Indices and values only. No wire image."""
    if data is None:
        return ()
    require(len(data) == SIZE and all(0 <= v <= 255 for v in data), 'T length or byte range')
    return tuple((tag, i, j, data[p]) for p, tag, i, j in fields() if data[p])


class Span(NamedTuple):
    start: int
    count: int

    @property
    def length(self):
        return 4 + 4 * self.count


def pages(n):
    require(0 <= n <= SIZE, 'nonzero count')
    q, r = divmod(n, 200)
    counts = [200] * q
    if r:
        counts.append(r)
    spans = []
    start = 0
    for count in counts:
        spans.append(Span(start, count))
        start = count  # A2BB7E is MOV, not ADD
    return tuple(spans)


def segments(c):
    """Pair eleven byte loads/zero tests with their four consecutive output bytes and count stores."""
    fn = 0x54CC20
    code = c.asm(fn)
    reads = [i for i, (_, op, a) in enumerate(code) if op == 'movzx' and 'byte ptr [' in a]
    limits = [
        integer(a.split(', ')[1]) for _, op, a in code if op == 'cmp' and a.startswith('dword ptr [ebp - ')
    ]
    require(limits == [v for _, n, m, _, _ in RANGES for v in (n, m) if v > 1], 'counter dimensions')
    require(len(reads) == len(RANGES), 'T references')
    for tag, (i, (base, n, m, test, line)) in enumerate(zip(reads, RANGES, strict=True)):
        pc, _, arg = code[i]
        reg, src = arg.split(', ')
        disp = re.search(r' \+ (0x[0-9a-f]+|\d+)\]$', src)
        require((int(disp[1], 0) if disp else 0) == base, f'T offset {base}')
        require(code[i + 1][1:] == ('test', f'{reg}, {reg}') and code[i + 2][1] == 'jle', hx(pc))
        end = int(code[i + 2][2], 16)
        ops = [s for s in code[i + 3 :] if s[0] < end]
        writes = [(va, a) for va, op, a in ops if op == 'mov' and a.startswith('byte ptr [')]
        require(
            len(writes) == 4
            and all(f'*4 + {x}]' in a for (_, a), x in zip(writes, ('8', '9', '0xa', '0xb'), strict=True)),
            hx(pc),
        )
        require(
            integer(writes[0][1].split(', ')[1]) == tag and '+ 0xe1c],' in ops[-1][2], f'S tag or count {tag}'
        )
        require(
            writes[1][1].endswith(', 0') == (n == 1) and writes[2][1].endswith(', 0') == (m == 1),
            'fixed coordinates',
        )
        require(
            '!= 0 )' in c.lines[test]
            and c.lines[line].strip() == f'*(_BYTE *)(a1 + 4 * *(_DWORD *)(a1 + 3612) + 8) = {tag};',
            f'tag L{line}',
        )
        yield tag, base, n, m, n * m, hx(pc), hx(writes[0][0]), hx(writes[-1][0]), test, line


def verify(c):
    census(c, {0xA2B7F0: (0xA2D371, 0xA3719A), 0x54CC20: (0xA2B8FF,)})
    tx = describe_write(c, 0xA2BB43, SEND)
    require((tx.fn, tx.op, tx.length, tx.fields) == (0xA2B7F0, 7900, None, '4,↻1×4'), 'summary site')
    instructions(
        c,
        {
            0x54CC2D: 'mov dword ptr [eax + 0xe1c], 0',
            0x54CC3A: 'cmp dword ptr [ecx + 4], 0',
            0x54CC3E: 'je 0x54d319',
            0xA2D2D1: 'movzx eax, byte ptr [0x11b13cc]',
            0xA2D34E: 'cmp dword ptr [ecx + 0xc], 0x10',
            0xA2D35F: 'cmp dword ptr [edx + 0x308], 0xf0',
            0xA2D369: 'jge 0xa2d376',
            0xA37173: 'mov dword ptr [edx + 0x80], 0xb',
            0xA2B915: 'mov ecx, dword ptr [eax + 0xe1c]',
            0xA2B92F: 'add edx, 8',
            0xA2B939: 'mov ecx, 0xc8',
            0xA2B93E: 'idiv ecx',
            0xA2B940: 'mov dword ptr [ebp - 8], eax',
            0xA2B947: 'mov ecx, 0xc8',
            0xA2B94C: 'idiv ecx',
            0xA2B94E: 'mov dword ptr [ebp - 0x2c], edx',
            0xA2B967: 'jle 0xa2b9ab',
            0xA2B97E: 'cmp ecx, dword ptr [ebp - 8]',
            0xA2B981: 'jge 0xa2b990',
            0xA2B986: 'mov dword ptr [ebp + edx*4 - 0x24], 0xc8',
            0xA2B994: 'jle 0xa2b9a9',
            0xA2B99C: 'mov dword ptr [ebp + eax*4 - 0x24], ecx',
            0xA2B9AF: 'jle 0xa2b9c0',
            0xA2B9B4: 'mov dword ptr [ebp - 0x24], eax',
            0xA2B9C7: 'mov dword ptr [ebp - 0x30], 0',
            0xA2B9CE: 'mov dword ptr [ebp - 0x38], 0',
            0xA2B9E3: 'cmp eax, dword ptr [ebp - 8]',
            0xA2B9E6: 'jge 0xa2bb86',
            0xA2BA15: 'lea eax, [ebp + edx*4 - 0x24]',
            0xA2BA2F: 'add edx, 4',
            0xA2BA38: 'mov eax, dword ptr [ebp - 0x30]',
            0xA2BA3B: 'mov dword ptr [ebp - 0x204c], eax',
            0xA2BA55: 'mov eax, dword ptr [ebp + edx*4 - 0x24]',
            0xA2BA59: 'add eax, dword ptr [ebp - 0x30]',
            0xA2BA5C: 'cmp dword ptr [ebp - 0x204c], eax',
            0xA2BA62: 'jge 0xa2bb24',
            0xA2BA73: 'lea eax, [edx + ecx*4]',
            0xA2BAA0: 'lea edx, [ecx + eax*4 + 1]',
            0xA2BACE: 'lea ecx, [eax + edx*4 + 2]',
            0xA2BAFC: 'lea eax, [edx + ecx*4 + 3]',
            0xA2BB1F: 'jmp 0xa2ba43',
            0xA2BB77: 'mov eax, dword ptr [ebp - 0x38]',
            0xA2BB7A: 'mov ecx, dword ptr [ebp + eax*4 - 0x24]',
            0xA2BB7E: 'mov dword ptr [ebp - 0x30], ecx',
            0xA2BB81: 'jmp 0xa2b9d7',
        },
    )
    witnesses(
        c,
        {
            253638: '+ 3612) = 0;',
            253639: '+ 4) != 0',
            253659: '7 * i + *(_DWORD *)(a1 + 4) + j + 2',
            253714: 'jj + 4 * ii + 603',
            253728: 'mm + 4 * kk + 611',
            827327: '+ 3612);',
            827328: '+ 8;',
            827329: 'v15 / 200;',
            827330: 'v15 % 200;',
            827343: 'Src[i] = 200;',
            827351: 'v13 = 0;',
            827358: 'k = v13; k < v13 + Src[j];',
            827367: 'sub_C6E600(7900,',
            827370: 'v13 = Src[j];',
            827939: 'byte_11B13CC != 1',
            827947: '+ 4740) != 16',
            827949: 'v12[194] < 240',
            827950: 'sub_A2B7F0(v12);',
            831906: '+ 128) = 11;',
            831909: 'sub_A2B7F0((_DWORD **)this);',
        },
    )


def report(c, record, check):
    verify(c)
    ranges = table('標記', 'T+', '列×欄', '讀 byte', '寫標記', '寫值', 'C 非零測試')
    for segment in segments(c):
        tag, base, n, m, count, read, key, write, test, _ = segment
        record('play-totals', *segment)
        ranges.append(
            row(tag, base if count == 1 else f'{base}…{base + count - 1}', f'{n}×{m}', read, key, write, test)
        )
    positions = list(fields())
    require([p for p, *_ in positions] == list(range(SIZE)), 'T coverage')
    for p, tag, i, j in positions:
        record('play-fields', p, tag, i, j, WATCH.index(p) + 1 if p in WATCH else None)
    examples = table('非零格', '段數', '起點', '各段格數', '各段 B', '不同來源序數量')
    for n in range(SIZE + 1):
        spans = pages(n)
        used = {j for s in spans for j in range(s.start, s.start + s.count)}
        entry = (
            n,
            len(spans),
            csv(s.start for s in spans),
            csv(s.count for s in spans),
            csv(s.length for s in spans),
            len(used),
        )
        record('play-pages', *entry)
        if n in (0, 1, 3, 200, 201, 400, 401, 752):
            examples.append(row(*entry))
    publish(
        'play-totals.md',
        [
            '# 7900 看非零，7034 看差異',
            '',
            '[跨版判讀](../legacy.md) · [啟閉](play-modes.md) · [首異](playdata.md) · [搶板](board-records.md) · [封阻](block-records.md) · [工具](../../tools/audit/play_totals.py)',
            '',
            '`A2B7F0` 的兩個直接呼叫點：`A2D371`（L827939–827950：11B13CC≠1，F≠16，L+776 有號值 <240）、`A3719A`（L831906–831909：已寫 L+128=11）。還得過[另五個條件](play-modes.md)，才 `A2B8FF → 54CC20`。',
            '',
            '## 以 T 位移查標記',
            '',
            'L253638–253764 先清 S+3612；T 為空就不掃。T 有效時，下面 11 區共 752 個 byte，按表序、區內先列後欄展開。**非零**才按 `(標記, 列, 欄, 值)` 寫四個 byte 到 S+8 起，並加一筆。`play-fields` 逐一列出，末欄另標是否也被 v89 讀。',
            *ranges,
            '',
            '例：T+534=0、+540=1、+585=3，其餘全零，會列 `(2,76,6,1)`、`(3,0,2,3)`。不會列 `(2,76,0,0)`。反之，若十四格的第六格舊值是 1，此時呼叫 `A3E120` 仍回 6，因為 **1 變 0 也是不同**。',
            '',
            '## 分段起點不是累計',
            '',
            'L827327–827370 對筆數除 200 取商餘。每段先一個 4 B 筆數，再逐筆取四個 byte，`A2BB43` 的長度候選是 `4 + 4 × 本段筆數`。`A2BA38` 取起點，`A2BA59` 加本段長度得上界；`A2BB77–7E` 把本段筆數**賦給**下次起點，並非累加。',
            *examples,
            '',
            '`play-pages` 僅是把 0…752 當作迴圈輸入。401 的第三段仍從序 200 取一筆，不能按總長認定取過序 400。沒有假設能同時觸發這些計次、能在一場到達這些筆數或對端如何結算。',
        ],
        check,
    )
