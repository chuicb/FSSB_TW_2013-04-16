"""Follow item codes to the two-word appearance list; not an inventory or a packet decoder."""

import re
from collections import Counter, defaultdict
from typing import NamedTuple

import char_feature
import shop_fields
from client import instructions, publish, require, row, table
from ui_calls import literal
from wire import integer, push_args

TABLES = {
    'wear-calls': 'pc function Cline file caller traceLine flag actorExpr typeExpr lookupExpr faceExpr listExpr scope6011',
    'wear-lists': 'scope function readVA byteVA order lookupVA valueVA insertVA extraVA typeFrom faceFrom pairVA actorVA',
    'wear-catalog': 'scope function key ready0VA ready1VA saveVA initVA valueVA codesVA insertVA',
    'wear-tests': 'selector code table index slot matches value',
}


class Entry(NamedTuple):
    value: int
    keys: tuple[int, ...]


class Hit(NamedTuple):
    bank: str
    index: int | None
    slot: int | None
    matches: int
    value: int


def find(banks, selector, code):
    """557630 with stable lists. matches counts rows, not occurrences within a row."""
    for bank in 'BA' if selector == 1 else 'AB':
        hits = []
        for i, entry in enumerate(banks[bank]):
            require(len(entry.keys) == 5, '6068 five codes')
            if code in entry.keys:
                hits.append((i, entry.keys.index(code), entry.value))
        if hits:
            i, slot, value = hits[0]
            return Hit(bank, i, slot, len(hits), value)
    return Hit('', None, None, 0, 0)  # 4562D0 / caller initialization, not a write by 557630


def predicate(code):
    """The by-value row starts at EBP+8. Derive which fields are tested against the last argument."""
    slots = []
    for i, (pc, op, arg) in enumerate(code):
        if op != 'cmp':
            continue
        reg, rhs = arg.split(', ')
        m = re.fullmatch(reg + r', dword ptr \[ebp \+ (0x\w+)\]', code[i - 1][2])
        require(
            code[i - 1][1] == 'mov'
            and m
            and rhs == 'dword ptr [ebp + 0xb8]'
            and code[i + 1][1:] == ('je', '0x557039'),
            f'{pc:X}: row key',
        )
        slots.append(int(m[1], 16) - 8)
    require(slots == list(range(28, 48, 4)), '556FF0 five DWORD offsets')
    return slots


def verify_catalog(c):
    require(' || '.join(f'a{i} == a45' for i in range(8, 13)) in c.lines[259155], '556FF0 C')
    slots = predicate(c.asm(0x556FF0))
    instructions(
        c,
        {
            0x456301: 'mov dword ptr [ecx + 0x10], 0',
            0x46D01D: 'mov ecx, 0x2c',
            0x46D025: 'rep movsd dword ptr es:[edi], dword ptr [esi]',
            0x557030: 'mov dword ptr [ebp - 0xc], 0',
            0x557039: 'mov dword ptr [ebp - 0xc], 1',
            0x557046: 'ret 0xb4',
            0x557375: 'cmp dword ptr [ebp + 8], 0',
            0x557385: 'call 0x46b520',
            0x557410: 'call 0x557fb0',
            0x557429: 'cmp dword ptr [ebp + 8], 1',
            0x55742D: 'jne 0x55753b',
            0x557439: 'add ecx, 0xc',
            0x55743C: 'call 0x46b520',
            0x55751E: 'call 0x557fb0',
            0x55800A: 'call 0x46bcb0',
            0x5575B0: 'mov byte ptr [eax + 0x1c], cl',
            0x5575CA: 'cmp dword ptr [eax + 0x20], 0',
            0x5575DA: 'cmp dword ptr [ecx + 0x20], 1',
            0x5575DE: 'jne 0x5575e8',
            0x5575E3: 'add eax, 0xc',
            0x5575FA: 'cmp dword ptr [eax + 0x20], 0',
            0x557603: 'add eax, 0xc',
            0x55760D: 'cmp dword ptr [ecx + 0x20], 1',
            0x557611: 'jne 0x557618',
            0x55761B: 'add eax, 0xc',
            0x557665: 'call 0x5575c0',
            0x557703: 'call 0x557e70',
            0x55770D: 'je 0x557852',
            0x557806: 'call 0x557ef0',
            0x55782E: 'add esi, 8',
            0x557831: 'mov ecx, 0x2c',
            0x557839: 'rep movsd dword ptr es:[edi], dword ptr [esi]',
            0x55786A: 'call 0x5575f0',
            0x55793E: 'call 0x557e70',
            0x557948: 'je 0x557a98',
            0x557A41: 'call 0x557ef0',
            0x557A77: 'add esi, 8',
            0x557A7A: 'mov ecx, 0x2c',
            0x557A82: 'rep movsd dword ptr es:[edi], dword ptr [esi]',
            0x557A98: 'xor eax, eax',
            0x557AC0: 'mov eax, 1',
            0x557EA8: 'add eax, 8',
            0x557EC7: 'call 0x556ff0',
            0x557ED1: 'je 0x557edc',
            0x557ED6: 'add eax, 1',
            0x557F1F: 'add eax, 8',
            0x557F2C: 'sub esp, 0xb0',
            0x557F3E: 'call 0x556ff0',
            0x557F48: 'je 0x557f4c',
            0x557F4A: 'jmp 0x557f4e',
            0x557F4C: 'jmp 0x557ef8',
            0x57B435: 'mov ecx, dword ptr [edx + eax*8]',
            0x57B438: 'cmp ecx, dword ptr [ebp + 8]',
            0x57B446: 'lea eax, [eax + ecx*8]',
        },
    )
    return slots


def catalog(c, routes, record):
    slots = verify_catalog(c)
    sources = {'ClubLobby': 'EBP−1Ch', 'Lobby': '畫面+788', 'ItemShop': '畫面+5092'}
    rows = []
    calls = c.xrefs({0x557340, 0x5575A0})
    require(len(calls[0x5575A0]) == 6 and len(calls[0x557340]) == 3, 'table writers')
    for scope, key in sources.items():
        (r,) = (r for r in routes if r.scope == scope and r.op == 6068)
        reads = shop_fields.sites(c, routes, lambda *_: None, 6068, scope)
        code = c.asm(r.fn)
        at = {pc: i for i, (pc, _, _) in enumerate(code)}
        a, b = [pc for pc in calls[0x5575A0] if pc in at]
        (save,) = (pc for pc in calls[0x557340] if pc in at)
        (init,) = (pc for pc, o, s in code if (o, s) == ('call', '0x4562d0'))
        (append,) = (pc for pc, o, s in code if (o, s) == ('call', '0x46bcb0'))
        require(
            reads[1].pc < a < b < save < reads[2].pc < init < reads[3].pc < reads[-1].pc < append,
            f'{scope}: 6068 arms',
        )
        for pc, flag in ((a, 0), (b, 1), (save, None)):
            i = at[pc]
            require(code[i][1:] == ('call', '0x557340' if flag is None else '0x5575a0'), f'{pc:X}: target')
            j = next(j for j in range(i - 1, i - 12, -1) if code[j][1] == 'push')
            reg = code[j][2]
            operand = {'ClubLobby': '[ebp - 0x1c]', 'Lobby': '[eax + 0x314]', 'ItemShop': '[eax + 0x13e4]'}[
                scope
            ]
            if flag is None:
                # One spill for the key on the copy path, rather than a second input read.
                require(
                    any(z.endswith(', dword ptr ' + operand) for _, _, z in code[i - 9 : i]),
                    f'{scope}: save key',
                )
            else:
                require(
                    code[j - 1][1:] == ('mov', f'{reg}, dword ptr {operand}')
                    and push_args(code, i, 2)[1] == str(flag),
                    f'{scope}: state',
                )
        require(
            code[at[init] - 1][1:] == ('lea', 'ecx, [ebp - 0xdc]')
            and any(
                o == 'lea' and z.endswith(', [ebp - 0xdc]') for _, o, z in code[at[append] - 6 : at[append]]
            )
            and reads[5].dest == shop_fields.frame(16 - 0xDC)
            and re.fullmatch(r'\[ebp \+ e.x\*4 - 0xc0\]', reads[7].dest)
            and slots[0] == 0xDC - 0xC0
            and all(p.width == 4 for p in reads[3:8])
            and any(
                (o, z) == ('cmp', 'dword ptr [ebp - 0xe0], 5')
                for pc, o, z in code
                if reads[6].pc < pc < reads[7].pc
            ),
            f'{scope}: local row layout',
        )
        points = [f'{pc:X}' for pc in (a, b, save, init, reads[5].pc, reads[7].pc, append)]
        record('wear-catalog', scope, f'{r.fn:X}', key, *points)
        rows.append(row(scope, key, *points[:3], *points[4:]))
    return rows


class Site(NamedTuple):
    pc: int
    fn: int
    line: int
    file: str
    caller: str
    trace: int
    flag: int
    expressions: tuple[str, ...]


def arguments(lines, start):
    stmt = ' '.join(s.strip() for s in lines[start : start + 12])
    args = stmt.split('sub_90CC30(', 1)[1].split(');', 1)[0]
    *expr, flag, file, caller, trace = map(str.strip, args.split(','))
    require(
        len(expr) == 5 and flag in ('0', '1') and all(re.fullmatch(r'"[\w.:]+"', s) for s in (file, caller)),
        f'L{start}: SetCharFeature arguments',
    )
    return (file[1:-1], caller[1:-1], int(trace), int(flag)), tuple(expr)


def sites(c):
    # The compiler sometimes places an else arm first. Match all four literal arguments, not list order.
    expected = {}
    for line, text in enumerate(c.lines):
        if 'sub_90CC30(' not in text or not text.startswith(' '):  # omit the prototype and definition
            continue
        key, expr = arguments(c.lines, line)
        token = c.fn(line), key
        require(token not in expected, f'L{line}: repeated trace tuple')
        expected[token] = line, expr
    for pc in c.xrefs({0x90CC30})[0x90CC30]:
        fn = c.fn_at(pc)
        code = c.asm(fn)
        i = next(i for i, x in enumerate(code) if x == (pc, 'call', '0x90cc30'))
        _, _, _, _, flag, file, caller, trace = push_args(code, i, 8)
        key = literal(c, file), literal(c, caller), integer(trace), integer(flag)
        require((fn, key) in expected, f'{pc:X}: no C trace match')
        line, expr = expected.pop((fn, key))
        yield Site(pc, fn, line, *key, expr)
    require(not expected, 'unmatched 90CC30 statements')


def check_pair(code, offset, lookup, append):
    i = next(i for i, x in enumerate(code) if x == (lookup, 'call', '0x557630'))
    j = next(j for j, x in enumerate(code) if x == (append, 'call', '0x45c800'))
    # Verify the by-address result, the query, row+16 and its destination immediately beside code.
    tmp, _, buf = code[i - 5][2].partition(', ')
    reg, _, src = code[i - 3][2].partition(', ')
    m = re.fullmatch(r'\[ebp - (0x\w+)\]', buf)
    f = shop_fields.frame(offset)
    require(
        code[i - 5][1] == 'lea'
        and m
        and code[i - 4][1:] == ('push', tmp)
        and code[i - 3][1] == 'mov'
        and src == 'dword ptr ' + f
        and code[i - 2][1:] == ('push', reg),
        f'{lookup:X}: query',
    )
    base = -int(m[1], 16)
    reg = code[i + 1][2].split(',')[0]
    require(
        code[i + 1][1:] == ('mov', f'{reg}, dword ptr {shop_fields.frame(base + 16)}')
        and code[i + 2][1:] == ('mov', f'dword ptr {shop_fields.frame(offset + 4)}, {reg}')
        and any(
            o == 'lea' and z.endswith(', ' + f) and code[k + 1][1:] == ('push', z.split(',')[0])
            for k, (_, o, z) in enumerate(code[j - 8 : j], j - 8)
        ),
        f'{append:X}: pair',
    )
    return code[i + 2][0]


def check_actor(code, site, face, pair):
    """Check the 6011 callers' short register chains for *this* call, including the second SkillShop one."""
    i = next(i for i, x in enumerate(code) if x[0] == site.pc)
    j = next(j for j, x in enumerate(code) if x[0] == pair)
    require(
        code[j + 1][1:] == ('mov', 'ecx, dword ptr [eax + 4]') and code[j + 2][1] == 'mov', f'{pair:X}: lookup'
    )
    spill = code[j + 2][2].split(', ')[0]
    pushes = [k for k in range(i - 24, i) if code[k][1] == 'push'][-8:]
    start = pushes[3] + 1
    base = code[start][2].split(', ')[1]
    _, off = shop_fields.info_base(code, start, 'edx')
    expected = [('mov', 'edx, ' + base), ('add', 'edx, 0x1c'), ('push', 'edx')]
    if face.origin:
        require(face.offset == 4076, '6011 direct face')
        expected += [
            ('mov', 'eax, ' + base),
            ('mov', 'ecx, dword ptr [eax + 0x14]'),
            ('push', 'ecx'),
            ('mov', 'edx, ' + spill),
            ('push', 'edx'),
            ('mov', 'eax, ' + base),
            ('mov', 'ecx, dword ptr [eax + 0x10]'),
            ('push', 'ecx'),
        ]
    else:
        expected += [
            ('mov', 'eax, dword ptr ' + shop_fields.frame(face.offset)),
            ('push', 'eax'),
            ('mov', 'ecx, ' + spill),
            ('push', 'ecx'),
            ('mov', 'edx, ' + base),
            ('mov', 'eax, dword ptr [edx + 0x10]'),
            ('push', 'eax'),
        ]
    require(
        off == 4056 and site.flag == 1 and [x[1:] for x in code[start : pushes[-1] + 1]] == expected,
        f'{site.pc:X}: appearance argument sources',
    )


def lists(c, routes, calls, record):
    rows = []
    for r in routes:
        if r.op != 6011:
            continue
        fields = shop_fields.fields(c, r)
        _, lookup, insert = char_feature.verify_loop(c, r.fn, fields)
        code = c.asm(r.fn)
        value = check_pair(code, fields[18].offset, lookup, insert)
        (pair,) = (pc for pc, o, z in code if (o, z) == ('call', '0x57b400'))
        extra = [pc for pc, o, z in code if (o, z) == ('call', '0x45c800') and pc != insert]
        require(extra == ([0x70DD76] if r.scope == 'Lobby' else []), '6011 extra insert')
        byte = fields[19].pc if r.scope in char_feature.SHOPS else None
        order = ''.join(
            x for _, x in sorted((pc, x) for pc, x in ((byte, 'B'), (lookup, 'Q'), (insert, 'I')) if pc)
        )
        for site in calls[r.fn]:
            check_actor(code, site, fields[14], pair)
        require(len(calls[r.fn]) == 1 + (r.scope == 'SkillShop'), r.scope)
        actors = ','.join(f'{s.pc:X}' for s in calls[r.fn])
        src = 'U+16←13' if fields[13].origin else 'U+16'
        face = 'U+20←14' if fields[14].origin else 'EBP←14'
        record(
            'wear-lists',
            r.scope,
            f'{r.fn:X}',
            f'{fields[18].pc:X}',
            f'{byte:X}' if byte else '',
            order,
            f'{lookup:X}',
            f'{value:X}',
            f'{insert:X}',
            f'{extra[0]:X}' if extra else '',
            src,
            face,
            f'{pair:X}',
            actors,
        )
        rows.append(
            row(r.scope, order, f'{lookup:X}', f'{value:X}', f'{insert:X}', src, face, f'{pair:X}', actors)
        )
    require(len(rows) == 9, '6011 paths')
    return rows


EXAMPLE = {
    'A': (
        Entry(1, (2112991, 12, 13, 14, 15)),
        Entry(4, (21, 22, 2112991, 2112991, 25)),
        Entry(0, (31, 32, 33, 34, 35)),
    ),
    'B': (Entry(12, (41, 42, 43, 44, 2112991)), Entry(16, (51, 52, 53, 54, 55))),
}


def report(c, routes, record, check):
    catalog_rows = catalog(c, routes, record)
    calls = defaultdict(list)
    scopes = {r.fn: r.scope for r in routes if r.op == 6011}
    flags = Counter()
    for s in sites(c):
        calls[s.fn].append(s)
        flags[s.flag] += 1
        record(
            'wear-calls',
            f'{s.pc:X}',
            f'{s.fn:X}',
            s.line,
            s.file,
            s.caller,
            s.trace,
            s.flag,
            *s.expressions,
            scopes.get(s.fn, ''),
        )
    chain = lists(c, routes, calls, record)
    tests = sorted({k for bank in EXAMPLE.values() for entry in bank for k in entry.keys} | {2112992})
    for selector in (0, 1, 2):
        for code in tests:
            record('wear-tests', selector, code, *find(EXAMPLE, selector, code))
    out = [
        '# 兩份本機目錄、外觀清單和 SetCharFeature',
        '',
        '[判讀](../appearance.md) · [角色讀序](balances.md) · [目錄和持有](inventory.md) · [重建判斷](costumes.md) · [標記和排序](channels.md)',
        '',
        '## 從 6068 到 557630',
        '',
        '同一畫面內也要分兩條路。表內 VA 均為十六進位。t=1、4 走狀態寫入（`5575A0` 的兩個呼叫），4 另把當下的清單交 `557340`。另讀 n 列的分支才有右側三個點。這不是收到一列就立即覆蓋查詢表。',
        *table('畫面', '狀態及存表的 k', '寫 0', '寫 1', '存表', '讀值', '五碼讀點', '暫存插入'),
        *catalog_rows,
        '',
        '- L379397–379418、470717–470739、440712–440736：ClubLobby、Lobby 的 k 來自本支第二讀（後者經 +788）；ItemShop 第二讀在 EBP−1Ch，呼叫前卻取畫面 +5092（`6D4A89/6D4B2C/6D4BAD`）。不可把三者都稱為第二讀。',
        '- `5575B0` 寫的是 `+28+k` 的 byte。`557340` L259317–259361 只見 k=0 清第一表 A、k=1 清 +12 的第二表 B，再經 `557FB0 → 46BCB0` 逐列插入。這個 k 不是 `5575C0/5575F0` 的先後選擇欄 `+32`。不假定先收到哪一批、管理器是否相同或當時是否已有表。',
        '- [讀點序號](inventory.md) 3…6 寫 EBP−DCh 起的 +12、8、16、24。第 5（從 0 算）及第 7 對應表中值、五碼；相對**線上列首**為 +8、+16+4j，相對**本機列首**為 +16、+28+4j，j=0…4。`46D01D/25` 複製 44 DWORD。Item `AF5B50` 的 54 B 列不在這三條存表路徑內。',
        '- `557630`：+32 等於 1 先 B 後 A，其餘先 A 後 B。先 `557E70` 計符合的列數，非零才 `557EF0` 取首列；兩者都把節點 +8 起 176 B 按值傳給 `556FF0`。L259155／`556FF9–55702E` 比 EBP+24h…34h 和 B8h 的查詢碼，任一相等即命中。`557839/557A82` 複製回 176 B；都不合則回 0。**沒有改尾 1 的步驟**。',
        '',
        f'`wear-tests.tsv` 共 {3 * len(tests)} 個代入。A 的「值:五碼」依次為 `1:2112991,12,13,14,15`、`4:21,22,2112991,2112991,25`、`0:31,32,33,34,35`；B 是 `12:41,42,43,44,2112991`、`16:51,52,53,54,55`。純數字示例，假設查詢期間表不變。2112991 在 A 計兩列，不是三次；先 A 得 1、先 B 得 12。35 有列且值為 0，2112992 則是未找到，兩者最後都可能把 0 放進外觀對。',
        '',
        '## 6011 交出去的並非兩個收到的 DWORD',
        '',
        '沿用 [char-copies.tsv 的序號](balances.md)。U=info+4056，13、14、18 分別在 63、67、79+步長×i。`Q` 是第一個 `557630`，`I` 是把 `(code, value)` 插入 U+28 的 `45C800`，`B` 是另讀 1 B。順序按 PE 位置，不代表每條路都走查詢；不列同一圈的其他用途。`value` 是把暫存列 +16 放到 code 旁邊的寫點。',
        *table('畫面', '次序', 'Q', 'value', 'I', 'type 來源', 'face 來源', '57B400', '90CC30'),
        *chain,
        '',
        '- `456301` 清查詢暫存 +16，另有成對局部清零；有些畫面會略過查詢。即使有 B，這裡也不是把它接在 code 後交給模型。Lobby L466589–466612 另有條件式附加，見 `70DD76`。`45CB00/45DEC0` 寫到節點 +8/+12。',
        '- `U+16` 沒畫箭頭表示第 13 讀先落棧，呼叫仍取 U，不用這個棧值替代。例 MyItemShop：`749ECC` → EBP−18h，`74A727` 卻取 U+16；`749EE7` → EBP−28h，`74A71C` 確實取這一欄。`57B400` L278825–278830 用第一值找一列 8 B 的配對，呼叫端取 +4 另作參數；此欄不是外觀對的 value。假設配對存在。',
        '- SkillShop `8594C5/859500` 同參數，接收物件分別來自 `11B1410` 和畫面 +688；MySkillShop `75DB28` 取畫面 +28592。不能把十個呼叫當十個獨立收包點。',
        '',
        '## 同函式的其他來源',
        '',
        f'`wear-calls.tsv` 以函式、檔名、函式名、追蹤行、旗標把 C 和 PE 交叉配對。{len(calls)} 支函式共 {sum(flags.values())} 處，flag=1 有 {flags[1]} 處，0 有 {flags[0]} 處。traceLine 是內嵌字串旁的數字，**不是**此版反編譯的 Cline。Expr 欄保留 C 表達式作定位，不用其推測型別換算偏移。',
        *table('函式', '呼叫點（flag）', '追蹤名', 'C 行'),
    ]
    for fn, group in calls.items():
        out.append(
            row(
                f'{fn:X}',
                '、'.join(f'{s.pc:X} ({s.flag})' for s in group),
                '、'.join(dict.fromkeys(s.caller for s in group)),
                ','.join(str(s.line) for s in group),
            )
        )
    out += [
        '',
        '直接 E8 及字面參數，不含另行建列或虛呼叫。表中的 Room、角色執行緒、VS 等並非全經 6011；也不能由持有列 N+68 或 UI 提示反推表內清單、刷新時機或伺服器裝備條件。',
    ]
    publish('wear-lists.md', out, check)
