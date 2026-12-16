"""Original bearing vs. replacement key; 2/3 and reachable 7 choices on the first two arms."""

from itertools import product
from math import acos, hypot, pi, tau
from typing import NamedTuple

from client import instructions, require, row, single, table
from creation_ui import csv, witnesses
from opening_probe import compact
from passing_outcomes import override, states
from passing_probe import CHAR, document, hx, indexed, literal, slots
from passing_ranges import MIDDLE, SHORT, neighbor

TABLES = {
    'passing-direction': 'degrees Y case shortNo middleNo',
    'passing-turn': 'degrees base field1656 divisor seconds',
    'passing-near': 'caller kind local case branch launch outNo inNo motion Wdiv arg5 arg15',
    'passing-pivot': 'caller kind local distance outNo inNo useFlashSpeed Wdiv launch',
}
EVEN = (54, 52, 56, 58)
ODD = (53, 51, 55, 57)
ALT = (101, 98, 103, 105)
NEAR = {
    (SHORT, True): (0x4A7A4F, 0x4A85CA, 0x4A8FFD, 0x4A9BCD),
    (SHORT, False): (0x4A721D, 0x4A81BC, 0x4A8B43, 0x4A9713),
    (MIDDLE, True): (0x4B0234, 0x4B037B, 0x4B04C2, 0x4B0609),
    (MIDDLE, False): (0x4AF1A8, 0x4AF2E3, 0x4AF41E, 0x4AF559),
}


class Choice(NamedTuple):
    pc: int
    out: int
    take: int
    motion: int
    divisor: int = 0


class Launch(NamedTuple):
    k: int
    kind: int  # a15 after any reset
    status: int  # a5, which need not be the previous local
    choice: Choice


def angle(degrees, y):
    if 0 <= degrees <= 45:
        return 1
    if 135 <= degrees < 180:
        return 2
    return 4 if y > 0 else 3


def bearing(face, delta):
    x, _, z = delta
    a, b, c = face
    mag = hypot(x, z) * hypot(a, b, c)
    require(mag > 0, 'nonzero original pass direction')
    cosine = single((a * x + c * z) / mag)
    require(-1 <= cosine <= 1, 'direction cosine')
    degrees = single(acos(cosine) * 180 / single(pi))
    return degrees, angle(degrees, x * c - z * a)


def turn(delta, base, divisor):
    require(-tau <= delta <= tau and divisor in (0, 1, 5), 'one turn')
    return single(min(abs(delta), tau - abs(delta)) * single(single(base) / tau) / divisor) if divisor else 0.0


def near(fn, kind, n, case, d=5.0, alternative=False, length=4.0):
    require(
        fn in (SHORT, MIDDLE) and kind in (2, 3, 7) and 1 <= case <= 4 and n in states(fn, 2), 'near choice'
    )
    if kind == 7:
        if n > 0:
            div = 5 if fn == MIDDLE and override(n) else 0
            return Choice(0x4A6B8A if fn == SHORT else 0x4AFBED, 88, override(n) or 5, 88, div)
        if fn == SHORT:
            no = 2 if length <= d <= length + 2 else 1
            return Choice(0x4A6D85, no, 10, no, 5)
        no = ALT[case - 1] if alternative else 3
        return Choice(0x4B09F7, no, 11, no, 0 if alternative else 5)
    no = (ODD if fn == SHORT else EVEN)[case - 1]
    take = (10 if n <= 0 else 1) if fn == SHORT else (11 if n <= 0 else 2)
    return Choice(NEAR[fn, n <= 0][case - 1], no, override(n) or take, no)


def checked(pairs, fn, choice):
    pair = pairs[choice.pc]
    require(pair.fn == fn and (not choice.divisor or pair.delay is not None), hx(choice.pc))
    out, recv, action = pair.sources
    require(choice.out in out and choice.motion in action, hx(choice.pc))
    require(
        choice.take in recv or (38 <= choice.take <= 41 and recv.intersection({'al', 'dl', 'cl'})),
        hx(choice.pc),
    )
    return pair


def verify(c):
    slots(c, CHAR, {40: 0x47CCC0, 44: 0x47C9C0})
    instructions(
        c,
        {
            0x47CCCF: 'fsubr dword ptr [eax + 0x4bc]',
            0x47CCF9: 'call 0xfe0ea4',
            0x47CD1D: 'fadd qword ptr [0x107dd58]',
            0x47C9CC: 'fld dword ptr [eax + 0x42c]',
            0x47C9D5: 'fsub dword ptr [ecx + 0x428]',
            0x47C9E1: 'fcomp qword ptr [0x111e380]',
            0x47C9F1: 'fsub qword ptr [0x107dd58]',
            0x47C9FF: 'fcomp qword ptr [0x107dd50]',
            0x47CA0F: 'fadd qword ptr [0x107dd58]',
            0x47CA23: 'call 0xfe0e92',
            0x53BCE8: 'call 0x53a510',
            0x53BCF8: 'add ecx, 0x448',
            0x53BCFE: 'call 0x4d3ee0',
            0x53BD39: 'call 0x53b6d0',
            0x53BD44: 'fcomp qword ptr [0x111e340]',
            0x53BD54: 'fcomp qword ptr [0x107e910]',
            0x53BD61: 'mov eax, 1',
            0x53BD6D: 'fcomp qword ptr [0x107ecb0]',
            0x53BD78: 'jne 0x53bd93',
            0x53BD7D: 'fcomp qword ptr [0x107ec60]',
            0x53BD8A: 'mov eax, 2',
            0x53BD96: 'fcomp qword ptr [0x111e340]',
            0x53BDA3: 'mov eax, 3',
            0x53BDAC: 'mov eax, 4',
            0x4A692A: 'mov edx, dword ptr [ebp - 0x28]',
            0x4A6932: 'mov dword ptr [ecx + 4], eax',
            0x4A6938: 'mov dword ptr [ecx + 8], edx',
            0x4A6941: 'call 0x53bca0',
            0x4A6953: 'cmp dword ptr [eax + 0x690], -6',
            0x4A6960: 'cmp dword ptr [ebp + 0xc], 7',
            0x4A69B7: 'cmp dword ptr [ebp - 0x3c], 0',
            0x4A69BB: 'jle 0x4a6b94',
            0x4A69C9: 'mov byte ptr [ebp - 0x76], 5',
            0x4A69D2: 'mov byte ptr [ebp - 0x76], dl',
            0x4A69D5: 'mov byte ptr [ebp - 0x75], 0x58',
            0x4A6AD9: 'call edx',
            0x4A6AE1: 'fmul dword ptr [eax + 0x678]',
            0x4A6AE7: 'fdiv qword ptr [0x107a3b8]',
            0x4A6AF0: 'fldz',
            0x4A6AF2: 'fstp dword ptr [ebp - 0x44]',
            0x4A6BA6: 'fcompp',
            0x4A6BAD: 'je 0x4a6bd0',
            0x4A6BBE: 'fadd qword ptr [0x111e350]',
            0x4A6BC7: 'fcompp',
            0x4A6BCE: 'jne 0x4a6bd6',
            0x4A6BD0: 'mov byte ptr [ebp - 0x77], 1',
            0x4A6BD6: 'mov byte ptr [ebp - 0x77], 2',
            0x4A6C46: 'fmul dword ptr [eax + 0x678]',
            0x4A6C4C: 'fdiv qword ptr [0x107a3b8]',
            0x4A6D9E: 'sub edx, 1',
            0x4A6DBA: 'jmp dword ptr [eax*4 + 0x4a9ee0]',
            0x4A6DFF: 'jle 0x4a790e',
            0x4A70C9: 'cmp dword ptr [ebp + 0xc], 2',
            0x4A70CF: 'cmp dword ptr [ebp + 0xc], 3',
            0x4A70E1: 'mov byte ptr [ebp - 0x55], 1',
            0x4A70E7: 'mov al, byte ptr [ebp - 0x45]',
            0x4A70EA: 'mov byte ptr [ebp - 0x55], al',
            0x4A70ED: 'mov byte ptr [ebp - 0x46], 0x35',
            0x4A790E: 'cmp dword ptr [ebp + 0xc], 2',
            0x4A7914: 'cmp dword ptr [ebp + 0xc], 3',
            0x4A791E: 'mov byte ptr [ebp - 0x46], 0x35',
            0x4A7D9E: 'jle 0x4a8494',
            0x4A8067: 'cmp dword ptr [ebp + 0xc], 2',
            0x4A806D: 'cmp dword ptr [ebp + 0xc], 3',
            0x4A807F: 'mov byte ptr [ebp - 0x55], 1',
            0x4A8085: 'mov cl, byte ptr [ebp - 0x45]',
            0x4A808B: 'mov byte ptr [ebp - 0x46], 0x33',
            0x4A8494: 'cmp dword ptr [ebp + 0xc], 2',
            0x4A849A: 'cmp dword ptr [ebp + 0xc], 3',
            0x4A8725: 'jle 0x4a8ec7',
            0x4A89EF: 'cmp dword ptr [ebp + 0xc], 2',
            0x4A89F5: 'cmp dword ptr [ebp + 0xc], 3',
            0x4A8A07: 'mov byte ptr [ebp - 0x55], 1',
            0x4A8A0D: 'mov al, byte ptr [ebp - 0x45]',
            0x4A8A13: 'mov byte ptr [ebp - 0x46], 0x37',
            0x4A8EC7: 'cmp dword ptr [ebp + 0xc], 2',
            0x4A8ECD: 'cmp dword ptr [ebp + 0xc], 3',
            0x4A92F5: 'jle 0x4a9a97',
            0x4A95BF: 'cmp dword ptr [ebp + 0xc], 2',
            0x4A95C5: 'cmp dword ptr [ebp + 0xc], 3',
            0x4A95D7: 'mov byte ptr [ebp - 0x55], 1',
            0x4A95DD: 'mov al, byte ptr [ebp - 0x45]',
            0x4A95E3: 'mov byte ptr [ebp - 0x46], 0x39',
            0x4A9A97: 'cmp dword ptr [ebp + 0xc], 2',
            0x4A9A9D: 'cmp dword ptr [ebp + 0xc], 3',
            0x4AEFF3: 'cmp dword ptr [ebp - 0x3c], 0',
            0x4AEFFD: 'cmp dword ptr [ebp + 0xc], 2',
            0x4AF003: 'cmp dword ptr [ebp + 0xc], 3',
            0x4AF029: 'call 0x53bca0',
            0x4AF039: 'mov dl, byte ptr [ebp - 0x45]',
            0x4AF03C: 'mov byte ptr [ebp - 0x55], dl',
            0x4AF041: 'mov byte ptr [ebp - 0x55], 2',
            0x4AF070: 'jmp dword ptr [edx*4 + 0x4b0a20]',
            0x4AF97C: 'cmp dword ptr [ebp + 0xc], 7',
            0x4AF9AD: 'mov byte ptr [ebp - 0x7d], 0x58',
            0x4AFA54: 'je 0x4afa89',
            0x4AFA56: 'mov al, byte ptr [ebp - 0x45]',
            0x4AFA59: 'mov byte ptr [ebp - 0x7e], al',
            0x4AFA78: 'fmul dword ptr [ecx + 0x678]',
            0x4AFA7E: 'fdiv qword ptr [0x107a3b8]',
            0x4AFA89: 'mov byte ptr [ebp - 0x7e], 5',
            0x4AFABA: 'fstp dword ptr [ebp - 0x44]',
            0x4B0043: 'cmp dword ptr [ebp + 0xc], 2',
            0x4B0049: 'cmp dword ptr [ebp + 0xc], 3',
            0x4B006F: 'call 0x53bca0',
            0x4B00BB: 'mov byte ptr [ebp - 0x8e], 0xb',
            0x4B00F0: 'jmp dword ptr [edx*4 + 0x4b0a70]',
            0x4B067B: 'mov byte ptr [ebp - 0x95], 0xb',
            0x4B0682: 'cmp dword ptr [0x11b6acc], 0',
            0x4B0695: 'cmp dword ptr [eax + 0x62c], 6',
            0x4B06A4: 'call 0x53ec60',
            0x4B06B6: 'movzx eax, byte ptr [edx + 0x6fd]',
            0x4B06C7: 'cmp dword ptr [ecx + 0x5dc], 0x21',
            0x4B06D4: 'mov byte ptr [ebp - 0x46], 3',
            0x4B0759: 'fdiv qword ptr [0x107a3b8]',
            0x4B078E: 'jmp dword ptr [eax*4 + 0x4b0a80]',
            0x4B07AB: 'fldz',
            0x4B07AD: 'fstp dword ptr [ebp - 0x44]',
            0x4B07B5: 'mov byte ptr [ebp - 0x46], 3',
            0x4B083A: 'fdiv qword ptr [0x107a3b8]',
            0x4B0849: 'cmp dword ptr [ecx + 0x5f4], 0x2b',
        },
    )
    witnesses(
        c,
        {
            161581: 'fabs',
            179428: 'v174, v175, v176',
            179454: '414) / 5.0',
            179506: '0.0;',
            179965: '0x33u',
            183473: '0.0;',
            183816: '101',
            183844: '1656) / 5.0',
            200899: 'v5 =',
            245402: '<= 45.0',
            245404: '< 180.0',
            245406: '> 0.0',
        },
    )
    require(
        [indexed(c, 0x4A9EE0, n) for n in range(4)] == [0x4A6DC1, 0x4A7D9A, 0x4A8721, 0x4A92F1], 'short table'
    )
    instructions(
        c, {indexed(c, 0x4B0A80, i): f'mov byte ptr [ebp - 0x46], {value:#x}' for i, value in enumerate(ALT)}
    )
    require(
        [literal(c, p)[3] for p in (0x53BD54, 0x53BD6D, 0x53BD7D, 0x4A6BBE, 0x4A6C4C, 0x4AFA7E, 0x4B083A)]
        == [45, 135, 180, 2, 5, 5, 5],
        'pass angles',
    )


def cases(pairs, choices, record):
    for x in (0, 45, 135, 180):
        for a, y in product((x,) if x == 0 else (neighbor(x, -1), x, neighbor(x, 1)), (-1, 0, 1)):
            i = angle(a, y)
            record('passing-direction', compact(a), y, i, ODD[i - 1], EVEN[i - 1])
    for degree, div in product((-315, -90, 0, 45, 90, 135, 180, 225, 315), (0, 1, 5)):
        record(
            'passing-turn',
            degree,
            0.648,
            compact(single(0.648) / tau),
            div,
            compact(turn(degree * pi / 180, 0.648, div)),
        )
    for fn in (SHORT, MIDDLE):
        for kind, n, case in product((2, 3, 7), states(fn, 2), range(1, 5)):
            branches = (
                (('5…6', 5.0, False), ('>6', 6.75, False))
                if kind == 7 and n <= 0 and fn == SHORT
                else (('一般', 8.5, False), ('另表', 8.5, True))
                if kind == 7 and n <= 0
                else (('—', 5.0 if fn == SHORT else 8.5, False),)
            )
            for label, d, alt in branches:
                choice = near(fn, kind, n, case, d, alt)
                choices.add(Launch(2, kind, n, choice))
                pair = checked(pairs, fn, choice)
                require(not pair.field and pair.reset is None, hx(pair.pc))
                record('passing-near', hx(fn), kind, n, case, label, hx(pair.pc), *choice[1:], n, kind)
            if kind == 7 and case == 1:
                for distance in (5, 6, 6.01, 8, 12) if fn == SHORT else (8.5, 10):
                    choice = near(fn, kind, n, case, distance)
                    record(
                        'passing-pivot',
                        hx(fn),
                        kind,
                        n,
                        distance,
                        choice.out,
                        choice.take,
                        int(fn == SHORT or n > 0),
                        choice.divisor,
                        hx(choice.pc),
                    )


def report(c, pairs, record, check):
    verify(c)
    choices = set()
    cases(pairs, choices, record)
    document(
        'short',
        '看原方向選出手，用另一個人的距離查時間',
        [
            [
                '## `53BCA0` 分的不是最後兩人的角度',
                '',
                '`4A692A…41` 仍傳原目標 v174…176。令 h 是從傳者到原目標的水平單位方向，f 為 C+1096 朝向，`53B6D0` 正規化後算角度，Y 是 `4D3EE0` 的 `h.x×f.z − h.z×f.x`。沒有先把 f 的高度清零。角度和 Y 如下分組；恰 180° 不屬於 case 2。',
                *table('case', '角度／Y', '短 9 組', '中 9 組', '短 N≤0 呼叫', '中 N≤0 呼叫'),
                *(
                    row(
                        i,
                        label,
                        ODD[i - 1],
                        EVEN[i - 1],
                        hx(NEAR[SHORT, True][i - 1]),
                        hx(NEAR[MIDDLE, True][i - 1]),
                    )
                    for i, label in enumerate(('0…45°，含兩端', '135° 到不足 180°', '其餘 Y≤0', '其餘 Y>0'), 1)
                ),
                '',
                '限 `4CD8B0` 指定傳球類型 2/3。短指 `4A6430`，中指 `4AEA80`，N 是[區域值](passing-outcomes.md)。查 7 組的號碼：N≤0 用短 10、中 11，N=1 用短 1、中 2，6…9 都改用 '
                + csv(override(n) for n in range(6, 10))
                + '。這一表 W 都是 0。查時的同一個 `this` 是傳者；這不指定接球人實際播放哪一段。',
            ],
            [
                '## 同為 7，何時查不到 88？',
                '',
                '以下限[型 7](passing-skills.md)，假定選型後 d 不變、ℓ=4、待播非 43。T 依[分母](passing-flight.md)決定。R 表 `v44() × C+1656`，`47C9C0` 取 +1068 減 +1064 的環狀角差絕對值。`passing-turn.tsv` 用包內 0.648/2π 舉例；`Wdiv=0` 表清零，1 或 5 表取 R 或 R/5。',
                *table('分支', '查 9 組', '查 7 組', 'W', '呼叫'),
                row('短 N>0', 88, '5 或覆寫', 0, '4A6B8A'),
                row('短 N≤0', '5≤d≤6 用 2，否則 1', 10, 'R/5', '4A6D85'),
                row('中 N>0', 88, '5 或覆寫', '覆寫才 R/5', '4AFBED'),
                row('中 N≤0', '3 或另表', 11, '另表 0，否則 R/5', '4B09F7'),
                '',
                '`4A6AE1…F2` 雖先算 R/5，馬上清零。中 N≤0 的另表要求 `11B6ACC` 非零，C+1580≠6、非（`53EC60` 且 +1789 非零）、+1500≠33，四方向分別 101、98、103、105。型 7 的 5…12 距離限制不能直接套給[較遠兩支](passing-long.md)的整體動作庫。',
                '',
                '以上是[實參檢查](passing-launch.md)的子集；`passing-near.tsv` 不把類型、技能旗、K、目標狀態和候選幾何視為彼此獨立的實測樣本。',
            ],
        ],
        check,
    )
    return choices
