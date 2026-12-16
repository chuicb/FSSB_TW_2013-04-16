"""510240: direction to 17:n, event offsets, and two different uses of TipIn time."""

import re
from itertools import product

from client import instructions, require, row, single, table
from clocks import number
from creation_ui import witnesses
from opening_probe import compact, document, string
from releases import query_time
from timelines import decimal

TABLES = {
    'opening-tip': 'directionNonzero team32 flag6AA8 x z condition pc line group no speedX speedY speedZ positionCall',
    'opening-tip-clips': 'group no selectVA line name list source index frames rate snTouch tipIn tipOut snLanding queryQ predictDt gapFrames',
    'opening-tip-prediction': 'no list elapsed1280 queryQ predictDt fromT toT',
}
# For each nonzero-direction leaf, PE order starts with the team-zero half. C starts with nonzero.
C_ASSIGNMENTS = (
    225787,
    225791,
    225778,
    225782,
    225769,
    225773,
    225763,
    225765,
    225749,
    225753,
    225740,
    225744,
    225731,
    225735,
    225725,
    225727,
    225828,
)
CONDITIONS = ('z<0', 'z>0', 'z=0 x>0', 'z=0 x<=0')


def leaf(direction, team, variable, x, z):
    if not direction:
        return 16, 1
    i = 0 if z < 0 else 1 if z > 0 else 2 if x > 0 else 3
    forward = i == 2 or (i == 0 and not team) or (i == 1 and team)
    return int(bool(team)) * 8 + 2 * i + int(not variable), (6 if forward else 7) if variable else (
        5 if forward else 1
    )


def speed(direction, x, z):
    if not direction:
        return 0.0, 6.0, 0.0
    return single(single(x) * single(3.1)), 2.5, single(single(z) * single(3.1))


def predict(raw, elapsed):
    q = query_time(raw)
    dt = single(q - single(0.1))
    t = dt + single(elapsed)
    return q, dt, single(t - 0.045), single(t)


def verify(c):
    for addr, expected in ((0x111E340, 0.0), (0x107DDA8, single(0.1)), (0x107E390, 0.045)):
        require(number(c, addr) == expected, f'{addr:X} time literal')
    require(
        [number(c, a, 'f') for a in (0x107F3B8, 0x107F0A0, 0x107F08C)] == [single(3.1), 2.5, 6], 'tip vectors'
    )
    require(
        [string(c, pc) for pc in (0x5103C7, 0x510522, 0x510548)] == ['TipIn', 'TipIn', 'BALL'], 'event literals'
    )
    instructions(
        c,
        {
            0x510274: 'cmp dword ptr [ebp + 8], 0',
            0x510278: 'je 0x510508',
            0x510298: 'mov eax, dword ptr [edx + 0x13c]',
            0x51029E: 'call eax',
            0x5102A3: 'call 0x487d60',
            0x5102AE: 'mov edx, dword ptr [ecx + 0x4e8]',
            0x5102B4: 'cmp dword ptr [edx + 0x20], 0',
            0x5102B8: 'jne 0x510345',
            0x5102BE: 'fld dword ptr [ebp - 0x38]',
            0x5102C1: 'fcomp qword ptr [0x111e340]',
            0x5102C9: 'test ah, 5',
            0x5102CC: 'jp 0x5102e3',
            0x5102CE: 'cmp dword ptr [0x11b6aa8], 0',
            0x5102D5: 'je 0x5102dd',
            0x5102E3: 'fld dword ptr [ebp - 0x38]',
            0x5102E6: 'fcomp qword ptr [0x111e340]',
            0x5102EE: 'test ah, 0x41',
            0x5102F1: 'jne 0x510308',
            0x5102F3: 'cmp dword ptr [0x11b6aa8], 0',
            0x5102FA: 'je 0x510302',
            0x510308: 'fld dword ptr [ebp - 0x40]',
            0x51030B: 'fcomp qword ptr [0x111e340]',
            0x510313: 'test ah, 0x41',
            0x510316: 'jne 0x51032d',
            0x510318: 'cmp dword ptr [0x11b6aa8], 0',
            0x51031F: 'je 0x510327',
            0x51032D: 'cmp dword ptr [0x11b6aa8], 0',
            0x510334: 'je 0x51033c',
            0x510345: 'fld dword ptr [ebp - 0x38]',
            0x510348: 'fcomp qword ptr [0x111e340]',
            0x510350: 'test ah, 5',
            0x510353: 'jp 0x51036a',
            0x510355: 'cmp dword ptr [0x11b6aa8], 0',
            0x51035C: 'je 0x510364',
            0x51036A: 'fld dword ptr [ebp - 0x38]',
            0x51036D: 'fcomp qword ptr [0x111e340]',
            0x510375: 'test ah, 0x41',
            0x510378: 'jne 0x51038f',
            0x51037A: 'cmp dword ptr [0x11b6aa8], 0',
            0x510381: 'je 0x510389',
            0x51038F: 'fld dword ptr [ebp - 0x40]',
            0x510392: 'fcomp qword ptr [0x111e340]',
            0x51039A: 'test ah, 0x41',
            0x51039D: 'jne 0x5103b4',
            0x51039F: 'cmp dword ptr [0x11b6aa8], 0',
            0x5103A6: 'je 0x5103ae',
            0x5103B4: 'cmp dword ptr [0x11b6aa8], 0',
            0x5103BB: 'je 0x5103c3',
            0x5103C7: 'push 0x107f3a8',
            0x5103F6: 'movzx eax, byte ptr [ebp - 0xd]',
            0x5103FB: 'push 0x11',
            0x510403: 'call 0x534cf0',
            0x510408: 'fsub qword ptr [0x107dda8]',
            0x51040E: 'fstp dword ptr [ebp - 0x34]',
            0x510419: 'fld dword ptr [ebp - 0x34]',
            0x510429: 'mov ecx, dword ptr [edx + 0x5d0]',
            0x51042F: 'call 0x4815b0',
            0x51043A: 'add ecx, 0x64c',
            0x510442: 'mov dword ptr [ecx], edx',
            0x510447: 'mov dword ptr [ecx + 4], edx',
            0x51044D: 'mov dword ptr [ecx + 8], eax',
            0x510450: 'cmp dword ptr [0x11b6aa8], 0',
            0x510457: 'je 0x5104b2',
            0x510459: 'fld dword ptr [0x107f3b8]',
            0x510462: 'fld dword ptr [0x107f0a0]',
            0x51046E: 'fmul dword ptr [ebp - 0x48]',
            0x510480: 'fmul dword ptr [ebp - 0x48]',
            0x510498: 'mov ecx, dword ptr [ebp - 0x40]',
            0x5104A4: 'mov eax, dword ptr [ebp - 0x38]',
            0x5104AA: 'fld dword ptr [ebp - 0x44]',
            0x5104AD: 'fstp dword ptr [ebp - 0x18]',
            0x5104B5: 'fmul dword ptr [0x107f3b8]',
            0x5104CD: 'fmul dword ptr [0x107f3b8]',
            0x5104E8: 'mov ecx, dword ptr [ebp - 0x40]',
            0x5104F4: 'mov eax, dword ptr [ebp - 0x38]',
            0x5104FA: 'fld dword ptr [0x107f0a0]',
            0x510500: 'fstp dword ptr [ebp - 0x18]',
            0x510516: 'mov eax, dword ptr [edx + 0x80]',
            0x51051C: 'call eax',
            0x51051E: 'mov byte ptr [ebp - 0xd], 1',
            0x510522: 'push 0x107f3a8',
            0x510548: 'push 0x107ecd0',
            0x510571: 'add esi, 0x64c',
            0x510589: 'push 1',
            0x51058B: 'push 0x11',
            0x51059A: 'call 0x534dc0',
            0x5105BA: 'fldz',
            0x5105C2: 'fld dword ptr [0x107f08c]',
            0x5105CE: 'fldz',
            0x5105FD: 'mov byte ptr [ecx + 0x53c], 0',
            0x534D65: 'call 0xb3b450',
            0x534D6A: 'fstp dword ptr [ebp - 0x20]',
            0x534D70: 'fadd qword ptr [0x107dda8]',
            0x534D76: 'fstp dword ptr [ebp - 0x24]',
            0x534D9E: 'fld dword ptr [ebp - 0x24]',
            0x534E0D: 'call 0x43e550',
            0x534E57: 'call 0xb3b080',
            0x534E8E: 'call 0xb3b810',
            0x4815ED: 'fld dword ptr [ebp + 0xc]',
            0x4815F6: 'fadd dword ptr [eax + 0x500]',
            0x4815FC: 'fstp dword ptr [ebp - 0xa4]',
            0x48160C: 'fld dword ptr [ebp + 0xc]',
            0x481615: 'fadd dword ptr [ecx + 0x500]',
            0x48161B: 'fsub qword ptr [0x107e390]',
            0x481621: 'fstp dword ptr [ebp - 0xa8]',
            0x481637: 'add edx, 0x478',
            0x481644: 'add eax, 0x430',
            0x481650: 'mov ecx, dword ptr [ecx + 0x574]',
            0x481664: 'mov eax, dword ptr [edx + 0x44]',
            0x481667: 'call eax',
            0x48166B: 'call 0x5ce950',
        },
    )
    witnesses(
        c,
        {
            225716: '+ 32)',
            225718: 'v17 >= 0.0',
            225720: 'v17 <= 0.0',
            225722: 'v15 <= 0.0',
            225756: 'v17 >= 0.0',
            225758: 'v17 <= 0.0',
            225760: 'v15 <= 0.0',
            225793: 'TipIn',
            225795: '534CF0(this, 17, v24',
            225797: '4815B0',
            225798: '403',
            225801: '11B6AA8',
            225823: '2.5',
            225827: '+ 128)',
            225829: 'TipIn',
            225831: 'BALL',
            225833: '17, 1u',
            225842: '1340',
            242405: 'B3B450',
            242406: '0.10000000149011612',
            164086: '1280',
            164087: '0.045',
            164090: '1072',
            164091: '1144',
            164094: '5CE950',
        },
    )
    stores = []
    for pc, op, z in c.asm(0x510240):
        m = re.fullmatch(r'byte ptr \[ebp - 0xd\], (\d+)', z)
        if op == 'mov' and m:
            stores.append((pc, int(m[1])))
    for (_, code), ln in zip(stores, C_ASSIGNMENTS, strict=True):
        witnesses(c, {ln: f'v24 = {code};'})
    return stores


def choices(stores, record):
    lines = [
        '## 方向先看 z，不先看 x',
        '',
        '以下是 `510240`，不是 `5106B0`。分隊看 P+32 是否為零，旗是 `11B6AA8`，就是 [6602 改用末欄或 7](opening-start.md) 的那一個。',
        '方向非零才呼 C.v79，x,z 取自 [角度轉換](opening-angle.md) 再過 `487D60` 的結果。只談有限值。每格列 **子碼 @ 寫點**，另附 TSV 的 C 行。',
        *table('P+32', '6AA8', *CONDITIONS),
    ]
    visited = set()
    for team, flag in product(range(2), repeat=2):
        cells = {}
        for active, x, z in ((0, 0, 0), *((1, x, z) for x, z in product((-1, 0, 1), repeat=2) if x * z == 0)):
            k, code = leaf(active, team, flag, x, z)
            pc, actual = stores[k]
            visited.add(k)
            require(code == actual, f'17:{code} at {pc:X}')
            rule = CONDITIONS[k // 2 % 4] if active else 'noDirection'
            record(
                'opening-tip',
                active,
                team,
                flag,
                x if active else None,
                z if active else None,
                rule,
                f'{pc:X}',
                C_ASSIGNMENTS[k],
                17,
                code,
                *map(compact, speed(active, x, z)),
                '51042F' if active else '51059A',
            )
            if active:
                cells[rule] = f'{code} @ {pc:X}'
        lines.append(row(team, flag, *(cells[r] for r in CONDITIONS)))
    require(visited == set(range(17)), 'all subcode stores')
    lines += [
        '',
        '- z 恰為零才看 x，這時兩隊同式。方向非零時兩個旗值都得 `(3.1f·x,2.5,3.1f·z)`，先對三軸乘，再把 y 換成 2.5。',
        '- 方向為零不是 x=z=0。`51051C` 呼 C.v32，`51051E` 固定 **17:1**，`51059A → 534DC0` 用 `BALL`、`TipIn` 填 C+1612，另組 `(0,6,0)`。這是函式內可見分支，**不是**說 [50FF30 沒按方向時](opening-toss.md) 一定來這裡；那裡另算餘數加 3。',
    ]
    return lines


def clips(idx, motions, record):
    lines = [
        '## 同一個 TipIn，兩種時間',
        '',
        '`510403` 帶實際選中的 17:n 到 `534CF0`。M/F 按[場上 SAP 清單](timelines.md)各查一次，不拿技能預覽的同名段。事件欄用段內 fraction × 總幀數顯示近似幀位置，非事件序號；末兩欄才是秒。',
        *table('n', '呼叫', '選名', '表', '候選', '幀/率', '觸球音鍵', 'TipIn', 'TipOut', 'Q', 'Δt'),
    ]
    samples = []
    for n, group in product((1, 5, 6, 7), 'MF'):
        (choice,) = motions[17, n]
        require(choice.condition == 'direct', '17:n direct')
        (clip,) = idx.get(group, choice.name)
        events = tuple(clip.event_time(key) for key in ('SnTouch', 'TipIn', 'TipOut', 'SnLanding'))
        touch, tip, end, _ = events
        require(all(t is not None for t in events) and tip < end, 'SAP tip events')
        rate = clip.rate
        q, dt, *_ = predict(tip, 0)
        rec = (
            17,
            n,
            f'{choice.va:X}',
            choice.line,
            choice.name,
            group,
            clip.source,
            clip.index,
            clip.frames,
            decimal(rate),
            *map(decimal, events),
            compact(q),
            compact(dt),
            decimal((end - tip) * rate),
        )
        record('opening-tip-clips', *rec)
        lines.append(
            row(
                n,
                rec[2],
                f'`{choice.name}`',
                group,
                clip.key,
                f'{clip.frames}/{rate:g}',
                *(f'{t * rate:.3f}' for t in (touch, tip, end)),
                decimal(q),
                decimal(dt),
            )
        )
        for t in (0, 0.125, 0.5):
            result = predict(tip, t)
            record('opening-tip-prediction', n, group, t, *map(compact, result))
            if group == 'M' and t == 0.125:
                samples.append(row(n, t, *map(compact, result)))
    lines += [
        '',
        '17:6 和 7 兩者的 `TipIn` 都約在 **8/30**。`SnTouch` 分別約在第 9、8 幀；`TipOut` 分別約在第 10、11 幀。**查 TipIn 不能得出離手時刻**。',
        '方向非零：`B3B450` 查事件，`534D70` 加 0.1f、`534D76` 單精度存成 Q；`510408` 又扣同一常數並存成 Δt，不能在單精度運算前直接消去。`511791` 另問同鍵，卻用 Q [算人物位移](opening-touch.md)。',
        '',
        '## 不是直接拿球現在的位置',
        '',
        '方向非零時，`51042F → 4815B0` 在 B+1280 的基礎上加 Δt，用 `t−0.045, t`。這兩個結果各自存成單精度。例取 M 候選，給 B+1280=0.125。',
        *table('n', 'B+1280', 'Q', 'Δt', '前一參數', '後一參數'),
        *samples,
        '',
        '它把 B+1072、+1144 交給 B+1396 所指物件的 v17 及 `5CE950`，傳回三值。於是 [幾何檢查通過時抄到 C+1612](opening-reach.md) 的位置也會再被覆寫。**檢查末參數是 0 仍照算**。',
        '`5105FD` 清 B+1340；`510698` 的三組值是 C+1212、上述方向乘積或 `(0,6,0)`、新 C+1612。續查 [1017 的第四欄如何影響這三組](opening-touch.md)。表：`opening-tip`、`opening-tip-clips`（事件欄為秒）、`opening-tip-prediction`。',
    ]
    return lines


def report(c, idx, motions, record, check):
    stores = verify(c)
    document(
        'tip',
        '17:6 和 17:7：同一刻接觸，差一幀撥出',
        [choices(stores, record), clips(idx, motions, record)],
        check,
    )
