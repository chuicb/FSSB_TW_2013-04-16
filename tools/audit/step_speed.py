"""The four vector pipelines in v107. Keep scalar constants and intermediate float stores separate."""

from itertools import product
from typing import NamedTuple

from client import instructions, require, row, single, table
from creation_ui import witnesses
from opening_probe import compact, sites
from passing_inputs import extras
from passing_matrix import offset
from passing_probe import CHAR, hx, slots
from passing_ranges import config, neighbor
from step_energy import bonus
from step_heading import vector
from step_meter import Meter, update
from step_probe import document, reals
from step_rate import playback
from step_spatial import ZERO, fmt, plus, scale, unit, vec

TABLES = {
    'step-pipeline': 'path normalizeVA matrixVA meterVA boostVA translateVA row col',
    'step-style': 'position flag no selector name path scaled dash',
    'step-speed': 'path K role position T64 T56 P52 P56 P68 P596 m basePlusBoost k coefficient C1544',
    'step-vector-sum': 'no K dt units P596 T56 direction u dtU first weighted extra delta candidate',
    'step-height': 'value after',
}
ARMS = {
    '持': (0x4DFF1F, 0x4DFF3F, 0x4DFF8B, 0x4DFFF3, 0x4E0062),
    '跑': (0x4E00C4, 0x4E00E4, 0x4E0133, 0x4E0194, 0x4E0208),
    '守': (0x4E02B6, 0x4E02E7, 0x4E0336, 0x4E0397, 0x4E040C),
    '40': (None, 0x4E0853, None, 0x4E08F7, 0x4E096B),
}


class Stats(NamedTuple):
    run: int = 50
    jump: int = 40
    dribble: int = 50
    extra: float = 0.0


class Move(NamedTuple):
    direction: tuple
    timed: tuple
    first: tuple
    weighted: tuple
    extra: tuple
    delta: tuple
    position: tuple


def path(n, fields):
    if n in (1, *range(4, 13), *fields[2:]):
        return '持'
    if n in (25, 33, 38, 39):
        return '跑'
    if 29 <= n <= 37:
        return '守'
    return '40' if n == 40 else None


def height(y):
    y = single(y)
    return y if 0 <= y <= single(0.01) else 0.0


def factors(arm, stats, k, boost, m):
    require(arm in ARMS, 'no movement pipeline')
    if arm == '持':
        base = (stats.run + stats.dribble) * single(0.33) * single(0.022) + single(2.475)
    else:
        base = stats.run * single(0.0077) + stats.jump * single(0.0032) + single(3.21 if arm == '守' else 3.23)
    return single(base + single(boost)), single(1.1 if arm == '40' else m), single(0.92) if k == 1 else 1.0


def move(position, direction, dt, arm, stats, k=2, boost=0, m=1):
    """Candidate at 478250. No later correction, contacts, ground or court clamp here."""
    p, u = vec(position), vec(direction)
    if arm is None:
        return Move(u, ZERO, ZERO, ZERO, ZERO, ZERO, p)
    if arm != '40':
        u = unit(u)
    rate, weight, bias = factors(arm, stats, k, boost, m)
    timed = scale(u, dt)
    first = scale(timed, rate)
    weighted = scale(first, weight)
    extra = scale(timed, stats.extra)
    delta = scale(plus(weighted, extra), bias)
    return Move(u, timed, first, weighted, extra, delta, plus(p, delta))


def verify(c):
    slots(c, CHAR, {107: 0x4DFC60})
    instructions(
        c,
        {
            0x4DFD61: 'fld1',
            0x4DFD91: 'mov ecx, dword ptr [eax + 0x1298]',
            0x4DFD9D: 'cmp dword ptr [ebp - 0x228], 1',
            0x4DFDA6: 'fld dword ptr [0x107e5b8]',
            0x4DFDBC: 'cmp eax, 4',
            0x4DFDD2: 'cmp edx, 5',
            0x4DFDE8: 'cmp ecx, 6',
            0x4DFDFE: 'cmp eax, 7',
            0x4DFE14: 'cmp edx, 1',
            0x4DFE2A: 'cmp ecx, 0xc',
            0x4DFE40: 'cmp eax, 8',
            0x4DFE56: 'cmp edx, 9',
            0x4DFE6C: 'cmp ecx, 0xa',
            0x4DFE82: 'cmp eax, 0xb',
            0x4DFE98: 'push 2',
            0x4DFEA0: 'call 0x541dc0',
            0x4DFEB9: 'push 3',
            0x4DFEC1: 'call 0x541dc0',
            0x4DFEDA: 'push 5',
            0x4DFEE2: 'call 0x541df0',
            0x4DFEFB: 'push 4',
            0x4DFF03: 'call 0x541df0',
            0x4DFF0D: 'jne 0x4e006c',
            0x4DFF1F: 'call 0x487d60',
            0x4DFF25: 'fld dword ptr [ebp - 8]',
            0x4DFF3F: 'fld dword ptr [edx + 0x254]',
            0x4DFF67: 'call 0x4e0eb0',
            0x4DFF71: 'call 0x487c60',
            0x4DFF8B: 'call 0x547c20',
            0x4DFF91: 'fstp dword ptr [esp]',
            0x4DFFB0: 'mov eax, dword ptr [eax + 0x34]',
            0x4DFFB3: 'add eax, dword ptr [edx + 0x44]',
            0x4DFFBC: 'fild dword ptr [ebp - 0x3b0]',
            0x4DFFC2: 'fmul qword ptr [0x107ee20]',
            0x4DFFC8: 'fmul qword ptr [0x107ee18]',
            0x4DFFCE: 'fadd qword ptr [0x107ee10]',
            0x4DFFDA: 'mov edx, dword ptr [ecx + 0x5a4]',
            0x4DFFE7: 'add ecx, 0x508',
            0x4DFFED: 'fstp qword ptr [ebp - 0x3b8]',
            0x4DFFF3: 'call 0x47dd60',
            0x4DFFF8: 'fadd qword ptr [ebp - 0x3b8]',
            0x4DFFFE: 'fstp dword ptr [ebp - 0x3bc]',
            0x4E002A: 'call 0x4e0eb0',
            0x4E0034: 'call 0x487c60',
            0x4E003B: 'call 0x487c60',
            0x4E0042: 'call 0x487cb0',
            0x4E0049: 'call 0x487c60',
            0x4E005C: 'add ecx, 0x4bc',
            0x4E0062: 'call 0x478250',
            0x4E0067: 'jmp 0x4e09e7',
        },
    )
    instructions(
        c,
        {
            0x4E0079: 'cmp edx, 0x19',
            0x4E008B: 'cmp ecx, 0x21',
            0x4E009D: 'cmp eax, 0x26',
            0x4E00AF: 'cmp edx, 0x27',
            0x4E00C4: 'call 0x487d60',
            0x4E00E4: 'fld dword ptr [edx + 0x254]',
            0x4E0133: 'call 0x547c20',
            0x4E014F: 'fild dword ptr [eax + 0x34]',
            0x4E0152: 'fmul qword ptr [0x107ee08]',
            0x4E0164: 'fild dword ptr [edx + 0x38]',
            0x4E0167: 'fmul qword ptr [0x107ee00]',
            0x4E016F: 'fadd qword ptr [0x107edf8]',
            0x4E018E: 'fstp qword ptr [ebp - 0x3c4]',
            0x4E0194: 'call 0x47dd60',
            0x4E019F: 'fstp dword ptr [ebp - 0x3c8]',
            0x4E0208: 'call 0x478250',
            0x4E021F: 'cmp ecx, 0x1d',
            0x4E0235: 'cmp eax, 0x1e',
            0x4E0247: 'cmp edx, 0x1f',
            0x4E0259: 'cmp ecx, 0x20',
            0x4E026B: 'cmp eax, 0x22',
            0x4E027D: 'cmp edx, 0x23',
            0x4E028F: 'cmp ecx, 0x24',
            0x4E02A1: 'cmp eax, 0x25',
            0x4E02B6: 'call 0x487d60',
            0x4E02C7: 'call 0x487d60',
            0x4E02E7: 'fld dword ptr [eax + 0x254]',
            0x4E0336: 'call 0x547c20',
            0x4E0352: 'fild dword ptr [ecx + 0x34]',
            0x4E0355: 'fmul qword ptr [0x107ee08]',
            0x4E0367: 'fild dword ptr [eax + 0x38]',
            0x4E036A: 'fmul qword ptr [0x107ee00]',
            0x4E0372: 'fadd qword ptr [0x107edf0]',
            0x4E0391: 'fstp qword ptr [ebp - 0x3d0]',
            0x4E0397: 'call 0x47dd60',
            0x4E03A2: 'fstp dword ptr [ebp - 0x3d4]',
            0x4E040C: 'call 0x478250',
            0x4E042E: 'call 0x53a590',
            0x4E0507: 'call 0x53a960',
            0x4E05F7: 'call 0x53a590',
            0x4E073D: 'call 0x4d4080',
            0x4E0800: 'call 0x52cf00',
            0x4E082F: 'cmp edx, 0x28',
            0x4E0853: 'fld dword ptr [edx + 0x254]',
            0x4E0896: 'fld dword ptr [0x107e38c]',
            0x4E08B2: 'fild dword ptr [eax + 0x34]',
            0x4E08B5: 'fmul qword ptr [0x107ee08]',
            0x4E08C7: 'fild dword ptr [edx + 0x38]',
            0x4E08CA: 'fmul qword ptr [0x107ee00]',
            0x4E08D2: 'fadd qword ptr [0x107edf8]',
            0x4E08F1: 'fstp qword ptr [ebp - 0x3e4]',
            0x4E08F7: 'call 0x47dd60',
            0x4E0902: 'fstp dword ptr [ebp - 0x3e8]',
            0x4E096B: 'call 0x478250',
            0x4E0976: 'add eax, 0x43c',
            0x4E098F: 'call 0x477f30',
            0x4E09A8: 'call 0x487d10',
            0x4E09B3: 'fcomp qword ptr [0x111e330]',
            0x4E09BB: 'test ah, 0x41',
            0x4E09BE: 'jne 0x4e09e7',
            0x4E09C0: 'push 0x19',
            0x4E09CA: 'call 0x52cf00',
            0x4E09DF: 'mov eax, dword ptr [edx + 0x18c]',
            0x4E09E5: 'call eax',
        },
    )
    instructions(
        c,
        {
            0x4E0B74: 'cmp dword ptr [edx + 0x4f8], 2',
            0x4E0CB9: 'mov eax, dword ptr [edx + 0x8c]',
            0x4E0CBF: 'call eax',
            0x4E0CC7: 'call 0x53b3b0',
            0x4E0CCC: 'fstp dword ptr [ebp - 0x38]',
            0x53B3D7: 'call eax',
            0x53B3E7: 'call 0x477f30',
            0x53B3EF: 'call 0x487d10',
            0x4E0CD5: 'fld dword ptr [ecx + 0x490]',
            0x4E0CF3: 'fld dword ptr [edx + 0x4c8]',
            0x4E0CF9: 'fdiv qword ptr [0x107ddb0]',
            0x4E0CFF: 'fdiv qword ptr [0x111e348]',
            0x4E0E2A: 'fld dword ptr [edx + 0x4c0]',
            0x4E0E30: 'fcomp qword ptr [0x111e340]',
            0x4E0E3B: 'jnp 0x4e0e6a',
            0x4E0E49: 'fcomp qword ptr [0x107e7f0]',
            0x4E0E54: 'je 0x4e0e6a',
            0x4E0E7E: 'fstp dword ptr [edx + 0x4c0]',
            0xA12C15: 'push 0x230',
            0xA12C2B: 'call 0xfe0cc4',
        },
    )
    reals(
        c,
        {
            0x4DFDA6: 0.92,
            0x4DFFC2: single(0.33),
            0x4DFFC8: single(0.022),
            0x4DFFCE: single(2.475),
            0x4E0152: single(0.0077),
            0x4E0167: single(0.0032),
            0x4E016F: single(3.23),
            0x4E0355: single(0.0077),
            0x4E036A: single(0.0032),
            0x4E0372: single(3.21),
            0x4E0896: 1.1,
            0x4E08B5: single(0.0077),
            0x4E08CA: single(0.0032),
            0x4E08D2: single(3.23),
            0x4E09B3: 1,
            0x4E0E30: 0,
            0x4E0E49: single(0.01),
        },
    )
    witnesses(
        c,
        {
            206165: '596',
            206169: '68',
            206172: '2.47',
            206180: '478250',
            206196: '52',
            206197: '56',
            206225: '3.21',
            206375: '1.1',
            206385: '1.0',
            206425: '1272',
            206459: '53B3B0',
            206483: '0.009',
            816859: '0x230',
        },
    )
    require(offset(17, 3) == 596, 'matrix index')
    for i, fn in ((2, 0x547C20), (3, 0x47DD60), (4, 0x478250)):
        require(sites(c, 0x4DFC60, fn) == tuple(v[i] for v in ARMS.values() if v[i]), hx(fn))


def examples(record):
    rows = []
    for (arm, role), pos, k, active, p, j, d, x in product(
        (('持', 1), ('跑', 2), ('守', 3), ('40', 2)),
        (0, 4),
        (1, 2),
        range(2),
        (30, 50),
        (40, 70),
        (30, 50),
        (0, 0.5),
    ):
        stats = Stats(p, j, d, x)
        weight = update(Meter(), k, pos, role, False, 0.125).multiplier
        f, m, bias = factors(arm, stats, k, bonus(role, pos, active), weight)
        rate = playback(role, k, p, active)[3]
        scalar = single((f * m + x) * bias)
        record(
            'step-speed', arm, k, role, pos, pos, active, p, j, d, x, *map(compact, (m, f, bias, scalar, rate))
        )
        if pos == 4 and p == 50 and j == 40 and d == 50 and not x:
            rows.append(
                row(arm, k, active, compact(f), compact(m), compact(bias), f'{scalar:.6f}', compact(rate))
            )
    for no, k, dt, units, x, active in product(
        (16, 21, 25, 29, 40), (1, 2), (0.0625, 0.125), range(8), (0, 0.5), range(2)
    ):
        fields = extras(4, True)
        arm = path(no, fields)
        role = 1 if arm == '持' else 3 if arm == '守' else 2
        m = update(Meter(), k, 4, role, no in fields[4:], dt).multiplier
        v = vector(units)
        result = move((0, 0, 4.05), v, dt, arm, Stats(extra=x), k, bonus(role, 4, active), m)
        record('step-vector-sum', no, k, dt, units, x, active, fmt(v), *map(fmt, result))
    return rows


def report(c, sc, motions, record, check):
    verify(c)
    require({v[0]: v[-1] for v in config(c, sc)}['move/velocity'] == 4, 'configuration')
    blocks = []
    for name, sites_ in ARMS.items():
        values = [hx(v) for v in sites_]
        record('step-pipeline', name, *values, 17, 3)
        blocks.append(row(name, *(v or '—' for v in values)))
    for pos, flag, n in product(range(7), range(2), range(1, 41)):
        fields = extras(pos, flag)
        a = path(n, fields)
        s = motions.get((2, n))
        record(
            'step-style',
            pos,
            flag,
            n,
            hx(s[0].va) if s else '',
            s[0].name if s else '',
            a or '',
            int(a is not None),
            int(n in (*fields[4:], 38, 39)),
        )
    for y in (-0.01, 0, *(neighbor(0.01, i) for i in (-1, 0, 1))):
        record('step-height', compact(y), compact(height(y)))
    document(
        'speed',
        '位移：運球號 16 不是速度 16，檔裡的 4 也不是這一步',
        [
            [
                '## 先看型號，不是先看角色',
                '',
                '`4DFC60` 依 **C+1509** 選路。下表名稱是便記，非對每個型號的動作翻譯。下文 P52=速度，P56=彈跳，P68=運球，見[能力表](abilities.md)。',
                '',
                '* 持：1、4…12 或 +2078…81，`b=2.475+(P52+P68)×.33×.022`。沿用位置 4、旗開的 2:16、2:21 都屬此支。若同號不在這個人的樣式欄，不能照套。',
                '* 跑：25、33、38、39，`b=3.23+P52×.0077+P56×.0032`。守：29…32、34…37，常數換成 3.21，位移後另有找人、轉向和重選，不在此表模擬。',
                '* 40：同跑的 b，但不經這裡的單位化，m 固定約 1.1。距 +1084 起點 **大於 1** 還可改 2:25。其他未命中的號不走這四個 `478250`。',
                *table('路', '單位化 +1096', 'P596', 'm', '加數', '寫回 +1212'),
                *blocks,
            ],
            [
                '## 三軸分別計算',
                '',
                '令 u 為處理後的 +1096，t=`dt×u`。`Δ ≈ [t×(b+加數)×m + t×P596]×k`。K=1 的 k 約 .92，否則 1。m 見[累計](step-meter.md)，加數見[T+56](step-energy.md)。**P596 在 m 之外、k 之內**。它是 float，落在 [R→P 同位移的 560 B](passing-matrix.md) 之 (17,3)。僅指某次複製後可帶入，不反推道具。',
                '',
                '`step-vector-sum` 保留[每次向量寫回](step-spatial.md)：dtU、first、weighted、extra、delta、candidate 均按 XYZ。b 的小數按 PE 的實值，合加數後存 float，不能把全式一次四捨五入。`step-speed` 的 coefficient 則是便於比較的合併係數，**不是**回讀三軸。',
                '',
                '下表 P52/56/68=50/40/50，P596=0，位置和 T+64 都是 4。持用角色 1，跑、40 用 2，守用 3。普通號的 m 取零起步 dt=.125，T56 獨立代入作對照。',
                *table('路', 'K', 'T56', 'b+加數', 'm', 'k', '合併係數', 'v99 倍率'),
                *examples(record),
                '',
                '同一 P52 換 P68，持球位移可變，[v99 倍率](step-rate.md)卻不跟著變。`LogicEdit.bml` 的 [move/velocity](passing-ranges.md)=4，本段沒有拿這個值替代 b。',
            ],
            [
                '## 不把後段當成位移式的一部分',
                '',
                '候選之後還有[角色 1 的型號校正](step-apply.md)。B+1272=2 時另有早退與撿球分支；`4E0CC7 → 53B3B0 → 487D10` 回 ST0，`4E0CCC` 接它，並非直接拿前一行暫存的角度或 dt 判距。本輪六人例指定 B+1272=1。走到 `4E0E2A` 時，Y 在 [0,.01f] 才保留，否則歸零。之後才回[跑碰與限場](step-tick.md)。',
            ],
        ],
        check,
    )
