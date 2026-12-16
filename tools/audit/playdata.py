"""Two distinct stores: per-motion byte counters, and fourteen last-seen DWORDs on the Game layer."""

import re
from collections import defaultdict
from typing import NamedTuple

from client import instructions, publish, require, row, table
from creation_ui import csv, witnesses
from opening_probe import census
from passing_probe import hx
from wire import integer

TABLES = {
    'play-init': 'ordinal group no byte row pc line replaced',
    'play-map': 'group no byte row col0 col6 watch class stores names calls Clines',
    'play-watch': 'code index row offset readVA compareVA equalVA writeVA codeVA compareLine writeLine g11 g12',
}
BASES = {11: 3208, 12: 3403}
LIMITS = {11: 195, 12: 28}
# Verified below against all 14 compare *and* update blocks, not sorted numerically.
WATCH = (352, 520, 506, 282, 541, 534, 485, 408, 555, 114, 163, 527, 86, 121)
EMPTY = (0,) * len(WATCH)


class Selection(NamedTuple):
    code: int
    after: tuple


def select(data, before):
    """A3E120. Stable byte readings and a valid 14-element vector. Compare all 32 bits, not just AL."""
    require(len(before) == len(WATCH) and all(0 <= v <= 0xFFFFFFFF for v in before), '14 DWORDs')
    require(len(data) > max(WATCH), 'short counter table')
    for i, offset in enumerate(WATCH):
        value = data[offset]
        require(0 <= value <= 255, 'counter byte')
        if value != before[i]:
            return Selection(i + 1, (*before[:i], value, *before[i + 1 :]))
    return Selection(0, tuple(before))


def cell(k, j=0):
    require(0 <= k < 83 and 0 <= j < 7, 'play table row/column')
    return 2 + 7 * k + j


def lookup(mapping, group, no):
    """The group choices at 4F4300. Limit itself reads the next table's initialized first byte."""
    require(0 <= no <= 255, 'motion byte')
    if group in BASES:
        limit = LIMITS[group]
        if no == limit:
            return 0  # +3403 / +3431, both zero after 54C1D0 and 54C7B0
        return mapping[group, no if no < limit else 0]
    if group == 18 or (group == 7 and no in (18, 19, 20)):
        if no in (20, 42):
            return mapping[11, 64 if no == 20 else 142]
        return 12
    return 0


class Init(NamedTuple):
    offset: int
    value: int
    pc: int
    line: int


def initializers(c):
    """141 immediate byte stores after the two zeroing loops. Check the paired reload of this."""
    fn = 0x54C1D0
    stores = []
    code = c.asm(fn)
    for i, (pc, op, arg) in enumerate(code):
        if pc < 0x54C22A:  # register-indexed zeroing loops, checked separately
            continue
        m = re.fullmatch(r'byte ptr \[(e[acd]x) \+ (0x[0-9a-f]+)\], (\w+)', arg)
        if not m:
            continue
        require(op == 'mov' and code[i - 1][1:] == ('mov', m[1] + ', dword ptr [ebp - 0xc]'), hx(pc))
        stores.append((pc, int(m[2], 16), integer(m[3])))
    listed = []
    for n in range(c.line[fn], c.stops[fn]):
        if m := re.fullmatch(r'  \*\(this \+ (\d+)\) = (\d+);', c.lines[n]):
            listed.append((n, int(m[1]), int(m[2])))
    require(len(stores) == len(listed) == 141, 'motion counter initializers')
    for (pc, offset, k), (line, addr, value) in zip(stores, listed, strict=True):
        require((offset, k) == (addr, value), f'counter map {pc:X} L{line}')
        yield Init(offset, k, pc, line)


def apply(stores):
    mapping = {(g, n): 0 for g, limit in LIMITS.items() for n in range(limit)}
    history = defaultdict(list)
    for store in stores:
        g = 11 if store.offset < BASES[12] else 12
        key = g, store.offset - BASES[g]
        require(key in mapping and 0 <= store.value < 83, 'row map initializer')
        history[key].append(store)
        mapping[key] = store.value
    return mapping, history


def immediate(reg, i):
    if not i:
        return 'xor', f'{reg}, {reg}'
    return 'mov', f'{reg}, ' + (str(i) if i < 10 else hex(i))


def watch_arm(i, offset, end):
    """Exact PE sequence for one test. A match skips the store. The last arm falls through."""
    arm = [
        ('mov', 'eax, dword ptr [ebp - 8]'),
        ('movzx', f'ecx, byte ptr [eax + {offset:#x}]'),
        immediate('edx', i),
        ('shl', 'edx, 2'),
        ('mov', 'eax, dword ptr [ebp - 0x18]'),
        ('mov', 'eax, dword ptr [eax + 0x4f4]'),
        ('cmp', 'ecx, dword ptr [edx + eax]'),
        ('je', hex(end)),
        ('mov', 'ecx, dword ptr [ebp - 8]'),
        ('movzx', f'edx, byte ptr [ecx + {offset:#x}]'),
        immediate('eax', i),
        ('shl', 'eax, 2'),
        ('mov', 'ecx, dword ptr [ebp - 0x18]'),
        ('mov', 'ecx, dword ptr [ecx + 0x4f4]'),
        ('mov', 'dword ptr [eax + ecx], edx'),
        immediate('edx', i + 1),
        ('mov', 'word ptr [ebp - 4], dx'),
    ]
    if i < len(WATCH) - 1:
        arm.append(('jmp', '0xa3e548'))
    return arm


def priority(c):
    fn = 0xA3E120
    code = c.asm(fn)
    start = next(i for i, item in enumerate(code) if item[0] == 0xA3E140)
    tests = [n for n in range(c.line[fn], c.stops[fn]) if 'if ( v3[' in c.lines[n]]
    writes = [n for n in range(c.line[fn], c.stops[fn]) if '= v3[' in c.lines[n]]
    require(len(tests) == len(writes) == len(WATCH), 'C comparison cascade')
    for i, (offset, line, store) in enumerate(zip(WATCH, tests, reversed(writes), strict=True)):
        last = i == len(WATCH) - 1
        field = '*(_DWORD *)*(this + 317)' if not i else f'*(_DWORD *)(*(this + 317) + {4 * i})'
        sign = '!=' if last else '=='
        require(
            c.lines[line].strip() == f'if ( v3[{offset}] {sign} {field} )'
            and c.lines[store].strip() == f'{field} = v3[{offset}];'
            and c.lines[store + 1].strip() == f'return {i + 1};',
            f'first difference L{line}',
        )
        stop = start + (17 if last else 18)
        end = code[stop][0]
        arm = code[start:stop]
        require([s[1:] for s in arm] == watch_arm(i, offset, end), f'first difference PE {arm[0][0]:X}')
        k, j = divmod(offset - 2, 7)
        require(j == 0 and cell(k) == offset, 'watched column')
        yield (
            i + 1,
            i,
            k,
            offset,
            hx(arm[1][0]),
            hx(arm[6][0]),
            hx(end),
            hx(arm[14][0]),
            hx(arm[15][0]),
            line,
            store,
        )
        start = stop
    require(code[start][0] == 0xA3E548, 'return join')


def verify(c):
    census(
        c,
        {
            0x54C040: (0x5499AE,),
            0x54C1D0: (0x54C111,),
            0x54C7B0: (0x54C119,),
            0x54CA20: (0x54C109, 0xA0CBCC),
            0x54CB00: (0x54CA71, 0x54CAA3),
            0x54CC20: (0xA2B8FF,),
            0xA0A4D0: (0x59B695, 0x978A6B, 0x985069),
            0xA3E120: (0xA2C52A,),
        },
    )
    instructions(
        c,
        {
            0x549985: 'cmp dword ptr [0x11a8f9c], 0',
            0x5499D5: 'mov eax, dword ptr [0x11a8f9c]',
            0x54C074: 'mov dword ptr [0x11a8f9c], ecx',
            0x54C084: 'mov dword ptr [edx], 0x107f828',
            0x54C08D: 'mov dword ptr [eax + 4], 0',
            0x54CA4B: 'cmp dword ptr [eax + 4], 0',
            0x54CA51: 'push 0x2f0',
            0x54CA98: 'mov dword ptr [eax + 4], ecx',
            0x54CACF: 'mov dword ptr [eax + 0xe20], 1',
            0x54CB1E: 'push 0x245',
            0x54CB23: 'push 0',
            0x54CB28: 'add eax, 2',
            0x54CB2C: 'call 0xfe0cb8',
            0x54C1EB: 'cmp dword ptr [ebp - 4], 0xc3',
            0x54C1F2: 'jge 0x54c203',
            0x54C1FA: 'mov byte ptr [ecx + 0xc88], 0',
            0x54C215: 'cmp dword ptr [ebp - 8], 0x1c',
            0x54C219: 'jge 0x54c22a',
            0x54C221: 'mov byte ptr [eax + 0xd4b], 0',
            0x54C7DA: 'mov byte ptr [ecx + 0xd67], 0',
            0x54C92B: 'cmp eax, 0xc3',
            0x54C930: 'jle 0x54c936',
            0x54C932: 'mov byte ptr [ebp + 8], 0',
            0x54C93D: 'mov al, byte ptr [edx + ecx + 0xc88]',
            0x54C9AB: 'cmp eax, 0x1c',
            0x54C9AE: 'jle 0x54c9b4',
            0x54C9B0: 'mov byte ptr [ebp + 8], 0',
            0x54C9BB: 'mov al, byte ptr [edx + ecx + 0xd4b]',
            0x54C95F: 'cmp byte ptr [ebp - 8], 0x14',
            0x54C963: 'je 0x54c96d',
            0x54C965: 'cmp byte ptr [ebp - 8], 0x2a',
            0x54C969: 'je 0x54c973',
            0x54C96D: 'mov byte ptr [ebp + 8], 0x40',
            0x54C973: 'mov byte ptr [ebp + 8], 0x8e',
            0x54C979: 'mov al, 0xc',
            0x54C984: 'mov al, byte ptr [edx + ecx + 0xc88]',
            0x54CD32: 'cmp dword ptr [ebp - 4], 0x53',
            0x54CD4E: 'cmp dword ptr [ebp - 8], 7',
            0x54CD5B: 'imul edx, edx, 7',
            0x54CD64: 'add ecx, dword ptr [eax + 4]',
            0x54CD67: 'movzx edx, byte ptr [edx + ecx + 2]',
            0x54CD6E: 'jle 0x54cde2',
            0x54CD7C: 'mov byte ptr [edx + ecx*4 + 8], 2',
            0x54CD90: 'mov byte ptr [edx + ecx*4 + 9], al',
            0x54CDA3: 'mov byte ptr [eax + edx*4 + 0xa], cl',
            0x54CDC9: 'mov byte ptr [eax + ecx*4 + 0xb], dl',
            0xA0A859: 'add eax, 0x4f4',
            0xA0A85E: 'mov dword ptr [ebp - 0x260], eax',
            0xA0A873: 'mov ecx, dword ptr [ebp - 0x260]',
            0xA0A879: 'call 0x554a30',
            0x554A3A: 'mov dword ptr [eax], 0',
            0x554A43: 'mov dword ptr [ecx + 4], 0',
            0x554A4D: 'mov dword ptr [edx + 8], 0',
            0x47DFD4: 'add eax, 4',
            0x47DFDA: 'mov dword ptr [ecx + 4], eax',
            0x47DFF7: 'mov edx, dword ptr [ebp + 8]',
            0x47DFFE: 'mov ecx, dword ptr [eax + 4]',
            0x47E009: 'call 0x45edb0',
            0x47E017: 'add ecx, 4',
            0x47E01D: 'mov dword ptr [edx + 4], ecx',
            0x45EDC8: 'mov eax, dword ptr [edx]',
            0x45EDCA: 'mov dword ptr [ecx], eax',
            0xA0B43A: 'add edx, 0x4f4',
            0xA0B461: 'jne 0xa0b4e2',
            0xA0B4DD: 'call 0x439850',
            0xA0B4E2: 'mov dword ptr [ebp - 0x10], 0',
            0xA0B4EE: 'add edx, 1',
            0xA0B4F4: 'cmp dword ptr [ebp - 0x10], 0xe',
            0xA0B4F8: 'jge 0xa0b51e',
            0xA0B4FA: 'mov dword ptr [ebp - 0x1a8], 0',
            0xA0B504: 'lea eax, [ebp - 0x1a8]',
            0xA0B50A: 'push eax',
            0xA0B511: 'add ecx, 0x4f4',
            0xA0B517: 'call 0x47df50',
            0xA0B51C: 'jmp 0xa0b4eb',
            0xA0B68D: 'add ecx, 0x4f4',
            0xA0B693: 'call 0x556690',
            0xA0B71F: 'add ecx, 0x4f4',
            0xA0B72F: 'call 0x439980',
            0xA3E126: 'mov dword ptr [ebp - 0x18], ecx',
            0xA3E129: 'call 0x549960',
            0xA3E134: 'mov ecx, dword ptr [eax + 4]',
            0xA3E137: 'mov dword ptr [ebp - 8], ecx',
            0xA3E13A: 'xor edx, edx',
            0xA3E13C: 'mov word ptr [ebp - 4], dx',
            0xA3E548: 'mov ax, word ptr [ebp - 4]',
            0xA3E54F: 'ret',
        },
    )
    witnesses(
        c,
        {
            253274: "&CLogicPlayDataSystem::`vftable'",
            253288: 'sub_54CA20(this);',
            253289: 'sub_54C1D0((_BYTE *)this);',
            253290: 'sub_54C7B0((_BYTE *)this);',
            253324: 'i < 195',
            253325: 'i + 3208) = 0;',
            253326: 'j < 28',
            253327: 'j + 3403) = 0;',
            253478: 'i + 3431) = 0;',
            253516: 'a2 > 0xC3u',
            253518: 'a2 + 3208',
            253536: 'v3 + 3208',
            253542: 'a2 > 0x1Cu',
            253544: 'a2 + 3403',
            253599: 'memset(this + 2, 0, 0x245u);',
            253655: 'i < 83',
            253657: 'j < 7',
            253659: '7 * i + *(_DWORD *)(a1 + 4) + j + 2',
            813451: 'v49[317] != v49[318]',
            813461: 'n < 14',
            813463: 'v83 = 0;',
            813464: 'sub_47DF50(v49 + 317, &v83);',
            813519: 'sub_556690((int)this + 1268);',
            813531: 'sub_439980((int)this + 1268);',
            834930: 'v3 = *(unsigned __int8 **)(sub_549960() + 4);',
            834931: 'v4 = 0;',
            835041: 'return v4;',
        },
    )


def report(c, motions, book, record, check):
    verify(c)
    stores = list(initializers(c))
    mapping, history = apply(stores)
    require(
        [key for key, seq in history.items() if len(seq) > 1] == [(11, 46)] and mapping[11, 46] == 41,
        'last store wins',
    )
    require(
        mapping[12, 0] == 0 and not any('*(this + 3431) =' in s for s in c.body(0x54C7B0)), 'adjacent zeros'
    )
    sequence = list(priority(c))
    watched = {k: code for code, _, k, *_ in sequence}
    require(len(watched) == 14, 'distinct watched rows')
    for i, s in enumerate(stores, 1):
        group = 11 if s.offset < BASES[12] else 12
        no = s.offset - BASES[group]
        record('play-init', i, group, no, s.offset, s.value, hx(s.pc), s.line, int(s != history[group, no][-1]))
    mapping_rows = table('組:號', '選名', '封阻類', '列 k', 'j=0', 'j=6', '序號', '設列 VA')
    by_row = defaultdict(list)
    for (g, n), k in sorted(mapping.items()):
        positions = csv(hx(s.pc) for s in history.get((g, n), ()))
        options = motions.get((g, n), ())
        names = csv(q.name for q in options)
        cls = book.classes.get(n) if g == 11 else None
        code = watched.get(k)
        by_row[k, g].append(n)
        record(
            'play-map',
            g,
            n,
            BASES[g] + n,
            k,
            cell(k),
            cell(k, 6),
            code,
            cls,
            positions,
            names,
            csv(hx(q.va) for q in options),
            csv(q.line for q in options),
        )
        if (g == 11 and n in (1, 3, 6, 45, 46, 67, 130, 143, 147)) or (g == 12 and n == 5):
            mapping_rows.append(
                row(
                    f'{g}:{n}',
                    names,
                    cls if cls is not None else '—',
                    k,
                    cell(k),
                    cell(k, 6),
                    code or '—',
                    positions or '初值',
                )
            )
    order = table('序號', '列 k', 'T+', '比較', '相等去', '回寫', 'C 比／寫', '11 號', '12 號')
    for entry in sequence:
        code, _, k, offset, _, cmp, jump, write, _, cl, wl = entry
        numbers = [csv(by_row[k, g]) for g in (11, 12)]
        record('play-watch', *entry, *numbers)
        order.append(row(code, k, offset, cmp, jump, write, f'{cl} / {wl}', *(v or '—' for v in numbers)))
    publish(
        'playdata.md',
        [
            '# 7034 的兩個 bytes：找第一格不同的值',
            '',
            '[跨版判讀](../legacy.md) · [三層送點](play-modes.md) · [事件與算例](block-records.md) · [工具](../../tools/audit/playdata.py)',
            '',
            '## 來源與快照是兩個物件',
            '',
            '* `S = 549960()`，`54C040` 寫 `107F828`（C L253274 的 `CLogicPlayDataSystem`），`T = DWORD[S+4]`。`54CA20` 有指標就重用，否則配置 752 B。`54CB00` 在 T+2 清 `0x245 = 83 × 7` bytes。此處假定配置成功、指標有效。',
            '* `54CC20` 的 `54CD32–54CDC9` 在這一區依序看 `T[2 + 7k + j]`，非零才另列 `(2,k,j,值)` 到 S+8 起的四位元組列。這一點獨立確認 83 列、每列 7 欄，**不是 7034 複製七欄**。',
            '* `D = DWORD[L+1268]`，L 是邏輯層。`A0A4D0` 的 `A0A879 → 554A30` 先清向量三欄，L813450–813465 處理舊範圍後循環 14 次，每次把零交 `47DF50`（`45EDB0` 複製 DWORD、尾指標加 4）；`A0B620` L813518–813531 有清理。這不是 T 的重設。`A3E120` 以 `4i` 讀寫 D 的第 i 個 DWORD。',
            '',
            '## 每次最多更新一格',
            '',
            '`A2C52A` 是 `A3E120` 唯一核到的直接呼叫。`A3E13A` 先備 0。依下表的比較順序，**零擴展 byte** 和整個 DWORD 比；不同才再讀一次 byte、覆寫該 DWORD，回傳 `i+1` 到 AX。全相等回 0。C 在 L834958 對末格反寫條件，回寫列按相反次序排；表序取自 PE 的相等跳轉。',
            *order,
            '',
            '14 個位移全部是 `j=0`。序號不是列號、動作號、變化量或新值。`play-watch` 的 11／12 欄只反查初始化表，**不保證**對應的判定器走寫入支；`play-map` 看完整清零範圍和 [實際選名](motions.md)。',
            '',
            '## 哪個號落哪一列',
            '',
            '`54C1D0` 先清 S+3208 起 195 B、+3403 起 28 B，再按 L253328–253468 的 141 筆直接寫入設定。`play-init` 保留覆寫：11:46 在 `54C309` 設 11，`54C4C1` 改成 41。`play-map` 用最後值。表內位移相對 T，封阻類只列組 11 的 [43E000 分類](block-route.md)。',
            *mapping_rows,
            '',
            '* `54C920`／`54C9A0` 對 byte **大於** 195／28 才改查號 0。恰等會讀相鄰表第一格（+3403／+3431，初始化後均零）；不因此新增有效動作。',
            '* `4F4300` 的對手組 18 或組 7 的 18/19/20 另走 `54C950`：20 改查 11:64，42 改查 11:142，其餘直接回列 12。這個分支不是一般 11／12 表的反查。',
        ],
        check,
    )
    return mapping
