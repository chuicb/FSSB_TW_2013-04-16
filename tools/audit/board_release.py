"""Only the specified 18 callbacks and clocks. A pending 1 can outlive a direct store of 3."""

from collections import Counter
from itertools import product
from typing import NamedTuple

from board_finish import NUMBERS
from board_origin import SCALED, aim, pick
from board_probe import document
from board_touch import MISSED, event
from client import instructions, require, row, single, table
from creation_ui import csv, witnesses
from jumper_ball import Clocks, advance
from jumper_expiry import decide, walk
from jumper_origin import GOAL, UNIT, turn, world
from jumper_release import Clock, notify, tick
from opening_probe import census, slot, string
from passing_probe import hx, indexed
from pick_award import drain
from pick_notices import sweep
from solutions import SET, manifest
from steal_event import State, apply
from steal_probe import number

TABLES = {
    'board-release': 'C1748 C1737 local F C1392 B1360 call53A290 v86 try7014',
    'board-expiry': 'equal B1272 local owner C1395 decisions compareVA write24 site6702 points queue',
    'board-joined': 'no list clip previous dt rootYaw BallIn ShootOut end overlap',
    'board-rerun': 'no list previous dt fourth sign sector T firstAward otherAward release releasePending after1272 after1276 after1345 after1738 copies3 expiry site6702 points',
    'board-replay': 'case no step notices group role awardVA direct3 C1737 C1738 C1720 C1732 C1828 C1724 probe expired in1272 mid1272 pending B1272 B1276 B1345 B1348 B1280 B1312 B1284 B1288',
}


def release(value, local, f, flag1392, token):
    """513560. The caller checks the pair; C1737 itself is not tested."""
    call = bool(value and (local if not f else (f & 0x24 or f == 128) and not flag1392 and token))
    return bool(value), call, call and f in (0, 16, 128)


class Times(NamedTuple):
    capture: int
    shoot: int
    end: int


def times(ticks):
    events = [
        (i, k)
        for i, x in enumerate(ticks, 1)
        for k in x.notices
        if k in ('BallIn', 'ShootOut', 'TipIn', 'AnimEnd')
    ]
    require([k for _, k in events] == ['BallIn', 'ShootOut', 'AnimEnd'], '18 last clip order')
    return Times(*(i for i, _ in events))


class Frame(NamedTuple):
    step: int
    atoms: tuple
    group: int
    award: int | None
    shot: bool
    clock: Clock
    probe: float | None
    expired: bool
    entry: int
    mid: State
    end: State
    launch: bool  # B1345 after this B pass
    up: bool
    ball: Clocks


def replay(ticks, dt, duration, *, fourth=1, up=False, elapsed=0.375):
    """Conditional on one applied 1016 just before C2 starts the clip. Stop at expiry or the inert end.

    No inputs or interruptions. No extra drain between application and the first push. No tracking of XYZ.
    """
    timing = times(ticks)
    require(duration >= 0 and dt > 0, '18 time domain')
    s = MISSED
    old = Clock(armed=bool(fourth))
    ball = Clocks(2, single(elapsed), elapsed)
    launched = False
    for i in range(1, 257):
        award = None
        shot = False
        entry = s.ball.state
        if i == 1 and up and fourth:
            award = 0x5127ED
            s = apply(s, 2, 1)
        atoms = ticks[i - 1].notices if i <= timing.end else ()
        group = 18 if i < timing.end else 1  # v83 false at AnimEnd
        for k in atoms:
            a = event(18, k, fourth, up=up)
            if a.award:
                award = a.award
                s = apply(s, 2, a.queue)
            if a.shot:
                shot = launched = True
                old = notify(old._replace(armed=True), duration)
                s = s._replace(ball=s.ball._replace(state=3), roles=(*s.roles[:1], 2, *s.roles[2:]))
        now, probe, expired = tick(old, dt)
        if expired:
            s = apply(s, 2, 2)
        mid = s
        require(len(mid.ball.pending) <= 1, 'single drain for these 18 fixtures')
        request = mid.ball.pending[0] if mid.ball.pending else None
        if request == 1:
            launched = up = False
        for _, b in drain(mid.ball):
            s = mid._replace(ball=b)
        ball = advance(ball._replace(state=mid.ball.state), dt, request)
        require(s.ball.state == ball.state, '18 queue and ball clock agree')
        yield Frame(i, atoms, group, award, shot, now, probe, expired, entry, mid, s, launched, bool(up), ball)
        if expired or (not fourth and i == timing.end):
            return
        old = now
    raise ValueError('probe did not terminate')


def verify(c):
    census(c, {0x513380: (0x4856BB, 0x96276E, 0x9693AA)})
    slot(c, 'Game', 86, 0xA2BED0)
    require(indexed(c, 0x486334, 17, 0x4863C4) == 0x4856AE, '18 updates')
    for p in (0x5133A8, 0x5133DE):
        require(string(c, p) == 'ORIGIN', '18 bone')
    instructions(
        c,
        {
            0x4856BB: 'call 0x513380',
            0x4859C3: 'call 0x4e4270',
            0x5133A8: 'push 0x107e5bc',
            0x5133D2: 'call 0xb3ae20',
            0x5133DE: 'push 0x107e5bc',
            0x513404: 'call 0xb3b300',
            0x513416: 'add ecx, 0x4bc',
            0x51341F: 'mov dword ptr [ecx], edx',
            0x513424: 'mov dword ptr [ecx + 4], eax',
            0x51342A: 'mov dword ptr [ecx + 8], edx',
            0x513437: 'cmp ecx, 0xd',
            0x513446: 'cmp eax, 0xe',
            0x513455: 'cmp edx, 0xf',
            0x513464: 'cmp ecx, 0x14',
            0x513473: 'cmp eax, 0x15',
            0x51347E: 'fld dword ptr [edx + 0x428]',
            0x513484: 'fstp dword ptr [ecx + 0x42c]',
            0x513490: 'fstp dword ptr [eax + 0x428]',
            0x5134A0: 'cmp edx, 0x16',
            0x5134B3: 'cmp ecx, 0x17',
            0x5134C2: 'cmp eax, 0x18',
            0x5134D1: 'cmp edx, 0x19',
            0x5134E0: 'cmp ecx, 0x1a',
            0x5134EF: 'cmp eax, 0x1b',
            0x5134FE: 'cmp edx, 0x1c',
            0x51350D: 'cmp ecx, 0x1d',
            0x51351C: 'cmp eax, 0x1e',
            0x51352B: 'cmp edx, 0x1f',
            0x51352E: 'jne 0x51354e',
            0x513536: 'fld dword ptr [ecx + 0x428]',
            0x51353C: 'fstp dword ptr [eax + 0x42c]',
            0x513548: 'fstp dword ptr [edx + 0x428]',
            0x52F641: 'mov eax, dword ptr [edx + 0x1ec]',
            0x52F647: 'call eax',
            0x51372E: 'fstp dword ptr [eax + 0x738]',
            0x513747: 'mov edx, dword ptr [eax + 0x14c]',
            0x51374D: 'call edx',
            0x513754: 'je 0x5137b1',
            0x5137B1: 'push 0x13',
            0x5137B3: 'push 1',
            0x5137B8: 'call 0x52cf00',
            0x5137BD: 'push 0',
            0x5137C7: 'mov eax, dword ptr [edx + 0x18c]',
            0x5137CD: 'call eax',
        },
    )
    instructions(
        c,
        {
            0x52F979: 'call 0x513560',
            0x51356C: 'cmp dword ptr [eax + 0x6d4], 0',
            0x513573: 'je 0x51370f',
            0x51357C: 'call 0x53a290',
            0x513584: 'mov dword ptr [ecx + 0x5a4], 2',
            0x513591: 'mov byte ptr [edx + 0x6c9], 0',
            0x51359D: 'fstp dword ptr [eax + 0x724]',
            0x5135A8: 'fstp dword ptr [ecx + 0x6c4]',
            0x5135D8: 'cmp dword ptr [ecx + 0xc], 0',
            0x5135DC: 'jne 0x5136a2',
            0x513603: 'call 0x5813c0',
            0x51360D: 'je 0x5136a0',
            0x51361C: 'mov ecx, dword ptr [eax + 0x55c]',
            0x513637: 'mov eax, dword ptr [edx + 0x158]',
            0x51363D: 'call eax',
            0x5136A8: 'and ecx, 0x24',
            0x5136AB: 'jne 0x5136b9',
            0x5136B0: 'cmp dword ptr [edx + 0xc], 0x80',
            0x5136B7: 'jne 0x513705',
            0x5136BC: 'movzx ecx, byte ptr [eax + 0x570]',
            0x5136C5: 'jne 0x513705',
            0x5136D0: 'cmp dword ptr [eax + 0x550], 0',
            0x5136D7: 'je 0x513705',
            0x5136E2: 'mov eax, dword ptr [edx + 0x55c]',
            0x5136FD: 'mov eax, dword ptr [edx + 0x158]',
            0x513703: 'call eax',
            0x513705: 'call 0xaeaa00',
            0xA2BF24: 'cmp dword ptr [edx + 0xc], 0',
            0xA2BF2D: 'cmp dword ptr [eax + 0xc], 0x10',
            0xA2BF36: 'cmp dword ptr [ecx + 0xc], 0x80',
            0xA2BFA6: 'push 0x1b66',
            0xA2BFAB: 'call 0xc6e600',
            0x53A29A: 'mov byte ptr [eax + 0x6ca], 1',
            0x53A2A4: 'mov byte ptr [ecx + 0x830], 1',
            0x53A2B4: 'mov byte ptr [eax + 0x541], 1',
            0x53A2C4: 'cmp dword ptr [edx + 0x518], 0',
            0x53A2CB: 'je 0x53a352',
            0x53A2E0: 'call 0x5de810',
            0x53A2E8: 'fstp dword ptr [edx + 0x6bc]',
            0x53A2F1: 'cmp dword ptr [eax + 0x5dc], 0xb',
            0x53A2F8: 'jne 0x53a31e',
            0x53A321: 'movzx eax, byte ptr [edx + 0x5e5]',
            0x53A329: 'push 0xb',
            0x53A32E: 'call 0x5450c0',
            0x53A338: 'je 0x53a352',
            0x53A34C: 'fstp dword ptr [eax + 0x6bc]',
            0x53A35B: 'mov dword ptr [edx + 0x4f8], 3',
            0x5450D5: 'cmp dword ptr [ebp - 8], 0xb',
            0x5450D9: 'je 0x5452af',
            0x5452B3: 'cmp eax, 0xab',
            0x5452BE: 'cmp ecx, 0xaf',
            0x5452CA: 'cmp edx, 0xb0',
            0x5452D6: 'cmp eax, 0xb4',
            0x5452E1: 'cmp ecx, 0xb8',
            0x5452ED: 'cmp edx, 0xb9',
        },
    )
    instructions(
        c,
        {
            0x4806AC: 'fstp qword ptr [eax + 0x520]',
            0x4806C3: 'mov ecx, dword ptr [eax + 0x4f8]',
            0x4806C9: 'mov dword ptr [edx + 0x4fc], ecx',
            0x4806D2: 'mov dword ptr [edx + 0x4f8], 1',
            0x480703: 'mov byte ptr [eax + 0x541], 0',
            0x480717: 'mov byte ptr [edx + 0x544], 0',
            0x480B66: 'cmp dword ptr [eax + 0x58c], 0',
            0x480BC5: 'call 0x4806a0',
            0x480BDF: 'call 0x480730',
            0x480BFD: 'call 0x481d90',
            0x480C6D: 'cmp dword ptr [edx + 0x4f8], 1',
            0x480C9C: 'cmp dword ptr [edx + 0x4f8], 3',
            0x480CF7: 'call 0x5de030',
            0x4E42CF: 'movzx edx, byte ptr [ecx + 0x6ca]',
            0x4E4311: 'fcompp',
            0x4E4318: 'jp 0x4e5c8a',
            0x4E4324: 'mov byte ptr [ecx + 0x6ca], 0',
            0x4E5613: 'cmp dword ptr [eax + 0x5dc], 0x12',
            0x4E561A: 'jne 0x4e5631',
            0x4E5628: 'cmp dword ptr [edx + 0x4f8], 2',
            0x4E562F: 'je 0x4e5687',
            0x4E5671: 'mov dword ptr [0x1188620], 0x18',
            0x4E5944: 'cmp dword ptr [ecx + 0x5dc], 0x12',
            0x4E594B: 'jne 0x4e5962',
            0x4E5959: 'cmp dword ptr [eax + 0x4f8], 2',
            0x4E5960: 'je 0x4e59b8',
            0x4E59A2: 'mov dword ptr [0x1188620], 0x18',
            0x4E59B8: 'push 2',
            0x4E59C6: 'call 0x480650',
            0x4E5E93: 'movzx eax, byte ptr [edx + 0x6c9]',
            0x4E5ECE: 'fstp dword ptr [ecx + 0x724]',
            0x4E5EF5: 'cmp dword ptr [ecx + 0x5dc], 0xb',
            0x4E5EFC: 'jne 0x4e629b',
            0x4E62A1: 'cmp dword ptr [edx + 0x5dc], 0xc',
            0x4E62A8: 'jne 0x4e63c9',
        },
    )
    witnesses(
        c,
        {
            227171: '*(float *)(this + 1212) = v8[0];',
            227172: '*(float *)(this + 1216) = v8[1];',
            227173: '*(float *)(this + 1220) = v8[2];',
            227181: '*(float *)(this + 1064) = v9;',
            227195: '*(float *)(this + 1064) = v9;',
            227210: 'if ( *(_DWORD *)(this + 1748) != 0 )',
            227212: 'sub_53A290(this);',
            227213: '*(_DWORD *)(this + 1444) = 2;',
            227214: '*(_BYTE *)(this + 1737) = 0;',
            227215: '*(float *)(this + 1828) = 0.0;',
            227216: '*(float *)(this + 1732) = 0.0;',
            227221: '&& *(_BYTE *)(this + 1392) == 0',
            227222: '&& *(_DWORD *)(*(_DWORD *)(this + 1488) + 1360) != 0 )',
            227232: 'if ( sub_5813C0(v2, this) )',
            227236: '*(_DWORD *)(*(_DWORD *)(this + 1488) + 1372));',
            227262: '*(this + 462) = 0.0;',
            227279: 'sub_52CF00((int)this, 1, 19);',
            227280: 'iscall **)(float *, _DWORD))(*(_DWORD *)this + 396))(this, 0);',
            244530: '*(_BYTE *)(this + 1738) = 1;',
            244533: '*(_BYTE *)(v1 + 1345) = 1;',
            244545: '*(_DWORD *)(*(_DWORD *)(this + 1488) + 1272) = 3;',
            250100: 'if ( a1 == 11 )',
            250101: 'a2 == 175 || a2 == 176 || a2 == 180 || a2 == 184 || a2 == 185;',
            163672: '*(double *)(this + 1312) = 0.0;',
            163674: '*(_DWORD *)(this + 1276) = *(_DWORD *)(this + 1272);',
            163675: '*(_DWORD *)(this + 1272) = 1;',
            163679: '*(_BYTE *)(this + 1345) = 0;',
            163681: '*(_BYTE *)(this + 1348) = 0;',
            163817: 'while ( *(_DWORD *)(this + 1420) != 0 )',
            163823: 'sub_4806A0(this);',
            163837: 'sub_481D90((_DWORD *)(this + 1404));',
            163848: 'switch ( *(_DWORD *)(this + 1272) )',
            163850: 'case 1:',
            163853: 'case 3:',
            163856: 'his + 1304), *(float *)(this + 1280), (float *)(this + 1212));',
        },
    )


def detail(record, label, n, f):
    a = f.end.ball
    t = f.clock
    record(
        'board-replay',
        label,
        n,
        f.step,
        csv(f.atoms),
        f.group,
        f.end.roles[1],
        hx(f.award),
        int(f.shot),
        int(t.armed),
        int(t.active),
        *map(number, (*t[2:], f.probe)),
        int(f.expired),
        f.entry,
        f.mid.ball.state,
        csv(f.mid.ball.pending),
        a.state,
        a.backup,
        int(f.launch),
        int(f.up),
        number(f.ball.total),
        number(f.ball.loose),
        a.key,
        a.prev,
    )


def report(c, sc, board_clips, shots, pool, record, check):
    verify(c)
    for v, b, l, f, i, t in product(range(2), range(2), range(2), (0, 4, 16, 32, 128), range(2), (0, 10000)):
        record('board-release', v, b, l, f, i, t, *map(int, release(v, l, f, i, t)))
    for eq, state, l, o, h in product(range(2), (1, 2, 3), range(2), range(2), range(2)):
        code = walk(c, eq, l, o, h, in18=state)
        result = decide(eq, 1, local=l, owner=o, enabled=h, in18=state)
        record(
            'board-expiry',
            eq,
            state,
            l,
            o,
            h,
            len(code),
            hx(0x4E5628 if eq else 0x4E5959),
            result.clock,
            hx(result.site),
            result.points,
            result.request,
        )
    grid = manifest(sc.game_config[SET])[0]
    rows = table(
        '例（M）',
        '號',
        'T',
        '授球步（最多兩次）',
        '離手步',
        '該步 C→球後／備份',
        '仍有 +1738',
        '到期步',
        '交分值',
    )
    counts = Counter()
    early = Counter()
    labels = {
        (9, 0, 1, 1): '同窗',
        (9, 1, 1, 1): '同窗有過渡',
        (9, 1, 0, 1): '只播',
        (9, 1, 1, 0): '同窗投失',
        (16, 0, 1, 1): '分開',
        (16, 1, 1, 1): '合併',
        (13, 1, 1, 1): '灌入',
        (13, 1, 1, 0): '灌失',
        (28, 1, 1, 1): '先授',
    }
    p = (9.25, 0, 0)
    yaw = turn(p, GOAL)[1]
    for n, tag, prev, dt in product(NUMBERS, 'MF', range(2), (0.125, 0.05)):
        first = board_clips[18, n, tag][0]
        last = board_clips[18, n, tag][-1]
        _, ticks = sweep(last, prev, dt)
        m = times(ticks)
        same = int(m.capture == m.shoot)
        counts[prev, dt] += same
        record('board-joined', n, tag, last.key, prev, dt, int(n in SCALED), *m, same)
        origin = shots.get((first.source, first.index))
        x = world(p, yaw, UNIT, origin.origin.xyz) if origin else None
        sector = aim(grid, n, GOAL, x)[1].index
        up = n >= 22  # Fixture for B+1348 on entry, not a test of the number at BallIn.
        for v, sign in product(range(2), repeat=2):
            value = sign * 10000
            item = pick(pool, sector, value, 0)
            require(not item.air, 'fixed first solution')
            duration = single(item.duration)
            frames = tuple(replay(ticks, dt, duration, fourth=v, up=up))
            last_frame = frames[-1]
            a = [f.step for f in frames if f.award]
            if up and v:
                require(a == ([1] if m.capture == 1 else [1, m.capture]), 'award before first B pass')
                early[dt, prev, m.capture, csv(a)] += 1
            shot = frames[m.shoot - 1]
            b = shot.end.ball
            times3 = sum(f.end.ball.state == 3 for f in frames)
            result = (
                decide(value, 10000, in18=last_frame.mid.ball.state if last_frame.group == 18 else None)
                if last_frame.expired
                else None
            )
            end = last_frame.step if result else None
            pts = result.points if result else None
            record(
                'board-rerun',
                n,
                tag,
                prev,
                dt,
                v,
                sign,
                sector,
                number(duration),
                *a,
                *([None] * (2 - len(a))),
                m.shoot if shot.shot else None,
                csv(shot.mid.ball.pending),
                b.state,
                b.backup,
                int(shot.launch),
                int(shot.clock.active),
                times3,
                end,
                hx(result.site if result else None),
                pts,
            )
            label = labels.get((n, prev, v, sign))
            if label and tag == 'M' and dt == 0.125:
                rows.append(
                    row(
                        label,
                        n,
                        number(duration),
                        csv(a) or '—',
                        m.shoot if shot.shot else '—',
                        f'{shot.mid.ball.state}→{b.state}／{b.backup}',
                        int(shot.clock.active),
                        end or '—',
                        pts if result else '—',
                    )
                )
                for f in frames:
                    detail(record, label, n, f)
    extra = table('dt', '有過渡', 'BallIn 步', '授球步（含回覆）', '例數')
    for (dt, prev, capture, awards), count in early.items():
        extra.append(row(dt, '是' if prev else '否', capture, awards, count))
    document(
        'release',
        '離手已直寫 3，為什麼球這一步卻寫 1？',
        [
            [
                '## 先按檔案順序，再看球的整數列',
                '',
                '[回 1016](board-return.md) 後第一個 `485273` 算第 1 步。組 18 取[實播末份](board-clips.md)，20 個號各 M/F，這 40 段都有 **BallIn 在 ShootOut 前**，沒有 TipIn。用[連續檔序](passing-notices.md)，同一步也不能交換它們。',
                f'* `board-joined`：dt=.125、有／無 .1f 過渡分別 {counts[1, 0.125]}／{counts[0, 0.125]} 段兩通知同一步；dt=.05 則 {counts[1, 0.05]}／{counts[0, 0.05]} 段。`rootYaw` 指 `4856BB → 513380` 另寫 +1064 的臂：所有號在這裡取當時 ORIGIN 寫 +1212 起，只有 13…15、20…31 也取其角度。',
                '* `BallIn` 當下看 **C+1748 非零且 B+1348 零**，`530078 → 4D6650`，改鍵與角色，排 1。`ShootOut` 當下看 +1748 **非零**，不是 +1737。`52F979 → 513560 → 53A290`，置 C+1738/+2096、B+1345，**直寫 3**。這批號不加 .1：有解就取解 T。回來給角色 2，清 +1737、+1828、+1732。',
                '* 如果兩件事同一步，本來排的 1 還在。`4859C3` 還能推 +1738；其後 B 才 `480BC5 → 4806A0`，備份 **3**、寫 **1**、清 B+1345、+1348 和 +1312。這步不會依球 3 走 `480CF7`，也沒有在這裡清角色的 +1738。',
            ],
            [
                '## 鍵 2，逐次來回',
                '',
                '獨立時序探針。都給階段 1、F=0、K=2、本機 2、[投失後的角色與鍵](board-touch.md)，開始球 2／3，+1280、+1312 另給 .375。取[正側單位縮放例](board-origin.md) 的首解，B+1376=10000。`board-rerun` 全號各跑 M/F、dt=.125／.05、有／無過渡，sign 1 給 10000，0 給 0，**給定已換入這份解**。22…31 號另給 B+1348=1，其他號給 0。未追 24 M 的非標準骨軌。',
                '沒有其他改組或清欄；六人後才有一次 B。片尾 v83 假，`52F647 → v123` 清 +1848，走 `5137B8` 改 1:19、v99(0)。跨片尾的步數以出手鐘仍在為條件，不延播原段。`board-replay` 逐步列出以下九例，均為 M、dt=.125。',
                *rows,
                '',
                '1. 上表只有「只播」給第四值 0，其餘為 1。授球步是呼叫 `4D6650` 的步，不能用來判定誰先摸到球。',
                '2. `board-release` 試兩種原 +1737。F=0 且本機走 L.v86(B+1372)；F 非零時要 (F&24h 非零或 F=128)、C+1392=0、B+1360 非零。Game 再查 F 為 0、16 或 128 才到 7014。此處沒有[跳投離手那一支](jumper-release.md)的 6703 呼點。',
                '3. [角色鐘嚴格超過 T](jumper-release.md)，C+2024 零。`board-expiry` 另試 B+1272 與本機、持球、+1395。表內三項都真，+1344=0：+1360 跟 +1376 相等交 2，不等交 0，都排 2。**組 18 且球 2** 才在尾部略過 24 秒寫入；不是略過這個排 2。是否真的[加分](jumper-score.md)另查 Host。',
            ],
            [
                '## 回覆先授球，BallIn 還會再授嗎？',
                '',
                '從 `board-rerun` 取 22…31 號、第四值 1。每種步長與過渡各 10 號 × 2 份清單 × 2 種 sign。第 1 步推前 `5127ED` 已授球，排 1，尚未由球物件消化。',
                *extra,
                '',
                '第 1 步就見 `BallIn` 時，B+1348 還是 1，`530078` 不授球。若在第 2 或第 4 步才見，先前的排 1 已清旗，於是同一人又被授一次。對照 `board-joined.BallIn` 與 `board-rerun` 的 `firstAward / otherAward`；兩次呼叫不表示換人兩次。',
            ],
        ],
        check,
    )
