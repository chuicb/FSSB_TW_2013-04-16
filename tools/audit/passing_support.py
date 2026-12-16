"""The N=1 continuation uses two player lookups and two different guard cones."""

from itertools import product
from typing import NamedTuple

from client import instructions, require, row, single, table
from court_queue import LAYERS
from creation_ui import csv, witnesses
from opening_probe import census, compact, slot
from passing_events import incoming, swap
from passing_probe import CHAR, document, hx, literal, slots
from passing_skills import covers, draw, test_limit

TABLES = {
    'passing-support': 'layer128 called4D6650 senderKey B1284 B1288 readKey',
    'passing-cones': 'sub distance3 refXZ defender angle radius in240 in120',
    'passing-bonus': 'near120 near240 found1288 raw sub local old1780 testVA storeVA result1780 set2200 sendVA',
    'passing-1035': 'layer slot composer selector readVA findVA callVA',
    'passing-count': 'here sender C1780 inc',
}
WIDE = (5, 6, 7, 8, 12, 13, 14, 15)
SELECTORS = {
    'Game': (0xA1AE70, 0xA25300, 0xA26F63, 0xA26F72, 0xA26F96),
    'GamePlayGround': (0xA1AE70, 0x979E30, 0x97B62C, 0x97B638, 0x97B650),
    'GamePractice': (0x990E30, 0x989D30, 0x98B766, 0x98B772, 0x98B78A),
}


class Bonus(NamedTuple):
    test: int | None
    store: int | None
    value: int
    mark: bool
    send: int | None


def radius(distance, reference, sub):
    if single(distance) > 8:
        return None
    if single(reference) < 6.25:
        return single(1.8)
    return 3 if sub in WIDE else 2.5


def bonus(narrow, wide, found, passed, sub, local, old=0):
    """Enter after 53A3D0, with C+1780 still live. This branch need not follow a successful award."""
    test = store = send = None
    value = old
    if not narrow and found:
        test = 0x519D28 if wide else 0x519C46
        if passed:
            value = 1 if wide else 2
            store = 0x519DC2 if wide else 0x519CDE
            if sub != 19 and local:
                send = 0x519DBA if wide else 0x519CD6
    return Bonus(test, store, value, value in (1, 2), send)


def increments(local, sender, value):
    if local:
        return (607, 608) if value else (607,)
    return (604,) if sender and value else ()


def verify(c):
    slots(c, CHAR, {35: 0x47C800, 125: 0x518D60})
    instructions(
        c,
        {
            0x5198BC: 'call 0x4d6650',
            0x5198E9: 'mov edx, dword ptr [ecx + 0x590]',
            0x5198F3: 'call 0x57b2b0',
            0x5198FF: 'jne 0x519906',
            0x519901: 'jmp 0x51a13a',
            0x51990C: 'fld dword ptr [eax + 0x8b8]',
            0x519912: 'fld qword ptr [0x111e378]',
            0x51991C: 'test ah, 0x44',
            0x51991F: 'jnp 0x519948',
            0x519933: 'mov ecx, dword ptr [eax + 0x8c4]',
            0x519939: 'cmp ecx, dword ptr [edx]',
            0x51993B: 'jne 0x519948',
            0x519943: 'call 0x548630',
            0x548659: 'fstp dword ptr [eax + 0x8b8]',
            0x548667: 'fstp dword ptr [ecx + 0x8bc]',
            0x548673: 'mov byte ptr [edx + 0x8c0], 0',
            0x548680: 'mov byte ptr [eax + 0x8c1], 0',
            0x548754: 'cmp dword ptr [ecx + 0xc], 0',
            0x548758: 'jne 0x5487e2',
            0x548761: 'cmp edx, dword ptr [ebp - 0x14]',
            0x548764: 'jne 0x5487e2',
            0x5487D0: 'push 0x50',
            0x51995C: 'mov eax, dword ptr [edx + 0x8c]',
            0x519962: 'call eax',
            0x47C80A: 'add eax, 0x4bc',
            0x519972: 'add ecx, 0x4bc',
            0x519978: 'call 0x477f30',
            0x519980: 'call 0x487d10',
            0x519985: 'fstp dword ptr [ebp - 0x64]',
            0x519988: 'fld dword ptr [ebp - 0x64]',
            0x51998B: 'fcomp qword ptr [0x107ab28]',
            0x519993: 'test ah, 0x41',
            0x519996: 'jne 0x51999d',
            0x519998: 'jmp 0x51a13a',
            0x487D21: 'fmul dword ptr [ecx]',
            0x487D2C: 'fmul dword ptr [eax + 4]',
            0x487D3A: 'fmul dword ptr [edx + 8]',
            0x487D45: 'call 0xb33bf0',
            0x53A579: 'fldz',
            0x53A581: 'call 0x487d10',
            0x5199C3: 'mov edx, dword ptr [ecx + 0x5cc]',
            0x5199EA: 'call 0x53a560',
            0x5199EF: 'fstp dword ptr [ebp - 0x60]',
            0x519A04: 'fld dword ptr [ebp - 0x60]',
            0x519A07: 'fcomp qword ptr [0x107e430]',
            0x519A0F: 'test ah, 5',
            0x519A12: 'jp 0x519a28',
            0x519A14: 'fld dword ptr [0x107e6f0]',
            0x519A1A: 'fstp dword ptr [ebp - 0x5c]',
            0x519A1D: 'fld dword ptr [0x107e6f0]',
            0x519A23: 'fstp dword ptr [ebp - 0x78]',
            0x519A28: 'fld dword ptr [0x107f0a0]',
            0x519A2E: 'fstp dword ptr [ebp - 0x5c]',
            0x519A31: 'fld dword ptr [0x107e41c]',
            0x519A37: 'fstp dword ptr [ebp - 0x78]',
            0x519AC8: 'jne 0x519b30',
            0x519AD5: 'fld1',
            0x519ADB: 'fld dword ptr [ebp - 0x78]',
            0x519AF4: 'call 0x4cc2f0',
            0x519AF9: 'mov dword ptr [ebp - 0x80], eax',
            0x519B07: 'fld1',
            0x519B0D: 'fld dword ptr [ebp - 0x78]',
            0x519B26: 'call 0x4cc2f0',
            0x519B2B: 'mov dword ptr [ebp - 0x74], eax',
            0x519B2E: 'jmp 0x519b94',
            0x519B3B: 'fld1',
            0x519B41: 'fld dword ptr [ebp - 0x5c]',
            0x519B5A: 'call 0x4cc2f0',
            0x519B5F: 'mov dword ptr [ebp - 0x80], eax',
            0x519B6D: 'fld1',
            0x519B73: 'fld dword ptr [ebp - 0x5c]',
            0x519B8C: 'call 0x4cc2f0',
            0x519B91: 'mov dword ptr [ebp - 0x74], eax',
            0x519B9A: 'call 0x53a3d0',
            0x53A42F: 'fstp dword ptr [edx + 0x724]',
            0x519B9F: 'cmp dword ptr [ebp - 0x74], 0',
            0x519BA3: 'jne 0x519dcc',
            0x519BDC: 'mov eax, dword ptr [edx + 0x508]',
            0x519BE9: 'call 0x57b2b0',
            0x519BF4: 'cmp dword ptr [ebp - 0x88], 0',
            0x519BFB: 'je 0x519dcc',
            0x519C01: 'cmp dword ptr [ebp - 0x80], 0',
            0x519C05: 'jne 0x519ced',
            0x519C0B: 'fldz',
            0x519C13: 'push 1',
            0x519C1B: 'fild dword ptr [ecx + 0x40]',
            0x519C24: 'fdiv qword ptr [0x107ddb0]',
            0x519C2C: 'fsubrp st(1)',
            0x519C2E: 'fmulp st(1)',
            0x519C46: 'call 0x4cbf20',
            0x519C50: 'je 0x519ce8',
            0x519C63: 'cmp ecx, 0x13',
            0x519C66: 'je 0x519cd8',
            0x519C9A: 'call 0x5813c0',
            0x519CA4: 'je 0x519cd8',
            0x519CA6: 'push 7',
            0x519CD3: 'mov eax, dword ptr [edx + 0x58]',
            0x519CD6: 'call eax',
            0x519CDE: 'mov dword ptr [ecx + 0x6f4], 2',
            0x519CED: 'fldz',
            0x519CF5: 'push 1',
            0x519CFD: 'fild dword ptr [edx + 0x40]',
            0x519D06: 'fdiv qword ptr [0x107ddb0]',
            0x519D0E: 'fsubrp st(1)',
            0x519D10: 'fmulp st(1)',
            0x519D28: 'call 0x4cbf20',
            0x519D32: 'je 0x519dcc',
            0x519D45: 'cmp edx, 0x13',
            0x519D48: 'je 0x519dbc',
            0x519D7E: 'call 0x5813c0',
            0x519D88: 'je 0x519dbc',
            0x519D8A: 'push 7',
            0x519D98: 'mov edx, dword ptr [ecx]',
            0x519DB7: 'mov eax, dword ptr [edx + 0x58]',
            0x519DBA: 'call eax',
            0x519DC2: 'mov dword ptr [ecx + 0x6f4], 1',
            0x519DCC: 'cmp dword ptr [0x11b6a78], 0',
            0x519DDB: 'cmp dword ptr [edx + 0x644], 7',
            0x519DEA: 'cmp dword ptr [eax + 0x644], 0xe',
            0x519DFF: 'mov eax, dword ptr [edx + 0x644]',
            0x519E05: 'mov dword ptr [ecx + 0x6f8], eax',
            0x519E11: 'fldz',
            0x519E13: 'fstp dword ptr [ecx + 0x80c]',
            0x519E1F: 'cmp dword ptr [edx + 0x6f4], 1',
            0x519E2E: 'cmp dword ptr [eax + 0x6f4], 2',
            0x519E3D: 'mov byte ptr [ecx + 0x898], 1',
            0x519E44: 'cmp dword ptr [0x11b6aec], 0',
            0x519E62: 'mov edx, dword ptr [ecx + 0xe20]',
            0x519E8C: 'mov ecx, dword ptr [eax + 4]',
            0x519E9F: 'call 0x5813c0',
            0x519EA9: 'je 0x519efa',
            0x519EC9: 'mov byte ptr [eax + 0x25f], dl',
            0x519ED5: 'cmp dword ptr [ecx + 0x6f4], 0',
            0x519EF2: 'mov byte ptr [ecx + 0x260], al',
            0x519F0A: 'call 0x581290',
            0x519F25: 'cmp dword ptr [edx + 0x6f4], 0',
            0x519F43: 'mov byte ptr [edx + 0x25c], cl',
        },
    )
    require(
        [
            literal(c, pc)[3]
            for pc in (
                0x51998B,
                0x519A07,
                0x519A14,
                0x519A1D,
                0x519A28,
                0x519A31,
                0x519ACB,
                0x519AFD,
                0x519B31,
                0x519B63,
            )
        ]
        == [8, 6.25, single(1.8), single(1.8), 2.5, 3, 240, 120, 240, 120],
        'two radii and angles',
    )
    require(
        tuple(
            int(arg.split(', ')[1], 0)
            for pc, op, arg in c.asm(0x518D60)
            if 0x519A40 <= pc < 0x519ACA and op == 'cmp'
        )
        == WIDE,
        '3-unit codes',
    )
    require(not any(' + 0x6f4]' in arg for _, _, arg in c.asm(0x53A3D0)), 'not a 1780 reset')
    witnesses(
        c,
        {
            229949: '1424',
            229952: '2244',
            229954: '+ 140',
            229958: '<= 8.0',
            229960: '53A560',
            229970: '6.25',
            229989: 'v84, 1.0, 240.0',
            229990: 'v84, 1.0, 120.0',
            229994: 'v89, 1.0, 240.0',
            229995: 'v89, 1.0, 120.0',
            229998: 'v85 == 0',
            230001: '1288',
            230004: 'v82 != 0',
            230007: 'v80 + 64',
            230008: '4CBF20',
            230010: '!= 19',
            230019: '1780) = 1',
            230026: '4CBF20',
            230037: '1780) = 2',
            230042: '11B6A78',
            230048: '2200',
            230049: '3616',
            230056: '607',
            230058: '608',
            230061: '581290',
            230063: '604',
            251753: '2232',
            251766: 'v12 == v8',
            251772: '80,',
        },
    )


def announcement(c, rx, tx, record):
    require(
        {(layer, fn, shape) for num, layer, fn, shape in rx if num == 1035}
        == {('Host', 0xA55250, 'b,b'), *((k, 0xA1AFB0, 'b,b') for k in LAYERS)},
        '1035 readers',
    )
    require(
        {r[1:] for r in tx if r[0] == 1035}
        == {
            (0xA1AE70, 820346, '→H', 'b,b'),
            (0x990E30, 753385, '→H', 'b,b'),
            (0xA55250, 844506, '→C 同號', 'b,b'),
        },
        '1035 writers',
    )
    census(
        c,
        {
            0xA1AFB0: tuple(sorted(z[2] for z in SELECTORS.values())),
            0x51FA70: tuple(sorted(z[4] for z in SELECTORS.values())),
        },
    )
    instructions(
        c,
        {
            0xA1AEA5: 'push 0x40b',
            0xA1AEFE: 'movzx eax, byte ptr [edx + 0x88]',
            0xA1AF12: 'cmp dword ptr [edx + 0x568], 0',
            0xA1AF3E: 'call 0x5807d0',
            0xA1AF43: 'mov dword ptr [ebp + 8], eax',
            0xA1AF46: 'movzx ecx, byte ptr [ebp + 8]',
            0xA1AF51: 'call 0xc6f680',
            0xA1AF56: 'movzx edx, byte ptr [ebp + 0xc]',
            0xA1AF61: 'call 0xc6f680',
            0x990E65: 'push 0x40b',
            0x990E87: 'call 0xc6f680',
            0x990E97: 'call 0xc6f680',
            0xA552B4: 'call 0xc6f0e0',
            0xA552C3: 'call 0xc6f0e0',
            0xA552D6: 'call 0xc6f680',
            0xA552E9: 'call 0xc6f680',
            0xA552FD: 'call 0xa57890',
            0xA1AFC0: 'call 0xc6f0e0',
            0xA1AFCC: 'call 0xc6f0e0',
            0xA26F84: 'je 0xa26f9b',
            0xA26F93: 'mov ecx, dword ptr [edx + 0x28]',
            0x97B644: 'je 0x97b655',
            0x97B64D: 'mov ecx, dword ptr [ecx + 0x28]',
            0x98B77E: 'je 0x98b78f',
            0x98B787: 'mov ecx, dword ptr [ecx + 0x28]',
            0x51FA8D: 'cmp dword ptr [ebp + 8], 7',
            0x51FA91: 'jne 0x51fb4c',
            0x51FA97: 'push 0',
            0x51FA99: 'push 7',
            0x51FA9B: 'push 6',
            0x51FAA3: 'call 0x49b2a0',
            0x49B2DE: 'mov dword ptr [ebp - 0x24], 0',
            0x49B2EF: 'mov dword ptr [ebp - 0x20], eax',
            0x49B2F5: 'mov dword ptr [ebp - 0x1c], ecx',
            0x49B2FF: 'mov ecx, dword ptr [eax + 0x5cc]',
            0x49B305: 'add ecx, 0x4c',
            0x49B308: 'call 0x549b00',
            0x51FAAE: 'mov ecx, dword ptr [eax + 0x580]',
            0x51FAB7: 'mov dword ptr [ebp - 0x200c], 4',
            0x51FACD: 'push 4',
            0x51FADB: 'add ecx, 0x20',
            0x51FAE6: 'call 0xfe0cc4',
            0x51FAFD: 'push 4',
            0x51FB0D: 'call 0xfe0cc4',
            0x51FB3A: 'push 0xb',
            0x51FB44: 'mov eax, dword ptr [edx + 0xa0]',
            0x51FB4A: 'call eax',
            0x6A2A68: 'cmp dword ptr [ebp - 0xe0], 3',
            0x6A2A6F: 'ja 0x6a2d27',
            0x6A2A7B: 'jmp dword ptr [ecx*4 + 0x6a2d38]',
            0x6A2D27: 'mov ecx, dword ptr [ebp - 0xc]',
        },
    )
    witnesses(
        c,
        {
            820350: '1384',
            820353: 'LOBYTE(a2)',
            825606: '51FA70',
            744882: '51FA70',
            751339: '51FA70',
            232573: '== 7',
            232575: '6, 7, 0',
            232578: '= 4',
            232579: '11, v4',
            174380: '+ 76',
            419254: 'v59',
            419313: 'case 3',
        },
    )
    for name, (writer, selector, reader, find, call) in SELECTORS.items():
        slot(c, name, 22, writer)
        slot(c, name, 63, selector)
        require(c.fn_at(reader) == c.fn_at(find) == c.fn_at(call) == selector, '1035 handlers')
        instructions(c, {find: 'call 0x57b2b0'})
        record('passing-1035', name, 22, hx(writer), hx(selector), hx(reader), hx(find), hx(call))


def report(c, rx, tx, record, check):
    verify(c)
    announcement(c, rx, tx, record)
    for stage in range(16):
        site = incoming(1, False, stage).via
        cur, prev = swap(stage, 1, 3, 2) if site else (1, 3)
        record('passing-support', stage, hx(site), 1, cur, prev, prev)
    for sub, d, ref in product((1, 5, 8, 9, 12, 15, 19), (6.75, 8, 8.001), (6.24, 6.25)):
        r = radius(d, ref, sub)
        if r is None:
            record('passing-cones', sub, d, ref, *([None] * 5))
            continue
        for b, angle in product((0.99, 1, 1.8, 2.7), (59, 60, 90, 119, 120)):
            record(
                'passing-cones',
                sub,
                d,
                ref,
                b,
                angle,
                compact(r),
                *(int(covers(single(b), single(b), angle, r, arc)) for arc in (240, 120)),
            )
    for (n, w), found, raw, sub, local, old in product(
        ((0, 0), (0, 1), (1, 1)), (0, 1), (16383, 16384), (1, 19), (0, 1), (0, 1, 2)
    ):
        _, passed = test_limit(50, False, draw(raw))
        a = bonus(n, w, found, passed, sub, local, old)
        record(
            'passing-bonus',
            n,
            w,
            found,
            raw,
            sub,
            local,
            old,
            hx(a.test),
            hx(a.store),
            a.value,
            int(a.mark),
            hx(a.send),
        )
    for args in product((0, 1), (0, 1), (0, 1, 2)):
        record('passing-count', *args, csv(increments(*args)))
    rows = []
    for b, angle in ((0.99, 120), (1, 59), (1, 60), (1, 119), (1, 120), (1.8, 0)):
        w, n = (covers(single(b), single(b), angle, single(1.8), arc) for arc in (240, 120))
        a = bonus(n, w, True, True, 1, True)
        rows.append(row(b, angle, int(w), int(n), hx(a.test) or '—', a.value, hx(a.send) or '—'))
    document(
        'support',
        'N=1：查傳者、查前鍵、再決定是否送 1035',
        [
            [
                '## 略過換鍵，不等於跳過整段',
                '',
                '在 [518D60 的 N=1 支](passing-events.md)，`5198BC` 呼或不呼 `4D6650` 都能繼續。這裡有兩次 `57B2B0`，不能把它們的鍵合併。',
                '',
                '1. `5198F3` 按 **接者 C+1424** 找傳者。找不到跳到 `51A13A`。找到後，+2232≠−1 且 +2244 等於接者鍵時另有 `548630`，置 +2232=3、清 +2236/+2240/+2241；F=0 且和本機同隊才有該處命令 80。',
                '2. 量接者 C+1212 至傳者 v35 所給位置的**三軸**長度，存 float 後 ≤8 才繼續。`5199EA → 53A560` 改量接者到 L+356 的**平面**距離（不是 L229967 表面沿用的值）。<6.25 半徑 1.8；≥6.25 看接者 +1509，5…8、12…15 用 3，其餘 2.5。',
                '3. 以接者為中心，依序用 [4CC2F0](passing-skills.md) 找異隊者，角度引數 240、120，內圈半徑都是 1。呼 `53A3D0`，**小角沒有命中**才在 `519BE9` 查 **B+1288**。例：傳者 1、接者 2、原鍵 1、前鍵 3，L+128=1 時先改鍵後讀 1；改為 9 或 7 卻都讀 3，但只有前者走 `4D6650`。',
            ],
            [
                '## 有沒有送，不能只看 +1780',
                '',
                '前鍵查得到才取**那位球員** P+64 乘 `(1−0/100)`，測 `4CBF20(值,1)`。下表只放一名同高異隊者、半徑 1.8、測試過、接者號 1、`5813C0` 過、舊 +1780=0。角是對 L+356 方向的夾角。',
                *table('距離', '角', '240 命中', '120 命中', '測試', '+1780', 'L.v22'),
                *rows,
                '',
                '* 測試過，大角有命中寫 1、無命中寫 2；接者號非 19 且 `5813C0` 過才**先**呼 L.v22(接者鍵,7)。沒呼仍可寫。`passing-bonus.tsv` 以 P+64=50、偶數比較代入，raw=16383 過、16384 不過。未呼測試的列，raw 只是對照。',
                '* `519DCC` 會合。`11B6A78` 開且 +1604 為 7 或 14 時抄到 +1784 並清 +2060；+1780 為 1 或 2 時置 +2200，可能沿用舊值。`53A3D0` 清的是 +1828 等欄，不清 +1780。三欄的時限和用途見[接球後快速運球](passing-dribble.md)。',
                '* `11B6AEC` 開、`[549960()+3616]` 非零且 +4 指標有效，接者測試為真才加指標 +607，+1780 非零再加 +608；接者為假而 C+1424 通過 `581290`、+1780 非零，則加 +604。都是 byte；不據此命名官方統計。',
            ],
            [
                '## 收到 1035 也不是 cast_steal',
                '',
                '三層 L.v22 產生 `1035`，讀寫各兩個 byte；Game／PlayGround 在 `A1AF3E` 有[另取第一鍵](passing-relay.md)的分支。Host `A55250` 同號，三層 `A1AFB0` 把第一欄交 `57B2B0`，找到才在該角色呼 `51FA70`，不經這三碼的 [Q](passing-queue.md)。',
                '',
                '`51FA70` 只在第二欄 7 時呼 `49B2A0(6,7,0)`（見 L+76 的 `549B00`），另交隊別和 **4** 給畫面命令 **11**。若同樣到 [UI5 的 6A28C0](passing-hud.md)，`6A2A68` 只接受 0…3，4 會直接到 `6A2D27`，不呼該分支的 `58BC10`。不能把命令號相同當作顯示同一個特效。',
            ],
        ],
        check,
    )
