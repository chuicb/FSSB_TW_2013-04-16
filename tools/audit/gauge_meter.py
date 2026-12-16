"""Stored binary32 examples for one local A after reset. Separate bucket edges, current tier and dirty latch."""

from itertools import product
from typing import NamedTuple

from assist_extra import Level, delta, level
from client import instructions, require, row, single, table
from creation_ui import csv, witnesses
from gauge_probe import document
from opening_probe import census
from passing_ranges import neighbor
from steal_probe import number
from step_probe import reals

TABLES = {
    'gauge-sample': 'phase enabled team L776 home away wrote A72 A76 delta4 delta22',
    'gauge-gain': 'base L776 A76 A72 delta first100 first200 first300',
    'gauge-limits': 'before base L776 A76 delta raw after rem stock dirty',
    'gauge-ledger': 'case step action index value change from68 from64 from52 from80 raw to68 to64 to52 to48 tier dirty report',
}


class Factors(NamedTuple):
    time: int = 1
    gap: int = 0

    def change(self, value):
        return delta(value, self.time, self.gap)


RESET = Factors()


def sample(left, totals, team, *, phase=1, enabled=True, prior=RESET):
    """A16499..A165B1; left is a field reading, not wall time or the original duration."""
    if phase != 1 or not enabled:
        return prior
    home, away = totals
    difference = 0 if team is None else home - away if team else away - home
    return Factors(300 - left, difference)


def split(total):
    """Two signed idiv operations truncate toward zero, including for the isolated sign check."""
    value = int(single(total))
    q = abs(value) // 100
    if value < 0:
        q = -q
    return q, value - 100 * q


class Meter(NamedTuple):
    # A+84 = 0, A+56 = 100, consistent +48/+52 at entry. No external writes.
    total: float = 0.0
    tier: int = 0
    dirty: bool = False
    pending: int = 0

    @property
    def stock(self):
        return split(self.total)[0]

    @property
    def rem(self):
        return split(self.total)[1]

    def store(self, raw):
        total = min(300.0, single(raw))
        return self._replace(total=total, dirty=self.dirty or self.stock != split(total)[0])

    def credit(self, book, factors, index):
        # None is the separate 438EF0 call (not index 0, and not an absent event).
        if index is None:
            return self.store(single(self.total) + self.pending)._replace(pending=0)
        require(0 <= index < len(book), 'example charge index')
        return self.store(single(self.total) + factors.change(book[index]))

    def apply(self, tier):
        """A local 1045 read. Zero does not run 438D70; a positive value takes ONE unit."""
        require(tier in range(4), 'example tiers only')
        state = self.store(max(0.0, single(single(self.total) - 100))) if tier else self
        return state._replace(tier=tier)

    def flush(self, *, enabled=True, k=1):
        """Game only, given the tail of v3. A literal 0 is a report, None means no call."""
        if enabled and k == 1 and self.dirty:
            return self._replace(dirty=False), self.stock
        return self, None


def crossings(change):
    require(change > 0, 'positive increment')
    m = Meter()
    hit = []
    for i in range(1, 401):
        new = m.store(m.total + single(change))
        hit.extend([i] * (new.stock - m.stock))
        if new.stock == 3:
            return tuple(hit)
        m = new
    raise ValueError('no three crossings in fixture')


def verify(c):
    census(
        c,
        {
            0x438D70: (0x438E82, 0x438F0C, 0x438F5F),
            0x438EF0: (0x4E4F65,),
            0x438E90: (),
            0x438D40: (),
            0x438F20: (0x97BEF7, 0xA278A5),
            0x4392F0: (0x979D8D, 0xA1705D),
        },
    )
    instructions(
        c,
        {
            0xA1649F: 'cmp dword ptr [eax + 0x80], 1',
            0xA164A6: 'jne 0xa165b1',
            0xA164AC: 'call 0x549ca0',
            0xA164C6: 'cmp dword ptr [ebp - 0x14298], 0',
            0xA164CD: 'je 0xa165b1',
            0xA164D9: 'mov ecx, 0x12c',
            0xA164DE: 'sub ecx, dword ptr [eax + 0x308]',
            0xA164EA: 'call 0x549ca0',
            0xA16501: 'mov dword ptr [edx + 0x48], eax',
            0xA1652F: 'call 0x5807f0',
            0xA1653A: 'mov dword ptr [ebp - 0xc0b0], 0',
            0xA16544: 'cmp dword ptr [ebp - 0xc0ac], 0',
            0xA1654B: 'je 0xa16597',
            0xA16553: 'cmp dword ptr [ecx + 0x20], 0',
            0xA16557: 'jne 0xa16579',
            0xA16565: 'mov ecx, dword ptr [edx + 0x2f4]',
            0xA1656B: 'sub ecx, dword ptr [eax + 0x2f0]',
            0xA16577: 'jmp 0xa16597',
            0xA16585: 'mov ecx, dword ptr [edx + 0x2f0]',
            0xA1658B: 'sub ecx, dword ptr [eax + 0x2f4]',
            0xA16597: 'call 0x549ca0',
            0xA165AE: 'mov dword ptr [edx + 0x4c], eax',
            0xA35E38: 'add ecx, 0x1278',
            0xA35E47: 'and eax, 0x10',
            0xA35E5F: 'call 0xc6f1a0',
            0xA35EBC: 'cmp dword ptr [eax + 0x244], 0',
            0xA35EC3: 'jne 0xa3607f',
            0xA35ED2: 'mov dword ptr [ecx + 0x308], edx',
            0x438E42: 'fild dword ptr [ecx + edx*4]',
            0x438E45: 'fstp dword ptr [ebp - 8]',
            0x438E4E: 'fild dword ptr [eax + 0x48]',
            0x438E51: 'fmul qword ptr [0x1072698]',
            0x438E57: 'fadd qword ptr [0x1072690]',
            0x438E62: 'fild dword ptr [ecx + 0x4c]',
            0x438E65: 'fmul qword ptr [0x1072688]',
            0x438E6D: 'fstp dword ptr [ebp - 4]',
            0x438E76: 'fadd dword ptr [ebp - 4]',
            0x438E7C: 'fstp dword ptr [eax + 0x44]',
            0x438EA2: 'fild dword ptr [ecx + edx*4]',
            0x438EAE: 'fild dword ptr [eax + 0x48]',
            0x438ECD: 'fstp dword ptr [ebp - 4]',
            0x438ED3: 'call 0xfe0cf0',
            0x438EDB: 'mov dword ptr [edx + 0x40], eax',
            0x438EFA: 'fild dword ptr [eax + 0x40]',
            0x438F00: 'fadd dword ptr [ecx + 0x44]',
            0x438F14: 'mov dword ptr [eax + 0x40], 0',
            0x438D7C: 'mov ecx, dword ptr [eax + 0x34]',
            0x438D88: 'imul eax, eax, 3',
            0x438D97: 'fcompp',
            0x438D9E: 'jne 0x438db5',
            0x438DB2: 'fstp dword ptr [ecx + 0x44]',
            0x438DBB: 'call 0xfe0cf0',
            0x438DC3: 'cdq',
            0x438DC4: 'idiv dword ptr [ecx + 0x38]',
            0x438DCD: 'mov eax, dword ptr [edx + 0x54]',
            0x438DD6: 'xor ecx, dword ptr [ebp - 8]',
            0x438DDC: 'mov dword ptr [edx + 0x30], ecx',
            0x438DE5: 'call 0xfe0cf0',
            0x438DED: 'cdq',
            0x438DEE: 'idiv dword ptr [ecx + 0x38]',
            0x438DF7: 'mov eax, dword ptr [edx + 0x54]',
            0x438E00: 'xor ecx, dword ptr [ebp - 0x10]',
            0x438E06: 'mov dword ptr [edx + 0x34], ecx',
            0x438E15: 'cmp edx, dword ptr [ebp - 0x18]',
            0x438E18: 'je 0x438e24',
            0x438E1D: 'mov dword ptr [eax + 0x50], 1',
            0x438F29: 'cmp dword ptr [ebp + 8], 0',
            0x438F2D: 'jle 0x438f64',
            0x438F32: 'fild dword ptr [eax + 0x38]',
            0x438F38: 'fsubr dword ptr [ecx + 0x44]',
            0x438F3E: 'fstp dword ptr [edx + 0x44]',
            0x438F47: 'fcomp qword ptr [0x111e340]',
            0x438F52: 'jp 0x438f5c',
            0x438F59: 'fstp dword ptr [ecx + 0x44]',
            0x438F5F: 'call 0x438d70',
            0x438F67: 'mov eax, dword ptr [edx + 0x54]',
            0x438F6D: 'mov ecx, dword ptr [ebp + 8]',
            0x438F70: 'xor ecx, dword ptr [ebp - 4]',
            0x438F76: 'mov dword ptr [edx + 0x3c], ecx',
            0x4392FA: 'cmp dword ptr [eax + 0x50], 0',
            0x4392FE: 'je 0x439311',
            0x439303: 'mov dword ptr [ecx + 0x50], 0',
            0x43930A: 'mov eax, 1',
            0x439311: 'xor eax, eax',
            0xA1701A: 'mov edx, dword ptr [ecx + 0x1298]',
            0xA17026: 'cmp dword ptr [ebp - 0x142f0], 1',
            0xA1702D: 'jne 0xa170d0',
            0xA17033: 'call 0x549ca0',
            0xA1704D: 'cmp dword ptr [ebp - 0x14300], 0',
            0xA17054: 'je 0xa170d0',
            0xA1705D: 'call 0x4392f0',
            0xA17064: 'je 0xa170d0',
            0xA17087: 'call 0x5807d0',
            0xA170A3: 'mov edx, dword ptr [ecx + 0x34]',
            0xA170C8: 'mov edx, dword ptr [eax + 0xf0]',
            0xA170CE: 'call edx',
            0x979D8D: 'call 0x4392f0',
            0x979DD3: 'mov edx, dword ptr [ecx + 0x34]',
            0x979DF8: 'mov edx, dword ptr [eax + 0xf0]',
            0x979DFE: 'call edx',
        },
    )
    reals(c, {0x438E51: 0.0034000000450760126, 0x438E57: 0.9967, 0x438E65: 0.1, 0x438F47: 0})
    witnesses(
        c,
        {
            130106: '>= (double)(3 *',
            130109: '/ *(_DWORD *)(this + 56)',
            130141: '*(this + 16) = result',
            130167: 'result ^ a2',
            818401: '300 -',
            818409: '+ 752)',
            818411: '+ 756)',
            818595: 'sub_4392F0',
            831298: '+ 776) = v11',
        },
    )


def ledger(book, record):
    rows = table('例', '次', '動作', '加減', '新 +68', '商', '餘', '作用', '變', '問 1046')
    # Synthetic sequences, sampled at 40 and home 8:7, no update to totals between the operations.
    factors = sample(40, (8, 7), 0)
    for name, state, ops in (
        ('越格', Meter(94), (0, None, '報', '報')),
        ('近頂', Meter(295), (1, 0, '報')),
        ('回原格', Meter(94), (0, '扣1', '報', '清', '報')),
        ('回零', Meter(150), ('扣1', '報', '清', '報')),
        ('兩次變', Meter(285), ('扣1', '扣2', '報', '清')),
        ('另給64', Meter(80, pending=13), (0, None, None, '報')),
    ):
        for step, op in enumerate(ops, 1):
            after = signal = raw = change = index = value = None
            label = op
            if op == '報':
                after, signal = state.flush()
            elif op == '清':
                after = state.apply(0)
            elif op in ('扣1', '扣2'):
                change = -100
                raw = single(state.total + change)
                after = state.apply(int(op[-1]))
            else:
                index = op
                value = book[op] if op is not None else state.pending
                label = '索引' + str(op) if op is not None else '另加'
                change = factors.change(value) if op is not None else value
                after = state.credit(book, factors, op)
                raw, r, q, old = level(
                    Level(state.total, state.pending, state.dirty), 100, change if op is not None else None
                )
                require(
                    (after.total, after.rem, after.stock, after.pending, after.dirty)
                    == (old.meter, r, q, old.pending, old.changed),
                    'independent 438D70 ledger',
                )
            record(
                'gauge-ledger',
                name,
                step,
                label,
                index,
                value,
                number(change),
                number(state.total),
                state.pending,
                state.stock,
                int(state.dirty),
                number(raw),
                number(after.total),
                after.pending,
                after.stock,
                after.rem,
                after.tier,
                int(after.dirty),
                signal,
            )
            rows.append(
                row(
                    name,
                    step,
                    label,
                    number(change) or '—',
                    number(after.total),
                    after.stock,
                    after.rem,
                    after.tier,
                    int(after.dirty),
                    signal if signal is not None else '—',
                )
            )
            state = after
    return rows


def report(c, book, record, check):
    verify(c)
    for phase, on, team, left, (home, away) in product(
        (1, 5), range(2), (None, 0, 1), (40, 180, 300), ((8, 7), (7, 7), (7, 8))
    ):
        f = sample(left, (home, away), team, phase=phase, enabled=on)
        record(
            'gauge-sample',
            phase,
            on,
            team,
            left,
            home,
            away,
            int(on and phase == 1),
            *f,
            number(f.change(4)),
            number(f.change(22)),
        )
    gain = table('基值', '300 秒', '180 秒', '40 秒', '0 秒', '40 秒時固定加到 1/2/3 格各要幾次')
    for value in sorted(set(book)):
        examples = []
        for gap in (-10, -1, 0, 1, 10):
            for left in (300, 180, 40, 0):
                f = Factors(300 - left, gap)
                d = f.change(value)
                hits = crossings(d)
                record('gauge-gain', value, left, gap, f.time, number(d), *hits)
                if gap == -1:
                    examples.append(number(d))
                    if left == 40:
                        counts = hits
        gain.append(row(value, *examples, csv(counts)))
    for value, left, gap in product(sorted(set(book)), (40, 300), (-1, 0, 1)):
        inc = Factors(300 - left, gap).change(value)
        for edge in (100, 200, 300):
            start = single(edge - inc)
            for x in (neighbor(start, -1), start, neighbor(start, 1)):
                raw = single(x + inc)
                m = Meter(x).store(raw)
                record(
                    'gauge-limits',
                    number(x),
                    value,
                    left,
                    gap,
                    number(inc),
                    number(raw),
                    number(m.total),
                    m.rem,
                    m.stock,
                    int(m.dirty),
                )
    document(
        'meter',
        '一格 100，哪一次才整格？',
        [
            [
                '## 先抄時間和比分，再收這一步的事件',
                '',
                '`A15760` L818399–818413 這條 Game 路徑：L+128=1 且 A+4 開，才設 `a=A+72=300−L+776`，再由 `5807F0` 找本機 P。`b=A+76` 先取 0，有 P 時，隊 0 用 `L756−L752`，非零隊反過來。例取對方減己方，不是絕對分差。門外保留舊值；`gauge-sample` 未寫列給[初值](gauge-start.md) 1、0。',
                '',
                'L+776 不是主機 H+192 的別名。`A35DF0` L831287–831298 的 [6604](clock-hud.md) 讀臂在 U=0 才更新它。**常數總是 300**，不依開局設定調整。`A165AE` 早於本步 [L.v62](gauge-order.md) 的取槽和呼叫（69A8=0 時 `A16850 / A16856`）；若經那裡處理 [6603](gauge-points.md)，已換比分的同一次加值仍能用舊分差。',
            ],
            [
                '## 一次 438E30',
                '',
                '取 [A+8 表](gauge-source.md)的有號整數 `v`。用 `f` 表示存 float。先 `d=f(f(v) × (a × 0.0034000000450760126 + 0.9967) + b × 0.1)`，再 `f(A68+d)`。下表固定己方 8:7，欄名為 L+776，不是實測秒。末欄從零起每次加**相同** d，刻意不推進比賽鐘。',
                *gain,
                '',
                '每筆 `438D70` 都先限上界 300，截整數，再 signed /100。餘、商各 XOR A84 寫 +48、+52。例 A84=0，+68 仍有零頭；`gauge-limits` 在 `f(整格−d)` 和相鄰兩個 float 各試一次。這裡沒看見一般加值時的下限；正作用套用的扣格另有歸零。',
                '',
                '`438E90` 有相同係數，卻將 d 截整數存 A64；本版 .text 沒找到直接 E8 呼它或 `438D40`。`438EF0` 唯一直接呼點 `4E4F65` 先加 A64、整格重算，**才**清 A64。沒有證據把每次索引都另加一遍。',
            ],
            [
                '## 改變過，並不等於現在不同',
                '',
                '商欄有變才置 A80=1。沒有變時**不清**。下例均為獨立起點，L+776=40。扣為本機確認、清為作用 0、報為走到 Game 尾端 K=1、A4 開。只有「另給64」刻意給 13，其餘從 0 起。',
                *ledger(book, record),
                '',
                '`4392F0` 見 A80 非零先清並回 1，`A170CE` 再問 L.v60(本機鍵, A52)。一次只取**最後格數**，不是每次跨格排一則；報 0 和沒報不同。這裡是呼點，不是保證[名單](gauge-relay.md)已刷新。PlayGround 的尾端 `979D8D` 不套 Game 的 K 檢查。',
            ],
        ],
        check,
    )
