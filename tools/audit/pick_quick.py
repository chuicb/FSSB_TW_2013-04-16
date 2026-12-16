"""Two independent clocks and one input queue. Request 1041 is not the later pass request."""

from itertools import product
from typing import NamedTuple

from client import instructions, require, row, single, table
from creation_ui import csv, witnesses
from opening_probe import compact, direct, slot
from passing_keys import tick_s
from passing_probe import CHAR, indexed, literal, slots
from passing_ranges import neighbor
from pick_apply import action
from pick_held import State, consume, cycle
from pick_pop import route
from pick_probe import document

TABLES = {
    'pick-quick-sites': 'target caller callVA',
    'pick-quick': 'group no role S63 P836 C1524 C1880 access found reach4A2180 reach4C8D70 clear30_31 lookup v27',
    'pick-windows': 'label diveDt nextDt no role C1764 U124before U129before afterDown U44after C1880 issue31 clear30_31 v27 noIf1041',
    'pick-double': 'deltaU deltaC U124 C1880 down v27',
    'pick-order': 'old no1013 fourth ops step op C1764in third C1509 C1764out award',
}
LIMIT = single(0.2)


class Quick(NamedTuple):
    entered: bool
    skill: bool
    clear: bool
    lookup: bool
    send: bool


def quick(
    group,
    no,
    role,
    s63,
    elapsed,
    *,
    notification=31,
    phase=1,
    blocked=False,
    pending=0,
    access=True,
    found=True,
):
    """Given C.v65, no intervening changes between the two checks of C+1500."""
    start = notification == 31 and phase == 1 and not blocked and pending not in (42, 43)
    skill = bool(start and group == 23 and 1 <= role <= 3 and s63)
    clear = skill and no in (4, 5, 6) and single(elapsed) < LIMIT
    look = bool(clear and access)
    return Quick(start, skill, clear, look, bool(look and found))


def double(first_dt, next_dt, no, role):
    """Two edges at U.v9 of the second round. C.v62 reached 4E2710 only once so far."""
    _, actions, after = cycle(State(), first_dt, (True,))
    ok, after, _, _ = consume(after, 1, True, True)
    require(actions == (30,) and ok, 'first S')
    _, u, armed = tick_s(after.armed, after.timer, after.u44, single(next_dt))
    _, edges, second = cycle(after, next_dt, (False, True))
    n = edges[-1]
    elapsed = single(first_dt)
    return u, armed, n, second.u44, elapsed, quick(23, no, role, True, elapsed, notification=n)


def ordered(flag, n, x, ops):
    """Already queued; intentionally say nothing about whether these orders can occur on the wire."""
    for op in ops:
        require(op in (1013, 1041), 'group 23 operation')
        number = n if op == 1013 else 9
        third = route('Game', 1, 0, True, number, x if op == 1013 else None, flag)[3]
        result = action(number, third, flag)
        yield op, flag, third, result.no, result.flag, int(result.award)
        flag = result.flag


def verify(c, record):
    slots(c, CHAR, {65: 0x4D6F50, 66: 0x4D75A0})
    slot(c, 'Game', 15, 0xA19E20)
    slot(c, 'Game', 27, 0xA1BA90)
    direct(c, 'pick-quick-sites', {0x4A2180: (0x4D71D0,), 0x4C8D70: (0x4A21DC,), 0x4A21F0: (0x4C8DDD,)}, record)
    require(
        indexed(c, 0xA1A13C, 30, 0xA1A1A4) == 0xA19EDC and indexed(c, 0x4D74E0, 20, 0x4D7568) == 0x4D71CD,
        '31 down',
    )
    for n in (30, 31):
        require(indexed(c, 0x4D78C8, n - 11, 0x4D78F4) == 0x4D77D4, '30/31 up')
    for pc in (0xB2B11B, 0xB2CDAC, 0x4C8DB9):
        require(literal(c, pc) == ('fcomp', 0x107DDB8, 'd', LIMIT), 'two clocks')
    instructions(
        c,
        {
            0xA16869: 'call eax',
            0xA1689F: 'call eax',
            0xA168D0: 'call edx',
            0xA168FC: 'call eax',
            0xA16A70: 'call eax',
            0xB2B11B: 'fcomp qword ptr [0x107ddb8]',
            0xB2B123: 'test ah, 0x41',
            0xB2B126: 'jne 0xb2b183',
            0xB2CDA9: 'fld dword ptr [ecx + 0x7c]',
            0xB2CDAC: 'fcomp qword ptr [0x107ddb8]',
            0xB2CDB4: 'test ah, 0x41',
            0xB2CDB7: 'jp 0xb2cdda',
            0xB2CDB9: 'push 0x1f',
            0xB2CDC3: 'mov edx, dword ptr [eax + 0x14]',
            0xB2CDC6: 'call edx',
            0xB2CDCD: 'fstp dword ptr [eax + 0x7c]',
            0xB2CDD3: 'mov byte ptr [ecx + 0x81], 0',
            0xA19E8E: 'mov dl, byte ptr [ecx + 0x144]',
            0xA19E9D: 'je 0xa19ea4',
            0xA19EBF: 'sub edx, 1',
            0xA19EC5: 'cmp dword ptr [ebp - 0x1c], 0x2e',
            0xA19ECE: 'movzx ecx, byte ptr [eax + 0xa1a1a4]',
            0xA19ED5: 'jmp dword ptr [ecx*4 + 0xa1a13c]',
            0xA19EDC: 'mov edx, dword ptr [ebp + 8]',
            0xA19EDF: 'push edx',
            0xA19EF0: 'mov eax, dword ptr [edx + 0x104]',
            0xA19EF6: 'call eax',
            0x4D6F70: 'movzx edx, byte ptr [ecx + 0x344]',
            0x4D6F79: 'je 0x4d6f80',
            0x4D70D1: 'cmp dword ptr [eax + 0x80], 1',
            0x4D70D8: 'jne 0x4d7445',
            0x4D7115: 'call 0x486f40',
            0x4D711D: 'cmp dword ptr [eax + 0x5f4], 0x2a',
            0x4D7124: 'je 0x4d7132',
            0x4D7129: 'cmp dword ptr [ecx + 0x5f4], 0x2b',
            0x4D7130: 'jne 0x4d7137',
            0x4D7132: 'jmp 0x4d7445',
            0x4D7140: 'sub eax, 0xb',
            0x4D7146: 'cmp dword ptr [ebp - 0x28], 0x30',
            0x4D714F: 'movzx edx, byte ptr [ecx + 0x4d7568]',
            0x4D7156: 'jmp dword ptr [edx*4 + 0x4d74e0]',
            0x4D71D0: 'call 0x4a2180',
            0x4D77B7: 'sub eax, 0xb',
            0x4D77BD: 'cmp dword ptr [ebp - 8], 0x20',
            0x4D77C6: 'movzx edx, byte ptr [ecx + 0x4d78f4]',
            0x4D77CD: 'jmp dword ptr [edx*4 + 0x4d78c8]',
            0x4D77DB: 'call 0x4ca840',
            0x4A2192: 'movzx edx, byte ptr [ecx + 0x344]',
            0x4A219B: 'je 0x4a219f',
            0x4A21A2: 'cmp dword ptr [eax + 0x5dc], 0x17',
            0x4A21A9: 'jne 0x4a21e1',
            0x4A21AE: 'mov edx, dword ptr [ecx + 0x5a4]',
            0x4A21B7: 'cmp dword ptr [ebp - 8], 0',
            0x4A21BB: 'jle 0x4a21e1',
            0x4A21BD: 'cmp dword ptr [ebp - 8], 3',
            0x4A21C1: 'jle 0x4a21c5',
            0x4A21CE: 'movzx edx, byte ptr [ecx + 0x2df]',
            0x4A21D7: 'je 0x4a21e1',
            0x4A21DC: 'call 0x4c8d70',
        },
    )
    instructions(
        c,
        {
            0x4C8D5B: 'fldz',
            0x4C8D5D: 'fstp dword ptr [edx + 0x758]',
            0x4E2861: 'fld dword ptr [eax + 0x758]',
            0x4E2867: 'fadd dword ptr [ebp + 8]',
            0x4E286D: 'fstp dword ptr [ecx + 0x758]',
            0x4C8D7A: 'cmp dword ptr [eax + 0x5dc], 0x17',
            0x4C8D81: 'jne 0x4c8de2',
            0x4C8D86: 'movzx edx, byte ptr [ecx + 0x5e5]',
            0x4C8D8D: 'cmp edx, 4',
            0x4C8D90: 'je 0x4c8db0',
            0x4C8D9C: 'cmp ecx, 5',
            0x4C8D9F: 'je 0x4c8db0',
            0x4C8DAB: 'cmp eax, 6',
            0x4C8DAE: 'jne 0x4c8de2',
            0x4C8DB3: 'fld dword ptr [ecx + 0x758]',
            0x4C8DB9: 'fcomp qword ptr [0x107ddb8]',
            0x4C8DC1: 'test ah, 5',
            0x4C8DC4: 'jp 0x4c8de2',
            0x4C8DC6: 'push 0x1e',
            0x4C8DCB: 'call 0x541b60',
            0x4C8DD0: 'push 0x1f',
            0x4C8DD5: 'call 0x541b60',
            0x4C8DDD: 'call 0x4a21f0',
            0x541B6C: 'cmp dword ptr [eax + 0x568], 1',
            0x541BD6: 'mov ecx, dword ptr [ebp + 8]',
            0x541BD9: 'push ecx',
            0x541BE2: 'mov edx, dword ptr [eax + 0x10]',
            0x541BE5: 'call edx',
            0x541BFD: 'mov byte ptr [eax + 0x974], 0',
            0x4A221E: 'call 0x5813c0',
            0x4A2228: 'jne 0x4a222c',
            0x4A222A: 'jmp 0x4a2280',
            0x4A222F: 'call 0x53d1a0',
            0x4A2234: 'test eax, eax',
            0x4A2236: 'jne 0x4a223a',
            0x4A2238: 'jmp 0x4a2280',
            0x4A223D: 'add eax, 0x4bc',
            0x4A2242: 'sub esp, 0xc',
            0x4A2249: 'mov dword ptr [ecx], edx',
            0x4A224E: 'mov dword ptr [ecx + 4], edx',
            0x4A2254: 'mov dword ptr [ecx + 8], eax',
            0x4A2257: 'push 9',
            0x4A2259: 'push 0x17',
            0x4A225E: 'mov edx, dword ptr [ecx + 0x4e8]',
            0x4A2264: 'mov eax, dword ptr [edx]',
            0x4A2266: 'push eax',
            0x4A227B: 'mov eax, dword ptr [edx + 0x6c]',
            0x4A227E: 'call eax',
        },
    )
    witnesses(
        c,
        {
            946727: ', 31)',
            202147: '836',
            202206: '42',
            202275: '31',
            202276: '4A2180',
            202439: '4CA840',
            177051: '836',
            177054: '735',
            177055: '4C8D70',
            195842: '1880',
            195942: '1500',
            195943: '1509',
            195944: '1880',
            195946: '1E',
            195947: '1F',
            195948: '4A21F0',
            248189: '16)',
            177066: '5813C0',
            177069: '53D1A0',
            177072: '108',
            177074: '1256',
            177075: '23,',
            177076: '9,',
            177077: '1212',
            207126: '1880',
        },
    )


def report(c, record, check):
    verify(c, record)
    for (g, n), role, s, t, b, p, a in product(
        ((23, 4), (23, 5), (23, 6), (23, 25), (2, 4)),
        range(5),
        range(2),
        (0.125, LIMIT),
        range(2),
        (0, 42, 43),
        ((1, 1), (1, 0), (0, 1)),
    ):
        access, found = a
        q = quick(g, n, role, s, t, blocked=b, pending=p, access=access, found=found)
        record('pick-quick', g, n, role, s, b, p, compact(t), access, found, *map(int, q))
    for du, dc in product((-1, 0, 1), repeat=2):
        u, _, n, _, t, q = double(neighbor(LIMIT, dc), neighbor(LIMIT, du), 4, 1)
        record('pick-double', du, dc, compact(u), compact(t), n, int(q.send))
    rows = table('情況', '首次 dt', '下次 dt', 'C 號', 'U 秒', '按號', 'C 秒', '清 30/31', 'v27', '若再取 1041')
    for label, d1, d2, n, role, flag in [
        ('拿到', 0.125, 0.125, 4, 1, 1),
        ('沒拿到', 0.125, 0.125, 4, 3, 0),
        ('尚是舊號', 0.125, 0.125, 25, 3, 0),
        ('U 界上', 0.125, 0.2, 4, 1, 1),
        ('C 界上', 0.2, 0.125, 4, 1, 1),
        ('U 已逾', 0.125, 0.25, 4, 1, 1),
        ('兩者等號', 0.2, 0.2, 4, 1, 1),
    ]:
        u, arm, pressed, u44, t, q = double(d1, d2, n, role)
        after = action(9, -1, flag).no if q.send else None
        record(
            'pick-windows',
            label,
            d1,
            d2,
            n,
            role,
            flag,
            compact(u),
            arm,
            pressed,
            u44,
            compact(t),
            int(pressed == 31),
            int(q.clear),
            int(q.send),
            after,
        )
        rows.append(
            row(label, d1, d2, n, compact(u), pressed, compact(t), int(q.clear), int(q.send), after or '—')
        )
    for old, n, x, ops in product((0, 1), (4, 5, 6), (0, 1), ((1013, 1041), (1041, 1013))):
        for i, t in enumerate(ordered(old, n, x, ops), 1):
            record('pick-order', old, n, x, csv(ops), i, *t)
    document(
        'quick',
        '再按一次 S：同一個 .2f，兩個時鐘，兩種等號',
        [
            [
                '## 先到通知 31，才會看角色的秒數',
                '',
                '假設[第一次按下](pick-held.md)排 30，C+1384=1、U+44 已被 v85(12) 之後那次清格消耗。`4C8D5D` 清 C+1880；同輪若已提案改組，`4E286D` 又加一次這輪 dt。U+129 仍開，下一輪 `U.v3` 才加**下一輪的** dt。',
                '',
                '第二輪先由 L.v14 [取動作](pick-pop.md)，再推 U、另給 S 放開再按下，U+128=0。表只列最後這次按下，U 秒取 v3 後、按下前。設階段 1、P+836=0、C+1524 非 42／43，具備 [S63](pick-dive.md)、本機條件與查人皆過。最後一欄還另設 1041 隨後被取且屆時旗不變。',
                *rows,
                '',
                '* `B2B11B` 超過 .2f 才清，於是 `B2CD40` 在 **0 < U+124 ≤ .2f** 還可排 31，並清 +124、+129。超過而先歸零，再按會排 30。',
                '* [L.v15](step-dispatch.md) 的 `A19EF6` 交 C.v65。`4D71D0 → 4A2180` 查組 23、角色欄 1…3、P+735。`4C8D70` 再要號 4…6、**C+1880 < .2f**。沒有在此查 C+1764。`pick-double` 掃相鄰 float。',
                '* 過了先依序呼 `541B60(30)`、`541B60(31)`，再往下。這裡 C+1384=1 時是 U+62、+63 與放開列，**不是清 U+44**。另支清 C+2450、+2451。若再交階段 1 的 v66，30、31 都可到 `4D77DB → 4CA840`。',
            ],
            [
                '## 這裡還不是傳球',
                '',
                '`4A21F0` 先查 `5813C0`，再問 [53D1A0](pick-targets.md) 有沒有人，才 `4A227E` 交 [L.v27](pick-relay.md)。`4A2264` 取的是**自己** P 首鍵，另有 23、9 和自己位置；沒有把查到的目標鍵一併交出，也沒有在此直接改成 9。',
                '',
                '若讀回的 9 到 `4E1AF0`，−1 指當下的 +1764。非零保留 9、往[片尾](pick-finish.md)；零改 10。`pick-order` 只為比較資料相依，人工對調兩筆既有列。例如旗 0 時先取 1041 再取第四值 1 的 1013:4，寫的是 10、4；反過來寫 4、9。並不保證這個順序和舊號能由上述連按產生。',
            ],
        ],
        check,
    )
