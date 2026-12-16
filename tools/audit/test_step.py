"""Movement witnesses using only synthetic inputs. No PAK, executable, disassembler or network."""

from itertools import product
from math import pi
from types import SimpleNamespace
from unittest import TestCase
from xml.etree.ElementTree import fromstring

import court_queue
import step_apply as apply
import step_bounce as bounce
import step_bounds as bounds
import step_clips as clips
import step_contact as contact
import step_dash as dash
import step_dispatch as dispatch
import step_drop as drop
import step_energy as energy
import step_example as example
import step_frame as frame
import step_heading as heading
import step_keys as keys
import step_meter as meter
import step_odds as odds
import step_rate as rate
import step_receive as receive
import step_relay as relay
import step_render as render
import step_result as result
import step_spatial as spatial
import step_speed as speed
import step_start as start
import step_tick as tick
import step_turn as turn
from assets import INVERT, Scan
from client import single
from passing_example import positions
from passing_finish import finish, select
from passing_inputs import extras
from passing_notices import window
from passing_ranges import neighbor
from passing_skills import draw
from passing_skills import test_limit as compare_draw
from step_dash import Dash
from step_energy import Energy
from step_relay import Recent
from step_render import Visual
from step_spatial import ZERO
from step_speed import Stats
from timelines import Clip, Event

FIELDS = (13, 14, 15, 16, 22, 21)
RUN = (2, 16)
STAND = (1, 14)
X = (1, 0, 0)
Z = (0, 0, 1)
RECT = bounds.Rect(7.5, single(9.8), -7.5, single(-9.8))


def marker(at, name='SnBounce'):
    return Event(name.encode('ascii'), name, single(at))


def clip(frames, at, index=0):
    return Clip('sample', index, 0, 'move', b'', 30, frames, b'', (marker(at),))


class Schedule(TestCase):
    def test_logic_actor_and_ball_precede_global_actor_visit(self):
        self.assertEqual(
            [row[5] for row in frame.ORDER],
            [0xA15760, 0xA179A0, 0x484EC0, 0x480B30, 0x5E1E40, None, 0xB39150, 0x919710],
        )
        self.assertEqual([row[1] for row in frame.ORDER if row[3] == 23], [136, None])

    def test_timer_difference_is_unsigned_and_stored_before_scaling(self):
        self.assertEqual(frame.seconds(2**32 - 1), 4294967.5)
        self.assertEqual(frame.seconds(125, 2), 0.25)
        self.assertNotEqual(frame.seconds(5), single(0.005))
        for n in (-1, 2**32):
            with self.assertRaises(ValueError):
                frame.seconds(n)

    def test_pause_wins_over_scale(self):
        dt = frame.seconds(125, 0.5, paused=True)
        self.assertEqual(dt, 0)
        self.assertEqual(frame.visit(True, dt, 0, 0, 0, 0), (False,) * 3)

    def test_no_visit_for_missing_item_or_nonpositive_step(self):
        for present, dt in ((False, 1), (True, -0.125), (True, 0)):
            self.assertEqual(frame.visit(present, dt, 1, 0, 64, 1), (False,) * 3)

    def test_v23_can_run_without_consuming_any_records(self):
        self.assertEqual(frame.visit(True, 1, 0, 1, 0, 0), (True, False, False))
        self.assertEqual(frame.visit(True, 1, 1, 1, 0, 0), (True, True, False))
        self.assertEqual(frame.visit(True, 1, 0, 0, 0, 0), (True, True, True))

    def test_mode_64_blocks_both_dynamic_paths_until_ready(self):
        for alt in (False, True):
            self.assertEqual(frame.visit(True, 1, alt, 0, 64, 0), (True, False, False))
            self.assertEqual(frame.visit(True, 1, alt, 0, 64, 1), (True, True, not alt))

    def test_player_block_skips_only_the_running_collision_in_this_switch(self):
        self.assertEqual(tick.order(1, True, 2, 1), (1, 0, '487E10', '486D40', 1))
        self.assertEqual(tick.order(2, True, 2, 1), (0, 1, '', '486D40', 1))
        self.assertEqual(tick.order(2, False, 1, 1), (0, 1, '48F5C0', '486D40', 0))

    def test_late_reader_is_not_the_inner_start_test(self):
        self.assertEqual([p for p in range(16) if tick.order(2, False, 2, p)[4]], [1, 4, 5])
        self.assertEqual(dash.press(4, 2, True, True, False, Energy(3, 3)), '未問')

    def test_elapsed_double_add_can_cross_on_either_side(self):
        self.assertEqual(tick.elapsed(0.375, 0.125, True, True, 0, True, 1, 2), (0, True, 0.125, False, False))
        self.assertEqual(tick.elapsed(0.25, 0.125, True, True, 0, True, 1, 2), (0.375, False, 0, True, True))
        self.assertEqual(tick.elapsed(0, 0.6, True, True, 0, True, 1, 1), (0, True, 0, True, True))

    def test_secondary_expiry_without_call(self):
        for phase, group in ((2, 2), (1, 4)):
            t = tick.elapsed(0.25, 0.125, True, True, 0, True, phase, group)
            self.assertEqual(t[2:], (0, True, False))

    def test_nonlocal_or_disabled_timer(self):
        self.assertEqual(tick.elapsed(0.5, 1, True, True, 0, False, 1, 2), (0.5, False, 0.5, False, False))
        self.assertEqual(tick.elapsed(0, 0.125, True, True, 1, True, 1, 2).left, 0.125)
        self.assertEqual(tick.plus_time(0.75, 1, False), (0.75, False))


class Input(TestCase):
    def test_all_eight_orders_of_orthogonal_pair(self):
        for a, b, n in ((3, 5, 7), (3, 6, 8), (4, 5, 9), (4, 6, 10)):
            for first, second in ((a, b), (b, a)):
                clear, events, held = keys.transition({first}, second, True)
                self.assertEqual((clear, events, held), ((), (n,), {a, b, n}))
                self.assertEqual(keys.transition(held, first, False), ((n,), (second,), {second}))
                self.assertEqual(held, {a, b, n})

    def test_three_directions_restore_all_but_poll_prefers_up(self):
        _, events, held = keys.transition({4, 3}, 5, True)
        self.assertEqual(events, (7,))
        clear, events, held = keys.transition(held, 5, False)
        self.assertEqual((clear, events), ((7,), (3, 4)))
        self.assertEqual(select(True, held), 3)
        self.assertIsNone(select(False, held))

    def test_release_clears_two_diagonals_but_preserves_unrelated_one(self):
        original = {3, 4, 5, 6, 7, 8, 9}
        clear, events, held = keys.transition(original, 3, False)
        self.assertEqual((clear, events, held), ((7, 8), (5, 6, 4), {4, 5, 6, 9}))
        self.assertEqual(select(True, held), 9)

    def test_opposite_axis_prevents_release_event(self):
        self.assertEqual(keys.transition({3, 4}, 4, False), ((), (3,), {3}))
        self.assertEqual(keys.transition({3}, 3, False), ((), (-3,), set()))

    def test_space_does_not_restore_directions_or_affect_diagonals(self):
        a = {3, 5, 7}
        self.assertEqual(keys.transition(a, 43, True), ((), (43,), a | {43}))
        self.assertEqual(keys.transition(a | {43}, 43, False), ((), (-43,), a))
        self.assertIsNone(select(True, {43}))

    def test_diagonal_is_not_a_physical_key(self):
        with self.assertRaises(ValueError):
            keys.transition((), 7, True)

    def test_raw_183_releases_all_axes_once_strictly_after_threshold(self):
        elapsed, latched, calls = keys.held_183(0.2, False, 0.1)
        self.assertEqual((elapsed, latched, calls), (single(0.3), False, ()))
        elapsed, latched, calls = keys.held_183(elapsed, latched, 0.1)
        self.assertTrue(latched)
        self.assertEqual(calls, (-3, -4, -5, -6, -7, -8, -9, -10))
        self.assertEqual(keys.held_183(elapsed, latched, 0.1), (0.5, True, ()))

    def test_phase_four_excludes_diagonal_and_release(self):
        self.assertEqual(dispatch.route(4, 6, True), 0x4D6FCE)
        self.assertIsNone(dispatch.route(4, 7, True))
        self.assertEqual(dispatch.route(4, 43, True), 0x4D700D)
        self.assertIsNone(dispatch.route(4, 6, False))

    def test_release_only_phases_have_different_paths(self):
        for phase in (6, 8, 9, 10):
            self.assertIsNone(dispatch.route(phase, 5, True))
            self.assertEqual(dispatch.route(phase, 5, False), 0x4D77DB if phase == 6 else 0x4D777C)
            self.assertEqual(dispatch.handler(dispatch.route(phase, 43, False)), 0x4841A0)

    def test_pending_blocks_phase_one_down_but_not_release(self):
        for n in (42, 43):
            self.assertIsNone(dispatch.route(1, 3, True, n))
            self.assertEqual(dispatch.route(5, 3, True, n), 0x4D70A9)
            self.assertEqual(dispatch.route(1, 43, False, n), 0x4D77FC)

    def test_release_and_press_have_different_outer_gates(self):
        self.assertEqual(dispatch.gates(1, 3, 0, 1, 1, 0, 0), (0, 0, None, 1, 0x4CA840))
        self.assertEqual(dispatch.gates(1, 3, 0, 1, 0, 1, 0), (1, 1, None, 0, None))
        self.assertEqual(dispatch.gates(1, 7, 0, 1, 0, 0, 0), (1, 0, 0x4C9010, 1, 0x4CA840))
        self.assertEqual(dispatch.gates(1, 43, 0, 1, 0, 0, 0), (1, 0, 0x4CCB80, 1, 0x4841A0))

    def test_replay_or_missing_player_skips_both(self):
        for replay, player in ((1, 1), (0, 0)):
            self.assertEqual(dispatch.gates(5, 4, replay, player, 0, 0, 0), (0, 0, None, 0, None))

    def test_43_can_clear_input_or_character_byte(self):
        self.assertEqual(dispatch.space(1, True, 1), (True, True, False))
        self.assertEqual(dispatch.space(1, True, 0), (True, False, True))
        for k, local in ((1, False), (2, True)):
            self.assertEqual(dispatch.space(k, local, 1), (False,) * 3)


class Facing(TestCase):
    def test_view_lookup_selection_does_not_force_a_team(self):
        self.assertEqual(heading.initial(1, 0, 0, 1, None), ('580850', 1, 1))
        self.assertEqual(heading.initial(0, 1, 2, 2, 1), ('580850', 2, 0))
        self.assertEqual(heading.initial(0, 1, 1, 2, 0), ('5807F0', 1, 1))
        self.assertEqual(heading.initial(0, 0, 0, 0, 1), ('5807F0', 1, 1))

    def test_base_rotations_and_mirror(self):
        def units(view, k, side):
            return [heading.heading(n, view, 1, k, side) for n in range(3, 11)]

        self.assertEqual(units(2, 2, 1), [6, 2, 4, 0, 5, 7, 3, 1])
        self.assertEqual(units(2, 2, 0), [2, 6, 0, 4, 1, 3, 7, 5])
        self.assertEqual(units(6, 0, 0), [0, 4, 6, 2, 7, 1, 5, 3])
        self.assertEqual(units(8, 0, 2), units(1, 0, 0))

    def test_only_up_in_branch_six_differs(self):
        different = set()
        for n, v, kind, k, side in product(range(3, 11), range(1, 13), range(2), range(3), range(3)):
            a, b = [heading.heading(n, v, kind, k, side, slot) for slot in (79, 80)]
            if a != b:
                different.add((n, v, kind, a, b))
        self.assertEqual(different, {(3, 2, 0, 0, 6), (3, 4, 0, 0, 6)})

    def test_unwritten_is_not_zero(self):
        for slot in (79, 80):
            self.assertIsNone(heading.heading(3, 7, 1, 2, 1, slot))
            self.assertIsNone(heading.heading(43, 1, 1, 2, 1, slot))
            self.assertEqual(heading.heading(6, 1, 1, 2, 1, slot), 0)
        with self.assertRaises(ValueError):
            heading.heading(3, 2, 0, 2, 1, 83)

    def test_rotation_uses_stored_float_angle(self):
        self.assertEqual(heading.vector(0), (0, 0, -1))
        x, y, z = heading.vector(4)
        self.assertGreater(x, 0)
        self.assertLess(x, 1e-7)
        self.assertEqual((y, z), (0, 1))
        self.assertEqual(heading.vector(6)[0], 1)
        self.assertEqual(heading.vector(2)[0], -1)

    def test_seven_buckets_at_float_neighbors(self):
        for boundary, expected in ((pi / 8, [0, 0, 1]), (3 * pi / 8, [1, 2, 2]), (5 * pi / 8, [2, 3, 3])):
            values = [neighbor(boundary, i) for i in (-1, 0, 1)]
            self.assertEqual([turn.classify(v, 0)[1] for v in values], expected)
            self.assertEqual([turn.classify(0, v)[1] for v in values], [n + 3 if n else 0 for n in expected])

    def test_wrap_order_is_not_the_display_order(self):
        for v in (pi, -pi):
            self.assertEqual(turn.classify(v, 0), (single(pi), 3))
            self.assertEqual(spatial.rotation(0, v, 1, 0.125), (-single(pi), -0.125))
        self.assertEqual(turn.classify(2 * pi, 0), (0, 0))
        with self.assertRaises(ValueError):
            turn.classify(100, 0)

    def test_pivot_takes_second_table_only_in_mode_three(self):
        for mode in (0, 1, 2):
            self.assertEqual([turn.pivot(i, mode) for i in range(7)], [17, 5, 6, 8, 1, 2, 4])
        self.assertEqual([turn.pivot(i, 3) for i in range(7)], [18, 21, 19, 20, 22, 23, 20])
        with self.assertRaises(ValueError):
            turn.pivot(7, 3)


class StartStop(TestCase):
    def test_movement_and_later_acceptance_exclude_different_lists(self):
        self.assertFalse(start.movable(1, 26))
        self.assertFalse(start.movable(4, 20))
        for n in (18, 19, 40):
            self.assertTrue(start.movable(4, n))
            self.assertEqual(apply.apply(4, n, 1, 2, 1, *RUN)[0], '略過')
            self.assertEqual(apply.apply(4, n, 1, 2, 1, *RUN, busy=True)[0], '套用')

    def test_independent_start_blocks(self):
        for group in (1, 2, 4, 32):
            self.assertTrue(start.movable(group, 1))
            self.assertFalse(start.movable(group, 1, locked=True))
            self.assertFalse(start.movable(group, 1, accelerated=True))

    def test_undefined_side_depends_on_pairing(self):
        self.assertEqual(start.start(4, True, 0), (0x4CA3F3, 15, False))
        self.assertEqual(start.start(4, True, 0, paired=True), (0x4CA229, 16, True))
        self.assertEqual(start.start(4, True, 1, paired=True, armed=True), (0x4CA2EF, None, False))
        self.assertEqual(start.start(4, True, 2, armed=True).no, 16)

    def test_runner_uses_position_zero_exception(self):
        self.assertEqual(start.start(0, False, 1, role=2).no, 33)
        self.assertEqual(start.start(4, True, 2, role=2).no, 25)
        with self.assertRaises(ValueError):
            start.start(4, True, 2, role=3)

    def test_hand_classifies_both_normal_and_sprint_pairs(self):
        self.assertEqual(extras(4, True), FIELDS)
        self.assertEqual([start.hand(1, n, FIELDS) for n in (4, 5, 13, 14)], [1, 2, 1, 2])
        self.assertEqual([start.hand(2, n, FIELDS) for n in FIELDS], [0, 0, 1, 2, 1, 2])
        self.assertEqual(start.hand(2, 25, FIELDS, 1), 0)
        self.assertEqual(start.hand(7, 10, FIELDS, 0), 2)
        self.assertEqual(start.hand(7, 10, FIELDS, 1), 1)

    def test_proposal_and_stored_number_can_differ(self):
        self.assertEqual(start.stop(*RUN, 1, FIELDS, 1), (14, True, True, 1, 13))
        self.assertEqual(start.stop(32, 16, 1, FIELDS, 2), (13, True, True, 1, 14))
        self.assertEqual(start.stop(2, 21, 1, FIELDS, 0), (13, True, False, 2, 21))

    def test_no_stand_write_on_group_51_or_while_accelerated(self):
        self.assertEqual(start.stop(51, 16, 1, FIELDS, 2), (13, False, False, 51, 16))
        self.assertEqual(start.stop(*RUN, 1, FIELDS, 2, True), (None, False, False, *RUN))
        self.assertEqual(start.stop(*RUN, 2, FIELDS, 2)[3:], (1, 24))
        self.assertEqual(start.stop(*RUN, 3, FIELDS, 2)[3:], (1, 19))

    def test_prewrite_on_catch_changes_which_gate_is_reached(self):
        request = finish(7, 10, 1, True, 16)
        self.assertTrue(request.before)
        self.assertEqual((request.state, request.no), RUN)
        self.assertEqual(apply.apply(7, 10, 1, 2, 1, *RUN), ('排入', 0x4DB72E, None, None))
        self.assertEqual(apply.apply(*RUN, 1, 2, 1, *RUN), ('套用', 0x4DB9DC, *RUN))

    def test_phase_override_precedes_hold_and_deferral(self):
        self.assertEqual(apply.apply(4, 5, 1, 1, 5, *RUN)[2:], (1, 6))
        self.assertEqual(apply.apply(7, 10, 2, 1, 2, *RUN)[2:], (1, 19))
        self.assertEqual(apply.apply(7, 10, 2, 2, 2, *RUN)[0], '排入')

    def test_only_certain_numbers_queue_in_26_and_28(self):
        for g, n, outcome in ((26, 13, '排入'), (26, 15, '套用'), (28, 7, '套用'), (28, 8, '排入')):
            self.assertEqual(apply.apply(g, n, 1, 2, 1, *RUN)[0], outcome)

    def test_deferred_zero_is_kept_but_ordinary_state_beats_expiry(self):
        self.assertEqual(apply.deferred(7, 0.25, 0.25), (0, '保留'))
        self.assertEqual(apply.deferred(7, 0, 0.25), (-0.25, '移除'))
        self.assertEqual(apply.deferred(2, 0, 0.25), (-0.25, '套用'))

    def test_owner_repair_uses_second_style_for_unknowns(self):
        self.assertEqual([apply.repair(1, n, FIELDS) for n in (1, 9, 13, 19)], [1, 9, 13, 14])
        self.assertEqual([apply.repair(2, n, FIELDS) for n in (11, 12, 15, 22, 25)], [11, 16, 15, 22, 16])
        with self.assertRaises(ValueError):
            apply.repair(4, 1, FIELDS)

    def test_penalty_at_zero_fifty_and_above(self):
        values = [apply.penalty(2, 2, 16, 1, a, 1.5, FIELDS) for a in (0, 50, neighbor(50, 1))]
        self.assertEqual(values, [1.5, 1, 0])
        self.assertEqual(apply.penalty(2, 1, 14, 1, 25, 0.25, FIELDS), 0)

    def test_sprint_excludes_penalty_only_for_group_two(self):
        for n in (21, 22, 38, 39):
            self.assertEqual(apply.penalty(2, 2, n, 1, 75, 1, FIELDS), 1)
            self.assertEqual(apply.penalty(2, 1, n, 1, 75, 1, FIELDS), 0)
        self.assertEqual(apply.penalty(2, 2, 16, 2, 75, 1, FIELDS), 1)


class VisualRequests(TestCase):
    def test_role_and_layout_affect_j52(self):
        self.assertEqual(rate.playback(1, 2, 50, False)[-1], single(1.04))
        self.assertEqual(rate.playback(1, 1, 50, False)[-1], single(0.9568))
        self.assertEqual(rate.playback(2, 2, 50, False), rate.playback(3, 2, 50, False))
        with self.assertRaises(ValueError):
            rate.playback(4, 2, 50, False)

    def test_clamp_before_sprint(self):
        self.assertEqual(rate.playback(1, 2, 0, False)[-1], single(0.85))
        _, raw, limited, final = rate.playback(3, 2, 100, True)
        self.assertGreater(raw, limited)
        self.assertEqual(limited, single(1.22))
        self.assertEqual(final, single(limited * single(1.1)))
        self.assertGreater(final, limited)

    def test_local_v99_reset_is_strictly_below_half(self):
        self.assertEqual(rate.reset(neighbor(0.5, -1), True, 0), 0)
        self.assertEqual(rate.reset(0.5, True, 0), 0.5)
        self.assertEqual(rate.reset(0.25, False, 0), 0.25)
        self.assertEqual(rate.reset(0.25, True, 1), 0.25)

    def test_wait_starts_after_new_record_and_needs_negative_time(self):
        v, issued = render.update(Visual(), 0.25, [STAND])
        self.assertEqual((v, issued), ((-2, single(0.13), 14), ()))
        v, issued = render.update(v, 0.13, [])
        self.assertEqual((v.left, issued), (0, ()))
        v, issued = render.update(v, 0.01, [])
        self.assertEqual((v.marker, issued), (-1, (STAND,)))

    def test_stand_can_be_superseded_without_ever_issuing(self):
        v, issued = render.update(Visual(), 0.25, (STAND, RUN))
        self.assertEqual(issued, (RUN,))
        self.assertEqual(render.update(v, 0.25, [])[1], ())

    def test_expired_stand_first_even_if_new_run_waiting(self):
        prev = Visual(-2, 0.125, 14)
        self.assertEqual(render.update(prev, 0.25, [RUN])[1], (STAND, RUN))
        self.assertEqual(render.update(prev, 0.125, [RUN])[1], (RUN,))

    def test_run_marker_is_cleared_after_each_dispatch(self):
        self.assertEqual(render.update(Visual(), 0.125, (RUN, RUN))[1], (RUN, RUN))
        self.assertEqual(render.update(Visual(16), 0.125, (RUN, RUN))[1], (RUN,))

    def test_collision_and_pivot_requests_are_not_stand_delays(self):
        records = ((4, 4), (4, 4), (33, 17))
        self.assertEqual(render.update(Visual(), 0.25, records)[1], records)
        with self.assertRaises(ValueError):
            render.update(Visual(), 0.25, [(7, 10)])

    def test_ball_reference_is_three_way(self):
        self.assertEqual(
            [render.ball_link(1, n) for n in (9, 10, 11, 18, 19, 30, 31)],
            ['掛', '保留', '掛', '掛', '清', '清', '保留'],
        )
        self.assertEqual([render.ball_link(1, n) for n in (100, 101, 108, 109)], ['保留', '清', '清', '保留'])
        self.assertEqual(
            [render.ball_link(2, n) for n in (16, 25, 40, 41, 118, 120, 121)],
            ['掛', '清', '清', '掛', '清', '掛', '清'],
        )

    def test_logical_stand_and_run_are_selective(self):
        self.assertEqual(
            [n for n in range(1, 30) if clips.logic(1, n) == 0x53569A], [2, 3, 7, 8, 9, 17, 18, 26, 28, 29]
        )
        self.assertEqual([n for n in range(1, 41) if clips.logic(2, n) == 0x53578B], [2, 3])
        self.assertEqual(clips.logic(33, 23), 0x539DA5)
        self.assertNotEqual(clips.logic(33, 24), 0x539DA5)

    def test_last_clip_in_one_group_and_first_marker_within_clip(self):
        a = clip(21, 0.4)
        b = Clip('sample', 1, 0, 'move', b'', 30, 15, b'', (marker(0.5), marker(0.25)))
        idx = SimpleNamespace(get=lambda tag, name: [a, b] if tag == 'M' else [])
        rows = []
        for tag, expected in [('M', (b, 2)), ('F', (None, 0))]:
            self.assertEqual(clips.project(idx, lambda *r: rows.append(r), 2, 16, tag, 'move'), expected)
        self.assertEqual(rows[0][-3:], (2, '0.5', '0.25'))
        self.assertEqual(rows[1][-3:], (0, '', ''))


class Looping(TestCase):
    def setUp(self):
        self.w = window(4, 4, 1, 0, False, True)
        self.events = (marker(0.5),)

    def test_continuation_depends_on_both_loop_flags_and_address(self):
        self.assertEqual([p for p in product((0, 1), repeat=3) if bounce.action(*p) == '續'], [(1, 1, 1)])

    def test_end_gate_does_not_reset_progress(self):
        (t,) = bounce.cycle(self.w, 0.5, 0.25, self.events)
        self.assertEqual((t.notices, t.next, t.left), (('AnimEnd',), 0.75, 0))
        (n,) = bounce.cycle(self.w, t.next, 0.125, self.events)
        self.assertEqual((n.notices, n.next), ((), 0.875))

    def test_exact_wrap_does_not_run_zero_length_substep(self):
        (t,) = bounce.cycle(self.w, 0.75, 0.25, self.events)
        self.assertEqual((t.probe, t.notices, t.next, t.left), (1, (), 0, 0))

    def test_events_before_synthetic_end_even_on_overshoot(self):
        a, b = bounce.cycle(self.w, 0.25, 1.25, self.events)
        self.assertEqual((a.notices, a.left, a.next), (('SnBounce', 'AnimEnd'), 0.5, 0))
        self.assertEqual((b.old, b.positive, b.notices, b.next), (0, 0.5, ('SnBounce',), 0.5))

    def test_already_above_gate_keeps_late_file_event(self):
        (t,) = bounce.cycle(self.w, 0.875, 0.125, (marker(1, 'tail'),))
        self.assertEqual((t.notices, t.next), (('tail',), 0))

    def test_silent_slot_still_wraps_and_keeps_residual(self):
        parts = list(bounce.cycle(self.w, 0, 2.5, self.events, True))
        self.assertEqual([t.next for t in parts], [0, 0, 0.5])
        self.assertFalse(any(t.notices for t in parts))

    def test_negative_transition_consumes_time_before_advancing(self):
        w = window(4, 4, 1, 0.25, True, True)
        (a,) = bounce.cycle(w, w.start, 0.125, self.events)
        self.assertEqual((a.next, a.positive), (-0.125, 0))
        (b,) = bounce.cycle(w, a.next, 0.25, (marker(0),))
        self.assertEqual((b.positive, b.next, b.notices), (0.125, 0.125, ('SnBounce',)))

    def test_bounded_probe(self):
        with self.assertRaisesRegex(ValueError, 'bound'):
            list(bounce.cycle(self.w, 0, 33, ()))
        with self.assertRaisesRegex(ValueError, 'positive'):
            list(bounce.cycle(self.w, 0, 0, ()))

    def test_realistic_bounce_sequence_with_and_without_transition(self):
        for previous, expected in [(True, ([4, 10], [6], [7])), (False, ([3, 9], [6], [6]))]:
            w = window(21, 30, single(1.04), 0.1, previous, True)
            t = w.start
            sounds, ends, wraps = [], [], []
            for i in range(1, 11):
                for step in bounce.cycle(w, t, 0.125, (marker(11 / 21),)):
                    t = step.next
                    if 'SnBounce' in step.notices:
                        sounds.append(i)
                    if 'AnimEnd' in step.notices:
                        ends.append(i)
                    if step.probe >= 1:
                        wraps.append(i)
            self.assertEqual((sounds, ends, wraps), expected)


class Spatial(TestCase):
    def test_character_config_is_retained_only_for_gameplay(self):
        a, b = (Scan(lambda *_: None, gameplay=on) for on in (True, False))
        for sc in (a, b):
            sc.markup('script', 'character.bml', b'<root><posVel>6</posVel></root>'.translate(INVERT))
        self.assertEqual(a.game_config[spatial.FILE].findtext('posVel'), '6')
        self.assertEqual(b.game_config, {})
        self.assertEqual(a.refs, b.refs)

    def test_length_uses_y_but_unit_vector_rounds_the_squared_length(self):
        self.assertEqual(spatial.length((3, 4, 0)), 5)
        self.assertEqual(spatial.unit((3, 4, 0)), spatial.vec((0.6, 0.8, 0)))
        self.assertEqual(spatial.unit((single(0.0001), 0, 0)), ZERO)
        self.assertEqual(spatial.unit((neighbor(0.0001, 1), 0, 0)), X)

    def test_zero_does_not_invent_a_unit_direction(self):
        self.assertEqual(spatial.unit(ZERO), ZERO)
        self.assertEqual(spatial.degrees(X, ZERO), 90)
        self.assertEqual(spatial.degrees(X, X), 0)
        self.assertEqual(spatial.degrees(X, (-1, 0, 0)), 180)

    def test_no_implicit_acos_clamp(self):
        with self.assertRaisesRegex(ValueError, 'acos'):
            spatial.degrees((1, 1, 2), (1, 1, 2))

    def test_follow_limit_is_strict_and_does_not_normalize_each_axis_separately(self):
        self.assertEqual(spatial.follow(ZERO, (0.75, 0, 0), 6, 0.125), (False, (0.75, 0, 0)))
        limited, point = spatial.follow(ZERO, (3, 4, 0), 6, 0.125)
        self.assertTrue(limited)
        self.assertAlmostEqual(spatial.length(point), 0.75)
        self.assertEqual(point[2], 0)

    def test_nonpositive_follow_rate_goes_directly_to_target(self):
        self.assertEqual(spatial.follow(ZERO, X, 0, 0.01), (False, X))
        self.assertEqual(spatial.rotation(0, 4, 0, 0.1), (4, 4))

    def test_display_rotation_respects_old_code_and_shortest_turn(self):
        delta, angle = spatial.rotation(49152, 0, 6, 0.125)
        self.assertAlmostEqual(delta, pi / 2, places=6)
        self.assertAlmostEqual(angle, 3 * pi / 2 + 0.75, places=6)
        self.assertEqual(spatial.rotation(0, 0.5, 6, 0.125), (0.5, 0.5))

    def test_unequal_coordinates_are_not_silently_truncated(self):
        with self.assertRaises(ValueError):
            spatial.plus(X, (1, 2))
        with self.assertRaises(ValueError):
            spatial.dot(Z, (1, 2, 3, 4))


class Meter(TestCase):
    def test_non_sampling_call_returns_one_not_previous_multiplier(self):
        m = meter.Meter()
        seq = []
        for _ in range(4):
            m = meter.update(m, 1, 4, 1, False, 0.0625)
            seq.append(m.multiplier)
        self.assertEqual(seq, [1, single(1.025), 1, single(1.05)])
        self.assertEqual(m.amount, single(0.2))

    def test_layout_two_keeps_old_amount_without_sampling(self):
        old = meter.Meter(0.0625, 0.5, True, 1.125)
        self.assertEqual(meter.update(old, 2, 4, 1, False, 1), meter.Meter(0.0625, 0.5))

    def test_large_step_adds_once_and_drops_excess(self):
        m = meter.update(meter.Meter(), 1, 4, 1, False, 0.35)
        self.assertEqual((m.elapsed, m.amount, m.sample), (0, single(0.1), True))
        self.assertFalse(meter.update(m, 1, 4, 1, False, neighbor(0.1, -1)).sample)

    def test_sprint_uses_amount_but_does_not_increment(self):
        m = meter.update(meter.Meter(0, 0.5), 1, 4, 1, True, 0.1)
        self.assertEqual((m.amount, m.multiplier), (0.5, 1.125))

    def test_position_zero_beats_role(self):
        self.assertEqual({meter.profile(0, r) for r in (1, 2, 3)}, {(0.62, 1.5)})
        self.assertEqual([meter.profile(4, r)[0] for r in (1, 2, 3)], [0.25, 0.38, 0.5])

    def test_only_strictly_above_cap_sets_flag(self):
        cap = single(1.3)
        self.assertEqual(meter.limit(-1, cap), (1, False))
        self.assertEqual(meter.limit(0, cap), (0, False))
        self.assertEqual(meter.limit(cap, cap), (cap, False))
        self.assertEqual(meter.limit(neighbor(cap, 1), cap), (cap, True))

    def test_binary32_accumulation_changes_first_promotion(self):
        m = meter.Meter()
        for _ in range(11):
            m = meter.update(m, 1, 4, 1, False, 0.125)
            self.assertFalse(m.raised)
        m = meter.update(m, 1, 4, 1, False, 0.125)
        self.assertGreater(m.amount, single(1.2))
        self.assertTrue(m.raised)
        self.assertEqual(m.multiplier, single(1.3))

    def test_promotion_requires_fresh_group_and_direction(self):
        for group, n, k, local, held, flag in [
            (4, 4, 1, 1, 1, 1),
            (2, 21, 1, 1, 1, 1),
            (2, 16, 2, 1, 1, 1),
            (2, 16, 1, 0, 1, 1),
            (2, 16, 1, 1, 0, 1),
            (2, 16, 1, 1, 1, 0),
        ]:
            self.assertEqual(meter.promote(group, n, k, local, held, 4, 1, FIELDS, flag), (None, None))

    def test_promotion_recomputes_side_not_previous_role(self):
        self.assertEqual(meter.promote(*RUN, 1, True, True, 4, 1, FIELDS), (21, 2))
        self.assertEqual(meter.promote(2, 25, 1, True, True, 4, 1, FIELDS), (22, 0))
        self.assertEqual(meter.promote(2, 25, 1, True, True, 0, 2, FIELDS), (38, 0))
        self.assertEqual(meter.promote(2, 25, 1, True, True, 4, 2, FIELDS), (39, 0))


class Reserve(TestCase):
    def test_drain_rate_and_bonus_read_different_positions(self):
        self.assertEqual(energy.rates(0, 4), (1.5, single(0.4)))
        self.assertEqual(energy.rates(4, 4), (2, single(0.4)))
        self.assertEqual(energy.bonus(1, 4, True), single(0.6))
        self.assertEqual(energy.bonus(1, 0, True), 0.5)

    def test_boost_table_and_fallback(self):
        self.assertEqual([energy.bonus(r, 2, True) for r in (1, 2, 3)], [single(x) for x in (0.9, 0.45, 0.6)])
        self.assertEqual(energy.bonus(3, 7, True), 0.5)
        self.assertEqual(energy.bonus(3, 4, False), 0)

    def test_start_checks_active_then_locked_then_strict_one(self):
        self.assertEqual(energy.reason(Energy(0, 2, True, True)), '已開')
        self.assertEqual(energy.reason(Energy(0, 2, False, True)), '等候')
        self.assertEqual(energy.reason(Energy(1, 2)), '不足')
        self.assertEqual(energy.reason(Energy(neighbor(1, 1), 2)), '可開')

    def test_spending_lowers_cap_and_does_not_clamp_negative_afterwards(self):
        code, e = energy.recover(Energy(0.125, 2, True), 0.25, False, 1.5, 0.4)
        self.assertEqual((code, e.value, e.cap, e.idle), (1, -0.25, single(1.95), 0))
        self.assertEqual(energy.recover(e, 0.25, True, 1.5, 0.4)[1].value, -0.375)

    def test_space_keeps_partial_idle_timer(self):
        e = Energy(1, 2, idle=0.75)
        self.assertEqual(energy.recover(e, 1, True, 1.5, 0.4), (3, e))
        code, e = energy.recover(e, 0.25, False, 1.5, 0.4)
        self.assertEqual((code, e.idle, e.value), (3, 1, 1))
        code, e = energy.recover(e, 2, False, 1.5, 0.4)
        self.assertEqual((code, e.idle, e.value), (2, 0, single(1.4)))

    def test_unlock_uses_previous_balance_before_recovery(self):
        e = Energy(1, 2, locked=True, seconds=1, idle=1)
        code, e = energy.recover(e, 0.25, False, 1.5, 0.4)
        self.assertEqual((code, e.value, e.locked, e.seconds), (2, single(1.4), True, 1.25))
        code, e = energy.recover(e, 0.25, True, 1.5, 0.4)
        self.assertEqual((code, e.locked, e.seconds), (3, False, 0))

    def test_lock_time_equality_and_recovery_cap(self):
        e = Energy(1.875, 2, locked=True, seconds=0.75, idle=1)
        code, e = energy.recover(e, 0.25, False, 1.5, 0.4)
        self.assertEqual((code, e.value, e.locked, e.seconds), (2, 2, True, 1))


class Sprint(TestCase):
    def test_press_requires_space_and_direction_and_role_state(self):
        e = Energy(2, 2)
        for args in ((1, 2, 0, 1), (1, 2, 1, 0), (1, 4, 1, 1), (4, 1, 1, 1)):
            self.assertEqual(dash.press(*args, False, e), '未問')
        self.assertEqual(dash.press(5, 1, True, True, True, e), '返回')
        self.assertEqual(dash.press(5, 1, True, True, False, e), '可開')

    def test_release_enqueues_even_when_not_active(self):
        d = Dash(*RUN, Energy(2, 2))
        self.assertEqual(dash.release(d, 2, False), d)
        self.assertEqual(dash.release(d, 1, True), d)
        self.assertEqual(dash.release(d, 2, True), Dash(*RUN, Energy(2, 2, locked=True), (1,), (1,)))

    def test_only_first_command_acts_then_whole_batch_disappears(self):
        for pending, expected in [((0, 1), 21), ((1, 0), 16), ((8, 1), 15)]:
            d = Dash(2, 15, Energy(2, 2), pending, (1, 0))
            after, _, commands, ui, *_ = dash.late(d, False, True, 0.25)
            self.assertEqual((commands, ui), (pending, (1, 0)))
            self.assertEqual((after.no, after.pending, after.ui), (expected, (), ()))

    def test_zero_is_a_real_command_and_unknown_side_uses_first_sprint(self):
        d = Dash(*STAND, Energy(2, 2, True), (0,))
        self.assertEqual(dash.command(d, 1, 1, 1, 0, 4, FIELDS), (22, None, 2, 22))
        self.assertEqual(dash.command(d, 1, 1, 2, 2, 0, FIELDS).no, 38)
        self.assertEqual(dash.command(d, 1, 1, 2, 2, 4, FIELDS).no, 39)

    def test_return_from_sprint_can_select_run_before_stand(self):
        d = Dash(2, 21, Energy(2, 2), (1,))
        self.assertEqual(dash.command(d, True, False, 1, 2, 4, FIELDS), (16, 109, 1, 14))
        self.assertEqual(dash.command(d, True, True, 1, 2, 4, FIELDS), (16, 108, 2, 16))
        self.assertEqual(dash.command(d, False, False, 1, 2, 4, FIELDS), (16, None, 2, 16))

    def test_stop_command_ignored_unless_inactive_and_running(self):
        for group, no, active in ((1, 14, False), (2, 21, True)):
            d = Dash(group, no, Energy(2, 2, active), (1,))
            self.assertEqual(dash.command(d, True, False, 1, 2, 4, FIELDS), (None, None, group, no))

    def test_auto_stop_consumes_ui_now_and_motion_later(self):
        d = Dash(*RUN, Energy(1.375, 2))
        d, start_flag, q, ui, auto, code = dash.late(d, True, True, 0.25)
        self.assertEqual(
            (d.no, d.energy.value, q, ui, auto, code, start_flag), (21, 1, (0,), (), False, 1, '可開')
        )
        d, _, _, _, auto, _ = dash.late(d, True, True, 0.25)
        self.assertEqual((d.energy.value, auto), (0.625, False))
        d, _, q, ui, auto, code = dash.late(d, True, True, 0.25)
        self.assertEqual((q, ui, d.no, d.pending, d.ui, auto, code), ((), (1,), 21, (1,), (), True, 3))
        d, _, q, ui, *_ = dash.late(d, True, True, 0.25)
        self.assertEqual((q, ui, d.no, d.pending), ((1,), (), 16, ()))

    def test_stop_call_without_enable_flag_still_drains(self):
        d = Dash(2, 21, Energy(0.25, 1, True))
        d, _, _, _, auto, code = dash.late(d, True, True, 0.25, flag=False)
        self.assertEqual((d.energy.active, d.energy.value, d.pending, auto, code), (True, -0.125, (), True, 1))

    def test_unlock_not_seen_by_ui_until_next_call(self):
        d = Dash(*RUN, Energy(2, 2, locked=True, seconds=1))
        d, _, _, ui, *_ = dash.late(d, False, True, 0.25)
        self.assertEqual((d.ui, ui), ((0,), ()))
        d, _, _, ui, *_ = dash.late(d, False, True, 0.25)
        self.assertEqual((d.ui, ui), ((), (0,)))


class Distance(TestCase):
    def test_path_is_selected_by_number_and_personal_fields(self):
        self.assertEqual(
            [speed.path(n, FIELDS) for n in (1, 2, 3, 12, 13, 15, 21, 22)],
            ['持', None, None, '持', None, '持', '持', '持'],
        )
        self.assertIsNone(speed.path(16, extras(4, False)))
        self.assertEqual(
            [speed.path(n, FIELDS) for n in (25, 29, 32, 33, 34, 37, 38, 39, 40)],
            ['跑', '守', '守', '跑', '守', '守', '跑', '跑', '40'],
        )

    def test_dribble_and_jump_affect_different_arms(self):
        stats = Stats()

        def b(arm, s):
            return speed.factors(arm, s, 2, 0, 1)[0]

        self.assertEqual(b('持', stats), single(3.201))
        self.assertEqual(b('持', stats), b('持', stats._replace(jump=100)))
        self.assertGreater(b('持', stats._replace(dribble=51)), b('持', stats))
        for arm in ('跑', '守', '40'):
            self.assertEqual(b(arm, stats), b(arm, stats._replace(dribble=100)))
            self.assertGreater(b(arm, stats._replace(jump=41)), b(arm, stats))
        self.assertAlmostEqual(b('跑', stats) - b('守', stats), 0.02, places=6)

    def test_extra_is_outside_meter_inside_layout_scale(self):
        step = speed.move(ZERO, (2, 0, 0), 0.125, '持', Stats(extra=0.5), 1, 0, 1.25)
        self.assertEqual(step.direction, X)
        self.assertEqual(step.first, (single(0.400125), 0, 0))
        self.assertEqual(step.weighted, (single(single(0.400125) * 1.25), 0, 0))
        self.assertEqual(step.extra, (0.0625, 0, 0))
        self.assertEqual(step.delta, (single(0.51764375), 0, 0))

    def test_40_does_not_normalize_and_ignores_meter(self):
        a, b = [speed.move(ZERO, (2, 0, 0), 0.125, '40', Stats(), 1, 0, m) for m in (1, 1.25)]
        self.assertEqual(a, b)
        self.assertEqual(a.timed, (0.25, 0, 0))
        self.assertEqual(a.weighted[0], single(a.first[0] * single(1.1)))

    def test_missing_arm_does_not_apply_extra(self):
        v = speed.move(X, Z, 0.125, None, Stats(extra=99))
        self.assertEqual(v.position, X)
        self.assertEqual(v.delta, ZERO)
        with self.assertRaises(ValueError):
            speed.factors('other', Stats(), 2, 0, 1)

    def test_direction_as_well_as_position_is_three_dimensional(self):
        step = speed.move(X, (0, 3, 4), 0.125, '持', Stats())
        self.assertEqual(step.position[0], 1)
        self.assertGreater(step.position[1], 0)
        self.assertAlmostEqual(step.position[2], 0.3201)
        self.assertEqual(speed.height(step.position[1]), 0)

    def test_vertical_band_is_inclusive(self):
        self.assertEqual(
            [speed.height(y) for y in (-0.01, 0, 0.01, neighbor(0.01, 1))], [0, 0, single(0.01), 0]
        )

    def test_rectangle_order_and_selection(self):
        root = fromstring(
            '<root><court_size><rect><pos>7.5 9.8 -7.5 -9.8</pos><pos>7.5 12 -7.5 1</pos></rect></court_size></root>'
        )
        a, b = bounds.rectangles(SimpleNamespace(game_config={bounds.FILE: root}))
        self.assertEqual(a, RECT)
        self.assertEqual([bounds.index(k) for k in (0, 1, 2, 3)], [1, 0, 0, 1])
        self.assertEqual(bounds.clamp(b, ZERO), X)
        self.assertEqual(bounds.clamp(b, (15, 1, -8)), (12, 1, -7.5))
        self.assertEqual(bounds.clamp(a, (-11, 2, 9)), (single(-9.8), 2, 7.5))

    def test_nine_clamp_paths_and_equality_no_write(self):
        for x, z in product((-1, 0, 1), repeat=2):
            dx, dz = bounds.sides(RECT, x * 12, z * 12)
            self.assertEqual((dx, dz), (x, z))
            self.assertEqual(tuple(bool(a) for a in bounds.WRITES[dx, dz]), (bool(x), bool(z)))
        self.assertEqual(bounds.sides(RECT, RECT.high_x, RECT.low_z), (0, 0))
        self.assertEqual(bounds.sides(RECT, -neighbor(9.8, 1), neighbor(7.5, 1)), (-1, 1))


class Geometry(TestCase):
    def test_skip_is_a_key_comparison_not_team_comparison(self):
        for mode in (1, 2, 4, 32, 16, 128, 514):
            self.assertTrue(contact.same(mode, False, 7, 1, 7))
            self.assertFalse(contact.same(mode, False, 7, 1, 1))
        for mode in (0, 8, 64):
            self.assertFalse(contact.same(mode, False, 7, 1, 7))
            self.assertTrue(contact.same(mode, False, 7, 1, 1))
        self.assertFalse(contact.same(1, True, 7, 7, 7))

    def test_normal_threshold_switches_at_eight_only_in_layout_one(self):
        self.assertEqual(contact.reach(29, 1, neighbor(8, -1), 4, 0), single(0.9))
        self.assertEqual(contact.reach(29, 1, 8, 4, 0), 0.75)
        self.assertEqual(contact.reach(29, 1, 8, 2, 0), single(0.7))
        self.assertEqual(contact.reach(29, 1, 8, 7, 0), 1)
        self.assertEqual(contact.reach(29, 2, 8, 4, 0, 0.25), 0.5)

    def test_group_53_looks_at_other_position_first(self):
        for k in (0, 1, 2):
            self.assertEqual(contact.reach(53, k, 10, 4, 0), single(1.2))
            self.assertEqual(contact.reach(53, k, 10, 0, 4), 1)
            self.assertEqual(contact.reach(53, k, 10, 4, 6), single(0.9))
            self.assertEqual(contact.reach(53, k, 10, 4, 7, 0.25), 0.5)

    def test_exact_radius_is_not_in_range(self):
        coords = {k: (2, 0, 0) for k in (1, 2, 3, 6, 7, 8)}
        for ulp, first in ((0, None), (-1, 1), (1, None)):
            coords[1] = (neighbor(0.9, ulp), 0, 0)
            self.assertEqual(example.scan(coords, ZERO, 2, lambda *_: None), first)

    def test_special_mode_precedes_normal_group_and_angle_exceptions(self):
        for f in (258, 4098):
            self.assertEqual(contact.path(1, 23, 3, 90, kind=0, mode=f), '指定3')
            self.assertEqual(contact.path(52, 1, 3, 90, kind=0, mode=f), '指定3')
            self.assertEqual(contact.path(1, 23, 3, 90, kind=1, mode=f), '分離')
            self.assertEqual(contact.path(53, 1, 3, 90, kind=0, mode=f), '53')

    def test_angle_equality_separates_at_either_limit(self):
        for narrow, t in ((False, 25), (True, 10)):
            self.assertEqual(contact.path(1, 19, 3, t, narrow=narrow), '分離')
            self.assertEqual(contact.path(1, 19, 3, neighbor(t, -1), narrow=narrow), '一般')
        for early, t in ((False, 80), (True, 60)):
            self.assertEqual(contact.path(29, 1, 3, t, early=early), '分離')
            self.assertEqual(contact.path(29, 1, 3, neighbor(t, -1), early=early), '29')

    def test_standing_exceptions_do_not_apply_to_running_number(self):
        for n in (23, 25, 26):
            self.assertEqual(contact.path(1, n, 3, 0), '分離')
            self.assertEqual(contact.path(2, n, 3, 0), '一般')
        self.assertEqual(contact.path(1, 19, 2, 0), '角色2退')
        self.assertEqual(contact.path(2, 16, 1, 0), '略過')
        self.assertEqual(contact.path(52, 1, 3, 0), '分離')

    def test_passive_groups_and_unhandled_case(self):
        for g in (28, 21, 4, 54):
            self.assertEqual(contact.path(g, 1, 3, 0), '分離')
        self.assertEqual(contact.path(7, 10, 3, 0), '略過')

    def test_vectors_for_angle_and_push_have_opposite_signs(self):
        h = contact.space(ZERO, (0.5, 0, 0), X, 0.5)
        self.assertEqual((h.distance, h.angle), (0.5, 0))
        self.assertEqual(h.back, (single(-0.1), 0, 0))
        self.assertEqual(h.separated, (-0.5, 0, 0))

    def test_y_is_flattened_only_after_radial_scaling(self):
        h = contact.space(ZERO, (0.5, 0.25, 0), X)
        self.assertGreater(h.distance, 0.5)
        self.assertGreater(h.angle, 25)
        self.assertEqual(h.separated[1], 0)
        self.assertAlmostEqual(0.5 - h.separated[0], 0.80498445)
        self.assertLess(0.5 - h.separated[0], 0.9)

    def test_overlap_does_not_choose_arbitrary_horizontal_direction(self):
        h = contact.space((2, 3, 4), (2, 3, 4), Z)
        self.assertEqual((h.angle, h.distance, h.separated), (90, 0, (2, 0, 4)))


def even(*raw):
    return [(False, n) for n in raw]


class Trials(TestCase):
    def test_unequal_abilities_are_used_in_different_ratios(self):
        a, b, d, e = odds.cuts(odds.Duel(40, 50, 80, 75, 2))
        self.assertEqual((a, d, e), (18.75, single(13.7), 26))
        self.assertAlmostEqual(b, 0.3124)
        with self.assertRaises(ValueError):
            odds.cuts(odds.Duel(dribble=0))

    def test_caps_and_shoulder_discontinuity(self):
        self.assertEqual(odds.cuts(odds.Duel(1000, 1, 100, 100, 1)), (40, 10, 25, single(0.3)))
        self.assertGreater(odds.cuts(odds.Duel(held=neighbor(1, 1))).shoulder, 13)
        self.assertEqual(odds.cuts(odds.Duel(held=3)).shoulder, 33)
        v = odds.verdict('53', even(32767, 32767, 32767), odds.Duel(held=3))
        self.assertEqual([t.value for t in v.trials], [30, 30, 20])

    def test_hold_updates_only_in_one_layout_and_phase(self):
        self.assertEqual(odds.hold(2.875, 0.25, 1, 1, 1), 3)
        self.assertEqual(odds.hold(2, 0.25, 1, 1, 2), 0)
        self.assertEqual(odds.hold(-1, 0.25, 1, 1, 2), -1)
        for k, stage in ((2, 1), (1, 2)):
            self.assertEqual(odds.hold(2, 0.25, k, stage, 1), 2)

    def test_only_positive_input_can_get_floor(self):
        self.assertEqual(compare_draw(0, False, 0), (None, False))
        self.assertEqual(compare_draw(0.3, False, 1), (single(4.9), True))
        self.assertEqual(compare_draw(0.3, False, 1, floor=False), (single(0.3), False))

    def test_even_is_strict_and_odd_inclusive(self):
        self.assertEqual(compare_draw(11, False, 11), (11, False))
        self.assertEqual(compare_draw(11, True, 89), (89, True))
        self.assertEqual(compare_draw(100, False, draw(32767)), (100, True))
        self.assertEqual(compare_draw(100, True, draw(0)), (0, True))

    def test_two_equal_thresholds_do_not_reuse_input(self):
        v = odds.verdict('29', even(3605, 3604))
        self.assertEqual((v.code, v.site), (9, 0x491440))
        self.assertEqual([t.threshold for t in v.trials], [11, 11])
        self.assertEqual([t.passed for t in v.trials], [False, True])
        self.assertEqual(odds.verdict('29', even(3605, 3605)).code, 8)
        with self.assertRaisesRegex(ValueError, '4913E8'):
            odds.verdict('29', even(3605))

    def test_clock_parity_can_change_between_tests(self):
        v = odds.verdict('29', [(False, 29163), (True, 29163)])
        self.assertEqual(v.code, 9)
        self.assertEqual([t.threshold for t in v.trials], [11, 89])
        self.assertEqual(odds.verdict('29', [(True, 29162), (True, 29162)]).code, 8)

    def test_early_route_changes_sites_but_not_formula(self):
        for raw, code in [((0,), 10), ((32767, 0), 9), ((32767, 32767), 8)]:
            a, b = [odds.verdict('29', even(*raw), early=x) for x in (False, True)]
            self.assertEqual((a.code, b.code), (code, code))
            self.assertNotEqual(a.site, b.site)
            self.assertEqual([t.value for t in a.trials], [t.value for t in b.trials])

    def test_short_circuit_does_not_consume_unused_samples(self):
        draws = iter(even(3604, 1000))
        self.assertEqual(odds.verdict('29', draws).code, 10)
        self.assertEqual(next(draws), (False, 1000))
        self.assertEqual(odds.verdict('指定3', ()).trials, ())

    def test_three_shoulder_tests_without_floor(self):
        for raw, code in [((98,), 7), ((99, 98), 9), ((99, 99, 98), 3), ((99, 99, 99), 25)]:
            v = odds.verdict('53', even(*raw))
            self.assertEqual(v.code, code)
            self.assertEqual([t.threshold for t in v.trials], [single(0.3)] * len(raw))
            self.assertFalse(any(t.floor for t in v.trials))
        self.assertEqual(odds.verdict('53', even(99, 99, 98), paired=True).code, 1)

    def test_forced_first_failure_still_consumes_a_draw(self):
        v = odds.verdict('一般', even(0, 32767), kind=0, mode=514)
        self.assertEqual(v.code, 3)
        self.assertEqual(
            [(t.raw, t.threshold, t.passed) for t in v.trials], [(0, None, False), (32767, 100, True)]
        )

    def test_ordinary_cuts_with_floor(self):
        cases = [odds.verdict('一般', even(a, b)) for a, b in product((0, 5000), repeat=2)]
        self.assertEqual([x.code for x in cases], [1, 2, 3, 4])
        for x in cases:
            self.assertEqual([t.threshold for t in x.trials], [15, single(4.9)])

    def test_own_upgrade_affects_other_two_flags(self):
        v = odds.verdict('一般', even(0, 0, 5000), f9=True, f58=True)
        self.assertEqual((v.code, len(v.trials)), (1, 3))
        v = odds.verdict('一般', even(0, 0, 5000, 0), f9=True, f58=True, upgrade=7)
        self.assertEqual((v.code, len(v.trials)), (16, 4))
        self.assertEqual([t.threshold for t in v.trials[2:]], [13, 50])

    def test_f9_and_f58_resolve_both_halves(self):
        for first, expected in ((0, [11, 16, 16, 11]), (32767, [12, 17, 17, 12])):
            values = []
            for a, b, last in ((True, False, 0), (False, True, 0), (True, True, 0), (True, True, 32767)):
                values.append(odds.verdict('一般', even(first, 0, 32767, last), f9=a, f58=b).code)
            self.assertEqual(values, expected)

    def test_one_call_to_eleven_omits_angle(self):
        a, b = [odds.verdict('一般', even(0, 0, 32767, 32767), f9=True, f58=v) for v in (False, True)]
        self.assertEqual((a.code, a.angle, a.site), (11, True, 0x49056B))
        self.assertEqual((b.code, b.angle, b.site), (11, False, 0x490495))

    def test_invalid_or_nonrandom_paths_are_not_draws(self):
        with self.assertRaises(ValueError):
            odds.verdict('分離', even(1))
        with self.assertRaises(ValueError):
            odds.verdict('29', even(32768))


class CollisionWrites(TestCase):
    def test_unique_direct_arguments(self):
        self.assertEqual(result.DIRECT, (1, 2, 3, 4, 7, 8, 9, 10, 11, 12, 16, 17))
        self.assertEqual(sum(map(len, odds.HITS.values())), 29)
        for n in (13, 14, 15, 25, 30):
            with self.assertRaises(ValueError):
                result.resolve(n, 1, 2)

    def test_flag_off_rewrites_three_inputs_then_falls_through(self):
        for n in (1, 2, 9):
            r = result.resolve(n, 0, 2)
            self.assertEqual((r.case, r.pending, r.role, r.own), (4, None, 1, (4, 4)))
            self.assertEqual([(j.who, j.no) for j in r.jobs], [('C', 4), ('O', 35), ('C', 4)])
            self.assertNotEqual(r.jobs[0].site, r.jobs[2].site)
            self.assertEqual(result.resolve(n, 0, 1).own, (4, 14))

    def test_flag_has_no_effect_on_rest(self):
        for n in set(result.DIRECT) - {1, 2, 9}:
            self.assertEqual(result.resolve(n, False, 2), result.resolve(n, True, 2))

    def test_other_motion_precedes_own_and_pending_is_not_immediate(self):
        for n, other in ((1, 37), (2, 35), (11, 38), (16, 42)):
            r = result.resolve(n, True, 2)
            self.assertEqual((r.pending, r.own, r.other), ((11, 2), (n,), other))
            self.assertEqual([j.who for j in r.jobs], ['O', 'C'])
        self.assertIsNone(result.resolve(9, True, 2).other)

    def test_only_side_two_keeps_three_four_eight(self):
        for side in (0, 1, 2):
            got = [result.resolve(n, True, side).own[0] for n in (3, 4, 8)]
            self.assertEqual(got, [3, 4, 8] if side == 2 else [13, 14, 15])

    def test_only_seven_and_ten_queue_loose_ball(self):
        dropped = {n for n in result.DIRECT if result.resolve(n, True, 2).role == 2}
        self.assertEqual(dropped, {7, 10})
        for n in result.DIRECT:
            records = list(drop.snapshots(n))
            self.assertEqual(records[0][1:], (1, 7, 1, 1, 4, ''))
            self.assertEqual((records[-1].state, len(records)), (2, 4) if n in dropped else (1, 2))

    def test_queue_role_and_ball_state_have_distinct_write_times(self):
        records = list(drop.snapshots(10))
        self.assertEqual(
            [(s.role, s.queued, s.state, s.backup) for s in records],
            [(1, '', 1, 4), (1, '2', 1, 4), (2, '2', 1, 4), (2, '', 2, 1)],
        )
        self.assertEqual({(s.owner, s.previous) for s in records}, {(7, 1)})
        self.assertEqual(result.resolve(7, True, 2).pending, (0, 0))

    def test_velocity_subtracts_before_changing_y(self):
        pos, vel = drop.loose(1, (3, 4, 0), ZERO)
        self.assertEqual(pos, (3, 1, 0))
        self.assertEqual(vel, (single(1.2), -1, 0))
        self.assertEqual(drop.loose(1, X, X)[1], (0, -1, 0))
        self.assertEqual(drop.loose(2, X, Z)[1], (0, -1, 0))

    def test_flag_clear_is_not_for_layout_one_or_ordinary_reception(self):
        self.assertEqual(drop.flag(0, 3, 8, True, 1, 6.25), (0, 0))
        for k, role, zone, local in [(1, 3, 8, 1), (0, 2, 8, 1), (0, 3, 12, 1), (0, 3, 8, 0)]:
            self.assertEqual(drop.flag(k, role, zone, local, 1, 3), (1, 1))

    def test_next_area_check_can_reverse_flag_clear(self):
        d = neighbor(6.25, 1)
        self.assertEqual(drop.flag(0, 3, 8, True, 1, d), (0, 1))
        self.assertEqual(drop.flag(2, 1, 8, True, 0, d), (0, 1))
        self.assertEqual(drop.flag(2, 1, 8, True, 0, 6.25), (0, 0))


class LayerReadback(TestCase):
    def test_shared_timer_rejects_same_number_even_at_equality(self):
        ok, r = relay.attempt(Recent(), 25)
        self.assertTrue(ok)
        self.assertEqual(r, Recent(25))
        for dt, allowed in ((0, False), (0.1, False), (neighbor(0.1, 1), True)):
            timer = relay.advance(r, dt)
            self.assertEqual(relay.attempt(timer, 25), (allowed, r if allowed else timer))

    def test_different_number_replaces_shared_state_but_ten_does_not(self):
        r = Recent(25, 0.05)
        self.assertEqual(relay.attempt(r, 10), (True, r))
        ok, r = relay.attempt(r, 30)
        self.assertEqual((ok, r), (True, Recent(30)))
        self.assertEqual(relay.attempt(r, 25), (True, Recent(25)))

    def test_disabled_timer_and_practice_do_not_consume_window(self):
        r = Recent(30, 0.01)
        self.assertEqual(relay.advance(r, 1, enabled=False), r)
        self.assertEqual(relay.attempt(r, 30, enabled=False), (True, r))
        self.assertEqual(relay.attempt(r, 30, practice=True), (True, r))

    def test_source_key_may_be_replaced_with_local_key(self):
        for manager, kind in product((0, 1), repeat=2):
            self.assertEqual(relay.first(False, manager, kind, 2, 7), 2 if manager and not kind else 7)
            self.assertEqual(relay.first(True, manager, kind, 2, 7), 2)

    def test_host_shared_fields_change_even_on_node_miss(self):
        for n in (5, 6, 7, 10, 20):
            self.assertEqual(relay.host(n, False), (None, 0, 2))
            self.assertEqual(relay.host(n, True), (0, 0, 2))
        self.assertEqual(relay.host(9, True), (None, None, None))

    def test_two_forced_zeroes_are_independent_not_duplicate_sources(self):
        lines = [
            (12, 'sub_C6F140(a1, &v8);'),
            (13, 'a6[2] = sub_A424B0(v8);'),
            (14, 'a6[1] = 0.0;'),
            (15, 'a7[1] = 0.0;'),
        ]
        self.assertEqual(
            list(court_queue.outputs(lines, zeros=2)),
            [('w', 'a6', 2, 12, 13), ('zero', 'a6', 1, None, 14), ('zero', 'a7', 1, None, 15)],
        )
        with self.assertRaisesRegex(ValueError, 'expected 1'):
            list(court_queue.outputs(lines))
        self.assertEqual(len(list(court_queue.outputs(lines[:-1]))), 2)

    def test_reader_still_rejects_reused_or_unmatched_locals(self):
        with self.assertRaisesRegex(ValueError, 'non-unique'):
            list(court_queue.outputs([(1, '*a2 = v1;'), (2, '*a3 = v1;')], zeros=0))
        with self.assertRaisesRegex(ValueError, 'unresolved'):
            list(court_queue.outputs([(1, 'sub_C6F140(a1, &v1);')], zeros=0))

    def test_special_numbers_are_not_random_contacts(self):
        self.assertEqual([receive.dispatch(n) for n in (25, 30)], ['v48', 'v103'])
        self.assertEqual([n for n in range(1, 45) if receive.dispatch(n) == '特例'], [26, 27, 28, 29, 43])
        self.assertTrue(all(receive.dispatch(n) == '4DCCC0' for n in result.DIRECT))

    def test_practice_loads_angle_but_does_not_pass_it_on(self):
        for short, q in ((False, single(1.2345)), (True, 1.234375)):
            self.assertEqual(receive.angle(0xA179A0, 1.2345, short), (q, q))
            self.assertEqual(receive.angle(0x98D560, 1.2345, short), (q, 0))
        self.assertEqual(receive.angle(0xA179A0, 1 / 128, True), (0, 0))
        with self.assertRaises(ValueError):
            receive.angle(0x52D7C0, 1, False)

    def test_side_variants_reselect_and_do_not_repeat_first_rewrite(self):
        for n, base in ((13, 3), (14, 4), (15, 8)):
            self.assertEqual(receive.SIDE[n], base)
            self.assertEqual(result.resolve(base, 0, 2).own, (base,))
            self.assertEqual(result.resolve(base, 0, 1).own, (n,))
        self.assertEqual(result.resolve(9, 0, 2).own, (4, 4))


def remember(rows):
    return lambda *values: rows.append(values)


def steps_for(name):
    return list(example.walk(example.RUNS[name], RECT, lambda *_: None))


def scene_for(name):
    runs = {(2, 16, 'M'): clip(21, 11 / 21), (2, 21, 'M'): clip(19, 10 / 19)}
    steps = steps_for(name)
    s = steps[-1]
    main = example.decide(s, next(iter(example.options(s.key).values()))) if s.key else None
    rows = []
    sounds = example.scene(name, example.RUNS[name], steps, main, runs, RECT, remember(rows))
    columns = example.TABLES['step-scene'].split()
    return sounds, [dict(zip(columns, r[1:], strict=True)) for r in rows]


class SixPlayers(TestCase):
    def test_handoff_keeps_numbers_but_heading_depends_on_direction(self):
        self.assertEqual(
            {k: example.start(v) for k, v in example.RUNS.items()},
            {'向2': (16, 4), '向6': (16, 0), '空側': (16, 6), '加速': (16, 4), '版1': (16, 4)},
        )

    def test_scan_stops_at_first_match_not_nearest(self):
        rows = []
        coords = positions(0, 4.05)
        coords[1] = (0.8, 0, 0)
        coords[2] = (0.1, 0, 0)
        self.assertEqual(example.scan(coords, ZERO, 2, remember(rows)), 1)
        self.assertEqual(len(rows), 1)

    def test_scan_skips_own_key_and_exports_only_tested_prefix(self):
        rows = []
        steps = list(example.walk(example.RUNS['向2'], RECT, remember(rows)))
        self.assertEqual(len(rows), 26)
        self.assertEqual([row[2] for row in rows if row[3]], [7] * 4)
        self.assertEqual([row[2] for row in rows if row[0] == 5], [1, 2])
        self.assertEqual([s.key for s in steps], [None] * 4 + [2])

    def test_fifth_step_candidates_differ_from_both_outcomes(self):
        s = steps_for('向2')[-1]
        self.assertAlmostEqual(s.candidate[2], 6.0506253)
        v = example.decide(s, example.FACE)
        self.assertEqual((v.arm, v.arg, v.role, v.jobs), ('29', 10, 2, (('C', 4, 10),)))
        self.assertAlmostEqual(v.position[2], 5.9506254)
        other = example.decide(s, example.OTHERS['特例'])
        self.assertEqual((other.requests, other.jobs, other.arg), ((25,), (), None))
        self.assertAlmostEqual(other.position[2], 5.85, places=6)

    def test_other_draws_same_contact_and_flag_rewrite(self):
        s = steps_for('向2')[-1]
        a, b, c = [example.decide(s, example.OTHERS[n]) for n in ('再過', '清旗', '兩次未過')]
        self.assertEqual((a.arg, b.arg, c.arg), (9, 9, 8))
        self.assertEqual((a.requests, b.requests, c.requests), ((9,), (4, 4), (8,)))
        self.assertEqual(b.jobs, (('C', 4, 4), ('O', 4, 35), ('C', 4, 4)))
        self.assertEqual(a.position, b.position)

    def test_teammate_is_a_real_contact_but_no_four_thirty_job(self):
        s = steps_for('向6')[-1]
        self.assertEqual((s.tick, s.key), (2, 6))
        v = example.decide(s, example.options(6)['同隊'])
        self.assertEqual((v.requests, v.jobs, v.role), ((30,), (('C', 1, 14),), 1))
        self.assertAlmostEqual(v.position[2], 3.34975, places=6)
        sounds, rows = scene_for('向6')
        self.assertEqual((sounds, rows[-1]['J'], rows[-1]['requested']), ([], '1:14', ''))

    def test_acceleration_has_one_step_lag(self):
        steps = steps_for('加速')
        self.assertEqual([s.no for s in steps], [16, 21, 21, 21])
        self.assertEqual([s.active for s in steps], [False, True, True, True])
        self.assertEqual(steps[0].jobs, (RUN, (2, 21)))
        self.assertAlmostEqual(steps[0].delta[2], 0.400125)
        self.assertAlmostEqual(steps[1].delta[2], 0.475125)
        self.assertAlmostEqual(steps[-1].candidate[2], 5.8755, places=6)
        sounds, rows = scene_for('加速')
        self.assertEqual((sounds, rows[0]['requested'], rows[-1]['Dage']), ([], '2:16,2:21', 3))

    def test_layout_one_meter_without_sprint(self):
        steps = steps_for('版1')
        self.assertEqual([s.m for s in steps], [single(n) for n in (1.025, 1.05, 1.075, 1.1, 1.125)])
        self.assertFalse(any(s.active for s in steps))
        self.assertAlmostEqual(steps[-1].candidate[2], 6.028618, places=6)
        self.assertEqual(scene_for('版1')[0], [5])

    def test_old_run_bounces_before_consuming_collision_record(self):
        sounds, rows = scene_for('向2')
        self.assertEqual(sounds, [5])
        self.assertEqual([r['Dage'] for r in rows], [0, 1, 2, 3, 4])
        self.assertEqual([r['requested'] for r in rows], ['2:16', '', '', '', '4:10'])
        self.assertEqual((rows[-1]['Dno'], rows[-1]['events']), (16, 'SnBounce'))
        self.assertTrue(all(r['position'] == r['Dposition'] for r in rows))

    def test_free_side_uses_residual_and_reaches_second_bounce(self):
        sounds, rows = scene_for('空側')
        self.assertEqual(sounds, [5, 11])
        self.assertEqual(len(rows), 11)
        self.assertEqual(rows[6]['events'], 'AnimEnd')
        self.assertGreater(float(rows[7]['progress']), 0)
        self.assertLess(float(rows[9]['progress']), 11 / 21)
        self.assertTrue(all(r['J'] == '' for r in rows[1:]))

    def test_combined_probes_have_all_five_scans_and_only_four_contacts(self):
        rows = []
        for name, run in example.RUNS.items():
            main, variants = example.compare(name, run, steps_for(name), RECT, remember(rows))
            self.assertEqual(main is None, name == '空側')
            self.assertEqual(len(variants), 0 if name == '空側' else 1 if name == '向6' else 8)
        self.assertEqual(len(rows), 25)
        columns = example.TABLES['step-branches'].split()
        for r in rows:
            a = dict(zip(columns, r[1:], strict=True))
            self.assertEqual(a['B1284'], 7)
            self.assertEqual(a['B1272'], 2 if a['arg'] in (7, 10) else 1)
            self.assertEqual(bool(a['queue']), a['C1444'] == 2)
