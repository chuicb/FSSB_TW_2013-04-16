"""Nine different 6011 consumers: compare their cursor, immediate destinations and list rebuilds."""

import re
from itertools import accumulate

from client import instructions, require, row, table
from shop_fields import fields, frame, info_base

TABLES = {
    'char-copies': 'scope callVA function index pc Cline width region start stride base displacement infoVA',
}
PREFIX = (4,) * 5 + (15,) + (4,) * 9 + (2, 2, 4)
LOBBIES = {'Lobby', 'ClubLobby'}
SHOPS = {'ItemShop', 'MyItemShop', 'RandomCardShop', 'SpecialClothesShop', 'SkillShop', 'MySkillShop'}
DIRECT = (4057, 4236, 4436, 4248, 4252, 3912, 3916, 4256, 4072, 4076)


def shape(scope):
    if scope in LOBBIES:
        return (4,), (4, 4)
    if scope in SHOPS:
        return (4, 1), ()
    require(scope == 'Item', 'unknown 6011 scope')
    return (4,), ()


def size(scope, tag, n):
    step, tail = shape(scope)
    if tag != 1:
        return PREFIX[0]
    require(n >= 0, '6011 example count')
    return sum(PREFIX) + n * sum(step) + sum(tail)


def offsets(scope):
    """Symbolic cursor = constant + stride × i (loop) or stride × n (tail)."""
    step, tail = shape(scope)
    for region, widths, start, stride in (
        ('prefix', PREFIX, 0, 0),
        ('i', step, sum(PREFIX), sum(step)),
        ('n', tail, sum(PREFIX), sum(step)),
    ):
        for w, base in zip(widths, accumulate(widths, initial=start)):
            yield w, region, base, stride


def c_positions(c, fn):
    code = range(c.line[fn], c.stops[fn])
    ((line, word),) = (
        (i, c.lines[i].strip().split()[0]) for i in code if c.lines[i].strip().endswith(' = *a2;')
    )
    require(f'if ( {word} == 1 )' in (c.lines[i].strip() for i in range(line + 1, line + 4)), f'{fn:X} tag')
    entries = [(line, 4)]
    for i in code:
        m = re.fullmatch(r'Src = \(char \*\)Src \+ (\d+);', c.lines[i].strip())
        if m:
            require('Src' in c.lines[i - 1], f'L{i}: read')
            entries.append((i - 1, int(m[1])))
    count = entries[17][0]
    var = c.lines[count].strip().split()[0]
    require(any(f' < {var}; ++' in c.lines[j] for j in range(count, entries[18][0])), f'L{count}: count')
    return entries


def iteration(code, pos, compare, end, copies):
    """Verify the zero start, unit step and a single read of each field on every back edge.

    Lookups may be skipped and inner scans can branch back inside the loop.
    Track only progress through the expected sequence of copy PCs. No branch
    predicates or values of the incoming item codes are assumed.
    """
    k = pos[compare]
    reg, local = code[k - 1][2].split(', ')
    inc, src = code[k - 4][2].split(', ')
    require(
        code[k - 1][1] == code[k - 4][1] == 'mov'
        and src == local
        and local.startswith('dword ptr [ebp - ')
        and code[k][2].startswith(reg + ', ')
        and code[k - 6][1:] == ('mov', local + ', 0')
        and code[k - 5][1:] == ('jmp', hex(code[k - 1][0]))
        and code[k - 3][1:] == ('add', inc + ', 1')
        and code[k - 2][1:] == ('mov', local + ', ' + inc),
        f'{compare:X}: induction',
    )
    pending = [(k + 2, 0)]
    seen = set()
    latch = False
    while pending:
        i, n = pending.pop()
        if (i, n) in seen:
            continue
        seen.add((i, n))
        if i == k - 4:
            require(n == len(copies), f'{compare:X}: skipped copy')
            latch = True
            continue
        require(k + 2 <= i < pos[end], f'{compare:X}: loop exit')
        pc, op, arg = code[i]
        if pc in copies:
            require(n < len(copies) and pc == copies[n], f'{pc:X}: read order')
            n += 1
        if op.startswith('j'):
            pending.append((pos[int(arg, 16)], n))
        if op != 'jmp':
            require(op not in ('ret', 'int3'), f'{pc:X}: item loop')
            pending.append((i + 1, n))
    require(latch, f'{compare:X}: back edge')


def verify_loop(c, fn, items):
    code = c.asm(fn)
    pos = {pc: i for i, (pc, _, _) in enumerate(code)}
    first = pos[items[0].pc]
    require(
        code[first + 5][1:] == ('cmp', f'dword ptr {frame(items[0].offset)}, 1')
        and code[first + 6][1] == 'jne'
        and int(code[first + 6][2], 16) > items[-1].pc,
        f'{fn:X}: gate',
    )
    j = next(i for i, x in enumerate(code) if x[1:] == ('call', '0x45c1d0'))
    require(
        items[17].pc < code[j][0] < items[18].pc
        and code[j - 1][1:] == ('add', 'ecx, 0x1c')
        and info_base(code, j - 2, 'ecx')[1] == 4056,
        f'{fn:X}: info+4084',
    )
    n = frame(items[17].offset)
    ((compare, end),) = (
        (pc, int(code[i + 1][2], 16))
        for i, (pc, o, s) in enumerate(code[: pos[items[18].pc]])
        if o == 'cmp' and s.endswith(', dword ptr ' + n) and code[i + 1][1] == 'jge'
    )
    require(
        code[j][0] < compare and all(v.loop == (compare < v.pc < end) for v in items), f'{fn:X}: item count'
    )
    iteration(code, pos, compare, end, [v.pc for v in items if v.loop])
    body = [(pc, s) for pc, o, s in code if compare < pc < end and o == 'call']
    ((append, _),) = ((pc, s) for pc, s in body if s == '0x45c800')
    lookup = next(pc for pc, s in body if s == '0x557630')
    require(items[18].pc < lookup < append, f'{fn:X}: lookup')
    return code[j][0], lookup, append


def direct(scope):
    if scope in LOBBIES or scope in ('SkillShop', 'MySkillShop'):
        return {**dict(enumerate(DIRECT, 5)), 16: 4268, **({19: 4240, 20: 4244} if scope in LOBBIES else {})}
    return {16: 4268} if scope == 'MyItemShop' else {}


def verify_list(c):
    instructions(
        c,
        {
            0x45C20B: 'mov dword ptr [ecx + 4], 0',
            0x45C821: 'call 0x45cb00',
            0x45C866: 'add eax, 1',
            0x45C86C: 'mov dword ptr [ecx + 4], eax',
            0x45CB5D: 'add edx, 8',
            0x45CB68: 'call 0x45dec0',
            0x45DEDD: 'mov ecx, dword ptr [edx + 4]',
            0x45DEE5: 'mov dword ptr [edx + 4], ecx',
            0x70DB02: 'lea eax, [ebp - 0x215c]',
            0x70DB63: 'mov ecx, dword ptr [ebp - 0x215c]',
            0x70DB70: 'call 0x557630',
            0x70DB75: 'mov edx, dword ptr [ebp - 0x21fc]',
            0x70DB7B: 'mov dword ptr [ebp - 0x2158], edx',
            0x70DB87: 'add eax, 0x1c',
            0x70DBC3: 'lea eax, [ebp - 0x215c]',
            0x70DBD7: 'call 0x45c800',
            0x70DC48: 'je 0x70dd7b',
            0x70DC54: 'cmp dword ptr [ecx + 0x2f8], 0',
            0x70DC5B: 'jle 0x70dd7b',
            0x70DC82: 'je 0x70dd7b',
            0x70DCAD: 'mov edx, dword ptr [ecx + 0x304]',
            0x70DD76: 'call 0x45c800',
            0x70F25E: 'call 0x70f350',
        },
    )


def summary(c, routes, record):
    verify_list(c)
    rows = []
    seen = set()
    for r in routes:
        if r.op != 6011:
            continue
        scope = r.scope
        require(scope not in seen and r.arg == 1, scope)
        seen.add(scope)
        items = fields(c, r)
        clear, lookup, append = verify_loop(c, r.fn, items)
        require({i: v.offset for i, v in enumerate(items) if v.origin} == direct(scope), f'{scope} 6011 stores')
        for i, (v, (line, width), (w, region, start, stride)) in enumerate(
            zip(items, c_positions(c, r.fn), offsets(scope), strict=True)
        ):
            require(w == v.width == width and v.loop == (region == 'i'), f'6011 {scope} L{line}')
            record(
                'char-copies',
                scope,
                f'{r.pc:X}',
                f'{r.fn:X}',
                i,
                f'{v.pc:X}',
                line,
                w,
                region,
                start,
                stride,
                v.base,
                v.offset,
                f'{v.origin:X}' if v.origin else '',
            )
        step, _ = shape(scope)
        rows.append(
            row(
                scope,
                f'{r.fn:X}',
                f'{len(items)}',
                f'{size(scope, 1, 0)} + {sum(step)}n',
                size(scope, 1, 8),
                '、'.join(str(i) for i in direct(scope)) or '—',
                f'{clear:X}',
                f'{lookup:X}',
                f'{append:X}',
            )
        )
    require(seen == LOBBIES | SHOPS | {'Item'}, '6011 coverage')
    return [
        '',
        '## 6011 的九支讀法',
        '',
        '第一個 DWORD 不等於 1，這九支的直接游標只讀到 4 B。以下取等於 1，n 為非負代入數。前 79 B 是 5×4、15、9×4、2×2、4，最後一個 DWORD 為 n。`char-copies.tsv` 按讀序從 0 起，prefix 位置為 start；i、n 兩區分別再加 stride × 第幾筆（從 0 起）、stride × n。表中三個位址在同一函式，末兩個取迴圈內的查詢、插入點。',
        *table('畫面', '函式', '實體讀點', '至此 B', 'n=8', '直接寫 info 的讀序', '清', '查', '插'),
        *rows,
        '',
        '- 讀序 5…14 的起點依次是 `20,35,39,43,47,51,55,59,63,67`；直寫時進 `info+4057,4236,4436,4248,4252,3912,3916,4256,4072,4076`。16 是從位移 73 開始的 word → +4268；19、20 在兩個大廳才是迴圈後兩欄 → +4240、+4244。EBP 代表當下先到函式暫存，**不等於整支函式無副作用**。',
        '- **讀過一樣長不代表同樣的紀錄**：Lobby n=8、ItemShop n=8 都到 119 B，前者最後 8 B 在兩個額外欄，後者每筆多 1 B；Item n=10 也到 119 B。兩家技能店同樣每筆多 1 B，卻和大廳一樣回填級、SP、BP 等。',
        '- 九支都有清 `info+4056+28` 的 `45C1D0` 和迴圈內的 `45C800`。Lobby L466562–466583 將物品碼讀到 EBP−215Ch，另一 DWORD 可由 `557630` 取出的記錄 +16 補入（L466572–466578）；`45CB00 → 45DEC0` 從這一對抄兩個 DWORD 到節點 +8 和 +12。不是收到兩個 DWORD 的裝備，也不是每次查詢都保證命中。',
        '- L466589–466612：`44AF40` 回傳物件 +4、+24 非零且畫面 +760 > 0 時，還有取畫面 +772 的插入點 `70DD76`。L466618–466627 的 `Process_CharFeature` 把串列交 `90CC30`；L467085 再到 `70F350`。清單長度不能直接當 n，更不能當帳戶庫存。',
    ]
