"""The earlier 547FA0 countdown can set AND clear C+2240 in one update. Not the B+1332 switch."""

from itertools import product
from typing import NamedTuple

from client import instructions, row, single, table
from creation_ui import csv, witnesses
from opening_probe import compact, direct
from passing_probe import hx
from passing_ranges import neighbor
from steal_probe import document, number
from step_probe import reals

TABLES = {
    'steal-zone-sites': 'target caller site',
    'steal-nearest': 'case order d1 d2 same1 same2 key recheck reached',
    'steal-zone': 'K role nearest tick elapsed counter added flagAt40B resetVA type4arg ui80 after2232 after2236 after2240 after2241',
    'steal-zone-edge': 'ball radius held role no local visible teamSame F resetVA type4arg sent80 after2240',
}


class Zone(NamedTuple):
    counter: float = 3
    elapsed: float = 0
    flag: int = 0
    visible: int = 0


class Step(NamedTuple):
    state: Zone
    raised: int = 0
    reset: int | None = None
    contact: int | None = None
    ui: tuple = ()
    added: int = 0


def nearest(players, recheck):
    limit = 100
    target = 0
    for k, same, d in players:
        if not same and single(d) < limit:
            target, limit = k, single(d)
    x = recheck.get(target)
    return target, x, x is not None and single(x) < 2


def countdown(z, k, dt, radius, role, near, *, state=1, no=19, local=True, same=True, f=0):
    """One update. 5807F0 resolves; `near` means 53A590 would resolve at its second distance read."""
    if k != 1:
        return Step(z)
    left, timer, flag, visible = z
    notices = []
    raised = added = 0

    def reset(site, contact=None):
        if f == 0 and same:
            notices.append(-1)
        return Step(Zone(), raised, site, contact, tuple(notices), added)

    if state in (2, 3):
        return reset(0x548043) if visible else Step(z)
    if single(radius) > 3:
        return reset(0x5485DB) if visible else Step(z)
    if left == 3 and timer == 0 and same:
        visible = 1
        notices.append(3)
    timer = single(timer + single(dt))
    if timer > 1:
        timer = 0.0
        if left >= 0:
            left = single(left - 1)
            added = 1
            if same and left >= 0:
                visible = 1
                notices.append(int(left))
    if left <= -1 and not flag and local:
        raised = flag = 1
    if role == 3 and near:
        return reset(0x548458)
    if role == 1 and same and left == -1 and no != 9:
        return reset(0x5484B7, 10 if local else None)
    return Step(Zone(left, timer, flag, visible), raised, ui=tuple(notices), added=added)


def verify(c, record):
    direct(
        c,
        'steal-zone-sites',
        {
            0x547FA0: (0x4852D5,),
            0x548630: (0x4E30AE, 0x519943, 0x548043, 0x548458, 0x5484B7, 0x5485DB, 0x966C51),
            0x53A590: (0x4CA54E, 0x4DF877, 0x4DF922, 0x4E042E, 0x4E05F7, 0x54843E),
        },
        record,
    )
    instructions(
        c,
        {
            0x4852D5: 'call 0x547fa0',
            0x4852E7: 'call 0x5487f0',
            0x48543F: 'call 0x4d18a0',
            0x4854D1: 'call 0x4d18a0',
            0x547FE8: 'mov edx, dword ptr [ecx + 0x1298]',
            0x547FF4: 'cmp dword ptr [ebp - 0x4054], 1',
            0x547FFB: 'je 0x548002',
            0x547FFD: 'jmp 0x5485e0',
            0x54800E: 'cmp dword ptr [ecx + 0x4f8], 2',
            0x548015: 'je 0x54802c',
            0x548023: 'cmp dword ptr [eax + 0x4f8], 3',
            0x54802A: 'jne 0x54804d',
            0x548032: 'movzx edx, byte ptr [ecx + 0x8c1]',
            0x54803B: 'je 0x548048',
            0x548043: 'call 0x548630',
            0x54813F: 'call 0x53a560',
            0x548144: 'fstp dword ptr [ebp - 8]',
            0x54814A: 'call 0x5807f0',
            0x54814F: 'mov ecx, dword ptr [eax + 0x20]',
            0x548161: 'mov ecx, dword ptr [eax + 0x20]',
            0x54817B: 'fcomp qword ptr [0x111e348]',
            0x548183: 'test ah, 0x41',
            0x548186: 'jp 0x5485b4',
            0x548195: 'mov dword ptr [edx + 0x8c4], eax',
            0x5481A1: 'fld dword ptr [ecx + 0x8b8]',
            0x5481A7: 'fld qword ptr [0x111e348]',
            0x5481B4: 'jp 0x54827e',
            0x5481C0: 'fld dword ptr [edx + 0x8bc]',
            0x5481CF: 'jp 0x54827e',
            0x5481D8: 'cmp eax, dword ptr [ebp - 0x20]',
            0x5481DB: 'jne 0x54827e',
            0x5481FB: 'mov byte ptr [edx + 0x8c1], 1',
            0x54826C: 'push 0x50',
            0x548284: 'fld dword ptr [ecx + 0x8bc]',
            0x54828A: 'fadd dword ptr [ebp + 8]',
            0x548293: 'fstp dword ptr [edx + 0x8bc]',
            0x54829F: 'fld dword ptr [eax + 0x8bc]',
            0x5482A5: 'fcomp qword ptr [0x111e330]',
            0x5482AD: 'test ah, 0x41',
            0x5482B0: 'jne 0x5483c5',
            0x5482BE: 'fstp dword ptr [ecx + 0x8bc]',
            0x5482CA: 'fld dword ptr [edx + 0x8b8]',
            0x5482D0: 'fcomp qword ptr [0x111e340]',
            0x5482DB: 'jne 0x5483c5',
            0x5482ED: 'fsub qword ptr [0x111e330]',
            0x5482F9: 'fstp dword ptr [ecx + 0x8b8]',
            0x548302: 'cmp edx, dword ptr [ebp - 0x20]',
            0x548305: 'jne 0x5483c5',
            0x548317: 'fcomp qword ptr [0x111e340]',
            0x548322: 'jne 0x5483c5',
            0x548342: 'mov byte ptr [edx + 0x8c1], 1',
            0x5483B3: 'push 0x50',
            0x5483CB: 'fld dword ptr [ecx + 0x8b8]',
            0x5483D1: 'fcomp qword ptr [0x111e378]',
            0x5483D9: 'test ah, 0x41',
            0x5483DC: 'jp 0x548412',
            0x5483E4: 'movzx eax, byte ptr [edx + 0x8c0]',
            0x5483ED: 'jne 0x548412',
            0x5483F9: 'call 0x5813c0',
            0x548403: 'je 0x548412',
            0x54840B: 'mov byte ptr [eax + 0x8c0], 1',
            0x548418: 'cmp dword ptr [ecx + 0x5a4], 3',
            0x54841F: 'jne 0x54845d',
            0x548422: 'fld dword ptr [0x107a908]',
            0x54843E: 'call 0x53a590',
            0x548449: 'cmp dword ptr [ebp - 0x4048], 0',
            0x548450: 'je 0x54845d',
            0x548458: 'call 0x548630',
            0x548460: 'cmp ecx, dword ptr [ebp - 0x20]',
            0x548463: 'jne 0x5485b2',
            0x54846F: 'fld dword ptr [edx + 0x8b8]',
            0x548475: 'fld qword ptr [0x111e378]',
            0x548482: 'jp 0x5485b2',
            0x54848E: 'movzx ecx, byte ptr [eax + 0x5e5]',
            0x548495: 'cmp ecx, 9',
            0x548498: 'je 0x5485b2',
            0x5484A4: 'cmp dword ptr [edx + 0x5a4], 1',
            0x5484AB: 'jne 0x5485b2',
            0x5484B7: 'call 0x548630',
            0x5484C6: 'call 0x5813c0',
            0x5484D0: 'je 0x5485b2',
            0x548594: 'push 0xa',
            0x548596: 'push 4',
            0x5485AD: 'call 0x4dccc0',
            0x5485BA: 'mov dword ptr [edx + 0x8c4], 0xffffffff',
            0x5485CA: 'movzx ecx, byte ptr [eax + 0x8c1]',
            0x5485D3: 'je 0x5485e0',
            0x5485DB: 'call 0x548630',
            0x548653: 'fld dword ptr [0x107e41c]',
            0x548659: 'fstp dword ptr [eax + 0x8b8]',
            0x548665: 'fldz',
            0x548667: 'fstp dword ptr [ecx + 0x8bc]',
            0x548673: 'mov byte ptr [edx + 0x8c0], 0',
            0x548680: 'mov byte ptr [eax + 0x8c1], 0',
            0x548754: 'cmp dword ptr [ecx + 0xc], 0',
            0x548758: 'jne 0x5487e2',
            0x548761: 'cmp edx, dword ptr [ebp - 0x14]',
            0x548764: 'jne 0x5487e2',
            0x5487D0: 'push 0x50',
            0x5487DA: 'mov eax, dword ptr [edx + 0xa0]',
            0x5487E0: 'call eax',
            0x54884A: 'fld dword ptr [eax + 0x8c8]',
            0x548856: 'fstp dword ptr [ecx + 0x8c8]',
            0x53A5D0: 'fld dword ptr [0x107cf10]',
            0x53A5D6: 'fstp dword ptr [ebp - 8]',
            0x53A5D9: 'mov dword ptr [ebp - 4], 0',
            0x53A5E7: 'call 0x57b3c0',
            0x53A5F8: 'call 0x57b3e0',
            0x53A610: 'mov edx, dword ptr [eax + 0x20]',
            0x53A613: 'cmp edx, dword ptr [ecx + 0x20]',
            0x53A616: 'jne 0x53a61a',
            0x53A62C: 'mov eax, dword ptr [edx + 0x8c]',
            0x53A66B: 'call 0x53a560',
            0x53A670: 'fstp dword ptr [ebp - 0x20]',
            0x53A676: 'fld dword ptr [ebp - 8]',
            0x53A679: 'fcompp',
            0x53A67D: 'test ah, 0x41',
            0x53A680: 'jne 0x53a690',
            0x53A685: 'fstp dword ptr [ebp - 8]',
            0x53A68D: 'mov dword ptr [ebp - 4], edx',
            0x53A69C: 'call 0x57b2b0',
            0x53A6A4: 'cmp dword ptr [ebp - 0x10], 0',
            0x53A6A8: 'je 0x53a717',
            0x53A6BC: 'mov eax, dword ptr [edx + 0x8c]',
            0x53A6FB: 'call 0x53a560',
            0x53A700: 'fstp dword ptr [ebp - 0x30]',
            0x53A703: 'fld dword ptr [ebp - 0x30]',
            0x53A706: 'fld dword ptr [ebp + 0xc]',
            0x53A709: 'fcompp',
            0x53A70B: 'fnstsw ax',
            0x53A70D: 'test ah, 0x41',
            0x53A710: 'jne 0x53a717',
            0x53A717: 'xor eax, eax',
        },
    )
    reals(
        c,
        {
            0x54817B: 3,
            0x5481A7: 3,
            0x5482A5: 1,
            0x5482D0: 0,
            0x5482ED: 1,
            0x548317: 0,
            0x5483D1: -1,
            0x548422: 2,
            0x548475: -1,
            0x548653: 3,
            0x53A5D0: 100,
        },
    )
    witnesses(
        c,
        {
            165744: 'sub_547FA0(this, *(float *)&a3, *(float *)&a3);',
            165745: 'sub_5487F0(this, *(float *)&a3);',
            244673: 'if ( *(_DWORD *)(a2 + 32) != *(_DWORD *)(i + 32) )',
            244683: 'v9 = v3;',
            244685: 'if ( v13 > (double)v9 )',
            244689: 'v14 = *(_DWORD *)i;',
            244693: 'i = sub_57B2B0(v12, v14);',
            244704: 'a3 > (double)v7) )',
            251619: '+ 4760) == 1 )',
            251621: '272) == 2 || *(_DWORD *)(*(_DWORD *)(a1 + 1488) + 1272) == 3 )',
            251647: 'v25 = v3;',
            251651: 'if ( v25 > 3.0 )',
            251660: 'if ( 3.0 == *(float *)(a1 + 2232) && 0.0 == *(float *)(a1 + 2236) && v26 == v19 )',
            251669: '*(float *)(a1 + 2236) = *(float *)(a1 + 2236) + a3;',
            251670: 'if ( *(float *)(a1 + 2236) > 1.0 )',
            251672: '*(float *)(a1 + 2236) = 0.0;',
            251675: '*(float *)(a1 + 2232) = *(float *)(a1 + 2232) - 1.0;',
            251690: '*(float *)(a1 + 2232) <= -1.0 && *(_BYTE *)(a1 + 2240) == 0',
            251691: '*(_BYTE *)(a1 + 2240) = 1;',
            251692: '44) == 3 && sub_53A590(a1, *(_DWORD *)(a1 + 1256), 2.0) != 0 )',
            251693: 'sub_548630(a1);',
            251694: '&& *(_BYTE *)(a1 + 1509) != 9 && *(_DWORD *)(a1 + 1444) == 1 )',
            251709: '10,',
            251753: '*(float *)(this + 2232) = 3.0;',
            251755: '*(_BYTE *)(this + 2240) = 0;',
            251756: '*(_BYTE *)(this + 2241) = 0;',
            251766: 'if ( *(_DWORD *)(result + 12) == 0 && v12 == v8 )',
            251787: '*(float *)(this + 2248) = *(float *)(this + 2248) + a2;',
        },
    )


def report(c, record, check):
    verify(c, record)
    for i, (x, y, s1, s2, a, b) in enumerate(
        (
            (1, 1, 0, 0, 2, 1),
            (1, 1, 0, 0, None, 1),
            (0.5, 2, 1, 0, 0, 1.5),
            (1, 1, 1, 1, None, None),
            (2.5, 3, 0, 0, 1.4, 2),
        ),
        1,
    ):
        key, d, ok = nearest(((1, s1, x), (2, s2, y)), {1: a, 2: b})
        record('steal-nearest', i, '1,2', x, y, s1, s2, key, number(d), int(ok))
    rows = table(
        'K',
        '角色',
        '最近異隊',
        '步',
        '步前 +2232 / +2236',
        '本步置旗',
        '重設呼叫',
        '步後 +2232 / +2240',
        '命令80首值',
    )
    for k, role, d in product((1, 2), (1, 3), (1.5, 2)):
        z = Zone()
        for i in range(1, 38):
            now = d if i >= 36 else 2.5
            s = countdown(z, k, 0.125, 3, role, now < 2)
            record(
                'steal-zone',
                k,
                role,
                d,
                i,
                compact(z.elapsed),
                z.counter,
                s.added,
                s.raised,
                hx(s.reset),
                s.contact,
                csv(s.ui),
                s.state.counter,
                compact(s.state.elapsed),
                s.state.flag,
                s.state.visible,
            )
            if (
                k == 1
                and role == 3
                and d == 2
                and i in (1, 8, 9, 18, 27, 35, 36, 37)
                or i == 36
                and (d == 1.5 and (role == 3 or k == 1))
            ):
                rows.append(
                    row(
                        k,
                        role,
                        now,
                        i,
                        f'{z.counter:g} / {compact(z.elapsed)}',
                        s.raised,
                        hx(s.reset) or '—',
                        f'{s.state.counter:g} / {s.state.flag}',
                        csv(s.ui),
                    )
                )
            z = s.state
    for ball, radius, timer, (role, no), local, visible, same, f in product(
        (1, 2, 3),
        (3, neighbor(3, 1)),
        (0.875, 1),
        ((3, 19), (1, 6), (1, 9)),
        range(2),
        range(2),
        range(2),
        (0, 16),
    ):
        s = countdown(
            Zone(0, timer, 0, visible),
            1,
            0.125,
            radius,
            role,
            False,
            state=ball,
            no=no,
            local=local,
            same=same,
            f=f,
        )
        record(
            'steal-zone-edge',
            ball,
            compact(radius),
            timer,
            role,
            no,
            local,
            visible,
            same,
            f,
            hx(s.reset),
            s.contact,
            csv(s.ui),
            s.state.flag,
        )
    document(
        'zone',
        '+2240 會讓首值乘 .3，貼身就一定帶著這個旗嗎？',
        [
            [
                '## 在按鍵前先倒數',
                '',
                '不一定。`4852D5 → 547FA0` 在 `4D18A0` 之前。**限 K=1**。`4852E7` 的 `5487F0` 是[另一個 +2248](step-odds.md)，這裡也不是[球的 +1332](steal-clock.md)。',
                '',
                '1. 球 2、3 或自己離 L+356 的 XZ >3，查 +2241，有才呼 `548630`。`548144` 保存的是距離，不是反編譯外觀的 dt。',
                '2. 其餘在圈內，+2236 每次加 dt，**嚴格 >1** 清到 0 而非減 1。原 +2232 非負才扣 1。從 3 開始共要四次才到 −1。與 `5807F0` 查到的人同隊，起頭、每次仍非負時也可交 UI 命令 80（倒數值、鍵）。',
                '3. +2232 ≤−1、+2240 為零且 `5813C0` 通過，`54840B` 設 1。**接著**角色 3 在 `54843E` 查 2 的範圍，命中便 `548458` 重設為 3、0、0、0（+2232、2236、2240、2241）。F=0 且同隊另交 80 的 −1。',
                '4. 持球角色 1 的另一支還要同隊、恰 −1、號非 9，重設後本機門通過可呼 `5485AD → 4DCCC0`，交自己的鍵和 `4:10`。不是抄截者的 21。',
            ],
            [
                '## 哪個距離？',
                '',
                '`53A590` 從 100、鍵 0 起，按 P+32 不同，嚴格較近才換候選。最後 `57B2B0` **回查並再量一次**，dXZ <2 才回那筆。第一次同距保留先者，後來失敗不改挑第二名。這裡不要求對方持球。`steal-nearest` 將兩讀拆開。',
                '',
                '下表一直給球 1、圈距 3、F=0、本機同隊，無其他寫入。每步 .125，最近異隊到第 36 步才從 2.5 改為表列距離。',
                *rows,
                '',
                '假如角色 3 的一般支對象是異隊，且兩次測量都看到同一位、位置不變，能通過 `<1.5` 就已在 `<2` 內。**這組圈內條件下不能直接假設 +2240 仍為 1。** `steal-zone-edge` 另給步前 +2232=0、+2240=0、最近者不過的分界例。',
            ],
        ],
        check,
    )
