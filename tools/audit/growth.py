"""Read the local stat initializer. Audit the Episode inputs, not a server progression table."""

import re
from collections import Counter
from typing import NamedTuple

from bonuses import popup_keys
from client import BASE, instructions, publish, require, row, table
from ui_calls import literal
from wire import integer

FN = 0x5F6E40
CAST = 'episode/episode.bml'
STAGES = 'episode/episode_stage.bml'
TABLES = {
    'growth-bases': 'position label start index tag base group divisors baseVA groupVA baseLine groupLine',
    'episode-stats': 'episode stage map i n castIndex name position level side slot first statsIfLocal',
}


class Base(NamedTuple):
    value: int
    group: int
    divisors: tuple[int, ...]


def divisor_rows(flat):
    require(len(flat) == 50, 'five rows of ten')
    for i in range(0, 50, 10):
        cells = flat[i : i + 10]
        n = cells.index(-1) if -1 in cells else 10
        require(n and min(cells[:n]) > 0 and all(x == -1 for x in cells[n:]), 'divisor/sentinel')
        yield tuple(cells[:n])


def first(position):
    require(position in range(7), 'uninitialized position arm')
    return 16 if position > 2 else 1


def increments(start, level, divisors):
    """A level contributes at most once. Break on the first divisor, even at common multiples."""
    return tuple(i for i in range(start, level + 1) if any(i % d == 0 for d in divisors))


def evaluate(bases, position, level):
    start = first(position)
    return tuple(
        b.value + (len(increments(start, level, b.divisors)) if i < 12 else 0)
        for i, b in enumerate(bases[position])
    )


def c_array(lines, start, name, n):
    """Unroll the C byte-fills rather than assuming the PE stores have the same grouping."""
    out = []
    line = start
    while len(out) < n:
        s = lines[line].strip()
        k = rf'{name}\[{len(out)}\]'
        if m := re.fullmatch(k + r' = (\d+);', s):
            out.append((int(m[1]), line))
        else:
            m = re.fullmatch(r'memset\(&' + k + r', 255, (\d+)\);', s)
            require(m and int(m[1]) > 0 and int(m[1]) % 4 == 0, f'L{line}: array {name}')
            out.extend([(-1, line)] * (int(m[1]) // 4))
        line += 1
    require(len(out) == n, f'L{start}: {name} overshoot')
    return out


def paired(code, disp, values):
    require(len(code) == len(values), 'initializer length')
    for i, ((pc, op, arg), (expected, line)) in enumerate(zip(code, values, strict=True)):
        dst, _, src = arg.partition(', ')
        require(op == 'mov' and dst == f'dword ptr [ebp - {disp - 4 * i:#x}]', f'{pc:X}: base')
        v = integer(src)
        require(v == expected & 0xFFFFFFFF, f'initializer {pc:X} vs L{line}')
        yield expected, pc, line


def initializer(c):
    code = c.asm(FN)
    at = {pc: i for i, (pc, _, _) in enumerate(code)}
    divs = list(paired(code[at[0x5F6E5A] : at[0x5F6FF4]], 0xD0, c_array(c.lines, 344117, 'v31', 50)))
    groups = list(divisor_rows([n for n, _, _ in divs]))
    # The seven blocks use different stack locals; the copy destination is always EBP-148h.
    labels = [c.u32(0x5F7CB4 + 4 * p) for p in range(7)] + [0x5F7B25]
    cases = [i for i in range(344145, 344391) if c.lines[i].strip().startswith('case ')]
    for p, line in enumerate(cases):
        require(c.lines[line].strip() == f'case {p}:', f'position {p}')
        block = code[at[labels[p]] : at[labels[p + 1]]]
        disp = 0x1B8 + p * 0x78
        cmp_args = [arg for _, op, arg in block if op == 'cmp']
        addrs = [
            int(m[1], 16) for _, op, arg in block if op == 'lea' and (m := re.search(r'\*8 - (0x\w+)\]', arg))
        ]
        require(
            cmp_args == [f'dword ptr [ebp - {disp + 4:#x}], 2', f'dword ptr [ebp - {disp + 8:#x}], 0xe']
            and addrs == [disp, 0x148],
            f'2 × 14 copy {p}',
        )
        arr = c_array(c.lines, line + 1, f'v{29 - 3 * p}', 28)
        cells = list(paired(block[:28], disp, arr))
        for i in range(14):
            (v, pc, vl), (g, pg, gl) = cells[2 * i : 2 * i + 2]
            require(1 <= g <= len(groups), 'position group')
            yield p, i, Base(v, g, groups[g - 1]), (f'{pc:X}', f'{pg:X}', vl, gl)
    require(len(cases) == 7, 'position arms')


def verify(c):
    require(c.xrefs({FN})[FN] == [0x7278D6, 0x727BBD, 0x931178], 'local growth callers')
    instructions(
        c,
        {
            0x5F6FFD: 'cmp dword ptr [ebp - 0x4ac], 6',
            0x5F7004: 'ja 0x5f7b25',
            0x5F7010: 'jmp dword ptr [ecx*4 + 0x5f7cb4]',
            0x5F7B25: 'mov dword ptr [ebp - 0xd4], 1',
            0x5F7B2F: 'cmp dword ptr [ebp + 8], 2',
            0x5F7B33: 'jle 0x5f7b3f',
            0x5F7B35: 'mov dword ptr [ebp - 0xd4], 0x10',
            0x5F7B62: 'cmp edx, dword ptr [ebp + 0xc]',
            0x5F7B65: 'jg 0x5f7c61',
            0x5F7B93: 'cmp dword ptr [ebp - 0x498], 0xb',
            0x5F7B9A: 'jle 0x5f7ba1',
            0x5F7B9C: 'jmp 0x5f7c5c',
            0x5F7BC3: 'cmp dword ptr [ebp - 0x4a0], 0xa',
            0x5F7BD2: 'mov eax, dword ptr [ebp + edx*8 - 0x144]',
            0x5F7BD9: 'sub eax, 1',
            0x5F7BDC: 'imul eax, eax, 0x28',
            0x5F7BDF: 'lea ecx, [ebp + eax - 0xd0]',
            0x5F7BEC: 'cmp dword ptr [ecx + edx*4], -1',
            0x5F7BF0: 'je 0x5f7c2b',
            0x5F7C19: 'idiv dword ptr [ecx + esi*4]',
            0x5F7C1C: 'test edx, edx',
            0x5F7C1E: 'jne 0x5f7c29',
            0x5F7C20: 'mov byte ptr [ebp - 0x499], 1',
            0x5F7C27: 'jmp 0x5f7c2f',
            0x5F7C38: 'je 0x5f7c57',
            0x5F7C47: 'add ecx, 1',
            0x5F7C50: 'mov dword ptr [ebp + edx*8 - 0x148], ecx',
            0x5F7C7C: 'cmp dword ptr [ebp - 0x4a4], 0xe',
            0x5F7C94: 'mov eax, dword ptr [ebp + eax*8 - 0x148]',
            0x5F7C9B: 'mov dword ptr [edx + ecx*4], eax',
            0x72754D: 'mov dword ptr [ebp - 0x1a0], eax',
            0x727586: 'mov dword ptr [ebp - 0x174], eax',
            0x7278BE: 'add edx, 0x28',
            0x7278D6: 'call 0x5f6e40',
            0x727BA5: 'add ecx, 0x34',
            0x727BBD: 'call 0x5f6e40',
            0x727BF9: 'call 0x5a7fd0',
            0x6F65A6: 'cmp ecx, 4',
            0x6F663D: 'push 0x38',
            0x6F6652: 'call 0x92ded0',
            0x92E10F: 'mov ecx, dword ptr [eax + 0x1bc]',
            0x92E122: 'je 0x92e143',
            0x92E34D: 'call 0x58e1d0',
            0x92E684: 'mov edx, dword ptr [ecx + 0x1b0]',
            0x92E726: 'mov edx, dword ptr [ecx + 0x1b4]',
            0x92EC53: 'call 0xfe0dc6',
            0x92EC5D: 'jne 0x92ec7c',
            0x92EC65: 'mov dword ptr [ebp - 0x4c0], ecx',
            0x92EC7A: 'jmp 0x92ec90',
            0x92EF6E: 'mov dword ptr [ebp - 0x1c0], eax',
            0x92F062: 'mov dword ptr [ebp - 0x1bc], eax',
            0x930F34: 'call 0x47f450',
            0x47F4B5: 'mov ecx, dword ptr [edx + 0x90]',
            0x930F5C: 'call 0x931840',
            0x931888: 'call 0x9318c0',
            0x93189C: 'cmp dword ptr [ebp - 4], 0x80004002',
            0x9318A3: 'je 0x9318ae',
            0x931915: 'push 0x107e07c',
            0x931925: 'call ecx',
            0x930F84: 'cmp dword ptr [ebp - 0x4d4], 0',
            0x930F93: 'je 0x93115d',
            0x9310FC: 'mov dword ptr [ebp + ecx*4 - 0x438], eax',
            0x93115B: 'jmp 0x93117d',
            0x93115D: 'lea edx, [ebp - 0x438]',
            0x931164: 'mov eax, dword ptr [ebp - 0x1c0]',
            0x93116B: 'mov ecx, dword ptr [ebp - 0x1bc]',
            0x931178: 'call 0x5f6e40',
            0x93118C: 'lea edx, [ebp - 0x46c]',
            0x9311B6: 'call 0x5a7fd0',
        },
    )
    for pc, line, key in (
        (0x72751A, 476934, 'Level'),
        (0x727553, 476940, 'Position'),
        (0x92E050, 708551, 'episode.bml'),
        (0x92E191, 708605, 'episode_stage.bml'),
        (0x92E235, 708574, 'episode_stage_wonder.bml'),
        (0x92E2D9, 708589, 'episode_stage_kbl.bml'),
        (0x92E495, 708650, './root/characterlist'),
        (0x92E56F, 708673, './root/stages'),
        (0x92E917, 708760, './name'),
        (0x92EAB7, 708800, './name'),
        (0x92EEB4, 708903, './level'),
        (0x92EFAE, 708928, './position'),
        (0x930EEA, 709694, './statlist'),
        (0x930FA2, 709712, './stat'),
    ):
        ((op, arg),) = ((op, a) for v, op, a in c.asm(c.fn_at(pc)) if v == pc)
        match = (
            c.pe.startswith((key + '\0').encode('utf-16le'), integer(arg) - BASE)
            if key.startswith('./')
            else literal(c, arg) == key
        )
        require(op == 'push' and match and f'"{key}"' in c.lines[line], f'L{line}: {key}')


def slots(i, n):
    require(n in (2, 4, 6) and 1 <= i <= n, 'Episode seat example')
    side = i > n // 2
    seat = i - n // 2 if side else i
    return int(side), seat + 5 * side, int(seat == 1)


def roster(cast, stages):
    index = {}
    for j, node in enumerate(cast):
        require(node.find('statlist') is None, 'statlist present: revisit the COM branch')
        key = node.findtext('name')
        require(key and key not in index, 'Episode name tie')
        index[key] = j, int(node.findtext('position'))
    for ep, chapter in enumerate(stages):
        for st, stage in enumerate(chapter):
            players = stage.findall('character')
            for i, node in enumerate(players, 1):
                key = node.findtext('name')
                require(key in index, f'no characterlist match for {key}')
                j, p = index[key]
                yield (
                    ep,
                    st,
                    int(stage.findtext('map')),
                    i,
                    len(players),
                    j,
                    key,
                    p,
                    int(node.findtext('level')),
                )


def episode_rows(sc, bases, record):
    require(
        all('episode/episode_stage_' + x + '.bml' not in sc.digests for x in ('wonder', 'kbl')),
        'extra Episode stages',
    )
    cast = sc.game_config[CAST].find('characterlist')
    stages = sc.game_config[STAGES].find('stages')
    rows = list(roster(cast, stages))
    require((len(cast), len(stages), sum(map(len, stages)), len(rows)) == (85, 9, 43, 166), 'Episode DOM')
    seen = set()
    used = set()
    counts = Counter()
    out = []
    for r in rows:
        ep, st, _, i, n, j, name, p, level = r
        stats = evaluate(bases, p, level)
        record('episode-stats', *r, *slots(i, n), ','.join(map(str, stats)))
        counts[p] += 1
        used.add(j)
        seen.add((p, level))
        if (ep, st, name) in (
            (0, 0, 'ALICE'),
            (0, 5, 'ALICE'),
            (7, 0, 'MIKA_PF'),
            (7, 3, 'MIKA_PF'),
            (8, 3, 'SIEG_SG'),
        ):
            out.append(row(f'{ep}/{st}', i, j, name, p, level, ' '.join(map(str, stats))))
    require((len(seen), len(used), len(out)) == (41, 54, 5), 'Episode projection')
    return counts, out


def report(c, sc, tags, record, check):
    verify(c)
    labels = {}
    for p, _, key in popup_keys(c, 2):
        ((_, fmt),) = sc.strings[key]
        labels[p] = fmt.split('/')[0].rstrip()
    bases = [[] for _ in range(7)]
    for p, i, b, sites in initializer(c):
        bases[p].append(b)
        record(
            'growth-bases',
            p,
            labels[p],
            first(p),
            i,
            tags[i][0],
            b.value,
            b.group,
            ','.join(map(str, b.divisors)),
            *sites,
        )
    counts, examples = episode_rows(sc, bases, record)
    out = [
        '# 位置與等級 → 14 欄：只在本機初始化分支代入',
        '',
        '[判讀](../economy.md) · [欄序](abilities.md) · [教學與比賽](npc.md) · [位置文字](bonuses.md)',
        '',
        '`5F6E40` L344117–344420。`5F7010` 用 `5F7CB4` 七個位址分流，逐支將 14 對數字複製到 EBP−148h。對讀 196 個起值／組號與 50 個除數表格位（C 的 `memset` 按 4 B 展開為 −1）。`growth-bases.tsv` 保存每對的兩個指令位址與兩個行號。',
        '',
        '格內為 **起值:組號**。位置名借 [SkillPopup 的 Kind 2/3](bonuses.md) 同號文字，函式本身只收數字。',
    ] + table('位置', '起算', '出場列', *(t for t, _, _ in tags))
    for p, bs in enumerate(bases):
        out.append(row(f'{p} {labels[p]}', first(p), counts[p], *(f'{b.value}:{b.group}' for b in bs)))
    out += [
        '',
        '## 哪些等級加一',
        '',
        'L344393–344418、`5F7B25…5F7C9B`。逐級直到指定等級（含）。每欄查自己的組，命中任一整除就跳出內圈，每級至多加 1。`5F7B93` 在索引 >11 時提前跳走；輸出迴圈仍複製 14 格。位置超過 6 的跳轉越過填表，未給預設模板，工具不代算。',
    ] + table('組', '除數（遇 −1 或滿十個停止）', '1…15 加值的級', '16…31 加值的級')
    groups = {b.group: b.divisors for bs in bases for b in bs}
    for g, ds in sorted(groups.items()):
        out.append(
            row(g, *('、'.join(map(str, v)) for v in (ds, increments(1, 15, ds), increments(16, 31, ds))))
        )
    out += (
        [
            '',
            '## 三處 E8 的限制',
            '',
            '- `7278D6 / 727BBD`：Login `LoadLogicTestMode` 的 `TestCharData.xml` 字串，L476934–476944 取 Level、Position，L476988–477007、477066 分別給 `info+4056+40` 和測試名單 `+52`。有引文不表示模式啟用。',
            '- `931178`：Lobby `6F6450` 的 4 分支到 UI 56 `92DED0`。`episode/episode.bml` 配 `+444=0` 的 `episode_stage.bml`；另兩支叫用的 `_wonder / _kbl` 未在該包找到。`+432/+436` 選章、關；L708753–708873 按 `name` 精確比較，取首筆。角色表給位置，關卡給等級。',
            '- **不是單純查有無 XML 節點。** L709694–709755 對角色查 `./statlist`，`930F34 → 47F450` 走虛表 +144，接 `931840 → 9318C0` 查介面（`931915` 推 `107E07C`，`93189C` 特判 `80004002`）。`930F93` 按所得指標為空才去算；非空另讀 `./stat` 逐欄寫，沒有因零筆就回來補算。兩臂寫 EBP−438h，`93118C / 9311B6` 以 EBP−46Ch 交 `5A7FD0`，相差 52 B。',
            '',
            '**代入，不是實測名單**：9 章 43 關共 166 次出場，精確命中 85 筆定義中的 54 筆，41 組位置／等級。定義均無 `statlist`。`episode-stats.tsv` 對每列列出「若走本機計算」的 14 值；章、關、定義序從 0 起，i 從 1 起，side、slot、first 是 L708756、708889–708899 的候選。`SIEG_SG` 不按字尾改位置。',
        ]
        + table('章/關', 'i', '定義序', 'name', '位置', '等級', '若本機計算：上表欄序')
        + examples
    )
    publish('growth.md', out, check)
