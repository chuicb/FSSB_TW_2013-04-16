"""D edge, action 20 poll and action 21 notification are three observations at different times."""

from typing import NamedTuple

from board_probe import document
from client import instructions, require, row, single, table
from creation_ui import csv, witnesses
from opening_probe import slot
from passing_probe import CHAR, indexed, slots
from passing_ranges import neighbor
from steal_probe import number
from step_probe import reals

TABLES = {
    'board-input': 'example step dt edge before120 v3 physical deliver at45 at52 at53 poll20 cleared after52 U120 U128 next',
    'board-double': 'initial delta dt atEdge v3 action onDown after120 after128',
}


class Keys(NamedTuple):
    d: int = 0  # U+45 = U+32+13
    first: int = 0  # U+52
    second: int = 0  # U+53
    timer: float = 0.0
    armed: bool = False
    pending: tuple = ()


class Batch(NamedTuple):
    timeout: int | None
    physical: tuple
    deliver: tuple
    keys: Keys


def down(t, armed):
    """B2CE20 given the time *after* v3, not before."""
    t = single(t)
    if t <= 0:
        return 20, t, True
    if t <= single(0.2):
        return 21, 0.0, False
    return None, t, armed


def cycle(old, dt, edges=''):
    """One tick, F=0, regular input path, assume the entire notification queue drains."""
    d, a, b, t, armed, last = old
    timeout = None
    if armed:
        t = single(t + single(dt))
        if t > single(0.2):
            t, armed = 0.0, False
            if d:
                timeout = 13
                d = 1
    items = []
    for edge in edges:
        require(edge in '+-', 'D down/up only')
        if edge == '-':
            d = a = 0
            items.extend((-13, -20))
        else:
            d = 128
            action, t, armed = down(t, armed)
            if action is not None:
                items.append(action)
                if action == 20:
                    a = 1
                else:
                    b = 1
    delivered = last + ((timeout,) if timeout else ()) + tuple(items)
    return Batch(timeout, tuple(items), delivered, Keys(d, a, b, t, armed))


def consume(keys):
    """541B60(20) with kind=1. The release joins the queue after this tick's drain."""
    return keys._replace(first=0, pending=(*keys.pending, -20))


def verify(c):
    slot(c, 'Game', 3, 0xA15760)
    slot(c, 'Game', 15, 0xA19E20)
    slots(c, CHAR, {65: 0x4D6F50, 66: 0x4D75A0, 85: 0x4D4460})
    slots(c, 0x10BA3D8, {3: 0xB2B0C0, 4: 0xB2B2E0, 5: 0xB2B330, 6: 0xB2B380, 9: 0xB2B430})
    require(
        [indexed(c, 0xA1A13C, n - 1, 0xA1A1A4) for n in (20, 21)] == [0xA19F57, 0xA19F91], 'Game down entries'
    )
    require([indexed(c, 0x4D74E0, n - 11, 0x4D7568) for n in (20, 21)] == [0x4D71EC, 0x4D7239], 'down entries')
    require(
        [indexed(c, 0x4D78C8, n - 11, 0x4D78F4) for n in (13, 20, 21)] == [0x4D7845, 0x4D783F, 0x4D7841],
        'D releases',
    )
    instructions(
        c,
        {
            0xA16869: 'call eax',
            0xA1689F: 'call eax',
            0xA168D0: 'call edx',
            0xA168FC: 'call eax',
            0xA1691B: 'call edx',
            0xA1691D: 'jmp 0xa168c1',
            0xA16A70: 'call eax',
            0xB2B0EB: 'movzx edx, byte ptr [ecx + 0x80]',
            0xB2B100: 'fld dword ptr [ecx + eax*4 + 0x78]',
            0xB2B104: 'fadd dword ptr [ebp + 8]',
            0xB2B107: 'mov edx, dword ptr [ebp - 4]',
            0xB2B10A: 'mov eax, dword ptr [ebp - 8]',
            0xB2B10D: 'fstp dword ptr [eax + edx*4 + 0x78]',
            0xB2B11B: 'fcomp qword ptr [0x107ddb8]',
            0xB2B121: 'fnstsw ax',
            0xB2B123: 'test ah, 0x41',
            0xB2B126: 'jne 0xb2b183',
            0xB2B130: 'fstp dword ptr [ecx + eax*4 + 0x78]',
            0xB2B13A: 'mov byte ptr [edx + 0x80], 0',
            0xB2B14A: 'movzx ecx, byte ptr [eax + 0x2d]',
            0xB2B152: 'push 0xd',
            0xB2B15C: 'mov edx, dword ptr [eax + 0x14]',
            0xB2B15F: 'call edx',
            0xB2BD6D: 'call 0xb2cb60',
            0xB2BD96: 'cmp dword ptr [ecx + 0x1284], 0x40',
            0xB2BEC0: 'and edx, 0x80',
            0xB2BEC9: 'mov byte ptr [eax + 0x2d], dl',
            0xB2BED5: 'je 0xb2bee1',
            0xB2BEDA: 'call 0xb2ce20',
            0xB2BEE4: 'call 0xb2ce90',
            0xB2CE2D: 'fcomp qword ptr [0x111e340]',
            0xB2CE38: 'jp 0xb2ce55',
            0xB2CE3D: 'mov byte ptr [ecx + 0x80], 1',
            0xB2CE44: 'push 0x14',
            0xB2CE51: 'call edx',
            0xB2CE5B: 'fcomp qword ptr [0x107ddb8]',
            0xB2CE63: 'test ah, 0x41',
            0xB2CE66: 'jp 0xb2ce89',
            0xB2CE68: 'push 0x15',
            0xB2CE75: 'call eax',
            0xB2CE7C: 'fstp dword ptr [ecx + 0x78]',
            0xB2CE82: 'mov byte ptr [edx + 0x80], 0',
            0xB2CE97: 'push 0xd',
            0xB2CEA4: 'call eax',
            0xB2CEA6: 'push 0x14',
            0xB2CEB3: 'call eax',
            0xB2B2FD: 'mov byte ptr [eax + 0x20], 0',
            0xB2B318: 'call 0x9680f0',
            0xB2B34D: 'mov byte ptr [eax + 0x20], 1',
            0xB2B368: 'call 0x9680f0',
            0xB2B39D: 'movzx eax, byte ptr [eax + 0x20]',
        },
    )
    instructions(
        c,
        {
            0xA19EBF: 'sub edx, 1',
            0xA19ECE: 'movzx ecx, byte ptr [eax + 0xa1a1a4]',
            0xA19ED5: 'jmp dword ptr [ecx*4 + 0xa1a13c]',
            0xA19F57: 'push 0x14',
            0xA19F67: 'mov eax, dword ptr [edx + 0x104]',
            0xA19F6D: 'call eax',
            0xA19F91: 'push 0x15',
            0xA19FA1: 'mov eax, dword ptr [edx + 0x104]',
            0xA19FA7: 'call eax',
            0x4D7115: 'call 0x486f40',
            0x4D711D: 'cmp dword ptr [eax + 0x5f4], 0x2a',
            0x4D7129: 'cmp dword ptr [ecx + 0x5f4], 0x2b',
            0x4D7140: 'sub eax, 0xb',
            0x4D714F: 'movzx edx, byte ptr [ecx + 0x4d7568]',
            0x4D7156: 'jmp dword ptr [edx*4 + 0x4d74e0]',
            0x4D7222: 'call 0x4d1cb0',
            0x4D723C: 'call 0x4d1da0',
            0x4D77B7: 'sub eax, 0xb',
            0x4D77C6: 'movzx edx, byte ptr [ecx + 0x4d78f4]',
            0x4D77CD: 'jmp dword ptr [edx*4 + 0x4d78c8]',
            0x4D7845: 'jmp 0x4d78bf',
            0x4D783F: 'jmp 0x4d78bf',
            0x4D7841: 'jmp 0x4d78bf',
            0x4D4494: 'call 0x581170',
            0x4D44CC: 'mov edx, dword ptr [eax + 0x18]',
            0x4D44CF: 'call edx',
            0x541B6C: 'cmp dword ptr [eax + 0x568], 1',
            0x541BE2: 'mov edx, dword ptr [eax + 0x10]',
            0x541BE5: 'call edx',
            0x541BFD: 'mov byte ptr [eax + 0x974], 0',
        },
    )
    reals(c, {0xB2B11B: single(0.2), 0xB2CE2D: 0, 0xB2CE5B: single(0.2)})
    witnesses(
        c,
        {
            945837: 'if ( *((_BYTE *)this + i + 128) != 0 )',
            945839: '*(this + i + 30) = *(this + i + 30) + a2;',
            945840: 'if ( *(this + i + 30) > 0.20000000298023224 )',
            945849: 'else if ( *((_BYTE *)this + 45) != 0 )',
            945851: '(*(void (__thiscall **)(float *, int))(*(_DWORD *)this + 20))(this, 13);',
            945906: '*((_BYTE *)this + a2 + 32) = 0;',
            945923: '*((_BYTE *)this + a2 + 32) = 1;',
            945935: 'return *(this + a2 + 32);',
            946754: '(*(void (__thiscall **)(float *, int))(*(_DWORD *)this + 20))(this, 21);',
            946761: '*((_BYTE *)this + 128) = 1;',
            946762: '(*(void (__thiscall **)(float *, int))(*(_DWORD *)this + 20))(this, 20);',
            819944: 'nt))(**(_DWORD **)(v4 + 40) + 260))(*(_DWORD *)(v4 + 40), 20);',
            819947: 'nt))(**(_DWORD **)(v4 + 40) + 260))(*(_DWORD *)(v4 + 40), 21);',
            202200: 'case 1:',
            202206: 'if ( a1[381] != 42 && a1[381] != 43 )',
            202235: 'sub_4D1CB0(a1);',
            202238: 'sub_4D1DA0((int)a1);',
            202411: 'case 13:',
            202413: 'case 20:',
            202414: 'case 21:',
            199920: '*(this + 442) = 0;',
            199921: 'if ( *(_DWORD *)(*(this + 372) + 1272) == 1 )',
            199933: 'if ( *(this + 361) == 1 && dword_11B68A4 != 0 )',
            199936: '*(this + 479) = result;',
            248189: 'thiscall **)(int, unsigned int))(*(_DWORD *)v3 + 16))(v3, a2);',
            248194: '*(_BYTE *)(a2 + this + 2420) = 0;',
        },
    )


def report(c, record, check):
    verify(c)
    for t in (0, 0.075, 0.125, 0.2):
        for d in (-1, 0, 1):
            dt = neighbor(0.2 if not t else 0.125, d)
            old = Keys(128, 0, 0, single(t), True)
            start = cycle(old, dt)
            b = cycle(old, dt, '-+')
            record(
                'board-double',
                t,
                d,
                number(dt),
                number(start.keys.timer),
                start.timeout,
                csv(b.physical),
                b.physical[-1],
                number(b.keys.timer),
                int(b.keys.armed),
            )
    rows = table('例', '步', 'dt', '邊緣', 'v3 新交', '本次交付', '讀前 +45/52/53', '輪詢後 +52', '末 +120/128')
    for label, dt, edges, allow in (
        ('按住', 0.125, ('+', '', '', '-'), 1),
        ('未消耗', 0.125, ('+', '', '', '-'), 0),
        ('同批放', 0.125, ('+-', '+', ''), 1),
        ('同批再按', 0.125, ('+-+', '-', ''), 1),
        ('次步再按', 0.125, ('+', '-+', '-'), 1),
        ('再晚一步', 0.125, ('+', '-', '+'), 1),
        ('恰好', 0.1, ('+', '-', '+'), 1),
        ('過線', neighbor(0.1, 1), ('+', '-', '+'), 1),
    ):
        keys = Keys()
        for i, edge in enumerate(edges):
            b = cycle(keys, dt, edge)
            k = b.keys
            clear = bool(allow and k.first)
            after = consume(k) if clear else k
            record(
                'board-input',
                label,
                i,
                number(dt),
                edge,
                number(keys.timer),
                b.timeout,
                csv(b.physical),
                csv(b.deliver),
                *k[:3],
                allow,
                int(clear),
                after.first,
                number(after.timer),
                int(after.armed),
                csv(after.pending),
            )
            if label in ('按住', '次步再按', '恰好', '過線'):
                rows.append(
                    row(
                        label,
                        i,
                        number(dt),
                        edge or '—',
                        b.timeout or '—',
                        csv(b.deliver) or '—',
                        csv(k[:3]),
                        after.first,
                        f'{number(after.timer)}/{int(after.armed)}',
                    )
                )
            keys = after
    document(
        'input',
        '搶板的 D：第一下問 20，第二下交 21，按住卻交 13',
        [
            [
                '## Game，F=0，預設綁定',
                '',
                '依[這張鍵表](passing-keys.md)，D 用 I 的格 12／13；32 是初值，不是動作號。`A16869` **先**取場上動作，再 U.v3、U.v9 和 Game.v15／16，之後才逐員 `A16A70`。假設非回放、找到本機、UI+324 和 P+836 都零，階段 1、C+1524 非 42/43。',
                '* v9 實體邊緣先寫 +45 高位。按下 `B2CE20` 看的是 **+120**：≤0 設 +128，v5(20) 置 +52；(0,.2f] 走 v5(21) 置 +53，清 +120 和 +128；再大這裡不排。放開 `B2CE90` 清並排 −13、−20，沒清 +53 或 +128。',
                '* U.v3 在這批邊緣**以前**為 +128 加 dt；> .2f 清窗，若 +45 非零交 13（也把 +45 改成 1）。不是再交 20。表中負號是 v4 放開。`541B60(20)` 在 kind=1 另清 +52 排 −20，這筆列入下步，不把 +45 也清掉。',
                '* 20 經 `A19F6D → 4D7222`，`4D1CB0` 清 +1768；球 2／3 不是[持球加 +1916](jumper-attempt.md)的條件。**21** `A19FA7 → 4D723C`，可直查[組 16 的補籃窗](board-second.md)。階段 1 的 −13、−20、−21 各走 `4D7845`、`4D783F`、`4D7841` 到 `4D78BF`。',
            ],
            [
                '## 一次交完才輪詢',
                '',
                '＋／− 分別是按下／放開。每例從零開始，假設這些步都能輪詢消耗；未消耗等對照見 `board-input`。只演按鍵，不假定角色每輪仍在同一組。',
                *rows,
                '',
                '同批 `+-+` 兩次按下之間 +120 仍為 0，可交兩次 20。次步 `-+` 即使 +52 已經是 0，仍能交 21；這一步的輪詢卻沒有新的 20。`board-double` 另外從不同初值和相鄰 float 算一次 `-+`。',
            ],
        ],
        check,
    )
