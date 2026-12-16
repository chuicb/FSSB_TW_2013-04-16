"""53C7A0: the iteration stops on a failed trial, but not on every failed geometry test."""

from itertools import product
from math import acos, sin
from typing import NamedTuple

from client import instructions, require, row, single, table
from creation_ui import csv, witnesses
from opening_probe import compact, direct
from passing_probe import document, indexed, literal
from passing_ranges import neighbor

TABLES = {
    'passing-intercept-calls': 'target caller callVA',
    'passing-widths': 'K basketDistance C1428 field1168 raw width',
    'passing-corridor': 'K d radius dot offset width gap3 decision',
    'passing-intercept': 'sample K d index key teamTest sameTest radius dot gap3 state roll step replacement',
}
CALLS = {
    0x53C7A0: (
        0x4A2D1E,
        0x4A3F5E,
        0x4A4997,
        0x4A526B,
        0x4A5BEB,
        0x4A656E,
        0x4AA0C6,
        0x4ACAD8,
        0x4AEBC3,
        0x4B17F9,
        0x4C55D9,
        0x4C5676,
        0x542BFE,
        0x9743A3,
        0x974DBF,
        0x97626F,
    )
}


def span(layout, basket, position, radius):
    if layout != 1 or basket < 8:
        return single(radius * 2)
    return single((0.8, 0.75, 0.7, 0.75, 0.75, 0.7, 0.7)[position]) if 0 <= position <= 6 else 1.0


def width(raw):
    return single(raw * 0.5 * 1.5)


def offset(r, dot):
    """Positive finite examples with the horizontal unit dot in [-1,1]."""
    require(-1 <= dot <= 1, 'finite unit-vector dot')
    return single(single(sin(single(acos(single(dot))))) * single(r))


def geometry(layout, d, r, dot, off, w, gap):
    if layout == 1 and d >= 8:
        return '查狀態' if gap < single(single(0.2) * d) else '返回 0'
    if dot < 0 or r > d or off >= w or r <= 3:
        return '下一人'
    return '查權重'


class Trial(NamedTuple):
    key: int
    r: float
    dot: float = 1.0
    gap: float = 0.0
    state: int = 1
    passed: bool = True
    team: bool = False
    same: bool = False


def walk(layout, d, people, w, *, kind=1, mode=0):
    """Supplied width and draw outcomes; yield only the visited prefix. Last key is the replacement, if any."""
    if not kind and mode & 3:
        return
    for t in people:
        if t.team or t.same:
            yield t, '身分略過', None
            continue
        step = geometry(layout, d, t.r, t.dot, offset(t.r, t.dot), w, t.gap)
        if step == '下一人':
            yield t, step, None
            continue
        if step == '返回 0':
            yield t, '離原目標太遠', None
        elif step == '查權重' and not t.passed:
            yield t, '測試不過', None
        elif t.state not in (1, 2):
            yield t, '狀態不過', None
        else:
            yield t, '換鍵', t.key
        return


def verify(c):
    instructions(
        c,
        {
            0x53C7B5: 'cmp dword ptr [eax + 0x568], 0',
            0x53C7E9: 'mov edx, dword ptr [ecx + 0x1284]',
            0x53C7F5: 'and eax, 2',
            0x53C7FD: 'and ecx, 1',
            0x53C802: 'xor al, al',
            0x53C868: 'call 0x53a510',
            0x53C897: 'call 0x57b3c0',
            0x53C8A8: 'call 0x57b3e0',
            0x53C8CE: 'call 0x581610',
            0x53C8D8: 'jne 0x53c8fa',
            0x53C8EE: 'call 0x581500',
            0x53C8FA: 'jmp 0x53c8a1',
            0x53C969: 'call 0x53a510',
            0x53C986: 'call 0x4cc790',
            0x53C99F: 'fcomp qword ptr [0x111e340]',
            0x53C9AA: 'jne 0x53c9b3',
            0x53C9B9: 'fcompp',
            0x53C9C0: 'jp 0x53c9c9',
            0x53CA00: 'cmp dword ptr [ebp - 0xc0], 1',
            0x53CA0C: 'fcomp qword ptr [0x107ab28]',
            0x53CA17: 'jne 0x53ca27',
            0x53CA19: 'mov dword ptr [ebp - 0x60], 1',
            0x53CA20: 'mov dword ptr [ebp - 0x58], 1',
            0x53CA33: 'jmp 0x53c8a1',
            0x53CA41: 'call 0xfe0eb6',
            0x53CA55: 'fstp dword ptr [ebp - 0x54]',
            0x53CA61: 'call 0xfe0e98',
            0x53CA81: 'fmul dword ptr [ebp - 0x38]',
            0x53CA84: 'fstp dword ptr [ebp - 0x5c]',
            0x53CA8D: 'call 0x547e70',
            0x53CA92: 'fmul qword ptr [0x107ab40]',
            0x53CA98: 'fmul qword ptr [0x107e428]',
            0x53CAEF: 'fcomp qword ptr [0x107ab28]',
            0x53CAFA: 'jne 0x53cb78',
            0x53CB07: 'call 0x477f30',
            0x53CB0F: 'call 0x487d10',
            0x53CB22: 'fmul qword ptr [0x107ddb8]',
            0x53CB31: 'fcompp',
            0x53CB38: 'jne 0x53cb71',
            0x53CB49: 'cmp dword ptr [ebp - 0x74], 1',
            0x53CB4F: 'cmp dword ptr [ebp - 0x74], 2',
            0x53CB5D: 'mov dword ptr [edx], ecx',
            0x53CB61: 'jmp 0x53cf1d',
            0x53CB6A: 'jmp 0x53cf1d',
            0x53CB73: 'jmp 0x53cf1d',
            0x53CB7E: 'fcompp',
            0x53CB85: 'jne 0x53cf16',
            0x53CB8E: 'fcomp qword ptr [0x111e348]',
            0x53CB99: 'jne 0x53cf16',
            0x53CED5: 'call 0x4cbf20',
            0x53CEDF: 'je 0x53cf12',
            0x53CEF0: 'cmp dword ptr [ebp - 0x80], 1',
            0x53CEF6: 'cmp dword ptr [ebp - 0x80], 2',
            0x53CEFA: 'jne 0x53cf0c',
            0x53CF04: 'mov dword ptr [eax], edx',
            0x53CF08: 'jmp 0x53cf1d',
            0x53CF0E: 'jmp 0x53cf1d',
            0x53CF14: 'jmp 0x53cf1d',
            0x53CF16: 'jmp 0x53c8a1',
            0x579844: 'call 0x47fb70',
            0x47FE08: 'fld dword ptr [0x107a8e0]',
            0x47FE0E: 'fstp dword ptr [eax + 0x490]',
            0x547EF4: 'call 0x53a560',
            0x547EF9: 'fstp dword ptr [ebp - 4]',
            0x547EFF: 'fcomp qword ptr [0x107ab28]',
            0x547F0A: 'jne 0x547f55',
            0x547F1C: 'ja 0x547f49',
            0x547F21: 'jmp dword ptr [edx*4 + 0x547f80]',
            0x547F28: 'fld dword ptr [0x107ddc8]',
            0x547F33: 'fld dword ptr [0x107f7b0]',
            0x547F3E: 'fld dword ptr [0x107ddc0]',
            0x547F49: 'fld1',
            0x547F58: 'fld dword ptr [eax + 0x490]',
            0x547F5E: 'fadd st(0), st(0)',
            0x547F6D: 'fld dword ptr [ecx + 0x490]',
        },
    )
    witnesses(
        c,
        {
            245797: 'v40 & 2',
            245812: '!sub_581610',
            245841: '&& v50 >= 8.0 )',
            245855: 'if ( v38 > (double)v35 && v42 > 3.0 )',
            245934: '*a2',
            251555: '1.0 < 8.0',
            251557: '1168',
            163338: '0.45f',
        },
    )
    require(
        [indexed(c, 0x547F80, k) for k in range(7)]
        == [0x547F3E, 0x547F33, 0x547F28, 0x547F33, 0x547F33, 0x547F28, 0x547F28],
        '547E70 position table',
    )
    require(
        [
            literal(c, p)[3]
            for p in (
                0x47FE08,
                0x547EFF,
                0x547F28,
                0x547F33,
                0x547F3E,
                0x53CA0C,
                0x53CA92,
                0x53CA98,
                0x53CAEF,
                0x53CB22,
                0x53CB8E,
            )
        ]
        == [single(0.45), 8, single(0.7), 0.75, single(0.8), 8, 0.5, 1.5, 8, single(0.2), 3],
        'intercept constants',
    )


def examples(record):
    good = Trial(7, 4.05)
    distant = Trial(6, 4.5, gap=3.5)
    close = Trial(8, 7.5, gap=0.5, passed=False)
    samples = {
        '先跳過': (2, 6.75, [Trial(2, 6.75, team=True), Trial(6, 2.7), good]),
        '調序': (2, 6.75, [good, Trial(6, 2.7)]),
        '測試失敗': (0, 6.75, [Trial(6, 3.5, passed=False), good]),
        '狀態失敗': (0, 6.75, [Trial(6, 3.5, state=4), good]),
        'K1遠先': (1, 8, [distant, close]),
        'K1近先': (1, 8, [close, distant]),
        'K1含高度': (1, 8, [Trial(6, 8, gap=2), close]),
    }
    w = width(span(2, 0, 0, 0.45))
    for sample, (layout, d, people) in samples.items():
        trace = list(walk(layout, d, people, w))
        for i, (t, why, k) in enumerate(trace, 1):
            record(
                'passing-intercept',
                sample,
                layout,
                d,
                i,
                t.key,
                int(t.team),
                int(t.same),
                t.r,
                t.dot,
                t.gap if layout == 1 else '',
                t.state,
                int(t.passed) if why in ('測試不過', '狀態失敗', '換鍵') and layout != 1 else '',
                why,
                k,
            )
        yield row(
            sample,
            layout,
            d,
            csv(t.key for t in people),
            ' → '.join(f'{t.key} {s}' for t, s, _ in trace),
            trace[-1][2] or '不換',
        )


def report(c, record, check):
    verify(c)
    direct(c, 'passing-intercept-calls', CALLS, record)
    for layout, basket, pos in product((0, 1, 2), (7.9, 8, 9), range(8)):
        raw = span(layout, basket, pos, 0.45)
        record('passing-widths', layout, basket, pos, 0.45, compact(raw), compact(width(raw)))
    w = width(span(2, 0, 0, 0.45))
    for r, dot in product((2.7, 3, neighbor(3, 1), 4.05, 6, neighbor(6, 1)), (-1, 0, 0.98, 1)):
        y = offset(r, dot)
        record(
            'passing-corridor',
            2,
            6,
            compact(r),
            dot,
            compact(y),
            compact(w),
            '',
            geometry(2, 6, r, dot, y, w, 0),
        )
    for a in (-1, 0, 1):
        h = neighbor(w, a)
        record('passing-corridor', 2, 6, 4, '正', compact(h), compact(w), '', geometry(2, 6, 4, 1, h, w, 0))
        g = neighbor(1.6, a)
        record('passing-corridor', 1, 8, '', '', '', '', compact(g), geometry(1, 8, 0, 0, 0, 0, g))
    sections = [
        [
            '## 原目標和改寫的鍵',
            '',
            '四個[距離臂](passing-ranges.md)各有一處 `53C7A0`；全檔 16 處 E8。以下用 `4A656E` 的傳者、原目標位置，非零回傳會寫另一個球員鍵。若 C+1384=0 且 `F & 3` 非零，入口就回 0。枚舉只考慮 `581610`、`581500` **都假**的候選，見[兩種相對身分](passing-selection.md)。未見用 D+7068 篩選。',
            '',
            '設 d 是此處重算的傳者到原目標 XZ 長度，r 是到候選的 XZ 長度，u 是兩條水平單位向量的內積。以下取有限、正常化有效、u 在 [−1,1] 的情形。',
            '',
            '1. **K=1 且 d≥8**：`53CA19/20` 把前兩道條件置真。`53CB07/0F` 取候選和原目標的**三軸**間距 g，要求 g<0.2d 且候選狀態 1 或 2。成功寫鍵，失敗直接返回 0。這條臂沒有後面的權重測試。',
            '2. **其餘**：u≥0、r≤d，且 `r × sin(acos(u)) < w`、**r>3**，未過才找下一位。首個通過者再算[權重](passing-weights.md)、試 `4CBF20`，最後查候選狀態 1 或 2。兩道任何一道失敗都直接回 0；這不是選最近或最高權重。',
            '',
            '寬度 w=`547E70(候選) × 0.5 × 1.5`。C L251555 看似常真；PE `547EF4…547F0A` 比的是候選到 L+356 的**另一個平面距離**。非 K1 或該距離 <8，用候選 C+1168 的兩倍，若仍是 `47FE0E` 的 0.45，w 約 0.675。其餘按候選 +1428，0 取 0.8，1/3/4 取 0.75，2/5/6 取 0.7，其他取 1，再乘 0.75。',
        ],
        [
            '## 前一位失敗，後一位還有機會嗎？',
            '',
            '算例直接給門上的幾何量和測試結果。原目標鍵 2，d=6.75 時鍵 6 的 r 分別取 2.7、3.5，鍵 7 取 4.05，同方向。K1 的遠、近指離原目標 3.5、0.5；最後一例僅高度差 2 也足以不過。',
            *table('例', 'K', 'd', '候選順序', '實際測到', '新鍵'),
            *examples(record),
            '',
            '**回查 D=2.7。** 若鍵唯一、取到同一人物且位置不變，換鍵後 `53B2E0` 的 D 就是 r。普通臂需 r>3；特殊臂由平面三角不等式 `r ≥ d−g > 0.8d ≥ 6.4`（忽略微小捨入）。因此 2.7 可試算時間，卻不能串成上述換鍵例子。`passing-corridor.tsv` 的「正」列直接測寬度兩側的相鄰 float，不假造反推的 u。',
        ],
    ]
    document('intercept', '第一個通過幾何條件的人，可能讓後面的人都沒機會', sections, check)
