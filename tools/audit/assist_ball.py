"""B+1320 is a binary64, advanced once per ball pass. Separate queued requests from the direct shot."""

from itertools import product
from math import isfinite, nextafter
from typing import NamedTuple

from assist_probe import display, document
from client import instructions, require, row, single, table
from creation_ui import csv, witnesses
from jumper_route import follow
from passing_events import incoming, swap
from passing_probe import hx
from passing_timing import LISTS
from pick_award import Possession
from steal_clips import candidates
from step_probe import reals

TABLES = {
    'assist-ball': 'fn site Cline Boffset width effect',
    'assist-drain': 'queue gate6A24 air B1348 before1272 before1344 after1272 after1276 after1344 after1348 held',
    'assist-limit': 'fraction dt32 adds held64 less3 testAsFloat heldAsFloat',
    'assist-cut': 'group no list copy selector name clip last frames ShootOut raw clearVA',
}
# PC, line, B offset, effect. Scope is the reviewed handlers, not a global points-to analysis.
ACCESS = (
    (0x4802C1, 163530, 1320, '初置 0'),
    (0x48033E, 163541, 1344, '初置 0'),
    (0x480717, 163681, 1348, '排 1：清'),
    (0x480763, 163702, 1320, '排 2：清'),
    (0x48077D, 163704, 1344, '排 2：先清'),
    (0x4807BA, 163706, 1344, '排 2：6A24 且 air 置 1'),
    (0x4807C7, 163707, 1348, '排 2：讀'),
    (0x4807D8, 163708, 1344, '排 2：+1348 非零置 1'),
    (0x480AD7, 163788, 1320, '排 4：清'),
    (0x480C7F, 163851, 1320, '球 1：加 dt'),
    (0x480C8B, 163851, 1320, '球 1：存'),
    (0x4E4408, 208109, 1344, '到期相等：讀'),
    (0x4E4429, 208109, 1320, '到期相等：比'),
    (0x4E69BD, 208913, 1320, '離手 11/12：比'),
    (0x4E6A01, 208917, 1344, '離手 12:1/2：清'),
    (0x4E6A4C, 208922, 1344, '離手 12:23/24/25：清'),
    (0x5201B1, 232756, 1348, '24 PassOut：置 1'),
    (0x52FE1E, 239990, 1344, 'PassIn：置 1'),
    (0x533895, 241776, 1344, 'StealIn：清'),
)


class Ball(NamedTuple):
    keys: Possession = Possession(1, 3, 1, 2)
    held: float = 0.0  # double, not C+1828
    flag: bool = False  # 1344
    lob: bool = False  # 1348

    def queue(self, request):
        require(request in (1, 2, 3, 4), 'reviewed B handlers')
        return self._replace(keys=self.keys._replace(pending=(*self.keys.pending, request)))

    def give(self, key, phase=1):
        """4D6650: key pair only. The queued 1 is not consumed here."""
        k = self.queue(1).keys
        now, prev = swap(phase, k.key, k.prev, key)
        return self._replace(keys=k._replace(key=now, prev=prev))

    def catch(self, key, n=1, phase=1, gate6858=False):
        b = self._replace(flag=True)
        a = incoming(n, gate6858, phase)
        if a.state == 1:
            return b.give(key, phase)
        return b.queue(2) if a.state == 2 else b

    def shoot(self):
        # Direct 53A35B, not 480650(3). No backup store here.
        return self._replace(keys=self.keys._replace(state=3))

    def advance(self, dt, *, gate=False, air=None):
        """One B.v23. For the 2 handler: stable +1348 and known +8 (None means no solution)."""
        dt = single(dt)
        require(isfinite(dt) and dt > 0 and self.held >= 0 and isfinite(self.held), 'finite B clock')
        k, held, flag, lob = self
        for a in k.pending:
            if a == 1:
                lob = False
            elif a == 2:
                held, flag = 0.0, bool(gate and air or lob)
            elif a == 4:
                held = 0.0
            else:
                require(a == 3, 'known request')
                continue
            k = k._replace(state=a, backup=k.state)
        if k.state == 1:
            held += dt
        return Ball(k._replace(pending=()), held, flag, lob)


def clear(group, no, held, gate=False):
    """4E6960. Return the store address if the clear is executed, even if already zero."""
    if group == 12 and not gate and held < 3:
        if no in (1, 2):
            return 0x4E6A01
        if no in (23, 24, 25):
            return 0x4E6A4C
    return None


def walk(c, group, no, held, gate):
    take = set()
    if gate:
        take.add(0x4E69A8)
    elif held >= 3:
        take.add(0x4E69C8)
    elif group != 12:
        take.update((0x4E69D8, 0x4E6A14))
    elif no == 1:
        take.add(0x4E69E7)
    elif no != 2:
        take.add(0x4E69F6)
        if no == 23:
            take.add(0x4E6A23)
        elif no == 24:
            take.add(0x4E6A32)
        elif no != 25:
            take.add(0x4E6A41)
    return tuple(
        pc for pc, _, _, _ in follow(c.asm(0x4E6960), 0x4E69A1, 0x4E6A53, take) if pc in (0x4E6A01, 0x4E6A4C)
    )


def boundary(dt):
    """n is the number of **completed** B updates in state 1, not the ordinal of ShootOut."""
    dt = single(dt)
    require(dt > 0 and isfinite(dt), 'positive B step')
    b = Ball()
    for n in range(1, 1025):
        b = b.advance(dt)
        if b.held >= 3:
            return n
    raise ValueError('3-second limit outside sample')


def verify(c):
    instructions(
        c,
        {
            0x4802C1: 'fstp qword ptr [eax + 0x528]',
            0x48033E: 'mov byte ptr [edx + 0x540], 0',
            0x4806D2: 'mov dword ptr [edx + 0x4f8], 1',
            0x480717: 'mov byte ptr [edx + 0x544], 0',
            0x480763: 'fstp qword ptr [ecx + 0x528]',
            0x48077D: 'mov byte ptr [eax + 0x540], 0',
            0x480784: 'cmp dword ptr [0x11b6a24], 0',
            0x48078B: 'je 0x4807c1',
            0x480793: 'cmp dword ptr [ecx + 0x518], 0',
            0x48079A: 'je 0x4807c1',
            0x4807A8: 'call 0x5ded00',
            0x4807B2: 'je 0x4807c1',
            0x4807BA: 'mov byte ptr [ecx + 0x540], 1',
            0x4807C7: 'movzx eax, byte ptr [edx + 0x544]',
            0x4807D0: 'je 0x4807df',
            0x4807D8: 'mov byte ptr [ecx + 0x540], 1',
            0x4807FD: 'mov dword ptr [edx + 0x4f8], 2',
            0x480AD7: 'fstp qword ptr [ecx + 0x528]',
            0x480AF2: 'mov dword ptr [edx + 0x4f8], 4',
            0x480B66: 'cmp dword ptr [eax + 0x58c], 0',
            0x480B75: 'jne 0x480c07',
            0x480BB8: 'jmp dword ptr [eax*4 + 0x480ff0]',
            0x480BC5: 'call 0x4806a0',
            0x480BD2: 'call 0x480ac0',
            0x480BDF: 'call 0x480730',
            0x480BEC: 'call 0x480ab0',
            0x480BFD: 'call 0x481d90',
            0x480C02: 'jmp 0x480b5e',
            0x480C6D: 'cmp dword ptr [edx + 0x4f8], 1',
            0x480C74: 'jne 0x480c96',
            0x480C7F: 'fadd qword ptr [eax + 0x528]',
            0x480C8B: 'fstp qword ptr [ecx + 0x528]',
            0x4E4408: 'movzx eax, byte ptr [edx + 0x540]',
            0x4E4411: 'je 0x4e464b',
            0x4E4423: 'fld qword ptr [0x111e348]',
            0x4E4429: 'fcomp qword ptr [edx + 0x528]',
            0x4E4431: 'test ah, 0x41',
            0x4E4434: 'jne 0x4e464b',
            0x4E69A1: 'cmp dword ptr [0x11b6a24], 0',
            0x4E69A8: 'jne 0x4e6a53',
            0x4E69B7: 'fld qword ptr [0x111e348]',
            0x4E69BD: 'fcomp qword ptr [ecx + 0x528]',
            0x4E69C5: 'test ah, 0x41',
            0x4E69C8: 'jne 0x4e6a53',
            0x4E69D1: 'cmp dword ptr [edx + 0x5dc], 0xc',
            0x4E69D8: 'jne 0x4e6a0a',
            0x4E69DD: 'movzx ecx, byte ptr [eax + 0x5e5]',
            0x4E69E4: 'cmp ecx, 1',
            0x4E69E7: 'je 0x4e69f8',
            0x4E69F3: 'cmp eax, 2',
            0x4E69F6: 'jne 0x4e6a0a',
            0x4E6A01: 'mov byte ptr [edx + 0x540], 0',
            0x4E6A08: 'jmp 0x4e6a53',
            0x4E6A0D: 'cmp dword ptr [eax + 0x5dc], 0xc',
            0x4E6A14: 'jne 0x4e6a53',
            0x4E6A20: 'cmp edx, 0x17',
            0x4E6A23: 'je 0x4e6a43',
            0x4E6A2F: 'cmp ecx, 0x18',
            0x4E6A32: 'je 0x4e6a43',
            0x4E6A3E: 'cmp eax, 0x19',
            0x4E6A41: 'jne 0x4e6a53',
            0x4E6A4C: 'mov byte ptr [edx + 0x540], 0',
            0x4E6A87: 'je 0x4e6aae',
            0x4E6A8C: 'call 0x53a290',
            0x520122: 'call 0x480650',
            0x5201B1: 'mov byte ptr [eax + 0x544], 1',
            0x52FE1E: 'mov byte ptr [ecx + 0x540], 1',
            0x52FE76: 'call eax',
            0x52FEDB: 'call 0x520110',
            0x52FF12: 'call 0x480650',
            0x533895: 'mov byte ptr [edx + 0x540], 0',
            0x53A35B: 'mov dword ptr [edx + 0x4f8], 3',
            0x5DED0A: 'mov al, byte ptr [eax + 8]',
        },
    )
    reals(c, {0x4E4423: 3, 0x4E69B7: 3})
    witnesses(
        c,
        {
            163702: '*(this + 165) = 0.0;',
            163705: 'dword_11B6A24',
            163823: '4806A0',
            163832: '480AC0',
            163851: '(double *)(this + 1320)',
            208109: '+ 1320) < 3.0',
            208913: '11B6A24 == 0',
            208915: '1509) == 2',
            208920: '1509) == 25',
            239990: '+ 1344) = 1;',
            241776: '+ 1344) = 0;',
        },
    )
    for g, n in product((11, 12), range(256)):
        site = clear(g, n, 0)
        require(walk(c, g, n, 0, False) == ((site,) if site else ()), 'group/number clear')
    for h, g in ((3, False), (nextafter(3, 0), True)):
        require(not walk(c, 12, 1, h, g), 'clear guard')


def report(c, idx, motions, record, check):
    verify(c)
    for pc, line, offset, note in ACCESS:
        fn = c.fn_at(pc)
        require(c.fn(line) == fn and f'+ {offset if line != 163702 else 165})' in c.lines[line], f'ball {pc:X}')
        record('assist-ball', hx(fn), hx(pc), line, offset, 8 if offset == 1320 else 1, note)
    for queue, gate, air, lob, flag in product(
        ((), (1,), (2,), (3,), (4,), (4, 1), (1, 4), (1, 2), (2, 1)), range(2), (None, 0, 1), range(2), range(2)
    ):
        b = Ball(held=2.875, flag=bool(flag), lob=bool(lob))
        for q in queue:
            b = b.queue(q)
        x = b.advance(0.125, gate=gate, air=air)
        record(
            'assist-drain',
            csv(queue) or '無',
            gate,
            display(air),
            lob,
            b.keys.state,
            flag,
            x.keys.state,
            x.keys.backup,
            int(x.flag),
            int(x.lob),
            x.held,
        )
    limits = table('每步', '存 float 後', '首次不小於 3 的次數', '前一次 double', '這一次 double')
    for p, q in (
        (1, 8),
        (1, 10),
        (1, 20),
        (1, 30),
        (1, 60),
        (1, 100),
        (3, 25),
        (3, 50),
        (3, 100),
        (3, 125),
        (2, 125),
    ):
        dt = single(p / q)
        n = boundary(dt)
        b = Ball()
        tests = []
        for i in range(1, n + 2):
            b = b.advance(dt)
            if i >= n - 2:
                tests.append(b.held)
                record(
                    'assist-limit',
                    f'{p}/{q}',
                    dt,
                    i,
                    b.held,
                    int(b.held < 3),
                    int(single(b.held) < 3),
                    single(b.held),
                )
        limits.append(row(f'{p}/{q}', dt, n, tests[1], tests[2]))
    rows = table('12:號', '名字', '清零 VA', 'M 各份出手秒', 'F 各份出手秒')
    for n in range(1, 28):
        (s,) = motions[12, n]
        site = clear(12, n, 2.875)
        show = []
        for tag in LISTS:
            if not idx.get(tag, s.name):
                record('assist-cut', 12, n, tag, 0, hx(s.va), s.name, None, 0, None, None, None, None)
                show.append('缺')
                continue
            opts, last = candidates(idx, tag, s.name)
            values = []
            for i, clip in enumerate(opts, 1):
                events = [e for e in clip.events if e.name == 'ShootOut']
                require(len(events) <= 1, 'one ShootOut per group-12 candidate at most')
                t = clip.event_time('ShootOut')
                values.append(f'{t:.6f}' if t is not None else '—')
                record(
                    'assist-cut',
                    12,
                    n,
                    tag,
                    i,
                    hx(s.va),
                    s.name,
                    clip.key,
                    int(clip is last),
                    clip.frames,
                    t,
                    events[0].raw.hex() if events else '',
                    hx(site) if events else '',
                )
            show.append(csv(values))
        if site or n in (21, 22):
            rows.append(row(n, s.name, hx(site) or '—', *show))
    document(
        'ball',
        '助攻窗讀球上兩格：排 1 不清秒，排 4 才清',
        [
            [
                '## 先消化整列，再加一次',
                '',
                '`assist-ball` 以 PE 指令和 C 行追 B+1320（double）、+1344 和 +1348（各 1 B）。只列本篇回呼。`480B30` 先跑完列，`480C6D` 看**最後**的狀態，只有 1 在 `480C7F…8B` 把 float dt 加進 double。',
                '',
                '* [普通 PassOut](passing-events.md) 排 4，`480AD7` 清秒，未清 +1344。PassIn `52FE1E` 先置 +1344，N=1 過門才排 1。`4806A0` 清 +1312、+1348，**沒清** +1320 或 +1344。故即使同批 4,1，球這輪結束仍有一份 dt。',
                '* 排 2 清秒並清 +1344，接著 **6A24 非零、有解且 +8 非零**，或 +1348 非零，均可再置 1。`assist-drain` 起球 1、前 2、秒 2.875，dt=.125。若 +1348=1、6A24=0，1,2 先清 +1348；2,1 則先置 +1344，再清 +1348。air=— 是沒有解。',
                '* `480AB0` 不改狀態；排 3 和直寫 3 不同。離手 `53A35B` 直寫 3，若沒有別的排程，球不再加這格。到期先比，再排 2；不能拿排 2 之後的零回填。另見[同一輪先 3 後 1](board-release.md)。',
            ],
            [
                '## 3 是嚴格界線',
                '',
                '`4E69B7` 和 `4E4423` 都載 `111E348` 的 double 3，拿來和 B+1320 比。`test ah,41h` 後非零跳過；只有 3 **大於**持球秒才進。下表從零且只走狀態 1；加到表列次數之前讀，與加完再讀可不同。',
                *limits,
                '',
                '`assist-limit` 保留界線前兩筆到後一筆；`testAsFloat` 是故意把秒也窄化的反例。這裡不由更新次數推實際幀率。',
            ],
            [
                '## 比小於三，卻是為了清旗',
                '',
                '11/12 的 `ShootOut → 4E6960`，若 6A24 零且秒小於 3，下列五號反而清 +1344。此段在 +1737 判斷**之前**。掃過兩組各 256 個 byte 的分支，11 沒有這個清法；18 走別處。',
                *rows,
                '',
                '`assist-cut` 查組 12 全 27 號、M/F 各份（copy=0 是這份清單沒選到段），只有檔內有 `ShootOut` 才列可能清點。**不是按英文名判斷**。秒是檔內比例 × 幀數 ÷ rate，不是角色通知步。+1344 也能在 [StealIn](steal-event.md) 被清。',
            ],
        ],
        check,
    )
