"""Finite hypothetical rerolls. No game files, PE parser, packages, generated tables, RNG or time source."""

from dataclasses import replace
from decimal import Decimal
from itertools import product
from struct import pack
from unittest import TestCase

import retry_award as award
import retry_ball as ball
import retry_cache as cache
import retry_claim as claim
import retry_clock as clocks
import retry_due as due
import retry_gate as gate
import retry_host as host
import retry_notices as notes
import retry_play as play
import retry_reach as reach
import retry_score as score
import retry_select as choice
import retry_sounds as sounds
import retry_view as visual
from block_retry import Ready
from client import single as f
from jumper_ball import DT
from jumper_expiry import HIT, MISS
from passing_ranges import neighbor
from retry_probe import OLD, PAIR, STAND
from solutions import Segment, Solution
from step_spatial import ZERO
from timelines import Clip, Event


# Chosen for exact binary boundaries, not copies of shipped trajectories.
def clip(frames=36, keys=(('ShootOut', 15), ('SnLanding', 18))):
    events = tuple(Event(pack('<f', i / frames), name, f(i / frames)) for name, i in keys)
    return Clip('fixture', 1, 40, 'example', b'', 30, frames, b'', events)


def piece():
    return play.Piece(
        clip(),
        (-9.25, 3, 0.125),
        3,
        (-0.25, 3.25, 0.5),
        {10: play.Block(7, 7, 8, 12), 13: play.Block(6, 7, 7, 12)},
    )


def solution(tag='success', t='.75', index=0):
    length = Decimal(t)
    coeff = tuple(map(Decimal, (0, 1, 8, -4, 4, 2, 0, 0, 0)))
    q = Segment(length, length, f(length), Decimal(0), (9, 2, 0), coeff)
    return Solution(index, tag, index, False, length, (8, 2, 0), (q,), Decimal(0), (10, 3, 0), (-1, 1, 0))


def pool():
    return {
        0: (solution('fail', '.0625'),),
        3: tuple(solution(tag, str(0.75 + i / 16), i) for tag in ('success', 'fail') for i in range(5)),
    }


def shot(*args, raw=0, i=0, **kw):
    b = pool()
    return clocks.timeline(b, 'M', piece(), choice.offer(piece(), b, raw, i), *args, **kw)


class SlotTests(TestCase):
    def test_direct(self):
        self.assertEqual(play.marks(play.trace(clip(), 'C')[1]), (4, 5, 10))

    def test_d_transition(self):
        w, t = play.trace(clip(), 'D')
        self.assertEqual(w.start, f(-1 / 36))
        self.assertEqual(play.marks(t), (5, 6, 11))

    def test_without_previous(self):
        self.assertEqual(play.trace(clip(), 'C'), play.trace(clip(), 'D', False))

    def test_given_blend(self):
        self.assertEqual(play.trace(clip(), 'C', blend=0.9), play.trace(clip(), 'D', blend=0))
        self.assertNotEqual(play.trace(clip(), 'D', blend=0.9), play.trace(clip(), 'D'))

    def test_unsupported_actor(self):
        with self.assertRaises(ValueError):
            play.trace(clip(), 'V')

    def test_missing_landing(self):
        with self.assertRaises(ValueError):
            play.marks(play.trace(clip(keys=(('ShootOut', 10),)), 'C')[1])

    def test_adjacent_history(self):
        code = []
        for i, (j, off) in enumerate(
            zip((0, 4, 12, 13, 32, 36, 40, 48), (1496, 1500, 1508, 1509, 1360, 1364, 1368, None), strict=True)
        ):
            addr = 0x49BF66 + i * 8
            ty, reg = ('byte', 'cl') if j in (12, 13) else ('dword', 'edx')
            load = 'fldz', ''
            if off is not None:
                load = 'mov', f'{reg}, {ty} ptr [eax + {hex(off)}]'
            code.append((addr, *load))
            dest = f'{ty} ptr [ebp - {hex(0x54 - j)}]'
            code.append((addr + 4, 'mov' if off else 'fstp', dest + (f', {reg}' if off else '')))
        rows = list(play.history(code))
        self.assertEqual(
            [z[4] for z in rows], ['C1496', 'C1500', 'C1508', 'C1509', 'B1360', 'B1364', 'B1368', '零']
        )
        self.assertEqual(rows[2][2:4], (6888, 1))
        with self.assertRaises(ValueError):
            list(play.history(code[:-1]))

    def test_end_changes_with_length(self):
        self.assertEqual(play.marks(play.trace(clip(60), 'C')[1])[-1], 16)


class OfferTests(TestCase):
    def test_uses_updated_position(self):
        a = choice.ask(piece())
        self.assertEqual(a.near, 2)
        self.assertIsNone(a.remainder)
        self.assertEqual(a.prefer, 0)

    def test_recheck_strict(self):
        self.assertEqual(choice.ask(piece(), raw=3, reread=f(2.8)).prefer, 1)
        self.assertEqual(choice.ask(piece(), reread=neighbor(2.8, -1)).near, 2)

    def test_discard_after_draw(self):
        a = choice.ask(piece(), 6, 3, reread=3)
        self.assertEqual((a.near, a.remainder, a.prefer), (None, 3, 0))

    def test_missing_draw(self):
        with self.assertRaises(ValueError):
            choice.ask(piece(), reread=3)

    def test_further_than_eight(self):
        a = choice.ask(piece()._replace(position=(0, 0, 0)))
        self.assertEqual((a.near, a.remainder, a.prefer), (None, None, 0))

    def test_positive(self):
        q = choice.offer(piece(), pool(), 0, 12, token=19)
        self.assertEqual(q.key, (19, 3, 2))
        self.assertFalse(q.marked)

    def test_untransmitted_height(self):
        self.assertEqual(choice.offer(piece(), pool()).position, (-9.25, 0, 0.125))

    def test_short(self):
        a = piece()._replace(position=(-9.251, 1, 0))
        self.assertNotEqual(choice.offer(a, pool()).position, choice.offer(a, pool(), short=True).position)

    def test_reversal(self):
        for raw, odd, token in ((0, True, 0), (32767, True, 10000), (0, False, 10000), (32767, False, 0)):
            self.assertEqual(choice.offer(piece(), pool(), raw, odd=odd).token, token)

    def test_floor_is_not_default(self):
        a = list(choice.odds(3.75, False, 0, False))
        self.assertEqual(a[0][3:6], (18522, 0, 18521))
        self.assertEqual([t[-2] for t in a], [1, 1, 0])

    def test_preference_does_not_create_air(self):
        self.assertEqual(choice.offer(piece(), pool(), 32767, 8, mode=1).key, (0, 3, 3))

    def test_choice_range(self):
        with self.assertRaises(ValueError):
            choice.offer(piece(), pool(), 0, 32768)

    def test_round_before_add(self):
        t = 0.782675
        self.assertEqual(choice.limit(t), f(f(t) + f(0.1)))
        self.assertNotEqual(choice.limit(t), f(t + 0.1))


class LocalTests(TestCase):
    def test_defender(self):
        q = notes.side(7, flag=True)
        self.assertEqual(q.in89, 0x4F4431)
        self.assertTrue(q.record)
        self.assertFalse(q.reset or q.shoot or q.extra or q.attempt)

    def test_shooter(self):
        q = notes.side(2)
        self.assertFalse(q.record or q.extra)
        self.assertTrue(q.reset and q.shoot and q.attempt and q.detail)

    def test_unrelated(self):
        self.assertFalse(any(notes.side(8, flag=True)))

    def test_replay(self):
        for me in (2, 7):
            self.assertFalse(any(notes.side(me, replay=True, flag=True)))

    def test_relookup(self):
        q = notes.side(2, found=False)
        self.assertFalse(q.reset)
        self.assertTrue(q.actor and q.shoot)

    def test_extra(self):
        for k, flag in product((1, 2), range(2)):
            self.assertEqual(notes.side(2, k=k, flag=flag).extra, k == 2 and flag)

    def test_other_flags(self):
        a = notes.side(7, f=16, manager=1, p944=1)
        self.assertTrue(a.actor and a.shoot)
        self.assertFalse(a.attempt or a.detail)
        self.assertTrue(notes.side(7, f=16, manager=1, p944=1, value=5).attempt)


class TimeTests(TestCase):
    def test_guard_after(self):
        a = clocks.schedule(piece(), 10)
        self.assertEqual((a.first_push, a.release, a.landing, a.end), (8, 11, 12, 17))
        self.assertEqual((a.actor(7), a.actor(8), a.actor(16), a.actor(17)), (OLD, PAIR, PAIR, STAND))

    def test_guard_before(self):
        a = clocks.schedule(piece(), 10, first=7)
        self.assertEqual((a.actor(7), a.release, a.end), (PAIR, 10, 16))

    def test_thirteen(self):
        a = clocks.schedule(piece(), 13, first=7)
        self.assertEqual(a.release, 9)
        self.assertEqual(a.guard.end, 12)
        self.assertEqual(a.seventh(7), 'BlockOut,BlockOk')

    def test_schedule_stores_pushes(self):
        a = clocks.schedule(piece(), 10, dt=DT / 2)
        self.assertEqual((a.release, a.landing, a.end), (15, 17, 26))

    def test_unsupported_first(self):
        with self.assertRaises(ValueError):
            clocks.schedule(piece(), 10, 8)

    def test_prepared_unmarked(self):
        a = shot(None, old=Ready((1, 0, 1), 3, 3, 0))
        self.assertFalse(a.copied.marked)
        self.assertEqual(a.copied.token, 3)
        self.assertEqual(a.item.tag, 'success')
        self.assertEqual(a.expiry.decision.site, MISS)

    def test_before_in(self):
        a = shot(7)
        self.assertTrue(a.at(7).entered and a.at(7).marked)
        self.assertEqual(a.copied.key, (10000, 3, 0))
        self.assertEqual(a.at(7).saved.key, (0, 0, 0))
        self.assertTrue(a.at(7).saved.marked)

    def test_before_shoot(self):
        a = shot(11)
        self.assertTrue(a.at(11).marked)
        self.assertFalse(a.at(11).saved.marked)
        self.assertEqual(a.at(11).saved.key, (10000, 3, 0))
        self.assertEqual(a.copied.key, (0, 0, 0))
        self.assertEqual(a.expiry.decision.points, 0)

    def test_after_shoot(self):
        a = shot(12)
        self.assertEqual(a.expiry.step, 12)
        self.assertTrue(a.expiry.marked)
        self.assertEqual(a.expiry.decision.reason, '2024')
        self.assertIsNone(a.expiry.decision.site)
        self.assertIsNone(a.expiry.decision.request)

    def test_no_followup(self):
        a = shot(12)
        self.assertFalse(a.expiry.clock.active or a.expiry.saved.marked)
        for w in a.frames:
            if w.step > 12:
                self.assertIsNone(w.probe)
                self.assertIsNone(w.decision)
                self.assertEqual(w.saved.token, 10000)

    def test_after_expiry(self):
        a = shot(13)
        self.assertEqual(a.expiry.decision.request, 2)
        self.assertTrue(a.at(26).saved.marked)

    def test_residue(self):
        q = clocks.residue(choice.offer(piece(), pool()))
        self.assertFalse(q.marked)
        self.assertEqual(q.key, (10000, 3, 0))
        a = shot(12, raw=32767, old=q)
        self.assertEqual(a.item.tag, 'success')
        self.assertEqual(a.expiry.decision.reason, '2024')
        self.assertEqual(a.expiry.saved.key, (0, 3, 0))

    def test_sweep_valid_late_window(self):
        q = Ready(ZERO, 10000, 3, 1)
        for j in range(3, 25):
            a = shot(j, raw=32767, old=q)
            self.assertEqual(a.expiry.decision.site is None, a.time.release < j <= a.expiry.step)

    def test_new_value_not_a_relookup(self):
        q = Ready(ZERO, 10000, 3, 1)
        a = shot(8, raw=32767, old=q)
        self.assertEqual((a.item.index, a.expiry.step, a.expiry.decision.site), (1, 18, HIT))

    def test_bad_index(self):
        with self.assertRaises(ValueError):
            shot(9, old=Ready(ZERO, 1, 3, 99))

    def test_bad_time(self):
        for j in (-1, 0, 27):
            with self.assertRaises(ValueError):
                shot(j)

    def test_short_horizon(self):
        with self.assertRaises(ValueError):
            shot(last=11)

    def test_step_bounds(self):
        a = shot()
        for j in (6, 27):
            with self.assertRaises(ValueError):
                a.at(j)

    def test_negative_claim(self):
        a = shot(raw=32767)
        self.assertEqual(
            (a.expiry.decision.site, a.expiry.decision.points, a.expiry.decision.request), (MISS, 0, 2)
        )

    def test_equal_zero_is_distinct(self):
        a = shot(raw=32767, reference=0)
        self.assertEqual(a.item.tag, 'fail')
        self.assertEqual(a.expiry.decision.points, 2)

    def test_two_elapsed_fields(self):
        a = shot()
        self.assertEqual(a.at(10).clock[2:5], (0.375, 0.375, 0.375))
        self.assertEqual(a.at(11).clock[2:5], (0.375, 0, 0.125))
        self.assertEqual(a.at(17).clock[2:], (0, 0, 0, 0))
        self.assertEqual(a.at(17).probe, 0.875)
        self.assertEqual(a.time.mark(a.expiry.step), 'AnimEnd')

    def test_prepared_comparison(self):
        b = shot(7)
        self.assertNotEqual(shot(3).at(7).entered, b.at(7).entered)
        self.assertEqual(b.frames[1:], shot(3).frames[1:])

    def test_fixture_cases(self):
        rows = dict(clocks.cases(dict.fromkeys('MF', piece()), pool()))
        self.assertEqual(len(rows), 24)
        self.assertEqual(sum(q.expiry.decision.reason == '2024' for q in rows.values()), 3)

    def test_strict(self):
        e = list(due.edges(0.15))
        self.assertEqual([z[5] for z in e], [0, 0, 1])
        self.assertEqual(e[1][0], '0.25')
        self.assertEqual(clocks.lengths(solution(t='.15'), 0.125), (3, 0.375))

    def test_bad_dt(self):
        with self.assertRaises(ValueError):
            clocks.lengths(solution(), 0)

    def test_stepping_limit(self):
        with self.assertRaises(ValueError):
            clocks.lengths(solution(), 0.0001)


class CacheTests(TestCase):
    def test_offset_reader(self):
        code = (
            (10, 'movzx', 'edx, byte ptr [esi + 0x7e8]'),
            (11, 'mov', 'dword ptr [eax + 0x808], 0'),
            (12, 'add', 'edi, 0x7f4'),
            (13, 'mov', 'dword ptr [edi + 4], eax'),
        )
        self.assertEqual(
            [x[:3] for x in cache.fields(code)], [(10, 2024, '讀'), (11, 2056, '寫'), (12, 2036, '向量基址')]
        )

    def test_exclude_stack_and_other_fields(self):
        code = (
            (1, 'mov', 'ecx, dword ptr [ebp + 0x800]'),
            (2, 'mov', 'dword ptr [eax + 0x7e4], 1'),
            (3, 'add', 'eax, 0x80c'),
        )
        self.assertEqual(list(cache.fields(code)), [])

    def test_reject_unverified_op(self):
        with self.assertRaises(ValueError):
            list(cache.fields([(1, 'dec', 'dword ptr [eax + 0x808]')]))

    def test_zero_key_does_not_fix_position(self):
        a = shot().frames[-1].saved
        b = shot(None).frames[-1].saved
        self.assertEqual(a.key, b.key)
        self.assertNotEqual(a.position, b.position)

    def test_unmark_is_not_take(self):
        end = shot(13).frames[-1].saved
        self.assertTrue(end.marked)
        q = cache.unmark(end)
        self.assertEqual(q, choice.offer(piece(), pool()))
        self.assertEqual(cache.unmark(q), q)
        self.assertEqual(shot(None, old=q).copied, q)

    def bands(self, old=None, no=10, first=2, last=26):
        if old is None:
            old = Ready()
        b = pool()
        return [
            w
            for s, due_old, w in cache.windows(b, 'M', piece(), no, first, old, choice.offer(piece(), b), last)
        ]

    def test_roster_and_last_step(self):
        for no, first in product((10, 13), (2, 7)):
            runs = self.bands(no=no, first=first)
            self.assertEqual(sum(r.count for r in runs), 25)
            self.assertEqual([i for r in runs[:-1] for i in range(r.start, r.stop + 1)], list(range(3, 27)))
            self.assertIsNone(runs[-1].start)
            self.assertIsNone(runs[-1].stop)

    def test_zero_single(self):
        early, late, skip, tail, missing = self.bands()
        self.assertEqual(
            [(w.start, w.stop, w.due) for w in (early, late, skip, tail)],
            [(3, 7, 17), (8, 11, 12), (12, 12, 12), (13, 26, 12)],
        )
        self.assertEqual([w.request for w in (early, late, skip, tail, missing)], [2, 2, None, 2, 2])

    def test_equal_key_early_is_write_order(self):
        q = choice.offer(piece(), pool())._replace(marked=True)
        early, late, skip, tail, missing = self.bands(q)
        self.assertEqual({w.key for w in (early, late, skip, tail, missing)}, {q.key})
        self.assertTrue(early.early)
        self.assertFalse(late.early)
        self.assertEqual((early.saved.key, late.saved.key), ((0, 0, 0), q.key))
        self.assertEqual((skip.start, skip.stop), (12, 17))

    def test_past_step_stays_marked(self):
        runs = self.bands(first=7, no=13)
        self.assertEqual([(w.start, w.stop) for w in runs[1:4]], [(7, 9), (10, 10), (11, 26)])
        self.assertEqual([w.saved.marked for w in runs], [False, False, False, True, False])

    def test_other_index_survives_until_in(self):
        a, late, skip, tail, missing = self.bands(Ready(ZERO, 0, 3, 4, True))
        self.assertEqual((a.due, late.due, skip.due), (17, 19, 19))
        self.assertEqual([w.points for w in (a, late, skip, tail, missing)], [2, 0, None, 0, 0])
        self.assertNotEqual(skip.saved, missing.saved)

    def test_unknown_old(self):
        with self.assertRaises(ValueError):
            self.bands(Ready(ZERO, 0, 3, 9))

    def test_empty_tail(self):
        with self.assertRaises(ValueError):
            self.bands(Ready(ZERO, 0, 3, 4), last=19)


def seen(x, **kw):
    return tuple(host.receipt(x, **kw))


class HostTests(TestCase):
    def test_token_not_owner(self):
        self.assertEqual(host.token(0), host.token(10000))
        self.assertEqual(host.token(31), 31)
        for bad in (-1, 32768):
            with self.assertRaises(ValueError):
                host.token(bad)

    def test_one_pass(self):
        z = seen(shot())
        self.assertEqual([v.event for v in z], ['起', '1008', '1243', '6612', '6703', '6702'])
        self.assertEqual([v.state.requests for v in z], [0, 0, 0, 0, 1, 1])
        self.assertEqual(z[1].gate, '七')

    def test_early_mark(self):
        s = seen(shot())[1].state
        h = s.h
        self.assertEqual((h.h116, h.h124, h.h232, h.h100, h.flag, h.key, h.node(7).mark), (1, 1, 1, 0, 3, 2, 1))

    def test_reset_only(self):
        s = seen(shot())[2].state
        h = s.h
        self.assertEqual((h.h116, h.h124, h.h232, h.h100, h.flag, h.key, h.node(7).mark), (1, 0, 0, 0, 3, 2, 1))
        self.assertEqual((s.active, s.acc), (1, 0.5))

    def test_extra_is_not_pending(self):
        a = seen(shot(12))[-1].state
        b = seen(shot(12), extra=False)[-1].state
        self.assertEqual(a, b._replace(active=0, acc=0))
        self.assertEqual((a.h.pending, a.h.hold), (1, 1))

    def test_when_zero_reported(self):
        q = seen(shot(11))[-1]
        self.assertEqual((q.gate, q.read, q.b2, q.value, q.tx), ('零', True, 0, 0, False))
        self.assertEqual((q.state.h.pending, q.state.h.hold, q.state.h.flag), (0, 0, 2))

    def test_none_and_zero_have_different_effects(self):
        a = seen(shot(11))
        b = seen(shot(12))
        self.assertEqual(a[:-1], b)
        self.assertEqual(a[-1].state.totals, b[-1].state.totals)
        self.assertNotEqual(a[-1].state.h, b[-1].state.h)

    def test_not_seen_is_not_not_sent(self):
        self.assertEqual(seen(shot(12)), seen(shot(11), delivered=False))

    def test_just_defender(self):
        for x in (shot(), shot(12)):
            self.assertEqual([e.event for e in seen(x, me=7)], ['起', '1008'])
        with self.assertRaises(ValueError):
            seen(shot(), me=4)

    def test_seven_not_accepted(self):
        with self.assertRaises(ValueError):
            seen(shot(), start=seen(shot())[1].state)

    def test_late_1243_does_not_reverse_points(self):
        a = seen(shot())[-1].state
        b = seen(shot(), placement='末清')[-1].state
        self.assertEqual((a.h.flag, b.h.flag), (2, 3))
        self.assertEqual(a.totals, b.totals)
        self.assertEqual(b.h.phase, 5)

    def test_1243_after_request_leaves_hold(self):
        for name in ('先清', '後清', '末清', '未清'):
            h = seen(shot(12), placement=name)[-1].state.h
            self.assertEqual((h.pending, h.hold, h.h232), (1, 1, int(name == '未清')))

    def test_without_notification(self):
        v = seen(shot(), notified=False)[-1]
        self.assertFalse(v.set204)
        self.assertTrue(v.tx)
        self.assertEqual(v.state.requests, 0)

    def test_missing_report(self):
        for op in ('6702', 'missing'):
            with self.assertRaises(ValueError):
                host.stage(host.State(), op)

    def test_clock_equal_and_over(self):
        a, b = host.zero(seen(shot(11))[-1].state, 2, 4)
        self.assertEqual(a[1:5], (1, 1, 1, 24))
        self.assertEqual(b[1:5], (0, 0, 0, 23))
        self.assertTrue(b[-1])

    def test_clock_no_report(self):
        rows = tuple(host.zero(seen(shot(12))[-1].state, 2, 4))
        self.assertEqual(len(rows), 4)
        self.assertEqual(rows[-1][1:5], (0.25, 0.25, 0, 24))
        self.assertFalse(any(r[-1] for r in rows))

    def test_embedded_three(self):
        a, b = host.zero(seen(shot(11))[-1].state, 3, 4)
        self.assertEqual(a[2], b[2])
        self.assertEqual(b[4], 24)

    def test_no_closing_after_scoring(self):
        with self.assertRaises(ValueError):
            tuple(host.zero(seen(shot())[-1].state, 2, 4))


class ScoreTests(TestCase):
    def test_notification(self):
        v = seen(shot())[-1]
        self.assertTrue(v.set204)
        self.assertEqual(score.notification(v), (2, 2, 0, 10, 1, 7, 0, 0))
        self.assertEqual(score.notification(seen(shot(8))[-1]), ())

    def test_reports_count_even_without_award(self):
        v = seen(shot(), team=1, b3=2)[-1]
        self.assertEqual(score.notification(v, 2, 257), (2, 2, 0, 8, 1, 11, 2, 1))
        self.assertEqual(seen(shot(raw=32767), b3=2)[-1].state.totals, (8, 7))

    def test_low_byte(self):
        start = host.State(totals=(254, 257))
        v = seen(shot(), start=start)[-1]
        self.assertEqual(v.state.totals, (256, 257))
        self.assertEqual(score.notification(v)[3:6], (0, 1, 1))
        self.assertEqual(score.screen(v, True).logic, (0, 1))

    def test_not_read(self):
        h, v = score.recheck(shot(), host.State(), 10000, 40, 0, 0, 2, 1)
        self.assertEqual(v.gate, '未讀')
        self.assertEqual(v.state.h, h)
        self.assertEqual((h.pending, h.hold), (1, 1))

    def test_read_clears_128(self):
        s = host.State()
        s = s._replace(h=s.h._replace(h128=4))
        for h101 in (0, 1):
            _, v = score.recheck(shot(), s, 10000, 40, 0, h101, 2, 1)
            self.assertEqual(v.read, bool(h101))
            self.assertEqual(v.state.h.h128, 0 if h101 else 4)

    def test_token_differs_at_host(self):
        x = shot()
        self.assertEqual(x.expiry.decision.site, HIT)
        h, v = score.recheck(x, host.State(), 10001, 40, 0, 0, 3, 1)
        self.assertEqual(v.gate, 'H104')
        self.assertEqual((h.pending, v.state.h.pending), (1, 0))

    def test_phase(self):
        _, v = score.recheck(shot(), host.State(), 10000, 40, 0, 0, 3, 5)
        self.assertEqual(v.gate, '階段')

    def test_hold_without_pending(self):
        h, v = score.recheck(shot(), host.State(), 10000, 0, 0, 0, 3, 1)
        self.assertEqual((h.pending, h.hold, v.gate), (0, 1, '時間'))

    def test_not_substituting_zero(self):
        self.assertIsNone(score.recheck(shot(12), host.State(), 10000, 40, 0, 0, 3, 1)[1])

    def test_separate_copies(self):
        v = seen(shot())[-1]
        old = (3, 4)
        self.assertEqual(score.screen(v, True, locked=True, ui=old), ((10, 7), 5, old, False))
        self.assertEqual(score.screen(v, True, flag=16, ui=old), score.screen(v, False, ui=old))
        self.assertEqual(score.screen(v, True, ui=old), ((10, 7), 5, (10, 7), True))

    def test_ui_phase(self):
        a = score.screen(seen(shot())[-1], True)
        expected = [(1, '舊', (0, 3, 0, 8)), (1, '新', (1, 0, 0, 7)), (0, '完', (1, 0, 0, 7))]
        self.assertEqual([score.change((3, 8), a, t) for t in (0.0625, 0.125, 0.25)], expected)
        b = score.screen(seen(shot())[-1], False)
        self.assertEqual(score.change((3, 8), b, 0.125), (0, '未開', ()))


def frames(x, **kw):
    d = visual.drawing(piece(), x.time)
    return {w.step: w for w in ball.flight(x, piece(), d, **kw)}


def watched(x, **kw):
    d = visual.drawing(piece(), x.time, **kw)
    return {s.step: s for s in sounds.see(x, d, piece(), frames(x))}


class DrawingTests(TestCase):
    def test_order(self):
        for prev, lag, first in product(range(2), repeat=3):
            d = visual.drawing(piece(), shot().time, prev, lag, first)
            self.assertEqual((d.read, d.shoot, d.first), (7 + lag, 11 + prev + lag, 11 + prev + lag + first))
            self.assertEqual((d.queued, d.stand), (17 + lag, 19 + lag))

    def test_seven_first_same_j_timing(self):
        a = visual.drawing(piece(), shot(first=7).time)
        b = visual.drawing(piece(), shot(first=2).time)
        self.assertEqual(a.shoot, b.shoot)
        self.assertEqual(a.stand, b.stand - 1)

    def test_negative_lag(self):
        with self.assertRaises(ValueError):
            visual.drawing(piece(), shot().time, lag=-1)

    def test_replaced_before_release(self):
        with self.assertRaises(ValueError):
            visual.drawing(piece(), shot().time._replace(end=11))

    def test_relink_without_link(self):
        for link, mode, actor in product(range(2), range(4), (2, 7)):
            connected, reset, who, r = visual.relink(143, link, mode, actor, 0, 0, 1)
            self.assertEqual((connected, reset, who, r.actor, r.mode, r.reads), (1, 0, 2, 2, 2, 2))

    def test_relink_not_in_default_shot(self):
        self.assertEqual(visual.relink(1, 1, 0, 7, 0, 0, 1)[-1].actor, 7)
        self.assertEqual(visual.relink(1, 1, 3, 7, 0, 0, 1)[-1].gate, '1904')
        self.assertEqual(visual.relink(1, 0, 3, 7, 0, 0, 1)[-1].gate, 'D空')

    def test_bad_pair(self):
        with self.assertRaises(ValueError):
            visual.relink(4, 1, 2, 2, 1, 1, 1)

    def test_outer_retains(self):
        r = visual.relink(143, 1, 3, 7, 1, 1, 1)[-1]
        self.assertEqual((r.gate, r.drop, r.start), ('2124', False, False))

    def test_inner_drops(self):
        r = visual.relink(143, 1, 3, 7, 0, 1, 1)[-1]
        self.assertEqual((r.gate, r.drop, r.start), ('2072', True, False))

    def test_no_solution(self):
        r = visual.relink(143, 1, 3, 7, 0, 0, 0)[-1]
        self.assertEqual((r.reads, r.start, r.actor, r.solve), (1, True, None, '空'))

    def test_d7_uses_history(self):
        q = clip(40, (('BlockIn', 12), ('BlockOut', 15), ('BlockOk', 16)))
        s, j, ticks, c = visual.defender(10, q, False, 1)
        self.assertEqual((s.me, j, s.history, c.lookup, c.connect), (7, 4, 0, False, False))
        self.assertTrue(j < ticks[0] <= ticks[1] <= ticks[2] < ticks[-1])

    def test_provisional_world_point(self):
        a = visual.point(shot(3), piece())
        b = visual.point(shot(8), piece())
        self.assertEqual(a[1], piece().ball[1])
        self.assertAlmostEqual(a[0] - b[0], -9.25, places=5)
        self.assertNotEqual(b, ZERO)


class FlightTests(TestCase):
    def test_first_step_included(self):
        a = frames(shot())
        self.assertEqual(list(a), list(range(11, 27)))
        self.assertEqual((a[11].before.state, a[11].after.state, a[11].after.total), (3, 3, DT))
        self.assertEqual(a[11].after.held, 0.5)

    def test_reset(self):
        v = frames(shot())[17]
        self.assertEqual((v.before.total, v.after.total, v.after.loose, v.after.held), (0.75, 0.125, 0.125, 0))
        self.assertEqual((v.ball.state, v.ball.backup, v.source, v.status), (2, 3, '剛體', None))

    def test_old_loose_time(self):
        v = frames(shot(), loose=0.5)[17]
        self.assertEqual((v.after.total, v.ball.clock), (0.125, 0.625))

    def test_not_a_drop(self):
        a = frames(shot(12))
        self.assertTrue(all(v.queue is None and v.after.state == 3 and v.ball.clock == 0 for v in a.values()))
        self.assertEqual(a[26].after.total, 2)
        self.assertLess(a[26].ball.point[1], 0)
        self.assertFalse(any(v.contacts for v in a.values()))

    def test_same_prefix(self):
        a = frames(shot(11))
        b = frames(shot(12))
        self.assertEqual(a[11], b[11])
        self.assertEqual((a[11].status, b[11].status), (False, False))
        self.assertNotEqual(a[12].ball.point, b[12].ball.point)
        self.assertEqual((a[12].after.total, b[12].after.total), (0.125, 0.25))

    def test_two_forks(self):
        a = frames(shot(11))
        b = frames(shot(12))
        for j, u, v in ball.fork(shot(11), 15, a[12]):
            self.assertEqual(u, a[j].ball.point)
            self.assertEqual(v, b[j].ball.point)

    def test_not_yet_expired(self):
        with self.assertRaises(ValueError):
            list(ball.fork(shot(), 1, frames(shot())[11]))

    def test_contact_window(self):
        a = frames(shot(11))
        hits = [(j, h) for j, w in a.items() for h in w.contacts]
        self.assertTrue(hits)
        self.assertEqual(len(hits), len({h.moment for _, h in hits}))
        for j, h in hits:
            self.assertLess(a[j].after.total - DT, h.moment)
            self.assertLessEqual(h.moment, a[j].after.total)
            self.assertGreater(h.outgoing, 0)
        self.assertEqual(a[hits[0][0]].thumps, 1)

    def test_clock_does_not_affect_launch(self):
        x = shot()
        a, b = frames(x), frames(x, carry=1)
        self.assertNotEqual(a[11].ball.point, b[11].ball.point)
        for j in range(17, 27):
            self.assertEqual(a[j].ball, b[j].ball)

    def test_visible_to_next_pass(self):
        x = shot()
        a, b = frames(x), frames(x, same=False)
        self.assertEqual(a[12], b[12])
        self.assertTrue(a[13].from_d)
        self.assertNotEqual(a[13].ball.point, b[13].ball.point)
        self.assertEqual(a[17], b[17])

    def test_shared_not_necessarily_used(self):
        x = shot()
        a, b = frames(x, carry=1), frames(x, same=False, carry=1)
        self.assertTrue(a[13].from_d)
        self.assertEqual(a[13].ball.point, b[13].ball.point)

    def test_air_not_modeled(self):
        x = shot()
        with self.assertRaises(ValueError):
            frames(replace(x, item=replace(x.item, air=True)))

    def test_bad_time(self):
        with self.assertRaises(ValueError):
            frames(shot(), carry=-1)


class WindowTests(TestCase):
    def test_same_event_and_different_point(self):
        a = watched(shot(8))[12]
        b = watched(shot(12))[12]
        self.assertEqual(a.sample.names, b.sample.names)
        self.assertEqual(a.sample.names, ('DunkNoGoal',))
        self.assertEqual(a.sample.keys, ())
        self.assertEqual(a.offered, frames(shot(8))[12].ball.point)
        self.assertIsNone(b.offered)
        self.assertIs(b.sample.ok, False)
        self.assertIsNone(a.sample.ok)

    def test_mode_three_without_new_point(self):
        a = watched(shot(12))
        self.assertEqual((a[13].mode, a[13].sample.choice.mode), (3, 3))
        self.assertTrue(all(v.offered is None for v in a.values()))
        self.assertNotEqual(a[13].old, a[14].old)

    def test_goal_does_not_require_grant(self):
        x = shot(12, old=Ready(ZERO, 10000, 3, 0))
        self.assertFalse(seen(x)[-1].tx)
        self.assertEqual(watched(x)[17].sample.keys, (14,))

    def test_ball_two_has_priority(self):
        a = watched(shot())[17]
        self.assertEqual(a.sample.choice.source, 'B+1212')
        self.assertEqual(a.sample.keys, (14,))
        self.assertEqual(a.sample.choice.mode, 3)

    def test_lag_moves_edge_not_its_name(self):
        for lag, first in product(range(2), repeat=2):
            a = watched(shot(), lag=lag, vfirst=first)
            j = 17 + lag + first
            self.assertEqual(a[j].sample.names, ('GoalIn',))
            self.assertEqual(a[j].mode, 3 if lag or first else 2)

    def test_two_flags(self):
        v = list(sounds.flags(frames(shot(8)), 0, 1.875))
        self.assertEqual(v[0], (11, 0, 2, 0, 0))
        self.assertEqual(v[1], (12, 1, 0, 1, 0.125))

    def test_strict_second(self):
        self.assertEqual(sounds.flagstep(1, 1.875, drawing=True), (1, 2))
        self.assertEqual(sounds.flagstep(1, 2, drawing=True), (0, 2.125))
        self.assertEqual(sounds.flagstep(0, 2), (1, 0))
        self.assertEqual(sounds.flagstep(1, 0), (1, 0))

    def test_lua_predicate(self):
        rows = [a for a in product((1, 2, 3), (None, 0, 1), range(2)) if sounds.missed(*a)]
        self.assertEqual(rows, [(3, 0, 1)])


def polls(x, key, end=22):
    w = frames(x)
    return {j: gate.context(x, w, j, key) for j in range(x.time.release + 1, end + 1)}


def at(x, key, j, q=0.1875, **kw):
    return reach.trial(gate.context(x, frames(x), j, key), x.item, q, **kw)


class PollTests(TestCase):
    def test_same_b_not_same_clock(self):
        x = shot(raw=32767)
        a, b = (polls(x, k)[17] for k in (2, 7))
        self.assertEqual(a.ball, b.ball)
        self.assertEqual((a.pair, a.active, a.b1337, a.pending), (STAND, True, False, None))
        self.assertEqual((b.seen, b.active, b.b1337, b.pending), (STAND, False, True, 2))
        self.assertEqual((b.ball.state, b.ball.backup), (3, 1))

    def test_loose_takes_one_more(self):
        x = shot(8)
        for k in (2, 7):
            s = polls(x, k)
            self.assertEqual((s[12].ball.state, s[13].ball.state, s[13].pending), (3, 2, None))
            self.assertEqual((s[13].ball.clock, s[13].b1337), (DT, True))

    def test_seven_first(self):
        x = shot(raw=32767, first=7)
        w = polls(x, 7)
        self.assertEqual((w[16].seen, w[16].pending, w[16].active), (PAIR, None, True))
        self.assertEqual((w[17].seen, w[17].pending, w[17].active), (STAND, None, False))
        self.assertEqual(polls(x, 2)[16].pair, STAND)

    def test_not_another_block_roll(self):
        s = polls(shot(), 7)
        a, b = (gate.press(s[j]) for j in (16, 17))
        self.assertEqual((a.op, a.candidate, a.inner, a.branch), (1008, 2, 3, 0x4C7098))
        self.assertEqual((b.op, b.candidate, b.inner, b.branch), (1008, None, None, 0x4C711C))

    def test_why_no_queue(self):
        s = polls(shot(12), 7)
        self.assertEqual((s[12].pending, s[12].active, s[12].b1337), (None, False, True))
        self.assertTrue(all(gate.press(a).op == 1008 for a in s.values()))

    def test_tail_reopens(self):
        s = polls(shot(8), 2)
        self.assertEqual(s[16].ball.state, 2)
        self.assertIsNone(gate.press(s[16]).gate.poll)
        self.assertEqual((gate.press(s[17]).op, gate.press(s[17]).gate.site), (1011, 0x4CD25C))

    def test_guard_wont_interrupt_own_19(self):
        s = polls(shot(no=13, first=7), 7)
        self.assertEqual(s[10].pair, (19, 13))
        self.assertIsNone(gate.press(s[11]).gate.poll)
        self.assertEqual(gate.press(s[12]).op, 1008)

    def test_masks_before_and_after(self):
        s = polls(shot(11), 7)
        self.assertIsNone(gate.press(s[12], mask=4).gate.poll)
        self.assertEqual(gate.press(s[12], mask=2).op, 1008)
        self.assertEqual(gate.press(s[13], mask=4).op, 1011)
        b = gate.press(s[13], mask=2)
        self.assertEqual((b.gate.poll, b.gate.clear, b.op), (0x4C71F5, None, None))

    def test_1678(self):
        s = polls(shot(8), 7)
        self.assertIsNone(gate.press(s[13], locked=True).gate.poll)
        self.assertEqual(gate.press(s[12], locked=True).op, 1008)

    def test_no_held_or_remote(self):
        s = polls(shot(10), 7)
        for k in (12, 13):
            for a in (gate.press(s[k], False), gate.press(s[k], local=False)):
                self.assertIsNotNone(a.gate.poll)
                self.assertIsNone(a.gate.clear)
                self.assertIsNone(a.op)

    def test_keeps_20_through_13(self):
        rows = list(gate.hold(polls(shot(10), 2), 12))
        self.assertEqual([a.step for a, *_ in rows], list(range(12, 18)))
        self.assertEqual(rows[2][2].deliver, (13,))
        self.assertTrue(all(u.keys.first for _, _, u, _, _ in rows))
        self.assertEqual((rows[-1][3].op, rows[-1][4].first, rows[-1][4].pending), (1011, 0, (-20,)))

    def test_short_tap(self):
        rows = list(gate.hold(polls(shot(10), 2), 12, 13))
        self.assertEqual(rows[1][2].deliver, (-13, -20))
        self.assertTrue(all(not q.op and not u.timeout for _, _, u, q, _ in rows))
        self.assertIsNotNone(rows[-1][3].gate.poll)

    def test_up_before_poll_on_tail(self):
        rows = list(gate.hold(polls(shot(10), 2), 16, 17))
        self.assertIsNone(rows[1][3].op)
        self.assertEqual(rows[1][0].pair, STAND)

    def test_already_used_by_guard(self):
        rows = list(gate.hold(polls(shot(8), 7), 12))
        self.assertEqual((len(rows), rows[0][3].op), (1, 1008))

    def test_horizon(self):
        x = shot()
        for j, k in ((11, 2), (27, 2), (20, 8)):
            with self.assertRaises(ValueError):
                gate.context(x, frames(x), j, k)
        with self.assertRaises(ValueError):
            list(gate.hold(polls(x, 2), 12, 12))


class ReachTests(TestCase):
    def test_early_1011(self):
        t = at(shot(raw=32767), 2, 17)
        self.assertEqual((t.key.op, t.label, t.result.wrote16, t.why), (1011, '1/0', 0, '先退'))
        self.assertIsNone(t.result.probe)

    def test_hit_does_not_forecast(self):
        t = at(shot(), 2, 18)
        self.assertEqual((t.at.ball.state, t.at.ball.value, t.label), (2, 10000, '1/0'))
        self.assertIsNone(t.result.probe)

    def test_other_paths_have_no_proposal(self):
        a, b = (at(shot(8), k, 12) for k in (2, 7))
        self.assertEqual((a.label, b.label), ('未問', '火鍋'))
        for t in (a, b):
            self.assertFalse(t.ok)
            self.assertIsNone(t.message)

    def test_same_point_not_same_style(self):
        x = shot(raw=32767)
        a, b = (at(x, k, 18) for k in (2, 7))
        self.assertEqual((a.label, b.label), ('1/1', '7/1'))
        self.assertEqual(a.message.target, b.message.target)
        self.assertNotEqual(a.message.target, a.at.ball.point)
        self.assertEqual(a.message.target, (-9.6875, 2.833984375, 0))

    def test_predict_at_end_plus_loose_and_q(self):
        z = at(shot(raw=32767), 2, 18).result.probe
        self.assertEqual((z.time, z.q, z.result.u, z.result.ok), (1.0625, 0.1875, 0.3125, False))

    def test_time_matters(self):
        x = shot(raw=32767)
        a, b = (at(x, 2, 18, q) for q in (0.1875, 0.5))
        self.assertEqual(a.at, b.at)
        self.assertEqual((a.why, b.why), ('過', '低'))
        self.assertIsNone(b.message.target)

    def test_radius_and_angle_independent(self):
        x = shot(raw=32767)
        a, b = (at(x, 2, 18, pose=p) for p in ('拉遠', '兩側'))
        self.assertEqual((a.why, b.why), ('遠', '角'))
        self.assertEqual(b.result.angle, 45)
        self.assertEqual(a.result.point, b.result.point)

    def test_zero_return_even_when_using_current(self):
        x = shot(raw=32767)
        a = polls(x, 2)[18]
        for b in (a.ball._replace(f1339=1), a.ball._replace(backup=1), a.ball._replace(f1346=1)):
            t = reach.trial(a._replace(ball=b), x.item, 0.1875)
            self.assertFalse(t.result.probe.result.ok)
            self.assertEqual(t.result.point, b.point)
            self.assertEqual(t.message.test is None, bool(b.f1339))

    def test_boost_needs_direction(self):
        x = shot(raw=32767)
        for k, no in ((2, 9), (7, 12)):
            t = at(x, k, 18, boost=True)
            self.assertEqual((t.message.no, t.message.value), (no, 1))

    def test_independent_firsts(self):
        x = shot(raw=32767)
        for k, ask in ((2, 17), (7, 18)):
            seq = (reach.trial(a, x.item, 0.1875) for a in polls(x, k).values())
            self.assertEqual(reach.first(seq), (18, ask, 18, (18, 19, 20)))

    def test_gate_misses_the_entire_window(self):
        x = shot(8)
        a, b = (reach.first(reach.trial(t, x.item, 0.1875) for t in polls(x, k).values()) for k in (2, 7))
        self.assertEqual(a, (13, 17, 17, ()))
        self.assertEqual(b, (13, 13, 13, (13, 14, 15)))

    def test_early_return_horizon(self):
        x = shot(12)
        seq = (reach.trial(a, x.item, 0.1875) for a in polls(x, 2).values())
        self.assertEqual(reach.first(seq), (None, 17, None, ()))


def contest(x=None, **kw):
    x = shot(raw=32767) if x is None else x
    m = claim.Match('fixture', **kw)
    trials = {k: at(x, k, m.step, pose=m.pose) for k in m.order}
    return tuple(claim.decide(x, m, trials))


class ClaimTests(TestCase):
    def test_no_implicit_steal(self):
        a, b = contest()
        h = a.before.board
        self.assertEqual((h.key, h.node(2), h.node(7), h.flag), (2, 0, 0, 2))
        self.assertEqual(a.after, b.before)
        self.assertEqual(b.after.state.h.node(7).mark, 1)

    def test_processing_order(self):
        for first, second in ((2, 7), (7, 2)):
            seq = contest(order=(first, second))
            self.assertEqual(claim.winner(seq), first)
            a, b = seq
            self.assertEqual((a.reply.value, b.reply.value, b.reply.cause), (1, 0, 'H140'))
            self.assertEqual((b.after.board.node(first), b.after.board.node(second)), (1, 0))
            self.assertIsNone(a.reply.clock)

    def test_eighth_visit(self):
        seq = contest(visits=8)
        self.assertIsNone(claim.winner(seq))
        for y in seq:
            self.assertEqual((y.before.h112, y.reply.cause, y.after.h140), (1, 'H116', 0))
        self.assertEqual(seq[-1].after.board.key, 2)

    def test_crossing_one(self):
        a, b = contest(visits=8, between='訪')
        self.assertEqual((a.reply.value, b.reply.value), (0, 1))
        self.assertEqual((a.after.h112, b.before.h112), (1, 0))
        self.assertEqual(b.after.state.h.h116, 0)

    def test_232_still_blocks(self):
        a, b = contest(omit='1243')
        self.assertEqual((a.reply.cause, b.reply.cause), ('H232', 'H232'))
        self.assertEqual((a.before.board.h116, b.after.board.h232), (0, 1))
        self.assertEqual(b.after.state.h.pending, 0)

    def test_116_has_priority(self):
        a, b = contest(omit='1243', visits=8, between='訪')
        self.assertEqual((a.reply.cause, b.reply.cause), ('H116', 'H232'))

    def test_reset_between(self):
        a, b = contest(omit='1243', between='1243')
        self.assertEqual((a.after.board.flag, b.before.board.flag, b.after.board.flag), (2, 3, 1))
        self.assertEqual((a.after.board.h232, b.before.board.h232), (1, 0))
        self.assertEqual((b.reply.value, b.after.board.key), (1, 7))
        self.assertEqual(b.after.state.h.node(7).mark, 1)

    def test_pending_not_a_block(self):
        a, b = contest(omit='6702')
        self.assertEqual((a.before.board.h184, a.reply.value, a.after.board.h184), (1, 1, 0))
        self.assertEqual((a.before.state.h.pending, b.after.state.h.pending), (1, 1))

    def test_unread_and_blocked(self):
        a, b = contest(omit='6702', visits=8)
        self.assertEqual((a.after.board.h184, b.after.state.h.pending), (1, 1))
        self.assertIsNone(claim.winner((a, b)))

    def test_6702_between(self):
        a, b = contest(omit='6702', between='6702')
        self.assertEqual((a.after.state.h.pending, b.before.state.h.pending), (1, 0))
        self.assertEqual((a.after.board.flag, b.before.board.flag), (1, 2))
        self.assertEqual((a.after.h140, b.before.h140, b.reply.cause), (1, 1, 'H140'))
        self.assertEqual(b.after.state.totals, (8, 7))

    def test_neither_asks_one(self):
        seq = contest(pose='拉遠')
        self.assertEqual([y.reply.cause for y in seq], ['零', '零'])
        self.assertIsNone(claim.winner(seq))
        self.assertEqual(seq[-1].after.h140, 0)

    def test_one_reachable(self):
        seq = contest(shot(8), step=14, order=(7,))
        self.assertEqual(claim.winner(seq), 7)
        self.assertEqual(seq[0].after.board.node(7), 1)

    def test_zero_cannot_be_synthesized(self):
        for x in (shot(), shot(12)):
            with self.assertRaises(ValueError):
                contest(x)
        with self.assertRaises(ValueError):
            contest(shot(8), step=14)

    def test_order_and_arrival_guards(self):
        for kw in (
            {'order': ()},
            {'order': (2, 2)},
            {'between': '6702'},
            {'order': (7,), 'between': '訪'},
            {'visits': -1},
        ):
            with self.assertRaises(ValueError):
                contest(**kw)

    def test_lossy_projection_rejected(self):
        h = contest()[0].before
        with self.assertRaises(ValueError):
            h.update(h.board._replace(h132=1))


def returned(y, x, frame=3, **kw):
    w = frames(x)
    v = award.deliver(y, w[y.attempt.at.step + kw.get('lag', 0)].ball, clip(keys=(('TipIn', frame),)), **kw)
    return award.award(v, w)


class AwardTests(TestCase):
    def test_prewrite_only_at_home(self):
        x = shot(raw=32767)
        y = contest(x)[0]
        a, b = (returned(y, x, local=v).view.change for v in (True, False))
        self.assertEqual((a.old, b.old), ((16, 19), STAND))
        self.assertEqual(a.new, b.new)
        self.assertEqual((a.value, a.target), (b.value, b.target))

    def test_two_shifts(self):
        x = shot(raw=32767)
        a, b = (returned(y, x).view for y in contest(x))
        self.assertTrue(a.write)
        self.assertGreater(a.goal[0], 0)
        self.assertFalse(b.write)
        self.assertEqual(returned(contest(x)[1], x, goal=a.goal).view.goal, a.goal)
        c = returned(contest(x, order=(7, 2))[0], x).view
        self.assertTrue(c.write)
        self.assertLess(c.goal[0], 0)

    def test_zero_after_one(self):
        x = shot(raw=32767)
        y = contest(x)[1]
        r = returned(y, x)
        self.assertIsNotNone(r.view.q36)
        self.assertIsNone(r.view.change.target)
        self.assertEqual((r.view.change.value, r.view.change.new), (0, (16, 7)))
        self.assertFalse(r.view.change.reset)
        self.assertIsNone(r.view.action.award)

    def test_optional_41(self):
        x = shot(raw=32767)
        a, b = contest(x)
        for y, active, local in product((a, b), range(2), range(2)):
            z = returned(y, x, active=active, local=local).view.change
            self.assertEqual(z.ask41, bool(active and local and y is b))
            self.assertFalse(z.clear)

    def test_unwritten_target(self):
        x = shot(raw=32767)
        y = contest(x, pose='拉遠')[0]
        self.assertIsNone(returned(y, x).view.q36)
        self.assertFalse(returned(y, x, active=True).view.change.ask41)

    def test_wait_for_the_notification(self):
        x = shot(raw=32767)
        y = contest(x)[0]
        a = returned(y, x)
        self.assertEqual((a.view.start, a.view.tip), (19, 20))
        self.assertEqual(returned(y, x, previous=False).view.tip, 19)
        self.assertEqual(returned(y, x, frame=4, previous=False).view.tip, 20)
        self.assertEqual(returned(y, x, lag=2).view.tip, 22)

    def test_key_changes_before_state(self):
        x = shot(raw=32767)
        a = returned(contest(x, order=(7, 2))[0], x)
        self.assertEqual(a.steps[0][1], a.steps[1][1])
        self.assertEqual(a.mid.ball, (7, 2, 2, 3, (1,)))
        self.assertEqual(a.mid.roles, (3, 3, 3, 2, 1, 2))
        self.assertEqual(a.final, (7, 2, 1, 2, ()))

    def test_owner_can_be_previous(self):
        x = shot(raw=32767)
        a = returned(contest(x)[0], x)
        self.assertEqual(a.mid.ball, (2, 2, 2, 3, (1,)))
        self.assertEqual(a.mid.roles, (2, 1, 2, 3, 3, 3))
        self.assertEqual(a.final, (2, 2, 1, 2, ()))

    def test_locks_preserve_flight(self):
        x = shot(raw=32767)
        a = returned(contest(x, omit='1243')[0], x)
        self.assertEqual(a.final, (2, 7, 2, 3, ()))
        self.assertEqual(a.after, frames(x)[20].after)
        self.assertEqual(a.before.loose + DT, a.after.loose)

    def test_reset_only_loose_clock(self):
        x = shot(raw=32767)
        a = returned(contest(x)[0], x)
        self.assertEqual(a.before, (2, 0.375, 0.375, 0))
        self.assertEqual(a.after, (1, 0.375, 0, 0.125))
        self.assertEqual(a.point, frames(x)[19].ball.point)
        self.assertNotEqual(a.point, a.view.q36)

    def test_no_vertical_recheck_at_tip(self):
        x = shot(raw=32767)
        a = returned(contest(x)[0], x, lag=4)
        self.assertLess(a.point[1], 1.8)
        self.assertEqual((a.view.action.award, a.final.state), (0x52FDD1, 1))

    def test_seven_before_retirement(self):
        x = shot(8)
        y = contest(x, step=14, order=(7,))[0]
        a = returned(y, x)
        self.assertEqual((a.view.tip, a.final.key), (16, 7))
        self.assertEqual(award.pair_at(x, [a.view], 16), PAIR)
        b = returned(y, x, lag=1)
        self.assertEqual(award.pair_at(x, [b.view], 17), STAND)

    def test_stop_at_horizon(self):
        x = shot(raw=32767)
        y = contest(x)[0]
        for lag in (-1, 7):
            with self.assertRaises(ValueError):
                returned(y, x, lag=lag)

    def test_no_reset_without_a_drop(self):
        with self.assertRaises(ValueError):
            returned(contest()[0], shot(12))
