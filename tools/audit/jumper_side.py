"""Which end of a K=2 court? A Game 1009 can repoint L+356 before any StealIn award."""

from itertools import product
from typing import NamedTuple

from client import instructions, require, row, table
from creation_ui import witnesses
from jumper_ball import DT
from jumper_origin import CENTER, GOAL, REFERENCE, UNIT, reflect, sector, turn, world
from jumper_probe import document
from opening_probe import slot
from passing_dribble import zone
from passing_probe import CHAR, hx, slots
from steal_counter import Response, near, shot, ticks
from steal_example import PLAYER
from steal_pass import special
from steal_pop import received
from steal_probe import distance, number
from step_bounds import clamp, index, rectangles
from step_probe import reals
from step_spatial import fmt, vec

TABLES = {
    'jumper-side': 'team7 value L840 before356 C1808 callVA write356 L356 manager40 manager44 putVA',
    'jumper-gate': 'pose team7 reachS C2 C7 gap oldDistance oldArea L356 manager40 distance area resetD C1868 poll20 path viaVA C28 origin canonical radius yaw sector',
}


class Shift(NamedTuple):
    before: tuple
    actor: tuple
    call: int | None
    write: bool
    reference: tuple
    positive: bool
    target: tuple
    append: int


def shift(team, value, held=False):
    """K=2 Game arm, new key 7 found. Both stored ends start on the other team's side (2)."""
    require(team in (0, 1) and value in range(8), 'two teams, known steal response')
    before, actor = reflect(GOAL, not team), reflect(GOAL, team)
    call, _, append = received('Game', 0, value)
    write = call is not None and not held
    ref = actor if write else before
    positive = ref[0] > 0
    return Shift(before, actor, call, write, ref, positive, reflect(GOAL, not positive), append)


class Pose(NamedTuple):
    name: str
    center: tuple
    other: tuple
    reference: tuple
    mirror: bool


# Preserve the counterfactual in steal-counter; it is NOT one of the loaded reference points.
GIVEN = Pose('另給', CENTER, PLAYER, REFERENCE, False)
OFFSETS = {'舊側': -6.75, '新側': 6.75, '等距': 4.25, '多一毫': 4.249, '近框': 9}


def poses(team):
    side = shift(team, 1)
    r, flip = side.reference, not side.positive
    yield Pose('原位', CENTER, PLAYER, r, flip)
    for label, x in OFFSETS.items():
        a = -x if flip else x
        yield Pose(label, vec((a, 0, 0)), vec((a + (1 if a < 0 else -1), 0, 0)), r, flip)


class Entry(NamedTuple):
    length: float
    area: int
    blocked: bool
    reset_d: bool
    elapsed: float
    result: Response


def entry(pose, reach_s=True, rounds=12):
    """Stationary readings at C.v63 each time. Prior polls see zero; attempt 20 on the next pass."""
    q = near(pose.center, pose.reference)
    area, blocked = zone(q.length), q.first or q.second
    reset_d = shot(2, 0, area, blocked, False, True).poll
    reset_s = reach_s and special(0, 2, False, False)[0]
    # Both sites also test <1 on every visit, including the passes which see no key.
    require(0 <= rounds <= 12, 'previous steps of 22:2')
    elapsed = list(ticks(DT, reset_d, reset_s, rounds))[-1][-1] if rounds else 0.0
    return Entry(q.length, area, blocked, reset_d, elapsed, shot(2, elapsed, area, blocked, True, True))


def target(pose, origin):
    grid, sap = origin
    _, heading = turn(pose.center, pose.reference)
    point = world(pose.center, heading, UNIT, sap.origin.xyz)
    return heading, point, sector(grid, point, pose.mirror)


def verify(c):
    slot(c, 'Game', 6, 0xA11CB0)
    slot(c, 'Game', 13, 0xA0B870)
    slot(c, 'Game', 63, 0xA25300)
    slots(c, CHAR, {62: 0x484EC0, 63: 0x486410})
    x, y, z = GOAL
    require(z == 0, 'court centre line')
    reals(c, {0x4479C5: x, 0x4479CE: y, 0x447A4F: -x, 0x447A58: y, 0xA1746E: 0, 0x486905: 6.25})
    instructions(
        c,
        {
            0x5548B5: 'cmp dword ptr [0x11a8f78], 0',
            0x5548BC: 'jne 0x554905',
            0x5548DE: 'call 0x4477f0',
            0x554905: 'mov eax, dword ptr [0x11a8f78]',
            0x447824: 'mov dword ptr [0x11a8f78], ecx',
            0x447889: 'call 0x447900',
            0x4479D7: 'fldz',
            0x4479DF: 'add ecx, 0x48',
            0x4479E5: 'mov dword ptr [ecx], edx',
            0x4479EA: 'mov dword ptr [ecx + 4], eax',
            0x4479F0: 'mov dword ptr [ecx + 8], edx',
            0x447A61: 'fldz',
            0x447A69: 'add ecx, 0x6c',
            0x447A6F: 'mov dword ptr [ecx], edx',
            0x447A74: 'mov dword ptr [ecx + 4], eax',
            0x447A7A: 'mov dword ptr [ecx + 8], edx',
            0xA1282B: 'call 0x554890',
            0xA12832: 'call 0x447ba0',
            0x447BD4: 'mov ecx, dword ptr [eax + 0x1298]',
            0x447D4E: 'cmp dword ptr [ebp - 4], 2',
            0x447D52: 'jne 0x447dff',
            0x447D97: 'add ecx, 0x48',
            0x447D9D: 'add edx, 0xa0',
            0x447DA5: 'mov dword ptr [edx], eax',
            0x447DAA: 'mov dword ptr [edx + 4], eax',
            0x447DB0: 'mov dword ptr [edx + 8], ecx',
            0x447DB6: 'add edx, 0x6c',
            0x447DBC: 'add eax, 0xac',
            0x447DC3: 'mov dword ptr [eax], ecx',
            0x447DC8: 'mov dword ptr [eax + 4], ecx',
            0x447DCE: 'mov dword ptr [eax + 8], edx',
            0x447EFA: 'add eax, 0xa0',
            0x447F2A: 'add eax, 0xac',
            0xA0C8FC: 'mov ecx, dword ptr [eax + 0x1298]',
            0xA0C905: 'cmp dword ptr [ebp - 0x74], 1',
            0xA0C909: 'jne 0xa0c9e7',
            0xA0C9DD: 'call 0x553870',
            0xA13BF5: 'mov edx, dword ptr [ecx + 0x1298]',
            0xA13BFE: 'cmp dword ptr [ebp - 0x1c], 1',
            0xA13C02: 'jne 0xa13c4a',
            0xA13C39: 'call 0x553870',
        },
    )
    instructions(
        c,
        {
            0xA0B8A8: 'call 0x554890',
            0xA0B8AF: 'call 0x447ef0',
            0xA0B8BA: 'add ecx, 0x164',
            0xA0B9D5: 'cmp dword ptr [0x11b6c74], 0',
            0xA0B9DC: 'je 0xa0be52',
            0xA0BEB7: 'lea edx, [ebp - 0x34]',
            0xA0BEC2: 'call 0x447ef0',
            0xA0BEC7: 'lea eax, [ebp - 0x28]',
            0xA0BED2: 'call 0x447f20',
            0xA0BFF4: 'cmp dword ptr [ebp - 0x104], 1',
            0xA0BFFB: 'je 0xa0c041',
            0xA0C034: 'cmp dword ptr [ebp - 0x10c], 2',
            0xA0C03B: 'jne 0xa0c148',
            0xA0C053: 'mov dword ptr [edx + 0x76c], 0',
            0xA0C0A4: 'cmp dword ptr [ecx + 0x20], 0',
            0xA0C0A8: 'je 0xa0c0f9',
            0xA0C0AA: 'mov edx, dword ptr [ebp - 0x28]',
            0xA0C0C8: 'mov eax, dword ptr [edx + 0x28]',
            0xA0C0D7: 'add ecx, 0x710',
            0xA0C0E3: 'mov dword ptr [ecx], edx',
            0xA0C0EB: 'mov dword ptr [ecx + 4], eax',
            0xA0C0F4: 'mov dword ptr [ecx + 8], edx',
            0xA0C0F9: 'mov eax, dword ptr [ebp - 0x34]',
            0xA0C117: 'mov ecx, dword ptr [eax + 0x28]',
            0xA0C126: 'add edx, 0x710',
            0xA0C132: 'mov dword ptr [edx], eax',
            0xA0C13A: 'mov dword ptr [edx + 4], ecx',
            0xA0C143: 'mov dword ptr [edx + 8], eax',
        },
    )
    instructions(
        c,
        {
            0xA26464: 'call 0xa24db0',
            0xA2646F: 'cmp dword ptr [ecx + 0x458], 1',
            0xA26476: 'jne 0xa26495',
            0xA26478: 'push 0x3f1',
            0xA26483: 'mov eax, dword ptr [edx + 0x400]',
            0xA26490: 'call 0xa17310',
            0xA264AB: 'call 0x549600',
            0xA17344: 'movzx eax, byte ptr [edx + 0x348]',
            0xA1734D: 'je 0xa17354',
            0xA1734F: 'jmp 0xa178b2',
            0xA17373: 'mov edx, dword ptr [ecx + 0x1298]',
            0xA1737C: 'cmp dword ptr [ebp - 0x38], 0',
            0xA17380: 'jne 0xa173bb',
            0xA173E9: 'call 0x57b2b0',
            0xA173F5: 'jne 0xa17411',
            0xA173FA: 'call 0x5807f0',
            0xA17414: 'mov eax, dword ptr [edx + 0x28]',
            0xA1741D: 'add ecx, 0x710',
            0xA1743D: 'mov ecx, dword ptr [eax + 0x504]',
            0xA17447: 'call 0x57b2b0',
            0xA17463: 'mov eax, dword ptr [edx + 0x48]',
            0xA1746B: 'fld dword ptr [ebp - 0xc]',
            0xA17479: 'jne 0xa17487',
            0xA1747B: 'push 1',
            0xA17480: 'call 0x554450',
            0xA17487: 'push 0',
            0xA1748C: 'call 0x554450',
            0xA17494: 'add ecx, 0x164',
            0xA1749D: 'mov dword ptr [ecx], edx',
            0xA174A2: 'mov dword ptr [ecx + 4], eax',
            0xA174A8: 'mov dword ptr [ecx + 8], edx',
            0xA174AF: 'cmp dword ptr [ebp - 0x10], 0',
            0xA174E4: 'cmp eax, dword ptr [edx + 0x20]',
            0x55445F: 'mov byte ptr [eax + 0x28], cl',
            0x554468: 'je 0x554492',
            0x554475: 'call 0x447ef0',
            0x55447D: 'add ecx, 0x2c',
            0x55449D: 'call 0x447f20',
            0x5544A5: 'add edx, 0x2c',
            0x5544CA: 'mov al, byte ptr [eax + 0x28]',
            0x553D25: 'movzx ecx, byte ptr [eax + 0x28]',
            0x553D2B: 'jne 0x553d35',
            0x553D30: 'fchs',
            0x553D40: 'call 0x447ef0',
        },
    )
    instructions(
        c,
        {
            0x485273: 'call 0xb40ec0',
            0x48529A: 'mov edx, dword ptr [eax + 0xfc]',
            0x4852A0: 'call edx',
            0x48687E: 'add ecx, 0x4bc',
            0x4868A5: 'add eax, 0x164',
            0x4868C5: 'call 0x53a560',
            0x4868CA: 'fstp dword ptr [ebp - 0x10]',
            0x4868E3: 'mov dword ptr [ecx + 0x62c], 6',
            0x486918: 'mov dword ptr [edx + 0x62c], 8',
            0x486933: 'cmp dword ptr [ecx + 0x4f8], 1',
            0x486946: 'cmp dword ptr [edx + 0x5a4], 1',
            0x48695F: 'movzx edx, byte ptr [ecx + 0x53e]',
            0x4869BE: 'mov byte ptr [ecx + 0x53e], 1',
            0x486A76: 'mov byte ptr [edx + 0x53e], 1',
            0x486AF0: 'mov dword ptr [edx + 0x62c], 0xc',
            0x48541B: 'call 0x4ccee0',
            0x4CCF75: 'call 0x4bebc0',
            0x4BECCD: 'fld dword ptr [ecx + 0x74c]',
            0x4BECDE: 'jp 0x4bef8a',
            0x4BED4D: 'cmp dword ptr [edx + 0x62c], 0xc',
            0x4BED54: 'jne 0x4bed5b',
            0x4BED56: 'jmp 0x4c526e',
            0x4BED6A: 'fstp dword ptr [eax + 0x74c]',
            0x4BED91: 'push 0x14',
            0x4BEDA7: 'call edx',
            0x4BEF80: 'call 0x4e2e80',
            0x48543F: 'call 0x4d18a0',
            0x4D194A: 'call 0x4b14c0',
            0x4B168A: 'fld dword ptr [eax + 0x74c]',
            0x4B169B: 'jp 0x4b1bef',
            0x4B16D9: 'fstp dword ptr [ecx + 0x74c]',
            0x485676: 'call 0x51f900',
            0x51F952: 'call 0xb3ae20',
            0x51F96A: 'mov dword ptr [ecx], edx',
            0x51F996: 'fstp dword ptr [eax + 0x74c]',
        },
    )
    witnesses(
        c,
        {
            138278: 'dword_11A8F78 = (int)this;',
            138286: 'sub_447900((int)this);',
            138336: '*v1 = 10.5;',
            138337: 'v1[1] = 2.9f;',
            138338: 'v1[2] = 0.0;',
            138345: '*(float *)(this + 108) = -10.5;',
            138346: '*(float *)(this + 112) = 2.9f;',
            138347: '*(float *)(this + 116) = 0.0;',
            138399: 'if ( v4 == 2 )',
            138405: '*(_DWORD *)(this + 160) = *(_DWORD *)(this + 72);',
            138407: '*(_DWORD *)(this + 168) = *(_DWORD *)(this + 80);',
            138408: '*(_DWORD *)(this + 172) = *(_DWORD *)(this + 108);',
            138410: '*(_DWORD *)(this + 180) = *(_DWORD *)(this + 116);',
            138449: '*a2 = *(this + 40);',
            138458: '*a2 = *(this + 43);',
            816772: 'sub_447BA0(v14, v33);',
            813656: 'v2 = sub_447EF0(v1, v83);',
            813799: 'sub_447EF0(v18, v97);',
            813801: 'sub_447F20(v19, v98);',
            813824: 'v65 = *(_DWORD *)(i + 40);',
            813832: 'if ( *(_DWORD *)(i + 32) != 0 )',
            813839: '*(_DWORD *)(v64 + 1808) = v98[0];',
            813850: '*(_DWORD *)(v60 + 1808) = v97[0];',
            825323: 'if ( v33[278] == 1 )',
            825324: 'sub_A17310((int)v33, v33[256], 1009);',
            818714: 'if ( *(_BYTE *)(this + 840) == 0 )',
            818720: 'v11 = sub_57B2B0(v14, a2);',
            818727: 'v16 = *(float *)(v9 + 1808);',
            818730: 'v15 = sub_57B2B0(v14, *(_DWORD *)(*(_DWORD *)(this + 136) + 1284));',
            818732: 'if ( v16 <= 0.0 )',
            818733: 'sub_554450(v12, 0);',
            818735: 'sub_554450(v12, 1);',
            818736: '*(float *)(this + 356) = v16;',
            818738: '*(_DWORD *)(this + 364) = v18;',
            818745: 'v13 = *(_DWORD *)(v15 + 32) != *(_DWORD *)(v11 + 32);',
            257505: '*(_BYTE *)(this + 40) = a2;',
            257509: 'v3 = sub_447EF0(v2, v8);',
            257514: 'v3 = sub_447F20(v5, v7);',
            257516: '*(_DWORD *)(this + 44) = *v3;',
            166241: '*(float *)(*(_DWORD *)(a1 + 1484) + 356),',
            166244: '*(float *)(a1 + 1212),',
            166285: '*(_DWORD *)(a1 + 1580) = 12;',
            166289: '*(_DWORD *)(a1 + 1580) = 8;',
            166294: '*(_DWORD *)(a1 + 1580) = 6;',
            197786: 'sub_4BEBC0(this);',
            199807: 'sub_4B14C0((int)this);',
            232523: '*(float *)(this + 1212) = v6[0];',
            232529: '*(float *)(this + 1868) = *(float *)(this + 1868) + a2;',
        },
    )


def report(c, sc, origin, record, check):
    verify(c)
    rect = rectangles(sc)[index(2)]
    for team, value, held in product((1, 0), (0, 1, 6), range(2)):
        s = shift(team, value, held)
        record(
            'jumper-side',
            team,
            value,
            held,
            fmt(s.before),
            fmt(s.actor),
            hx(s.call),
            int(s.write),
            fmt(s.reference),
            int(s.positive),
            fmt(s.target),
            hx(s.append),
        )
    rows = table(
        '例', '2 的位置', 'L+356 的 X', '距離', '區', 'D 清秒', '可走 S', '第 13 步前', 'D 路徑', 'sector'
    )
    for team in (1, 0):
        items = tuple(poses(team)) + ((GIVEN,) if team else ())
        for p, reach_s in product(items, (1, 0)):
            require(all(clamp(rect, pos) == pos for pos in (p.center, p.other)), 'inside rect[0]')
            old = distance(p.center, shift(team, 1).before)
            g = entry(p, reach_s)
            reached = g.result.via == 0x4BEF80
            code = (None,) * 6
            if reached:
                heading, point, q = target(p, origin)
                code = heading, fmt(point), fmt(q.canonical), number(q.radius), q.yaw, q.index
            record(
                'jumper-gate',
                p.name,
                team,
                reach_s,
                fmt(p.center),
                fmt(p.other),
                number(distance(p.center, p.other)),
                number(old),
                zone(old),
                fmt(p.reference),
                int(not p.mirror),
                number(g.length),
                g.area,
                int(g.reset_d),
                g.elapsed,
                int(g.result.poll),
                g.result.path,
                hx(g.result.via),
                *code,
            )
            if team and (reach_s or p.name == '原位'):
                rows.append(
                    row(
                        p.name,
                        fmt(p.center),
                        number(p.reference[0]),
                        number(g.length),
                        g.area,
                        int(g.reset_d),
                        reach_s,
                        g.elapsed,
                        g.result.path,
                        code[-1] if reached else '—',
                    )
                )
    document(
        'side',
        '原位第 13 步真的問得到 D 嗎？',
        [
            [
                '## 從 Game 載入到 1009，假定 K=2、F=0、兩個鍵都找得到',
                '',
                '1. `554890` 取 `11A8F78`，初空走 `4477F0 → 447900`。`CInGameLogicData` 的 +72、+108 是 `(±10.5,2.9f,0)`。沿[載入](room-complete.md)到 Game.v6 的 `A12832 → 447BA0`，K=I+4760 為 2 取這兩組到 +160、+172，`447EF0 / 447F20` 各抄三值。Game 的 `A0C9DD / A13C39` 兩處平移都要 K=1。',
                '2. Game.v13 先在 `A0B8AF` 取正側給 L+356，走 `A0B9DC` 的一般臂。逐人 `A0C0A4` 問 [P+32](opening-roster.md)，零取正、非零取負到 **該人 C+1808**。另以 C+1900=0 查 [LogicEdit 的矩形](step-bounds.md)，不要把矩形邊界當參考點。',
                '3. 令 2 隊 0、7 隊 1，先給 [2 撿球後](pick-receive.md)正側。Game 讀 [1009](steal-pop.md) 的第五值恰 1：**排入前** `A26490 → A17310(7,1009)`。L+840 零，`A1741D` 取的是 7 的 C+1808，不是 B+1284 指向的 2。依 X 正與否交 `554450(1/0)` 改投籃管理器 +40/+44，`A17494` 起複三值到 L+356；[舊隊比較](opening-control.md)在後。並非授球。',
                '`jumper-side` 另試換隊、回 0 或 6、L+840 非零。`callVA` 有值也可能不寫；沒寫的例子另給舊側保持。下表除「另給」外固定回 1、L+840=0、無再改側，故 L 和管理器都取負側。`553D10` 把 [ORIGIN](jumper-origin.md) 反 X 後仍查正側。',
            ],
            [
                '## 2 先、7 尚未走到 StealIn、B+1342 已開',
                '',
                '`4852A0` 呼 C.v63，`4868C5` 的回值先存 float，XZ 距離重算 +1580；`48541B` 走 D 專支，`48543F` 才到持球 S，組仍是 22:2 才在 `485676` 加秒。第 1…12 步兩鍵未按。給每次 v63 相同讀值，**不是**從[骨架回寫](steal-track.md)推定不移動。兩人水平距約 1，位置均在矩形內。',
                *rows,
                '',
                '* 區 12 的 `4BED56` 跳過 `4BED6A`、`4BEDA7`。S 另到 `4B16D9` 仍能每次清秒；S 也不到時，第 9 步起先擋在 +1868。**兩條都無法靠這次 D 打斷**。看到 +1916 改變也不等於讀了 U+52。',
                '* 新側的 2 在 (−6.75,0,0)，7 在 (−5.75,0,0)。舊側距 17.25，若之前那次 v63 球 1、角色 1、旗零，區 12 可[設旗](step-drop.md)；這次距 3.75，區 8 可以用旗。等距 6.25 還在區 8，稍遠就不行。',
                '* 「另給」獨立指定 L+356=(0,0,3)、管理器 +40=1，**不是上述流程的產物**。下一張[六人對照](jumper-example.md)分三個起點重算提案、回覆與當步先後。區退不列 sector，即使單測純幾何也可給出一個數字。',
            ],
        ],
        check,
    )
