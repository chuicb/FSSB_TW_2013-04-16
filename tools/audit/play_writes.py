"""Which counter column actually changes? Pair PE read-modify-write sequences with C, not lexical order."""

import re
from collections import Counter, defaultdict
from typing import NamedTuple

from block_probe import CATCH, EMPTY, ENTRY, INSIDE, OUT
from block_route import dispatch
from board_context import Candidate
from client import instructions, publish, require, row, table
from creation_ui import csv, witnesses
from opening_probe import sites
from passing_probe import hx
from playdata import WATCH, cell, lookup

TABLES = {
    'play-lookups': 'target function callVA line',
    'play-writes': 'function col change loadVA editVA storeVA line counterLocal rowLocal',
    'play-paths': 'group no names armed target reason candidateRow offset watch map43 dropFour eventRow eventByte eventWatch',
}
LOOKUPS = {0x54C920: 16, 0x54C950: 5, 0x54C9A0: 9}
# In the same function multiple arms can touch the SAME column. These are pinned to independent gates.
BRANCH = {
    0x4F4651: 214624,
    0x4F48B0: 214687,
    0x4F4B69: 214734,
    0x50DDA3: 224695,
    0x50E063: 224760,
    0x500B05: 219783,
    0x501ED1: 219683,
    0x504BBC: 221070,
    0x5058E8: 221351,
}


class Store(NamedTuple):
    col: int
    change: int
    load: int
    edit: int
    pc: int
    base: str
    index: str


def increments(code):
    """Accept only two identical local-address computations surrounding a single byte add/sub."""
    for i, (pc, op, arg) in enumerate(code):
        if op != 'mov':
            continue
        m = re.fullmatch(r'(byte ptr \[(e[acd]x) \+ (e[acd]x) \+ ([2-8])\]), ([acd]l)', arg)
        if not m:
            continue
        mem, base, idx, disp, lo = m.groups()
        require(
            i >= 8 and [s[1:] for s in code[i - 8 : i - 5]] == [s[1:] for s in code[i - 3 : i]],
            f'address {pc:X}',
        )
        _, action, operand = code[i - 4]
        require(
            action in ('add', 'sub') and operand == f'{lo}, 1' and code[i - 5][1:] == ('mov', f'{lo}, {mem}'),
            f'adjust {pc:X}',
        )
        ix = re.fullmatch(rf'{idx}, byte ptr \[(ebp - \w+)\]', code[i - 3][2])
        origin = re.fullmatch(rf'{base}, dword ptr \[(ebp - \w+)\]', code[i - 1][2])
        require(
            code[i - 3][1] == 'movzx'
            and code[i - 2][1:] == ('imul', f'{idx}, {idx}, 7')
            and code[i - 1][1] == 'mov'
            and ix
            and origin,
            f'T + 7k {pc:X}',
        )
        yield Store(
            int(disp) - 2, 1 if action == 'add' else -1, code[i - 5][0], code[i - 4][0], pc, origin[1], ix[1]
        )


def join(c, fn):
    candidates = defaultdict(set)
    for line in range(c.line[fn], c.stops[fn]):
        m = re.fullmatch(r'\s*(\+\+|--)\*\(_BYTE \*\)\(\w+ \+ 7 \* \w+ \+ ([2-8])\);', c.lines[line])
        if m:
            candidates[int(m[2]) - 2, 1 if m[1] == '++' else -1].add(line)
    if fn == ENTRY:
        witnesses(c, {195188: 'result = v10[7 * v7 + 7] + 1;', 195189: 'v10[7 * v7 + 7] = result;'})
        candidates[5, 1].add(195189)
    for s in increments(c.asm(fn)):
        possibilities = candidates[s.col, s.change]
        if s.pc in BRANCH:
            line = BRANCH[s.pc]
        else:
            (line,) = possibilities
        require(line in possibilities, f'counter linkage L{line} {s.pc:X}')
        possibilities.remove(line)
        yield s, line
    require(not any(candidates.values()), f'unmatched C increments in {fn:X}')


def callers(c, record):
    refs = c.xrefs(set(LOOKUPS))
    funcs = sorted({c.fn_at(pc) for group in refs.values() for pc in group})
    by_fn = defaultdict(list)
    for target, expected in LOOKUPS.items():
        got = []
        for fn in funcs:
            calls = sites(c, fn, target)
            lines = [i for i in range(c.line[fn], c.stops[fn]) if f'sub_{target:X}(' in c.lines[i]]
            # For repeated calls to one lookup, first/second uses are pinned in verify().
            for pc, line in zip(calls, lines, strict=True):
                record('play-lookups', hx(target), hx(fn), hx(pc), line)
                by_fn[fn].append(pc)
                got.append(pc)
        require(got == refs[target] and len(got) == expected, f'{target:X} direct census')
    require(len(funcs) == 17, 'lookup callers')
    return by_fn


def verify(c):
    instructions(
        c,
        {
            0x4C6DF2: 'mov byte ptr [edx + 0x571], 0',
            0x4C6E00: 'cmp dword ptr [0x11b6aec], 0',
            0x4C6E14: 'mov ecx, dword ptr [eax + 0xe20]',
            0x4C6E42: 'call eax',
            0x4C711C: 'call 0x4e89b0',
            0x4C7125: 'je 0x4c7136',
            0x4C712D: 'add cl, 1',
            0x4C7133: 'mov byte ptr [edx + 1], cl',
            0x4C713A: 'je 0x4c7149',
            0x4C7141: 'add cl, 1',
            0x4C7147: 'mov byte ptr [edx], cl',
            0x4E8D0F: 'cmp dword ptr [ecx + 0x6d0], 1',
            0x4E8D6E: 'call 0x4cbf20',
            0x4E8D78: 'je 0x4e8e20',
            0x4E8E20: 'cmp dword ptr [0x11b6aec], 0',
            0x4E8E38: 'mov edx, dword ptr [ecx + 0xe20]',
            0x4E8E6C: 'call 0x54c920',
            0x4E8E78: 'je 0x4e8ed5',
            0x4E8E84: 'movzx edx, byte ptr [ecx + eax + 2]',
            0x4E8E8B: 'jle 0x4e8ed5',
            0x4E8E9B: 'sub dl, 1',
            0x4E8ECE: 'mov byte ptr [ecx + 0x571], 1',
            0x53EC29: 'cmp dword ptr [ebp + 8], 0xb',
            0x53EC38: 'call 0x43e160',
            0x53EC40: 'cmp eax, -1',
            0x53EC43: 'je 0x53ec49',
            0x53EC45: 'mov al, 1',
            0x53EC49: 'xor al, al',
            0x4F1EB2: 'mov ecx, dword ptr [eax + 0x5dc]',
            0x4F1EC1: 'mov cl, byte ptr [eax + 0x5e5]',
            0x4F1ED5: 'cmp dword ptr [0x11b6aec], 0',
            0x4F1EEF: 'mov eax, dword ptr [edx + 0xe20]',
            0x4F1F27: 'call 0x54c920',
            0x4F1F3C: 'call 0x53ec20',
            0x4F1F46: 'je 0x4f230a',
            0x4F1FF7: 'call 0x54c920',
            0x4F2C07: 'call 0x4cbf20',
            0x4F2C19: 'mov dword ptr [ecx + 0x6d0], 1',
            0x4F2D3C: 'jne 0x4f30b0',
            0x4F2D48: 'cmp dword ptr [eax + 0x6d0], 0',
            0x4F2D4F: 'je 0x4f2d75',
            0x4F2D55: 'je 0x4f2d75',
            0x4F8406: 'call 0x54c920',
            0x4F84CF: 'call 0x54c920',
            0x4FC92D: 'call 0x54c920',
            0x4FC9F6: 'call 0x54c920',
            0x4FFE18: 'mov ecx, dword ptr [eax + 0x5dc]',
            0x4FFE27: 'mov cl, byte ptr [eax + 0x5e5]',
            0x500313: 'cmp dword ptr [ebp - 0x5c], 0x12',
            0x500319: 'jmp 0x50032f',
            0x500327: 'call 0x54c920',
            0x500ACC: 'call 0x4cbf20',
            0x500AD6: 'je 0x501e2a',
            0x500AE3: 'je 0x500b09',
            0x500B09: 'cmp dword ptr [0x11b6a48], 0',
            0x501E84: 'call 0x4cbf20',
            0x501EA1: 'je 0x5021cf',
            0x501EAE: 'je 0x501ed5',
            0x504B83: 'call 0x4cbf20',
            0x504B8D: 'je 0x505841',
            0x504B9A: 'je 0x504bc0',
            0x50589B: 'call 0x4cbf20',
            0x5058B8: 'je 0x505be1',
            0x5058C5: 'je 0x5058ec',
            0x50DC45: 'cmp dword ptr [eax + 0x6d0], 1',
            0x50DD0B: 'call 0x54c920',
            0x50DD27: 'call 0x54c9a0',
            0x50DD64: 'call 0x54c950',
            0x50DEFC: 'cmp dword ptr [eax + 0x6d0], 3',
            0x50DFC4: 'call 0x54c920',
            0x50DFE0: 'call 0x54c9a0',
            0x50E01D: 'call 0x54c950',
        },
    )
    witnesses(
        c,
        {
            195028: '*(this + 1393) = 0;',
            195030: 'sub_549960() + 3616',
            195199: '++v10[1];',
            195204: '++*v10;',
            209821: 'v11 == 11 && sub_43DAE0(v13)',
            209845: 'sub_4CBF20(v9, 1) != 0',
            209876: '7 * v6 + 2) != 0',
            209889: '5,',
            213790: 'sub_54C920(v3, v14)',
            213792: 'sub_53EC20(11, v178)',
            213804: 'sub_54C920(v4, v15)',
            214144: '1744) != 0 && v158 != 0',
            214621: '1744) == 2',
            214684: '1744) == 7',
            214731: '1744) == 8',
            216547: 'sub_54C920(v5, v28)',
            216561: 'sub_54C920(v6, v29)',
            218150: 'sub_54C920(v5, v26)',
            218164: 'sub_54C920(v6, v27)',
            219472: 'v212 != 18',
            219669: 'sub_4CBF20(v192, 1) == 0',
            219680: 'v163 != 0',
            219784: 'dword_11B6A48 == 0',
            220322: 'v122 = *(_BYTE *)(*(_DWORD *)(a2 + 40) + 1509);',
            220420: 'sub_54C950(v8, v19)',
            221067: 'sub_4CBF20(v130, 1) != 0',
            221348: 'v113 != 0',
            221960: 'v249 != 18',
            223160: 'v232 == 11',
            223163: 'sub_54C920(v5, v28)',
            223168: 'sub_54C9A0(v6, v28)',
            224666: '1744) == 1',
            224724: '1744) == 3',
        },
    )


def paths(mapping, motions, book, plus, record):
    """A candidate row is not proof of a store. Do not infer from the event lookup for group 18."""
    rows = table('對手', '入口', '去向', '候選 k', 'j=0', '序號', 'D 可減', '通知 k', 'j=6')
    selected = {
        (7, 18),
        (7, 20),
        (11, 1),
        (11, 3),
        (11, 6),
        (11, 45),
        (11, 53),
        (11, 67),
        (11, 143),
        (11, 147),
        (12, 5),
        (18, 14),
        (18, 20),
    }
    for g, n in sorted(
        {pair for pair in motions if pair[0] in (11, 12, 18)} | {(7, 18), (7, 19), (7, 20), (11, 4)}
    ):
        armed = g != 7
        route = dispatch(Candidate(2, g, n, armed), book.classes)
        target = route.target
        earlier = g == 11 and n in book.mapping
        later = lookup(mapping, g, n)
        k = (0 if g == 18 else later) if not earlier and target in plus else None
        offset = cell(k) if k is not None else None
        code = WATCH.index(offset) + 1 if offset in WATCH else None
        candidate = g == 11 and n in book.four
        other = cell(later, 6)
        require(other not in WATCH, 'column six')
        record(
            'play-paths',
            g,
            n,
            csv(q.name for q in motions.get((g, n), ())),
            int(armed),
            hx(target),
            route.reason,
            k,
            offset,
            code,
            int(earlier),
            int(candidate),
            later,
            other,
            None,
        )
        if (g, n) in selected:
            rows.append(
                row(
                    f'{g}:{n}',
                    route.reason,
                    hx(target) or '—',
                    k if k is not None else '—',
                    offset or '—',
                    code or '—',
                    int(candidate),
                    later,
                    other,
                )
            )
    require(EMPTY not in plus and ENTRY not in plus, 'no default j0 write')
    return rows


def report(c, mapping, motions, book, record, check):
    verify(c)
    groups = callers(c, record)
    columns = table('函式', '查表呼叫', *(f'j={j}' for j in range(7)))
    counts = Counter()
    stores = {}
    positive = set()
    for fn, refs in sorted(groups.items()):
        cols = [[] for _ in range(7)]
        for s, line in join(c, fn):
            stores[s.pc] = s
            counts[s.col, s.change] += 1
            if s.col == 0 and s.change == 1:
                positive.add(fn)
            record(
                'play-writes', hx(fn), s.col, s.change, hx(s.load), hx(s.edit), hx(s.pc), line, s.base, s.index
            )
            cols[s.col].append(('−' if s.change < 0 else '') + hx(s.pc))
        columns.append(row(hx(fn), csv(map(hx, sorted(refs))), *(csv(col) or '—' for col in cols)))
    require(BRANCH.keys() <= stores.keys() and counts[0, -1] == 1 and counts[6, 1] == 5, 'known repeated arms')
    require(positive == groups.keys() - {ENTRY, CATCH, INSIDE, OUT}, 'j=0 writers')
    routes = paths(mapping, motions, book, positive, record)
    publish(
        'play-writes.md',
        [
            '# 封阻計次的七欄：先欄號，再看列',
            '',
            '[跨版判讀](../legacy.md) · [動作對列](playdata.md) · [事件與算例](block-records.md) · [路由](block-route.md) · [第二下](block-second.md) · [工具](../../tools/audit/play_writes.py)',
            '',
            '## 哪裡改了一個 byte',
            '',
            f'`54C920`、`54C950`、`54C9A0` 的 30 個直接呼叫分布於 {len(groups)} 個函式。在這些函式中，配到 {len(stores)} 次 `T[2 + 7k + j]` 的讀、加減 1、寫回。**只有 j=0 可能改到 7034 所看十四格。** 這欄有 {counts[0, 1]} 處加、1 處減；j=6 五處都加。下表是寫指令 VA，減量另加負號。',
            *columns,
            '',
            '* `play-lookups` 查 E8，`play-writes` 查不同指令。認相同的 T 及 k 堆疊欄、前後兩次乘 7、相同位移、同一低 byte。C 依函式、欄、正負配對；同欄重複者用分支識別。例 `4FFD50` 的主判過 `500B05` 在 C L219783，補判過 `501ED1` 卻排在 L219683。',
            '* `4C6CE0` 的 `4C6DF2` 先清 C+1393。`4C7113` 是已離手或未備支的 j=5；無人時 `4C7133` 另加 T+1，共同出口 `4C7147` 加 T+0。後兩者也要有表，但**不在**七欄統計。',
            '* `4E8B50` 再按 D：值 1、對手符合後，`4E8D6E` 判敗才到 `4E8E20`。6AEC、S+3616、T 都有，再查組 11 對手號；j=0 原 byte 非零，`4E8EA8` 減 1，`4E8EC7` 加到同列 j=1，置 C+1393。這是有條件的計次調整，不是直接改 7034。',
            '',
            '## 同一號的兩次查表',
            '',
            '`play-paths` 左邊給 [4C6CE0](block-route.md) 已找到對手，11/12/18 設已備、7 設未備；右邊另給 [4F4300 或 50DC30](block-records.md) 的計次支恰好仍讀同一對。表只列靜態候選，**不保證**動作能發起、達到時間門、通過抽值、取得表或同一端能做兩邊。',
            *routes,
            '',
            '* 空白或 — 不等於列 0。只有入口去向有 j=0 加法、且未先被 43E160 對映分流才列候選。`11:4` 無選名，只作對照。`11:53` 等類 0 雖有初值映射，並未進該加法。`D 可減` 只查對手是否為組 11 且在 `43DAE0` 名單內。',
            '* 組 18 若進 `4FFD50` 或 `5060C0`，L219472、221960 略過查號，這兩處先用列 0；通知則走 `54C950`。組 7 的 18、19 早一步已可由 `502840` 查到列 12，20 轉查 11:64。',
            '* `11:143` 分類 2 → `4F1DA0`，`53EC20` 對它不成立。若另一次防守實際走到 `4F2D48`，值非零、有表才 `4F2D71` 加 T+534。**改成 143 本身沒有證實發生這次加法。**',
        ],
        check,
    )
    return stores
