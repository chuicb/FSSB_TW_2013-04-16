"""The early-return case must actually receive 1011 before 21 can see group 16."""

from itertools import product
from typing import NamedTuple

from alley_link import notices, step
from alley_lob import DT, RIM, WAIT, Try
from alley_probe import document
from assist_board import Seed
from assist_probe import display
from board_apply import Change, receive
from board_finish import choose
from board_host import Host, Reply, accept
from board_input import Keys, consume, cycle
from board_relay import vectors
from board_second import Second, allowed, decide, limit, radius
from board_shape import Shape, shape
from board_touch import event
from client import instructions, require, row, single, table
from creation_ui import csv, witnesses
from jumper_route import follow
from opening_probe import census
from origins import checked_sample
from passing_probe import hx
from passing_skills import draw, test_limit
from steal_probe import distance, number
from step_probe import reals

TABLES = {
    'alley-reset': 'H116 H140 H136 H132 H232 H108 input after1018 node1 node2 H148 reason reply after140 afterNode2',
    'alley-board': 'case path dt short press input why reply H140 node2 beforeU newGroup number value B1349 tipIfKept batch C1848 radius gap skill10 upgrade entry after ret site dunk fourth',
    'alley-solo': 'case step notices award B1348 B1349 C1748 role key prev queue after1272 after1348 after1349 after1344',
    'alley-upgrade': 'C1748 B1338 P682 P683 r odd drawn cut C1500 ret site dunk fourth firstNo finalNo',
}


def reset(h):
    """A51AC0: 1018 for player 1; model only fields carried to board_host.accept."""
    require(h.node(1) is not None, 'resolved sender node')
    return h._replace(
        h140=0, h136=0, h132=0, h232=0, h148=1, nodes=tuple((i, 0 if i == 1 else v) for i, v in h.nodes)
    )


class Case(NamedTuple):
    press: int = 14
    raw: int = 0
    name: str = '等五'
    dt: float = DT
    short: int = 0
    lag: bool = False
    lock: bool = False
    s10: bool = False
    timer: float = 0


CASES = {
    '等五灌': Case(),
    '等五補': Case(raw=32767),
    '早一步': Case(13),
    '早有補': Case(13, s10=True),
    '末一步': Case(25),
    '折回': Case(19, name='多四分一'),
    '外接': Case(8, name='外接'),
    '提早未取': Case(lag=True),
    '有鎖': Case(lock=True),
    '恰二成': Case(timer=0.2),
    '短值': Case(short=1),
    '短補': Case(raw=32767, short=1),
    '八分': Case(8, dt=2 * DT),
}


class Round(NamedTuple):
    spec: Case
    trial: Try
    reply: Reply
    change: Change
    pose: Shape
    tip: int
    delivery: tuple
    reason: str
    action: Second | None

    @property
    def next_step(self):
        return self.spec.press + 1


def second(value, raw, s10=False, s11=False, *, odd=False, tipped=0):
    take = bool(value and tipped != 1)
    success = take and test_limit(limit(up=True), odd, draw(raw))[1]
    return take, decide(value, success, s10, s11, up=True, tipped=tipped)


def play(spec, lob, clips, tracks):
    t = lob.trials[spec.press]
    first = cycle(Keys(), spec.dt, '+')
    require(first.deliver == (20,) and first.keys.first == 1 and not t.first.wrote16, 'poll only on first D')
    h = reset(Host(h116=int(spec.lock), key=1, nodes=((1, 1), (2, 0)), flag=1))
    r = accept(h, 2, t.offer.value, k=1)
    require(r.clock is None and r.after.node(2) == r.value, 'same team, node 2')
    center, target = vectors(t.player.point, t.offer.target, spec.short)
    ch = receive(WAIT, t.offer.no, r.value, center, target, t.ball, enabled=0, active=True)
    require(ch.old == WAIT and ch.new == (16, 1) and ch.set1349 == bool(ch.value) and ch.clear, 'apply on 1:19')
    (clip,) = clips[*ch.new, 'M']
    sample = checked_sample(clip, tracks[clip.source, clip.index], 'TipIn')
    pose = shape(ch.new[1], ch.value, ch.point, ch.target, sample)
    ticks = notices(clip, spec.dt)
    tip = step(ticks, 'TipIn')
    require(tip > 1, 'no TipIn on first push')
    batch = cycle(consume(first.keys), spec.dt, '-+')
    require(batch.deliver == (-20, -13, -20, 21) and not batch.keys.first, 'not a second poll')
    pair = ch.old if spec.lag else ch.new
    d = distance(center, RIM)
    ok = allowed(spec.timer, d, group=pair[0], role=t.player.role, ball=t.ball.state)
    why = (
        '未取' if spec.lag else '秒' if single(spec.timer) >= single(0.2) else '距' if d >= radius(50) else '進'
    )
    require(ok == (why == '進'), 'second D delivery')
    a = second(ch.value, spec.raw, spec.s10)[1] if ok else None
    return Round(spec, t, r, ch, pose, spec.press + tip + int(spec.lag), batch.deliver, why, a)


def branch(c, value, tipped, s10, a):
    """No old solution, +1348 set, 6AA8 off. Follow the actual direct jumps; no inferred caller."""
    if value:
        take = {0x511B19, 0x511B87}
        if tipped != 1:
            take.add(0x511C3D)
            if not a.dunk:
                take.add(0x511C9F)
    else:
        take = {0x511AC6} if s10 else {0x511AC6, 0x511E43}
    code = tuple(follow(c.asm(0x511A80), 0x511AAB, 0x511E68, take))
    pcs = {p for p, *_ in code}
    groups = [int(t.split(', ')[1], 0) for _, o, t, _ in code if o == 'mov' and '0x5dc],' in t]
    calls = [p for p, o, t, _ in code if (o, t) == ('call', '0x512960')]
    require(calls == ([a.site] if a.site else []) and groups[-1] == a.group, 'group and upgrade call')
    require((0x511CC3 in pcs) == bool(a.ret) and (0x511E62 in pcs) == (not value), 'al result')
    require(
        (0x511E3A in pcs) == (not value) and not pcs & {0x511D3A, 0x511D84, 0x511DDD, 0x511B64, 0x511BF0},
        'skills and direction',
    )
    require((0x511C95 in pcs) == bool(value and tipped != 1), '4CBF20')


def solo(name, z, clips, record):
    """Alternative with *only* action 20. Stop after TipIn. No 21 and no change on 1016."""
    s = z.spec
    (clip,) = clips[*z.change.new, 'M']
    b = Seed(up=True).initial(s.dt)
    f = bool(z.change.set1349)
    role = 2
    for i, tick in enumerate(notices(clip, s.dt), z.next_step + int(s.lag)):
        q = event(16, 'TipIn' if 'TipIn' in tick.notices else '', z.change.value, up=b.lob)
        mid = b
        if q.award:
            mid = b.give(2)
            role = 1
        after = mid.advance(s.dt)
        record(
            'alley-solo',
            name,
            i,
            csv(tick.notices),
            hx(q.award),
            int(b.lob),
            int(f),
            z.change.value,
            role,
            mid.keys.key,
            mid.keys.prev,
            csv(mid.keys.pending),
            after.keys.state,
            int(after.lob),
            int(f and after.lob),
            int(after.flag),
        )
        if i == z.tip:
            require('TipIn' in tick.notices and bool(q.award) == bool(z.change.value), 'single press')
            return
        b = after
    raise ValueError('no TipIn')


def verify(c):
    census(
        c,
        {
            0x511A80: (0x4C732F,),
            0x511EE0: (),
            0x512960: (0x511CAC, 0x511CBE, 0x511D74, 0x511DBE, 0x511E17, 0x511E5D, 0x512206, 0x512218),
        },
    )
    instructions(
        c,
        {
            0xA4C236: 'call 0xa51ac0',
            0xA51E37: 'mov dword ptr [eax + 4], 0',
            0xA51E44: 'mov dword ptr [ecx + 0x84], 0',
            0xA51E54: 'mov dword ptr [edx + 0x88], 0',
            0xA51E64: 'mov dword ptr [eax + 0x8c], 0',
            0xA51E74: 'mov dword ptr [ecx + 0x80], 0',
            0xA51E84: 'mov dword ptr [edx + 0x7c], 0',
            0xA51E91: 'mov dword ptr [eax + 0x78], 0',
            0xA51E9E: 'mov byte ptr [ecx + 0xe8], 0',
            0xA51EAB: 'mov dword ptr [edx + 0x94], 1',
            0xA51581: 'movzx ecx, byte ptr [eax + 0x74]',
            0xA515AE: 'cmp dword ptr [eax + 0x8c], 0',
            0xA515BD: 'cmp dword ptr [ecx + 0x88], 0',
            0xA515CC: 'cmp dword ptr [edx + 0x84], 0',
            0xA515DB: 'movzx ecx, byte ptr [eax + 0xe8]',
            0xA515EC: 'movzx eax, byte ptr [edx + 0x6c]',
            0xA51625: 'mov dword ptr [eax + 0x8c], 1',
            0xA5163E: 'mov dword ptr [ecx + 4], 1',
            0xA517B7: 'mov dword ptr [ecx + 0xbc], eax',
            0xA517BD: 'mov dword ptr [0x11b65c0], 1',
            0xA517DD: 'mov dword ptr [eax + 0x94], 0',
            0xA25D0C: 'call 0xa1e4e0',
            0xA25D17: 'cmp dword ptr [edx + 0x458], 0',
            0xA25D1E: 'je 0xa25d3d',
            0xA25D38: 'call 0xa17310',
            0xA25D53: 'call 0x549600',
            0xA17344: 'movzx eax, byte ptr [edx + 0x348]',
            0xA17373: 'mov edx, dword ptr [ecx + 0x1298]',
            0xA1741D: 'add ecx, 0x710',
            0xA1748C: 'call 0x554450',
            0xA17494: 'add ecx, 0x164',
            0xA18A50: 'call 0x50f470',
            0x50F5C3: 'cmp dword ptr [eax + 0x5dc], 0x12',
            0x50F5D4: 'je 0x50f7a8',
            0x50F5E6: 'movzx eax, byte ptr [edx + 0x544]',
            0x50F683: 'mov byte ptr [edx + 0x545], 1',
            0x50F690: 'add eax, 0x4bc',
            0x50F6AF: 'mov dword ptr [edx + 0x6d4], eax',
            0x50F6EE: 'mov dword ptr [ecx + 0x5dc], edx',
            0x50F709: 'add edx, 0x64c',
            0x50F7AE: 'mov dword ptr [ecx + 0x6d4], 0',
            0x50F7F1: 'mov dword ptr [edx + 0x5dc], eax',
            0x50F80C: 'add eax, 0x4bc',
            0x50F90C: 'call 0x49dbc0',
            0x49DC8B: 'call eax',
            0x48568D: 'call 0x50f930',
            0x50F9C0: 'fld dword ptr [edx + 0x738]',
            0x50F9CC: 'fstp dword ptr [eax + 0x738]',
            0x52FDD1: 'call 0x4d6650',
            0x480717: 'mov byte ptr [edx + 0x544], 0',
            0x480721: 'mov byte ptr [eax + 0x545], 0',
            0xA19F91: 'push 0x15',
            0xA19FA7: 'call eax',
            0x4D723C: 'call 0x4d1da0',
            0x4D1DBB: 'movzx edx, byte ptr [ecx + 0x344]',
            0x4D1E2D: 'cmp dword ptr [eax + 0x5dc], 0x10',
            0x4D1E4E: 'cmp dword ptr [ebp - 0xa8], 4',
            0x4D1E69: 'cmp dword ptr [ebp - 0xac], 2',
            0x4D1E7C: 'call 0x4c7230',
            0x4C723C: 'cmp dword ptr [eax + 0x5dc], 0x10',
            0x4C7279: 'cmp dword ptr [ecx + 0x5a4], 2',
            0x4C7289: 'fld dword ptr [edx + 0x738]',
            0x4C728F: 'fcomp qword ptr [0x107ddb8]',
            0x4C729A: 'jp 0x4c733f',
            0x4C72A9: 'cmp dword ptr [ecx + 0x4f8], 2',
            0x4C72C2: 'fmul qword ptr [0x107e9a8]',
            0x4C72C8: 'fadd qword ptr [0x111e350]',
            0x4C72CE: 'fstp dword ptr [ebp - 4]',
            0x4C7315: 'call 0x53a560',
            0x4C731A: 'fstp dword ptr [ebp - 8]',
            0x4C7323: 'fcompp',
            0x4C732A: 'jp 0x4c733f',
            0x4C732F: 'call 0x511a80',
            0x4C7339: 'fstp dword ptr [ecx + 0x738]',
            0x511AAB: 'mov dword ptr [eax + 0x5dc], 0x12',
            0x511AB5: 'mov dword ptr [ebp - 0x10], 1',
            0x511ABF: 'cmp dword ptr [ecx + 0x6d4], 0',
            0x511AC6: 'je 0x511e31',
            0x511AF6: 'call 0x534cf0',
            0x511B12: 'cmp dword ptr [eax + 0x518], 0',
            0x511B19: 'je 0x511b80',
            0x511B64: 'call 0x5de030',
            0x511B80: 'cmp dword ptr [0x11b6aa8], 0',
            0x511B87: 'je 0x511bf8',
            0x511BF0: 'call 0x53ba50',
            0x511BFB: 'add edx, 0x598',
            0x511C04: 'mov dword ptr [edx], eax',
            0x511C1B: 'movzx eax, byte ptr [edx + 0x544]',
            0x511C33: 'movzx eax, byte ptr [edx + 0x53a]',
            0x511C3A: 'cmp eax, 1',
            0x511C3D: 'jne 0x511c4e',
            0x511C42: 'mov dword ptr [ecx + 0x5dc], 0x10',
            0x511C7E: 'call 0x511eb0',
            0x511C95: 'call 0x4cbf20',
            0x511C9F: 'je 0x511cb3',
            0x511CA1: 'push 1',
            0x511CA7: 'push 1',
            0x511CAC: 'call 0x512960',
            0x511CB3: 'push 1',
            0x511CB9: 'push 0',
            0x511CBE: 'call 0x512960',
            0x511CC3: 'mov al, 1',
            0x511E3A: 'movzx edx, byte ptr [ecx + 0x2aa]',
            0x511E43: 'je 0x511e62',
            0x511E52: 'push 0',
            0x511E58: 'push 0',
            0x511E5D: 'call 0x512960',
            0x511E62: 'xor al, al',
            0x511EBA: 'fsub qword ptr [0x107f448]',
            0x511EC0: 'fmul qword ptr [0x107f440]',
            0x511EC6: 'fadd dword ptr [ebp + 0x10]',
        },
    )
    reals(
        c, {0x4C728F: single(0.2), 0x4C72C2: single(0.027), 0x4C72C8: 2, 0x511EBA: 199, 0x511EC0: single(1.13)}
    )
    witnesses(
        c,
        {
            843316: 'v24 + 4',
            843319: '140',
            843323: '232',
            843324: '148',
            818727: '1808',
            818736: '356',
            225414: '1748',
            225417: '1500',
            225431: '1748',
            200023: '16',
            200025: '1444',
            195240: '1848',
            195253: '511A80',
            226460: '18;',
            226464: '682',
            226467: '0, v18, 0',
            226477: '1304',
            226498: '1432',
            226501: '1348',
            226509: '511EB0',
            226535: '0, v18, 1',
            226555: '1, v18, 1',
        },
    )


def report(c, lobs, clips, tracks, record, check):
    verify(c)
    for *locks, v in product((0, 1), repeat=7):
        before = Host(*locks, key=1, nodes=((1, 1), (2, 0)), flag=1)
        h = reset(before)
        r = accept(h, 2, v, k=1)
        require(r.value == int(v and not (h.h116 or h.h108)), '1018 clears four of six stops')
        record(
            'alley-reset',
            *locks,
            v,
            csv(h[:6]),
            h.node(1),
            h.node(2),
            h.h148,
            r.cause,
            r.value,
            r.after.h140,
            r.after.node(2),
        )
    for v, tipped, x, y, raw, odd in product(
        (0, 1), (0, 1), (0, 1), (0, 1), (0, 11478, 11479, 21288, 21289, 32767), (0, 1)
    ):
        used, a = second(v, raw, x, y, odd=odd, tipped=tipped)
        branch(c, v, tipped, x, a)
        option = choose(a.dunk, 1, s11=y, up=True, value=a.value) if a.site else None
        record(
            'alley-upgrade',
            v,
            tipped,
            x,
            y,
            raw,
            odd,
            int(used),
            number(limit(up=True) if used else None),
            a.group,
            a.ret,
            hx(a.site),
            a.dunk,
            a.value,
            option.base if option else None,
            option.no if option else None,
        )
    joined = {}
    rows = []
    for name, s in CASES.items():
        z = joined[name] = play(s, lobs[s.name, 'M', s.short, s.dt], clips, tracks)
        a = z.action
        p = z.trial.offer
        g = z.change
        h = z.reply.after
        now = WAIT if s.lag else g.new
        v = 0 if s.lag else g.value
        used = a is not None and v
        show = s.raw if used else None
        record(
            'alley-board',
            name,
            s.name,
            s.dt,
            s.short,
            s.press,
            p.value,
            z.reply.cause,
            z.reply.value,
            h.h140,
            h.node(2),
            int(not s.lag),
            *now,
            v,
            int(g.set1349 and not s.lag),
            z.tip,
            csv(z.delivery),
            number(single(s.timer)),
            number(radius(50)),
            number(distance(RIM, g.point)),
            int(s.s10),
            show,
            z.reason,
            a.group if a else now[0],
            a.ret if a else None,
            hx(a.site if a else None),
            a.dunk if a else None,
            a.value if a else None,
        )
        solo(name, z, clips, record)
        rows.append(
            row(
                name,
                s.name,
                s.press,
                f'{p.value}→{z.reply.value}',
                f'{now[0]}:{now[1]}',
                v,
                z.tip,
                z.reason,
                display(show),
                a.ret if a else '—',
                hx(a.site) if a and a.site else '—',
                f'{a.dunk}/{a.value}' if a and a.site else '—',
            )
        )
    require(
        joined['等五灌'].tip == 18 and joined['外接'].reason == '距' and joined['提早未取'].reason == '未取',
        'linked examples',
    )
    document(
        'board',
        '第一次 D 沒寫 16；第二次 D 之前誰寫了？',
        [
            [
                '## 先清四道，不是六道',
                '',
                '延續[拋球](alley-lob.md)各例。給同一個本版 Host 先處理 1 的 [1018](passing-relay.md)，才處理 2 的 [1011](board-host.md)。鍵 1、2 均隊 0、節點存在，H+188 初 1，沒有其餘操作。',
                '',
                '1. `A51E37` 清的是 **1** 的節點 +4。清 H+132、136、140、128、124、120、232，再置 H+148=1。`alley-reset` 取 1011 的六道：116、140、136、132、232、108，先改再問。**116、108 沒被這段清**；不能把 1018 當成必勝。',
                '2. 全空、2 提 1，`A51625` 置 H+140，`A5163E` 置 **2** 的節點 +4，H+188=2、65C0=1。回 0 則該節點清。假設[讀入](board-relay.md)時已找到人且 L+840 零，非零先 `A25D38 → A17310`。K1 同樣取 C2+1808，本例仍為正側。',
                '3. **取列**後 `A18A50 → 50F470` 才在這台改 16:1。原組 1:19。非零另抄第二點、置 B+1349；回 0 不置也不抄，兩者都給 +1748、開播。沒有在這裡授球。',
            ],
            [
                '## 第二下到在哪裡',
                '',
                '第一下交 20、已消耗；次步 `-+`（放開再按），同批 **−20、−13、−20、21**。`A19FA7 → 4D723C → 4D1DA0`。給 P+836 零，C+1848 初零（恰二成另給 .2f），球、位置、角色不變。給這一步 U **之前**已取 1011，「提早未取」改晚一步；「有鎖」H+116 仍在；只「早有補」開 S10。',
                '',
                '表為 M，有過渡，dt=1/16（八分 .125）；短值、短補另走短實數。提→回是 1011 第四值。TipIn 是**若只按一次**，不改播的對照步號。末欄是交 `512960` 的灌旗／末參，不是投中。',
                *table(
                    '例', '球路', '按', '提→回', '21 時', '1748', 'TipIn', '檢查', '抽', '返回', '呼點', '兩參'
                ),
                *rows,
                '',
                '* 等五灌：14 交 20，**未寫 16**，所以當步沒有 `48568D → 50F930` 增 +1848。15 已取才讀到 16，**在第 1 推之前**交 21。若沒取，當時還是 1:19，與[搶板篇的預寫](board-chain.md)不同。',
                '* 21 要[這些條件](board-second.md)，包含 +1848 **<.2f**，距框 **<2+.027f×P[+56]**（存 float）。外接 3.8 能當指定目標，也可提 1；此處卻過不了約 3.35。',
                '* `511AAB` 先改組 18，**不代表有新段**。+1748 零且沒 S10，沒有 `512960`；有 S10 交 0／0。非零時問 16:1 的 TipIn，舊解空跳過 `511B64`。給 6AA8 關，方向留 1，`511BFB` 仍寫 +1432，沒有根據替未定三值補點。',
                '* +1348 非零、+1338 非 1，`511EB0` 用 h=180、P+56=50、P+332=0 得約 35.03。以 15 位元樣本計，偶臂 11478 過、11479 止，奇臂 21288 止、21289 過。`4CBF20` 偶比較，過 `511CAC`，不過 `511CBE`，**兩者末參都 1**。`alley-upgrade` 另換奇偶、S10、S11、+1338，以指令跳向互核，覆號先用新抽 0。`511EE0` 內還有兩處 `512960`，限定直接 E8 未見呼入它，不把兩處當按鍵入口。',
            ],
            [
                '## 如果不按第二下',
                '',
                '`alley-solo` 在同樣的 1011 下，改成不再按、播到 16:1 的 TipIn。回 1，`52FDD1` 授給 2、排 1；球更新後才清 +1348、+1349，+1344 仍開。回 0 不授。「早一步」故意在第 13 步按，**沒有再等到第 14 步重測**。另看[按出第二下以後](alley-follow.md)。',
            ],
        ],
        check,
    )
    return joined
