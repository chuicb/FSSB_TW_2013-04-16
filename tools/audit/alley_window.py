"""One receiver's press, event order and window. Keep the ball queue distinct from immediate role/key writes."""

from itertools import product
from typing import NamedTuple

from alley_link import notices, plan, step
from alley_probe import JUMPS, document
from assist_ball import Ball
from board_input import Keys, consume, cycle
from client import instructions, require, row, single, table
from creation_ui import csv, witnesses
from passing_probe import CHAR, slots
from passing_ranges import neighbor
from steal_probe import number
from step_probe import reals

TABLES = {
    'alley-poll': 'clock N condition v85 read clear52 clear2440 write1772 reset',
    'alley-window': 'jump receiver previous dt passIn alley aniEnd end firstClock lastClock before steps',
    'alley-tap': 'jump receiver previous dt tap passIn alley before1872 reaches20 consumed armedNow had1772 entered later1772',
    'alley-steps': 'case step dt edge deliver at52 PassIn Alleyoop before1272 pending key role clock canRead read20 used after52 old1772 begin end1772 armed1677 end1872 end1272 end1344 held',
}
EPS = single(0.3)


class Gate(NamedTuple):
    state: int = 1
    role: int = 1
    same: bool = True
    pending: int = 0
    tip: bool = False
    kind: int = 1
    mask: int = 0
    local: bool = True

    def reachable(self, t):
        return (
            self.state == 1
            and self.role == 1
            and self.same
            and not self.tip
            and self.pending not in (42, 43)
            and not (self.kind == 1 and self.mask & 1)
            and 0 < single(t) < EPS
        )

    def poll(self, t, n, d):
        if not self.reachable(t):
            return None, None, False
        read = bool(self.local and d)
        return int(read), (52 if self.kind == 1 else 2440) if read else None, read and n != 5


GATES = {
    '通常': Gate(),
    '待42': Gate(pending=42),
    '待43': Gate(pending=43),
    '球4': Gate(state=4),
    '球2': Gate(state=2),
    '角色2': Gate(role=2),
    '組外': Gate(same=False),
    '位1338': Gate(tip=True),
    '遮1': Gate(mask=1),
    '遮2': Gate(mask=2),
    '異類': Gate(mask=1, kind=0),
    '非本機': Gate(local=False),
}


class Latch(NamedTuple):
    running: bool = False
    clock: float = 0.0
    ready: bool = False

    def enter(self):
        # PassIn sets a byte, NOT a zero on this clock.
        return self._replace(running=True)

    def event(self):
        return self.ready, self._replace(ready=False)

    def update(self, dt, accept=False):
        if accept:
            return Latch(False, 0, True)
        return self._replace(clock=single(self.clock + single(dt))) if self.running else self


class Tap(NamedTuple):
    clock: float
    read: int | None
    used: bool
    armed: bool
    flag: bool
    begin: bool
    later: bool


def tap(first, alley, dt, k):
    """Step k only. Through the poll on the second notice if no shot; no post-dispatch model here."""
    require(0 < first <= alley and first <= k <= alley and dt > 0, 'tap bounds')
    x = Latch()
    armed = used = False
    for i in range(first, alley + 1):
        if i == first:
            x = x.enter()
        if i == alley:
            flag = x.ready
            begin, x = x.event()
            if begin:
                break
        read, cleared, arm = Gate(state=4 if i == first else 1).poll(x.clock, 1, k == i)
        if i == k:
            t, observed, used, armed = x.clock, read, bool(cleared), arm
        x = x.update(dt, arm)
    return Tap(t, observed, used, armed, flag, begin, x.ready)


class Tick(NamedTuple):
    i: int
    edge: str
    deliver: tuple
    high: int
    pass_in: bool
    alley: bool
    before: Ball
    role: int
    clock: float
    read: int | None
    used: bool
    left: int
    ready: bool
    begin: bool
    latch: Latch
    after: Ball


def sequence(p, n, dt, edges, *, blocked=0):
    """K=2, phase 1, local control, no other writers; stop at the second notice."""
    require(n in (1, 5) and p.out < p.first <= p.alley and dt > 0, 'separated pass notices')
    keys = Keys()
    b = Ball()
    role = 2
    x = Latch()
    for i in range(p.out, p.alley + 1):
        edge = edges.get(i, '')
        batch = cycle(keys, dt, edge)
        keys = batch.keys
        if i == p.out:
            b = b.queue(4)
        if i == p.first:
            b = b.catch(2, n)
            if n == 1:
                role = 1
            x = x.enter()
        ready = x.ready
        begin = False
        if i == p.alley:
            begin, x = x.event()
        clock = x.clock
        gate = Gate(b.keys.state, role, not begin, mask=blocked)
        read, clear, arm = gate.poll(clock, n, keys.first)
        if clear:
            keys = consume(keys)
        x = x.update(dt, arm)
        after = b.advance(dt)
        yield Tick(
            i,
            edge,
            batch.deliver,
            batch.keys.first,
            i == p.first,
            i == p.alley,
            b,
            role,
            clock,
            read,
            bool(clear),
            keys.first,
            ready,
            begin,
            x,
            after,
        )
        b = after


def cases():
    # m, N, dt, prior slot, press relative to PassIn, held steps, mask
    return {
        '接即放': (59, 1, 1 / 16, 1, 0, 1, 0),
        '接按住': (59, 1, 1 / 16, 1, 0, 2, 0),
        '末一步': (59, 1, 1 / 16, 1, 4, 1, 0),
        '同一步': (59, 1, 1 / 16, 1, 5, 1, 0),
        '正面': (59, 5, 1 / 16, 1, 1, 1, 0),
        '遮罩': (59, 1, 1 / 16, 1, 1, 1, 1),
        '長二': (63, 1, 1 / 16, 1, 4, 1, 0),
        '三分': (92, 1, 1 / 16, 1, 2, 1, 0),
        '三分晚': (92, 1, 1 / 16, 1, 3, 1, 0),
        '三分失': (92, 5, 1 / 16, 1, 2, 1, 0),
        '鉤射': (62, 1, 1 / 16, 1, 1, 1, 0),
        '無過渡': (59, 1, 1 / 8, 0, 2, 1, 0),
        '有過渡': (59, 1, 1 / 8, 1, 2, 1, 0),
        '大步': (59, 1, 0.25, 1, 0, 2, 0),
    }


def examples(clips):
    for tag, (m, n, dt, prev, down, held, mask) in cases().items():
        _, p = plan(clips, m, dt, previous=prev)
        start = p.first + down
        ticks = list(sequence(p, n, dt, {start: '+', start + held: '-'}, blocked=mask))
        yield tag, m, n, dt, p, ticks


def verify(c):
    slots(c, CHAR, {25: 0x52EF50, 85: 0x4D4460, 125: 0x518D60})
    for target, source in [(0x4B7360, 0x4BEC88), (0x4B5B90, 0x5303B5), (0x51AFC0, 0x52F5F4)]:
        require(list(c.xrefs({target})[target]) == [source], 'notice consumers')
    instructions(
        c,
        {
            0x485273: 'call 0xb40ec0',
            0x485280: 'call 0xb41540',
            0x485335: 'cmp dword ptr [eax + 0x80], 1',
            0x4853F0: 'cmp dword ptr [ebp - 0xc8], 2',
            0x48541B: 'call 0x4ccee0',
            0x4854AD: 'call 0x4ccee0',
            0x4859D5: 'call 0x516390',
            0x4859E7: 'call 0x51a3e0',
            0x4CCEF2: 'cmp dword ptr [ecx + 0x4f8], 1',
            0x4CCEF9: 'jne 0x4cd03d',
            0x4CCF11: 'cmp dword ptr [ebp - 8], 4',
            0x4CCF24: 'movzx ecx, byte ptr [eax + 0x53a]',
            0x4CCF2D: 'jne 0x4cd02a',
            0x4CCF36: 'mov eax, dword ptr [edx + 0x5a4]',
            0x4CCF3F: 'cmp dword ptr [ebp - 0xc], 1',
            0x4CCF43: 'je 0x4ccf5a',
            0x4CCF5D: 'cmp dword ptr [ecx + 0x5f4], 0x2a',
            0x4CCF69: 'cmp dword ptr [edx + 0x5f4], 0x2b',
            0x4CCF75: 'call 0x4bebc0',
            0x4CD3BA: 'cmp dword ptr [eax + 0x5a4], 1',
            0x4CD3C6: 'cmp dword ptr [ecx + 0x5dc], 1',
            0x4CD3D2: 'cmp dword ptr [edx + 0x5dc], 2',
            0x4CD3D9: 'jne 0x4cd3f6',
            0x4CD3F1: 'call 0x4bebc0',
            0x4BEBD6: 'cmp dword ptr [eax + 0x568], 1',
            0x4BEBE5: 'mov edx, dword ptr [ecx + 0x578]',
            0x4BEBEB: 'and edx, 1',
            0x4BEBEE: 'je 0x4bebf5',
            0x4BEBF0: 'jmp 0x4c526e',
            0x4BEBFB: 'cmp dword ptr [eax + 0x5dc], 7',
            0x4BEC15: 'cmp edx, 0x12',
            0x4BEC27: 'cmp ecx, 0x13',
            0x4BEC39: 'cmp eax, 0x14',
            0x4BEC4B: 'cmp edx, 0x2a',
            0x4BEC56: 'fld dword ptr [eax + 0x750]',
            0x4BEC5C: 'fcomp qword ptr [0x111e340]',
            0x4BEC64: 'test ah, 0x41',
            0x4BEC67: 'jne 0x4bec8d',
            0x4BEC6F: 'fld dword ptr [ecx + 0x750]',
            0x4BEC75: 'fcomp qword ptr [0x107e420]',
            0x4BEC7D: 'test ah, 5',
            0x4BEC80: 'jp 0x4bec8d',
            0x4BEC88: 'call 0x4b7360',
            0x4BEC8D: 'jmp 0x4c526e',
            0x4B7367: 'push 0x14',
            0x4B7371: 'mov eax, dword ptr [edx + 0x154]',
            0x4B7377: 'call eax',
            0x4B737E: 'je 0x4b73b8',
            0x4B7380: 'push 0x14',
            0x4B7385: 'call 0x541b60',
            0x4B738D: 'cmp dword ptr [edx + 0x690], 5',
            0x4B7394: 'je 0x4b73b8',
            0x4B7399: 'mov dword ptr [eax + 0x6ec], 1',
            0x4B73A6: 'mov byte ptr [ecx + 0x68d], 0',
            0x4B73B0: 'fldz',
            0x4B73B2: 'fstp dword ptr [edx + 0x750]',
            0x4D4494: 'call 0x581170',
            0x4D44CC: 'mov edx, dword ptr [eax + 0x18]',
            0x4D44CF: 'call edx',
            0x541B6C: 'cmp dword ptr [eax + 0x568], 1',
            0x541BE5: 'call edx',
            0x541BFD: 'mov byte ptr [eax + 0x974], 0',
            0x52FE1E: 'mov byte ptr [ecx + 0x540], 1',
            0x52FE2D: 'fstp dword ptr [edx + 0x688]',
            0x52FE39: 'mov byte ptr [eax + 0x68d], 1',
            0x52FE70: 'mov eax, dword ptr [edx + 0x1f4]',
            0x52FE76: 'call eax',
            0x5198BC: 'call 0x4d6650',
            0x4D6A2F: 'call 0x480650',
            0x518D94: 'cmp dword ptr [eax + 0x690], 5',
            0x518DE1: 'cmp dword ptr [eax + 0x690], 5',
            0x518EB4: 'fldz',
            0x518EB9: 'fld dword ptr [0x107a640]',
            0x518FE6: 'fld dword ptr [0x107f4ac]',
            0x5197D1: 'call 0x480650',
            0x52FF04: 'push 4',
            0x52FF12: 'call 0x480650',
            0x52FF1D: 'mov dword ptr [edx + 0x5a4], 2',
            0x51ABA4: 'movzx eax, byte ptr [edx + 0x68d]',
            0x51ABAD: 'je 0x51abca',
            0x51ABB5: 'fld dword ptr [ecx + 0x750]',
            0x51ABBB: 'fadd dword ptr [ebp + 8]',
            0x51ABC4: 'fstp dword ptr [edx + 0x750]',
            0x5303B5: 'call 0x4b5b90',
            0x4B5BA5: 'cmp dword ptr [eax + 0x6ec], 0',
            0x4B5BAC: 'je 0x4b71ce',
            0x4B5BB8: 'mov dword ptr [ecx + 0x6ec], 0',
            0x4B5BC2: 'mov dword ptr [ebp - 8], 0xb',
            0x4B5BD3: 'mov dword ptr [edx + 0x5c8], 0x28',
            0x52F5F4: 'call 0x51afc0',
            0x51AFD6: 'mov byte ptr [ecx + 0x68d], 0',
            0x51AFE2: 'fstp dword ptr [edx + 0x750]',
            0x516847: 'mov dword ptr [ecx + 0x6ec], 0',
            0x4E6ED7: 'mov dword ptr [eax + 0x6ec], 0',
        },
    )
    reals(c, {0x4BEC5C: 0, 0x4BEC75: EPS, 0x518EB9: 5, 0x518FE6: 2.512})
    witnesses(
        c,
        {
            165758: '4CCEE0',
            165769: '4CCEE0',
            165907: '51A3E0',
            197786: '4BEBC0',
            191925: '1872',
            188283: '340',
            188286: '541B60',
            188287: '420',
            188289: '443',
            188291: '468',
            230510: '1872',
            239998: '1677',
            240107: 'Alleyoop',
            240110: '4B5B90',
            186706: '1772',
            186711: '1480',
            230710: '1872',
            209061: '443',
        },
    )


def report(c, clips, record, check):
    verify(c)
    for t, n, (name, gate) in product(
        [-1, 0, 1 / 16, neighbor(0.3, -1), EPS, neighbor(0.3, 1)], (1, 5), GATES.items()
    ):
        read, clear, arm = gate.poll(t, n, True)
        record(
            'alley-poll',
            format(t, '.9g'),
            n,
            name,
            int(read is not None),
            read,
            int(clear == 52),
            int(clear == 2440),
            int(arm),
            int(arm),
        )
    lines = []
    for (g, j, tag), clip in clips.items():
        if g != 7:
            continue
        require(j in JUMPS, 'jump subset')
        for prev, dt in product((0, 1), (1 / 30, 1 / 16, 0.1, 1 / 8, 0.25)):
            ticks = notices(clip, dt, prev)
            a, b, e = (step(ticks, k) for k in ('PassIn', 'Alleyoop', 'AniEnd'))
            require(a < b <= e <= len(ticks), 'event order')
            ok = []
            for k in range(a, b + 1):
                v = tap(a, b, dt, k)
                record(
                    'alley-tap',
                    j,
                    tag,
                    prev,
                    number(dt),
                    k,
                    a,
                    b,
                    number(v.clock),
                    int(v.read is not None),
                    *map(int, v[2:]),
                )
                if v.begin:
                    ok.append(k)
            record(
                'alley-window',
                j,
                tag,
                prev,
                number(dt),
                a,
                b,
                e,
                len(ticks),
                number(single(dt)),
                number(v.clock),
                len(ok),
                csv(ok),
            )
            if j in (19, 42) and tag == 'M':
                lines.append(row(j, prev, number(dt), a, b, number(v.clock), csv(ok) or '無', int(v.armed)))
    samples = {}
    short = []
    for name, m, n, dt, p, ticks in examples(clips):
        for x in ticks:
            k = x.before.keys
            record(
                'alley-steps',
                name,
                x.i,
                dt,
                x.edge,
                csv(x.deliver),
                x.high,
                int(x.pass_in),
                int(x.alley),
                k.state,
                csv(k.pending),
                k.key,
                x.role,
                number(x.clock),
                int(x.read is not None),
                x.read,
                int(x.used),
                x.left,
                int(x.ready),
                int(x.begin),
                int(x.latch.ready),
                int(x.latch.running),
                number(x.latch.clock),
                x.after.keys.state,
                int(x.after.flag),
                x.after.held,
            )
        short.append(
            row(
                name,
                m,
                n,
                dt,
                p.first,
                csv(x.i for x in ticks if x.high) or '—',
                csv(x.i for x in ticks if x.used) or '—',
                p.alley,
                int(x.begin),
                int(x.latch.ready),
            )
        )
        samples[name] = p, ticks
    require(
        {name for name, (_, xs) in samples.items() if xs[-1].begin}
        == {'接按住', '末一步', '長二', '三分', '鉤射', '無過渡'},
        'joined acceptance',
    )
    document(
        'window',
        '按到、清掉、趕上：三個不同的問題',
        [
            [
                '## 同一輪不是先讀 D',
                '',
                '取[邏輯角色](passing-notices.md) +1540 非零、階段 1、Game 通常輸入，UI+324、P+836、B+1338 皆零。`485273` 推當前段並收通知，K=2 在 `48541B`，其他 K 在 `4854AD` 到 `4CCEE0`，更後面 `4859E7 → 51A3E0` 才加鐘。球在全員之後更新。',
                '',
                '1. `9:m PassOut` 排 4、傳者角色改 2。`7:j PassIn` 先置 B+1344，清 C+1672、立 +1677，**未清 +1872**。給初鐘零。v125 的 N=1 到 `5198BC → 4D6650`，改接者角色 1 和球員鍵、排 1。通知當輪走到輪詢前，**球還是 4**。角色 1 走 `4CD3BA` 只收組 1/2，仍在 7 不過。',
                '2. N=5 則走[掉球式](passing-loose.md)，位置取接者、Y 改 2.512，找得到傳者取兩人三軸差規一再把 Y 清零乘 5，排 2，不經該授球。角色 2、組 7 不能靠此處的[搶板門](board-gate.md)補成 1。給 B+1348 和 6A24 零，`480730` 又清 B+1344。',
                '3. 球 1、角色 1、+1524 非 42/43，`4CCF75 → 4BEBC0`。+1384=1 且 +1400 & 1 阻擋。組 7:18/19/20/42 都提早返回；只有 **0 < +1872 < .3f** 才在 `4BEC88` 轉 `4B7360`。v85(20) 過 `581170` 讀 U+52；有值先 `541B60(20)`（類 1 清 U+52，否則 C+2440），**再**看 N≠5，才置 +1772 並清 +1677、+1872。`alley-poll` 另給 N=5 也已能問鍵的反例。',
                '4. `Alleyoop → 5303B5 → 4B5B90`，`4B5BA5` 先看**這時**的 +1772。非零先清它、+1480=40，才[選終結](alley-finish.md)。沒趕上還可能稍後設旗，但這一段只有一次該事件。`51AFC0` 的[片尾](passing-finish.md)會清 +1677、+1872；**不是在此保證清 +1772**。下次 `516847` 有另一個清點。',
            ],
            [
                '## 從首次推 7 起算，按下只留一個讀點',
                '',
                '按下時才給 20，下輪輪詢前已放開。M，過渡沿[播放表](alley-link.md)，入輪後球更新。最後一欄另問：若一直沒按，到 `Alleyoop` **當輪才**按，能在通知後置旗嗎？clock 是這一輪輪詢前的 float。',
                *table('7 號', '有過渡', 'dt', '入', 'Alleyoop', 'clock', '趕上的按下輪', '晚置'),
                *lines,
                '',
                '檔內 `AniEnd` 僅當標記，`end` 用合成 `AnimEnd`。即使按 1/30 推，18 幀的鍵也可能在第 19 步才過。7:18 只作[反例](alley-launch.md)。',
            ],
            [
                '## 改回兩邊首次檢查為步 1',
                '',
                '沿[排程](alley-link.md)兩人 M，D=4.5，W=0，直接值。接者本機、+1384=1，B 初鍵/前鍵 1/3，無其他改寫。逐步跑[D 的按下與放開](board-input.md)。有值是讀前，即使不能問也列；清是 `541B60`。至第二個通知為止，進入出手便不再算組 7 的輪詢。',
                *table('例', 'm', 'N', 'dt', '入', '有值', '清', 'Alleyoop', '進', '末旗'),
                *short,
                '',
                '「接即放」與「接按住」都第 13 步按，前者第 14 步按鍵批已放，後者讀到第 13 步**留下的 20**。1/8 的有、無過渡例，兩者都按入後第 2 步；只有一個 `Alleyoop` 還沒到。正面與三分失是 N=5，不把掉球說成接者沒按 D。`alley-steps` 不外推別的輸入、碰撞或球路。',
            ],
        ],
        check,
    )
    return samples
