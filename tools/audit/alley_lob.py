"""K=1: 24:PassOut yields an ordinary loose-ball integration, not a delayed 7:PassIn."""

from itertools import product
from typing import NamedTuple

from alley_link import notices, step
from alley_probe import document
from assist_board import Seed
from board_follow import real
from board_gate import entrance, poll
from board_predict import Actor, Attempt, Read, attempt
from board_style import Proposal, propose
from client import instructions, require, row, table
from creation_ui import csv, witnesses
from jumper_origin import UNIT, turn, world
from origins import checked_sample
from passing_probe import CHAR, hx, indexed, slots
from passing_special import advance, special, velocity
from passing_timing import LISTS
from pick_ground import samples
from pick_probe import BALL
from steal_probe import distance, flat, number
from step_probe import reals
from step_spatial import diff, fmt, plus, scale, unit, vec

TABLES = {
    'alley-lob': 'case list short dt sender target R d no clip aim C28 ballKey localBALL readBALL C1612 u C1624 start speed out end eligible',
    'alley-flight': 'case list short dt endB tryStep total B1212 velocity contacts gap y angle dOK yOK angleOK sent C1612',
    'alley-retest': 'case tryStep actor role B1348 flag698C callVA ret wrote16 direction enter no old1340clear angle upper gap cap y high nearer send',
}
RIM = vec((8.3, 2.9, 0))
DT = 1 / 16
EXAMPLES = {
    '等五': (2, 7),
    '多四分一': (1.75, 7),
    '短拋': (5, 7),
    '外接': (0.5, 4.5),
}
WAIT = 1, 19


class Toss(NamedTuple):
    aim: tuple
    yaw: int
    sampled: tuple
    start: tuple
    gap: float
    velocity: tuple

    def pair(self, short):
        return tuple(tuple(real(x, short) for x in a) for a in (self.start, self.velocity))


def toss(sender, target, key, prior=UNIT, goal=RIM):
    """At 548A6D. Old C scale for BALL. Both normalizations between 53A510 and 548CA8 matter."""
    relative = flat(diff(goal, target))
    aim = plus(target, scale(unit(relative), advance(distance(target, goal))))
    yaw = turn(sender, aim)[1]
    xyz = world(sender, yaw, prior, key)
    start = xyz[0], 1.0, xyz[2]
    u = distance(start, aim)
    speed, y = velocity(u)
    v = scale(unit(unit(flat(diff(aim, start)))), speed)
    return Toss(aim, yaw, xyz, start, u, (v[0], y, v[2]))


class Try(NamedTuple):
    player: Actor
    ball: Read
    first: Attempt
    offer: Proposal

    @property
    def tests(self):
        t = self.offer.test
        return t.gap < t.cap, self.ball.point[1] > 2, t.angle < t.upper


def trial(player, ball, owner, *, enabled=0, goal=RIM):
    """No prior solution. For a single local player entering from 1:19, not simultaneous key presses."""
    entry = poll(entrance(ball.state, player.role, WAIT, protected=ball.f1347, tipped=ball.f1338), WAIT)
    require(entry.target == 0x50E260 and entry.clear == 0x4C721F, 'D read and consumed')
    first = attempt(player, ball, goal, None, None)
    require(
        (first.ret, first.site, first.direction, first.flag, first.wrote16) == (0, 0x50E505, 1, 0, False),
        'early return',
    )
    offer = propose(player, ball, goal, first.direction, first.flag, owner=owner, enabled=enabled)
    return Try(player, ball, first, offer)


class Lob(NamedTuple):
    sender: tuple
    target: tuple
    out: int
    end: int
    path: Toss
    trials: dict

    @property
    def eligible(self):
        return tuple(i for i, p in self.trials.items() if p.offer.value)


def build(clips, tracks, name, tag, short, dt, record):
    a, b = EXAMPLES[name]
    sender, target = (a, 0, 0), (b, 0, 0)
    r, d = distance(target, RIM), distance(sender, target)
    route, n = special(50, 50, distance(sender, RIM), r, d)
    require(route == '51FF70', 'two radii')
    clip = clips[24, n, tag]
    key = checked_sample(clip, tracks['PassOut'][clip.source, clip.index], 'PassOut').ball
    path = toss(sender, target, key.xyz)
    ticks = notices(clip, dt)
    out = step(ticks, 'PassOut')
    p, v = path.pair(short)
    b0 = Seed(up=True).initial(dt)
    require((b0.keys.state, b0.keys.backup, b0.flag, b0.lob, b0.held) == (2, 1, True, True, 0), 'one queued 2')
    trials = {}
    for i, f in enumerate(samples(p, v, [dt] * int(2 / dt), k=1), out + 1):
        ball = Read(f.result.point, f.clock, b0.keys.state, b0.keys.backup, f1348=int(b0.lob))
        tr = trials[i] = trial(Actor(target, forward=(1, 0, 0)), ball, sender)
        offer = tr.offer
        require(
            f.total == (i - out) * dt and offer.value == all(tr.tests), 'prior B tick and fresh measurement'
        )
        record(
            'alley-flight',
            name,
            tag,
            short,
            dt,
            i - 1,
            i,
            f.total,
            fmt(ball.point),
            fmt(f.result.velocity),
            len(f.result.crossings),
            number(offer.test.gap),
            number(ball.point[1]),
            number(offer.test.angle),
            *map(int, tr.tests),
            offer.value,
            fmt(offer.target) if offer.target else '',
        )
    z = Lob(sender, target, out, len(ticks), path, trials)
    record(
        'alley-lob',
        name,
        tag,
        short,
        dt,
        fmt(sender),
        fmt(target),
        number(r),
        number(d),
        n,
        clip.key,
        fmt(path.aim),
        path.yaw,
        key.offset,
        fmt(key.xyz),
        fmt(path.sampled),
        fmt(path.start),
        number(path.gap),
        fmt(path.velocity),
        fmt(p),
        fmt(v),
        z.out,
        z.end,
        csv(z.eligible),
    )
    return z


def variants(name, z, record):
    """Three other geometries and a counterfactual removal of +1348. Do not play these together."""
    out = []
    for i, point, role, (up, en) in product(
        z.trials, (z.target, (6.25, 0, 0)), (2, 3), ((1, 0), (0, 0), (0, 1))
    ):
        p = trial(Actor(point, role=role), z.trials[i].ball._replace(f1348=up), z.sender, enabled=en)
        q = p.offer.test
        record(
            'alley-retest',
            name,
            i,
            fmt(point),
            role,
            up,
            en,
            hx(p.first.site),
            p.first.ret,
            int(p.first.wrote16),
            p.first.direction,
            p.first.flag,
            p.offer.no,
            int(q is not None),
            number(q.angle if q else None),
            q.upper if q else None,
            number(q.gap if q else None),
            number(q.cap if q else None),
            number(p.ball.point[1]),
            number(q.height if q else None),
            int(q.own < q.other) if q and q.height is not None else None,
            p.offer.value,
        )
        if name == '等五' and i in (13, 14, 24, 25, 26) and point == z.target and role == 2 and up:
            out.append(
                row(
                    i,
                    number(p.ball.clock),
                    fmt(p.ball.point),
                    number(q.gap),
                    number(q.angle),
                    p.first.ret,
                    p.first.flag,
                    p.offer.value,
                )
            )
    return out


def verify(c):
    slots(c, CHAR, {25: 0x52EF50, 35: 0x47C800, 40: 0x47CCC0, 62: 0x484EC0, 78: 0x534ED0})
    slots(c, BALL, {23: 0x480B30, 35: 0x47C800, 48: 0x47CA70, 55: 0x47CC10, 56: 0x47CC40})
    require(indexed(c, 0x539E94, 23, 0x539EDC) == 0x5360D7, '24 case')
    require([indexed(c, 0x539F50, i - 1, 0x539F58) for i in (7, 8)] == [0x536111] * 2, 'two 24 arms')
    instructions(
        c,
        {
            0x4479F3: 'fld dword ptr [0x1079e6c]',
            0x4479FC: 'fld dword ptr [0x1079e70]',
            0x447A05: 'fldz',
            0x447A0D: 'add eax, 0x54',
            0x447C33: 'add edx, 0x54',
            0x447C39: 'add eax, 0xa0',
            0x548A65: 'call 0x53a560',
            0x548A94: 'call 0x487d60',
            0x548AF5: 'call 0x487cb0',
            0x548B50: 'mov edx, dword ptr [eax + 0xa0]',
            0x548B56: 'call edx',
            0x548B72: 'mov eax, dword ptr [edx + 0x80]',
            0x548B78: 'call eax',
            0x548BEF: 'call 0x534dc0',
            0x548BFF: 'fld1',
            0x548C01: 'fstp dword ptr [ebp - 0x94]',
            0x548C0D: 'add eax, 0x64c',
            0x548C73: 'call 0x53a510',
            0x53A524: 'call 0x477f30',
            0x53A529: 'fldz',
            0x53A531: 'call 0x487d10',
            0x53A53E: 'call 0x487d60',
            0x548C9D: 'fstp dword ptr [ebp - 0x54]',
            0x548CA3: 'call 0x487d60',
            0x548D01: 'fmul dword ptr [ebp - 0x58]',
            0x548D19: 'fmul dword ptr [ebp - 0x50]',
            0x548D64: 'fstp dword ptr [ebp - 0x54]',
            0x548D6D: 'add ecx, 0x658',
            0x548D76: 'mov dword ptr [ecx], edx',
            0x548D7B: 'mov dword ptr [ecx + 4], eax',
            0x548D81: 'mov dword ptr [ecx + 8], edx',
            0x548E09: 'call 0x51ff70',
            0xA18D06: 'mov edx, dword ptr [eax]',
            0xA18CE8: 'mov ecx, dword ptr [edx]',
            0xA18D52: 'call 0x51ff70',
            0x51FF88: 'add edx, 0x64c',
            0x51FFA2: 'add ecx, 0x658',
            0x52006F: 'call 0x49e9d0',
            0x49EAB3: 'call eax',
            0x536103: 'movzx eax, byte ptr [edx + 0x539f58]',
            0x53610A: 'jmp dword ptr [eax*4 + 0x539f50]',
            0x536175: 'fld dword ptr [0x1079ee4]',
            0x53617F: 'fld1',
            0x5361AD: 'call edx',
            0x52FEDB: 'call 0x520110',
            0x520122: 'call 0x480650',
            0x52012A: 'add ecx, 0x64c',
            0x520159: 'mov eax, dword ptr [edx + 0xe0]',
            0x52015F: 'call eax',
            0x520164: 'add ecx, 0x658',
            0x520193: 'mov eax, dword ptr [edx + 0xdc]',
            0x520199: 'call eax',
            0x47CC4A: 'add eax, 0x430',
            0x47CC1A: 'add eax, 0x478',
            0x52019E: 'mov dword ptr [ecx + 0x5a4], 2',
            0x5201B1: 'mov byte ptr [eax + 0x544], 1',
            0x5201C1: 'mov byte ptr [edx + 0x546], 1',
            0x5201C8: 'push 0',
            0x5201CA: 'push 0x14',
            0x5201CC: 'push 6',
            0x5201D1: 'call 0x49b2a0',
            0x4807D8: 'mov byte ptr [ecx + 0x540], 1',
            0x4807FD: 'mov dword ptr [edx + 0x4f8], 2',
            0x480BDF: 'call 0x480730',
            0x480D07: 'cmp dword ptr [eax + 0x4f8], 2',
            0x480D29: 'fstp dword ptr [edx + 0x500]',
            0x480DC5: 'call 0x5ce950',
            0x480DCE: 'call 0x481070',
            0x480DF7: 'mov eax, dword ptr [edx + 0xc0]',
            0x480DFD: 'call eax',
            0x47C80A: 'add eax, 0x4bc',
            0x4853E4: 'mov edx, dword ptr [ecx + 0x1298]',
            0x4853F0: 'cmp dword ptr [ebp - 0xc8], 2',
            0x4853F7: 'jne 0x4854a0',
            0x4854AD: 'call 0x4ccee0',
            0x4CD12D: 'cmp dword ptr [ecx + 0x4f8], 2',
            0x4CD146: 'cmp dword ptr [ebp - 0x18], 2',
            0x4CD14A: 'je 0x4cd15b',
            0x4CD204: 'je 0x4cd21e',
            0x4CD230: 'movzx ecx, byte ptr [eax + 0x543]',
            0x4CD239: 'je 0x4cd259',
            0x4CD25C: 'call 0x4c71d0',
            0x4C71DA: 'movzx ecx, byte ptr [eax + 0x68e]',
            0x4C71E5: 'push 0x14',
            0x4C71F5: 'call edx',
            0x4C721F: 'call 0x541b60',
            0x4C7227: 'call 0x50e260',
            0x50E473: 'mov byte ptr [ebp - 0x29], 0',
            0x50E483: 'cmp dword ptr [eax + 0x518], 0',
            0x50E48A: 'je 0x50e4cb',
            0x50E4D7: 'movzx eax, byte ptr [edx + 0x543]',
            0x50E4E0: 'jne 0x50e511',
            0x50E4E2: 'movzx ecx, byte ptr [ebp - 0x29]',
            0x50E4E8: 'je 0x50e4fb',
            0x50E4FB: 'push 0',
            0x50E4FD: 'push 1',
            0x50E505: 'call 0x50ed70',
            0x50E50A: 'xor al, al',
            0x50E50C: 'jmp 0x50ec9f',
            0x50E545: 'mov dword ptr [ecx + 0x5dc], 0x10',
            0x50EE70: 'movzx edx, byte ptr [ecx + 0x544]',
            0x50EE79: 'je 0x50f2b0',
            0x50EE8B: 'mov byte ptr [ecx + 0x53c], 0',
            0x50EEB8: 'call eax',
            0x50EF1B: 'call 0x53a560',
            0x50EF20: 'fstp dword ptr [ebp - 0xc]',
            0x50EF23: 'fld dword ptr [0x107e6f0]',
            0x50EF2C: 'fld dword ptr [0x107e90c]',
            0x50EF48: 'movzx edx, byte ptr [ecx + 0x544]',
            0x50EF57: 'fld dword ptr [0x107e6c8]',
            0x50EF66: 'cmp dword ptr [eax + 0x5a4], 3',
            0x50EF6D: 'jne 0x50f159',
            0x50F1D2: 'call 0x53df30',
            0x50F1E0: 'je 0x50f2a0',
            0x50F1EC: 'fcompp',
            0x50F1F3: 'jne 0x50f2a0',
            0x50F220: 'call eax',
            0x50F23D: 'fcomp qword ptr [0x111e350]',
            0x50F248: 'jne 0x50f2a0',
            0x50F24E: 'je 0x50f2a0',
            0x50F250: 'mov dword ptr [ebp + 0xc], 1',
            0x50F280: 'call eax',
            0x50F288: 'add ecx, 0x64c',
            0x50F2A9: 'mov dword ptr [ebp + 0xc], 0',
            0x50F396: 'movzx edx, byte ptr [ecx + 0x544]',
            0x50F39F: 'jne 0x50f3d7',
            0x50F3B6: 'mov byte ptr [edx + 0x247], cl',
            0x50F3D1: 'mov byte ptr [edx + 0x248], cl',
            0x50F3DD: 'add eax, 0x64c',
            0x50F421: 'push 0x10',
            0x50F44C: 'mov eax, dword ptr [edx + 0x88]',
            0x50F452: 'call eax',
        },
    )
    reals(
        c,
        {0x4479F3: 8.3, 0x4479FC: 2.9, 0x536175: 0.1, 0x50EF23: 1.8, 0x50EF2C: 45, 0x50EF57: 180, 0x50F23D: 2},
    )
    witnesses(
        c,
        {
            138339: '8.3f',
            138386: '84',
            165769: '4CCEE0',
            251903: '534DC0',
            251905: '1.0',
            251909: '53A510',
            251924: '487D60',
            251940: '1624',
            232747: '1612',
            232752: '1624',
            232758: '6, 20',
            163707: '1348',
            195226: '50E260',
            224909: '1304',
            224913: '1347',
            224915: '1, 0',
            224924: '16;',
            225187: '1348',
            225246: '53DF30',
            225324: '1348',
            225326: '583',
            225328: '584',
            225334: '16,',
        },
    )


def report(c, clips, tracks, record, check):
    verify(c)
    cases = {}
    table1, table2 = [], []
    for name, tag, short, dt in product(EXAMPLES, LISTS, (0, 1), (DT, 2 * DT)):
        z = cases[name, tag, short, dt] = build(clips, tracks, name, tag, short, dt, record)
        require(z.eligible, 'example offers')
        if tag == 'M' and not short and dt == DT:
            a, b = EXAMPLES[name]
            t = z.path
            table1.append(
                row(
                    name,
                    a,
                    b,
                    b - a,
                    8 if b - a <= 5 else 7,
                    number(t.gap),
                    fmt(t.start),
                    fmt(t.velocity),
                    z.out,
                    csv(z.eligible),
                )
            )
            table2 += variants(name, z, record)
    for (name, tag, short, dt), z in cases.items():
        require(z == cases[name, 'M', short, dt], 'same M/F vectors and clocks for 24:7,8')
    require(
        cases['等五', 'M', 0, DT].eligible == tuple(range(14, 26))
        and cases['多四分一', 'M', 0, DT].eligible == (*range(11, 17), *range(19, 25)),
        'two independent D scans',
    )
    document(
        'lob',
        '投向哪裡？把第 24 組的球算到下一次按 D',
        [
            [
                '## 不查 7 的 PassIn',
                '',
                '沿[指定傳球](passing-special.md)兩道距離皆過，**K=1**、F=0、階段 1。1 指定同隊 2，雙方能力 50，X 如表、Y=Z=0，C 舊縮放 1。給 L+356 和正側目標 `(8.3f,2.9f,0)`（`4479F3`、`447C33`），非 K2 的 10.5。下表從 2 那台 **24 首推** 算第 1 步，Game 已取到 [1018](passing-queue.md)；M、浮點欄、過渡 .1f、dt=1/16。',
                '',
                '1. A 從 2 朝 L 推 `R−2R/3.7f`。`548B56` v40 對 **A**，v32 後 `534DC0` 取本號 `PassOut` 的 [BALL](alley-catalog.md)，按[名義旋轉](jumper-origin.md)轉世界，**Y 再改 1**。由這點到 A 量 XZ 長 u，水平差 `53A53E` 規一，`548CA3` 又規一，乘[分段係數](passing-special.md)。',
                '2. 查[欄位](passing-queue.md)：速度在 Q+48、位置在 Q+36，`51FF70` 寫回傳者 +1624、+1612。`536111` 兩號都用倍率 1。`52FEDB → 520110` 排 2，**先** B.v56 寫位置、再 v55 寫速度。`alley-lob` 另算 F、步長 .125、或九欄實數用短值（兩種精度均固定設定）。',
                '3. `480BDF` 當輪球更新就套 2，備份 1，置 +1344；`480D29` 首累 dt。用[掉球公式](pick-ground.md)每步由初值重算，K1 的 X 界 ±9。`480DFD` 抄 B+1212，**下一步**才是角色讀這個 B.v35。',
                *table('例', '1 X', '2 X', 'd', '24 號', 'u', '位置', '速度', '出', '2 送 1 的 D 步'),
                *table1,
                '',
                '上表兩個 5 不一定同側：外接 d=4 選 8，u 卻大於 5。多四分一的空檔在第 17、18 步，球過遠後 X 折返。每列從第一次 B 更新起試兩秒，每次只在該步按，**不是一次連按**。位置固定到按鍵；不計其他拾球、碰撞、改向或搶先寫入。',
            ],
            [
                '## `50E260` 返回 0，仍可交 1',
                '',
                '給 2 本機、1:19、角色 2、+1678 和兩遮罩零，球 2、B+1338/1346/1347/1349 零、+1348 非零、+1304 空、6A6C 開、698C 關。`4853F7` 跳去 `4854AD`，不是 K2 的 `48541B`。`4CD25C → 4C71D0` 問 20，消耗後 `4C7227`。',
                '',
                '* 缺解且 +1347 零，`50E505` 呼 `50ED70(1,0)`，`50E50A` 回 0，**沒到** `50E545` 寫 16。下表「交值」是給 `50ED70` 的初值，「送值」才是它交給 L.v34 的結果。',
                '* 方向 1、P+781 零取號 1。`50EE70` 看 +1348，過則清 +1340，按[現球再判](board-style.md)。L+356 為頂點，角 <180°、水平距 <1.8f、Y>2，角色 2 不查上限。`50F250` 改 1，覆寫 C+1612；失敗改 0、不清舊點。+1348 在 `50F39F` 也跳過 583、584；仍 `50F452 → L.v34`。',
                *table('等五 D 步', '已飛秒', '現球', '距 2', '角', '返回', '交值', '送值'),
                *table2,
                '',
                '`alley-retest` 另給別人在 X=6.25，或給角色 3（B+1284 指 1，位置仍如表），也試拿掉 +1348、改 698C。**這裡沒拿 C+1424 當唯一可提案鍵**。角色 3 另比[上限和距框](board-style.md)，且 +1349 立起後會換入口。下一步看[收到 1011 才播 16](alley-board.md)。',
            ],
        ],
        check,
    )
    return cases
