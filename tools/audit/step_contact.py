"""48F5C0, C+1444==1 only. The second distance is not between the two players."""

from itertools import product
from typing import NamedTuple

from client import instructions, require, row, single, table
from creation_ui import witnesses
from opening_probe import compact
from passing_intercept import span
from passing_probe import CHAR, hx, indexed, ins, slots
from passing_ranges import neighbor
from step_probe import document, reals
from step_spatial import ZERO, degrees, diff, fmt, length, plus, scale, unit, vec

TABLES = {
    'step-skip': 'F replay2 ownKey localKey otherKey P836 result581500 skip',
    'step-reach': 'K basketXZ position R tableVA targetVA normal target53VA group53',
    'step-contact': 'group no role1444 kind1384 F mode6049 flag68A4 angle boundary path',
    'step-push': 'path reason readVA multiplyVA adjustVA reportVA no',
    'step-spacing': 'own other direction R distance angle back separated gapXZ',
}
RADIUS = single(0.45)
# The branch for 53 indexes by the *other* player's position.
SHOULDER = (0x48F876, 0x48F86F, 0x48F864, 0x48F86F, 0x48F86F, 0x48F864, 0x48F864)
NORMAL = (0x547F3E, 0x547F33, 0x547F28, 0x547F33, 0x547F33, 0x547F28, 0x547F28)
# All paths that set Y to zero and pass 4:25 to L.v41 in the reviewed arm.
RADIAL = {
    '53': (0x48FBA4, 0x48FC01, 0x48FCD9, 0x48FD55),
    '1 特例、52': (0x48FFAA, 0x490007, 0x4900DF, 0x49015B),
    '1、2 大角': (0x490BFB, 0x490C58, 0x490D31, 0x490DAD),
    '29 ≥60': (0x49105A, 0x4910B7, 0x491190, 0x49120D),
    '29 ≥80': (0x4914A3, 0x491500, 0x4915D9, 0x491656),
    '28': (0x49166D, 0x4916CA, 0x4917A3, 0x49181F),
    '21': (0x491836, 0x491893, 0x49196C, 0x4919E8),
    '4': (0x4919FF, 0x491A5C, 0x491B35, 0x491BB1),
    '54': (0x491BC8, 0x491C25, 0x491CFE, 0x491D7A),
}
BACK = {
    '53': (0x48F8A1, 0x48F902, 0x48F973),
    '特殊 F': (0x48FE48, 0x48FEAA, 0x48FF1E),
    '1、2 小角': (0x49017E, 0x4901E0, 0x490254),
    '29 <60': (0x490DE8, 0x490E4A, 0x490EBE),
    '29 <80': (0x491231, 0x491293, 0x491307),
}


class Space(NamedTuple):
    distance: float
    angle: float
    back: tuple
    separated: tuple


def same(mode, replay, own, local, other):
    """581500. The outer 5813C0 rejection is not part of this test."""
    return not replay and (own if mode & 0x27 or mode in (16, 128) else local) == other


def reach(group, k, basket, position, other_position, radius=RADIUS):
    if group == 53 and 0 <= other_position <= 6:
        return single((1.2, 1, 0.9, 1, 1, 0.9, 0.9)[other_position])
    return span(2 if group == 53 else k, single(basket), position, single(radius))


def path(group, no, role, angle, *, kind=1, mode=0, narrow=False, early=False):
    """Once inside the relevant radius; the angle input here has already been stored."""
    if group == 53:
        return '53'
    if group in (1, 2, 52):
        if kind == 0 and mode in (4098, 258):
            return '指定3'
        if group == 52 or (group == 1 and no in (23, 25, 26)) or angle >= (10 if narrow else 25):
            return '分離'
        if role == 3:
            return '一般'
        return '角色2退' if role == 2 else '略過'
    if group == 29:
        return '29' if angle < (60 if early else 80) else '分離'
    return '分離' if group in (28, 21, 4, 54) else '略過'


def space(own, other, direction, radius=RADIUS):
    """The two alternatives, not two steps. Do not flatten Y until the final store on 4:25."""
    a, b, u = map(vec, (own, other, direction))
    away = diff(a, b)
    back = plus(a, scale(u, -0.1))
    x, _, z = plus(b, scale(scale(unit(away), radius), 2))
    return Space(length(away), degrees(diff(b, a), u), back, (x, 0.0, z))


def verify(c):
    slots(c, CHAR, {35: 0x47C800, 37: 0x47C860, 52: 0x47CB90, 103: 0x4DF390})
    instructions(
        c,
        {
            0x48F60E: 'mov eax, dword ptr [edx + 0x30]',
            0x48F630: 'mov eax, dword ptr [edx + 0x5c]',
            0x48F641: 'mov edx, dword ptr [ecx + 0x1284]',
            0x48F654: 'call 0x5813c0',
            0x48F660: 'jmp 0x497f52',
            0x48F69D: 'mov dword ptr [ebp - 0x5c], 1',
            0x48F6B2: 'call 0x57b3c0',
            0x48F6C3: 'call 0x57b3e0',
            0x48F6CB: 'cmp dword ptr [ebp - 0x48], 0',
            0x48F6CF: 'je 0x497f52',
            0x48F6D8: 'push ecx',
            0x48F6DF: 'mov eax, dword ptr [edx + 0x4e8]',
            0x48F6E9: 'call 0x581500',
            0x48F6F5: 'jmp 0x48f6bc',
            0x48F6FA: 'movzx eax, byte ptr [edx + 0x344]',
            0x48F701: 'cmp eax, 1',
            0x48F706: 'jmp 0x48f6bc',
            0x581509: 'cmp dword ptr [0x11b69a8], 0',
            0x58151C: 'cmp eax, 2',
            0x58154A: 'and eax, 0x27',
            0x58154F: 'cmp dword ptr [ebp - 4], 0x80',
            0x581558: 'cmp dword ptr [ebp - 4], 0x10',
            0x581568: 'cmp eax, dword ptr [edx]',
            0x581579: 'mov ecx, dword ptr [edx + 0x68]',
            0x58157E: 'cmp ecx, dword ptr [eax]',
            0x48F70E: 'mov eax, dword ptr [edx + 0x5dc]',
            0x48F71D: 'mov al, byte ptr [edx + 0x5e5]',
            0x48F726: 'push 0',
            0x48F736: 'mov eax, dword ptr [edx + 0x94]',
            0x48F73E: 'fstp dword ptr [ebp - 0x10]',
            0x47C867: 'cmp dword ptr [ebp + 8], 0',
            0x47C86B: 'je 0x47c878',
            0x47C87B: 'fld dword ptr [ecx + 0x428]',
            0x48F756: 'mov eax, dword ptr [edx + 0x8c]',
            0x47C80A: 'add eax, 0x4bc',
            0x48F775: 'add ecx, 0x4bc',
            0x48F78A: 'fsubr dword ptr [edx]',
            0x48F79B: 'fsubr dword ptr [eax + 4]',
            0x48F7AD: 'fsubr dword ptr [ecx + 8]',
            0x48F7F8: 'call 0x487d10',
            0x48F7FD: 'fstp dword ptr [ebp - 0x34]',
            0x48F803: 'call 0x487d60',
            0x48F80E: 'cmp dword ptr [edx + 0x5a4], 1',
            0x48F815: 'jne 0x491d81',
            0x48F81B: 'cmp dword ptr [ebp - 0x68], 0x35',
            0x48F81F: 'jne 0x48fd5c',
            0x491D7C: 'jmp 0x497f4d',
            0x497F4D: 'jmp 0x48f6bc',
        },
    )
    instructions(
        c,
        {
            0x47FE0E: 'fstp dword ptr [eax + 0x490]',
            0x47CB9D: 'fstp dword ptr [eax + 0x490]',
            0x48F82B: 'fld dword ptr [eax + 0x490]',
            0x48F831: 'fadd st(0), st(0)',
            0x48F83C: 'mov eax, dword ptr [edx + 0x594]',
            0x48F855: 'ja 0x48f87f',
            0x48F85D: 'jmp dword ptr [edx*4 + 0x497f64]',
            0x48F86F: 'fld1',
            0x48F87F: 'fld dword ptr [ebp - 0x34]',
            0x48F882: 'fld dword ptr [ebp - 0x70]',
            0x48F889: 'test ah, 0x41',
            0x48F88C: 'jne 0x48fd5c',
            0x48FD57: 'jmp 0x497f52',
            0x48FD62: 'call 0x547e70',
            0x547EA5: 'jne 0x547f6a',
            0x547ED6: 'add edx, 0x164',
            0x547EF4: 'call 0x53a560',
            0x547EF9: 'fstp dword ptr [ebp - 4]',
            0x547F0A: 'jne 0x547f55',
            0x547F0F: 'mov ecx, dword ptr [eax + 0x594]',
            0x547F21: 'jmp dword ptr [edx*4 + 0x547f80]',
            0x547F49: 'fld1',
            0x547F58: 'fld dword ptr [eax + 0x490]',
            0x547F5E: 'fadd st(0), st(0)',
            0x547F6D: 'fld dword ptr [ecx + 0x490]',
            0x547F73: 'fadd st(0), st(0)',
            0x48FD67: 'fld dword ptr [ebp - 0x34]',
            0x48FD6A: 'fcompp',
            0x48FD6E: 'test ah, 5',
            0x48FD71: 'jp 0x491d7c',
            0x48FD77: 'movzx ecx, byte ptr [0x11b6049]',
            0x48FD80: 'je 0x48fd8d',
            0x48FDAD: 'call 0x477f30',
            0x48FDB8: 'add ecx, 0x448',
            0x48FDF8: 'call 0x53b6d0',
            0x48FDFD: 'fstp dword ptr [ebp - 0x94]',
        },
    )
    instructions(
        c,
        {
            0x48FE03: 'cmp dword ptr [ebp - 0x68], 1',
            0x48FE09: 'cmp dword ptr [ebp - 0x68], 2',
            0x48FE0F: 'cmp dword ptr [ebp - 0x68], 0x34',
            0x48FE13: 'jne 0x490db4',
            0x48FE1F: 'cmp dword ptr [ecx + 0x568], 0',
            0x48FE26: 'jne 0x48ff79',
            0x48FE2C: 'cmp dword ptr [ebp - 0x24], 0x1002',
            0x48FE35: 'cmp dword ptr [ebp - 0x24], 0x102',
            0x48FE3C: 'jne 0x48ff79',
            0x48FF6F: 'call 0x4dccc0',
            0x48FF79: 'cmp dword ptr [ebp - 0x68], 1',
            0x48FF83: 'cmp edx, 0x17',
            0x48FF8C: 'cmp eax, 0x19',
            0x48FF95: 'cmp ecx, 0x1a',
            0x48FF9A: 'cmp dword ptr [ebp - 0x68], 0x34',
            0x48FF9E: 'jne 0x490162',
            0x490162: 'fld dword ptr [ebp - 0x94]',
            0x490168: 'fld dword ptr [ebp - 0x2c]',
            0x49016F: 'test ah, 0x41',
            0x490172: 'jne 0x490bf5',
            0x490192: 'fchs',
            0x4901A3: 'fchs',
            0x4901B4: 'fchs',
            0x49025F: 'mov eax, dword ptr [edx + 0x5a4]',
            0x49026B: 'cmp dword ptr [ebp - 0xa4c], 3',
            0x490272: 'jne 0x490b22',
            0x490B34: 'cmp dword ptr [ebp - 0xa50], 2',
            0x490B3B: 'jne 0x490bf0',
            0x490B7C: 'push 0x1e',
            0x490B7E: 'push 4',
            0x490BB1: 'mov eax, dword ptr [edx + 0xa4]',
            0x490BB7: 'call eax',
            0x490BB9: 'push 1',
            0x490BE8: 'mov eax, dword ptr [edx + 0x19c]',
            0x490BEE: 'call eax',
            0x4DF3AC: 'add eax, 0x4bc',
            0x4DF3C5: 'cmp dword ptr [edx + 0x5dc], 1',
            0x4DF3D1: 'cmp dword ptr [eax + 0x5dc], 2',
            0x4DF3DD: 'cmp dword ptr [ecx + 0x5a4], 1',
            0x4DF3EB: 'call 0x541d90',
            0x4DF3F9: 'call 0x52cf00',
            0x4DF40A: 'mov eax, dword ptr [edx + 0x18c]',
            0x490C0D: 'fmul dword ptr [ebp - 0x20]',
            0x490C1C: 'fmul dword ptr [ebp - 0x1c]',
            0x490C2B: 'fmul dword ptr [ebp - 0x18]',
            0x490CB8: 'fadd dword ptr [ebp - 0x54]',
            0x490CC7: 'fadd dword ptr [ebp - 0x50]',
            0x490CD6: 'fadd dword ptr [ebp - 0x4c]',
            0x490D09: 'add edx, 0x4bc',
            0x490D15: 'mov dword ptr [edx], eax',
            0x490D1D: 'mov dword ptr [edx + 4], ecx',
            0x490D26: 'mov dword ptr [edx + 8], eax',
            0x490DB4: 'cmp dword ptr [ebp - 0x68], 0x1d',
            0x490DBE: 'cmp dword ptr [0x11b68a4], 0',
            0x490DC5: 'je 0x491214',
            0x490DD9: 'test ah, 5',
            0x490DDC: 'jp 0x491054',
            0x491222: 'test ah, 5',
            0x491225: 'jp 0x49149d',
            0x49165D: 'cmp dword ptr [ebp - 0x68], 0x1c',
            0x491826: 'cmp dword ptr [ebp - 0x68], 0x15',
            0x4919EF: 'cmp dword ptr [ebp - 0x68], 4',
            0x491BB8: 'cmp dword ptr [ebp - 0x68], 0x36',
            0x491BBC: 'jne 0x491d7c',
        },
    )
    reals(
        c,
        {
            0x47FE08: 0.45,
            0x48F864: 0.9,
            0x48F876: 1.2,
            0x547EFF: 8,
            0x547F28: 0.7,
            0x547F33: 0.75,
            0x547F3E: 0.8,
            0x48FD82: 10,
            0x48FD8D: 25,
            0x490DD1: 60,
            0x49121A: 80,
        },
    )
    witnesses(
        c,
        {
            170645: '5813C0',
            170659: '581500',
            170661: '1500',
            170663: '148',
            170668: '1212',
            170670: '1220',
            170704: 'v789 >',
            170786: 'return',
            170790: 'if ( v799 < v4 )',
            170809: '4098',
            170827: '23',
            170867: 'if ( v801 <= (double)v782 )',
            171005: '1444',
            171030: '11B68A4',
            171105: '80.0',
            173084: '57B3E0',
            205794: '1212',
            251555: '1.0 < 8.0',
            281840: '0x27',
            281843: '104',
        },
    )
    for address, targets in ((0x497F64, SHOULDER), (0x547F80, NORMAL)):
        require(tuple(indexed(c, address, n) for n in range(7)) == targets, hx(address))


def writes(c, record):
    arm = [(v, op, arg) for v, op, arg in c.asm(0x48F5C0) if 0x48F81B <= v < 0x491D81]
    require(
        [v for v, op, arg in arm if op == 'call' and arg == '0x487cb0'] == [v[-1] for v in BACK.values()],
        'five backwards vectors',
    )
    require(
        [v for v, op, arg in arm if op == 'fstp' and arg.endswith('+ 0x4c0]')]
        == [v[2] for v in RADIAL.values()],
        'nine radial writes',
    )
    for name, (read, mul, add) in BACK.items():
        require(ins(c, read)[1] == 'add' and ins(c, read)[2].endswith(', 0x448'), name)
        reals(c, {mul + 18 * i: 0.1 for i in range(3)})
        record('step-push', 'back', name, hx(read), hx(mul), hx(add), '', '')
    for name, (read, mul, reset, call) in RADIAL.items():
        require(ins(c, read)[2].endswith('+ 0x490]') and ins(c, reset, -1)[1] == 'fldz', name)
        reals(c, {mul + 18 * i: 2 for i in range(3)})
        pushes = [arg for pc, op, arg in arm if reset < pc < call and op == 'push' and arg[0].isdigit()]
        require(
            pushes == ['0x19', '4'] and ins(c, call, -1)[2].endswith('+ 0xa4]') and ins(c, call)[1] == 'call',
            name,
        )
        record('step-push', 'radial', name, hx(read), hx(mul), hx(reset), hx(call), 25)


def report(c, record, check):
    verify(c)
    writes(c, record)
    for mode, replay, local, other, off in product(
        (0, 1, 8, 16, 128, 256, 258, 4098), range(2), (1, 7), (1, 2, 7), range(2)
    ):
        hit = same(mode, replay, 7, local, other)
        record('step-skip', mode, replay, 7, local, other, off, int(hit), int(hit or off))
    rows = []
    for k, d, pos in product((1, 2), (neighbor(8, -1), 8, neighbor(8, 1)), range(8)):
        normal = reach(2, k, d, pos, pos)
        g53 = reach(53, k, d, pos, pos)
        use = k == 1 and d >= 8 and pos < 7
        record(
            'step-reach',
            k,
            compact(d),
            pos,
            compact(RADIUS),
            '547F80' if use else '',
            hx(NORMAL[pos]) if use else '',
            compact(normal),
            hx(SHOULDER[pos]) if pos < 7 else '',
            compact(g53),
        )
        if k == 1 and d == 8:
            rows.append(row(pos if pos < 7 else '其他', compact(normal), compact(g53)))
    for (g, n, r), (kind, f), flag, theta in product(
        (
            (1, 19, 3),
            (1, 23, 3),
            (1, 25, 3),
            (1, 26, 3),
            (2, 25, 2),
            (2, 29, 3),
            (2, 16, 1),
            (52, 1, 3),
            (29, 1, 3),
            (30, 1, 3),
            (21, 1, 3),
            (28, 1, 3),
            (4, 35, 3),
            (54, 1, 3),
            (53, 1, 3),
        ),
        ((1, 0), (0, 258), (1, 4098), (0, 4098), (0, 514)),
        range(2),
        (0, 10, 25, 60, 80, 90, 180),
    ):
        if flag and g not in (1, 2, 29):
            continue
        bound = (60 if flag else 80) if g == 29 else (10 if flag else 25) if g in (1, 2) else ''
        record(
            'step-contact',
            g,
            n,
            r,
            kind,
            f,
            flag if g in (1, 2) else 0,
            flag if g == 29 else 0,
            theta,
            bound,
            path(g, n, r, theta, kind=kind, mode=f, narrow=flag, early=flag),
        )
    examples = []
    for b in ((0.5, 0, 0), (0.3, 0, 0.4), (0.5, 0.25, 0), (0, 0, 0), (0.00001, 0, 0), (0.9, 0, 0)):
        b = vec(b)
        p = space(ZERO, b, (1, 0, 0))
        x, _, z = diff(p.separated, b)
        gap = length((x, 0, z))
        record(
            'step-spacing',
            fmt(ZERO),
            fmt(b),
            '1,0,0',
            compact(RADIUS),
            compact(p.distance),
            compact(p.angle),
            fmt(p.back),
            fmt(p.separated),
            compact(gap),
        )
        examples.append(
            row(fmt(b), compact(p.distance), f'{p.angle:.3f}', fmt(p.back), fmt(p.separated), compact(gap))
        )
    document(
        'contact',
        '跑碰：先量誰的距離，何時只把兩人分開？',
        [
            [
                '## 先排除，再讀另一人',
                '',
                '[組 2 跑碰](step-tick.md)的 `48F5C0`，限本次迭代讀 C+1444=1。`5813C0` 未過整支返回。過了才從[名單](passing-marks.md)索引 1 往後取非空項，非最近優先。`581500` 真或對方 P+836=1 就略過這一人。**沒有在這個測試比隊伍。**',
                '',
                '* F 有 `0x27` 任一位或恰 16、128，`581500` 比兩個 P 起首的鍵；其餘拿管理物件 +104 和對方比。回放 2 另回假，但外面 [5813C0](opening-toss.md) 已會擋。',
                '* 從另一人 O 的 P+40 找角色。O.v37(0) 讀 O+1064，O.v35 取 XYZ。存 `d=長度(C−O)` 再把差向量單位化。另以 **O−C** 和 C+1096 比角 θ。距離、角度都含 Y，算法見[三軸](step-spatial.md)。',
            ],
            [
                '## d 嚴格小於門檻',
                '',
                'R=C+1168，建構 `47FE0E` 為 .45，C.v52 可覆寫，以下例不覆寫。一般門用 `547E70(C)`，非 K=1 或 C 至 L+356 的**平面距離 <8** 取 2R；其餘看 **C** 的位置。不同於[傳球攔截](passing-intercept.md)，此處沒有再乘 .75。',
                *table('位置欄 +1428', '一般門看 C，K1 且 ≥8', '組 53 先看 O，所有 K'),
                *rows,
                '',
                'O 是組 53 先用右欄；未過才進一般門，後者的分派沒有 53。右欄其他位置用 2R。右欄過門做[另三個測試](step-odds.md)後直接離開整支，其餘所列行為則可繼續列舉；下一人會**重讀** C 的位置與角色。',
            ],
            [
                '## 一般門內依序判斷',
                '',
                '表內組號和角色除特別標出均屬 O。先命中優先；退指準備下段的 back 向量。',
                *table('O 組', '條件', '結果'),
                row('1、2、52', 'C+1384=0 且 F=258 或 4098', '退；指定 4:3 交 4DCCC0'),
                row('1、52', '1 的號 23、25、26，或整組 52', '分離'),
                row('1、2', 'θ ≥25°（11B6049 開用 10°）', '分離'),
                row('1、2', '其餘且角色 3', '退；一般測試'),
                row('1、2', '其餘且角色 2', '退；L.v41(4:30) 後 C.v103(退位,1)'),
                row('29', 'θ <80°（11B68A4 開用 60°）', '退；29 的兩個測試'),
                row('29、28、21、4、54', '其餘', '分離'),
                row('其餘', '—', '本次不處置'),
                '',
                '角色 2 這支的 `4DF390` 先存座標，當 C 仍在組 1/2 且角色 1，另選站姿交 v99(1)。這不是替 C 寫 4:30。',
            ],
            [
                '## 兩個互斥算式',
                '',
                '* 退：`C − .1 × C方向`，三軸；`487CB0` 只產生暫存，未必有人寫回。`4DCCC0` 的[實際寫入](step-result.md)還要看分支。',
                '* 分離：直接存 `O + 2 × (R × unit(C−O))`，再把 Y 清零。9 處各呼一次 [L.v41](step-relay.md)，傳 4:25、角欄 0，沒用開門的寬度代 R，也沒呼 `4DCCC0`。',
                '',
                '下表 C 在原點、朝 +X，獨立計算兩個候選，**不是先退再分離**。最後一列 d 等於一般 2R 門，不會通過。',
                *table('O', 'd', 'θ°', '退', '分離', '分離後水平距離'),
                *examples,
                '',
                '有高差時清 Y 後不保證水平距離為 2R；重合或差太小時單位化回零，不補一個方向。再到[場界](step-bounds.md)仍可能移動。',
            ],
        ],
        check,
    )
