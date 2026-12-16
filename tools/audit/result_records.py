"""Trace Result's six per-player words: text groups, the reordered personal strip and rank tiles."""

import re
from collections import defaultdict

from client import instructions, require, row, single, table
from clocks import number
from ui_calls import literal
from wire import integer

TABLES = {
    'result-stats': 'function Cline call readPC source sourceOffset indexEBP loadPC word arg writePC resultOffset',
}
# Indices relative to the name in the *in-memory* row. Not a packet layout.
SOURCES = {352: '主', 652: '客'}
ORDER = (3, 2, 5, 4, 1, 6)
DEST = (1600, 1604, 1608, 1612, 1596, 1720)
# Only these four calls are in the two cursor walks. Index of their 15-byte name in result-copies.
DIRECT = {0x7FE644: 6, 0x7FFA67: 6, 0x7FFE19: 16, 0x800401: 28}
RECORD = 0x7FBAD0
TEAM = 0x7F5910
UPDATE = 0x7F9A60


def c_word(line):
    """Hex-Rays shows either a short at a byte offset, or half of an indexed DWORD."""
    m = re.match(r'\*\(__int16 \*\)\(this \+ 60 \* \w+ \+ (\d+)\)', line)
    if m:
        return int(m[1])
    m = re.match(r'S(HI|LO)WORD\(v\d+\[15 \* \w+ \+ (\d+)\]\)', line)
    require(m, f'Result stat expression: {line}')
    return 4 * int(m[2]) + 2 * (m[1] == 'HI')


def pushed(code, i):
    """Require all six sign-extending loads to use the same base object, row index and stride."""
    call = code[i][0]
    require(
        i >= 31 and code[i - 1][1] == 'mov' and code[i - 1][2].startswith('ecx, dword ptr [ebp - '),
        f'record receiver {call:X}',
    )
    base = code[i - 1][2].split(', ')[1]
    index = None
    fields = []
    for j in range(6):
        a = i - 6 - j * 5
        pick, scale, obj, read, push = code[a : a + 5]
        m = re.fullmatch(r'(e\w+), dword ptr \[ebp - (0x\w+|\d+)\]', pick[2])
        require(m and pick[1] == 'mov', f'row index {call:X}')
        if index is None:
            index = -int(m[2], 0)
        key = m[1]
        register, obj_slot = obj[2].split(', ')
        require(
            scale[1:] == ('imul', f'{key}, {key}, 0x3c')
            and index == -int(m[2], 0)
            and obj[1] == 'mov'
            and obj_slot == base
            and register != key,
            f'row stride {call:X}',
        )
        value, addr = read[2].split(', ')
        match = re.fullmatch(rf'word ptr \[{register} \+ {key} \+ (0x\w+)\]', addr)
        require(match and read[1] == 'movsx' and push[1:] == ('push', value), f'word push {call:X}')
        fields.append((read[0], int(match[1], 0)))
    return index, fields


def stores(c):
    code = c.asm(RECORD)
    sites = []
    for i, (pc, op, s) in enumerate(code):
        m = re.fullmatch(r'dword ptr \[(\w+) \+ (0x\w+)\], (\w+)', s)
        if op != 'mov' or not m:
            continue
        arg = 8 + 4 * len(sites)
        require(
            code[i - 1][1:] == ('mov', f'{m[3]}, dword ptr [ebp + {arg if arg == 8 else hex(arg)}]')
            and code[i - 2][1:] == ('mov', f'{m[1]}, dword ptr [ebp - 4]'),
            f'stat store {pc:X}',
        )
        sites.append((pc, int(m[2], 0)))
    require(tuple(s for _, s in sites) == DEST, 'Result personal offsets')
    return sites


def sources(c, layouts, record):
    writes = stores(c)
    lines = table('函式', '呼叫與 C 行', '取數區', '首詞位移', '六詞的來源')
    refs = defaultdict(list)
    for pc in c.xrefs({RECORD})[RECORD]:
        refs[c.fn_at(pc)].append(pc)
    require(sum(map(len, refs.values())) == 9 and not c.xrefs({0x7FCEF0, 0x7FDA80}), 'Result record references')
    seen = set()
    for fn, sites in refs.items():
        code = c.asm(fn)
        pos = {pc: i for i, (pc, op, s) in enumerate(code) if (op, s) == ('call', hex(RECORD))}
        clines = [i for i in range(c.line[fn], c.stops[fn]) if c.lines[i].strip() == 'sub_7FBAD0(']
        for line, pc in zip(clines, sites, strict=True):
            idx, fields = pushed(code, pos[pc])
            base = min(s for _, s in fields) - 42
            require(base in SOURCES, f'unknown row {pc:X}')
            for j, ((load, off), (store, dst), k) in enumerate(zip(fields, writes, ORDER, strict=True)):
                require(
                    off == c_word(c.lines[line + 2 + j].strip()) == base + 40 + 2 * k,
                    f'personal order {pc:X}',
                )
                read = ''
                if pc in DIRECT:
                    src = layouts[fn][0][DIRECT[pc] + k]
                    require(src[2:] == (2, 'Result', off, 60), f'word origin {pc:X}/{k}')
                    read = f'{src.pc:X}'
                record(
                    'result-stats',
                    f'{fn:X}',
                    line,
                    f'{pc:X}',
                    read,
                    SOURCES[base],
                    off,
                    idx,
                    f'{load:X}',
                    k,
                    j + 1,
                    f'{store:X}',
                    dst,
                )
            seen.add(pc)
            note = {
                0x7FFA67: 'T=1 主方、比名',
                0x7FFE19: 'T=1 客方、比名',
                0x800401: 'T≠1、命令 1 主方',
                0x7FE644: '原命令 9 主方',
                0x7FE06A: '比客名卻取主方列',
            }.get(pc, '顯示時比名' if fn == TEAM else '未定位直接上游')
            lines.append(row(f'{fn:X}', f'{pc:X} / L{line}', SOURCES[base], base + 42, note))
    require(seen.issuperset(DIRECT), 'direct personal copies')
    instructions(
        c,
        {
            0x7FE5B6: 'cmp dword ptr [ebp + 8], 1',
            0x800373: 'cmp dword ptr [ebp + 8], 1',
            0x7FF9B0: 'call 0xfe0dc6',
            0x7FF9D6: 'cmp dword ptr [0x11b6890], 0',
            0x7FFD88: 'cmp dword ptr [0x11b6890], 0',
            0x7F643B: 'add eax, 0xfd9',
            0x7F645E: 'cmp dword ptr [ebp - 0xa4], 5',
            0x7F64DD: 'lea ecx, [eax + edx + 0x160]',
            0x7F64E9: 'call 0xfe0dc6',
            0x7F68CC: 'lea ecx, [eax + edx + 0x28c]',
            0x7F68D8: 'call 0xfe0dc6',
            0x7FDFC3: 'mov edx, dword ptr [ebp - 0x24]',
            0x7FDFCC: 'lea ecx, [eax + edx + 0x28c]',
            0x7FDFD8: 'call 0xfe0dc6',
            0x7FDFE2: 'jne 0x7fe06f',
            0x7FE004: 'movsx ecx, word ptr [eax + edx + 0x194]',
        },
    )
    return lines


def rank_tile(value, ranks, matched):
    """804E80 plus the adjacent branches in 7F5910. Each input row includes the value under test."""
    require(len(ranks) == 10 and value in ranks, 'rank rows')
    best = min([6] + [r for r in ranks if r != -1])
    add = 14 if value != -1 and value <= best else 7 if matched else 0
    return value + 1 + add


def team_text(c, sc):
    code = c.asm(TEAM)
    for low, high, base in ((0x7F7256, 0x7F738D, 352), (0x7F7533, 0x7F766A, 652)):
        hits = [i for i, (pc, op, s) in enumerate(code) if low <= pc < high and (op, s) == ('call', '0x7f58d0')]
        require(len(hits) == 5, 'five numeric record columns')
        for j, i in enumerate(hits):
            off = base + 42 + 2 * j
            target = i + 6 + int(j != 0)
            require(
                code[i - 5][1] == 'movzx'
                and code[i - 5][2].endswith(f' + {off:#x}]')
                and code[i + 3][1] == 'imul'
                and code[i + 3][2].endswith(', 6')
                and (not j or (code[i + 4][1] == 'add' and code[i + 4][2].endswith(f', {j}')))
                and code[target][1:] == ('call', '0xc41f80'),
                f'team record {off}',
            )
    instructions(
        c,
        {
            0x7F58DD: 'cmp eax, -1',
            0x7F58E2: 'mov eax, 0x111c4bc',
            0x7F58F2: 'push 0xa',
            0x7F7393: 'movsx edx, word ptr [ecx + 0x4ea]',
            0x7F739C: 'je 0x7f73ba',
            0x7F739E: 'push 0x111c4bc',
            0x7F73D8: 'call 0x7f56c0',
            0x7F7670: 'movsx ecx, word ptr [eax + 0x4ea]',
            0x7F7679: 'je 0x7f7697',
            0x7F767B: 'push 0x111c4bc',
            0x7F76B5: 'call 0x7f56c0',
            0x7F56D5: 'movsx ecx, word ptr [eax + 0x4ea]',
            0x7F56DE: 'jne 0x7f56ea',
            0x7F56E0: 'mov eax, 0x1091d74',
            0x7F5716: 'jmp dword ptr [ecx*4 + 0x7f58ac]',
            0x7F7454: 'call 0x804e80',
            0x7F7466: 'add eax, 0xe',
            0x7F7501: 'add edx, 7',
            0x7F7731: 'call 0x804e80',
            0x7F7743: 'add edx, 0xe',
            0x7F77DE: 'add ecx, 7',
            0x804E91: 'cmp eax, -1',
            0x804E9D: 'mov dword ptr [ebp - 0xc], 6',
            0x804EBD: 'cmp dword ptr [ebp - 0x10], 5',
            0x804ECC: 'movsx ecx, word ptr [eax + edx + 0x194]',
            0x804EF3: 'jg 0x804efb',
            0x804F04: 'movsx eax, word ptr [edx + ecx + 0x2c0]',
            0x804F2B: 'jg 0x804f33',
            0x804F3F: 'jg 0x804f45',
        },
    )
    require(
        c.xrefs({0x7F56C0})[0x7F56C0] == [0x7F73D8, 0x7F76B5]
        and literal(c, '0x1091d74') == '--'
        and literal(c, '0x111c4bc') == '',
        'sixth text column',
    )
    pushes = {pc: literal(c, s) for pc, op, s in c.asm(0x7F56C0) if op == 'push'}
    grades = []
    for j in range(7):
        key = pushes[c.u32(0x7F58AC + 4 * (j + 1)) + 8]
        require(key == f'T_INFO_DATA_{362 + j}', 'rank label')
        ((line, grade),) = sc.strings[key]
        require(line == 576 + j, 'rank text line')
        grades.append(grade)
    return '、'.join(grades)


def personal_args(code, i):
    """Immediate −1 or the object offset pushed by the two reviewed callers of 7FBBC0."""
    args = []
    for j in range(i - 1, max(-1, i - 19), -1):
        _, op, s = code[j]
        if op == 'call' or op.startswith('j'):
            break
        if op != 'push':
            continue
        if s == '-1':
            args.append(-1)
        else:
            m = re.fullmatch(rf'{s}, dword ptr \[(e\w+) \+ (0x\w+)\]', code[j - 1][2])
            require(
                m and code[j - 1][1] == 'mov' and code[j - 2][1:] == ('mov', f'{m[1]}, dword ptr [ebp - 0x9c]'),
                'personal load',
            )
            args.append(int(m[2], 0))
        if len(args) == 5:
            return tuple(args)
    raise ValueError('short personal argument list')


def record_digits(args, stored):
    """7FBBC0 for −1 or two-digit examples. None means no write, not zero or a texture."""
    require(len(args) == 5 and all(-1 <= v <= 99 for v in args) and 0 <= stored <= 99, 'record digit example')
    result = []
    for j, value in enumerate((*args[1:], args[0])):
        if value == -1:
            result.extend([0, 0])
            continue
        tens = stored if j == 3 else value
        result.extend([tens // 10 + 1 if value >= 10 else None, value % 10 + 1])
    return tuple(result)


def reveal(c):
    require(c.u32(c.vt['CInterfaceLayer_Result'] + 200) == UPDATE, 'Result v50')
    code = c.asm(UPDATE)
    gates = [i for i, (pc, op, _) in enumerate(code) if 0x7F9D1F <= pc <= 0x7F9E77 and op == 'fcomp']
    times = (0.30, 0.45, 0.60, 0.75, 0.90, 1.05)
    for i, t in zip(gates, times, strict=True):
        m = re.fullmatch(r'qword ptr \[(0x\w+)\]', code[i][2])
        require(
            m
            and number(c, int(m[1], 0)) == single(t)
            and code[i - 1][2].endswith(' + 0x718]')
            and code[i + 1][1:] == ('fnstsw', 'ax')
            and code[i + 2][1:] == ('test', 'ah, 5')
            and code[i + 3][1] == 'jp',
            'Result display threshold',
        )
    args = [
        (pc, personal_args(code, i)) for i, (pc, op, s) in enumerate(code) if (op, s) == ('call', '0x7fbbc0')
    ]
    require(len(args) == 7 and args[4][1] == args[5][1] == args[6][1], 'Result full row')
    lines = table('一般更新累加量（約）', '呼叫', '傳入位移（— 傳 −1）', '本次多顯示的詞', '圖集群組格')
    for n, ((pc, values), lo, hi) in enumerate(zip(args[:5], times[:-1], times[1:], strict=True), 1):
        expect = tuple(v if j < n else -1 for j, v in enumerate(DEST[:5]))
        require(
            values == expect[-1:] + expect[:-1] and code[gates[n]][0] < pc < int(code[gates[n] + 3][2], 0),
            'Result stripe',
        )
        lines.append(
            row(
                f'{lo:.2f} 至 <{hi:.2f}',
                f'{pc:X}',
                ', '.join('—' if v == -1 else str(v) for v in values),
                ORDER[n - 1],
                f'{2 * n - 2}、{2 * n - 1}',
            )
        )
    begin = c.asm(0x7F1EB0)
    require(
        [personal_args(begin, i) for i, (_, op, s) in enumerate(begin) if (op, s) == ('call', '0x7fbbc0')]
        == [(-1,) * 5] * 2,
        'initial row',
    )
    strip = c.asm(0x7FBBC0)
    cells = [
        integer(strip[i - 2][2])
        for i, (_, op, s) in enumerate(strip)
        if (op, s) == ('call', '0xc415f0') and strip[i - 2][1] == 'push'
    ]
    require(
        cells == [v for k in range(0, 10, 2) for v in (k, k + 1, k, k + 1)]
        and sum((op, s) == ('idiv', 'ecx') for _, op, s in strip) == 15,
        'personal pairs',
    )
    instructions(
        c,
        {
            0x7F9D2A: 'jp 0x7f9d31',
            0x7F9D2C: 'jmp 0x7fa6a2',
            0x7F9F8A: 'movzx eax, byte ptr [edx + 0x620]',
            0x7F9FA8: 'call 0x7fce40',
            0x7F26D6: 'call 0x7fce40',
            0x7F338A: 'call 0x7fce40',
            0x7FBD1C: 'mov eax, dword ptr [ebp + 0x18]',
            0x7FBD29: 'je 0x7fbd4a',
            0x7FBD2E: 'mov eax, dword ptr [edx + 0x64c]',
            0x7FBD3C: 'add eax, 1',
            0x7FBD40: 'push 6',
            0x7FBD4A: 'mov eax, dword ptr [ebp + 0x18]',
            0x7FBD59: 'push 7',
            0x7FCE5C: 'mov ecx, dword ptr [eax + 0x6b8]',
            0x7FCE62: 'push ecx',
            0x7FCE66: 'call 0xc407f0',
            0x7FCE6E: 'ret 4',
        },
    )
    require(
        all('[ebp +' not in s for _, _, s in c.asm(0x7FCE40))
        and all(
            begin[i - 2][1:] == ('push', '-1')
            for i, (_, op, s) in enumerate(begin)
            if (op, s) == ('call', '0x7fce40')
        ),
        'rank argument',
    )
    return lines


def summary(c, sc, layouts, record):
    ranks = (1, 1, 2, 3, 4, 5, 6, -1, -1, -1)
    grades = team_text(c, sc)
    lines = [
        '',
        '## 同樣六個 word，兩套排法',
        '',
        '一人從 Q+352（主）或 +652（客）起，步長 60，姓名複製 15 B。此節把列內 **+42、44、46、48、50、52** 稱為第 1…6 詞；這是記憶體配置，姓名後不是另讀 27 B 的間隔。',
        '',
        '### 隊伍文字：7F5910',
        '',
        '- L567375–567703 走五列。`textgroup_hometeam_record` 和 `textgroup_awayteam_record` 各 30 格。第 n 列的 `6n…6n+4` 直接用第 1…5 詞的順序，`7F58D0` 遇 −1 回空字串，其餘按十進位；並非下方的個人順序。',
        f'- 第六格：T 非 0 直接填空。T=0 才 `7F73D8 / 7F76B5 → 7F56C0`，該函式一進來卻在 T=0 回 `--`。內部另有 0…6 到 `T_INFO_DATA_362…368`（Text.txt L576–582：{grades}），但這兩個直接呼叫點在 T 不變時**不會取這七個字串**。不能依字串表推斷實際印出的等級。',
        f'- Fame 定義另有主客各 5 格、22 個來源的 rank_record。索引以第 6 詞 + 1 起算。`804E80` 在兩邊五列找不含 −1 的最小值（起值 6），該詞不是 −1 且不大於它就加 14；否則比名相同加 7。例兩個 1 並列、其餘為 2…6 或 −1：兩個 1 都得 {rank_tile(1, ranks, False)}，比名相同的 2 得 {rank_tile(2, ranks, True)}。這是索引，不從圖檔猜排名名稱。',
        '',
        '### 個人列：7FBAD0',
        '',
        '六個有號 word 依 **3、2、5、4、1、6** 傳入，分別存到 **Q+1600、1604、1608、1612、1596、1720** 的 DWORD。`result-stats.tsv` 核對所有 9 個直接呼叫 × 6；readPC 只在兩支讀取函式內的 4 個點回連實體複製。',
        *sources(c, layouts, record),
        '',
        '主線 T=1 要求和 Str1 比名相同，且 `11B6890=0` 才在讀時呼叫；T≠1 的命令 1 和本機 9 則每輪主方都可寫，不是選第一人。顯示時 `7F5910` 還可能按名重寫；Str1 兩處都見管理物件 v23 回傳值 +4057 或空字串。',
        '',
        '對照：`7FDA80` L570534–570553 的後半段以 +652 比名，卻從 +394…404 取數（PE 7FDFCC、7FE004 起）。這不是 7FF510 的客方呼叫；7FCEF0、7FDA80 都未定位到 E8 直接呼叫者。不以此推斷 7052 實際顯示了別人的記錄。',
        '',
        '### 個人圖集：7FBBC0 不是 7FCE40',
        '',
        '一般非中場的兩個載入點都傳五個 −1 給 7FBBC0，將十格設索引 0。v50 `7F9A60` 再依 Q+1816 的 float 分段設定（門檻為對應的 binary32 值）。下表每列獨立，不保證每段都顯示過。',
        *reveal(c),
        '',
        '≥1.05 還有傳五值的路徑。分成五對時第一個實參移到最後一對；傳 −1 才兩格都寫 0，其他值十位非零才改左格，個位一律改右格，數字索引加 1。第 6 格是否更新看末參數，但十位本身另取 Q+1612（7FBD2E）。',
        '',
        f'例五個實參 `9,12,3,4,25` 且 Q+1612=25：十格依序為 `{",".join("—" if v is None else str(v) for v in record_digits((9, 12, 3, 4, 25), 25))}`；— 是該次不寫。',
        '',
        '**排名不是傳 −1 就清除。** 初始化 `7F26D6 / 7F338A` 的確傳 −1 給 `7FCE40`，更新還有查 Q+1568 再傳第六詞的路徑；但被呼叫者 `7FCE5C–6E` 直接將 **Q+1720** 交 `vartexture_rank` 的 `C407F0`，並未讀取該堆疊參數。此處只記請求的索引，不替元件保證顯示結果。',
    ]
    return lines
