"""1016 at the local Host. The pre-existing player mark and H140 need not agree."""

from itertools import product
from typing import NamedTuple

from board_finish import NUMBERS
from board_host import Host, accept, initial
from board_origin import aim, pick
from board_probe import document
from client import instructions, require, row, single, table
from creation_ui import csv, witnesses
from jumper_origin import GOAL, UNIT, turn, world
from opening_probe import sites
from passing_precision import value, word
from releases import query_time
from solutions import SET, manifest
from steal_probe import number

TABLES = {
    'board-follow': 'H136 H132 node4 H108 H140 H128 input stop reply next136 next4 next140 next128 flag65C0 write88',
    'board-repeat': 'case firstOp secondOp key H188 H140 node2 node7 input stop reply new4 next140 next136 flag65C0',
    'board-clock88': 'no list sign sector index short Q atHost T H88 Q128',
}


class Follow(NamedTuple):
    cause: str
    reply: int
    after: Host
    h128: int
    write: float | None = None


def process(h, key, v, t, duration, h128=0):
    """Given a resolved node. None in write = H+88 not touched. Only accepted positive cases read a solution."""
    mark = h.node(key)
    require(mark is not None and 0 <= v <= 255, 'known player and byte')
    for reason, flag in (('H136', h.h136), ('H132', h.h132), ('節點', not mark), ('H108', h.h108)):
        if flag:
            return Follow(reason, 0, h, h128)
    if not v:
        return Follow('原零', 0, h._replace(flag=2), 0)
    require(duration is not None, 'expected Host solution')
    nodes = tuple((k, 0 if k == key else a) for k, a in h.nodes)
    return Follow(
        '保留', v, h._replace(nodes=nodes, h136=1, h140=0, flag=3), h128, single(single(t) + single(duration))
    )


def real(t, short):
    return value(word(t)) if short else single(t)


def cases():
    """Two prior 1011 applications at most. 6702 for the missed 11:3 is already past."""
    h = initial([0.125] * 9)._replace(flag=2)
    for label, ops, key, v in (
        ('留一次', ((2, 1),), 2, 1),
        ('同鍵再來', ((2, 1), (2, 1)), 2, 1),
        ('另一人再來', ((2, 1), (7, 1)), 2, 1),
        ('另一人節點', ((2, 1),), 7, 1),
        ('另一人已清', ((2, 1), (7, 1)), 7, 1),
        ('提零', ((2, 0),), 2, 0),
        ('有標提零', ((2, 1),), 2, 0),
        ('先前的標', (), 7, 1),
    ):
        b = h
        history = []
        for k, i in ops:
            r = accept(b, k, i)
            history.append(f'{k}:{i}→{r.value}')
            b = r.after
        yield label, history, b, key, v, process(b, key, v, 0.5, 0.75)


def verify(c):
    require(sites(c, 0xA4BE60, 0xA55C20) == (0xA4C222,), 'Host 1016')
    instructions(
        c,
        {
            0xA481FC: 'mov dword ptr [eax + 0x88], 0',
            0xA48209: 'mov dword ptr [ecx + 0x84], 0',
            0xA4829F: 'mov dword ptr [0x11b65c0], 2',
            0xA482AC: 'mov dword ptr [eax + 0x80], 0',
            0xA4C222: 'call 0xa55c20',
            0xA55C83: 'cmp dword ptr [0x11b6a68], 0',
            0xA55CBA: 'lea eax, [ebp - 0x11]',
            0xA55CE4: 'lea eax, [ebp - 0x4058]',
            0xA55CEE: 'call 0xc6f140',
            0xA55D6B: 'mov dx, word ptr [ebp - 0x4058]',
            0xA55D87: 'call 0xa424b0',
            0xA55D8C: 'fstp dword ptr [ebp - 0x404c]',
            0xA55DC1: 'lea ecx, [ebp - 0x11]',
            0xA55DC8: 'call 0xc6f0e0',
            0xA55DEB: 'lea ecx, [ebp - 0x404c]',
            0xA55DF5: 'call 0xc6f2c0',
            0xA55DFA: 'lea edx, [ebp - 0x4034]',
            0xA55E04: 'call 0xc6f1a0',
            0xA55E09: 'lea eax, [ebp - 0x12]',
            0xA55E10: 'call 0xc6f0e0',
            0xA55E15: 'lea ecx, [ebp - 0x4025]',
            0xA55E1F: 'call 0xc6f0e0',
            0xA55E2C: 'movzx edx, byte ptr [ebp - 0x402e]',
            0xA55E3A: 'add ecx, 8',
            0xA55E3D: 'call 0xa5b4a0',
            0xA55E57: 'cmp dword ptr [ebp - 0x403c], 0',
            0xA55E6C: 'cmp edx, dword ptr [ecx + 0x20]',
            0xA55E6F: 'jb 0xa55e7d',
            0xA55E83: 'mov ecx, dword ptr [eax + 0x10]',
            0xA55E8C: 'mov eax, dword ptr [ecx + edx*4]',
            0xA55E8F: 'mov dword ptr [ebp - 0x402c], eax',
        },
    )
    instructions(
        c,
        {
            0xA55E9B: 'cmp dword ptr [ecx + 0x88], 0',
            0xA55EA2: 'jne 0xa55ecd',
            0xA55EAA: 'cmp dword ptr [edx + 0x84], 0',
            0xA55EB1: 'jne 0xa55ecd',
            0xA55EB9: 'cmp dword ptr [eax + 4], 0',
            0xA55EBD: 'je 0xa55ecd',
            0xA55EC5: 'movzx edx, byte ptr [ecx + 0x6c]',
            0xA55ECB: 'je 0xa55ed6',
            0xA55ECD: 'mov byte ptr [ebp - 0x11], 0',
            0xA55ED1: 'jmp 0xa55fa0',
            0xA55ED6: 'movzx eax, byte ptr [ebp - 0x11]',
            0xA55EDC: 'je 0xa55f86',
            0xA55EE8: 'mov dword ptr [ecx + 0x88], 1',
            0xA55EF2: 'cmp dword ptr [ebp - 0x402c], 0',
            0xA55F01: 'mov dword ptr [edx + 4], 0',
            0xA55F08: 'movzx eax, byte ptr [ebp - 0x4025]',
            0xA55F0F: 'push eax',
            0xA55F10: 'mov ecx, dword ptr [ebp - 0x4034]',
            0xA55F16: 'push ecx',
            0xA55F17: 'movzx edx, byte ptr [ebp - 0x12]',
            0xA55F1B: 'push edx',
            0xA55F32: 'mov eax, dword ptr [edx + 0x48]',
            0xA55F39: 'call 0x5542e0',
            0xA55F4A: 'call 0x5de810',
            0xA55F4F: 'fstp dword ptr [ebp - 0x4060]',
            0xA55F55: 'fld dword ptr [ebp - 0x404c]',
            0xA55F5B: 'fadd dword ptr [ebp - 0x4060]',
            0xA55F67: 'fstp dword ptr [ecx + 0x58]',
            0xA55F6A: 'mov dword ptr [0x11b65c0], 3',
            0xA55F7A: 'mov dword ptr [edx + 0x8c], 0',
            0xA55F84: 'jmp 0xa55fa0',
            0xA55F8C: 'mov dword ptr [eax + 0x80], 0',
            0xA55F96: 'mov dword ptr [0x11b65c0], 2',
            0x5DE81A: 'fld dword ptr [eax + 4]',
            0xA55FE3: 'movzx ecx, byte ptr [ebp - 0x11]',
            0xA55FEE: 'call 0xc6f680',
            0xA56085: 'fld dword ptr [ebp - 0x404c]',
            0xA560A1: 'call 0x9a7f70',
            0xA560C9: 'call 0xc6f5c0',
            0xA5613E: 'movzx edx, byte ptr [ebp - 0x11]',
            0xA56149: 'call 0xc6f680',
            0xA56179: 'fld dword ptr [ebp - 0x404c]',
            0xA56188: 'call 0xc6f880',
            0xA5618D: 'mov eax, dword ptr [ebp - 0x4034]',
            0xA5619F: 'movzx ecx, byte ptr [ebp - 0x12]',
            0xA561AF: 'movzx edx, byte ptr [ebp - 0x4025]',
            0xA561C2: 'push 1',
            0xA561D1: 'call 0xa57890',
        },
    )
    instructions(
        c,
        {
            0xA1EE52: 'fld dword ptr [ebp + 0x24]',
            0xA1EE5E: 'call 0x9a7f70',
            0xA1EEDE: 'call 0xc6f5c0',
            0xA1EF7C: 'fld dword ptr [ebp + 0x24]',
            0xA1F065: 'call 0xc6f140',
            0xA1F0D9: 'call 0xa424b0',
            0xA1F0DE: 'mov ecx, dword ptr [ebp + 0x20]',
            0xA1F0E1: 'fstp dword ptr [ecx]',
        },
    )
    witnesses(
        c,
        {
            839635: '*(_DWORD *)(this + 136) = 0;',
            839636: '*(_DWORD *)(this + 132) = 0;',
            839645: 'dword_11B65C0 = 2;',
            841132: 'case 1016:',
            822136: 'v16 = sub_9A7F70(a9);',
            822153: 'sub_C6F880((int)v21, *(float *)&a9);',
            822206: '*a7 = sub_A424B0(v11);',
            822216: 'sub_C6F2C0(a1, a7);',
            844765: '*(float *)&v14 = sub_A424B0(v11);',
            844775: 'sub_C6F2C0(a2, &v14);',
            844781: 'v17 = sub_A5B4A0((_DWORD *)(this + 8), v20);',
            844782: 'if ( v17 != 0 && v17 < *(_DWORD *)(this + 40) )',
            844783: 'v22 = *(_DWORD *)(*(_DWORD *)(this + 24) + 4 * v17);',
            844786: 'if ( *(_DWORD *)(this + 136) != 0',
            844787: '|| *(_DWORD *)(this + 132) != 0',
            844788: '|| *(_DWORD *)(v22 + 4) == 0',
            844789: '|| *(_BYTE *)(this + 108) != 0 )',
            844791: 'v27 = 0;',
            844793: 'else if ( v27 != 0 )',
            844795: '*(_DWORD *)(this + 136) = 1;',
            844797: '*(_DWORD *)(v22 + 4) = 0;',
            844802: 'v10 = (float *)sub_5542E0(v3, v5, v6, v7);',
            844804: '*(float *)(this + 88) = *(float *)&v14 + v9;',
            844805: 'dword_11B65C0 = 3;',
            844806: '*(_DWORD *)(this + 140) = 0;',
            844810: '*(_DWORD *)(this + 128) = 0;',
            844811: 'dword_11B65C0 = 2;',
            844823: 'v18 = sub_9A7F70(v14);',
            844831: 'sub_C6F680((int)v24, v27);',
            844834: 'sub_C6F880((int)v24, *(float *)&v14);',
            844836: 'sub_C6F780((int)v24, v19);',
            844839: 'sub_A57890((_DWORD **)this, v24, 1);',
        },
    )


def report(c, sc, board_clips, shots, pool, record, check):
    verify(c)
    for i, j, k, l, m, r, v in product(*([range(2)] * 6), (0, 1, 2)):
        h = Host(h136=i, h132=j, nodes=((2, k),), h108=l, h140=m, flag=1)
        a = process(h, 2, v, 0.5, 0.75, r)
        b = a.after
        record(
            'board-follow',
            i,
            j,
            k,
            l,
            m,
            r,
            v,
            a.cause,
            a.reply,
            b.h136,
            b.node(2),
            b.h140,
            a.h128,
            b.flag,
            number(a.write),
        )
    rows = table(
        '對照',
        '先前 1011：鍵:提→回',
        '188 / 140',
        '節點 2 / 7',
        '1016 鍵:提',
        '原因',
        '回',
        '該節點 / 140 / 136',
    )
    for label, prior, h, k, v, a in cases():
        b = a.after
        record(
            'board-repeat',
            label,
            *prior,
            *([''] * (2 - len(prior))),
            k,
            h.key,
            h.h140,
            h.node(2),
            h.node(7),
            v,
            a.cause,
            a.reply,
            b.node(k),
            b.h140,
            b.h136,
            b.flag,
        )
        rows.append(
            row(
                label,
                csv(prior) or '—',
                f'{h.key} / {h.h140}',
                f'{h.node(2)} / {h.node(7)}',
                f'{k}:{v}',
                a.cause,
                a.reply,
                f'{b.node(k)} / {b.h140} / {b.h136}',
            )
        )
    grid = manifest(sc.game_config[SET])[0]
    p = (9.25, 0, 0)
    yaw = turn(p, GOAL)[1]
    h = accept(Host(), 2, 1).after
    clock = table('18 號', '三欄', '短', '首段 Q', 'Host 讀', '解秒 T', '寫 H+88')
    for n, tag, sign, short in product(NUMBERS, 'MF', range(2), range(2)):
        clip = board_clips[18, n, tag][0]
        q = query_time(clip.event_time('ShootOut'))
        sample = shots.get((clip.source, clip.index))
        origin = world(p, yaw, UNIT, sample.origin.xyz) if sample else None
        index = aim(grid, n, GOAL, origin)[1].index
        token = 10000 * sign
        item = pick(pool, index, token, 0)
        t = real(q, short)
        a = process(h, 2, 1, t, item.duration)
        out = real(t, short)
        require(t == out and a.write is not None, '1016 time')
        record(
            'board-clock88',
            n,
            tag,
            sign,
            index,
            item.index,
            short,
            *map(number, (q, t, single(item.duration), a.write, out)),
        )
        if tag == 'M' and n in (9, 13) and (not short or sign):
            clock.append(
                row(
                    n,
                    csv((token, index, item.index)),
                    short,
                    *map(number, (q, t, single(item.duration), a.write)),
                )
            )
    document(
        'follow',
        '1016 不查 H+140，查的是那個人的節點',
        [
            [
                '## 同鍵連來兩次，第二次清的是誰？',
                '',
                '以下先有[1007](jumper-relay.md)，再給投失的 [6702](jumper-score.md) 到，故 +136、132 清、65C0=2，其他無干預。7 舊節點 +4 仍為 1，2 為 0。+116 已退；先讓 [1011](board-host.md) 來零到兩筆，再單獨看一筆 **1016**。兩種動作的第四值各自給定。',
                *rows,
                '',
                '這是 Host 欄位的反例，**不表示**當時的角色都能[按出](board-second.md)這些動作。尤其 7 的節點可以是先前留下的。H+188 不必等於 1016 的人；H+140=1 甚至可能同時遇到節點 0 或 1。',
                '* `A55C20` 限查到節點，依 H+136、132、該節點 +4 **零**、H+108 依序擋。擋到就 `A55ECD` 將第四值清零，**跳過下面兩臂**。',
                '* 沒擋、第四值本來 0，`A55F8C` 清 H+128、65C0=2。沒擋且非零：H+136=1，該節點 +4 清，H+88 寫下表的和，65C0=3，清 H+140。`board-follow` 初 65C0=1，另試第四值 2。',
                '* 三路都到 `A561D1`。沒有因此把第八值一起清成 0。回來 [512230](board-return.md) 還要分第四值。',
            ],
            [
                '## 為什麼第七欄是 .6333334，寫入 H+88 也是 .6333334？',
                '',
                '沿[正側範例](board-origin.md)，M、選解 r=0、第四值留 1。`A55F39` 用 **第九、八、十** 欄作 sector、正負、序號重查解，`A55F4A` 讀 T，`A55F67` 寫 f(第七欄+T)。',
                *clock,
                '',
                '13 的成功首解 T=0，所以原精度的和就是 Q。短支 `A55D87` 已轉回實數才相加，之後 `A560A1` 重取短值；[Q+128](board-relay.md) 存的是第七欄，不是那個和。表只追這次寫入，沒把 H+88 當遊戲端授球倒數或加分保證。',
            ],
        ],
        check,
    )
