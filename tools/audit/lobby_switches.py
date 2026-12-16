"""Recover the paired button setters of 71F650 and 7206B0, retaining shared C lines."""

import re
from collections import Counter, defaultdict
from typing import NamedTuple

from client import instructions, require, row, table
from creation_ui import csv
from lobby_panel import CHILDREN

NORMAL = 0x71F650
OTHER = 0x7206B0
MEMBERS = range(292, 344, 4)
TABLES = {
    'lobby-setters': 'function phase pc Cline member child vbyte value',
    'lobby-buttons': 'function tab mode alt G4760 G5708 effective on off untouched nonzeroClassic nonzeroShowtime',
}
# First instruction in each block, ordered by PE location. The C listing shares some tails.
BLOCKS = {
    NORMAL: {
        0x71F762: 'clear',
        0x71FB22: 'direct',
        0x71FB90: 'ordinary',
        0x71FC92: 'options3',
        0x71FCCC: 'options',
        0x71FD25: 'm1',
        0x71FEA4: 'm2',
        0x720023: 'm5',
        0x7201D2: 'm6',
        0x720381: 'm9',
        0x720500: 'm10',
    },
    OTHER: {0x72071D: 'clear', 0x7208B3: 'even', 0x720923: 'odd'},
}


class Setter(NamedTuple):
    phase: str
    pc: int
    line: int
    member: int
    slot: int
    value: int


def normalize(m):
    return m - 2 if m in (3, 4, 7, 8, 11, 12) else m


def child(member):
    require(member in MEMBERS, 'button member')
    return CHILDREN[(member - 236) // 4]


def pe_calls(c, fn):
    code = c.asm(fn)
    for i, (pc, op, arg) in enumerate(code):
        if (op, arg) != ('call', 'eax'):
            continue
        m = re.fullmatch(r'eax, dword ptr \[edx \+ 0x(20|24)\]', code[i - 1][2])
        if not m:
            continue
        j = i - (8 if code[i - 2][1:] == ('mov', 'ecx, eax') else 7)
        at, op, x = code[j]
        require(op == 'push' and x in ('0', '1'), f'{pc:X}: setter argument')
        members = [
            int(k, 16)
            for _, o, z in code[j + 1 : i - 1]
            if o == 'mov'
            for k in re.findall(r'\[e.x \+ (0x1[0-9a-f]{2})\]', z)
        ]
        require(
            len(members) == 2 and members[0] == members[1] and members[0] in MEMBERS, f'{pc:X}: button receiver'
        )
        phase = BLOCKS[fn][max(k for k in BLOCKS[fn] if k <= at)]
        yield phase, pc, members[0], int(m[1], 16), int(x)


def setters(c, fn):
    lines = defaultdict(list)
    for i in range(c.line[fn], c.stops[fn]):
        m = re.search(r'\(this \+ (\d+)\) \+ (32|36)\)\)\(\*\(_DWORD \*\)\(this \+ \1\), ([01])\);', c.lines[i])
        if m:
            member, slot, value = map(int, m.groups())
            if fn == NORMAL:
                if i < 473464:
                    roles = ['clear']
                elif i < 473522:
                    roles = [
                        {324: 'ordinary', 328: 'direct', 332: 'direct', 336: 'options', 340: 'options3'}[member]
                    ]
                elif i < 473540:
                    roles = ['m1']
                elif i < 473557:
                    roles = ['m2', 'm10']
                elif i < 473570:
                    roles = ['m5']
                elif i < 473581:
                    roles = ['m6']
                elif i < 473593:
                    roles = ['m5', 'm6']
                else:
                    roles = ['m9']
            else:
                roles = ['clear' if i < 473644 else 'even' if i < 473653 else 'odd']
            for role in roles:
                lines[role, member, slot, value].append(i)
    result = []
    for role, pc, member, slot, value in pe_calls(c, fn):
        key = (role, member, slot, value)
        require(len(lines[key]) == 1, f'{pc:X}: C setter {key}')
        result.append(Setter(role, pc, lines.pop(key)[0], member, slot, value))
    require(not lines and len(result) == (112 if fn == NORMAL else 22), 'paired buttons')
    for left, right in zip(result[::2], result[1::2], strict=True):
        require(
            left.phase == right.phase
            and left.member == right.member
            and left.value == right.value
            and {left.slot, right.slot} == {32, 36},
            'paired states',
        )
    return result


def phases(tab, m, a, g4760, g5708):
    if g5708 == 1:
        return ['clear'] + (['odd' if a % 2 else 'even'] if a in range(4) else [])
    mode = normalize(m)
    if mode == 0:
        return ['clear']
    direct = tab == 1 and g4760 in (0, 1)
    result = ['clear', 'direct' if direct else 'ordinary']
    if g4760 != 2:
        result.append('options3' if direct else 'options')
    if mode in (1, 2, 5, 6, 9, 10):
        result.append(f'm{mode}')
    return result


def apply(sites, active):
    """Final arguments in this invocation. Absence is not a zero."""
    state = {}
    for x in sites:
        if x.phase not in active:
            continue
        if x.phase in ('m5', 'm6') and x.member in (316, 320) and (x.member == 320) != ('direct' in active):
            continue
        state[x.member] = x.value
    return state


def audit(c, w, z, record):
    instructions(
        c,
        {
            0x71F6AF: 'jmp 0x71f762',
            0x71F70A: 'jmp 0x71f762',
            0x71F74B: 'mov dword ptr [ecx + 0x23c], 0',
            0x71F758: 'mov dword ptr [edx + 0x244], 0',
            0x71FA7E: 'je 0x71fd02',
            0x71FA87: 'cmp dword ptr [ecx + 0x284], 1',
            0x71FA8E: 'jne 0x71fb90',
            0x71FAB3: 'mov ecx, dword ptr [eax + 0x1298]',
            0x71FAC0: 'je 0x71faf4',
            0x71FAEE: 'jne 0x71fb90',
            0x71FB13: 'mov ecx, dword ptr [eax + 0x164c]',
            0x71FB20: 'je 0x71fb90',
            0x71FBEE: 'cmp dword ptr [ebp - 0x20], 2',
            0x71FBF2: 'je 0x71fd02',
            0x71FC90: 'je 0x71fccc',
            0x71FD0B: 'sub edx, 1',
            0x71FD1E: 'jmp dword ptr [eax*4 + 0x720680]',
            0x720099: 'jne 0x720161',
            0x720127: 'je 0x720161',
            0x72015F: 'jmp 0x720197',
            0x720248: 'jne 0x720310',
            0x7202D6: 'je 0x720310',
            0x72030E: 'jmp 0x720346',
            0x7206E0: 'mov dword ptr [edx + 0x244], 0',
            0x720713: 'mov dword ptr [edx + 0x244], 0',
            0x7208AC: 'jmp dword ptr [edx*4 + 0x720998]',
        },
    )
    for k, n in enumerate((8, 4, 12, 7, 3, 11)):
        num = hex(n) if n >= 10 else str(n)
        v = normalize(n)
        instructions(
            c,
            {
                0x71FA22 + 15 * k: f'cmp dword ptr [ebp + 8], {num}',
                0x71FA28 + 15 * k: f'mov dword ptr [ebp + 8], {hex(v) if v >= 10 else v}',
            },
        )
    require(
        [c.u32(0x720680 + 4 * i) for i in range(10)]
        == [0x71FD25, 0x71FEA4, 0x72067A, 0x72067A, 0x720023, 0x7201D2, 0x72067A, 0x72067A, 0x720381, 0x720500],
        'mode jump table',
    )
    require([c.u32(0x720998 + 4 * i) for i in range(4)] == [0x7208B3, 0x720923] * 2, 'alternate jump table')
    sites = {fn: setters(c, fn) for fn in BLOCKS}
    for fn, events in sites.items():
        for x in events:
            record(
                'lobby-setters',
                f'{fn:X}',
                x.phase,
                f'{x.pc:X}',
                x.line,
                x.member,
                child(x.member),
                x.slot,
                x.value,
            )
    require(Counter(e.line for e in sites[NORMAL]).most_common(1)[0][1] == 2, 'shared C lines')
    areas = []
    for group in (w, z):
        areas.append({q.index for q in group.values() if all(int(v) > 0 for v in q.targets[0][1].split()[2:])})
    lines = table(
        't', 'm', 'a', 'G+4760', 'G+5708', '兩個開關最後都給 1 的 L+', 'Classic 非零子項', 'ShowTime 非零子項'
    )
    cases = [(t, m, None, p, 0) for t in (0, 1, 2) for m in range(13) for p in (0, 1, 2)]
    cases += [(t, 5, a, 0, 1) for t in (3, 4) for a in range(6)]
    for t, m, a, p, g in cases:
        fn = OTHER if g else NORMAL
        states = apply(sites[fn], phases(t, m, a, p, g))
        selected, off, unknown = ([k for k in MEMBERS if states.get(k) == v] for v in (1, 0, None))
        hits = [csv(sorted(child(k) for k in selected if child(k) in area)) for area in areas]
        record(
            'lobby-buttons',
            f'{fn:X}',
            t,
            m,
            a,
            p,
            g,
            a if g else normalize(m),
            csv(selected),
            csv(off),
            csv(unknown),
            *hits,
        )
        if (t, m, a, p) in [
            (0, 1, None, 0),
            (0, 4, None, 0),
            (1, 5, None, 0),
            (1, 6, None, 2),
            (2, 9, None, 2),
            (2, 10, None, 0),
            (3, 5, 0, 0),
            (4, 5, 3, 0),
        ]:
            lines.append(row(t, m, '–' if a is None else a, p, g, csv(selected), *hits))
    return [
        '## 開關參數與有面積的鍵',
        '',
        '`lobby-setters.tsv` 把兩函式的 112、22 個 PE 呼叫分組，每一對都對同一成員的 +32、+36 傳相同值。C 將模式 2/10 合寫，5/6 也合併部分尾段。PE 仍分開計。以下只看該次呼叫，並以[面板](lobby-panel.md)子項的 normal 目標寬高再篩一次。',
        *lines,
        '',
        '- `71F650` 先關 +292…340，**局部參數** 3/4、7/8、11/12 各減 2，不是寫回 m。非零時，t=1、G+4760 為 0 或 1、G+5708 ≠ 1 才開 +328 與 +332，否則開 +324。兩顆直接開始雖同時收到 1，實際 BML 只有 #37 或 #38 有面積。',
        '- 再看模式。1、9 開查看待機房，2、10 開查看全部房間和重新整理，四者都開設房間。5、6 開一種組隊鍵，5 開查看待機隊伍，6 開查看全部隊伍與重新整理。設定鍵在後段仍可能被改寫：**m=9 最後開 +336，即使 G+4760=2 跳過了前段設定鍵**。',
        '- `7206B0` 只先關 +292…308、+336、+340。a=0、2 開待機隊伍，a=1、3 開全部隊伍和重新整理。`untouched` 是本次未碰的成員，不能算關掉。',
        '',
        '兩支入口還有頁欄清零條件，不能把每次呼叫都當切頁。`71F650` 在比較前兩組時就會跳過 L473429 的第三組；當 m 不變，那組要求的 1、2、5、6 已全在前面比過。`7206B0` 比較的是 m 與傳入參數 a，L+580 有獨立寫點。',
    ]
