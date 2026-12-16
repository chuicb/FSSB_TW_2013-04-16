"""The 11:* pairing test, seven angular outcomes, and two reached tables for the pivot path."""

from itertools import product
from math import pi

from client import instructions, require, row, single, table
from creation_ui import witnesses
from opening_probe import compact
from passing_probe import hx, indexed, ins
from passing_ranges import neighbor
from releases import mapping
from step_probe import document, reals
from step_start import start

TABLES = {
    'step-pending': 'C1528 mate result paired flag1789 targetVA clear1524 runningNo',
    'step-pivots': 'C1776 code jumpTable entryVA storeVA no selectVA motion',
    'step-turn': 'oldUnits newUnits difference code ordinary special',
    'step-turn-limits': 'nominal sign ulp magnitude wrapped code',
}
# Compare against double pi but add/subtract an extended single 2*pi.
SMALL, MEDIUM, LARGE = (single(n * pi / 8) for n in (1, 3, 5))
JUMPS = {1: 0x52BB04, 3: 0x52BAE8}
PIVOT = {1: (17, 5, 6, 8, 1, 2, 4), 3: (18, 21, 19, 20, 22, 23, 20)}


def classify(old, new):
    value = single(single(old) - single(new))
    require(abs(value) <= 4 * pi, 'one input turn')
    while value >= pi:
        value = single(value - single(2 * pi))
    while value <= -pi:
        value = single(value + single(2 * pi))
    size = abs(value)
    code = 0 if size <= SMALL else 1 if size < MEDIUM else 2 if size < LARGE else 3
    return value, code + 3 if value < 0 and code else code


def pivot(code, mode):
    require(code in range(7), 'turn bucket')
    return PIVOT[3 if mode == 3 else 1][code]


def verify(c):
    instructions(
        c,
        {
            0x4CA11D: 'call 0x53ec60',
            0x4CA133: 'movzx eax, byte ptr [edx + 0x6fd]',
            0x4CA13C: 'jne 0x4ca24d',
            0x4CA273: 'call eax',
            0x4CA281: 'fld dword ptr [edx + 0x428]',
            0x4CA287: 'fstp dword ptr [ecx + 0x42c]',
            0x4CA28E: 'fld dword ptr [ebp - 0xd8]',
            0x4CA29E: 'fld dword ptr [eax + 0x42c]',
            0x4CA2A8: 'fld1',
            0x4CA2EF: 'call 0x52b820',
            0x52B84E: 'call 0x5813c0',
            0x52B885: 'cmp dword ptr [eax + 0x6f0], 3',
            0x52B895: 'mov dword ptr [ecx + 0x5dc], 0x21',
            0x52B8A0: 'fld dword ptr [ebp + 0x24]',
            0x52B8A7: 'fld dword ptr [ebp + 0x20]',
            0x52B8B0: 'call 0x4d4690',
            0x52B8BE: 'cmp dword ptr [ebp - 0x14], 6',
            0x52B8C7: 'jmp dword ptr [eax*4 + 0x52bae8]',
            0x52B928: 'mov dword ptr [edx + 0x6f0], 1',
            0x52B943: 'call 0x4d4690',
            0x52B94E: 'mov dword ptr [eax + 0x5dc], 0x21',
            0x52B95B: 'cmp dword ptr [ecx + 0x6f0], 1',
            0x52B96A: 'cmp dword ptr [ebp - 0x18], 6',
            0x52B973: 'jmp dword ptr [eax*4 + 0x52bb04]',
            0x52B9D4: 'cmp dword ptr [edx + 0x6f0], 2',
            0x52B9EC: 'jmp dword ptr [ecx*4 + 0x52bb20]',
            0x52BA7A: 'fstp dword ptr [edx + 0x428]',
            0x52BAAA: 'mov dword ptr [eax + 0x5dc], ecx',
            0x52BAB6: 'mov byte ptr [edx + 0x5e5], al',
            0x52BAC2: 'fstp dword ptr [ecx + 0x608]',
            0x52BACB: 'mov dword ptr [edx + 0x6f0], 0',
            0x52BADA: 'call 0x4a0c20',
            0x4A0CE5: 'mov edx, dword ptr [eax + 0x138]',
            0x4A0CEB: 'call edx',
            0x4A0CF4: 'call 0x5813c0',
            0x4A0D6F: 'mov eax, dword ptr [edx + 0xc0]',
            0x4A0D84: 'call 0x5493e0',
        },
    )
    instructions(
        c,
        {
            0x4D4699: 'fld dword ptr [ebp + 8]',
            0x4D469C: 'fsub dword ptr [ebp + 0xc]',
            0x4D469F: 'fstp dword ptr [ebp - 4]',
            0x4D46A5: 'fcomp qword ptr [0x111e380]',
            0x4D46AD: 'test ah, 1',
            0x4D46B0: 'jne 0x4d46c0',
            0x4D46B5: 'fsub qword ptr [0x107dd58]',
            0x4D46BB: 'fstp dword ptr [ebp - 4]',
            0x4D46C3: 'fcomp qword ptr [0x107dd50]',
            0x4D46CB: 'test ah, 0x41',
            0x4D46CE: 'jp 0x4d46de',
            0x4D46D3: 'fadd qword ptr [0x107dd58]',
            0x4D46D9: 'fstp dword ptr [ebp - 4]',
            0x4D46E1: 'fcomp qword ptr [0x111e340]',
            0x4D46EC: 'jne 0x4d47ac',
            0x4D46FB: 'call 0xfe0e92',
            0x4D470F: 'fcomp qword ptr [0x107ecc8]',
            0x4D471F: 'fcomp qword ptr [0x107ec58]',
            0x4D472C: 'mov eax, 3',
            0x4D473B: 'fcomp qword ptr [0x107ecc0]',
            0x4D4746: 'jne 0x4d4764',
            0x4D474B: 'fcomp qword ptr [0x107ecb8]',
            0x4D4758: 'mov eax, 1',
            0x4D4767: 'fcomp qword ptr [0x107ecb8]',
            0x4D4772: 'jne 0x4d4790',
            0x4D4777: 'fcomp qword ptr [0x107ecc8]',
            0x4D4784: 'mov eax, 2',
            0x4D4793: 'fcomp qword ptr [0x107ecc0]',
            0x4D47B5: 'call 0xfe0e92',
            0x4D47C9: 'fcomp qword ptr [0x107ecc8]',
            0x4D47D9: 'fcomp qword ptr [0x107ec58]',
            0x4D47E6: 'mov eax, 6',
            0x4D47F2: 'fcomp qword ptr [0x107ecc0]',
            0x4D4802: 'fcomp qword ptr [0x107ecb8]',
            0x4D480F: 'mov eax, 4',
            0x4D481B: 'fcomp qword ptr [0x107ecb8]',
            0x4D482B: 'fcomp qword ptr [0x107ecc8]',
            0x4D4838: 'mov eax, 5',
            0x4D4844: 'fcomp qword ptr [0x107ecc0]',
        },
    )
    witnesses(
        c,
        {
            196423: '52B820',
            201132: 'a1 - a2',
            201134: '-3.1415',
            201139: '1.96349',
            201141: '0.39269',
            201143: '1.17809',
            237391: '5813C0',
            237425: '= 1',
            237428: '== 1',
            237457: '== 2',
            237501: '= 0',
            237502: '4A0C20',
            176461: '5493E0',
        },
    )
    reals(
        c,
        {
            0x4D46A5: pi,
            0x4D46C3: -pi,
            0x4D46B5: single(2 * pi),
            0x4D46D3: single(2 * pi),
            0x4D46E1: 0,
            0x4D470F: LARGE,
            0x4D471F: single(pi),
            0x4D473B: SMALL,
            0x4D474B: MEDIUM,
            0x4D4767: MEDIUM,
            0x4D4777: LARGE,
            0x4D47C9: LARGE,
            0x4D47D9: single(pi),
            0x4D47F2: SMALL,
            0x4D4802: MEDIUM,
        },
    )


def report(c, motions, record, check):
    verify(c)
    pairs = mapping(c)
    for n, flag in product(range(256), range(2)):
        mate, result = pairs.get(n, (0, -1))
        req = start(4, True, 0, paired=result != -1, armed=flag)
        record('step-pending', n, mate, result, int(result != -1), flag, hx(req.call), int(req.clear), req.no)
    rows = []
    for code in range(7):
        entries = []
        for mode, jump in JUMPS.items():
            entry = indexed(c, jump, code)
            store, op, z = ins(c, entry, 1)
            n = pivot(code, mode)
            require(op == 'mov' and '+ 0x5e5]' in z and int(z.split(', ')[1], 0) == n, hx(store))
            (s,) = motions[33, n]
            record('step-pivots', mode, code, hx(jump), hx(entry), hx(store), n, hx(s.va), s.name)
            entries.extend((n, s.name))
        rows.append(row(code, *entries))
    for a, b in product(range(8), repeat=2):
        v, code = classify(a * pi / 4, b * pi / 4)
        record('step-turn', a, b, compact(v), code, pivot(code, 1), pivot(code, 3))
    limits = []
    for d, t in zip((22.5, 67.5, 112.5, 180), (SMALL, MEDIUM, LARGE, single(pi)), strict=True):
        for sign in (-1, 1):
            out = []
            for ulp in (-1, 0, 1):
                mag = neighbor(t, ulp)
                w, code = classify(sign * mag, 0)
                record('step-turn-limits', d, sign, ulp, compact(mag), compact(w), code)
                out.append(code)
            limits.append(row(d, sign, compact(t), *out))
    document(
        'turn',
        '為何有方向卻不交跑步？待處理 11 與第 33 組',
        [
            [
                '## 兩道門，不能把回零當成沒配對',
                '',
                f'在[起步門檻](step-start.md)內，`53EC60` 要求 C+1524=11，且 `43E160(+1528)` 不回 −1。沿用[射球配對](court-events.md)的 C 與 PE 解表：共 {len(pairs)} 個 byte 命中。例 2→1 回 1，58→57 回 **0**，這裡兩個都算；73、74 都不算。`step-pending` 用 +1588=0 使兩個跑步分支也能區分。',
                '',
                '再設 +1789 非零。`4CA273` 從 v79 取新角，備份舊角後交 `52B820`。若 `5813C0` 通過，原 +1776=3 看右邊一對；否則 `52B928` **先寫 1**，再問 `4D4690`，這次看左邊一對。另有表 `52BB20`，要比較時仍是 2，不能以呼入前為 2 就算進去。',
                *table('碼', '普通 33:', '選名字串', '原值 3', '選名字串'),
                *rows,
                '',
                '不通過本機門則有抄入位置、角與原組型的分支。兩路尾部把傳入倍率（此處 1）寫 +1544，清 +1776，`4A0C20` 呼 v78、本機才另交 L.v48，再寫 64 B 列。上表是查表結果，不是已看到畫面。',
            ],
            [
                '## 不是四捨五入至最近 45°',
                '',
                '`4D4690` 計舊角減新角。先做 ≥π 的減法迴圈，再做 ≤−π 的加法迴圈，**不是反覆在兩者之間來回**。比較的是 double π，但圈長是單精度的 2π。以下差值取各門檻的正負號，欄「前／後」按絕對值移一個單精度值。',
                *table('名義度', '號', '門檻弧度量', '前', '恰為', '後'),
                *limits,
                '',
                '≤22.5° 是 0，恰 67.5° 已進 2／5，恰 112.5° 已進 3／6，沒有獨立 135° 碼。正負單精度 π 兩例均得到正的 π 和碼 3。`step-turn` 則先將兩個角分別存單精度才相減，不能用整數格差直接替代。',
            ],
        ],
        check,
    )
