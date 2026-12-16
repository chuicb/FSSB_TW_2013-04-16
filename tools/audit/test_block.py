"""Finite synthetic 1008, 1242 and 1243 examples. No bin, C source, tables, XML, clock or random calls."""

from collections import Counter
from dataclasses import replace
from decimal import Decimal
from itertools import product
from struct import pack
from typing import ClassVar
from unittest import TestCase
from unittest.mock import patch

import block_adjust as adjust
import block_apply as playback
import block_ball as ball
import block_clips as clips
import block_contact as contact
import block_draw as draw
import block_drive as drive
import block_example as example
import block_host as host
import block_next as rebound
import block_notices as notices
import block_predict as predict
import block_prior as prior
import block_race as race
import block_range as zone
import block_relay as relay
import block_render as render
import block_retry as retry
import block_route as route
import block_second as second
import block_start as start
import block_vector as vector
from block_example import Case
from block_host import Host, Node, accept
from block_probe import CATCH, DUNK, EMPTY, SHORT
from block_range import BEHIND, CENTER, FRONT
from block_start import TOKEN
from board_context import Candidate, select
from board_relay import NEGATIVE
from client import single as f
from jumper_ball import Clocks
from jumper_curve import sample
from jumper_origin import GOAL
from origins import Sample, TrackKey
from passing_precision import value, word
from passing_ranges import neighbor
from pick_notices import sweep
from releases import query_time
from solutions import Grid, Segment, Solution
from step_spatial import ZERO, length, vec
from timelines import Clip, Event

DT = 0.125
STAND = (1, 19)
JUMP = (11, 1)
DRIVE = (11, 6)
BOOK = route.Book({1: 1, 3: 0, 6: 5}, {}, {1: 1, 3: 1}, {6: 1})
TARGET = (-8, 2, 0)


def clip(frames, *keys):
    def event(name, i):
        r = f(i / frames)
        return Event(pack('<f', r), name, r)

    return Clip('fixture', 1, 40, 'example', b'', 30, frames, b'', tuple(event(*k) for k in keys))


def tracks(a=(0, 1, -1), b=(0, 2, -0.25)):
    return Sample(451, 30, 0.5, 15, 15, 61, TrackKey(59, 30, 1000, 0.5, a), TrackKey(60, 30, 2000, 0.5, b))


def solution(tag='success', t='.96875'):
    # Simple first parabola in the positive half. No dependency on the published motion files.
    duration = Decimal(t)
    coeff = tuple(map(Decimal, (0, 1, 8, -4, 4, 2, 0, 0, 0)))
    q = Segment(duration, duration, f(duration), Decimal(0), (9, 2, 0), coeff)
    return Solution(0, tag, 0, False, duration, (8, 2, 0), (q,), Decimal(0), (9, 2, 0), (-1, 0, 0))


def fixtures():
    q = {}
    for tag in 'MF':
        q[4, tag] = clip(36, ('CatchIn', 6), ('BlockOk', 8 if tag == 'M' else 9))
        q[8, tag] = clip(28, ('BlockIn', 11), ('BlockOut', 12 if tag == 'M' else 13), ('BlockOk', 15))
        q[9, tag] = clip(36, ('BlockIn', 13), ('BlockOut', 14), ('BlockOk', 15))
        q[10, tag] = clip(35, ('BlockIn', 13), ('BlockOut', 15), ('BlockOk', 17))
        q[13, tag] = clip(33, ('BlockIn', 11), ('BlockOut', 13), ('BlockOk', 14))
        q[15, tag] = q[8, tag]
        q[17, tag] = clip(28, ('CatchIn', 6), ('BlockOk', 8))
    return clips.Clips(q, q.copy())


def data():
    play = {(1, tag): clip(35, ('ShootOut', 10)) for tag in 'MF'}
    keys = {(n, t): tracks() for n, t in product((3, 9), 'MF')}
    target = predict.Target(ZERO, TARGET, TARGET)
    return example.Data(
        BOOK,
        play,
        fixtures(),
        {13: (solution(), solution('fail'))},
        {(1, 'M'): target},
        keys,
        sweep(clip(22))[1],
    )


class Selection(TestCase):
    def test_miss_is_not_an_unarmed_shooter(self):
        self.assertEqual(route.dispatch(None, {}), route.Route(None, None, 0x4C711C, EMPTY, '無對象'))
        a = route.dispatch(Candidate(2, *JUMP), BOOK.classes)
        self.assertEqual((a.path, a.site, a.target), (3, 0x4C7098, EMPTY))

    def test_first_adversary_can_hide_the_shooter(self):
        p = Candidate(3, 1, 20)
        s = Candidate(2, *JUMP, True)
        self.assertEqual(select([Candidate(8, *JUMP, True), p, s], 7, 1), (3, '號20'))
        self.assertEqual(select([s, p], 7, 1), (2, '1737'))
        self.assertEqual(route.dispatch(p, BOOK.classes).path, 0)

    def test_three_shot_classes_and_fallback(self):
        for n, pc, fn in (
            (1, 0x4C7017, SHORT),
            (6, 0x4C704F, 0x4FFD50),
            (3, 0x4C7009, EMPTY),
            (51, 0x4C7009, EMPTY),
        ):
            r = route.dispatch(Candidate(2, 11, n, True), BOOK.classes)
            self.assertEqual((r.site, r.target), (pc, fn))

    def test_group_twelve_can_have_no_call(self):
        for n, target in (
            (1, 0x4E9590),
            (3, None),
            (4, 0x4EBFF0),
            (10, 0x509320),
            (22, 0x4E9590),
            (25, 0x4EF640),
            (27, 0x509320),
        ):
            self.assertEqual(route.dispatch(Candidate(2, 12, n, True), {}).target, target)

    def test_tip_in_is_a_different_table(self):
        for n, fn in (
            (13, EMPTY),
            (14, 0x4FFD50),
            (22, 0x4FFD50),
            (27, 0x4FFD50),
            (28, 0x5060C0),
            (31, 0x5060C0),
            (32, EMPTY),
        ):
            r = route.dispatch(Candidate(2, 18, n, True), {})
            self.assertEqual((r.path, r.target), (2, fn))
        self.assertEqual(route.kind(18, 14, False), 0)

    def test_seven_armed_changes_path(self):
        for n in (18, 19, 20):
            self.assertEqual(route.dispatch(Candidate(2, 7, n), {}).target, 0x502840)
            self.assertEqual(route.dispatch(Candidate(2, 7, n, True), {}).site, 0x4C708B)

    def test_empty_does_not_pick_the_normal_pool(self):
        self.assertEqual([route.empty(i) for i in range(5)], [1, 2, 3, 1, 2])
        self.assertEqual([route.empty(i, True, True) for i in range(5)], [15, 16, 3, 14, 15])
        with self.assertRaises(ValueError):
            route.empty(-1)

    @staticmethod
    def steps(**kw):
        return list(
            prior.prior(solution('fail', '1.02'), clip(42, ('ShootOut', 14)), clip(35, ('StealIn', 33)), **kw)
        )

    def test_prior_cannot_poll_until_return(self):
        a = self.steps()
        self.assertEqual([p.pair for p in a], [(21, 5)] * 8 + [STAND] * 5)
        self.assertEqual(a[8].marks, ('StealIn', 'AnimEnd'))
        self.assertEqual(
            [prior.test(p, BOOK.classes).site for p in a], [None] * 8 + [0x4C7098] * 3 + [0x4C711C] * 2
        )

    def test_thirteenth_has_pending_two_only_after_shooter(self):
        late, early = self.steps(), self.steps(seven_first=True)
        self.assertEqual([(x[-1].state, x[-1].request) for x in (late, early)], [(3, 2), (3, None)])
        self.assertEqual([prior.test(x[-2], BOOK.classes).key for x in (late, early)], [None, 2])
        self.assertTrue(early[-1].active)
        self.assertFalse(late[-1].active)

    def test_standing_before_old_release_still_class_zero(self):
        a = self.steps(stand=True)
        self.assertEqual([(s.other.armed, s.state) for s in a[:5]], [(True, 1)] * 4 + [(False, 3)])
        self.assertEqual([prior.test(s, BOOK.classes).site for s in a[:4]], [0x4C7009] * 4)

    def test_hold_reaches_poll_but_up_removes_first(self):
        a = self.steps()
        held = list(prior.retain(a, BOOK.classes, {1: '+'}))
        lifted = list(prior.retain(a, BOOK.classes, {1: '+', 4: '-'}))
        self.assertEqual((len(held), held[-1][2].key, held[-1][3].first), (9, 2, 0))
        self.assertEqual(len(lifted), 13)
        self.assertTrue(all(x[2].site is None for x in lifted))


class Animation(TestCase):
    def test_same_name_sequence_different_steps(self):
        q = fixtures().logic
        self.assertEqual(clips.times(q[8, 'M']), (4, 4, None, 5, 9))
        self.assertEqual(clips.times(q[8, 'F']), (4, 5, None, 5, 9))

    def test_drawing_four_skips_transition(self):
        c = fixtures().logic[4, 'M']
        self.assertEqual(clips.times(c)[2:], (3, 3, 11))
        self.assertEqual(clips.picture(4, c)[2:], (2, 3, 10))
        self.assertEqual(clips.picture(17, c), clips.times(c))

    def test_no_invented_timing_for_special_two(self):
        self.assertEqual([clips.method(n) for n in (2, 4, 5, 14)], [0x926A40, 0x926960, 0x926960, 0x926870])
        with self.assertRaises(ValueError):
            clips.picture(2, clip(24))

    def test_empty_events_and_end(self):
        a = clip(28)
        self.assertEqual(clips.times(a), (None, None, None, None, 9))
        self.assertEqual(clips.times(a, False)[-1], 8)

    def test_third_push_is_late_before_release(self):
        times = list(start.chances(BOOK, clip(35, ('ShootOut', 10))))
        self.assertEqual([p.current.t for p in times], [DT, 0.25, 0.375, DT, 0.25])
        self.assertEqual([p.target for p in times], [SHORT] * 3 + [EMPTY] * 2)
        self.assertEqual([p.reason for p in times], ['抽值', '抽值', '晚', '已離手', '已離手'])

    def test_step_number_not_elapsed_time(self):
        for first, pre, good in (
            (False, False, [1, 2]),
            (False, True, [1]),
            (True, False, [2, 3]),
            (True, True, [1, 2]),
        ):
            p = start.chances(BOOK, clip(35, ('ShootOut', 10)), before=first, pre_add=pre)
            self.assertEqual([x.current.step for x in p if x.draw], good)

    def test_no_previous_slot_releases_earlier(self):
        a = list(start.chances(BOOK, clip(35, ('ShootOut', 10)), prior=False))
        self.assertEqual(a[2].current.state, 3)
        self.assertEqual(a[2].via, 0x4C7098)

    def test_result_changed_not_solution(self):
        a, b, same, site = start.copies(data().pool, TOKEN, 0, 1)
        self.assertEqual((a.tag, b.tag, same, site), ('success', 'fail', False, None))
        self.assertEqual(start.copies(data().pool, TOKEN, 0, 0)[-1], 1)
        self.assertIsNone(start.copies(data().pool, TOKEN, 0, 0, local=False)[-1])

    def test_two_positive_keys_share_one_solution(self):
        a, b, same, site = start.copies(data().pool, TOKEN, 1, 0)
        self.assertIs(a, b)
        self.assertEqual((same, site), (True, None))


class Range(TestCase):
    def setUp(self):
        self.p = zone.place()
        self.b = zone.band(1)

    def test_standard(self):
        self.assertEqual(self.p, zone.Place(3.75, 1, 1, False, True, None))
        self.assertEqual(self.b, zone.Band(f(0.6), f(1.3776923), f(0.1), f(0.3)))
        self.assertEqual(zone.gate(self.p, self.b, 0.25), zone.Gate(8, True, 0x4F9296, '抽值'))

    def test_both_distance_bounds_inclusive(self):
        for bound, sign in ((self.b.lo, -1), (self.b.hi, 1)):
            for offset in (-1, 0, 1):
                q = self.p._replace(gap=neighbor(bound, offset))
                self.assertEqual(zone.gate(q, self.b, 0.2).core, offset != sign)

    def test_only_one_time_bound_inclusive(self):
        for bound, ok in ((self.b.start, [False, False, True]), (self.b.end, [True, True, False])):
            self.assertEqual([zone.gate(self.p, self.b, neighbor(bound, i)).core for i in (-1, 0, 1)], ok)

    def test_zero_dot_allowed(self):
        p = zone.place(defender=(-6.75, 10, 1))
        self.assertEqual((p.cosine, p.back, p.gap), (0, False, 1))
        self.assertTrue(zone.gate(p, self.b, 0.2).core)

    def test_negative_dot_uses_k(self):
        self.assertEqual(zone.gate(zone.place(defender=BEHIND), self.b, 0.25).reason, '方位')
        p = zone.place(defender=BEHIND, k=1)
        self.assertTrue(p.back and p.allowed)

    def test_distance_first_even_with_bad_t(self):
        self.assertEqual(zone.gate(zone.place(defender=CENTER), self.b, 0.6).debug, 1)

    def test_far_at_equality(self):
        p = zone.place((-4.25, 0, 0), (-5.25, 0, 0))
        self.assertTrue(p.far)
        self.assertEqual(zone.gate(p, zone.band(1, True), 0.2).draw, 0x4F9773)
        self.assertFalse(p._replace(radius=neighbor(6.25, -1)).far)

    def test_far_angle_equality_is_core_without_draw(self):
        p = self.p._replace(radius=7, angle=22.5)
        self.assertEqual(zone.gate(p, self.b, 0.25), zone.Gate(8, True, None, '角度'))
        self.assertIsNotNone(zone.gate(p._replace(angle=neighbor(22.5, -1)), self.b, 0.25).draw)
        self.assertIsNotNone(zone.gate(p._replace(back=True), self.b, 0.25).draw)

    def test_angle_for_142_uses_flattened_baseline(self):
        center, defender = (-4.25, 0, 0), (-5.25, 1, 0)
        self.assertAlmostEqual(zone.place(center, defender).angle, 45, places=4)
        self.assertEqual(zone.place(center, defender, no=142).angle, 0)

    def test_sn_jump_miss_still_adds_tenth(self):
        self.assertEqual(zone.band(151).start, f(0.2))
        self.assertEqual(zone.band(115).start, self.b.start)
        self.assertEqual(zone.band(115, sn=0.25).lo, 1.5)
        self.assertEqual(zone.band(118, sn=0.25).lo, f(1.65))
        self.assertGreater(zone.band(118).hi, zone.band(116).hi)

    def test_number_window_adjustments_have_both_ends(self):
        for n in (168, 169, 186, 187):
            z = zone.band(n)
            self.assertEqual(z.start, 0.25 if 169 <= n <= 186 else self.b.start)
            self.assertEqual(z.end, f(0.6) if 169 <= n <= 186 else self.b.end)

    def test_boost_alters_time_and_gap(self):
        b = zone.band(1, boost=True)
        self.assertEqual((b.start, b.end, b.lo, b.hi), (0, 0.5, self.b.lo, f(self.b.hi + 1)))
        self.assertFalse(zone.gate(self.p, b, 0).core)
        self.assertEqual(zone.ceiling(True, 0, 0, 0), f(1.04))


class FirstDraw(TestCase):
    def test_pool_order(self):
        self.assertEqual(draw.pool(), (8, 9, 10))
        self.assertEqual(draw.pool(False, True, True), (8, 9, 10, 13, 18))
        self.assertEqual(draw.pool(True, True, True), (19,))
        self.assertEqual(draw.pool(True, True, True, 1), (10, 13, 18))
        self.assertEqual(draw.pool(False, True, True, 2), (8, 9, 10, 13))

    def test_thresholds_and_direction(self):
        for h, n in ((draw.rate(False).final, 23101), (draw.weight(), 18088), (draw.rate(True).final, 30474)):
            self.assertEqual(draw.interval(h), (0, n - 1, n))
            self.assertEqual(draw.interval(h, True), (32768 - n, 32767, n))
            self.assertFalse(draw.roll(h, n).passed)
            self.assertTrue(draw.roll(h, 32768 - n, True).passed)

    def test_non_positive_is_not_the_floor(self):
        for odd in range(2):
            self.assertEqual(draw.interval(0, odd), (None, None, 0))
            self.assertEqual(draw.interval(0.01, odd), draw.interval(4.9, odd))
            self.assertFalse(draw.roll(-1, 0, odd).passed)

    def test_inclusive_hundred_special_case(self):
        for odd, h in product(range(2), (100, 105, 107, 109)):
            self.assertEqual(draw.interval(h, odd), (0, 32767, 32768))
            self.assertTrue(draw.roll(h, 32767, odd).passed)
        self.assertEqual(draw.interval(99)[-1], 32440)

    def test_base_floor_is_not_final_floor(self):
        s = draw.Stats(other84=500, other88=1000, c2180=-7)
        self.assertEqual((draw.rate(False, s).final, draw.rate(True, s).final), (23, 43))

    def test_state_and_position(self):
        m = draw.Mod(state=1, position=4, flag6930=True, flag6ad8=True, minus=True)
        self.assertEqual(draw.rate(False, m=m).before, 30.25)
        self.assertEqual(draw.rate(True, m=m).factor, f(0.8))
        self.assertEqual(draw.rate(True, m=m._replace(flag6930=False)).factor, f(0.85))
        self.assertEqual(draw.rate(False, m=m._replace(position=3)).factor, f(0.6))
        self.assertEqual(draw.rate(False, m=m._replace(state=3)).factor, 1)

    def test_spin_reduces_near_not_far(self):
        for far in (True, False):
            a, b = (draw.rate(far, no=n) for n in (1, 115))
            self.assertEqual(a == b, far)
        self.assertEqual(
            draw.rate(False, draw.Stats(other84=300), draw.Mod(state=1, position=4), 115).before, 20
        )

    def test_far_skips_add_in_258(self):
        s = draw.Stats(c2180=7, p308=2, other172=3, other200=5)
        m = draw.Mod(mode258=True)
        self.assertEqual(draw.rate(False, s, m).final, 106)
        self.assertEqual(draw.rate(True, s).add, 4)
        self.assertIsNone(draw.rate(True, s, m).add)
        self.assertEqual(draw.rate(True, s, m._replace(weak=True)).final, f(100 * f(0.3)))

    def test_caps_both_heights(self):
        self.assertEqual(draw.weight(40, 200, 200), draw.weight(40, 201, 240))
        self.assertLess(draw.weight(80), draw.weight(40))
        self.assertEqual(draw.weight(), f(55.2))

    def test_miss_swap_affects_which_clock_is_asked(self):
        for n, new in ((8, 15), (9, 16), (10, 10)):
            self.assertEqual(draw.style(n, False, False, True, True), draw.Style(new, new, 0, True))
            self.assertEqual(draw.style(n, True, True, True, True), draw.Style(n, new, 0, True))

    def test_height_failure_forces_nine_not_zero(self):
        self.assertEqual(draw.style(8, True, False, False, True), draw.Style(8, 9, 1, True))
        self.assertEqual(draw.style(8, False, False, False, True), draw.Style(15, 9, 0, True))
        self.assertEqual(draw.style(18, True, False, False), draw.Style(18, 18, 1, False))


class Adjustment(TestCase):
    old = adjust.Setting(True, (-2, 5, 5, 5))
    rules = (adjust.Bonus(0, 60, 90, 4, 7, (-5, 7, 10, 7)), adjust.Bonus(1, 0, 0, 2, 5, (-2, 5, 5, 5)))

    def call(self, a, b, kind=0, clock=90, **kw):
        return adjust.refresh(self.old, self.rules, a, b, kind, clock, **kw)

    def test_tied_ahead_or_disabled_keeps_all_four(self):
        for a, b, flag in ((10, 10, 1), (1, 5, 1), (12, 7, 0)):
            self.assertEqual(self.call(a, b, enabled=flag), (False, None, None, self.old))

    def test_clock_and_gap_inclusive(self):
        for t, g in product((60, 90), (4, 7)):
            q = self.call(g, 0, clock=t)
            self.assertEqual(q[:3], (True, 1, 0xA3D67C))
            self.assertEqual(q[3].values, (-5, 7, 10, 7))

    def test_miss_only_clears_active(self):
        for gap, clock in ((3, 90), (8, 90), (4, 91), (4, -1)):
            self.assertEqual(self.call(gap, 0, clock=clock), (True, None, 0xA3D6BB, adjust.Setting()))
        self.assertEqual(
            adjust.refresh(adjust.Setting(), self.rules, 3, 0, 0, 80), (True, None, None, adjust.Setting())
        )

    def test_type_one_has_no_clock_window(self):
        self.assertEqual(self.call(10, 7, 0x10001, -1)[1], 2)

    def test_fourth_component_increases_near(self):
        h = draw.rate(False, draw.Stats(c2180=self.call(12, 7)[3].values[3])).final
        self.assertFalse(draw.roll(70.5, 24000).passed)
        self.assertTrue(draw.roll(h, 24000).passed)


class Prediction(TestCase):
    def test_comparison_uses_q_out_and_may_be_equal(self):
        q = query_time(0.5)
        self.assertTrue(predict.delay(0.2, 0.5, q).late)
        self.assertFalse(predict.delay(0.2, 0.5, neighbor(q, -1)).late)
        self.assertEqual(predict.delay(0.2, 0.5, q).time, query_time(0.2))

    def test_two_lookup_results_are_rounded_independently(self):
        a = predict.delay(13 / 30, 11 / 30, 0.25)
        self.assertEqual(a.time, f(query_time(13 / 30) - (query_time(11 / 30) - 0.25)))
        self.assertNotEqual(a.time, f(0.25 + 2 / 30))

    def test_pre_zero_uses_first_segment_by_opt_in(self):
        t = predict.delay(None, 0.5, 0.25)
        self.assertLess(t.time, 0)
        with self.assertRaises(ValueError):
            sample(solution(), t.time)
        a = sample(solution(), -0.25, TARGET, True, allow_negative=True)
        self.assertEqual((a.kind, a.segment, a.point), ('首段', 0, (-7.75, 0.75, 0)))
        self.assertGreater(a.xz, 1)
        self.assertGreater(a.y, 1)
        with self.assertRaises(ValueError):
            sample(solution(), float('nan'), allow_negative=True)

    def test_negative_option_keeps_nonnegative_result(self):
        for t in (0, 0.5, 1):
            self.assertEqual(sample(solution(), t, TARGET), sample(solution(), t, TARGET, allow_negative=True))

    def test_defender_list_not_always_shooter_list(self):
        pair = {(1, 'M'): clip(30, ('ShootOut', 10)), (1, 'F'): clip(30, ('ShootOut', 14))}
        c = fixtures()
        self.assertLess(predict.ask(pair, c, 1, 'F', 8, 0.25).time, predict.ask(pair, c, 1, 'M', 8, 0.25).time)

    def test_shot_anchor_is_sum_only_on_y(self):
        a = predict.read(tracks((0.125, 0.25, -2), (0.25, 2, -0.5)))
        self.assertEqual(a.anchor, (a.ball[0], 2.25, a.ball[2]))
        self.assertNotEqual(a.origin[0], a.ball[0])

    def test_flattened_direction_and_full_side_are_separate(self):
        a = predict.correction((-7.75, 4, 0))
        self.assertEqual((a.rim, a.shooter, a.gap), (0, 0, 1))
        self.assertAlmostEqual(a.side, 4, places=5)
        self.assertFalse(a.fit)
        self.assertFalse(predict.correction((-9.75, 0, 0)).fit)
        self.assertFalse(predict.correction((-6.75, 0, 1)).fit)

    def test_normal_saves_height_and_grounds_position(self):
        a = predict.position(FRONT, TARGET)
        self.assertEqual(a, predict.Aim((-8, 0, 0), TARGET, 49152))
        self.assertEqual(predict.position(BEHIND, TARGET, back=True), predict.Aim((-7.5, 0, 0), TARGET, None))

    def test_exception_142_only_replaces_saved_xz(self):
        q = (-10, 3.5, 0)
        a = predict.position(FRONT, q, no=142)
        b = predict.position(FRONT, q, path='門外')
        self.assertEqual((a.point, a.saved), ((-8.75, 0, 0), (-8.75, 3.5, 0)))
        self.assertEqual((b.point, b.saved), (a.point, q))

    def test_mapping_without_prediction(self):
        a = predict.position((-7, 0, 0), None, path='映射')
        self.assertEqual(a.point, FRONT)
        self.assertIsNone(a.saved)
        self.assertIsNotNone(a.yaw)
        self.assertEqual(predict.position(BEHIND, None, path='門外'), predict.Aim(BEHIND, None, None))
        self.assertIsNone(predict.position(FRONT, None, path='太晚', back=True).yaw)
        with self.assertRaises(ValueError):
            predict.position(FRONT, None)


class Outgoing(TestCase):
    def test_send_no_is_not_read_no(self):
        for code in (8, 9, 10, 13, 19):
            a = vector.path(code, True, True)
            b = vector.path(code, False, True)
            self.assertEqual((a.query, b.query, b.index - a.index), (3, 3, 4))
        self.assertEqual(vector.path(9, True, False).query, 9)
        self.assertEqual(vector.path(18, False, False).query, 18)
        with self.assertRaises(ValueError):
            vector.path(16, False, True)

    def test_uses_marker_for_heading_and_saved_for_launch(self):
        a = predict.position(FRONT, TARGET)
        k = vector.vector(8, True, a, (0, 1, 0), 0)
        self.assertNotEqual(k.marker, k.origin)
        self.assertEqual(k.origin, TARGET)
        self.assertEqual(k.velocity, (-2.5, f(4.2), 0))
        self.assertTrue(k.set1339)
        self.assertFalse(vector.vector(8, False, a, ZERO, 0).set1339)

    def test_heading_for_nine_away_from_rim(self):
        for n, s, y in ((9, 3, -3), (15, 1, -1), (16, 3, -3)):
            k = vector.vector(n, True, predict.position(FRONT, TARGET), ZERO, 0)
            self.assertEqual(k.velocity, (s, y, 0))
            self.assertFalse(k.set1339)

    def test_extra_remainder(self):
        self.assertEqual([vector.power(18, n * 3)[:2] for n in range(3)], [(2.5, 5.5), (5.5, 4), (3.5, 5.5)])
        self.assertEqual([vector.power(10, n).rotate for n in range(3)], [f(0.8), None, 6])
        with self.assertRaises(ValueError):
            vector.power(19, 32768)

    def test_unknown_yaw_not_silently_zero(self):
        a = predict.position(BEHIND, TARGET, back=True)
        with self.assertRaises(ValueError):
            vector.vector(19, False, a, ZERO, 1, back=True)
        v = vector.vector(19, False, a._replace(yaw=0), (0, 1, 2), 1, back=True)
        self.assertEqual(v.velocity, (0, -3, 5))

    def test_rotation_does_not_change_horizontal_speed(self):
        a = predict.position(FRONT, TARGET)
        for i in (0, 1, 2):
            x, y, z = vector.vector(13, False, a, (0.1, 2, 0), i).velocity
            self.assertAlmostEqual(length((x, 0, z)), 5, places=5)
            self.assertEqual(y, -3)

    @staticmethod
    def shot(**kw):
        d = data()
        return vector.proposal(d.shooters, d.clips, d.pool, d.targets, d.keys, **kw)

    def test_change_after_prediction_does_not_resample(self):
        good = self.shot(swap=True)
        drop = self.shot(swap=True, second=False)
        self.assertEqual(good[2:4], drop[2:4])
        self.assertEqual(good[0].position, drop[0].position)
        self.assertNotEqual(good[0].velocity, drop[0].velocity)
        self.assertEqual((drop[1].query, drop[4].query, drop[0].code, drop[0].value), (8, 9, 9, 1))

    def test_late_at_equality_not_an_ordinary_proposal(self):
        with self.assertRaises(ValueError):
            self.shot(t=query_time(clip(35, ('ShootOut', 10)).event_time('ShootOut')))


class LocalHost(TestCase):
    def test_sparse_search_stops_counting_only_live_entries(self):
        ids = (None, 2, None, 7, 7, 1)
        self.assertEqual(host.find(ids, 0, 6), (0, 0))
        self.assertEqual(host.find(ids, 7, 1), (2, 0))
        self.assertEqual(host.find(ids, 7, 3), (4, 4))
        self.assertEqual(host.find(ids, 8, 4), (6, 0))

    def test_no_node_no_reply(self):
        for key in (0, 9):
            r = accept(Host(), key, 1)
            self.assertIsNone(r.value)
            self.assertEqual(r.after, Host())
        self.assertEqual(accept(Host(), 7, 3).value, 0)

    def test_ordinary_uses_124_not_116(self):
        a = accept(Host(h116=1, h128=1, hold=1, h101=1), 7, 1)
        h = a.after
        self.assertTrue(a.zero)
        self.assertEqual(
            (h.h116, h.h120, h.h124, h.h128, h.h100, h.h101, h.h232, h.hold, h.flag),
            (1, 0, 1, 0, 1, 0, 1, 0, 2),
        )
        self.assertEqual((h.node(7), h.key), (Node(7, 0, 1), 2))

    def test_zero_without_lock_preserves_mark(self):
        h = Host(nodes=(Node(7, 1, 1),), h101=1)
        self.assertEqual(accept(h, 7, 0).after, h)
        for lock in ('h124', 'h120'):
            a = accept(h._replace(**{lock: 1}), 7, 0)
            self.assertEqual((a.after.node(7), a.reason), (Node(7, 1, 0), lock[1:]))

    def test_catch_needs_own_mark_not_124(self):
        h = accept(Host(), 7, 1).after
        self.assertEqual(accept(h, 8, 3).reason, '296')
        q = accept(h, 7, 3)
        self.assertEqual((q.value, q.clock, q.after.node(7), q.after.key), (3, 24, Node(7, 1, 0), 7))
        self.assertEqual((q.after.h120, q.after.h124, q.after.flag), (1, 1, 1))
        self.assertEqual(accept(q.after, 7, 3).reason, '120')
        self.assertEqual(accept(h._replace(h124=0), 7, 3, k=1).clock, 20)

    def test_four_sets_credit_without_clock(self):
        q = accept(Host(nodes=(Node(7, 0, 1),)), 7, 4)
        self.assertEqual((q.value, q.zero, q.clock, q.after.node(7)), (4, True, None, Node(7, 1, 0)))

    def test_seven_keeps_65c0(self):
        a = accept(Host(), 7, 7, code=10).after
        self.assertEqual((a.h100, a.h232, a.flag, a.h124, a.node(7).mark), (0, 1, 3, 1, 1))
        b = accept(a, 7, 8, code=17)
        self.assertEqual((b.value, b.after.h100, b.after.flag, b.clock), (8, 1, 1, 24))

    def test_five_preserves_mark_even_when_both_shared_bits_set(self):
        h = Host(h120=1, h124=1, nodes=(Node(7, 0, 1),))
        self.assertEqual(accept(h, 7, 5).after, h._replace(h101=1, h116=1))

    def test_232_conditional_does_not_clear_it(self):
        for code, six, flag, writes in ((8, 0, 1, 0), (8, 0, 0, 1), (9, 0, 1, 1), (9, 1, 0, 0), (18, 0, 0, 0)):
            for old in range(2):
                a = accept(Host(h232=old), 7, 1, code=code, sixth=six, flag=flag)
                self.assertEqual(a.after.h232, old or writes)

    def test_pending_requires_non_positive_game_and_mode_zero(self):
        for mode, game, val in product((0, 1), (-1, 0, 1), (0, 1, 5)):
            r = accept(Host(mode=mode, game=game, pending=1), 7, val)
            self.assertEqual(r.after.pending, int(bool(mode or game > 0 or not val)))

    def test_phase_five_clears_value_after_node_effects(self):
        a = accept(Host(phase=5, h128=1), 7, 1)
        self.assertEqual((a.value, a.after.h116, a.after.node(7).mark, a.after.h124), (0, 0, 1, 0))
        b = accept(a.after, 7, 3)
        self.assertEqual((b.value, b.clock, b.after.node(7), b.after.key), (0, 24, Node(7, 1, 0), 7))
        self.assertEqual((b.after.h120, b.after.h124, b.after.h128, b.after.flag), (0, 0, 0, 2))

    def test_calls_interleaved(self):
        for other, expect in (((7, 0), 0), ((7, 1), 0), ((7, 5), 3), ((8, 1), 3), ((8, 3), 3)):
            r = list(host.visits(Host(), ((7, 1), other, (7, 3))))
            self.assertEqual(r[-1][-1].value, expect)

    def test_reverse_order_has_different_owner(self):
        a, b = (list(host.visits(Host(), [(7, x) for x in seq])) for seq in ((1, 3), (3, 1)))
        self.assertEqual([s[-1].value for s in a], [1, 3])
        self.assertEqual([s[-1].value for s in b], [0, 1])
        self.assertEqual((a[-1][-1].after.key, b[-1][-1].after.key), (7, 2))


class ReadBack(TestCase):
    def test_only_3_8_ask_for_turn(self):
        for reply in range(9):
            self.assertEqual(bool(relay.shift(7, reply)[0]), reply in (3, 8))
        self.assertEqual(relay.shift(7, 3, before=GOAL), (0xA2613A, True, NEGATIVE))
        self.assertEqual(relay.shift(2, 8)[2], GOAL)
        self.assertEqual(relay.shift(7, 8, before=GOAL, held=True), (0xA2613A, False, GOAL))
        self.assertEqual(relay.shift(7, 8, k=0)[1], False)

    def test_first_vector_lacks_y_but_others_keep_it(self):
        q = vector.Shot(8, 1, False, (-7, 3, 1), (1, 2.33, -2), (-2.75, 4.21, 1.124))
        v = relay.quantize(q, False)
        self.assertEqual(v.start, (-7, 0, 1))
        self.assertEqual(v.position, vec(q.position))
        v = relay.quantize(q, True)
        self.assertEqual(v[:3], q[:3])
        for a, b in zip(v[4:], q[4:], strict=True):
            self.assertEqual(a, tuple(value(word(x)) for x in b))

    def test_nine_values_projected_independently(self):
        for v in range(9):
            a = playback.receive(8, v)
            self.assertEqual(a.me, v if v in (1, 2, 3, 7, 8) else 0)
            self.assertEqual(a.other, v if v in (1, 3, 8) else None)
            self.assertEqual(a.history, int(v in (1, 2, 3, 8)))
            self.assertEqual(a.set1341, v > 0)
            self.assertEqual(a.vectors, v in (1, 2, 7))
            self.assertEqual(a.move, v != 3)
            self.assertEqual(a.start, playback.STARTS.get(v, playback.FALL))

    def test_only_two_and_seven_take_a_backup(self):
        for v in (1, 2, 3, 7, 8):
            a = playback.receive(8, v, b1360=TOKEN, backup=17)
            self.assertEqual(a.backup, TOKEN if v in (2, 7) else 17)
            self.assertEqual(a.b1360, TOKEN if v == 3 else 0)
            b = playback.receive(4, 5, b1360=a.b1360, backup=a.backup)
            self.assertEqual((b.me, b.history, b.b1360), (0, 0, a.backup))

    def test_same_value_different_1339(self):
        self.assertFalse(playback.receive(8, 1).set1339)
        self.assertTrue(playback.receive(8, 1, swap=True).set1339)
        self.assertFalse(playback.receive(9, 1, swap=True).set1339)
        self.assertTrue(playback.receive(9, 3, sixth=1).set1339)
        self.assertTrue(playback.receive(18, 2).set1339)
        self.assertFalse(playback.receive(18, 5, sixth=1).set1339)

    def test_partner_not_found(self):
        for v in (2, 7, 8):
            self.assertIsNone(playback.receive(8, v, found=False))
        a = playback.receive(8, 1, local=False, found=False)
        self.assertEqual((a.other, a.turn, a.me), (None, False, 1))

    def test_local_remote_fallback_and_face(self):
        self.assertEqual(playback.receive(8, 0, local=False).other, 0)
        self.assertIsNone(playback.receive(8, 0).other)
        self.assertTrue(playback.receive(8, 0, local=False).turn)
        self.assertFalse(playback.receive(8, 0, local=False, back=True).turn)
        self.assertFalse(playback.receive(4, 3, local=False).turn)
        for v in (2, 7, 8):
            self.assertEqual(playback.receive(8, v, back=True, reaction=2).turn, v == 8)
            self.assertEqual(playback.receive(8, v, reaction=2).reaction, 2)

    def test_pair_twice_overwrites_history(self):
        for v in range(9):
            p = playback.pair((21, 5), 10, v)
            self.assertEqual(p[:2], (19, 10) if v in (2, 7) else (21, 5))
            self.assertEqual(p[2:], (19, 10))


class FollowUp(TestCase):
    def test_same_batch_does_not_deliver_21(self):
        self.assertEqual(second.edge('D', 0, DT)[0], (20, -13, -20, 20))
        self.assertEqual(second.edge('D', 1, DT)[0], (-20, -13, -20, 21))
        self.assertEqual(second.edge('D', 2, DT)[0], (13, -13, -20, 20))

    def test_s_can_follow_while_first_held(self):
        msg, k = second.edge('S', 1, DT)
        self.assertEqual(msg, (-20, 25))
        self.assertFalse(k.armed)

    def test_only_if_game_and_role_allow(self):
        for q in (21, 25):
            for a in ({'phase': 5}, {'next_group': 42}, {'next_group': 43}, {'disabled': True}, {'role': 1}):
                self.assertIsNone(second.entrance(q, **a)[0])
            self.assertIsNone(second.entrance(q, 1)[0])
        self.assertIsNone(second.entrance(20)[0])

    def test_skill_priority(self):
        self.assertEqual(second.entrance(21, role=2)[0], CATCH)
        self.assertIsNone(second.entrance(21, skill=False)[0])
        self.assertEqual(second.entrance(25)[0], DUNK)
        self.assertEqual(second.entrance(25, pass_first=True)[0], 0x4CCD80)
        self.assertIsNone(second.entrance(25, alternate=False)[0])

    def test_point_two_equality_accepts_input_but_not_role_clock(self):
        self.assertEqual(second.edge('D', 1, 0.2)[0][-1], 21)
        for q in (21, 25):
            self.assertFalse(second.attempt(BOOK, q, 8, 1, 0.2, JUMP).clear)
            self.assertTrue(second.attempt(BOOK, q, 8, 1, neighbor(f(0.2), -1), JUMP).clear)
            self.assertFalse(second.attempt(BOOK, q, 8, 6, 0, JUMP).clear)

    def test_pending_nineteen_ok_for_d_not_s(self):
        self.assertEqual(second.attempt(BOOK, 21, 19, 1, DT, JUMP).value, 3)
        self.assertEqual(second.attempt(BOOK, 25, 19, 2, DT, DRIVE).cause, '本號')
        self.assertEqual(second.attempt(BOOK, 25, 6, 2, DT, DRIVE).value, 8)
        self.assertEqual(second.attempt(BOOK, 21, 6, 1, DT, JUMP).cause, '本號')

    def test_missed_15_cannot_even_offer_zero(self):
        for n in (15, 16):
            a = second.attempt(BOOK, 21, n, 0, 0, JUMP)
            self.assertTrue(a.clear)
            self.assertIsNone(a.site)

    def test_no_opponent_and_unlisted(self):
        for enemy in (None, (1, 19), (11, 5)):
            self.assertIsNone(second.attempt(BOOK, 21, 8, 1, DT, enemy).site)
            self.assertEqual(second.attempt(BOOK, 21, 8, 0, DT, enemy).site, 0x4E90D4)
            self.assertEqual(second.attempt(BOOK, 25, 8, 0, DT, enemy).site, 0x4E957C)

    def test_21_only_value_one_compares(self):
        for v in (0, 2, 3, 7, 8):
            self.assertEqual(second.attempt(BOOK, 21, 8, v, 0, JUMP)[2:5], (4, 0, 0x4E9014))
        self.assertEqual(second.unused(40, 40, 40), 40.25)
        self.assertEqual(second.unused(1, 1, 120), 36)
        r = second.attempt(BOOK, 21, 8, 1, 0, JUMP, draw=(32767, False))
        self.assertEqual((r.code, r.value, r.tail), (4, 3, -1))

    def test_21_synthetic_negative(self):
        for odd, x in ((False, 32767), (True, 0)):
            r = second.attempt(BOOK, 21, 8, 1, 0, JUMP, add=-1, draw=(x, odd))
            self.assertEqual((r.value, r.site, r.tail), (5, 0x4E8F72, -1))

    def test_25_main_and_tail_have_different_thresholds(self):
        for old in (2, 7):
            a = second.attempt(BOOK, 25, 10, old, 0, DRIVE, draw=(16383, False), extra=(8192, False))
            self.assertEqual(a[2:], (17, 8, 0x4E9360, 1))
            self.assertEqual(second.attempt(BOOK, 25, 10, old, 0, DRIVE).tail, 0)
            b = second.attempt(BOOK, 25, 10, old, 0, DRIVE, draw=(16384, False))
            self.assertEqual(b[2:], (17, 5, 0x4E940E, -1))
        self.assertEqual(second.attempt(BOOK, 25, 10, 1, 0, DRIVE).site, 0x4E94BC)


class Events(TestCase):
    def test_unmatched_marker_and_sound(self):
        for atom in ('Block', 'BlockStart', 'BlockOk', 'SnBlock', 'SnLanding'):
            self.assertEqual(notices.event((19, 8), atom, 1), notices.Effect())
        self.assertEqual(notices.event((19, 8), 'BlockOut', 1, matching=False), notices.Effect())

    def test_in_then_out_for_one(self):
        i = notices.event((19, 8), 'BlockIn', 1)
        o = notices.event((19, 8), 'BlockOut', 1)
        self.assertTrue(i.inside and i.erase)
        self.assertIsNone(i.queue)
        self.assertEqual((o.queue, o.clear, o.issue, o.plays), (2, 0x50DE2E, 0x50DE4E, ()))

    def test_out_only_for_one_even_after_no_changed(self):
        for n, v in product((4, 8, 9, 10, 13, 18, 19), range(9)):
            q = notices.event((19, n), 'BlockOut', v)
            self.assertEqual(q.queue, 2 if v == 1 else None)
            self.assertEqual(bool(q.plays), v == 1 and n not in (4, 8))

    def test_value_two_takes_backup_before_ball_pass(self):
        e = notices.event((19, 10), 'BlockIn', 2)
        self.assertEqual((e.clear, e.queue, e.issue, e.mine), (0x4F465B, 2, 0x4F4692, 6))
        s = notices.effect(notices.initial(3), e)
        self.assertEqual((s.ball.backup, s.ball.state, s.ball.pending), (3, 3, (2,)))

    def test_two_can_play_opponent_twice(self):
        self.assertEqual(notices.reactions(0, False), (None, ((20, 30), (20, 30))))
        self.assertEqual(notices.reactions(1, False), (None, ((20, 31), (20, 30))))
        self.assertEqual(notices.reactions(1, True), (None, ((20, 33), (20, 33))))
        self.assertEqual(notices.reactions(2, False), ((34, 8), ((20, 32),)))
        self.assertEqual(notices.reactions(-1, True), (None, ((20, 33),)))

    def test_seven_switches_opponent_without_ball_job(self):
        for n in (10, 13, 18, 20):
            e = notices.event((19, n), 'BlockIn', 7)
            self.assertEqual((e.mine, e.clear, e.retry, e.plays), (6, 0x4F48C7, True, ((11, 143),)))
            self.assertFalse(e.erase)
            self.assertIsNone(e.queue)
        for pair in ((19, 8), (19, 17), (18, 10)):
            self.assertFalse(notices.event(pair, 'BlockIn', 7).retry)

    def test_no_guess_for_missing_partner(self):
        for v in (2, 7):
            self.assertIsNone(notices.event((19, 10), 'BlockIn', v, found=False))
        self.assertIsNone(notices.event((19, 9), 'BlockOut', 1, found=False))
        self.assertIsNone(notices.event((19, 4), 'CatchIn', 3, found=False).queue)
        self.assertIsNone(notices.event((19, 17), 'CatchIn', 8, found=False).queue)

    def test_three_needs_catch(self):
        self.assertIsNone(notices.event((19, 4), 'BlockIn', 3).queue)
        q = notices.event((19, 4), 'CatchIn', 3)
        self.assertEqual((q.clear, q.issue, q.clock, q.queue), (0x53026A, 0x530282, 24, 1))
        self.assertEqual(notices.event((19, 4), 'CatchIn', 3, k=1).clock, 20)

    def test_eight_is_inside_and_sets_other_six(self):
        for atom in ('BlockIn', 'CatchIn'):
            q = notices.event((19, 17), atom, 8, tail=1)
            self.assertEqual((q.issue, q.plays, q.mine, q.other), (0x4F4C31, ((20, 31),), None, 6))
            self.assertIsNone(notices.event((19, 4), atom, 8).issue)

    def test_award_now_not_at_drain(self):
        e = notices.event((19, 4), 'CatchIn', 3)
        s = notices.effect(notices.initial(3), e)
        self.assertEqual(notices.fields(s), ('3,3,3,2,1,2', 7, 2, 3, 1, '1'))
        p = notices.effect(notices.initial(3), e, protected=True)
        self.assertEqual((p.roles, p.ball), ((2, 2, 2, 3, 1, 3), s.ball))

    def test_7034_stats_checks_are_separate(self):
        self.assertEqual(notices.stats('BlockIn', 7, True, 1, 0), (0x4F4431, True))
        self.assertEqual(notices.stats('BlockIn', 7, True, 1, 4), (0x4F447B, False))
        self.assertEqual(notices.stats('CatchIn', 2, True, 1, 128), (0x4F447B, True))
        self.assertEqual(notices.stats('BlockOk', 1, True, 1, 16), (0x5301BE, True))
        for v in (3, 8):
            self.assertEqual(notices.stats('BlockOk', v, True, 1, 0), (0x530144, True))
            self.assertFalse(notices.stats('BlockOk', v, False, 1, 0)[1])
            self.assertIsNone(notices.stats('BlockOk', v, True, 0, 0)[0])
            self.assertIsNone(notices.stats('CatchIn', v, True, 1, 0)[0])

    def test_same_tick_catch_and_record(self):
        a = list(notices.events(fixtures().logic[4, 'M'], 4, 3))
        self.assertEqual(
            [(t[0], t[1], t[6], t[-1]) for t in a], [(3, 'CatchIn', 1, 0), (3, 'BlockOk', None, 1)]
        )
        self.assertEqual(a[0][7:13], a[1][7:13])

    def test_end_current_number_not_old_clip(self):
        self.assertEqual(notices.finish(6, 3), (1, 19, 0x50E0A4, 99, False))
        for v in range(9):
            self.assertEqual(notices.finish(4, v)[:2], (1, 1 if v in (3, 8) else 19))
            a = notices.finish(10, v, True, 7)
            self.assertEqual(a[:2], (2, 7 if v in (3, 8) else 25))
            self.assertEqual(a[3:], (108, True))


class VisualBall(TestCase):
    def test_matching_marker_not_enough(self):
        q = render.notice('BlockIn', False)
        self.assertEqual(q, render.Cue(0x91BB1A))
        self.assertFalse(render.notice('BlockOut', True).connect)
        self.assertEqual(render.notice('BlockOk', True), render.Cue())
        self.assertEqual(render.notice('CatchIn', True, matching=False), render.Cue())
        self.assertEqual(render.notice('CatchIn', True, blocked=True), render.Cue())
        self.assertEqual(render.notice('CatchIn', True, exists=False), render.Cue(0x91BB61, True))

    def test_relink_resets_mode_and_keeps_lock(self):
        v = render.View(2, 2, True, True)
        q = render.notice('BlockIn', True)
        self.assertTrue(q.save and not q.lock)
        self.assertEqual(render.link(v, q), render.View(7, 0, False, True))
        self.assertEqual(render.link(v, render.notice('BlockIn', False)), v)

    def test_catch_d_before_shooter_locks_it(self):
        before, q, last = render.cross(True, 'CatchIn', True, False, 0)
        self.assertEqual(before, last)
        self.assertTrue(last.lock)
        self.assertEqual((q.gate, q.start), ('2124', False))

    def test_shooter_then_catch_sees_other_actor(self):
        _, q, last = render.cross(False, 'CatchIn', True, False, 0)
        self.assertEqual((q.start, q.actor, q.reads), (True, 2, 2))
        self.assertEqual(last, render.View(7, 0, False, True))

    def test_in_does_not_lock_shootout(self):
        _, q, last = render.cross(True, 'BlockIn', True, False, 2)
        self.assertEqual((q.start, q.actor, last), (True, 7, render.View(7, 2, True)))
        _, q, last = render.cross(True, 'BlockIn', True, False, 2, False)
        self.assertEqual((q.reads, last.has, last.actor), (1, False, 7))

    def test_lagged_touch_ball_two_wins(self):
        a = list(render.lagged(solution(), 4, 4, 1, False, 1, 'BlockIn'))
        self.assertEqual([t[0] for t in a if t[2]], [2])
        self.assertEqual([t[0] for t in a if t[3]], [6])
        self.assertEqual(a[5][5:8], (7, 0, 0))
        self.assertEqual(a[5][9], 'B+1212')
        self.assertEqual(a[5][11], 7)

    def test_view_before_d_sees_previous_actor(self):
        a = list(render.lagged(solution(), 3, 2, 0, True, 3, 'CatchIn'))
        self.assertEqual((a[2][5], a[2][11], a[2][-1], a[3][5]), (2, 7, 1, 7))
        with self.assertRaises(ValueError):
            list(render.lagged(None, 1, 1, -1, 0, 1, 'CatchIn'))


class Queue(TestCase):
    def run_jobs(self, pending):
        b = notices.initial(3).ball._replace(pending=pending)
        time = Clocks(3, 0.875, 0.25, 0.375)
        return ball.step(b, time, ball.Velocity('test', TARGET, (1, 2, 0)), solution(), TARGET)

    def test_empty_not_necessarily_held(self):
        q = self.run_jobs(())
        self.assertEqual((q.method, q.time.total), ('外推', 1))
        self.assertEqual(q.stages, ())

    def test_two_requests_only_one_tick(self):
        a, b = self.run_jobs((2,)), self.run_jobs((2, 2))
        self.assertEqual((a.time, a.wrote), (b.time, b.wrote))
        self.assertEqual((a.ball.backup, b.ball.backup), (3, 2))
        self.assertEqual([x.write for x in b.stages], [TARGET] * 2)
        self.assertEqual(b.time, Clocks(2, DT, 0.375, 0))

    def test_two_then_one_keeps_point_and_resets_loose(self):
        a = self.run_jobs((2, 1))
        self.assertEqual(a.time, Clocks(1, 0, 0, DT))
        self.assertEqual((a.wrote, a.velocity, a.method), (TARGET, None, '切換'))
        self.assertEqual(a.ball.backup, 2)

    def test_one_does_not_synthesize_point(self):
        a = self.run_jobs((1,))
        self.assertEqual(a.time, Clocks(1, 0.875, 0, 0.5))
        self.assertIsNone(a.wrote)
        self.assertEqual(a.method, '未寫')

    def test_one_then_two_changes_both_backup_and_clocks(self):
        a = self.run_jobs((1, 2))
        self.assertEqual((a.time, a.ball.backup), (Clocks(2, DT, DT, 0), 1))

    def test_launch_is_mirrored_at_expiry(self):
        self.assertEqual(ball.expiry(solution()), ball.Velocity('到期', (-9, 2, 0), (1, 0, 0)))
        with self.assertRaises(ValueError):
            ball.expiry(replace(solution(), air=True))

    def test_invalid_queue_inputs_are_not_positions(self):
        b = notices.initial(3).ball._replace(pending=(2,))
        with self.assertRaises(ValueError):
            list(ball.consume(b, Clocks(3), ball.Velocity()))
        with self.assertRaises(ValueError):
            list(ball.consume(b, Clocks(1), ball.Velocity()))


class Joint(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = data()

    def play(self, first=3, second=None, **kw):
        return example.play(self.data, Case('fixture', first, second, **kw))

    def test_first_down_and_first_reply_are_different(self):
        r = self.play()
        self.assertEqual(r.case.order, (2, 7))
        self.assertEqual(r.frame(2).pair, (19, 19))
        self.assertIsNone(r.frame(2).arrival)
        a = r.frame(3)
        self.assertEqual((a.pair, a.clip, a.push), ((19, 8), 8, 1))
        self.assertEqual((a.arrival.elapsed, a.arrival.value, a.b1360), (DT, 1, 0))
        self.assertEqual((r.when('BlockIn'), r.when('BlockOut'), r.when('BlockOk')), (6, 6, 7))

    def test_logical_and_ball_write_times(self):
        r = self.play()
        a, b = r.frame(4), r.frame(6)
        self.assertEqual((a.before, a.mid.ball.state, a.clock.elapsed), (1, 3, DT))
        self.assertEqual((b.clear, b.mid.ball.pending, b.after.ball.state), (0x50DE2E, (2,), 2))
        self.assertEqual(b.after.origin, ball.knock(r.trial.shot))
        self.assertEqual([t.step for t in r.turns if t.sent], [7])
        self.assertIsNone(r.expired)

    def test_late_in_to_out_only_f(self):
        r = self.play(tag='F')
        self.assertEqual((r.when('BlockIn'), r.when('BlockOut')), (6, 7))
        self.assertEqual(r.frame(6).after.ball.state, 3)
        self.assertEqual(r.frame(7).after.ball.state, 2)

    def test_other_nine_switches_opponent(self):
        r = self.play(height=32767)
        self.assertEqual(r.trial.shot[:2], (9, 1))
        self.assertEqual(r.frame(7).enemy, (35, 1))
        self.assertNotEqual(r.trial.shot.start, self.play(candidate=9).trial.shot.start)
        self.assertEqual(r.last.enemy, STAND)

    def test_short_precision_changes_launch_not_timing(self):
        a, b = self.play(), self.play(short=True)
        self.assertEqual(a.trial, b.trial)
        self.assertEqual(a.when('BlockOut'), b.when('BlockOut'))
        self.assertNotEqual(a.jobs[0].after.wrote, b.jobs[0].after.wrote)

    def test_carry_affects_actual_ball_only(self):
        a, b = self.play(), self.play(initial_time=0.5)
        self.assertEqual(a.trial, b.trial)
        self.assertNotEqual(a.frame(4).after.wrote, b.frame(4).after.wrote)
        self.assertEqual(a.frame(6).after.wrote, b.frame(6).after.wrote)

    def test_catch_replaces_clip_before_out(self):
        r = self.play(second=4)
        self.assertEqual((r.frame(3).pair, r.frame(3).clip, r.frame(3).value), ((19, 4), 8, 1))
        self.assertEqual((r.frame(4).clip, r.frame(4).value), (4, 3))
        self.assertIsNone(r.when('BlockOut'))
        self.assertEqual((r.when('CatchIn'), r.frame(6).grant), (6, 0x530282))
        self.assertEqual((r.last.pair, r.last.after.ball.key), ((1, 1), 7))

    def test_same_step_as_old_out_has_priority(self):
        a = self.play(second=6)
        self.assertEqual((a.frame(6).clip, a.frame(6).push), (4, 1))
        self.assertEqual([(t.step, t.writes) for t in a.jobs], [(8, ('截球',))])
        self.assertEqual(a.last.after.ball.backup, 3)

    def test_one_later_both_actions(self):
        a = self.play(second=7)
        self.assertEqual((a.frame(6).clip, a.frame(6).pair), (8, (19, 4)))
        self.assertEqual([(t.step, t.writes) for t in a.jobs], [(6, ('封阻',)), (9, ('截球',))])
        self.assertEqual((a.last.after.ball.key, a.last.after.ball.backup), (7, 2))

    def test_calls_not_possessions(self):
        a = self.play(second=8)
        self.assertEqual([t.step for t in a.turns if t.sent], [7, 10])
        self.assertEqual([t.step for t in a.turns if t.grant], [10])

    def test_second_proposal_precedes_first_application(self):
        r = self.play(4, 5)
        self.assertEqual(r.frame(3).pair, (19, 4))
        self.assertEqual(r.frame(4).pair, (19, 8))
        self.assertEqual(r.frame(5).pair, (19, 4))
        self.assertEqual([m.answer.value for m in r.messages], [1, 3])

    def test_miss_with_and_without_renumbering(self):
        a = self.play(3, 4, near=32767)
        b = self.play(3, 4, near=32767, swap=False)
        self.assertEqual((a.again.cause, len(a.messages)), ('本號', 1))
        self.assertEqual([x.value for x in b.messages], [0, 0])
        self.assertEqual((a.expired.step, b.expired.step), (11, 11))
        self.assertEqual(b.expired.expired.points, 2)

    def test_unphysical_order_is_rejected(self):
        for first, due in ((2, None), (3, 3), (6, 4)):
            with self.assertRaises(ValueError):
                self.play(first, due)
        with self.assertRaises(ValueError):
            self.play(3, seven=True)
        with self.assertRaises(ValueError):
            self.play().frame(0)

    def test_expire_then_block(self):
        a = self.play(8)
        self.assertEqual(a.expired.step, 11)
        t = a.frame(11)
        self.assertEqual(t.writes, ('到期', '封阻'))
        self.assertEqual(t.mid.ball.pending, (2, 2))
        self.assertEqual(t.after.ball.backup, 2)
        jobs = list(race.jobs(a))
        self.assertEqual([z[3] for z in jobs], [3, 2])
        self.assertEqual([z[-1].write for z in jobs], [a.trial.shot.position] * 2)

    def test_expire_then_catch(self):
        a = self.play(8, 9)
        t = a.frame(11)
        self.assertEqual((t.writes, t.mid.ball.pending), (('到期', '截球'), (2, 1)))
        self.assertEqual((t.after.time, t.after.wrote), (Clocks(1, 0, 0, DT), (-9, 2, 0)))

    def test_seven_first_stops_expiry(self):
        for after, v in ((None, 2), (9, 1)):
            a = self.play(8, after, seven=True)
            self.assertIsNone(a.expired)
            self.assertEqual((a.case.press, a.trial.time), (3, 0.25))
            self.assertEqual(a.frame(11).mid.ball.pending, (v,))
            self.assertEqual(a.last.after.ball.backup, 3)

    def test_different_steps_preserve_loose_clock(self):
        a = self.play(9)
        p, q = (t.after for t in a.jobs)
        self.assertEqual((p.origin.writer, q.origin.writer), ('到期', '封阻'))
        self.assertEqual([v.time.total for v in (p, q)], [DT, DT])
        self.assertEqual([v.time.loose for v in (p, q)], [DT, 2 * DT])
        self.assertEqual(q.ball.backup, 2)

    def test_closed_form_against_all_positive_timings(self):
        counts = Counter()
        twice = 0
        for _, _, r, a, writes in race.schedules(self.data):
            counts[writes] += 1
            twice += len(a.scores) == 2
            self.assertEqual(r.last.after.ball.key, 7 if '截球' in writes else 2)
        self.assertEqual(sum(counts.values()), 420)
        self.assertEqual((twice, counts['封阻',], counts['到期', '封阻', '截球']), (120, 34, 57))

    def test_request_order_affects_hold_not_score(self):
        a = self.play()
        p, q = race.scoring(a, 0), race.scoring(a, 1)
        self.assertEqual((p.before.h100, q.before.h100), (0, 1))
        self.assertEqual((p.host.pending, q.host.pending), (1, 0))
        self.assertEqual((p.host.hold, q.host.hold), (0, 0))
        self.assertIsNone(p.result)

    def test_read_and_zero_are_distinct(self):
        a = race.scoring(self.play(8), 1).result
        b = race.scoring(self.play(8, 9), 1).result
        self.assertEqual((a.read, b.read), (False, True))
        self.assertEqual((a.gate, b.gate), ('未讀', '零'))
        self.assertEqual(a.after.totals, b.after.totals)

    def test_ordinary_miss_reports_two(self):
        g = race.scoring(self.play(near=32767), 1)
        self.assertEqual((g.value, g.result.ok, g.result.after.totals), (TOKEN, True, (10, 7)))

    def test_five_read_without_points(self):
        g = race.scoring(self.play(second=4, add=-1, follow=32767), 2)
        self.assertEqual((g.host.h101, g.value, g.result.gate), (1, 0, '零'))
        self.assertEqual(g.result.after.totals, (8, 7))

    def test_next_d_uses_previous_write(self):
        r = self.play()
        a = rebound.trial(r, 10, solution(), 0.2)
        self.assertIsNone(a.send)
        b = rebound.trial(r, 11, solution(), 0.2)
        self.assertEqual(b.b.point, r.frame(10).after.wrote)
        self.assertEqual((b.pair, b.result.point), (STAND, b.b.point))
        self.assertNotEqual(b.result.point, r.frame(11).after.wrote)

    def test_next_d_force_compare(self):
        a, b = (rebound.trial(self.play(), 13, solution(), 0.2, force=v) for v in (0, 1))
        self.assertEqual(a.b.point, b.b.point)
        self.assertNotEqual(a.result.point, b.result.point)
        self.assertEqual((a.result.point, b.result.point), (a.result.probe.result.point, b.b.point))
        self.assertEqual(b.send.value, 1)

    def test_116_expires_but_232_remains(self):
        r = self.play()
        t = rebound.trial(r, 13, solution(), 0.2)
        for flag, visits, remaining, reply in ((0, 9, 0, 0), (1, 8, 1, 0), (1, 9, 0, 1)):
            _, h, b = rebound.host(r, t, flag, visits)
            self.assertEqual((h.h116, h.h232, b.value), (remaining, 1 - flag, reply))

    def test_rebound_tip_scheduled_after_install(self):
        r = self.play()
        t = rebound.trial(r, 13, solution(), 0.2)
        for flag, key, state in ((0, 2, 2), (1, 7, 1)):
            _, _, ans = rebound.host(r, t, flag, 9)
            c = {(16, t.send.no, 'M'): (clip(28, ('TipIn', 3)),)}
            x = rebound.returned(r, t, ans, c)
            self.assertEqual((x[0], x[8], x[12], x[15]), (14, 15, key, state))


class InsideRange(TestCase):
    w = drive.window(28 / 30)

    def test_three_steps_not_the_block_event(self):
        self.assertEqual([i for i in range(11) if self.w.allows(i * DT)], [2, 3, 4])
        self.assertFalse(self.w.allows(28 / 30))
        self.assertEqual(self.w.high, f(f(query_time(28 / 30) - f(0.1)) - f(0.4)))

    def test_both_times_strict(self):
        for t, side in ((self.w.low, 1), (self.w.high, -1)):
            self.assertFalse(self.w.allows(t))
            self.assertTrue(self.w.allows(neighbor(t, side)))
            self.assertFalse(self.w.allows(neighbor(t, -side)))

    def test_missing_block_not_a_zero_time_window(self):
        a = drive.window(None)
        self.assertEqual(a.q, f(0.1))
        self.assertFalse(any(a.allows(t) for t in (-0.5, 0, 0.2, 0.25)))
        b = drive.window(0.75)
        self.assertFalse(b.allows(0.2))
        self.assertTrue(b.allows(neighbor(f(0.2), 1)))

    def test_side_equal_total_strict(self):
        side, d = drive.reach()
        self.assertEqual((side, d), (f(0.84), f(1.46)))
        self.assertTrue(drive.lane(self.w, 0.25, side, 0).active)
        self.assertEqual(drive.lane(self.w, 0.25, neighbor(side, 1), 0).reason, '側距')
        self.assertTrue(drive.lane(self.w, 0.25, neighbor(d, -1)).active)
        self.assertEqual(drive.lane(self.w, 0.25, d).reason, '總距')

    def test_directly_behind_sine_of_rounded_pi(self):
        self.assertEqual(drive.lane(self.w, 0.25, 1, -1).reason, '方向')
        a = drive.lane(self.w, 0.25, 1, -1, k=1)
        self.assertTrue(a.back)
        self.assertLess(a.side, 0)
        self.assertEqual(a.reason, '側距')
        self.assertTrue(drive.lane(self.w, 0.25, 0.75, -0.8, k=1).active)

    def test_1768_sends_fixed_ten(self):
        q = drive.lane(self.w, 0, 7, -1, locked=True)
        self.assertEqual((q.active, q.reason), (True, '1768'))
        self.assertEqual(
            drive.decide(q, drive.rate(), power=True, index=1), drive.Call(10, 0, -1, 0x50065F, ())
        )
        g = drive.lane(self.w, 0.2)
        self.assertFalse(g.active)
        self.assertEqual(
            drive.decide(g, drive.rate(), power=True, index=1), drive.Call(13, 0, -1, 0x502723, ())
        )

    def test_power_clips_before_modifiers(self):
        self.assertEqual(drive.rate(), drive.Rate(35, 1, 35, 25, f(13.2), 29))
        self.assertEqual(drive.rate(1, 130).base, 5)
        self.assertEqual(drive.rate(130, 1).base, 65)
        self.assertEqual(drive.rate(1, 130).fail, 50)
        self.assertEqual(drive.rate(130, 1).fail, 15)
        self.assertEqual(drive.rate(130, 1, k=1, add=45).main, 90)

    def test_state_and_debuff(self):
        for pos in range(7):
            a = drive.rate(state=2, position=pos, add=3, p392=7, other116=2, minus=True)
            self.assertEqual(a.main, 17 if pos in (0, 1, 3, 4) else 38)
        self.assertEqual(drive.rate(weak=True).main, f(35 * f(0.3)))
        with self.assertRaises(ValueError):
            drive.rate(0, 40)

    def call(self, **kw):
        return drive.decide(drive.lane(self.w, 0.25), drive.rate(), **kw)

    def test_which_draws_happened(self):
        lead = (0x500726, 0x500ACC)
        self.assertEqual(self.call().draws, (*lead, 0x50124F))
        self.assertEqual(self.call(will=True).draws, (*lead, 0x500B82))
        self.assertEqual(self.call(will=True, extra=4326).draws, (*lead, 0x500B82, 0x50124F))
        self.assertEqual(self.call(main=11469).draws, lead)
        self.assertEqual(self.call(main=11469, rescue=True).draws, (*lead, 0x501E84))

    def test_tail_forced_by_back_but_retry_overwrites(self):
        a = drive.lane(self.w, 0.25, 0.75, -0.8, k=1)
        self.assertEqual(drive.decide(a, drive.rate(k=1)).tail, 1)
        self.assertEqual(self.call(first=8192).tail, 1)
        self.assertEqual(self.call(first=8191).tail, 0)
        self.assertEqual(self.call(first=0, will=True, extra=4325)[1:4], (7, -1, 0x501078))

    def test_eighteen_skips_flavor(self):
        c = self.call(power=True, ultimate=True, index=2)
        self.assertEqual((c.code, c.site, c.draws), (18, 0x501236, (0x500726, 0x500ACC)))
        self.assertEqual(self.call(flavor=24576).site, 0x501E23)
        self.assertEqual(self.call(flavor=24575).site, 0x5018ED)

    def test_rescue_only_after_failure(self):
        self.assertEqual(self.call(main=11469, rescue=True, extra=9502)[1:4], (2, 2, 0x5021C8))
        self.assertEqual(self.call(main=11469, rescue=True, extra=9503)[1:4], (0, -1, 0x50244F))
        self.assertEqual(self.call(main=11468, rescue=True).value, 2)


class Contact(TestCase):
    source: ClassVar = {'M': clip(71, ('Block', 28)), ('M', 'Block'): tracks()}

    def trial(self, will, *, boost=False, s=0, j=None):
        return contact.trial(BOOK, self.source, fixtures(), 'M', will, boost, s, j)

    def test_shootout_scale_has_two_absolute_values(self):
        q = tracks((0, 1, -2), (1, 3, 1))
        width, factors = contact.stretch(q, 3.75, 200)
        self.assertEqual(width, 3)
        self.assertEqual(factors, (1, f(0.9), 1.25))
        a, b = contact.contact(self.source, 'M', factors)
        self.assertEqual((a[0], a[1], b[1]), (-8, f(0.9), f(1.8)))

    def test_zero_denominator_not_replaced_with_unit(self):
        with self.assertRaises(ValueError):
            contact.stretch(tracks(ZERO, ZERO), 1, 180)
        with self.assertRaises(ValueError):
            contact.stretch(tracks(), 1, 0)

    def test_position_replaces_only_y(self):
        a, b = (-9, 1.5, 0), (-10, 2.25, 1)
        s = contact.shot(10, a, b, True)
        self.assertEqual(s.start, (-9, 0, 0))
        self.assertEqual(s.position, (-9, 2.25, 0))
        self.assertEqual(s.velocity, (5.5, 1, 0))
        self.assertEqual(contact.shot(13, a, b, False).velocity, (-1.5, 1.5, 0))

    def test_flavors(self):
        for i in range(9):
            self.assertEqual(contact.power(True, i)[:2], ((5.5, 1), (7, -1.5), (3, -10))[i // 3])
        with self.assertRaises(ValueError):
            contact.power(True, 9)
        with self.assertRaises(ValueError):
            contact.shot(18, TARGET, ZERO, True)

    def test_no_s_same_in_different_ball(self):
        q, t = (self.trial(w)[-1] for w in range(2))
        self.assertEqual((q.at, t.at, q.cause, t.cause), (7, 7, '排掉', '改投'))
        self.assertEqual((q.after, t.after), (6, 6))
        self.assertEqual([contact.state(x.effect).ball.state for x in (q, t)], [2, 1])

    def test_s_after_either_first_reply(self):
        for will, j in product(range(2), range(4, 8)):
            d, y, h, c, b, shift, t = self.trial(will, s=8, j=j)
            self.assertEqual((d.value, y.value, c.me, b.me), (7 if will else 2, 8, d.value, 8))
            self.assertEqual((t.at, t.cause, t.effect.other), (j + 2, '截球', 6))
            q = contact.state(t.effect)
            self.assertTrue(shift)
            self.assertEqual((h.key, q.ball.key, q.ball.state, q.ball.backup), (7, 7, 1, 1))

    def test_s_alternate_tail_controls_reaction(self):
        _, follow, *_, t = self.trial(True, s=1, j=4)
        self.assertEqual((follow.tail, t.effect.plays), (1, ((20, 31),)))

    def test_delayed_replacement_can_keep_only_old_statistics(self):
        a = self.trial(True, s=8, boost=True, j=6)[-1]
        # For 13, step 7 cancels the old Out but not the In at 6. Neither queues a ball.
        with patch.object(contact, 'event', wraps=notices.event) as seen:
            b = self.trial(True, s=8, boost=True, j=7)[-1]
        self.assertEqual(
            [x.args for x in seen.call_args_list], [((19, 17), 'BlockIn', 7), ((19, 17), 'CatchIn', 8)]
        )
        self.assertEqual((a.old, b.old), (6, 6))
        self.assertEqual((a.old_hits, b.old_hits), (0, 1))
        self.assertFalse(b.effect.retry)
        self.assertEqual(b.effect.queue, 1)

    def test_s_miss_restores_token(self):
        for w in range(2):
            _, follow, h, a, b, shift, t = self.trial(w, s=5, j=4)
            self.assertFalse(shift)
            self.assertEqual((follow.value, h.h101, h.key), (5, 1, 2))
            self.assertEqual((a.b1360, a.backup, b.me, b.b1360), (0, TOKEN, 0, TOKEN))
            self.assertEqual((t.cause, t.effect.clear, t.effect.queue), ('原投', None, None))


class Retry(TestCase):
    book: ClassVar = {0: [solution('fail', '.06')], 3: [solution('success', '.737'), solution('fail', '.764')]}
    new = retry.Ready(TARGET, TOKEN, 3, 0)
    old = retry.Ready()

    def steps(self, arrival=3, *, s=TOKEN):
        return list(retry.again(self.book, self.old, self.new._replace(token=s), 7, 4, arrival))

    def test_d_not_clipped_to_interval(self):
        self.assertEqual(retry.chance(3.75), f(56.525005))
        self.assertGreater(retry.chance(0), retry.chance(2))
        self.assertGreater(retry.chance(2), retry.chance(3.75))
        self.assertGreater(retry.chance(3.75, add=2), retry.chance(3.75))

    def test_aim_uses_v32_position_and_143_key(self):
        grid = Grid((2.3, 3.5, 4.8, 6, 7.5), (34, 70, 106, 142))
        p, n = retry.aim(grid, (0.44649163, 0, 0.66629905))
        self.assertEqual(n, 3)
        self.assertAlmostEqual(p[0], -8.416299, places=5)
        self.assertAlmostEqual(p[2], 0.44649163, places=6)

    def test_1242_requires_both_tests(self):
        for phase, found in product((1, 5), range(2)):
            a = retry.store(self.old, self.new, phase, found)
            self.assertEqual(a, self.new._replace(marked=True) if phase == 1 and found else self.old)

    def test_7_copies_unmarked_and_keeps_position(self):
        key, r = retry.take(self.new)
        self.assertEqual(key, (TOKEN, 3, 0))
        self.assertEqual((r.marked, r.key, r.position), (False, (0, 0, 0), TARGET))

    def test_three_fields_clear_but_mark_does_not(self):
        e = notices.event((19, 10), 'BlockIn', 7)
        saved = retry.store(self.old, self.new)
        key, r = retry.intercept(saved, e)
        self.assertEqual(key, self.new.key)
        self.assertTrue(r.marked)
        self.assertEqual(r.key, (0, 0, 0))

    def test_s_diverts_clear_only_mark(self):
        for v in (0, 8):
            e = notices.event((19, 17), 'CatchIn', v)
            saved = retry.store(self.old, self.new)
            self.assertEqual(retry.intercept(saved, e), (None, self.new))
        old_in = notices.event((19, 17), 'BlockIn', 7)
        self.assertEqual(retry.intercept(saved, old_in), (None, saved))

    def test_143_blend_zero_and_fourth_push(self):
        q = clip(36, ('ShootOut', 15))
        a = sweep(q, True, 0.125, 0)[1]
        b = sweep(q)[1]
        self.assertEqual((a[3].notices, len(a)), (('ShootOut',), 10))
        self.assertEqual((b[3].notices, b[4].notices, len(b)), ((), ('ShootOut',), 11))

    def test_first_after_change_and_limit(self):
        for token in (0, TOKEN):
            a = self.steps(7, s=token)
            self.assertEqual((a[0].clock.elapsed, a[1].clock.elapsed), (0, DT))
            self.assertTrue(a[3].clock.armed and a[3].saved.marked)
            self.assertEqual((a[4].step, a[4].clock.elapsed, a[4].saved.marked), (11, DT, False))
            self.assertEqual(a[4].clock.limit, f(f(0.737 if token else 0.764) + f(0.1)))
            self.assertEqual((a[-1].step, a[-1].probe, a[-1].stop), (17, 0.875, False))

    def test_same_step_before_in_like_early_write(self):
        a, b = self.steps(), self.steps(7)
        self.assertEqual(a[0].key, b[0].key)
        self.assertEqual(a[1:], b[1:])

    def test_late_write_does_not_select_again(self):
        for j in (8, 10, 11):
            a = self.steps(j)
            self.assertTrue(all(x.key == (0, 0, 0) for x in a))
            self.assertEqual((a[-1].step, a[-1].stop, a[-1].saved), (12, False, self.new))

    def test_arrival_after_release_can_stop_at_expiry(self):
        a = self.steps(12)
        self.assertEqual((a[-1].step, a[-1].stop, a[-1].saved), (12, True, self.new))
        self.assertTrue(a[-1].expired)
        self.assertEqual(self.steps(None)[-1].saved, self.old)

    def test_fixture_requires_a_real_lookup(self):
        with self.assertRaises(ValueError):
            list(retry.again({}, self.old, self.new, 7, 4, 3))

    def test_1243_preserves_116_and_other_mark(self):
        a = accept(Host(nodes=(Node(2, 1), Node(7))), 7, 7, code=10).after
        b = retry.reset(a, 2, (11, 143), {2, 4})
        self.assertEqual((a.h124, a.h232, a.node(7).mark), (1, 1, 1))
        self.assertEqual((b.node(2).credit, b.node(7), b.h116), (0, Node(7, 0, 1), 1))
        self.assertEqual((b.h120, b.h124, b.h128, b.h232, b.h100, b.h101, b.flag), (0, 0, 0, 0, 0, 0, 3))

    def test_1243_skip_only_group_eleven(self):
        a = Host(h124=1, flag=2)
        self.assertEqual(retry.reset(a, 2, (11, 4), {4}), a)
        self.assertEqual(retry.reset(a, 2, (12, 4), {4}), Host())

    def test_missing_key_still_clears_shared_fields(self):
        a = Host(nodes=(Node(7, 1, 1),), h120=1, h128=1, h100=1, h101=1)
        for k in (0, 2):
            b = retry.reset(a, k, (11, 143), set())
            self.assertEqual(b, Host(nodes=a.nodes))
