"""Synthetic witnesses for the pass audit. No client, PAKs, Capstone or network required."""

import struct
import zlib
from math import pi
from types import SimpleNamespace
from unittest import TestCase

import court_queue
import passing_adjust as adjust
import passing_dribble as dribble
import passing_events as events
import passing_example as example
import passing_filter as filters
import passing_finish as finish
import passing_flight as flight
import passing_hud as hud
import passing_inputs as inputs
import passing_intercept as intercept
import passing_keys as keys
import passing_launch as launch
import passing_long as long_pass
import passing_loose as loose
import passing_marks as marks
import passing_matrix as matrix
import passing_notices as notices
import passing_outcomes as outcomes
import passing_playback as playback
import passing_precision as precision
import passing_probe as probe
import passing_queue as queue
import passing_receiver as receiver
import passing_records as records
import passing_relay as relay
import passing_selection as selection
import passing_sender as sender
import passing_short as short
import passing_signal as signal
import passing_skills as skills
import passing_special as special
import passing_support as support
import passing_timing as timing
import passing_weights as weights
from client import BASE, single
from formats import alpha_rows, png
from passing_intercept import Trial
from passing_marks import Cache
from passing_ranges import (
    FAR,
    LONG,
    MIDDLE,
    SHORT,
    horizontal,
    neighbor,
    route,
    threshold,
)
from passing_selection import Pick
from timelines import Clip


def chunk(kind, data):
    return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data))


def atlas(data, color=6):
    header = struct.pack('>2I5B', 2, 1, 8, color, 0, 0, 0)
    return (
        b'\x89PNG\r\n\x1a\n'
        + chunk(b'IHDR', header)
        + chunk(b'IDAT', data[:3])
        + chunk(b'IDAT', data[3:])
        + chunk(b'IEND', b'')
    )


def line(kind, *alphas):
    return bytes([kind]) + b''.join(bytes((5, 20, 250, v)) for v in alphas)


class Atlas(TestCase):
    def test_only_alpha_positions_in_split_data(self):
        data = atlas(zlib.compress(line(0, 0, 7)))
        plane = []
        self.assertEqual(png(data, alpha=plane), (2, 1))
        self.assertEqual(plane, [b'\0\7'])
        self.assertEqual(marks.count_alpha(plane, '0 0 2 1'), 1)

    def test_sub_wrap_then_up(self):
        raw = line(1, 254, 4, 8) + line(2, 3, 254, 100)
        self.assertEqual(list(alpha_rows(3, 2, raw)), [bytes((254, 2, 10)), bytes((1, 0, 110))])

    def test_average_uses_reconstructed_left_byte_and_floors(self):
        raw = line(0, 5, 10, 25) + line(3, 1, 1, 1)
        self.assertEqual(list(alpha_rows(3, 2, raw))[-1], bytes((3, 7, 17)))

    def test_paeth_uses_diagonal_and_ties_prefer_left(self):
        raw = line(0, 50, 30, 30) + line(4, 20, 1, 1)
        self.assertEqual(list(alpha_rows(3, 2, raw))[-1], bytes((70, 51, 52)))
        # At x=1, p=19+16-17=18. Candidates 19,16,17: left ties diagonal.
        self.assertEqual(list(alpha_rows(2, 2, line(0, 17, 16) + line(4, 2, 0)))[-1], bytes((19, 19)))

    def test_structural_png_does_not_request_rgba(self):
        data = atlas(zlib.compress(bytes(7)), 2)
        self.assertEqual(png(data), (2, 1))
        with self.assertRaises(ValueError):
            png(data, alpha=[])

    def test_no_silent_short_extra_or_second_stream(self):
        valid = zlib.compress(bytes(9))
        for payload in (zlib.compress(bytes(8)), zlib.compress(bytes(10)), valid[:-1], valid + valid):
            with self.subTest(n=len(payload)), self.assertRaises(ValueError):
                png(atlas(payload), alpha=[])

    def test_unknown_scanline_filter_and_bad_crop(self):
        with self.assertRaises(ValueError):
            list(alpha_rows(2, 1, line(5, 0, 1)))
        for box in ('0 0 3 1', '0 1 1 1', '-1 0 1 1', '1 0 0 1'):
            with self.assertRaises(ValueError):
                marks.count_alpha([b'\0\1'], box)


class Input(TestCase):
    def test_first_mapping_pair_wins_even_if_alternate(self):
        mapping = [255] * 56
        mapping[16] = mapping[33] = 16
        self.assertEqual(keys.match(16, mapping), 32)
        self.assertIsNone(keys.match(255, mapping))
        self.assertIsNone(keys.match(46, mapping))

    def test_s_press_and_tick_disagree_at_equality(self):
        self.assertEqual(keys.press_s(0, 0, 0), (30, 0, 1))
        t = single(0.2)
        self.assertEqual(keys.tick_s(1, 0, True, t), (None, t, 1))
        self.assertEqual(keys.press_s(0, 1, t), (31, 0, 0))
        self.assertEqual(keys.press_s(1, 1, t), (25, t, 1))

    def test_s_elapsed_emits_only_while_held_but_resets_both_ways(self):
        for held in (False, True):
            self.assertEqual(keys.tick_s(1, 0, held, neighbor(0.2, 1)), (12 if held else None, 0, 0))
        self.assertEqual(keys.press_s(0, 1, 0.25), (None, 0.25, 1))

    def test_eligibility_depends_on_team_source_and_local_not_only_self_key(self):
        self.assertTrue(marks.eligible(1, 2, 0, 1, 2, 1, False))
        self.assertFalse(marks.eligible(1, 2, 0, 1, 3, 1, True))
        self.assertFalse(marks.eligible(0, 2, 0, 1, 2, 1, False))
        self.assertTrue(marks.eligible(0, 2, 0, 1, 3, 1, True))

    def test_fifth_key_replaces_the_fourth_only(self):
        cache, call = marks.update(Cache(), True, False, True, 1, [2, 3, 4, 5, 6])
        self.assertEqual(cache.keys, (2, 3, 4, 6))
        self.assertEqual(call, (1, 2, 3, 4, 6))
        self.assertEqual(marks.insert((2, 0, 4, 6), 9), (2, 9, 4, 6))

    def test_armed_empty_prevents_a_rebuild(self):
        state, call = marks.update(Cache(), True, True, False, 1, [])
        self.assertEqual((state, call), (Cache(1), ()))
        self.assertEqual(marks.update(state, True, True, False, 1, [2]), (state, ()))
        self.assertEqual(marks.update(state, True, True, False, 0, []), (Cache(), ()))

    def test_clear_is_a_command_not_a_skipped_update(self):
        state = Cache(1, (2, 3, 0, 0))
        self.assertEqual(marks.update(state, False, True, True, 2, []), (state, ()))
        self.assertEqual(marks.update(state, True, False, False, 2, []), (state, ()))
        self.assertEqual(marks.update(state, True, False, True, 2, []), (Cache(), (0,)))

    def test_stage_bypass_does_not_skip_ui(self):
        self.assertFalse(inputs.window(True, False, 2, 0, 0))
        self.assertTrue(inputs.window(True, True, 2, 0, 0))
        self.assertFalse(inputs.window(True, True, 1, 1, 0))
        self.assertFalse(inputs.window(True, False, 1, 0, 1))

    def test_wrapper_is_not_ball_key_and_excludes_two_pending_groups(self):
        self.assertTrue(inputs.wrapper(1, 1, 1, 2, 41))
        for args in ((2, 1, 1, 1, 0), (1, 1, 9, 1, 0), (1, 1, 10, 1, 0), (1, 1, 1, 1, 42), (1, 1, 1, 1, 43)):
            self.assertFalse(inputs.wrapper(*args))

    def test_extras_are_partitioned_by_group(self):
        extra = inputs.extras(5, True)
        self.assertTrue(inputs.allowed(1, 11, extra))
        self.assertFalse(inputs.allowed(2, 11, extra))
        self.assertTrue(inputs.allowed(2, 19, extra))
        self.assertFalse(inputs.allowed(1, 19, extra))
        self.assertTrue(inputs.allowed(33, 255, extra))
        self.assertFalse(inputs.allowed(4, 10, extra))
        self.assertTrue(inputs.allowed(4, 11, extra))

    def test_early_failure_does_not_consume(self):
        self.assertEqual(inputs.attempt(excluded=True, access=False), (False, '25 / 544960'))
        self.assertEqual(inputs.attempt(access=False, key=0), (False, '5813C0'))
        self.assertEqual(inputs.attempt(pressed=False, key=0), (False, 'v85'))

    def test_consumed_but_no_target(self):
        self.assertEqual(inputs.attempt(key=0, legal=False), (True, '空格'))
        self.assertEqual(inputs.attempt(legal=False, found=False), (True, '1500 / 1509'))
        self.assertEqual(inputs.attempt(found=False), (True, '57B2B0'))
        self.assertEqual(inputs.attempt(block=True, value=39), (True, '53EC60'))
        self.assertEqual(inputs.attempt(flag=True, special=True), (True, '改走 24'))


class Targets(TestCase):
    def test_replay_only_suppresses_the_identity_comparison(self):
        self.assertEqual(selection.relation(0, False, False, True, False, True), (True, True))
        self.assertEqual(selection.relation(0, True, False, True, False, True), (True, False))
        self.assertEqual(selection.relation(16, False, False, True, False, True), (True, False))
        self.assertEqual(selection.relation(128, False, False, True, False, True), (False, False))

    def test_special_groups_have_subnumber_limits(self):
        self.assertTrue(selection.candidate(4, 41))
        self.assertFalse(selection.candidate(4, 42))
        self.assertFalse(selection.candidate(28, 6))
        self.assertTrue(selection.candidate(28, 7))
        self.assertFalse(selection.candidate(9, 1))

    def test_only_facing_includes_extra_group(self):
        picks = [Pick(2, 2, 4, 1, 9), Pick(3, 10, 10, 8)]
        self.assertEqual(selection.scan(picks, True, True), (2, 3, 3))
        self.assertEqual(selection.scan(picks, False, True), (3, 3, 3))

    def test_no_thirty_degree_tie_in_the_near_and_far_sets(self):
        picks = [Pick(2, 2, 29, 30), Pick(3, 9, 45, 29)]
        self.assertEqual(selection.scan(picks, False, True), (2, 3, 3))
        self.assertEqual(selection.scan(picks, False, False), (2, 2, 2))

    def test_ties_keep_first_even_when_key_is_larger(self):
        picks = [Pick(k, 5, 15, 20) for k in (9, 2)]
        self.assertEqual(selection.scan(picks, False, True), (9, 9, 9))
        self.assertEqual(selection.scan(reversed(picks), False, True), (2, 2, 2))

    def test_command_44_changes_the_distance_extreme_not_facing(self):
        picks = (3, 2, 4)
        self.assertEqual(selection.choose(picks, False, True, 0), ('朝向', 3, False, 3))
        self.assertEqual(selection.choose(picks, True, True, 0), ('遠', 4, False, 4))
        self.assertEqual(selection.choose(picks, True, True, 1), ('近', 2, False, 2))

    def test_far_miss_uses_facing_not_nearest(self):
        self.assertEqual(selection.choose((3, 2, None), True, True, 0), ('遠', None, True, 3))
        self.assertEqual(selection.scan([Pick(4, 0, 45, 10)], False, True), (4, 4, None))

    def test_s_type_overrides_are_ordered(self):
        self.assertEqual(selection.kind(True, True, 4, True, True, True), (4, 8))
        self.assertEqual(selection.kind(True, True, 5, True, True, False), (5, 6))
        self.assertEqual(selection.kind(True, False, 4, False, False, False), (1, 1))

    def test_horizontal_distance_excludes_vertical(self):
        self.assertEqual(horizontal((3, 100, 4)), 5)

    def test_non_one_layout_has_two_holes_at_exact_boundaries(self):
        for d, below, above in ((8, SHORT, MIDDLE), (12, MIDDLE, LONG), (18, LONG, FAR)):
            self.assertEqual([route(2, 50, neighbor(d, j), 4) for j in (-1, 0, 1)], [below, SHORT, above])

    def test_k_one_cutoff_takes_precedence_over_length(self):
        self.assertEqual(threshold(0), single(8.2))
        self.assertEqual(threshold(50), 9)
        self.assertEqual(route(1, 50, 9, 6), FAR)
        self.assertEqual(route(1, 50, neighbor(9, -1), 4), MIDDLE)
        self.assertEqual(route(1, 100, 8, 4), SHORT)
        with self.assertRaises(ValueError):
            route(2, 50, float('nan'), 4)


class Upgrades(TestCase):
    def test_third_flag_only_counts_after_both_previous(self):
        self.assertEqual(skills.upgrade(False, True, True), 0)
        self.assertEqual(skills.upgrade(True, False, True), 17)
        self.assertEqual(skills.upgrade(True, True, False), 34)
        self.assertEqual(skills.upgrade(True, True, True), 51)

    def test_test_table_falls_back_to_index_one_not_two(self):
        self.assertEqual(skills.upgrade(True, True, True, {1: 8, 2: 12}), 8)
        self.assertEqual(skills.upgrade(True, True, False, {}), 0)

    def test_zero_does_not_enter_the_minimum_branch(self):
        self.assertEqual(skills.test_limit(0, True, 100), (None, False))
        self.assertEqual(skills.test_limit(1, False, 0), (single(4.9), True))

    def test_threshold_equality_is_asymmetric(self):
        self.assertEqual(skills.test_limit(25, False, 25), (25, False))
        self.assertEqual(skills.test_limit(25, True, 75), (75, True))
        self.assertEqual(skills.test_limit(100, False, skills.draw(32767)), (100, True))
        with self.assertRaises(ValueError):
            skills.draw(32768)

    def test_direct_skips_draw_not_f74_or_extra(self):
        self.assertEqual(skills.choose(True, 5, False, True, True, True), (False, True, 7))
        self.assertEqual(skills.choose(True, 5, False, False, True, True), (False, False, 3))
        self.assertEqual(skills.choose(False, 5, True, True, False, True), (True, False, 3))
        self.assertEqual(skills.choose(True, 4, False, True, True, True), (True, False, 2))

    def test_very_close_exception_still_checks_horizontal(self):
        self.assertTrue(skills.covers(0.9, 0.8, 120, 1, 90))
        self.assertFalse(skills.covers(0.9, 0.8, 120, 0.8, 90))
        self.assertFalse(skills.covers(1, 0.8, 45, 2, 90))
        self.assertTrue(skills.covers(1, 0.8, 44, 2, 90))

    def test_flash_interval_includes_endpoints_but_not_135_degrees(self):
        for d in (5, 12):
            self.assertTrue(skills.flash(d, False, 1, 12, 0))
            self.assertTrue(skills.flash(d, False, 2, 8, 180))
            self.assertFalse(skills.flash(d, False, 2, 8, 135))
            self.assertFalse(skills.flash(d, False, 2, 12, 135, pending=43))
        self.assertFalse(skills.flash(neighbor(5, -1), False, 2, 12, 180))


class Interception(TestCase):
    def test_k_one_basket_distance_switch_is_not_pass_distance(self):
        self.assertEqual(intercept.span(1, 7, 2, 0.45), single(0.9))
        self.assertEqual(intercept.span(1, 8, 2, 0.45), single(0.7))
        self.assertEqual(intercept.span(1, 8, 7, 0.45), 1)
        self.assertAlmostEqual(intercept.width(0.9), 0.675)

    def test_ordinary_path_inclusive_end_exclusive_width_and_start(self):
        geom = intercept.geometry
        self.assertEqual(geom(2, 5, 5, 1, 0, 1, 0), '查權重')
        self.assertEqual(geom(2, 5, 3, 1, 0, 1, 0), '下一人')
        self.assertEqual(geom(2, 5, 4, 1, 1, 1, 0), '下一人')
        self.assertEqual(geom(2, 5, 4, -1, 0, 1, 0), '下一人')
        self.assertEqual(geom(2, 5, 6, 1, 0, 1, 0), '下一人')

    def test_rejected_geometry_can_advance_to_another_candidate(self):
        people = [Trial(1, 0, same=True), Trial(2, 6.75, team=True), Trial(6, 2.7), Trial(7, 4.05), Trial(8, 4)]
        trace = list(intercept.walk(2, 6.75, people, 0.675))
        self.assertEqual([r[1] for r in trace], ['身分略過', '身分略過', '下一人', '換鍵'])
        self.assertEqual(trace[-1][2], 7)

    def test_first_geometry_hit_ends_scan_even_if_draw_or_state_fails(self):
        for t, msg in ((Trial(6, 4, passed=False), '測試不過'), (Trial(6, 4, state=9), '狀態不過')):
            self.assertEqual(list(intercept.walk(2, 6, [t, Trial(7, 5)], 0.5)), [(t, msg, None)])

    def test_k_one_gap_equality_stops_without_second_candidate(self):
        a = Trial(6, 4, gap=2)
        self.assertEqual(list(intercept.walk(1, 10, [a, Trial(7, 9)], 1)), [(a, '離原目標太遠', None)])
        b = Trial(7, 8, gap=1, passed=False)
        self.assertEqual(list(intercept.walk(1, 8, [b], 1)), [(b, '換鍵', 7)])

    def test_early_mode_and_kind_condition(self):
        self.assertEqual(list(intercept.walk(2, 5, [Trial(6, 4)], 1, kind=0, mode=2)), [])
        self.assertEqual(intercept.offset(4, 1), 0)
        with self.assertRaises(ValueError):
            intercept.offset(5, 1.01)

    def test_eight_twelve_and_pending_are_different_switches(self):
        self.assertEqual(weights.branch(False, 1, 43, 10), 0x53CF80)
        self.assertEqual(weights.branch(True, 1, 43, 8), 0x53D0D0)
        self.assertEqual(weights.branch(True, 2, 43, 12), 0x53D050)
        self.assertEqual(weights.branch(True, 2, 43, 11), 0x53D000)

    def test_test_and_return_are_not_the_same_number(self):
        test, value = weights.weight(0x53D000, 50, 50, 0, 4)
        self.assertAlmostEqual(test, 8.99, 5)
        self.assertAlmostEqual(value, 12.99, 5)
        self.assertEqual(weights.weight(0x53D000, 50, 50, -10, 4)[1], 0)

    def test_distance_can_change_sign_check_without_changing_result(self):
        a, b = (weights.weight(0x53D050, 50, 50, 1, r) for r in (12, 15))
        self.assertNotEqual(a[0], b[0])
        self.assertEqual(a[1], b[1])
        self.assertEqual(weights.weight(0x53D050, 50, 50, -7, 12)[1], 0)

    def test_cap_and_discarded_bonus(self):
        self.assertEqual(weights.weight(0x53CF80, 50, 50, 0, 4)[1], 15)
        self.assertAlmostEqual(weights.weight(0x53D0D0, 50, 50, 3, 8)[1], 6.53, 5)
        self.assertAlmostEqual(weights.weight(0x53D0A0, 50, 50, 3, 7)[1], 9.53, 5)
        with self.assertRaises(ValueError):
            weights.weight(0x53CF30, 50, 0, 0, 5)

    def test_score_margin_remembers_direction(self):
        old = 0
        flags = []
        for gap in (6, 8, 6, 4, 6):
            delta, old, add = weights.margin(True, 0, 8, 8 + gap, old)
            self.assertEqual(delta, gap)
            flags.append(old)
            self.assertEqual(bool(add), bool(old))
        self.assertEqual(flags, [0, 1, 1, 0, 0])
        self.assertEqual(weights.margin(True, 1, 8, 16, 1), (-8, 0, 0))
        self.assertEqual(weights.margin(False, 1, 8, 16, 1), (-8, 1, 0))

    def test_round_between_two_additions(self):
        self.assertEqual(weights.score(2**24, 1, 1), 2**24)


class DistanceAndStatus(TestCase):
    def test_displacement_and_timer_change_together(self):
        self.assertEqual(flight.seconds(6.75, flight.speed(SHORT, 2, 50, 0, False)), 0.5)
        self.assertAlmostEqual(flight.seconds(4.05, flight.speed(SHORT, 2, 50, 0, True)), 0.4)
        self.assertAlmostEqual(flight.seconds(2.7, flight.speed(SHORT, 2, 50, 0, True)), 0.3)
        self.assertEqual(intercept.geometry(2, 6.75, 2.7, 1, 0, 0.675, 0), '下一人')

    def test_bonus_ignored_after_key_replacement_and_in_flash(self):
        self.assertEqual(flight.speed(SHORT, 2, 50, 1.5, False), (15, 1, 0))
        self.assertEqual(flight.speed(SHORT, 2, 50, 1.5, True), (13.5, 1, single(0.1)))
        self.assertEqual(flight.speed(SHORT, 2, 50, 1.5, True, True), (16, 1, 0))
        with self.assertRaises(ValueError):
            flight.speed(MIDDLE, 2, 50, 1.5, True, True)

    def test_only_longest_original_in_k_one_has_scale(self):
        self.assertEqual(flight.speed(FAR, 1, 50, 1.5, False), (15, single(0.88), 0))
        self.assertEqual(flight.speed(FAR, 1, 50, 1.5, True), (13.5, 1, 0))
        self.assertEqual(flight.speed(LONG, 2, 50, 0, True), (13.5, 1, 0))
        with self.assertRaises(ValueError):
            flight.seconds(1, (0, 1, 0))

    def test_positive_ratio_below_one_can_be_lost_in_integer_division(self):
        self.assertEqual(outcomes.far_weight(10, 49, 50), (0, 2, 0))
        q, scale, h = outcomes.far_weight(10, 99, 50)
        self.assertEqual((q, scale), (1, 2))
        self.assertAlmostEqual(h, 15.31, 5)

    def test_loss_trials_order_and_first_inversion(self):
        self.assertEqual(outcomes.loss(FAR, 1, True, False), -10)
        self.assertEqual(outcomes.loss(FAR, 1, True, True), 0)
        self.assertEqual(outcomes.loss(FAR, 2, True, False), 0)
        self.assertEqual(outcomes.loss(MIDDLE, 2, True, True, True, True), -2)
        self.assertEqual(outcomes.loss(MIDDLE, 2, True, True, False, True), -1)
        self.assertEqual(outcomes.loss(MIDDLE, 2, True, True, False, False), -3)

    def test_near_replacement_rotates_only_between_two_values(self):
        self.assertEqual([outcomes.loss(SHORT, 2, True, True, mod=i) for i in range(4)], [-4, -5, -4, -5])
        self.assertEqual(outcomes.loss(SHORT, 2, False, True), 0)

    def test_pressure_caps_at_two_not_minimum_draw_threshold(self):
        self.assertTrue(outcomes.pressure(60, 1.5))
        self.assertFalse(outcomes.pressure(60, 1.51))
        self.assertAlmostEqual(outcomes.pressure_test(43, 50), 5.5, 5)
        self.assertEqual(outcomes.original(True, True, 9, 2, False, 1), 1)
        self.assertEqual(outcomes.original(True, True, 9, 1.99, False, 1), 7)
        self.assertEqual(outcomes.original(True, False, 9, 1.99, True, 1), 1)

    def test_sequence_of_overrides_not_sorted(self):
        self.assertEqual([outcomes.override(i) for i in range(5, 11)], [None, 40, 41, 39, 38, None])
        self.assertEqual(outcomes.original(True, True, 0, 50, True, 7), 9)

    def test_temporary_five_does_not_always_reach_the_call(self):
        self.assertEqual(outcomes.temporary(LONG, 2, -2, True), (5, -2))
        self.assertEqual(outcomes.temporary(FAR, 2, 1, False), (5, 5))
        self.assertEqual(outcomes.temporary(FAR, 1, -10, False), (-10, -10))


class MotionChoices(TestCase):
    def test_side_cases_include_exact_180_but_not_exact_135(self):
        self.assertEqual([short.angle(d, 1) for d in (45, 46, 135, 179, 180)], [1, 4, 2, 2, 4])
        self.assertEqual(short.angle(180, 0), 3)
        self.assertEqual(short.angle(90, -1), 3)

    def test_changing_final_key_would_change_bearing(self):
        points = example.positions(0.62, 4)
        self.assertEqual(short.bearing(example.FACING, points[2])[1], 2)
        self.assertEqual(short.bearing(example.FACING, points[7])[1], 3)
        with self.assertRaises(ValueError):
            short.bearing(example.FACING, (0, 1, 0))

    def test_delay_uses_shorter_of_two_arcs(self):
        self.assertAlmostEqual(short.turn(-1.5 * pi, 4, 1), 1, 6)
        self.assertAlmostEqual(short.turn(pi / 2, 4, 5), 0.2, 6)
        self.assertEqual(short.turn(pi, 4, 0), 0)
        with self.assertRaises(ValueError):
            short.turn(pi, 4, 2)

    def test_case_two_original_and_replacement_addresses(self):
        self.assertEqual(short.near(SHORT, 2, 0, 2), short.Choice(0x4A85CA, 51, 10, 51))
        self.assertEqual(short.near(SHORT, 2, 1, 2), short.Choice(0x4A81BC, 51, 1, 51))
        self.assertEqual(short.near(MIDDLE, 3, 9, 2)[1:4], (52, 38, 52))

    def test_flash_replacement_has_closed_interval(self):
        self.assertEqual([short.near(SHORT, 7, -4, 2, d).out for d in (3.9, 4, 6, 6.1)], [1, 2, 2, 1])
        self.assertEqual(short.near(MIDDLE, 7, 0, 1, 10, True)[1:], (101, 11, 101, 0))
        self.assertEqual(short.near(MIDDLE, 7, 0, 1, 10, False)[1:], (3, 11, 3, 5))

    def test_same_out_number_different_wait(self):
        self.assertEqual(short.near(MIDDLE, 7, 1, 1)[1:], (88, 5, 88, 0))
        self.assertEqual(short.near(MIDDLE, 7, 8, 1)[1:], (88, 39, 88, 5))

    def test_far_k_one_no_draw_for_nonpositive_n(self):
        for n in (0, -10):
            self.assertEqual(
                list(long_pass.paths(FAR, 1, n, 1, 50, 12)), [('—', n, short.Choice(0x4AC19C, 70, 26, 70, 5))]
            )
        self.assertEqual(flight.far_limits(150), (single(55 - 150 * single(0.3)), 0))

    def test_distant_motion_paths_keep_the_pre_call_field(self):
        for fn, layout in ((LONG, 2), (FAR, 2), (FAR, 1)):
            for n in outcomes.states(fn, layout):
                for tests, temp, _ in long_pass.paths(fn, layout, n, 2, 50, 15):
                    passed = tests.startswith('1') if layout != 1 else None
                    self.assertEqual(temp, outcomes.temporary(fn, layout, n, passed)[0])

    def test_far_k_one_short_circuits_second_test(self):
        self.assertEqual(
            [(path, c.out, c.take, c.motion) for path, _, c in long_pass.paths(FAR, 1, 1, 1, 50, 12)],
            [('1', 65, 21, 66), ('01', 65, 22, 67), ('00', 70, 43, 70)],
        )

    def test_motion_number_need_not_match_time_number(self):
        history = []

        def choose(v):
            history.append(v)
            return len(history) > 1

        temp, ch = long_pass.distant(LONG, 2, 1, 2, 50, 14, choose)
        self.assertEqual(history, [38.5, 50])
        self.assertEqual(temp, 5)
        self.assertEqual(ch, short.Choice(0x4ACFA5, 41, 23, 39, 1))

    def test_away_from_k_one_negative_status_still_tests_length(self):
        paths = list(long_pass.paths(LONG, 2, -1, 2, 50, 14))
        self.assertEqual([s for s, _, _ in paths], ['1', '0'])
        self.assertEqual({(n, c.out, c.take) for _, n, c in paths}, {(5, 52, 11)})


# Two small forward tables. Each feeds four alternative writes into the same later statement.
def branches():
    code = []
    for base in (0, 12):
        code.extend(
            [
                (base, 'cmp', 'eax, 3'),
                (base + 1, 'ja', hex(base + 12)),
                (base + 2, 'mov', 'ecx, eax'),
                (base + 3, 'jmp', f'dword ptr [ecx*4 + {0x100 + base * 2:#x}]'),
            ]
        )
        for n in range(4):
            code.extend(
                [
                    (base + 4 + n * 2, 'mov', f'byte ptr [ebp - 0x35], {n + 1}'),
                    (base + 5 + n * 2, 'jmp', hex(base + 12)),
                ]
            )
    code.extend(
        [
            (24, 'movzx', 'edx, byte ptr [ebp - 0x35]'),
            (25, 'push', 'edx'),
            (26, 'push', '7'),
            (27, 'mov', 'ecx, dword ptr [ebp - 0x338]'),
            (28, 'call', '0x534cf0'),
            (29, 'fstp', 'dword ptr [ebp - 0x14]'),
            (30, 'ret', ''),
        ]
    )
    return code


def sample_flow(code):
    targets = {0x100 + 24 * k + 4 * n: 12 * k + 4 + 2 * n for k in range(2) for n in range(4)}
    c = SimpleNamespace(asm=lambda fn: code, u32=targets.__getitem__)
    return launch.Flow(c, SHORT, lambda *_: None)


class PassEvidence(TestCase):
    def test_jump_index_byte_remap_is_separate_from_dword_stride(self):
        c = SimpleNamespace(pe=bytes((2, 0, 1)), u32=lambda v: v)
        self.assertEqual(probe.indexed(c, 0x200, 0, BASE), 0x208)
        self.assertEqual(probe.indexed(c, 0x200, 1, BASE), 0x200)
        self.assertEqual(probe.indexed(c, 0x200, 1), 0x204)
        with self.assertRaises(ValueError):
            probe.indexed(c, 0, -1)

    def test_last_store_per_path_includes_an_unwritten_path(self):
        flow = sample_flow(branches())
        self.assertEqual(flow.last(24, lambda pc, op, arg: op == 'mov'), [-1, 4, 6, 8, 10, 16, 18, 20, 22])
        rows = []
        self.assertEqual(flow.number(28, 7, lambda *r: rows.append(r)), 'b35')
        self.assertEqual(flow.sources[28], frozenset((1, 2, 3, 4, '入口')))
        self.assertEqual(len(rows), 9)

    def test_query_requires_matching_phase_and_caller(self):
        flow = sample_flow(branches())
        site = SimpleNamespace(fn=SHORT, group=7, event='PassIn')
        self.assertEqual(flow.query(30, 7, {28: (site, 'b35')}), (28, 'b35'))
        site.event = 'PassOut'
        with self.assertRaises(ValueError):
            flow.query(30, 7, {28: (site, 'b35')})

    def test_foreign_loop_or_longer_switch_rejected(self):
        for instruction in ((0, 'cmp', 'eax, 4'), (5, 'jmp', '0x4')):
            code = branches()
            code[instruction[0]] = instruction
            with self.assertRaises(ValueError):
                sample_flow(code)

    def test_checked_does_not_accept_any_indirect_byte(self):
        ch = short.near(MIDDLE, 3, 9, 2)
        pair = SimpleNamespace(fn=MIDDLE, sources=({52}, {'dl'}, {52}))
        self.assertIs(short.checked({ch.pc: pair}, MIDDLE, ch), pair)
        pair.sources = ({52}, {'bl'}, {52})
        with self.assertRaises(ValueError):
            short.checked({ch.pc: pair}, MIDDLE, ch)

    def test_missing_lookup_has_outer_addition(self):
        self.assertEqual(timing.read_time(None), single(0.1))
        self.assertEqual(timing.read_time(None), timing.read_time(0))

    def test_first_named_event_per_clip_not_smallest_time(self):
        events_ = [
            SimpleNamespace(name=k, fraction=t) for k, t in [('Other', 0), ('PassIn', 0.75), ('PassIn', 0.5)]
        ]
        clip = SimpleNamespace(key='test#1', events=events_, frames=8, rate=4, event_time=lambda e: 1.5)
        idx = SimpleNamespace(get=lambda g, n: [clip])
        m = SimpleNamespace(name='test', condition='direct')
        (row,) = timing.candidates(idx, {(7, 10): [m]}, 7, 10, 'M')
        self.assertEqual(row[2], 1)
        self.assertEqual(row[-1].raw, 1.5)

    def test_deltas_keep_duplicate_clips_but_do_not_cross_lists(self):
        obj = timing.Timing('a', 0, 0.1)
        data = {(9, 1, 'M'): [obj, obj], (7, 1, 'M'): [obj, obj], (9, 1, 'F'): [obj], (7, 1, 'F'): [obj]}
        self.assertEqual([g for g, *_ in timing.deltas(data, 1, 1)], list('MMMMF'))

    def test_adjust_only_below_point_two_and_only_once(self):
        self.assertFalse(adjust.extend(0.2, 0, 0, 0, True)[1])
        self.assertFalse(adjust.extend(0.1, 0, 0, 0, False)[1])
        first, flag, t, combined = adjust.extend(0.1, 0, 0.1, 0.8, True)
        self.assertTrue(flag)
        self.assertAlmostEqual(first, -0.6)
        self.assertAlmostEqual(t, 0.4)
        self.assertAlmostEqual(combined, -0.3)


class Example(TestCase):
    def setUp(self):
        self.pairs = {
            pc: SimpleNamespace(fn=SHORT, sources=({51}, {take}, {51}))
            for pc, take in ((0x4A85CA, 10), (0x4A81BC, 1))
        }
        self.rows = []

    def sample(self, label, extra=0):
        return example.witness(
            label, *example.SAMPLES[label], self.pairs, lambda *r: self.rows.append(r), extra=extra
        )

    def test_q_selects_two_before_final_key_seven(self):
        self.assertEqual(example.members(), ((2, 3, 0, 0), 2))
        final, d, ch = self.sample('通過')
        self.assertEqual((final, d, ch.take), (7, single(4.05), 10))
        self.assertEqual(
            [r[-1] for r in self.rows if r[0] == 'passing-six'], ['身分略過'] * 3 + ['下一人', '換鍵', '']
        )

    def test_rotation_stays_on_original_direction_when_target_moves(self):
        a = self.sample('通過')
        b = self.sample('只移7')
        self.assertNotEqual(a[1], b[1])
        self.assertEqual(a[2], b[2])

    def test_exact_three_does_not_use_draw_but_bad_draw_does(self):
        for label, raw in (('恰三', ''), ('只改測試', 5000)):
            final, d, ch = self.sample(label)
            self.assertEqual((final, d, ch.take), (2, 6.75, 1))
            self.assertEqual(self.rows[-1][8], raw)

    def test_event_pair_shifts_both_lists(self):
        times = {}
        for g, frames in (('M', 5), ('F', 4)):
            for group, num, f in ((9, 51, frames), (7, 10, 3)):
                times[group, num, g] = [timing.Timing('test', f / 30, timing.read_time(f / 30))]
        self.assertEqual(
            example.timing(times, lambda *_: None, 'test', 4.05, True, 51, 10),
            ('0.400000', '0.466667', '0.433333'),
        )

    def test_6835_counts_are_three_nested_loops(self):
        self.assertEqual(matrix.size([[1, 1], [1]]), (2, 3, 3, 90))
        self.assertEqual(matrix.size([None]), (0, 0, 0, 19))
        self.assertEqual(matrix.size([[]]), (1, 0, 0, 23))
        self.assertEqual(matrix.size([[0]]), (1, 1, 0, 27))
        with self.assertRaises(ValueError):
            matrix.size([[1, -1]])

    def test_block_is_exactly_between_stats_and_position(self):
        self.assertEqual([matrix.offset(i, j) for i in range(20) for j in range(7)], list(range(108, 668, 4)))
        with self.assertRaises(ValueError):
            matrix.offset(0, 7)
        with self.assertRaises(ValueError):
            matrix.offset(20, 0)

    def test_6835_adds_across_groups_and_per_item_not_per_person(self):
        values = matrix.accumulate([[(6, 3, 0.5)], [(6, 3, 1), (12, 1, 3)]], 0.25)
        self.assertEqual(values, {288: 2, 448: 3.25})
        self.assertEqual(matrix.accumulate([]), {})
        self.assertEqual(matrix.accumulate([[(6, 3, 2**24), (6, 3, 1), (6, 3, 1)]]), {288: 2**24})

    def test_candidate_modifier_changes_key_and_disables_sender_modifier(self):
        for extra, expected, t in ((0, 2, 0.45), (3, 7, 0.4)):
            final, d, _ = self.sample('只改測試', extra)
            self.assertEqual(final, expected)
            self.assertAlmostEqual(flight.seconds(d, flight.speed(SHORT, 2, 50, 1.5, final != 2)), t)


class Request(TestCase):
    def test_f_turns_off_without_resetting_accumulator(self):
        self.assertEqual(signal.toggle(1, 1, 2, True), (0, 2, True))
        self.assertEqual(signal.expire(0, 2, 3), (0, 2))
        self.assertEqual(signal.toggle(1, 0, 2, True), (1, 2, True))
        self.assertEqual(signal.toggle(2, 0, 2, True), (0, 2, False))

    def test_four_seconds_equality_is_live(self):
        self.assertEqual(signal.expire(1, 3, 1), (1, 4))
        self.assertEqual(signal.expire(1, 4, 0.01), (0, 0))

    def test_mode_sixteen_wins_over_other_nonzero_modes(self):
        self.assertEqual([signal.display(m) for m in (0, 1, 16, 17)], [5, 52, 60, 60])

    def test_balloon_can_be_drawn_and_cleared_same_step(self):
        self.assertEqual(signal.balloon(0.5, 0.5), (1, 1, 0))
        self.assertEqual(signal.balloon(0, 0.5), (0, 1, 0))

    def test_both_radius_boundaries_and_five_inclusive(self):
        a, b = special.limits(50, 30)
        self.assertAlmostEqual(a, 10.87, 5)
        self.assertAlmostEqual(b, 4.81, 5)
        self.assertEqual(special.special(50, 30, a, b, 5), ('51FF70', 8))
        self.assertEqual(special.special(50, 30, a, b, neighbor(5, 1)), ('51FF70', 7))

    def test_sender_range_can_fail_before_target_test(self):
        self.assertEqual(special.special(0, 0, 11, 5, 6), ('傳者範圍', None))
        self.assertEqual(special.special(0, 0, 10, 5, 6), ('目標範圍', None))

    def test_adjusted_length_and_velocity_use_different_inputs(self):
        self.assertAlmostEqual(special.advance(3.7), 1.7, 6)
        self.assertAlmostEqual(special.velocity(5)[0], 4.7662, 5)
        self.assertAlmostEqual(special.velocity(5)[1], 7.3, 5)
        self.assertEqual(special.velocity(6), (10.25, 6.5))


class Scheduling(TestCase):
    def test_type_two_goes_direct_but_does_not_arm(self):
        (step,) = sender.steps(2, 2, 0, 51)
        self.assertEqual(
            (step.value, step.target, step.group, step.no, step.arm, step.idle, step.mode),
            (10, 0x5144B1, 9, 51, 0, None, 0),
        )
        self.assertEqual(sender.code(51, 1), 1)
        self.assertEqual(sender.code(52, 1), 2)

    def test_type_two_motion_70_takes_special_arm(self):
        for n, value in ((1, 43), (-10, 26)):
            (step,) = sender.steps(1, 2, n, 70)
            self.assertEqual((step.branch, step.value, step.arm, step.mode), ('特定碼', value, 1, 2))

    def test_type_seven_falls_through_to_another_target_call(self):
        a, b = sender.steps(2, 7, 1, 88)
        self.assertEqual([a.target, b.target], [0x514147, 0x516086])
        self.assertEqual([a.value, b.value], [5, 1])
        self.assertEqual([a.idle, b.idle], [0, 1])
        self.assertEqual([a.mode, b.mode], [2, 2])
        self.assertEqual(sender.reset(7, 1), '目標')
        self.assertEqual(sender.reset(7, 0), '逐人')
        self.assertEqual(sender.reset(3, 0), '—')

    def test_type_seven_alternate_may_change_1511_twice(self):
        a, b = sender.steps(2, 7, 0, 101)
        self.assertEqual((a.value, b.value, b.target), (10, 11, 0x515A7C))
        self.assertEqual(receiver.pending(2, 7, 0, 101, None), 26)

    def test_high_low_exception_values_are_not_a_linear_map(self):
        self.assertEqual([sender.high(n) for n in (-9, -8, -7, 0)], [27, 26, 28, 11])
        self.assertEqual([sender.low(n) for n in (-6, -5, 0)], [25, 10, 10])

    def test_three_modes_separate_notification_render_and_history(self):
        self.assertEqual(sender.effect(0, True), (0x49E38F, 0x49E431, 0x49E490))
        self.assertEqual(sender.effect(0, False), (None, 0x49E431, 0x49E490))
        self.assertEqual(sender.effect(1, True), (None, 0x49E064, 0x49E0B7))
        self.assertEqual(sender.effect(2, True), (0x49E222, None, None))
        self.assertEqual(sender.effect(2, False), (None, None, None))
        with self.assertRaises(ValueError):
            sender.effect(-1, False)

    def test_same_elapsed_threshold_uses_different_comparisons(self):
        self.assertEqual(sender.delay(1, 0.25, 0.25, 0.5), (True, 0, 0, 0))
        self.assertEqual(receiver.elapsed(1, 0.25, 0.25, 0.5), (False, 1, 0.5, 0.5))
        self.assertEqual(receiver.elapsed(1, 0.5, 0.125, 0.5), (True, 0, 0, 0))
        self.assertEqual(sender.delay(1, 0, 0, 0), (True, 0, 0, 0))

    def test_unarmed_elapsed_values_unchanged(self):
        for fn in (sender.delay, receiver.elapsed):
            self.assertEqual(fn(0, 1, 2, 0.5), (False, 0, 1, 0.5))

    def test_sender_group_does_not_imply_receiver_direction(self):
        self.assertEqual([receiver.pending(2, 3, 1, 51, i) for i in (1, 2, 3, 4)], [5, 6, 7, 8])
        self.assertEqual([receiver.pending(2, 3, 1, 52, i) for i in (1, 2, 3, 4)], [12, 13, 14, 15])
        self.assertEqual(receiver.pending(2, 2, 1, 51, None), 1)
        self.assertEqual(receiver.pending(2, 2, 0, 51, None), 10)
        self.assertEqual(receiver.pending(2, 7, 1, 88, 3), 7)

    def test_later_override_can_undo_direction(self):
        self.assertTrue(receiver.oriented(3, 8, 51))
        self.assertEqual([receiver.pending(2, 3, 8, 51, i) for i in (1, 2, 3, 4)], [39] * 4)
        self.assertEqual(receiver.pending(1, 3, 1, 70, None), 43)
        self.assertEqual(receiver.pending(1, 3, -10, 70, None), 26)

    def test_holding_and_locality_do_not_do_the_same_thing(self):
        self.assertEqual(receiver.play(7, True, False), (False, 7, 0))
        self.assertEqual(receiver.play(7, False, True), (True, 1, 0))
        self.assertEqual(receiver.play(7, False, False), (True, None, None))
        self.assertEqual(receiver.play(40, True, False), (True, None, None))
        self.assertEqual(receiver.play(40, True, True), (True, 40, 0))

    def test_special_vs_unconditional_receive_modes(self):
        self.assertEqual(receiver.play(10, False, False), (False, 10, 0))
        self.assertEqual(receiver.play(1, False, False), (False, 1, 1))
        self.assertEqual(receiver.play(26, True, True), (False, 26, 0))


class Possession(TestCase):
    def test_n_one_has_four_exclusions(self):
        self.assertEqual([n for n in range(16) if events.incoming(1, False, n).state is None], [2, 4, 7, 15])
        self.assertEqual(events.incoming(1, True, 1), events.Award(0x5198BC, 1))

    def test_negative_and_zero_under_flag_take_different_arms(self):
        self.assertEqual(events.incoming(-1, True, 1), events.Award(0x51A0D1, 2))
        self.assertEqual(events.incoming(0, True, 1), events.Award(0x51A0EB, 1, True))
        self.assertEqual(events.incoming(-1, False, 1), events.Award(0x51A11D, 1, True))
        self.assertTrue(events.incoming(-10, True, 1).mark)

    def test_five_through_nine_all_queue_two_but_eight_differs(self):
        awards = [events.incoming(i, False, 2) for i in range(5, 10)]
        self.assertEqual({x.state for x in awards}, {2})
        self.assertEqual([x.mark for x in awards], [False, False, False, True, False])

    def test_receiving_key_has_priority_over_role_and_peer_clear(self):
        self.assertEqual(events.assign(7, False, 7, 1), (1, 0))
        self.assertEqual(events.assign(2, False, 7, 1), (None, 0))
        self.assertEqual(events.assign(2, False, 7, 0), (3, 1))
        self.assertEqual(events.assign(8, True, 7, 0), (2, 1))

    def test_split_flush_key_changes_before_state_one(self):
        sequence = list(events.run(0, False, 1, 7, True))
        self.assertEqual(sequence[0], ('PassOut', 1, 0, 1, 2, '4'))
        self.assertEqual(sequence[2], ('PassIn', 7, 1, 4, 1, '1'))
        self.assertEqual(sequence[-1], ('4806A0', 7, 1, 1, 4, ''))

    def test_joint_flush_state_still_one_at_second_notice(self):
        seq = list(events.run(0, False, 1, 7, False))
        self.assertEqual(seq[1], ('PassIn', 7, 1, 1, 2, '4,1'))
        self.assertEqual(seq[2], ('480AC0', 7, 1, 4, 1, '1'))
        self.assertEqual(seq[-1], list(events.run(0, False, 1, 7, True))[-1])

    def test_stage_nine_queues_one_without_changing_either_key(self):
        self.assertEqual(events.swap(9, 1, 8, 7), (1, 8))
        self.assertEqual(list(events.run(0, False, 9, 7, True))[-1][1:5], (1, 0, 1, 4))

    def test_a_skipped_award_need_not_queue_anything_on_passin(self):
        seq = list(events.run(1, True, 7, 2, False))
        self.assertEqual([r[0] for r in seq], ['PassOut', 'PassIn', '480AC0'])
        self.assertEqual(seq[-1][1:5], (1, 0, 4, 1))

    def test_missing_lookup_is_not_zero_direction(self):
        self.assertEqual(loose.rotate((5, 3, 0), None), (0, 0, 5))
        self.assertEqual(loose.rotate((5, 3, 0), (0, 0)), (0, 3, 0))
        x, y, z = loose.rotate((5, 3, 90), (1, 0))
        self.assertAlmostEqual(x, 0, 6)
        self.assertEqual((y, z), (3, -5))

    def test_name_clear_or_reuse_on_minus_one(self):
        self.assertEqual(hud.transfer(-1, 1, False), (0, 0, None, '沿用'))
        self.assertEqual(hud.transfer(-1, 2, True), (1, 0, -1, '空'))
        self.assertEqual(hud.transfer(1, 1, False), (0, 1, 1, '空'))
        self.assertEqual(hud.transfer(0, 2, True), (1, 1, 0, 'R+1'))

    def test_layout_and_team_have_separate_axes(self):
        self.assertEqual([hud.position(2, i) for i in (0, 1)], [(312, 90), (714, 90)])
        self.assertEqual([hud.position(1, i) for i in (0, 1)], [(155, 28), (877, 28)])


class Relay(TestCase):
    def test_host_reads_signed_byte_including_minus_ten(self):
        self.assertEqual([relay.signed(i) for i in (0, 127, 128, 246, 255)], [0, 127, -128, -10, -1])
        with self.assertRaises(ValueError):
            relay.signed(256)

    def test_host_eight_and_minus_ten_share_updates(self):
        self.assertEqual(relay.host(8), relay.host(-10))
        self.assertNotEqual(relay.host(7), relay.host(8))
        self.assertEqual(relay.host(4)[2:4], (4, 1))
        self.assertEqual(relay.host(5)[2:4], (1, 0))

    def test_reused_local_resolved_at_each_write(self):
        lines = []
        for i in (1, 2):
            lines.extend(
                [
                    f'sub_C6F140(a2, &v{i});',
                    f'*(float *)&v3 = sub_A424B0(v{i});',
                    'v4 = sub_9A7F70(v3);',
                    'sub_C6F580((int)v5, v4);',
                ]
            )
        _, writes = relay.host_fields(enumerate(lines))
        self.assertEqual([w.origin for w in writes], ['v1', 'v2'])
        lines[-1] = 'sub_C6F580((int)v5, v1);'
        with self.assertRaises(ValueError):
            relay.host_fields(enumerate(lines))

    def test_short_real_is_not_a_binary16(self):
        self.assertEqual(precision.word(1), 0x3800)
        self.assertEqual(precision.value(0x3800), 1)
        self.assertEqual(precision.word(0.1), 0x1CCC)
        self.assertEqual(precision.value(0x1CCC), 0.0999755859375)
        self.assertEqual(precision.value(precision.word(4.05)), 4.048828125)

    def test_positive_exponent_boundary_collides_with_zero(self):
        self.assertEqual(precision.word(2**-7), 0)
        self.assertEqual(precision.word(-(2**-7)), 0x8000)
        self.assertEqual(precision.word(-(2**-8)), 0)
        self.assertEqual(precision.value(0x8000), -(2**-7))
        self.assertEqual(precision.value(0), 0)

    def test_overflow_example_not_saturated(self):
        self.assertEqual(precision.word(511.875), 0x7FFF)
        self.assertEqual(precision.word(512), 0x8000)
        with self.assertRaises(ValueError):
            precision.value(65536)

    def test_truncation_changes_expiry_at_full_value(self):
        u = single(0.4666667)
        recovered = precision.value(precision.word(u))
        self.assertEqual(recovered, 0.466552734375)
        self.assertFalse(receiver.elapsed(1, 0, u, u)[0])
        self.assertTrue(receiver.elapsed(1, 0, u, recovered)[0])

    def test_locality_does_not_follow_equal_keys_when_replay_or_missing(self):
        self.assertFalse(filters.test(0, False, 0, False, False, 1, 0, True))
        self.assertTrue(filters.test(0, False, 0, True, False, 1, 0, True))
        self.assertFalse(filters.test(0, True, 2, True, False, 1, 0, True))

    def test_shift_then_filter_even_if_following_insert_rejected(self):
        self.assertEqual(filters.turn('Game', 0, 0), (0xA26335, 8, 1003))
        self.assertEqual(filters.turn('Game', 0, 1), (None, None, None))
        self.assertEqual(filters.enqueue('Game', True, False, True), (False, False))
        self.assertEqual(filters.enqueue('Game', True, True, True), (True, True))
        self.assertEqual(filters.enqueue('GamePlayGround', True, True, True), (False, False))

    def test_practice_shift_uses_origin_not_target(self):
        self.assertEqual(filters.turn('GamePractice', 128, 1), (0x98ABA0, 0, 1003))
        self.assertEqual(filters.turn('GamePractice', 0, 1), (0x98ABBC, 0, -1))
        self.assertEqual(filters.turn('GamePlayGround', 128, 0), (0x97AAD6, 8, -1))


class LocalQueues(TestCase):
    def test_source_expression_type_determines_byte_offset(self):
        self.assertEqual(queue.actual(' **((_DWORD **)this + 314),'), 'P+0')
        self.assertEqual(queue.actual('*(this + 314),'), 'C+314')
        self.assertEqual(queue.actual('*((_DWORD *)this + 314));'), 'C+1256')
        self.assertEqual(queue.actual('*((float *)this + 412),'), 'C+1648')
        with self.assertRaises(ValueError):
            queue.actual('other')

    def test_four_float_slots_in_stack_order(self):
        code = []
        for i, x in enumerate((0x48, 0x70, 0x74, 0x78)):
            code.extend(
                [
                    (i * 4, 'mov', f'eax, local{i}'),
                    (i * 4 + 1, 'push', 'ecx'),
                    (i * 4 + 2, 'fld', f'dword ptr [eax + {x:#x}]'),
                    (i * 4 + 3, 'fstp', 'dword ptr [esp]'),
                ]
            )
        pos, stack = court_queue.stack_loads(code, 0, [f'local{i}' for i in range(4)])
        self.assertEqual(pos, 16)
        self.assertEqual(stack, [(120, 4, 14), (116, 4, 10), (112, 4, 6), (72, 4, 2)])
        code[2] = (2, 'fld', 'dword ptr [eax + 0x4c]')
        with self.assertRaises(ValueError):
            court_queue.stack_loads(code, 0, ['local0'])

    def test_pointer_to_record_is_not_the_record_itself(self):
        code = [
            (0, 'lea', 'ecx, [ebp - 0x10]'),
            (1, 'call', '0x54b890'),
            (2, 'mov', 'dword ptr [ebp - 0x40], eax'),
            (3, 'mov', 'eax, dword ptr [ebp - 0x40]'),
            (4, 'movzx', 'ecx, byte ptr [eax + 0x18]'),
            (5, 'push', 'ecx'),
        ]
        i, pointers = court_queue.pointer_slots(code, 0)
        self.assertEqual((i, pointers), (3, ['dword ptr [ebp - 0x40]']))
        self.assertEqual(court_queue.stack_loads(code, i, pointers), (6, [(24, 1, 4)]))
        with self.assertRaises(ValueError):
            court_queue.pointer_slots(code[:3] + code, 0)

    def test_final_write_overrides_earlier_history_value(self):
        code = [
            (1, 'mov', 'dl, byte ptr [eax + 0x5e5]'),
            (2, 'mov', 'byte ptr [ebp - 0xac], dl'),
            (3, 'fld', 'dword ptr [eax + 0x670]'),
            (4, 'fstp', 'dword ptr [ebp - 0xa8]'),
            (5, 'fldz', ''),
            (6, 'fstp', 'dword ptr [ebp - 0xa8]'),
        ]
        self.assertEqual(records.stores(code, 0xAC), {0: (1509, 1, 1, 2), 4: (None, 4, 5, 6)})
        self.assertEqual(records.stores(code[:4], 0xAC)[4], (1648, 4, 3, 4))
        self.assertEqual(records.stores(code, 0x100), {})

    def test_stores_need_adjacent_matching_register(self):
        with self.assertRaises(ValueError):
            records.stores(
                [(1, 'mov', 'dl, byte ptr [eax + 0x5e5]'), (2, 'mov', 'byte ptr [ebp - 0xac], al')], 0xAC
            )


class ReturnToPlay(TestCase):
    def test_direction_order_and_no_random_fallback(self):
        self.assertEqual(finish.select(True, {3, 7}), 7)
        self.assertEqual(finish.select(True, {3, 6}), 3)
        self.assertIsNone(finish.select(True, set()))
        self.assertIsNone(finish.select(False, {7}))

    def test_receive_sub_four_is_exempt_even_for_owner(self):
        for moving, expected in ((False, (1, 19, 99, 1)), (True, (2, 25, 108, None))):
            self.assertEqual(finish.finish(7, 4, 1, moving, 10)[2:], expected)
            self.assertEqual(finish.finish(7, 1, 2, moving, 10)[2:], expected)
        self.assertEqual(finish.finish(7, 1, 1, True, 10)[2:4], (2, 10))
        self.assertEqual(finish.finish(7, 1, 1, False, 10)[2:4], (1, 1))

    def test_group_24_moving_skips_initial_copy(self):
        self.assertFalse(finish.finish(24, 8, 1, True, 10).before)
        self.assertTrue(finish.finish(9, 8, 1, True, 10).before)
        self.assertEqual(finish.finish(24, 8, 1, False, 10).mode, 0)
        self.assertEqual(finish.finish(9, 8, 1, False, 10).mode, 1)

    def test_only_a_run_of_eight_group_nine_numbers_resets_pending(self):
        self.assertEqual(
            [n for n in range(256) if finish.finish(9, n, 1, True, 10).reset], list(range(186, 194))
        )
        with self.assertRaises(ValueError):
            finish.finish(1, 1, 1, False, 10)

    def test_run_choice_can_be_overridden_inside_v108(self):
        self.assertEqual(finish.move(7, 1, 1, 5, 10), (1, 6, 0x4DB3D1, 1))
        self.assertEqual(finish.move(24, 2, 1, 2, 25), (1, 19, 0x4DB414, 1))
        self.assertEqual(finish.move(7, 1, 2, 5, 10), (2, 10, 0x4DB9DC, 0))

    def test_range_to_sender_and_range_to_reference_have_separate_equality_rules(self):
        self.assertIsNone(support.radius(neighbor(8, 1), 0, 5))
        self.assertEqual(support.radius(8, neighbor(6.25, -1), 5), single(1.8))
        self.assertEqual(support.radius(8, 6.25, 5), 3)
        self.assertEqual(support.radius(8, 6.25, 1), 2.5)

    def test_sub_nineteen_blocks_announcement_not_bonus(self):
        self.assertEqual(
            support.bonus(False, True, True, True, 19, True), support.Bonus(0x519D28, 0x519DC2, 1, True, None)
        )
        self.assertEqual(
            support.bonus(False, False, True, True, 1, True),
            support.Bonus(0x519C46, 0x519CDE, 2, True, 0x519CD6),
        )
        self.assertIsNone(support.bonus(False, True, True, True, 1, False).send)

    def test_old_bonus_can_set_mark_without_new_store(self):
        for narrow, found in ((True, True), (False, False)):
            self.assertEqual(
                support.bonus(narrow, True, found, True, 1, True, old=2),
                support.Bonus(None, None, 2, True, None),
            )
        self.assertFalse(support.bonus(False, True, True, False, 1, True).mark)

    def test_counters_differ_for_two_ends(self):
        self.assertEqual(support.increments(True, False, 1), (607, 608))
        self.assertEqual(support.increments(True, True, 0), (607,))
        self.assertEqual(support.increments(False, True, 1), (604,))
        self.assertEqual(support.increments(False, False, 1), ())


class FastDribble(TestCase):
    def test_short_equality_and_next_binary32(self):
        state = dribble.Timers(1, 0, 1, 0, 0, 0)
        self.assertEqual(dribble.tick(state, False, 0.3).short, single(0.3))
        self.assertEqual(dribble.tick(state, False, neighbor(0.3, 1))[2:4], (0, 0))

    def test_one_second_reset_also_clears_newer_short_flag(self):
        state = dribble.Timers(2, 0.875, 1, 0, 7, 1.875)
        at = dribble.tick(state, True, 0.125)
        self.assertEqual(at, (2, 1, 1, 0.125, 7, 2))
        self.assertEqual(dribble.tick(at, True, 0.125), (0, 0, 0, 0, 0, 0))
        self.assertEqual(dribble.tick(at, False, 0.125), (0, 0, 0, 0, 7, 2))

    def test_s62_last_in_priority_order(self):
        self.assertEqual(dribble.priority(1, 1, 1, 1, 0, 1), 0x4BA640)
        self.assertEqual(dribble.priority(0, 0, 1, 1, 0, 1), 0x4B3310)
        self.assertEqual(dribble.priority(0, 0, 0, 1, 0, 1), 0x4A1420)
        self.assertEqual(dribble.priority(0, 0, 0, 1, 1, 1), 0x5458D0)
        self.assertIsNone(dribble.priority(0, 0, 0, 1, 1, 0))

    def test_mixed_float_and_double_bounds(self):
        self.assertLess(single(2.425), 2.425)
        self.assertEqual([dribble.zone(neighbor(2.425, i)) for i in (-1, 0, 1)], [6, 6, 8])
        self.assertEqual([dribble.zone(neighbor(6.25, i)) for i in (-1, 0, 1)], [8, 8, 12])

    def test_gates_before_consuming_f(self):
        self.assertEqual(dribble.quick(pending=11), (False, '1524'))
        self.assertEqual(dribble.quick(mask=512), (False, '1400'))
        self.assertEqual(dribble.quick(character=0, mask=512), (True, '5217E0'))
        self.assertEqual(dribble.quick(direction=False), (False, 'v83'))

    def test_gates_after_consuming_f(self):
        self.assertEqual(dribble.quick(area=12), (True, '1580'))
        self.assertEqual(dribble.quick(position=5), (True, '1428'))
        self.assertEqual(dribble.quick(bonus=2), (True, '5217E0'))

    def test_dribble_numbers_are_unsigned_and_case_two_is_special(self):
        self.assertEqual(dribble.drive(135, 1, 1, 0, 0), (2, 3, 1, 176))
        self.assertEqual(dribble.drive(135, -1, 1, 0, 0), (2, 4, 2, 177))
        self.assertEqual(dribble.drive(180, 0, 1, 0, 0), (3, 4, 2, 175))
        self.assertEqual(dribble.drive(90, 1, 1, 0, 0), (4, 3, 1, 174))

    def test_only_one_role_mode_combination_replaces_sign(self):
        self.assertEqual(dribble.drive(90, -1, 0, 1026, 0)[-1], 174)
        self.assertEqual(dribble.drive(90, -1, 1, 1026, 0)[-1], 175)
        self.assertEqual(dribble.drive(90, -1, 0, 1024, 0)[-1], 175)


def marker(name, fraction):
    return SimpleNamespace(name=name, fraction=fraction)


def sample_clip(index, *events, name='S'):
    return Clip('test', index, 0, name, b'', 30, 4, b'', events)


class Playback(TestCase):
    def test_first_match_does_not_probe_next_duplicate_on_miss(self):
        a = sample_clip(0)
        b = sample_clip(1, marker('In', 0.5))
        groups = [(1, [a, b])]
        self.assertEqual(playback.query(groups, 1, 'S', 'In'), (None, None))
        self.assertIs(playback.active(groups, 1, 'S'), b)

    def test_miss_does_not_skip_next_matching_group(self):
        a = sample_clip(0, marker('In', 0.25), name='s')
        b = sample_clip(1, marker('In', 0.5))
        groups = [(0, [b]), (1, [a, sample_clip(2)]), (1, [b]), (1, [])]
        self.assertEqual(playback.query(groups, 1, 'S', 'In'), (b, 2 / 30))
        self.assertIsNone(playback.active(groups, 1, 'S'))

    def test_true_zero_has_a_source(self):
        a = sample_clip(0, marker('In', 0), marker('In', 0.5))
        b = sample_clip(1, marker('In', 0.25))
        self.assertEqual(playback.query([(0, [a, b])], 0, 'S', 'In'), (a, 0))

    def test_end_does_not_require_a_marker(self):
        a = sample_clip(0)
        self.assertEqual(playback.query([(1, [a])], 1, 'S', 'AnimEnd'), (a, 4 / 30))

    def test_jump_table_selection_is_bounded(self):
        self.assertEqual(playback.branch(None, 1, 1, ()), 0x535762)
        self.assertEqual(playback.branch(None, 2, 25, ()), 0x535853)
        self.assertEqual(playback.branch(None, 9, 122, {122}), 0x5354CA)
        self.assertEqual(playback.branch(None, 9, 51, {122}), 0x535593)
        with self.assertRaises(ValueError):
            playback.branch(None, 7, 4, ())


class NoticeWindow(TestCase):
    def setUp(self):
        self.events = (marker('In', 0.5), marker('Sn', 0.75))
        self.w = notices.window(4, 30, 1, 0.1, 0, True)

    def test_empty_or_mismatched_slot_zeroes_transition(self):
        self.assertEqual(self.w, (0, 0, 0, 7.5, 0.75))
        self.assertEqual(notices.window(4, 30, 1, 0.1, 1, False), self.w)
        self.assertEqual(notices.window(4, 30, 1, 0, 1, True), self.w)

    def test_preceding_slope_is_independent_of_speed(self):
        w = notices.window(4, 30, 2, 0.125, True, True)
        self.assertEqual(w, (0.125, -0.25, 2, 15, 0.75))

    def test_nonpositive_multipliers_and_other_arms_out_of_scope(self):
        for n, s, t in [(1, 1, 0.1), (4, 0, 0), (4, 1, -1)]:
            with self.assertRaises(ValueError):
                notices.window(n, 30, s, t, True, True)

    def test_no_positive_time_in_negative_part(self):
        w = notices.window(4, 30, 1, 0.125, True, True)
        t = notices.advance(w, w.start, 0.0625, self.events)
        self.assertEqual(t, (-0.25, -0.125, 0, -0.125, False, ()))

    def test_negative_crossing_keeps_original_old_value(self):
        w = notices.window(4, 30, 1, 0.125, True, True)
        e = [marker('zero', 0)]
        self.assertEqual(notices.advance(w, w.start, 0.125, e).notices, ('zero',))
        self.assertEqual(notices.advance(w, 0, 0.0625, e).notices, ())

    def test_only_unused_time_is_applied_to_positive_phase(self):
        w = notices.window(4, 30, 1, 0.125, True, True)
        t = notices.advance(w, w.start, 0.1875, self.events)
        self.assertEqual(t, (-0.25, 0.125, 0.0625, 0.46875, False, ()))

    def test_prefix_skip_then_first_break_even_if_later_smaller(self):
        ev = [marker(str(i), v) for i, v in enumerate((0.5, 0.625, 0.25, 0.875, 0.75))]
        self.assertEqual(notices.crossed(ev, 0.5, 0.75), ('1', '2'))
        self.assertEqual(notices.crossed(ev, 0.25, 0.5, 0.25), ('1', '2'))

    def test_equal_markers_are_in_file_order(self):
        self.assertEqual(notices.crossed([marker('Y', 0.5), marker('X', 0.5)], 0, 0.5), ('Y', 'X'))

    def test_reaches_threshold_before_full_duration(self):
        (t,) = notices.trace(self.w, 0.125, self.events)
        self.assertEqual(t.notices, ('In', 'Sn', 'AnimEnd'))
        self.assertEqual(t.probe, 0.9375)
        self.assertLess(0.125, 4 / 30)

    def test_scan_precedes_clamp(self):
        t = notices.advance(self.w, 0.5, 0.0625, [marker('late', 0.875)])
        self.assertEqual(t.notices, ('late', 'AnimEnd'))

    def test_silencing_does_not_move_the_threshold(self):
        t = notices.advance(self.w, 0, 0.125, self.events, silent=True)
        self.assertTrue(t.end)
        self.assertFalse(t.notices)

    def test_previous_changes_both_rounds(self):
        w = notices.window(4, 30, 1, 0.1, 1, True)
        self.assertEqual(
            [t.notices for t in notices.trace(w, 0.0625, self.events)], [(), (), ('In',), ('Sn', 'AnimEnd')]
        )
