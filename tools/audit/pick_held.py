"""U+44 is both the physical high-bit snapshot and the slot polled by v85(12)."""

from itertools import product
from typing import NamedTuple

from client import instructions, require, row, single, table
from creation_ui import csv, witnesses
from opening_probe import compact
from opening_toss import permitted
from passing_keys import press_s, tick_s
from passing_probe import CHAR, indexed, slots
from pick_probe import document
from step_probe import reals

TABLES = {
    'pick-press': 'example tick dt edge old44 input124 armed129 U3 U9 atPoll gate clear U44 U124 U129 deferred',
    'pick-consume': 'F same kind access U44 canPoll result85 clearU new44 newC2432 release12',
    'pick-taps': 'old128 old129 old124 down new129 new124 U44 result85',
}


class State(NamedTuple):
    u44: int = 0
    timer: float = 0.0
    armed: int = 0


def cycle(state, dt, edges=(), *, inner128=False):
    """Only F != 64, usual path, no other actions. Return v5 positive and v4 negative for ease of reading."""
    held, elapsed, armed = state
    issued, elapsed, armed = tick_s(armed, elapsed, held, single(dt))
    if issued == 12:
        held = 1
    actions = []
    for down in edges:
        if down:
            held = 128
            a, elapsed, armed = press_s(inner128, armed, elapsed)
            inner128 = False
            if a is not None:
                actions.append(a)
        else:
            held = 0
            actions.extend((-12, -30, -25))
    return issued, tuple(actions), State(held, elapsed, armed)


def consume(state, kind, access, can_poll):
    """Assume the independent byte C+2432 starts at 1. v6 still reads U, not that byte."""
    ok = bool(can_poll and access and state.u44)
    if ok and kind == 1:
        return True, state._replace(u44=0), 1, -12
    return ok, state, int(not ok), None


def verify(c):
    slots(c, CHAR, {65: 0x4D6F50, 66: 0x4D75A0, 85: 0x4D4460})
    slots(c, 0x10BA3D8, {3: 0xB2B0C0, 4: 0xB2B2E0, 5: 0xB2B330, 6: 0xB2B380, 9: 0xB2B430})
    instructions(
        c,
        {
            0xA1689F: 'call eax',
            0xA168D0: 'call edx',
            0xA168FC: 'call eax',
            0xA1691B: 'call edx',
            0xA16A70: 'call eax',
            0xB2B0EB: 'movzx edx, byte ptr [ecx + 0x80]',
            0xB2B104: 'fadd dword ptr [ebp + 8]',
            0xB2B10D: 'fstp dword ptr [eax + edx*4 + 0x78]',
            0xB2B11B: 'fcomp qword ptr [0x107ddb8]',
            0xB2B123: 'test ah, 0x41',
            0xB2B126: 'jne 0xb2b183',
            0xB2B130: 'fstp dword ptr [ecx + eax*4 + 0x78]',
            0xB2B13A: 'mov byte ptr [edx + 0x80], 0',
            0xB2B16C: 'movzx ecx, byte ptr [eax + 0x2c]',
            0xB2B172: 'je 0xb2b183',
            0xB2B174: 'push 0xc',
            0xB2B181: 'call edx',
            0xB2BBD8: 'call 0xb2cb60',
            0xB2BC01: 'cmp dword ptr [ecx + 0x1284], 0x40',
            0xB2BC08: 'jne 0xb2bd1e',
            0xB2BD2B: 'and edx, 0x80',
            0xB2BD34: 'mov byte ptr [eax + 0x2c], dl',
            0xB2BD40: 'je 0xb2bd4c',
            0xB2BD45: 'call 0xb2cd40',
            0xB2BD4F: 'call 0xb2cde0',
            0xB2CAFF: 'call 0xb2cb10',
            0xB2CD4A: 'movzx ecx, byte ptr [eax + 0x80]',
            0xB2CD53: 'je 0xb2cd78',
            0xB2CD55: 'push 0x19',
            0xB2CD62: 'call edx',
            0xB2CD6F: 'mov byte ptr [ecx + 0x80], 0',
            0xB2CD7E: 'fcomp qword ptr [0x111e340]',
            0xB2CD89: 'jp 0xb2cda6',
            0xB2CD8E: 'mov byte ptr [eax + 0x81], 1',
            0xB2CD95: 'push 0x1e',
            0xB2CDA2: 'call eax',
            0xB2CDAC: 'fcomp qword ptr [0x107ddb8]',
            0xB2CDB7: 'jp 0xb2cdda',
            0xB2CDB9: 'push 0x1f',
            0xB2CDC6: 'call edx',
            0xB2CDD3: 'mov byte ptr [ecx + 0x81], 0',
            0xB2CDE7: 'push 0xc',
            0xB2CDF4: 'call eax',
            0xB2CDF6: 'push 0x1e',
            0xB2CE03: 'call eax',
            0xB2CE05: 'push 0x19',
            0xB2CE12: 'call eax',
        },
    )
    instructions(
        c,
        {
            0xB2B2E9: 'cmp dword ptr [ebp + 8], 0x3c',
            0xB2B2FD: 'mov byte ptr [eax + 0x20], 0',
            0xB2B301: 'mov dword ptr [ebp - 8], 2',
            0xB2B318: 'call 0x9680f0',
            0xB2B34D: 'mov byte ptr [eax + 0x20], 1',
            0xB2B368: 'call 0x9680f0',
            0xB2B39D: 'movzx eax, byte ptr [eax + 0x20]',
            0xA19EF6: 'call eax',
            0x4D71B6: 'call 0x4a20f0',
            0x4D71C3: 'call 0x4a2160',
            0x4D71D0: 'call 0x4a2180',
            0x4A216A: 'call 0x4a20f0',
            0x4A2102: 'cmp dword ptr [ecx + 0x4f8], 1',
            0x4A2109: 'jne 0x4a214d',
            0x4D780D: 'jmp 0x4d78bf',
            0x4D448A: 'mov edx, dword ptr [ecx + 0x4e8]',
            0x4D4494: 'call 0x581170',
            0x4D449E: 'jne 0x4d44a4',
            0x4D44B8: 'mov eax, dword ptr [edx + 0x3c]',
            0x4D44BB: 'call eax',
            0x4D44CC: 'mov edx, dword ptr [eax + 0x18]',
            0x4D44CF: 'call edx',
            0x4D44D3: 'je 0x4d44d9',
            0x541B6C: 'cmp dword ptr [eax + 0x568], 1',
            0x541B73: 'jne 0x541be9',
            0x541B89: 'mov eax, dword ptr [edx + 0x3c]',
            0x541B8C: 'call eax',
            0x541BA8: 'cmp dword ptr [ebp + 8], 0xc',
            0x541BB8: 'mov eax, dword ptr [edx + 0x10]',
            0x541BBB: 'call eax',
            0x541BE9: 'cmp dword ptr [ebp + 8], 0x3c',
            0x541BFA: 'add eax, dword ptr [ebp + 8]',
            0x541BFD: 'mov byte ptr [eax + 0x974], 0',
            0x4C8811: 'push 0xc',
            0x4C881B: 'mov edx, dword ptr [eax + 0x154]',
            0x4C8821: 'call edx',
            0x4C8828: 'je 0x4c8d63',
            0x4C882E: 'push 0xc',
            0x4C8833: 'call 0x541b60',
        },
    )
    reals(c, {0xB2B11B: single(0.2), 0xB2CD7E: 0, 0xB2CDAC: single(0.2)})
    for a, handler in ((12, 0x4D71B3), (30, 0x4D71C0), (31, 0x4D71CD)):
        require(
            indexed(c, 0xA1A13C, a - 1, 0xA1A1A4) == 0xA19EDC
            and indexed(c, 0x4D74E0, a - 11, 0x4D7568) == handler,
            'S dispatch',
        )
    require(indexed(c, 0x4D78C8, 1, 0x4D78F4) == 0x4D780D, 'release 12')
    witnesses(
        c,
        {
            945846: '44)',
            945847: ', 12)',
            945906: '+ 32)',
            945907: '= 2',
            945909: '9680F0',
            945923: '= 1',
            945935: '+ 32)',
            945998: 'B2CB10',
            946141: '10, 11',
            946186: '44)',
            946188: 'B2CD40',
            946190: 'B2CDE0',
            946719: ', 25)',
            946727: ', 31)',
            946735: ', 30)',
            946742: ', 12)',
            946743: ', 30)',
            946744: ', 25)',
            177027: '1272',
            177043: '4A20F0',
            201061: '581170',
            201064: '24)',
            248183: ', 12)',
            248194: '2420',
            195800: '340)',
            195802: '541B60',
        },
    )


def sequence(record):
    rows = table(
        '例', '步', '實體邊緣', 'v3 交號', 'v9 排號', '測時 U+44', '消耗', '末 U+44', '末 U+124', '末 U+129'
    )
    # Each step ends after the one relevant character poll. No new physical data is introduced between them.
    for name, kind, steps in (
        ('立刻取', 1, ((0.125, 'D', 1), (0.125, '', 0), (0.125, '', 0))),
        ('延一輪', 1, ((0.125, 'D', 0), (0.125, '', 1), (0.125, '', 0))),
        ('等過窗', 1, ((0.125, 'D', 0), (0.1, '', 0), (0.1, '', 0), (0.125, '', 1))),
        ('同批放', 1, ((0.125, 'DU', 1), (0.25, '', 1))),
        ('過窗放', 1, ((0.125, 'D', 0), (0.25, 'U', 1))),
        ('二按', 1, ((0.125, 'D', 1), (0.125, 'UD', 0))),
        ('另一欄', 0, ((0.125, 'D', 1), (0.25, '', 0))),
    ):
        state = State()
        for t, (dt, event, allowed) in enumerate(steps, 1):
            first, rest, poll = cycle(state, dt, (e == 'D' for e in event))
            yes, new, _, deferred = consume(poll, kind, True, allowed)
            record(
                'pick-press',
                name,
                t,
                compact(single(dt)),
                event,
                state.u44,
                compact(state.timer),
                state.armed,
                first or '',
                csv(rest),
                poll.u44,
                allowed,
                int(yes),
                new.u44,
                compact(new.timer),
                new.armed,
                deferred or '',
            )
            rows.append(
                row(
                    name,
                    t,
                    event or '—',
                    first or '—',
                    csv(rest) or '—',
                    poll.u44,
                    int(yes),
                    new.u44,
                    compact(new.timer),
                    new.armed,
                )
            )
            state = new
    return rows


def report(c, record, check):
    verify(c)
    for f, same, kind, held, ready in product((0, 2, 16, 128), range(2), range(3), (0, 1, 128), range(2)):
        access = permitted(f, 0, 0, 1, kind, 0, same)
        yes, new, flag, deferred = consume(State(held), kind, access, ready)
        record(
            'pick-consume',
            f,
            same,
            kind,
            int(access),
            held,
            ready,
            int(yes),
            int(bool(deferred)),
            new.u44,
            flag,
            int(bool(deferred)),
        )
    for inner, armed, t in product(range(2), range(2), (0.0, 0.125, single(0.2), 0.25)):
        # Isolated press, without first expiring a prior timer.
        a, v, b = press_s(inner, armed, t)
        record('pick-taps', inner, armed, compact(t), a or '', b, compact(v), 128, 1)
    document(
        'held',
        '按 S 排 30，為什麼同一輪 v85(12) 已經能過？',
        [
            [
                '## 通知和非零格不是同一件事',
                '',
                '取[正常按鍵路](passing-keys.md)，初值 S，設定 10 或 11 相符，F≠64。Game 先 U.v3(dt)，再 U.v9 取通知，之後才到逐員 C.v62。',
                '',
                '* `B2BD34` **先寫** `U+44=高位`。按下 `B2CD40` 可排 25、30、31 或不排，但它們的 U+32+號都不是 +44。放開 `B2CDE0` 清並排 12、30、25 的放開。',
                '* 改看 [C.v65](step-dispatch.md) 在階段 1 處理通知 30 和 12：都可到 `4A20F0`，開頭查球 1，**不是**球 2 的撲球呼叫。31 另有[撲接快傳](pick-quick.md)。',
                '* 球 2 到 [4C86C0](pick-dive.md) 後，`4C8821` 才問 v85(12)。`4D4494` 過 [581170(P)](opening-toss.md)，`4D44CF` 問 U.v6，取 U+32+12。剛寫的 **128** 也是非零。不必等 U.v3 累過 .2 秒。',
                '* 成立先 `4C8833 → 541B60` 再看距離。C+1384=1：U.v4(12) 清 +44，另排 (2,12)，不回頭重跑前段取列；即使下次交 v66，階段 1 的 12 也是 `4D780D` 直接出。另一支清 C+2432 而不是 U+44。未在此清 U+129。',
            ],
            [
                '## 在哪一步仍非零',
                '',
                '各例都從零開始。D／U 只指 S 的按下／放開，負號表示 v4，v9 欄只列這批實體邊緣新增的通知，沒有列前輪留下的。除「另一欄」取 C+1384=0，其餘取 1；每輪另給能否到此消耗，且 581170 成立。不是假定角色能無限連撲。',
                *sequence(record),
                '',
                '「等過窗」在後兩次 .1 才恰為 .2f，不發；超過才看 +44，仍按才排 12 並置 1。「過窗放」雖排了 12，到 v85 時已清。二按是另給的兩個邊緣，讀到 .125f 才排 31。`pick-consume` 固定非回放、M+136=1、P+944=0、C+2432 初值 1；`pick-taps` 只給按下前的窗值。',
            ],
        ],
        check,
    )
