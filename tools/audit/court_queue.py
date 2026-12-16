"""Follow five action messages through layer slots, receiver outputs and the two v14 switches."""

import re
from typing import NamedTuple

import peer
from client import BASE, instructions, publish, require, row, table

TABLES = {
    'court-queue': 'id state field kind txArg txLine0 txLine1 rxArg readLine0 readLine1 storeLine0 storeLine1 Qoff bytes stack gameLoad practiceLoad',
}


class Action(NamedTuple):
    states: tuple
    slot: int
    example: int  # one indirect call in a character routine
    start: int


ACTIONS = {
    1007: Action((11, 12), 28, 0x49D7A8, 0x4E2E80),
    1008: Action((19,), 29, 0x4EBF9E, 0x50CEC0),
    1011: Action((16,), 34, 0x50F452, 0x50F470),
    1016: Action((18,), 36, 0x51329E, 0x512230),
    1017: Action((17,), 35, 0x510698, 0x511220),
}
LAYERS = ('Game', 'GamePlayGround', 'GamePractice')
SWITCH = {0xA179A0: (0xA19D94, 0xA19D04), 0x98D560: (0x98F768, 0x98F6E0)}


def mode_lines(c, fn, enabled, expected='6A68'):
    _, conditions, flag = peer.branches(c, fn)
    require(flag == expected, f'wrong action condition {fn:X}')
    return [
        (i, c.lines[i].strip()) for i in range(c.line[fn], c.stops[fn]) if conditions.get(i, enabled) == enabled
    ]


def writes(lines):
    """Return the Game composer's formal argument and write site, not the value at runtime."""
    aliases = {}
    for line, text in lines:
        if m := re.fullmatch(r'(v\d+) = sub_9A7F70\((a\d+)\);', text):
            aliases[m[1]] = m[2]
        if m := re.fullmatch(r'sub_(C6F\w{3})\(\(int\)v\d+, (?:\*\(float \*\)&)?([av]\d+)\);', text):
            op = peer.WRITE[int(m[1], 16)]
            arg = aliases.get(m[2], '') if op == 'w' else m[2]
            require(arg.startswith('a'), f'argument L{line}')
            yield op, arg, line


def outputs(lines, *, zeros=1):
    """Track conversions through a local and any explicit Y=0 stores, in source order."""
    stores = {}
    forced = []
    reads = []
    for i, s in lines:
        if m := re.fullmatch(
            r'(?:\*(a\d+)|(a\d+)\[([12])\]) = (?:sub_A424B0\()?(v\d+|0\.0)(?:\[0\])?\)?;',
            s,
        ):
            out = (m[1] or m[2], int(m[3] or 0), i)
            if m[4] == '0.0':
                forced.append(out)
            else:
                require(m[4] not in stores, f'non-unique output L{i}')
                stores[m[4]] = out
        elif m := re.fullmatch(r'sub_(C6F\w{3})\(a1, (?:\(_DWORD \*\))?&?([av]\d+)(?: \+ (\d+))?\);', s):
            reads.append((peer.READ[int(m[1], 16)], m[2], int(m[3] or 0), i))
    for op, dst, delta, line in reads:
        if dst.startswith('v'):
            require(not delta and dst in stores, f'unresolved reader L{line}')
            name, delta, store = stores.pop(dst)
        else:
            name, store = dst, line
        yield op, name, delta, line, store
    require(not stores and len(forced) == zeros, f'expected {zeros} forced zero stores')
    for name, delta, store in forced:
        yield 'zero', name, delta, None, store


def field_offsets(code, index, argc):
    """Read layer-relative address pushes for the a2..aN outputs, normalized to Q at +1024."""
    first, push, base = code[index - 3 : index]
    local = base[2].removeprefix('ecx, ')
    require(
        base[1] == 'mov'
        and re.fullmatch(r'dword ptr \[ebp - \w+\]', local)
        and push[1] == 'push'
        and first[1:] == ('mov', f'{push[2]}, dword ptr [ebp + 0xc]'),
        'reader prefix',
    )
    index -= 3
    for n in range(2, argc + 1):
        load, add, push = code[index - 3 : index]
        reg = push[2]
        require(
            load[1:] == ('mov', f'{reg}, {local}')
            and add[1] == 'add'
            and add[2].startswith(reg + ', ')
            and push[1] == 'push',
            f'address argument a{n}',
        )
        offset = int(add[2].split(', ')[1], 0) - 1024
        require(0 <= offset < 168 and not offset % 4, f'Q offset {offset}')
        yield f'a{n}', offset
        index -= 3


def layout(c, fn, target):
    code = c.asm(fn)
    (size,) = (int(arg, 0) for _, op, arg in c.asm(target) if op == 'ret')
    (i,) = (j for j, (_, op, arg) in enumerate(code) if (op, arg) == ('call', hex(target)))
    result = dict(field_offsets(code, i, size // 4))
    # Physical anchor, not a claim that all paths take it. 1013 has a UI call and
    # A17310 before the append. Pin that longer interval rather than accepting a
    # different case's enqueue if the usual short search misses.
    if target == 0xA1B970:
        append = {0xA25B6B: 0xA25C4B, 0x97A332: 0x97A400, 0x98A277: 0x98A39B}[code[i][0]]
        j = code.index((append, 'call', '0x549600'), i + 1)
    else:
        j = next(j for j in range(i + 1, i + 40) if code[j][1:] == ('call', '0x549600'))
    src, add, push, base, shift = code[j - 5 : j]
    saved = code[i - 1][2]
    require(
        src[1:] == ('mov', push[2] + saved[3:])
        and add[1:] == ('add', push[2] + ', 0x400')
        and push[1] == 'push'
        and base[1:] == ('mov', saved)
        and shift[1:] == ('add', 'ecx, 0x1c'),
        f'enqueue {code[j][0]:X}',
    )
    return result, code[i][0], code[j][0]


def vector_loads(code, reg, offset):
    """Validate the contiguous 12-byte copy to the stack, not just a pointer addition."""
    require(
        code[0][1:] == ('sub', 'esp, 0xc') and code[1][1] == 'mov' and code[1][2].endswith(', esp'),
        'vector argument',
    )
    dst = code[1][2].split(',')[0]
    result = []
    for j, suffix in enumerate(('', ' + 4', ' + 8')):
        load, store = code[2 + 2 * j : 4 + 2 * j]
        tmp = load[2].split(',')[0]
        require(
            load[1:] == ('mov', f'{tmp}, dword ptr [{reg}{suffix}]')
            and store[1:] == ('mov', f'dword ptr [{dst}{suffix}], {tmp}'),
            f'vector {load[0]:X}',
        )
        result.append((offset + 4 * j, 4, load[0]))
    return result


def pointer_slots(code, entry):
    """Follow the same iterator through the element pointer calls to 54B890."""
    i = next(i for i, ins in enumerate(code) if ins[0] == entry)
    iterator = code[i][2]
    pointers = []
    while code[i + 1][1:] == ('call', '0x54b890'):
        load, _, save = code[i : i + 3]
        require(
            load[1:] == ('lea', iterator) and save[1] == 'mov' and save[2].endswith(', eax'),
            'iterator',
        )
        pointers.append(save[2][:-5])
        i += 3
    require(pointers and len(set(pointers)) == len(pointers), 'element pointer slots')
    return i, pointers


def stack_loads(code, i, pointers):
    stack = []
    for local in pointers:
        load = code[i]
        reg = load[2].split(',')[0]
        require(load[1:] == ('mov', f'{reg}, {local}'), f'element {load[0]:X}')
        pc, op, s = code[i + 1]
        if op == 'add':
            require(s.startswith(reg + ', '), f'vector base {pc:X}')
            stack[0:0] = vector_loads(code[i + 2 : i + 10], reg, int(s.split(', ')[1], 0))
            i += 10
        elif op == 'push':
            fld, store = code[i + 2 : i + 4]
            m = re.fullmatch(rf'dword ptr \[{reg} \+ (0x48|0x70|0x74|0x78)\]', fld[2])
            require(
                s == 'ecx' and fld[1] == 'fld' and m and store[1:] == ('fstp', 'dword ptr [esp]'),
                'float argument',
            )
            stack.insert(0, (int(m[1], 0), 4, fld[0]))
            i += 4
        else:
            push = code[i + 2]
            m = re.fullmatch(rf'{push[2]}, (dword|byte) ptr \[{reg} \+ (\w+)\]', s)
            require(
                push[1] == 'push' and m and op == ('mov' if m[1] == 'dword' else 'movzx'),
                f'scalar argument {pc:X}',
            )
            stack.insert(0, (int(m[2], 0), 4 if op == 'mov' else 1, pc))
            i += 3
    return i, stack


def payload(code, entry, target):
    """One straight-line arm: element pointers, scalar and 3-vector copies, then P+40."""
    i, pointers = pointer_slots(code, entry)
    i, stack = stack_loads(code, i, pointers)
    base, actor, call = code[i : i + 3]
    require(
        base[1] == 'mov'
        and actor[1:] == ('mov', f'ecx, dword ptr [{base[2].split(",")[0]} + 0x28]')
        and call[1:] == ('call', hex(target)),
        f'actor call from {entry:X}',
    )
    return call[0], stack


def consume(c, fn, action):
    cases, targets = SWITCH[fn]
    (entry,) = {c.u32(targets + 4 * c.pe[cases - BASE + state - 1]) for state in action.states}
    pc, stack = payload(c.asm(fn), entry, action.start)
    require(
        [int(s, 0) for _, op, s in c.asm(action.start) if op == 'ret'] == [4 * len(stack)],
        f'stack size {pc:X}',
    )
    seen = {offset: (j, width, va) for j, (offset, width, va) in enumerate(stack, 1)}
    require(len(seen) == len(stack), f'duplicate read {pc:X}')
    return pc, seen


def reset_exceptions(c):
    lines = ' '.join(c.lines[842569:842612])
    require('if ( v16 != 11' in lines, '1007 reset state')
    names = [int(n) for n in re.findall(r'v17 != (\d+)', lines)]
    code = [i for i in c.asm(0xA4F950) if 0xA4FD90 <= i[0] < 0xA5001B]
    require(len(code) == 3 * len(names), '1007 reset list')
    for k, n in enumerate(names):
        load, cmp, jump = code[k * 3 : k * 3 + 3]
        reg = load[2].split(',')[0]
        require(
            load[1:] == ('movzx', f'{reg}, byte ptr [ebp - 0x4026]')
            and cmp[1] == 'cmp'
            and cmp[2].startswith(reg + ', ')
            and int(cmp[2].split(', ')[1], 0) == n
            and jump[1:] == (('je', '0xa5001b') if k + 1 < len(names) else ('jne', '0xa50020')),
            f'1007 exception {n}',
        )
    return names


def layer_call(c, a):
    code = c.asm(c.fn_at(a.example))
    i = code.index((a.example, 'call', 'eax'))
    require(
        code[i - 1][1:] == ('mov', f'eax, dword ptr [edx + {4 * a.slot:#x}]')
        and any(op == 'mov' and s.endswith(' + 0x5cc]') for _, op, s in code[i - 6 : i]),
        f'layer v{a.slot}',
    )


def verify(c):
    for a in ACTIONS.values():
        layer_call(c, a)
    instructions(
        c,
        {
            0x5496EE: 'call 0x54ba40',
            0x54BA5D: 'mov ecx, 0x2a',
            0x54BA65: 'rep movsd dword ptr es:[edi], dword ptr [esi]',
            0x549708: 'mov dword ptr [ecx + 0x10], eax',
            0x5495DB: 'sub ecx, 1',
            0xA17D05: 'add ecx, 0x1c',
            0xA17D08: 'call 0x5494f0',
            0xA17D31: 'call 0x57b2b0',
            0xA17DC4: 'mov edx, dword ptr [eax + 0x50]',
            0xA17DD3: 'sub eax, 1',
            0xA17DEF: 'movzx edx, byte ptr [ecx + 0xa19d94]',
            0xA17DF6: 'jmp dword ptr [edx*4 + 0xa19d04]',
            0xA19CDA: 'call 0x549550',
            0x98D902: 'add ecx, 0x1c',
            0x98D905: 'call 0x5494f0',
            0x98D938: 'call 0x57b2b0',
            0x98D9DD: 'mov ecx, dword ptr [eax + 0x50]',
            0x98D9EC: 'sub edx, 1',
            0x98DA08: 'movzx ecx, byte ptr [eax + 0x98f768]',
            0x98DA0F: 'jmp dword ptr [ecx*4 + 0x98f6e0]',
            0x98F6B3: 'call 0x549550',
            0x4E2F1D: 'call 0x5813c0',
            0x4E2F27: 'jne 0x4e2f7d',
            0x4E2F38: 'mov dword ptr [edx + 0x550], eax',
            0x4E2F4D: 'mov dword ptr [edx + 0x554], eax',
            0x4E2F62: 'mov dword ptr [edx + 0x558], eax',
            0x4E2F77: 'mov dword ptr [edx + 0x55c], eax',
            0x4E2FB6: 'mov dword ptr [edx + 0x54c], eax',
            0x4E302A: 'mov dword ptr [eax + 0x548], ecx',
            0x4E3722: 'push 0',
            0x4E372A: 'call 0x49bdc0',
            0x4E3735: 'mov byte ptr [eax + 0x6c9], 1',
            0x512647: 'call 0x53a560',
            0x51264C: 'fstp dword ptr [ebp - 0x1c]',
            0x51264F: 'fld dword ptr [ebp - 0x1c]',
            0x512652: 'fcomp qword ptr [0x107e430]',
            0x51265A: 'test ah, 0x41',
            0x51265D: 'jp 0x512677',
            0x51266B: 'mov dword ptr [eax + 0x55c], 2',
            0x512683: 'mov dword ptr [edx + 0x55c], 3',
            0xA4FD7C: 'mov byte ptr [eax + 0x6c], 0',
            0xA4FD87: 'cmp ecx, 0xb',
            0xA4FD8A: 'jne 0xa50020',
            0xA5001B: 'jmp 0xa5013f',
            0xA50135: 'mov dword ptr [0x11b65c0], 3',
            0xA5014E: 'call 0xa57890',
            0xA506CE: 'cmp dword ptr [0x11b6084], 5',
            0xA50723: 'mov byte ptr [ecx + 0x74], 1',
            0xA50745: 'mov byte ptr [0x11b6081], 0',
            0xA50C0B: 'call 0xa57890',
            0xA51625: 'mov dword ptr [eax + 0x8c], 1',
            0xA51A82: 'call 0xa57890',
            0xA55EE8: 'mov dword ptr [ecx + 0x88], 1',
            0xA55F39: 'call 0x5542e0',
            0xA55F4A: 'call 0x5de810',
            0xA55F7A: 'mov dword ptr [edx + 0x8c], 0',
            0xA561D1: 'call 0xa57890',
            0xA56590: 'mov dword ptr [edx + 0x84], 1',
            0xA5694B: 'call 0xa57890',
        },
    )
    for fn in (0xA1C150, 0x4E2E80):
        require(
            not any('[ebp + 0x1c]' in s for _, _, s in c.asm(fn)),
            f'unexpected use of Q+112 {fn:X}',
        )


def peer_index(c):
    refs = c.xrefs(peer.HELPERS | {peer.CREATE, peer.RESET})
    peer.verify_primitives(c, refs)
    rx = peer.receivers(c)
    tx = peer.composers(c, refs, rx)
    return rx, tx


def endpoints(c, op, action, rx, tx, *, shared=False):
    receivers = {layer: fn for num, layer, fn, _ in rx if op == num}
    senders = {fn: route for num, fn, _, route, _ in tx if op == num}
    patterns = {shape for num, _, _, shape in rx if num == op} | {
        shape for num, _, _, _, shape in tx if num == op
    }
    (shape,) = patterns
    (target,) = {receivers[layer] for layer in LAYERS}
    source, steps, queued = [], [], []
    for layer in LAYERS:
        vt = c.vt['CLogicLayer_' + layer]
        fn = c.u32(vt + 252)
        require(peer.LAYERS[fn] == layer, f'{layer} selector')
        source.append(c.u32(vt + 4 * action.slot))
        steps.append(c.u32(vt + 4 * 14))
        queued.append(layout(c, fn, target))
    require(
        steps == [0xA179A0, 0xA179A0, 0x98D560]
        and source[0] == source[1]
        and (source[0] == source[2]) == shared,
        f'layer {op}',
    )
    host = receivers['Host']
    require(
        senders == {source[0]: '→H', source[2]: '→H', host: '→C 同號'},
        f'composers {op}',
    )
    require(queued[0][0] == queued[1][0] == queued[2][0], f'output pointers {op}')
    return source[0], source[2], target, host, shape, queued


def field_rows(c, op, writer, reader, offsets, action, cases, record):
    send = [list(writes(mode_lines(c, writer, on))) for on in (False, True)]
    receive = [list(outputs(mode_lines(c, reader, on))) for on in (False, True)]
    (_, game), (_, practice) = cases
    require(
        {k: v[:2] for k, v in game.items()} == {k: v[:2] for k, v in practice.items()},
        f'v14 stack {op}',
    )
    fields = {}
    for i, (off, on) in enumerate(zip(*receive, strict=True), 1):
        kind, name, delta, line, store = off
        other, _, _, line2, store2 = on
        require(
            on[1:3] == off[1:3] and other == ('w' if kind == 'f' else kind),
            f'Q output {op}/{i}',
        )
        offset = offsets[name] + 4 * delta
        width = 1 if offset == 84 else 4
        require(0 <= offset <= 168 - width and offset not in fields, f'invalid or overlapping Q field {op}/{i}')
        if kind == 'zero':
            txarg = t1 = t2 = None
            label = '補 0'
            require(offset == 16 and i == len(receive[0]), 'zero y')
        else:
            k1, txarg, t1 = send[0][i - 1]
            k2, txarg2, t2 = send[1][i - 1]
            require(
                (k1, k2) == (kind, other) and txarg == txarg2,
                f'composer order {op}/{i}',
            )
            label = f'{i} {kind}' + ('/w' if kind == 'f' else '')
        fields[offset] = (label, txarg, t1, t2, name, line, line2, store, store2, width)
    require(len(send[0]) == len(send[1]) == len(fields) - 1, f'writer size {op}')
    require(
        set(game) - fields.keys() == ({112} if op == 1007 else set()),
        f'unassigned Q fields {op}',
    )
    require(
        fields.keys() - set(game) == ({0, 128} if op in (1007, 1016) else {0}),
        f'unread Q fields {op}',
    )
    if op == 1007:
        require(offsets['a6'] == 112, '1007 gap')
        fields[112] = ('未寫', None, None, None, 'a6', None, None, None, None, 4)
    states = '/'.join(map(str, action.states))
    for offset in sorted(fields):
        label, *values, width = fields[offset]
        if offset in game:
            j, w, pc = game[offset]
            require(w == width, f'field size {op}+{offset}')
            sites = (j, f'{pc:X}', f'{practice[offset][2]:X}')
        else:
            sites = (None, None, None)
        parts = label.split() if label[0].isdigit() else ['', label]
        record('court-queue', op, states, *parts, *values, offset, width, *sites)
        yield row(
            op,
            label,
            values[0] or '–',
            values[3],
            offset,
            width,
            *(v or '–' for v in sites),
        )


def report(c, rx, tx, record, check):
    verify(c)
    exceptions = reset_exceptions(c)
    routes, dispatch, fields = [], [], []
    for op, a in ACTIONS.items():
        wr, alt, rd, h, shape, layout_list = endpoints(c, op, a, rx, tx)
        states = '/'.join(map(str, a.states))
        routes.append(
            row(
                op,
                states,
                f'{a.example:X}',
                a.slot,
                f'{wr:X} / {alt:X}',
                f'{h:X}',
                f'{rd:X}',
                shape,
            )
        )
        cases = [consume(c, fn, a) for fn in SWITCH]
        dispatch.append(
            row(
                op,
                *(f'{pc:X} / {enq:X}' for _, pc, enq in layout_list),
                *(f'{pc:X}' for pc, _ in cases),
                f'{a.start:X}',
            )
        )
        fields.extend(field_rows(c, op, wr, rd, layout_list[0][0], a, cases, record))
    out = (
        [
            '# 五種場上動作：從訊息到角色狀態',
            '',
            '[判讀](../court.md) · [場上索引](peer.md) · [工具](../../tools/audit/court_queue.py)',
            '',
            '## 查的是訊息 ID，執行時看的是狀態',
            '',
            '由角色 `+1484` 取邏輯層。每列舉一個間接 call，沿三張表的 v 槽找寫端；Game / PlayGround 相同，Practice 另列。再重走 [peer.py](../../tools/audit/peer.py) 的收送分派和基本讀寫檢查。H 讀和同號回送、三端讀取的形狀與兩個寫端一致，不代表每個值原樣轉送。',
            '',
            '`6A68` 兩臂依序指 `11B6A68=0 / 非零`。只記讀寫 helper；不把 `w` 叫作半精度。狀態是以下追的候選，不由 ID 單獨推定。',
        ]
        + table(
            'ID',
            '狀態',
            '角色 call',
            'v',
            'Game / Practice 寫',
            'Host',
            '共同讀',
            '兩臂',
        )
        + routes
    )
    out += (
        [
            '',
            '## 從 v63 到 v14',
            '',
            '下表三個遊戲層各列「呼叫讀取器 / 鄰近的入列點」；不是說一定會入列。`A25300` L825286–825381、825639–825640 的 1007 會看 v94 和 `581290`；1008、1011、1017 還有條件地先呼叫 `A17310`。',
            '',
            '`Q = 層+1024` 是暫存紀錄。各層在 `549600` 將 Q 交給層 +28 的佇列，`5496EE → 54BA40` 複製 42 個 DWORD（168 B）。另有層 +52 的佇列，不能相混。',
            '',
            'v14：Game、PlayGround → `A179A0`，Practice → `98D560`。`A179A0` L819159–819169 查 `Q+0` 找人，按 `Q+80` 選狀態，成功路徑以 `P+40` 為接收者，結尾 `549550` 移出。下表最後三欄為 v14 內的直接呼叫點和目標。',
        ]
        + table('ID', 'Game', 'PlayGround', 'Practice', 'A179A0', '98D560', '進入函式')
        + dispatch
    )
    out += (
        [
            '',
            '## 跟一欄走',
            '',
            '以接收暫存的 **Q 位元組位移** 排序。欄序從 1 起，按讀寫呼叫次序（不是 byte 位移）。送 aN 只取 Game 建構函式，讀 aN 是共同讀函式的輸出指標；向量共用一個指標。「寬」是 Q 中的欄寬，`b` 也可能擴成 4 B。',
            '',
            '由 C 逐臂追位址參數與轉換暫存，再從三個 PE 分派器回推 Q 位移。對 v14 的兩張跳表逐一檢查讀值與堆疊複製。stack 從狀態函式第一個堆疊 DWORD 算 1，不含 ECX、x87 或返回位址。右兩欄是該 DWORD 的讀點。`court-queue.tsv` 另有各臂收送與寫回的 C 行。',
        ]
        + table(
            'ID',
            '欄序 / 種類',
            '送',
            '讀',
            'Q+',
            '寬',
            'stack',
            'Game 讀點',
            'Practice 讀點',
        )
        + fields
    )
    out += [
        '',
        '- `Q+16` 是第一向量的 y，由讀端補 0。1007 和 1016 的第三個 f/w 到 `Q+128`，這兩條 v14 分支都不把它當作 `Q+112` 傳入。1007 的 `A1C150` a6 指向 `Q+112` 卻未見寫，`A1876E` 仍讀這個槽；進 `4E2E80` 後與該槽相對的 `[ebp+1C]` 未見讀取。不能把兩格當成同一個出手時間。見[送端第 6 欄的條件與查詢](court-events.md#同是-1007-的子碼兩個判斷不同)。',
        '- `1007` 的 Q+96、92、100、104 是 `4E2E80` 的 a9…a12。`5813C0` 為假才複製到球 +1360…1372；Q+132、156 另到球 +1356、1352。`1016` 的 Q+96、92、100 由 `512230` 的另一組條件處理。',
        '- `1017` 先讀的三連值在 Q+48，後讀的在 +36；`511220` L226277–226282 的對應目的地是角色 +1624 和 +1612。不要套用 `1008` 的順序。',
        '',
        '## Host 不是透明轉送',
        '',
        f'- 1007 `A4F950` L842567–842633 先清 H+108。狀態 11 且子碼在以下 {len(exceptions)} 個值時，略過 L842613–842631 的重設（含 H+132/136/140，非略過回送）。按 C 和 PE 比對順序：'
        + ', '.join(map(str, exceptions))
        + '。',
        '- 1008 `A50180` L842680–842819 的第 5 個 b 有 3/8、4、5、其他分支。`11B6084=5` 可清 H+120、124 並改該值為 0；仍非零時可置 H+116，條件成立還清 `11B6081`。',
        '- 1011 `A512D0` L843134–843188，1017 `A56210` L844930–844943：第 4 個 b 會受層內其他動作旗標影響，可能改 0。通過的非零臂分別置 H+140、H+132。',
        '- 1016 `A55C20` L844786–844811 另看 H+136、132、108 及查到的紀錄 +4；非零通過臂置 H+136，`A55F39 / A55F4A` 按三欄取解及時間，和第三個 f/w 的值相加寫 H+88，清 H+140。這個值不因 v14 未轉交而無用。',
    ]
    publish('court-queue.md', out, check)
    return frozenset(exceptions)
