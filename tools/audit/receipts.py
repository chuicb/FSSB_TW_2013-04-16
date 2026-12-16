"""Compare the *first pass* through each 6070 reader. No inferred request/response pairing."""

from itertools import product

from client import BASE, instructions, require, row, table
from shop_fields import labels, sites
from wire import integer

TABLES = {
    'receipt-tests': 'scope tag status byte gate nextAt through indices copies',
}
# Ordinal of the look-ahead DWORD, not necessarily the last field read.
LOOKAHEAD = {
    'Channel': 5,
    'CreateChar_2': 5,
    'Item': 4,
    'ItemShop': 8,
    'MyItemShop': 6,
    'SpecialClothesShop': 3,
}
TAGS = {
    'Channel': (2,),
    'CreateChar_2': (2,),
    'Item': (0, 1, 2, 3, 8),
    'ItemShop': (0, 1, 2, 3, 7, 8),
    'MyItemShop': (0, 1, 4, 5),
    'SpecialClothesShop': (7,),
}


def prefix(code, items, last, tag, status):
    """Follow equality gates between the first and look-ahead copy on this build.

    The only other comparisons inside this region are against an optional
    value. Take *both* edges there; they must agree on the copied fields.
    """
    pos = {pc: i for i, (pc, _, _) in enumerate(code)}
    reads = {site.pc: i for i, site in enumerate(items)}
    tag_local = 'dword ptr ' + items[0].dest
    rc_local = 'dword ptr ' + items[1].dest
    start = pos[items[0].pc] + 5
    # while (1) / tag != -1, optimized to one loop in C
    require(
        [t[1:] for t in code[start : start + 2]] == [('mov', 'ecx, 1'), ('test', 'ecx, ecx')]
        and code[start + 2][1] == 'je'
        and code[start + 3][1:] == ('cmp', tag_local + ', -1')
        and code[start + 4][1] == 'jne'
        and code[start + 5][1:] == ('jmp', code[start + 2][2]),
        '6070 sentinel',
    )
    if tag == -1:
        return (0,)
    pending = [(pos[integer(code[start + 4][2])], (0,))]
    paths = set()
    while pending:
        i, trail = pending.pop()
        while True:
            require(start < i <= pos[items[last].pc], '6070 outside first read segment')
            pc, op, arg = code[i]
            if pc in reads:
                trail += (reads[pc],)
                if reads[pc] == last:
                    paths.add(trail)
                    break
            if op.startswith('j'):
                target = pos[integer(arg)]
                require(target > i, f'{pc:X}: expected forward decision')
                if op == 'jmp':
                    i = target
                    continue
                _, test, operands = code[i - 1]
                dst, _, src = operands.partition(', ')
                require(test == 'cmp', f'{pc:X}: compare')
                if dst in (tag_local, rc_local):
                    require(op in ('je', 'jne') and integer(src) is not None, f'{pc:X}: equality')
                    value = tag if dst == tag_local else status
                    if (op == 'je') == (value == integer(src)):
                        i = target
                        continue
                else:
                    require(
                        op == 'jle' and dst == 'dword ptr [ebp - 0x4c]' and src == '1',
                        f'{pc:X}: optional helper',
                    )
                    pending.append((target, trail))
            i += 1
    require(len(paths) == 1, 'ambiguous 6070 copies')
    return paths.pop()


def ordinals(scope, tag, status=0, byte=0, gate=False):
    """Independent C-side reading plan for the reviewed first-tag cases only."""
    require(scope in TAGS and 0 <= byte <= 255, '6070 case')
    if tag == -1:
        return (0,)
    require(tag in TAGS[scope], f'not a reviewed first tag: {scope} {tag}')
    extra = status in (11, 12)
    if scope in ('Channel', 'CreateChar_2'):
        return (0, 1, 2, 3) + ((4,) if extra else ()) + (5,)
    if scope == 'SpecialClothesShop':
        return (0, 1, 2, 3)
    if scope == 'MyItemShop':
        return (0, 1, 2) + ((3, 4) if tag in (0, 1) else ()) + ((5,) if extra else ()) + (6,)
    if scope == 'Item':
        return (0, 1, 2) + ((3,) if extra else ()) + (4,) + ((5, 6) if tag == 3 else ())
    start = 2 if tag == 2 else 5
    path = (0, 1, start) + ((start + 1, start + 2) if extra else ()) + (8,)
    if tag == 3:
        path += (9, 10)
        if byte == 23 and gate:
            path += (11,)
    return path


def dispatch_byte(code, indices, targets):
    """movzx byte; add 13; cmp 40; ja default. The addition is in a DWORD."""
    require(0 <= code < 256 and len(indices) == 41 and len(targets) == 25, '6070 byte switch')
    i = code + 13
    if i > 40:
        return 0x6DAF59
    require(indices[i] < len(targets), '6070 jump table')
    return targets[indices[i]]


def suffixes(c):
    instructions(
        c,
        {
            0xAF726C: 'cmp dword ptr [ebp - 0x40], 0',
            0xAF7272: 'cmp dword ptr [ebp - 0x40], 1',
            0xAF7276: 'jne 0xaf745d',
            0xAF745D: 'cmp dword ptr [ebp - 0x40], 2',
            0xAF7463: 'cmp dword ptr [ebp - 0x40], 8',
            0xAF7467: 'jne 0xaf82de',
            0xAF82DE: 'cmp dword ptr [ebp - 0x40], 3',
            0xAF82E2: 'jne 0xaf8a41',
            0x6D7E76: 'cmp dword ptr [ebp - 0x40], 0',
            0x6D7E7C: 'cmp dword ptr [ebp - 0x40], 1',
            0x6D7E80: 'jne 0x6d805e',
            0x6D805E: 'cmp dword ptr [ebp - 0x40], 2',
            0x6D8064: 'cmp dword ptr [ebp - 0x40], 8',
            0x6D8068: 'jne 0x6da0d9',
            0x6DA0D9: 'cmp dword ptr [ebp - 0x40], 3',
            0x6DA0DD: 'jne 0x6daf74',
            0x6DA0E9: 'lea edx, [ebp - 0x1cd]',
            0x6DA107: 'lea edx, [ebp - 0x5e8]',
            0x6DA19F: 'movzx ecx, byte ptr [ebp - 0x1cd]',
            0x6DA1B2: 'add edx, 0xd',
            0x6DA1BB: 'cmp dword ptr [ebp - 0xe9c], 0x28',
            0x6DA1C2: 'ja 0x6daf59',
            0x6DA1CE: 'movzx ecx, byte ptr [eax + 0x6db4ac]',
            0x6DA1D5: 'jmp dword ptr [ecx*4 + 0x6db448]',
            0x6DACA9: 'mov eax, dword ptr [edx + 0x5c]',
            0x6DACB0: 'call 0x61e0f0',
            0x61E0FA: 'add eax, 0x588',
            0x6DACB5: 'cmp dword ptr [eax + 0x98c], 1',
            0x6DACBC: 'jne 0x6dad4c',
            0x6DACD9: 'call 0xfe0cc4',
            0x6DAF59: 'mov edx, dword ptr [ebp - 0x50]',
            0x6DAF5C: 'mov dword ptr [ebp - 0x40], edx',
            0x6DAF65: 'call 0x788350',
            0x6DAF6A: 'jmp 0x6d7d10',
        },
    )
    indices = c.pe[0x6DB4AC - BASE : 0x6DB4AC - BASE + 41]
    targets = [c.u32(0x6DB448 + 4 * i) for i in range(25)]
    jumps = [dispatch_byte(b, indices, targets) for b in range(256)]
    require([i for i, v in enumerate(jumps) if v == 0x6DAC8D] == [23], 'extra DWORD case')
    require(
        'case 0xF3:' in c.lines[443191]
        and 'case 0xF4:' in c.lines[443200]
        and jumps[243:245] == [0x6DAF59] * 2,
        'byte switch mismatch',
    )
    return jumps


def cases(scope):
    yield -1, 0, 0, False
    for tag in TAGS[scope]:
        for rc in (0,) if scope == 'SpecialClothesShop' else (0, 11, 12, -7):
            if scope == 'ItemShop' and tag == 3:
                for b, gate in product((0, 23, 243, 244), (False, True)):
                    yield tag, rc, b, gate
            else:
                yield tag, rc, 0, False


def compare(c, routes, record):
    require({r.scope for r in routes if r.op == 6070} == set(TAGS), '6070 coverage')
    jumps = suffixes(c)
    examples = []
    for scope, last in LOOKAHEAD.items():
        items = sites(c, routes, record, 6070, scope)
        fn = c.fn_at(items[0].pc)
        code = c.asm(fn)
        seen = set()
        for tag, rc, b, gate in cases(scope):
            path = prefix(code, items, last, tag, rc)
            has_byte = tag == 3 and scope == 'ItemShop'
            if tag == 3 and scope == 'Item':
                path += (5, 6)
            if has_byte:
                path += (9, 10)
                if jumps[b] == 0x6DAC8D and gate:
                    path += (11,)
            seen.update(path)
            require(path == ordinals(scope, tag, rc, b, gate), f'{scope}: 6070 {tag}/{rc}')
            offset = 0
            next_at = None
            pcs = []
            for ix in path:
                if ix == last:
                    next_at = offset
                pcs.append(f'{items[ix].pc:X}')
                offset += items[ix].width
            byte, flag = (b, int(gate)) if has_byte else (None, None)
            status = rc if tag != -1 and scope != 'SpecialClothesShop' else None
            record(
                'receipt-tests',
                scope,
                tag,
                status,
                byte,
                flag,
                next_at,
                offset,
                ' '.join(map(str, path)),
                ' '.join(pcs),
            )
            display = (scope, tag, rc, b, gate)
            if display in PICKS:
                examples.append(
                    row(
                        scope,
                        tag,
                        status if status is not None else '—',
                        f'{byte} / {flag}' if has_byte else '—',
                        next_at,
                        offset,
                        '、'.join(pcs),
                    )
                )
        require(seen == set(range(len(items))), f'6070 uncovered {scope}')
    require(len(examples) == len(PICKS), '6070 illustration')
    return examples


PICKS = {
    ('Channel', 2, 11, 0, False),
    ('CreateChar_2', 2, 0, 0, False),
    ('Item', 3, 11, 0, False),
    ('ItemShop', 2, 0, 0, False),
    ('ItemShop', 2, 11, 0, False),
    ('ItemShop', 3, 0, 23, False),
    ('ItemShop', 3, 0, 23, True),
    ('ItemShop', 3, 11, 243, True),
    ('MyItemShop', 0, 0, 0, False),
    ('MyItemShop', 4, 11, 0, False),
    ('SpecialClothesShop', 7, 0, 0, False),
}


def summary(c, sc, routes, record):
    examples = compare(c, routes, record)
    instructions(
        c,
        {
            0x6D7CEE: 'mov dword ptr [ebp - 0x54], 0',
            0x6D7D4D: 'mov dword ptr [ebp - 0x58], 1',
            0x6D7D7D: 'call 0x5e9bf0',
            0x6D7E03: 'call 0x5e9bf0',
            0x6D807B: 'cmp dword ptr [ebp - 0x60], 0xb',
            0x6D8188: 'cmp dword ptr [ebp - 0x60], 1',
            0x6D82DC: 'cmp dword ptr [ebp - 0x60], 0',
            0x6D82E6: 'cmp dword ptr [ebp - 0x50], -1',
            0x6D82EA: 'jne 0x6d8785',
            0x6D8785: 'jmp 0x6da0d4',
            0x6DA0D4: 'jmp 0x6db3ff',
            0x6D82F0: 'cmp dword ptr [ebp - 0x58], 1',
            0x6D83B1: 'cmp dword ptr [ebp - 0x54], 0',
            0x6D83B5: 'jne 0x6d83fe',
            0x6D84F3: 'call 0x788350',
            0x6D84FB: 'mov dword ptr [ebp - 0x40], eax',
            0x6DB3FF: 'mov eax, dword ptr [ebp - 0x50]',
            0x6DB402: 'mov dword ptr [ebp - 0x40], eax',
            0x6DB408: 'add ecx, 1',
            0x6DB40B: 'mov dword ptr [ebp - 0x54], ecx',
            0x6DB40E: 'jmp 0x6d7d10',
            0x74B725: 'cmp dword ptr [ebp - 0x5c], -7',
            0x74B91B: 'cmp dword ptr [ebp - 0x40], 4',
            0x74B925: 'cmp dword ptr [ebp - 0x5c], 0',
            0x74BBF2: 'call 0x74c040',
            0x74BC22: 'cmp dword ptr [ebp - 0x40], 5',
            0x74BC2C: 'cmp dword ptr [ebp - 0x5c], 0',
            0x74BD8D: 'call 0x74c040',
        },
    )
    texts = labels(
        c,
        sc,
        record,
        [
            ('6070 ItemShop t=2 r=0 首筆即末筆', 0x6D83C6, 442506),
            ('6070 ItemShop t=2 r=0 計數非零且末筆', 0x6D8409, 442490),
            ('6070 ItemShop t=3 b=23 G=1', 0x6DACFC, 443508),
            ('6070 MyItemShop t=0/1 r=−7', 0x74B7D4, 493296),
            ('6070 MyItemShop t=4 r=0', 0x74BAA2, 493190),
            ('6070 MyItemShop t=5 r=0', 0x74BCF2, 493238),
        ],
    )
    return [
        '',
        '## 6070：讀到下一個標記，這一筆可能還沒完',
        '',
        '六支都以第一個 DWORD t 判斷，−1 時只走 4 B。以下算**首輪**，r 是其後的 DWORD（特殊服飾在 C 只見跳過），E 表 r=11 或 12。next 是此次讀入的下一個標記候選；表中位置從 0 計，總進度已含這 4 B。`shop-reads.tsv` 留實體讀點，`receipt-tests.tsv` 留代入路徑。',
        *table('層', 't', 'r', 'b / G', 'next 位置', '至此 B', '複製點'),
        *examples,
        '',
        '- Channel L363533–363553、CreateChar_2 L394228–394248 的 t=2：`t r ? 碼 [E:4] next`。Item L922014–922032：`t r 碼 [E:4] next`，t=3 再讀 `1,15`。SpecialClothesShop 只列 t=7，L152933 在 C 僅見 `Src+4`，PE `469F77` 確有複製。',
        '- ItemShop L442427–442465：`t r 碼 [E:4,4] next`。t=2 與其餘 t 分別有自己的碼與 E 讀點，同輪不能相加。MyItemShop L493127–493149 則是 `t r 鍵 [t=0或1:1,1] [E:4] next`。後者的鍵還會比對[持有節點](inventory.md)。',
        '- ItemShop t=3 在 next **之後**取 byte b、15 B。`6DA19F` 是零擴展，`6DA1B2` 在 DWORD 加 13，超過 40 跳 `6DAF59`；否則查 `6DB4AC → 6DB448`。代入 256 個 b，只有 23 抵達 `6DAC8D`。還要 `G = (info+1416+2444 的 DWORD 等於 1)` 才讀 `6DACD9` 的 4 B。反編譯 L443191、443200 列了 `F3 / F4`，但 243+13=256 不會回繞成 0，這兩個 byte 按 PE 都走預設。',
        '- 前綴逐支追到 next；後綴核對 t 比較、跳表和額外條件。這不是整個迴圈的模擬，不主張所有標記都能續讀，亦不由 −1 反推尾端一定無資料。',
        '',
        '### 同號不只購買',
        '',
        'ItemShop 的 t=2 置 EBP−58h 為 1。r=0、next 不等於 −1 會走 `6DB3FF`，把 next 抄回 t、遞增 EBP−54h，再回 `6D7D10`。next 等於 −1 才在這一支依計數選文案。MyItemShop 的 t=4 或 5、r=0 則分別有出售與丟棄提示，後面還有 `74C040` 刷新。文字取自 `text.txt`，`ITEM_110` 就是原值。',
        *table('分支', '推鍵', '鍵', '列', '文字'),
        *(row(*v) for v in texts),
    ]
