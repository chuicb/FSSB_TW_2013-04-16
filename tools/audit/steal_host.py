"""Local Host's 1009 branch. Keep the pass timer separate from the pickup latch and from B timers."""

from itertools import product
from typing import NamedTuple

from client import instructions, require, row, single, table
from creation_ui import witnesses
from passing_probe import CHAR, slots
from passing_ranges import neighbor
from pick_host import Gate, tick
from pick_relay import coordinates
from steal_probe import document, number
from step_probe import reals
from step_spatial import diff, fmt, length, vec

TABLES = {
    'steal-host': 'K in65C0 H144 H128 node4 distance value compare reply cause flag65C0 setOther4 setSelf4 H116 after128 H140 H148 H188 clock',
    'steal-host-gap': 'sample short player hostPoint target xz dist3 limit value reply',
    'steal-host-time': 'H96 H152 dt tick after96 after128 after152 after144 replyIf1',
    'steal-host-order': 'pair order player target value prior65C0 priorNode4 prior128 reply flag65C0 H128 H188 after2 after7 after8',
}


class Board(NamedTuple):
    latch: Gate = Gate(1, 2)
    flag: int = 1
    wait: int = 0
    elapsed: float = 0.0
    nodes: tuple = ((2, 1), (7, 0), (8, 0))


class Reply(NamedTuple):
    value: int
    cause: str
    distance: float | None
    after: Board
    clear: int | None = None
    give: int | None = None
    mark: int | None = None
    reset: int | None = None
    pending: int | None = None
    clock: int | None = None


def advance(board, dt):
    gate = tick(board.latch, dt)
    t = single(board.elapsed + single(dt)) if board.wait else board.elapsed
    if board.wait and t > 1:
        return board._replace(latch=gate, wait=0, elapsed=0.0)
    return board._replace(latch=gate, elapsed=t)


def resolve(b, actor, target, value, point, position, k=2):
    """One branch with stable nodes, given proposal coordinates already reduced to X,Z. No other updates."""
    require(value in range(8) and actor != target, 'distinct players, known value')
    if b.flag != 1 or b.wait:
        return Reply(0, '65C0' if b.flag != 1 else 'H144', None, b)
    if not value:
        return Reply(0, '零', None, b)
    nodes = dict(b.nodes)
    d = clear = give = None
    gate = b.latch
    if value <= 4:
        d = length(diff(vec(position), vec(point)))
        if d > 2:
            return Reply(0, '三軸', d, b)
        if target in nodes:
            if not nodes[target]:
                return Reply(0, '節點', d, b)
            nodes[target] = clear = 0
    if value == 1:
        if actor in nodes:
            nodes[actor] = give = 1
        gate = gate._replace(key=actor)
    else:
        gate = gate._replace(locked=0)
    after = b._replace(latch=gate, flag=1 if value == 1 else 2, nodes=tuple(nodes.items()))
    return Reply(
        value,
        '保留',
        d,
        after,
        clear,
        give,
        1 if value <= 4 else None,
        0 if value >= 5 else None,
        int(value >= 5),
        (24 if k == 2 else 20) if value == 1 else None,
    )


def verify(c):
    slots(c, CHAR, {35: 0x47C800})
    instructions(
        c,
        {
            0xA56B17: 'mov dword ptr [0x11b65c0], 1',
            0xA56B44: 'mov dword ptr [eax + 0x94], 0',
            0xA56D52: 'mov dword ptr [eax + 4], 1',
            0xA4543A: 'mov dword ptr [eax + 0x90], 0',
            0xA4F395: 'mov dword ptr [ecx + 0x90], 1',
            0xA4F3AE: 'call 0xa57890',
            0xA4A7E4: 'cmp dword ptr [edx + 0x90], 0',
            0xA4A7EB: 'je 0xa4a83f',
            0xA4A7F3: 'fld dword ptr [eax + 0x98]',
            0xA4A7F9: 'fadd dword ptr [ebp + 8]',
            0xA4A802: 'fstp dword ptr [ecx + 0x98]',
            0xA4A80E: 'fld dword ptr [edx + 0x98]',
            0xA4A814: 'fcomp qword ptr [0x111e330]',
            0xA4A81C: 'test ah, 0x41',
            0xA4A81F: 'jne 0xa4a83f',
            0xA4A827: 'fldz',
            0xA4A829: 'fstp dword ptr [eax + 0x98]',
            0xA4A835: 'mov dword ptr [ecx + 0x90], 0',
            0xA587BC: 'mov dword ptr [ecx + 0x90], 0',
            0xA50DC6: 'fldz',
            0xA50DC8: 'fstp dword ptr [ebp - 0x4034]',
            0xA50DCE: 'cmp dword ptr [0x11b65c0], 1',
            0xA50DD5: 'jne 0xa50de6',
            0xA50DDD: 'cmp dword ptr [eax + 0x90], 0',
            0xA50DE4: 'je 0xa50dea',
            0xA50DE6: 'mov byte ptr [ebp - 0x11], 0',
            0xA50DEA: 'movzx ecx, byte ptr [ebp - 0x11]',
            0xA50DEE: 'cmp ecx, 1',
            0xA50DF1: 'je 0xa50e12',
            0xA50DF3: 'movzx edx, byte ptr [ebp - 0x11]',
            0xA50DF7: 'cmp edx, 2',
            0xA50DFA: 'je 0xa50e12',
            0xA50DFC: 'movzx eax, byte ptr [ebp - 0x11]',
            0xA50E00: 'cmp eax, 3',
            0xA50E03: 'je 0xa50e12',
            0xA50E05: 'movzx ecx, byte ptr [ebp - 0x11]',
            0xA50E09: 'cmp ecx, 4',
            0xA50E0C: 'jne 0xa50f46',
            0xA50E31: 'movzx ecx, byte ptr [ebp - 0x4039]',
            0xA50E3F: 'call 0x57b2b0',
            0xA50E67: 'mov eax, dword ptr [edx + 0x8c]',
            0xA50E6D: 'call eax',
            0xA50E6F: 'lea ecx, [ebp - 0x4038]',
            0xA50E76: 'lea edx, [ebp - 0x4050]',
            0xA50E7D: 'lea ecx, [ebp - 0x405c]',
            0xA50E83: 'call 0x477f30',
            0xA50E88: 'lea ecx, [ebp - 0x4050]',
            0xA50E8E: 'call 0x487d10',
            0xA50E93: 'fcomp qword ptr [0x111e350]',
            0xA50E9B: 'test ah, 0x41',
            0xA50E9E: 'jne 0xa50ea9',
            0xA50EA0: 'mov byte ptr [ebp - 0x11], 0',
            0xA50EA4: 'jmp 0xa50f46',
            0xA50EA9: 'movzx eax, byte ptr [ebp - 0x4039]',
            0xA50EB7: 'add ecx, 8',
            0xA50EBA: 'call 0xa5b4a0',
            0xA50ED4: 'cmp dword ptr [ebp - 0x406c], 0',
            0xA50EDB: 'je 0xa50eee',
            0xA50EE9: 'cmp eax, dword ptr [edx + 0x20]',
            0xA50EEC: 'jb 0xa50efa',
            0xA50F00: 'mov edx, dword ptr [ecx + 0x10]',
            0xA50F09: 'mov ecx, dword ptr [edx + eax*4]',
            0xA50F12: 'cmp dword ptr [ebp - 0x4068], 0',
            0xA50F19: 'je 0xa50f46',
            0xA50F21: 'cmp dword ptr [edx + 4], 0',
            0xA50F25: 'jne 0xa50f2d',
            0xA50F27: 'mov byte ptr [ebp - 0x11], 0',
            0xA50F33: 'cmp dword ptr [eax + 4], 0',
            0xA50F37: 'je 0xa50f46',
            0xA50F3F: 'mov dword ptr [ecx + 4], 0',
            0xA50F46: 'movzx edx, byte ptr [ebp - 0x11]',
            0xA50F4A: 'cmp edx, 1',
            0xA50F4D: 'jne 0xa5105e',
            0xA50F59: 'mov byte ptr [eax + 0x74], 1',
            0xA50F5D: 'movzx ecx, byte ptr [ebp - 0x4026]',
            0xA50F6E: 'call 0xa5b4a0',
            0xA50F88: 'cmp dword ptr [ebp - 0x4074], 0',
            0xA50F8F: 'je 0xa50fa2',
            0xA50F9D: 'cmp ecx, dword ptr [eax + 0x20]',
            0xA50FA0: 'jb 0xa50fae',
            0xA50FB4: 'mov eax, dword ptr [edx + 0x10]',
            0xA50FBD: 'mov edx, dword ptr [eax + ecx*4]',
            0xA50FC6: 'cmp dword ptr [ebp - 0x4070], 0',
            0xA50FCD: 'je 0xa50fdc',
            0xA50FD5: 'mov dword ptr [eax + 4], 1',
            0xA50FDC: 'movzx ecx, byte ptr [ebp - 0x4026]',
            0xA50FE9: 'mov dword ptr [edx + 0xbc], ecx',
            0xA50FEF: 'mov dword ptr [0x11b65c0], 1',
            0xA50FFF: 'mov dword ptr [eax + 0x94], 0',
            0xA5102E: 'mov edx, dword ptr [ecx + 0x1298]',
            0xA5103A: 'cmp dword ptr [ebp - 0x40bc], 2',
            0xA51041: 'jne 0xa5104f',
            0xA51043: 'mov dword ptr [0x1188620], 0x18',
            0xA5104F: 'mov dword ptr [0x1188620], 0x14',
            0xA51059: 'jmp 0xa51104',
            0xA5105E: 'movzx eax, byte ptr [ebp - 0x11]',
            0xA51062: 'cmp eax, 2',
            0xA51065: 'je 0xa51079',
            0xA51067: 'movzx ecx, byte ptr [ebp - 0x11]',
            0xA5106B: 'cmp ecx, 3',
            0xA5106E: 'je 0xa51079',
            0xA51070: 'movzx edx, byte ptr [ebp - 0x11]',
            0xA51074: 'cmp edx, 4',
            0xA51077: 'jne 0xa510af',
            0xA5107F: 'mov dword ptr [eax + 0x80], 0',
            0xA51089: 'mov dword ptr [0x11b65c0], 2',
            0xA51099: 'mov byte ptr [ecx + 0x74], 1',
            0xA510A3: 'mov dword ptr [edx + 0x94], 0',
            0xA510AD: 'jmp 0xa51104',
            0xA510AF: 'movzx eax, byte ptr [ebp - 0x11]',
            0xA510B3: 'cmp eax, 5',
            0xA510B6: 'je 0xa510ca',
            0xA510B8: 'movzx ecx, byte ptr [ebp - 0x11]',
            0xA510BC: 'cmp ecx, 6',
            0xA510BF: 'je 0xa510ca',
            0xA510C1: 'movzx edx, byte ptr [ebp - 0x11]',
            0xA510C5: 'cmp edx, 7',
            0xA510C8: 'jne 0xa51104',
            0xA510CA: 'mov dword ptr [0x11b65c0], 2',
            0xA510DA: 'mov dword ptr [eax + 0x80], 0',
            0xA510EA: 'mov dword ptr [ecx + 0x8c], 0',
            0xA510FA: 'mov dword ptr [edx + 0x94], 1',
            0xA51104: 'cmp dword ptr [0x11b6a68], 0',
            0x487D1C: 'fld dword ptr [eax]',
            0x487D21: 'fmul dword ptr [ecx]',
            0x487D26: 'fld dword ptr [edx + 4]',
            0x487D2C: 'fmul dword ptr [eax + 4]',
            0x487D2F: 'faddp st(1)',
            0x487D34: 'fld dword ptr [ecx + 8]',
            0x487D3A: 'fmul dword ptr [edx + 8]',
            0x487D3D: 'faddp st(1)',
            0x487D45: 'call 0xb33bf0',
            0x487D4D: 'fstp dword ptr [ebp - 8]',
            0x487D50: 'fld dword ptr [ebp - 8]',
        },
    )
    reals(c, {0xA4A814: 1, 0xA50E93: 2})
    witnesses(
        c,
        {
            838478: '*(_DWORD *)(this + 144) = 0;',
            840524: 'if ( *(_DWORD *)(this + 144) != 0 )',
            840526: '*(float *)(this + 152) = *(float *)(this + 152) + *(float *)&a2;',
            840527: 'if ( *(float *)(this + 152) > 1.0 )',
            840529: '*(float *)(this + 152) = 0.0;',
            840530: '*(_DWORD *)(this + 144) = 0;',
            842340: '*(_DWORD *)(this + 144) = 1;',
            842341: 'sub_A57890((_DWORD **)this, v25, 1);',
            845782: '*(_DWORD *)(this + 144) = 0;',
            842965: 'if ( dword_11B65C0 != 1 || *(_DWORD *)(this + 144) != 0 )',
            842966: 'v23 = 0;',
            842967: 'if ( v23 == 1 || v23 == 2 || v23 == 3 || v23 == 4 )',
            842970: 'v9 = sub_57B2B0(v10, v15);',
            842972: 'sub_477F30(v11, v12, (float *)v16);',
            842973: 'if ( sub_487D10(v12) <= 2.0 )',
            842975: 'v7 = sub_A5B4A0((_DWORD *)(this + 8), v15);',
            842976: 'if ( v7 != 0 && v7 < *(_DWORD *)(this + 40) )',
            842982: 'if ( *(_DWORD *)(v8 + 4) != 0 )',
            842983: '*(_DWORD *)(v8 + 4) = 0;',
            842985: 'v23 = 0;',
            842990: 'v23 = 0;',
            842996: '*(_BYTE *)(this + 116) = 1;',
            843003: '*(_DWORD *)(v6 + 4) = 1;',
            843004: '*(_DWORD *)(this + 188) = v19;',
            843005: 'dword_11B65C0 = 1;',
            843006: '*(_DWORD *)(this + 148) = 0;',
            843008: 'dword_1188620 = 24;',
            843010: 'dword_1188620 = 20;',
            843015: '*(_DWORD *)(this + 128) = 0;',
            843016: 'dword_11B65C0 = 2;',
            843017: '*(_BYTE *)(this + 116) = 1;',
            843018: '*(_DWORD *)(this + 148) = 0;',
            843023: 'dword_11B65C0 = 2;',
            843024: '*(_DWORD *)(this + 128) = 0;',
            843025: '*(_DWORD *)(this + 140) = 0;',
            843026: '*(_DWORD *)(this + 148) = 1;',
            159189: 'v5 = *(this + 1) - a3[1];',
            166808: '(this + 1) * *(this + 1) + (double)*(this + 2) * *(this + 2));',
        },
    )


def report(c, record, check):
    verify(c)
    for k, mode, wait, lock, node, d, value in product(
        (1, 2), (1, 2), (0, 1), (0, 1), (0, 1), (1, 2, neighbor(2, 1)), range(8)
    ):
        b = Board(Gate(lock, 2), mode, wait, nodes=((2, node), (7, 0)))
        a = resolve(b, 7, 2, value, (0, 0, 0), (0, 0, d), k)
        h = a.after
        record(
            'steal-host',
            k,
            mode,
            wait,
            lock,
            node,
            number(d),
            value,
            int(a.distance is not None),
            a.value,
            a.cause,
            h.flag,
            a.clear,
            a.give,
            a.mark,
            h.latch.locked,
            a.reset,
            a.pending,
            h.latch.key,
            a.clock,
        )
    gaps = table('例', '短值', '讀入提案', '持球人', 'd', '回值')
    for (label, p, r), short in product(
        (
            ('六人', (0, 0, 5.75), (0, 0, 6.75)),
            ('正好', (0, 2, 5.75), (0, 0, 7.75)),
            ('對方抬高', (0, 0, 5.75), (0, 2, 6.75)),
            ('另給位置', (0, 0, 5.7506), (0, 0, 7.7505)),
        ),
        (0, 1),
    ):
        q = coordinates(p, short)
        pos = vec(r)
        a = resolve(Board(), 7, 2, 3, q, pos)
        x, _, z = diff(q, pos)
        record(
            'steal-host-gap',
            label,
            short,
            fmt(vec(p)),
            fmt(q),
            fmt(pos),
            number(length((x, 0, z))),
            number(a.distance),
            2,
            3,
            a.value,
        )
        gaps.append(row(label, short, fmt(q), fmt(pos), number(a.distance), a.value))
    for e, t in product((0, 0.625), repeat=2):
        b = Board(Gate(1, 2, e), wait=1, elapsed=t)
        for i in range(10):
            a = resolve(b, 7, 2, 1, (0, 0, 0), (1, 0, 0))
            record(
                'steal-host-time', e, t, 0.125, i, b.latch.elapsed, b.latch.locked, b.elapsed, b.wait, a.value
            )
            b = advance(b, 0.125)
    for u, v in product((0, 1, 3, 6), repeat=2):
        b = Board()
        for j, (key, value) in enumerate(((7, u), (8, v)), 1):
            a = resolve(b, key, 2, value, (0, 0, 0), (0, 0, 1))
            h = a.after
            record(
                'steal-host-order',
                f'{u},{v}',
                j,
                key,
                2,
                value,
                b.flag,
                dict(b.nodes)[2],
                b.latch.locked,
                a.value,
                h.flag,
                h.latch.locked,
                h.latch.key,
                *(dict(h.nodes)[i] for i in (2, 7, 8)),
            )
            b = h
    document(
        'host',
        '打掉交 3，Host 也回 3 嗎？',
        [
            [
                '## 兩個 1 秒欄與球的兩個計時器分開',
                '',
                '`A50C40` 是本版 **Host 分支**。先要 `11B65C0 == 1`、H+144 零，否則第五值改 0。不是問 B+1343、B+1332，也不是問[撿球鎖 H+128](pick-host.md)。',
                '',
                '* [1013](pick-host.md) 普通取球可置 65C0=1、節點 +4=1、H+128=1。另一邊 [1003](passing-relay.md) 尾 `A4F395` 置 H+144=1；這個寫點不清 +152。',
                '* Host.v3 末段若走到，+128 配 float +96，+144 配 +152，各自非零才累加、嚴格 >1 才同清。`steal-host-time` 單跑這兩段，兩計時起零，.125 要九次，不推斷實際先後。',
            ],
            [
                '## 從 [1009](steal-relay.md) 第五值看寫入',
                '',
                '| 仍有的值 | 本支處理（僅列寫點） |',
                '| --- | --- |',
                '| 1…4 | 先拿第四欄查得的角色 **v35 三軸**量到提案 X,0,Z。大於 2 改零；在界內且查得節點才比 +4，零改零、非零清 +4。這兩次查找不等同，算例固定角色、節點齊全。 |',
                '| 留 1 | H+116=1，首鍵節點存在置 +4=1，H+188=首鍵、65C0=1、H+148=0；K=2 寫 24，餘寫 20。不是對照新舊隊才寫。 |',
                '| 留 2…4 | H+128 清，65C0=2，H+116=1、+148=0。 |',
                '| 5…7 | 另一路 H+128、+140 清，65C0=2，H+148=1；不作上一列的節點變更。 |',
                '| 0 | 不做上述結果分支寫入，仍往同號收尾。 |',
                '',
                'H+188 仍是 2 不一定表示 2 仍持球。`steal-host-order` 固定鍵 7 再鍵 8，都指原持球人 2，兩次間不插更新。先回 1 再問 1：第二筆讀到 2 的節點已清。先回 3 再問 1：第二筆遇到 65C0=2。這是同一分支的順序算例，不是比賽裁決。',
            ],
            [
                '## 2.0 包含等號',
                '',
                '固定其餘條件通過、提案結果 3。對方座標另給，不是前一步量到的 `BALL`。末例為[短值](passing-precision.md)捨去低位的邊界對照，不主張曾發生這個位移。',
                *gaps,
            ],
        ],
        check,
    )
