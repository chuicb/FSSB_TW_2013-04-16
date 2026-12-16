"""Three adjacent branches: wait for a pass, pick the first block candidate, or see 24:PassOut."""

from itertools import product
from typing import NamedTuple

from board_gate import entrance, poll
from board_probe import document
from client import instructions, require, row, table
from creation_ui import csv, witnesses
from opening_probe import census, slot, string
from passing_probe import CHAR, hx, slots
from passing_ranges import neighbor
from passing_receiver import elapsed
from pick_host import TEAMS
from steal_probe import number

TABLES = {
    'board-delay': 'state role C1678 old1832 delta dt limit1648 readVA useVA at51A3E0 end1678 end1832 end1648',
    'board-v71': 'M104 M132 F order first group no armed key reason',
    'board-passout': 'group role pending previous after1348 after1350 B56 B55 B1272 B1276 B1344 gateVA',
}


class Candidate(NamedTuple):
    key: int
    group: int
    no: int
    armed: bool = False


def select(people, manager, team, *, player=7, f=0):
    """581610 and 581500, 69A8 off. Ids, not slot numbers. Stop at the first match."""
    for x in people:
        same = TEAMS[player] if f & 0x27 or f == 128 else team
        excluded = player if f & 0x27 or f in (16, 128) else manager
        if TEAMS[x.key] == same or x.key == excluded:
            continue
        if x.group == 7 and x.no in (18, 19):
            return x.key, '7:18/19'
        if x.no == 20:
            return x.key, '號20'
        if x.armed:
            return x.key, '1737'
        if x.group in (11, 12):
            return x.key, '11/12'
    return None, '無'


def verify(c):
    slots(c, CHAR, {71: 0x53A9F0, 124: 0x516750})
    slot(c, 'Game', 29, 0xA1D400)
    census(c, {0x4CC0A0: (0x4C6E7C, 0x53AAF9), 0x5166F0: (), 0x516750: (), 0x52D2B0: (), 0x520110: (0x52FEDB,)})
    require(string(c, 0x52FE8B) == 'PassOut', '24 key')
    instructions(
        c,
        {
            0x579AB1: 'fstp dword ptr [ecx + 0x728]',
            0x579B01: 'fstp dword ptr [ecx + 0x670]',
            0x579B7B: 'mov byte ptr [ecx + 0x68e], 0',
            0x579BB8: 'mov dword ptr [edx + 0x6d4], 0',
            0x579C24: 'fstp dword ptr [eax + 0x738]',
            0x5166FA: 'mov byte ptr [eax + 0x68e], 1',
            0x516707: 'fstp dword ptr [ecx + 0x670]',
            0x516712: 'fstp dword ptr [edx + 0x724]',
            0x516813: 'mov byte ptr [eax + 0x68e], 1',
            0x516823: 'fstp dword ptr [ecx + 0x670]',
            0x52D2BD: 'mov byte ptr [eax + 0x68e], cl',
            0x52D2C8: 'fstp dword ptr [edx + 0x724]',
            0x53A3AA: 'mov byte ptr [eax + 0x68e], 0',
            0x53A3B6: 'fstp dword ptr [ecx + 0x728]',
            0x53A3C1: 'fstp dword ptr [edx + 0x670]',
            0x48541B: 'call 0x4ccee0',
            0x4C71DA: 'movzx ecx, byte ptr [eax + 0x68e]',
            0x4C71E3: 'jne 0x4c722c',
            0x4C71F5: 'call edx',
            0x4859C3: 'call 0x4e4270',
            0x4859E7: 'call 0x51a3e0',
            0x51A414: 'movzx ecx, byte ptr [eax + 0x68e]',
            0x51A41D: 'je 0x51ab9e',
            0x51A429: 'fld dword ptr [edx + 0x728]',
            0x51A42F: 'fadd dword ptr [ebp + 8]',
            0x51A438: 'fstp dword ptr [eax + 0x728]',
            0x51A444: 'fld dword ptr [ecx + 0x728]',
            0x51A450: 'fld dword ptr [edx + 0x670]',
            0x51A456: 'fcompp',
            0x51A45A: 'test ah, 5',
            0x51A45D: 'jp 0x51ab9e',
            0x51A4BB: 'mov byte ptr [edx + 0x68e], 0',
            0x51A4CA: 'fstp dword ptr [eax + 0x728]',
            0x51A4D8: 'fstp dword ptr [ecx + 0x670]',
            0x4E6A7E: 'movzx edx, byte ptr [ecx + 0x6c9]',
            0x4E6A9A: 'mov byte ptr [ecx + 0x53e], 1',
            0x4E6AA4: 'mov dword ptr [edx + 0x5a4], 2',
            0x4E6AB1: 'mov byte ptr [eax + 0x6c9], 0',
        },
    )
    instructions(
        c,
        {
            0x4C6E3C: 'mov eax, dword ptr [edx + 0x11c]',
            0x4C6E42: 'call eax',
            0x4C6E4E: 'cmp dword ptr [ebp - 8], 0',
            0x4C6E52: 'je 0x4c7119',
            0x4C711C: 'call 0x4e89b0',
            0x4E89D2: 'mov dword ptr [ecx + 0x5dc], 0x13',
            0x4E8B41: 'mov eax, dword ptr [edx + 0x74]',
            0x4E8B44: 'call eax',
            0xA1D435: 'push 0x3f0',
            0xA1D7E7: 'call 0xa1a8d0',
            0x53AA30: 'call 0x57b3c0',
            0x53AA41: 'call 0x57b3e0',
            0x53AA4D: 'je 0x53ab40',
            0x53AA64: 'call 0x581610',
            0x53AA6E: 'jne 0x53aa8d',
            0x53AA81: 'call 0x581500',
            0x53AA8B: 'je 0x53aa8f',
            0x53AA8D: 'jmp 0x53aa3a',
            0x53AA95: 'mov ecx, dword ptr [eax + 0x5dc]',
            0x53AA9E: 'cmp dword ptr [ebp - 0x18], 7',
            0x53AAA2: 'jne 0x53aad4',
            0x53AAB7: 'cmp edx, 0x12',
            0x53AABA: 'je 0x53aaec',
            0x53AACF: 'cmp eax, 0x13',
            0x53AAD2: 'je 0x53aaec',
            0x53AADA: 'mov al, byte ptr [edx + 0x5e5]',
            0x53AAE7: 'cmp ecx, 0x14',
            0x53AAEA: 'jne 0x53aaf3',
            0x53AAEF: 'jmp 0x53ab42',
            0x53AAF9: 'call 0x4cc0a0',
            0x4CC0AA: 'mov al, byte ptr [eax + 0x6c9]',
            0x53AB03: 'je 0x53ab0c',
            0x53AB08: 'jmp 0x53ab42',
            0x53AB1B: 'cmp dword ptr [ebp - 0x20], 0xb',
            0x53AB1F: 'je 0x53ab36',
            0x53AB30: 'cmp dword ptr [ebp - 0x24], 0xc',
            0x53AB34: 'jne 0x53ab3b',
            0x53AB39: 'jmp 0x53ab42',
            0x53AB40: 'xor eax, eax',
            0x58163E: 'and eax, 0x27',
            0x581641: 'jne 0x58164c',
            0x581643: 'cmp dword ptr [ebp - 4], 0x80',
            0x58164A: 'jne 0x581663',
            0x581652: 'mov eax, dword ptr [ecx + 0x20]',
            0x581657: 'cmp eax, dword ptr [edx + 0x20]',
            0x581669: 'mov ecx, dword ptr [edx + 0x84]',
            0x581671: 'cmp ecx, dword ptr [eax + 0x20]',
            0x581509: 'cmp dword ptr [0x11b69a8], 0',
            0x581510: 'je 0x581525',
            0x58154A: 'and eax, 0x27',
            0x58154D: 'jne 0x58155e',
            0x58154F: 'cmp dword ptr [ebp - 4], 0x80',
            0x581556: 'je 0x58155e',
            0x581558: 'cmp dword ptr [ebp - 4], 0x10',
            0x58155C: 'jne 0x581573',
            0x581568: 'cmp eax, dword ptr [edx]',
            0x581579: 'mov ecx, dword ptr [edx + 0x68]',
            0x58157E: 'cmp ecx, dword ptr [eax]',
        },
    )
    instructions(
        c,
        {
            0x52FE8B: 'push 0x107e670',
            0x52FECC: 'cmp dword ptr [eax + 0x5dc], 0x18',
            0x52FED3: 'jne 0x52ff04',
            0x52FEDB: 'call 0x520110',
            0x52FF04: 'push 4',
            0x52FF12: 'call 0x480650',
            0x52FF1D: 'mov dword ptr [edx + 0x5a4], 2',
            0x520117: 'push 2',
            0x520122: 'call 0x480650',
            0x52012A: 'add ecx, 0x64c',
            0x520159: 'mov eax, dword ptr [edx + 0xe0]',
            0x52015F: 'call eax',
            0x520164: 'add ecx, 0x658',
            0x520193: 'mov eax, dword ptr [edx + 0xdc]',
            0x520199: 'call eax',
            0x52019E: 'mov dword ptr [ecx + 0x5a4], 2',
            0x5201B1: 'mov byte ptr [eax + 0x544], 1',
            0x5201C1: 'mov byte ptr [edx + 0x546], 1',
        },
    )
    instructions(
        c,
        {
            0x48077D: 'mov byte ptr [eax + 0x540], 0',
            0x4807C7: 'movzx eax, byte ptr [edx + 0x544]',
            0x4807D0: 'je 0x4807df',
            0x4807D8: 'mov byte ptr [ecx + 0x540], 1',
            0x4807EB: 'mov ecx, dword ptr [eax + 0x4f8]',
            0x4807F1: 'mov dword ptr [edx + 0x4fc], ecx',
            0x4807FD: 'mov dword ptr [edx + 0x4f8], 2',
            0x480717: 'mov byte ptr [edx + 0x544], 0',
        },
    )
    witnesses(
        c,
        {
            228623: '*(_BYTE *)(this + 1678) = 1;',
            228624: '*(float *)(this + 1648) = a5;',
            228714: '*(_BYTE *)(this + 1678) = 1;',
            228715: '*(float *)(this + 1648) = a6;',
            230476: 'if ( *(_BYTE *)(this + 1678) == 0 )',
            230478: '*(float *)(this + 1832) = *(float *)(this + 1832) + a2;',
            230479: 'if ( *(float *)(this + 1648) >= (double)*(float *)(this + 1832) )',
            230488: '*(_BYTE *)(this + 1678) = 0;',
            232744: 'sub_480650(*(int **)(this + 1488), 2);',
            232755: '*(_DWORD *)(this + 1444) = 2;',
            232756: '*(_BYTE *)(*(_DWORD *)(this + 1488) + 1348) = 1;',
            232757: '*(_BYTE *)(*(_DWORD *)(this + 1488) + 1350) = 1;',
            244825: 'BYTE *)(i[10] + 1509) == 18 || *(_BYTE *)(i[10] + 1509) == 19)',
            244826: '|| *(_BYTE *)(i[10] + 1509) == 20 )',
            244830: 'if ( sub_4CC0A0((_BYTE *)i[10]) != 0 )',
            244832: 'if ( *(_DWORD *)(i[10] + 1500) == 11 || *(_DWORD *)(i[10] + 1500) == 12 )',
            281840: 'if ( (v5 & 0x27) != 0 || v5 == 128 || v5 == 16 )',
            281843: 'return *(_DWORD *)(this + 104) == *a3;',
            281877: 'if ( (v5 & 0x27) != 0 || v5 == 128 )',
            281880: 'return *(_DWORD *)(this + 132) == *(_DWORD *)(a3 + 32);',
            163707: 'if ( *((_BYTE *)this + 1348) != 0 )',
            163708: '*((_BYTE *)this + 1344) = 1;',
        },
    )


def report(c, record, check):
    verify(c)
    for state, role, armed, old, d in product((2, 3), (2, 3), range(2), (0, 0.125, 0.25), (-1, 0, 1)):
        limit = neighbor(0.25, d)
        pair = 1, 19
        p = poll(entrance(state, role, pair), pair, blocked=armed)
        hit, *end = elapsed(armed, old, 0.125, limit)
        record(
            'board-delay',
            state,
            role,
            armed,
            old,
            d,
            0.125,
            number(limit),
            hx(p.poll),
            hx(p.clear),
            int(hit),
            end[0],
            *map(number, end[1:]),
        )
    rows = table('檢查 2:組、號', '+1737', '先列 2', '先列 3')
    for mgr, team, f, (g, n), flag in product(
        (2, 7),
        range(2),
        (0, 4, 16, 128),
        ((1, 19), (1, 20), (7, 18), (7, 19), (11, 3), (12, 1), (18, 9)),
        range(2),
    ):
        people = [Candidate(2, g, n, flag), Candidate(3, 7, 18)]
        labels = []
        for order in ((0, 1), (1, 0)):
            picks = [people[i] for i in order]
            key, why = select(picks, mgr, team, f=f)
            record('board-v71', mgr, team, f, csv(x.key for x in picks), picks[0].key, g, n, flag, key, why)
            labels.append(f'{key}（{why}）' if key else '—')
        if (mgr, team, f) == (7, 1, 0) and (not flag or g == 18):
            rows.append(row(f'{g}:{n}', flag, *labels))
    for role in (2, 3):
        gate = entrance(2, role, (1, 19))
        record('board-passout', 24, role, 2, 1, 1, 1, 1612, 1624, 2, 1, 1, hx(gate.site))
    document(
        'context',
        '1678 為什麼會擋？沒有火鍋目標還會發動嗎？',
        [
            [
                '## 先看這次還能不能讀 20',
                '',
                '* `579A00` 有 C+1678、+1748、+1848 清零。+1678 可由 [待接傳球](passing-receiver.md) 的 v124 `516750` 置 1，+1648 取合成秒。`5166F0` 也有置 1；它和 `52D2B0`、`516750` 都沒有找到直接 E8 呼入，不能由此排除虛表。`53A3A0` 則把 +1678、+1832 和 +1648 一起清掉。',
                '* `board-delay` 只到這些比較。`48541B → … → 4C71DA` 先看 +1678；若非零，此時沒讀 20。**後面** `4859E7 → 51A3E0` 才加 +1832，存回後 **>** +1648 才清。即使這次剛好超過，也沒有回頭再讀。不是用 +1848 或按鍵的 +120。球 3 角色 3 的欄走[另一條路](board-gate.md)。',
            ],
            [
                '## `4C6E42` 查到誰就停',
                '',
                'Game，從 7 看、F=0，69A8 關。逐人先比 **M+132 對 P+32**，再比 **M+104 對 P 首鍵**，同隊或同鍵就略過。下表 M+132=1、+104=7，3 固定 7:18，另換 2 的組、號和 +1737。',
                *rows,
                '',
                '先問 7:18／19，然後**只看號 20**，再問 `4CC0A0` 的 +1737，最後組 11／12。`board-v71` 有意讓 M 的隊或鍵不一致，F=16 與 F=4 的兩個比較來源也不同。若異隊都是 1:19、+1737 零，返回空；`4C711C → 4E89B0` 寫 19，再 `4E8B44 → L.v29` 建 1008。這是[第 13 步](board-live.md)給 7 的條件。',
            ],
            [
                '## 1348 不是每個投失都會設',
                '',
                '另一個來源是 [24 的 PassOut](passing-events.md)，`52FEDB → 520110` 排球 2，給 B.v56 和 v55 的兩份向量從傳者 +1612、+1624 開始，給傳者角色 2，置 B+1348、+1350。`board-passout` 的 role 指之後看球的另一人，起球 1，+1347、+1349 零，給它走到 `480730`，+1348 足以置 +1344。非 24 這處排的是 4。',
                '別把這個 +1612 當成[16 的預測點](board-predict.md)；`4806A0` 才另有清 +1348 的寫點。這裡不推斷 24 一定能[接上 18](board-release.md)。',
            ],
        ],
        check,
    )
