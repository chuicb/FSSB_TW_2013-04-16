"""Branch-sensitive cross-check of the directional differences in the peer index."""

from __future__ import annotations

from collections import defaultdict

from client import publish, require, row, table
from dispatch import walk
from peer import CREATE, GAME, HOST, LAYERS, READ, ROSTER, WIDTHS, WRITE
from wire import compress, integer, paths, push_args

# Direction is part of the key. 6633 in the opposite direction is a control,
# not an eleventh discrepancy.
TO_HOST = 'C→H'
TO_GAME = 'H→C'
DIFFERENCES = {(TO_HOST, n) for n in (1027, 1031, 6704)} | {
    (TO_GAME, n) for n in (1042, 1044, 6501, 6601, 6604, 6607, 6633)
}
# VA of the conditional jump, condition in C, descriptions for fallthrough and taken.
GATES = {
    (0xA378D0, True): (0xA37A33, 'je', 832090, '+ 878) != 0', '+878 非零', '+878 為零'),
    (0xA35DF0, False): (0xA35E4A, 'je', 831287, '& 0x10', '0x10 位開', '0x10 位關'),
    (0x9848B0, True): (0x984935, 'jne', 748490, 'a2 == 1', '首值 1', '首值非 1'),
    (0xA580D0, False): (0xA58152, 'jne', 845622, 'v11 == 1', '首值 1', '首值非 1'),
}


def markers(code, group, start=0, stop=None):
    """Only helpers for the chosen side; relay functions may contain both."""
    result = {}
    for i in range(start, len(code) if stop is None else stop):
        pc, ins, operand = code[i]
        if ins != 'call' or (target := integer(operand)) not in group:
            continue
        token = group[target]
        if token == 'raw':
            args = push_args(code, i, 2)
            require(len(args) == 2 and integer(args[1]) == 15, f'unreviewed raw width at {pc:X}')
            token = 'raw15'
        result[i] = token
    return result


def slices(c, fn, writing):
    """Use the original PE control flow, not the compressed text of the main table."""
    code = c.asm(fn)
    if writing:
        (start,) = [j for j, (_, m, s) in enumerate(code) if m == 'call' and s == hex(CREATE)]
        (stop,) = [j for j, (_, m, s) in enumerate(code) if m == 'call' and s in ('0xa57890', '0xa1a8d0')]
    elif fn == 0x979E30:  # inline 6633: do not count other selectors in the same dispatcher
        index = {pc: i for i, (pc, _, _) in enumerate(code)}
        start, stop = index[0x97BB21], index[0x97BB51]
        require(
            (0x97BB4C, 0x932D70, 0) in walk(c, fn, 1 << 6633)[0] and 'v30, 0' in c.lines[745065], 'inline 6633'
        )
    else:
        start = 0
        (stop,) = [j for j, (_, m, _) in enumerate(code) if m == 'ret']
    marks = markers(code, WRITE if writing else READ, start, stop)
    require(start < stop, f'peer slice {fn:X}')
    modes = [j + 1 for j in range(start, stop) if code[j][1:] == ('cmp', 'dword ptr [0x11b6a68], 0')]
    if modes:
        (j,) = modes
        require(code[j][1] == 'je', '6A68 branch')
        conditions = [('6A68 關', {j: True}), ('6A68 開', {j: False})]
    elif (fn, writing) in GATES:
        pc, ins, line, pattern, fallthrough, taken = GATES[fn, writing]
        (j,) = [i for i in range(start, stop) if code[i][:2] == (pc, ins)]
        require(c.fn(line) == fn and pattern in c.lines[line], f'peer gate {pc:X}')
        conditions = [(fallthrough, {j: False}), (taken, {j: True})]
    else:
        conditions = [('–', {})]
    result = []
    for label, forced in conditions:
        options = paths(code, start, stop, marks, marks.values(), forced)
        require(len(options) == 1, f'peer slice {fn:X} {label}: {options}')
        result.append((label, code[start][0], code[stop][0], options.pop()))
    return result


def roster_reads(c, fn):
    """Prefix and the read portion of one 6601 iteration. No claim of completing the loop."""
    code = c.asm(fn)
    marks = markers(code, READ)
    indices = list(marks)
    body = '\n'.join(c.body(fn))
    require(
        len(indices) == 8 and '+ 957) == 0' in body and 'for ( i = 0; i < Src; ++i )' in body,
        f'6601 C count loop {fn:X}',
    )
    (test,) = [i for i in range(indices[2], indices[3]) if code[i][1] == 'jge']
    (back,) = [
        i
        for i in range(indices[-1], len(code))
        if code[i][1] == 'jmp'
        and integer(code[i][2]) is not None
        and code[indices[2]][0] < integer(code[i][2]) < code[test][0]
    ]
    require(integer(code[test][2]) == code[back + 1][0], f'6601 loop exit {fn:X}')
    result = []
    for label, first, last, shape in (('前綴', 0, 2, 'iii'), ('每筆', 3, 7, 'diiii')):
        start, stop = indices[first], indices[last] + 1
        require(paths(code, start, stop, marks, marks.values()) == {tuple(shape)}, f'6601 {label} {fn:X}')
        result.append((label, code[start][0], code[stop][0], tuple(shape)))
    return result


def cross_checks(c):
    """Check the contexts that the per-helper string comparison cannot express."""
    short = {0x993AA0, 0x993C60}
    slots = {192: 0xA225E0, 196: 0xA23920}
    refs = c.xrefs(short | {0xA4BB00})
    for fn in short:
        require(not refs[fn] and fn.to_bytes(4, 'little') not in c.pe, f'new short writer reference {fn:X}')
    require(refs[0xA4BB00] == [0xA4B963, 0xA4B9B7], '6501 callers')
    code = c.asm(0xA4B600)
    for n, pc in enumerate(refs[0xA4BB00], 1):
        j = code.index((pc, 'call', '0xa4bb00'))
        require(push_args(code, j, 3)[1:] == ['4', str(n)], '6501 constants')

    chains = []
    for fn, layer in LAYERS.items():
        if fn == HOST:
            continue
        vt = c.vt['CLogicLayer_' + layer]
        require(all(c.u32(vt + off) == target for off, target in slots.items()), layer + ' writer slots')
        code = c.asm(fn)
        for op in (1042, 1044):
            calls, _ = walk(c, fn, 1 << op)
            chain = sorted((pc, t) for pc, t, arg in calls if arg == 1 and t in (0xA1DD10, 0xA1E0C0))
            expected = [0xA1DD10] if op == 1042 else []
            if op == 1044 or fn != GAME:
                expected.append(0xA1E0C0)
            require([t for _, t in chain] == expected, f'{layer} {op} readers')
            if len(chain) == 2:
                first, last = (pc for pc, _ in chain)
                between = [
                    (ins, s)
                    for pc, ins, s in code
                    if first < pc < last and (ins == 'call' or ins.startswith('j'))
                ]
                require(between == [('call', '0x549600')], f'{layer} 1042 fallthrough')
            chains.append(row(op, layer, ' → '.join(f'{pc:X}→{t:X}' for pc, t in chain)))
    return chains


def report(c, tx, rx, differences, roster, check, export):
    require(differences == DIFFERENCES and roster, 'review new peer discrepancies')
    chains = cross_checks(c)
    focus = differences | {(TO_HOST, 6633)}
    sites = defaultdict(set)
    for op, fn, _, sink, _ in tx:
        direction = TO_HOST if sink.startswith('→H') else TO_GAME
        if (direction, op) in focus and '僅建構' not in sink:
            sites[op, direction, True, fn].add(sink)
    for op, layer, fn, _ in rx:
        direction = TO_HOST if layer == 'Host' else TO_GAME
        if (direction, op) in focus:
            sites[op, direction, False, fn].add(layer)
    require(
        {(d, op, w) for op, d, w, _ in sites} == {(d, op, w) for d, op in focus for w in (True, False)},
        'peer review coverage',
    )
    rows = []
    for op, direction, writing, fn in sorted(sites, key=lambda k: (k[0], k[1], not k[2], k[3])):
        if op == 6601:
            require(not writing or fn == ROSTER, 'unexpected 6601 writer')
            variants = roster if writing else roster_reads(c, fn)
        else:
            variants = slices(c, fn, writing)
        side = '寫' if writing else '讀'
        layers = ', '.join(sorted(sites[op, direction, writing, fn]))
        for condition, begin, end, tokens in variants:
            width = sum(WIDTHS[t] for t in tokens) if tokens else None
            fields = compress(tokens)
            export(
                'peer-branches',
                op,
                direction,
                side,
                layers,
                f'{fn:X}',
                c.line[fn],
                f'{begin:X}',
                f'{end:X}',
                condition,
                fields,
                width,
            )
            rows.append(
                row(
                    op,
                    direction,
                    side,
                    layers,
                    f'{fn:X} L{c.line[fn]}',
                    f'{begin:X}…{end:X}',
                    condition,
                    fields or '–',
                    width if width is not None else '–',
                )
            )
    out = (
        [
            '# 場上訊息 · 不同形狀的逐分支複核',
            '',
            '[解讀、C 行與條件](../peer.md) · [全量直接呼叫表](peer.md)',
            '',
            f'從方向表挑出 {len(differences)} 個「有差」組合，另列 C→H 6633 作反向對照。共 {len(rows)} 列，合併相同方向、角色及函式的重複層。',
            'PE 切片含起點、不含終點。寫端通常由建構到交付前，讀端通常由入口到 ret 前；6601 另切前綴與一次迴圈，6633 的 inline 只取該分支。',
            'B 是該列所見直接 helper 若全部成功的前進量，不含內頭，不是實際長度。– 表未見此類 helper，**不是 0 B 的宣告**。',
            '6A68 = 11B6A68。b=1、w=2、i/d/f=4、raw15 另驗長度實參為 15。未由分支選定的條件允許兩邊。',
        ]
        + table('ID', '方向', '側', '路徑或層', '函式 VA / 行', 'PE 切片', '分支／區段', '直接序列', 'B')
        + rows
    )
    out += (
        [
            '',
            '## 1042 / 1044 的消費順序',
            '',
            '下表是分派器中對這兩個讀函式的 call VA → 目標 VA，並非兩個獨立訊息。雙呼叫的兩點之間僅見 549600，無跳轉；兩點都帶原資料參數。',
        ]
        + table('ID', '層', '呼叫鏈')
        + chains
    )
    out += [
        '',
        '## 交叉檢查',
        '',
        '- 1027 / 1031：三個遊戲層的虛表 +192、+196 都分別指到 A225E0、A23920。短型 993AA0、993C60 在 .text 無直接 E8，整份 PE 也未見其 4 B 位址常數，保留為可達性未定。',
        '- 6501：A4BB00 兩個直接呼叫在 A4B963、A4B9B7；C L840939、840947 的倒數第二個引數為 1、2。不能據此把寫端的 4 B 重新標為 1 B。',
        '- 6601：PE 13 個與 C 12 個實體寫點均保留。按 i[8] 固定兩處比較，只走到迴圈回邊 A47101，不把互斥臂相加，也不假定 i[8] 只能是 0 或 1。',
        '- C→H 6633 的首值條件只控制該方向；H→C 的同號建構及 GamePlayGround 的 UI60 分支沒有這條可辨識的讀寫序列。',
    ]
    publish('peer-differences.md', out, check)
