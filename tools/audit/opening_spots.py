"""A32A90's two different coordinate sources: decode the PE stores and match grouped C cases."""

import re
from itertools import product
from typing import NamedTuple

from client import instructions, require, row, single, table
from creation_ui import csv, witnesses
from opening_half import EXAMPLES, sample
from opening_probe import compact, document, sites
from opening_vectors import constants, value

TABLES = {
    'opening-spots': 'family group index team32 cmpVA loadVA literals line xyz call68',
    'opening-spot-plan': 'code layout4760 flag6A6C flag6970 N4752 firstSource clearKey afterA0E5C0',
    'opening-spot-rows': 'case layout4760 code step key team32 selected group index source offset loadVA xyz call68 comparison copy920',
}
FN = 0xA32A90
# (first cmp, start of argument pushes, C line of nonzero sub-switch, C local x)
ARMS = {
    (6, 0): (0xA32CFB, 0xA3303E, 830431, 36),
    (6, 1): (0xA33082, 0xA333C5, 830387, 33),
    (7, 0): (0xA33425, 0xA3370E, 830529, 30),
    (7, 1): (0xA33752, 0xA33A95, 830478, 27),
}


class Target(NamedTuple):
    test: int
    load: int
    labels: tuple
    line: int
    xyz: tuple
    call: int

    @property
    def coords(self):
        return csv(map(compact, self.xyz))


def plan(code, layout, jump, low, size):
    later = int(bool(code == 5 and jump and size >= (2 if low else 6)))
    if layout:
        return ('fixed6' if code in (5, 6, 13) else 'fixed7' if code == 7 else None), 0, later
    if later:
        return None, 1, later
    return ('A33C87' if not jump else 'A33BC5' if code == 5 else 'A33C26'), 0, 0


def offset(g, i):
    return 368 + 36 * g + 12 * i


def verify(c):
    require(sites(c, FN, 0xA0E5C0) == (0xA34611,), 'one post-loop jump site')
    instructions(
        c,
        {
            0xA32BE9: 'cmp dword ptr [ebp - 8], 1',
            0xA32BED: 'jne 0xa32bfb',
            0xA32BF5: 'mov dword ptr [ebp - 0x202c], eax',
            0xA32BFB: 'lea ecx, [ebp - 0x2038]',
            0xA32C0A: 'lea edx, [ebp - 0x2058]',
            0xA32C5A: 'call 0x57b2b0',
            0xA32CB6: 'mov ecx, dword ptr [eax + 0x1298]',
            0xA32CC2: 'cmp dword ptr [ebp - 0x22ec], 0',
            0xA32CC9: 'je 0xa33adb',
            0xA32CCF: 'cmp dword ptr [ebp - 0x2030], 5',
            0xA32CD6: 'je 0xa32cee',
            0xA32CD8: 'cmp dword ptr [ebp - 0x2030], 6',
            0xA32CDF: 'je 0xa32cee',
            0xA32CE1: 'cmp dword ptr [ebp - 0x2030], 0xd',
            0xA32CE8: 'jne 0xa3340b',
            0xA32CEE: 'cmp dword ptr [ebp - 0x2038], 0',
            0xA32CF5: 'jne 0xa33082',
            0xA33406: 'jmp 0xa33ad6',
            0xA3340B: 'cmp dword ptr [ebp - 0x2030], 7',
            0xA33412: 'jne 0xa33ad6',
            0xA33418: 'cmp dword ptr [ebp - 0x2038], 0',
            0xA3341F: 'jne 0xa33752',
            0xA33AD6: 'jmp 0xa33c89',
            0xA33ADB: 'cmp dword ptr [0x11b6a6c], 0',
            0xA33AE2: 'je 0xa33c2a',
            0xA33AE8: 'cmp dword ptr [ebp - 0x2030], 5',
            0xA33AEF: 'jne 0xa33bc9',
            0xA33B20: 'add ecx, 0x1278',
            0xA33B2C: 'cmp dword ptr [0x11b6970], 0',
            0xA33B33: 'je 0xa33b41',
            0xA33B35: 'mov dword ptr [ebp - 0x20ac], 2',
            0xA33B41: 'mov dword ptr [ebp - 0x20ac], 6',
            0xA33B51: 'mov eax, dword ptr [edx + 0x18]',
            0xA33B54: 'cmp eax, dword ptr [ebp - 0x20ac]',
            0xA33B5A: 'jl 0xa33b68',
            0xA33B5C: 'mov dword ptr [ebp - 0x202c], 0',
            0xA33B66: 'jmp 0xa33bc7',
            0xA33B68: 'cmp dword ptr [ebp - 0x2078], 0',
            0xA33B6F: 'je 0xa33bc7',
            0xA33B71: 'mov ecx, dword ptr [ebp - 0x2038]',
            0xA33B77: 'imul ecx, ecx, 0x24',
            0xA33B80: 'lea eax, [edx + ecx + 0x170]',
            0xA33B87: 'mov ecx, dword ptr [ebp - 0x2058]',
            0xA33B8D: 'imul ecx, ecx, 0xc',
            0xA33B90: 'add eax, ecx',
            0xA33BA7: 'mov ecx, dword ptr [ebp - 8]',
            0xA33BAA: 'push ecx',
            0xA33BBF: 'mov eax, dword ptr [edx + 0x110]',
            0xA33BC5: 'call eax',
            0xA33BC9: 'cmp dword ptr [ebp - 0x2078], 0',
            0xA33BD0: 'je 0xa33c28',
            0xA33BD8: 'imul ecx, ecx, 0x24',
            0xA33BE1: 'lea eax, [edx + ecx + 0x170]',
            0xA33BEE: 'imul ecx, ecx, 0xc',
            0xA33C08: 'mov ecx, dword ptr [ebp - 8]',
            0xA33C0B: 'push ecx',
            0xA33C20: 'mov eax, dword ptr [edx + 0x110]',
            0xA33C26: 'call eax',
            0xA33C2A: 'cmp dword ptr [ebp - 0x2078], 0',
            0xA33C31: 'je 0xa33c89',
            0xA33C39: 'imul ecx, ecx, 0x24',
            0xA33C42: 'lea eax, [edx + ecx + 0x170]',
            0xA33C4F: 'imul ecx, ecx, 0xc',
            0xA33C81: 'mov eax, dword ptr [edx + 0x110]',
            0xA33C87: 'call eax',
            0xA33C89: 'jmp 0xa32bad',
            0xA33C8E: 'mov ecx, dword ptr [ebp - 0x202c]',
            0xA33C9B: 'call 0x57b2b0',
            0xA34592: 'cmp dword ptr [0x11b6a6c], 0',
            0xA34599: 'je 0xa34616',
            0xA3459B: 'cmp dword ptr [ebp - 0x2030], 5',
            0xA345A2: 'jne 0xa34616',
            0xA345CF: 'add ecx, 0x1278',
            0xA345DB: 'cmp dword ptr [0x11b6970], 0',
            0xA345E2: 'je 0xa345f0',
            0xA345E4: 'mov dword ptr [ebp - 0x20e4], 2',
            0xA345F0: 'mov dword ptr [ebp - 0x20e4], 6',
            0xA34600: 'mov eax, dword ptr [edx + 0x18]',
            0xA34603: 'cmp eax, dword ptr [ebp - 0x20e4]',
            0xA34609: 'jl 0xa34616',
            0xA34611: 'call 0xa0e5c0',
        },
    )
    witnesses(
        c,
        {
            830370: 'v52 = v45;',
            830381: '4760',
            830383: 'if ( v51 == 5 || v51 == 6 || v51 == 13 )',
            830385: 'if ( v49 != 0 )',
            830474: 'else if ( v51 == 7 )',
            830476: 'if ( v49 != 0 )',
            830570: '11B6A6C',
            830572: '== 5',
            830575: '11B6970',
            830579: '< v26',
            830583: 'v5 = (_DWORD *)(12 * v43 + this + 36 * v49 + 368);',
            830594: 'v52 = 0;',
            830599: 'v6 = (_DWORD *)(12 * v43 + this + 36 * v49 + 368);',
            830610: 'v7 = (_DWORD *)(12 * v43 + this + 36 * v49 + 368);',
            830619: 'v48 = sub_57B2B0(v55, v52);',
            830713: 'if ( dword_11B6A6C != 0 && v51 == 5 )',
            830716: '11B6970',
            830717: '>= v22',
            830718: 'A0E5C0',
        },
    )


def c_cases(c, ln, x):
    """One decompiled switch plus the outer else (i=0). Fold adjacent case labels; read each XYZ directly."""
    witnesses(c, {ln: 'v43 != 0', ln + 2: 'switch ( v43 )'})

    def scalar(n, var):
        m = re.fullmatch(rf'v{var} = (-?[\d.]+)f?;', c.lines[n].strip())
        require(m, f'L{n}: coordinate')
        return single(float(m[1]))

    result = {}
    labels = []
    otherwise = False
    for i in range(ln + 3, ln + 52):
        text = c.lines[i].strip()
        if text == 'default:':
            otherwise = True
        if text == f'v{x} = 0.0;' and otherwise:
            for team in (0, 1):
                result[0, team] = (i, tuple(scalar(i + k, x + k) for k in range(3)))
            break
        if m := re.fullmatch(r'case (\d+):', text):
            labels.append(int(m[1]))
        if text == 'if ( *(_DWORD *)(v39 + 32) != 0 )':
            witnesses(c, {i + 2: 'else'})
            for team in (0, 1):
                n = i + (1 if team else 3)
                xyz = (scalar(n, x), scalar(i + 4, x + 1), scalar(i + 5, x + 2))
                for k in labels or [0]:
                    require((k, team) not in result, 'C repeated case')
                    result[k, team] = n, xyz
            if otherwise:
                break
            labels.clear()
    require(len(result) == 10, f'v{x}: C table')
    return result


def triple(c, code, j, dest):
    """Trace three fld/fstp pairs through distinct EBP temporaries to the three v68 argument locals."""
    xyz = []
    labels = []
    temps = set()
    for k in range(3):
        v, lit = value(c, code[j + k * 2])
        xyz.append(v)
        labels.append(lit)
        _, op, src = code[j + k * 2 + 1]
        temps.add(src)
        _, read, expr = code[j + 6 + 2 * k]
        reg, base = expr.split(', ')
        _, write, out = code[j + 7 + 2 * k]
        require(
            op == 'fstp'
            and src.startswith('dword ptr [ebp - ')
            and read == write == 'mov'
            and src == base
            and out == f'{dest[k]}, {reg}',
            'v68 triple',
        )
    require(len(temps) == 3, 'distinct v68 temps')
    return tuple(xyz), tuple(labels)


def decode(c):
    code = c.asm(FN)
    ix = {pc: i for i, (pc, _, _) in enumerate(code)}
    out = {}
    for (family, g), (first, stop, line, v) in ARMS.items():
        expected = c_cases(c, line, v)
        a, b = ix[first], ix[stop]
        # The stack copy determines which EBP locals to follow; do not index the constants by their order in C.
        base = code[b + 1][2].split(', ')[0]
        require(
            code[b][1:] == ('sub', 'esp, 0xc') and code[b + 1][1:] == ('mov', base + ', esp'), 'fixed v68 args'
        )
        dest = []
        for k in range(3):
            _, op, z = code[b + 2 + k * 2]
            reg, local = z.split(', ')
            dest.append(local)
            field = f'[{base} + {k * 4}]' if k else f'[{base}]'
            require(
                op == 'mov' and code[b + 3 + k * 2][1:] == ('mov', f'dword ptr {field}, {reg}'), 'v68 stack'
            )
        require(
            len(set(dest)) == 3
            and code[b + 8][2].endswith('dword ptr [ebp - 8]')
            and code[b + 9][1:] == ('push', code[b + 8][2][:3]),
            'selected DWORD',
        )
        end = next(i for i in range(b, b + 20) if code[i][1] == 'call')
        pc = code[end][0]
        require(code[end - 1][2].endswith(' + 0x110]') and code[end][2] == 'eax', 'v68')
        tests = [
            j
            for j in range(a, b)
            if code[j][1] == 'cmp' and code[j][2].startswith('dword ptr [ebp - 0x2058], ')
        ]
        require(len(tests) == 5 and tests[0] == a, 'five index arms')
        for i, j in enumerate(tests):
            next_pc = code[tests[i + 1]][0] if i < 4 else stop
            require(
                code[j][2].endswith(f', {i}') and code[j + 1][1:] == ('jne', hex(next_pc)), 'fixed index test'
            )
            if (family, g, i) == (7, 0, 0):
                starts = (j + 2, j + 2)
            else:
                require(
                    code[j + 2][2].endswith('[ebp - 0x2078]')
                    and code[j + 3][1] == 'cmp'
                    and code[j + 3][2].endswith('+ 0x20], 0')
                    and code[j + 4][1] == 'jne',
                    'P+32',
                )
                starts = (j + 5, ix[int(code[j + 4][2], 0)])
            for team, k in enumerate(starts):
                xyz, literals = triple(c, code, k, dest)
                n, c_xyz = expected[i, team]
                require(k + 12 <= ix[next_pc] and xyz == c_xyz, f'{code[k][0]:X} vs L{n}')
                out[family, g, i, team] = Target(code[j][0], code[k][0], literals, n, xyz, pc)
    require(len({t.load for t in out.values()}) == 39, '39 coordinate blocks')
    return out


def fixed(data, record):
    lines = [
        '## K 非零，用列內的組、序和查回的隊',
        '',
        'Game `A32A90` 先看 [L+957](opening-return.md)。進迴圈後，以 [6601 每列](opening-half.md) 的 `key` 查 P，`selected` 原值給角色 C.v68 的首參數，**不是**選座標的組 g。K=I+4760。',
        '5、6、13 同路，以下簡寫 6 組；7 另兩個呼叫點。以 g=0/非零、序 i、P+32 三項挑向量。x 的正負看 P+32，不是看 g。表內 y 都為零。',
        *table('碼', 'g', 'i', '隊 0 的 x,y,z', '隊非零', '首載入點（0 / 非零）', 'v68'),
    ]
    for family, g, i in product((6, 7), range(2), range(5)):
        left, right = (data[family, g, i, t] for t in (0, 1))
        for team, t in enumerate((left, right)):
            record(
                'opening-spots',
                family,
                g,
                i,
                team,
                f'{t.test:X}',
                f'{t.load:X}',
                csv(t.labels),
                t.line,
                t.coords,
                f'{t.call:X}',
            )
        lines.append(
            row(
                '5/6/13' if family == 6 else '7',
                g,
                i,
                left.coords,
                right.coords,
                f'{left.load:X} / {right.load:X}',
                f'{left.call:X}',
            )
        )
    lines += [
        '',
        '例如 7、g=0、i=1，隊 0 的 x=+1.16、非零反而是 −1.16。i=0 同一段常數共用，兩隊皆 `(0,0,8)`。',
        'PE 按 g=0 在前，C 順序相反且合併了若干 case。從四處 v68 的堆疊三值，回查暫存與 **39 個** `fld/fldz` 三連段，對讀 C 的 40 個條件結果。i 不在 0…4，不從上一筆補座標。',
    ]
    return lines


def options(record):
    lines = [
        '## K 為零，回到 L+368',
        '',
        '每列中三個位置讀點都按 `L + 368 + 36g + 12i`。例 g=1、i=1 讀 L+416，初值 `(7,0,3)`。這次不是[開場的鍵或 P+960](opening-formation.md)選序。',
        'N=I+4752。第一段欄的 VA 是 v68 呼叫點，fixed 指前表。以下假設每次查 P 成功，旗和 N 在兩次檢查之間不變。',
        *table('碼', 'K', '6A6C', '6970', 'N', '逐人第一段', '清鍵', '後呼 A0E5C0'),
    ]
    for args in product((2, 5, 6, 7, 13), (0, 1, 2), range(2), range(2), (1, 2, 5, 6)):
        n, k, jump, low, size = args
        source, clear, later = plan(*args)
        record('opening-spot-plan', *args, source, clear, later)
        if k < 2 and (
            (n == 5 and (jump, low, size) in ((0, 0, 6), (1, 0, 5), (1, 0, 6), (1, 1, 2)))
            or (n in (2, 6, 7) and jump and not low and size == 6)
        ):
            lines.append(row(*args, source or '—', clear, later))
    lines += [
        '',
        '只在 K=0，6A6C 開、首碼 5、N 達到 `6970 ? 2 : 6` 時，`A33B5C` 才把暫存的選中鍵清成 0 而不在此處定位。其他 K 遇同樣的 5 **仍會做前表定位**。',
        '後面 `A34592` 重查 6A6C、5、門檻，這次**不查 K**，`A34611` 呼 [跳球排位](opening-pairs.md)。K 非零可先按固定向量排一次，又按 P+960 排一次。不同於 6600，此呼叫在兩段列舉**外**。',
    ]
    return lines


def examples(c, data, record):
    logic, _ = constants(c)
    lines = [
        '## 同一批人重排',
        '',
        '沿用 [Host 算例](opening-half.md) 的六人與十人。採 H+208 > H+212，6A6C 關，假定每次 `5807F0` 都取得鍵 2 且兩邊名單相符。★ 表示 L+920 會採用該列的末欄。',
        *table('例', 'K', '碼', '鍵', '隊', '選', 'g', 'i', '來源', '給 v68', '末欄'),
    ]
    for name, mode, leader, keys in EXAMPLES:
        if name not in ('six', 'sixB', 'ten'):
            continue
        for k, n in ((0, 6), (1, 6), (1, 7)):
            if name == 'ten' and k == 0:
                continue
            for step, p in enumerate(sample(mode, leader, keys), 1):
                if k:
                    t = data[n, p.group, p.index, p.team]
                    src = f'{t.load:X}'
                    load = t.load
                    off = None
                    xyz = t.coords
                    pc = f'{t.call:X}'
                else:
                    off = offset(p.group, p.index)
                    vec = logic[off]
                    src = f'L+{off}'
                    load = vec.first
                    xyz = vec.coords
                    pc = 'A33C87'
                copy = int(p.key == 2)
                record(
                    'opening-spot-rows',
                    name,
                    k,
                    n,
                    step,
                    p.key,
                    p.team,
                    p.selected,
                    p.group,
                    p.index,
                    src,
                    off,
                    f'{load:X}',
                    xyz,
                    pc,
                    0,
                    copy,
                )
                if name == 'six' and p.key in (1, 2, 7) or name == 'ten' and p.key in (4, 6, 9) and n == 7:
                    lines.append(
                        row(
                            name,
                            k,
                            n,
                            p.key,
                            p.team,
                            p.selected,
                            p.group,
                            p.index,
                            src,
                            xyz,
                            '0 ★' if copy else '0',
                        )
                    )
    lines += [
        '',
        '向量只到[角色 v68](opening-formation.md) 的呼叫實參，不當作最終畫面位置。後面還有[第二次查人與角度](opening-return.md)。',
        '表：`opening-spots`、`opening-spot-plan`、`opening-spot-rows`。後兩表的 K=0 只用短表實際有列的算例。',
    ]
    return lines


def report(c, record, check):
    verify(c)
    data = decode(c)
    document(
        'spots',
        '6601 的第一段站位：哪一軸變號、何時再排一次',
        [fixed(data, record), options(record), examples(c, data, record)],
        check,
    )
