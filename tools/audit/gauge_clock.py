"""Compare normal Game ticks, local scoring and v58. Elapsed time and active state are separate stores."""

from itertools import product
from typing import NamedTuple

from assist_probe import display
from client import instructions, require, row, single, table
from creation_ui import csv, witnesses
from gauge_events import block, contact
from gauge_meter import Meter
from gauge_probe import document
from gauge_relay import View
from opening_probe import slot
from passing_probe import hx, slots
from passing_ranges import neighbor
from steal_probe import number
from step_probe import reals

TABLES = {
    'gauge-expire': 'dt step old at60 probe ask after oldPart nextPart',
    'gauge-tick': 'enabled phase tier before dt advanced probe ask after part visible',
    'gauge-clear': 'event tier branch local before askSite after tierAfter',
    'gauge-minute': 'step event phase before tier was visibleBefore plus ask after active part visible',
}


class Tick(NamedTuple):
    probe: float | None
    ask: bool
    after: float


def tick(t, tier, dt, *, phase=1, enabled=True):
    t = single(t)
    if not enabled or phase != 1 or tier != 3:
        return Tick(None, False, t)
    probe = single(t + single(dt))
    return Tick(probe, probe > 60, 0.0 if probe > 60 else probe)


def goal(t, tier, local, *, enabled=True):
    """6603 in its read arm. Not conditional on a match with the effect byte from that event."""
    t = single(t)
    if enabled and local:
        if tier in (1, 2):
            return t, True
        if tier == 3:
            t = single(t + (60 - t) * single(0.1))
    return t, False


def timer(t, tier):
    # 68F270 -> v67(6AB6A0). Sprite suffix is loop index + 1, not index.
    part = int(single(t)) // 10 if tier == 3 else -1
    return part, tuple(i + 1 for i in range(6) if part != -1 and i >= part)


def expiry(dt):
    require(single(dt) > 0, 'positive dt')
    t = 0.0
    for step in range(1, 10001):
        result = tick(t, 3, dt)
        if result.ask:
            return step, t, result
        t = result.after
    raise ValueError('no threshold crossing in example')


def clear(event, t, tier, local):
    """A4 on. Inputs are the local predicates at that site, not a shared test for all events."""
    if event == '6603':
        t, request = goal(t, tier, local)
        return ('581290', 0xA35A22 if request else None, t)
    if event == '到期不等':
        return ('5813C0', 0x4E5868 if local and tier in (1, 2) else None, t)
    if event == '被封':
        return ('581170', 0x50D058 if block(7, not local, local, False, tier)[1] else None, t)
    if event == '碰撞117':
        return ('5813C0', 0x4DCF4D if contact(local, not local, 11, 117, 1, 1, 4, 3)[1] else None, t)
    if event == '超時':
        # Not a 581xxx check; tied to the current meter and M+104. No nonlocal variant.
        require(local, 'only local v3 clock')
        r = tick(t, tier, 0.125)
        return ('5807D0', 0xA16A19 if r.ask else None, r.after)
    require(event == '到期相等', 'example event')
    return ('—', None, t)


def verify(c):
    slot(c, 'Game', 3, 0xA15760)
    slot(c, 'Game', 96, 0xA35800)
    slots(c, c.vt['CInterfaceLayer_Game'], {66: 0x68F270, 67: 0x6AB6A0})
    instructions(
        c,
        {
            0xA0CD2C: 'fldz',
            0xA0CD2E: 'fstp dword ptr [ecx + 0x3f0]',
            0xA16960: 'call 0x549ca0',
            0xA1697A: 'cmp dword ptr [ebp - 0x142c4], 0',
            0xA16981: 'je 0xa16a29',
            0xA1698D: 'cmp dword ptr [eax + 0x80], 1',
            0xA16994: 'jne 0xa16a29',
            0xA1699A: 'call 0x549ca0',
            0xA169BD: 'xor ecx, dword ptr [ebp - 0x142d0]',
            0xA169C3: 'cmp ecx, 3',
            0xA169C6: 'jne 0xa16a29',
            0xA169CE: 'fld dword ptr [edx + 0x3f0]',
            0xA169D4: 'fadd dword ptr [ebp + 8]',
            0xA169DD: 'fstp dword ptr [eax + 0x3f0]',
            0xA169E9: 'fld dword ptr [ecx + 0x3f0]',
            0xA169EF: 'fcomp qword ptr [0x107e4a8]',
            0xA169F7: 'test ah, 0x41',
            0xA169FA: 'jne 0xa16a29',
            0xA169FF: 'call 0x5807d0',
            0xA16A13: 'mov edx, dword ptr [eax + 0xe8]',
            0xA16A19: 'call edx',
            0xA16A21: 'fldz',
            0xA16A23: 'fstp dword ptr [eax + 0x3f0]',
            0xA16A70: 'call eax',
            0xA35967: 'call 0x549ca0',
            0xA35981: 'cmp dword ptr [ebp - 0x205c], 0',
            0xA35988: 'je 0xa35a84',
            0xA3599B: 'call 0x581290',
            0xA359A5: 'je 0xa35a84',
            0xA359BC: 'mov ecx, dword ptr [eax + 0x54]',
            0xA359CB: 'mov eax, dword ptr [edx + 0x3c]',
            0xA359CE: 'xor eax, dword ptr [ebp - 0x2068]',
            0xA359D4: 'cmp eax, 2',
            0xA359D7: 'je 0xa35a07',
            0xA359FC: 'xor ecx, dword ptr [ebp - 0x2078]',
            0xA35A02: 'cmp ecx, 1',
            0xA35A05: 'jne 0xa35a26',
            0xA35A1C: 'mov eax, dword ptr [edx + 0xe8]',
            0xA35A22: 'call eax',
            0xA35A24: 'jmp 0xa35a84',
            0xA35A49: 'xor ecx, dword ptr [ebp - 0x2088]',
            0xA35A4F: 'cmp ecx, 3',
            0xA35A52: 'jne 0xa35a84',
            0xA35A5A: 'fld dword ptr [edx + 0x3f0]',
            0xA35A60: 'fsubr qword ptr [0x107e4a8]',
            0xA35A66: 'fmul qword ptr [0x107dda8]',
            0xA35A72: 'fadd dword ptr [eax + 0x3f0]',
            0xA35A7E: 'fstp dword ptr [ecx + 0x3f0]',
            0xA35DC2: 'mov dword ptr [ecx + 0x80], 5',
            0x4E57BC: 'call 0xa37650',
            0x4E57E2: 'je 0x4e587d',
            0x4E57F1: 'call 0x438e30',
            0x4E5825: 'cmp dword ptr [ebp - 0x4098], 2',
            0x4E582C: 'je 0x4e5837',
            0x4E582E: 'cmp dword ptr [ebp - 0x4098], 1',
            0x4E5835: 'jne 0x4e586a',
            0x4E583D: 'mov ecx, dword ptr [eax + 0x4e8]',
            0x4E5862: 'mov eax, dword ptr [edx + 0xe8]',
            0x4E5868: 'call eax',
            0x4DCF4D: 'call eax',
            0x50D058: 'call eax',
            0xA38EA7: 'push 0',
            0xA38EBB: 'call eax',
            0x68F57E: 'cmp dword ptr [ebp - 4], 3',
            0x68F582: 'jne 0x68f680',
            0x68F5BA: 'cmp dword ptr [eax + 0x1284], 0x10',
            0x68F5C1: 'jne 0x68f602',
            0x68F5E8: 'push 3',
            0x68F5F8: 'mov eax, dword ptr [edx + 0x28]',
            0x68F5FB: 'call eax',
            0x68F627: 'push 1',
            0x68F637: 'mov eax, dword ptr [edx + 0x28]',
            0x68F63A: 'call eax',
            0x68F642: 'fld dword ptr [ecx + 0x3f0]',
            0x68F648: 'fstp dword ptr [ebp - 0x50]',
            0x68F64E: 'call 0xfe0cf0',
            0x68F65A: 'mov ecx, 0xa',
            0x68F65F: 'idiv ecx',
            0x68F676: 'mov eax, dword ptr [edx + 0x10c]',
            0x68F67C: 'call eax',
            0x68F680: 'push -1',
            0x68F690: 'mov eax, dword ptr [edx + 0x10c]',
            0x68F696: 'call eax',
            0x6AB6A9: 'cmp dword ptr [ebp + 8], -1',
            0x6AB6AD: 'jne 0x6ab710',
            0x6AB6AF: 'push 0',
            0x6AB6B4: 'mov ecx, dword ptr [eax + 0x344]',
            0x6AB6DE: 'cmp dword ptr [ebp - 4], 6',
            0x6AB6E4: 'push 0',
            0x6AB6EC: 'mov ecx, dword ptr [eax + edx*4 + 0x348]',
            0x6AB710: 'push 1',
            0x6AB715: 'mov ecx, dword ptr [eax + 0x344]',
            0x6AB73F: 'cmp dword ptr [ebp - 8], 6',
            0x6AB748: 'cmp edx, dword ptr [ebp + 8]',
            0x6AB74B: 'jge 0x6ab772',
            0x6AB74D: 'push 0',
            0x6AB755: 'mov edx, dword ptr [ecx + eax*4 + 0x348]',
            0x6AB772: 'push 1',
            0x6AB77A: 'mov eax, dword ptr [edx + ecx*4 + 0x348]',
        },
    )
    reals(c, {0xA169EF: 60, 0xA35A60: 60, 0xA35A66: single(0.1)})
    witnesses(
        c,
        {
            818498: '+ 1008) + a3',
            818499: '+ 1008) > 60.0',
            818505: '+ 1008) = 0.0',
            831203: '0.10000000149011612',
            831264: '+ 128) = 5',
            410149: 'v33 / 10',
            423660: 'j >= a2',
            204902: '+ 232',
            224394: '+ 232',
            208080: '+ 232',
            831197: '+ 232',
        },
    )


def minute(record):
    state = View(Meter(87, 3), 49.875)
    rows = table('步', '事件', '階段', '原秒', '問清', '新秒', '作用', '段', '亮幾件')
    for step, event in enumerate(('推', '得分', '停', *(['推'] * 75), '確認'), 1):
        phase = 5 if event in ('得分', '停') else 1
        old = state
        request = False
        if event == '確認':
            state = old.apply(1045, 2, 0, local=True)
        elif event == '得分':
            t, request = goal(old.elapsed, old.meter.tier, True)
            state = old._replace(elapsed=t)
        h = tick(state.elapsed, state.meter.tier, 0.125, phase=phase)
        state = state._replace(elapsed=h.after)
        prev, first = timer(old.elapsed, old.meter.tier)
        part, visible = timer(h.after, state.meter.tier)
        signal = 0 if request or h.ask else None
        record(
            'gauge-minute',
            step,
            event,
            phase,
            number(old.elapsed),
            old.meter.tier,
            prev,
            csv(first),
            number(h.probe),
            signal,
            number(h.after),
            state.meter.tier,
            part,
            csv(visible),
        )
        if step <= 4 or step >= 74:
            rows.append(
                row(
                    step,
                    event,
                    phase,
                    number(old.elapsed),
                    display(signal),
                    number(h.after),
                    state.meter.tier,
                    part,
                    len(visible),
                )
            )
    return rows


def report(c, record, check):
    verify(c)
    limits = table('給 dt', '首次問清步', '上一步', '這次存回再比', '清後')
    for dt in (0.125, 0.0625, 0.1, 0.05, 0.025, 1 / 30, 1 / 60, 0.01):
        step, old, t = expiry(dt)
        record(
            'gauge-expire',
            number(dt),
            step,
            number(old),
            int(old == 60),
            number(t.probe),
            int(t.ask),
            number(t.after),
            timer(old, 3)[0],
            timer(t.after, 3)[0],
        )
        limits.append(row(number(dt), step, number(old), number(t.probe), number(t.after)))
    for on, phase, tier, x, dt in product(
        range(2), (1, 4, 5), range(4), (*range(0, 60, 10), 59.875, 60), (0.125, 0.1)
    ):
        for shift in (-1, 0, 1) if x else (0,):
            start = neighbor(x, shift) if x else 0
            mark = tick(start, tier, dt, phase=phase, enabled=on)
            part, pieces = timer(mark.after, tier) if on else (None, ())
            record(
                'gauge-tick',
                on,
                phase,
                tier,
                number(start),
                number(dt),
                int(mark.probe is not None),
                number(mark.probe),
                int(mark.ask),
                number(mark.after),
                part,
                csv(pieces),
            )
    clears = table('事件', '看誰', '作用 0', '作用 1', '作用 2', '作用 3')
    for event in ('到期相等', '6603', '到期不等', '被封', '碰撞117', '超時'):
        cells = []
        for tier, local in product(range(4), (1,) if event == '超時' else (0, 1)):
            start = 60 if event == '超時' else 50
            kind, call, after = clear(event, start, tier, local)
            record('gauge-clear', event, tier, kind, local, start, hx(call), number(after), tier)
            if local:
                cells.append(hx(call) or (f'→ {number(after)} 秒' if start != after else '—'))
        clears.append(row(event, kind, *cells))
    document(
        'clock',
        '作用 3 的鐘：剛好六十秒沒有問清',
        [
            [
                '## 五個問清例，不是按鍵清除',
                '',
                'A4 開，列出各支的 `L.v58(鍵)` 呼點。這會交 v59(鍵,0)，與 [541B60 清 43](gauge-space.md) 不同。「—」僅指這一小段不問。表內給對應本機判斷通過；「超時」給 L+128=1、60 再加 .125，其餘從 50 秒比較。',
                *clears,
                '',
                '* `4E4270` 不等臂可先問 6702(第二欄 0)、再取索引 2、再問清。相等臂的 6702 本身不清，**若**後來有 [6603](gauge-points.md) 才另看本機鍵與當時作用。不是看第八欄。',
                '* 被封取 [50CEC0](gauge-events.md) 的 a5=7 且投者列本機。碰撞取本人原 11:117（118 亦可），連作用 0 都能問。五例只列給定呼點，不宣稱窮舉所有間接呼叫。',
                '* 確認 1045 的本機支才用 `438F20` 改作用並清 L1008；下節的超時在發問後也會**先清時間**。表中 `tierAfter` 假設中間沒有同時套入回覆。',
            ],
            [
                '## 作用 3，首次越界',
                '',
                '只算 Game `A16960…A16A23`。在讀鍵後、逐員更新前。A4 開、階段 1、作用 3，才存 `t=f(L1008+dt)` 後比較 `t>60`；真則 `5807D0` 取 M+104 問清，寫 0。起點 0，每步給同一個正 float。',
                *limits,
                '',
                '例 .025 預期除法 2400，實際第 2400 次存回已經大於 60；.125 則恰 60 **還要一次**。`gauge-tick` 的秒數是獨立給值，包含正 float 上下鄰點，A4 關不呼畫面，段欄空。PlayGround.v3 不借這一段計時。',
            ],
            [
                '## 自己得分不是重設成六十秒',
                '',
                '取 `A35800` 有讀、鍵是本機、作用仍 3。`A35A5A…7E` 做 `f(t + (60−t) × 0.10000000149011612)`，不是減掉原 60 的一成。它末尾設 L128=5，若此步之後看階段仍是 5，連正常的 .125 都不加。',
                '',
                '示範從 49.875 起，第 2 步在正常加秒前已處理自己得分，第 3 步仍是 5，**另給**第 4 步回到 1。每步取 .125。直到第 79 步才給本機確認 0。',
                *minute(record),
                '',
                '作用 3 時，畫面先查邏輯層（F 恰 16 給 3，否則給 1），`68F642` 取其 +1008，先截整、再除 10，交 v67。作用非 3 送 −1，`6AB6A0` 關底和六件；其餘開底，以零起 j≥段為亮。60 時底在、全六件滅；過 60 後若時間已回零但作用未改，六件又全亮。這只是[給定畫面更新點](gauge-hud.md)，不是保證某幀可見。',
            ],
        ],
        check,
    )
