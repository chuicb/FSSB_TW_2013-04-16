"""Movement enters v107 before collision and the K=2 stamina tick. One elapsed field has two readers."""

from itertools import product
from typing import NamedTuple

from client import instructions, require, row, single, table
from creation_ui import witnesses
from opening_probe import compact, sites, slot
from opening_toss import TABLE
from passing_probe import hx, indexed, ins, slots
from step_probe import document, reals

TABLES = {
    'step-order': 'vt v62 load104 standContact load107 runContact bounds stamina tail',
    'step-schedule': 'group P836 K phase v104 v107 collision bounds staminaCalls',
    'step-elapsed': 'running enabled kind local phase final dt tick before after107 call107 afterTail clearTail callTail',
}


class Time(NamedTuple):
    middle: float
    first: bool
    left: float
    cleared: bool
    second: bool


def plus_time(value, dt, enabled=True):
    t = single(value) + single(dt) if enabled else single(value)
    if enabled and single(t) >= 0.5:
        return 0.0, True
    return single(t), False


def elapsed(value, dt, running, enabled, kind, local, phase, final):
    """No intervening reset or actor change. 'running' is at dispatch and 'final' at the second test."""
    first, called = plus_time(value, dt, running and local)
    last, clear = plus_time(first, dt, enabled and kind == 0 and local)
    return Time(first, called, last, clear, clear and phase == 1 and final in (1, 2))


def order(group, blocked, k, phase):
    require(group in (1, 2), 'group 1 or 2')
    return (
        int(group == 1),
        int(group == 2),
        '487E10' if group == 1 else '' if blocked else '48F5C0',
        '486D40',
        int(k == 2 and phase in (1, 4, 5)),
    )


def verify(c):
    slot(c, 'Game', 53, 0xA23EE0)
    instructions(
        c,
        {
            0x485258: 'cmp dword ptr [ecx + 0x604], 0',
            0x485273: 'call 0xb40ec0',
            0x485280: 'call 0xb41540',
            0x4852A0: 'call edx',
            0x4852D5: 'call 0x547fa0',
            0x4852E7: 'call 0x5487f0',
            0x485507: 'call 0x4ce300',
            0x485512: 'mov ecx, dword ptr [eax + 0x5dc]',
            0x485524: 'sub edx, 1',
            0x48552D: 'cmp dword ptr [ebp - 0xdc], 0x36',
            0x485534: 'ja 0x48598c',
            0x485540: 'movzx ecx, byte ptr [eax + 0x4863c4]',
            0x485547: 'jmp dword ptr [ecx*4 + 0x486334]',
            0x485563: 'mov edx, dword ptr [eax + 0x1a0]',
            0x485569: 'call edx',
            0x485578: 'call 0x487e10',
            0x4855AE: 'mov eax, dword ptr [edx + 0x1ac]',
            0x4855B4: 'call eax',
            0x4855BC: 'mov edx, dword ptr [ecx + 0x4e8]',
            0x4855C2: 'movzx eax, byte ptr [edx + 0x344]',
            0x4855CB: 'jne 0x4855df',
            0x4855DA: 'call 0x48f5c0',
            0x4859C3: 'call 0x4e4270',
            0x4859D5: 'call 0x516390',
            0x4859E7: 'call 0x51a3e0',
            0x4859F2: 'cmp dword ptr [edx + 0x5dc], 2',
            0x485A01: 'movzx ecx, byte ptr [eax + 0x8a9]',
            0x485A12: 'mov byte ptr [edx + 0x8a9], 0',
            0x485A1F: 'call 0x4a24d0',
            0x485A2E: 'fstp dword ptr [eax + 0x8a4]',
            0x485A3C: 'fstp dword ptr [ecx + 0x8a0]',
            0x485A48: 'mov byte ptr [edx + 0x8a9], 0',
            0x486131: 'mov eax, dword ptr [edx + 0x76c]',
            0x48613E: 'call 0x486d40',
            0x48616E: 'mov edx, dword ptr [ecx + 0x1298]',
            0x48617A: 'cmp dword ptr [ebp - 0xd0], 2',
            0x486181: 'jne 0x4861e6',
            0x48618F: 'cmp dword ptr [ecx + 0x80], 1',
            0x4861A4: 'cmp dword ptr [eax + 0x80], 5',
            0x4861B9: 'cmp dword ptr [edx + 0x80], 4',
            0x4861CF: 'call 0x4842e0',
            0x4861E1: 'call 0x486f40',
        },
    )
    instructions(
        c,
        {
            0x4DFC9E: 'call 0x5813c0',
            0x4DFCB4: 'fld dword ptr [eax + 0x5fc]',
            0x4DFCBA: 'fadd dword ptr [ebp + 8]',
            0x4DFCC3: 'fstp dword ptr [ecx + 0x5fc]',
            0x4DFCD5: 'fcomp qword ptr [0x107ab40]',
            0x4DFCDD: 'test ah, 1',
            0x4DFCE0: 'jne 0x4dfd54',
            0x4DFCEA: 'fstp dword ptr [eax + 0x5fc]',
            0x4DFCF7: 'fld dword ptr [ecx + 0x428]',
            0x4DFD06: 'add edx, 0x4bc',
            0x4DFD36: 'mov ecx, dword ptr [eax + 0x5cc]',
            0x4DFD4C: 'mov eax, dword ptr [edx + 0xd4]',
            0x4DFD52: 'call eax',
            0x4DFD5A: 'mov byte ptr [ecx + 0x6fd], 1',
            0x4861E6: 'cmp dword ptr [0x11b6920], 0',
            0x48621D: 'cmp dword ptr [ecx + 0x568], 0',
            0x486234: 'call 0x5813c0',
            0x48623E: 'je 0x486323',
            0x48624A: 'fld dword ptr [ecx + 0x5fc]',
            0x486250: 'fadd dword ptr [ebp + 8]',
            0x486259: 'fstp dword ptr [edx + 0x5fc]',
            0x48626B: 'fcomp qword ptr [0x107ab40]',
            0x486273: 'test ah, 1',
            0x486276: 'jne 0x486323',
            0x486284: 'fstp dword ptr [ecx + 0x5fc]',
            0x486296: 'cmp dword ptr [eax + 0x80], 1',
            0x4862A9: 'cmp dword ptr [ecx + 0x5dc], 1',
            0x4862B8: 'cmp dword ptr [edx + 0x5dc], 2',
            0x4862C8: 'fld dword ptr [eax + 0x428]',
            0x4862D7: 'add ecx, 0x4bc',
            0x48631B: 'mov eax, dword ptr [edx + 0xd4]',
            0x486321: 'call eax',
            0xA23F15: 'push 0x409',
            0xA23F20: 'call 0xc6f3e0',
            0xA23FB6: 'cmp dword ptr [0x11b6a68], 0',
            0xA23FD0: 'call 0x9a7f70',
            0xA23FE9: 'call 0x9a7f70',
            0xA24002: 'call 0x9a7f70',
        },
    )
    witnesses(
        c,
        {
            165737: '1540',
            165778: '1500',
            165785: '428',
            165786: '836',
            165787: '48F5C0',
            165910: '2217',
            166075: '1900',
            166082: '4842E0',
            166091: '1532',
            166098: '212',
            206127: '1532',
            206131: '212',
            206139: '1789',
            824417: '1033',
            824428: 'a3',
            824429: 'a5',
            824430: 'a6',
        },
    )
    reals(c, {0x4DFCD5: 0.5, 0x48626B: 0.5})
    require([indexed(c, 0x486334, n, 0x4863C4) for n in (0, 1)] == [0x48554E, 0x485599], 'dispatch')


def tables(c, record):
    rows = []
    for (vt, fn, *_), stand, run, bound, dash in zip(
        TABLE,
        (0x485563, 0x962616, 0x969252),
        (0x4855AE, 0x962661, 0x96929D),
        (0x48613E, 0x963200, 0x969E0B),
        (0x4861CF, None, 0x969E9C),
        strict=True,
    ):
        slots(c, vt, {62: fn, 104: 0x4DF450, 107: 0x4DFC60})
        for pc, arg in ((stand, 'edx, dword ptr [eax + 0x1a0]'), (run, 'eax, dword ptr [edx + 0x1ac]')):
            require(ins(c, pc)[1:] == ('mov', arg) and ins(c, pc, 1)[1:] == ('call', arg[:3]), hx(fn))
        for pc, target in ((stand + 21, 0x487E10), (run + 44, 0x48F5C0), (bound, 0x486D40), (dash, 0x4842E0)):
            require(sites(c, fn, target) == (() if pc is None else (pc,)), hx(target))
        has_tail = any('0x11b6920' in arg for _, _, arg in c.asm(fn))
        require(has_tail == (fn == 0x484EC0), 'tail condition')
        values = list(map(hx, (vt, fn, stand, stand + 21, run, run + 44, bound, dash)))
        record('step-order', *values, int(has_tail))
        rows.append(row(*values[:-1], values[-1] or '—', int(has_tail)))
    return rows


def report(c, record, check):
    verify(c)
    paths = tables(c, record)
    for g, b, k, p in product((1, 2), (0, 1), (1, 2), range(1, 7)):
        record('step-schedule', g, b, k, p, *order(g, b, k, p))
    rows = []
    for running, flag, kind, local, phase, final, dt in product(
        (0, 1), (0, 1), (0, 1), (0, 1), (1, 4), (1, 2, 4), (0.125, 0.5)
    ):
        t = 0.0
        for tick in range(1, 5):
            r = elapsed(t, dt, running, flag, kind, local, phase, final)
            record(
                'step-elapsed',
                running,
                flag,
                kind,
                local,
                phase,
                final,
                dt,
                tick,
                compact(t),
                compact(r.middle),
                int(r.first),
                compact(r.left),
                int(r.cleared),
                int(r.second),
            )
            if (
                running
                and not kind
                and local
                and final == 2
                and phase == 1
                and (dt == 0.125 or flag and tick == 1)
            ):
                rows.append(row(flag, dt, tick, t, r.middle, int(r.first), r.left, int(r.second)))
            t = r.left
    document(
        'tick',
        '一次角色更新內：位移、碰撞、場界、加速的順序',
        [
            [
                '## 以讀取當刻的組號分派',
                '',
                '`484EC0` 先看[延後列](step-apply.md)，+1540 非零才有以下段落。先更新 C 的動作和通知，後建表和處理輸入。`485512` 才讀 +1500，因此這輪前面若剛從 7 改成 2，可以在**同一輪**進 2 的更新。按鍵受阻不等於這個 switch 跳過。',
                '',
                '* `48554E`：先 v104 `4DF450`，再 `487E10`。',
                '* `485599`：先 v107 `4DFC60`，P+836=0 才呼 `48F5C0`。先有[位移候選](step-speed.md)，後查[碰撞](step-contact.md)。',
                '* 還會經 `4E4270 → 516390 → 51A3E0`。`4859F2` **重讀**組號，非 2 就清 +2212、+2208、+2217；仍為 2 且 +2217 非零才清旗交 [4A24D0](step-meter.md)。中間其他改寫未排除。',
                '* `48613E` 依 +1900 [限場](step-bounds.md)。之後 K=2 且階段 1、5、4 才有 `4861CF → 4842E0`，進了還要再看組號。點到一次方向或 43 不保證這一步套用加速。',
                '',
                '下表兩對欄是虛槽**取址點**與緊接的直接呼叫點；末欄指 v62 看到 `11B6920`。另兩表有共用函式，不能直接當本機這條。',
                *table('表', 'v62', 'v104', '站碰', 'v107', '跑碰', '限場', '4842E0', '尾旗'),
                *paths,
            ],
            [
                '## 同一個 +1532 有兩次加法',
                '',
                'v107 首段 `5813C0` 成立就累 dt，≥.5 歸零且呼 L.v53，即使未達也寫 +1789=1。後面 `4861E6` 若旗非零、+1384=0 且 `5813C0` 成立，**再加一次**。也在 ≥.5 歸零，歸零後才限階段 1、組 1 或 2 呼 L.v53。兩處都丟掉餘量。',
                '',
                '以下從零一直走組 2，階段 1、本機門通過、+1384=0，不插入[另一次清零](step-rate.md)。呼叫欄為 0/1，不是傳輸成功。',
                *table('尾旗', 'dt', '輪', '輪前', 'v107 後', '前呼', '尾後', '後呼'),
                *rows,
                '',
                '前呼帶的是位移前的 P 鍵、XYZ 和角度，後呼在限場等處理之後。Game.v53 `A23EE0` 對應 1033，函式內再取 X、Z、角，不能將呼叫的三軸都當作此通知欄。這是兩個時點的條件比較，不推定旗常開或固定更新頻率。',
            ],
        ],
        check,
    )
