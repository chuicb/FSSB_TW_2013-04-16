"""Slot 0 is a mutable cell. A file event and an end callback replace it at *different* instructions."""

from itertools import product
from typing import NamedTuple

from assist_probe import display, document
from client import instructions, require, row, single, table
from creation_ui import csv, witnesses
from jumper_release import Clock, notify, tick
from opening_probe import compact
from passing_notices import Tick, advance, window
from passing_probe import CHAR, hx, indexed, slots
from passing_timing import LISTS
from steal_clips import candidates
from steal_probe import number
from step_probe import reals

TABLES = {
    'assist-clips': 'list group no copy chosen selectVA name clip frames rate speed transition start slope20 slope24 threshold events',
    'assist-keys': 'list group no copy ordinal offset atom raw fraction frame seconds',
    'assist-clock': 'list fakeCopy dt blend down13 turnEnd FakeEnd SFakeEnd ShootOut endGroup endNo endStep unusedTail',
    'assist-remainder': 'list fakeCopy dt blend down13 step part group no input old afterTransition positiveDt probe atoms skipped residual next start',
    'assist-expiry': 'list dt blend value index duration arm reset shoot end step set1737 C1737 C1738 C1720 C1732 C1828 C1724 probe expired',
}
PIVOT = (33, 17)
FAKE = (11, 2)
SHOT = (11, 1)
PLAY = {PIVOT: (1.75, 0), FAKE: (1, 0), SHOT: (1, 0.1)}
STEPS = (0.375, 0.25, 0.125, 0.1, 0.0625, 1 / 30, 1 / 60)


def setup(pair, clip, blend):
    return window(clip.frames, clip.rate, *PLAY[pair], True, blend)


def excess(t, limit):
    """Non-loop end at B4141E. old means the value saved at B41106, even after a zero crossing."""
    require(t.end and t.probe > t.old and t.probe >= limit, 'forward crossing')
    return single((t.probe - limit) * t.positive_dt / (t.probe - t.old))


class Push(NamedTuple):
    step: int
    part: int
    pair: tuple
    dt: float
    tick: Tick
    atoms: tuple
    skipped: tuple
    residual: float | None
    new: tuple | None
    start: float | None


def pushes(clips, dt, *, held=True, blend=True):
    """Begin after the D poll, not at the press step's earlier C.v23. No queue intervention or hold.

    6AAC off. Replace 33:17 in the synthetic end callback. Replace 11:2 *in* the FakeEnd key
    callback only with 13 down. Stop at the last AnimEnd, before the next motion consumes time.
    """
    windows = {pair: setup(pair, clips[pair], blend) for pair in PLAY}
    pair = PIVOT
    old = windows[pair].start
    for i in range(1, 257):
        rem = single(dt)
        part = 0
        while rem > 0:
            part += 1
            require(part <= 2, 'at most one turn end in a push')
            w = windows[pair]
            t = advance(w, old, rem, clips[pair].events)
            keys = t.notices
            if pair == FAKE and held and 'FakeEnd' in keys:
                # The next key is still from the old event list, but both comparisons use the NEW slot.
                n = keys.index('FakeEnd') + 1
                start = windows[SHOT].start
                require(
                    start <= 0 and all(e.fraction > start for e in clips[pair].events),
                    'no old key at new start',
                )
                yield Push(i, part, pair, rem, t, keys[:n], keys[n:], None, SHOT, start)
                pair, old = SHOT, start
                break
            r = excess(t, w.threshold) if t.end else None
            new = FAKE if t.end and pair == PIVOT else None
            start = windows[new].start if new else None
            yield Push(i, part, pair, rem, t, keys, (), r, new, start)
            if not t.end:
                old = t.probe
                break
            if new is None:
                return
            pair, old, rem = new, start, r
    raise ValueError('end outside sample')


class Steps(NamedTuple):
    turn: int
    fake: int
    other: int | None
    shoot: int | None
    end: int


def steps(series):
    def at(key):
        matches = [a.step for a in series if key in a.atoms]
        require(len(matches) <= 1, 'one key per trace')
        return matches[0] if matches else None

    ends = [a.step for a in series if 'AnimEnd' in a.atoms]
    require(len(ends) == 2 and at('FakeEnd') is not None, 'turn and terminal end')
    return Steps(ends[0], at('FakeEnd'), at('SFakeEnd'), at('ShootOut'), ends[1])


class Check(NamedTuple):
    step: int
    resets: int
    after: Clock
    probe: float | None
    expired: bool


def checks(s, dt, duration):
    """Once per C update, not once per segment. Assumes clock inactive initially and stable solution."""
    require(s.shoot is not None and 0 < s.turn <= s.fake < s.shoot <= s.end, 'held shot')
    clock = Clock(armed=False)
    for i in range(1, 513):
        resets = (i == s.turn) + (i == s.fake)
        if resets:
            clock = Clock()
        if i == s.shoot:
            clock = notify(clock, duration)
        clock, probe, expired = tick(clock, dt)
        yield Check(i, resets, clock, probe, expired)
        if expired:
            return
    raise ValueError('clock outside sample')


def verify(c):
    slots(c, CHAR, {11: 0xB40680, 23: 0xB40EC0, 25: 0x52EF50, 26: 0xB40A80, 62: 0x484EC0})
    require(indexed(c, 0x5346F4, 10, 0x534774) == 0x52F5AE, '11 anim end')
    instructions(
        c,
        {
            0x485273: 'call 0xb40ec0',
            0x48541B: 'call 0x4ccee0',
            0x4859C3: 'call 0x4e4270',
            0x539DFA: 'push ecx',
            0x539DFB: 'fldz',
            0x539E01: 'fldz',
            0x539E06: 'push 0',
            0x539E34: 'push 0',
            0x53636D: 'fldz',
            0x536373: 'fldz',
            0x536378: 'push 0',
            0x53639C: 'push 0',
            0x537C9B: 'fldz',
            0x537CA1: 'fldz',
            0x537CA6: 'push 0',
            0x537CCE: 'push 0',
            0xB40769: 'cmp eax, dword ptr [edx]',
            0xB40773: 'je 0xb40787',
            0xB40787: 'jmp 0xb40732',
            0xB40789: 'fld dword ptr [ebp + 0x24]',
            0xB40797: 'jne 0xb40857',
            0xB40850: 'call 0xb43e30',
            0xB40858: 'fld dword ptr [ebp + 0x20]',
            0xB4085E: 'movzx ecx, byte ptr [ebp + 0x1c]',
            0xB40864: 'fld dword ptr [ebp + 0x18]',
            0xB4086B: 'fld dword ptr [ebp + 0x14]',
            0xB40885: 'mov edx, dword ptr [eax + 0x68]',
            0xB40888: 'call edx',
            0xB40A97: 'imul eax, eax, 0x58',
            0xB40A9D: 'lea edx, [ecx + eax + 0x114]',
            0xB40ACA: 'cmp edx, dword ptr [ebp - 0x10]',
            0xB40ACD: 'je 0xb40ad4',
            0xB40AD1: 'fstp dword ptr [ebp + 0x18]',
            0xB40ADA: 'fstp dword ptr [eax + 0x40]',
            0xB40C2C: 'mov byte ptr [eax + 0x10], cl',
            0xB40CBC: 'fstp dword ptr [eax + 0x14]',
            0xB40CD1: 'fstp dword ptr [eax + 0x18]',
            0xB40CF2: 'fstp dword ptr [eax + 0x38]',
            0xB40E1E: 'fstp dword ptr [edx + 0x18]',
            0xB40E26: 'fstp dword ptr [eax + 0x38]',
            0xB410D3: 'imul ecx, ecx, 0x58',
            0xB410DC: 'lea eax, [edx + ecx + 0x114]',
            0xB410E3: 'mov dword ptr [ebp - 0x1c], eax',
            0xB410E6: 'fld dword ptr [ebp + 8]',
            0xB410E9: 'fstp dword ptr [ebp - 0x18]',
            0xB410EC: 'fld dword ptr [ebp - 0x18]',
            0xB410FA: 'jne 0xb4152a',
            0xB41106: 'fstp dword ptr [ebp - 0x20]',
            0xB411C5: 'jne 0xb41483',
            0xB411E4: 'fmul dword ptr [ebp - 0x18]',
            0xB411EA: 'fadd dword ptr [ecx + 0x38]',
            0xB411F0: 'fstp dword ptr [edx + 0x38]',
            0xB4127B: 'je 0xb4134b',
            0xB41284: 'mov ecx, dword ptr [eax]',
            0xB41286: 'add ecx, 0x2c',
            0xB41289: 'mov dword ptr [ebp - 0x28], ecx',
            0xB412AF: 'fld dword ptr [ebp - 0x20]',
            0xB412B5: 'fadd dword ptr [eax + 0x40]',
            0xB412CA: 'jne 0xb412ce',
            0xB412D2: 'mov ecx, dword ptr [ebp - 0x24]',
            0xB412DB: 'mov edx, dword ptr [ebp - 0x28]',
            0xB412EA: 'jge 0xb4134b',
            0xB412EC: 'mov edx, dword ptr [ebp - 0x28]',
            0xB412FD: 'fld dword ptr [eax + 0x38]',
            0xB41303: 'fadd dword ptr [ecx + 0x40]',
            0xB41309: 'fld dword ptr [edx]',
            0xB41312: 'jne 0xb41316',
            0xB41314: 'jmp 0xb4134b',
            0xB41344: 'mov edx, dword ptr [eax + 0x64]',
            0xB41347: 'call edx',
            0xB41349: 'jmp 0xb412d2',
            0xB4134E: 'fld dword ptr [eax + 0x38]',
            0xB41354: 'fld dword ptr [ecx + 0xc]',
            0xB4135E: 'jne 0xb4136a',
            0xB41362: 'fstp dword ptr [ebp - 0x18]',
            0xB41365: 'jmp 0xb4147e',
            0xB41373: 'je 0xb4140d',
            0xB41412: 'fstp dword ptr [ecx + 0x40]',
            0xB41418: 'fld dword ptr [edx + 0x38]',
            0xB4141E: 'fsub dword ptr [eax + 0xc]',
            0xB41421: 'fmul dword ptr [ebp - 0x18]',
            0xB41427: 'fld dword ptr [ecx + 0x38]',
            0xB4142A: 'fsub dword ptr [ebp - 0x20]',
            0xB4142D: 'fdivp st(1)',
            0xB4142F: 'fstp dword ptr [ebp - 0x18]',
            0xB4143B: 'fstp dword ptr [edx + 0x38]',
            0xB41443: 'fstp dword ptr [ecx + 0x18]',
            0xB4144F: 'jne 0xb4147e',
            0xB41460: 'push 0x11ed788',
            0xB41479: 'mov eax, dword ptr [edx + 0x64]',
            0xB4147C: 'call eax',
            0xB4147E: 'jmp 0xb41525',
            0xB41495: 'fstp dword ptr [eax + 0x38]',
            0xB414BF: 'fstp dword ptr [ebp - 0x18]',
            0xB414C7: 'fstp dword ptr [ecx + 0x38]',
            0xB41519: 'jmp 0xb411cb',
            0xB41522: 'fstp dword ptr [ebp - 0x18]',
            0xB41525: 'jmp 0xb410ec',
            0x52D7F6: 'cmp dword ptr [eax + 0x4fc], 0',
            0x52D7FD: 'sete cl',
            0x52D805: 'je 0x52d80c',
            0x52D807: 'jmp 0x52ee51',
            0x52F5B4: 'call 0x4e6eb0',
            0x52F6D4: 'call 0x52bc60',
            0x52F76F: 'call 0x52d7c0',
            0x52F7C5: 'call 0x4e64d0',
            0x52F838: 'cmp dword ptr [0x11b6aac], 0',
            0x52F83F: 'je 0x52f84c',
            0x52F96C: 'call 0x4e6960',
            0x4E6617: 'mov byte ptr [edx + 0x700], 0',
            0x4E662B: 'mov byte ptr [eax + 0x700], 0',
            0x4E6867: 'call eax',
            0x4E6886: 'call 0xb3bac0',
            0x4E688E: 'add ecx, 0x448',
            0x4E68A7: 'mov byte ptr [ecx + 0x6cd], 0',
            0x4E7B08: 'call 0x53ec60',
            0x4E7B12: 'je 0x4e7cdf',
            0x4E7B30: 'call edx',
            0x4E7B37: 'je 0x4e7ca8',
            0x4E7CA8: 'push 6',
            0x4E7CAA: 'push 1',
            0x4E7CB2: 'call 0x52cf00',
            0x4E7CCD: 'call edx',
            0x4E7CD5: 'call 0x53a3d0',
        },
    )
    reals(c, {0xB410EF: 0, 0x537CA9: 0.1})
    witnesses(
        c,
        {
            956675: 'a4 ==',
            956678: 'a9 <=',
            956680: '104',
            956806: '984',
            956893: '332',
            956902: '332',
            957003: '88 * j',
            957009: 'v26 =',
            957030: ' - v26',
            957057: 'v27[6]',
            957062: '+ 44',
            957068: 'v27[14] + v27[16]',
            957071: '+ 100',
            957079: 'v27[3]',
            957106: '* v28 /',
            957107: '= v27[3]',
            957108: 'v27[6] = 0',
            957112: '+ 100',
            957122: 'v28 = 0',
            208773: '1792',
            208778: '1792',
            208868: '1741',
        },
    )


def sources(idx, motions, record):
    rows = table('清單', '組號', '份', '採用', 'SAP 段', '幀', '鍵與約幀位')
    active = {}
    for tag in LISTS:
        active[tag] = {}
        for pair in PLAY:
            (m,) = motions[pair]
            options, selected = candidates(idx, tag, m.name)
            require(len(options) == 1 + (pair == FAKE), 'copy counts')
            active[tag][pair] = selected
            for copy, q in enumerate(options, 1):
                key = tag, *pair, copy
                w = setup(pair, q, True)
                keys = tuple(e.name for e in q.events)
                if pair == PIVOT:
                    require(not keys and q.frames == 2, 'pivot frames')
                elif pair == FAKE:
                    require(keys == (('FakeEnd', 'SFakeEnd') if copy == 2 else ('FakeEnd',)), 'fake keys')
                else:
                    require(keys.count('ShootOut') == 1, 'real shot')
                record(
                    'assist-clips',
                    *key,
                    int(q is selected),
                    hx(m.va),
                    q.name,
                    q.key,
                    q.frames,
                    q.rate,
                    PLAY[pair][0],
                    *map(compact, w),
                    csv(keys),
                )
                events = []
                for j, e in enumerate(q.events):
                    frame = q.frames * e.fraction
                    events.append(f'{e.name} {frame:.5g}')
                    record(
                        'assist-keys',
                        *key,
                        j,
                        q.offset + 411 + 69 * j,
                        e.name,
                        e.raw.hex(),
                        number(e.fraction),
                        number(single(frame)),
                        repr(frame / q.rate),
                    )
                rows.append(
                    row(
                        tag,
                        '{}:{}'.format(*pair),
                        copy,
                        int(q is selected),
                        q.key,
                        q.frames,
                        csv(events) or '—',
                    )
                )
    return active, rows


def report(c, idx, motions, book, record, check):
    verify(c)
    active, rows = sources(idx, motions, record)
    results = table('表', '份', 'dt', '過渡', '13', '33 尾', 'FakeEnd', 'SFakeEnd', 'ShootOut', '尾', '步')
    due = table('表', 'dt', '11:2', '11:1', '出手', '片尾', '解秒', '嚴格超過', '步')
    for tag, copy, dt, blend, held in product(LISTS, (1, 2), STEPS, range(2), range(2)):
        q = active[tag].copy()
        if copy == 1:
            q[FAKE] = idx.get(tag, q[FAKE].name)[0]
        key = tag, copy, compact(dt), blend, held
        series = tuple(pushes(q, dt, held=held, blend=blend))
        s = steps(series)
        last = series[-1]
        require(
            (s.shoot is not None) == bool(held) and (s.other is not None) == (copy == 2 and not held),
            'file callback fork',
        )
        record('assist-clock', *key, *s[:4], *last.pair, s.end, number(last.residual))
        for a in series:
            record(
                'assist-remainder',
                *key,
                a.step,
                a.part,
                *a.pair,
                compact(a.dt),
                *map(compact, a.tick[:4]),
                csv(a.atoms),
                csv(a.skipped),
                number(a.residual),
                '{}:{}'.format(*a.new) if a.new else '',
                number(a.start),
            )
        if (
            blend
            and (dt == 0.125 or dt in (0.0625, 0.375) and copy == 2)
            or not blend
            and dt == 0.125
            and copy == 2
            and held
        ):
            results.append(row(*key, *map(display, s[:4]), '{}:{}'.format(*last.pair), s.end))
        if copy != 2 or not held:
            continue
        if dt in (0.125, 0.375):
            require(series[1].new == SHOT and s.turn == s.fake == 1, 'same push')
            if dt == 0.375:
                require(series[1].skipped == ('SFakeEnd', 'AnimEnd'), 'discard stale tail')
            elif blend:
                require(s.shoot == 5 and s.end == (11 if tag == 'M' else 12), 'shot clocks')
        for item in book[13]:
            val = int(item.tag == 'success') * 10000
            for x in checks(s, dt, item.duration):
                now = x.after
                record(
                    'assist-expiry',
                    tag,
                    key[2],
                    blend,
                    val,
                    item.index,
                    number(item.duration),
                    s.turn,
                    s.fake,
                    s.shoot,
                    s.end,
                    x.step,
                    x.resets,
                    int(now.armed),
                    int(now.active),
                    *map(compact, now[2:]),
                    number(x.probe),
                    int(x.expired),
                )
                if x.expired and dt in (0.125, 0.0625, 1 / 60) and blend and not item.index and val:
                    due.append(
                        row(
                            tag,
                            key[2],
                            s.turn,
                            s.fake,
                            s.shoot,
                            s.end,
                            number(item.duration),
                            number(x.probe),
                            x.step,
                        )
                    )
    document(
        'clock',
        '過片尾分剩秒，過 FakeEnd 不分',
        [
            [
                '## 同名也要保留兩份',
                '',
                '接[轉身、配對和 13](assist-turn.md)。給 C 而非繪圖角色，邏輯槽 0，通知開、非循環、偏移零、延遲零。`B40680` 找到同名列不 break；`B40888` 直接交 v26，沒有先排延後列。依[掛組和末份規則](passing-playback.md)採用最後一份；下表也保留另一份當對照。',
                *rows,
                '',
                '`assist-keys` 保留未排序的鍵、比例原四個 bytes、在解出 SAP 內的位移與名義秒。兩份 F 的 `FakeEnd` 差一幀，能改變換段步。',
            ],
            [
                '## 兩種回呼，兩個續點',
                '',
                '步 0 在 `485273` **之後**選 33:17，步 1 才初推。每步先給一份 float dt，照[過渡和跨鍵](passing-notices.md)推進。假設 C+1260 那列空、無打斷、6AAC 關，`52F76F` 查 `52D7C0` 不另換槽。',
                '',
                '1. `B4141E…2F` 在非循環片尾先存 `float((probe−門檻) × 正段秒 / (probe−old))`。設到門檻、停速後 `B4147C` 才回呼。`B41525 → B410EC` 若剩秒正，就在**同一槽**讀新狀態。33:17 兩幀、速率 30、倍率 1.75，dt=.125，首推 probe=3.28125、門檻=.5，剩約 **.10595238**。',
                '2. `11:2` 過渡 0，取剩秒推，已跨末份 M 的 3/10 和 F 的 3/11。`B41347` 送 `FakeEnd`，若 13 有，換 `11:1`。**沒有**按鍵位置切第二份剩秒。它回 `B412D2`，鍵列仍舊，但上界讀槽當下 +56、+64，新段起點 ≤0，後面的 `SFakeEnd` 過不了。`B4134E / 54` 也已重讀新進度和新門檻，`B41362` 清這份秒。`11:1` 下一步才初推。',
                '3. 13 無則先重設出手鐘，還在 `11:2`。`SFakeEnd` 可以通知，**不等於**會呼 `544580`。追至該段片尾，不把片尾 `53EC60` 成立後另問的 v83 當 13，亦不外推後續。兩條本機路都清 +1792，尾部還清 +1741。',
                '',
                '表內「份」只換 `11:2`，1 是刻意改用首份。「過渡」為 `11:1` 是否保留 .1f，0 模擬 +984、+128 不同。`assist-remainder` 的 part 是一步內的第幾次推進；skipped 是**若沿用舊槽**才會多算的鍵或尾。末段片尾剩秒不再向後模擬。',
                *results,
            ],
            [
                '## 時鐘只推一次',
                '',
                '給兩次 `4E2E80` 均成功、沒有別的清鐘。每次在設動作時先重置並置 +1737；**同一步重設兩次，也只在 `4859C3` 加一次**。`ShootOut` 清 +1828，另起 +1738，當步即加一次整 dt，直到嚴格大於解秒。給最後的解為 sector 13 成功列 0，片尾不清此鐘。',
                *due,
                '',
                '`assist-expiry` 對 sector 13 所有解重算，value 僅選正、非正兩類。若先到期就停，表內 end 仍是無其他介入時的片尾。另見[前鍵和計時](assist-series.md)。',
            ],
        ],
        check,
    )
    return active
