"""Distinguish Lobby page numbers from list keys. Examples are local integers, never serialized."""

import re
from collections import defaultdict
from typing import NamedTuple

from client import instructions, publish, require, row, table
from creation_ui import csv, witnesses
from lobby_ui import calls
from ui_calls import literal_lookups
from wire import SEND, describe_write

ROOM = 0x713B10
PRACTICE = 0x713560
TEAM = 0x714170
ALT = 0x7146F0
# writer: primary ID, send site, local list providing keys, modes traced
QUERIES = {
    ROOM: (3001, 0x714126, 368, (1, 2, 3, 4, 9, 10, 11, 12)),
    PRACTICE: (3001, 0x713ACB, 392, (9, 10, 11, 12)),
    TEAM: (8001, 0x71469C, 380, (5, 6, 7, 8)),
    ALT: (8029, 0x71498F, 380, tuple(range(6))),
}
CALLERS = {
    0x6EE640: 'v41',
    0x6F37B0: 'v50',
    0x6F6950: '8281',
    0x6FA220: 'v12',
    0x6FA410: 'scroll',
    0x6FA610: 'v10',
    0x701D30: 'v13',
    0x7083E0: '3008',
    0x708AE0: '8006',
}
TABLES = {
    'lobby-callers': 'caller via callVA ClineCandidates function id mode page direction',
    'lobby-queries': 'function id sendVA list inputMode filter effective prefix flag current page direction first last source value final width',
    'lobby-query-sites': 'function id sendVA index copyVA stackSource usage',
}


class Query(NamedTuple):
    mode: int
    prefix: tuple[int, ...]
    source: str
    middle: int | None
    direction: int

    @property
    def width(self):
        return 4 * (len(self.prefix) + int(self.middle is not None) + 1)


def query(fn, mode, page, direction, *, current, keys, flag, filter4=False):
    """Case-local scalar projection, restricted to constants with traced assignments."""
    require(fn in QUERIES and mode in QUERIES[fn][3] and direction in (-1, 0, 1), 'Lobby query case')
    if fn == ALT:
        prefix = (mode, (1, 1, 0, 1, 2, 2)[mode])
        by_page = mode == 2
        exact = False
    else:
        if filter4 and mode in (1, 2, 5, 6, 9, 10):
            mode += 2
        selector = (mode - 1) % 4
        prefix = (selector,) if fn == TEAM else (int(mode >= 9), selector)
        by_page = selector == 0
        exact = bool(flag)
        if not flag and selector >= 2:
            return Query(mode, prefix, 'omit', None, direction or 1)
    if by_page:
        return Query(mode, prefix, 'page', page, direction or 1)
    if mode != current or not keys:
        return Query(mode, prefix, 'reset', 0, 1)
    if direction == 0:
        return Query(mode, prefix, 'sentinel', -1, 1) if exact else Query(mode, prefix, 'first', keys[0], 1)
    if direction > 0:
        return Query(mode, prefix, 'last' if exact else 'last+1', keys[-1] + int(not exact), 1)
    return Query(mode, prefix, 'first' if exact else 'first-1', keys[0] - int(not exact), -1)


def pushed(code, i):
    """Three immediate arguments, screen fields +/- 1, or the two scroll locals of 6FA410."""
    pc = code[i][0]
    _, op, obj = code[i - 1]
    j = i - 2
    require(op == 'mov' and obj.startswith('ecx, dword ptr [ebp - '), f'{pc:X} receiver')
    slot = obj.split(', ', 1)[1]
    args = []
    for _ in range(3):
        _, op, x = code[j]
        j -= 1
        require(op == 'push', f'{pc:X} push')
        if not x.startswith('e'):
            args.append(str(int(x, 0)))
            continue
        _, op, z = code[j]
        suffix = ''
        if op in ('add', 'sub'):
            require(z == f'{x}, 1', f'{pc:X} page delta')
            suffix = '+1' if op == 'add' else '-1'
            j -= 1
            _, op, z = code[j]
        j -= 1
        require(op == 'mov' and z.startswith(x + ', dword ptr '), f'{pc:X} argument {x}')
        src = z.split(', dword ptr ')[1]
        if src.startswith('[ebp'):
            require(slot == 'dword ptr [ebp - 0x18]' and not suffix, 'scroll locals')
            args.append({'[ebp - 4]': 'scroll', '[ebp - 0xc]': 'sign'}[src])
            continue
        match = re.fullmatch(r'\[(e.x) \+ (0x[\da-f]+)\]', src)
        require(match and code[j][1:] == ('mov', match[1] + ', ' + slot), f'{pc:X} screen field')
        args.append('L+' + str(int(match[2], 16)) + suffix)
        j -= 1
    return tuple(args)


def c_args(line):
    match = re.search(r'sub_(713560|713B10|714170|7146F0)\([^,]+, (.*)\);', line)
    if not match:
        return None
    fields = match[2].replace(' ', '')
    fields = re.sub(
        r'(?:\*\(\(_DWORD\*\)v63\+(\d+)\)|v\d+\[(\d+)\])', lambda m: f'L+{4 * int(m[1] or m[2])}', fields
    )
    fields = re.sub(r'\*\(_DWORD\*\)\(this\+(\d+)\)', r'L+\1', fields)
    fields = fields.replace('NumExternalThreads', 'scroll').replace('v3', 'sign')
    return int(match[1], 16), tuple(fields.split(','))


def call_sites(c):
    """Join by caller, callee and all three arguments. A shared C expression is not a unique PC."""
    refs = c.xrefs(set(QUERIES))
    sites = {p: f for f, pcs in refs.items() for p in pcs}
    require({c.fn_at(p) for p in sites} == set(CALLERS), 'list query callers')
    seen = set()
    for fn in CALLERS:
        source = defaultdict(list)
        used = set()
        for line in range(c.line[fn], c.stops[fn]):
            if item := c_args(c.lines[line]):
                source[item].append(line)
        code = c.asm(fn)
        for i, (pc, op, z) in enumerate(code):
            if pc not in sites:
                continue
            dest = sites[pc]
            seen.add(pc)
            require((op, z) == ('call', hex(dest)), f'{pc:X} call boundary')
            args = pushed(code, i)
            key = (dest, args)
            require(key in source, f'{pc:X}: no C match {args}')
            used.add(key)
            yield fn, pc, tuple(source[key]), dest, args
        require(used == set(source), f'{fn:X} unmatched query')
    require(seen == set(sites), 'unmatched PE query')


def callers(c, record):
    counts = {fn: [0] * 4 for fn in CALLERS}
    for fn, pc, lines, dest, args in call_sites(c):
        record(
            'lobby-callers', f'{fn:X}', CALLERS[fn], f'{pc:X}', csv(lines), f'{dest:X}', QUERIES[dest][0], *args
        )
        counts[fn][list(QUERIES).index(dest)] += 1
    lines = table('上游', '位置', *(f'{fn:X}' for fn in QUERIES))
    for fn, bins in counts.items():
        lines.append(row(f'{fn:X}', CALLERS[fn], *bins))
    return [
        '## 先問上游給什麼',
        '',
        f'共 {sum(map(sum, counts.values()))} 個直接呼叫點。`lobby-callers.tsv` 從 E8 交叉引用回到函式邊界，核對 this 和三個參數，再以「來源、目標、實參」找 C 行。數字為各組實體呼叫點數，不是次數或先後。',
        *lines,
        '',
        '`6F37B0` L453892 的 `a=1 或 3` 在 PE 分成 `6F3A16 / 6F3A4E`。v10 刷新的兩支反過來有兩個相同的引數式，ClineCandidates 保留兩行，不按反編譯排列硬配。`scroll / sign` 指 `6FA410` 取得的捲軸值與方向。',
    ]


def writers(c, record):
    calls(c, {0xC49590: (0x7135F0, 0x713BFB, 0x7141EC), 0x726AC0: (0x714321,)})
    instructions(
        c,
        {
            0xC4959A: 'mov eax, dword ptr [eax + 0xa4]',
            0x713B56: 'mov dword ptr [ebp - 0x2018], 1',
            0x713B7A: 'mov dword ptr [ebp - 0x2018], 0',
            0x713600: 'mov dword ptr [ebp + 8], 0xb',
            0x713616: 'mov dword ptr [ebp + 8], 0xc',
            0x713C0B: 'mov dword ptr [ebp + 8], 3',
            0x713C21: 'mov dword ptr [ebp + 8], 0xb',
            0x713C37: 'mov dword ptr [ebp + 8], 4',
            0x713C4D: 'mov dword ptr [ebp + 8], 0xc',
            0x7141FC: 'mov dword ptr [ebp + 8], 7',
            0x714212: 'mov dword ptr [ebp + 8], 8',
            0x713693: 'cmp dword ptr [0x11b6904], 0',
            0x713CCA: 'cmp dword ptr [0x11b6904], 0',
            0x714268: 'cmp dword ptr [0x11b6904], 0',
            0x7136F4: 'mov ecx, dword ptr [eax + 0x18c]',
            0x713713: 'mov dword ptr [ebp - 0x2028], 0xffffffff',
            0x71372E: 'mov eax, dword ptr [edx + 0x188]',
            0x71375B: 'mov edx, dword ptr [ecx + 0x40]',
            0x7139F2: 'add eax, 1',
            0x713A38: 'sub ecx, 1',
            0x713D37: 'mov ecx, dword ptr [eax + 0x174]',
            0x713D56: 'mov dword ptr [ebp - 0x2024], 0xffffffff',
            0x713D71: 'mov eax, dword ptr [edx + 0x170]',
            0x713D9E: 'mov edx, dword ptr [ecx + 0x40]',
            0x71404D: 'add eax, 1',
            0x714093: 'sub ecx, 1',
            0x7142C9: 'mov ecx, dword ptr [eax + 0x180]',
            0x7142E8: 'mov dword ptr [ebp - 0x2020], 0xffffffff',
            0x714303: 'mov eax, dword ptr [edx + 0x17c]',
            0x726ACF: 'mov eax, dword ptr [ecx + 4]',
            0x71432C: 'mov eax, dword ptr [edx + 8]',
            0x7145C3: 'add ecx, 1',
            0x714609: 'sub edx, 1',
            0x7147D1: 'cmp dword ptr [ebp + 8], 2',
            0x714806: 'mov edx, dword ptr [ecx + 0x28c]',
            0x71481B: 'mov ecx, dword ptr [eax + 0x180]',
            0x714840: 'mov eax, dword ptr [edx + 0x17c]',
            0x7148B6: 'add eax, 1',
            0x7148FC: 'sub ecx, 1',
        },
    )
    instructions(c, {pc: 'mov dword ptr [ebp + 0x10], 1' for pc in (0x713A81, 0x7140DC, 0x714652, 0x714945)})
    witnesses(
        c,
        {
            468677: '= 1',
            468689: '396',
            468717: '396',
            468760: '+ 1',
            468764: '- 1',
            468781: '= 1',
            468815: '= 1',
            468884: '372',
            468914: '372',
            468950: '372',
            469049: 'a3',
            469053: '384',
            469083: '384',
            469120: '384',
            469173: '= 1',
            469176: '= 0',
            469180: '= 2',
            469188: '= 1',
            469200: '96',
            469215: '+ 8',
            469228: '8029',
        },
    )
    lines = table('函式', 'ID', '送點', '可查的模式', '取鍵表', '讀節點+', '候選寬度')
    for fn, (op, pc, which, modes) in QUERIES.items():
        tx = describe_write(c, pc, SEND)
        expected = {3001: '4×3 / 4×4', 8001: '4,4 / 4×3', 8029: '4×4'}[op]
        require((tx.fn, tx.op, tx.alternatives) == (fn, op, expected), f'{fn:X} query paths')
        if fn != ALT:
            require('button_Filter_new' in {name for _, _, name in literal_lookups(c, fn)}, 'query filter')
        prefix = ['list', 'filter'] if op == 3001 else ['filter'] if op == 8001 else ['alt', 'filter']
        uses = (
            ['page', 'key']
            if fn == ALT
            else ['page+flag', 'key+flag', 'filtered+flag', 'page-flag', 'key-flag']
        )
        code = c.asm(fn)
        indices = [i for i, (at, o, z) in enumerate(code) if at < pc and (o, z) == ('call', '0xfe0cc4')]
        for j, (i, usage) in enumerate(zip(indices, [*prefix, *uses, 'direction'], strict=True)):
            (_, op_lea, source), (_, push, reg) = code[i - 4 : i - 2]
            require(
                op_lea == 'lea' and push == 'push' and source.startswith(reg + ', [ebp '),
                f'{code[i][0]:X} source',
            )
            offset = int(source.split()[-1][:-1], 0) * (-1 if ' - ' in source else 1)
            if usage.startswith('page'):
                require(offset == 12, 'page arg')
            if usage == 'direction':
                require(offset == 16, 'direction arg')
            record('lobby-query-sites', f'{fn:X}', op, f'{pc:X}', j, f'{code[i][0]:X}', offset, usage)
        lines.append(
            row(f'{fn:X}', op, f'{pc:X}', csv(modes), which, 8 if which == 380 else 64, tx.alternatives)
        )
    return [
        '## 同一個 3001，用哪張表取鍵',
        *lines,
        '',
        '沿用[送點表](primary-send.md)的寬度。`lobby-query-sites.tsv` 列分支合併前的實體讀源：stackSource 相對 EBP，+12 是傳入頁、+16 是方向。+flag／−flag 分別表示 `11B6904` 非零／零。這些點不能全加。',
        '',
        '- `713B10` 模式 1…4 首值 0，9…12 首值 1。`713560` 首值也是 1。**就算首值都是 1，前者用 L+368 / +372，後者用 L+392 / +396**。前者在待機房鍵、後者在切到練習或翻頁都可見。',
        '- 3001 接下來一欄及 8001 的首欄都取組內的 0…3。前三支另查 `button_Filter_new`，存在且 `C49590` 讀出 4 時會把每組前兩種模式加 2。這裡只驗條件分支，[靜態檔](lobby-panel.md)未見該鍵。',
        '- `7146F0` 的 8029 以前兩欄 `(a,對應值)` 起頭。a=0…5 時第二欄依序為 `1,1,0,1,2,2`。這裡不把其他層的同 ID 或 VSLobby 的 `A99430` 套入。',
    ]


def examples(record):
    lines = table('函式', '模式', '旗標', '方向入', '前段', '取自', '中間值', '方向出', 'B')
    for fn, (op, pc, which, modes) in QUERIES.items():
        for mode in modes:
            for flag in [0, 1] if fn != ALT else [None]:
                for d, current, keys, filter4 in [
                    (-1, mode, (21, 28), 0),
                    (0, mode, (21, 28), 0),
                    (1, mode, (21, 28), 0),
                    (-1, mode, (), 0),
                    (-1, -1, (21, 28), 0),
                    (1, mode, (21, 28), 4),
                ]:
                    if filter4 and (fn == ALT or mode not in (1, 2, 5, 6, 9, 10)):
                        continue
                    result = query(fn, mode, 3, d, current=current, keys=keys, flag=flag, filter4=filter4 == 4)
                    label = csv(result.prefix)
                    record(
                        'lobby-queries',
                        f'{fn:X}',
                        op,
                        f'{pc:X}',
                        which,
                        mode,
                        filter4,
                        result.mode,
                        label,
                        flag,
                        current,
                        3,
                        d,
                        keys[0] if keys else None,
                        keys[-1] if keys else None,
                        result.source,
                        result.middle,
                        result.direction,
                        result.width,
                    )
                    if (
                        not filter4
                        and keys
                        and mode == current
                        and (
                            (fn == ROOM and (mode == 2 or mode in (1, 3) and d == 1))
                            or (fn == TEAM and mode in (6, 7) and d == 0)
                            or (fn == ALT and mode in (2, 3) and d == 1)
                        )
                    ):
                        lines.append(
                            row(
                                f'{fn:X}',
                                mode,
                                flag if flag is not None else '–',
                                d,
                                label,
                                result.source,
                                result.middle if result.middle is not None else '無',
                                result.direction,
                                result.width,
                            )
                        )
    return [
        '## 同頁、同向，可能不傳頁碼',
        '',
        '取傳入頁 3，現有首尾鍵 21、28，模式相同，不改篩選。欄內數字是各函式分別取用的本機整數例。',
        *lines,
        '',
        '1. 模式 1、5、9 或 8029 的 a=2 用傳入頁。另三組的第 3、4 種模式（3/4、7/8、11/12），旗標零時 **整欄省略**，不是補 0。',
        '2. 其餘走取鍵路線。同模式且非空，旗標非零用上一筆方向取首鍵、下一筆方向取尾鍵、方向 0 取 −1。旗標零或 8029 則分別用首鍵−1、尾鍵+1、首鍵。**首尾是串列兩端，不是最小最大值。**',
        '3. 取鍵時換模式或空表則中間值為 0 且方向置 1。所有路最後都把方向 0 改 1。因此刷新不能只從最後一欄判定。`lobby-queries.tsv` 另試空表、換模式及條件式篩選。',
        '',
        '例只含已確認賦值的模式與 −1、0、1 三種方向。方向、寬度均不構成實際時序或伺服器的取頁規則。',
    ]


def report(c, sc, record, check):
    lines = [
        '# 大廳查詢｜有頁碼、用首尾或少一欄',
        '',
        '[頻道與大廳](../lobby.md) · [列表](lobby-lists.md) · [分頁](lobby-pages.md) · [按鈕](lobby-actions.md)',
        '',
    ]
    for section in (callers(c, record), writers(c, record), examples(record)):
        lines.extend([*section, ''])
    publish('lobby-queries.md', lines, check)
