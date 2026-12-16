"""The 1011 consumer can change the pair and start a clip even for a zero reply."""

from itertools import product
from typing import NamedTuple

from board_predict import Read
from board_probe import document
from board_style import retest
from client import instructions, row, table
from creation_ui import csv, witnesses
from jumper_curve import show
from opening_probe import census
from passing_probe import CHAR, slots
from steal_probe import distance
from step_probe import reals
from step_spatial import vec

TABLES = {
    'board-apply': 'entry value B1348 B1340 local gap clear1340 stamp beforeJ after J20 C1212 C1612 resetNext B1349 ask9 ask41',
    'board-history': 'J offset size readVA source value',
}


class Change(NamedTuple):
    clear: bool
    old: tuple | None = None
    new: tuple | None = None
    value: int | None = None
    point: tuple | None = None
    target: tuple | None = None
    reset: bool = False
    set1349: bool = False
    ask9: bool = False
    ask41: bool = False


def receive(pair, no, value, point, target, b, *, enabled=1, active=False, local=True, other=False, flag1340=0):
    """Changes by this operation; target=None does not erase a previous value. Other: B1288 local and cross-team."""
    clear = retest(b, None, enabled, reply=True)
    if pair[0] == 18:
        return Change(clear)
    ask = bool(not value and active and local and flag1340 and not clear and distance(point, b.point) < 2)
    set1349 = bool(b.f1348 and value)
    return Change(
        clear,
        pair,
        (16, no),
        value,
        vec(point),
        target if value else None,
        bool(value),
        set1349,
        set1349 and active and other,
        ask,
    )


def verify(c):
    slots(c, CHAR, {78: 0x534ED0})
    census(c, {0x49DBC0: (0x50F90C,)})
    instructions(
        c,
        {
            0x50F48D: 'cmp dword ptr [0x11b69dc], 0',
            0x50F4A0: 'call 0x5413e0',
            0x50F4A5: 'cmp dword ptr [0x11b698c], 1',
            0x50F4BA: 'cmp dword ptr [edx + 0x4fc], 1',
            0x50F4CF: 'cmp dword ptr [ecx + 0x4f8], 2',
            0x50F4E4: 'movzx ecx, byte ptr [eax + 0x53a]',
            0x50F4ED: 'je 0x50f534',
            0x50F4FB: 'movzx ecx, byte ptr [eax + 0x542]',
            0x50F504: 'jne 0x50f51d',
            0x50F512: 'movzx ecx, byte ptr [eax + 0x544]',
            0x50F51B: 'je 0x50f547',
            0x50F529: 'movzx ecx, byte ptr [eax + 0x53a]',
            0x50F532: 'jne 0x50f547',
            0x50F540: 'mov byte ptr [eax + 0x53c], 0',
            0x50F5C3: 'cmp dword ptr [eax + 0x5dc], 0x12',
            0x50F5CA: 'je 0x50f911',
            0x50F5D0: 'cmp dword ptr [ebp + 0x10], 0',
            0x50F5D4: 'je 0x50f7a8',
            0x50F5E6: 'movzx eax, byte ptr [edx + 0x544]',
            0x50F5EF: 'je 0x50f68a',
            0x50F624: 'mov edx, dword ptr [ecx + 0x508]',
            0x50F62E: 'call 0x581290',
            0x50F646: 'mov eax, dword ptr [edx + 0x508]',
            0x50F650: 'call 0x57b2b0',
            0x50F664: 'cmp eax, dword ptr [edx + 0x20]',
            0x50F669: 'push 9',
            0x50F672: 'call 0x438e30',
            0x50F683: 'mov byte ptr [edx + 0x545], 1',
            0x50F690: 'add eax, 0x4bc',
            0x50F6AC: 'mov eax, dword ptr [ebp + 0x10]',
            0x50F6AF: 'mov dword ptr [edx + 0x6d4], eax',
            0x50F6C7: 'mov dword ptr [ecx + 0x5d8], eax',
            0x50F6DF: 'mov byte ptr [ecx + 0x5e4], al',
            0x50F6EE: 'mov dword ptr [ecx + 0x5dc], edx',
            0x50F6FD: 'mov byte ptr [eax + 0x5e5], cl',
            0x50F709: 'add edx, 0x64c',
            0x50F70F: 'mov eax, dword ptr [ebp + 0x20]',
            0x50F712: 'mov dword ptr [edx], eax',
            0x50F714: 'mov ecx, dword ptr [ebp + 0x24]',
            0x50F717: 'mov dword ptr [edx + 4], ecx',
            0x50F71A: 'mov eax, dword ptr [ebp + 0x28]',
            0x50F71D: 'mov dword ptr [edx + 8], eax',
            0x50F720: 'push 0',
            0x50F722: 'push 0',
            0x50F724: 'mov ecx, dword ptr [ebp - 0x205c]',
            0x50F72A: 'call 0x52d1a0',
            0x50F791: 'push 3',
            0x50F79B: 'mov eax, dword ptr [edx + 0xa0]',
            0x50F7A1: 'call eax',
            0x50F7AE: 'mov dword ptr [ecx + 0x6d4], 0',
            0x50F7CA: 'mov dword ptr [edx + 0x5d8], ecx',
            0x50F7E2: 'mov byte ptr [edx + 0x5e4], cl',
            0x50F7F1: 'mov dword ptr [edx + 0x5dc], eax',
            0x50F800: 'mov byte ptr [ecx + 0x5e5], dl',
            0x50F80C: 'add eax, 0x4bc',
            0x50F853: 'call 0x5813c0',
            0x50F86F: 'movzx edx, byte ptr [ecx + 0x53c]',
            0x50F8A5: 'call eax',
            0x50F8D8: 'call 0x53a560',
            0x50F8DD: 'fstp dword ptr [ebp - 0x201c]',
            0x50F8E3: 'fld dword ptr [ebp - 0x201c]',
            0x50F8E9: 'fcomp qword ptr [0x111e350]',
            0x50F8EF: 'fnstsw ax',
            0x50F8F1: 'test ah, 5',
            0x50F8F4: 'jp 0x50f904',
            0x50F8F6: 'push 0x29',
            0x50F8F8: 'call 0x549ca0',
            0x50F8FD: 'mov ecx, eax',
            0x50F8FF: 'call 0x438e30',
            0x50F904: 'push 0',
            0x50F90C: 'call 0x49dbc0',
        },
    )
    instructions(
        c,
        {
            0x49DC09: 'call 0x49b630',
            0x49DC18: 'mov edx, dword ptr [ecx + 0x5d8]',
            0x49DC1E: 'mov dword ptr [ebp - 0x4c], edx',
            0x49DC21: 'mov eax, dword ptr [ebp - 0x74]',
            0x49DC24: 'mov ecx, dword ptr [eax + 0x5dc]',
            0x49DC2A: 'mov dword ptr [ebp - 0x48], ecx',
            0x49DC2D: 'mov edx, dword ptr [ebp - 0x74]',
            0x49DC30: 'mov al, byte ptr [edx + 0x5e4]',
            0x49DC36: 'mov byte ptr [ebp - 0x40], al',
            0x49DC39: 'mov ecx, dword ptr [ebp - 0x74]',
            0x49DC3C: 'mov dl, byte ptr [ecx + 0x5e5]',
            0x49DC42: 'mov byte ptr [ebp - 0x3f], dl',
            0x49DC45: 'fldz',
            0x49DC47: 'fstp dword ptr [ebp - 0x1c]',
            0x49DC4A: 'mov eax, dword ptr [ebp - 0x74]',
            0x49DC4D: 'mov ecx, dword ptr [eax + 0x6d4]',
            0x49DC53: 'mov dword ptr [ebp - 0x38], ecx',
            0x49DC56: 'push 0',
            0x49DC58: 'push ecx',
            0x49DC59: 'fld dword ptr [0x1079ee4]',
            0x49DC5F: 'fstp dword ptr [esp]',
            0x49DC62: 'push ecx',
            0x49DC63: 'fld1',
            0x49DC65: 'fstp dword ptr [esp]',
            0x49DC6B: 'movzx eax, byte ptr [edx + 0x5e5]',
            0x49DC76: 'mov edx, dword ptr [ecx + 0x5dc]',
            0x49DC85: 'mov eax, dword ptr [edx + 0x138]',
            0x49DC8B: 'call eax',
            0x49DC94: 'add ecx, 0x4d0',
            0x49DC9A: 'call 0x5493e0',
            0x48070D: 'mov byte ptr [ecx + 0x542], 0',
            0x480717: 'mov byte ptr [edx + 0x544], 0',
            0x480721: 'mov byte ptr [eax + 0x545], 0',
        },
    )
    reals(c, {0x50F8E9: 2, 0x49DC59: 0.1})
    witnesses(
        c,
        {
            225376: 'sub_5413E0(a1, a5);',
            225380: '&& *(_BYTE *)(*(_DWORD *)(a1 + 1488) + 1338) == 0',
            225381: ' 1346) != 0 || *(_BYTE *)(*(_DWORD *)(a1 + 1488) + 1348) != 0)',
            225384: '*(_BYTE *)(*(_DWORD *)(a1 + 1488) + 1340) = 0;',
            225396: 'if ( *(_DWORD *)(a1 + 1500) != 18 )',
            225398: 'if ( a5 != 0 )',
            225403: '&& sub_581290((int)v25, *(_DWORD *)(*(_DWORD *)(a1 + 1488) + 1288))',
            225404: ') + 1288)) + 32) != *(_DWORD *)(*(_DWORD *)(a1 + 1256) + 32) )',
            225409: '*(_BYTE *)(*(_DWORD *)(a1 + 1488) + 1349) = 1;',
            225414: '*(_DWORD *)(a1 + 1748) = a5;',
            225417: '*(_DWORD *)(a1 + 1500) = a3;',
            225419: '*(_DWORD *)(a1 + 1612) = a9;',
            225422: 'sub_52D1A0(a1, 0, 0);',
            225431: '*(_DWORD *)(a1 + 1748) = 0;',
            225434: '*(_DWORD *)(a1 + 1500) = a3;',
            225441: '&& *(_BYTE *)(*(_DWORD *)(a1 + 1488) + 1340) != 0 )',
            225449: 'sub_438E30(v15, 41);',
            225453: 'return sub_49DBC0((_DWORD **)a1, 0);',
            238414: '*(_DWORD *)(this + 1524) = a2;',
            238415: '*(_BYTE *)(this + 1528) = a3;',
            175309: 'sub_49B630(v4);',
            175311: 'v4[0] = *(_DWORD *)(v3 + 1496);',
            175314: 'v6 = *(_BYTE *)(v3 + 1509);',
            175316: 'v7 = *(_DWORD *)(v3 + 1748);',
            174478: '*(this + 5) = 0;',
            174479: '*((float *)this + 13) = 1.0;',
            174480: '*((float *)this + 14) = 0.1f;',
            174481: '*((_BYTE *)this + 60) = 0;',
            252161: 'sub_54B9D0((int)(this + 5), *(void **)(*(this + 1) + 4 * v4), a2);',
            252163: '*(this + 4) = result;',
            247990: '*(_DWORD *)(this + 2480) = 8;',
        },
    )


def report(c, record, check):
    verify(c)
    for pair, value, up, live, local, gap in product(
        ((1, 19), (16, 19), (18, 9)), (0, 1, 2), range(2), range(2), range(2), (1.5, 2)
    ):
        point = (0.0, 0.0, 0.0)
        target = (0.5, 3.0, 0.0)
        b = Read((gap, 3, 0), 0, f1348=up)
        r = receive(pair, 1, value, point, target, b, active=True, local=local, other=True, flag1340=live)
        record(
            'board-apply',
            csv(pair),
            value,
            up,
            live,
            local,
            gap,
            int(r.clear),
            int(r.new is not None),
            csv(r.old or ()),
            csv(r.new or ()),
            r.value,
            show(r.point),
            show(r.target),
            *map(int, r[6:]),
        )
    rows = table('J+', '寬', '讀處', '來源', '例')
    for offset, width, pc, src, value in (
        (0, 4, '49DC18', 'C1496', 16),
        (4, 4, '49DC24', 'C1500', 16),
        (12, 1, '49DC30', 'C1508', 19),
        (13, 1, '49DC3C', 'C1509', 1),
        (20, 4, '49DC4D', 'C1748', 0),
        (48, 4, '49DC45', '零', 0),
        (52, 4, '', '49B630', 1),
        (56, 4, '', '49B630', '.1f'),
        (60, 1, '', '49B630', 0),
    ):
        record('board-history', '49DBC0', offset, width, pc, src, value)
        rows.append(row(offset, width, pc or '—', src, value))
    document(
        'apply',
        '0 也播 16；已改 18 則不重播',
        [
            [
                '## `A18A50 → 50F470`，不是按下時',
                '',
                '* 69DC 開先到 `5413E0`（會將 +2480 寫成 8）。[(698C=1 且備份 1 且球 2) 或 +1346 或 +1348](board-style.md) 還要 +1338 零，才清 B+1340。以上在 18 檢查**之前**。',
                '* `50F5C3` 當前組 18 就跳到尾，沒有本次 C+1748、位置、組號或 J。不是問 [Q](board-relay.md) 裡的組號。',
                '* 其餘兩臂都把 Q 第一點抄到 +1212，Q+88 到 +1748，原組號移到 +1496/+1508，改現組號。非零才抄第二點到 +1612，`52D1A0(0,0)` 清預定組號，另有 C+1408 所指物件 v40 的參數 3。0 不做這三項，**不是清掉原來的 +1612**。',
                '* 非零且 B+1348 開置 +1349=1；物件存在且 B+1288 是本機、異隊，再見 `438E30(9)`。`4806A0` 套球 1 時清 +1348/+1349。值 0，物件在且本機、+1340 仍開，Q 第一點到 B.v35 水平距離 <2 才呼 `438E30(41)`。`board-apply` 固定物件在，查 9 的兩條件給真。',
            ],
            [
                '## 哪個「前組」？',
                '',
                '若本機原 1:19，在[量距](board-predict.md)前已寫 16，回覆前沒再換，抄到前組號的其實是 **16:19**，不表示有這一段。下表給回 0、號 1 的 `49DBC0`。未走預寫的提早退或另一台仍在 1:19，抄的才是 1:19。',
                *rows,
                '',
                '`49DC8B` 先以倍率 1、過渡參數 .1f、末參零到 [C.v78](board-shape.md)，`49DC9A` 才把 J 交給 +1232。J+20 是 1748，沒有把 +1612 這個三元組抄進來。這時還沒[通知授球](board-touch.md)。',
            ],
        ],
        check,
    )
