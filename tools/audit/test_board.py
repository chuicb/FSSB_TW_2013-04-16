"""Synthetic D, 1011, TipIn and 1016 witnesses. No PE, files, wall clock or live client."""

from dataclasses import replace
from decimal import Decimal
from itertools import product
from struct import pack
from unittest import TestCase

import board_apply as playback
import board_chain as chain
import board_clips as clips
import board_context as context
import board_direction as directions
import board_example as example
import board_finish as finish
import board_follow as follow
import board_gate as gate
import board_host as host
import board_input as inputs
import board_live as live
import board_origin as origin
import board_predict as predict
import board_reach as reach
import board_relay as relay
import board_release as release
import board_render as render
import board_return as reply
import board_second as second
import board_shape as shapes
import board_style as style
import board_touch as touch
import jumper_expiry as expiry
import origins
from board_context import Candidate
from board_input import Keys, consume, cycle
from board_predict import Actor, Read
from board_relay import NEGATIVE
from client import single
from jumper_curve import Sample
from jumper_origin import GOAL, UNIT
from passing_precision import value, word
from passing_ranges import neighbor
from passing_receiver import elapsed
from passing_skills import draw
from passing_skills import test_limit as compare_dunk
from pick_normal import height
from pick_notices import sweep
from releases import query_time
from solutions import Grid, Solution
from step_spatial import ZERO, vec
from timelines import Clip, Event

DT = 0.125
IDLE = (1, 19)
CENTER = (-9.25, 0, 0)
TARGET = (-9.75, 3, 0)
CURRENT = (-8.75, 2.5, 0)
A = Actor(CENTER)
B = Read(CURRENT, 0)
L = reach.reach(A.stats)


def clip(*events, frames=30, name='example', index=1):
    def marker(tag, key):
        frac = single(key / frames)
        return Event(pack('<f', frac), tag, frac)

    return Clip('fixture', index, 80, name, b'', 30, frames, b'', tuple(marker(*e) for e in events))


def layout(q, marker='TipIn', a=(-1, -2, -3), b=(2, 3, 4)):
    i, e = next((i, e) for i, e in enumerate(q.events) if e.name == marker)
    f = e.fraction
    x, j = origins.nearest(q.frames, f)
    s = origins.Sample(
        q.offset + 411 + i * 69,
        q.frames,
        f,
        x,
        j,
        61,
        origins.TrackKey(59, q.frames, 1000, f, a),
        origins.TrackKey(60, q.frames, 2000, f, b),
    )
    return origins.Layout(61, {b'ORIGIN': (59, q.frames), b'BALL': (60, q.frames)}, s)


def solution(tag='fail', index=0, air=False, *, end=(9.75, 3, 0), v=ZERO):
    # Only the T and extrapolation branch of 5DE030 is used.
    def xyz(p):
        return tuple(Decimal(x) for x in p)

    return Solution(7 + index, tag, index, air, Decimal('.5'), xyz(ZERO), (), Decimal(0), xyz(end), xyz(v))


class PhysicalD(TestCase):
    def test_first_down_does_not_immediately_add_dt(self):
        t = cycle(Keys(), 1, '+')
        self.assertEqual(t.deliver, (20,))
        self.assertEqual(t.keys, Keys(128, 1, 0, 0, True))

    def test_consume_is_not_a_physical_release(self):
        k = consume(cycle(Keys(), DT, '+').keys)
        self.assertEqual(k, Keys(128, 0, 0, 0, True, (-20,)))
        self.assertEqual(cycle(k, DT).deliver, (-20,))

    def test_hold_only_notifies_thirteen_after_timeout(self):
        k = consume(cycle(Keys(), DT, '+').keys)
        t = cycle(cycle(k, DT).keys, DT)
        self.assertEqual((t.deliver, t.keys), ((13,), Keys(1)))
        self.assertEqual(cycle(t.keys, DT).deliver, ())

    def test_timeout_does_not_consume_unread_twenty(self):
        t = cycle(cycle(Keys(), DT, '+').keys, 0.3)
        self.assertEqual((t.timeout, t.keys.first), (13, 1))

    def test_release_keeps_the_window(self):
        k = cycle(cycle(Keys(), DT, '+').keys, 0.1, '-')
        self.assertEqual(k.physical, (-13, -20))
        self.assertEqual(k.keys, Keys(timer=single(0.1), armed=True))
        self.assertEqual(cycle(k.keys, 0.1, '+').deliver, (21,))

    def test_released_timeout_sends_nothing(self):
        t = cycle(Keys(timer=0.125, armed=True), DT)
        self.assertEqual((t.deliver, t.keys), ((), Keys()))

    def test_release_after_second_does_not_clear_53(self):
        k = cycle(cycle(Keys(), DT, '+').keys, 0.1, '-+-').keys
        self.assertEqual(k, Keys(second=1))

    def test_same_batch_twenty_twice(self):
        t = cycle(Keys(), DT, '+-+')
        self.assertEqual(t.deliver, (20, -13, -20, 20))
        self.assertTrue(t.keys.armed)

    def test_next_step_second_no_poll(self):
        k = consume(cycle(Keys(), DT, '+').keys)
        t = cycle(k, DT, '-+')
        self.assertEqual(t.deliver, (-20, -13, -20, 21))
        self.assertEqual(t.keys, Keys(128, 0, 1))

    def test_zero_and_negative_are_first(self):
        for t in (-0.125, 0):
            self.assertEqual(inputs.down(t, False), (20, t, True))

    def test_exact_two_tenths_inclusive(self):
        self.assertEqual(inputs.down(single(0.2), True), (21, 0, False))
        x = neighbor(0.2, 1)
        self.assertEqual(inputs.down(x, True), (None, x, True))

    def test_expire_first_then_repress(self):
        t = cycle(Keys(128, timer=0.125, armed=True, pending=(-20,)), DT, '-+')
        self.assertEqual(t.deliver, (-20, 13, -13, -20, 20))

    def test_not_a_key_parser(self):
        with self.assertRaises(ValueError):
            cycle(Keys(), DT, 'D')


class Route(TestCase):
    def test_shot_and_loose_defender_choose_different_functions(self):
        self.assertEqual(gate.entrance(3, 3, IDLE)[:2], (0x4CD11A, 0x4C6CE0))
        self.assertEqual(gate.entrance(2, 3, IDLE)[:2], (0x4CD3B0, 0x4C71D0))

    def test_role_two_through_the_shot(self):
        a = [gate.entrance(n, 2, IDLE) for n in (1, 3, 2)]
        self.assertEqual([p.site for p in a], [0x4CD01B, 0x4CD110, 0x4CD25C])
        self.assertEqual({p.fn for p in a}, {0x4C71D0})

    def test_held_tipped_gate(self):
        for role in (2, 3):
            self.assertEqual(gate.entrance(1, role, IDLE, tipped=1), gate.Path())
            self.assertNotEqual(gate.entrance(3, role, IDLE, tipped=1), gate.Path())

    def test_protected_switch_only_for_loose_attack(self):
        for state, enable, tipped in product((1, 2, 3), range(2), range(2)):
            p = gate.entrance(state, 2, IDLE, enable, True, tipped)
            self.assertEqual(p.fn == 0x4C8580, bool(state == 2 and enable and not tipped))

    def test_guard_1349(self):
        self.assertEqual(gate.entrance(2, 3, IDLE, other=1).site, 0x4CD3A6)
        self.assertEqual(gate.entrance(2, 2, IDLE, other=1).site, 0x4CD25C)

    def test_32_vs_33(self):
        for role, n in ((2, 32), (3, 33)):
            self.assertTrue(gate.entrance(2, role, (4, n)).site)
            self.assertIsNone(gate.entrance(2, role, (4, 65 - n)).site)

    def test_30_and_25_only_after_drop(self):
        for n in (30, 25):
            self.assertIsNone(gate.entrance(3, 2, (4, n)).site)
            self.assertTrue(gate.entrance(2, 2, (4, n)).site)

    def test_34_3_not_whole_group(self):
        self.assertIsNotNone(gate.entrance(2, 3, (34, 3)).site)
        self.assertIsNone(gate.entrance(2, 3, (34, 4)).site)
        self.assertIsNone(gate.entrance(2, 2, (34, 3)).site)

    def test_still_21_means_no_poll(self):
        p = gate.entrance(3, 3, (21, 5))
        self.assertEqual(p.fn, 0x4C6CE0)
        self.assertIsNone(gate.poll(p, (21, 5)).poll)

    def test_masks_on_different_sides_of_poll(self):
        p = gate.poll(gate.entrance(3, 3, IDLE), IDLE, mask=4)
        q = gate.poll(gate.entrance(2, 3, IDLE), IDLE, mask=2)
        self.assertEqual((p.poll, q.poll, q.clear), (None, 0x4C71F5, None))

    def test_kind_zero_ignores_both_masks(self):
        for n in (3, 2):
            self.assertTrue(gate.poll(gate.entrance(n, 3, IDLE), IDLE, mask=6, kind=0).clear)

    def test_armed_checks_before_twenty(self):
        p = gate.entrance(2, 2, IDLE)
        self.assertEqual(gate.poll(p, IDLE, blocked=True), p)
        hit, armed, *_ = elapsed(1, 0.25, DT, 0.25)
        self.assertTrue(hit)
        self.assertEqual(gate.poll(p, IDLE, blocked=armed).target, 0x50E260)

    def test_not_local_does_not_consume(self):
        q = gate.poll(gate.entrance(2, 2, IDLE), IDLE, local=False)
        self.assertIsNotNone(q.poll)
        self.assertIsNone(q.clear)
        self.assertIsNone(q.target)

    def test_alternate_not_automatic(self):
        p = gate.entrance(2, 2, (4, 30), protected=1)
        self.assertEqual(gate.poll(p, (4, 30)).target, None)
        self.assertEqual(gate.poll(p, IDLE).target, 0x50FF30)

    def test_outside_branch(self):
        for s, r in ((1, 1), (4, 1), (5, 3)):
            with self.assertRaises(ValueError):
                gate.entrance(s, r, IDLE)

    def test_pass_in_flight_tests_role(self):
        p = gate.entrance(4, 3, IDLE)
        self.assertEqual((p.site, p.fn), (0x4CD407, 0x4C6CE0))
        self.assertEqual(gate.entrance(4, 2, IDLE).site, None)


class Candidates(TestCase):
    def test_20_independent_of_group(self):
        for n in (1, 7, 18):
            self.assertEqual(context.select([Candidate(2, n, 20)], 7, 1), (2, '號20'))

    def test_18_19_need_group_seven(self):
        for n in (18, 19):
            self.assertEqual(context.select([Candidate(2, 7, n)], 7, 1)[0], 2)
            self.assertIsNone(context.select([Candidate(2, 1, n)], 7, 1)[0])

    def test_armed_outranks_group_only(self):
        for n in (11, 12):
            self.assertEqual(context.select([Candidate(2, n, 1, True)], 7, 1)[1], '1737')
            self.assertEqual(context.select([Candidate(2, n, 1)], 7, 1)[1], '11/12')

    def test_skip_own_team_and_same_key(self):
        players = [Candidate(k, 1, 20) for k in (8, 2, 3)]
        self.assertEqual(context.select(players, 2, 1)[0], 3)

    def test_mode_16_uses_player_for_key_but_manager_for_team(self):
        players = [Candidate(k, 1, 20) for k in (2, 3, 6, 7)]
        self.assertEqual(context.select(players, 2, 1, f=16)[0], 2)
        self.assertEqual(context.select(players, 2, 0, f=16)[0], 6)
        self.assertEqual(context.select(players, 2, 0, f=4)[0], 2)

    def test_first_player_not_best_reason(self):
        players = [Candidate(3, 11, 1), Candidate(2, 7, 18)]
        self.assertEqual(context.select(players, 7, 1), (3, '11/12'))
        self.assertEqual(context.select(reversed(players), 7, 1)[0], 2)


class Limits(TestCase):
    def test_known_spill_is_below_161(self):
        self.assertEqual(L, (neighbor(1.61, -1), single(3.55)))

    def test_air_constants(self):
        x = reach.reach(A.stats, True)
        self.assertEqual(x, (single(1.81), single(3.7)))

    def test_rebound_weighs_more_than_jump(self):
        x = reach.reach(reach.Stats(40, 60))
        y = reach.reach(reach.Stats(60, 40))
        self.assertGreater(x.radius, y.radius)
        self.assertEqual((x.height, y.height), (3.625, single(3.475)))

    def test_corrections_independent(self):
        x = reach.reach(reach.Stats(radial=0.125))
        y = reach.reach(reach.Stats(vertical=0.25))
        self.assertEqual((x.height, y.radius), (L.height, L.radius))
        self.assertAlmostEqual(y.height - L.height, 0.25)

    def test_gap_is_strict(self):
        self.assertFalse(reach.compare(0, L.radius, 3, L).near)
        self.assertTrue(reach.compare(0, neighbor(L.radius, -1), 3, L).near)

    def test_height_is_open_at_both_ends(self):
        for y, delta in ((1.8, 1), (L.height, -1)):
            self.assertFalse(all(reach.compare(0, 1, y, L)))
            self.assertTrue(all(reach.compare(0, 1, neighbor(y, delta), L)))

    def test_45_degree_rejection_without_diagnostic(self):
        t = reach.compare(45, 1, 2, L)
        self.assertFalse(t.arc)
        self.assertEqual(t.codes, ())
        self.assertTrue(reach.compare(neighbor(45, -1), 1, 2, L).arc)

    def test_last_code_can_replace_distance_code(self):
        self.assertEqual(reach.compare(80, 2, 4, L).codes, (5, 6))
        self.assertEqual(reach.compare(90, 2, 0, L).codes, (5, 8))

    def test_vertex_is_goal_y_ignored(self):
        a, d, t = reach.measure((-8.75, 9, 0), NEGATIVE, TARGET, L)
        self.assertEqual((a, d, all(t)), (0, 1, True))

    def test_first_opponent_only_even_outside_arc(self):
        ps = [reach.Opponent(6, 1, 30, (1, 0, 0)), reach.Opponent(7, 1, 30, (3, 0, 0))]
        first = reach.opponent(0, ps, (2, 0, 0), (4, 0, 0), (3, 3, 0))
        self.assertEqual(first, (6, 0, None))
        self.assertTrue(reach.opponent(0, ps[::-1], (2, 0, 0), (4, 0, 0), (3, 3, 0)).blocked)

    def test_skip_teammates_and_other_groups(self):
        ps = [reach.Opponent(1, 0, 30, CENTER), reach.Opponent(7, 1, 29, TARGET)]
        self.assertEqual(reach.opponent(0, ps, CENTER, NEGATIVE, TARGET), reach.Check())

    def test_opponent_135_includes_equal_but_not_2(self):
        p = [reach.Opponent(7, 1, 30, ZERO)]
        q = reach.opponent(0, p, (1, 0, 0), (-1, 0, 1), (2, 2, 0))
        self.assertEqual((q.angle, q.gap, q.blocked), (135, 2, False))


class Direction(TestCase):
    def test_direction_one_includes_45(self):
        self.assertEqual(directions.classify(45, 1), 1)
        self.assertEqual(directions.classify(neighbor(45, 1), 1), 4)

    def test_direction_two_excludes_180(self):
        self.assertEqual([directions.classify(a, -1) for a in (135, neighbor(180, -1), 180)], [2, 2, 3])

    def test_sign_only_breaks_the_remaining_tie(self):
        self.assertEqual([directions.classify(90, v) for v in (-0.5, 0, 0.5)], [3, 3, 4])

    def test_exactly_behind_is_not_diagonally_behind(self):
        self.assertEqual(directions.facing(CENTER, CURRENT, (-1, 0, 0)).direction, 3)
        self.assertEqual(directions.facing(CENTER, (-8.75, 2, 0.1), (-1, 0, 0)).direction, 2)

    def test_turn_does_not_replace_cross(self):
        a = directions.facing(ZERO, (1, 7, 0), (0, 0, -1), (0, 0, 1))
        self.assertEqual((a.cross, a.angle, a.direction), (-1, 90, 3))

    def test_turned_axis_changes_angle(self):
        a = directions.facing(ZERO, (1, 7, 0), (0, 0, -1), (1, 0, 0))
        self.assertEqual((a.cross, a.angle, a.direction), (-1, 0, 1))

    def test_zero_horizontal_ray(self):
        a = directions.facing(CENTER, (-9.25, 2, 0), (-1, 0, 0))
        self.assertEqual((a.ray, a.angle, a.direction), (ZERO, 90, 3))


class Lookahead(TestCase):
    def test_nonlocal_does_not_send(self):
        t = predict.attempt(A, B, NEGATIVE, None, 0, local=False)
        self.assertIsNone(t.site)
        self.assertIsNone(t.flag)

    def test_initial_gate_wins_over_2240(self):
        for b, item in (
            (B, None),
            (B._replace(value=1), solution()),
            (B._replace(state=3), solution()),
            (B._replace(state=1), solution()),
        ):
            t = predict.attempt(A._replace(blocked=True), b, NEGATIVE, item, 0.2)
            self.assertEqual((t.ret, t.wrote16, t.direction, t.flag), (0, False, 1, 0))

    def test_2240_after_bypass(self):
        t = predict.attempt(A._replace(blocked=True), B._replace(f1347=1), NEGATIVE, None, 0.2)
        self.assertEqual((t.site, t.direction, t.wrote16), (0x50E52C, 0, False))

    def test_no_invented_xyz(self):
        with self.assertRaises(ValueError):
            predict.attempt(A, B._replace(f1347=1), NEGATIVE, None, 0.2)

    def test_valid_future_returns_false(self):
        p = predict.forecast(solution(), 0.125, 0.25, True)
        self.assertEqual((p.q, p.time, p.result.u, p.result.ok), (0.25, 0.875, 0.375, False))
        self.assertEqual(p.result.point, vec((-9.75, 3 + single(-9.8) * 0.375**2 / 2, 0)))

    def test_negative_or_zero_window_not_used(self):
        for clock, q in ((-1, 0.2), (0, 0)):
            with self.assertRaises(ValueError):
                predict.forecast(solution(), clock, q, True)

    def test_mirror_only_x(self):
        i = solution(v=(1, 2, 3))
        a, b = [predict.forecast(i, 0, 0.25, m).result.point for m in (0, 1)]
        self.assertEqual(b, (-a[0], a[1], a[2]))
        self.assertEqual(b[2], 0.75)

    def test_first_tip_time_even_for_other_numbers(self):
        q = clip(('TipIn', 3))
        r = clip(('TipIn', 7))
        book = {(16, 1, 'M'): (q, r), (16, 7, 'M'): (r,)}
        self.assertEqual(predict.query(book, 'M'), single(0.2))

    def test_positive_result_retains_prediction(self):
        t = predict.attempt(A, B, NEGATIVE, solution(), 0.2)
        self.assertEqual((t.ret, t.wrote16, t.direction, t.flag, t.codes), (1, True, 1, 1, ()))
        self.assertEqual(t.saved, t.probe.result.point)
        self.assertNotEqual(t.saved, CURRENT)

    def test_returns_one_even_when_too_far(self):
        t = predict.attempt(Actor(ZERO), B, NEGATIVE, solution(), 0.2)
        self.assertEqual((t.ret, t.flag, t.saved, t.codes), (1, 0, None, (5,)))

    def test_four_alternatives_still_probe(self):
        for i, b in (
            (solution(air=True), B),
            (solution(), B._replace(f1339=1)),
            (solution(), B._replace(backup=1)),
            (solution(), B._replace(f1346=1)),
        ):
            t = predict.attempt(A, b, NEGATIVE, i, 0.2)
            self.assertEqual((t.source, t.point), ('當下', CURRENT))
            self.assertIsNotNone(t.probe)

    def test_1348_alone_not_an_alternate(self):
        t = predict.attempt(A, B._replace(f1348=1), NEGATIVE, solution(), 0.2)
        self.assertEqual(t.source, '外推')

    def test_extra_height_only_air_or_1339(self):
        b = Read((-9.75, 3.625, 0), 0, f1346=1)
        self.assertEqual(predict.attempt(A, b, NEGATIVE, solution(), 0.2).flag, 0)
        self.assertEqual(predict.attempt(A, b, NEGATIVE, solution(air=True), 0.2).flag, 1)
        self.assertEqual(predict.attempt(A, b._replace(f1339=1), NEGATIVE, solution(), 0.2).flag, 1)

    def test_mode_exit_after_write(self):
        t = predict.attempt(A._replace(kind=0), B, NEGATIVE, solution(), 0.2, mode=0x40002)
        self.assertEqual((t.wrote16, t.ret, t.flag, t.site), (True, 1, 0, 0x50E916))

    def test_in_curve_does_not_measure(self):
        p = predict.Prediction(0.1, 0.1, Sample('段內', True, TARGET))
        t = predict.judge(A, B, NEGATIVE, p, L, False)
        self.assertEqual((t.source, t.flag, t.tests), ('段內', 0, None))

    def test_first_blocked_exits_early(self):
        ps = (reach.Opponent(7, 1, 30, TARGET),)
        t = predict.attempt(A, B, NEGATIVE, solution(), 0.2, others=ps)
        self.assertEqual((t.path, t.ret, t.flag, t.codes), ('卡位', 0, 0, (7,)))
        self.assertIsNone(t.tests)

    def test_tipped_singleton_can_use_null_solution(self):
        b = Read((-9.5, 3.5, 0), 0, f1338=1, f1347=1)
        t = predict.attempt(A, b, NEGATIVE, None, 0.2)
        self.assertEqual((t.path, t.probe, t.flag, t.saved), ('撥出', None, 1, b.point))
        self.assertEqual(predict.attempt(A, b._replace(f1338=2), NEGATIVE, solution(), 0.2).source, '外推')

    def test_tipped_lower_is_exclusive(self):
        self.assertFalse(predict.tipped(NEGATIVE, CENTER, (-9.5, 3.4, 0), L)[-1])
        self.assertTrue(predict.tipped(NEGATIVE, CENTER, (-9.5, neighbor(3.4, 1), 0), L)[-1])

    def test_tipped_side_and_width(self):
        self.assertFalse(predict.tipped(NEGATIVE, (-11, 0, 0), (-11, 3.6, 0), L)[-1])
        self.assertFalse(predict.tipped(NEGATIVE, CENTER, (-10.25, 3.6, 0), L)[-1])


class Form(TestCase):
    def test_all_five_arms(self):
        self.assertEqual([style.style(i) for i in range(5)], [5, 1, 3, 5, 7])
        self.assertEqual([style.style(i, 1, 32767) for i in range(5)], [5, 9, 10, 11, 12])

    def test_even_skill_roll_and_odd_no_skill(self):
        for i in range(5):
            self.assertEqual(style.style(i, 1, 2), style.style(i, 0, 1))

    def test_invalid_direction_or_draw(self):
        for d, r in ((5, 0), (0, -1), (1, 32768)):
            with self.assertRaises(ValueError):
                style.style(d, 0, r)

    def test_direction_one_only_on_send(self):
        b = B._replace(backup=1)
        self.assertTrue(style.retest(b, 1))
        self.assertFalse(style.retest(b, 4))
        self.assertTrue(style.retest(b, 4, reply=True))
        self.assertFalse(style.retest(b, 1, enabled=2))

    def test_up_overrides_tipped_on_send_only(self):
        b = B._replace(f1348=1, f1338=1)
        self.assertTrue(style.retest(b, 1))
        self.assertFalse(style.retest(b, 1, reply=True))

    def test_can_recover_zero(self):
        b = B._replace(f1346=1)
        p = style.propose(A, b, NEGATIVE, 1, 0, prior=ZERO)
        self.assertEqual((p.value, p.target), (1, CURRENT))

    def test_reject_preserves_previous_target(self):
        b = Read((-9.5, 2, 0), 0, f1346=1)
        p = style.propose(A, b, NEGATIVE, 1, 1, first=TARGET, prior=ZERO)
        self.assertEqual((p.value, p.target), (0, TARGET))

    def test_no_initial_store_and_no_retest(self):
        self.assertIsNone(style.propose(A, B, NEGATIVE, 1, 0).target)
        self.assertEqual(style.propose(A, B, NEGATIVE, 1, 0, prior=ZERO).target, ZERO)

    def test_non_up_comparison_no_upper_y(self):
        t = style.Again(1, 1.8, 44, 45)
        self.assertTrue(t.passes(20))
        self.assertFalse(t.passes(2))
        self.assertFalse(t._replace(angle=45).passes(3))
        self.assertFalse(t._replace(gap=1.8).passes(3))

    def test_up_excludes_opposite_ray(self):
        p = style.repeat(Actor((1, 0, 0)), Read((-0.25, 3, 0), 0, f1348=1), ZERO, None)
        self.assertEqual((p.angle, p.upper, p.passes(3)), (180, 180, False))

    def test_guard_distances_are_two_different_points(self):
        a = A._replace(role=3)
        b = B._replace(f1348=1)
        p = style.repeat(a, b, NEGATIVE, (-8, 0, 0))
        self.assertTrue(p.passes(3))
        self.assertFalse(p.passes(L.height))
        self.assertFalse(style.repeat(a, b, NEGATIVE, a.point).passes(3))

    def test_only_up_guard_requires_owner(self):
        with self.assertRaises(ValueError):
            style.repeat(A._replace(role=3), B._replace(f1348=1), NEGATIVE, None)


class Markers(TestCase):
    def test_board_labels(self):
        self.assertEqual(len(set(origins.BOARD_NAMES)), 10)
        self.assertIn(b'N_REBOUND_RIGHT_HIGH_2', origins.BOARD_NAMES)
        self.assertFalse(set(origins.BOARD_NAMES) & set(origins.STEAL_NAMES))

    def test_raw_bytes_and_indices(self):
        q = clip(('SnJump', 1), ('TipIn', 3))
        rows = []
        clips.markers(q, lambda *row: rows.append(row))
        e = rows[1]
        self.assertEqual(e[:6], ('board-events', q.key, 1, q.offset + 411 + 69, 'TipIn', pack('<f', 0.1).hex()))
        self.assertEqual(sum(r[0] == 'board-notices' for r in rows), 4)

    def test_no_tip_name_is_not_time_zero(self):
        zero = clip(('TipIn', 0))
        miss = clip(('BallIn', 0))
        self.assertEqual(clips.seconds(zero, 'TipIn'), '0')
        self.assertEqual(clips.seconds(miss, 'TipIn'), '')
        self.assertEqual(query_time(miss.event_time('TipIn')), single(0.1))

    def test_zero_marker_only_crossed_from_negative_progress(self):
        q = clip(('SnTouch', 0), ('BallIn', 1), ('ShootOut', 2), frames=27)
        fresh = sweep(q, False, DT)[1]
        blend = sweep(q, True, DT)[1]
        self.assertEqual(fresh[0].notices, ('BallIn', 'ShootOut'))
        self.assertEqual(blend[0].notices, ('SnTouch',))
        self.assertEqual(blend[1].notices, fresh[0].notices)

    def test_checked_sample_matches_first_real_marker(self):
        q = clip(('SnJump', 1), ('TipIn', 3.5))
        t = layout(q)
        p = origins.checked_sample(q, t, 'TipIn')
        self.assertEqual((p.key, p.event_offset), (4, q.offset + 480))

    def test_missing_marker_requires_no_sample(self):
        q = clip(('TipIn', 2))
        t = layout(q)
        self.assertIsNone(origins.checked_sample(q, t._replace(sample=None), 'ShootOut'))
        with self.assertRaises(ValueError):
            origins.checked_sample(q, t._replace(sample=None), 'TipIn')

    def test_duplicate_marker_rejected(self):
        q = clip(('TipIn', 2), ('TipIn', 5))
        with self.assertRaises(ValueError):
            origins.checked_sample(q, layout(q), 'TipIn')

    def test_bone_and_event_constraints(self):
        q = clip(('TipIn', 5))
        t = layout(q)
        for m in (
            t._replace(tracks=66),
            t._replace(spans={}),
            t._replace(sample=t.sample._replace(ball=None)),
            t._replace(sample=t.sample._replace(key=4)),
            t._replace(sample=t.sample._replace(event_offset=500)),
        ):
            with self.assertRaises(ValueError):
                origins.checked_sample(q, m, 'TipIn')

    def test_lookup_ignores_extra_track_count(self):
        bones = [(b'ORIGIN', 0), (b'BALL', 1)]
        detail = (0, origins.BOARD_NAMES[0], bytes(8) + pack('<i', 2), ((pack('<f', 0.25), b'TipIn'),))
        self.assertEqual(
            list(
                origins.lookup('a', bones, [detail], [pack('<4i', 3, 0, 0, 0)], b'TipIn', origins.BOARD_NAMES)
            ),
            [],
        )

    def test_lookup_reads_32_byte_keys_not_event_time(self):
        bones = [(b'ORIGIN', 0), (b'BALL', 1)]
        header = bytes(8) + pack('<i', 2) + bytes(330)
        detail = (20, origins.BOARD_NAMES[1], header, ((pack('<f', 0.25), b'TipIn'),))
        track = pack('<i', 2) + bytes(32) + pack('<4f', 0.5, 1, 2, 3) + bytes(16)
        block = pack('<i', 2) + track * 2
        [(pair, t)] = origins.lookup('a', bones, [detail], [block], b'TipIn', origins.BOARD_NAMES)
        self.assertEqual(pair, ('a', 0))
        self.assertEqual(t.sample.key, 1)
        self.assertEqual(t.sample.origin.xyz, (1, 2, 3))
        self.assertEqual(t.sample.ball.offset - t.sample.origin.offset, len(track))


class ReboundHost(TestCase):
    def test_previous_node_not_cleared_by_shooter(self):
        h = host.initial([])
        self.assertEqual((h.h116, h.h140, h.key, h.nodes), (1, 0, 7, ((2, 0), (7, 1))))

    def test_first_eight_block(self):
        for n in range(9):
            h = host.initial([DT] * n)
            self.assertEqual((h.h112, host.accept(h, 2, 1).cause), (n * DT, 'H116'))
        self.assertEqual(host.initial([DT] * 9), host.Host())

    def test_clock_not_running_without_flag(self):
        h = host.Host(h112=0.75)
        self.assertEqual(host.tick(h, 1), h)

    def test_any_one_of_six(self):
        for k in host.BLOCKS:
            h = host.Host(**{f'h{k}': 2})
            r = host.accept(h, 7, 1)
            self.assertEqual((r.value, r.cause, r.after.node(7)), (0, f'H{k}', 0))

    def test_first_raised_condition(self):
        h = host.Host(h140=1, h136=1, h232=1, h108=1)
        self.assertEqual(host.accept(h, 2, 1).cause, 'H140')

    def test_zero_does_not_reserve(self):
        r = host.accept(host.Host(), 7, 0)
        self.assertEqual((r.after.h140, r.after.key, r.after.node(7)), (0, 7, 0))
        self.assertEqual(host.accept(r.after, 2, 1).value, 1)

    def test_nonbinary_not_truth_clamped(self):
        r = host.accept(host.Host(), 2, 2)
        self.assertEqual((r.value, r.after.flag, r.after.node(2)), (2, 1, 1))
        with self.assertRaises(ValueError):
            host.accept(host.Host(), 2, 256)

    def test_missing_node_does_not_create_one(self):
        a = host.accept(host.Host(nodes=()), 2, 1)
        self.assertEqual((a.value, a.after.key, a.after.h140, a.after.nodes), (1, 2, 1, ()))

    def test_exchange_only_order(self):
        for order in ((2, 7), (7, 2)):
            pairs = list(host.race(host.Host(), {2: 1, 7: 1}, order))
            self.assertEqual([r.value for _, _, r in pairs], [1, 0])
            h = pairs[-1][-1].after
            self.assertEqual((h.key, h.node(order[0]), h.node(order[1])), (order[0], 1, 0))

    def test_repeating_one_key_clears_its_node_not_latch(self):
        h = host.accept(host.Host(), 2, 1).after
        r = host.accept(h, 2, 1)
        self.assertEqual((r.value, r.after.h140, r.after.node(2), r.after.key), (0, 1, 0, 2))

    def test_188_is_not_an_award(self):
        h = list(host.race(host.Host(), {2: 0, 7: 0}, (7, 2)))[-1][-1].after
        self.assertEqual((h.key, h.node(2), h.node(7)), (7, 0, 0))

    def test_clock_requires_old_and_new_team(self):
        for h in (host.Host(h100=1), host.Host(h148=1)):
            self.assertIsNone(host.accept(h, 7, 1).clock)
            self.assertIsNone(host.accept(h, 2, 1, teams={7: 1}).clock)
            self.assertIsNone(host.accept(h, 2, 1, teams={7: 1, 2: 1}).clock)
            self.assertEqual(host.accept(h, 2, 1).clock, 24)
            self.assertEqual(host.accept(h, 2, 1, k=1).clock, 20)

    def test_clock_and_score_flags_not_interchangeable(self):
        h = host.Host(h148=2, h100=2, h184=1)
        r = host.accept(h, 2, 1)
        self.assertEqual((r.clock, r.after.h184, r.after.h148, r.after.h100), (None, 0, 0, 2))


class Receive(TestCase):
    def test_first_point_is_grounded_second_retains_height(self):
        self.assertEqual(relay.vectors((-2, 5, 1), CURRENT, False), ((-2, 0, 1), CURRENT))

    def test_short_conversion_of_three_coordinates(self):
        p = (-9.574748, 1.8137469, 0.77034765)
        x, y = relay.vectors(p, p, True)
        self.assertEqual(y, (-9.57421875, 1.8134765625, 0.770263671875))
        self.assertEqual(x, (y[0], 0, y[2]))

    def test_unknown_target_is_not_zero_vector(self):
        self.assertEqual(relay.vectors(TARGET, None, True), ((-9.75, 0, 0), None))

    def test_player_team_drives_side(self):
        self.assertEqual(relay.shift(2, 1), (0xA25D38, True, GOAL))
        self.assertEqual(relay.shift(7, 1, before=GOAL), (0xA25D38, True, NEGATIVE))

    def test_only_nonzero_1011_calls(self):
        self.assertEqual(relay.shift(2, 0), (None, False, NEGATIVE))
        self.assertEqual(relay.shift(2, 2)[2], GOAL)
        self.assertEqual(relay.shift(2, 1, op=1016), (None, False, NEGATIVE))

    def test_block_at_840_does_not_suppress_call(self):
        self.assertEqual(relay.shift(2, 1, held=True), (0xA25D38, False, NEGATIVE))

    def test_skip_18_but_clear_first(self):
        t = playback.receive((18, 9), 7, 1, CENTER, TARGET, B._replace(f1346=1))
        self.assertEqual(t, playback.Change(True))

    def test_zero_starts_motion_without_target(self):
        t = playback.receive(IDLE, 7, 0, CENTER, TARGET, B)
        self.assertEqual((t.new, t.old, t.value, t.point), ((16, 7), IDLE, 0, CENTER))
        self.assertEqual((t.reset, t.target), (False, None))

    def test_nonzero_from_16_19(self):
        t = playback.receive((16, 19), 7, 1, CENTER, TARGET, B)
        self.assertEqual((t.old, t.new, t.reset, t.target), ((16, 19), (16, 7), True, TARGET))

    def test_up_flag_and_ui_are_not_synonyms(self):
        b = B._replace(f1348=1)
        p = playback.receive(IDLE, 1, 1, CENTER, TARGET, b)
        q = playback.receive(IDLE, 1, 1, CENTER, TARGET, b, active=True, other=True)
        self.assertEqual((p.set1349, p.ask9, q.ask9), (True, False, True))

    def test_ask41_strict_and_local(self):
        def ask(b, local=True):
            return playback.receive(IDLE, 1, 0, CENTER, None, b, active=True, local=local, flag1340=1).ask41

        self.assertTrue(ask(B))
        self.assertFalse(ask(B, False))
        self.assertFalse(ask(B._replace(point=(-7.25, 3, 0))))
        self.assertFalse(ask(B._replace(f1348=1)))


class Stretch(TestCase):
    def setUp(self):
        self.s = layout(clip(('TipIn', 3))).sample

    def test_axis_sets(self):
        self.assertEqual({n for n, a in shapes.XZ.items() if a == 'Z'}, {1, 3, 13, 14})
        self.assertEqual({n for n, a in shapes.XZ.items() if a == 'X'}, {5, 7, 9, 10, 11, 12})

    def test_x_uses_sum_of_absolute_values(self):
        v = shapes.shape(7, 1, ZERO, (3, 10, 4), self.s)
        self.assertEqual((v.width, v.height, v.gap), (3, 5, 5))
        self.assertEqual(v.scale, (single(5 / 3), 2, 1))

    def test_z_clears_copy_only(self):
        p = (3, -10, 4)
        v = shapes.shape(1, 1, ZERO, p, self.s)
        self.assertEqual(v.scale, (1, 2, single(5 / 7)))
        self.assertEqual((p, v.point), ((3, -10, 4), (3, 0, 4)))

    def test_skip_resets_to_unit(self):
        for n, v in ((1, 0), (2, 1)):
            self.assertEqual(shapes.shape(n, v, ZERO, None, None), shapes.Shape())

    def test_missing_target_is_not_an_origin(self):
        with self.assertRaises(ValueError):
            shapes.shape(7, 1, ZERO, None, self.s)

    def test_zero_denominator_not_filled_in(self):
        small = layout(clip(('TipIn', 3)), a=ZERO, b=ZERO)
        with self.assertRaises(ValueError):
            shapes.shape(7, 1, ZERO, TARGET, small.sample)


class Notifications(TestCase):
    def test_tip_in_current_group(self):
        actions = [touch.event(g, 'TipIn', 1) for g in (16, 17, 18)]
        self.assertEqual([a.award for a in actions], [0x52FDD1, 0x52FB52, None])
        self.assertEqual([a.direct for a in actions], [False, True, False])

    def test_wrong_type_and_wrong_name(self):
        self.assertIsNone(touch.event(16, 'TipIn', 1, kind=False).award)
        self.assertIsNone(touch.event(16, 'ReboundIn', 1).award)
        self.assertIsNone(touch.event(16, 'BallIn', 1).award)

    def test_tip_out_is_a_request_not_a_grant(self):
        for v in (0, 1):
            t = touch.event(17, 'TipOut', v)
            self.assertEqual((t.site, t.award, t.queue), (0x52FAC6, None, 2 if v else None))

    def test_ball_in_up_switch(self):
        self.assertEqual(touch.event(18, 'BallIn', 1).award, 0x530078)
        self.assertIsNone(touch.event(18, 'BallIn', 1, up=True).award)
        self.assertIsNone(touch.event(18, 'BallIn', 0).award)

    def test_shoot_without_preceding_grant_not_inferred(self):
        self.assertFalse(touch.event(18, 'ShootOut', 0).shot)
        self.assertTrue(touch.event(18, 'ShootOut', 2).shot)

    def test_end_uses_live_group(self):
        self.assertEqual(
            [touch.event(g, 'AnimEnd', 0).site for g in (16, 17, 18)], [0x52F5D4, 0x52F629, 0x52F647]
        )

    def test_16_clears_protection_before_assignment(self):
        a = touch.event(16, 'TipIn', 1)
        self.assertEqual(a.clears, (1338, 1339, 1341, 1345, 1346, 1347))
        s = dict(touch.stages(touch.MISSED, 7, a, protected=True))
        self.assertEqual(s['逐員內'].roles, (3, 3, 3, 2, 1, 2))
        self.assertEqual(s['逐員內'].ball, (7, 2, 2, 3, (1,)))
        self.assertEqual(s['球後'].ball, (7, 2, 1, 2, ()))

    def test_same_key_still_updates_previous(self):
        s = dict(touch.stages(touch.MISSED, 2, touch.event(16, 'TipIn', 1)))
        self.assertEqual(s['逐員內'].ball[:2], (2, 2))
        self.assertEqual(s['逐員內'].roles, (2, 1, 2, 3, 3, 3))

    def test_17_direct_state_before_queue(self):
        s = dict(touch.stages(touch.MISSED, 7, touch.event(17, 'TipIn', 1)))
        self.assertEqual(s['呼前'].ball, (2, 7, 1, 3, ()))
        self.assertEqual(s['球後'].ball, (7, 2, 1, 1, ()))

    def test_phase_nine_skips_keys_only(self):
        s = dict(touch.stages(touch.MISSED, 7, touch.event(16, 'TipIn', 1), phase=9))
        self.assertEqual(s['球後'].ball, (2, 7, 1, 2, ()))
        self.assertEqual(s['球後'].roles[4], 1)

    def test_no_award_for_zero(self):
        s = dict(touch.stages(touch.MISSED, 7, touch.event(16, 'TipIn', 0)))
        self.assertEqual(set(s.values()), {touch.MISSED})

    def test_stages_not_a_shot_trace(self):
        with self.assertRaises(ValueError):
            list(touch.stages(touch.MISSED, 2, touch.event(18, 'ShootOut', 1)))

    def test_prompts_not_role_changes(self):
        self.assertEqual(touch.extra(0, 0, 3, 1, False, 0, 1)[:2], (0x52FDB9, 16))
        self.assertEqual(touch.extra(1, 1, 3, 1, False, 0, 1)[:2], (0x52FC2B, 16))
        self.assertEqual(touch.extra(1, 0, 2, 1, False, 0, 1), (None, None, None))

    def test_extra_local_and_air(self):
        self.assertEqual(touch.extra(1, 0, 3, 1, False, 0, 1), (0x52FD9F, 21, 0x52FD4B))
        self.assertEqual(touch.extra(1, 0, 3, 1, False, 128, 1)[2], 0x52FD95)
        for local, air, f, kind in ((0, 0, 0, 1), (1, 1, 0, 1), (1, 0, 4, 0), (1, 0, 16, 1)):
            self.assertIsNone(touch.extra(1, 0, 3, local, air, f, kind)[2])

    def test_transition_shifts_real_tip(self):
        q = clip(('TipIn', 3), frames=33)
        self.assertEqual(touch.timing(q, False), (1, 9))
        self.assertEqual(touch.timing(q, True), (2, 10))

    def test_missing_tip_not_synthetic(self):
        with self.assertRaises(ValueError):
            touch.timing(clip(('BallIn', 3)))

    def test_stationary_v99(self):
        self.assertEqual(touch.finish(0), (1, 19, 1))
        self.assertEqual(touch.finish(2), (1, 1, 1))


class Drawing(TestCase):
    def test_initial_link_timing_not_query_seconds(self):
        a = clip(('TipIn', 3))
        self.assertEqual(render.initial(16, 1, a), 1)
        self.assertEqual(render.initial(18, 1, a), single(0.1))
        self.assertIsNone(render.initial(16, 0, a))
        self.assertEqual(render.initial(18, 1, clip(('BallIn', 3))), 0)

    def test_drawing_accepts_both_names(self):
        for name in ('TipIn', 'ReboundIn'):
            a = render.notice(16, 1, name, 1)
            self.assertTrue(a.link and a.reset)
            self.assertFalse(a.clear1916)

    def test_now_zero_means_no_relink(self):
        a = render.notice(16, 1, 'TipIn', 0)
        self.assertTrue(a.site)
        self.assertFalse(a.link or a.reset)

    def test_ball_in_not_tip_in(self):
        self.assertTrue(render.notice(18, 9, 'BallIn', 1).clear1916)
        self.assertFalse(render.notice(18, 9, 'TipIn', 1).clear1916)
        for n in (6, 7):
            self.assertTrue(render.notice(17, n, 'TipIn', 1).clear2126)
            self.assertFalse(render.notice(17, n, 'BallIn', 1).clear2126)
        self.assertFalse(render.notice(16, 7, 'TipIn', 1).clear2126)

    def test_shoot_out_gated_only_for_18(self):
        self.assertTrue(render.notice(11, 3, 'ShootOut', 0).shot)
        self.assertFalse(render.notice(18, 9, 'ShootOut', 0).shot)
        self.assertTrue(render.notice(18, 9, 'ShootOut', 1).shot)

    def test_wrong_type_or_blocked(self):
        for opts in ({'blocked': True}, {'kind': False}):
            self.assertEqual(render.notice(16, 1, 'TipIn', 1, **opts), render.Event())

    def test_loose_ball_wins_both_orders(self):
        for first in (True, False):
            q = next(render.series(2, 2, 0, first))
            self.assertEqual((q.label, q.site), ('B+1212', 0x915535))

    def test_v_first_makes_second_ball_source_available(self):
        d = list(render.series(2, 2, 0, False))
        v = list(render.series(2, 2, 0, True))
        self.assertIsNone(d[1].site)
        self.assertEqual((d[2].tip, d[2].label), (1, 'D 的 BALL'))
        self.assertEqual((v[1].tip, v[1].label), (0, 'D 的 BALL'))

    def test_lag_is_in_addition_to_old_push(self):
        p = list(render.series(2, 2, 2))
        self.assertEqual([a.step for a in p if a.delivered], [3])
        self.assertEqual([a.step for a in p if a.tip], [5])
        with self.assertRaises(ValueError):
            list(render.series(1, 1, -1))

    def test_zero_never_changes_state(self):
        self.assertEqual({(p.state, p.label) for p in render.series(2, 2, 1, value=0)}, {(2, 'B+1212')})


class SecondD(TestCase):
    def test_input_and_action_thresholds_differ(self):
        self.assertEqual(inputs.down(0.2, True)[0], 21)
        self.assertFalse(second.allowed(0.2, 1))
        self.assertTrue(second.allowed(neighbor(0.2, -1), 1))

    def test_distance_strict(self):
        cap = second.radius(50)
        self.assertEqual(cap, neighbor(3.35, 1))
        self.assertTrue(second.allowed(0, single(3.35)))
        self.assertFalse(second.allowed(0, cap))
        self.assertTrue(second.allowed(DT, neighbor(cap, -1)))

    def test_action_gate(self):
        for opts in (
            {'role': 3},
            {'phase': 4},
            {'ball': 3},
            {'ball': 1},
            {'group': 19},
            {'group': 18},
            {'disabled': 1},
        ):
            self.assertFalse(second.allowed(DT, 1, **opts))
        self.assertTrue(second.allowed(DT, 1, phase=2))

    def test_1347_guard_means_zero_not_equals_one(self):
        self.assertFalse(second.allowed(DT, 1, loose=True))
        self.assertTrue(second.allowed(DT, 1, loose=True, tipped=2))

    def test_limit_two_without_one(self):
        self.assertEqual(second.limit(two=1), single(29.2))
        self.assertEqual(second.limit(one=1), single(39.2))
        self.assertEqual(second.limit(one=1, two=1), single(49.2))

    def test_up_uses_jump_and_not_731(self):
        self.assertEqual(second.limit(up=True), single(35.03))
        self.assertEqual(second.limit(up=True, rebound=0, one=True), second.limit(up=True))
        self.assertNotEqual(second.limit(up=True, jump=0), second.limit(up=True))
        self.assertEqual(second.limit(jump=0), second.limit())

    def test_1228_is_clamped(self):
        body, j = height(209)
        self.assertEqual((body, j), (205, 200))
        self.assertNotEqual(second.limit(h=body), second.limit(h=j))

    def test_cut_on_both_parities(self):
        for odd, before, after in ((0, 9567, 9568), (1, 23200, 23199)):
            self.assertTrue(compare_dunk(second.limit(), odd, draw(before))[1])
            self.assertFalse(compare_dunk(second.limit(), odd, draw(after))[1])

    def test_no_rebound_no_s10_stays_18(self):
        for s11 in (0, 1):
            action = second.decide(0, True, 0, s11)
            self.assertEqual(action, second.Second(18, 0))

    def test_no_rebound_still_attempts_zero(self):
        self.assertEqual(second.decide(0, False, 1, 1), (18, 0, 0x511E5D, 0, 0))

    def test_tipped_exact_one_veto(self):
        for up in (0, 1):
            self.assertEqual(second.decide(1, True, 1, 1, up=up, tipped=1), second.Second(16, 1))
            self.assertEqual(second.decide(1, True, 1, 1, up=up, tipped=2).group, 18)

    def test_fails_without_the_required_skill(self):
        self.assertEqual(second.decide(1, True, 0, 0), second.Second(16, 1))
        self.assertEqual(second.decide(1, False, 0, 1), second.Second(16, 1))

    def test_ordinary_tap_has_two_callers(self):
        self.assertEqual(second.decide(1, True, 1, 0), (18, 1, 0x511DBE, 0, 1))
        self.assertEqual(second.decide(1, False, 1, 1), (18, 1, 0x511E17, 0, 1))

    def test_dunk_preempts_tap(self):
        for s10 in (0, 1):
            self.assertEqual(second.decide(1, True, s10, 1), (18, 1, 0x511D74, 1, 1))

    def test_up_needs_neither_skill(self):
        self.assertEqual(second.decide(1, True, 0, 0, up=True), (18, 1, 0x511CAC, 1, 1))
        self.assertEqual(second.decide(1, False, 0, 0, up=True), (18, 1, 0x511CBE, 0, 1))


class Finish(TestCase):
    def test_air_branch_overrides_distance(self):
        for dunk in (0, 1):
            for d in range(1, 5):
                expected = 18 + dunk * 2 + int(d != 1)
                for opts in ({'air': True}, {'tossed': True}):
                    self.assertEqual(finish.choose(dunk, d, enabled=True, distance=3, **opts).no, expected)

    def test_up_not_air_by_itself(self):
        self.assertEqual(finish.choose(1, 2, up=True, value=0, enabled=True).no, 13)
        self.assertEqual(finish.choose(0, 1, air=True).no, 9)

    def test_305_is_open_only_when_enabled_exactly_one(self):
        for flag in (0, 1, 2):
            self.assertEqual(finish.choose(0, 1, height=3.05, higher=flag).no, 9)
            out = finish.choose(0, 1, height=neighbor(3.05, 1), higher=flag)
            self.assertEqual(out.no, 16 if flag == 1 else 9)

    def test_two_is_near_for_tap_and_far_for_dunk(self):
        n = lambda d, x: finish.choose(d, 1, enabled=True, height=4, higher=1, distance=x).no
        self.assertEqual([n(0, neighbor(2, i)) for i in (-1, 0, 1)], [16, 16, 17])
        self.assertEqual([n(1, neighbor(2, i)) for i in (-1, 0, 1)], [13, 14, 14])

    def test_1428_suppresses_override(self):
        self.assertEqual(finish.choose(1, 1, distance=3, enabled=True, c1428=1).no, 13)

    def test_no_extra_roll_if_flags_not_both_present(self):
        for s11, f31 in ((0, 1), (1, 0), (0, 0)):
            q = finish.choose(1, 1, s11=s11, p767=f31, room=True, raw=1)
            self.assertEqual(q, (13, 13, 13, None))

    def test_empty_rotation_rolls_but_mod_one(self):
        self.assertEqual(finish.choose(1, 1, s11=True, p767=True, raw=1), (13, 13, 13, 0))

    def test_can_discard_selected_15_twice(self):
        q = finish.choose(
            1, 1, s11=True, p767=True, room=True, raw=1, enabled=True, distance=2, up=True, extra=11
        )
        self.assertEqual(q, (15, 14, 27, 1))

    def test_final_moduli(self):
        for d, m, low in ((1, 6, 22), (0, 4, 28)):
            self.assertEqual(
                [finish.choose(d, 1, up=True, extra=i).no for i in range(m + 1)], [*range(low, low + m), low]
            )

    def test_all_twenty_numbers_and_four_stat_sites(self):
        self.assertEqual(len(set(finish.NUMBERS)), 20)
        cases = (
            (9, 72, 65, 'ORIGIN'),
            (13, 72, 82.5, 'L356'),
            (24, 92, 80, 'L356'),
            (28, 92, single(72.6), 'ORIGIN'),
        )
        for n, stat, x, src in cases:
            self.assertEqual(finish.attempt(n)[1:], (stat, x, src))

    def test_bonus_does_not_choose_a_different_stat(self):
        self.assertEqual(finish.attempt(22, rebound=0, dunk=50, boost=5).score, 85)
        self.assertEqual(finish.attempt(9, dunk=0, rebound=50, boost=-5).score, 60)

    def test_not_every_18_is_an_output(self):
        with self.assertRaises(ValueError):
            finish.attempt(10)
        with self.assertRaises(ValueError):
            finish.choose(0, 0)


class ShotOrigin(TestCase):
    def setUp(self):
        self.q = clip(('BallIn', 2), ('ShootOut', 7))
        self.s = layout(self.q, 'ShootOut').sample
        self.grid = Grid((2.3, 3.5, 4.8, 6, 7.5), (34, 70, 106, 142))

    def test_offset_after_earlier_marker(self):
        fields = origin.keyframe(self.q, {('fixture', 1): self.s}, {})
        self.assertEqual(fields[:5], (self.q.offset + 480, 7, 7, 61, 61))
        self.assertIs(fields[-1], self.s)

    def test_only_exact_reviewed_gap_is_permitted(self):
        path = 'sap8/c_common_3.sap'
        q = replace(self.q, source=path, index=52)
        k = path, 52
        self.assertEqual(origin.keyframe(q, {}, {k: (61, 66)})[3:], (61, 66, None))
        with self.assertRaises(ValueError):
            origin.keyframe(q, {}, {k: (61, 65)})
        with self.assertRaises(ValueError):
            origin.keyframe(q, {k: self.s}, {k: (61, 66)})

    def test_shifted_track_rejected(self):
        s = self.s._replace(ball=self.s.ball._replace(track=59))
        with self.assertRaises(ValueError):
            origin.keyframe(self.q, {('fixture', 1): s}, {})

    def test_dunk_does_not_need_out_point_for_sector(self):
        for g in (GOAL, NEGATIVE):
            p, cell = origin.aim(self.grid, 24, g, None)
            self.assertEqual((p, cell.index, cell.radius), (g, 0, 0))

    def test_equality_includes_the_y_coordinate(self):
        _, cell = origin.aim(self.grid, 9, GOAL, (10.5, 0, 0))
        self.assertNotEqual(cell.index, 0)

    def test_28_needs_origin_and_scales(self):
        with self.assertRaises(ValueError):
            origin.aim(self.grid, 28, NEGATIVE, None)
        w, v = origin.stretch(28, 3.5, 200, self.s)
        self.assertEqual((w, v), (7, (1, single(0.9), 0.5)))
        self.assertEqual(origin.aim(self.grid, 28, NEGATIVE, TARGET)[0], TARGET)

    def test_skip_and_unknown_are_distinct(self):
        self.assertEqual(origin.stretch(9, 2, 180, None), (None, UNIT))
        self.assertEqual(origin.stretch(24, 2, 180, None), (None, None))

    def test_mode_two_includes_air_and_nonair(self):
        a, b = solution(), solution(index=1, air=True)
        book = {3: [a, b, solution('success')]}
        self.assertEqual([origin.pick(book, 3, 0, x) for x in range(3)], [a, b, a])
        self.assertTrue(origin.pick(book, 3, -1, 1).air)
        self.assertEqual(origin.pick(book, 3, 1, 1).tag, 'success')

    def test_empty_pool_is_not_index_zero(self):
        with self.assertRaises(ValueError):
            origin.pick({3: [solution()]}, 3, 1, 0)


class FollowHost(TestCase):
    def setUp(self):
        self.h = host.accept(host.Host(), 2, 1).after

    def test_old_7_mark_can_be_used_with_188_2(self):
        r = follow.process(self.h, 7, 1, 0.25, 0.5)
        self.assertEqual((r.reply, r.write, r.after.key, r.after.nodes), (1, 0.75, 2, ((2, 1), (7, 0))))

    def test_1011_and_1016_do_not_check_same_fields(self):
        h = self.h._replace(h116=1, h232=1)
        self.assertEqual(host.accept(h, 2, 1).value, 0)
        self.assertEqual(follow.process(h, 2, 1, 0, 0).reply, 1)

    def test_gate_priority(self):
        h = host.Host(h136=1, h132=1, h108=1)
        self.assertEqual(follow.process(h, 2, 1, 0, None).cause, 'H136')
        h = h._replace(h136=0)
        self.assertEqual(follow.process(h, 2, 1, 0, None).cause, 'H132')
        h = h._replace(h132=0)
        self.assertEqual(follow.process(h, 2, 1, 0, None).cause, '節點')
        self.assertEqual(follow.process(h, 7, 1, 0, None).cause, 'H108')

    def test_blocked_zero_no_reset(self):
        h = self.h._replace(h108=1)
        self.assertEqual(follow.process(h, 2, 0, 0.5, None, 1), ('H108', 0, h, 1, None))

    def test_accepted_zero_resets_only_128_and_flag(self):
        r = follow.process(self.h, 2, 0, 0.5, None, 1)
        self.assertEqual((r.after, r.h128, r.write), (self.h._replace(flag=2), 0, None))

    def test_positive_leaves_128_and_sets_136(self):
        r = follow.process(self.h, 2, 2, 0.5, 0.75, 1)
        self.assertEqual((r.reply, r.write, r.h128), (2, 1.25, 1))
        self.assertEqual((r.after.h136, r.after.node(2), r.after.h140, r.after.flag), (1, 0, 0, 3))

    def test_missing_node_not_modeled_as_block(self):
        with self.assertRaises(ValueError):
            follow.process(host.Host(nodes=()), 2, 1, 0, None)

    def test_only_nonzero_unblocked_requires_solution(self):
        with self.assertRaises(ValueError):
            follow.process(self.h, 2, 1, 0, None)

    def test_zero_duration_preserves_short_time(self):
        x = query_time(16 / 30)
        r = follow.real(x, True)
        self.assertEqual(r, value(word(x)))
        self.assertNotEqual(follow.real(x, False), r)
        self.assertEqual(follow.process(self.h, 2, 1, r, 0).write, r)

    def test_duplicate_response_can_prevent_follow(self):
        paths = {label: s for label, _, _, _, _, s in follow.cases()}
        self.assertEqual(paths['同鍵再來'].reply, 0)
        self.assertEqual(paths['另一人再來'].reply, 1)
        self.assertEqual(paths['先前的標'].reply, 1)


class FollowPlayback(TestCase):
    def test_distance_threshold(self):
        self.assertEqual([reply.points(neighbor(6.25, d)) for d in (-1, 0, 1)], [2, 2, 3])

    def test_zero_does_not_copy_triple(self):
        a, b = (0, 13, 0), (10000, 0, 0)
        self.assertEqual(reply.apply(a, b, 0, 8, solution(), 0, 0.2, up=True), (0, a, None, None, False))
        self.assertEqual(reply.apply(b, b, 0, 8, solution(), 0, 0.2).triple, b)

    def test_success_uses_old_pointer_then_reloads(self):
        old = solution()
        new = solution('success', end=(1, 0, 1))
        out = reply.apply((0, 13, 0), (10000, 0, 0), 1, 1, old, 0.125, 0.25, mirror=True)
        self.assertEqual(out.target[0], -9.75)
        self.assertEqual((out.wrote, out.award), (2, False))
        self.assertIs(reply.find({0: [new], 13: [old]}, out.triple), new)

    def test_no_old_pointer_skips_only_lookahead(self):
        q = reply.apply((0, 1, 2), (1, 1, 0), 1, 8, None, 0, 0.2, up=True)
        self.assertEqual((q.wrote, q.target, q.award), (3, None, True))

    def test_record_not_for_air_or_missing_solution(self):
        for air in (None, True):
            self.assertFalse(any(reply.check_stats(1, True, air, 0, 0, 0, 1)))

    def test_two_f_filters(self):
        cases = ((0, 1, 1), (4, 1, 0), (16, 0, 0), (128, 1, 1))
        for f, a, b in cases:
            self.assertEqual(reply.check_stats(1, True, False, 0, 0, f, 1), (a, b, True, False))

    def test_1347_clear_independent_of_stat(self):
        self.assertEqual(reply.check_stats(1, True, False, 1, 0, 0, 1), (False, False, False, True))
        self.assertFalse(reply.check_stats(1, True, False, 1, 0, 0, 1, False).clear)


def timing(ball=1, out=2, previous=True, frames=30):
    q = clip(('BallIn', ball), ('ShootOut', out), frames=frames)
    return sweep(q, previous, DT)[1]


class Release(TestCase):
    def test_zero_gate_before_stats(self):
        self.assertEqual(release.release(0, True, 0, 0, 1), (False, False, False))
        self.assertEqual(release.release(1, False, 0, 0, 1), (True, False, False))
        self.assertEqual(release.release(1, True, 0, 1, 0), (True, True, True))

    def test_nonzero_f_uses_flag_and_token(self):
        for f, b in ((4, False), (128, True)):
            self.assertEqual(release.release(1, False, f, 0, 1), (True, True, b))
            self.assertFalse(release.release(1, False, f, 1, 1)[1])
            self.assertFalse(release.release(1, False, f, 0, 0)[1])

    def test_real_order_required(self):
        q = clip(('ShootOut', 2), ('BallIn', 2))
        with self.assertRaises(ValueError):
            release.times(sweep(q)[1])

    def test_no_tip_in_in_last_clip_witness(self):
        q = clip(('TipIn', 1), ('ShootOut', 2))
        with self.assertRaises(ValueError):
            release.times(sweep(q)[1])

    def test_pending_one_survives_three(self):
        t = timing()
        self.assertEqual(release.times(t)[:2], (2, 2))
        f = list(release.replay(t, DT, 0.5))[1]
        self.assertEqual((f.entry, f.mid.ball.state, f.mid.ball.pending), (2, 3, (1,)))
        self.assertEqual((f.end.ball.state, f.end.ball.backup, f.launch), (1, 3, False))
        self.assertEqual((f.clock.active, f.clock.elapsed, f.ball.total, f.ball.loose), (True, DT, 0.5, 0))

    def test_direct_three_restored_if_not_same_step(self):
        t = timing(1, 4, False)
        self.assertEqual(release.times(t)[:2], (1, 2))
        a, b = list(release.replay(t, DT, 0.5))[:2]
        self.assertEqual((a.end.ball.state, a.end.roles[1]), (1, 1))
        self.assertEqual((b.end.ball.state, b.end.roles[1], b.launch), (3, 2, True))
        self.assertEqual((b.end.ball.backup, b.ball.total), (2, 0.5))

    def test_same_two_keys_change_with_blend(self):
        self.assertEqual(release.times(timing(1, 4, True))[:2], (2, 2))
        self.assertEqual(release.times(timing(1, 4, False))[:2], (1, 2))

    def test_clock_strict_even_if_main_state_one(self):
        q = list(release.replay(timing(), DT, 0.5))
        self.assertEqual((q[-2].probe, q[-2].expired, q[-2].end.ball.state), (0.5, False, 1))
        self.assertEqual((q[-1].step, q[-1].probe, q[-1].expired), (6, 0.625, True))
        self.assertEqual(q[-1].end.ball, (2, 2, 2, 1, ()))

    def test_zero_duration_different_windows(self):
        q = list(release.replay(timing(1, 10), DT, 0))
        f = q[-1]
        self.assertTrue(f.shot and f.expired)
        self.assertEqual((f.mid.ball.state, f.mid.ball.pending), (3, (2,)))
        self.assertEqual((f.end.ball.state, f.end.ball.backup), (2, 3))

    def test_up_can_trigger_second_award(self):
        q = list(release.replay(timing(1, 10), DT, 0.5, up=True))
        self.assertEqual([(f.step, f.award) for f in q if f.award], [(1, 0x5127ED), (2, 0x530078)])
        self.assertFalse(q[0].up)
        self.assertEqual(q[1].end.ball.backup, 1)

    def test_single_step_up_does_not_grant_twice(self):
        q = list(release.replay(timing(1, 10, False), DT, 0.5, up=True))
        self.assertEqual([f.award for f in q if f.award], [0x5127ED])

    def test_up_second_grant_waits_until_after_ball_pass(self):
        q = clip(('BallIn', 2), ('ShootOut', 24), frames=51)
        for dt, prev, extra_at in ((DT, False, None), (DT, True, 2), (0.05, False, 2), (0.05, True, 4)):
            with self.subTest(dt=dt, previous=prev):
                ticks = sweep(q, prev, dt)[1]
                frames = list(release.replay(ticks, dt, 0.8, up=True))
                awards = [(f.step, f.award) for f in frames if f.award]
                self.assertEqual(awards[0], (1, 0x5127ED))
                self.assertEqual(awards[1:], [(extra_at, 0x530078)] if extra_at else [])
                self.assertEqual(frames[0].mid.ball.pending, (1,))
                self.assertFalse(frames[0].up)
                self.assertEqual(frames[(extra_at or 1) - 1].end.ball.backup, 1 if extra_at else 2)

    def test_zero_fourth_only_play(self):
        t = timing()
        q = list(release.replay(t, DT, 0, fourth=0))
        self.assertEqual(len(q), len(t))
        self.assertTrue(any('ShootOut' in f.atoms for f in q))
        self.assertFalse(any(f.award or f.shot or f.expired for f in q))
        self.assertEqual(q[-1].end, touch.MISSED)

    def test_after_end_does_not_replay(self):
        t = timing(frames=8)
        q = list(release.replay(t, DT, 1))
        self.assertGreater(len(q), len(t))
        self.assertEqual([f.group for f in q[len(t) - 1 :]], [1] * (len(q) - len(t) + 1))
        self.assertTrue(all(not f.atoms for f in q[len(t) :]))

    def test_synthetic_double_request_out_of_scope(self):
        with self.assertRaisesRegex(ValueError, 'single drain'):
            list(release.replay(timing(), DT, 0))

    def test_two_skips_24_not_request(self):
        for n in (0, 1):
            usual = expiry.decide(n, 1)
            b = expiry.decide(n, 1, in18=2)
            self.assertEqual((b.clock, b.request), (None, 2))
            self.assertEqual(b, usual._replace(clock=None))
            self.assertEqual(expiry.decide(n, 1, in18=1), usual)
            self.assertEqual(expiry.decide(n, 1, in18=3), usual)


class Joint(TestCase):
    """Only the interleaving uses these snapshots. The loose samples are distinct supplied inputs."""

    def setUp(self):
        self.item = solution(end=(9.875, 3, 0.09))
        self.clips = {}
        self.tracks = {}
        self.shots = {}
        for no in (1, 3, 5, 7):
            q = clip(('TipIn', 3), index=no)
            self.clips[16, no, 'M'] = (q,)
            self.tracks[q.source, q.index] = layout(q)
        for n, out in ((9, 2), (13, 13)):
            q = clip(('BallIn', 1), ('ShootOut', out), index=n)
            self.clips[18, n, 'M'] = (q,)
            self.shots[q.source, q.index] = layout(q, 'ShootOut').sample
        self.live = {}
        b = B
        for step in range(18, 24):
            after = Read((CURRENT[0], b.point[1] - 0.25, 0), b.clock + DT)
            self.live[step] = live.Frame(step, b, b.clock, None, after, after.clock, ())
            b = after

    def contest(self, **opts):
        return example.compete(example.Case('fixture', **opts), self.live, self.item, self.clips)

    def test_first_shot_snapshot_different_ops(self):
        b = B._replace(state=3, backup=1)
        a = live.trial(2, CENTER[0], b, self.item, 0.2)
        c = live.trial(7, TARGET[0], b, self.item, 0.2)
        self.assertEqual((a.op, a.proposal.value, a.decision.wrote16), (1011, 0, False))
        self.assertEqual((c.op, c.proposal), (1008, None))

    def test_distant_position_only_changes_result(self):
        a = self.contest(pose='沿用')
        self.assertIsNone(a.winner)
        for p in a.players.values():
            self.assertTrue(p.press.decision.wrote16)
            self.assertIn('遠', live.explain(p.press))
            self.assertEqual(p.press.after.pending, (-20,))

    def test_both_pass_before_host(self):
        r = self.contest()
        self.assertEqual([p.press.proposal.value for p in r.players.values()], [1, 1])
        self.assertEqual((r.winner, r.goal, r.host.node(7)), (2, GOAL, 0))
        self.assertEqual(r.players[7].change.value, 0)
        self.assertIsNotNone(r.players[7].point)
        self.assertIsNone(r.players[7].change.target)

    def test_no_repeated_players(self):
        with self.assertRaises(ValueError):
            self.contest(order=(2, 2))

    def test_first_to_reply_not_last_to_push(self):
        r = self.contest(order=(7, 2))
        q = list(example.sequence(r, self.live))
        self.assertEqual([(f.step, f.who) for f in q], [(18, None), (19, None), (20, 7)])
        self.assertEqual(q[-1].mid.ball, (7, 2, 2, 3, (1,)))
        self.assertEqual(q[-1].end.ball, (7, 2, 1, 2, ()))
        self.assertEqual(q[-1].end.roles, (3, 3, 3, 2, 1, 2))

    def test_point_freezes_before_grant_not_in_prediction(self):
        r = self.contest()
        f = list(example.sequence(r, self.live))[-1]
        self.assertEqual(f.point, self.live[20].before.point)
        self.assertNotEqual(f.point, r.players[2].press.proposal.target)
        self.assertNotEqual(f.point, self.live[20].after.point)
        self.assertEqual((f.clock.total, f.clock.loose, f.clock.held), (0.25, 0, DT))

    def test_host_lock_both_zero(self):
        r = self.contest(visits=8)
        q = list(example.sequence(r, self.live))
        self.assertIsNone(r.winner)
        self.assertEqual(q[-1].end, touch.MISSED)
        self.assertEqual(q[-1].point, self.live[20].after.point)

    def test_lag_only_changes_start(self):
        for lag, prev in product(range(3), range(2)):
            r = self.contest(lag=lag, previous=prev)
            f = list(example.sequence(r, self.live))[-1]
            self.assertEqual((f.who, f.step), (2, 19 + lag + prev))

    def test_precision_not_a_new_eligibility_check(self):
        p = self.contest(short=True).players[2]
        self.assertEqual(p.change.target, tuple(value(word(x)) for x in p.press.decision.point))
        self.assertEqual(p.change.value, 1)

    def test_2_yes_but_far_7_no_because_role(self):
        b = self.live[19].before
        for order in ((2, 7), (7, 2)):
            r = self.contest(order=order)
            a = chain.again(r, order[0], b, 1, 1, 0)
            self.assertEqual((a.value, a.choice), (1, None))
            self.assertEqual((a.reason, a.gap), ('距離', 19.75) if order[0] == 2 else ('角色', 0.75))

    def test_suppressing_shift_preserves_dunk_route(self):
        a = chain.again(self.contest(held=True), 2, self.live[19].before, 1, 1, 0)
        self.assertEqual((a.gap, a.deliver, a.choice.dunk, a.choice.value), (1.25, (-20, -13, -20, 21), 1, 1))

    def test_repress_before_1011_can_preempt_it(self):
        a = chain.again(self.contest(lag=1), 2, self.live[19].before, 1, 1, 0)
        self.assertEqual((a.ready, a.pair, a.value, a.skipped), (False, (16, 19), 0, True))
        self.assertEqual((a.choice.group, a.choice.value), (18, 0))

    def test_no_second_send_does_not_guarantee_16(self):
        a = chain.again(self.contest(lag=1), 2, self.live[19].before, 0, 0, 0)
        self.assertEqual((a.choice.site, a.choice.group, a.skipped), (None, 18, True))

    def test_integrated_six_paths(self):
        cases = {
            '不換側': self.contest(held=True),
            '未退': self.contest(visits=8),
            '晚一步': self.contest(lag=1),
        }
        grid = Grid((2.3, 3.5, 4.8, 6, 7.5), (34, 70, 106, 142))
        pool = {i: [solution('success'), solution()] for i in range(31)}
        pool[13][1] = self.item
        rows = []

        def record(name, *v):
            self.assertEqual(len(v), len(chain.TABLES[name].split()))
            if name == 'board-chain':
                rows.append(dict(zip(chain.TABLES[name].split(), v, strict=True)))

        chain.chains(cases, self.live, grid, pool, self.tracks, self.shots, self.clips, record)
        self.assertEqual([r['no'] for r in rows], [9, 9, 13, 13, 9, 9])
        self.assertEqual([r['b2'] for r in rows], [2, 0, 2, 0, None, None])
        self.assertEqual([r['why'] for r in rows[-2:]], ['節點', '原零'])
        self.assertIsNone(rows[-1]['B1372'])
