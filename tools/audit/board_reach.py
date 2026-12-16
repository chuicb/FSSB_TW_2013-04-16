"""Finite probes of 50E260's horizontal and vertical tests. No sweep of movement or physics."""

from itertools import product
from math import pi
from typing import NamedTuple

from board_probe import document
from client import instructions, row, single, table
from creation_ui import csv, witnesses
from opening_probe import direct
from passing_probe import CHAR, slots
from passing_ranges import neighbor
from steal_probe import distance, flat, number
from step_probe import reals
from step_spatial import ZERO, degrees, diff, fmt, vec

TABLES = {
    'board-reach-sites': 'target caller callVA',
    'board-limits': 'P56 P72 P488 P492 special radius height',
    'board-bounds': 'test delta value angle gap y anglePass gapPass above below flag codes finalCode',
    'board-box': 'example order self goal target first checkAngle checkDistance blocked',
    'board-box-edges': 'angleDelta distanceDelta angle gap blocked',
}


class Stats(NamedTuple):
    jump: int = 50
    rebound: int = 50
    radial: float = 0.0
    vertical: float = 0.0


class Limits(NamedTuple):
    radius: float
    height: float


def reach(stats, special=False):
    j, r, a, b = map(single, stats)
    return Limits(
        single((r * single(2.3) + j) / 4.5 * single(0.015) + single(1.26 if special else 1.06) + a),
        single((r * 3 + j) / 4 * single(0.015) + single(2.95 if special else 2.8) + b),
    )


def angle(a, vertex, b):
    return degrees(flat(diff(a, vertex)), flat(diff(b, vertex)))


class Opponent(NamedTuple):
    key: int
    team: int
    group: int
    point: tuple


class Check(NamedTuple):
    key: int | None = None
    angle: float | None = None
    gap: float | None = None

    @property
    def blocked(self):
        return self.gap is not None and self.gap < 2


def opponent(team, players, current, goal, target):
    """Enumeration order; v35 returns the same point on the two calls in this probe."""
    for p in players:
        if p.team != team and p.group == 30:
            a = angle(current, p.point, goal)
            return Check(p.key, a, distance(target, p.point) if a >= 135 else None)
    return Check()


class Tests(NamedTuple):
    arc: bool
    near: bool
    above: bool
    below: bool

    @property
    def codes(self):
        # Diagnostic stores if 69DC is on. They re-compare, including after an angle failure.
        return tuple(n for n, ok in ((5, self.near), (6, self.below), (8, self.above)) if not ok)


def compare(a, gap, y, limit):
    return Tests(single(a) < 45, single(gap) < limit.radius, single(y) > single(1.8), single(y) < limit.height)


def measure(current, goal, point, limit):
    a, gap = angle(point, goal, current), distance(current, point)
    return a, gap, compare(a, gap, point[1], limit)


def verify(c, record):
    slots(c, CHAR, {35: 0x47C800})
    direct(
        c,
        'board-reach-sites',
        {
            0x50ECB0: (0x50E33D, 0x511F73),
            0x50ECE0: (0x50E384, 0x50F0E4, 0x511FB1),
            0x50ED10: (0x50E421,),
            0x50ED40: (0x50E468,),
            0x53A8C0: (0x50E975, 0x973F65),
        },
        record,
    )
    instructions(
        c,
        {
            0x50E30E: 'fld dword ptr [ecx + 0x1e8]',
            0x50E323: 'fild dword ptr [eax + 0x48]',
            0x50E336: 'fild dword ptr [edx + 0x38]',
            0x50E345: 'fstp dword ptr [ebp - 0x30]',
            0x50E355: 'fld dword ptr [ecx + 0x1ec]',
            0x50E36A: 'fild dword ptr [eax + 0x48]',
            0x50E37D: 'fild dword ptr [edx + 0x38]',
            0x50E38C: 'fstp dword ptr [ebp - 0x24]',
            0x50E39F: 'cmp dword ptr [ecx + 0x518], 0',
            0x50E3BA: 'call 0x5ded00',
            0x50E3D6: 'movzx ecx, byte ptr [eax + 0x53b]',
            0x50E3F2: 'fld dword ptr [eax + 0x1e8]',
            0x50E407: 'fild dword ptr [edx + 0x48]',
            0x50E41A: 'fild dword ptr [ecx + 0x38]',
            0x50E429: 'fstp dword ptr [ebp - 0x30]',
            0x50E439: 'fld dword ptr [eax + 0x1ec]',
            0x50E44E: 'fild dword ptr [edx + 0x48]',
            0x50E461: 'fild dword ptr [ecx + 0x38]',
        },
    )
    for base, weight, divisor, bias in (
        (0x50ECB0, single(2.3), 4.5, 1.06),
        (0x50ECE0, 3, 4, 2.8),
        (0x50ED10, single(2.3), 4.5, 1.26),
        (0x50ED40, 3, 4, 2.95),
    ):
        instructions(
            c,
            {
                base + 4: 'fld dword ptr [ebp + 0xc]',
                base + 13: 'fadd dword ptr [ebp + 8]',
                base + 34: 'fadd dword ptr [ebp + 0x10]',
                base + 37: 'fstp dword ptr [ebp - 4]',
            },
        )
        reals(c, {base + 7: weight, base + 16: divisor, base + 22: single(0.015), base + 28: single(bias)})
    instructions(
        c,
        {
            0x53A900: 'call 0x57b3c0',
            0x53A911: 'call 0x57b3e0',
            0x53A925: 'mov edx, dword ptr [eax + 0x20]',
            0x53A928: 'cmp edx, dword ptr [ecx + 0x20]',
            0x53A92B: 'jne 0x53a92f',
            0x53A92D: 'jmp 0x53a90a',
            0x53A932: 'mov ecx, dword ptr [eax + 0x28]',
            0x53A935: 'mov edx, dword ptr [ecx + 0x5dc]',
            0x53A93B: 'mov dword ptr [ebp - 0x18], edx',
            0x53A93E: 'cmp dword ptr [ebp - 0x18], 0x1e',
            0x53A942: 'jne 0x53a949',
            0x53A944: 'mov eax, dword ptr [ebp - 8]',
            0x53A947: 'jmp 0x53a94d',
            0x53A949: 'jmp 0x53a90a',
            0x53A94B: 'xor eax, eax',
            0x50E97D: 'cmp dword ptr [ebp - 0x4c], 0',
            0x50E981: 'je 0x50ead5',
            0x50E988: 'fld dword ptr [0x107f3a4]',
            0x50E99D: 'add ecx, 0x164',
            0x50E9CF: 'mov eax, dword ptr [edx + 0x8c]',
            0x50E9D5: 'call eax',
            0x50E9F2: 'add ecx, 0x4bc',
            0x50EA13: 'call 0x53df30',
            0x50EA21: 'jne 0x50ead5',
            0x50EA39: 'mov eax, dword ptr [edx + 0x8c]',
            0x50EA3F: 'call eax',
            0x50EA73: 'call 0x53a560',
            0x50EA78: 'fstp dword ptr [ebp - 0x54]',
            0x50EA7B: 'fld dword ptr [ebp - 0x54]',
            0x50EA7E: 'fcomp qword ptr [0x111e350]',
            0x50EA84: 'fnstsw ax',
            0x50EA86: 'test ah, 5',
            0x50EA89: 'jp 0x50ead5',
            0x50EA8B: 'cmp dword ptr [0x11b69dc], 0',
            0x50EA9A: 'mov dword ptr [edx + 0x9b0], 7',
            0x50EAC9: 'call 0x50ed70',
            0x50EACE: 'xor al, al',
            0x50EB12: 'call 0x53a560',
            0x50EB17: 'fstp dword ptr [ebp - 0x48]',
            0x50EB1B: 'fld dword ptr [0x107e90c]',
            0x50EB2A: 'add edx, 0x4bc',
            0x50EB51: 'add ecx, 0x164',
            0x50EB71: 'mov eax, dword ptr [ebp - 0x3c]',
            0x50EB88: 'call 0x53df30',
            0x50EB96: 'je 0x50ebef',
            0x50EB98: 'fld dword ptr [ebp - 0x48]',
            0x50EB9B: 'fld dword ptr [ebp - 0x30]',
            0x50EB9E: 'fcompp',
            0x50EBA0: 'fnstsw ax',
            0x50EBA2: 'test ah, 0x41',
            0x50EBA5: 'jne 0x50ebef',
            0x50EBA7: 'fld dword ptr [ebp - 0x38]',
            0x50EBAA: 'fld dword ptr [ebp - 0x24]',
            0x50EBAD: 'fcompp',
            0x50EBAF: 'fnstsw ax',
            0x50EBB1: 'test ah, 0x41',
            0x50EBB4: 'jne 0x50ebef',
            0x50EBB6: 'fld dword ptr [ebp - 0x38]',
            0x50EBB9: 'fcomp qword ptr [0x107ebb0]',
            0x50EBBF: 'fnstsw ax',
            0x50EBC1: 'test ah, 0x41',
            0x50EBC4: 'jne 0x50ebef',
            0x50EBCC: 'add edx, 0x64c',
            0x50EBD2: 'mov eax, dword ptr [ebp - 0x3c]',
            0x50EBD5: 'mov dword ptr [edx], eax',
            0x50EBD7: 'mov ecx, dword ptr [ebp - 0x38]',
            0x50EBDA: 'mov dword ptr [edx + 4], ecx',
            0x50EBDD: 'mov eax, dword ptr [ebp - 0x34]',
            0x50EBE0: 'mov dword ptr [edx + 8], eax',
            0x50EBE3: 'mov dword ptr [ebp - 0x14], 1',
            0x50EBFC: 'jp 0x50ec17',
            0x50EC0D: 'mov dword ptr [ecx + 0x9b0], 5',
            0x50EC24: 'jp 0x50ec3f',
            0x50EC35: 'mov dword ptr [edx + 0x9b0], 6',
            0x50EC4D: 'jp 0x50ec68',
            0x50EC5E: 'mov dword ptr [eax + 0x9b0], 8',
        },
    )
    instructions(
        c,
        {
            0x53A574: 'call 0x477f30',
            0x53A581: 'call 0x487d10',
            0x53DF49: 'call 0x477f30',
            0x53DF59: 'call 0x477f30',
            0x53DF65: 'fstp dword ptr [ebp - 0x10]',
            0x53DF6B: 'call 0x487d60',
            0x53DF73: 'call 0x487d60',
            0x53DF7F: 'call 0x4cc790',
            0x53DF90: 'call 0xfe0eb6',
            0x53DF9E: 'fstp dword ptr [ebp - 4]',
            0x53DFA1: 'fld dword ptr [ebp - 4]',
            0x53DFA4: 'fmul qword ptr [0x107ec60]',
            0x53DFAA: 'fdiv qword ptr [0x107ec58]',
            0x53DFB0: 'fstp dword ptr [ebp - 4]',
            0x53DFB3: 'fld dword ptr [ebp - 4]',
            0x53DFB6: 'fld dword ptr [ebp + 0x2c]',
            0x53DFB9: 'fcompp',
            0x53DFBB: 'fnstsw ax',
            0x53DFBD: 'test ah, 0x41',
            0x53DFC0: 'jne 0x53dfc6',
            0x53DFC2: 'mov al, 1',
            0x53DFC4: 'jmp 0x53dfc8',
            0x53DFC6: 'xor al, al',
        },
    )
    reals(
        c,
        {0x50E988: 135, 0x50EA7E: 2, 0x50EB1B: 45, 0x50EBB9: single(1.8), 0x53DFA4: 180, 0x53DFAA: single(pi)},
    )
    witnesses(
        c,
        {
            224890: 'v13 = (float)*(int *)(*(_DWORD *)(this + 1256) + 72);',
            224891: 'v8 = (float)*(int *)(*(_DWORD *)(this + 1256) + 56);',
            224892: 'v35 = sub_50ECB0(v8, v13, *(float *)(*(_DWORD *)(this + 1256) + 488));',
            224895: 'v39 = sub_50ECE0(v9, v14, *(float *)(*(_DWORD *)(this + 1256) + 492));',
            224899: 'if ( v36 != 0 || *(_BYTE *)(*(_DWORD *)(this + 1488) + 1339) != 0 )',
            224903: 'v35 = sub_50ED10(v10, v15, *(float *)(*(_DWORD *)(this + 1256) + 488));',
            224906: 'v39 = sub_50ED40(v11, v16, *(float *)(*(_DWORD *)(this + 1256) + 492));',
            225024: 'v28 = sub_53A8C0((_DWORD **)this, *(_DWORD *)(this + 1256));',
            225032: 'if ( !sub_53DF30(',
            225044: ')(**(_DWORD **)(v28 + 40) + 140))(*(_DWORD *)(v28 + 40), v25);',
            225045: 'ODWORD(v33), v34, v25[0], SLODWORD(v25[1]), SLODWORD(v25[2]));',
            225051: '*(_DWORD *)(this + 2480) = 7;',
            225068: 'v27 = sub_53DF30(',
            225079: '(double)v29 && v39 > (double)v33 && v33 > 1.7999999523162842 )',
            225081: '*(_DWORD *)(this + 1612) = v32;',
            225083: '*(_DWORD *)(this + 1620) = v34;',
            225088: 'if ( v35 <= (double)v29 && dword_11B69DC != 0 )',
            225090: 'if ( v39 <= (double)v33 && dword_11B69DC != 0 )',
            225092: 'if ( v33 <= 1.7999999523162842 && dword_11B69DC != 0 )',
            244782: 'for ( i = sub_57B3C0(v5, (int)v3); i != 0; i = sub_57B3E0(v5, (int)v3) )',
            244784: ' *)(i + 32) && *(_DWORD *)(*(_DWORD *)(i + 40) + 1500) == 30 )',
            244785: 'return i;',
            244645: 'v6[1] = 0.0;',
            246415: 'sub_477F30(&a1, v13, &a4);',
            246416: 'sub_477F30(&a7, v12, &a4);',
            246421: 'v14 = sub_4CC790(v13, v12);',
            246422: 'v11 = acos(v14);',
            246424: 'return a10 > (double)v15;',
        },
    )


def report(c, record, check):
    verify(c, record)
    rows = table('彈跳／籃板', '修正 D／Y', '平常 D／Y', '另式 D／Y')
    for j, r in product((0, 40, 50, 60, 100), repeat=2):
        for da, dh in ((0, 0), (0.1, -0.05)):
            s = Stats(j, r, da, dh)
            caps = []
            for extra in (0, 1):
                values = tuple(map(number, reach(s, extra)))
                caps.append('／'.join(values))
                record('board-limits', *s, extra, *values)
            if (j, r) in ((50, 50), (40, 60), (60, 40), (100, 100)):
                rows.append(row(f'{j}／{r}', f'{da}／{dh}', *caps))
    limit = reach(Stats())
    for label, x, i in (('夾角', 45, 0), ('距離', limit.radius, 1), ('低', 1.8, 2), ('高', limit.height, 2)):
        for d in (-1, 0, 1):
            v = [0.0, 1.0, 2.5]
            v[i] = neighbor(x, d)
            tests = compare(*v, limit)
            record(
                'board-bounds',
                label,
                d,
                number(v[i]),
                *map(number, v),
                *map(int, tests),
                int(all(tests)),
                csv(tests.codes),
                tests.codes[-1] if tests.codes else None,
            )
    a, b = Opponent(7, 1, 30, (2.0, 0.0, 0.0)), Opponent(8, 1, 30, (2.0, 0.0, 3.0))
    same = Opponent(1, 0, 30, a.point)
    current = (3.0, 0.0, 0.0)
    target = (1.5, 3.0, 0.0)
    box = table('順序', '首位', '角度（度）', '再量距', '擋下')
    for name, players in (
        ('無', ()),
        ('同隊', (same,)),
        ('先直線', (same, a, b)),
        ('先偏側', (same, b, a)),
        ('略過29', (b._replace(group=29), a)),
        ('遠', (a._replace(point=(0.5, 0.0, 0.0)),)),
    ):
        point = vec((2.5, 3, 0)) if name == '遠' else target
        result = opponent(0, players, current, ZERO, point)
        order = csv(f'{p.key}:{p.group}' for p in players)
        record(
            'board-box',
            name,
            order,
            fmt(current),
            fmt(ZERO),
            fmt(point),
            result.key,
            number(result.angle),
            number(result.gap),
            int(result.blocked),
        )
        box.append(
            row(
                order or '—',
                result.key or '—',
                number(result.angle) or '—',
                number(result.gap) or '—',
                int(result.blocked),
            )
        )
    for i, j in product((-1, 0, 1), repeat=2):
        x, y = neighbor(135, i), neighbor(2, j)
        record('board-box-edges', i, j, number(x), number(y), int(x >= 135 and y < 2))
    document(
        'reach',
        '先問哪個對手，再量誰的 45 度？',
        [
            [
                '## 兩次都用 P，Y 沒有扣角色身高',
                '',
                'J=P+56，R=P+72，兩整數先轉單精度。`50ECB0/50ECE0` 給 D、Y；`5DED00` 真（air）或 B+1339 非零，再 `50ED10/50ED40` 覆寫。a、b 是 +488/+492。以下每個帶 f 的常數取 PE 實數，整式最後另存 float。',
                '',
                '```text',
                'D = f((2.3f×R + J)/4.5 × .015f + (1.06f 或 1.26f) + a)',
                'Y = f((3×R + J)/4 × .015f + (2.8f 或 2.95f) + b)',
                '```',
                *rows,
                '',
                '列舉的是讀值，不是配點上限。XZ 距離 `53A560` 把差的 Y 清零；`53DF30(A,B,C,度)` 以 B 為頂點，兩個水平差各單位化，內積、acos 和度數各有單精度存點。沿用[有限向量模型](step-spatial.md)，零向量規一後仍為零，內積 0 得約 90°，不把它當正面。',
            ],
            [
                '## 先查組 30：不是找最近的對手',
                '',
                '`53A8C0` 依當次列舉序，第一個異隊且 C+1500=30 便返回。以該對手為頂點量「自己、對手、L+356」。小於 135° 就過；否則再取一次對手 v35 到[取樣點](board-predict.md)的水平距離，**<2 才擋**。`50EA78` 存的是距離，並非反編譯的 135。',
                '表內 2 在 (3,0)，參考點 (0,0)，7 在 (2,0)，8 在 (2,3)，目標 (1.5,0)；末列另給 7 在 (.5,0)，目標 (2.5,0)。都列 XZ，1 為同隊。順序欄為鍵:組。',
                *box,
                '',
                '`board-box-edges` 直接擾動存回後的角和距各一格。這裡只是組 30 擋下本次計算，並非替那人提 16。',
            ],
            [
                '## 再查自己：頂點改成 L+356',
                '',
                '`50EB88` 量「目標、L+356、自己」**<45°**，水平距離（目標到自己）**<D**，**1.8f < 目標 Y < Y 上限**，四項全過才寫 C+1612…1620、交 1。`board-bounds` 逐一放到相鄰 float。和[朝向選碼](board-direction.md)的 ≤45°、[撿球距離](pick-dive.md)都不同。',
                '* 69DC 開：對手擋寫 +2480=7；自己沒過則再依序查太遠、太高、太低，寫 5、6、8，可後蓋前。單純角退不見這三筆。表為各項的真值與**會寫的碼**，不是說成功路徑也逐一作診斷。',
            ],
        ],
        check,
    )
