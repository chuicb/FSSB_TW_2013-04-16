"""The alternate 24 branch consumes the flag before the two eligibility distances are known."""

from itertools import product

from client import instructions, require, row, single, table
from creation_ui import witnesses
from opening_probe import compact, direct, string
from passing_probe import CHAR, document, literal, slots
from passing_timing import LISTS

TABLES = {
    'passing-special-calls': 'target caller callVA',
    'passing-special': 'p jump senderR targetR d senderLimit targetLimit clear2252 clear2256 outcome no',
    'passing-aim': 'targetR advance distance horizontal vertical',
    'passing-24': 'no list clip rawPassOut caller state queue char1444 ball1348 ball1350',
}
CALLS = {
    0x5488B0: (0x4CDD07,),
    0x51FF70: (0x52E556, 0x548E09, 0x98E955, 0xA18D52, 0xA5FECD),
    0x49E9D0: (0x52006F,),
    0x520110: (0x52FEDB,),
    0x5201E0: (0x52F654,),
}


def limits(p, jump):
    return single(10 + p * 3 * single(0.0058)), single(4 + jump * single(0.027))


def special(p, jump, sender, target, d):
    a, b = limits(p, jump)
    if single(sender) > a:
        return '傳者範圍', None
    if single(target) > b:
        return '目標範圍', None
    return '51FF70', 8 if single(d) <= 5 else 7


def advance(target):
    r = single(target)
    return single(r - 2 * r / single(3.7))


def velocity(distance):
    u = single(distance)
    if u > 5:
        return single(0.75 * u + 5.75), 6.5
    return single(single(0.0246) * u * u + single(0.6619) * u + single(0.8417)), single(7.3)


def verify(c):
    instructions(
        c,
        {
            0x4CDCF5: 'movzx ecx, byte ptr [eax + 0x8cc]',
            0x4CDD07: 'call 0x5488b0',
            0x4CDD0F: 'cmp dword ptr [ebp - 0x38], 0',
            0x4CDD13: 'je 0x4cdd1a',
            0x4CDD15: 'jmp 0x4ce13f',
            0x5488E4: 'mov byte ptr [eax + 0x8cc], 0',
            0x5488F3: 'fstp dword ptr [ecx + 0x8d0]',
            0x548910: 'mov eax, dword ptr [edx + 0x8c]',
            0x548916: 'call eax',
            0x53A574: 'call 0x477f30',
            0x53A579: 'fldz',
            0x53A57B: 'fstp dword ptr [ebp - 8]',
            0x53A581: 'call 0x487d10',
            0x53A589: 'ret 0x18',
            0x548976: 'call 0x53a560',
            0x54897B: 'fstp dword ptr [ebp - 0x28]',
            0x5489C1: 'call 0x53a560',
            0x5489C6: 'fstp dword ptr [ebp - 0x10]',
            0x5489CF: 'mov eax, dword ptr [edx + 0x4e8]',
            0x5489D5: 'fild dword ptr [eax + 0x40]',
            0x5489D8: 'fmul qword ptr [0x111e348]',
            0x5489DE: 'fmul qword ptr [0x107e638]',
            0x5489E4: 'fadd qword ptr [0x111e370]',
            0x5489EA: 'fstp dword ptr [ebp - 0x2c]',
            0x5489F0: 'fild dword ptr [ecx + 0x38]',
            0x5489F3: 'fmul qword ptr [0x107e9a8]',
            0x5489F9: 'fadd qword ptr [0x107ab58]',
            0x5489FF: 'fstp dword ptr [ebp - 0x24]',
            0x548A02: 'fld dword ptr [ebp - 0x28]',
            0x548A05: 'fld dword ptr [ebp - 0x2c]',
            0x548A08: 'fcompp',
            0x548A0F: 'jne 0x548e15',
            0x548A15: 'fld dword ptr [ebp - 0x10]',
            0x548A18: 'fld dword ptr [ebp - 0x24]',
            0x548A1B: 'fcompp',
            0x548A22: 'jne 0x548e15',
            0x548A65: 'call 0x53a560',
            0x548A6A: 'fstp dword ptr [ebp - 0x5c]',
            0x548A81: 'add ecx, 0x164',
            0x548A87: 'call 0x477f30',
            0x548A8E: 'fstp dword ptr [ebp - 0x78]',
            0x548A94: 'call 0x487d60',
            0x548A99: 'fld dword ptr [ebp - 0x10]',
            0x548A9C: 'fadd dword ptr [ebp - 0x10]',
            0x548A9F: 'fdiv qword ptr [0x107f7e0]',
            0x548AA5: 'fsubr dword ptr [ebp - 0x10]',
            0x548AA8: 'fstp dword ptr [ebp - 0x60]',
            0x548AF5: 'call 0x487cb0',
            0x548AFA: 'fld dword ptr [ebp - 0x5c]',
            0x548AFD: 'fcomp qword ptr [0x107a3b8]',
            0x548B05: 'test ah, 0x41',
            0x548B08: 'jne 0x548b10',
            0x548B0A: 'mov byte ptr [ebp - 0x45], 7',
            0x548B10: 'mov byte ptr [ebp - 0x45], 8',
            0x548B50: 'mov edx, dword ptr [eax + 0xa0]',
            0x548B56: 'call edx',
            0x548B72: 'mov eax, dword ptr [edx + 0x80]',
            0x548B78: 'call eax',
            0x548B7A: 'push 0x107e670',
            0x548BA3: 'push 0x107ecd0',
            0x548BE0: 'push 0x18',
            0x548BEF: 'call 0x534dc0',
            0x534E0D: 'call 0x43e550',
            0x534E57: 'call 0xb3b080',
            0x548BFF: 'fld1',
            0x548C01: 'fstp dword ptr [ebp - 0x94]',
            0x548C0D: 'add eax, 0x64c',
            0x548C73: 'call 0x53a510',
            0x53A524: 'call 0x477f30',
            0x53A52B: 'fstp dword ptr [ebp - 8]',
            0x53A531: 'call 0x487d10',
            0x53A539: 'fstp dword ptr [edx]',
            0x53A53E: 'call 0x487d60',
            0x548CA3: 'call 0x487d60',
            0x548CA8: 'fld dword ptr [ebp - 0x14]',
            0x548CAB: 'fcomp qword ptr [0x107a3b8]',
            0x548CB3: 'test ah, 0x41',
            0x548CB6: 'jp 0x548ce3',
            0x548CBB: 'fmul dword ptr [ebp - 0x14]',
            0x548CBE: 'fmul qword ptr [0x107f7d8]',
            0x548CC7: 'fmul qword ptr [0x107f7d0]',
            0x548CCD: 'fadd qword ptr [0x107f7c8]',
            0x548CD3: 'faddp st(1)',
            0x548CD5: 'fstp dword ptr [ebp - 0x64]',
            0x548CD8: 'fld dword ptr [0x107f7c0]',
            0x548CE6: 'fmul qword ptr [0x107e988]',
            0x548CEC: 'fadd qword ptr [0x107f7b8]',
            0x548CF5: 'fld dword ptr [0x107ece4]',
            0x548D6D: 'add ecx, 0x658',
            0x548DFC: 'movzx eax, byte ptr [ebp - 0x45]',
            0x548E01: 'push 0x18',
            0x548E09: 'call 0x51ff70',
            0x548E0E: 'mov eax, 1',
            0x548E15: 'xor eax, eax',
        },
    )
    instructions(
        c,
        {
            0x51FF7F: 'mov dword ptr [eax + 0x590], ecx',
            0x51FF88: 'add edx, 0x64c',
            0x51FFA2: 'add ecx, 0x658',
            0x51FFD5: 'fld dword ptr [ebp + 0x38]',
            0x520008: 'mov dword ptr [eax + 0x5dc], ecx',
            0x520014: 'mov byte ptr [edx + 0x5e5], al',
            0x52006F: 'call 0x49e9d0',
            0x49EAAD: 'mov eax, dword ptr [edx + 0x138]',
            0x49EAB3: 'call eax',
            0x49EAB5: 'cmp dword ptr [ebp + 8], 1',
            0x49EAE6: 'call 0x5813c0',
            0x49EBB9: 'mov eax, dword ptr [edx + 0x94]',
            0x49EBBF: 'call eax',
            0x52FE8B: 'push 0x107e670',
            0x52FECC: 'cmp dword ptr [eax + 0x5dc], 0x18',
            0x52FED3: 'jne 0x52ff04',
            0x52FEDB: 'call 0x520110',
            0x52FEE0: 'mov dword ptr [ebp - 0x6284], 1',
            0x52FEFF: 'jmp 0x5346d6',
            0x52FF04: 'push 4',
            0x520122: 'call 0x480650',
            0x520159: 'mov eax, dword ptr [edx + 0xe0]',
            0x52015F: 'call eax',
            0x520193: 'mov eax, dword ptr [edx + 0xdc]',
            0x520199: 'call eax',
            0x52019E: 'mov dword ptr [ecx + 0x5a4], 2',
            0x5201B1: 'mov byte ptr [eax + 0x544], 1',
            0x5201C1: 'mov byte ptr [edx + 0x546], 1',
            0x5201D1: 'call 0x49b2a0',
            0x52F654: 'call 0x5201e0',
        },
    )
    slots(c, CHAR, {32: 0x47C750, 35: 0x47C800, 78: 0x534ED0})
    slots(c, 0x107E0E4, {55: 0x47CC10, 56: 0x47CC40})
    require(
        string(c, 0x548B7A) == string(c, 0x52FE8B) == 'PassOut' and string(c, 0x548BA3) == 'BALL', 'ball sample'
    )
    for pc, value in {
        0x5489D8: 3,
        0x5489DE: 0.0058,
        0x5489E4: 10,
        0x5489F3: 0.027,
        0x5489F9: 4,
        0x548A9F: 3.7,
        0x548AFD: 5,
        0x548CAB: 5,
        0x548CBE: 0.0246,
        0x548CC7: 0.6619,
        0x548CCD: 0.8417,
        0x548CD8: 7.3,
        0x548CE6: 0.75,
        0x548CEC: 5.75,
        0x548CF5: 6.5,
    }.items():
        require(literal(c, pc)[3] == single(value), f'{pc:X}: special coefficient')
    witnesses(
        c,
        {
            198174: '5488B0',
            251846: '2252) = 0',
            251847: '2256) = 0.0',
            251853: '356)',
            251861: '356)',
            251868: '3.0',
            251869: '56)',
            251875: 'v42, v43, v44',
            251880: '3.700',
            251888: '5.0',
            251903: '24, v32',
            251905: '1.0',
            251917: '&v45',
            251925: '5.0',
            251932: '0.024',
            251943: '51FF70',
            251956: '*(_DWORD *)a2',
            232692: 'a13',
            232706: 'a2',
            232707: 'a3',
            232717: '49E9D0',
            175691: '5813C0',
            240014: '24',
            240016: '520110',
            232744: '480650',
            232755: '1444)',
            232756: '1348)',
            232757: '1350)',
            232758: '6, 20, 0',
        },
    )


def report(c, times, record, check):
    verify(c)
    direct(c, 'passing-special-calls', CALLS, record)
    for p, jump in product((0, 50, 100), repeat=2):
        a, b = limits(p, jump)
        for da, db, d in product((-0.01, 0, 0.01), (-0.01, 0, 0.01), (4.99, 5, 5.01)):
            x, y = single(a + da), single(b + db)
            label, n = special(p, jump, x, y, d)
            record(
                'passing-special',
                p,
                jump,
                compact(x),
                compact(y),
                compact(d),
                compact(a),
                compact(b),
                1,
                1,
                label,
                n,
            )
    rows = []
    for target, u in product((1, 4, 5.35), (0, 1, 4.99, 5, 5.01, 7)):
        h, v = velocity(u)
        record('passing-aim', compact(target), compact(advance(target)), compact(u), compact(h), compact(v))
        if target == 4:
            rows.append(row(u, compact(h), compact(v)))
    for n, g in product((7, 8), LISTS):
        (clip,) = times[24, n, g]
        require(abs(clip.raw * 30 - (14 - n)) < 1e-5, '24 event frame')
        record('passing-24', n, g, clip.key, f'{clip.raw:.9g}', '52FEDB', 24, 2, 2, 1, 1)
    document(
        'special',
        '四條距離分支之前：先試第 24 組',
        [
            [
                '## 先清，後試，失敗還有普通路徑',
                '',
                '限 `4CD8B0` L198174 已取到持球者與目標且[角色旗 +2252](passing-signal.md) 非零。`5488B0` 一開始清 +2252、+2256，目標位置取目標角色 v35。三次 `53A560` 忽略 y，回值用 x87 看：反編譯的 L251859、251867、251876 不能照抄。',
                '',
                '1. `548976` 傳者到 L+356 的水平距離 ≤ `10 + 3 × p × 0.0058`。p 是傳者 P+64。',
                '2. `5489C1` 目標到 L+356 的水平距離 R ≤ `4 + 0.027 × 目標 P+56`（[彈跳力](abilities.md)）。任一超出回 0，`4CDD13` 續走[一般流程](passing-ranges.md)，不是取消整次。兩能力各取 50 時門檻約為 10.87、5.35。',
                '3. `548A65` 才是兩人之間的距離 d。d≤5 用 8，否則 7，兩者都進 `51FF70(24,…)` 後回 1，不到 `5137E0`。`passing-special.tsv` 分別試三道比較邊界，不要求每列構成三角形。',
            ],
            [
                '## 兩次與 5 比，數值來源不同',
                '',
                '把目標朝 L+356 的水平差送 `487D60`，乘 `R − 2R / 3.7` 再加回目標，得 A。v40 取向、v32 之後 `534DC0` 按 `BALL` 和 `PassOut` 取樣，第二分量改為 1，寫 C+1612 三值。`53A510` 從這三值指向 A，再得水平距離 u。不是拿 d 或 R 重複用。',
                '',
                'u≤5 給水平係數 `0.0246u² + 0.6619u + 0.8417`、y=7.3；大於 5 改 `0.75u + 5.75`、y=6.5。水平係數乘處理過的方向分量，和 y 一起寫 +1624。下表是係數，不保證方向非零。',
                *table('u', '水平係數', 'y'),
                *rows,
            ],
            [
                '## 這次 PassOut 不是排 4',
                '',
                '`51FF70` 抄狀態、兩向量、目標鍵 C+1424 和朝向，`49E9D0(0)` 經 v78，符合本機門才有 L.v37（另見[兩種動作紀錄](passing-relay.md)）。[包內時間](passing-timing.md) M/F 的 `24:7` 都是約第 7 幀，`24:8` 約第 6 幀。這是事件位置，不是 `534CF0` 回值。',
                '',
                '`52FECC` 當前狀態 24 進 `520110` **排球 2**、B.v56、v55 各吃上述一組，C+1444=2，B+1348、1350=1，再 `49B2A0(6,20,0)`。`52FEFF` 跳到函式尾，略過[一般 PassOut](passing-events.md)的排 4。動作結束另有 `52F654 → 5201E0`。',
            ],
        ],
        check,
    )
