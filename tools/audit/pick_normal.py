"""Reach after the position update. Keep the two y comparisons wide; do not replace them with a rounded height."""

from itertools import product
from math import isfinite

from client import instructions, require, row, single, table
from creation_ui import witnesses
from opening_probe import compact, direct
from passing_probe import hx, slots
from passing_ranges import neighbor
from passing_skills import draw, test_limit
from pick_gates import BOX, RUN
from pick_probe import BALL, arguments, document
from step_probe import reals
from step_spatial import diff, fmt, length, vec

TABLES = {
    'pick-height-calls': 'target caller callVA',
    'pick-height': 'raw C1224 C1228 yLow yMax floatLow compare',
    'pick-normal': 'handler index zone F6 draw testVA no last callVA name',
    'pick-thresholds': 'label variation player ball R C1224 dXZ d3 y zone',
    'pick-choose': 'zone F6 raw odd asked value accepted index no',
}
R = single(0.45)
TESTS = ((0x4E0D3A, 0x4E0DF4), (0x527070, 0x52712A))
CALLS = {
    RUN: (0x4E0D52, 0x4E0D65, 0x4E0D78, 0x4E0E0C, 0x4E0E1F),
    BOX: (0x527088, 0x52709B, 0x5270AE, 0x527142, 0x527155),
}
NUMBERS = (1, 7, 1, 2, 3)


def height(raw):
    """53A0C0, positive integral probes, not a validation range for the user interface."""
    h = single(raw)
    require(0 < h < 2**31, 'height probe')
    if h > 200:
        h = single(200 + int(h) % 200 / single(1.8))
    return h, min(200.0, max(160.0, h))


def distances(player, ball):
    delta = diff(vec(player), vec(ball))
    return length((delta[0], 0.0, delta[2])), length(delta)


def zone(y, d, h, r=R):
    y, d, h, r = map(single, (y, d, h, r))
    require(all(map(isfinite, (y, d, h, r))) and d >= 0, 'distance probe')
    if d < r + r:
        if y < h / 100 / 3:
            return '低'
        if h / 100 / 3 < y < h / 100:
            return '高'
    return '無'


def choose(band, f6=False, *, raw=None, odd=False):
    if band == '無':
        return None
    if band == '低' and not f6:
        return 2
    require(band in ('低', '高') and raw is not None, '4CBF20 sample')
    _, passed = test_limit(50, odd, draw(raw))
    return (0 if band == '低' else 3) + int(not passed)


def verify(c, record):
    direct(
        c,
        'pick-height-calls',
        {
            0x53A0C0: (
                0x97DAFD,
                0x97E633,
                0x97F109,
                0x97F87D,
                0x984182,
                0x98919C,
                0x98CF0B,
                0x99057B,
                0xA12E58,
                0xA30900,
                0xA3110D,
                0xA65F97,
                0xA6A5C5,
                0xA6B9B2,
            )
        },
        record,
    )
    slots(c, BALL, {35: 0x47C800})
    instructions(
        c,
        {
            0x8140AF: 'push 4',
            0x8140B8: 'add ecx, 0x20',
            0x8140BC: 'call 0xfe0cc4',
            0x816E20: 'push 4',
            0x816E2C: 'add ecx, 0x20',
            0x816E30: 'call 0xfe0cc4',
            0xA1296B: 'call 0x5a8b70',
            0xA1297C: 'call 0x5a8bc0',
            0xA12E3E: 'fild dword ptr [edx + 0x20]',
            0xA12E42: 'fstp dword ptr [esp]',
            0xA12E55: 'mov ecx, dword ptr [edx + 0x28]',
            0xA12E58: 'call 0x53a0c0',
            0x47FE08: 'fld dword ptr [0x107a8e0]',
            0x47FE0E: 'fstp dword ptr [eax + 0x490]',
            0x47FE1A: 'fld dword ptr [0x107e1d0]',
            0x47FE20: 'fstp dword ptr [ecx + 0x4c8]',
            0x53A1E0: 'fcomp qword ptr [0x107eec8]',
            0x53A1E8: 'test ah, 0x41',
            0x53A1EB: 'jne 0x53a212',
            0x53A1F0: 'call 0xfe0cf0',
            0x53A1F5: 'cdq',
            0x53A1F6: 'mov ecx, 0xc8',
            0x53A1FB: 'idiv ecx',
            0x53A1FD: 'mov dword ptr [ebp - 0x10], edx',
            0x53A200: 'fild dword ptr [ebp - 0x10]',
            0x53A203: 'fdiv qword ptr [0x107ebb0]',
            0x53A209: 'fadd qword ptr [0x107eec8]',
            0x53A20F: 'fstp dword ptr [ebp + 0xc]',
            0x53A218: 'fstp dword ptr [edx + 0x4c8]',
            0x53A227: 'fcomp qword ptr [0x107eec8]',
            0x53A232: 'jne 0x53a245',
            0x53A237: 'fld dword ptr [0x107eec0]',
            0x53A23D: 'fstp dword ptr [ecx + 0x4cc]',
            0x53A24E: 'fcomp qword ptr [0x107a3e0]',
            0x53A259: 'jp 0x53a26c',
            0x53A25E: 'fld dword ptr [0x107f620]',
            0x53A264: 'fstp dword ptr [eax + 0x4cc]',
            0x53A272: 'fld dword ptr [edx + 0x4c8]',
            0x53A278: 'fstp dword ptr [ecx + 0x4cc]',
        },
    )
    instructions(
        c,
        {
            0x47C80A: 'add eax, 0x4bc',
            0x47C816: 'mov edx, dword ptr [eax + 4]',
            0x47C819: 'mov dword ptr [ecx + 4], edx',
            0x47C81C: 'mov eax, dword ptr [eax + 8]',
            0x47C81F: 'mov dword ptr [ecx + 8], eax',
            0x53B3D1: 'mov eax, dword ptr [edx + 0x8c]',
            0x53B3D7: 'call eax',
            0x53B3E1: 'add ecx, 0x4bc',
            0x53B3E7: 'call 0x477f30',
            0x53B3EF: 'call 0x487d10',
            0x53B3F7: 'ret',
            0x53A574: 'call 0x477f30',
            0x53A579: 'fldz',
            0x53A57B: 'fstp dword ptr [ebp - 8]',
            0x53A581: 'call 0x487d10',
            0x487D21: 'fmul dword ptr [ecx]',
            0x487D2C: 'fmul dword ptr [eax + 4]',
            0x487D2F: 'faddp st(1)',
            0x487D3A: 'fmul dword ptr [edx + 8]',
            0x487D3D: 'faddp st(1)',
            0x487D42: 'fstp qword ptr [esp]',
            0x487D45: 'call 0xb33bf0',
            0x487D4D: 'fstp dword ptr [ebp - 8]',
            0x487D50: 'fld dword ptr [ebp - 8]',
            0x4CBF29: 'call 0xb33c60',
            0x4CBF2E: 'fmul qword ptr [0x107ddb0]',
            0x4CBF34: 'fstp dword ptr [ebp - 8]',
            0x4CBF51: 'call 0x49d800',
            0x4CBF86: 'call dword ptr [0x106d110]',
            0x4CBF8E: 'mov ecx, 2',
            0x4CBF93: 'div ecx',
            0x4CBF97: 'je 0x4cbfc2',
            0x4CBF9C: 'fsubr qword ptr [0x107ddb0]',
            0x4CBFA2: 'fstp dword ptr [ebp + 8]',
            0x4CBFAB: 'fcompp',
            0x4CBFAF: 'test ah, 1',
            0x4CBFB2: 'jne 0x4cbfc0',
            0x4CBFC8: 'fcompp',
            0x4CBFCC: 'test ah, 5',
            0x4CBFCF: 'jnp 0x4cbfe3',
        },
    )
    instructions(
        c,
        {
            0x4E0CB9: 'mov eax, dword ptr [edx + 0x8c]',
            0x4E0CBF: 'call eax',
            0x4E0CC7: 'call 0x53b3b0',
            0x4E0CCC: 'fstp dword ptr [ebp - 0x38]',
            0x4E0CD5: 'fld dword ptr [ecx + 0x490]',
            0x4E0CDB: 'fadd st(0), st(0)',
            0x4E0CDD: 'fld dword ptr [ebp - 0x38]',
            0x4E0CE0: 'fcompp',
            0x4E0CE4: 'test ah, 5',
            0x4E0CE7: 'jp 0x4e0d82',
            0x4E0CF3: 'fld dword ptr [edx + 0x4c8]',
            0x4E0CF9: 'fdiv qword ptr [0x107ddb0]',
            0x4E0CFF: 'fdiv qword ptr [0x111e348]',
            0x4E0D05: 'fld dword ptr [ebp - 0x44]',
            0x4E0D08: 'fcompp',
            0x4E0D0C: 'test ah, 5',
            0x4E0D0F: 'jp 0x4e0d82',
            0x4E0D1D: 'movzx edx, byte ptr [ecx + 0x2e6]',
            0x4E0D26: 'je 0x4e0d6c',
            0x4E0D28: 'push 1',
            0x4E0D2B: 'fld dword ptr [0x107e550]',
            0x4E0D3A: 'call 0x4cbf20',
            0x4E0D44: 'je 0x4e0d59',
            0x4E0D52: 'call 0x4e1910',
            0x4E0D65: 'call 0x4e1910',
            0x4E0D78: 'call 0x4e1910',
            0x4E0D88: 'fld dword ptr [ecx + 0x490]',
            0x4E0D8E: 'fadd st(0), st(0)',
            0x4E0D93: 'fcompp',
            0x4E0D97: 'test ah, 5',
            0x4E0D9A: 'jp 0x4e0e24',
            0x4E0DA6: 'fld dword ptr [edx + 0x4c8]',
            0x4E0DAC: 'fdiv qword ptr [0x107ddb0]',
            0x4E0DB5: 'fcompp',
            0x4E0DB9: 'test ah, 5',
            0x4E0DBC: 'jp 0x4e0e24',
            0x4E0DC4: 'fld dword ptr [eax + 0x4c8]',
            0x4E0DCA: 'fdiv qword ptr [0x107ddb0]',
            0x4E0DD0: 'fdiv qword ptr [0x111e348]',
            0x4E0DD9: 'fcompp',
            0x4E0DDD: 'test ah, 0x41',
            0x4E0DE0: 'jne 0x4e0e24',
            0x4E0DE2: 'push 1',
            0x4E0DE5: 'fld dword ptr [0x107e550]',
            0x4E0DF4: 'call 0x4cbf20',
            0x4E0DFE: 'je 0x4e0e13',
            0x4E0E0C: 'call 0x4e1910',
            0x4E0E1F: 'call 0x4e1910',
        },
    )
    instructions(
        c,
        {
            0x526FEF: 'mov eax, dword ptr [edx + 0x8c]',
            0x526FF5: 'call eax',
            0x526FFD: 'call 0x53b3b0',
            0x527002: 'fstp dword ptr [ebp - 0x34]',
            0x52700B: 'fld dword ptr [ecx + 0x490]',
            0x527011: 'fadd st(0), st(0)',
            0x527013: 'fld dword ptr [ebp - 0x34]',
            0x527016: 'fcompp',
            0x52701A: 'test ah, 5',
            0x52701D: 'jp 0x5270b8',
            0x527029: 'fld dword ptr [edx + 0x4c8]',
            0x52702F: 'fdiv qword ptr [0x107ddb0]',
            0x527035: 'fdiv qword ptr [0x111e348]',
            0x52703B: 'fld dword ptr [ebp - 0x3c]',
            0x52703E: 'fcompp',
            0x527042: 'test ah, 5',
            0x527045: 'jp 0x5270b8',
            0x527053: 'movzx edx, byte ptr [ecx + 0x2e6]',
            0x52705C: 'je 0x5270a2',
            0x52705E: 'push 1',
            0x527061: 'fld dword ptr [0x107e550]',
            0x527070: 'call 0x4cbf20',
            0x52707A: 'je 0x52708f',
            0x527088: 'call 0x4e1910',
            0x52709B: 'call 0x4e1910',
            0x5270AE: 'call 0x4e1910',
            0x5270BE: 'fld dword ptr [ecx + 0x490]',
            0x5270C4: 'fadd st(0), st(0)',
            0x5270C9: 'fcompp',
            0x5270CD: 'test ah, 5',
            0x5270D0: 'jp 0x52715a',
            0x5270DC: 'fld dword ptr [edx + 0x4c8]',
            0x5270E2: 'fdiv qword ptr [0x107ddb0]',
            0x5270EB: 'fcompp',
            0x5270EF: 'test ah, 5',
            0x5270F2: 'jp 0x52715a',
            0x5270FA: 'fld dword ptr [eax + 0x4c8]',
            0x527100: 'fdiv qword ptr [0x107ddb0]',
            0x527106: 'fdiv qword ptr [0x111e348]',
            0x52710F: 'fcompp',
            0x527113: 'test ah, 0x41',
            0x527116: 'jne 0x52715a',
            0x527118: 'push 1',
            0x52711B: 'fld dword ptr [0x107e550]',
            0x52712A: 'call 0x4cbf20',
            0x527134: 'je 0x527149',
            0x527142: 'call 0x4e1910',
            0x527155: 'call 0x4e1910',
        },
    )
    reals(
        c,
        {
            0x47FE08: 0.45,
            0x47FE1A: 1.7,
            0x53A1E0: 200,
            0x53A203: single(1.8),
            0x53A209: 200,
            0x53A227: 200,
            0x53A237: 200,
            0x53A24E: 160,
            0x53A25E: 160,
            0x4CBF2E: 100,
            0x4CBF9C: 100,
            **dict.fromkeys((0x4E0CF9, 0x4E0DAC, 0x4E0DCA, 0x52702F, 0x5270E2, 0x527100), 100),
            **dict.fromkeys((0x4E0CFF, 0x4E0DD0, 0x527035, 0x527106), 3),
            **dict.fromkeys((0x4E0D2B, 0x4E0DE5, 0x527061, 0x52711B), 50),
        },
    )
    witnesses(
        c,
        {
            579367: '*((_DWORD *)m + 8) = *(_DWORD *)Src;',
            580497: '*((_DWORD *)v39 + 8) = *(_DWORD *)Src;',
            816803: '5A8B70',
            816903: '*(float *)&v39 = (float)*((int *)i + 8);',
            816904: '53A0C0',
            244506: '200.0',
            244508: '% 200;',
            244509: '1.799999',
            244511: '306)',
            244515: '307)',
            244521: '200.0',
            161481: '303',
            161483: '305',
            245137: '1212',
            245138: '487D10',
            244645: '0.0',
            166808: 'B33BF0',
            950385: 'sqrt',
            206459: '53B3B0',
            206460: 'v2',
            206461: '1168',
            206462: '1224',
            206466: '> ',
            206468: '50.0, 1',
            206474: '742',
            206476: '7u, 1',
            235495: '53B3B0',
            235496: 'v2',
            235500: '1168',
            235502: '1224',
            235510: '742',
            235516: '1u, 1',
        },
    )
    for fn, pcs in CALLS.items():
        arguments(c, fn, {pc: (n, 1) for pc, n in zip(pcs, NUMBERS, strict=True)})


def edges(record):
    rows = table('測試', '變動', '球 Y', '平面距離', '三維距離', '分支')
    for label, h, r, what, x in (
        ('半徑', 180, R, 'z', 2 * R),
        ('150/300', 150, R, 'y', 0.5),
        ('180/300', 180, R, 'y', 0.6),
        ('150/100', 150, 1.0, 'y', 1.5),
        ('180/100', 180, 1.0, 'y', 1.8),
        ('角色Y', 180, R, 'c', 0.9),
    ):
        for side in (-1, 0, 1):
            v = neighbor(x, side)
            p = vec((0, v if what == 'c' else 0, 0))
            b = vec((0, v if what == 'y' else 0, v if what == 'z' else 0))
            land, d = distances(p, b)
            result = zone(b[1], d, h, r)
            record(
                'pick-thresholds',
                label,
                side,
                fmt(p),
                fmt(b),
                compact(r),
                h,
                compact(land),
                compact(d),
                compact(b[1]),
                result,
            )
            if h == 180 and r == R and what != 'c':
                rows.append(row(label, side, compact(b[1]), compact(land), compact(d), result))
    return rows


def report(c, motions, record, check):
    verify(c, record)
    people = table('輸入', 'C+1224', 'C+1228', '低分界約', '高上界約', '把低界存 float 後再比')
    for raw in (150, 159, 160, 165, 170, 175, 180, 190, 195, 200, 201, 209, 220, 270, 399, 400, 401):
        h, a = height(raw)
        y = h / 100 / 3
        yy = single(y)
        comp = '較高' if yy > y else '較低' if yy < y else '相等'
        record('pick-height', raw, compact(h), compact(a), repr(y), repr(h / 100), compact(yy), comp)
        if raw in (150, 165, 180, 200, 209, 399, 400):
            people.append(row(raw, compact(h), compact(a), f'{y:.8g}', f'{h / 100:.8g}', comp))
    rows = table('高度', 'F6', '50 測試', '號', '名稱', '組 2 呼叫', '組 30 呼叫')
    for i, (band, f6, passed) in enumerate(
        (('低', 1, 1), ('低', 1, 0), ('低', 0, None), ('高', None, 1), ('高', None, 0))
    ):
        n = NUMBERS[i]
        (a,) = motions[23, n]
        f = '—' if f6 is None else f6
        t = '—' if passed is None else passed
        rows.append(row(band, f, t, n, a.name, *(hx(pcs[i]) for pcs in CALLS.values())))
        for (fn, pcs), tests in zip(CALLS.items(), TESTS, strict=True):
            record(
                'pick-normal',
                hx(fn),
                i,
                band,
                f,
                t,
                hx(tests[band == '高'] if passed is not None else None),
                n,
                1,
                hx(pcs[i]),
                a.name,
            )
    for band, f6, raw, odd in product(('無', '低', '高'), range(2), (0, 16383, 16384, 32767), range(2)):
        i = choose(band, f6, raw=raw, odd=odd)
        ask = i not in (None, 2)
        record(
            'pick-choose',
            band,
            f6,
            raw,
            odd,
            int(ask),
            compact(draw(raw)) if ask else '',
            int(i in (0, 3)) if ask else '',
            i if i is not None else '',
            NUMBERS[i] if i is not None else '',
        )
    document(
        'normal',
        '普通撿球是三維球內再切兩個高度帶',
        [
            [
                '## 跑動組 2 和卡位組 30 的五個呼叫點',
                '',
                '先過[分派與排除](pick-gates.md)。以查距時的 **C+1212** 和 B+1212 比，不是位移前的起點，也不是 B+1072。兩次 B.v35：`4E0CBF / 526FF5` 先取球 XYZ 留 Y；`4E0CC7 / 526FFD → 53B3B0` 又取一次，`477F30` 相減後直接 `487D10`，三項平方和開根，存 float。C L206460、235496 的 `v2` 不代表舊值。',
                '',
                '必須 `d3 < R+R`，R 只取 C+1168。記 H=C+1224；低為 `B.y < H/100/3`；高為 `H/100/3 < B.y < H/100`。**分界相等兩支都不走**。取絕對座標 Y，不是 B.y−C.y。兩支都交 `4E1910(23,號,1)`，不保證已取得。',
                *rows,
                '',
                'F6 是 [P+742 抓球](pick-dive.md)，不是 F 值或鍵盤 F6。1 代表測過；— 不讀。`4CBF20(50,1)` 的 4.9 下限不影響 50。[抽值 x](passing-skills.md) 取兩次 float 存值；時鐘偶看 x<50、奇看 x≥50。同給 16383、16384 會在兩側，不能斷定實戰抽到哪一個。',
            ],
            [
                '## 身高寫了兩欄，這裡只看第一欄',
                '',
                '[名單](room-roster.md) 6017 操作 1 偏移 61 的 4 B 在 `8140BC` 寫 R列+32；6030 的 33+113i 在 `816E30` 寫同欄。**不是** P+32 的隊別。建構 C 時 `47FE20` 初值是 1.7f；這裡只跟 `A11CB0` 的名單列 `i[8] → A12E3E → A12E58 → 53A0C0`，換成該列的整數轉 float。',
                '',
                '大於 200 時先取整，**除 200 的餘數**再除 1.8f 加 200，存入 C+1224；另寫 C+1228 限到 160…200。後面幾列只驗算公式，不表示房內允許該身高。',
                *people,
            ],
            [
                '## 等號和相鄰的單精度值',
                '',
                '用 R=.45f、C 在原點，變動 −1／0／1 代表鄰近 float。第一組只沿 Z，第二組只沿 Y。180/100/3 的比較前沒有存 float：印成 0.6 的球 Y 是 0.60000002384…，已比界高。',
                *edges(record),
                '',
                '`pick-thresholds` 另用 150/300=.5 作真的等號，並另設 R=1 讓上界測試不會被距離先擋。算例用較寬中間值近似 x87，僅檢比較次序與列出樣本，不宣稱所有輸入逐位一致。',
            ],
        ],
        check,
    )
