"""B70710 scalar arithmetic only. These test words are invented, not data from a texture."""

import struct

from client import BASE, instructions, require, row, single, table

TABLES = {'pixel-tests': 'bytes lower upper alpha atStore result integerRatio'}


def pixel(lower, upper, size, *, exact=False):
    """One word, compatible formats, >=53-bit precision after alpha storage; no decoded images."""
    require(size in (2, 4) and 0 <= lower < 1 << (8 * size) and 0 <= upper < 1 << (8 * size), 'B70710 sample')
    bits = 2 * size
    mask = (1 << bits) - 1
    alpha = upper >> (3 * bits)
    if alpha == 0:
        return lower
    weight = single(alpha / mask)
    result = mask << (3 * bits)
    for shift in range(0, 3 * bits, bits):
        a, b = (x >> shift & mask for x in (lower, upper))
        value = (a * (mask - alpha) + b * alpha) // mask if exact else int(a * (1 - weight) + b * weight)
        result |= value << shift
    return result


def verify(c):
    instructions(
        c,
        {
            0xB7072A: 'push 0x15',
            0xB7072F: 'call 0xb6fad0',
            0xB7073B: 'mov dword ptr [ebp - 4], 4',
            0xB7074A: 'push 0x1a',
            0xB7074F: 'call 0xb6fad0',
            0xB7075B: 'mov dword ptr [ebp - 4], 2',
            0xB70771: 'push 0x15',
            0xB70776: 'call 0xb6fad0',
            0xB70782: 'mov dword ptr [ebp - 4], 4',
            0xB70791: 'push 0x1a',
            0xB70796: 'call 0xb6fad0',
            0xB707A2: 'mov dword ptr [ebp - 4], 2',
            0xB707B2: 'mov ecx, dword ptr [ebp + 8]',
            0xB707B5: 'mov edx, dword ptr [ecx + 0x2c]',
            0xB707BB: 'mov eax, dword ptr [ebp + 8]',
            0xB707BE: 'mov ecx, dword ptr [eax + 0x28]',
            0xB707DC: 'call 0xb6fd00',
            0xB708F5: 'cmp dword ptr [ebp - 4], 4',
            0xB7092C: 'imul edx, dword ptr [ecx + 0x2c]',
            0xB70942: 'and edx, 0xff000000',
            0xB70948: 'je 0xb70b53',
            0xB7095D: 'shr edx, 0x18',
            0xB70976: 'fdiv qword ptr [0x107a890]',
            0xB7097C: 'fstp dword ptr [ebp - 0x34]',
            0xB70B28: 'or eax, 0xff000000',
            0xB70B5F: 'mov edx, dword ptr [esi + edx*4]',
            0xB70B62: 'mov dword ptr [ecx + eax*4], edx',
            0xB70B6F: 'cmp dword ptr [ebp - 4], 2',
            0xB70BA6: 'imul eax, dword ptr [edx + 0x2c]',
            0xB70BB9: 'movzx eax, word ptr [edx + ecx*2]',
            0xB70BBD: 'and eax, 0xf000',
            0xB70BC2: 'je 0xb70d8c',
            0xB70BD7: 'sar eax, 0xc',
            0xB70BE6: 'fdiv qword ptr [0x107e740]',
            0xB70BEC: 'fstp dword ptr [ebp - 0x54]',
            0xB70D6B: 'or ecx, 0xf000',
            0xB70D98: 'mov ax, word ptr [esi + eax*2]',
            0xB70D9C: 'mov word ptr [edx + ecx*2], ax',
        },
    )
    for va, div in ((0x107A890, 255), (0x107E740, 15)):
        require(struct.unpack_from('<d', c.pe, va - BASE) == (div,), f'{va:X}: divisor')
    code = c.asm(0xB70710)
    for start, stop, step, tmp in [(0xB7097F, 0xB70B1C, 8, '0x34'), (0xB70BEF, 0xB70D64, 4, '0x54')]:
        block = [(o, z) for p, o, z in code if start <= p < stop]
        mask = (1 << step) - 1
        require(
            [int(z.split(', ')[1], 0) for op, z in block if op == 'and']
            == [mask << i for i in (2 * step, step, 0) for _ in range(2)],
            'three pairs of color masks',
        )
        x87 = [o for o, z in block if o.startswith('f')]
        require(
            x87
            == [
                'fild',
                'fld',
                'fld1',
                'fsubrp',
                'fmulp',
                'fild',
                'fmul',
                'faddp',
                'fnstcw',
                'fldcw',
                'fistp',
                'fldcw',
            ]
            * 3,
            'weighted channels',
        )
        require(
            [z for o, z in block if o in ('fld', 'fmul')] == [f'dword ptr [ebp - {tmp}]'] * 6
            and block.count(('or', 'eax, 0xc00')) == 3,
            'alpha and truncation',
        )


def examples(c, record):
    verify(c)
    shown = []
    for size in (4, 2):
        top = 1 << (size * 6)
        mask = (1 << (size * 2)) - 1
        red = mask << (size * 4)
        blue = mask
        for bottom, color in [(red, blue), (top * 2 + blue, red), (top - 1, 0), (0, top - 1)]:
            for a in (0, 1, mask // 2, mask // 2 + 1, mask - 1, mask):
                upper = a * top + color
                result = pixel(bottom, upper, size)
                exact = pixel(bottom, upper, size, exact=True)
                lo, hi, res, ratio = (f'{x:0{size * 2}X}' for x in (bottom, upper, result, exact))
                record('pixel-tests', size, lo, hi, a, repr(single(a / mask)) if a else None, res, ratio)
                if (bottom == red and a in (0, mask // 2 + 1, mask)) or (bottom == top - 1 and a == 1):
                    shown.append(row(size, lo, hi, a, res, ratio))
    return [
        '## B70710：一個輸出字的算例',
        '',
        'L978892–978915／`B7072A–7DC`：兩個輸入各先以 21、再以 26 問 `B6FAD0`。它不只讀格式，L978416–978455 也可轉換表面。21 成功設 4 B、26 成功設 2 B；**後一張重新寫同一個局部值**，建結果用的寬高及格式查詢卻取第一張。因此只代算兩張都成功、同格式、尺寸相容且可連續取樣的情形。PNG 標頭不能證明執行時的表面格式。',
        '',
        '- 大小分別按高到低四個 8 或 4 bit 分量試算。上層最高分量為 0，`B70948` 或 `B70BC2` 跳到拷貝底值，**連底層 alpha 一起保留**。否則權重 w 是該分量除 255 或 15，`B7097C/B70BEC` 存為 binary32。',
        '- 三個色分量分別做 `底 × (1−w) + 上 × w`，x87 保存控制字、OR `0C00h`、載入、`FISTP` 向零截斷再恢復；結果的高位在 `B70B28/B70D6B` 強制全 1。不是把兩層的 alpha 也按同一權重混合。',
        '',
        '以下全為自造整數，表內色值用十六進位。假定權重以最接近值儲存，後續乘加有至少 53 位有效精度；沒有測量執行時控制字。末欄故意改成精確分數再截斷，顯示 α=1 等邊界不能省略暫存精度。`pixel-tests.tsv` 完整列出 48 例。',
        *table('B', '底', '上', '上 α', '暫存後', '精確比值對照'),
        *shown,
    ]
