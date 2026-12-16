"""The third 7070 value is a function of C+1480. It isn't the byte dispatched by either T increment."""

import re
import struct
from collections import Counter, defaultdict
from itertools import product

from assist_probe import document
from client import BASE, instructions, require, row, table
from creation_ui import csv, witnesses
from opening_probe import census
from passing_probe import hx, indexed

TABLES = {
    'assist-kind': 'C1480 caseVA caseLine resultLine third firstHit secondHit firstMiss secondMiss',
    'assist-saved': 'fn store Cline operand nextLocal',
    'assist-overwrite': 'saved flag2414 flag2415 odd local afterVA third ifLocal',
    'assist-byte': 'fn site Cline access value fetchVA source',
}
TYPES = {1: (29,), 2: (24, 26, 41, 46), 3: (23, 25, 45), 4: (28, 30, 31, 34, 39, 43, 47, 49), 5: (33,)}
SAVED = {
    0x4B5BD3: 186711,
    0x4B7442: 188441,
    0x4B82A6: 188803,
    0x4BB005: 189989,
    0x4BD023: 190890,
    0x4BD2D6: 191156,
    0x4BED82: 194173,
    0x4BF2D0: 191976,
    0x4C0B7A: 193061,
    0x54221F: 248474,
    0x579F49: 277987,
}


def kind(code):
    require(0 <= code <= 0xFFFFFFFF, 'C+1480 DWORD')
    return next((x for x, values in TYPES.items() if code in values), 0)


def override(saved, first, second, odd):
    """53F280 at 4B82B6 / 4BB015 updates a stack variable, not the preceding store."""
    if first:
        return (25, 0x53F2B8) if odd else (23, 0x53F2AD)
    if second:
        return (26, 0x53F2F1) if odd else (24, 0x53F2E6)
    return saved, None


def verify(c):
    census(c, {0xA3D270: (0x5457A4, 0xA2C027), 0x53F280: (0x4B82B6, 0x4BB015, 0x54208B, 0x96C351)})
    instructions(
        c,
        {
            0x4E4FAA: 'mov eax, dword ptr [edx + 0x5c8]',
            0x4E4FB0: 'push eax',
            0x4E4FBD: 'mov eax, dword ptr [edx + 0x55c]',
            0x4E4FC3: 'push eax',
            0x4E4FD0: 'mov eax, dword ptr [edx + 0x55c]',
            0x4E4FD6: 'push eax',
            0x4E4FF1: 'mov eax, dword ptr [edx + 0x1b8]',
            0x4E4FF7: 'call eax',
            0x4E5883: 'mov ecx, dword ptr [eax + 0x5c8]',
            0x4E5889: 'push ecx',
            0x4E5896: 'mov ecx, dword ptr [eax + 0x55c]',
            0x4E589C: 'push ecx',
            0x4E589D: 'push 0',
            0x4E58B9: 'mov eax, dword ptr [edx + 0x1b8]',
            0x4E58BF: 'call eax',
            0xA2C01D: 'mov eax, dword ptr [ebp + 0x10]',
            0xA2C027: 'call 0xa3d270',
            0xA2C02C: 'mov dword ptr [ebp - 0x2018], eax',
            0xA2C0AF: 'lea eax, [ebp + 8]',
            0xA2C0BA: 'call 0xfe0cc4',
            0xA2C0D3: 'lea eax, [ebp + 0xc]',
            0xA2C0DE: 'call 0xfe0cc4',
            0xA2C0F7: 'lea eax, [ebp - 0x2018]',
            0xA2C105: 'call 0xfe0cc4',
            0xA2C136: 'push 0x1b9e',
            0xA2C13B: 'call 0xc6e600',
            0xA3D280: 'mov eax, dword ptr [ebp + 8]',
            0xA3D289: 'sub ecx, 0x17',
            0xA3D28F: 'cmp dword ptr [ebp - 0xc], 0x1a',
            0xA3D293: 'ja 0xa3d2d3',
            0xA3D298: 'movzx eax, byte ptr [edx + 0xa3d2fc]',
            0xA3D29F: 'jmp dword ptr [eax*4 + 0xa3d2e4]',
            0xA3D2DA: 'mov eax, dword ptr [ebp - 4]',
            0xA3D2E0: 'ret 4',
            0x4B82A3: 'mov eax, dword ptr [ebp - 0xc]',
            0x4B82A6: 'mov dword ptr [edx + 0x5c8], eax',
            0x4B82AC: 'lea ecx, [ebp - 0xc]',
            0x4B82AF: 'push ecx',
            0x4BB005: 'mov dword ptr [eax + 0x5c8], ecx',
            0x53F28A: 'movzx ecx, byte ptr [eax + 0x96e]',
            0x53F293: 'je 0x53f2c0',
            0x53F295: 'call 0xaeaa00',
            0x53F2A8: 'jne 0x53f2b5',
            0x53F2AD: 'mov dword ptr [edx], 0x17',
            0x53F2B8: 'mov dword ptr [eax], 0x19',
            0x53F2BE: 'jmp 0x53f2f7',
            0x53F2C3: 'movzx edx, byte ptr [ecx + 0x96f]',
            0x53F2CC: 'je 0x53f2f7',
            0x53F2CE: 'call 0xaeaa00',
            0x53F2E1: 'jne 0x53f2ee',
            0x53F2E6: 'mov dword ptr [eax], 0x18',
            0x53F2F1: 'mov dword ptr [ecx], 0x1a',
            0x4C0B64: 'cmp dword ptr [ebp - 0x20], 0x19',
            0x4C0B6A: 'mov dword ptr [ebp - 0x20], 0x1a',
            0x4C0B77: 'mov edx, dword ptr [ebp - 0x20]',
            0x4C0B7A: 'mov dword ptr [ecx + 0x5c8], edx',
            0x4C0B91: 'cmp dword ptr [ebp - 0x20], 0x21',
            0x4C0B97: 'cmp dword ptr [ebp - 0x20], 0x30',
            0x4C0BA7: 'movzx ecx, byte ptr [eax + 0x324]',
            0x4C0CC4: 'jne 0x4c0cea',
            0x4C0CD7: 'call 0x4cbf20',
            0x4C0CE1: 'je 0x4c0cea',
            0x4C0CE3: 'mov dword ptr [ebp - 0x20], 0x29',
            0x4C0CEA: 'mov edx, dword ptr [ebp - 0x20]',
            0x4BB6AD: 'cmp dword ptr [ecx + 0x62c], 8',
            0x4BB6B4: 'jne 0x4bb709',
            0x4BB700: 'mov byte ptr [edx + 0xe19], 1',
            0x4BB70F: 'cmp dword ptr [eax + 0x62c], 0xc',
            0x4BB771: 'mov byte ptr [edx + 0xe19], 1',
        },
    )
    witnesses(
        c,
        {
            188803: '1480) = v128',
            188804: '53F280',
            189989: '1480) = v118',
            189990: '53F280',
            193061: '1480) = v260',
            193084: 'v260 = 41',
            208089: 'v61 + 370',
            208513: 'v61 + 370',
            250302: 'sub_A3D270',
            827501: 'sub_A3D270',
            827508: 'v8[0] = Src',
            827509: 'v8[1] = a3',
            827510: 'v8[2] = v7',
            827511: '(7070,',
            190575: '1580) == 8',
            190583: '1580) == 12',
        },
    )


def classify(c):
    """Decode A3D270's two-level switch. Check each case against the listing and the standalone model."""
    got = {}
    pending = []
    default = None
    for i in range(c.line[0xA3D270], c.stops[0xA3D270]):
        s = c.lines[i].strip()
        if s.startswith('case '):
            pending.append((int(s[5:-1]), i))
        elif s == 'default:':
            default = i
        elif s.startswith('v2 = '):
            for n, line in pending:
                got[n] = (line, int(s[5:-1]), i)
            pending = []
    require(
        len(got) == 17 and not pending and default and c.lines[default + 1].strip() == 'v2 = 0;', 'A3D270 cases'
    )
    ins = {p: (op, arg) for p, op, arg in c.asm(0xA3D270)}
    for code in (0, *range(22, 53), 256 + 23, 0xFFFFFFFF):
        line, value, store = got.get(code, (default, 0, default + 1))
        entry = indexed(c, 0xA3D2E4, code - 23, 0xA3D2FC) if 23 <= code <= 49 else 0xA3D2D3
        require(value == kind(code) and ins[entry] == ('mov', f'dword ptr [ebp - 4], {value}'), '7070 category')
        require((entry + 7 == 0xA3D2DA or ins[entry + 7] == ('jmp', '0xa3d2da')), 'category exit')
        yield code, entry, line, store, value


def markers(c):
    """Independent PE disp32 and C byte references. Match by function and value; don't zip file order."""
    by = defaultdict(list)
    for i, s in enumerate(c.lines):
        if ' + 3609)' in s:
            require('_BYTE' in s and ('549960' in s or 'this +' in s or i == 208525), 'C marker shape')
            m = re.search(r'3609\) = ([0-3]);', s)
            by[c.fn(i), int(m[1]) if m else None].append(i)
    found = []
    start, stop = c.text
    for match in re.compile(re.escape(struct.pack('<I', 3609))).finditer(c.pe, start, stop):
        p = BASE + match.start() - 2  # mov byte ptr [r32+disp32], imm8 or mov r8,[r32+disp32]
        fn = c.fn_at(p)
        code = c.asm(fn)
        for i, (pc, op, args) in enumerate(code):
            if pc != p or op != 'mov' or '0xe19]' not in args:
                continue
            dest, src = args.split(', ')
            value = int(src, 0) if dest.startswith('byte ptr') else None
            expected = by.get((fn, value))
            require(expected, 'matching +3609 reference')
            line = expected.pop(0)  # only tie: 4BB700/771, verified area 8 then 12
            base = None
            if fn not in (0x54C040, 0x54CA20):
                (base, call, t), (_, a, save), (_, b, load) = code[i - 3 : i]
                reg, local = load.split(', ')
                require(
                    (call, t, a, save, b) == ('call', '0x549960', 'mov', f'{local}, eax', 'mov')
                    and f'byte ptr [{reg} + 0xe19]' in args,
                    'S getter and pointer',
                )
            found.append((fn, pc, line, value, base))
    require(not any(by.values()) and len(found) == 27, 'PE and C marker census')
    return found


def report(c, record, check):
    verify(c)
    out = table('7070 第三欄', 'C+1480', '分支 VA', 'C 賦值行')
    seen = set()
    for code, pc, line, store, value in classify(c):
        record('assist-kind', code, hx(pc), line, store, value, 2, 2, 0, 2)
        if value not in seen:
            seen.add(value)
            out.append(row(value, csv(TYPES[value]) if value else '其餘', hx(pc), store))
    require(len(seen) == 6, 'all third values')
    for fn in sorted({c.fn(n) for n in SAVED.values()}):
        writes = {
            pc: args
            for pc, op, args in c.asm(fn)
            if op == 'mov' and re.match(r'dword ptr \[\w+ \+ 0x5c8\], ', args)
        }
        require(set(writes) == {pc for pc, n in SAVED.items() if c.fn(n) == fn}, 'saved C+1480 writers')
        for pc, args in writes.items():
            line = SAVED[pc]
            witnesses(c, {line: '+ 1480) = '})
            record(
                'assist-saved',
                hx(fn),
                hx(pc),
                line,
                args.split(', ')[1],
                {0x4B82A6: '53F280', 0x4BB005: '53F280', 0x4C0B7A: '4C0CE3'}.get(pc, ''),
            )
    for a, b, d in product(range(2), repeat=3):
        local, site = override(22, a, b, d)
        record('assist-overwrite', 22, a, b, d, local, hx(site), kind(22), kind(local))
    sites = markers(c)
    rows = table('函式', '寫 0', '寫 1', '寫 2', '寫 3', '讀')
    for fn in sorted({f for f, *_ in sites}):
        group = defaultdict(list)
        for f, pc, line, value, base in sites:
            if fn == f:
                group[value].append(hx(pc))
                record(
                    'assist-byte',
                    hx(fn),
                    hx(pc),
                    line,
                    '讀' if value is None else '寫',
                    value,
                    hx(base),
                    '549960' if base else 'this',
                )
        rows.append(row(hx(fn), *(csv(group[n]) or '—' for n in (0, 1, 2, 3, None))))
    counts = Counter(v for _, _, _, v, _ in sites)
    document(
        'kind',
        '同一球的兩種分類：7070 的第三欄與計次的 byte',
        [
            [
                '## 先讀角色，再過跳表',
                '',
                '到期走到 L.v110 的兩處，`4E4FF7` 交 B+1372 兩次；`4E58BF` 先 0 再 B+1372。第三個實參都讀 **C+1480 的 DWORD**。三層均 `A2C027` 先轉碼，通過 [F 門](play-modes.md)才交三個 DWORD 到 `A2C13B`。',
                *out,
                '',
                '`assist-kind` 用基礎分 2。`A3D289` 減 23 後作 **unsigned** 比較，上表含 23…49，其他到 default。279 不會截成 23。本欄不是動作號、球員鍵、投籃值或封阻分類。另一個直接呼點在 `5457A4`，不在這個組合處。',
                '',
                '* `assist-saved` 只列所查函式的 11 個直接 DWORD 寫點。`4B82A6 / 4BB005` **先存**再呼 `53F280`。例局部碼 22、C+2414 開，餘 2 非零改局部 25，否則 23。若之後沒有改角色欄，這一筆的第三欄還是 0，不能按局部碼算 3。`assist-overwrite` 也試 +2415 和兩旗同開。',
                '* `4C0B7A` 先存，再於 33/48、+804 等多個條件過後才有 `4C0CE3` 改局部 41。例如已存 33 能對 5，不因後來用 41 自動變成 2。這裡不保證每個假設能出手。',
            ],
            [
                '## 再查 S+3609',
                '',
                f'從 .text 搜尋 disp32=3609、核函式界和 byte mov，與 C 中顯式 +3609 依函式及值配對。共 {len(sites) - counts[None]} 寫、{counts[None]} 讀。`assist-byte` 除初置和重設，均核前面的 `549960` 回值經同一堆疊欄回讀。這不是所有別名或間接清表的清單。',
                *rows,
                '',
                '例 `4BEBC0` 的先後在 C 和 PE 不同：L193271 的寫 2 排在 L193837 寫 3 之前，指令位置卻是 `4C3B38` 在 `4C2031` 之後。不是同次順著執行。**兩個讀點分開**：[離手、到期](assist-records.md)分別查這時的 byte，不是用前一筆紀錄反推。',
            ],
        ],
        check,
    )
