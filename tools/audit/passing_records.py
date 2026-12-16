"""The character's two queues are not one object. Compare only observed reads and writes."""

import re
from itertools import pairwise

import court_queue as cq
from client import instructions, require, row, table
from creation_ui import csv, witnesses
from opening_probe import census, sites, string
from passing_probe import document, hx, indexed
from passing_relay import ACTIONS
from room_probe import at

TABLES = {
    'passing-history': 'fn enqueueVA stackBase width entryOffset origin bytes load store',
    'passing-copies': 'state stack target callGame gameOffset gameLoad callOther otherOffset otherLoad callCharacter characterOffset characterLoad',
}
# Follows local history stores, not all initialization of these structures.
BASES = {
    0x49E0B7: (0x54, 0x49DFD6),
    0x49E490: (0x9C, 0x49E397),
    0x49E5AB: (0x4C, 0x49E505),
    0x49E64E: (0x4C, 0x49E505),
    0x49EACB: (0x4C, 0x49EA25),
    0x49EBD1: (0x4C, 0x49EA25),
}
HISTORY = {0: 1496, 4: 1500, 12: 1508, 13: 1509, 15: 1511, 20: 1680, 24: 1424, 44: 1652, 48: None}


def stores(code, base):
    """Only consecutive loads and stores; record the last write to each explicit offset."""
    result = {}
    for (pc, op, src), (va, cmd, arg) in pairwise(code):
        m = re.fullmatch(r'(byte|dword) ptr \[ebp - (0x\w+)\](?:, (\w+))?', arg)
        if not m or cmd not in ('mov', 'fstp'):
            continue
        off = base - int(m[2], 16)
        if not 0 <= off < 64:
            continue
        if op == 'fldz':
            require(cmd == 'fstp', 'expected zero store')
            origin = None
        else:
            prefix = 'dword ptr' if op == 'fld' else f'{m[3]}, {m[1]} ptr'
            n = re.fullmatch(prefix + r' \[e.. \+ (0x\w+)\]', src)
            require(n and op == ('fld' if cmd == 'fstp' else 'mov'), f'history store {va:X}')
            origin = int(n[1], 16)
        result[off] = (origin, 1 if m[1] == 'byte' else 4, pc, va)
    return result


def history(c, record):
    common = {k: v for k, v in HISTORY.items() if k in (0, 4, 12, 13, 48)}
    for fn in (0x49DF50, 0x49E4B0, 0x49E9D0):
        require(len(sites(c, fn, 0x5493E0)) == 2, 'history branches')
        for pc in sites(c, fn, 0x5493E0):
            base, start = BASES[pc]
            code, i = at(c, pc)
            require(
                code[i - 1][1:] == ('add', 'ecx, 0x4d0')
                and code[i - 4][1:] == ('lea', f'{code[i - 3][2]}, [ebp - {base:#x}]')
                and code[i - 3][1] == 'push',
                'history address',
            )
            j = code.index((start, 'call', '0x49b630'))
            fields = stores(code[j + 1 : i], base)
            require(
                {k: v[0] for k, v in fields.items()} == (HISTORY if fn == 0x49DF50 else common),
                'history fields',
            )
            for off, (origin, width, load, store) in sorted(fields.items()):
                record(
                    'passing-history',
                    hx(fn),
                    hx(pc),
                    f'EBP-{base:X}h',
                    64,
                    off,
                    '0' if origin is None else f'C+{origin}',
                    width,
                    hx(load),
                    hx(store),
                )


def character(c, a, entry):
    code = c.asm(0x52D7C0)
    # Case 9: a zero vector in three locals, and a trailing literal zero, not four Q loads.
    zeros = []
    if a.states == (9,):
        require(entry == 0x52E560, 'arm 9')
        entry = 0x52E56F
        zeros = [(None, 4, pc) for pc in (0x52E5E6, 0x52E5EB, 0x52E5F1, 0x52E5DF)]
    i, ptr = cq.pointer_slots(code, entry)
    if zeros:
        require(code[i][0] == 0x52E5DF and code[i + 9][0] == 0x52E5F7, 'stack prefix')
        i += 9
    j, stack = cq.stack_loads(code, i, ptr)
    require(
        code[j][1:] == ('mov', 'ecx, dword ptr [ebp - 0x418]') and code[j + 1][1:] == ('call', hex(a.start)),
        'C action call',
    )
    return code[j + 1][0], stack + zeros


def compare(c, a, record):
    (state,) = a.states
    groups = []
    for fn, ids, table_va in (
        (0xA179A0, *cq.SWITCH[0xA179A0]),
        (0xA5EDE0, 0xA60AF0, 0xA60A70),
        (0x52D7C0, 0x52EED4, 0x52EE60),
    ):
        entry = indexed(c, table_va, state - 1, ids)
        groups.append(character(c, a, entry) if fn == 0x52D7C0 else cq.payload(c.asm(fn), entry, a.start))
    (x, game), (y, other), (z, local) = groups
    for j, (p, q, r) in enumerate(zip(game, other, local, strict=True), 1):
        require(
            p[:2] == q[:2] and (p[:2] == r[:2] if state != 9 or j < 11 else r[0] is None),
            'unexpected stack difference',
        )
        record(
            'passing-copies',
            state,
            j,
            hx(a.start),
            hx(x),
            p[0],
            hx(p[2]),
            hx(y),
            q[0],
            hx(q[2]),
            hx(z),
            r[0],
            hx(r[2]),
        )
    return row(state, hx(a.start), hx(x), hx(y), hx(z), csv(k if k is not None else '零' for k, _, _ in local))


def report(c, record, check):
    census(c, {0x52D7C0: (0x52F76F,), 0xA5EDE0: ()})
    instructions(
        c,
        {
            0x5494CB: 'call 0x54b9d0',
            0x5494E5: 'mov dword ptr [ecx + 0x10], eax',
            0x54B9ED: 'mov ecx, 0x10',
            0x54B9F5: 'rep movsd dword ptr es:[edi], dword ptr [esi]',
            0x5496EE: 'call 0x54ba40',
            0x54BA5D: 'mov ecx, 0x2a',
            0x54BA65: 'rep movsd dword ptr es:[edi], dword ptr [esi]',
            0x52F391: 'push 0x107f5d4',
            0x52F3DD: 'push 0x1078e3c',
            0x52F76F: 'call 0x52d7c0',
            0x52D7F6: 'cmp dword ptr [eax + 0x4fc], 0',
            0x52D816: 'add ecx, 0x4ec',
            0x52D81C: 'call 0x5494f0',
            0x52D852: 'mov ecx, dword ptr [eax + 0x50]',
            0x52D861: 'sub edx, 1',
            0x52D86A: 'cmp dword ptr [ebp - 0x41c], 0x32',
            0x52D87D: 'movzx ecx, byte ptr [eax + 0x52eed4]',
            0x52D884: 'jmp dword ptr [ecx*4 + 0x52ee60]',
            0x52EE3F: 'add ecx, 0x4ec',
            0x52EE45: 'call 0x549550',
            0x52E560: 'fldz',
            0x52E562: 'fstp dword ptr [ebp - 0x30]',
            0x52E565: 'fldz',
            0x52E567: 'fstp dword ptr [ebp - 0x2c]',
            0x52E56A: 'fldz',
            0x52E56C: 'fstp dword ptr [ebp - 0x28]',
            0x52E5DF: 'push 0',
            0x52E5E1: 'sub esp, 0xc',
            0x52E5E4: 'mov edx, esp',
            0x52E5E6: 'mov eax, dword ptr [ebp - 0x30]',
            0x52E5E9: 'mov dword ptr [edx], eax',
            0x52E5EB: 'mov ecx, dword ptr [ebp - 0x2c]',
            0x52E5EE: 'mov dword ptr [edx + 4], ecx',
            0x52E5F1: 'mov eax, dword ptr [ebp - 0x28]',
            0x52E5F4: 'mov dword ptr [edx + 8], eax',
            0x4DB728: 'add ecx, 0x5b0',
            0x4DB72E: 'call 0x549600',
            0xA5EF3B: 'cmp dword ptr [ecx + 0x38], 0',
            0xA5EF5A: 'add ecx, 0x28',
            0xA5EF5D: 'call 0x5494f0',
            0xA5EF86: 'call 0x57b2b0',
            0xA5F019: 'mov eax, dword ptr [eax + 0x50]',
            0xA5F028: 'sub ecx, 1',
            0xA5F031: 'cmp dword ptr [ebp - 0x24a8], 0x35',
            0xA5F044: 'movzx eax, byte ptr [edx + 0xa60af0]',
            0xA5F04B: 'jmp dword ptr [eax*4 + 0xa60a70]',
            0xA60A40: 'add ecx, 0x28',
            0xA60A43: 'call 0x549550',
        },
    )
    witnesses(
        c,
        {
            175447: '308',
            175528: '308',
            175568: '308',
            175708: '308',
            252161: '54B9D0',
            252216: '54BA40',
            252983: '64',
            252998: '168',
            238805: '319',
            238807: '315',
            238810: '80)',
            238957: '516630',
            238969: '5137E0',
            238981: '0.0',
            238982: '0.0',
            238983: '0.0',
            238984: '0);',
            239160: '51FF70',
            239695: 'AnimEnd',
            239700: 'B_STAND_HOLD_1',
            239845: '52D7C0',
            849388: 'a1 + 40',
            849395: '80)',
            849551: '516630',
            849565: '5137E0',
            849580: '124)',
            849747: '51FF70',
        },
    )
    require(string(c, 0x52F391) == 'AnimEnd' and string(c, 0x52F3DD) == 'B_STAND_HOLD_1', 'AnimEnd')
    history(c, record)
    rows = [compare(c, a, record) for a in ACTIONS.values()]
    document(
        'records',
        '三處呼叫相同，不代表三種紀錄相通',
        [
            [
                '## `5493E0` 和 `549600` 不是同一個複製器',
                '',
                '檢查 `49DF50`、`49E4B0`、`49E9D0` 共六處 `5493E0` 呼叫。迴圈和 `549600` 很像，但 `5494CB → 54B9D0` 只複製 **16 個 DWORD（64 B）**，目標佇列在 C+1232。`5496EE → 54BA40` 才是 42 個 DWORD 的 [L+28 動作列](passing-queue.md)用的複製器。',
                '',
                '* 以 J 表示 64 B 來源。`passing-history.tsv` 從 `49B630` 後的連續讀寫取最後一次，J+0、+4 是 C+1496、+1500，J+12、+13 是 C+1508、+1509，J+48 置零。只列直接寫入，不說其他位元組全為零。',
                '* `49DF50` 另在 J+15 寫 C+1511，+20 寫 N，+24 寫目標鍵，+44 寫 T。不是把 `1003` 整筆存入。',
            ],
            [
                '## 另外兩份按 +80 分派的程式',
                '',
                '沿 [AnimEnd 分支](passing-finish.md) 到 `52F76F → 52D7C0`，它看 C+1276、取 **C+1260** 的元素，按元素 +80 選，尾部 `52EE45` 移出。不同於 C+1232。另在 `A5EDE0` 見物件 +40 的列，首鍵找角色再分派。本表列三處同目標的直接呼叫，最後欄按堆疊順序列 `52D7C0` 的元素位移。',
                *table('狀態', '目標', 'Game', 'A5EDE0', '52D7C0', '取值位移，零指常數'),
                *rows,
                '',
                '`A5EDE0` 三支的參數位移和寬度都和 Game 相同。`52D7C0` 的 9 卻只讀到 T，**末三值和型補零**，看 `52E560…F4`。它不是 `5137E0` 在四個距離函式的任一終點。',
                '',
                '這些是呼叫形狀對照，不連成必經路徑。未證明 C+1260 由哪裡填入（例 `4DB72E` 傳的是 C+1456）；也未在 .text 找到直呼 `A5EDE0` 的 E8。不由欄形相似推定回放、執行頻率或轉發。',
            ],
        ],
        check,
    )
