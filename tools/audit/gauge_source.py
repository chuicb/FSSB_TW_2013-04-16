"""Recover the 45 initializers and every direct 438E30 immediate. Do not zip PE and C in text order."""

import re
from collections import Counter, defaultdict
from typing import NamedTuple

from client import instructions, require, row, table
from creation_ui import csv, witnesses
from gauge_probe import document
from passing_probe import hx
from room_probe import at

TABLES = {
    'gauge-values': 'index base loadIndex store Cline uses fns cue',
    'gauge-uses': 'index fn call push getter Cline base cue',
    'gauge-readers': 'fn startLine gets Cgets add lookup getterCalls addCalls lookupCalls',
}
# Short search aids, NOT a classification of a whole play. In particular 9, 23, 40 have multiple contexts.
CUES = (
    '到期相等、2 分',
    '到期相等、3 分',
    '到期不等、本人',
    'Block 套用，a5 正、a2 列本機',
    '相等短窗，投者與前鍵都本機',
    '傳者，N=0',
    '傳者，N<0',
    '組 24 套用，本人',
    '相等、B1350、前鍵本機',
    '異隊前鍵，B1350 或搶板 B1348',
    '傳者，N>5',
    '長傳，N=1、K=1 分支',
    '組 27 過鍵 11 與方向門',
    '26:13…16 的 a8 鍵',
    '本人組 25，撞 4:9/2/1',
    '本人組 25，撞 4:10/7/34',
    '抄截 a5=1，a4 列本機',
    '抄截 a5=2…7，a4 列本機',
    '對方組 53，本人、a4=1/9',
    '對方組 53，本人、a4=7/34',
    '6606，本機 C1444≠3',
    'a2 組 29 本機，撞 4:10/7/34',
    'a2 組 29 本機，撞 4:9/2/1',
    '五個選動作函式中另問本人',
    '抄截 a5=1，施方本機',
    '抄截 a5=2…7，施方本機',
    '目標鍵，N=0',
    '目標鍵，N<0',
    'Block 套用，a5 正、施方本機',
    'Block 套用，a5 非正、C1393',
    'a2 組 53 本機，a4=9',
    'a2 組 53 本機，a4=7',
    'a2 組 53 本機，a4=3/1/39/34',
    *(f'6603 異隊，兩欄和 {n}' for n in range(2, 7)),
    '拾球本人，a3 非 4…6',
    '拾球本人，a3=4…6',
    '拾球、搶板、補投各有一處',
    '搶板，B1340 且另量距 <2',
    'TipOut，a4 非零、本人',
    'a2 組 30 本機，撞 4:37',
    '本人撞對方組 30，4:37',
)


class Entry(NamedTuple):
    base: int
    index_va: int
    store: int
    line: int


def decode(stores, lines):
    """Each is a fixed 5-instruction block. Slot zero clears the index with xor, not mov."""
    require(len(stores) == 45 * 5 and len(lines) == 45, '45 assignments')
    result = []
    for i, (n, line) in enumerate(lines):
        block = stores[5 * i : 5 * i + 5]
        index, shift, obj, base, store = block
        require(
            index[1:] == (('mov', f'eax, {i:#x}' if i >= 10 else f'eax, {i}') if i else ('xor', 'eax, eax')),
            'literal table index',
        )
        require(
            shift[1:] == ('shl', 'eax, 2')
            and obj[1:] == ('mov', 'ecx, dword ptr [ebp - 4]')
            and base[1:] == ('mov', 'edx, dword ptr [ecx + 8]'),
            'A8[index]',
        )
        m = re.fullmatch(r'dword ptr \[eax \+ edx\], (\w+)', store[2])
        require(store[1] == 'mov' and m, 'one immediate write')
        value = int(m[1], 0)
        lhs = f'(*(this + 2))[{i}]' if i else '**(this + 2)'
        require(line.strip() == f'{lhs} = {value};', f'L{n}: C initializer')
        result.append(Entry(value, index[0], store[0], n))
    return tuple(result)


def values(c):
    assignments = [(i, t) for i, t in enumerate(c.body(0x4388A0), c.line[0x4388A0]) if 'this + 2' in t]
    stores = [ins for ins in c.asm(0x4388A0) if 0x4388A7 <= ins[0] < 0x438C55]
    return decode(stores, assignments)


def waypoints(c):
    hits = c.xrefs({0x549CA0, 0x438E30, 0x438F80})
    found = defaultdict(lambda: defaultdict(list))
    for target, count in ((0x549CA0, 197), (0x438E30, 64), (0x438F80, 15)):
        require(len(hits[target]) == count, f'{target:X} direct calls')
        for pc in hits[target]:
            found[c.fn_at(pc)][target].append(pc)
    require(len(found) == 50, 'getter functions')
    for fn, by_target in sorted(found.items()):
        instructions(c, {pc: f'call {target:#x}' for target, group in by_target.items() for pc in group})
        get, add, lookup = (tuple(by_target[t]) for t in (0x549CA0, 0x438E30, 0x438F80))
        for pc in (*add, *lookup):
            code, i = at(c, pc)
            require(pc - 7 in get and code[i - 1][1:] == ('mov', 'ecx, eax'), 'call on A')
        count = sum(t.count('sub_549CA0()') for t in c.body(fn))
        require(count == len(get) - int(fn == 0xA0C6D0), 'getter vs C; two tails in the PE')
        yield fn, count, get, add, lookup


def pair(c, fn, calls):
    """C named temporaries are resolved only at the single reviewed site L208303."""
    lines = defaultdict(list)
    for n, s in enumerate(c.body(fn), c.line[fn]):
        if 'sub_438E30(' in s:
            m = re.search(r'sub_438E30\(v\d+, (\w+)\)', s)
            require(m, 'C 438E30 signature')
            value = m[1]
            if n == 208303:
                require(value == 'v40' and c.lines[n - 2].strip() == 'v40 = 8;', 'index eight')
                value = '8'
            lines[int(value)].append(n)
    # Same function + same immediate: only repeated 23s need an ordinal within that group.
    for pc in calls:
        code, j = at(c, pc)
        push, op, arg = code[j - 3]
        require(op == 'push' and 0 <= int(arg, 0) < len(CUES), 'literal 438E30 arg')
        i = int(arg, 0)
        require(lines[i] and (i == 23 or len(lines[i]) == 1), 'C site by index')
        yield i, fn, pc, push, code[j - 2][0], lines[i].pop(0)
    require(not any(lines.values()), 'unpaired sites')


def report(c, record, check):
    witnesses(
        c,
        {
            130052: 'return 176;',
            130125: '4 * a2',
            176747: '375) != 27',
            181149: 'v125 == 1',
            193285: 'v260 == 24',
            206931: '+ 1350)',
            225400: '+ 1348)',
            225446: 'v19 < 2.0',
            226265: 'a4 != 0',
            232635: 'a2 == 26',
            831615: 'v21 != 3',
        },
    )
    data = values(c)
    book = tuple(v.base for v in data)
    require(len(CUES) == len(data) and set(book) == {4, 8, 14, 18, 22}, 'base amounts')
    uses = []
    paths = table('函式', '取 A', '438E30', '438F80', '索引，照 VA')
    for fn, count, get, add, lookup in waypoints(c):
        matched = list(pair(c, fn, add))
        uses.extend(matched)
        record(
            'gauge-readers',
            hx(fn),
            c.line[fn],
            len(get),
            count,
            len(add),
            len(lookup),
            *(csv(hx(pc) for pc in group) for group in (get, add, lookup)),
        )
        if add or lookup:
            paths.append(row(hx(fn), len(get), len(add), len(lookup), csv(r[0] for r in matched) or '—'))
    require(
        Counter(r[0] for r in uses) == Counter(range(45)) + Counter({9: 1, 23: 16, 40: 2}),
        '45 distinct; three repeated',
    )
    by_index = defaultdict(list)
    for i, fn, pc, push, get, line in sorted(uses):
        record('gauge-uses', i, hx(fn), hx(pc), hx(push), hx(get), line, book[i], CUES[i])
        by_index[i].append(hx(fn))
    grid = table('索引', '基值', '寫入', '呼點數', '函式', '查找線索，不列全部門')
    for i, v in enumerate(data):
        fns = csv(sorted(set(by_index[i])))
        count = len(by_index[i])
        record('gauge-values', i, v.base, hx(v.index_va), hx(v.store), v.line, count, fns, CUES[i])
        grid.append(row(i, v.base, hx(v.store), count, fns, CUES[i]))
    document(
        'source',
        '45 格怎麼填，64 次直接呼叫各讀哪一格',
        [
            [
                '## 從兩端重建同一張表',
                '',
                '`4388A0` L130007–130051。PE 從 `4388A7` 開始，45 組各五條：設索引、左移二、取物件、取 +8、以索引偏移寫 DWORD。逐項核 C 左值和右值。C 結尾的 `return 176` 是末項位移，不是格數，也不是基值總和。',
                '',
                '另一端在 .text 重數 `438E30` 的 E8，從各函式邊界核解碼。每處都是 `push 索引 → 549CA0 → mov ecx,eax → 438E30`。逐函式按索引配 C：**不按行號和指令一起排序**。例如到期的不等臂，C 先寫，PE 後放。單一函式重複 23 時只給同值組內順序，不把順序當作分支身份。',
                '',
                '以下索引從 0 起，`N` 是 `5137E0` 的 a5；「本人」為 `5813C0`，「鍵」與「列」分別看 `581290`、`581170`，F=0、正常名單才簡化成本機。`a…` 按各函式 C 原型。',
                *grid,
            ],
            [
                '## 讀表與查作用分開算',
                *paths,
                '',
                '21 個函式有 64 個直接加值點。9 兩處、23 十七處、40 三處，其他每格各一處。這不是發生次數。`438F80` 的 15 處讀的是 [A+24 按鍵查作用](gauge-relay.md)，不是索引表。',
                '',
                '`gauge-readers` 另列全部 50 個有 `549CA0` 直接呼點的函式，**197** 處。`A0C6D0` PE 有 5 處而 C 只有 4 處：`A0CA65` 與 `A0CA75` 兩個置零尾端，C 合成 L814054。此口徑不含可能的虛呼或經指標間接讀寫。',
                '',
                '見[分人加值](gauge-events.md)、[累計公式](gauge-meter.md)、[開局](gauge-start.md)。',
            ],
        ],
        check,
    )
    return book
