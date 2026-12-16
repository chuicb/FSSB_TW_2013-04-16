"""Inspect one non-looping slot through its first end threshold, not a wall clock or live callbacks."""

from itertools import product
from typing import NamedTuple

from client import instructions, require, row, single, table
from creation_ui import csv, witnesses
from opening_probe import compact, string
from passing_probe import CHAR, document, slots

TABLES = {
    'passing-notices': 'group no list previous dt clip transition speed start slope20 slope24 threshold event eventStep endStep',
    'passing-ticks': 'group no list previous dt step old afterTransition positiveDt probe end notices',
}


class Window(NamedTuple):
    transition: float
    start: float
    slope20: float
    slope24: float
    threshold: float


class Tick(NamedTuple):
    old: float
    after_transition: float
    positive_dt: float
    probe: float
    end: bool
    notices: tuple[str, ...]


def window(frames, rate, speed, transition, previous, equal):
    """B40A80: new non-looping slot, nonzero rate multiplier and a6 >= 0. Zero offset."""
    require(frames > 1 and rate > 0 and speed > 0 and transition >= 0, 'unsupported slot')
    t = single(transition) if previous and equal else 0
    return Window(
        t,
        single(-1 / frames) if t else 0,
        single(1 / (frames * t)) if t else 0,
        single(rate / frames * speed),
        single(1 - 1 / frames),
    )


def crossed(events, old, new, offset=0):
    """Skip a prefix, then consume a contiguous run in file order (not a sort, nor a filter)."""
    i = 0
    while i < len(events) and events[i].fraction <= old + offset:
        i += 1
    result = []
    while i < len(events) and events[i].fraction <= new + offset:
        result.append(events[i].name)
        i += 1
    return tuple(result)


def advance(w, old, dt, events, silent=False):
    require(dt > 0, 'positive step required')
    used = single(dt)
    probe = old
    after = old
    if old < 0:
        after = single(w.slope20 * used + old)
        if after < 0:
            return Tick(old, after, 0, after, False, ())
        used = single(used * after / (after - old))
        probe = 0
    probe = single(w.slope24 * used + probe)
    end = probe >= w.threshold
    # B41347 precedes B4134B. The local pre-step value is not reset at the zero crossing.
    notices = () if silent else crossed(events, old, probe) + (('AnimEnd',) if end else ())
    return Tick(old, after, used, probe, end, notices)


def trace(w, dt, events):
    old = w.start
    # Bound these short probes even on malformed inputs. Do not feed the callback or residual dt back.
    for _ in range(128):
        t = advance(w, old, dt, events)
        yield t
        if t.end:
            return
        old = t.probe
    raise ValueError('end threshold not reached in sample')


def verify(c):
    slots(c, CHAR, {23: 0xB40EC0, 25: 0x52EF50, 26: 0xB40A80, 62: 0x484EC0, 63: 0x486410})
    instructions(
        c,
        {
            0x485258: 'cmp dword ptr [ecx + 0x604], 0',
            0x48525F: 'jne 0x485266',
            0x485261: 'jmp 0x486323',
            0x485267: 'fld dword ptr [ebp + 8]',
            0x485273: 'call 0xb40ec0',
            0x485278: 'push 0',
            0x485280: 'call 0xb41540',
            0x48529A: 'mov edx, dword ptr [eax + 0xfc]',
            0x4852A0: 'call edx',
            0x48543F: 'call 0x4d18a0',
            0x4854D1: 'call 0x4d18a0',
            0x105D833: 'push 0x107f5d4',
            0x105D838: 'mov ecx, 0x11ed788',
            0x105D83D: 'call 0xb323e0',
            0xB40A97: 'imul eax, eax, 0x58',
            0xB40A9D: 'lea edx, [ecx + eax + 0x114]',
            0xB40AAA: 'cmp dword ptr [eax], 0',
            0xB40AAD: 'je 0xb40acf',
            0xB40AB2: 'mov edx, dword ptr [ecx + 0x3d8]',
            0xB40ABE: 'mov ecx, dword ptr [eax + 0x80]',
            0xB40ACA: 'cmp edx, dword ptr [ebp - 0x10]',
            0xB40ACD: 'je 0xb40ad4',
            0xB40ACF: 'fldz',
            0xB40AD1: 'fstp dword ptr [ebp + 0x18]',
            0xB40ADA: 'fstp dword ptr [eax + 0x40]',
            0xB40AE3: 'je 0xb40b14',
            0xB40B14: 'fld dword ptr [ebp + 0x14]',
            0xB40B20: 'jp 0xb40bbf',
            0xB40BC5: 'mov dword ptr [eax], ecx',
            0xB40BD9: 'mov eax, dword ptr [edx + 0xc]',
            0xB40BDC: 'mov dword ptr [ecx + 8], eax',
            0xB40BE2: 'fild dword ptr [ecx + 8]',
            0xB40BE7: 'fdivrp st(1)',
            0xB40BEB: 'fsubrp st(1)',
            0xB40BF0: 'fstp dword ptr [edx + 0xc]',
            0xB40BF6: 'mov ecx, dword ptr [eax + 0x30]',
            0xB40C00: 'je 0xb40c16',
            0xB40C05: 'movzx eax, byte ptr [edx + 0x25]',
            0xB40C0B: 'jne 0xb40c16',
            0xB40C23: 'mov byte ptr [ecx + 0x1c], dl',
            0xB40C2C: 'mov byte ptr [eax + 0x10], cl',
            0xB40C3E: 'jp 0xb40c9c',
        },
    )
    instructions(
        c,
        {
            0xB40C9C: 'fld dword ptr [ebp + 0x18]',
            0xB40CAA: 'jne 0xb40cfa',
            0xB40CB2: 'fmul dword ptr [ebp + 0x18]',
            0xB40CB7: 'fdivrp st(1)',
            0xB40CBC: 'fstp dword ptr [eax + 0x14]',
            0xB40CC8: 'fdivr dword ptr [edx + 8]',
            0xB40CCB: 'fmul dword ptr [ebp + 0x14]',
            0xB40CD1: 'fstp dword ptr [eax + 0x18]',
            0xB40CDA: 'fdivr qword ptr [0x111e378]',
            0xB40CF2: 'fstp dword ptr [eax + 0x38]',
            0xB40CFA: 'fld dword ptr [ebp + 0x18]',
            0xB40CFD: 'fld qword ptr [0x111e378]',
            0xB40D0A: 'jp 0xb40e04',
            0xB40E09: 'fstp dword ptr [edx + 0x14]',
            0xB40E15: 'fdivr dword ptr [ecx + 8]',
            0xB40E18: 'fmul dword ptr [ebp + 0x14]',
            0xB40E1E: 'fstp dword ptr [edx + 0x18]',
            0xB40E26: 'fstp dword ptr [eax + 0x38]',
            0xB40ED5: 'mov ecx, dword ptr [eax + 0x80]',
            0xB40EE2: 'jne 0xb40ee9',
            0xB40EE4: 'jmp 0xb4152f',
            0xB410AC: 'cmp dword ptr [ebp - 0x14], 8',
            0xB410B9: 'imul edx, edx, 0x58',
            0xB410C2: 'cmp dword ptr [eax + edx + 0x114], 0',
            0xB410DC: 'lea eax, [edx + ecx + 0x114]',
            0xB410FA: 'jne 0xb4152a',
            0xB41103: 'fld dword ptr [ecx + 0x38]',
            0xB41106: 'fstp dword ptr [ebp - 0x20]',
            0xB411C5: 'jne 0xb41483',
            0xB41486: 'fld dword ptr [ecx + 0x14]',
            0xB41489: 'fmul dword ptr [ebp - 0x18]',
            0xB4148F: 'fadd dword ptr [edx + 0x38]',
            0xB41495: 'fstp dword ptr [eax + 0x38]',
            0xB414A9: 'jne 0xb41520',
            0xB414B1: 'fmul dword ptr [edx + 0x38]',
            0xB414BA: 'fsub dword ptr [ebp - 0x20]',
            0xB414BD: 'fdivp st(1)',
            0xB414BF: 'fstp dword ptr [ebp - 0x18]',
            0xB414C7: 'fstp dword ptr [ecx + 0x38]',
            0xB414D9: 'jp 0xb41519',
            0xB41519: 'jmp 0xb411cb',
        },
    )
    instructions(
        c,
        {
            0xB411CE: 'fld dword ptr [edx + 0x18]',
            0xB411DC: 'jne 0xb411f5',
            0xB411E4: 'fmul dword ptr [ebp - 0x18]',
            0xB411EA: 'fadd dword ptr [ecx + 0x38]',
            0xB411F0: 'fstp dword ptr [edx + 0x38]',
            0xB41275: 'movzx edx, byte ptr [ecx + 0x1c]',
            0xB4127B: 'je 0xb4134b',
            0xB412AF: 'fld dword ptr [ebp - 0x20]',
            0xB412B5: 'fadd dword ptr [eax + 0x40]',
            0xB412C7: 'test ah, 0x41',
            0xB412CA: 'jne 0xb412ce',
            0xB412FD: 'fld dword ptr [eax + 0x38]',
            0xB41303: 'fadd dword ptr [ecx + 0x40]',
            0xB4130F: 'test ah, 0x41',
            0xB41312: 'jne 0xb41316',
            0xB4132F: 'mov ecx, dword ptr [0x11ed7b0]',
            0xB41344: 'mov edx, dword ptr [eax + 0x64]',
            0xB41347: 'call edx',
            0xB41349: 'jmp 0xb412d2',
            0xB4134E: 'fld dword ptr [eax + 0x38]',
            0xB41354: 'fld dword ptr [ecx + 0xc]',
            0xB4135B: 'test ah, 0x41',
            0xB4135E: 'jne 0xb4136a',
            0xB41373: 'je 0xb4140d',
            0xB41412: 'fstp dword ptr [ecx + 0x40]',
            0xB4143B: 'fstp dword ptr [edx + 0x38]',
            0xB41443: 'fstp dword ptr [ecx + 0x18]',
            0xB41449: 'movzx eax, byte ptr [edx + 0x25]',
            0xB4144F: 'jne 0xb4147e',
            0xB41456: 'fstp dword ptr [ecx + 0x54]',
            0xB41460: 'push 0x11ed788',
            0xB41465: 'mov eax, dword ptr [0x11ed7b0]',
            0xB41479: 'mov eax, dword ptr [edx + 0x64]',
            0xB4147C: 'call eax',
        },
    )
    witnesses(
        c,
        {
            165737: '1540',
            165739: 'B40EC0',
            165740: 'B41540',
            165741: '252',
            956806: '984',
            956840: '1.0 - 1.0',
            956841: '313',
            956898: 'a6',
            956899: 'a5',
            957003: '88 * j',
            957030: '- v26',
            957057: '* v28',
            957063: '<=',
            957068: '>',
            957079: '<=',
            957109: '37',
            957115: '11ED788',
            1964025: '"AnimEnd"',
        },
    )
    require(string(c, 0x105D833) == 'AnimEnd', 'automatic notification')


def report(c, projections, record, check):
    verify(c)
    rows = []
    for (g, n, tag), p in projections.items():
        clip = p.playing
        for previous, dt in product((0, 1), (0.0625, 0.125)):
            w = window(clip.frames, clip.rate, p.speed, p.transition, previous, True)
            ticks = list(trace(w, dt, clip.events))
            seq = tuple(k for t in ticks for k in t.notices)
            require(seq == tuple(e.name for e in clip.events) + ('AnimEnd',), f'one sweep {clip.key}')
            hit = next(i for i, t in enumerate(ticks, 1) if p.event in t.notices)
            key = (g, n, tag, previous, dt)
            record(
                'passing-notices',
                *key,
                clip.key,
                compact(w.transition),
                compact(p.speed),
                *map(compact, w[1:]),
                p.event,
                hit,
                len(ticks),
            )
            for i, t in enumerate(ticks, 1):
                record('passing-ticks', *key, i, *map(compact, t[:4]), int(t.end), csv(t.notices))
            if (g, n) in ((7, 10), (9, 51)) or (g, n, tag) == (7, 1, 'M'):
                rows.append(
                    row(
                        f'{g}:{n}',
                        tag,
                        previous,
                        dt,
                        compact(w.transition),
                        hit,
                        len(ticks),
                        csv(ticks[hit - 1].notices),
                    )
                )
    document(
        'notices',
        '動作交付之後：事件通知和片尾各落在哪一輪？',
        [
            [
                '## 這一輪先處理的是已掛的動作',
                '',
                '沿 `1082624` 的 `484EC0`，走到 `485258` 時 C+1540 若是 0 會跳尾；否則先 **直呼** `B40EC0(dt) → B41540(0)`，`4852A0` 才呼 v63 [建表](passing-marks.md)。再後面才可能進[按鍵處理](passing-inputs.md)。同一角色在後段交付的新動作，不能倒回這次 `485273` 用掉 dt。這個順序不能替另一個角色或球排時。',
                '',
                '本文取[末筆假設](passing-playback.md)送入 v26 `B40A80`，只看槽 0、倍率為正、超過一幀、不循環、偏移為 0。播放紀錄 A=`C+276+88×槽`。假定 C+128 非零、+984 等於 +128、A+37=0，其他槽、延後項、回呼不改本紀錄；在首次達到片尾門檻時止步。',
            ],
            [
                '## 三個容易當成同一個時間的數字',
                '',
                '1. **查時**：`534CF0` 的約 0.1 是加在查詢結果上的秒數。`AnimEnd` 若經它查，原值為幀數除以 rate。',
                '2. **過渡**：v11 傳下來的參數 t 可以是 0 或約 0.1，原本沒段或 C+984≠C+128 時 `B40ACF` 還會清成 0。設 f 為幀數。t&gt;0 則 A+56 從 `−1/f` 起，斜率 A+20 為 `1/(f×t)`。過零只把該輪剩餘時間交正段（`B414AB…C7`）。t=0 則從零起。',
                '3. **通知**：正段用 A+24=`rate/f × 倍率`。先依[檔序](court-events.md)掃事件，跳過 ≤ 舊值的前綴，遇到首個 &gt; 新值就停；過零那輪舊值仍是負數。之後才比較片尾門 A+12=`1−1/f`。達門後不循環支將進度收回門值、速度清零，`B4147C` 可送 `AnimEnd`，**不要求檔內有這個鍵**。A+37 非零會抑制本例的檔內和片尾通知。',
            ],
            [
                '## 每段各自起算',
                '',
                '輪號從首次更新此段算 1。`previous` 只改原槽有無段。入指 `PassIn`，出指 `PassOut`。保留存回 float 的位置，假定所有通知只作記錄，不在回呼中換段。',
                *table('組:號', '清單', 'previous', 'dt', '有效 t', '出／入輪', '片尾輪', '出／入同輪的通知'),
                *rows,
                '',
                '* `7:1` 共四幀，片尾門為 0.75。無過渡且 dt=0.125，首輪先見 `PassIn` 和 `SnCatch`，再見 `AnimEnd`，即使 0.125 還小於查時的原值 4/30。',
                '* `7:10` 的 F 在相同比例先列 `SnCatch` 再列 `PassIn`；M 的 `SnCatch` 反在後面。事件落同一輪也不能交換。',
                '* `passing-ticks.tsv` 的 `probe` 是收回門值**之前**的比較值；`positiveDt` 是給正段的步長。`passing-notices.tsv` 的 `eventStep` 是檔內指定鍵，不是[接者套用待播的那一輪](passing-receiver.md)。後續分支要另看[球權](passing-events.md)及[片尾](passing-finish.md)。',
            ],
        ],
        check,
    )
