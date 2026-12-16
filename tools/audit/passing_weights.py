"""Separate the filters, numerator, four bonus sources and the actual comparison input in 53C7A0."""

from itertools import product
from math import isfinite

from client import instructions, require, row, single, table
from creation_ui import witnesses
from opening_probe import compact, sites
from passing_probe import document, hx, literal
from passing_skills import draw, test_limit

TABLES = {
    'passing-weight-calls': 'target callVA gate K pending r numerator denominator extra',
    'passing-weight': 'target gate K pending r P80 P64 P448 test value path',
    'passing-margin': 'global6850 team L752 L756 delta before after addition',
    'passing-thresholds': 'sample team L752 L756 before after base C2168 addition total odd raw x threshold accepted',
}
BRANCHES = {
    0x53CF30: (0x53CD6E, 0, None, '非 43', '—', 'a'),
    0x53CF80: (0x53CD37, 0, None, '43', '—', 'a'),
    0x53D000: (0x53CCB3, 1, '非 1', '—', '<12', 'a'),
    0x53D050: (0x53CCF1, 1, '非 1', '—', '≥12', 'r,a'),
    0x53D0A0: (0x53CC2C, 1, '1', '—', '<8', 'a'),
    0x53D0D0: (0x53CC69, 1, '1', '—', '≥8', 'a,0'),
}


def branch(gate, layout, pending, r):
    if not gate:
        return 0x53CF80 if pending == 43 else 0x53CF30
    if layout == 1:
        return 0x53D0D0 if r >= 8 else 0x53D0A0
    return 0x53D050 if r >= 12 else 0x53D000


def weight(fn, steal, p, extra, r):
    """Finite illustrative arithmetic. Keep test vs. return constants distinct, including single vs. double."""
    require(fn in BRANCHES and p and all(map(isfinite, (steal, p, extra, r))), 'pass ratio')
    u = single(steal) / single(p)
    a = single(extra)
    b = single(2.32)
    if fn in (0x53D0A0, 0x53D0D0):
        return None, single(u * 4.21 + b + (a if fn == 0x53D0A0 else 0))
    coeff = {0x53CF30: 10.67, 0x53CF80: 15.67, 0x53D000: 6.67}
    test = u * (2 * single(r) - single(17.33)) + a if fn == 0x53D050 else u * single(coeff[fn]) + b + a
    if test < 0:
        return test, 0.0
    output = u * (15.67 if fn == 0x53CF80 else 10.67) + b + a
    if fn == 0x53CF80:
        output = min(15.0, output)
    return test, single(output)


def margin(enabled, team, left, right, old):
    delta = left - right if team else right - left
    if not enabled:
        return delta, old, 0.0
    new = 1 if delta >= 8 else 0 if delta <= 4 else old
    return delta, new, single(6.6) if new else 0.0


def score(base, first, addition):
    return single(single(single(base) + single(first)) + addition)


def verify(c):
    instructions(
        c,
        {
            0x53CB9F: 'movzx edx, byte ptr [0x11b6049]',
            0x53CBA8: 'je 0x53ccfe',
            0x53CBE5: 'cmp dword ptr [ebp - 0xe8], 1',
            0x53CBF5: 'fcomp qword ptr [0x107ab28]',
            0x53CC00: 'jp 0x53cc39',
            0x53CC06: 'fld dword ptr [eax + 0x1c0]',
            0x53CC1B: 'fild dword ptr [edx + 0x40]',
            0x53CC25: 'fild dword ptr [eax + 0x50]',
            0x53CC3A: 'fldz',
            0x53CC43: 'fld dword ptr [ecx + 0x1c0]',
            0x53CC58: 'fild dword ptr [eax + 0x40]',
            0x53CC62: 'fild dword ptr [ecx + 0x50]',
            0x53CC7C: 'fcomp qword ptr [0x107e660]',
            0x53CC87: 'jp 0x53ccc0',
            0x53CC8D: 'fld dword ptr [edx + 0x1c0]',
            0x53CCA2: 'fild dword ptr [ecx + 0x40]',
            0x53CCAC: 'fild dword ptr [edx + 0x50]',
            0x53CCC4: 'fld dword ptr [eax + 0x1c0]',
            0x53CCCE: 'fld dword ptr [ebp - 0x38]',
            0x53CCE0: 'fild dword ptr [edx + 0x40]',
            0x53CCEA: 'fild dword ptr [eax + 0x50]',
            0x53CD04: 'cmp dword ptr [ecx + 0x5f4], 0x2b',
            0x53CD11: 'fld dword ptr [edx + 0x1c0]',
            0x53CD26: 'fild dword ptr [ecx + 0x40]',
            0x53CD30: 'fild dword ptr [edx + 0x50]',
            0x53CD48: 'fld dword ptr [eax + 0x1c0]',
            0x53CD5D: 'fild dword ptr [edx + 0x40]',
            0x53CD67: 'fild dword ptr [eax + 0x50]',
            0x53CF37: 'fdiv dword ptr [ebp + 0xc]',
            0x53CF3A: 'fmul qword ptr [0x107e6a8]',
            0x53CF40: 'fadd qword ptr [0x107e6b0]',
            0x53CF49: 'fcomp qword ptr [0x111e340]',
            0x53CF56: 'fldz',
            0x53CF62: 'fmul qword ptr [0x107f650]',
            0x53CF8A: 'fmul qword ptr [0x107f660]',
            0x53CF99: 'fcomp qword ptr [0x111e340]',
            0x53CFB2: 'fmul qword ptr [0x107f658]',
            0x53CFC1: 'fcomp qword ptr [0x107e740]',
            0x53CFCE: 'fld dword ptr [0x107f4d4]',
            0x53CFDE: 'fmul qword ptr [0x107f658]',
            0x53D00A: 'fmul qword ptr [0x107f668]',
            0x53D019: 'fcomp qword ptr [0x111e340]',
            0x53D026: 'fldz',
            0x53D032: 'fmul qword ptr [0x107f650]',
            0x53D05A: 'fld dword ptr [ebp + 0x10]',
            0x53D05D: 'fmul qword ptr [0x111e350]',
            0x53D063: 'fsub qword ptr [0x107f670]',
            0x53D06B: 'fadd dword ptr [ebp + 0x14]',
            0x53D06E: 'fcomp qword ptr [0x111e340]',
            0x53D07B: 'fldz',
            0x53D087: 'fmul qword ptr [0x107f650]',
            0x53D08D: 'fadd qword ptr [0x107e6b0]',
            0x53D093: 'fadd dword ptr [ebp + 0x14]',
            0x53D0AA: 'fmul qword ptr [0x107f678]',
            0x53D0B0: 'fadd qword ptr [0x107e6b0]',
            0x53D0B6: 'fadd dword ptr [ebp + 0x10]',
            0x53D0DA: 'fmul qword ptr [0x107f678]',
            0x53D0E0: 'fadd qword ptr [0x107e6b0]',
            0x53D0E6: 'fadd dword ptr [ebp + 0x14]',
            0x579B61: 'mov byte ptr [edx + 0x768], 0',
            0x57A4B8: 'add ecx, 0x878',
            0x57A4CA: 'fldz',
            0x57A4CC: 'fstp dword ptr [edx]',
            0x54546A: 'add eax, 0x878',
            0x545482: 'mov eax, dword ptr [eax + 0xc]',
            0x53CD8B: 'call 0x545460',
            0x53CD90: 'fld dword ptr [eax]',
            0x53CDAF: 'fadd dword ptr [ebp - 0x78]',
            0x53CDB2: 'fstp dword ptr [ebp - 0x7c]',
            0x53CDB5: 'cmp dword ptr [0x11b6850], 0',
            0x53CDBC: 'je 0x53cec6',
            0x53CDC5: 'cmp dword ptr [edx + 0x20], 0',
            0x53CDC9: 'jne 0x53ce3b',
            0x53CDE3: 'mov ecx, dword ptr [ecx + 0x2f4]',
            0x53CDE9: 'sub ecx, dword ptr [eax + 0x2f0]',
            0x53CDEF: 'cmp ecx, 8',
            0x53CDF2: 'jl 0x53ce03',
            0x53CDFA: 'mov byte ptr [edx + 0x768], 1',
            0x53CE27: 'cmp ecx, 4',
            0x53CE2A: 'jg 0x53ce39',
            0x53CE32: 'mov byte ptr [edx + 0x768], 0',
            0x53CE53: 'mov ecx, dword ptr [ecx + 0x2f0]',
            0x53CE59: 'sub ecx, dword ptr [eax + 0x2f4]',
            0x53CE5F: 'cmp ecx, 8',
            0x53CE62: 'jl 0x53ce73',
            0x53CE6A: 'mov byte ptr [edx + 0x768], 1',
            0x53CE97: 'cmp ecx, 4',
            0x53CE9A: 'jg 0x53cea9',
            0x53CEA2: 'mov byte ptr [edx + 0x768], 0',
            0x53CEAF: 'movzx ecx, byte ptr [eax + 0x768]',
            0x53CEBD: 'fadd qword ptr [0x107f630]',
            0x53CEC6: 'push 1',
            0x53CED5: 'call 0x4cbf20',
        },
    )
    witnesses(
        c,
        {
            245868: '0.0);',
            245881: 'v29 = sub_53D050(v12, Xd, v42, i[112]);',
            245897: '53CF30',
            245900: '545460',
            245927: '6.59999',
            245960: '6.6700',
            245970: '10.67',
            245982: '4.21',
            250195: '542',
            278081: '2168',
        },
    )
    for pc in (
        0x53CF40,
        0x53CF68,
        0x53CF90,
        0x53CFB8,
        0x53CFE4,
        0x53D010,
        0x53D038,
        0x53D08D,
        0x53D0B0,
        0x53D0E0,
    ):
        require(literal(c, pc)[3] == single(2.32), hx(pc))
    require(
        [
            literal(c, pc)[3]
            for pc in (
                0x53CBF5,
                0x53CC7C,
                0x53CF3A,
                0x53CF62,
                0x53CF8A,
                0x53CFB2,
                0x53CFC1,
                0x53CFDE,
                0x53D00A,
                0x53D032,
                0x53D05D,
                0x53D063,
                0x53D087,
                0x53D0AA,
                0x53D0DA,
                0x53CEBD,
            )
        ]
        == [
            8,
            12,
            single(10.67),
            10.67,
            single(15.67),
            15.67,
            15,
            15.67,
            single(6.67),
            10.67,
            2,
            single(17.33),
            10.67,
            4.21,
            4.21,
            single(6.6),
        ],
        'weights',
    )


def examples(c, record):
    for fn, (pc, gate, k, pen, t, extra) in BRANCHES.items():
        require(sites(c, 0x53C7A0, fn) == (pc,), hx(fn))
        record('passing-weight-calls', hx(fn), hx(pc), gate, k, pen, t, 80, 64, extra)
    for gate, layout, pending, r, steal, a in product(
        (0, 1), (1, 2), (0, 43), (4.05, 8, 12, 15), (25, 50), (-14, -10, 0, 2)
    ):
        fn = branch(gate, layout, pending, r)
        test, value = weight(fn, steal, 50, a, r)
        path = '幾何排除' if gate and layout == 1 and r >= 8 else '局部代值'
        record(
            'passing-weight',
            hx(fn),
            gate,
            layout,
            pending,
            r,
            steal,
            50,
            a,
            '' if test is None else f'{test:.7g}',
            compact(value),
            path,
        )
    for enabled, team, left, right, old in product((0, 1), (0, 1), (4, 10, 12, 14, 16, 18), (8, 12), (0, 1)):
        delta, new, addition = margin(enabled, team, left, right, old)
        record('passing-margin', enabled, team, left, right, delta, old, new, compact(addition))


def samples(record):
    # Keep the raw draw fixed to expose hysteresis at the same score.
    base = weight(0x53D000, 50, 50, 0, 4.05)[1]
    before = 0
    for i, left in enumerate((14, 16, 14, 12, 14), 1):
        gap, after, bonus = margin(True, 1, left, 8, before)
        value = score(base, 0, bonus)
        x = draw(5000)
        threshold, ok = test_limit(value, False, x)
        record(
            'passing-thresholds',
            i,
            1,
            left,
            8,
            before,
            after,
            compact(base),
            0,
            compact(bonus),
            compact(value),
            0,
            5000,
            compact(x),
            compact(threshold),
            int(ok),
        )
        yield row(i, f'{left}:8', gap, before, after, f'{value:.2f}', '通過' if ok else '未過')
        before = after


def report(c, record, check):
    verify(c)
    examples(c, record)
    document(
        'weights',
        '截取：試算式與回值不同，14:8 也有兩個答案',
        [
            [
                '## 分子和分母不是同一個人',
                '',
                '限[普通臂首位過線者](passing-intercept.md)。`53CC1B/25` 等六對 `fild` 把整數轉為 float：u=候選 P+80（抄截）除以**傳者** P+64（傳球），a=[候選 P+448](passing-matrix.md) 的 float，r 為平面距離。只代有限值且分母非零。下表省略浮點捨入，條件是「小於零才回零」，不是把回值統一截到 0…100。',
                *table('11B6049', '分支', '呼叫', '負值檢查用', '其餘回值'),
                row(0, '傳者 +1524≠43', '53CF30', '10.67u+2.32+a', '10.67u+2.32+a'),
                row(0, '傳者 +1524=43', '53CF80', '15.67u+2.32+a', 'min(15,15.67u+2.32+a)'),
                row(1, '非 K1，r<12', '53D000', '6.67u+2.32+a', '10.67u+2.32+a'),
                row(1, '非 K1，r≥12', '53D050', '(2r−17.33)u+a', '10.67u+2.32+a'),
                row(1, 'K1，r<8', '53D0A0', '—', '4.21u+2.32+a'),
                row(1, 'K1，r≥8', '53D0D0', '—', '4.21u+2.32+0'),
                '',
                '例如 u=1、a=−10，`53D000` 會因 −1.01<0 回 0，而不是 2.99。`53D0D0` 雖然傳入 a，`53D0E6` 加的是第四個參數。**若 K 不變，最後一列走不到**：普通臂 K=1 需 r≤d<8，另一臂 K=1 且 d≥8 早已返回。表保留代入值作對照。',
            ],
            [
                '## 同樣比分為何不同？',
                '',
                '`545460` 複製傳者 C+2168 起四欄，`53CD90…B2` 只加第一個 float。`579A00` 清此欄也清 C+1896。若 `11B6850` 為 0，跳過下面兩步（不改舊旗，也不套舊旗加值）：',
                '',
                '1. 候選 P+32 非零取 `L+752 − L+756`，為零反向相減。這對總分另見 [6603](scoring.md)。差 ≥8 寫傳者 C+1896=1，≤4 清，**5…7 沿用**。',
                '2. 新旗非零再加約 6.6，最後進 `4CBF20(總和,1)`。以下用 `53D000`、u=1、a=0、C+2168=0、候選隊欄 1，固定[偶數比較](passing-skills.md)與 r 原數 5000（x 約 15.26）。這是連續代值，不是重播。',
                *table('次', '兩欄', '差', '舊旗', '新旗', '傳值', '測試'),
                *samples(record),
                '',
                '測試通過還要檢查候選狀態；只有 `53CF04` 寫鍵才是這條路的成功，不能用總和當作已換手。',
            ],
        ],
        check,
    )
