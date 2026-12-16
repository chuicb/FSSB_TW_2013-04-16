"""The second selector after group 4. Three layers store the angle; two share the v14 that passes it through."""

from itertools import product

import court_queue as cq
from client import instructions, require, row, single, table
from creation_ui import witnesses
from opening_probe import compact
from opening_toss import TABLE
from passing_precision import value, word
from passing_probe import hx, indexed
from step_probe import document
from step_result import DIRECT, OTHER, resolve

TABLES = {
    'step-consume': 'fn groupVA tableVA numberVA no arm targetVA',
    'step-arguments': 'fn entryVA callVA index offset bytes loadVA',
    'step-echo': 'incoming B1342 side localC localO',
    'step-tilt': 'fn no short angle Q72 actual writesO1064',
}
# Top-level indexes, jump table, group 4 entry, subtable (followed by byte indexes), default call.
READERS = {
    0xA179A0: (*cq.SWITCH[0xA179A0], 0xA17E3C, 0xA19DCC, 0xA1829A),
    0x98D560: (*cq.SWITCH[0x98D560], 0x98DA57, 0x98F7A0, 0x98DE9D),
    0xA5EDE0: (0xA60AF0, 0xA60A70, 0xA5F091, 0xA60B28, 0xA5F4D7),
    0x52D7C0: (0x52EED4, 0x52EE60, 0x52D88B, 0x52EF08, 0x52DBE6),
}
SIDE = {13: 3, 14: 4, 15: 8}
SECOND = {25: 48, 26: 26, 27: 27, 28: 28, 29: 29, 30: 103, 43: 43}


def dispatch(no):
    if no in (25, 30):
        return 'v' + str(SECOND[no])
    return '特例' if no in SECOND else '4DCCC0'


def angle(fn, a, short):
    """If a 1021 Q is consumed via the indicated v14 default arm. Not a packet decoder."""
    require(fn in cq.SWITCH, 'layer switch')
    q = value(word(a)) if short else single(a)
    return q, q if fn == 0xA179A0 else 0.0


def stack(code, fn, entry, pc):
    i, pointers = cq.pointer_slots(code, entry)
    last = []
    if fn != 0xA179A0:
        a, b, d = code[i : i + 3]
        require(a[1:] == ('push', 'ecx') and b[1] == 'fldz' and d[1:] == ('fstp', 'dword ptr [esp]'), hx(entry))
        last.append((None, 4, b[0]))
        i += 3
    j, items = cq.stack_loads(code, i, pointers)
    call = code[j + (1 if fn == 0x52D7C0 else 2)]
    require(call == (pc, 'call', '0x4dccc0'), hx(entry))
    return items + last


def verify(c):
    for vt, *_ in TABLE:
        require((c.u32(vt + 48 * 4), c.u32(vt + 103 * 4)) == (0x47CA70, 0x4DF390), 'v48/v103')
    instructions(
        c,
        {
            0xA17E53: 'movzx edx, byte ptr [ecx + 0x54]',
            0xA17E63: 'sub eax, 0x19',
            0xA17E6C: 'cmp dword ptr [ebp - 0x2594], 0x12',
            0xA17E73: 'ja 0xa181c3',
            0xA17E7F: 'movzx edx, byte ptr [ecx + 0xa19dec]',
            0xA17E86: 'jmp dword ptr [edx*4 + 0xa19dcc]',
            0xA17ED2: 'mov eax, dword ptr [edx + 0x19c]',
            0xA17ED8: 'call eax',
            0xA17F22: 'mov eax, dword ptr [edx + 0xc0]',
            0xA17F28: 'call eax',
            0xA17F98: 'call 0x5217e0',
            0xA18058: 'call 0x5217e0',
            0xA180EF: 'call 0x52cf00',
            0xA180FF: 'call 0x49b6f0',
            0xA18149: 'call 0x52cf00',
            0xA18159: 'call 0x49b6f0',
            0xA181B9: 'call 0x53a4d0',
            0xA18230: 'fld dword ptr [edx + 0x48]',
            0xA18278: 'movzx eax, byte ptr [edx + 0x54]',
            0xA1828D: 'mov ecx, dword ptr [eax + 8]',
            0xA18297: 'mov ecx, dword ptr [edx + 0x28]',
            0xA1829A: 'call 0x4dccc0',
            0x98DA6E: 'movzx edx, byte ptr [ecx + 0x54]',
            0x98DA7E: 'sub eax, 0x19',
            0x98DA87: 'cmp dword ptr [ebp - 0x259c], 0x12',
            0x98DA8E: 'ja 0x98ddde',
            0x98DA9A: 'movzx edx, byte ptr [ecx + 0x98f7c0]',
            0x98DAA1: 'jmp dword ptr [edx*4 + 0x98f7a0]',
            0x98DAED: 'mov eax, dword ptr [edx + 0x19c]',
            0x98DAF3: 'call eax',
            0x98DB3D: 'mov eax, dword ptr [edx + 0xc0]',
            0x98DB43: 'call eax',
            0x98DE34: 'fldz',
            0x98DE7B: 'movzx edx, byte ptr [ecx + 0x54]',
            0x98DE90: 'mov eax, dword ptr [edx + 8]',
            0x98DE9A: 'mov ecx, dword ptr [ecx + 0x28]',
            0x98DE9D: 'call 0x4dccc0',
        },
    )
    instructions(
        c,
        {
            0xA5F0A8: 'movzx edx, byte ptr [ecx + 0x54]',
            0xA5F0B8: 'sub eax, 0x19',
            0xA5F0C1: 'cmp dword ptr [ebp - 0x24ac], 0x12',
            0xA5F0C8: 'ja 0xa5f418',
            0xA5F0D4: 'movzx edx, byte ptr [ecx + 0xa60b48]',
            0xA5F0DB: 'jmp dword ptr [edx*4 + 0xa60b28]',
            0xA5F127: 'mov eax, dword ptr [edx + 0x19c]',
            0xA5F12D: 'call eax',
            0xA5F177: 'mov eax, dword ptr [edx + 0xc0]',
            0xA5F17D: 'call eax',
            0xA5F46E: 'fldz',
            0xA5F4D7: 'call 0x4dccc0',
            0x52D899: 'movzx eax, byte ptr [edx + 0x54]',
            0x52D8A9: 'sub ecx, 0x19',
            0x52D8B2: 'cmp dword ptr [ebp - 0x420], 0x12',
            0x52D8B9: 'ja 0x52db57',
            0x52D8C5: 'movzx eax, byte ptr [edx + 0x52ef28]',
            0x52D8CC: 'jmp dword ptr [eax*4 + 0x52ef08]',
            0x52D909: 'mov edx, dword ptr [eax + 0x19c]',
            0x52D90F: 'call edx',
            0x52D94A: 'mov eax, dword ptr [edx + 0xc0]',
            0x52D950: 'call eax',
            0x52DB8F: 'fldz',
            0x52DBE6: 'call 0x4dccc0',
            0x47CA7A: 'add eax, 0x4bc',
            0x4DF3AC: 'add eax, 0x4bc',
            0x4DD7BF: 'cmp eax, 3',
            0x4DD7C2: 'je 0x4dd7d1',
            0x4DD7C8: 'cmp ecx, 0xd',
            0x4DD7CB: 'jne 0x4dd879',
            0x4DD8FF: 'cmp eax, 4',
            0x4DD902: 'je 0x4dd911',
            0x4DD908: 'cmp ecx, 0xe',
            0x4DD90B: 'jne 0x4dd9b9',
            0x4DDFE2: 'cmp eax, 8',
            0x4DDFE5: 'je 0x4ddff0',
            0x4DDFEB: 'cmp ecx, 0xf',
            0x4DDFEE: 'jne 0x4de042',
        },
    )
    witnesses(
        c,
        {
            819210: '84',
            819214: '192',
            819258: '412',
            819282: '4DCCC0',
            819293: '72',
            752377: '0.0',
            849518: '0.0',
            238932: '0.0',
            205069: 'case 13:',
            205084: 'case 14:',
            205208: 'case 15:',
        },
    )
    require([int(z, 0) for _, op, z in c.asm(0x4DCCC0) if op == 'ret'] == [40], 'ten arguments')


def inspect(c, fn, record):
    ids, jumps, entry, sub, call = READERS[fn]
    require(indexed(c, jumps, 3, ids) == entry, hx(fn))
    code = c.asm(fn)
    fallback = indexed(c, sub, 7)
    targets = {n: indexed(c, sub, n - 25, sub + 32) for n in range(25, 44)}
    require({n for n, pc in targets.items() if pc != fallback} == SECOND.keys(), 'seven non-default arms')
    for n in range(1, 47):
        record(
            'step-consume',
            hx(fn),
            hx(entry),
            hx(sub),
            hx(targets.get(n, fallback)),
            n,
            dispatch(n),
            hx(call) if n not in SECOND else '',
        )
    args = stack(code, fn, fallback, call)
    expected = [8, 80, 84, 12, 16, 20, 24, 28, 32, 72 if fn == 0xA179A0 else None]
    require([x[0] for x in args] == expected, 'argument order')
    for j, (offset, size, load) in enumerate(args, 1):
        require(size == (1 if offset == 84 else 4), hx(load))
        record('step-arguments', hx(fn), hx(fallback), hx(call), j, offset, size, hx(load))
    special = []
    for n in (25, 30):
        pos = targets[n]
        i, (p,) = cq.pointer_slots(code, pos)
        if n == 30:
            require(code[i][1:] == ('push', '1'), hx(pos))
            i += 1
        reg = code[i][2].split(',')[0]
        require(code[i][1:] == ('mov', reg + ', ' + p) and code[i + 1][1:] == ('add', reg + ', 0xc'), hx(pos))
        cq.vector_loads(code[i + 2 : i + 10], reg, 12)
        j = next(j for j in range(i + 10, i + 21) if code[j][1] == 'call')
        require(code[j - 1][2].endswith(f'+ {SECOND[n] * 4:#x}]'), hx(pos))
        special.append(hx(code[j][0]))
    return row(hx(fn), hx(entry), *special, hx(call), '元素 +72' if fn == 0xA179A0 else '0')


def report(c, record, check):
    verify(c)
    rows = [inspect(c, fn, record) for fn in READERS]
    for no, flag, side in product((*DIRECT, *SIDE), range(2), (1, 2)):
        result = resolve(SIDE.get(no, no), flag, side)
        record('step-echo', no, flag, side, result.own[-1], result.other)
    samples = []
    for fn, no, short, a in product(cq.SWITCH, (1, 4, 9, 11), range(2), (0, 1 / 256, 1 / 128, 1.2345)):
        q, v = angle(fn, a, short)
        write = no in OTHER and v != 0
        record('step-tilt', hx(fn), no, short, compact(single(a)), compact(q), compact(v), int(write))
        if no == 11 and a in (1 / 256, 1.2345):
            samples.append(row(hx(fn), short, compact(single(a)), compact(q), compact(v), int(write)))
    document(
        'receive',
        '組 4 讀回：25、30 不走 4DCCC0，練習的角欄另補零',
        [
            [
                '## 讀回 1021 不會重跑距離抽樣',
                '',
                '[排入後](step-relay.md)，Game 和 GamePlayGround 的 v14 都到 `A179A0`，Practice 到 `98D560`。先以 Q+80 分組，再以 Q+84 減 25 做無號範圍判斷與跳表，**不是以 1021 當組號**。下表另列兩個只比呼叫形狀的函式。',
                *table('函式', '組 4', '25 → v48', '30 → v103', '預設呼叫', '預設角欄'),
                *rows,
                '',
                '* 25：v48 `47CA70` 以元素 +12、+16、+20 寫 C+1212 三軸。30：v103 `4DF390` 用相同三值和 1，可能[另選站姿](step-contact.md)。這兩支都不呼 `4DCCC0`。',
                '* 26、27、28、29、43 也有特例。餘下如 1、7、9、10、13、14、15 走預設，依序交 `+8、+80、+84、+12/16/20、+24/28/32、角欄` 給 `4DCCC0`。不再做 `48F5C0` 的[測試](step-odds.md)。',
                '* [另一批紀錄](passing-records.md)中的 `A5EDE0`、`52D7C0` 都補角 0。不能因此說 v14 的同一筆 Q 又流經它們；沒有把 C+1260 的來源當作已知。',
            ],
            [
                '## 同號未必同寫點',
                '',
                '以 4:11 為例，`step-tilt` 固定 B+1342 非零。`A20AF0` 兩種模式都寫 Q+72，短值用[既有讀回算例](passing-precision.md)。實交非零才會走 O+1064 寫點。',
                *table('v14', '短值', '原值', 'Q+72', '實交', '寫 O+1064'),
                *samples,
                '',
                '`step-echo` 只在假定到達[完整分支](step-result.md)後重算。4:13 與 4:3 同進 `4DD7D1`，仍按**此處** +1588 選 3 或 13。14 和 4、15 和 8 也各為一對。收到 9 若 B+1342 為零仍先改為 4；收到 14 不走這個前置改寫。',
            ],
        ],
        check,
    )
