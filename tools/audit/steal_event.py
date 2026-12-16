"""StealIn reads current C+1500/+1509; the fifth field is NOT the gate for the delayed award."""

from itertools import product
from typing import NamedTuple

from client import instructions, require, row, table
from creation_ui import csv, witnesses
from opening_pairs import SIX
from opening_probe import string
from passing_events import assign, swap
from passing_probe import CHAR, hx, slots
from pick_award import Possession, drain
from pick_example import distribution
from steal_apply import action
from steal_probe import document

TABLES = {
    'steal-event': 'type atom group no C1752 clear1344 awardVA queueVA request clockK1 clockK2',
    'steal-award': 'no value interrupted cue step event group nowNo C1752 roles B1284 B1288 B1272 B1276 pending B1343',
    'steal-role': 'phase flag1347 key prev player initial write final clearNext',
}


class State(NamedTuple):
    ball: Possession
    roles: tuple
    opened: int


class Result(NamedTuple):
    clear: bool = False
    queue: int | None = None
    site: int | None = None
    clock: int | None = None


def event(pair, *, k=2, matching=True, atom='StealIn'):
    """If C.v25 reaches this name comparison, not a global event dispatcher."""
    if not matching or atom != 'StealIn':
        return Result()
    if pair == (21, 9):
        return Result(True, 2, 0x533DFF)
    if pair == (21, 3) or pair[0] == 26 and pair[1] in (3, 4, 8, 9):
        return Result(True, 1, 0x5339D5 if pair[0] == 21 else 0x533C86, 24 if k == 2 else 20)
    return Result(True)


def apply(s, owner, request, *, phase=1, protected=False):
    """One known 4D6650 or 480650(2); no other item drains in the middle."""
    if request is None:
        return s
    require(request in (1, 2) and owner in SIX, 'one request')
    b = s.ball._replace(pending=(*s.ball.pending, request))
    if request == 2:
        return s._replace(ball=b)
    key, prev = swap(phase, b.key, b.prev, owner)
    roles = []
    for player, role in zip(SIX, s.roles, strict=True):
        assigned, _ = assign(player, (player >= 6) == (owner >= 6), owner, protected)
        roles.append(role if assigned is None else assigned)
    return State(b._replace(key=key, prev=prev), tuple(roles), 0)


def change(s, a, owner=7, target=2):
    if a.strips:
        s = s._replace(roles=tuple(2 if k == target else x for k, x in zip(SIX, s.roles, strict=True)))
    return apply(s, owner, a.queue)


def trace(s, no, value, *, cue=True, interrupted=False, parity=None):
    """Ordered witness, StealIn before the one illustrated B phase. Does not infer cue timing."""
    a = action(no, value, parity)
    pair = (21, a.no)
    after = change(s, a)
    yield '套用', pair, value, after
    if interrupted:
        require(pair == (21, 3), 'interrupt requires 21:3')
        pair = (21, action(4, 0).no)
        value = 0
        yield '直呼', pair, value, after
    if cue:
        after = apply(after, 7, event(pair).queue)
        yield 'StealIn', pair, value, after
    for name, b in drain(after.ball):
        after = after._replace(ball=b)
        yield name, pair, value, after


def verify(c):
    slots(c, CHAR, {25: 0x52EF50})
    require(string(c, 0x53384E) == 'StealIn', 'atom')
    instructions(
        c,
        {
            0x52EF9B: 'cmp eax, dword ptr [0x11ed7b0]',
            0x52EFA1: 'sete cl',
            0x52EFA9: 'je 0x5346bf',
            0x52EFBB: 'mov edx, dword ptr [ebp + 0xc]',
            0x52EFBE: 'mov eax, dword ptr [edx]',
            0x52EFC0: 'mov dword ptr [ebp - 0x14], eax',
            0x53384E: 'push 0x107f53c',
            0x533859: 'call 0xb323e0',
            0x53386A: 'mov ecx, dword ptr [ebp - 0x14]',
            0x53386F: 'cmp ecx, dword ptr [eax]',
            0x533871: 'sete dl',
            0x533881: 'test eax, eax',
            0x533883: 'je 0x534215',
            0x53388F: 'mov edx, dword ptr [ecx + 0x5d0]',
            0x533895: 'mov byte ptr [edx + 0x540], 0',
            0x5338A2: 'cmp dword ptr [eax + 0x5dc], 0x15',
            0x5338A9: 'jne 0x533ab2',
            0x5338B5: 'movzx edx, byte ptr [ecx + 0x5e5]',
            0x5338BC: 'cmp edx, 3',
            0x5338BF: 'jne 0x533ab2',
            0x5338F9: 'call 0x5813c0',
            0x533903: 'je 0x5339aa',
            0x53390F: 'cmp dword ptr [eax + 0x568], 1',
            0x533916: 'jne 0x5339aa',
            0x53393C: 'call eax',
            0x5339BD: 'call 0x52d4a0',
            0x5339D5: 'call 0x4d6650',
            0x533A3F: 'push 3',
            0x533A4F: 'mov eax, dword ptr [edx + 0xa0]',
            0x533A82: 'mov edx, dword ptr [ecx + 0x1298]',
            0x533A8E: 'cmp dword ptr [ebp - 0x64c8], 2',
            0x533A95: 'jne 0x533aa3',
            0x533A97: 'mov dword ptr [0x1188620], 0x18',
            0x533AA3: 'mov dword ptr [0x1188620], 0x14',
            0x533AAD: 'jmp 0x534210',
            0x533AB8: 'cmp dword ptr [eax + 0x5dc], 0x1a',
            0x533ABF: 'jne 0x533ce6',
            0x533ACB: 'movzx edx, byte ptr [ecx + 0x5e5]',
            0x533AD2: 'cmp edx, 3',
            0x533AD5: 'je 0x533b11',
            0x533AE4: 'cmp ecx, 4',
            0x533AE7: 'je 0x533b11',
            0x533AF6: 'cmp eax, 8',
            0x533AF9: 'je 0x533b11',
            0x533B08: 'cmp edx, 9',
            0x533B0B: 'jne 0x533ce1',
            0x533C86: 'call 0x4d6650',
            0x533CB6: 'mov ecx, dword ptr [eax + 0x1298]',
            0x533CC2: 'cmp dword ptr [ebp - 0x64ec], 2',
            0x533CC9: 'jne 0x533cd7',
            0x533CCB: 'mov dword ptr [0x1188620], 0x18',
            0x533CD7: 'mov dword ptr [0x1188620], 0x14',
            0x533CE1: 'jmp 0x534210',
            0x533CEC: 'cmp dword ptr [edx + 0x5dc], 0x15',
            0x533CF3: 'jne 0x534210',
            0x533CFF: 'movzx ecx, byte ptr [eax + 0x5e5]',
            0x533D06: 'cmp ecx, 9',
            0x533D09: 'jne 0x534210',
            0x533D3A: 'mov edx, dword ptr [ecx + 0x590]',
            0x533D47: 'call 0x57b2b0',
            0x533DF1: 'push 2',
            0x533DFF: 'call 0x480650',
            0x53401F: 'cmp dword ptr [edx + 0x6d8], 5',
            0x5340C7: 'cmp dword ptr [ecx + 0x6d8], 6',
            0x53416C: 'cmp dword ptr [ecx + 0x6d8], 7',
            0x534210: 'jmp 0x5346b7',
            0x4D68FC: 'call 0x53a4a0',
            0x4D6934: 'movzx edx, byte ptr [ecx + 0x543]',
            0x4D696B: 'call 0x57b3c0',
            0x4D6985: 'call 0x57b3e0',
            0x4D69B3: 'mov ecx, dword ptr [edx + 0x20]',
            0x4D69B6: 'cmp ecx, dword ptr [eax + 0x20]',
            0x4D69C6: 'call 0x53a4a0',
            0x4D69D8: 'call 0x52d1a0',
            0x4D69EA: 'call 0x53a4a0',
            0x4D69FC: 'call 0x52d1a0',
            0x4D6A2F: 'call 0x480650',
            0x4D6A40: 'cmp dword ptr [ecx + 0x80], 9',
            0x4D6A61: 'mov eax, dword ptr [eax + 0x504]',
            0x4D6A67: 'mov dword ptr [edx + 0x508], eax',
            0x4D6A7E: 'mov dword ptr [edx + 0x504], ecx',
            0x4D6A90: 'mov byte ptr [eax + 0x53f], 0',
            0x480BC5: 'call 0x4806a0',
            0x480BDF: 'call 0x480730',
            0x480BFD: 'call 0x481d90',
            0x480755: 'fstp dword ptr [eax + 0x534]',
            0x48077D: 'mov byte ptr [eax + 0x540], 0',
            0x4807BA: 'mov byte ptr [ecx + 0x540], 1',
            0x4807D8: 'mov byte ptr [ecx + 0x540], 1',
            0x4807EB: 'mov ecx, dword ptr [eax + 0x4f8]',
            0x4807F1: 'mov dword ptr [edx + 0x4fc], ecx',
            0x4807FD: 'mov dword ptr [edx + 0x4f8], 2',
        },
    )
    require(
        [pc for pc, op, arg in c.asm(0x52EF50) if 0x53384E <= pc <= 0x534210 and ' + 0x6d8]' in arg]
        == [0x53401F, 0x5340C7, 0x53416C],
        '1752 used in no.9 only',
    )
    witnesses(
        c,
        {
            239591: 'if ( a5 == dword_11ED7B0 )',
            239595: 'v349 = *a6;',
            241773: 'v124 = sub_B323E0(&v177, "StealIn");',
            241774: 'if ( v349 == *v124 )',
            241776: '*(_BYTE *)(*(_DWORD *)(a1 + 1488) + 1344) = 0;',
            241777: 'if ( *(_DWORD *)(a1 + 1500) == 21 && *(_BYTE *)(a1 + 1509) == 3 )',
            241781: 'if ( sub_5813C0(v268, a1) && *(_DWORD *)(a1 + 1384) == 1 )',
            241793: 'sub_52D4A0(a1, *(_DWORD *)(a1 + 1500));',
            241794: 'sub_4D6650(a1, *(_DWORD **)(a1 + 1256));',
            241801: '3,',
            241805: '+ 4760) == 2 )',
            241806: 'dword_1188620 = 24;',
            241808: 'dword_1188620 = 20;',
            241810: 'else if ( *(_DWORD *)(a1 + 1500) == 26 )',
            241812: 'if ( *(_BYTE *)(a1 + 1509) == 3',
            241813: '|| *(_BYTE *)(a1 + 1509) == 4',
            241814: '|| *(_BYTE *)(a1 + 1509) == 8',
            241815: '|| *(_BYTE *)(a1 + 1509) == 9 )',
            241840: 'sub_4D6650(a1, *(_DWORD **)(a1 + 1256));',
            241843: 'dword_1188620 = 24;',
            241845: 'dword_1188620 = 20;',
            241848: 'else if ( *(_DWORD *)(a1 + 1500) == 21',
            241849: '&& *(_BYTE *)(a1 + 1509) == 9 )',
            241873: 'sub_480650(*(int **)(a1 + 1488), 2);',
            241965: 'switch ( *(_DWORD *)(a1 + 1752) )',
            202012: 'sub_53A4A0((_DWORD *)Src[10], 1);',
            202016: 'if ( *(_BYTE *)(*(_DWORD *)(this + 1488) + 1347) == 0 )',
            202023: 'if ( *Src != *i )',
            202025: 'if ( Src[8] == i[8] )',
            202026: 'sub_53A4A0((_DWORD *)i[10], 2);',
            202028: 'sub_53A4A0((_DWORD *)i[10], 3);',
            202035: 'sub_480650(*(int **)(this + 1488), 1);',
            202036: 'if ( *(_DWORD *)(*(_DWORD *)(this + 1484) + 128) != 9 )',
            202038: ' 1488) + 1288) = *(_DWORD *)(*(_DWORD *)(this + 1488) + 1284);',
            202039: '*(_DWORD *)(*(_DWORD *)(this + 1488) + 1284) = *Src;',
            202042: '*(_BYTE *)(result + 1343) = 0;',
            163674: '*(_DWORD *)(this + 1276) = *(_DWORD *)(this + 1272);',
            163675: '*(_DWORD *)(this + 1272) = 1;',
            163704: '*((_BYTE *)this + 1344) = 0;',
            163706: '*((_BYTE *)this + 1344) = 1;',
            163708: '*((_BYTE *)this + 1344) = 1;',
            163709: '*((_DWORD *)this + 319) = *((_DWORD *)this + 318);',
            163710: '*((_DWORD *)this + 318) = 2;',
            163823: 'sub_4806A0(this);',
            163826: 'sub_480730((double *)this);',
            163837: 'sub_481D90((_DWORD *)(this + 1404));',
        },
    )


def report(c, record, check):
    verify(c)
    for (group, n), value, (matching, atom) in product(
        [(21, n) for n in range(1, 10)] + [(22, n) for n in (1, 2, 3)] + [(26, n) for n in range(1, 13)],
        range(8),
        ((True, 'StealIn'), (False, 'StealIn'), (True, 'SnSteal')),
    ):
        a, b = [event((group, n), k=k, matching=matching, atom=atom) for k in (1, 2)]
        record(
            'steal-event',
            int(matching),
            atom,
            group,
            n,
            value,
            int(a.clear),
            hx(a.site) if a.queue == 1 else None,
            hx(a.site) if a.queue == 2 else None,
            a.queue,
            a.clock,
            b.clock,
        )
    prior = State(Possession(2, 7, 1, 1), distribution(2), 1)
    for phase, flag in product((1, 9), (0, 1)):
        s = apply(prior, 7, 1, phase=phase, protected=flag)
        for player, old, v in zip(SIX, prior.roles, s.roles, strict=True):
            written, clear = assign(player, player >= 6, 7, flag)
            record('steal-role', phase, flag, s.ball.key, s.ball.prev, player, old, written, v, clear)
    rows = table('號、值', '先中斷', '時點', 'C', '六人角色', '鍵／前鍵', '狀態／備份', '待處理')
    for (no, value), cue in product(
        ((1, 0), (1, 1), (1, 2), (1, 3), (1, 4), (3, 1), (3, 0), (6, 1), (9, 0), (9, 5), (9, 6), (9, 7)), (0, 1)
    ):
        for cancel in (0, 1) if no == 3 else (0,):
            for i, (name, pair, actual, s) in enumerate(
                trace(prior, no, value, cue=cue, interrupted=cancel), 1
            ):
                b = s.ball
                record(
                    'steal-award',
                    no,
                    value,
                    cancel,
                    cue,
                    i,
                    name,
                    *pair,
                    actual,
                    csv(s.roles),
                    b.key,
                    b.prev,
                    b.state,
                    b.backup,
                    csv(b.pending),
                    s.opened,
                )
                if cue and (no, value) in ((1, 1), (1, 3), (3, 1), (9, 5)):
                    rows.append(
                        row(
                            f'{no}、{value}',
                            cancel,
                            name,
                            f'{pair[0]}:{pair[1]}',
                            csv(s.roles),
                            f'{b.key}/{b.prev}',
                            f'{b.state}/{b.backup}',
                            csv(b.pending) or '—',
                        )
                    )
    document(
        'event',
        'StealIn 到了才看現號；歷史旗不是授球條件',
        [
            [
                '## `52EF50` 進了這次比較時',
                '',
                '型別須合 `11ED7B0`，且名稱等於 `53384E` 送入的 `StealIn`，不是 `SnSteal`。先清 B+1344，後讀 C 現組號。這裡只列這一段，非其他名稱或其他時點的所有效果。',
                '',
                '* **21:3**：`5339D5 → 4D6650`，另寫 24/20。此段讀 +1752 的三處都在 21:9，不在此路。即使[來值是零](steal-apply.md)，也不能單據零斷言本機此刻不取；仍要動畫走到、現號沒換。',
                '* **21:9**：`533DFF` 排 2，依 +1752 看[撥球方向](steal-drop.md)。其他 21（包括 1、2、5、6）沒有這兩條球寫入。另有 **26:3/4/8/9** 通往 `533C86`；不是本輪 S 一律可選。',
                '* `480730` 切到球 2 時可按別旗再次寫 B+1344，清這個 byte 不等於開 +1343，也不保證永遠為零。',
            ],
            [
                '## 同一個球，換角色、排狀態、套狀態不必同時',
                '',
                '固定鍵序 1,2,3,6,7,8，B+1347 零、階段 1，7 對 2。另給一次事件，為了比較先後，把唯一一次清球佇列排在事件之後。不是假設每次都會這樣排程。中斷欄 1 是在事件**前**另遇[21:4 直呼](steal-pop.md)，還假定舊事件照到。',
                *rows,
                '',
                '`steal-award` 另列不給事件；只比較這幾個寫點，不累加時間。`steal-role` 分開檢查 +1347 與階段 9：前者可跳過其他人改角色，後者跳過鍵備份與換鍵。排 2 的路先把 2 改角色 2，表中仍見原鍵，不是又把球判給他。',
            ],
        ],
        check,
    )
