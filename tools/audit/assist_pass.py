"""Q to 2 (N=1). Align four clocks at a stated call, not at an assumed common network time."""

from itertools import product
from typing import NamedTuple

import passing_receiver as receiver
import passing_sender as sender
from assist_ball import Ball
from assist_probe import document
from client import instructions, require, row, single, table
from creation_ui import csv, witnesses
from jumper_origin import GOAL
from jumper_pool import nearest
from jumper_route import follow
from opening_pairs import SIX
from opening_probe import compact
from passing_example import FACING, SAMPLES, positions, witness
from passing_finish import finish
from passing_flight import seconds, speed
from passing_intercept import Trial, span, walk, width
from passing_precision import value, word
from passing_probe import CHAR, hx, slots
from passing_ranges import SHORT, route
from passing_selection import relation
from passing_short import bearing, checked, near
from passing_skills import draw, test_limit
from passing_support import bonus, radius
from passing_timing import LISTS, adjusted
from passing_weights import branch, weight
from pick_notices import at, sweep
from steal_clips import candidates
from steal_probe import distance, number
from step_probe import reals
from step_spatial import fmt

TABLES = {
    'assist-lane': 'K x7 player point zoneTeam skipPass skipShot from1 to2 tested result refXZ width',
    'assist-pass': 'K x7 width weightVA limit raw final senderId choice outNo inNo mode first540640 closest distance near3 near28',
    'assist-link': 'fn branch step pc op arg next',
    'assist-schedule': 'sender receiver origin dt T outTime inTime U readU PassOut outEnd first1832 start7 PassIn inEnd firstD',
    'assist-arrival': 'sender receiver origin dt step senderAtoms probe1832 start7 receiverAtoms before heldBefore key prev mid pending flag B1272 B1276 B1320',
}
X7 = (4.05, 3.75)
DT = 0.125
SOURCES = ('一先', '二先', '讀回', '短值')


def rotate(point):
    x, y, z = point
    return z, y, -x


class Lane(NamedTuple):
    basket: float
    width: float
    weight: int
    limit: float
    choice: tuple
    player: int
    gap: float
    near: bool
    prefer: bool  # person present for 540830, not the preference result


def lane(k, x7, record=lambda *_: None):
    """Rotate the six positions *and* C1's facing. F=0, no replay, +104=1 at Q, +104=2 at D."""
    require(k in (1, 2) and x7 in X7, 'two rotated layouts')
    people = {key: rotate(xyz) for key, xyz in positions(0, x7).items()}
    r = {i: distance(p, people[1]) for i, p in people.items()}
    g = {i: distance(p, people[2]) for i, p in people.items()}
    ref = {i: distance(p, GOAL) for i, p in people.items()}
    # 53CA8A: 547E70 is a method on the candidate's character, not C1. The shared
    # width accepted by walk is valid only because 6 and 7 agree in these layouts.
    widths = {i: width(span(k, ref[i], 0, single(0.45))) for i in (6, 7)}
    w = widths[7]
    require(w == widths[6], 'candidate widths differ')
    fn = branch(True, k, 0, r[7])
    _, h = weight(fn, 50, 50, 0, r[7])
    limit, ok = test_limit(h, False, draw(5000))
    require(not ok and people[2] == (6.75, 0, 0), 'retained target')
    trials = []
    for i in SIX:
        team, same = relation(0, False, i < 6, i < 6, i == 1, i == 1)
        trials.append(Trial(i, r[i], single(people[i][0] / r[i]) if r[i] else 0, g[i], 1, ok, team, same))
    scanned = list(walk(k, r[2], trials, w))
    visited = {a.key: why for a, why, _ in scanned}
    require([a.key for a, _, _ in scanned if not (a.team or a.same)] == [6, 7], 'two candidates')
    require(scanned[-1][1:] == ('測試不過', None), '53CED5 failed')
    # 581500 when F=0 compares the manager's +104, not the team.
    find = [(i, i == 2, g[i]) for i in SIX]
    first, reread, human = nearest(find, g)
    d = ref[2]
    require(first == 7 and min(g[i] for i in SIX if i >= 6) > radius(r[2], d, 1), 'empty 1.8')
    for a in trials:
        i = a.key
        record(
            'assist-lane',
            k,
            x7,
            i,
            fmt(people[i]),
            int(i >= 6),
            int(a.team or a.same),
            int(i == 2),
            number(r[i]),
            number(g[i]),
            int(i in visited),
            visited.get(i, ''),
            number(ref[i]),
            number(widths.get(i)),
        )
    _, case = bearing(rotate(FACING), people[2])
    chosen = near(route(k, 50, r[2], 4), 2, 1, case, r[2])
    return Lane(d, w, fn, limit, chosen, first, reread, reread < 3, human is not None)


def support(local, raw):
    # P+64 at B+1288, not the receiver. Both cone results empty, initial +1780 zero.
    _, ok = test_limit(50, False, draw(raw))
    return bonus(False, False, True, ok, 1, local)


class Timing(NamedTuple):
    end_out: int
    out: int
    first: int
    apply: int
    capture: int
    end_in: int
    earliest: int


def schedule(u, dt, origin, send, catch, *, initial=0):
    """Step zero includes 5137E0. No earlier 1832 increment on the direct C2-first arm."""
    require(origin in SOURCES, 'invocation order')
    push = int(origin in SOURCES[:2])
    first = int(origin == '二先')
    t = single(initial)
    for i in range(first, 257):
        done, _, t, _ = receiver.elapsed(True, t, dt, u)
        if done:
            break
    else:
        raise ValueError('pass outside sample')
    take = i + at(catch, 'PassIn')
    end = i + len(catch)
    out = push + at(send, 'PassOut') - 1
    require(out < take <= end, 'PassOut, then PassIn, then end or tie')
    # 7:1 can be at 1:1 after 485273, but the pending 1 must already have been consumed too.
    return Timing(push + len(send) - 1, out, first, i, take, end, max(take + 1, end))


class Frame(NamedTuple):
    step: int
    send: tuple
    probe: float | None
    start: bool
    catch: tuple
    before: Ball
    mid: Ball
    after: Ball


def arrive(s, dt, send, catch, *, initial=0):
    def events(ticks, i):
        return ticks[i].notices if 0 <= i < len(ticks) else ()

    b = Ball(held=2.875)
    t = single(initial)
    for i in range(s.end_in + 1):
        old = b
        a = events(send, i - s.end_out + len(send) - 1)
        y = events(catch, i - s.apply - 1)
        if 'PassOut' in a:
            b = b.queue(4)
        if 'PassIn' in y:
            b = b.catch(2)
        probe = None
        if s.first <= i <= s.apply:
            t = probe = single(t + single(dt))
        end = b.advance(dt)
        yield Frame(i, a, probe, i == s.apply, y, old, b, end)
        b = end


def handoffs(c):
    for local, count in product(range(2), range(2)):
        take = {0x49DFB2}
        if not local:
            take.add(0x49E23D)
        elif not count:
            take.add(0x49E270)
        label = f'0/{local}/{count}'
        path = tuple(follow(c.asm(0x49DF50), 0x49DF50, 0x49E49C, take))
        pcs = {p for p, *_ in path}
        expected = sender.effect(0, local)
        require(
            tuple(p if p in pcs else None for p in (0x49E38F, 0x49E431, 0x49E490)) == expected
            and (0x49E2AA in pcs) == bool(count and local),
            '+603 and sender',
        )
        yield 0x49DF50, label, path
    for fn, start, stop, take, expected in (
        (
            0x516750,
            0x516994,
            0x51860A,
            {0x51699B, 0x516A0E, 0x516A9C, 0x516B18, 0x516B8C, 0x516C00, 0x516C2F, 0x516CF4},
            (),
        ),
        (
            0x51A3E0,
            0x51A414,
            0x51AB9E,
            {0x51A46A, 0x51A524, 0x51A690, 0x51A7D6, 0x51A893, 0x51AA0E, 0x51AAEC},
            (0x51AB8C, 0x51AB99),
        ),
        (0x49E4B0, 0x49E4B0, 0x49E65A, set(), (0x49E4FD, 0x49E505, 0x49E593, 0x49E5AB)),
        (
            0x51AFC0,
            0x51AFC0,
            0x51B38A,
            {0x51AFFC, 0x51B034, 0x51B192, 0x51B264},
            (0x51B022, 0x51B25D, 0x51B353, 0x51B368),
        ),
    ):
        path = tuple(follow(c.asm(fn), start, stop, take))
        require(tuple(p for p, op, *_ in path if op == 'call') == expected, '7:1 branches')
        if fn == 0x516750:
            require(0x516CE9 in {p for p, *_ in path}, 'pending 1')
        yield fn, '7:1', path


def verify(c):
    slots(c, CHAR, {124: 0x516750, 125: 0x518D60, 99: 0x49B900})
    instructions(
        c,
        {
            0x4A656E: 'call 0x53c7a0',
            0x53C897: 'call 0x57b3c0',
            0x53C89C: 'mov dword ptr [ebp - 0x1c], eax',
            0x53C8A8: 'call 0x57b3e0',
            0x53C8AD: 'mov dword ptr [ebp - 0x1c], eax',
            0x53CA87: 'mov edx, dword ptr [ebp - 0x1c]',
            0x53CA8A: 'mov ecx, dword ptr [edx + 0x28]',
            0x53CA8D: 'call 0x547e70',
            0x547E76: 'mov dword ptr [ebp - 0x14], ecx',
            0x547EA1: 'cmp dword ptr [ebp - 0x10], 1',
            0x547EA5: 'jne 0x547f6a',
            0x547EB0: 'mov eax, dword ptr [ebp - 0x14]',
            0x547EB3: 'add eax, 0x4bc',
            0x547ECD: 'mov ecx, dword ptr [ebp - 0x14]',
            0x547ED0: 'mov edx, dword ptr [ecx + 0x5cc]',
            0x547ED6: 'add edx, 0x164',
            0x547EF4: 'call 0x53a560',
            0x547EF9: 'fstp dword ptr [ebp - 4]',
            0x547EFF: 'fcomp qword ptr [0x107ab28]',
            0x547F0A: 'jne 0x547f55',
            0x4A80CE: 'call 0x534cf0',
            0x4A811C: 'call 0x534cf0',
            0x4A812B: 'fld dword ptr [ebp - 0x10]',
            0x4A812E: 'fadd dword ptr [ebp - 0x18]',
            0x4A8131: 'fsub dword ptr [ebp - 0x14]',
            0x4A8134: 'fstp dword ptr [ebp - 0x30]',
            0x4A817A: 'fld dword ptr [ebp - 0x30]',
            0x4A81BC: 'call 0x5137e0',
            0x514474: 'mov edx, dword ptr [ebp + 0x3c]',
            0x514479: 'fld dword ptr [ebp + 0x28]',
            0x51447F: 'mov eax, dword ptr [ebp + 0x14]',
            0x51448F: 'mov eax, dword ptr [edx]',
            0x514492: 'movzx ecx, byte ptr [ebp + 0xc]',
            0x5144AB: 'mov eax, dword ptr [edx + 0x1f0]',
            0x5144B1: 'call eax',
            0x5144E3: 'mov dword ptr [edx + 0x5dc], ecx',
            0x5144FB: 'mov byte ptr [edx + 0x5e5], cl',
            0x514501: 'push 0',
            0x514509: 'call 0x49df50',
            0x49DFA2: 'mov ecx, dword ptr [ebp + 8]',
            0x49DFAB: 'cmp dword ptr [ebp - 0x108], 0',
            0x49DFB2: 'je 0x49e229',
            0x49E233: 'call 0x5813c0',
            0x49E23D: 'je 0x49e391',
            0x49E243: 'cmp dword ptr [0x11b6aec], 0',
            0x49E24A: 'je 0x49e2b0',
            0x49E24C: 'call 0x549960',
            0x49E25D: 'mov ecx, dword ptr [eax + 0xe20]',
            0x49E270: 'je 0x49e2b0',
            0x49E272: 'call 0x549960',
            0x49E283: 'mov eax, dword ptr [edx + 4]',
            0x49E293: 'je 0x49e2b0',
            0x49E29B: 'mov dl, byte ptr [ecx + 0x25b]',
            0x49E2A1: 'add dl, 1',
            0x49E2AA: 'mov byte ptr [eax + 0x25b], dl',
            0x49E38C: 'mov eax, dword ptr [edx + 0x78]',
            0x49E38F: 'call eax',
            0x49E431: 'call eax',
            0x49E490: 'call 0x5493e0',
            0xA26314: 'cmp dword ptr [eax + 0x458], 0',
            0xA2631B: 'jne 0xa2633a',
            0xA26348: 'mov edx, dword ptr [ecx + 0x400]',
            0xA26352: 'call 0x581290',
            0xA2635C: 'je 0xa26363',
            0xA26379: 'call 0x549600',
            0xA16869: 'call eax',
            0xA18EA5: 'call 0x5137e0',
            0xA16A70: 'call eax',
            0xA16EEA: 'call eax',
            0x516807: 'mov dword ptr [ecx + 0x590], edx',
            0x516813: 'mov byte ptr [eax + 0x68e], 1',
            0x516823: 'fstp dword ptr [ecx + 0x670]',
            0x51685A: 'mov dword ptr [edx + 0x690], eax',
            0x516869: 'mov dword ptr [ecx + 0x644], edx',
            0x5168C8: 'call 0x534cf0',
            0x516994: 'movzx ecx, byte ptr [ebp + 0xc]',
            0x516BFD: 'cmp ecx, 0x33',
            0x516C21: 'cmp dword ptr [ebp + 0x14], 0',
            0x516C25: 'jle 0x516d72',
            0x516C2B: 'cmp dword ptr [ebp + 0x1c], 3',
            0x516C2F: 'jne 0x516cd3',
            0x516CD9: 'mov dword ptr [eax + 0x5ec], 7',
            0x516CE9: 'mov byte ptr [ecx + 0x5f0], 1',
            0x516CF0: 'cmp dword ptr [ebp + 0x14], 5',
            0x516CF4: 'jle 0x516d6d',
            0x516D6D: 'jmp 0x516e80',
            0x516DA7: 'call 0x540640',
            0x516E80: 'jmp 0x51860a',
            0x54072B: 'cmp dword ptr [ebp + 0x18], 0',
            0x540786: 'mov byte ptr [edx + 0x251], cl',
            0x5407A7: 'cmp dword ptr [ebp + 0x18], 0',
            0x540801: 'mov byte ptr [ecx + 0x25e], al',
            0x485273: 'call 0xb40ec0',
            0x48541B: 'call 0x4ccee0',
            0x485451: 'call 0x4ce150',
            0x4854AD: 'call 0x4ccee0',
            0x4854E3: 'call 0x4ce150',
            0x4859C3: 'call 0x4e4270',
            0x4859E7: 'call 0x51a3e0',
            0x51A414: 'movzx ecx, byte ptr [eax + 0x68e]',
            0x51A438: 'fstp dword ptr [eax + 0x728]',
            0x51A450: 'fld dword ptr [edx + 0x670]',
            0x51A45D: 'jp 0x51ab9e',
            0x51A46A: 'je 0x51a4b5',
            0x51A4BB: 'mov byte ptr [edx + 0x68e], 0',
            0x51AAEC: 'jne 0x51ab6b',
            0x51AB8C: 'call 0x52cf00',
            0x51AB91: 'push 1',
            0x51AB99: 'call 0x49e4b0',
            0x49E593: 'call eax',
            0x49E595: 'cmp dword ptr [ebp + 8], 1',
            0x49E599: 'jne 0x49e5bc',
            0x49E5AB: 'call 0x5493e0',
            0x49E5B7: 'jmp 0x49e65a',
            0x49E63C: 'call eax',
            0x52FF12: 'call 0x480650',
            0x52FE1E: 'mov byte ptr [ecx + 0x540], 1',
            0x52FE76: 'call eax',
            0x5198BC: 'call 0x4d6650',
            0x4D6A21: 'push 1',
            0x4D6A2F: 'call 0x480650',
            0x4D6A40: 'cmp dword ptr [ecx + 0x80], 9',
            0x4D6A47: 'je 0x4d6a84',
            0x4D6A61: 'mov eax, dword ptr [eax + 0x504]',
            0x4D6A67: 'mov dword ptr [edx + 0x508], eax',
            0x4D6A7E: 'mov dword ptr [edx + 0x504], ecx',
            0x5198F3: 'call 0x57b2b0',
            0x5199EA: 'call 0x53a560',
            0x519B5A: 'call 0x4cc2f0',
            0x519B8C: 'call 0x4cc2f0',
            0x519BE9: 'call 0x57b2b0',
            0x519C05: 'jne 0x519ced',
            0x519C46: 'call 0x4cbf20',
            0x519CD6: 'call eax',
            0x519CDE: 'mov dword ptr [ecx + 0x6f4], 2',
            0x519E3D: 'mov byte ptr [ecx + 0x898], 1',
            0x51B031: 'cmp edx, 3',
            0x51B18F: 'cmp edx, 4',
            0x51B25D: 'call edx',
            0x51B343: 'cmp dword ptr [ecx + 0x5a4], 1',
            0x51B34C: 'push 1',
            0x51B34E: 'push 1',
            0x51B353: 'call 0x52cf00',
            0x51B368: 'call edx',
            0x4CCEF2: 'cmp dword ptr [ecx + 0x4f8], 1',
            0x4CCEF9: 'jne 0x4cd03d',
            0x581509: 'cmp dword ptr [0x11b69a8], 0',
            0x58154A: 'and eax, 0x27',
            0x581558: 'cmp dword ptr [ebp - 4], 0x10',
            0x58155C: 'jne 0x581573',
            0x581579: 'mov ecx, dword ptr [edx + 0x68]',
            0x58157E: 'cmp ecx, dword ptr [eax]',
            0x4C1B55: 'push 0',
            0x4C1B58: 'fld dword ptr [0x107e6f0]',
            0x4C1B74: 'call 0x53ad80',
            0x4C1C19: 'fld dword ptr [0x107e6f4]',
            0x4C1C22: 'push 1',
            0x4C1C25: 'fld dword ptr [0x107e41c]',
            0x4C1C41: 'call 0x53ad80',
            0x53AE74: 'call 0x581500',
            0x53AF74: 'call 0x57b2b0',
            0x53AFD9: 'call 0x53a560',
            0x53B007: 'fld dword ptr [ebp - 0x48]',
            0x53B00A: 'fld dword ptr [ebp + 0xc]',
            0x53B011: 'test ah, 0x41',
            0x53B014: 'jne 0x53b01b',
            0x53B016: 'mov eax, dword ptr [ebp - 0x20]',
            0x53B01B: 'xor eax, eax',
        },
    )
    reals(c, {0x4C1B58: 1.8, 0x4C1C19: -1, 0x4C1C25: 3})
    witnesses(
        c,
        {
            165905: '4E4270',
            165907: '51A3E0',
            175483: '5813C0',
            175489: '603',
            175559: 'a2 != 1',
            227700: '496',
            227706: 'a10',
            227712: '49DF50',
            228713: '1424',
            228715: '1648',
            228724: '7, a3',
            228795: '51:',
            228799: 'a5 <= 0',
            228805: '540640',
            228847: '1520',
            230019: '1780',
            230037: '1780',
            230478: '1832',
            230479: '1648',
            230663: '49E4B0',
            230820: '1, 1',
            244959: '581500',
            245004: 'a3 >',
            245837: 'sub_547E70(*((_DWORD *)i + 10))',
            251549: '+ 356)',
            251552: '+ 1212)',
            281843: '104',
        },
    )


def report(c, idx, motions, pairs, launches, times, record, check):
    verify(c)
    for fn, label, path in handoffs(c):
        for i, (p, op, arg, nxt) in enumerate(path, 1):
            if op.startswith('j') or op == 'call' or p in (0x49E2AA, 0x516CE9, 0x51A438, 0x51AB91):
                record('assist-link', hx(fn), label, i, hx(p), op, arg, hx(nxt))
    label = '只改測試'
    key, d, chosen = witness(label, *SAMPLES[label], pairs, lambda *_: None)
    require(
        (key, d) == (2, 6.75) and sorted(launches)[82] == (2, 2, 1, chosen) and chosen.pc == 0x4A81BC,
        'passing id 83',
    )
    require(
        receiver.play(1, False, True) == (False, 1, 1) and finish(7, 1, 1, False, 0)[2:] == (1, 1, 99, 1),
        '7:1 standing',
    )
    positions_table = table('K', '7 的 X', '寬', '權重', '測試線', '2 到 7', '查 3', '查 2.8')
    layouts = {}
    for k, x in product((2, 1), X7):
        a = lane(k, x, record)
        checked(pairs, SHORT, a.choice)
        (b,) = sender.steps(k, 2, 1, a.choice.motion)
        require(
            a.choice == chosen
            and (b.send, b.mode, b.value) == (0x514509, 0, 1)
            and receiver.pending(k, 2, 1, b.no, None) == 1,
            'same launch',
        )
        require((a.player, a.near, a.prefer) == (7, x == 4.05, x == 4.05), 'marginal distances')
        record(
            'assist-pass',
            k,
            x,
            number(a.width),
            hx(a.weight),
            number(a.limit),
            5000,
            key,
            83 if k == 2 else None,
            hx(chosen.pc),
            b.no,
            b.value,
            b.mode,
            0,
            a.player,
            number(a.gap),
            int(a.near),
            int(a.prefer),
        )
        positions_table.append(
            row(k, x, number(a.width), hx(a.weight), number(a.limit), number(a.gap), int(a.near), int(a.prefer))
        )
        layouts[k, x] = a
    plans = {}
    rows = table('兩表', '入口', 'dt', 'U 讀值', '出', '首加', '套 7', '入', '尾', '最早 D')
    for g, h, origin, dt in product(LISTS, LISTS, SOURCES, (DT, 0.1, 0.0625, 1 / 60)):
        (out,), (take,) = times[9, 51, g], times[7, 1, g]
        total = seconds(d, speed(SHORT, 2, 50, 0, False))
        u = adjusted(total, 0, out.returned, take.returned)
        limit = value(word(u)) if origin == '短值' else u
        _, send = sweep(candidates(idx, g, motions[9, 51][0].name)[1], True, dt)
        _, catch = sweep(candidates(idx, h, motions[7, 1][0].name)[1], True, dt)
        s = schedule(limit, dt, origin, send, catch)
        args = g, h, origin, compact(dt)
        record(
            'assist-schedule',
            *args,
            *map(compact, (total, out.returned, take.returned, u, limit)),
            s.out,
            s.end_out,
            *s[2:],
        )
        path = tuple(arrive(s, dt, send, catch))
        plans[g, h, origin, dt] = s, path
        a = path[s.capture]
        require(
            a.mid.keys == (2, 1, 4, 1, (1,))
            and a.after.keys == (2, 1, 1, 4, ())
            and a.after.held == single(dt)
            and a.after.flag,
            'delivery boundary',
        )
        require(all(y.start == (y.probe > limit) for y in path if y.probe is not None), 'clock check')
        for x in path:
            mid = x.mid.keys
            record(
                'assist-arrival',
                *args,
                x.step,
                csv(x.send),
                number(x.probe),
                int(x.start),
                csv(x.catch),
                x.before.keys.state,
                x.before.held,
                mid.key,
                mid.prev,
                mid.state,
                csv(mid.pending),
                int(x.mid.flag),
                x.after.keys.state,
                x.after.keys.backup,
                x.after.held,
            )
        if (
            dt == DT
            and g == h
            or dt == 0.1
            and g == h == 'M'
            and origin in SOURCES[2:]
            or dt == 0.0625
            and origin == '讀回'
            and g == 'M'
        ):
            rows.append(
                row(
                    g + h,
                    origin,
                    compact(dt),
                    compact(limit),
                    s.out,
                    s.first,
                    s.apply,
                    s.capture,
                    s.end_in,
                    s.earliest,
                )
            )
    document(
        'pass',
        '原目標接到：7:1 片尾已是 1:1，這一步還不能投',
        [
            [
                '## 沿用 1 傳 2，將球場轉九十度',
                '',
                '從[六人例](passing-example.md)的「只改測試」取 **id 83**。把位置與傳者朝向同作 `(X,Z)→(Z,−X)`，故 1 在原點，2 在 `(6.75,0,0)`，7 在 X=4.05、Z=0。另給 L+356 與選解目標都為 `(10.5,2.9,0)`，正側。另一組只將 7 放在 X=3.75。',
                '',
                '給 ℓ=4、型 2、6049 開、兩項能力 50、額外量 0，F=0、非回放。`53CED5` 以偶數測 raw=5000，兩種 K 都沒換人。K=1 另給同樣的 Q 入口與型，重算[距離支](passing-ranges.md)、寬度和權重；**不是**從 K=2 的 id 直接改欄。',
                '',
                '`53CA87…8D` 取正在掃的 P+40 交 `547E70`，不是傳者。`assist-lane.refXZ` 是各人到 L+356 的平面長；`width` 只列實際走到的 6、7。K=1 時這兩人各距約 7.8、6.45（或 6.75），都 <8。取各自 +1168=.45f，故[寬度](passing-intercept.md)也和 K=2 一樣。',
                *positions_table,
                '',
                '* `518D60` 查傳者三軸距 6.75、接者到 L 平面距 3.75，兩次找人用 1.8f。最近異隊者 7 在圈外，故查前鍵，給 P+64=50、偶、raw=16383 過，`519CDE` 寫 **2**；16384 已不過。',
                '* 改在 2 的本機查出手，`53AD80` 引數 a4=1 的 `581500` 在這裡只排 +104 的 2。最近仍是 7；重取後距離恰 3 不算在內。a4=0 的 1.8f 即使不先限方向也沒人。座標是各讀點給值，並未模擬跑位。',
            ],
            [
                '## 先傳 U，再排 7:1',
                '',
                '`4A81BC → 5137E0`。`5144B1` 先交 C2.v124：`9,51,1,1,U,2`。`5168C8` 問的是 **7:51**，不是以下的實播。正 N、型 2，`516CE9` 待播號 1，略過 `516DA7 → 540640`，不在此加 593/606。',
                '',
                '再 `514509 → 49DF50(0)`。1 在本機、6AEC 與計次開、T 在，`49E2AA` 加 **603**，早於 `49E38F` 的 v30。`assist-link` 分支標成 0/本機/計次，另列 7:1 的四段。計次關給 S+3616=0，v30 仍可問。',
                '',
                '`4859E7 → 51A3E0` 的 +1832 另給從零起，嚴格超過 U 才換 `7:1`，6A28 關。`51AB99 → 49E4B0(1)` 會播和排 J，**不問 v31**。取兩段各 .1f 過渡。',
                '',
                '步 0 是各端自己的 `5137E0`，兩表依序是傳者、接者。1 按 Q：在該步 C1 槽推進後，分「一先」「二先」。另端已套 [1003](passing-queue.md)：第 0 步 `A16869` 處理，早於兩人的推進；「讀回」保留 float，「短值」另測 6A68 開。U 的兩次查時都用傳者表，接者真正播段卻用自己的表。',
                *rows,
                '',
                'M 的 U 是 0.6000000238418579。dt=.1 時第六加正好相等，短值為 0.599853515625，會早一步套用。套用當步已過 `485273`，不倒填這一步的播放。',
            ],
            [
                '## 換了人，還沒換球狀態',
                '',
                '給階段 1、無方向、無插入列。`PassOut` 排 4，`PassIn` 置旗換鍵、排 1。`7:1` 片尾 `51B353` 已交 `1:1`；若與接球同輪，這時球仍是 4，`4CCEF9` 跳開站姿持球支。`A16EEA` 再消化 1，下一步才有兩項條件。若片尾較晚，片尾那步已可能兩項都過。這裡的最早 D 限[本文站姿支](assist-shot.md)，不概括其他輸入。',
                '',
                '`assist-arrival` 起球 1/2、鍵 1/3、秒 2.875。mid 是角色更新後、球更新前。各端時間不對齊；以下先用接者端讀回，再按[投籃兩次選解](assist-aim.md)與[逐步表](assist-series.md)聯查。',
            ],
        ],
        check,
    )
    return layouts, plans
