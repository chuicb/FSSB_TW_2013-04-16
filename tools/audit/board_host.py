"""Only the 1011 and H+116 slices of the local Host. No assumption about arrival ticks."""

from itertools import product
from typing import NamedTuple

from board_probe import document
from client import instructions, require, row, single, table
from creation_ui import csv, witnesses
from passing_ranges import neighbor
from pick_host import TEAMS
from steal_host import Board, resolve
from steal_probe import number
from step_probe import reals

TABLES = {
    'board-host': 'H116 H140 H136 H132 H232 H108 node4 input stop reply new4 after140 after188 after65C0',
    'board-lock': 'start dt visit H112 H116 on1',
    'board-clock': 'H100 H148 oldTeam newTeam K after188 next148 writeClock',
    'board-order': 'value2 value7 order n player input prior140 prior4 cause reply H140 H188 node2 node7 flag65C0',
}
BLOCKS = (116, 140, 136, 132, 232, 108)


class Host(NamedTuple):
    """Default: +116 expired, 7 was credited for the steal; 1007(2,11:3) cleared 2's node only."""

    h116: int = 0
    h140: int = 0
    h136: int = 0
    h132: int = 0
    h232: int = 0
    h108: int = 0
    h112: float = 0.0
    key: int = 7
    nodes: tuple = ((2, 0), (7, 1))
    flag: int = 3
    h100: int = 0
    h148: int = 0
    h184: int = 0

    def node(self, k):
        return dict(self.nodes).get(k)


class Reply(NamedTuple):
    cause: str
    value: int
    after: Host
    clock: int | None = None


def tick(h, dt):
    if not h.h116:
        return h
    t = single(h.h112 + single(dt))
    return h._replace(h116=0, h112=0.0) if t > 1 else h._replace(h112=t)


def initial(times):
    """Assume H112 starts at zero; 11:3 present, no other block or side effect on these fields."""
    old = resolve(Board(), 7, 2, 1, (1, 0, 0), (0, 0, 0))
    require((old.value, old.mark, old.after.latch.key) == (1, 1, 7), 'steal relay')
    h = Host(h116=old.mark, nodes=tuple((k, v if k != 2 else 0) for k, v in old.after.nodes if k in (2, 7)))
    for dt in times:
        h = tick(h, dt)
    return h


def accept(h, key, value, teams=TEAMS, k=2):
    require(0 <= value <= 255, 'byte')
    cause = next((f'H{n}' for n, flag in zip(BLOCKS, h[:6], strict=True) if flag), '')
    out = 0 if cause else value
    nodes = tuple((p, int(bool(out)) if key == p else share) for p, share in h.nodes)
    if not out:
        return Reply(cause or '零', 0, h._replace(nodes=nodes))
    old = teams.get(h.key, -1) if h.node(h.key) is not None else -1
    new = teams.get(key, -1) if h.node(key) is not None else -1
    reset = (h.h100 == 1 or h.h148 == 1) and -1 not in (old, new) and old != new
    nxt = h._replace(h140=1, key=key, nodes=nodes, flag=1, h184=0, h148=0)
    return Reply('保留', out, nxt, (24 if k == 2 else 20) if reset else None)


def race(h, proposals, order):
    for key in order:
        r = accept(h, key, proposals[key])
        yield key, h, r
        h = r.after


def verify(c):
    instructions(
        c,
        {
            0xA50F59: 'mov byte ptr [eax + 0x74], 1',
            0xA50FE9: 'mov dword ptr [edx + 0xbc], ecx',
            0xA4FD7C: 'mov byte ptr [eax + 0x6c], 0',
            0xA50098: 'mov dword ptr [ecx + 4], 0',
            0xA500B0: 'mov dword ptr [eax + 0x84], 0',
            0xA500C0: 'mov dword ptr [ecx + 0x88], 0',
            0xA500D0: 'mov dword ptr [edx + 0x8c], 0',
            0xA500E0: 'mov dword ptr [eax + 0x80], 0',
            0xA5010A: 'mov byte ptr [eax + 0xe8], 0',
            0xA50117: 'mov byte ptr [ecx + 0x64], 0',
            0xA50121: 'mov byte ptr [edx + 0x65], 0',
            0xA5012B: 'mov dword ptr [eax + 0x94], 0',
            0xA50135: 'mov dword ptr [0x11b65c0], 3',
            0xA4A741: 'movzx edx, byte ptr [ecx + 0x74]',
            0xA4A745: 'test edx, edx',
            0xA4A747: 'je 0xa4a789',
            0xA4A749: 'mov eax, dword ptr [ebp - 0x81fc]',
            0xA4A74F: 'fld dword ptr [eax + 0x70]',
            0xA4A752: 'fadd dword ptr [ebp + 8]',
            0xA4A755: 'mov ecx, dword ptr [ebp - 0x81fc]',
            0xA4A75B: 'fstp dword ptr [ecx + 0x70]',
            0xA4A75E: 'mov edx, dword ptr [ebp - 0x81fc]',
            0xA4A764: 'fld dword ptr [edx + 0x70]',
            0xA4A767: 'fcomp qword ptr [0x111e330]',
            0xA4A76D: 'fnstsw ax',
            0xA4A76F: 'test ah, 0x41',
            0xA4A772: 'jne 0xa4a789',
            0xA4A774: 'mov eax, dword ptr [ebp - 0x81fc]',
            0xA4A77A: 'fldz',
            0xA4A77C: 'fstp dword ptr [eax + 0x70]',
            0xA4A77F: 'mov ecx, dword ptr [ebp - 0x81fc]',
            0xA4A785: 'mov byte ptr [ecx + 0x74], 0',
            0xA51523: 'call 0xa5b4a0',
            0xA51581: 'movzx ecx, byte ptr [eax + 0x74]',
            0xA51598: 'mov dword ptr [edx + 4], 0',
            0xA5159F: 'mov byte ptr [ebp - 0x11], 0',
            0xA515AE: 'cmp dword ptr [eax + 0x8c], 0',
            0xA515BD: 'cmp dword ptr [ecx + 0x88], 0',
            0xA515CC: 'cmp dword ptr [edx + 0x84], 0',
            0xA515DB: 'movzx ecx, byte ptr [eax + 0xe8]',
            0xA515EC: 'movzx eax, byte ptr [edx + 0x6c]',
            0xA51603: 'mov dword ptr [ecx + 4], 0',
            0xA5160A: 'mov byte ptr [ebp - 0x11], 0',
            0xA51613: 'movzx edx, byte ptr [ebp - 0x11]',
            0xA51625: 'mov dword ptr [eax + 0x8c], 1',
            0xA5163E: 'mov dword ptr [ecx + 4], 1',
            0xA5164B: 'movzx eax, byte ptr [edx + 0x64]',
            0xA5164F: 'cmp eax, 1',
            0xA5165A: 'cmp dword ptr [ecx + 0x94], 1',
            0xA5168A: 'mov eax, dword ptr [edx + 8]',
            0xA51699: 'mov edx, dword ptr [ecx + 0xbc]',
            0xA516B2: 'mov dword ptr [ecx + 0xbc], eax',
            0xA516C8: 'call 0xa5b4a0',
            0xA5172F: 'mov edx, dword ptr [ecx + 8]',
            0xA51738: 'cmp dword ptr [ebp - 0x406c], -1',
            0xA5173F: 'je 0xa517a8',
            0xA51741: 'cmp dword ptr [ebp - 0x4068], -1',
            0xA51748: 'je 0xa517a8',
            0xA5174A: 'mov eax, dword ptr [ebp - 0x406c]',
            0xA51750: 'cmp eax, dword ptr [ebp - 0x4068]',
            0xA51756: 'je 0xa517a8',
            0xA5177D: 'mov edx, dword ptr [ecx + 0x1298]',
            0xA51789: 'cmp dword ptr [ebp - 0x40d8], 2',
            0xA51792: 'mov dword ptr [0x1188620], 0x18',
            0xA5179E: 'mov dword ptr [0x1188620], 0x14',
            0xA517B7: 'mov dword ptr [ecx + 0xbc], eax',
            0xA517BD: 'mov dword ptr [0x11b65c0], 1',
            0xA517CD: 'mov dword ptr [edx + 0xb8], 0',
            0xA517DD: 'mov dword ptr [eax + 0x94], 0',
            0xA517F8: 'mov dword ptr [ecx + 4], 0',
            0xA51A73: 'push 1',
            0xA51A82: 'call 0xa57890',
        },
    )
    reals(c, {0xA4A767: 1})
    witnesses(
        c,
        {
            840506: 'if ( *(_BYTE *)(this + 116) != 0 )',
            840508: '*(float *)(this + 112) = *(float *)(this + 112) + *(float *)&a2;',
            840509: 'if ( *(float *)(this + 112) > 1.0 )',
            840511: '*(float *)(this + 112) = 0.0;',
            840512: '*(_BYTE *)(this + 116) = 0;',
            842568: '*(_BYTE *)(this + 108) = 0;',
            842613: 'v5 = sub_A5B4A0((_DWORD *)(this + 8), v21);',
            842619: '*(_DWORD *)(v6 + 4) = 0;',
            842623: '*(_DWORD *)(this + 140) = 0;',
            842627: '*(_BYTE *)(this + 232) = 0;',
            842630: '*(_DWORD *)(this + 148) = 0;',
            842631: 'dword_11B65C0 = 3;',
            842996: '*(_BYTE *)(this + 116) = 1;',
            843129: 'v18 = sub_A5B4A0((_DWORD *)(this + 8), v20);',
            843130: 'if ( v18 != 0 && v18 < *(_DWORD *)(this + 40) )',
            843134: 'if ( *(_BYTE *)(this + 116) != 0 )',
            843138: 'v25 = 0;',
            843140: 'else if ( *(_DWORD *)(this + 140) != 0',
            843142: '|| *(_DWORD *)(this + 132) != 0',
            843144: '|| *(_BYTE *)(this + 108) != 0 )',
            843150: 'else if ( v25 != 0 )',
            843152: '*(_DWORD *)(this + 140) = 1;',
            843154: '*(_DWORD *)(v22 + 4) = 1;',
            843155: 'if ( *(_BYTE *)(this + 100) == 1 || *(_DWORD *)(this + 148) == 1 )',
            843162: '*(_DWORD *)(this + 188) = v20;',
            843170: 'if ( v5 != -1 && v6 != -1 && v5 != v6 )',
            843173: 'dword_1188620 = 24;',
            843175: 'dword_1188620 = 20;',
            843180: '*(_DWORD *)(this + 188) = v20;',
            843182: 'dword_11B65C0 = 1;',
            843183: '*(_DWORD *)(this + 184) = 0;',
            843184: '*(_DWORD *)(this + 148) = 0;',
            843188: '*(_DWORD *)(v22 + 4) = 0;',
            843219: 'sub_A57890((_DWORD **)this, v23, 1);',
        },
    )


def report(c, record, check):
    verify(c)
    for flags, n, v in product(product((0, 1), repeat=6), (None, 0, 1), (0, 1, 2)):
        h = Host(*flags, nodes=() if n is None else ((2, n),))
        r = accept(h, 2, v)
        a = r.after
        record('board-host', *flags, n, v, r.cause, r.value, a.node(2), a.h140, a.key, a.flag)
    for start, dt in product((0.0, 0.5), (0.125, 0.25, neighbor(0.25, 1))):
        h = Host(h116=1, h112=start)
        for i in range(11):
            record('board-lock', start, number(dt), i, number(h.h112), h.h116, accept(h, 2, 1).value)
            h = tick(h, dt)
    for a, b, u, v, k in product((0, 1, 2), (0, 1, 2), (-1, 0, 1), (-1, 0, 1), (0, 1, 2)):
        r = accept(Host(h100=a, h148=b), 2, 1, {7: u, 2: v}, k)
        record('board-clock', a, b, u, v, k, r.after.key, r.after.h148, r.clock)
    h = initial([0.125] * 9)
    require(h == Host() and initial([0.125] * 8).h116, 'nine visits')
    rows = table('次序', '提值 2／7', '回值（依序）', 'H+188', '節點 +4（2／7）')
    for v, w, order in product(range(2), range(2), ((2, 7), (7, 2))):
        responses = []
        proposals = {2: v, 7: w}
        for i, (key, before, r) in enumerate(race(h, proposals, order), 1):
            a = r.after
            responses.append(r.value)
            record(
                'board-order',
                v,
                w,
                csv(order),
                i,
                key,
                proposals[key],
                before.h140,
                before.node(key),
                r.cause,
                r.value,
                a.h140,
                a.key,
                a.node(2),
                a.node(7),
                a.flag,
            )
        rows.append(row(csv(order), f'{v}／{w}', csv(responses), a.key, f'{a.node(2)}／{a.node(7)}'))
    document(
        'host',
        '先送 0 不佔 H+140；先保留 1 就不同',
        [
            [
                '## 要等的是哪一秒？',
                '',
                '只看本機 Host 內的 `A512D0`。前一站 [1009 留 1](steal-host.md) 令 H+116=1、H+188=7。再給 [1007 的 11:3](jumper-relay.md) 到達，`A50098` 清的是這次出手鍵 **2** 的節點 +4，不能順手也清 7。清 H+108、132、136、140、232、100、148 等；65C0 寫 3，沒有一併清 +116。',
                '* 自 H+112 零起，每次到 `A4A741` 且 +116 非零，+112 加秒存 float。**>1** 才清 +112、116。每次 .125，第八次仍擋，第九次才放。`board-lock` 的 visit 數到達此段的次數，和 C 的步數沒有固定比。',
                '* 另有 H+128／96、144／152，分屬[撿球](pick-host.md)和[抄截](steal-host.md)。這些、H+188 與 65C0 都不是這次的六個阻擋條件。',
            ],
            [
                '## 第四值與節點分開看',
                '',
                '按 H+116、140、136、132、232、108 順序，任一開把第四值清零。被擋或本就給 0，有該鍵的節點就清 +4。通過且輸入非零，**不問原 +4**，有節點置 +4=1，另置 H+140=1、+188=鍵、65C0=1，清 +184 和 +148。`A51A82` 在分歧後，回 0 也到。',
                '* `board-host` 另給無節點及輸入 2（比較非零，不推客戶端會發 2）。`board-clock` 先給非零通過，原 +100 或 +148 **恰 1** 且新舊節點 +8 皆非 −1、不同隊，才重寫 `1188620`（K=2 給 24，餘給 20）。',
                '* 下表兩人都有節點，+116 已退且其餘五項清。兩筆間沒有別的事。**回值按處理次序**，節點欄始終先列 2。',
                *rows,
                '',
                '兩筆都回 0 時，H+188 仍是 7，兩個節點都可以是 0。另一種邊例是同鍵連來兩次 1，第二次會清自己的節點而 H+140 不退；這會影響[1016](board-follow.md)。表不是官方伺服器規則，也不規定抵達次序。[下一站：回到 Game](board-relay.md)。',
            ],
        ],
        check,
    )
