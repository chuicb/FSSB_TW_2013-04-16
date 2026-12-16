"""Join the three L calls to both value layouts and Q offsets, then check the two v14 consumers."""

import re

import court_queue as cq
from client import instructions, require, row, table
from creation_ui import witnesses
from opening_probe import sites
from passing_probe import document, hx
from passing_relay import ACTIONS, FLAGS, KINDS
from room_probe import at

TABLES = {
    'passing-layers': 'id layer v63 read call581290 enqueue v14 state startVA callVA',
    'passing-queue': 'id field kind Csource Cline txArg write0 write1 practice0 practice1 rxArg delta read0 read1 store0 store1 Qoff Qbytes stack gameLoad practiceLoad',
}
# Start of the character actuals in IDA; expected Q order including the reconstructed Y at the end.
SOURCES = {
    1003: (175493, (0, 80, 84, 8, 88, 12, 20, 112, 116, 120, 48, 52, 56, 124, 16)),
    1004: (175562, (0, 80, 84, 12, 20, 16)),
    1018: (175694, (0, 80, 84, 8, 12, 20, 48, 52, 56, 36, 40, 44, 72, 16)),
}


def actual(text):
    """Only the four argument forms of these three calls. Keep byte vs. 4-byte indexing explicit."""
    s = text.strip().removesuffix(',').removesuffix(');')
    if s == '**((_DWORD **)this + 314)':
        return 'P+0'
    if m := re.fullmatch(r'\*\(this \+ (\d+)\)', s):
        return f'C+{m[1]}'
    if m := re.fullmatch(r'\*\(\((?:_DWORD|float) \*\)this \+ (\d+)\)', s):
        return f'C+{4 * int(m[1])}'
    raise ValueError(f'unrecognized actual: {s}')


def gate(c, selector, read, enqueue):
    (pc,) = (p for p in sites(c, selector, 0x581290) if read < p < enqueue)
    code, j = at(c, pc)
    reg = code[j + 1][2].split(',')[0]
    require(
        code[j - 3][2].endswith(' + 0x400]')
        and code[j + 1][1:] == ('movzx', reg + ', al')
        and code[j + 2][1:] == ('test', reg + ', ' + reg)
        and code[j + 3][1:] == ('je', hex(code[j + 5][0]))
        and code[j + 4][1] == 'jmp'
        and int(code[j + 4][2], 16) > enqueue,
        f'581290 at {pc:X}',
    )
    if selector == 0xA25300:
        require(
            code[j - 5][1:] == ('jne', code[j + 3][2]) and code[j - 7][2].endswith('[ebp - 0x11]'), 'v94 bypass'
        )
    return pc


def align(c, op, writer, alt, reader, offsets, record):
    a = ACTIONS[op]
    (pc, game), (pp, practice) = [cq.consume(c, fn, a) for fn in cq.SWITCH]
    require({k: v[:2] for k, v in game.items()} == {k: v[:2] for k, v in practice.items()}, 'v14 loads')
    line, expected = SOURCES[op]
    seen = set()
    result = []
    for on in (0, 1):
        src, other = [list(cq.writes(cq.mode_lines(c, f, on, FLAGS[op]))) for f in (writer, alt)]
        receive = list(cq.outputs(cq.mode_lines(c, reader, on, FLAGS[op])))
        require(len(receive) == len(expected) == len(src) + 1 == len(other) + 1, 'pass field count')
        fields = []
        kinds = KINDS[op].replace('f', 'w') if on else KINDS[op]
        for j, (offset, (kind, name, delta, read, store)) in enumerate(zip(expected, receive, strict=True)):
            require(offset == offsets[name] + 4 * delta, 'reader Q address')
            if j == len(src):
                require(kind == 'zero' and offset == 16, 'forced zero')
                arg = t = u = number = None
            else:
                k, arg, t = src[j]
                k2, arg2, u = other[j]
                require(k == k2 == kind == kinds[j] and arg == arg2, f'write/read order {op}/{j}')
                number = j + 1
            fields.append(((number, arg, name, delta), (t, u, read, store)))
        result.append(fields)
    rows = []
    for off, (meta, times), (meta1, times1) in zip(expected, *result, strict=True):
        require(meta == meta1, f'two arms {op}')
        number, arg, name, delta = meta
        if number:
            kind = KINDS[op][number - 1].replace('f', 'f/w')
            idx = int(arg[1:]) - 2
            source = actual(c.lines[line + idx])
            loc = line + idx
            require(idx not in seen and 0 <= idx < len(expected), 'duplicated actual')
            seen.add(idx)
        else:
            source = '補0'
            kind = 'zero'
            loc = None
        width = 1 if off == 84 else 4
        stack = load = altload = None
        if off:
            stack, size, load = game[off]
            altload = practice[off][2]
            require(size == width, f'Q width +{off}')
        tx, practice_tx, read, store = zip(times, times1, strict=True)
        record(
            'passing-queue',
            op,
            number,
            kind,
            source,
            loc,
            arg,
            *tx,
            *practice_tx,
            name,
            delta,
            *read,
            *store,
            off,
            width,
            stack,
            hx(load),
            hx(altload),
        )
        rows.append(
            row(op, number or '—', kind, source, off, width, stack or '—', hx(load) or '—', hx(altload) or '—')
        )
    require(
        set(expected) == set(game) | {0}
        and [actual(c.lines[line + i]) for i in sorted(set(range(len(expected))) - seen)] == ['C+1216'],
        'only the first Y is absent',
    )
    return pc, pp, rows


def report(c, rx, tx, record, check):
    instructions(
        c,
        {
            0xA24803: 'movzx edx, byte ptr [ebp - 6]',
            0xA2480A: 'mov dword ptr [eax], edx',
            0xA2480C: 'movzx ecx, byte ptr [ebp - 5]',
            0xA24813: 'mov dword ptr [edx], ecx',
            0xA24815: 'movsx eax, byte ptr [ebp - 2]',
            0xA2481C: 'mov dword ptr [ecx], eax',
            0xA2481E: 'movzx edx, byte ptr [ebp - 1]',
            0xA24825: 'mov dword ptr [eax], edx',
            0xA24827: 'movzx ecx, byte ptr [ebp - 3]',
            0xA2482E: 'mov dword ptr [edx], ecx',
            0xA24836: 'mov byte ptr [eax], cl',
            0xA2483B: 'fldz',
            0xA2483D: 'fstp dword ptr [edx + 4]',
            0xA24B2A: 'movzx edx, byte ptr [ebp - 2]',
            0xA24B33: 'movzx ecx, byte ptr [ebp - 1]',
            0xA24B42: 'mov byte ptr [eax], cl',
            0xA24B47: 'fldz',
            0xA24B49: 'fstp dword ptr [edx + 4]',
            0xA1FC60: 'fldz',
            0xA1FC62: 'fstp dword ptr [eax + 4]',
            0xA1FC65: 'movzx ecx, byte ptr [ebp - 2]',
            0xA1FC6E: 'movzx eax, byte ptr [ebp - 4]',
            0xA1FC77: 'movzx edx, byte ptr [ebp - 1]',
            0xA1FC86: 'mov byte ptr [ecx], dl',
            0x5496EE: 'call 0x54ba40',
            0x54BA5D: 'mov ecx, 0x2a',
            0x54BA65: 'rep movsd dword ptr es:[edi], dword ptr [esi]',
            0x549708: 'mov dword ptr [ecx + 0x10], eax',
            0x5495DB: 'sub ecx, 1',
            0xA17B05: 'cmp dword ptr [ecx + 0x80], 2',
            0xA17B14: 'cmp dword ptr [edx + 0x80], 4',
            0xA17CE6: 'cmp dword ptr [eax + 0x2c], 0',
            0xA17D08: 'call 0x5494f0',
            0xA17D31: 'call 0x57b2b0',
            0xA17D43: 'jne 0xa17da6',
            0xA17D95: 'call 0x549550',
            0xA17DC4: 'mov edx, dword ptr [eax + 0x50]',
            0xA17DD3: 'sub eax, 1',
            0xA17DEF: 'movzx edx, byte ptr [ecx + 0xa19d94]',
            0xA17DF6: 'jmp dword ptr [edx*4 + 0xa19d04]',
            0xA19CDA: 'call 0x549550',
            0x98D702: 'cmp dword ptr [ecx + 0x80], 2',
            0x98D711: 'cmp dword ptr [edx + 0x80], 4',
            0x98D8E3: 'cmp dword ptr [eax + 0x2c], 0',
            0x98D905: 'call 0x5494f0',
            0x98D938: 'call 0x57b2b0',
            0x98D94A: 'jne 0x98d9bf',
            0x98D99C: 'cmp dword ptr [edx + 0xc], 0x80',
            0x98D9A3: 'jne 0x98d9b3',
            0x98D9AE: 'call 0x549550',
            0x98D9DD: 'mov ecx, dword ptr [eax + 0x50]',
            0x98D9EC: 'sub edx, 1',
            0x98DA08: 'movzx ecx, byte ptr [eax + 0x98f768]',
            0x98DA0F: 'jmp dword ptr [ecx*4 + 0x98f6e0]',
            0x98F6B3: 'call 0x549550',
            0x51663D: 'cmp eax, 0x26',
            0x516646: 'cmp ecx, 0x27',
            0x51664F: 'cmp edx, 0x28',
            0x516658: 'cmp eax, 0x29',
            0x51665B: 'jne 0x5166cf',
            0x516661: 'cmp ecx, 0x26',
            0x516664: 'je 0x5166cf',
            0x516669: 'add edx, 0x598',
            0x516692: 'call eax',
            0x516697: 'fstp dword ptr [ecx + 0x428]',
            0x5166DB: 'call 0x52cf00',
            0x5166E0: 'push 1',
            0x5166E5: 'call 0x49e4b0',
            0x5166ED: 'ret 0x14',
        },
    )
    witnesses(
        c,
        {
            252216: '54BA40',
            252998: '168',
            819118: '128',
            819165: '57B2B0',
            819169: '80)',
            752906: '128',
            752907: '549550',
            228604: '!= 38',
            228616: '52CF00',
            228617: '49E4B0',
        },
    )
    require(not any(re.search(r'\[ebp \+ 0x1[048]\]', s) for _, _, s in c.asm(0x516630)), '516630 vector')
    layers = []
    rows = []
    for op, a in ACTIONS.items():
        w, alt, r, _, _, layouts = cq.endpoints(c, op, a, rx, tx, shared=op == 1018)
        pc, pp, fields = align(c, op, w, alt, r, layouts[0][0], record)
        rows.extend(fields)
        for layer, (_, read, enqueue) in zip(cq.LAYERS, layouts, strict=True):
            selector = c.fn_at(read)
            test = gate(c, selector, read, enqueue)
            call = pp if layer == 'GamePractice' else pc
            record(
                'passing-layers',
                op,
                layer,
                hx(selector),
                hx(read),
                hx(test),
                hx(enqueue),
                hx(c.fn_at(call)),
                a.states[0],
                hx(a.start),
                hx(call),
            )
            layers.append(row(op, layer, hx(read), hx(test), hx(enqueue), a.states[0], hx(call), hx(a.start)))
    document(
        'queue',
        '從三層 v63 到兩個 v14：把 35 欄對回角色',
        [
            [
                '## 先查人再看狀態',
                '',
                '沿[場上三個編號](passing-relay.md)逐一驗左右兩臂與三層。Q 是 L+1024，先給讀者寫；`549600 → 54BA40` 會把 **168 B** 抄入 L+28 的佇列，不是同一個位址。表是配對的呼叫點，不代表同一筆必定入列或立刻消化。[篩選條件](passing-filter.md)要另查。',
                *table('編號', '層', '讀者呼叫', '測試', '入列', 'Q+80 例', 'v14 呼叫', '目標'),
                *layers,
                '',
                'L+128 為 2、4 時這段 v14 略過。否則另有 L+52 的列先處理。L+44 非零時，取 L+28 的元素，按首值 `57B2B0` 查人，找到才按 +80 查表，以 P+40 為角色；走到尾部 `549550` 移出。找不到時 Game／PlayGround 的 `A17D95` 也會移出，Practice 的 `98D9AE` 卻要 `[L+104]+12` 的值是 128，不能一概說丟棄。',
            ],
            [
                '## 每筆補的 0 究竟在哪裡',
                '',
                '從三處角色呼叫的實參往下追。P+0 指進入組裝函式前的鍵，可能再被取代。欄從 1 起，`Q` 是複本內位移，寬為其佔用 B 數；堆疊從傳給目標的第一個 DWORD 算 1，不含 ECX。末兩欄是 Game 與 Practice 的取值 VA。',
                *table('編號', '欄', '類型', '來源', 'Q', '寬', '堆疊', 'Game', 'Practice'),
                *rows,
                '',
                '* `1003` 的 C+1216 不傳，Q+16 補零；+1624 那組三值**沒有省 y**。W、U、T 順序不等於欄位位址遞增順序。`1018` 的第 4 欄是鍵，最後一個實數才是 +1064。',
                '* `1004` 入列後若狀態 7，到 `516630`。即使已把 Q+12 起三值推到堆疊，也未見該函式讀取 `[ebp+10h/14h/18h]`。38…41 又排除 38，39…41 用 **C+1432** 的三值取方向。`52CF00` 後是 `49E4B0(1)`，不是再送同一碼。',
                '* `passing-queue.tsv` 分列關、開兩臂及 Practice 寫點。`delta` 是讀者引數後的 4 B 步數。另見[其他兩個消化點與 64 B 紀錄](passing-records.md)，不要將所有佇列都叫 Q。',
            ],
        ],
        check,
    )
