"""The long branches can reset the type and use a different release number. Resolve both."""

from itertools import product

from client import instructions, require, row, table
from creation_ui import witnesses
from opening_probe import compact
from passing_flight import far_limits, long_value
from passing_outcomes import states, temporary
from passing_probe import document, hx, literal
from passing_ranges import FAR, LONG
from passing_short import EVEN, Choice, Launch, checked
from passing_skills import draw, test_limit

TABLES = {
    'passing-distant': 'caller K kind local case tests temp1680 launch outNo inNo motion Wdiv arg5 arg15',
    'passing-long-tests': 'caller K kind p d h case step value raw x accepted launch',
    'passing-renumber': 'caller launch timeNo actionNo outVA timeName actionVA actionName identical',
}
ORIENTED = {
    (LONG, True): (0x4AE4E6, 0x4AE621, 0x4AE75C, 0x4AE897),
    (LONG, False): (0x4AD254, 0x4AD38C, 0x4AD4C3, 0x4AD5FB),
    (FAR, True): (0x4AC34E, 0x4AC494, 0x4AC5DA, 0x4AC720),
    (FAR, False): (0x4AB2AB, 0x4AB3EC, 0x4AB52D, 0x4AB66D),
}
FAIL = {LONG: (0x4ACFA5, 0x4AD094), FAR: (0x4AAC30, 0x4AAD1F)}
COMBO = {LONG: (0x4AD7CB, 0x4AD8D3, 0x4AD9B9), FAR: (0x4AAF21, 0x4AB029, 0x4AB10F)}


def distant(fn, k, n, case, p, h, test):
    """Types 2/3. test(value) consumes a supplied result in the same order as the selected arm."""
    require(fn in (LONG, FAR) and n in states(fn, k) and 1 <= case <= 4 and (fn != LONG or k != 1), 'long arm')
    if k == 1:
        if n <= 0:
            # 4AA4BC skips the temporary 5. Both 0 and -10 select 70/26 without changing C+1680.
            return n, Choice(0x4AC19C, 70, 26, 70, 5)
        x, y = far_limits(p)
        if test(x):
            return 1, Choice(0x4AA742, 65, 21, 66, 1)
        if test(y):
            return 1, Choice(0x4AA8CC, 65, 22, 67, 1)
        return 1, Choice(0x4AA9FD, 70, 43, 70, 1)
    passed = test(long_value(p, h))
    temp, arg = temporary(fn, k, n, passed)
    no = 41 if fn == LONG else 65
    if arg == 5:
        i = int(not test(50 if fn == LONG else 30))
        return temp, Choice(FAIL[fn][i], no, 23 + i, (39 if fn == LONG else 68) + i, 1)
    if n <= 0 or (test(50) if fn == LONG else not test(70)):
        out = EVEN[case - 1]
        return temp, Choice(ORIENTED[fn, n <= 0][case - 1], out, 11 if n <= 0 else 2, out)
    i = 0 if test(50 if fn == LONG else 20) else (1 if test(30) else 2)
    return temp, Choice(COMBO[fn][i], no, (17, 21, 22)[i], (41, 37, 38)[i] if fn == LONG else 65 + i, 1)


def paths(fn, k, n, case, p, h):
    seen = set()
    for options in product((True, False), repeat=4):
        used = []

        def select(_value, options=options, used=used):
            bit = options[len(used)]
            used.append('1' if bit else '0')
            return bit

        temp, choice = distant(fn, k, n, case, p, h, select)
        label = ''.join(used) or '—'
        if label not in seen:
            yield label, temp, choice
            seen.add(label)


def verify(c):
    instructions(
        c,
        {
            0x4ACD8C: 'call 0x4cbf20',
            0x4ACDB9: 'cmp dword ptr [ebp - 0x4c], 1',
            0x4ACDC9: 'cmp dword ptr [edx + 0x690], 5',
            0x4ACE42: 'fmul dword ptr [eax + 0x678]',
            0x4ACE96: 'mov dword ptr [ebp + 0xc], 0',
            0x4ACEA0: 'fld dword ptr [0x107e550]',
            0x4ACEAF: 'call 0x4cbf20',
            0x4AD09E: 'cmp dword ptr [ebp + 0xc], 2',
            0x4AD0A4: 'cmp dword ptr [ebp + 0xc], 3',
            0x4AD0B1: 'fld dword ptr [0x107e550]',
            0x4AD0C0: 'call 0x4cbf20',
            0x4AD0EC: 'call 0x53bca0',
            0x4AD11F: 'jmp dword ptr [eax*4 + 0x4aea60]',
            0x4AD605: 'mov dword ptr [ebp + 0xc], 0',
            0x4AD678: 'fmul dword ptr [eax + 0x678]',
            0x4AD6CF: 'fld dword ptr [0x107e550]',
            0x4AD6DE: 'call 0x4cbf20',
            0x4AD7D8: 'fld dword ptr [0x107e490]',
            0x4AD7E7: 'call 0x4cbf20',
            0x4AE315: 'mov byte ptr [ebp - 0x71], 0xb',
            0x4AE34F: 'cmp dword ptr [ebp + 0xc], 2',
            0x4AE355: 'cmp dword ptr [ebp + 0xc], 3',
            0x4AE37B: 'call 0x53bca0',
            0x4AE3AE: 'jmp dword ptr [edx*4 + 0x4aea70]',
            0x4AA4CD: 'call 0x4cbf20',
            0x4AA4FA: 'cmp dword ptr [ebp - 0x50], 1',
            0x4AA53B: 'cmp dword ptr [ebp - 0x2ac], 1',
            0x4AA5EC: 'fmul dword ptr [ecx + 0x678]',
            0x4AA604: 'call 0x4cbf20',
            0x4AA614: 'mov dword ptr [ebp + 0xc], 0',
            0x4AA78E: 'call 0x4cbf20',
            0x4AA79E: 'mov dword ptr [ebp + 0xc], 0',
            0x4AAA54: 'cmp dword ptr [ecx + 0x690], 5',
            0x4AAACD: 'fmul dword ptr [eax + 0x678]',
            0x4AAB21: 'mov dword ptr [ebp + 0xc], 0',
            0x4AAB2B: 'fld dword ptr [0x107e490]',
            0x4AAB3A: 'call 0x4cbf20',
            0x4AAD29: 'cmp dword ptr [ebp + 0xc], 2',
            0x4AAD2F: 'cmp dword ptr [ebp + 0xc], 3',
            0x4AAD3C: 'fld dword ptr [0x107e69c]',
            0x4AAD4B: 'call 0x4cbf20',
            0x4AAD5B: 'mov dword ptr [ebp + 0xc], 0',
            0x4AADCE: 'fmul dword ptr [eax + 0x678]',
            0x4AAE25: 'fld dword ptr [0x107e480]',
            0x4AAE34: 'call 0x4cbf20',
            0x4AAF2E: 'fld dword ptr [0x107e490]',
            0x4AAF3D: 'call 0x4cbf20',
            0x4AB135: 'call 0x53bca0',
            0x4AB16E: 'jmp dword ptr [ecx*4 + 0x4ac8e8]',
            0x4ABF55: 'mov byte ptr [ebp - 0x89], 0xb',
            0x4ABFDA: 'cmp dword ptr [ebp - 0x2cc], 1',
            0x4ABFE1: 'jne 0x4ac1a6',
            0x4ABFE7: 'mov byte ptr [ebp - 0x89], 0x1a',
            0x4AC05F: 'fmul dword ptr [eax + 0x678]',
            0x4AC065: 'fdiv qword ptr [0x107a3b8]',
            0x4AC1A6: 'cmp dword ptr [ebp + 0xc], 2',
            0x4AC1AC: 'cmp dword ptr [ebp + 0xc], 3',
            0x4AC1D2: 'call 0x53bca0',
            0x4AC20B: 'jmp dword ptr [eax*4 + 0x4ac908]',
        },
    )
    witnesses(
        c,
        {
            181164: 'v113, 1',
            181235: '0x46u',
            181344: '70.0',
            181357: '20.0',
            181819: 'v110 = 26',
            182224: '1680) == 5',
            182294: '50.0',
            182773: 'a3 == 2 || a3 == 3',
        },
    )
    require(
        [
            literal(c, p)[3]
            for p in (0x4ACEA0, 0x4AD0B1, 0x4AD6CF, 0x4AD7D8, 0x4AAB2B, 0x4AAD3C, 0x4AAE25, 0x4AAF2E, 0x4AC065)
        ]
        == [50, 50, 50, 30, 30, 70, 20, 30, 5],
        'distant thresholds',
    )


def cases(pairs, choices, record):
    for fn, k, d in ((LONG, 2, 15), (FAR, 2, 20), (FAR, 1, 12)):
        for n, case in product(states(fn, k), range(1, 5)):
            for label, temp, choice in paths(fn, k, n, case, 50, d):
                pair = checked(pairs, fn, choice)
                for kind in (2, 3, 7) if k == 1 else (2, 3):
                    arg5 = temp if pair.field else n
                    arg15 = 0 if pair.reset else kind
                    choices.add(Launch(k, arg15, arg5, choice))
                    record(
                        'passing-distant',
                        hx(fn),
                        k,
                        kind,
                        n,
                        case,
                        label,
                        temp,
                        hx(choice.pc),
                        *choice[1:],
                        arg5,
                        arg15,
                    )
        for raw in (0, 5000, 12000, 16384, 32767):
            used = []

            def roll(value, used=used, raw=raw):
                ok = test_limit(value, False, draw(raw))[1]
                used.append((value, ok))
                return ok

            _, choice = distant(fn, k, 1, 2, 50, d, roll)
            for j, (v, result) in enumerate(used, 1):
                record(
                    'passing-long-tests',
                    hx(fn),
                    k,
                    2,
                    50,
                    d,
                    d,
                    2,
                    j,
                    compact(v),
                    raw,
                    compact(draw(raw)),
                    int(result),
                    hx(choice.pc),
                )
            yield row(
                hx(fn),
                k,
                d,
                raw,
                ' → '.join(f'{v:g}' + ('過' if ok else '未過') for v, ok in used),
                choice.out,
                choice.take,
                choice.motion,
            )


def aliases(motions, pairs, record):
    count = 0
    for p in pairs.values():
        if p.read == p.motion:
            continue
        (a,) = motions[9, int(p.read)]
        (b,) = motions[9, int(p.motion)]
        record(
            'passing-renumber',
            hx(p.fn),
            hx(p.pc),
            p.read,
            p.motion,
            hx(a.va),
            a.name,
            hx(b.va),
            b.name,
            int(a.name == b.name),
        )
        require(a == b, hx(p.pc))
        count += 1
    require(count == 18, 'different direct release numbers')


def report(c, pairs, motions, record, check):
    verify(c)
    choices = set()
    aliases(motions, pairs, record)
    document(
        'long',
        '同一傳球在三次查詢中有幾個號碼？',
        [
            [
                '## 查了 65，為何送 66？',
                '',
                '看 `4A9EF0`、K=1、N=1。第一次通過，`4AA614` 先將外層類型清零。`4AA657` 查 `9:65`，`4AA6A2` 查 `7:21`。`4AA738` 卻推 66，`4AA742` 才呼 `5137E0`。',
                '',
                '逐一拿[18 個異號點](passing-launch.md)的兩個 9 組號碼反查 `43E550`，**18 個都同名、同選名點**。37…41 共用 `4428E1`，都是 `B_STAND_PASS_OVERHEAD_RIGHT_2`，65…69 共用 `442A91`，都是 `B_STAND_PASS_LONG_1`。同名足以對照同一組清單裡的出手時間，卻不能把後面按數字分支的程式合併。',
            ],
            [
                '## 指定傳球的遠距離路徑',
                '',
                'N 依[欄位與區域值](passing-outcomes.md)；以下的數字測試都是 `4CBF20(值,1)`。型 2/3，另列 K1 遠臂型 7，因 K≠1 進入這兩支的 d 會超過 `4B0AA0` 的 12。',
                '',
                '- K1 只看 `4A9EF0`。N 為 0 或 −10 都查 `70/26`（出手/接球），但 `4AA4BC` 跳過寫 5，`temp1680` 與 a5 仍各自保留 0 或 −10。N=1 依序試 [55、35 那兩式](passing-flight.md)，各自通過可得 `65/21`、`65/22`，都不過選 `70/43`。',
                '- K≠1：先依原三軸 h 試 `0.25p−h+40`。N≤0 即使暫值 5 仍查[四方向偶數](passing-short.md)和 `7:11`。N=1 且不過，再試 50（`4AC950`）或 30（`4A9EF0`）分 23/24，a5=5。',
                '- N=1 且第一關通過：前者再試 50，**過**取四方向偶數/2；後者試 70，**不過**才取這組。剩下兩支都可取 17、21、22，先試 50 或 20 決定 17，否則再試 30 決定 21 或 22。',
                '',
                'p=50，N=1，型 2、case 2、d=h；每一步為方便比對都代同一個 raw、偶數臂。`passing-distant.tsv` 另列所有布林分支，tests 的 1/0 是依序通過／不過，— 為不測試，不含先前決定 N 的呼叫。',
                *table('函式', 'K', 'd', 'raw', '測試次序', '查 9', '查 7', '送 9'),
                *cases(pairs, choices, record),
            ],
        ],
        check,
    )
    return choices
