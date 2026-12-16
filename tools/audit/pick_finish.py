"""4E2890 distinguishes a second successful lookup from both no candidate and no local access."""

from itertools import product
from math import isfinite
from typing import NamedTuple

from client import instructions, require, row, single, table
from creation_ui import witnesses
from opening_probe import compact, direct, string
from passing_inputs import extras
from passing_probe import CHAR, hx, slots
from passing_ranges import config, neighbor, route
from pick_probe import document
from step_apply import apply
from step_probe import reals

TABLES = {
    'pick-end-sites': 'target caller callVA',
    'pick-finish': 'no flag phase v83 target access S19 dXZ branch group newNo callVA passKind clear1524 test10 clearFlagVA clear1880VA',
    'pick-resume': 'no flag role phase K v83 kind flag6AA8 requestNo requested actualGroup actualNo test10 origin',
    'pick-range': 'length cutoff delta dXZ site target ordinaryK2',
}
NEAR = 0x4A5130
MID = 0x4A5AB0


class End(NamedTuple):
    branch: str
    group: int | None
    no: int | None
    call: int | None
    kind: int | None = None
    reset: bool = False
    check: bool = False
    flag: int = 0x4E2E57
    timer: int = 0x4E2E69


def branch(d, length=4):
    d, length = single(d), single(length)
    require(0 <= d and isfinite(d) and length > 0 and isfinite(length), 'quick pass distance')
    if d < 12 and d > length + length:
        return 0x4E2B20, MID
    if 12 <= d < 18:
        return 0x4E2B55, MID
    return 0x4E2B6A, NEAR


def finish(no, flag, phase, moving, run_no, *, found=False, access=False, s19=False, d=None, length=4):
    """At group 23. `moving` is a v83 result, not a prediction from a held key alone."""
    if no == 9 and flag:
        if not found:
            return End(
                '查空',
                2 if moving else 1,
                run_no if moving else 6,
                0x4E29C6 if moving else 0x4E29EF,
                flag=0x4E29F7,
                timer=0x4E2A09,
            )
        if not access:
            return End('不可操作', None, None, None)
        require(d is not None, 'target distance')
        return End('傳球', None, None, branch(d, length)[0], 18 if s19 else 17, True)
    if phase == 5:
        return End('階段5', 1, 6 if flag else 19, 0x4E2BCD if flag else 0x4E2BF6, check=True)
    if moving:
        return End('方向', 2, run_no if flag else 25, 0x4E2CAD if flag else 0x4E2D64, check=True)
    return End('無方向', 1, 6 if flag else 19, 0x4E2CD6 if flag else 0x4E2D8D, check=True)


def resume(end, no, role, k, phase):
    """No other mutation. Model the argument to v108 and only the entry guards checked in step_apply."""
    group, n = end.group, end.no
    require(group in (1, 2), 'movement proposal')
    if group == 2:
        _, _, next_group, actual = apply(23, no, role, k, phase, group, n)
        require(next_group is not None, '23 immediate branch')
    else:
        next_group, actual = group, n
    return next_group, actual, bool(end.check and actual == 10)


def verify(c, record):
    slots(c, CHAR, {35: 0x47C800, 79: 0x4D8360, 83: 0x4D44F0, 99: 0x49B900, 108: 0x4DB330})
    direct(c, 'pick-end-sites', {NEAR: (0x4E2B6A,), MID: (0x4E2B20, 0x4E2B55)}, record)
    instructions(
        c,
        {
            0x4E28C4: 'movzx ecx, byte ptr [eax + 0x5e5]',
            0x4E28CB: 'cmp ecx, 9',
            0x4E28CE: 'jne 0x4e2b84',
            0x4E28DA: 'cmp dword ptr [edx + 0x6e4], 0',
            0x4E28E1: 'je 0x4e2b84',
            0x4E2918: 'call 0x53d1a0',
            0x4E2920: 'cmp dword ptr [ebp - 0x14], 0',
            0x4E2924: 'jne 0x4e2a14',
            0x4E2943: 'mov edx, dword ptr [eax + 0x14c]',
            0x4E2949: 'call edx',
            0x4E2950: 'je 0x4e29ca',
            0x4E296C: 'mov eax, dword ptr [edx + 0x13c]',
            0x4E2972: 'call eax',
            0x4E2974: 'push 3',
            0x4E297C: 'call 0x541dc0',
            0x4E2985: 'push 2',
            0x4E29C0: 'mov eax, dword ptr [edx + 0x1b0]',
            0x4E29C6: 'call eax',
            0x4E29CA: 'push 6',
            0x4E29CC: 'push 1',
            0x4E29D4: 'call 0x52cf00',
            0x4E29D9: 'push 1',
            0x4E29E9: 'mov eax, dword ptr [edx + 0x18c]',
            0x4E29EF: 'call eax',
            0x4E29F7: 'mov dword ptr [ecx + 0x6e4], 0',
            0x4E2A07: 'fldz',
            0x4E2A09: 'fstp dword ptr [edx + 0x758]',
            0x4E2A0F: 'jmp 0x4e2e6f',
            0x4E2A1E: 'call 0x5813c0',
            0x4E2A28: 'je 0x4e2b7f',
            0x4E2A35: 'mov dword ptr [ebp - 0x3c], 0x11',
            0x4E2A42: 'mov eax, dword ptr [edx + 0x4e8]',
            0x4E2A48: 'movzx ecx, byte ptr [eax + 0x2b3]',
            0x4E2A51: 'je 0x4e2a5a',
            0x4E2A53: 'mov dword ptr [ebp - 0x3c], 0x12',
            0x4E2A6E: 'mov eax, dword ptr [edx + 0x8c]',
            0x4E2A74: 'call eax',
            0x4E2ACF: 'call 0x53a510',
            0x53A524: 'call 0x477f30',
            0x53A529: 'fldz',
            0x53A52B: 'fstp dword ptr [ebp - 8]',
            0x53A531: 'call 0x487d10',
            0x53A539: 'fstp dword ptr [edx]',
            0x53A53E: 'call 0x487d60',
            0x4E2AE5: 'fld dword ptr [ebp - 0x2c]',
            0x4E2AE8: 'fcomp qword ptr [0x107e660]',
            0x4E2AF0: 'test ah, 5',
            0x4E2AF3: 'jp 0x4e2b27',
            0x4E2AFB: 'mov edx, dword ptr [ecx + 0x5d4]',
            0x4E2B01: 'fld dword ptr [edx + 0x1c]',
            0x4E2B04: 'fadd st(0), st(0)',
            0x4E2B06: 'fld dword ptr [ebp - 0x2c]',
            0x4E2B09: 'fcompp',
            0x4E2B0D: 'test ah, 0x41',
            0x4E2B10: 'jne 0x4e2b27',
            0x4E2B12: 'mov eax, dword ptr [ebp - 0x3c]',
            0x4E2B20: 'call 0x4a5ab0',
            0x4E2B25: 'jmp 0x4e2b6f',
            0x4E2B27: 'fld dword ptr [ebp - 0x2c]',
            0x4E2B2A: 'fcomp qword ptr [0x107e660]',
            0x4E2B32: 'test ah, 1',
            0x4E2B35: 'jne 0x4e2b5c',
            0x4E2B37: 'fld dword ptr [ebp - 0x2c]',
            0x4E2B3A: 'fcomp qword ptr [0x107e658]',
            0x4E2B42: 'test ah, 5',
            0x4E2B45: 'jp 0x4e2b5c',
            0x4E2B47: 'mov edx, dword ptr [ebp - 0x3c]',
            0x4E2B55: 'call 0x4a5ab0',
            0x4E2B5A: 'jmp 0x4e2b6f',
            0x4E2B5C: 'mov ecx, dword ptr [ebp - 0x3c]',
            0x4E2B6A: 'call 0x4a5130',
            0x4E2B75: 'mov dword ptr [eax + 0x5f4], 0',
            0x4E2B7F: 'jmp 0x4e2e51',
        },
    )
    instructions(
        c,
        {
            0x4E2B90: 'cmp dword ptr [edx + 0x80], 5',
            0x4E2B97: 'jne 0x4e2bfd',
            0x4E2B9F: 'cmp dword ptr [eax + 0x6e4], 0',
            0x4E2BA6: 'je 0x4e2bd1',
            0x4E2BA8: 'push 6',
            0x4E2BAA: 'push 1',
            0x4E2BB2: 'call 0x52cf00',
            0x4E2BB7: 'push 1',
            0x4E2BC7: 'mov eax, dword ptr [edx + 0x18c]',
            0x4E2BCD: 'call eax',
            0x4E2BD1: 'push 0x13',
            0x4E2BD3: 'push 1',
            0x4E2BDB: 'call 0x52cf00',
            0x4E2BE0: 'push 1',
            0x4E2BF0: 'mov eax, dword ptr [edx + 0x18c]',
            0x4E2BF6: 'call eax',
            0x4E2BF8: 'jmp 0x4e2d8f',
            0x4E2C0A: 'cmp dword ptr [ecx + 0x6e4], 0',
            0x4E2C11: 'je 0x4e2cdd',
            0x4E2C29: 'mov eax, dword ptr [edx + 0x14c]',
            0x4E2C2F: 'call eax',
            0x4E2C36: 'je 0x4e2cb1',
            0x4E2C52: 'mov edx, dword ptr [eax + 0x13c]',
            0x4E2C58: 'call edx',
            0x4E2C5A: 'push 3',
            0x4E2C62: 'call 0x541dc0',
            0x4E2C6B: 'push 2',
            0x4E2CA7: 'mov eax, dword ptr [edx + 0x1b0]',
            0x4E2CAD: 'call eax',
            0x4E2CAF: 'jmp 0x4e2cd8',
            0x4E2CB1: 'push 6',
            0x4E2CB3: 'push 1',
            0x4E2CBB: 'call 0x52cf00',
            0x4E2CC0: 'push 1',
            0x4E2CD0: 'mov eax, dword ptr [edx + 0x18c]',
            0x4E2CD6: 'call eax',
            0x4E2CD8: 'jmp 0x4e2d8f',
            0x4E2CEF: 'mov edx, dword ptr [eax + 0x14c]',
            0x4E2CF5: 'call edx',
            0x4E2CFC: 'je 0x4e2d68',
            0x4E2D18: 'mov eax, dword ptr [edx + 0x13c]',
            0x4E2D1E: 'call eax',
            0x4E2D20: 'push 0x19',
            0x4E2D22: 'push 2',
            0x4E2D5E: 'mov eax, dword ptr [edx + 0x1b0]',
            0x4E2D64: 'call eax',
            0x4E2D66: 'jmp 0x4e2d8f',
            0x4E2D68: 'push 0x13',
            0x4E2D6A: 'push 1',
            0x4E2D72: 'call 0x52cf00',
            0x4E2D77: 'push 1',
            0x4E2D87: 'mov eax, dword ptr [edx + 0x18c]',
            0x4E2D8D: 'call eax',
            0x4E2D95: 'movzx edx, byte ptr [ecx + 0x5e5]',
            0x4E2D9C: 'cmp edx, 0xa',
            0x4E2D9F: 'jne 0x4e2e51',
            0x4E2DA5: 'push 0x107e5bc',
            0x4E2DDD: 'call 0xb3b300',
            0x4E2DFE: 'fstp dword ptr [eax + 0x42c]',
            0x4E2E0D: 'fstp dword ptr [edx + 0x428]',
            0x4E2E30: 'call 0xb3bac0',
            0x4E2E3B: 'add edx, 0x448',
            0x4E2E4E: 'mov dword ptr [edx + 8], eax',
            0x4E2E57: 'mov dword ptr [ecx + 0x6e4], 0',
            0x4E2E67: 'fldz',
            0x4E2E69: 'fstp dword ptr [edx + 0x758]',
            0x541DC7: 'cmp dword ptr [ebp + 8], 2',
            0x541DCB: 'jne 0x541dda',
            0x541DDD: 'mov al, byte ptr [ecx + 0x81f]',
        },
    )
    reals(c, {0x4E2AE8: 12, 0x4E2B2A: 12, 0x4E2B3A: 18})
    require(string(c, 0x4E2DA5) == 'ORIGIN', 'angle after change')
    witnesses(
        c,
        {
            207162: '!= 9',
            207164: '128',
            207167: '1, 6',
            207169: '1, 19',
            207177: '332',
            207180: '541DC0',
            207208: '25)',
            207212: '1, 19',
            207216: '1509',
            207220: 'B3B300',
            207224: 'B3BAC0',
            207233: '53D1A0',
            207236: '5813C0',
            207240: '17',
            207241: '691',
            207242: '18',
            207243: '140',
            207247: '53A510',
            207251: '373',
            207252: '>= 12.0',
            207254: '4A5AB0',
            207258: '4A5130',
            207261: '381',
            207264: '441',
            207265: '470',
            207272: '541DC0',
            207285: '1, 6',
            207288: '441',
            207289: '470',
            248277: '2079',
        },
    )


def report(c, sc, record, check):
    verify(c, record)
    length = next(v for name, _, _, _, _, _, v in config(c, sc) if name == 'pass/pass_length')
    require(length == 4, 'length')
    for n, x, phase, moving in product((1, 4, 5, 6, 9, 10), (0, 1), (1, 5), range(2)):
        trials = [(0, None, None, None)]
        if n == 9 and x:
            trials += [(1, 0, None, None), *((1, 1, s, d) for s, d in product(range(2), (6.75, 12, 18)))]
        for found, a, s, d in trials:
            end = finish(n, x, phase, moving, 16, found=found, access=a, s19=s, d=d, length=length)
            record(
                'pick-finish',
                n,
                x,
                phase,
                moving,
                found if n == 9 and x else None,
                a,
                s,
                d,
                end.branch,
                end.group,
                end.no,
                hx(end.call),
                end.kind,
                int(end.reset),
                int(end.check),
                hx(end.flag),
                hx(end.timer),
            )
    for (n, x), phase, k, moving, p, armed in product(
        ((4, 1), (4, 0), (10, 0), (9, 1)), (1, 2, 5), (1, 2), range(2), range(7), range(2)
    ):
        role = 1 if x else 3
        end = finish(n, x, phase, moving, extras(p, armed)[3])
        g, next_no, angle = resume(end, n, role, k, phase)
        record(
            'pick-resume',
            n,
            x,
            role,
            phase,
            k,
            moving,
            p,
            armed,
            end.no,
            end.group,
            g,
            next_no,
            int(end.check),
            int(angle),
        )
    rows = table('條件', 'L+128', '+1764', '方向', '給下一站', '呼叫', '再驗 10')
    for n, x, p, m, found, a in (
        (4, 1, 1, 0, 0, 0),
        (4, 1, 1, 1, 0, 0),
        (4, 1, 5, 1, 0, 0),
        (4, 0, 1, 0, 0, 0),
        (10, 0, 1, 1, 0, 0),
        (10, 0, 5, 1, 0, 0),
        (9, 1, 5, 1, 0, 0),
        (9, 1, 1, 1, 1, 0),
        (9, 1, 1, 1, 1, 1),
    ):
        t = finish(n, x, p, m, 16, found=found, access=a, d=6.75)
        rows.append(
            row(
                f'{n} {t.branch}',
                p,
                x,
                m if t.branch in ('方向', '無方向', '查空') else '—',
                f'{t.group}:{t.no}' if t.group else ('型 17' if t.kind else '—'),
                hx(t.call) or '—',
                int(t.check),
            )
        )
    forks = table('分界', '相鄰', 'd', '呼叫點', '分支', '普通 K=2')
    for cutoff in (length * 2, 12, 18):
        for delta in (-1, 0, 1):
            d = neighbor(cutoff, delta)
            site, fn = branch(d, length)
            ordinary = route(2, 50, d, length)
            record('pick-range', length, int(cutoff), delta, compact(d), hx(site), hx(fn), hx(ordinary))
            forks.append(row(int(cutoff), delta, compact(d), hx(site), hx(fn), hx(ordinary)))
    document(
        'finish',
        '組 23 的片尾：還有沒有接球人，和能不能操作不同',
        [
            [
                '## 4E2890 先把成功的 9 分出去',
                '',
                '在 [C.v25 的片尾](pick-events.md)看進入時的當前號與 +1764。下表有限情況用 `541DC0(3)` 取 **C+2079**，例設為 16。方向是 [v83](passing-finish.md) 的回傳，不是只看鍵盤。「給下一站」列呼叫參數，不保證最後仍是該號。',
                *rows,
                '',
                '* 非 9 或旗零：階段 5 不問方向。否則有方向從 v79 取角、v108 提案；無方向 `52CF00` 後 v99(1)。**用旗而非角色欄決定 6 或 19、跑步樣式或 25**。',
                '* `4E2D95` 確實驗 10，但這時已呼過上述動作。若**當時**仍是 10，才 `B3B300(ORIGIN)` 更新 +1064、備份 +1068、`B3BAC0` 寫 +1096。`pick-resume` 套[前篇的 v108 門](step-apply.md)，給 7 種位置與兩套樣式，只看這段，不把進來的 `23:10` 當作命中。',
                '* 9 且旗非零：[再查人](pick-targets.md)為空，即使階段 5 也先問方向，給持球跑或 `1:6`，清 +1764、+1880 早退。**找到但 5813C0 不過**反而不走移動路。過才查 [S19](passing-skills.md) 決定型 18 或 17，呼傳球支、清 +1524。所有這些路和上面普通路最後都清 +1764、+1880，未由此推論球權。',
            ],
            [
                '## d 是 XZ，這裡的兩倍也不是取球半徑',
                '',
                '用對方 C.v35 和自己 C+1212，`4E2ACF → 53A510` 先清差的 Y，再取長度 d。`4E2AFB` 取 **C+1492 指向的資料 +28**，即[pass_length](passing-ranges.md) ℓ=4。右末欄只為對比一般傳球。',
                *forks,
                '',
                '`d < 12 且 d > 2ℓ` 或 `12 ≤ d < 18` 都給 `4A5AB0`；其餘給 `4A5130`。特別是 **12 算前者，18 算後者**。這兩處不是普通傳球的四個函式；下一步看[傳球號和時間](pick-pass.md)。',
            ],
        ],
        check,
    )
