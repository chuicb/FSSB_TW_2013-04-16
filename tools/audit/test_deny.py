"""Synthetic alley-oop defense probes: no PE, animation assets, cached rows or client required."""

from dataclasses import replace
from itertools import product
from types import SimpleNamespace as Obj
from unittest import TestCase

import alley_clock
import alley_window
import deny_catch as catch
import deny_clock as clock
import deny_draw as draw
import deny_entry as entry
import deny_game as game
import deny_gate as gate
import deny_keys as keys
import deny_meter as meter
import deny_race as race
import deny_reply as reply
import deny_score as score
import deny_second as second
import deny_steps as steps
import deny_vector as vector
from alley_follow import Replay, replay_case
from block_clips import Clips
from block_drive import DRIVE, reach
from block_host import Host
from block_notices import event
from block_probe import CATCH, DUNK, EMPTY, ENTRY, SHORT
from block_range import band
from block_route import Book
from board_context import Candidate
from board_gate import Path, entrance, poll
from client import single as f
from deny_probe import DT, RECEIVE, TIP
from jumper_release import Clock
from passing_ranges import neighbor
from test_alley import clip, layout, passes

# Small event-only fixtures. No external data and no traces stored as test inputs.
BOOK = Book({142: 1}, {}, {142: 1}, {6: 1})
MAP = {(11, 142): 25, (11, 64): 47, (11, 55): 8}
CLIPS = {
    **passes(),
    (7, 19, 'M'): clip(59, PassIn=18, Alleyoop=27, BlockStart=28, Block=37, AniEnd=51),
    (7, 20, 'M'): clip(59, PassIn=18, Alleyoop=27, BlockStart=28, Block=40, AniEnd=51),
    (11, 55, 'M'): clip(32, BlockStart=1, Block=9, ShootOut=10),
    (11, 56, 'M'): clip(32, ShootOut=11),
    (11, 64, 'M'): clip(32, ShootOut=10),
    (11, 142, 'M'): clip(25, Block=8, ShootOut=9),
    (18, 22, 'M'): clip(34, BallIn=3, Block=13, ShootOut=15),
    (18, 25, 'M'): clip(46, BallIn=3, Block=19, ShootOut=21),
    (18, 28, 'M'): clip(51, BallIn=3, Block=22, ShootOut=24),
}
DEFENSE = Clips(
    {
        (4, 'M'): clip(36, CatchIn=6, BlockOk=8),
        (8, 'M'): clip(28, BlockIn=11, BlockOut=13, BlockOk=15),
        (9, 'M'): clip(36, BlockIn=12, BlockOut=13, BlockOk=15),
        (10, 'M'): clip(35, BlockIn=13, BlockOut=14, BlockOk=16),
    },
    {},
)


def handoff():
    samples = {name: (p, t) for name, _, _, _, p, t in alley_window.examples(CLIPS)}
    times = {55: 0.0, 56: 0.7, 64: 0.0, 142: 1.16}
    book = {n: [Obj(tag='success', index=0, duration=t)] for n, t in times.items()}
    views = {(n, 'M'): Obj(index=n) for n in times}
    clocks = {
        (n, 'M'): tuple(alley_clock.run(n, keys.pushes(CLIPS[11, n, 'M'], 11), DT, t)) for n, t in times.items()
    }
    return samples, steps.on_receive(CLIPS, views, book, clocks)


def relay(samples, pops, n=None, *, name='末一步', pos=0, delta=(4.5, 0, 0)):
    start = samples[name][0].alley + 1 if n else None
    s = steps.passing(CLIPS, samples, pops, name, delta, incoming=start, pos=pos)
    if n and s.goal != (11, n):
        raise ValueError('mismatched handoff')
    return s


def lob(no=28, fourth=1, token=10000):
    t = f(1.34 if no == 28 else 0)
    z = Obj(
        next_step=15, spec=Obj(dt=DT), change=Obj(new=(16, 1), set1349=True), trial=Obj(ball=Obj(clock=0.25))
    )
    series = tuple(replay_case(z, keys.pushes(CLIPS[18, no, 'M'], 18), Obj(value=fourth), t))
    return steps.lob(z, Replay(no, fourth, token, series, t))


def one(s, i, order=2):
    return steps.press(BOOK, CLIPS, MAP, s, s.at(i), order)


def motion():
    return {(n, 'M'): reply.motion(DEFENSE, n)[0] for n in (4, 8, 9, 10)}


class Fixtures(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.samples, cls.pops = handoff()
        cls.starts = motion()
        cls.scenes = {
            '續55': relay(cls.samples, cls.pops, 55),
            '續56': relay(cls.samples, cls.pops, 56, pos=2),
            '續142': relay(cls.samples, cls.pops, 142, name='三分'),
            '補22': lob(22),
            '補25': lob(25),
            '補28': lob(),
        }

    def play(self, name, **mods):
        q = game.CASES[name]._replace(**mods)
        s = self.scenes[q.route]
        return game.play(s, one(s, q.press, q.first), self.starts, q)


class Door(TestCase):
    def test_pass_default_arm_is_not_ball_two(self):
        for v in (0, 1):
            self.assertEqual(entrance(4, 3, (4, 32), tipped=True, other=v), Path(0x4CD407, ENTRY))

    def test_no_team_block_when_pass_in_flight(self):
        self.assertEqual(entrance(4, 2, (1, 19)), Path())

    def test_no_fallback_from_ball_one_tipped(self):
        self.assertIsNone(entrance(1, 3, (1, 19), tipped=True).site)

    def test_four_distinct_callers(self):
        self.assertEqual(
            [entrance(k, 3, (1, 19), other=True).site for k in (1, 3, 2, 4)],
            [0x4CD025, 0x4CD11A, 0x4CD3A6, 0x4CD407],
        )

    def test_guards_are_not_the_same_allowlist(self):
        self.assertFalse(entrance(2, 3, (4, 32), other=True).fn)
        self.assertTrue(entry.run(BOOK, Candidate(2, 7, 19), 4, own=(4, 32))[0].clear)
        h = entrance(2, 3, (4, 38), other=True)
        self.assertEqual(poll(h, (4, 38)), Path(0x4CD3A6, ENTRY))

    def test_other_selects_mask_4_not_2(self):
        x = Candidate(2, 18, 28, True)
        self.assertTrue(entry.run(BOOK, x, 2, other=True, mask=2)[1])
        self.assertFalse(entry.run(BOOK, x, 2, other=True, mask=4)[1])
        self.assertEqual(entry.run(BOOK, x, 2, mask=4)[0].clear, 0x4C721F)

    def test_remote_never_consumes_key(self):
        p = poll(entrance(4, 3, (1, 19)), (1, 19), local=False)
        self.assertEqual((p.poll, p.clear, p.target), (0x4C6DD8, None, None))

    def test_clear_is_before_unsuccessful_search(self):
        p, x = entry.run(BOOK, Candidate(2, 7, 42), 1)
        self.assertEqual((p.clear, x.key, x.route.site), (0x4C6DEA, None, 0x4C711C))

    def test_armed_receipt_hits_the_empty_arm(self):
        for n in (18, 19, 20):
            p = [entry.first([Candidate(2, 7, n, k)], BOOK) for k in (False, True)]
            self.assertEqual([x.route.target for x in p], [RECEIVE, EMPTY])

    def test_twenty_outside_group_7_can_hide_142(self):
        wrong = Candidate(1, 9, 20)
        right = Candidate(2, 11, 142, True)
        self.assertEqual(entry.first([wrong, right], BOOK).route.path, 0)
        self.assertEqual(entry.first([right, wrong], BOOK).route.target, SHORT)

    def test_no_search_after_unarmed_11(self):
        p = entry.first([Candidate(3, 11, 55), Candidate(2, 11, 142, True)], BOOK)
        self.assertEqual((p.key, p.route.site), (3, 0x4C7098))

    def test_block_marker_does_not_select_the_class(self):
        self.assertTrue(CLIPS[11, 55, 'M'].event_time('Block'))
        self.assertEqual(entry.first([Candidate(2, 11, 55, True)], BOOK).route.target, EMPTY)

    def test_18_only_when_armed(self):
        for n in range(22, 32):
            self.assertIsNone(entry.first([Candidate(2, 18, n)], BOOK).key)
            self.assertEqual(
                entry.first([Candidate(2, 18, n, True)], BOOK).route.target, DRIVE if n < 28 else TIP
            )

    def test_teammate_ignored(self):
        x = entry.first([Candidate(8, 11, 142, True), Candidate(2, 7, 20)], BOOK)
        self.assertEqual((x.key, x.why), (2, '號20'))

    def test_ambiguous_key_rejected(self):
        with self.assertRaises(ValueError):
            entry.first([Candidate(2, 7, 19), Candidate(2, 7, 20)], BOOK)

    def test_unknown_state_not_a_pass(self):
        with self.assertRaises(ValueError):
            entry.branches(5, 0, 0)
        with self.assertRaises(ValueError):
            entrance(5, 3, (1, 19))


class Events(TestCase):
    def test_same_push_is_not_same_marker(self):
        q = CLIPS[7, 19, 'M']
        self.assertEqual(keys.times(q, keys.pushes(q, 7)), (12, 17, 17, 22, None))

    def test_eleven_skips_transition(self):
        q = CLIPS[11, 142, 'M']
        a, b = [keys.times(q, keys.pushes(q, g)) for g in (11, 18)]
        self.assertEqual(a[-2:], (5, 5))
        self.assertGreater(b[-1], a[-1])

    def test_origin_from_the_matching_event(self):
        q = clip(52, PassIn=4, Block=9.5)
        r = layout(q, 'Block', (0, 0, 0), (1, 2, 3))
        sc = Obj(track_gaps={}, drive_tracks={'Block': {('example', 1): r}})
        a = keys.capture(sc, q, 'Block')
        self.assertEqual((a[0], a[2], a[5]), (q.offset + 411 + 69, 10, r.sample))

    def test_wrong_event_offset_rejected(self):
        q = clip(32, BlockStart=5, Block=5)
        r = layout(q, 'BlockStart', (0, 0, 0), (1, 2, 3))
        sc = Obj(track_gaps={}, drive_tracks={'Block': {('example', 1): r}})
        with self.assertRaises(ValueError):
            keys.capture(sc, q, 'Block')

    def test_three_times_but_no_invented_axis(self):
        p = ('sap8/c_common_3.sap', 52)
        q = replace(clip(42, BlockStart=4, Block=13, ShootOut=15), source=p[0], index=p[1])
        sc = Obj(track_gaps={p: (61, 66)}, origins={}, drive_tracks={'Block': {}, 'BlockStart': {}})
        for i, name in enumerate(keys.MARKS):
            a = keys.capture(sc, q, name)
            self.assertEqual((a[0], *a[3:]), (q.offset + 411 + 69 * i, 61, 66, None))

    def test_gap_must_be_the_known_exception(self):
        sc = Obj(track_gaps={('example', 1): (61, 66)}, drive_tracks={'Block': {}})
        with self.assertRaises(ValueError):
            keys.capture(sc, clip(19, Block=4), 'Block')

    def test_missing_7_18_has_query_addend(self):
        w = gate.ask({}, RECEIVE, 7, 18, 'F')
        self.assertEqual(w.q, f(0.1))
        self.assertLess(w.high, 0)

    def test_no_fallback_to_other_catalog(self):
        with self.assertRaises(ValueError):
            gate.ask({}, DRIVE, 18, 22, 'M')
        with self.assertRaises(ValueError):
            gate.ask(CLIPS, TIP, 7, 19, 'M')

    def test_defender_catalog_used_for_time(self):
        q = clip(40, ShootOut=17)
        a = gate.ask({**CLIPS, (11, 142, 'F'): q}, SHORT, 11, 142, 'F')
        b = gate.ask(CLIPS, SHORT, 11, 142, 'M')
        self.assertNotEqual(a.q, b.q)
        self.assertEqual(a[1:], b[1:])

    def test_touch_exact_eight(self):
        self.assertEqual(clock.touch(1, (8, 0, 0)), (1, 0x5198BC, 0x519B9A))
        self.assertFalse(clock.touch(1, (neighbor(8, 1), 0, 0)).reset)

    def test_third_dimension_counts(self):
        self.assertTrue(clock.touch(1, (7, 0, 0)).reset)
        self.assertEqual(clock.touch(1, (7, 4, 0)), (1, 0x5198BC, None))

    def test_unknown_passer_does_not_suppress_the_grant(self):
        self.assertEqual(clock.touch(1, None), (1, 0x5198BC, None))

    def test_phase_can_block_grant_not_reset(self):
        for phase in (2, 4, 7, 15):
            self.assertEqual(clock.touch(1, (1, 1, 1), phase), (None, None, 0x519B9A))

    def test_n5_no_reset_even_at_zero_distance(self):
        self.assertEqual(clock.touch(5, (0, 0, 0)), (2, 0x5197D1, None))
        with self.assertRaises(ValueError):
            clock.touch(2, None)

    def test_clock_counts_from_rx_not_first_push(self):
        p = Obj(rx=3, first=15)
        self.assertEqual([clock.read(j, p, DT, True) for j in (3, 4, 15, 16, 17)], [0, DT, 0.75, DT, 2 * DT])
        self.assertEqual(clock.read(16, p, DT, False), 13 * DT)

    def test_clock_stores_binary32_each_step(self):
        p = Obj(rx=1, first=15)
        self.assertEqual(clock.read(11, p, 0.1, False), neighbor(1.0, 1))
        self.assertEqual(clock.advance(3, 0.1, True), f(0.1))


class Bounds(TestCase):
    def test_multiple16_reference_windows(self):
        for g, n, fn, a, b in (
            (7, 19, RECEIVE, 9, 13),
            (7, 20, RECEIVE, 11, 14),
            (11, 142, SHORT, 2, 4),
            (18, 22, DRIVE, 1, 3),
            (18, 28, TIP, 2, 6),
        ):
            w = gate.ask(CLIPS, fn, g, n, 'M')
            self.assertEqual([i for i in range(25) if w.allows(i * DT)], list(range(a, b + 1)))

    def test_strict_open_at_502840(self):
        w = gate.limits(RECEIVE, 37 / 30)
        self.assertEqual(
            [w.allows(v) for v in (w.low, neighbor(w.low, 1), neighbor(w.high, -1), w.high)], [0, 1, 1, 0]
        )

    def test_round_between_subtractions(self):
        w = gate.limits(RECEIVE, 1.3)
        self.assertEqual(w.low, f(f(f(f(f(1.3) + f(0.1)) - f(0.1)) - f(0.4)) - f(0.3)))
        self.assertNotEqual(w.low, f(1.3 - 0.7))

    def test_no_extra_point_two_on_receive(self):
        self.assertTrue(gate.limits(RECEIVE, 0.65).allows(0.15))

    def test_dunk_preshift_and_open_floor(self):
        w = gate.limits(DRIVE, 13 / 30)
        self.assertEqual(w.read(0), w.extra)
        self.assertLess(w.low, 0)
        self.assertFalse(w.allows(0))
        self.assertTrue(w.allows(1 / 16))

    def test_one_ulp_around_negative_lower_is_still_below_extra(self):
        w = gate.limits(DRIVE, 13 / 30)
        data = [(x, v.time) for name, _, _, x, _, v in gate.edges(DRIVE, w) if name == '低']
        self.assertEqual(len({q for q, _ in data}), 3)
        self.assertEqual(data, sorted(data))
        self.assertFalse(any(v for _, v in data))

    def test_dunk_ceiling_exclusive(self):
        w = gate.limits(DRIVE, 13 / 30)
        self.assertEqual([v.time for a, *_, v in gate.edges(DRIVE, w) if a == '高'], [1, 0, 0])

    def test_tip_closed_at_both_ends(self):
        w = gate.limits(TIP, 0.8)
        for a in (w.low, w.high):
            self.assertTrue(w.allows(a))
        self.assertFalse(w.allows(neighbor(w.low, -1)))
        self.assertFalse(w.allows(neighbor(w.high, 1)))

    def test_142_open_then_closed(self):
        w = gate.limits(SHORT, 0.3)
        self.assertFalse(w.allows(0.1))
        self.assertTrue(w.allows(0.3))
        self.assertFalse(w.allows(neighbor(0.3, 1)))

    def test_tip_and_142_dont_time_by_shootout(self):
        for fn in (SHORT, TIP):
            self.assertEqual(gate.limits(fn, 0.3)[1:], gate.limits(fn, 0.8)[1:])

    def test_side_is_closed_but_total_is_open(self):
        w = gate.limits(RECEIVE, 37 / 30)
        a, b = reach()
        self.assertTrue(gate.fan(RECEIVE, w, 0.7, d=a, cosine=0).core)
        self.assertEqual(gate.fan(RECEIVE, w, 0.7, d=neighbor(a, 1), cosine=0).reason, '側距')
        self.assertEqual(gate.fan(RECEIVE, w, 0.7, again=b).reason, '總距')
        self.assertTrue(gate.fan(RECEIVE, w, 0.7, again=neighbor(b, -1)).core)

    def test_two_distances_can_disagree(self):
        w = gate.limits(TIP, 0.8)
        self.assertTrue(gate.fan(TIP, w, 0.2, d=4, again=1).core)
        self.assertFalse(gate.fan(TIP, w, 0.2, d=1, again=4).core)

    def test_at_zero_dot_only_side_can_reject(self):
        w = gate.limits(TIP, 0.8)
        self.assertTrue(gate.fan(TIP, w, 0.2, d=0.8, cosine=0).core)
        self.assertFalse(gate.fan(TIP, w, 0.2, d=1, cosine=0).core)

    def test_back_requires_k1(self):
        w = gate.limits(TIP, 0.8)
        v = [gate.fan(TIP, w, 0.2, k=k, cosine=-0.75) for k in (1, 2)]
        self.assertEqual([(x.core, x.back) for x in v], [(True, True), (False, False)])

    def test_back_minus_one_not_silently_clamped(self):
        a = gate.fan(DRIVE, gate.limits(DRIVE, 0.4), DT, k=1, cosine=-1)
        self.assertLess(a.side, 0)
        self.assertEqual(a.reason, '側距')

    def test_bad_dot_not_silently_clamped(self):
        with self.assertRaises(ValueError):
            gate.fan(RECEIVE, gate.limits(RECEIVE, 1), 0.5, cosine=neighbor(1, 1))

    def test_lock_is_not_a_timing_failure(self):
        a = gate.check_at(DRIVE, gate.limits(DRIVE, 0.4), DT, locked=True)
        self.assertEqual((a.reason, a.j, a.draw), ('1768', 1, None))

    def test_only_dunk_uses_lock(self):
        for fn, raw, t in ((RECEIVE, 1.2, 0.65), (TIP, 0.8, 0.25)):
            self.assertTrue(gate.check_at(fn, gate.limits(fn, raw), t, locked=True).draw)

    def test_19_does_not_retain_running_bonus(self):
        for n in (38, 39):
            self.assertEqual([gate.bonus((2, n), i) for i in range(7)], [0.5, 0.5, 1, 0.5, 0.5, 1, 1])
            self.assertEqual(gate.bonus((19, n), 5), 0)

    def test_all_four_diagnostic_columns(self):
        w = gate.limits(TIP, 0.8)
        self.assertEqual([gate.fan(TIP, w, t, d=d).j for t, d in product((0.2, 0), (1, 2))], [1, 2, 3, 4])

    def test_142_at_22_and_a_half_passes_core_not_roll(self):
        w = gate.limits(SHORT, 0.3)
        a = gate.three(w, 0.2, gate.FRONT._replace(angle=22.5))
        self.assertEqual((a.j, a.reason, a.draw), (1, '角度', None))

    def test_142_radius_at_6_25_enters_angle_arm(self):
        w = gate.limits(SHORT, 0.3)
        a = gate.FRONT._replace(radius=6.25, angle=26)
        self.assertFalse(gate.three(w, 0.2, a).draw)
        self.assertEqual(gate.three(w, 0.2, a._replace(radius=neighbor(6.25, -1))).draw, 0x4F9296)

    def test_142_back_skips_angle(self):
        a = gate.FRONT._replace(cosine=-1, angle=180, back=True)
        self.assertEqual(gate.three(gate.limits(SHORT, 0.3), 0.2, a).draw, 0x4F9773)

    def test_142_outer_distance_closed(self):
        b = band(142, True)
        w = gate.limits(SHORT, 0.3)
        for d in (b.lo, b.hi):
            self.assertTrue(gate.three(w, 0.25, gate.FRONT._replace(gap=d)).draw)


REC = gate.check_at(RECEIVE, gate.limits(RECEIVE, 1.2), 0.625)
DUNKED = gate.check_at(DRIVE, gate.limits(DRIVE, 0.43), DT, k=1)
TIPPED = gate.check_at(TIP, gate.limits(TIP, 0.8), 0.25, k=1)
THREE = gate.check_at(SHORT, gate.limits(SHORT, 0.3), 0.25)


class Comparisons(TestCase):
    def test_equal_integer_stats_are_not_exactly_sixty(self):
        for fn in (RECEIVE, DRIVE, TIP):
            self.assertEqual(draw.power(fn).base, neighbor(60, 1))

    def test_ratio_is_independent_of_clamp(self):
        a = draw.power(RECEIVE, 20, 100)
        self.assertEqual((a.tail, a.main), (-5.0, f(20 * f(0.6))))
        self.assertIsNone(draw.power(TIP).tail)

    def test_clamps_before_other_fields(self):
        self.assertEqual(draw.power(RECEIVE, 200, 1, p308=10).main, 95)
        self.assertEqual(draw.power(RECEIVE, 1, 200, other116=5).main, 5)
        with self.assertRaises(ValueError):
            draw.power(TIP, 1, 0)

    def test_position_test_only_for_group18_dunks(self):
        for state, pos in product(range(4), range(7)):
            self.assertEqual(
                draw.power(DRIVE, state=state, pos=pos).factor,
                f(0.4) if state in (1, 2) and pos in (0, 1, 3, 4) else 1,
            )
            self.assertEqual(draw.power(TIP, state=state, pos=pos).factor, 0.5 if state in (1, 2) else 1)
            self.assertEqual(draw.power(RECEIVE, state=state, pos=pos).factor, 1.0)

    def test_different_addends(self):
        opts = {'c2180': 2, 'p308': 3, 'p392': 7, 'other116': 1, 'other144': 5}
        self.assertEqual([draw.power(fn, **opts).plus for fn in (RECEIVE, DRIVE, TIP)], [4, 8, 0])

    def test_subtraction_not_scaled_by_half(self):
        v = draw.power(TIP, state=1, minus=True)
        self.assertEqual(v.before, f(0.5 * v.base - 5))
        self.assertEqual(draw.power(RECEIVE, minus=True), draw.power(RECEIVE))

    def test_dunk_late_k1_and_weak(self):
        q = draw.power(DRIVE, k=1, weak=True, c2180=21)
        self.assertEqual(q.main, f(f(q.adjusted * f(0.3)) * f(1.2)))
        self.assertEqual(draw.power(DRIVE, 180, 20, k=1).main, 90.0)
        self.assertEqual(draw.power(TIP, k=1), draw.power(TIP, k=2))

    def test_n5_asks_tail_before_bailing(self):
        r = draw.inside(REC, 5)
        self.assertEqual((r.draws, r.site, r.value, r.tail), ((0x502F96,), 0x503360, 0, -1))

    def test_no_draw_when_outside(self):
        for fn, t in ((RECEIVE, REC), (DRIVE, DUNKED), (TIP, TIPPED), (SHORT, THREE)):
            a = draw.clean(fn, t._replace(time=False, draw=None, reason='秒'))
            self.assertEqual((a.draws, a.value), ((), 0))

    def test_at_tail_boundary_only_reaction_changes(self):
        a = draw.inside(REC, first=8191)
        b = draw.inside(REC, first=8192)
        self.assertEqual(a._replace(tail=1), b)
        self.assertEqual((a.value, a.tail), (2, 0))

    def test_main_even_and_odd_edges(self):
        for p, a, b in ((False, 19660, 19661), (True, 13107, 13106)):
            self.assertEqual(draw.inside(REC, main=a, odd=p).value, 2)
            r = draw.inside(REC, main=b, odd=p)
            self.assertEqual((r.value, r.tail, r.site), (0, -1, 0x503EEF))

    def test_tail_parity_can_be_different(self):
        a = draw.inside(REC, first=0, main=0, tail_odd=True)
        self.assertEqual((a.value, a.tail), (2, 1))

    def test_7_back_flag_not_serialized(self):
        r = draw.inside(REC._replace(back=True))
        self.assertEqual((r.back, r.tail, r.value), (False, 0, 2))

    def test_18_dunk_back_flag_sent_and_tail_forced(self):
        t = DUNKED._replace(back=True)
        r = draw.dunk(t)
        self.assertEqual((r.back, r.tail, r.value), (True, 1, 2))
        self.assertFalse(draw.dunk(t, main=32767).back)

    def test_dunk_uses_group_18_power(self):
        self.assertEqual(draw.dunk(DUNKED, k=2, main=22000).value, 0)
        self.assertEqual(draw.dunk(DUNKED, k=1, main=22000).value, 2)

    def test_dunk_no_retry_comparison(self):
        r = draw.dunk(DUNKED, k=1)
        self.assertEqual(r.draws, (0x500726, 0x500ACC, 0x50124F))
        self.assertEqual((r.value, r.site), (2, 0x5018ED))

    def test_dunk_direction_not_decision(self):
        r = draw.dunk(DUNKED, flavor=32767)
        self.assertEqual((r.site, r.value, r.tail), (0x501E23, 2, 0))

    def test_dunk_rescue_not_tail_test(self):
        a = draw.dunk(DUNKED, main=32767, rescue=True, extra=9502)
        b = draw.dunk(DUNKED, main=32767, rescue=True, extra=9503)
        self.assertEqual((a.value, a.tail, a.draws[-1]), (2, 2, 0x501E84))
        self.assertEqual((b.value, b.site), (0, 0x50244F))

    def test_dunk_lock_bypasses_pool(self):
        a = draw.dunk(DUNKED._replace(reason='1768', draw=None), ultimate=True, index=1)
        self.assertEqual((a.code, a.value, a.site, a.draws), (10, 0, 0x50065F, ()))

    def test_tip_height_cannot_force_9(self):
        a = draw.shot(TIP, TIPPED, side=32767)
        self.assertEqual((a.code, a.value, a.draws), (8, 1, (0x506E03, 0x507861)))

    def test_tip_failure_skips_height(self):
        a = draw.shot(TIP, TIPPED, main=32767, swap=True)
        self.assertEqual((a.query, a.value, a.draws), (15, 0, (0x506E03,)))

    def test_142_height_fails_change_number_not_query(self):
        a = draw.shot(SHORT, THREE, side=32767)
        self.assertEqual((a.query, a.code, a.value), (8, 9, 1))

    def test_142_angle_failure_still_asks_height(self):
        a = draw.shot(SHORT, THREE._replace(draw=None, reason='角度'))
        self.assertEqual((a.value, a.draws), (0, (0x4FA12B,)))

    def test_18_candidate_omits_height_on_both_paths(self):
        for fn, x in ((SHORT, THREE), (TIP, TIPPED)):
            a = draw.shot(fn, x, code=18, side=32767)
            self.assertEqual((a.value, a.code, len(a.draws)), (1, 18, 1))

    def test_artificial_late_does_not_rewrite_query(self):
        a = draw.shot(TIP, TIPPED, late=True, swap=True)
        self.assertEqual((a.query, a.value, a.code), (8, 0, 15))
        self.assertEqual(a.draws, (0x506E03,))

    def test_temporary_pair_not_necessarily_19(self):
        self.assertEqual(
            [draw.temporary(i) for i in (RECEIVE, DRIVE, SHORT, TIP, EMPTY)],
            [(1, 19), (19, 6), (19, 19), (19, 19), (19, 19)],
        )


class Coordinates(TestCase):
    attacker = (0, 2, 0)
    defender = (1, 0, 0)
    root = (1, 3, 4)
    ball = (2, 5, 6)
    start = (4, 5, 6)
    keep = ((2, 3, 4), (5, 6, 7))

    def place(self, call, back=False):
        return vector.place(
            call, self.attacker, self.defender, self.root, self.ball, self.start, back=back, keep=self.keep
        )

    def test_only_y_of_ball(self):
        q = self.place(draw.inside(REC))
        self.assertEqual((q.target.start, q.target.position), ((1, 0, 4), (1, 5, 4)))
        self.assertTrue(q.copy)

    def test_velocity_flatten_before_normalizing(self):
        self.assertEqual(self.place(draw.inside(REC)).target.velocity, (-3, -10, 0))

    def test_back_changes_only_landing(self):
        call = draw.inside(REC)
        a, b = self.place(call), self.place(call, True)
        self.assertEqual(b.calls[-1], 0x503700)
        self.assertEqual(b.target, a.target._replace(start=(4, 0, 6)))

    def test_miss_preserves_old_vectors_and_unflattened_y(self):
        for r in (draw.inside(REC, 5), draw.inside(REC, main=32767)):
            a = self.place(r, True)
            self.assertFalse(a.copy)
            self.assertEqual(a.target.start, self.start)
            self.assertEqual(a.target[-2:], self.keep)

    def test_outside_one_unit_in_3d(self):
        a = self.place(draw.inside(REC._replace(space=False)), True)
        self.assertEqual(a.calls, (0x503F81,))
        self.assertAlmostEqual(a.target.start[1], 0.6)
        self.assertAlmostEqual(a.target.start[2], 0.8)

    def test_negative_delay_is_valid(self):
        q = vector.probe(CLIPS, DEFENSE, 18, 28, 'M', 8, 0.125)
        self.assertLess(q.time, 0)
        self.assertFalse(q.late)
        self.assertTrue(vector.probe(CLIPS, DEFENSE, 18, 28, 'M', 8, q.out).late)

    def test_142_horizontal_step_overwrites_saved_x(self):
        a, b = vector.toward(11, self.attacker, (10, 0, 0), self.defender, (10, 4, 0))
        self.assertEqual((a, b), ((2, 0, 0), (2, 4, 0)))

    def test_tip_saved_half_unit_in_3d(self):
        q = vector.toward(18, (0, 0, 0), (3, 4, 0), self.defender, (1, 20, 3))
        self.assertAlmostEqual(q[1][0], 2.7, 6)
        self.assertAlmostEqual(q[1][1], 3.6, 6)
        self.assertEqual(q[0][1], 0)

    def test_tip_prediction_discarded_even_if_back(self):
        a = vector.toward(18, (1, 0, 0), (3, 0, 0), self.defender, (1, 1, 1), self.start)
        b = vector.toward(18, (1, 0, 0), (3, 0, 0), self.defender, (3, 9, 4), self.start)
        self.assertEqual(a, b)
        self.assertEqual(a, ((4, 0, 6), (2.5, 0, 0)))


class Accounting(TestCase):
    def tally(self, candidate, t=None, sent=None, enabled=True, initial=meter.BLANK):
        p = entry.first([candidate], BOOK)
        return meter.add(MAP, p, t, sent or meter.empty_call(), enabled, initial)

    def test_unselected_still_has_two_writes(self):
        self.assertEqual(self.tally(Candidate(2, 7, 42)).offsets, (1, 0))

    def test_class_zero_does_not_take_column_five(self):
        self.assertEqual(self.tally(Candidate(2, 11, 55, True)).offsets, (0,))
        self.assertEqual(self.tally(Candidate(2, 11, 142)).offsets, (182, 0))

    def test_mapping_of_twenty_is_64(self):
        a = self.tally(Candidate(2, 7, 20), REC, draw.inside(REC))
        self.assertEqual((a.k, a.offsets), (47, (332, 331, 0)))

    def test_success_after_diagnostic_before_common(self):
        a = self.tally(Candidate(2, 7, 19), REC, draw.inside(REC))
        self.assertEqual((a.diagnostic, a.success, a.offsets), (0x502E0A, 0x5033B3, (87, 86, 0)))

    def test_guarded_out_no_flag(self):
        a = self.tally(Candidate(2, 7, 19), REC, draw.inside(REC), False)
        self.assertEqual((a.flag, a.offsets, a.ledger), (False, (), meter.BLANK))

    def test_n5_can_set_flag(self):
        a = self.tally(Candidate(2, 7, 19), REC, draw.inside(REC, 5))
        self.assertTrue(a.flag)
        self.assertEqual(a.offsets, (87, 0))

    def test_locked_dunk_row_zero(self):
        t = DUNKED._replace(draw=None, reason='1768')
        a = self.tally(Candidate(2, 18, 22, True), t, draw.dunk(t))
        self.assertEqual((a.k, a.j, a.flag, a.success), (0, 1, True, None))

    def test_rescue_has_different_write(self):
        a = self.tally(Candidate(2, 18, 22, True), DUNKED, draw.dunk(DUNKED, main=32767, rescue=True))
        self.assertEqual((a.success, a.offsets), (0x501ED1, (3, 2, 0)))

    def test_bad_angle_still_increments_column_one(self):
        t = THREE._replace(draw=None, reason='角度')
        a = self.tally(Candidate(2, 11, 142, True), t, draw.shot(SHORT, t))
        self.assertEqual((a.offsets, a.flag), ((178, 0), True))

    def test_block_in_only_reads_local_entry_once(self):
        a = self.tally(Candidate(2, 7, 19), REC, draw.inside(REC))
        b = meter.at_mark(a.ledger, (19, 10), 'BlockIn', 2, MAP, (11, 142), 7, True)
        self.assertEqual((b.code, b.offset, b.after), (13, None, 6))
        self.assertEqual(b.ledger.read()[0], 0)

    def test_counter_wrap_and_priority(self):
        for prior, want in ((meter.BLANK.change(86, -1), 0), (meter.BLANK.change(352), 1)):
            a = self.tally(Candidate(2, 7, 19), REC, draw.inside(REC), initial=prior)
            self.assertEqual(a.ledger.read()[0], want)

    def test_other_side_at_actual_marker(self):
        for pair, where in (((11, 142), 183), ((7, 20), 337), ((18, 22), 92), ((1, 19), 8)):
            a = meter.at_mark(meter.BLANK, (19, 10), 'BlockIn', 2, MAP, pair, 2, True)
            self.assertEqual((a.code, a.offset, a.ledger.data[where]), (None, where, 1))

    def test_tip_uses_0_at_press_12_at_out(self):
        a = self.tally(Candidate(2, 18, 28, True), TIPPED, draw.shot(TIP, TIPPED))
        self.assertEqual(a.offsets, (3, 2, 0))
        b = meter.at_mark(meter.BLANK, (19, 8), 'BlockOut', 1, MAP, (18, 28), 2, True)
        self.assertEqual((b.store, b.offset), (0x50DDA3, 92))

    def test_inactive_mode_does_not_block_own_v89(self):
        x = meter.at_mark(meter.BLANK, (19, 8), 'BlockOk', 1, MAP, (11, 142), 7, False)
        self.assertEqual((x.v89, x.code), (0x5301BE, 0))


class Polls(Fixtures):
    def slots(self, s, order=2):
        return [x.i for x in s.frames if one(s, x.i, order).value]

    def test_pass_first_b_pass(self):
        s = self.scenes['續55']
        a = s.frames[0]
        self.assertEqual(
            (a.i, a.before.ball.keys.state, a.before.ball.keys.pending, a.end.keys.state), (5, 1, (4,), 4)
        )

    def test_pass_in_pre_post_and_end(self):
        x = self.scenes['續55'].at(13)
        self.assertEqual((x.before.ball.keys.key, x.before.clock.elapsed), (1, 0.75))
        self.assertEqual((x.after.ball.keys.key, x.after.clock.elapsed), (2, DT))
        self.assertEqual((x.after.ball.keys.state, x.after.ball.keys.pending, x.end.keys.state), (4, (1,), 1))

    def test_no_local_latch_pass_clock_can_reenter(self):
        s = relay(self.samples, self.pops)
        self.assertEqual(self.slots(s), [9, 10, 11, 12, 21, 22, 23, 24, 25])
        self.assertEqual(self.slots(s, 7), [i + 1 for i in self.slots(s)])

    def test_far_passer_no_second_window(self):
        s = relay(self.samples, self.pops, delta=(7, 4, 0))
        self.assertEqual(self.slots(s), list(range(9, 14)))
        self.assertEqual(s.at(13).after.ball.keys.key, 2)

    def test_n5_goes_to_board_after_b_pass(self):
        s = relay(self.samples, self.pops, name='正面')
        self.assertEqual(self.slots(s), [])
        self.assertEqual(one(s, 13).sent.draws, (0x502F96,))
        self.assertIsNone(one(s, 14).sent)

    def test_42_consumes_but_has_no_target(self):
        s = self.scenes['續142']
        x = one(s, 14)
        self.assertEqual((x.pick.key, x.gate.clear, x.fn, x.value), (None, 0x4C6DEA, EMPTY, 0))

    def test_local_and_pop_first_tick(self):
        q = keys.pushes(CLIPS[11, 142, 'M'], 11)
        a, b = (list(alley_clock.run(142, q, DT, 1.16, on_pop=flag)) for flag in (False, True))
        self.assertEqual((a[0].step, a[0].atoms, b[0].step), (0, ('Alleyoop',), 1))
        self.assertEqual(a[1].clock.elapsed, b[0].clock.elapsed + DT)
        self.assertEqual(a[5].clock.early, b[4].clock.early + DT)
        self.assertEqual(a[5].clock.extra, b[4].clock.extra)
        self.assertEqual([x.clock.elapsed for x in a[5:]], [x.clock.elapsed for x in b[4:]])
        self.assertEqual(a[-1], b[-1])

    def test_pops_use_actions_on_same_step(self):
        x = self.scenes['續142'].at(15)
        self.assertEqual(
            (x.pop, x.before.pair, x.before.clock, x.after.clock.elapsed), (1007, (11, 142), Clock(), DT)
        )
        self.assertEqual(x.when(7), x.before)
        self.assertEqual(x.when(2), x.after)

    def test_wrong_extra_tick_would_change_first_slot(self):
        s = self.scenes['續142']
        self.assertEqual(self.slots(s), [16, 17, 18])
        self.assertEqual(self.slots(s, 7), [17, 18, 19])
        self.assertFalse(one(s, 15).value)
        self.assertEqual(one(s, 19).fn, EMPTY)

    def test_no_second_7_window_after_1007(self):
        for name in ('續55', '續56'):
            s = self.scenes[name]
            self.assertEqual(self.slots(s), [9, 10, 11, 12])
            self.assertEqual(one(s, 21).fn, EMPTY)

    def test_different_solution_different_expiry(self):
        a, b = [self.scenes['續' + str(n)] for n in (55, 56)]
        self.assertEqual((a.out, b.out, a.due, b.due), (24, 24, 24, 35))

    def test_142_limit_keeps_fraction_through_anim_end(self):
        s = self.scenes['續142']
        self.assertEqual(s.limit, f(f(1.16) + f(0.1)))
        self.assertTrue(s.at(27).after.clock.active)
        self.assertEqual((s.at(27).after.pair, s.due), ((1, 19), 39))

    def test_waiting_and_1011_arent_equivalent(self):
        s = self.scenes['補28']
        self.assertEqual((one(s, 14).fn, one(s, 15).fn), (None, EMPTY))
        self.assertEqual(s.at(15).before.pair, (16, 1))

    def test_first_18_has_grant_before_update_not_yet_consumed(self):
        x = self.scenes['補22'].at(16)
        self.assertTrue(x.before.other)
        self.assertEqual(x.before.ball.keys, (2, 1, 2, 1, (1,)))
        self.assertEqual((x.end.keys.state, x.end.lob), (1, False))

    def test_dunk_first_tick_cannot_borrow_other_order(self):
        s = self.scenes['補22']
        self.assertEqual([one(s, 16, o).value for o in (7, 2)], [0, 2])
        self.assertEqual(self.slots(s, 7), [17, 18, 19])

    def test_no_first_grant_on_1016_zero(self):
        s = lob(22, 0)
        self.assertIsNone(s.at(16).reset)
        self.assertEqual(s.at(16).end.keys.key, 1)
        self.assertEqual((self.slots(s), s.out, s.due), ([], None, None))

    def test_positive_fourth_zero_token_still_releases(self):
        s = lob(28, 1, 0)
        self.assertEqual((s.out, s.due, s.token), (30, 51, 0))

    def test_double_grant(self):
        s = self.scenes['補28']
        x = next(q for q in s.frames if 'BallIn' in q.atoms)
        self.assertEqual((x.before.ball.keys.prev, x.after.ball.keys.prev), (1, 2))

    def test_tip_five_positive_polls(self):
        s = self.scenes['補28']
        self.assertEqual(self.slots(s), list(range(17, 22)))
        self.assertEqual(self.slots(s, 7), list(range(18, 23)))

    def test_no_late_drain_at_instant_expiry(self):
        for name in ('補22', '續55'):
            s = self.scenes[name]
            x = s.at(s.out)
            self.assertTrue(x.due)
            self.assertEqual(x.after.ball.keys.pending, (2,))
            self.assertEqual((x.after.ball.keys.state, x.end.keys.state), (3, 2))

    def test_scene_bounds_and_order(self):
        s = self.scenes['補28']
        for i in (13, 52):
            with self.assertRaises(ValueError):
                s.at(i)
        with self.assertRaises(ValueError):
            s.at(17).when(1)


class Markers(Fixtures):
    def test_push_includes_the_load(self):
        a = self.starts[8, 'M']
        self.assertEqual((a.at(22, 'BlockIn'), a.at(22, 'BlockOut'), a.at(22, 'AnimEnd')), (29, 30, 38))
        self.assertIsNone(a.at(22, 'CatchIn'))

    def test_two_names_on_same_push_not_coalesced(self):
        m, atoms = reply.motion(DEFENSE, 9)
        self.assertEqual(m.inside, m.out)
        self.assertEqual(atoms[:2], ((9, 'BlockIn'), (9, 'BlockOut')))

    def test_second_candidate_has_same_proposal(self):
        d = one(self.scenes['補28'], 18)
        self.assertEqual(
            [(a.code, a.value) for a in (reply.choose(d, j) for j in range(3))], [(8, 1), (9, 1), (10, 1)]
        )

    def test_candidate_swap_not_allowed_for_receiver(self):
        with self.assertRaises(ValueError):
            reply.choose(one(self.scenes['續55'], 9), 1)

    def test_release_choice_by_current_group(self):
        for a, v in product((False, True), repeat=2):
            self.assertEqual(reply.launch(11, a, v), 0x4E6A8C if a else None)
            self.assertEqual(reply.launch(18, a, v), 0x51357C if v else None)
            for g in (1, 7, 20, 35):
                self.assertIsNone(reply.launch(g, a, v))

    def test_only_142_marks_before_reply(self):
        a, b = self.play('三分回零'), self.play('對照零')
        self.assertEqual(
            [(r.frames[0].fields.mark, r.reply, r.fire.fields.mark) for r in (a, b)],
            [(True, 0, True), (False, 0, False)],
        )

    def test_same_batch_reverse_changes_stored_token(self):
        a, b = self.play('回先').at(19), self.play('回後').at(19)
        self.assertEqual([e.cause for e in a.changes], ['1008', '1007'])
        self.assertEqual([e.cause for e in b.changes], ['1007', '1008'])
        self.assertEqual(a.fields, (10000, False, 0, 2))
        self.assertEqual(b.fields, (0, True, 10000, 2))

    def test_q_pop_bounds(self):
        for pop in (17, 18, 52):
            with self.assertRaises(ValueError):
                self.play('提早', pop=pop)
        with self.assertRaises(ValueError):
            self.play('提早', reverse=True)

    def test_same_ordered_effects_different_active_clock(self):
        a, b = self.play('出後清'), self.play('清後出')
        self.assertEqual(a.cut.i, b.cut.i)
        self.assertEqual(a.cut.end, b.cut.end)
        self.assertEqual(a.cut.end.keys, (2, 2, 2, 3, ()))
        self.assertFalse(a.cut.mid.clock.active)
        self.assertTrue(b.cut.mid.clock.active)
        self.assertIsNone(a.due)
        self.assertEqual(b.due.i, 51)

    def test_clear_first_preserves_pending_until_ball_pass(self):
        x = self.play('清後出').at(30)
        self.assertEqual([a.ball.keys.state for a in x.steps], [1, 3])
        self.assertEqual([a.ball.keys.pending for a in x.steps], [(2,), (2,)])
        self.assertEqual((x.mid.clock.armed, x.mid.clock.elapsed), (False, DT))

    def test_armed_false_but_18_can_launch(self):
        q = self.play('提早')
        self.assertFalse(q.fire.before.clock.armed)
        self.assertEqual(q.fire.two.fired, 0x51357C)
        self.assertEqual(q.fire.fields.token, 0)
        self.assertEqual(q.fire.mid.ball.keys.pending, ())
        self.assertEqual(q.fire.end.keys.state, 3)

    def test_value_one_nine_interrupts_even_18(self):
        r = self.play('換九')
        self.assertEqual(r.cut.mid.pair, (35, 1))
        self.assertIsNone(r.fire)
        self.assertEqual(r.end, (2, 2, 2, 1, ()))

    def test_value_two_repeats_reaction_then_becomes_six(self):
        r = self.play('灌極早')
        self.assertEqual(r.cut.cut.plays, ((20, 30), (20, 30)))
        self.assertEqual(r.cut.fields.value, 6)
        self.assertEqual(r.cut.mid.ball.keys.pending, (2, 2))

    def test_accepted_1016_already_active_on_press_step(self):
        x = self.play('灌極早').at(16)
        self.assertEqual([u.cause for u in x.changes], ['1016', 'D'])
        self.assertEqual((x.fields.token, x.before.ball.keys.pending), (10000, (1,)))

    def test_two_pending_writes_on_different_steps_change_the_last_backup(self):
        a, b = self.play('出後清'), self.play('清後出')
        self.assertEqual(a.end.backup, 3)
        self.assertEqual(b.end.backup, 2)
        self.assertEqual(a.end.key, b.end.key)

    def test_due_first_both_queues_and_rolling_backup(self):
        q = self.play('同框先出')
        k = q.due.steps[0].ball.keys
        self.assertEqual((k.state, k.pending), (3, (2,)))
        self.assertEqual((q.end.state, q.end.backup), (2, 2))

    def test_cut_before_55_release(self):
        q = self.play('同框先封')
        self.assertEqual((q.cut.i, q.cut.mid.pair, q.fire, q.due), (24, (20, 30), None, None))

    def test_pop_after_old_clip_interruption(self):
        a, b = self.play('清再套'), self.play('套再清')
        self.assertEqual((a.cut.i, a.cut.mid.pair, a.at(19).before.pair), (18, (20, 30), (11, 55)))
        self.assertEqual((a.fire.i, a.due.i, a.due.fields.token), (24, 24, 10000))
        self.assertIsNone(b.fire)
        self.assertEqual(b.cut.steps[0].pair, (11, 55))

    def test_tie_at_late_expiry(self):
        a, b = self.play('三分期先'), self.play('三分封先')
        self.assertEqual((a.fire.i, b.fire.i, a.cut.i, b.cut.i), (19, 19, 39, 39))
        self.assertEqual(a.due.i, 39)
        self.assertIsNone(b.due)

    def test_no_catch_when_only_blocking(self):
        for name, c in game.CASES.items():
            if c.route in self.scenes:
                r = self.play(name)
                self.assertEqual(r.end.key, 2)
                self.assertLessEqual(r.frames[-1].i, self.scenes[c.route].due)

    def test_no_reader_before_or_past_stop(self):
        q = self.play('提早')
        for i in (17, 52):
            with self.assertRaises(ValueError):
                q.at(i)

    def test_clearing_18_does_not_grant_but_catch_does(self):
        x = self.play('清後出').cut.before
        for k in ('BlockOut', 'CatchIn'):
            e = event((19, 4), k, 3)
            if e.queue:
                self.assertEqual(game.intervene(x, e).ball.keys, x.ball.give(7).keys)
            else:
                self.assertEqual(k, 'BlockOut')


class Sweep(Fixtures):
    def test_nominal_time_later_than_classified_end(self):
        r = self.play('灌對調')
        self.assertEqual(r.motion.at(r.case.pop, 'BlockIn'), 26)
        self.assertEqual((r.due.i, r.cut), (25, None))

    def test_equal_step_tie_depends_on_who_runs_first(self):
        self.assertFalse(race.before(30, 30, 2))
        self.assertTrue(race.before(30, 30, 7))
        t = self.scenes['補28']
        m = self.starts[8, 'M']
        self.assertEqual([race.slot(30, t, m, x) for x in (2, 7)], ['出後清', '再出'])
        self.assertEqual([race.slot(51, t, m, x) for x in (2, 7)], ['雙排', '出後清'])

    def test_install_is_before_both_actors(self):
        s = self.scenes['續55']
        m = self.starts[10, 'M']
        for o in (2, 7):
            self.assertEqual([race.slot(i, s, m, o) for i in (18, 19)], ['清再套', '換段先'])

    def test_aggregate_keeps_only_one_resume_bucket(self):
        d = dict(zip(race.CLASSES, (1, 2, 4, 8, 16, 32), strict=True))
        self.assertEqual(race.bucket(d), (1, 6, 8, 16, 32))

    def test_each_possible_pop_once(self):
        s = self.scenes['補28']
        for order, want in ((2, (0, 3, 21, 1, 8)), (7, (0, 4, 21, 0, 8))):
            rows = []

            def log(table, *args, rows=rows):
                if table == 'deny-race':
                    rows.append(args[3])

            m, counts = race.sweep(s, one(s, 18, order), self.starts, '補28', order, 18, log)
            self.assertEqual((m, race.bucket(counts)), (27, want))
            self.assertEqual(rows, list(range(19, 52)))

    def test_nominal_cut_against_every_synthetic_case(self):
        for name, q in game.CASES.items():
            if q.route not in self.scenes:
                continue
            r = self.play(name)
            why = game.verdict(self.scenes[q.route], r)
            self.assertIn(why, (*race.CLASSES, '回零'))


class SeparateClients(Fixtures):
    def view(self, name, me=2):
        r = self.play(name)
        return score.perspective(self.scenes[r.case.route], r, me, self.samples)

    def visits(self, name, points):
        r = self.play(name)
        s = self.scenes[r.case.route]
        v = self.view(name)
        d = score.Decision(v, bool(v.out and s.goal[0] == 11), points)
        return list(score.visits(s, r, d)), d

    def test_2_already_switched_on_the_interrupting_tick(self):
        self.assertEqual(self.view('清再套'), (17, 18, None, None, None, None))
        self.assertEqual(self.view('清再套', 7), (None, 19, 24, 10000, 24, 10000))

    def test_1007_overwrites_earlier_1008(self):
        a, b = [self.view('同框先出', m) for m in (7, 2)]
        self.assertEqual((a.start, b.start, a.token, b.token), (19, 18, 10000, 10000))
        self.assertEqual(a.due, b.due)

    def test_only_remote_game_sees_both_pops(self):
        self.assertEqual(self.view('回先'), self.view('回後'))
        self.assertEqual([self.view(n, 7).value for n in ('回先', '回後')], [10000, 0])

    def test_launch_and_expiry_token_need_not_agree(self):
        a = self.view('三分期先')
        self.assertEqual((a.latch, a.start, a.out, a.value, a.due, a.token), (13, 14, 19, 10000, 39, 0))

    def test_both_clients_install_1016_at_same_step(self):
        self.assertEqual(self.view('清後出'), self.view('清後出', 7))
        self.assertIsNone(self.view('清後出').latch)

    def test_1007_resets_124_not_the_block_mark(self):
        ops, _ = self.visits('清再套', None)
        self.assertEqual([op for op, *_ in ops], [1008, 1007])
        a, b = ops[1][-2:]
        self.assertEqual((a.flag, a.h124, b.flag, b.h124), (2, 1, 3, 0))
        self.assertEqual((b.h116, b.node(7).mark, b.node(2).credit), (1, 1, 0))

    def test_non_exception_and_board_differ(self):
        h = score.initial()._replace(h100=1, h101=1, h120=1, h124=1, h128=1, h232=1)
        a, b = score.install(h, 11, 142), score.install(h, 18, 28)
        self.assertEqual(a, score.install(score.initial(), 11, 142))
        self.assertEqual((b.h100, b.h101, b.h120, b.h124, b.h128, b.h232), (1, 1, 1, 1, 1, 1))

    def test_1016_needs_previous_node(self):
        with self.assertRaises(ValueError):
            score.install(Host(), 18, 25)

    def test_dont_route_other_numbers_to_non_exception(self):
        with self.assertRaises(ValueError):
            score.install(score.initial(), 11, 2)

    def test_no_report_is_not_zero(self):
        ops, d = self.visits('出後清', None)
        self.assertIsNone(score.scoring(ops[-1][-1], d))
        ops, d = self.visits('清後出', 0)
        v = score.scoring(ops[-1][-1], d)
        self.assertFalse(v.read)
        self.assertEqual(v.gate, '未讀')

    def test_submitted_two_not_erased_retroactively(self):
        ops, d = self.visits('同框先出', 2)
        self.assertEqual([v[0] for v in ops], [1008, 1007, 6703])
        self.assertEqual(score.scoring(ops[-1][-1], d).after.totals, (10, 7))

    def test_order_of_6703_and_1008(self):
        a, _ = self.visits('三早封', None)
        b, d = self.visits('三分期先', 0)
        self.assertEqual([x[0] for x in a], [1007, 1008, 6703])
        self.assertEqual([x[0] for x in b], [1007, 6703, 1008])
        self.assertEqual([(h.pending, h.hold) for h in (a[-1][-1], b[-1][-1])], [(0, 0), (1, 0)])
        self.assertFalse(score.scoring(b[-1][-1], d).read)

    def test_rejected_block_does_not_reject_goal(self):
        for name, points in (('對照零', 2), ('三分回零', 3)):
            ops, d = self.visits(name, points)
            self.assertEqual(ops[1][2], 0)
            self.assertEqual(score.scoring(ops[-1][-1], d).after.totals, (8 + points, 7))


def again(s, o, i, gap, delay, *, key='D', old=0):
    q = one(s, i, o)
    return second.ask(BOOK, q.fn, q.sent, s.at(i + gap).before, key, gap, delay, old, s.k)


class SecondEdge(Fixtures):
    def test_probe_space(self):
        m = list(second.variants())
        self.assertEqual(len(set(m)), 24)
        self.assertEqual(sum(not a for _, a, _ in m), 4)

    def test_unreceived_not_a_zero_reply(self):
        s = self.scenes['續142']
        a, b = again(s, 2, 16, 1, 0), again(s, 2, 16, 1, 1, old=1)
        self.assertEqual((a.reply, a.at.value, a.result.value), (None, 1, 3))
        self.assertEqual((b.reply, b.at.value, b.result.value), (0, 0, 0))

    def test_press_second_before_first_pop(self):
        a = again(self.scenes['續142'], 2, 16, 1, 0)
        self.assertEqual(a.at, ((19, 19), 1, DT))
        self.assertEqual((a.target, a.result.code, a.result.value), (CATCH, 4, 3))

    def test_follow_can_be_after_release(self):
        s = self.scenes['續142']
        a = again(s, 7, 19, 3, 1)
        self.assertTrue(s.at(22).before.clock.active)
        self.assertEqual((a.at.timer, a.result.value), (2 * DT, 3))

    def test_reset_1844_does_not_extend_u_window(self):
        s = self.scenes['續142']
        for key, action in (('D', 20), ('S', 30)):
            a = again(s, 7, 19, 4, 4, key=key)
            self.assertEqual((a.at.timer, a.actions[-1], a.target), (0, action, None))

    def test_order_of_release_and_second_down(self):
        a = again(self.scenes['續142'], 2, 16, 1, 1)
        self.assertEqual((a.actions, a.first, a.second), ((-20, -13, -20, 21), 0, 1))

    def test_s_cant_use_142_even_after_pop(self):
        s = self.scenes['續142']
        a, b = [again(s, 2, 16, 1, j, key='S') for j in (0, 1)]
        self.assertEqual(a.result.cause, '本號')
        self.assertEqual((b.target, b.result.cause), (DUNK, '對手'))

    def test_502840_cannot_chain_without_entering_19(self):
        s = self.scenes['續55']
        a, b = [again(s, 2, 9, 1, j) for j in (0, 1)]
        self.assertEqual((a.at.pair, a.target), ((1, 19), None))
        self.assertEqual((b.at.pair, b.result.cause), ((19, 10), '對手'))

    def test_temporary_six_changes_which_early_return(self):
        s = self.scenes['補22']
        self.assertEqual([again(s, 2, 16, 1, 0, key=k).result.cause for k in ('D', 'S')], ['本號', '對手'])

    def test_tip_first_one_but_still_wrong_enemy(self):
        a = again(self.scenes['補28'], 2, 18, 1, 1)
        self.assertEqual((a.reply, a.result.cause, a.result.site), (1, '對手', None))

    def test_18_zero_reply_and_s_can_prompt_zero(self):
        a = again(self.scenes['補28'], 2, 18, 1, 1, key='S', old=1)
        self.assertEqual((a.result.code, a.result.value, a.result.site), (17, 0, 0x4E957C))

    def test_character_timeout_even_if_21_delivered(self):
        x = second.Reading((19, 8), 1, f(0.2))
        a, _, _, r = second.follow(BOOK, (11, 142), 'D', 2, x)
        self.assertEqual((a[-1], r.cause, r.clear), (21, '超時', False))

    def test_bad_received_step_rejected(self):
        with self.assertRaises(ValueError):
            again(self.scenes['續142'], 2, 16, 2, 3)
        with self.assertRaises(ValueError):
            again(self.scenes['續142'], 2, 16, 2, 0, old=1)


class SecondReturn(Fixtures):
    def twin(self, q, record=None):
        s = self.scenes['續142']
        o, i, gap, delay = q.key
        d = one(s, i, o)
        t = again(s, o, i, gap, delay)
        return catch.play(s, d, t, q, self.starts, record)

    def test_host_mark_formed_then_consumed(self):
        (_, _, a), (_, _, b) = catch.sequence((1, 3), Host())
        self.assertEqual((a.value, a.after.h124, a.after.node(7).mark), (1, 1, 1))
        self.assertEqual((b.value, b.after.h120, b.after.node(7).mark), (3, 1, 0))
        self.assertEqual((b.after.key, b.after.node(7).credit, b.clock), (7, 1, 24))

    def test_reverse_order_no_previous_mark(self):
        a, b = catch.sequence((3, 1), Host())
        self.assertEqual((a[2].reason, a[2].value, b[2].value), ('296', 0, 1))

    def test_prior_124_blocks_both_in_this_sequence(self):
        self.assertEqual([r.value for _, _, r in catch.sequence((1, 3), Host(h124=1))], [0, 0])

    def test_catch_is_fifth_push(self):
        x = self.twin(catch.Plan(2, 16, 1, 17, 18))
        self.assertEqual((x.fire, x.knock, x.grant, x.ok1, x.ok3), (19, None, 22, None, 23))
        self.assertEqual(x.keys, (7, 2, 1, 3, ()))

    def test_press_before_pop_cannot_switch_playback(self):
        q = catch.Plan(2, 16, 1, 18, 19)
        self.assertEqual(q.key[-1], 0)
        self.assertEqual(self.twin(q).grant, 23)

    def test_changed_number_before_playback(self):
        rows = {}

        def log(table, *fields):
            a = dict(zip(catch.TABLES[table].split(), fields, strict=True))
            rows[a['step']] = a

        self.twin(catch.Plan(2, 16, 1, 17, 18), log)
        self.assertEqual(
            (rows[17]['beforeU'], rows[17]['nowPair'], rows[17]['play'], rows[17]['C1744']),
            ('19:8', '19:4', 8, 1),
        )
        self.assertEqual((rows[18]['play'], rows[18]['C1744']), (4, 3))
        self.assertEqual((rows[22]['afterKey'], rows[22]['pending'], rows[22]['end1272']), (7, '1', 1))

    def test_on_the_old_out_step(self):
        x = self.twin(catch.Plan(2, 16, 1, 17, 25))
        self.assertEqual((x.knock, x.grant, x.keys.backup), (None, 29, 3))

    def test_one_tick_after_old_out(self):
        x = self.twin(catch.Plan(2, 16, 1, 17, 26))
        self.assertEqual((x.knock, x.grant, x.keys.backup), (25, 30, 2))
        self.assertIsNone(x.ok1)

    def test_both_oks_one_grant(self):
        x = self.twin(catch.Plan(2, 16, 1, 17, 27))
        self.assertEqual((x.ok1, x.grant, x.ok3, x.keys.prev), (26, 31, 32, 2))

    def test_switch_after_142_returns_to_stance(self):
        x = self.twin(catch.Plan(7, 19, 3, 23, 33))
        self.assertEqual((x.knock, x.grant, x.ok3, x.keys.key), (31, 37, 38, 7))

    def test_fifo_and_future_step_required(self):
        for first, next_ in ((17, 17), (19, 18)):
            with self.assertRaises(ValueError):
                self.twin(catch.Plan(2, 16, 1, first, next_))

    def test_plan_space_and_boundary(self):
        hits = {(2, 16, gap, delay) for gap in (1, 2, 3) for delay in range(gap + 1)}
        all_plans = list(catch.plans(hits))
        self.assertEqual(len(set(all_plans)), 116)
        self.assertTrue(all(q.key in hits for q in all_plans))
        self.assertEqual(sum(q.second - q.first > 8 for q in all_plans), 24)
        self.assertEqual(sum(q.second - q.first > 9 for q in all_plans), 12)

    def test_explicit_arithmetic_vs_both_updates(self):
        s = self.scenes['續142']
        for q in catch.PICKS:
            x = self.twin(q)
            self.assertEqual(catch.check_bounds(s, q, self.starts[8, 'M'], self.starts[4, 'M'], x), q.first + 8)
