"""Replacement inside an ordinary SAP key, not an end callback. Launch and strict expiry can share a tick."""

from itertools import product
from typing import NamedTuple

from alley_link import notices, step
from alley_probe import SHOTS, document
from assist_ball import clear, walk
from assist_paths import choose_out
from assist_records import game
from client import instructions, require, row, single, table
from creation_ui import csv, witnesses
from jumper_notices import ending
from jumper_probe import RELEASE
from jumper_release import Clock, notify, tick
from jumper_route import follow
from passing_notices import window
from passing_probe import hx, indexed
from passing_sender import compares
from retry_select import limit
from steal_probe import number
from step_probe import reals

TABLES = {
    'alley-cut': 'jump list previous dt shot step ifKept before ignored start shoot end',
    'alley-out': 'shot points area local armed mark launch v86 peer6703 command11 queryAgain testR mismatchCall',
    'alley-time': 'no list dt sector sign slot air T limit shoot end activeSteps probe due strand',
    'alley-clock': 'no list dt step atoms armed active C1720 C1732 C1828 C1724 probe expired group',
}
DT = (1 / 30, 1 / 16, 1 / 8, 0.25)


def split(crossed, events, start):
    """Events remaining on the original list see the new progress + offset. Zero offset here."""
    require(len([k for k in crossed if k == 'Alleyoop']) == 1, 'ordinary Alleyoop callback')
    idx = next(i for i, e in enumerate(events) if e.name == 'Alleyoop')
    require(start <= 0 and all(e.fraction > start for e in events[idx + 1 :]), 'later keys cannot pass')
    i = crossed.index('Alleyoop') + 1
    return crossed[:i], crossed[i:]


def duration(no, t):
    require(no in SHOTS and t >= 0, 'selected solution')
    return limit(t) if no == 142 else single(t)


class Frame(NamedTuple):
    step: int
    atoms: tuple
    clock: Clock
    probe: float | None
    expired: bool
    group: int


def run(no, ticks, dt, t, *, on_pop=False):
    """Begin with the 4859C3 on the Alleyoop step. A same-step end switches group BEFORE that call."""
    clock = Clock()
    require(0 < step(ticks, 'ShootOut') <= step(ticks, 'AnimEnd') == len(ticks), 'one terminal clip')
    # A remote Game pop immediately before C2 starts at push 1, with no prior clock advance.
    for i in range(int(on_pop), 512):
        events = ('Alleyoop',) if not i else ticks[i - 1].notices if i <= len(ticks) else ()
        if 'ShootOut' in events:
            require(clock.armed, 'one notification')
            clock = notify(clock, duration(no, t))
        clock, x, expired = tick(clock, dt)
        yield Frame(i, events, clock, x, expired, 11 if i < len(ticks) else 1)
        if expired:
            return
    raise ValueError('no expiry for selected shot')


def out(c, n, area, local, armed, mark):
    # K2 Game, F=0, held <3, 6A24 off, same solution again. All but 142 are 2 pts.
    pts = 3 if n == 142 else 2
    take = choose_out(11, game(2), armed, local, 1, 10000, False, mark)
    take.update((0x4E69D8, 0x4E6A14, 0x4E6A6F))
    if pts == 2:
        take.add(0x4E6CCF)
    if local:
        if pts == 2 + (area == 12):
            take.update((0x4E6DB5, 0x4E6E74))
        elif n == 142:
            take.add(0x4E6DD6)
        else:
            take.add(0x4E6E48)  # R=1.5
    else:
        take.add(0x4E6D0C)
    trace = tuple(follow(c.asm(RELEASE), RELEASE, 0x4E6EA0, take))
    pcs = {p for p, *_ in trace}
    calls = [p for p, o, _, _ in trace if o == 'call']
    expected = [0x4E6A8C] if armed else []
    expected.extend((0x4E6AE9, 0x4E6AED))
    if local:
        expected.extend((0x4E6B14, 0x4E6B5B, 0x4E6B6A, 0x4E6C8B, 0x4E6CBA))
    if pts == 3:
        expected.append(0x4E6CDE)
    expected.extend((0x4E6CFE, 0x4E6D02))
    if local:
        expected.extend((0x4E6D29, 0x4E6D8C, 0x4E6D90, 0x4E6D9B))
        if pts == 2 and area == 12:
            expected.append(0x4E6E20)
    require(calls == expected and not {0x4E6A01, 0x4E6A4C, 0x4E6A74} & pcs, '11 release path')
    return [
        hx(p) if p in pcs else ''
        for p in (0x4E6A8C, 0x4E6B5B, 0x4E6CBA, 0x4E6CDE, 0x4E6D90, 0x4E6E20, 0x4E6E5B)
    ]


def verify(c):
    require(indexed(c, 0x5346F4, 10, 0x534774) == 0x52F5AE, '11 end')
    require(compares(c, 0x5450C0, 0x5452AF, 0x5452FF) == [171, 175, 176, 180, 184, 185], 'other +.1 numbers')
    scales = set()
    for a, b in [(0x4E6F7A, 0x4E708A), (0x4E7CF8, 0x4E7D14), (0x4E8502, 0x4E854A)]:
        scales.update(compares(c, 0x4E6EB0, a, b))
    require(not scales.intersection(SHOTS) and 0x4E8971 in ending(c, True, False), 'stationary unpaired ending')
    for n, g, t in product(SHOTS, (False, True), (0, 3)):
        require(clear(11, n, t, g) is None and not walk(c, 11, n, t, g), '11 retains flag')
    instructions(
        c,
        {
            0x485273: 'call 0xb40ec0',
            0x4859C3: 'call 0x4e4270',
            0x52F5B4: 'call 0x4e6eb0',
            0x52F949: 'cmp dword ptr [ebp - 0x657c], 0xb',
            0x52F952: 'cmp dword ptr [ebp - 0x657c], 0xc',
            0x52F959: 'jle 0x52f966',
            0x52F96C: 'call 0x4e6960',
            0x5303B5: 'call 0x4b5b90',
            0xB412FD: 'fld dword ptr [eax + 0x38]',
            0xB41303: 'fadd dword ptr [ecx + 0x40]',
            0xB41309: 'fld dword ptr [edx]',
            0xB41312: 'jne 0xb41316',
            0xB41314: 'jmp 0xb4134b',
            0xB41347: 'call edx',
            0xB41349: 'jmp 0xb412d2',
            0xB4134E: 'fld dword ptr [eax + 0x38]',
            0xB41354: 'fld dword ptr [ecx + 0xc]',
            0xB4135E: 'jne 0xb4136a',
            0xB41362: 'fstp dword ptr [ebp - 0x18]',
            0x4E6A56: 'cmp dword ptr [eax + 0x5dc], 0xb',
            0x4E6A69: 'cmp edx, 0x8f',
            0x4E6A6F: 'jne 0x4e6a7b',
            0x4E6A74: 'mov byte ptr [eax + 0x7e8], 0',
            0x4E6A7E: 'movzx edx, byte ptr [ecx + 0x6c9]',
            0x4E6A87: 'je 0x4e6aae',
            0x4E6A8C: 'call 0x53a290',
            0x4E6A9A: 'mov byte ptr [ecx + 0x53e], 1',
            0x4E6AA4: 'mov dword ptr [edx + 0x5a4], 2',
            0x4E6AB1: 'mov byte ptr [eax + 0x6c9], 0',
            0x4E6ABD: 'fstp dword ptr [ecx + 0x724]',
            0x4E6AC8: 'fstp dword ptr [edx + 0x6c4]',
            0x4E6CBA: 'call 0xa37780',
            0x4E6CC8: 'cmp dword ptr [eax + 0x55c], 3',
            0x4E6CDE: 'call 0x52d4a0',
            0x4E6D33: 'cmp dword ptr [ecx + 0x62c], 0xc',
            0x4E6D90: 'call 0x5542e0',
            0x4E6DB5: 'je 0x4e6e62',
            0x4E6DD1: 'cmp eax, 0x8e',
            0x4E6DD6: 'je 0x4e6e60',
            0x4E6E20: 'call 0x53a560',
            0x4E6E48: 'jl 0x4e6e60',
            0x4E6E74: 'je 0x4e6ea0',
            0x53A29A: 'mov byte ptr [eax + 0x6ca], 1',
            0x53A2B4: 'mov byte ptr [eax + 0x541], 1',
            0x53A2C4: 'cmp dword ptr [edx + 0x518], 0',
            0x53A2CB: 'je 0x53a352',
            0x53A2E0: 'call 0x5de810',
            0x53A2E8: 'fstp dword ptr [edx + 0x6bc]',
            0x53A2F1: 'cmp dword ptr [eax + 0x5dc], 0xb',
            0x53A304: 'cmp edx, 0x8e',
            0x53A30A: 'je 0x53a33a',
            0x53A316: 'cmp ecx, 0x8f',
            0x53A31C: 'je 0x53a33a',
            0x53A329: 'push 0xb',
            0x53A32E: 'call 0x5450c0',
            0x53A338: 'je 0x53a352',
            0x53A343: 'fadd qword ptr [0x107dda8]',
            0x53A34C: 'fstp dword ptr [eax + 0x6bc]',
            0x53A35B: 'mov dword ptr [edx + 0x4f8], 3',
            0x5450D5: 'cmp dword ptr [ebp - 8], 0xb',
            0x5450D9: 'je 0x5452af',
            0x5452F3: 'jne 0x5452fb',
            0x5452F5: 'mov al, 1',
            0x5452FB: 'xor al, al',
            0x4E42CF: 'movzx edx, byte ptr [ecx + 0x6ca]',
            0x4E42D8: 'je 0x4e5e8d',
            0x4E42E4: 'fld dword ptr [eax + 0x724]',
            0x4E42EA: 'fadd dword ptr [ebp + 8]',
            0x4E42F3: 'fstp dword ptr [ecx + 0x724]',
            0x4E42FF: 'fld dword ptr [edx + 0x724]',
            0x4E430B: 'fld dword ptr [eax + 0x6bc]',
            0x4E4311: 'fcompp',
            0x4E4315: 'test ah, 5',
            0x4E4318: 'jp 0x4e5c8a',
            0x4E4324: 'mov byte ptr [ecx + 0x6ca], 0',
            0x4E4357: 'fstp dword ptr [edx + 0x6bc]',
            0x4E4386: 'fstp dword ptr [eax + 0x724]',
            0x4E5E93: 'movzx eax, byte ptr [edx + 0x6c9]',
            0x4E5E9C: 'je 0x4e5eef',
            0x4E5ECE: 'fstp dword ptr [ecx + 0x724]',
            0x4E6ED7: 'mov dword ptr [eax + 0x6ec], 0',
            0x4E8967: 'push 0x13',
            0x4E8969: 'push 1',
            0x4E8971: 'call 0x52cf00',
        },
    )
    reals(c, {0x53A343: single(0.1)})
    witnesses(
        c,
        {
            208927: '1737',
            208929: '53A290',
            208976: 'A37780',
            208979: '52D4A0',
            208996: '142',
            238601: 'Src = 3',
            244536: '5DE810',
            244538: '142',
            244542: '1724',
            244545: '1272',
            209061: '443',
            209609: '1, 19',
        },
    )


def report(c, clips, views, book, record, check):
    verify(c)
    cuts = []
    rows = []
    clock = {}
    for n, area, me, armed in product(SHOTS, (8, 12), (0, 1), (0, 1)):
        for mark in range(4) if n == 142 else (0,):
            record('alley-out', n, 2 + int(n == 142), area, me, armed, mark, *out(c, n, area, me, armed, mark))
    for (n, name), a in views.items():
        j = {53: 18, 54: 18, 55: 19, 56: 19, 64: 20, 142: 42}[n]
        old, new = clips[7, j, name], clips[11, n, name]
        for dt in DT:
            ticks = notices(new, dt, transition=0)
            shoot = step(ticks, 'ShootOut')
            end = step(ticks, 'AnimEnd')
            for prev in (0, 1):
                before = notices(old, dt, prev)
                k = step(before, 'Alleyoop')
                start = window(new.frames, new.rate, 1, 0, True, True).start
                atoms = before[k - 1].notices
                left, drop = split(atoms, old.events, start)
                record(
                    'alley-cut',
                    j,
                    name,
                    prev,
                    format(dt, '.9g'),
                    n,
                    k,
                    csv(atoms),
                    csv(left),
                    csv(drop),
                    start,
                    shoot,
                    end,
                )
                if dt == 1 / 16 and name == 'M' and prev:
                    cuts.append(row(j, k, csv(atoms), csv(drop) or '—', n, shoot, end))
            for q in book[a.index]:
                frames = tuple(run(n, ticks, dt, q.duration))
                last = frames[-1]
                h = duration(n, q.duration)
                require(
                    last.probe > h and (last.step == shoot or frames[-2].probe <= h), 'first strict crossing'
                )
                record(
                    'alley-time',
                    n,
                    name,
                    format(dt, '.9g'),
                    a.index,
                    q.tag,
                    q.index,
                    int(q.air),
                    q.duration,
                    number(h),
                    shoot,
                    end,
                    last.step - shoot + 1,
                    number(last.probe),
                    last.step,
                    last.group,
                )
                if q.index or q.tag != 'success':
                    continue
                for f in frames:
                    t = f.clock
                    record(
                        'alley-clock',
                        n,
                        name,
                        format(dt, '.9g'),
                        f.step,
                        csv(f.atoms),
                        int(t.armed),
                        int(t.active),
                        number(t.early),
                        number(t.extra),
                        number(t.elapsed),
                        number(t.limit),
                        number(f.probe),
                        int(f.expired),
                        f.group,
                    )
                if dt == 1 / 16:
                    clock[n, name] = frames
                    if name == 'M':
                        rows.append(
                            row(
                                n,
                                a.index,
                                q.duration,
                                number(h),
                                shoot,
                                end,
                                last.step,
                                number(last.probe),
                                last.group,
                            )
                        )
    require(set(clock) == views.keys(), 'all success clocks')
    document(
        'clock',
        '離手當步就能到期，還會跳過同推的 BlockStart',
        [
            [
                '## 普通鍵回呼沒有分剩秒',
                '',
                '接[選解](alley-aim.md)。同一槽過渡後推 7，dt=1/16，M。左側從 7 首推算 1，右側改數 11 的推數。`alley-cut` 只問**若**已掛旗，含 18 的局部例；不宣稱每種 dt 都能[讀鍵](alley-window.md)。',
                '',
                *table('7 號', '舊推數', '不換時這一推', '換時略去', '11 號', '新離手', '新尾'),
                *cuts,
                '',
                '如 `7:19`，27、28 幀的兩鍵本可同推。`B41347` 送前鍵改段後回 `B412D2`，原列表還在，+56 進度和 +64 偏移卻都已是 0。第二鍵過不了，`B41362` 清掉該份秒。[這裡不是片尾](assist-clock.md)，11 要下一步才初推。若旗沒立就不作此切割。',
            ],
            [
                '## 查時、過渡與到期各有自己的參數',
                '',
                '1. 查時 Q 加了 .1f，但這次 v11 的過渡參數為 0。`ShootOut → 52F96C → 4E6960` 在這六個號都不清 B+1344，也不走 143 清 +2024。+1737 非零才 `4E6A8C → 53A290`，C+1738=1、B+1345=1，有解先存 T 到 C+1724。',
                '2. **另**在 11:142/143 或 `5450C0(11,n)` 真時把 +1724 加 .1f。後測只有 171/175/176/180/184/185。`53A35B` 直改球 3，`4E6AA4` 改角色 2，接著 +1737 和 +1828 都清。`alley-out` 給 6A24 關、持球 <3、F=0、K=2、本機重查同解。三分會多問 `52D4A0(11)`；若按區碼得 2、B+1372 卻是 3，142 跳 `4E6E60`，**不走**另一個量距判斷。',
                '3. `4859C3 → 4E4270` **同一步**已可將完整 dt 加到 +1828。嚴格 >+1724 才到期。無干預，給不移動，若先逢 `AnimEnd`，`4E8971` 已換 `1:19`，不是清鐘。`alley-time` 把此解區兩張清單的每筆單獨代入，不按抽中頻率加權。',
                '',
                '只列 `success[0]`，M，步 0 = `Alleyoop`，出與尾都是相對步。尾為若續播；到期就停。',
                *table('11 號', '區', 'T', '+1724', '出', '尾', '到期', '比較值', '現組'),
                *rows,
                '',
                '從[接球算到比分](alley-score.md)還要看球員鍵、B+1320 與 B+1360/1376 比較，不能用 T 或片尾代判。',
            ],
        ],
        check,
    )
    return clock
