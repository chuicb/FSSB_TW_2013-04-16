"""C+1680 and its shadow locals in the four call chains, not statistics on play."""

from itertools import product

from client import instructions, require, row, single, table
from creation_ui import witnesses
from opening_probe import compact
from passing_flight import FRAMES
from passing_probe import CHAR, document, hx, indexed, ins, literal, slots
from passing_ranges import FAR, LONG, MIDDLE, SHORT
from passing_skills import draw, test_limit

TABLES = {
    'passing-outcome-stores': 'caller storeVA expression',
    'passing-loss': 'caller K trial1 trial2 trial3 mod2 local early1680 next1680',
    'passing-pressure': 'kind p testValue cap flag2240 raw x status override',
    'passing-quotients': 'd steal p quotient scale weight odd raw x accepted local',
    'passing-local': 'caller K changed local test3 temp1680 arg5 at5137',
}
OVERRIDES = (40, 41, 39, 38)
WRITES = {
    SHORT: ('初值', '−6', '−4/−5', '6…9'),
    MIDDLE: ('初值', '−7…−9', '−2', '−1', '−3', '6…9'),
    LONG: ('初值', '−7…−9', '−2', '−1', '−3', '5'),
    FAR: ('初值', '−10', '−7…−9', '−2', '−1', '−3', '5'),
}


def far_weight(d, steal, p):
    """Positive pass stat, nonnegative steal. This branch does a signed integer divide first."""
    require(p > 0 and steal >= 0 and d >= 0, 'K1 second test')
    q = steal // p
    scale = single(2 * single(d) * single(0.1))
    return q, scale, max(0.0, single(q * (scale * single(2.32) + single(10.67))))


def loss(fn, layout, enabled, first, second=False, third=False, mod=0):
    if not enabled:
        return 0
    if fn == FAR and layout == 1:
        return 0 if first else -10
    if not first:
        return 0
    if fn == SHORT:
        return -(4 + mod % 2)
    # 4A3D80() is a literal zero. Its extra trial cannot pass.
    return -2 if second else -1 if third else -3


def pressure_test(kind, p):
    coeff = {43: 0.09, 6: 0.1}.get(kind, 0.12)
    return single(10 - single(p) * single(coeff))


def pressure(angle, d):
    return angle <= 60 and d <= 1.5


def original(gate, inside, value, x, flag, mod):
    if gate and inside and (flag or (value > 0 and x < min(2, value))):
        return 6 + mod % 4
    return 1


def override(status):
    return OVERRIDES[status - 6] if 6 <= status <= 9 else None


def temporary(fn, layout, status, passed):
    """Separate the local, the flag just before the motion fork and the fifth argument of 5137E0."""
    if (fn == LONG or (fn == FAR and layout != 1)) and (status != 1 or not passed):
        return 5, 5 if status == 1 else status
    return status, status


def states(fn, layout):
    if fn == SHORT:
        return (0, -4, -5, 1, 6, 7, 8, 9)
    if fn == MIDDLE:
        return (0, -2, -1, -3, 1, 6, 7, 8, 9)
    if fn == FAR and layout == 1:
        return (0, -10, 1)
    return (0, -2, -1, -3, 1)


def verify(c):
    slots(c, CHAR, {70: 0x4CC7D0})
    instructions(
        c,
        {
            0x4A6627: 'mov dword ptr [ebp - 0x3c], 0',
            0x4A66F8: 'mov dword ptr [ebp - 0x3c], 1',
            0x4A6708: 'mov dword ptr [ecx + 0x690], edx',
            0x4A670E: 'cmp dword ptr [0x11b6858], 0',
            0x4A6721: 'cmp dword ptr [eax + 0x690], 0',
            0x4A672E: 'fld dword ptr [0x107e550]',
            0x4A6737: 'call 0x4a3d70',
            0x4A3D73: 'fldz',
            0x4A674E: 'call 0x4cbf20',
            0x4A675F: 'fucompp',
            0x4A6766: 'jnp 0x4a677a',
            0x4A676E: 'mov dword ptr [edx + 0x690], 0xfffffffa',
            0x4A677A: 'call 0xaeaa00',
            0x4A677F: 'and eax, 0x80000001',
            0x4A678B: 'add eax, 4',
            0x4A6794: 'imul eax, eax, -1',
            0x4A679D: 'mov dword ptr [ecx + 0x690], eax',
            0x4A67AF: 'mov dword ptr [ebp - 0x3c], eax',
            0x4A67B6: 'cmp dword ptr [0x11b6a2c], 0',
            0x4A67C9: 'cmp dword ptr [ecx + 0x690], 1',
            0x4A681B: 'mov edx, dword ptr [eax + 0x118]',
            0x4A6821: 'call edx',
            0x4A682E: 'cmp dword ptr [ebp + 0xc], 0x2b',
            0x4A683D: 'cmp dword ptr [ebp + 0xc], 6',
            0x4A686A: 'call 0x4a3d90',
            0x4A687F: 'call 0x5485f0',
            0x4A6894: 'call 0x4cc000',
            0x4A689E: 'jne 0x4a68a8',
            0x4A68A6: 'je 0x4a6925',
            0x4A68A8: 'call 0xaeaa00',
            0x4A68AD: 'and eax, 0x80000003',
            0x4A68B9: 'add eax, 6',
            0x4A68C2: 'mov dword ptr [ecx + 0x690], eax',
            0x4A68D7: 'mov byte ptr [ebp - 0x3d], 1',
            0x4A6902: 'jmp dword ptr [eax*4 + 0x4a9ed0]',
            0x4A6949: 'mov byte ptr [ebp - 0x35], 0xa',
            0x4A6953: 'cmp dword ptr [eax + 0x690], -6',
            0x4A695A: 'jne 0x4a6960',
            0x4A695C: 'mov byte ptr [ebp - 0x35], 0x19',
            0x4A3D9F: 'fmul qword ptr [0x107e680]',
            0x4A3DA5: 'fsubr qword ptr [0x111e370]',
            0x4A3DBE: 'fmul qword ptr [0x107e678]',
            0x4A3DDD: 'fmul qword ptr [0x107dda8]',
            0x4CC009: 'call 0xb33c60',
            0x4CC01E: 'fcomp qword ptr [0x111e340]',
            0x4CC031: 'call 0x4cc090',
            0x4CC039: 'fcompp',
            0x4CC042: 'call 0x4cc090',
            0x4CC047: 'fstp dword ptr [ebp + 8]',
            0x4CC054: 'fcompp',
            0x4CC05B: 'jnp 0x4cc06f',
            0x4CC093: 'fld dword ptr [0x107a908]',
            0x4CC82E: 'call 0x53a510',
            0x4CC891: 'call 0x581610',
            0x4CC8AE: 'call 0x581500',
            0x4CC920: 'call 0x53a510',
            0x4CC9A0: 'call 0x53a560',
            0x4CC9A5: 'fstp dword ptr [ebp - 0x10]',
            0x4CC9AB: 'fcomp qword ptr [0x107e4a8]',
            0x4CC9B6: 'jp 0x4cc9cc',
            0x4CC9BB: 'fcomp qword ptr [0x107e428]',
            0x4CC9C6: 'jp 0x4cc9cc',
            0x5485FA: 'mov al, byte ptr [eax + 0x8c0]',
            0x4AEC7C: 'mov dword ptr [ebp - 0x3c], 0',
            0x4AED53: 'mov dword ptr [ebp - 0x3c], 1',
            0x4AED63: 'mov dword ptr [ecx + 0x690], edx',
            0x4AED69: 'cmp dword ptr [0x11b6858], 0',
            0x4AED7C: 'cmp dword ptr [eax + 0x690], 0',
            0x4AEDA4: 'call 0x4a3d80',
            0x4A3D83: 'fldz',
            0x4AEDBB: 'call 0x4cbf20',
            0x4AEDDA: 'call 0x4cbf20',
            0x4AEDF3: 'add edx, 7',
            0x4AEDFF: 'mov dword ptr [eax + 0x690], edx',
            0x4AEE16: 'call 0x4cbf20',
            0x4AEE28: 'mov dword ptr [edx + 0x690], 0xfffffffe',
            0x4AEE43: 'call 0x4cbf20',
            0x4AEE55: 'mov dword ptr [ecx + 0x690], 0xffffffff',
            0x4AEE67: 'mov dword ptr [edx + 0x690], 0xfffffffd',
            0x4AEE7D: 'mov dword ptr [ebp - 0x3c], ecx',
            0x4AEE84: 'cmp dword ptr [0x11b6a2c], 0',
            0x4AEE97: 'cmp dword ptr [edx + 0x690], 1',
            0x4AEEE9: 'mov eax, dword ptr [edx + 0x118]',
            0x4AEEEF: 'call eax',
            0x4AEF38: 'call 0x4a3d90',
            0x4AEF4D: 'call 0x5485f0',
            0x4AEF62: 'call 0x4cc000',
            0x4AEF87: 'add eax, 6',
            0x4AEF90: 'mov dword ptr [edx + 0x690], eax',
            0x4AEFD0: 'jmp dword ptr [ecx*4 + 0x4b0a10]',
            0x4ACB85: 'mov dword ptr [ebp - 0x4c], 0',
            0x4ACC56: 'mov dword ptr [ebp - 0x4c], 1',
            0x4ACC66: 'mov dword ptr [edx + 0x690], eax',
            0x4ACC6C: 'cmp dword ptr [0x11b6858], 0',
            0x4ACC7F: 'cmp dword ptr [ecx + 0x690], 0',
            0x4ACCB6: 'call 0x4cbf20',
            0x4ACCC8: 'call 0x4a3d80',
            0x4ACCD7: 'call 0x4cbf20',
            0x4ACCFC: 'mov dword ptr [eax + 0x690], edx',
            0x4ACD13: 'call 0x4cbf20',
            0x4ACD25: 'mov dword ptr [edx + 0x690], 0xfffffffe',
            0x4ACD40: 'call 0x4cbf20',
            0x4ACD52: 'mov dword ptr [ecx + 0x690], 0xffffffff',
            0x4ACD64: 'mov dword ptr [edx + 0x690], 0xfffffffd',
            0x4ACD7A: 'mov dword ptr [ebp - 0x4c], ecx',
            0x4ACD8C: 'call 0x4cbf20',
            0x4ACD9E: 'cmp dword ptr [eax + 0x690], 1',
            0x4ACDAF: 'mov dword ptr [ecx + 0x690], 5',
            0x4ACDB9: 'cmp dword ptr [ebp - 0x4c], 1',
            0x4ACDBD: 'jne 0x4ae30b',
            0x4ACDC9: 'cmp dword ptr [edx + 0x690], 5',
            0x4AA173: 'mov dword ptr [ebp - 0x50], 0',
            0x4AA24A: 'mov dword ptr [ebp - 0x50], 1',
            0x4AA25A: 'mov dword ptr [edx + 0x690], eax',
            0x4AA260: 'cmp dword ptr [0x11b6858], 0',
            0x4AA273: 'cmp dword ptr [ecx + 0x690], 0',
            0x4AA2F5: 'fld dword ptr [ebp - 0x2c]',
            0x4AA2F8: 'fmul qword ptr [0x107dda8]',
            0x4AA2FE: 'fadd st(0), st(0)',
            0x4AA312: 'mov eax, dword ptr [edx + 0x50]',
            0x4AA315: 'cdq',
            0x4AA316: 'idiv dword ptr [ecx + 0x40]',
            0x4AA31F: 'fild dword ptr [ebp - 0x2f4]',
            0x4AA328: 'fmul qword ptr [0x107e6b0]',
            0x4AA32E: 'fadd qword ptr [0x107e6a8]',
            0x4AA334: 'fmulp st(1)',
            0x4AA33C: 'fcomp qword ptr [0x111e340]',
            0x4AA35D: 'call 0x4cbf20',
            0x4AA367: 'jne 0x4aa388',
            0x4AA36F: 'mov dword ptr [ecx + 0x690], 0xfffffff6',
            0x4AA385: 'mov dword ptr [ebp - 0x50], eax',
            0x4AA3B7: 'call 0x4cbf20',
            0x4AA3C9: 'call 0x4a3d80',
            0x4AA3D8: 'call 0x4cbf20',
            0x4AA3FD: 'mov dword ptr [eax + 0x690], edx',
            0x4AA414: 'call 0x4cbf20',
            0x4AA426: 'mov dword ptr [edx + 0x690], 0xfffffffe',
            0x4AA441: 'call 0x4cbf20',
            0x4AA453: 'mov dword ptr [ecx + 0x690], 0xffffffff',
            0x4AA465: 'mov dword ptr [edx + 0x690], 0xfffffffd',
            0x4AA47B: 'mov dword ptr [ebp - 0x50], ecx',
            0x4AA4BC: 'je 0x4aa4fa',
            0x4AA4CD: 'call 0x4cbf20',
            0x4AA4DF: 'cmp dword ptr [eax + 0x690], 1',
            0x4AA4F0: 'mov dword ptr [ecx + 0x690], 5',
            0x4AA4FA: 'cmp dword ptr [ebp - 0x50], 1',
            0x4AA4FE: 'jne 0x4abf4b',
            0x4AAA54: 'cmp dword ptr [ecx + 0x690], 5',
        },
    )
    witnesses(
        c,
        {
            179377: 'NAN',
            179406: 'v169',
            181104: 'v118 + 80',
            181110: '= -10',
            181147: '= 5',
            182221: '= 5',
            183169: 'v97',
            197294: '100.0 == a1',
            197597: 'if ( v28 <= 60.0 && v25 <= 1.5 )',
            251729: '2240',
        },
    )
    for addr in (0x4A9ED0, 0x4B0A10):
        for i, no in enumerate(OVERRIDES):
            _, op, z = ins(c, indexed(c, addr, i))
            require(op == 'mov' and z == f'byte ptr [ebp - 0x45], {no:#x}', hx(addr))
    require(
        [
            literal(c, p)[3]
            for p in (
                0x4A672E,
                0x4A3D9F,
                0x4A3DA5,
                0x4A3DBE,
                0x4A3DDD,
                0x4CC093,
                0x4CC9AB,
                0x4CC9BB,
                0x4AA2F8,
                0x4AA328,
                0x4AA32E,
            )
        ]
        == [
            50,
            single(0.12),
            10,
            single(0.09),
            single(0.1),
            2,
            60,
            1.5,
            single(0.1),
            single(2.32),
            single(10.67),
        ],
        '1680 constants',
    )


def cases(c, record):
    for fn in FRAMES:
        stores = [pc for pc, op, z in c.asm(fn) if op == 'mov' and '+ 0x690],' in z]
        for pc, value in zip(stores, WRITES[fn], strict=True):
            record('passing-outcome-stores', hx(fn), hx(pc), value)
        for k in (2,) if fn == LONG else (1, 2):
            tests = (True, False) if fn == LONG or (fn == FAR and k != 1) else (None,)
            for status, passed in product(states(fn, k), tests):
                temp, arg = temporary(fn, k, status, passed)
                record(
                    'passing-local',
                    hx(fn),
                    k,
                    int(status <= 0),
                    status,
                    int(passed) if passed is not None else '',
                    temp,
                    arg,
                    arg,
                )
            for a, b, d, v in product((0, 1), repeat=4):
                status = loss(fn, k, True, a, b, d, v)
                record('passing-loss', hx(fn), k, a, b, d, v, status, 0, status)
    for kind, p, flag, raw in product((2, 6, 43), (50, 75, 83, 84, 100), (0, 1), (0, 654, 656, 16383, 32767)):
        x = draw(raw)
        value = pressure_test(kind, p)
        status = original(True, True, value, x, flag, raw)
        record(
            'passing-pressure',
            kind,
            p,
            compact(value),
            compact(max(0, min(value, 2))),
            flag,
            raw,
            compact(x),
            status,
            override(status),
        )
    for d, s, odd, raw in product((10, 15, 20), (25, 49, 50, 60, 99, 100), (0, 1), (0, 5000, 32767)):
        q, t, w = far_weight(d, s, 50)
        x = draw(raw)
        _, ok = test_limit(w, odd, x)
        record(
            'passing-quotients',
            d,
            s,
            50,
            q,
            compact(t),
            compact(w),
            odd,
            raw,
            compact(x),
            int(ok),
            loss(FAR, 1, True, ok),
        )
        if d == 15 and not odd and raw == 5000:
            yield row(s, q, f'{w:.2f}', int(ok), loss(FAR, 1, True, ok))


def report(c, record, check):
    verify(c)
    document(
        'outcomes',
        '鍵已換，為什麼 C+1680 卻短暫變成 5？',
        [
            [
                '## 先抄一份到欄位，還有一份在堆疊',
                '',
                '四個[時間函式](passing-flight.md)都把[換鍵](passing-intercept.md)的 0、保留原鍵的 1 從區域變數 N 抄到 C+1680。依序 N=`v169 / v97 / v98 / v125`。下表只列直接寫入和跟著回抄的值，未推斷相關全域開關的執行時設定。',
                *table('函式', '換鍵後 N', '未換鍵 N', '送 5137E0 時的 a5'),
                row('4A6430', '0、−4、−5', '1、6…9', 'N'),
                row('4AEA80', '0、−2、−1、−3', '1、6…9', 'N'),
                row('4AC950', '0、−2、−1、−3', '1', 'N，唯 N=1 且暫值 5 時送 5'),
                row('4A9EF0 非 K1', '0、−2、−1、−3', '1', '同上'),
                row('4A9EF0 K1', '0、−10', '1', 'N'),
                '',
                '後兩個函式（K1 的 `4A9EF0` 除外）還有一層：`4ACD8C / 4AA4CD` 用三軸距離那個值試 `4CBF20`。不過**或**欄位不等於 1，欄位都改成 5，**N 沒變**。例如先換鍵 N=−2，過這裡欄位暫變 5，走 N≤0 的呼叫仍傳 −2；`5137E0` 又把 −2 寫回。',
            ],
            [
                '## 有寫點，不表示常數能進入下一步',
                '',
                '- 換鍵且 `11B6858` 非零：短臂先試 50。通過時 `4A3D70` 回零，`4A6766` 跳過 L179377 那個看似 NaN、實為 −6 的整數寫入；餘數只產生 −4 或 −5。`4A6949…5C` 的接球查時碼因此支持 **10**，不是 25。',
                '- 中臂及另外兩支的非 K1 分支先試 50；接著 `4A3D80` 也是零，**即使**有正值下限，`4CBF20(0,1)` 仍不過，因此跳過 −7…−9。再依序試兩個 50，第一個過 −2、首次沒過第二個過 −1、都沒過 −3。`passing-loss.tsv` 保留未被測到的後續輸入作為配對對照。',
                '- K1 的 `4A9EF0` 換鍵且同一開關非零時另試 `max(0, q × (2.32 × (0.2d) + 10.67))`。這裡的 `4AA316` 是 **idiv**：q 是新鍵 P+80 除傳者 P+64 向零截斷，不是[抄截比值](passing-weights.md)的浮點除法。過則留 0，不過才 −10。',
                '',
                '例如 p=50、d=15、偶數比較、原數 5000（x 約 15.26）：',
                *table('新鍵 P+80', 'q', '傳值', '通過', 'N'),
                *cases(c, record),
            ],
            [
                '## 何時從 1 變成 6…9？',
                '',
                '限前兩支、`11B6A2C` 非零。`4A6821 / 4AEEEF` 到 v70 `4CC7D0`，找兩個身分測試都假的人。以**原目標為起點**，朝該人和朝傳者的水平夾角 ≤60°，且該人距原目標 ≤1.5。L197596 距離要看 `4CC9A0/A5` 的浮點回傳。',
                '',
                '`4A3D90` 取 `10−0.12p`（類型 43 或 6 另用 0.09、0.10）。`4CC000` 對非正值拒絕，正值上限 **2**，用 x 嚴格小於測試，和 `4CBF20` 不同。通過或原目標 `5485F0` 取的 +2240 非零，才以另一次餘數 0…3 寫 6…9，接球查時碼分別 40、41、39、38。`passing-pressure.tsv` 只用同一算例數字代兩個位置，不假定兩次回值相同。',
            ],
        ],
        check,
    )
