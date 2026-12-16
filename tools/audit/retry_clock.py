"""Play both C passes on the replacement step, and keep going after expiry, including a 4E43C2 return."""

from dataclasses import dataclass
from itertools import product
from typing import NamedTuple

from block_notices import event
from block_retry import Ready, again, intercept, store, take
from block_start import TOKEN
from client import instructions, require, row, single, table
from creation_ui import witnesses
from jumper_ball import DT
from jumper_expiry import Decision, decide
from jumper_pool import lookup
from jumper_release import Clock, notify, tick
from passing_probe import hx
from retry_play import Block, marks, trace
from retry_probe import OLD, PAIR, STAND, document, text
from retry_select import limit, offer
from solutions import Solution
from steal_probe import number
from step_spatial import fmt

TABLES = {
    'retry-schedule': 'list no first dt inside first143 release landing end2 end7',
    'retry-length': 'list no first dt sector result index T C1724 steps lastProbe due end2 atDue retired',
    'retry-arrival': 'list result order arrival marked position token sector index release due decision stop rem2024 rem2048 rem2052 rem2056',
    'retry-cases': 'case list no first arrival oldMarked oldPosition oldToken oldSector oldIndex offerToken offerSector offerIndex inside atIn C1212 B1360 B1364 B1368 chosen T C1724 release landing end2 end7 due beforeEnd branch sentAt b2 queue late2024 late2048 late2052 late2056',
    'retry-clock': 'case step write1242 before2024 C2push C2atom atPoll2 C2pair pending C1806 C1737 C1738 C1720 C1732 C1828 C1724 probe expired B1337 C2024 C2048 C2052 C2056 B1360 B1364 B1368 C7atom atPoll7 C1744',
}


class Schedule(NamedTuple):
    guard: Block
    first: int
    first_push: int
    release: int
    landing: int
    end: int

    def actor(self, step):
        if step < self.first_push:
            return OLD
        return PAIR if step < self.end else STAND

    def mark(self, step):
        return {self.release: 'ShootOut', self.landing: 'SnLanding', self.end: 'AnimEnd'}.get(step, '')

    def seventh(self, step):
        return ','.join(
            name
            for j, name in zip(self.guard, ('BlockIn', 'BlockOut', 'BlockOk', 'AnimEnd'), strict=True)
            if step == j
        )


def schedule(piece, no, first=2, dt=DT):
    """Block supplied on a separate schedule. Only C2's frequency varies in the dt probe."""
    guard = piece.blocks[no]
    require(first in (2, 7), 'first character')
    start = guard.inside + int(first == 2)
    return Schedule(guard, first, start, *(start + i - 1 for i in marks(trace(piece.clip, 'C', dt=dt)[1])))


class Frame(NamedTuple):
    step: int
    entered: bool
    marked: bool
    saved: Ready
    clock: Clock
    probe: float | None
    decision: Decision | None


@dataclass(frozen=True)
class Shot:
    tag: str
    no: int
    time: Schedule
    arrival: int | None
    old: Ready
    new: Ready
    copied: Ready
    item: Solution
    frames: tuple[Frame, ...]

    @property
    def expiry(self):
        (x,) = (q for q in self.frames if q.decision is not None)
        return x

    def at(self, step):
        require(self.time.guard.inside <= step <= self.frames[-1].step, 'outside finite trace')
        return self.frames[step - self.time.guard.inside]


def timeline(book, tag, piece, new, arrival=3, *, old=None, no=10, first=2, last=26, reference=TOKEN):
    """One write, before both characters. Non-moving; no replacement, no external logic after this one In."""
    s = schedule(piece, no, first)
    if old is None:
        old = Ready()
    inside = s.guard.inside
    require(arrival is None or 1 <= arrival <= last, 'arrival step')
    saved = store(old, new) if arrival is not None and arrival < inside else old
    clock = Clock()  # just armed by 7, not yet advanced
    output = []
    for j in range(inside, last + 1):
        if j == arrival:
            saved = store(saved, new)
        marked = saved.marked
        if j == inside:
            copied = saved
            (value, sector, i), saved = take(copied)
            item = lookup(book, sector, value, i)
            require(item is not None, 'three fields have to name a known solution')
        due = False
        probe = None
        if j >= s.first_push:
            if j == s.release:
                saved = saved._replace(marked=False)
                clock = notify(clock, limit(item.duration))
            clock, probe, due = tick(clock, DT)
        decision = None
        if due:
            decision = decide(value, reference, blocked=saved.marked)
            saved = saved._replace(marked=False)
        output.append(Frame(j, arrival == j, marked, saved, clock, probe, decision))
    require(
        inside <= s.release < s.end <= last and sum(x.decision is not None for x in output) == 1,
        'one expiry within finite horizon',
    )
    return Shot(tag, no, s, arrival, old, new, copied, item, tuple(output))


def lengths(item, dt):
    c = notify(Clock(), limit(item.duration))
    for i in range(1, 512):
        c, probe, due = tick(c, dt)
        if due:
            return i, probe
    raise ValueError('too many ticks')


def residue(a):
    # S=8 took 19:17 instead. Show the immediate post-CatchIn data only, not its lifetime.
    _, old = intercept(store(Ready(), a), event((19, 17), 'CatchIn', 8))
    require(not old.marked and old.key == a.key, 'three values in isolation')
    return old


def cases(pieces, book):
    m = pieces['M']
    success = offer(m, book)
    fail = offer(m, book, 32767)
    p = schedule(m, 10)

    def example(*args, **kw):
        return timeline(book, 'M', m, *args, **kw)

    a = example(success)
    b = example(fail)
    after = p.release + 1
    stale = residue(success)
    ordinary = {
        '先備中': a,
        '先備失': b,
        '同步先備': example(success, p.guard.inside),
        '換段後': example(success, p.first_push),
        '離手前': example(success, p.release),
        '離手後': example(success, after),
        '到期後': example(success, after + 1),
        '未給': example(success, None),
        '殘中': example(fail, p.release, old=stale),
        '殘中退': example(fail, after, old=stale),
        '殘失退': example(success, b.expiry.step, old=residue(fail)),
        '七先失': example(fail, first=7),
        '十三失': example(fail, no=13),
        '十三七先': example(fail, no=13, first=7),
        '女失': timeline(book, 'F', pieces['F'], offer(pieces['F'], book, 32767)),
        '短失': example(offer(m, book, 32767, short=True)),
    }
    yield from ordinary.items()
    for raw, prefix in ((0, '中'), (32767, '失')):
        for i in range(1, 5):
            yield f'{prefix}序{i}', example(offer(m, book, raw, i))


def emit(name, x, record):
    s, d = x.time, x.expiry
    z = d.decision
    q = x.frames[-1].saved
    record(
        'retry-cases',
        name,
        x.tag,
        x.no,
        s.first,
        x.arrival,
        int(x.old.marked),
        fmt(x.old.position),
        *x.old.key,
        *x.new.key,
        s.guard.inside,
        int(x.copied.marked),
        fmt(x.copied.position),
        *x.copied.key,
        x.item.tag,
        x.item.duration,
        number(limit(x.item.duration)),
        s.release,
        s.landing,
        s.end,
        s.guard.end,
        d.step,
        int(d.step < s.end),
        z.reason,
        hx(z.site),
        z.points,
        z.request,
        int(q.marked),
        *q.key,
    )
    for w in x.frames:
        j = w.step
        push = j - s.first_push + 1 if s.first_push <= j <= s.end else None
        pair = s.actor(j)
        record(
            'retry-clock',
            name,
            j,
            int(w.entered),
            int(w.marked),
            push,
            s.mark(j),
            text(pair),
            text(PAIR if pair == OLD else pair),
            text(OLD) if j < s.end else '0:0',
            int(j < s.release),
            *map(int, w.clock[:2]),
            *map(number, w.clock[2:]),
            number(w.probe),
            int(j == d.step),
            int(j >= d.step),
            int(w.saved.marked),
            *w.saved.key,
            *x.copied.key,
            s.seventh(j),
            text((19, x.no) if j < s.guard.end else STAND),
            6 if j < s.guard.end else 0,
        )


def verify(c):
    instructions(
        c,
        {
            0xA16A70: 'call eax',
            0x485273: 'call 0xb40ec0',
            0x48541B: 'call 0x4ccee0',
            0x4859C3: 'call 0x4e4270',
            0xA16EEA: 'call eax',
            0x53A3DC: 'fstp dword ptr [eax + 0x6bc]',
            0x53A3FB: 'mov byte ptr [eax + 0x6c8], 0',
            0x53A42F: 'fstp dword ptr [edx + 0x724]',
            0x53A43A: 'fstp dword ptr [eax + 0x6b8]',
            0x4F4A7F: 'mov byte ptr [eax + 0x6c9], 1',
            0x4F4A8C: 'mov dword ptr [edx + 0x800], 0',
            0x4F4A9C: 'mov dword ptr [ecx + 0x804], 0',
            0x4F4AAC: 'mov dword ptr [eax + 0x808], 0',
            0x4E42CF: 'movzx edx, byte ptr [ecx + 0x6ca]',
            0x4E42D8: 'je 0x4e5e8d',
            0x4E42E4: 'fld dword ptr [eax + 0x724]',
            0x4E42F3: 'fstp dword ptr [ecx + 0x724]',
            0x4E42FF: 'fld dword ptr [edx + 0x724]',
            0x4E430B: 'fld dword ptr [eax + 0x6bc]',
            0x4E4311: 'fcompp',
            0x4E4313: 'fnstsw ax',
            0x4E4315: 'test ah, 5',
            0x4E4318: 'jp 0x4e5c8a',
            0x4E4324: 'mov byte ptr [ecx + 0x6ca], 0',
            0x4E433D: 'fsub dword ptr [eax + 0x6bc]',
            0x4E4349: 'fstp dword ptr [ecx + 0x724]',
            0x4E4357: 'fstp dword ptr [edx + 0x6bc]',
            0x4E4369: 'mov byte ptr [ecx + 0x539], 1',
            0x4E4378: 'fstp dword ptr [edx + 0x6b8]',
            0x4E4386: 'fstp dword ptr [eax + 0x724]',
            0x4E4392: 'movzx edx, byte ptr [ecx + 0x7e8]',
            0x4E4399: 'test edx, edx',
            0x4E439B: 'je 0x4e43c7',
            0x4E43A3: 'mov byte ptr [eax + 0x7e8], 0',
            0x4E43AA: 'call 0x549960',
            0x4E43BB: 'mov byte ptr [ecx + 0xe19], 0',
            0x4E43C2: 'jmp 0x4e64b4',
            0x4E5C8A: 'cmp dword ptr [0x11b6aa8], 0',
            0x4E5C91: 'je 0x4e5e8d',
            0x4E5E93: 'movzx eax, byte ptr [edx + 0x6c9]',
            0x4E5E9C: 'je 0x4e5eef',
            0x4E5EB3: 'fstp dword ptr [edx + 0x6b8]',
            0x4E5ECE: 'fstp dword ptr [ecx + 0x724]',
            0x4E5EE9: 'fstp dword ptr [eax + 0x6c4]',
            0x4E5F60: 'movzx edx, byte ptr [ecx + 0x5f8]',
            0x4E5F67: 'cmp edx, 0x50',
            0x4E6115: 'cmp eax, 0x9b',
            0x4E611A: 'jne 0x4e6190',
            0x4E6196: 'movzx edx, byte ptr [ecx + 0x6c9]',
            0x4E61B2: 'cmp ecx, 0xb',
            0x4E626A: 'call 0xb3ae20',
            0x4E63CF: 'movzx ecx, byte ptr [eax + 0x6c8]',
            0x4E63D6: 'test ecx, ecx',
            0x4E63D8: 'je 0x4e64b4',
        },
    )
    witnesses(
        c,
        {
            207989: 'if ( *((_BYTE *)v61 + 1738) != 0 )',
            207991: 'v61[457] = v61[457] + a2;',
            207992: 'if ( v61[431] >= (double)v61[457] )',
            208040: '*((_BYTE *)v61 + 1738) = 0;',
            208041: 'v61[457] = v61[457] - v61[431];',
            208042: 'v61[431] = 0.0;',
            208043: '*(_BYTE *)(*((_DWORD *)v61 + 372) + 1337) = 1;',
            208044: 'v61[430] = 0.0;',
            208045: 'v61[457] = 0.0;',
            208046: 'if ( *((_BYTE *)v61 + 2024) != 0 )',
            208048: '*((_BYTE *)v61 + 2024) = 0;',
            208049: '*(_BYTE *)(sub_549960() + 3609) = 0;',
            208050: 'return;',
            208609: 'if ( *((_BYTE *)v61 + 1737) != 0 )',
            208611: 'v61[430] = v61[430] + a2;',
            208612: 'v61[457] = v61[457] + a2;',
            208613: 'v61[433] = v61[433] + a2;',
            208651: 'if ( *((_BYTE *)v61 + 1737) != 0 && *((_BYTE *)v61 + 1509) == 11 )',
            214715: '*(_DWORD *)(*(_DWORD *)(v18 + 40) + 2048) = 0;',
            214716: '*(_DWORD *)(*(_DWORD *)(v18 + 40) + 2052) = 0;',
            214717: '*(_DWORD *)(*(_DWORD *)(v18 + 40) + 2056) = 0;',
            244573: '*(_BYTE *)(this + 1736) = 0;',
            244574: '*(_BYTE *)(this + 1737) = 0;',
            244575: '*(_BYTE *)(this + 1738) = 0;',
            244578: '*(float *)(this + 1828) = 0.0;',
            244579: '*(float *)(this + 1720) = 0.0;',
        },
    )


def report(c, pieces, book, record, check):
    verify(c)
    clips = table('7 的號', '先更新', '換段', 'C2 首推', '離手', 'C2 尾', 'C7 尾')
    due = table('區', '清單', '序', 'T', '+1724', '加幾次', '到期', '輪詢已讀到')
    for tag, piece in pieces.items():
        for no, first, dt in product((10, 13), (2, 7), (DT, 0.0625, single(1 / 30))):
            s = schedule(piece, no, first, dt)
            record(
                'retry-schedule',
                tag,
                no,
                first,
                number(dt),
                s.guard.inside,
                s.first_push,
                s.release,
                s.landing,
                s.end,
                s.guard.end,
            )
            brief = tag == 'M' and dt == DT
            if brief:
                clips.append(row(no, first, s.guard.inside, s.first_push, s.release, s.end, s.guard.end))
            for n, items in ((3, book[3]), (0, (lookup(book, 0, 0, 0),))):
                for item in items:
                    k, probe = lengths(item, dt)
                    j = s.release + k - 1
                    now = text(s.actor(j))
                    record(
                        'retry-length',
                        tag,
                        no,
                        first,
                        number(dt),
                        n,
                        item.tag,
                        item.index,
                        item.duration,
                        number(limit(item.duration)),
                        k,
                        number(probe),
                        j,
                        s.end,
                        now,
                        int(j >= s.end),
                    )
                    if brief and first == 2 and no == 10:
                        due.append(
                            row(n, item.tag, item.index, item.duration, number(limit(item.duration)), k, j, now)
                        )
        s = schedule(piece, 10)
        for raw in (0, 32767):
            a = offer(piece, book, raw)
            for order, j in (
                ('先備', 3),
                ('同步先備', s.guard.inside),
                ('換段後', s.first_push),
                ('離手前', s.release),
                ('離手後', s.release + 1),
                ('未給', None),
            ):
                sample = timeline(book, tag, piece, a, j)
                end = sample.expiry
                baseline = list(again(book, Ready(), a, s.guard.inside, s.release - s.guard.inside, j))
                for old, w in zip(baseline, sample.frames[: len(baseline)], strict=True):
                    require(
                        (old.step, old.clock, old.probe, old.saved, old.key, old.expired, old.stop)
                        == (
                            w.step,
                            w.clock,
                            w.probe,
                            w.saved,
                            sample.copied.key,
                            w.decision is not None,
                            bool(w.decision and w.decision.reason == '2024'),
                        ),
                        'same prefix as block-retry',
                    )
                record(
                    'retry-arrival',
                    tag,
                    'fail' if raw else 'success',
                    order,
                    j,
                    int(sample.copied.marked),
                    fmt(sample.copied.position),
                    *sample.copied.key,
                    s.release,
                    end.step,
                    end.decision.reason,
                    int(end.decision.reason == '2024'),
                    int(end.saved.marked),
                    *end.saved.key,
                )
    data = dict(cases(pieces, book))
    rows = table(
        '例', '新到', '+2024 先', '實抄三值', '到期', '當時組號', '決定', '6702 的 b2', '排', '末標', '末三值'
    )
    for name, x in data.items():
        emit(name, x, record)
        d = x.expiry
        z = d.decision
        if name in (
            '先備中',
            '先備失',
            '換段後',
            '離手前',
            '離手後',
            '到期後',
            '未給',
            '殘中',
            '殘中退',
            '殘失退',
        ):
            q = x.frames[-1].saved
            rows.append(
                row(
                    name,
                    x.arrival or '—',
                    int(x.copied.marked),
                    ','.join(map(str, x.copied.key)),
                    d.step,
                    text(x.time.actor(d.step)),
                    z.reason,
                    z.points if z.site else '—',
                    z.request or '—',
                    int(q.marked),
                    ','.join(map(str, q.key)),
                )
            )
    require(
        data['先備中'].expiry.step == data['先備失'].expiry.step == 17 and data['離手後'].expiry.step == 12,
        'two clocks',
    )
    document(
        'clock',
        '換段後再寫，究竟趕上哪一次讀？',
        [
            [
                '## 先後的單位是角色',
                '',
                '每步 `A16A70` 逐人。`485273` 先推槽，`48541B` 輪詢，`4859C3` 才推鐘。7 在自己的推槽中替 2 換段。若 7 先，另給 2 同步有資格推槽；若 2 先，當步 2 已推過原段。假設沒有其他清鐘、待辦、延後或重進。',
                *clips,
                '',
                '`retry-schedule` 的非 .125 列只改 C2 步長，C7 給定同一批通知步，是獨立敏感度試驗。`retry-clock` 從 In 步列到 26。`atPoll2` 是 2 的輪詢時點，`C2pair` 是兩人更新後；步 7 可分別讀到 11:6 與 11:143。`write1242` 僅標表內當步，步 3 已備的不再標。',
            ],
            [
                '## 等於還沒到',
                '',
                '* `53A3D0` 清過 +1736/+1737/+1738。`4F4A7F` 再掛 +1737。離手前 `4E5E93` 這支加 +1720/1828/1732。離手當步先清後加，+1828 不沿用先前的 .375。',
                '* `4E4311…18` 有限輸入要 **probe > +1724** 才過。`4E4324` 清 +1738，+1828 先扣限，+1724 清、B+1337 置 1、+1720 清、+1828 再歸零。即使稍後先退，這幾次寫入都算。給 B+1337 初零，只投影上述寫點。',
                '* 下表號 10、2 先、.125。完整 10 解加一筆另給舊零。步數含離手步；同一步尾和到期，當時已換 1:19。',
                *due,
            ],
            [
                '## 比較一次，不補考',
                '',
                '每例最多一次 `50CE50`，列的步在兩人**之前**。下表的先備失、殘中、殘中退另備 fail 序 0，未給不寫，其他另備 success 序 0。「先備」指 `BlockIn` 抄走前。B+1376=10000，2 本機、仍為球鍵、+1395=1，末欄取步 26。',
                *rows,
                '',
                '* In **拿走三值，沒有拿掉標記**；離手清標不重取三值；到期 `4E4392` 查標，非零就清標與 `549960()+3609`，`4E43C2` 直接退。這次既不報 0，也不排 2。下一次 +1738 已零。若步 13 才寫，它不會逆轉步 12 的決定。',
                '* 殘字是獨立試驗：由 `19:17/CatchIn` 回 8 後的[欄位形狀](block-retry.md)構造未標、三值仍在的起點。**沒有**假設先手真的殘留到另一回合。殘中退即使同一條 success 也能先退。',
                '* `retry-arrival` 和前篇 `block-ready` 的兩份清單 × 兩條解 × 六種寫入條件逐步交叉核過，到期後才延長。`block-ready` 的 `late2024` 是到期檢查時，`retry-arrival` 的 `rem2024` 是檢查後；離手後一例為 1 → 0。其餘 `retry-cases` 另變 7 號、角色順序、清單、精度或解序。只到[角色決定](retry-due.md)；未證實現場次序。',
            ],
        ],
        check,
    )
    return data
