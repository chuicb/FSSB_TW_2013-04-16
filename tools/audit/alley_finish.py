"""7's AniEnd changes scale, not time. Check the writes to the local shot byte before the rate logic."""

from itertools import product
from typing import NamedTuple

from alley_probe import JUMPS, document
from client import instructions, require, row, single, table
from creation_ui import csv, witnesses
from jumper_draw import compare, limits
from jumper_origin import GOAL, turn, world
from jumper_route import follow
from opening_probe import string
from passing_probe import hx, indexed
from passing_ranges import neighbor
from passing_skills import draw
from pick_sample import ratio
from steal_draw import trial
from steal_probe import distance, number
from step_probe import reals
from step_spatial import fmt

TABLES = {
    'alley-scale': 'jump receiver clip AniEnd oriZ ballZ width distance scaleZ marker nominalXYZ nominalR',
    'alley-finish': 'jump C1428 R odd raw limit draw branch passed write early97 no',
    'alley-fork11': 'jump C1428 R gate68A4 area count saved beforeClamp effective preRaw first1360',
}


class Finish(NamedTuple):
    no: int
    early: bool = False
    limit: int | None = None
    passed: bool | None = None


def finish(j, p, r, sample=None):
    """After +1772 has been consumed. A sample is one (odd, raw) at 4CBF20, not the shot test."""
    require(j in JUMPS and 0 <= p <= 6 and r >= 0, 'jump, position, distance')
    far = single(r) > 4 and j not in (20, 42)
    if j in (20, 42) or far or p in (0, 2, 3, 6):
        require(sample is None, 'no style test')
        if j == 20:
            return Finish(64)
        if j == 42:
            return Finish(142)
        shot = far or p in (2, 6)
        return Finish((53 if j == 18 else 55) + shot, far)
    require(sample is not None, 'style test needed')
    h = 70 if p == 5 else 60
    ok = trial(0, h, *sample).passed
    return Finish((53 if j == 18 else 55) + ok, False, h, ok)


def path(c, j, p, r, result):
    """For the off-distance probe keep 68A4 disabled. Call 4C8F20 separately on its own terms."""
    take = set()
    if j != 20:
        take.add(0x4B5BED)
    if j in (18, 19):
        take.add(0x4B5C08)
        if single(r) > 4:
            take.add(0x4B5C8C)
            different = 0x4B5D14
        else:
            take.add(0x4B5C76)
            if p:
                take.add(0x4B5D32)
            if p == 2:
                take.add(0x4B5D62)
            if p not in (0, 2, 6):
                take.add(0x4B5D71)
                if p != 5:
                    take.add(0x4B5DA1)
                    if p != 3:
                        take.add(0x4B5E19)
            different = {0: 0x4B5D44, 2: 0x4B5D83, 6: 0x4B5D83, 5: 0x4B5DB3, 3: 0x4B5E2B}.get(p, 0x4B5E49)
            if result.passed is False:
                take.add((0x4B5DD1 if j == 18 else 0x4B5DFB) if p == 5 else (0x4B5E67 if j == 18 else 0x4B5E91))
        if j != 18:
            take.add(different)
    code = tuple(follow(c.asm(0x4B5B90), 0x4B5BA5, 0x4B5E9D, take))
    writes = [
        (pc, int(a.split(', ')[1], 0))
        for pc, o, a, _ in code
        if o == 'mov' and a.startswith('byte ptr [ebp - 1],')
    ]
    ((_, zero), (site, n)) = writes
    require(zero == 0 and n == result.no, 'one final assignment')
    draws = [pc for pc, o, a, _ in code if (o, a) == ('call', '0x4cbf20')]
    require(
        len(draws) == int(result.limit is not None) and any(pc == 0x4B5D02 for pc, *_ in code) == result.early,
        'early tests',
    )
    return hx(site), csv(map(hx, draws))


def count_adjust(base, gate, area, count):
    if gate and area == 8:
        n = min(count, 6)
        return n, single(single(base) * (1 - n * single(0.1)))
    return count, single(base)


def scales(clips, tracks):
    center = (7.5, 0, 0)
    _, yaw = turn(center, GOAL)
    for (g, j, tag), clip in clips.items():
        if g != 7:
            continue
        end = tracks['AniEnd'][clip.source, clip.index].sample
        at = tracks['Alleyoop'][clip.source, clip.index].sample
        width, z = ratio(3, end.origin.xyz[2], end.ball.xyz[2]) if j != 42 else (None, None)
        point = world(center, yaw, (1, 1, z or 1), at.origin.xyz)
        yield j, tag, clip, end, width, z, at, point, distance(point, GOAL)


def verify(c):
    for j in JUMPS[:3]:
        require(indexed(c, 0x4D538C, j - 3, 0x4D5398) == 0x4D4917, '7 scaling branch')
    for p, s in [(0x4D4917, 'AniEnd'), (0x4D4968, 'ORIGIN'), (0x4D49DF, 'AniEnd'), (0x4D4A30, 'BALL')]:
        require(string(c, p) == s, hx(p))
    instructions(
        c,
        {
            0x4D48B5: 'cmp dword ptr [ebp - 0x1b4], 7',
            0x4D48ED: 'sub edx, 3',
            0x4D48F6: 'cmp dword ptr [ebp - 0x1b8], 0x11',
            0x4D4909: 'movzx ecx, byte ptr [eax + 0x4d5398]',
            0x4D4910: 'jmp dword ptr [ecx*4 + 0x4d538c]',
            0x4D49BD: 'call 0xb3b080',
            0x4D4A85: 'call 0xb3b080',
            0x4D4AAD: 'call 0x53b480',
            0x4D4AB2: 'fstp dword ptr [ebp - 0x1c]',
            0x4D4ACA: 'call 0xfe0e92',
            0x4D4AF9: 'call 0xfe0e92',
            0x4D4B13: 'fld1',
            0x4D4B18: 'fld1',
            0x4D4B1D: 'fld dword ptr [ebp - 0x148]',
            0x4D4B23: 'fadd dword ptr [ebp - 0x140]',
            0x4D4B29: 'fdivr dword ptr [ebp - 0x1c]',
            0x4D4B2C: 'fstp dword ptr [ebp - 0x74]',
            0x4B5BA5: 'cmp dword ptr [eax + 0x6ec], 0',
            0x4B5BAC: 'je 0x4b71ce',
            0x4B5BB8: 'mov dword ptr [ecx + 0x6ec], 0',
            0x4B5BC2: 'mov dword ptr [ebp - 8], 0xb',
            0x4B5BC9: 'mov byte ptr [ebp - 1], 0',
            0x4B5BD3: 'mov dword ptr [edx + 0x5c8], 0x28',
            0x4B5BEA: 'cmp ecx, 0x14',
            0x4B5BEF: 'mov byte ptr [ebp - 1], 0x40',
            0x4B5C05: 'cmp eax, 0x2a',
            0x4B5C0A: 'mov byte ptr [ebp - 1], 0x8e',
            0x4B5C60: 'call 0x53a560',
            0x4B5C65: 'fstp dword ptr [ebp - 0x18]',
            0x4B5C68: 'fld dword ptr [ebp - 0x18]',
            0x4B5C6B: 'fcomp qword ptr [0x107ab58]',
            0x4B5C73: 'test ah, 0x41',
            0x4B5C76: 'jne 0x4b5d25',
            0x4B5C7C: 'fld dword ptr [0x107a640]',
            0x4B5C85: 'cmp dword ptr [0x11b68a4], 0',
            0x4B5C94: 'cmp dword ptr [ecx + 0x62c], 8',
            0x4B5CA3: 'cmp dword ptr [edx + 0x77c], 6',
            0x4B5CB2: 'mov dword ptr [eax + 0x77c], 6',
            0x4B5CC2: 'fild dword ptr [ecx + 0x77c]',
            0x4B5CC8: 'fmul qword ptr [0x107dda8]',
            0x4B5CCE: 'fld1',
            0x4B5CD0: 'fsubrp st(1)',
            0x4B5CD2: 'fmul dword ptr [ebp - 0x1c]',
            0x4B5CD5: 'fstp dword ptr [ebp - 0x1c]',
            0x4B5CE5: 'call 0x4c8f20',
            0x4B5CFC: 'mov eax, dword ptr [edx + 0x184]',
            0x4B5D02: 'call eax',
            0x4B5D11: 'cmp edx, 0x12',
            0x4B5D2B: 'cmp dword ptr [eax + 0x594], 0',
            0x4B5D41: 'cmp edx, 0x12',
            0x4B5D5B: 'cmp dword ptr [eax + 0x594], 2',
            0x4B5D6A: 'cmp dword ptr [ecx + 0x594], 6',
            0x4B5D80: 'cmp eax, 0x12',
            0x4B5D9A: 'cmp dword ptr [ecx + 0x594], 5',
            0x4B5DB0: 'cmp eax, 0x12',
            0x4B5DB5: 'push 1',
            0x4B5DB8: 'fld dword ptr [0x107e69c]',
            0x4B5DC7: 'call 0x4cbf20',
            0x4B5DCF: 'test ecx, ecx',
            0x4B5DDF: 'push 1',
            0x4B5DE2: 'fld dword ptr [0x107e69c]',
            0x4B5DF1: 'call 0x4cbf20',
            0x4B5DF9: 'test edx, edx',
            0x4B5E12: 'cmp dword ptr [eax + 0x594], 3',
            0x4B5E28: 'cmp edx, 0x12',
            0x4B5E46: 'cmp ecx, 0x12',
            0x4B5E4B: 'push 1',
            0x4B5E4E: 'fld dword ptr [0x107e4a4]',
            0x4B5E5D: 'call 0x4cbf20',
            0x4B5E65: 'test edx, edx',
            0x4B5E75: 'push 1',
            0x4B5E78: 'fld dword ptr [0x107e4a4]',
            0x4B5E87: 'call 0x4cbf20',
            0x4B5E8F: 'test eax, eax',
        },
    )
    reals(
        c,
        {
            0x4B5C6B: 4,
            0x4B5C7C: 5,
            0x4B5CC8: single(0.1),
            0x4B5DB8: 70,
            0x4B5DE2: 70,
            0x4B5E4E: 60,
            0x4B5E78: 60,
        },
    )
    witnesses(
        c,
        {
            201305: 'AniEnd',
            201316: 'AniEnd',
            201327: '53B480',
            201333: 'v96',
            186714: '64',
            186718: '0x8E',
            186744: '18',
            186757: '4CBF20',
            186801: '4CBF20',
            186845: '4C8F20',
            186846: '388',
        },
    )


def report(c, clips, tracks, record, check):
    verify(c)
    rows = []
    for j, g, q, e, w, z, a, p, r in scales(clips, tracks):
        record(
            'alley-scale',
            j,
            g,
            q.key,
            e.key,
            number(e.origin.xyz[2]),
            number(e.ball.xyz[2]),
            number(w),
            3,
            number(z),
            a.key,
            fmt(p),
            number(r),
        )
        rows.append(row(j, g, e.key, number(w) or '—', number(z) or '—', a.key, number(r)))
    examples = []
    for j, p, r in product(JUMPS, range(7), (3, 4, neighbor(4, 1))):
        vary = j in (18, 19) and r <= 4 and p in (1, 4, 5)
        tests = product((0, 1), (0, 19660, 19661, 22936, 22937, 32767)) if vary else (None,)
        for test in tests:
            f = finish(j, p, r, test)
            write, site = path(c, j, p, r, f)
            odd, raw = test or (None, None)
            record(
                'alley-finish',
                j,
                p,
                format(r, '.9g'),
                odd,
                raw,
                f.limit,
                number(draw(raw)) if test else '',
                site,
                None if test is None else int(f.passed),
                write,
                int(f.early),
                f.no,
            )
            if j == 19 and (r == 4 and test in (None, (0, 19661), (0, 32767)) or r > 4 and p == 0):
                examples.append(
                    row(
                        p,
                        format(r, '.9g'),
                        site or '—',
                        raw if test else '—',
                        f.limit or '—',
                        write,
                        f.no,
                        int(f.early),
                    )
                )
    for j, enabled, area, n, raw in product((18, 19), (0, 1), (6, 8), (0, 1, 6, 7), (0, 1620, 32767)):
        k, h = count_adjust(5, enabled, area, n)
        threshold = limits(h).effective
        record(
            'alley-fork11',
            j,
            0,
            4.5,
            enabled,
            area,
            n,
            k,
            number(h),
            number(threshold),
            raw,
            10000 if compare(threshold, False, raw) else 0,
        )
    document(
        'finish',
        '接者在 20，不是用位置 5 的 70',
        [
            [
                '## AniEnd 是縮放鍵',
                '',
                '組 7 的 `18…20`，N≠6 時[起播](alley-link.md)先 `4D4860 → 4D4917`，對 **AniEnd** 而非 `Alleyoop` 查 ORIGIN、BALL 的 Z。`4D4AB2` 實存 `53B480` 的水平距 R，不取 C L201328 看似傳入的 a2。交 v20 `(1,1,f(R/(|Oz|+|Bz|)))`。42 不走此支。',
                '',
                '下表只作靜態對讀：起點 (7.5,0,0)，方向按[世界轉換](jumper-origin.md)，R=3，42 給單位縮放。用 `Alleyoop` 最近鍵 ORIGIN 算「投影 R」，不是通知當下 C 的實位，不拿它倒灌傳者的量距。',
                *table('7 號', '表', 'AniEnd', '分母', '縮放 Z', 'Alleyoop', '投影 R'),
                *rows,
            ],
            [
                '## 先選組 11 的號，不是先決定進球',
                '',
                '已在[前一步置旗](alley-window.md)。`4B5B90` 看此刻 +1509，20 直接交 **64**，42 直接 **142**。這兩個都不進以下量距與選款。18、19 才 `4B5C60` 重新取 C 與參考點的 XZ 距 R。表取 19，給偶數時間分支，**不規定每抽奇偶相同**。',
                *table('C1428', 'R', '4CBF20', 'raw', '比較值', '存號', '11 號', '先 v97'),
                *examples,
                '',
                '* R≤4，0/3 固定 55，2/6 固定 56。5 問 `4CBF20(70,1)`，其餘問 60；**通過**才用 56。18 用 53/54 代 55/56。`alley-finish` 每列循 PE 驗到 `4B5E9D`，抽值另分奇偶。',
                '* R>4，先給 5，若 68A4 非零且區 8，C+1916 大於 6 就寫 6，乘 `1−n×.1f`。`4B5CE5 → 4C8F20` 和 v97 **先寫一次**，再取 56（18 為 54）。`alley-fork11` 只列這一次，6AF4 關，偶比較，B+1376=10000。不是 [4B7139 再寫後](alley-rate.md)的值。',
            ],
        ],
        check,
    )
