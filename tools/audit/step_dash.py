"""The K=2 reader uses the first command, erases the entire range, then checks for exhaustion."""

from itertools import product
from typing import NamedTuple

from client import instructions, require, row, table
from creation_ui import csv, witnesses
from opening_probe import compact
from passing_inputs import extras
from passing_probe import CHAR, slots
from step_energy import Energy, reason, recover
from step_probe import document, reals
from step_start import stop

TABLES = {
    'step-sprint': 'phase state held43 direction P836 value active locked enters89 result enqueue',
    'step-command': 'queue group active local held role side preNo slot finalGroup finalNo cleared',
    'step-dash': 'case tick dt manualRelease space direction group no active pre36 start commands ui nextGroup nextNo auto result after36 after40 after56 after72 pending4 pending20',
}


class Command(NamedTuple):
    selected: int | None
    slot: int | None
    group: int
    no: int


class Dash(NamedTuple):
    group: int
    no: int
    energy: Energy
    pending: tuple[int, ...] = ()
    ui: tuple[int, ...] = ()


def press(phase, group, held, direction, blocked, e):
    if group not in (1, 2) or phase not in (1, 5) or not held or not direction:
        return '未問'
    if blocked:
        return '返回'
    return reason(e)


def release(d, k, flag):
    if not flag or k != 2:
        return d
    return Dash(d.group, d.no, d.energy._replace(active=False, locked=True), d.pending + (1,), d.ui + (1,))


def command(d, local, held, role, side, pos, fields):
    """One read once the T+4 tests are reached. K=2, ordinary v108/109 path and no new queue writes."""
    group, no = d.group, d.no
    require(group in (1, 2), 'dash reader')
    if d.pending and d.pending[0] == 0:
        n = fields[4 + int(side == 2)] if role == 1 else 39 if pos else 38
        return Command(n, None, 2, n)
    if d.pending and d.pending[0] == 1 and group == 2 and not d.energy.active:
        n = fields[2 + int(side != 1)] if role == 1 else 25
        if local and not held:
            s = stop(2, n, role, fields, side)
            return Command(n, 109, s.state, s.no)
        return Command(n, 108 if local else None, 2, n)
    return Command(None, None, group, no)


def late(d, space, direction, dt, *, phase=1, flag=True, drain=1.5, inc=0.4):
    """Only the late reader. Local owner, position 4, flag for styles on, side 2, no P+836 block."""
    choice = press(phase, d.group, space, direction, False, d.energy)
    if choice == '可開':
        d = d._replace(energy=d.energy._replace(active=True), pending=d.pending + (0,))
    cmd = command(d, True, direction, 1, 2, 4, extras(4, True))
    x = Dash(cmd.group, cmd.no, d.energy, (), d.ui)
    auto = x.energy.active and x.energy.value < 1
    if auto:
        x = release(x, 2, flag)
    code, e = recover(x.energy, dt, space, drain, inc)
    ui = (0,) if x.energy.locked and not e.locked else ()
    return Dash(x.group, x.no, e, x.pending, ui), choice, d.pending, x.ui, auto, code


def verify(c):
    slots(c, CHAR, {83: 0x4D44F0, 85: 0x4D4460, 89: 0x483FB0, 90: 0x4841A0, 108: 0x4DB330, 109: 0x4DBBF0})
    instructions(
        c,
        {
            0x484327: 'cmp dword ptr [ecx + 0x5dc], 1',
            0x484336: 'cmp dword ptr [edx + 0x5dc], 2',
            0x484357: 'cmp dword ptr [ecx + 0x80], 1',
            0x48436C: 'cmp dword ptr [eax + 0x80], 5',
            0x484375: 'push 0x2b',
            0x484385: 'mov eax, dword ptr [edx + 0x154]',
            0x48438B: 'call eax',
            0x4843A6: 'mov eax, dword ptr [edx + 0x14c]',
            0x4843AC: 'call eax',
            0x4843BB: 'mov eax, dword ptr [edx + 0x4e8]',
            0x4843C1: 'movzx ecx, byte ptr [eax + 0x344]',
            0x4843CC: 'jmp 0x484ea7',
            0x4843E3: 'mov eax, dword ptr [edx + 0x164]',
            0x4843E9: 'call eax',
            0x483FD5: 'add ecx, 0x508',
            0x483FDB: 'call 0x47db00',
            0x47DB41: 'mov dword ptr [ebp - 4], 0',
            0x47DB4F: 'add ecx, 4',
            0x47DB52: 'call 0x47df50',
            0x4840EF: 'mov eax, dword ptr [edx + 0x13c]',
            0x4840F5: 'call eax',
            0x484118: 'fstp dword ptr [eax + 0x428]',
            0x48413B: 'call 0xb3bac0',
            0x484182: 'call 0xa1cf10',
            0x4841A9: 'movzx eax, byte ptr [0x11b6049]',
            0x4841E0: 'cmp dword ptr [ebp - 0x2c], 2',
            0x4841EA: 'push 0',
            0x4841F5: 'call 0x47dac0',
            0x47DACF: 'mov byte ptr [eax + 0x38], cl',
            0x47DAE0: 'mov byte ptr [ecx + 0x48], 1',
            0x47DAE4: 'mov dword ptr [ebp - 4], 1',
            0x47DAF2: 'add ecx, 0x14',
            0x47DAF5: 'call 0x47df50',
            0x4841FA: 'mov dword ptr [ebp - 0x18], 1',
            0x484208: 'add ecx, 0x50c',
            0x48420E: 'call 0x47df50',
            0x48422C: 'call edx',
            0x48424F: 'call eax',
            0x484283: 'call 0xb3bac0',
            0x4842CF: 'call 0xa1cf10',
            0x47DFC6: 'call 0x45edb0',
            0x47DFD4: 'add eax, 4',
            0x47E009: 'call 0x45edb0',
            0x47E017: 'add ecx, 4',
        },
    )
    instructions(
        c,
        {
            0x4843F1: 'add ecx, 0x50c',
            0x48440D: 'cmp ecx, dword ptr [eax + 4]',
            0x484424: 'mov edx, dword ptr [ecx + 0x50c]',
            0x484440: 'mov eax, dword ptr [edx]',
            0x484445: 'cmp dword ptr [ebp - 0x14], 0',
            0x484449: 'jne 0x484576',
            0x484472: 'mov eax, dword ptr [edx + 0x13c]',
            0x4844A4: 'fstp dword ptr [eax + 0x428]',
            0x4844C7: 'call 0xb3bac0',
            0x4844F2: 'cmp dword ptr [ecx + 0x5a4], 1',
            0x484501: 'cmp dword ptr [edx + 0x634], 2',
            0x484512: 'call 0x541df0',
            0x484524: 'call 0x541df0',
            0x484534: 'cmp dword ptr [eax + 0x594], 0',
            0x48453D: 'mov byte ptr [ebp - 0x15], 0x26',
            0x484543: 'mov byte ptr [ebp - 0x15], 0x27',
            0x484554: 'call 0x52cf00',
            0x484559: 'push 1',
            0x484569: 'mov edx, dword ptr [eax + 0x18c]',
            0x48456F: 'call edx',
            0x484571: 'jmp 0x484991',
            0x484576: 'cmp dword ptr [ebp - 0x14], 1',
            0x48457A: 'jne 0x484991',
            0x484586: 'cmp dword ptr [eax + 0x5dc], 2',
            0x48458D: 'jne 0x484991',
            0x48459F: 'call 0x47db70',
            0x4845A9: 'jne 0x484991',
            0x4845D7: 'cmp dword ptr [ecx + 0x634], 1',
            0x4845E8: 'call 0x541dc0',
            0x4845FA: 'call 0x541dc0',
            0x484604: 'mov byte ptr [ebp - 0x25], 0x19',
            0x48461F: 'cmp dword ptr [eax + 0x634], 1',
            0x484630: 'call 0x541dc0',
            0x484642: 'call 0x541dc0',
            0x48464C: 'mov byte ptr [ebp - 0x25], 0x19',
            0x48465D: 'call 0x52cf00',
            0x484662: 'push 1',
            0x484672: 'mov edx, dword ptr [eax + 0x18c]',
            0x484678: 'call edx',
            0x484684: 'call 0x5813c0',
            0x4846BF: 'call eax',
            0x4846EC: 'call edx',
            0x484749: 'mov eax, dword ptr [edx + 0x1b0]',
            0x48474F: 'call eax',
            0x48479F: 'mov eax, dword ptr [edx + 0x1b0]',
            0x4847A5: 'call eax',
            0x4847FE: 'mov eax, dword ptr [edx + 0x1b4]',
            0x484804: 'call eax',
            0x48484C: 'mov eax, dword ptr [edx + 0x1b4]',
            0x484852: 'call eax',
            0x484871: 'call edx',
            0x4848DA: 'mov eax, dword ptr [edx + 0x1b0]',
            0x4848E0: 'call eax',
            0x484919: 'mov edx, dword ptr [eax + 0x1b4]',
            0x48491F: 'call edx',
        },
    )
    instructions(
        c,
        {
            0x484997: 'add ecx, 0x50c',
            0x4849A9: 'mov eax, dword ptr [edx + 4]',
            0x4849D0: 'mov ecx, dword ptr [eax]',
            0x4849F6: 'push ecx',
            0x4849FD: 'push edx',
            0x484A0B: 'call 0x439850',
            0x484A1A: 'call 0x5813c0',
            0x484A37: 'call 0x47db70',
            0x484A49: 'fld dword ptr [ecx + 0x52c]',
            0x484A55: 'fcomp qword ptr [0x111e330]',
            0x484A5D: 'test ah, 5',
            0x484A60: 'jp 0x484a78',
            0x484A70: 'mov edx, dword ptr [eax + 0x168]',
            0x484A76: 'call edx',
            0x484A7E: 'add eax, 0x51c',
            0x484AB0: 'mov ecx, dword ptr [eax + 0x51c]',
            0x484BB0: 'push 0x1d',
            0x484CAF: 'push 0x1d',
            0x484CCD: 'add ecx, 0x51c',
            0x484CDF: 'mov eax, dword ptr [edx + 4]',
            0x484D06: 'mov ecx, dword ptr [eax]',
            0x484D2C: 'push ecx',
            0x484D33: 'push edx',
            0x484D41: 'call 0x439850',
            0x484D59: 'call 0x47dc00',
            0x484DBE: 'fcomp qword ptr [0x111e330]',
            0x484DD1: 'mov cl, byte ptr [eax + 0x550]',
            0x484E8F: 'push 0x1d',
            0x43988A: 'mov edx, dword ptr [ecx + 4]',
            0x43989F: 'sub edx, dword ptr [ebp - 0x18]',
            0x4398AB: 'shl eax, 2',
            0x4398B7: 'call 0xfe0cbe',
            0x4398D7: 'mov dword ptr [ecx + 4], edx',
        },
    )
    reals(c, {0x484A55: 1, 0x484DBE: 1})
    witnesses(
        c,
        {
            165293: '47DB00',
            165312: 'A1CF10',
            165330: '11B6049',
            165335: '47DAC0',
            165337: '47DF50',
            165431: '356',
            165437: '*v20',
            165464: '396',
            165467: '47DB70',
            165476: '439850',
            165487: '396',
            165588: '1.0',
            165589: '360',
            165627: '439850',
            165629: '47DC00',
            130488: 'memmove',
        },
    )


def scenarios(record):
    rows = []
    for name in ('耗盡', '放43', '無方向', '旗關'):
        d = Dash(2, 16, Energy(1.375, 2.0))
        flag = name != '旗關'
        for i in range(1, 6):
            manual = name in ('放43', '無方向') and i == 2
            key = name not in ('放43', '無方向') or i == 1
            held = name != '無方向' or i == 1
            prev = d
            if manual:
                d = release(d, 2, flag)
            d, start, q, ui, auto, code = late(d, key, held, 0.25, flag=flag)
            record(
                'step-dash',
                name,
                i,
                0.25,
                int(manual),
                int(key),
                int(held),
                prev.group,
                prev.no,
                int(prev.energy.active),
                compact(prev.energy.value),
                start,
                csv(q),
                csv(ui),
                d.group,
                d.no,
                int(auto),
                code,
                compact(d.energy.value),
                compact(d.energy.cap),
                int(d.energy.active),
                int(d.energy.locked),
                csv(d.pending),
                csv(d.ui),
            )
            if name == '耗盡' or name in ('放43', '無方向') and i == 2 or name == '旗關' and i == 5:
                rows.append(
                    row(
                        name,
                        i,
                        f'{prev.group}:{prev.no}',
                        compact(prev.energy.value),
                        csv(q) or '—',
                        f'{d.group}:{d.no}',
                        int(auto),
                        int(d.energy.active),
                        compact(d.energy.value),
                        csv(d.pending) or '—',
                    )
                )
    return rows


def report(c, record, check):
    verify(c)
    for phase, state, held, direction, block, v, active, lock in product(
        (1, 4, 5), (1, 2, 4), range(2), range(2), range(2), (1, 2), range(2), range(2)
    ):
        choice = press(phase, state, held, direction, block, Energy(v, 2, active, lock))
        record(
            'step-sprint',
            phase,
            state,
            held,
            direction,
            block,
            v,
            active,
            lock,
            int(choice not in ('未問', '返回')),
            choice,
            0 if choice == '可開' else None,
        )
    for q, g, active, local, held, role, side in product(
        ((0,), (1,), (0, 1), (1, 0)), (1, 2), range(2), range(2), range(2), (1, 2), (0, 1, 2)
    ):
        d = Dash(g, 16 if g == 2 else 14, Energy(2, 2, active), q)
        record(
            'step-command',
            csv(q),
            g,
            active,
            local,
            held,
            role,
            side,
            *command(d, local, held, role, side, 4, extras(4, True)),
            len(q),
        )
    document(
        'dash',
        'Space：這輪改成 2:21，不表示這一步就用加速距離',
        [
            [
                '## 大小兩個門',
                '',
                '[外層](step-tick.md) K=2、階段 1、4、5 才呼 `4842E0`；**內層**先限組 1、2。階段 1 或 5 才同時問 v85(43)、v83(方向)，兩者都成立又 P+836 非零會直接返回，否則可呼 v89。階段 4 仍可處理已有列。',
                '',
                '* v89 `483FB0 → 47DB00` 需 T+56 關、T+72 關、T+36 **大於 1**。成功開 +56，向 T+4 排 0；重算角和向量。',
                '* 放開 43 到 v90 `4841A0`。只有 `11B6049` 非零、K=2 才 `47DAC0(0)` 關 +56、開 +72，向 T+20 排 1；`48420E` 又往 T+4 排 1。不是「T+56 已開」才排。',
                '',
                'T+4 是動作列、T+20 另接 UI 29。`47DF50` 追加 4 B；`484440` 只讀動作首值，`484A0B` 給 `439850` 的卻是首尾指標，**整批清空**。`484D41` 對另一列也是整批。`step-command` 的雙值例只比較消費語義，不假設輸入一定排得出這個組合。',
            ],
            [
                '## 用首值選號',
                '',
                '* 首值 0：v79 取角。角色 1、側 2 用 +2081，其他側 +2080；非 1 依位置零／非零取 38／39。`484554` 寫組 2、v99(1)。',
                '* 首值 1：還要組 2、T+56 已關。角色 1 只有側 1 才用 +2078，其餘 +2079；非 1 用 25。`48465D` 寫組 2、v99(1)。本機再看方向，仍按交 v108、否則 v109。沒有方向也可能先寫一次跑，再[重選站姿](step-start.md)。`step-command` 假設普通處理、位置 4、樣式開，preNo 是 v99(1) 前的號。',
            ],
            [
                '## 自動停止排在首值處理之後',
                '',
                '假設位置 4、角色 1、側 2、階段 1、本機、+836=0，體力初 1.375、上限 2、扣速 1.5、恢復 .4、dt=.25。只列每輪後段，方向持續按，除標明放開外 43 也一直按。「無方向」同時不再按方向。「旗關」只關 `11B6049`。「呼停」是低體力自動呼 v90。',
                *table('例', '輪', '入組', '入體力', '首批', '出組', '呼停', 'T56', '出體力', '下批'),
                *scenarios(record),
                '',
                '本機 `484A55` 是 **低於 1** 才呼停，等於 1 可以再扣一次。這次排到 T+4 的 1 留給往後；T+20 已可在本輪處理。`484D59` 最後才交[扣補與解鎖](step-energy.md)，此時新排的 UI 列也不會回到剛處理的舊批。因為位移更早，請分開看「這輪移了多少」「末尾號碼」「下一輪 T+56」。',
            ],
        ],
        check,
    )
