"""Compare the two independent v3 slices on hand-given deltas. No assumption of simultaneous delivery."""

from itertools import product
from typing import NamedTuple

from client import instructions, require, row, single, table
from clocks import accumulate, number
from creation_ui import csv, witnesses
from opening_player import tick
from opening_probe import census, document, slot, string
from opening_selection import chain, estimate, label, normalize, opening, seconds

TABLES = {
    'opening-host-entry': 'mode4740 branchVA phase write6088 write204 write220 clear224VA firstCase',
    'opening-wait2': 'layout4760 H252 H245 H219 H220 before236 dt before6088 after236 after6088 phase write204 write244 calls',
    'opening-wait4': 'H244 H246 H252 before204 before240 dt after204 after240 after246 phase calls',
    'opening-sync': 'layout4760 a b keys estimate playKeys playSum requiresXML H252 dt naturalStep last2Step wait204 startStep differenceSteps',
    'opening-steps': 'sample step dt phaseBefore accBefore sceneBefore waitBefore phaseAfter accAfter sceneAfter waitAfter H252after calls',
}


class State(NamedTuple):
    phase: int
    scene: float
    acc: float = 0
    wait: float = 1
    live: int = 1
    aux: float = 2
    sent: int = 0
    jump: int = 0


def pending(mode, estimate):
    """Writes in A48F19…A49020 only. The following switch is in the same call."""
    if mode & 1:
        return 'A48F72', 1, None, None, None, 'A48F82', 'A4A180'
    if mode & 16:
        return 'A48FB3', 4, 0, 3, None, 'A48FC3', 'A49FC5'
    return 'A48FCC', 2, estimate, 1, 0, 'A49020', 'A490E2'


def step(s, dt, layout, *, rest=0, ending=0, reason=0, slow=0):
    """Bounded slice after the ready test. Positive finite test inputs and valid objects, other switches stable."""
    require(dt > 0 and s.phase in (2, 4, 6), 'Host timing slice')
    calls = []
    dt = single(dt)
    if s.phase == 2:
        acc, debit = accumulate(s.acc, dt)
        left = single(single(s.scene) - int(debit))
        s = s._replace(scene=left, acc=acc)
        if debit and reason == 8:
            calls.append('6610')
        if ending:
            calls.extend(('6640', '7051', '6608'))
            s = s._replace(phase=13, wait=10 if slow else 5, scene=19)
        elif left <= 0:
            s = s._replace(phase=4, scene=0, wait=3, live=int(not rest))
            if rest:
                s = s._replace(aux=2)
                calls.append('5011')
            elif layout == 1 and not s.jump:
                s = s._replace(wait=1.5)
            if reason == 8:
                calls.append('6611')
    else:
        if s.phase == 6 or s.live:
            s = s._replace(wait=single(single(s.wait) - dt))
        elif not s.sent:
            if s.aux > 0:
                s = s._replace(aux=single(single(s.aux) - dt))
            else:
                calls.append('4131')
                s = s._replace(sent=1)
        if s.wait <= 0:
            if s.phase == 4:
                if s.jump:
                    calls.append('A4A8C0')
                s = s._replace(sent=0, jump=0)
            calls.extend(('6085', '6602'))
            if s.phase == 6 and layout == 2:
                calls.append('6625')
            s = s._replace(phase=1, wait=3)
    return s, tuple(calls)


def compare(scenes, layout, a, b, jump, dt):
    """Start both at the same notional tick. Count natural stops separately from the first start call."""
    pair = normalize(*opening('Room', layout, a, b)[1])
    est = estimate(layout, pair)
    play = chain(layout, pair)
    total = seconds(scenes, est)
    natural = seconds(scenes, play)
    require(total is not None and natural is not None and play and dt > 0, 'positive scene example')
    s = State(2, total, jump=jump)
    j = elapsed = 0
    natural_step = phase_step = start_step = wait = None
    history = []
    for n in range(1, 257):
        if natural_step is None:
            scene = scenes[play[j]]
            path, _, elapsed = tick(scene.seconds, [p.time for p in scene.cuts], elapsed, dt, True, elapsed)
            if path == 'stop':
                j += 1
                if j == len(play):
                    natural_step = n
        if start_step is None:
            old = s
            s, calls = step(s, dt, layout)
            history.append(
                (
                    n,
                    dt,
                    old.phase,
                    old.acc,
                    old.scene,
                    old.wait,
                    s.phase,
                    s.acc,
                    s.scene,
                    s.wait,
                    s.jump,
                    csv(calls),
                )
            )
            if old.phase == 2 and s.phase == 4:
                phase_step, wait = n, s.wait
            if '6602' in calls:
                start_step = n
        if natural_step and start_step:
            needed = label(dict.fromkeys(k for k in est + play if not scenes[k].exact))
            return (
                label(est),
                total,
                label(play),
                natural,
                needed,
                jump,
                dt,
                natural_step,
                phase_step,
                wait,
                start_step,
                start_step - natural_step,
            ), history
    raise ValueError('comparison exceeds bounded example')


def verify(c):
    slot(c, 'Host', 3, 0xA48EB0)
    census(c, {0xA48800: (0xA4A155, 0xA4A432), 0xA47220: (0xA4A160, 0xA4A43D), 0xA4A8C0: (0xA4A131,)})
    require(
        string(c, 0xA48F28) == 'Host Update m_bIsGameReady' and 'TURNSTART_WAITING' in string(c, 0xA49F2A),
        'Host logs',
    )
    require(
        (number(c, 0x111E330), number(c, 0x111E340)) == (1, 0)
        and [number(c, x, 'f') for x in (0x107E41C, 0x107A90C, 0x107A908, 0x109F87C, 0x107CF14, 0x107A640)]
        == [3, 1.5, 2, 19, 10, 5],
        'Host literals',
    )
    instructions(
        c,
        {
            0xA45399: 'fstp dword ptr [ecx + 0xec]',
            0xA453F9: 'fstp dword ptr [eax + 0xf0]',
            0xA45402: 'mov byte ptr [ecx + 0xf4], 1',
            0xA4540C: 'mov byte ptr [edx + 0xf5], 0',
            0xA45416: 'mov byte ptr [eax + 0xf6], 0',
            0xA45420: 'mov dword ptr [ecx + 0xf8], 0',
            0xA48EEA: 'call 0xa59c00',
            0xA48EFC: 'call 0xa45cb0',
            0xA48F0E: 'call 0xa45ea0',
            0xA48F19: 'movzx ecx, byte ptr [eax + 0xe0]',
            0xA48F22: 'je 0xa49027',
            0xA48F5F: 'add eax, 0x1278',
            0xA48F6A: 'mov edx, dword ptr [ecx + 0xc]',
            0xA48F6D: 'and edx, 1',
            0xA48F70: 'je 0xa48f8e',
            0xA48F72: 'mov dword ptr [0x11b6084], 1',
            0xA48F82: 'mov byte ptr [eax + 0xe0], 0',
            0xA48F94: 'and edx, 0x10',
            0xA48F97: 'je 0xa48fcc',
            0xA48F9F: 'fld dword ptr [0x107e41c]',
            0xA48FA5: 'fstp dword ptr [eax + 0xcc]',
            0xA48FAD: 'fstp dword ptr [0x11b6088]',
            0xA48FB3: 'mov dword ptr [0x11b6084], 4',
            0xA48FC3: 'mov byte ptr [ecx + 0xe0], 0',
            0xA48FCC: 'mov dword ptr [0x11b6084], 2',
            0xA48FF1: 'call 0x5d8ae0',
            0xA48FF6: 'fstp dword ptr [0x11b6088]',
            0xA49002: 'fld1',
            0xA49004: 'fstp dword ptr [ecx + 0xcc]',
            0xA49010: 'mov dword ptr [edx + 0xdc], 0',
            0xA49020: 'mov byte ptr [eax + 0xe0], 0',
            0xA4905E: 'cmp dword ptr [0x11b6084], 0xd',
            0xA490CF: 'cmp dword ptr [0x11b6084], 2',
            0xA490D6: 'jne 0xa49fb2',
            0xA490E2: 'fld dword ptr [edx + 0xec]',
            0xA490E8: 'fadd dword ptr [ebp + 8]',
            0xA490F1: 'fstp dword ptr [eax + 0xec]',
            0xA490FD: 'fld dword ptr [ecx + 0xec]',
            0xA49103: 'fcomp qword ptr [0x111e330]',
            0xA4910B: 'test ah, 0x41',
            0xA4910E: 'jne 0xa4915c',
            0xA49110: 'fld dword ptr [0x11b6088]',
            0xA49116: 'fsub qword ptr [0x111e330]',
            0xA4911C: 'fstp dword ptr [0x11b6088]',
            0xA4912A: 'fstp dword ptr [edx + 0xec]',
            0xA49136: 'cmp dword ptr [eax + 0xdc], 8',
            0xA49157: 'call 0xa47740',
            0xA49162: 'movzx eax, byte ptr [edx + 0xdb]',
            0xA4916B: 'je 0xa49e36',
            0xA4917E: 'movzx ecx, byte ptr [0x11b6049]',
            0xA4918F: 'fld dword ptr [0x107cf14]',
            0xA491A3: 'fld dword ptr [0x107a640]',
            0xA491AF: 'mov dword ptr [0x11b6084], 0xd',
            0xA491BF: 'call 0xa47d40',
            0xA491D8: 'call 0xa48bd0',
            0xA491E3: 'call 0xa47dd0',
            0xA491E8: 'fld dword ptr [0x109f87c]',
            0xA491EE: 'fstp dword ptr [0x11b6088]',
        },
    )
    instructions(
        c,
        {
            0xA49E36: 'fld dword ptr [0x11b6088]',
            0xA49E3C: 'fcomp qword ptr [0x111e340]',
            0xA49E47: 'jp 0xa49fad',
            0xA49E53: 'movzx eax, byte ptr [edx + 0xf5]',
            0xA49E5C: 'je 0xa49e9c',
            0xA49E64: 'fld dword ptr [0x107e41c]',
            0xA49E6A: 'fstp dword ptr [ecx + 0xcc]',
            0xA49E76: 'fld dword ptr [0x107a908]',
            0xA49E7C: 'fstp dword ptr [edx + 0xf0]',
            0xA49E88: 'mov byte ptr [eax + 0xf4], 0',
            0xA49E95: 'call 0xa58cc0',
            0xA49EA2: 'fld dword ptr [0x107e41c]',
            0xA49EA8: 'fstp dword ptr [ecx + 0xcc]',
            0xA49EDF: 'cmp dword ptr [ebp - 0x8170], 1',
            0xA49EEE: 'movzx eax, byte ptr [edx + 0xfc]',
            0xA49EF7: 'jne 0xa49f0b',
            0xA49EFF: 'fld dword ptr [0x107a90c]',
            0xA49F05: 'fstp dword ptr [ecx + 0xcc]',
            0xA49F11: 'mov byte ptr [edx + 0xf4], 1',
            0xA49F1A: 'fstp dword ptr [0x11b6088]',
            0xA49F20: 'mov dword ptr [0x11b6084], 4',
            0xA49F97: 'cmp dword ptr [edx + 0xdc], 8',
            0xA49FA8: 'call 0xa47180',
            0xA49FAD: 'jmp 0xa4a73b',
            0xA49FB2: 'cmp dword ptr [0x11b6084], 4',
            0xA49FC5: 'movzx ecx, byte ptr [eax + 0xf4]',
            0xA49FCE: 'je 0xa49ff0',
            0xA49FDC: 'fsub dword ptr [ebp + 8]',
            0xA49FE5: 'fstp dword ptr [eax + 0xcc]',
            0xA49FF6: 'movzx edx, byte ptr [ecx + 0xf6]',
            0xA49FFF: 'jne 0xa4a0d8',
            0xA4A00B: 'fld dword ptr [eax + 0xf0]',
            0xA4A011: 'fcomp qword ptr [0x111e340]',
            0xA4A01C: 'jp 0xa4a0bd',
            0xA4A069: 'push 0x1023',
            0xA4A06E: 'call 0xc6e600',
            0xA4A0A6: 'call 0xc6e650',
            0xA4A0B4: 'mov byte ptr [edx + 0xf6], 1',
            0xA4A0C9: 'fsub dword ptr [ebp + 8]',
            0xA4A0D2: 'fstp dword ptr [ecx + 0xf0]',
            0xA4A0DE: 'fld dword ptr [edx + 0xcc]',
            0xA4A0E4: 'fcomp qword ptr [0x111e340]',
            0xA4A0EF: 'jp 0xa4a165',
            0xA4A0F7: 'mov byte ptr [eax + 0xf6], 0',
            0xA4A10A: 'fstp dword ptr [ecx + 0xcc]',
            0xA4A110: 'mov dword ptr [0x11b6084], 1',
            0xA4A120: 'movzx eax, byte ptr [edx + 0xfc]',
            0xA4A129: 'je 0xa4a145',
            0xA4A13C: 'mov byte ptr [ecx + 0xfc], 0',
            0xA4A145: 'mov dword ptr [0x11b65c0], 1',
            0xA4A165: 'jmp 0xa4a73b',
            0xA4A16A: 'cmp dword ptr [0x11b6084], 1',
            0xA4A180: 'call 0xa4a9b0',
            0xA4A302: 'cmp dword ptr [0x11b6084], 6',
            0xA4A31B: 'fsub dword ptr [ebp + 8]',
            0xA4A324: 'fstp dword ptr [edx + 0xcc]',
            0xA4A336: 'fcomp qword ptr [0x111e340]',
            0xA4A341: 'jp 0xa4a4b2',
            0xA4A359: 'mov dword ptr [0x11b6084], 1',
            0xA4A427: 'call 0x584d80',
            0xA4A479: 'mov edx, dword ptr [ecx + 0x1298]',
            0xA4A49B: 'call 0xa48660',
            0xA4A8C9: 'mov dword ptr [0x11b65c0], 2',
            0xA4A92D: 'call 0x57b3c0',
            0xA4A93E: 'call 0x57b3e0',
            0xA4A958: 'call 0xa5b4a0',
            0xA4A995: 'mov dword ptr [ecx + 4], 0',
        },
    )
    witnesses(
        c,
        {
            838463: '236',
            840057: '224',
            840062: '& 1',
            840069: '0x10',
            840079: '5D8AE0',
            840091: '11B6084',
            840105: '236',
            840106: '> 1.0',
            840110: '== 8',
            840116: '219',
            840128: '19.0',
            840329: '<= 0.0',
            840331: '245',
            840343: '252',
            840344: '1.5',
            840348: '= 4',
            840359: '244',
            840361: '204',
            840363: '246',
            840365: '> 0.0',
            840375: '4131',
            840381: '204',
            840388: 'A4A8C0',
            840395: 'A48800',
            840396: 'A47220',
            840400: 'A4A9B0',
            840439: '204',
            840452: 'A48800',
            840453: 'A47220',
            840457: 'A48660',
            840562: '11B65C0',
            840577: '+ 4',
        },
    )


def stages(record):
    lines = [
        '## 開關與倒數在同一輪',
        '',
        'H 是 Host；[6704](opening-wait.md) 達標或另有 H+224 非零來源時，v3 `A48EB0` 在 `A48F19` 查到這個 byte，先按 F=I+4740 改 `11B6084`。取 `5D8AE0` 回傳 5 作例；橫線表示這段不寫。',
        *table('F', '寫點', '階段', '11B6088', 'H+204', 'H+220', '清 +224', '本輪分支點'),
    ]
    for mode in (0, 1, 4, 16, 17, 32, 64, 128):
        vals = pending(mode, 5)
        record('opening-host-entry', mode, *vals)
        lines.append(row(mode, *['—' if v is None else v for v in vals]))
    lines.extend(
        [
            '',
            '先看 bit 0，再看 bit 4，所以 17 不是 16 那條路。`A4905E` 以下依**剛寫的階段**分支，沒有等下一輪。進 1 呼 `A4A9B0` 也不等於已減了一秒；[兩座鐘](clocks.md) 另有模式與球條件。',
            '',
            '## 階段 2 到 4',
            '',
            '令 K=I+4760（[比賽篇](../match.md) 的 M）。只有 H+236 加 Δ **嚴格大於 1**，才清成 0、`11B6088` 扣 1，沒有帶餘額；同一輪最多扣 1。H+219 非零走 [收尾 13](periods.md)，優先於到零進 4。',
            *table(
                'K',
                '252',
                '245',
                '219',
                '220',
                '前 236',
                'Δ',
                '前 6088',
                '後 236',
                '後 6088',
                '階段',
                '寫 204',
                '寫 244',
                '建構',
            ),
        ]
    )
    for k, jump, rest, ending, reason, (acc, dt, left) in product(
        range(3),
        range(2),
        range(2),
        range(2),
        (0, 8),
        [(0.75, 0.25, 1), (1, 0.25, 1), (0, 0.25, 0), (0, 2.5, 2)],
    ):
        s, calls = step(State(2, left, acc, jump=jump), dt, k, rest=rest, ending=ending, reason=reason)
        args = (
            k,
            jump,
            rest,
            ending,
            reason,
            acc,
            dt,
            left,
            s.acc,
            s.scene,
            s.phase,
            s.wait if s.phase != 2 else None,
            s.live if s.phase == 4 else None,
            csv(calls),
        )
        record('opening-wait2', *args)
        if k == 1 and (
            (not any((jump, rest, ending, reason)))
            or (acc == 1 and (jump + rest + reason == 1 and not ending or reason and not jump and not rest))
        ):
            lines.append(row(*['—' if x is None else x for x in args]))
    lines.extend(
        [
            '',
            '到期、H+245=0 才會查 K：一般 +204 取 3，K=1 且 +252=0 改 1.5；+244=1。若 +245 非零則是 +204=3、+240=2、+244=0，建 5011。H+220=8 可先建 6610 再建 6611，這是 [節間那條路](periods.md)。',
            '',
            '## 階段 4 到 1',
            '',
            'H+244 開，扣 H+204。關且 +246=0，看的是 **+240 原值**：大於 0 只扣 Δ，否則有主線 4131 的建構點並置 +246。兩邊尾端仍檢查 +204。下列每列獨立。',
            *table('244', '246', '252', '前 204', '前 240', 'Δ', '後 204', '後 240', '後 246', '階段', '呼叫'),
        ]
    )
    for live, sent, jump, wait, aux in product(range(2), range(2), range(2), (0, 0.25, 3), (0, 0.25)):
        s, calls = step(State(4, 0, wait=wait, live=live, aux=aux, sent=sent, jump=jump), 0.25, 1)
        args = live, sent, jump, wait, aux, 0.25, s.wait, s.aux, s.sent, s.phase, csv(calls)
        record('opening-wait4', *args)
        if (live and not sent and wait and not aux and (wait != 3 or not jump)) or (
            not live and not jump and wait == 3 and (not aux or not sent)
        ):
            lines.append(row(*args))
    lines.extend(
        [
            '',
            'H+204≤0 才設 +246=0、+204=3 且階段 1。若 +252 非零，`A4A131 → A4A8C0` 設 `11B65C0=2`、按 P 鍵清 H 容器各對應列 +4，再清 +252；否則設 `11B65C0=1`。',
            '`A4A155 → A48800`、`A4A160 → A47220` 分別有主線 6085、場上 [6602](opening-start.md)。**`A4A165` 直接跳到各分支共用尾段**，不會因剛進 1 又在這次 switch 呼 `A4A9B0`。階段 6 到期也有這兩個呼叫點（`A4A432/43D`），另有 [清容器及 6625](restarts.md)。',
            'H+245 從何而來、+244 何時恢復見 [休息流程](opening-rest.md)。',
        ]
    )
    return lines


def timing(scenes, record):
    lines = [
        '## 把兩個更新放在同一張紙上',
        '',
        '兩邊假設同時起算，每輪各更新一次，沒有休息、收尾、其他插入；首輪 Host 已查到 +224，原 +236=0。Game 順著 [7018](opening-selection.md) 的例子，鏡頭同步，計算到**自然結束**。沒有真的把 6602 提早交給 Game。',
        '表列輪號，不是秒。K=1 的例子用 0:6、0:7 的 XML 對照，未證實載入。差為「建 6602」減「自然停」；相等也不知道誰先跑。',
        *table('K', 'a,b', '估秒', '續播合秒', '252', 'Δ', '自然停', '2→4', '等待值', '建 6602', '差'),
    ]
    for (layout, a, b), jump, dt in product(
        ((1, 1, 2), (0, 1, 1), (0, 3, -1)), range(2), (1, 0.5, 0.25, 0.125, 0.0625)
    ):
        out, history = compare(scenes, layout, a, b, jump, dt)
        record('opening-sync', layout, a, b, *out)
        if (layout == 1 and (not jump or dt == 0.125)) or (layout == 0 and dt == 0.25 and not jump):
            lines.append(row(layout, f'{a},{b}', out[1], out[3], *out[5:]))
        if a == 1 and b == 2 and dt in (0.125, 0.25, 1):
            for rec in history:
                record('opening-steps', f'{jump}/{dt}', *rec)
    lines.extend(
        [
            '',
            '這些 Δ 都能用二進位精確表示。若 Δ=0.125，累加八輪**剛好** 1，第九輪才扣一次。估 5 秒要 45 輪；+204=1.5 再 12 輪，合計 57。另一邊 7 秒是 56 輪，每段還要一輪做停片檢查，三段共 59。',
            '若保持同樣場景卻讓 H+252=1，等待改 3，這一路是第 69 輪。差值會換符號，不足以推論實際畫面遭截斷或客戶端一定等待幾秒。',
            '表：`opening-host-entry`、`opening-wait2`、`opening-wait4`、`opening-sync`、`opening-steps`。',
        ]
    )
    return lines


def report(c, scenes, record, check):
    verify(c)
    document(
        'host', 'Host 的放行時點：同樣的場景為何不一定同輪結束', [stages(record), timing(scenes, record)], check
    )
