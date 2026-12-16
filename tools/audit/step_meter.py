"""The K=1 speed multiplier is a return value on selected ticks, not a latch or the Space flag."""

from itertools import product
from typing import NamedTuple

from client import instructions, require, row, single, table
from creation_ui import witnesses
from opening_probe import compact
from passing_inputs import extras
from passing_ranges import neighbor
from step_probe import document, reals
from step_start import hand

TABLES = {
    'step-meter': 'position role K dash dt tick elapsed2212 meter2208 sample m flag2217',
    'step-cap': 'position role factor limit delta raw m flag2217',
    'step-promote': 'position flag role no local held group K old2217 call target side',
}


class Meter(NamedTuple):
    elapsed: float = 0.0
    amount: float = 0.0
    sample: bool = False
    multiplier: float = 1.0
    raised: bool = False


def profile(position, role):
    if position == 0:
        return 0.62, 1.5
    return {1: (0.25, single(1.3)), 2: (0.38, single(1.3))}.get(role, (0.5, single(1.4)))


def limit(raw, cap):
    v = single(raw)
    return (1.0 if v < 0 else min(v, cap)), v > cap


def update(previous, k, position, role, dash, dt):
    """Assume +2217 was clear on entry (v62 consumes it later). dt is not carried past a sample."""
    elapsed, amount = previous[:2]
    if k != 1:
        return Meter(elapsed, amount)
    elapsed = single(elapsed + single(dt))
    step = single(0.1)
    if elapsed < step:
        return Meter(elapsed, amount)
    if not dash:
        amount = single(amount + step)
    factor, cap = profile(position, role)
    return Meter(0.0, amount, True, *limit(1 + amount * factor, cap))


def promote(group, no, k, local, held, position, role, fields, flag=True):
    """4A24D0, assuming +2217 was sampled at 485A01 and the role does not change."""
    if group != 2 or not flag or k != 1 or not local or no in (*fields[4:], 38, 39) or not held:
        return None, None
    side = hand(2, no, fields)
    return (fields[4 + int(side == 2)] if role == 1 else 39 if position else 38), side


def verify(c):
    instructions(
        c,
        {
            0x547C2A: 'fld1',
            0x547C53: 'mov edx, dword ptr [ecx + 0x1298]',
            0x547C5C: 'cmp dword ptr [ebp - 0x10], 1',
            0x547C65: 'jmp 0x547e65',
            0x547C6D: 'fld dword ptr [eax + 0x8a4]',
            0x547C73: 'fadd dword ptr [ebp + 8]',
            0x547C79: 'fstp dword ptr [ecx + 0x8a4]',
            0x547C88: 'fcomp qword ptr [0x107dda8]',
            0x547C90: 'test ah, 1',
            0x547C93: 'jne 0x547e62',
            0x547CA8: 'call 0x541df0',
            0x547CB2: 'je 0x547d05',
            0x547CC3: 'call 0x541df0',
            0x547CCD: 'je 0x547d05',
            0x547CD9: 'cmp edx, 0x26',
            0x547CDC: 'je 0x547d05',
            0x547CE8: 'cmp ecx, 0x27',
            0x547CEB: 'je 0x547d05',
            0x547CF0: 'fld dword ptr [edx + 0x8a0]',
            0x547CF6: 'fadd qword ptr [0x107dda8]',
            0x547CFF: 'fstp dword ptr [eax + 0x8a0]',
            0x547D0A: 'fstp dword ptr [ecx + 0x8a4]',
            0x547D13: 'cmp dword ptr [edx + 0x594], 0',
            0x547D25: 'fmul qword ptr [0x107f7a8]',
            0x547D2F: 'fstp dword ptr [ebp - 8]',
            0x547D35: 'fcomp qword ptr [0x107e428]',
            0x547D40: 'jne 0x547d5e',
            0x547D57: 'mov byte ptr [ecx + 0x8a9], 1',
            0x547D66: 'cmp dword ptr [edx + 0x5a4], 1',
            0x547D78: 'fmul qword ptr [0x107ea68]',
            0x547D82: 'fstp dword ptr [ebp - 8]',
            0x547D88: 'fcomp qword ptr [0x107e858]',
            0x547D90: 'test ah, 0x41',
            0x547D93: 'jne 0x547db1',
            0x547DAA: 'mov byte ptr [ecx + 0x8a9], 1',
            0x547DB9: 'cmp dword ptr [edx + 0x5a4], 2',
            0x547DCB: 'fmul qword ptr [0x107eba8]',
            0x547DD5: 'fstp dword ptr [ebp - 8]',
            0x547DDB: 'fcomp qword ptr [0x107e858]',
            0x547DE6: 'jne 0x547e04',
            0x547DFD: 'mov byte ptr [ecx + 0x8a9], 1',
            0x547E0F: 'fmul qword ptr [0x107ab40]',
            0x547E19: 'fstp dword ptr [ebp - 8]',
            0x547E1F: 'fcomp qword ptr [0x107e8b0]',
            0x547E27: 'test ah, 0x41',
            0x547E2A: 'jne 0x547e48',
            0x547E41: 'mov byte ptr [eax + 0x8a9], 1',
            0x547E4B: 'fcomp qword ptr [0x111e340]',
            0x547E56: 'jp 0x547e62',
            0x547E62: 'fld dword ptr [ebp - 8]',
        },
    )
    instructions(
        c,
        {
            0x4859F2: 'cmp dword ptr [edx + 0x5dc], 2',
            0x485A01: 'movzx ecx, byte ptr [eax + 0x8a9]',
            0x485A12: 'mov byte ptr [edx + 0x8a9], 0',
            0x485A1F: 'call 0x4a24d0',
            0x485A2E: 'fstp dword ptr [eax + 0x8a4]',
            0x485A3C: 'fstp dword ptr [ecx + 0x8a0]',
            0x485A48: 'mov byte ptr [edx + 0x8a9], 0',
            0x4A24F9: 'mov edx, dword ptr [ecx + 0x1298]',
            0x4A2502: 'cmp dword ptr [ebp - 0x24], 1',
            0x4A2532: 'call 0x5813c0',
            0x4A2559: 'call 0x541df0',
            0x4A2574: 'call 0x541df0',
            0x4A258A: 'cmp edx, 0x26',
            0x4A2599: 'cmp ecx, 0x27',
            0x4A25AF: 'mov eax, dword ptr [edx + 0x14c]',
            0x4A25B5: 'call eax',
            0x4A25D6: 'mov edx, dword ptr [eax + 0x13c]',
            0x4A25DC: 'call edx',
            0x4A25E1: 'call 0x4d6190',
            0x4A25E9: 'mov dword ptr [ecx + 0x634], eax',
            0x4A25F6: 'cmp dword ptr [edx + 0x5a4], 1',
            0x4A2602: 'cmp dword ptr [eax + 0x634], 2',
            0x4A2610: 'call 0x541df0',
            0x4A261F: 'call 0x541df0',
            0x4A262C: 'cmp dword ptr [ecx + 0x594], 0',
            0x4A2635: 'mov byte ptr [ebp - 0x19], 0x26',
            0x4A263B: 'mov byte ptr [ebp - 0x19], 0x27',
            0x4A2644: 'push 2',
            0x4A2649: 'call 0x52cf00',
            0x4A2686: 'mov eax, dword ptr [edx + 0x1b0]',
            0x4A268C: 'call eax',
        },
    )
    reals(
        c,
        {
            0x547C88: single(0.1),
            0x547CF6: single(0.1),
            0x547D25: 0.62,
            0x547D35: 1.5,
            0x547D78: 0.25,
            0x547D88: single(1.3),
            0x547DCB: 0.38,
            0x547DDB: single(1.3),
            0x547E0F: 0.5,
            0x547E1F: single(1.4),
            0x547E4B: 0,
        },
    )
    witnesses(
        c,
        {
            251478: '1.0',
            251482: '2212',
            251492: '2208',
            251501: '1.29',
            251522: '2217',
            251538: 'v6',
            165913: '4A24D0',
            177195: '4D6190',
            177210: '432',
            177223: '52CF00',
        },
    )


def report(c, record, check):
    verify(c)
    first = []
    rows = []
    for pos, role in ((0, 1), (4, 1), (4, 2), (4, 3)):
        factor, cap = profile(pos, role)
        for delta in (-1, 0, 1):
            x = neighbor(cap, delta)
            m, raised = limit(x, cap)
            record('step-cap', pos, role, factor, compact(cap), delta, compact(x), compact(m), int(raised))
        for k, dash, dt in product((1, 2), (0, 1), (0.0625, 0.1, 0.125, 0.25)):
            v = Meter()
            trigger = None
            for i in range(1, 29):
                v = update(v, k, pos, role, dash, dt)
                if v.raised and trigger is None:
                    trigger = i
                record(
                    'step-meter',
                    pos,
                    role,
                    k,
                    dash,
                    compact(dt),
                    i,
                    compact(v.elapsed),
                    compact(v.amount),
                    int(v.sample),
                    compact(v.multiplier),
                    int(v.raised),
                )
                if (
                    pos == 4
                    and role == 1
                    and k == 1
                    and not dash
                    and dt == 0.0625
                    and (i <= 4 or 23 <= i <= 26)
                ):
                    rows.append(
                        row(i, compact(v.elapsed), compact(v.amount), compact(v.multiplier), int(v.raised))
                    )
            if k == 1 and not dash:
                require(trigger, 'first cap')
                if dt in (0.0625, 0.125):
                    first.append(row(pos, role, factor, compact(cap), dt, trigger))
    for pos, flag, role, local, held in product(range(7), range(2), (1, 2), (0, 1), (0, 1)):
        fields = extras(pos, flag)
        for n in (*fields[2:], 25, 38, 39):
            for g, k, f in ((2, 1, 1), (2, 1, 0), (2, 2, 1), (4, 1, 1)):
                target, side = promote(g, n, k, local, held, pos, role, fields, f)
                record(
                    'step-promote', pos, flag, role, n, local, held, g, k, f, int(g == 2 and f), target, side
                )
    document(
        'meter',
        'K=1 的加速不是每一輪都沿用前值',
        [
            [
                '## +2208 保留，回傳值 m 不保留',
                '',
                '`547C20` 每次先設 m=1。K≠1 直接回 1；K=1 累 +2212，未達 .1 也回 1。達到才把 +2212 清零（不扣 .1 留餘數）。若不是 +2080/81、38、39，+2208 加 .1；**已是這四號也會拿舊量算倍率**。',
                '',
                '位置 4、角色 1、從零、普通號固定，dt=.0625。這是逐次直呼的回傳值，先不讓別支重選號。',
                *table('輪', '+2212', '+2208', 'm', '設旗'),
                *rows,
                '',
                '計算 `raw=float(1+係數×2208欄)`，**大於**上限才限幅且設 +2217。恰相等還不設；負則回 1。十進制相同不保證存回的 float 相等。下表從零到首次設旗，`step-cap` 另驗上限左右相鄰 float。',
                *table('位置', '角色', '係數', '上限', 'dt', '首次設旗輪'),
                *first,
            ],
            [
                '## 標記與狀態變更是兩件事',
                '',
                '[v62 後段](step-tick.md) 才讀 +2217，仍是組 2 才有 `4A24D0`。清旗在呼叫**之前**；進去還要 K=1、本機門通過、不是上述四號及仍有方向。先以 v79 算方向，`4D6190` 重算 +1588。角色 1 只有側 2 才選 +2081，其他選 +2080；非 1 依位置零／非零給 38／39。',
                '',
                '例 2:16 → 2:21。`4A2649` 先 `52CF00` 再交 v108；此處沒呼 `47DB00`，不能把號 21 當作 T+56 開啟。轉向還會另動 [K=1 的 +2208](step-apply.md)。`step-promote` 的 call 指進 `4A24D0`，target 才是重選；代入其他組的舊號只作不進支的對照。',
            ],
        ],
        check,
    )
