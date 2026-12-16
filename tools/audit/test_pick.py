"""Post-contact and loose-ball witnesses. Synthetic inputs, no files, disassembler, timer or client."""

from itertools import product
from math import pi
from struct import pack, unpack_from
from types import SimpleNamespace
from unittest import TestCase

import court_queue
import origins
import passing_flight
import passing_launch
import pick_award as award
import pick_box as box
import pick_chain as chain
import pick_clips as clips
import pick_dive as dive
import pick_events as events
import pick_example as example
import pick_finish as finish
import pick_flight as physics
import pick_gates as gates
import pick_ground as ground
import pick_held as held
import pick_history as history
import pick_host as host
import pick_normal as normal
import pick_notices as notices
import pick_pass as passes
import pick_pop as pop
import pick_quick as quick
import pick_receive as receive
import pick_relay as relay
import pick_render as render
import pick_request as request
import pick_sample as sample
import pick_targets as targets
import pick_view as view
from assets import Scan
from client import single
from passing_ranges import SHORT, neighbor
from passing_receiver import play
from passing_sender import delay
from passing_short import angle
from pick_apply import action, aux
from pick_finish import MID, NEAR
from pick_host import Gate
from pick_probe import arguments
from pick_space import FLOOR, limits
from step_bounds import Rect
from step_spatial import ZERO
from timelines import Clip, Event

START = (0, 1, 0)
FALL = (0, -1, 0)
BASE = (0, FLOOR, 0)


class Floor(TestCase):
    def test_quadratic_returns_sorted_roots_even_with_negative_gravity(self):
        self.assertEqual(physics.roots(-1, 2, 3), (-1, 3))
        self.assertEqual(physics.roots(1, 2, 1), (-1, -1))
        self.assertEqual(physics.roots(0, 2, -3), (1.5, 1.5))

    def test_no_output_not_a_zero_root(self):
        for args in ((0, 0, 0), (0, 0, 1), (1, 2, 2)):
            result = physics.roots(*args)
            self.assertIsNone(result)
            with self.assertRaisesRegex(ValueError, '5CF2B0'):
                physics.choose(result, 1)

    def test_root_selection_depends_on_remaining_time_not_sign(self):
        self.assertEqual(physics.choose((-1, 3), neighbor(3, -1)), -1)
        self.assertEqual(physics.choose((-1, 3), 3), 3)
        self.assertEqual(physics.choose((1, 3), 4), 3)

    def test_rest_on_floor_skips_both_axes_even_outside(self):
        pos = (17, FLOOR, -10)
        self.assertEqual(physics.flight(pos, ZERO, 1), (pos, ZERO, ()))
        self.assertEqual(physics.flight(pos, FALL, 0).point, (10.75, FLOOR, -7.5))

    def test_strict_floor_then_zero_time_impact(self):
        self.assertEqual(physics.flight(BASE, FALL, 0), (BASE, FALL, ()))
        result = physics.flight(BASE, FALL, 1e-6)
        (hit,) = result.crossings
        self.assertEqual((hit.moment, hit.incoming, hit.outgoing), (0, -1, single(0.64)))
        self.assertGreater(result.point[1], FLOOR)

    def test_contact_uses_velocity_at_root_then_advances_residue(self):
        result = physics.flight(START, (1, -1, 2), 0.375)
        (hit,) = result.crossings
        self.assertAlmostEqual(hit.moment, 0.33385387)
        self.assertAlmostEqual(hit.incoming, -4.271768, places=6)
        self.assertEqual(hit.outgoing, single(hit.incoming * single(-0.64)))
        self.assertLess(hit.point[1], FLOOR)  # No automatic snap at a nonterminal impact.
        self.assertEqual(result.point, (0.375, single(0.22419485), 0.75))
        self.assertEqual(result.velocity, (1, single(2.3306994), 2))

    def test_stop_compares_after_rebound_and_clears_all_three_components(self):
        stopped = physics.flight(BASE, (10, -neighbor(1 / 64, -1), 5), 0.001)
        self.assertEqual((stopped.point, stopped.velocity), (BASE, ZERO))
        self.assertTrue(stopped.crossings[0].stopped)
        continued = physics.flight(BASE, (10, -1 / 64, 5), 0.001)
        self.assertEqual(continued.crossings[0].outgoing, single(0.01))
        self.assertFalse(continued.crossings[0].stopped)
        self.assertGreater(continued.point[1], FLOOR)

    def test_flight_at_two_seconds_is_rest_not_fourteen_full_steps(self):
        result = physics.flight(START, FALL, 2)
        self.assertEqual((result.point, result.velocity), (BASE, ZERO))
        self.assertEqual([h.stopped for h in result.crossings], [False] * 13 + [True])
        self.assertAlmostEqual(result.crossings[-1].moment, 1.8790174)

    def test_fold_preserves_endpoints_and_uses_two_different_divisors(self):
        self.assertEqual(physics.fold(12, 5, -12, 12), (12, 5, 0))
        self.assertEqual(physics.fold(-13, -5, -12, 12), (-11.75, 1, 1))
        self.assertEqual(physics.fold(20, 25, -1, 1), (-0.3125, 1, 2))

    def test_boundaries_are_ball_and_layout_specific(self):
        self.assertEqual(limits(0), (1, 12, -8, 8))
        self.assertEqual(limits(1), (-9, 9, -8, 8))
        for k, x in [(1, 8), (2, 11.75)]:
            result = physics.flight((12, 1, 8), (4, 0, 4), 0.25, k)
            self.assertEqual(result.point[::2], (x, 7.75))
            self.assertEqual(result.velocity[::2], (single(-0.8),) * 2)

    def test_reject_out_of_domain_probes(self):
        for dt in (float('inf'), -0.1, float('nan')):
            with self.assertRaises(ValueError):
                physics.flight(START, FALL, dt)
        with self.assertRaises(ValueError):
            physics.fold(1, 1, 1, 1)


class ContactWindows(TestCase):
    def test_rebuild_from_launch_but_only_append_new_nodes(self):
        steps = list(ground.samples(START, FALL, [0.125] * 4))
        self.assertEqual([len(w.result.crossings) for w in steps], [0, 0, 1, 1])
        self.assertEqual([len(w.new) for w in steps], [0, 0, 1, 0])
        self.assertEqual(steps[-1].result, physics.flight(START, FALL, 0.5))

    def test_one_visit_can_contain_multiple_contacts(self):
        steps = list(ground.samples(START, FALL, [0.125] * 16))
        self.assertEqual([len(w.new) for w in steps[-3:]], [1, 6, 2])
        (once,) = ground.samples(START, FALL, [2])
        self.assertEqual(len(once.new), sum(len(w.new) for w in steps))
        self.assertEqual(once.result, steps[-1].result)
        self.assertEqual(sum(abs(h.incoming) > 0.5 for h in once.new), 5)

    def test_previous_time_recomputed_from_current_not_previous_total(self):
        _, second, third = ground.samples(START, FALL, [0.1] * 3, clock=2)
        self.assertNotEqual(third.previous, second.total)
        self.assertEqual(third.previous, single(single(0.3) - single(0.1)))
        self.assertEqual(third.clock, 2 + 3 * single(0.1))
        self.assertNotEqual(third.total, third.clock - 2)

    def test_filter_is_strict_before_float_storage(self):
        (window,) = ground.samples(START, FALL, [2])
        hit = window.new[-2]
        self.assertGreater(hit.moment, single(hit.moment))
        self.assertEqual(window._replace(previous=single(hit.moment)).new, window.new[-2:])
        self.assertEqual(window._replace(previous=hit.moment).new, window.new[-1:])
        (now,) = ground.samples(BASE, FALL, [0.001])
        self.assertEqual((len(now.result.crossings), len(now.new)), (1, 0))

    def test_ground_sound_requires_matching_node_and_speed_not_rebound_height(self):
        for new, tag, v in ((False, 'Coll_Ground', 2), (True, 'SnBounce', 2), (True, 'Coll_Ground', -0.5)):
            self.assertEqual(ground.sounds(new, tag, v, True), (False, False))
        for enabled in (True, False):
            self.assertEqual(ground.sounds(True, 'Coll_Ground', -neighbor(0.5, 1), enabled), (True, enabled))


class Entry(TestCase):
    def test_input_and_group_checks_not_interchangeable(self):
        self.assertIsNone(gates.before(2, True, 5, False, False))
        self.assertEqual(gates.before(2, True, 5, False, False, True), 0x48543F)
        for ui, blocked in ((1, 0), (0, 1)):
            self.assertIsNone(gates.before(1, True, 1, ui, blocked, True))
        self.assertEqual(gates.normal(2), gates.RUN)
        self.assertIsNone(gates.normal(30, loaded=False))
        self.assertIsNone(gates.before(2, False, 1, False, False))

    def test_no_ordinary_check_on_entry_jump_or_after_change_to_23(self):
        self.assertEqual([g for g in gates.PATHS if gates.normal(g)], [2, 30])
        self.assertIsNone(gates.normal(23))
        self.assertIsNone(gates.normal(29))

    def test_mode_filter_skips_run_not_box(self):
        for f in (258, 1026, 4098, 16386):
            self.assertEqual(gates.filter_exit(2, 2, f, 1, 2, 1), 0x4E0E84)
            self.assertIsNone(gates.filter_exit(30, 2, f, 1, 2, 1))
        self.assertIsNone(gates.filter_exit(2, 2, 8194, 1, 4, 4))
        self.assertNotEqual(gates.filter_exit(2, 3, 258, 1, 2, 1), 0x4E0E84)

    def test_zero_kind_filter_uses_two_distinct_key_tests(self):
        for f, key, other, skip in [
            (258, 2, 2, True),
            (258, 4, 2, False),
            (8194, 4, 1, True),
            (16386, 2, 2, False),
        ]:
            self.assertEqual(gates.filter_exit(2, 2, f, 0, key, other) is not None, skip)

    def test_same_end_notification_different_groups(self):
        self.assertEqual(gates.recover(4, 10, False, True), (4, 10))
        self.assertEqual(gates.recover(4, 10, True, True), (2, 25))
        self.assertEqual(gates.recover(4, 10, True, False), (1, 19))
        self.assertEqual(gates.recover(29, 1, True, True), (29, 1))

    def test_new_w_edge_reaches_call_before_group_check(self):
        self.assertEqual(box.admit(29, 1, 2, 3, True), (0x4CCB56, True))
        self.assertEqual(box.admit(4, 10, 2, 2, True), (0x4CCB56, False))
        self.assertEqual(box.admit(4, 31, 3, 2, True), (0x4CCB0C, True))
        for b, r, skill in ((1, 2, True), (3, 1, True), (2, 3, False)):
            self.assertEqual(box.admit(29, 1, b, r, skill), (None, False))

    def test_w_release_not_inverse_of_press(self):
        self.assertEqual(box.release(29, 1, False, False), (29, 1))
        self.assertEqual(box.release(29, 1, True, False), (1, 19))
        self.assertEqual(box.release(30, 20, False, True), (2, 25))
        self.assertEqual(box.release(30, 20, False, False), (1, 19))

    def test_two_sectors_change_number_at_recheck(self):
        for a, c, expect, start, tick in [
            (45, 1, 14, 22, 21),
            (neighbor(45, 1), 1, 16, 24, 24),
            (135, 0, 17, 23, 23),
            (neighbor(135, 1), 1, 15, 21, 22),
        ]:
            result = box.sector(a, c)
            self.assertEqual((result, box.ENTRIES[result - 14], box.MOVING[result - 14]), (expect, start, tick))

    def test_twenty_stays_still_otherwise_direction_is_normalized(self):
        args = ((0, 0, 6.75), (0, 0, -3), 0.125, 50, 40)
        self.assertEqual(box.step(20, *args), (None, args[0]))
        self.assertEqual(box.step(21, *args), (single(3.023), (0, 0, single(6.372125))))


class Reach(TestCase):
    def test_height_limit_is_the_other_field(self):
        self.assertEqual(normal.height(150), (150, 160))
        self.assertEqual(normal.height(209), (205, 200))
        self.assertEqual(normal.height(400), (200, 200))
        self.assertEqual(normal.height(401), normal.height(201))
        with self.assertRaises(ValueError):
            normal.height(0)

    def test_absolute_y_not_vertical_delta(self):
        p, b = (0, 0.5, 0), (0, 0.75, 0)
        xz, d = normal.distances(p, b)
        self.assertEqual((xz, d), (0, 0.25))
        self.assertEqual(normal.zone(b[1], d, 180), '高')
        self.assertEqual(normal.zone(d, d, 180), '低')

    def test_euclidean_distance_not_horizontal(self):
        xz, d = normal.distances(ZERO, (0, 0.5, 0.8))
        self.assertLess(xz, 0.9)
        self.assertGreater(d, 0.9)
        self.assertEqual(normal.zone(0.5, d, 180), '無')
        self.assertEqual(dive.area(2, 0.5, xz), ('範圍內', 1))

    def test_strict_diameter_and_height_boundaries(self):
        self.assertEqual([normal.zone(0, neighbor(0.9, i), 180) for i in (-1, 0, 1)], ['低', '無', '無'])
        for y, expected in ((0.5, ['低', '無', '高']), (1.5, ['高', '無', '無'])):
            self.assertEqual([normal.zone(neighbor(y, i), y, 150, 1) for i in (-1, 0, 1)], expected)

    def test_float_point_six_is_above_the_wide_boundary(self):
        self.assertEqual(normal.zone(0.6, 0.6, 180), '高')
        self.assertEqual(normal.zone(neighbor(0.6, -1), 0.6, 180), '低')
        self.assertEqual(normal.zone(1.7 / 3, 0.5, 170), '低')

    def test_no_draw_for_low_without_flag(self):
        self.assertIsNone(normal.choose('無', True))
        self.assertEqual(normal.choose('低'), 2)
        self.assertEqual(normal.NUMBERS[2], 1)
        for band, flag in (('低', True), ('高', False)):
            with self.assertRaises(ValueError):
                normal.choose(band, flag)

    def test_even_and_odd_swap_variants_but_not_height_bands(self):
        for band, numbers in (('低', [1, 7]), ('高', [2, 3])):
            for odd in (False, True):
                indices = [normal.choose(band, True, raw=r, odd=odd) for r in (16383, 16384)]
                self.assertEqual([normal.NUMBERS[i] for i in indices], numbers[::-1] if odd else numbers)

    def test_call_probe_uses_full_order_and_value_of_third_argument(self):
        code = [
            (1, 'push', '1'),
            (2, 'push', '4'),
            (3, 'push', '0x17'),
            (4, 'call', '0x4e1910'),
            (5, 'push', '0'),
            (6, 'push', '4'),
            (7, 'push', '0x17'),
            (8, 'call', '0x4e1910'),
        ]
        c = SimpleNamespace(asm=lambda _: code)
        expected = {4: (4, 1), 8: (4, 0)}
        arguments(c, 0, expected)
        for wrong in ({4: (4, 1)}, {4: (4, 1), 8: (4, 1)}, dict(reversed(list(expected.items())))):
            with self.assertRaises(ValueError):
                arguments(c, 0, wrong)
        code[2] = (3, 'push', '0x16')
        with self.assertRaisesRegex(ValueError, 'group'):
            arguments(c, 0, expected)


class SKey(TestCase):
    def test_30_is_not_12_but_held_is_already_nonzero(self):
        tick, actions, state = held.cycle(held.State(), 0.125, [True])
        self.assertEqual((tick, actions, state), (None, (30,), (128, 0, 1)))
        ok, after, c, deferred = held.consume(state, 1, True, True)
        self.assertEqual((ok, after, c, deferred), (True, (0, 0, 1), 1, -12))
        self.assertEqual(held.cycle(after, 0.25), (None, (), (0, 0, 0)))

    def test_held_across_deadline_sends_12_only_after_equality(self):
        start = held.State(128, 0, 1)
        tick, _, at = held.cycle(start, 0.2)
        self.assertEqual((tick, at), (None, (128, single(0.2), 1)))
        self.assertEqual(held.cycle(at, 0.01), (12, (), (1, 0, 0)))

    def test_release_can_clear_in_same_batch_or_after_tick(self):
        up = (-12, -30, -25)
        self.assertEqual(held.cycle(held.State(), 0.1, [1, 0]), (None, (30, *up), (0, 0, 1)))
        self.assertEqual(held.cycle(held.State(128, 0.125, 1), 0.125, [0]), (12, up, (0, 0, 0)))

    def test_25_bypasses_timer_but_not_high_bit_write(self):
        result = held.cycle(held.State(), 0.125, [1], inner128=True)
        self.assertEqual(result, (None, (25,), (128, 0, 0)))

    def test_other_kind_clears_character_byte_only(self):
        start = held.State(128, 0, 1)
        self.assertEqual(held.consume(start, 0, True, True), (True, start, 0, None))
        for access, can in ((True, False), (False, True)):
            self.assertEqual(held.consume(start, 1, access, can), (False, start, 1, None))

    def test_not_only_a_skill_test(self):
        self.assertEqual([r for r in range(5) if dive.entrance(2, r, 1)], [2, 3])
        self.assertTrue(dive.entrance(1, 1, True, b1338=1))
        self.assertFalse(dive.entrance(1, 1, True, phase=4, b1338=1))
        self.assertFalse(dive.entrance(2, 3, False))
        self.assertFalse(dive.entrance(3, 3, True))
        self.assertEqual(dive.area(3, 1, 1), ('球3', 0))
        self.assertEqual(dive.area(1, 1, 1), (None, None))

    def test_preceding_pass_blocks_both_endpoints(self):
        self.assertEqual([dive.poll(1, 19, 9, n) for n in (185, 186, 193, 194)], [True, False, False, True])
        self.assertTrue(dive.poll(54, 1, 7, 190))
        self.assertFalse(dive.poll(30, 20))
        self.assertFalse(dive.poll(29, 1))
        self.assertEqual([i for i in range(50) if dive.poll(4, i)], [31, 32, 35, 36, 41, 45, 46])

    def test_draw_domain_and_remainders(self):
        self.assertEqual(dive.pick(False, False), 4)
        for a, b, ns in ((1, 1, [5, 6, 4]), (1, 0, [5, 4]), (0, 1, [6, 4])):
            self.assertEqual([dive.pick(a, b, n) for n in range(2 * len(ns))], ns * 2)
            for raw in (None, -1, 32768):
                with self.assertRaises(ValueError):
                    dive.pick(a, b, raw)

    def test_height_includes_equality_distance_excludes_it(self):
        for lowered, y in ((0, 1.2), (1, 0.9)):
            self.assertEqual(dive.area(2, y, neighbor(2.4, -1), lowered), ('範圍內', 1))
            self.assertEqual(dive.area(2, y, 2.4, lowered), ('太遠', 0))
            self.assertEqual(dive.area(2, neighbor(y, 1), 3, lowered), ('過高', 0))


class Proposal(TestCase):
    def test_even_a_zero_result_replaces_group_but_not_number(self):
        start = (2, 25)
        for last in (0, 1):
            self.assertEqual(request.request(start, 1, 4, last), (23, 25, 0, True, False))
        self.assertIsNone(request.origin(25, True, True))
        self.assertIsNotNone(request.origin(4, True, True))

    def test_layer_call_requires_access_and_phase_or_player_exception(self):
        for access, phase, blocked in product(range(2), (1, 2), range(2)):
            actual = request.request((30, 20), 1, 1, 1, access=access, phase=phase, blocked=blocked)
            if access and (phase == 1 or blocked):
                self.assertEqual(actual, (23, 20, 0, True, False))
            else:
                self.assertEqual(actual, (30, 20, 1, False, False))

    def test_extra_effect_not_caused_by_a_group_write_alone(self):
        def result(n=5, last=1, kind=1, mode=262146):
            return request.request((1, 19), 0, n, last, kind=kind, mode=mode)[-1]

        self.assertEqual([n for n in range(1, 10) if result(n)], [4, 5, 6])
        self.assertFalse(result(mode=2) or result(last=0) or result(kind=0))

    def test_angle_measures_player_minus_ball_and_ignores_height(self):
        for p, value in (((0, 0, 1), 0), ((0, 0, -1), pi), ((1, 0, 0), pi / 2), ((-1, 0, 0), 3 * pi / 2)):
            self.assertAlmostEqual(request.aim(p, START), value, places=6)
        with self.assertRaises(ValueError):
            request.aim(ZERO, START)

    def test_origin_is_not_the_proposed_motion_or_an_unconditional_read(self):
        self.assertEqual([i for i in range(12) if request.origin(i, 1, 1)], [4, 5, 6, 9, 10])
        self.assertIsNotNone(request.origin(20, 1, 0))
        self.assertNotEqual(request.origin(20, 0, 1), request.origin(20, 1, 0))

    def test_outer_checks_precede_local_selection(self):
        self.assertIsNone(request.outward(2, mode2=True))
        self.assertIsNone(request.outward(2, flag=True, active=True))
        self.assertEqual(request.outward(2, flag=True), 0xA1A999)
        self.assertNotEqual(request.outward(0), request.outward(0, local=True))

    def test_local_request_does_not_imply_local_delivery(self):
        self.assertEqual(request.inward(0, True), (None, None))
        self.assertEqual(request.inward(16, True), (0xA57A1C, 3))
        for local in (True, False):
            self.assertEqual(request.inward(2, local), (0xA57973, 2))
        self.assertEqual(request.inward(16, False), (0xA57A55, None))

    def test_position_is_player_xz_with_zero_inserted_not_the_launch_vector(self):
        p = (-1.1, 2, 5.950625)
        self.assertEqual(relay.coordinates(p, False), (single(-1.1), 0, single(5.950625)))
        h = relay.coordinates(p, True)
        self.assertEqual(h, (-1.099609375, 0, 5.94921875))
        self.assertEqual(relay.coordinates(h, True), h)
        self.assertEqual(relay.coordinates((1e-7, 1, -0.006), True), ZERO)

    def test_long_1013_append_interval_is_pinned_to_each_reader(self):
        # A decoy call within the short search interval must not win. The final
        # loads still have to reference the same saved layer as the reader.
        layer = 'dword ptr [ebp - 8]'
        prefix = [
            ('mov', f'edx, {layer}'),
            ('add', 'edx, 0x458'),
            ('push', 'edx'),
            ('mov', 'eax, dword ptr [ebp + 0xc]'),
            ('push', 'eax'),
            ('mov', f'ecx, {layer}'),
        ]
        suffix = [
            ('mov', f'edx, {layer}'),
            ('add', 'edx, 0x400'),
            ('push', 'edx'),
            ('mov', f'ecx, {layer}'),
            ('add', 'ecx, 0x1c'),
        ]
        target = 0xA1B970
        for read, append in ((0xA25B6B, 0xA25C4B), (0x97A332, 0x97A400), (0x98A277, 0x98A39B)):
            code = [(i, *ins) for i, ins in enumerate(prefix)]
            code += [(read, 'call', hex(target)), (read + 5, 'call', '0x549600')]
            code += [(read + i, 'nop', '') for i in range(10, 55)]
            code += [(append - 5 + i, *ins) for i, ins in enumerate(suffix)]
            code.append((append, 'call', '0x549600'))
            c = SimpleNamespace(asm={target: [(0, 'ret', '8')], 1: code}.__getitem__)
            self.assertEqual(court_queue.layout(c, 1, target), ({'a2': 88}, read, append))
            code[-3] = (append - 2, 'mov', 'ecx, dword ptr [ebp - 4]')
            with self.assertRaisesRegex(ValueError, 'enqueue'):
                court_queue.layout(c, 1, target)
            code[-1] = (append + 1, 'call', '0x549600')
            with self.assertRaises(ValueError):
                court_queue.layout(c, 1, target)


class Host(TestCase):
    def test_first_one_wins_with_no_intervening_events(self):
        for first, second in ((2, 7), (7, 2)):
            r1 = host.resolve(Gate(), first, 1)
            r2 = host.resolve(r1.gate, second, 1)
            self.assertEqual((r1.fourth, r2.fourth), (1, 0))
            self.assertEqual(r2.gate, Gate(1, first))
            self.assertEqual(r1.clock, 24 if first == 2 else None)
            self.assertIsNone(r2.clock)

    def test_zero_does_not_block_next_attempt(self):
        a = host.resolve(Gate(), 2, 0)
        self.assertEqual(a, host.Reply(0, Gate()))
        self.assertEqual(host.resolve(a.gate, 7, 1).fourth, 1)

    def test_nonzero_is_not_an_equality_to_one(self):
        self.assertEqual(host.resolve(Gate(), 2, 2), host.Reply(2, Gate(), flag=1))
        self.assertEqual(host.resolve(Gate(1), 2, 2), host.Reply(0, Gate(1)))
        for last in (-1, 256):
            with self.assertRaises(ValueError):
                host.resolve(Gate(), 2, last)

    def test_missing_nodes_suppress_clock_not_key_write(self):
        for teams in ({2: 0}, {7: 1}, {}, {7: 1, 2: -1}):
            r = host.resolve(Gate(), 2, 1, teams=teams)
            self.assertTrue(r.fourth and r.gate.locked)
            self.assertEqual((r.node, r.gate.key, r.clock), (2 in teams, 2, None))

    def test_side_change_not_every_key_change(self):
        for k, expected in enumerate((20, 20, 24)):
            self.assertEqual(host.resolve(Gate(), 2, 1, k=k).clock, expected)
            self.assertIsNone(host.resolve(Gate(), 6, 1, k=k).clock)

    def test_phase_five_special_advances_phase_without_swapping_or_locking(self):
        g = Gate(phase=5)
        r = host.resolve(g, 2, 1, selected=2)
        self.assertEqual(r, host.Reply(1, Gate(phase=6), flag=1, special=True))
        for k in (0, 1):
            self.assertEqual(host.resolve(g, 2, 1, k=k, selected=2), host.Reply(0, g, flag=1))
        self.assertEqual(host.resolve(g, 7, 1, selected=2), host.Reply(0, g, flag=2))
        self.assertEqual(host.resolve(Gate(1, phase=5), 2, 1, selected=2).gate.phase, 5)

    def test_only_five_collision_numbers_clear_latch_not_the_timer(self):
        g = Gate(1, elapsed=0.75)
        self.assertEqual([i for i in range(30) if not host.drop(g, i).locked], [5, 6, 7, 10, 20])
        self.assertEqual(host.drop(g), Gate(elapsed=0.75))
        self.assertEqual(host.tick(host.drop(g), 1.5), host.drop(g))

    def test_relocking_does_not_guarantee_a_full_second(self):
        unlocked = host.drop(Gate(1, elapsed=0.75))
        g = host.resolve(unlocked, 2, 1).gate
        t = host.tick(g, 0.25)
        self.assertEqual(t, Gate(1, 2, 1))
        self.assertEqual(host.resolve(t, 7, 1).fourth, 0)
        self.assertEqual(host.tick(t, 0.125), Gate(0, 2))
        self.assertEqual(host.resolve(host.tick(t, 0.125), 7, 1).fourth, 1)

    def test_sum_rounded_before_threshold(self):
        self.assertEqual(host.tick(Gate(1, elapsed=1), 2**-24), Gate(1, elapsed=1))
        self.assertEqual(host.tick(Gate(1, elapsed=1), 2**-23), Gate())


class Layer(TestCase):
    def test_same_key_skips_ui_but_not_side_check_or_append(self):
        for layer in court_queue.LAYERS:
            diff = receive.effects(layer, 0, 1013, False, 1)
            same = receive.effects(layer, 0, 1013, True, 1)
            self.assertIsNotNone(diff[0])
            self.assertEqual(same, (None, *diff[1:]))
            self.assertIsNotNone(same[1])
            self.assertIsNotNone(same[-1])

    def test_zero_and_quick_still_have_distinct_appends(self):
        for layer in court_queue.LAYERS:
            normal = receive.effects(layer, 0, 1013, False, 0)
            quick = receive.effects(layer, 0, 1041, False, 1)
            self.assertEqual(normal[:3], (None,) * 3)
            self.assertEqual(quick[:3], (None,) * 3)
            self.assertNotEqual(normal[-1], quick[-1])

    def test_1013_or_minus_one_depends_on_layer_and_mode(self):
        def args(f):
            return [receive.effects(layer, f, 1013, False, 1)[2] for layer in court_queue.LAYERS]

        self.assertEqual(args(0), [1013, -1, -1])
        self.assertEqual(args(128), [1013, -1, 1013])

    def test_after_tip_use_saved_side_instead_of_old_player(self):
        self.assertEqual(receive.side(1013, 0, 1, 0), (True, 0))
        self.assertEqual(receive.side(1017, 0, 1, 0), (False, 0))
        self.assertEqual(receive.side(1017, 1, 0, 0), (True, 0))

    def test_no_previous_player_may_retain_side(self):
        self.assertEqual(receive.side(1013, 1, None, 0), (False, 1))
        self.assertEqual(receive.side(1013, -1, None, 0), (True, 0))

    def test_6625_conditions_are_not_the_position_update(self):
        self.assertEqual(receive.signal(1, -1, 1, 1, 0, 0, 0, 1), (1, 0, 0, 0, 0))
        self.assertEqual(receive.signal(2, 1013, 1, 0, 0, 0, 1017, 1), (0, 1, 1, 1, 1))
        self.assertEqual(receive.signal(2, 1013, 1, 0, 0, 1, 1017, 1), (0, 1, 0, 1, 0))
        self.assertEqual(receive.signal(2, 1013, 1, 1, 1, 0, 0, 1), (0, 1, 0, 1, 0))
        self.assertEqual(receive.signal(2, 1013, 1, 1, 0, 1, 0, 0), (0, 1, 1, 1, 0))

    def test_action_list_skipped_without_removal_in_two_phases(self):
        for layer, phase in product(court_queue.LAYERS, (2, 4)):
            self.assertEqual(
                pop.route(layer, phase, 128, True, 4, 1, 0), (False, False, None, None, None, False)
            )

    def test_missing_player_practice_removal_differs(self):
        for layer in court_queue.LAYERS:
            for f in (0, 128):
                result = pop.route(layer, 1, f, False, 4, 1, 0)
                self.assertEqual(result[:5], (True, True, None, None, None))
                self.assertEqual(result[5], layer != 'GamePractice' or f == 128)

    def test_third_argument_selected_by_motion_not_old_q88(self):
        for layer, q, flag in product(court_queue.LAYERS, (0, 1, 2), (0, 1)):
            a = pop.route(layer, 1, 0, True, 9, q, flag)
            b = pop.route(layer, 1, 0, True, 4, q, flag)
            self.assertNotEqual(a[2], b[2])
            self.assertEqual(a[3:], (-1, flag, True))
            self.assertEqual(b[3:], (q, q, True))


class Application(TestCase):
    def test_zero_still_copies_turns_and_enqueues_history(self):
        for no in (1, 4, 5, 6, 9):
            a = action(no, 0, 1)
            self.assertEqual(a.flag, 0)
            self.assertLess(a.put, a.ball)
            self.assertLess(a.ball, a.turn)
            self.assertLess(a.turn, a.history)
            self.assertFalse(a.award or a.immediate)
            self.assertEqual(a.no, 10 if no == 9 else no)

    def test_inherited_nonzero_nine_and_zero_ten_never_reaward(self):
        ok = action(9, -1, 1)
        miss = action(9, -1, 0)
        self.assertEqual((ok.no, ok.flag, miss.no, miss.flag), (9, 1, 10, 0))
        self.assertNotEqual(ok.history, miss.history)
        for a in (ok, miss):
            self.assertEqual(list(award.apply(award.dropped(), a, 2, 1)), [(f'{a.history:X}', award.dropped())])

    def test_turnover_and_steal_have_different_guards(self):
        self.assertEqual(aux(3, 2, 1, 0, 1, 0, 0, 0, 0, 0, 0), (0, 1, 0, 0, 0, 0))
        self.assertEqual(aux(3, 0, 1, 1, 1, 0, 0, 0, 0, 0, 0), (1, 1, 0, 1, 0, 1))
        self.assertEqual(aux(3, 2, 0, 1, 0, 0, 0, 0, 0, 0, 0), (1, 0, 0, 0, 0, 1))

    def test_other_side_effect_needs_active_path_and_either_ball_condition(self):
        for flags, ok in [
            ((0, 1, 0, 0, 0), 1),
            ((1, 1, 0, 0, 1), 0),
            ((1, 0, 1, 0, 1), 1),
            ((0, 0, 1, 1, 1), 0),
        ]:
            self.assertEqual(aux(2, 2, 0, 1, 1, *flags, 1), (0, 0, ok, 0, ok, 1))
            self.assertEqual(aux(2, 2, 0, 1, 1, *flags, 0), (0, 0, 0, 0, 0, 1))

    def test_role_distribution_depends_on_flag_at_call(self):
        for flag, clear in product(range(2), repeat=2):
            rows = list(award.roles(2, flag, clear))
            skipped = flag and not clear
            self.assertEqual([r[3] for r in rows], [3, 1, 3, 2, 2, 2] if skipped else [2, 1, 2, 3, 3, 3])
            self.assertEqual(sum(r[4] for r in rows), 0 if skipped else 5)
            self.assertEqual([r[0] for r in rows if r[-1]], [2])

    def test_4_changes_key_before_state_is_drained(self):
        state = award.dropped()
        self.assertEqual(state, (7, 1, 2, 1, ()))
        queued, swapped, j = list(award.apply(state, action(4, 1, 0), 2, 1))
        self.assertEqual(queued[1], (7, 1, 2, 1, (1,)))
        self.assertEqual(swapped[1], (2, 7, 2, 1, (1,)))
        self.assertEqual(j[1], swapped[1])
        self.assertEqual(list(award.drain(j[1])), [('4806A0', (2, 7, 1, 2, ()))])

    def test_other_numbers_backup_already_overwritten_state(self):
        for n in (1, 2, 3, 5, 6, 7):
            values = list(award.apply(award.dropped(), action(n, 1, 0), 2, 1))
            self.assertEqual(values[-2], ('4E2484', (2, 7, 1, 1, (1,))))
            self.assertEqual(list(award.drain(values[-1][1]))[-1][1], (2, 7, 1, 1, ()))

    def test_phase_nine_blocks_backup_of_keys_not_queue(self):
        p = list(award.apply(award.dropped(), action(4, 1, 0), 2, 9))[-1][1]
        self.assertEqual(list(award.drain(p))[-1][1], (7, 1, 1, 2, ()))
        repeated = list(award.apply(award.dropped(), action(4, 1, 0), 7, 1))[-1][1]
        self.assertEqual(repeated[:2], (7, 7))

    def test_added_second_state_can_reverse_result(self):
        b = award.dropped()._replace(pending=(1, 2))
        self.assertEqual([z[1][2:] for z in award.drain(b)], [(1, 2, (2,)), (2, 1, ())])
        with self.assertRaises(ValueError):
            list(award.drain(b._replace(pending=(4,))))

    def test_shot_timer_not_part_of_every_pickup(self):
        self.assertEqual(award.expire(0, 0.5, 0.25, 0.5, 0), (0.5, False, None))
        self.assertEqual(award.expire(1, 0.25, 0.25, 0.5, 0), (0.5, False, None))
        self.assertEqual(award.expire(1, 0.5, 0.25, 0.5, 1), (0.75, True, None))
        self.assertEqual(award.expire(1, 0.5, 0.25, 0.5, 0), (0.75, True, 2))

    def test_post_state_clocks_advance_independently(self):
        self.assertEqual(award.post(1.875, 0.125, 0, 3, 2), (2, 0, 3))
        self.assertEqual(award.post(2, 0.125, 0, 3, 1), (0, 1, 3.125))
        self.assertEqual(award.post(0, 0.125, 1, 3, 1), (0, 1, 3.125))


class Draw(TestCase):
    def test_pickup_sound_pairs_are_layout_specific(self):
        for k, nums in enumerate(((43, 44), (54, 56), (43, 44))):
            for arg, num in enumerate(nums, 1):
                self.assertEqual(render.sound(k, 0, 1, 3, arg)[1], num)
                self.assertEqual(render.sound(k, 1, 0, 3, arg), (None,) * 3)

    def test_busy_test_gates_one_turnover_arm(self):
        self.assertIsNone(render.sound(1, 0, 1, 6, 8)[1])
        self.assertEqual(render.sound(1, 0, 0, 6, 8)[1], 'st_cv_turnover')
        self.assertEqual(render.sound(2, 0, 1, 6, 8)[1], 'cv_turnover')
        with self.assertRaises(ValueError):
            render.sound(1, 0, 1, 3, 8)

    def test_zero_record_does_not_unlink_or_zero_the_mode(self):
        self.assertEqual(history.visual('J', 0, False, 7), history.View(False, 7))
        self.assertEqual(history.visual('J', 0, True, 7), history.View(True, 7, 1))
        first = history.visual('J', 1, False, 7)
        second = history.visual('J', 0, first.link, first.owner)
        self.assertEqual((second.owner, second.reset, second.previous), (2, None, 1))

    def test_event_and_history_link_writes_differ(self):
        self.assertEqual(history.visual('J', 1, True, 7), (True, 2, 1, 0, None, None))
        self.assertEqual(history.visual('BallIn', 1, True, 7), (True, 2, None, 0, 0, None))
        self.assertEqual(history.visual('CatchIn', 1, True, 7), (True, 2, None, 0, 0, 1))
        self.assertEqual(history.visual('CatchIn', 0, True, 7), history.View(True, 7))

    def test_loose_state_preempts_link_interpolation_and_solution(self):
        for mode, linked in product(range(4), range(2)):
            choice = view.source(2, mode, linked, curve=True, ok=True, reached=True)
            self.assertEqual(choice, ('B+1212', 0x915535, 3, False))

    def test_no_actor_or_no_query_not_a_zero_vector(self):
        self.assertIsNone(view.source(1, 0, False).via)
        self.assertEqual(view.source(1, 2, True), ('無', None, 2, False))
        self.assertEqual(view.source(1, 2, True, curve=True), ('無', None, 3, False))
        self.assertEqual(view.source(1, 2, True, curve=True, ok=True).source, '解')
        self.assertNotEqual(view.source(1, 1, True).via, view.source(1, 1, True, reached=True).via)

    def test_actor_before_view_can_advance_capture_by_one_visit(self):
        early = view.order(1, 1, True)
        late = view.order(1, 1, False)
        self.assertEqual((early[0], early[2].capture), (2, True))
        self.assertEqual((late[0], late[2].capture), (7, False))
        self.assertEqual(early[3:], late[3:])
        self.assertEqual(late[-1], early[2])
        self.assertFalse(view.order(1, 0, True)[-1].capture)

    def test_same_position_can_leave_different_modes(self):
        early = view.order(2, 1, True)
        late = view.order(2, 1, False)
        self.assertEqual(early[2], late[2])
        self.assertEqual((early[4], late[4]), (3, 0))
        self.assertEqual(early[5], late[5])

    def test_mark_and_ball_flag_not_complements(self):
        self.assertEqual(view.mark(0, 0, 0, 0, 0), (0, 0x480A95))
        self.assertEqual(view.mark(0, 1, 1, 0, 0), (0, None))
        self.assertEqual(view.mark(1, 1, 1, 1, 0), (1, 0x480A78))
        self.assertEqual(view.mark(0, 1, 0, 1, 1), (1, None))

    def test_two_second_marker_and_ten_second_nodes_include_equality(self):
        state = True, 0, ()
        for step in range(1, 82):
            armed, t, trail, cleared, removed = view.retain(*state, 0.125)
            self.assertEqual((cleared, removed), (step == 17, int(step == 81)))
            self.assertEqual(armed, step <= 16)
            self.assertEqual(t, min(step, 17) * 0.125)
            self.assertEqual((trail[0], trail[-1]), (max(10 - step * 0.125, 0), 9.875))
            state = armed, t, trail

    def test_initial_append_can_itself_age_out(self):
        self.assertEqual(view.retain(True, 0, (1, 3), 11), (False, 11, (), True, 3))
        with self.assertRaises(ValueError):
            view.retain(True, 0, (), 0)


def animation(frames, *markers, name='test'):
    atoms = tuple(Event(pack('<f', i / frames), e, single(i / frames)) for i, e in markers)
    return Clip('synthetic', 0, 0, name, b'', 30, frames, b'', atoms)


def fixture(name, atom, *, fraction=0.125, ball_keys=3, extra=False, bones=(b'BALL', b'ORIGIN')):
    # First matching event is after an unrelated one; rest of track arrays have asymmetric sizes.
    def label(text):
        return (text + b'\0').ljust(65, b'_')

    raw = b'SAMF\2\0\0\0' + bytes(65 + 8 + 65) + pack('<I', len(bones))
    raw += b''.join(label(b) + bytes(109) for b in bones) + pack('<I', 1)
    raw += label(name) + pack('<ifi', 0, 30, 4) + label(b'None') + bytes(5) + label(b'None') * 4
    raw += pack('<If', 3, 0) + label(b'Other')
    event = len(raw)
    raw += pack('<f', fraction) + label(atom) + pack('<f', 0) + label(atom) + pack('<I', 2 + extra)
    for i, count in enumerate((ball_keys, 4)):
        raw += pack('<I', count) + b''.join(pack('<4f16x', k / 4, k, 0, 10 * i - k) for k in range(count))
    if extra:
        raw += pack('<I', 0)
    return raw, event


def scan(data, gameplay=True):
    sc = Scan(lambda *_: None, gameplay=gameplay)
    sc.entry('sap', 'sample.sap', data)
    return sc


class Selection(TestCase):
    def test_ten_numbers_exhaust_three_playback_paths(self):
        self.assertIsNone(clips.path(0))
        self.assertIsNone(clips.path(11))
        self.assertEqual([i for i in range(1, 11) if clips.path(i) == clips.path(10)], [1, 2, 3, 7, 8, 10])
        self.assertEqual([i for i in range(1, 11) if clips.path(i) == clips.path(4)], [4, 5, 6])
        self.assertEqual(clips.path(9)[2], 0x535FCF)

    def test_first_query_does_not_substitute_for_unambiguous_playback(self):
        names = [f'move{i}' for i in range(1, 11)]
        data = {(tag, name): [animation(8, name=name)] for tag, name in product(('M', 'F'), names)}
        idx = SimpleNamespace(get=lambda tag, name: data.get((tag, name), ()))
        motions = {(23, i): [SimpleNamespace(name=name, condition='direct')] for i, name in enumerate(names, 1)}
        self.assertEqual(len(clips.collect(idx, motions)), 20)
        first = data['F', 'move6'][0]
        self.assertIsNone(sample.first(idx, 'M', 'other'))
        data['F', 'move6'].append(animation(16, name='move6'))
        self.assertIs(sample.first(idx, 'F', 'move6'), first)
        with self.assertRaisesRegex(ValueError, '23:6 F'):
            clips.collect(idx, motions)

    def test_lookup_of_four_for_five_or_six_is_a_separate_operation(self):
        numbers = (1, 4, 5, 6, 9, 10)
        self.assertEqual([sample.lookup(n, True) for n in numbers], [None, 4, 4, 4, 9, None])
        self.assertFalse(any(sample.lookup(n, False) for n in numbers))

    def test_only_selected_names_keep_dive_layout(self):
        data, _ = fixture(b'other', b'CatchIn')
        self.assertFalse(scan(data).dive_tracks)
        data, _ = fixture(origins.DIVE_NAMES[1], b'CatchIn')
        self.assertFalse(scan(data, False).dive_tracks)
        self.assertEqual(list(scan(data).dive_tracks), [('sap/sample.sap', 0)])

    def test_explicit_catch_uses_first_event_tie_and_two_track_offsets(self):
        data, header = fixture(origins.DIVE_NAMES[0], b'CatchIn')
        sc = scan(data)
        self.assertFalse(sc.origins)
        layout = sc.dive_tracks['sap/sample.sap', 0]
        self.assertEqual(layout.spans, {b'ORIGIN': (1, 4), b'BALL': (0, 3)})
        value = layout.sample
        self.assertEqual((value.event_offset, value.fraction, value.key), (header, 0.125, 1))
        self.assertEqual(value.origin.offset - value.ball.offset, 4 + 32 * 3)
        for key, z in ((value.origin, 9), (value.ball, -1)):
            self.assertEqual(key.xyz, (1, 0, z))
            self.assertEqual(unpack_from('<3f', data, key.offset + 4), key.xyz)

    def test_missing_event_neither_selects_ballin_nor_reads_a_fallback_key(self):
        data, _ = fixture(origins.DIVE_NAMES[0], b'BallIn', ball_keys=0)
        layout = scan(data).dive_tracks['sap/sample.sap', 0]
        self.assertEqual(layout, (2, {b'ORIGIN': (1, 4), b'BALL': (0, 0)}, None))
        self.assertEqual(origins.nearest(4, 1), (4, 4))

    def test_same_label_and_shootout_do_not_contaminate_catch_lookup(self):
        data, _ = fixture(origins.DIVE_NAMES[1], b'ShootOut')
        sc = scan(data)
        key = 'sap/sample.sap', 0
        self.assertEqual(sc.origins[key].origin.xyz, (1, 0, 9))
        self.assertIsNone(sc.dive_tracks[key].sample)

    def test_explicit_event_without_valid_key_is_not_a_miss(self):
        for args in ({'ball_keys': 1}, {'fraction': 1}, {'fraction': float('nan')}):
            data, _ = fixture(origins.DIVE_NAMES[0], b'CatchIn', **args)
            with self.assertRaises(ValueError):
                scan(data)

    def test_extra_track_or_absent_origin_do_not_guess_ordinals(self):
        for args in ({'extra': True}, {'bones': (b'BALL', b'Other')}):
            data, _ = fixture(origins.DIVE_NAMES[0], b'CatchIn', **args)
            self.assertFalse(scan(data).dive_tracks)

    def test_absolute_sum_not_distance_between_tracks(self):
        self.assertEqual(sample.ratio(1.25, -0.5, 0.75), (1.25, 1))
        self.assertEqual(sample.ratio(1.25, -0.5, -0.75), (1.25, 1))
        self.assertEqual(sample.ratio(1, 0, 0), (0, None))
        with self.assertRaises(ValueError):
            sample.ratio(-1, 1, 1)


class Notifications(TestCase):
    def test_ballin_at_four_can_queue_sound_not_another_award(self):
        for n, team in product((4, 5, 6, 9), range(2)):
            got = events.receive('BallIn', n, team, 3, True, 2)
            self.assertEqual(got, events.Effects(team + 1 if n == 4 else None))

    def test_catchin_sets_character_byte_independently_of_extra_award(self):
        self.assertEqual(events.receive('CatchIn', 4, 0, 0, True, 2), (None, True, True, None, None))
        self.assertEqual(events.receive('CatchIn', 4, 0, 7, True, 2), (None, True, False, None, None))
        self.assertEqual(events.receive('CatchIn', 4, 0, 3, False, 2), (None, True, False, None, None))
        for k, seconds in enumerate((20, 20, 24)):
            self.assertEqual(events.receive('CatchIn', 4, 0, 3, True, k), (None, True, True, 0x530282, seconds))
        with self.assertRaises(ValueError):
            events.receive('SnCatch', 4, 0, 3, True, 2)

    def test_v89_needs_a_different_flag_from_the_extra_award(self):
        self.assertFalse(events.notify(3, 0, True, 1))
        for marker in (2, 7):
            self.assertTrue(events.notify(marker, 0, True, 0))
            self.assertFalse(events.notify(marker, 0, False, 1))
            for f in (4, 32, 128):
                self.assertFalse(events.notify(marker, f, True, 0))
                self.assertTrue(events.notify(marker, f, True, 1))
            self.assertFalse(events.notify(marker, 16, True, 1))

    def test_animend_requires_type_not_hold_and_current_group(self):
        self.assertEqual(events.end(True, 'AnimEnd', False, 23), (1, 1, 1, 1, 1))
        self.assertEqual(events.end(True, 'AnimEnd', False, 29), (0, 1, 1, 0, 1))
        for args in ((True, 'AnimEnd', True), (False, 'AnimEnd', False), (True, 'CatchIn', False)):
            self.assertFalse(any(events.end(*args, 23)))

    def test_one_transition_shifts_both_markers_and_end(self):
        for atom in ('BallIn', 'CatchIn'):
            c = animation(46, (1, 'SnDiving'), (6, atom), (8, 'SnCatch'))
            for previous in (0, 1):
                w, ticks = notices.sweep(c, previous)
                self.assertEqual(w.transition, single(0.1) if previous else 0)
                self.assertEqual(notices.at(ticks, atom), 2 + previous)
                self.assertEqual(notices.at(ticks, 'SnCatch'), 3)
                self.assertEqual(notices.at(ticks, 'AnimEnd'), 12 + previous)
                self.assertIsNone(notices.at(ticks, 'PassOut'))

    def test_file_order_on_last_tick_is_not_event_type_order(self):
        for a, b in (('SnCatch', 'BallIn'), ('BallIn', 'SnCatch')):
            ticks = notices.sweep(animation(8, (5, a), (5, b)))[1]
            self.assertEqual(ticks[-1].notices, (a, b, 'AnimEnd'))
        self.assertEqual(notices.sweep(animation(35))[1][-1].notices, ('AnimEnd',))

    def test_c_can_be_in_nine_while_d_emits_old_four_notice(self):
        old = notices.sweep(animation(46, (6, 'BallIn')))[1]
        new = notices.sweep(animation(16, (6, 'BallIn')))[1]
        rows = list(notices.shift(old, new, 4, 1))
        self.assertEqual(rows[0][4:8], (4, 0, '', 4))
        self.assertEqual(rows[2][1:4], (4, 3, 'BallIn'))
        self.assertEqual(rows[3], (4, 9, 1, '', 4, 3, 'BallIn', 9, 9))
        self.assertEqual(rows[-1][3], 'AnimEnd')
        self.assertEqual(len(rows), 8)

    def test_changing_one_tick_sooner_or_omitting_transition(self):
        clip = animation(46, (6, 'CatchIn'))
        old = notices.sweep(clip)[1]
        new = notices.sweep(animation(40))[1]
        ahead = notices.sweep(clip, False)[1]
        rows = list(notices.shift(old, new, 3, 0))
        self.assertFalse(any(row[3] or row[6] for row in rows[:3]))
        self.assertEqual(rows[2][7:], (10, 10))
        diff = list(notices.shift(old, new, 3, 0, ahead))
        self.assertEqual(diff[2][6], 'CatchIn')
        for n in (1, len(ahead) + 1):
            with self.assertRaises(ValueError):
                list(notices.shift(old, new, n, 0, ahead))


class SecondPress(TestCase):
    def test_second_press_uses_next_step_for_u_first_step_for_c(self):
        u, armed, edge, held_value, t, check = quick.double(0.125, 0.0625, 4, 3)
        self.assertEqual((u, armed, edge, held_value, t), (0.0625, 1, 31, 128, 0.125))
        self.assertTrue(check.send)

    def test_upper_bounds_differ_by_one_float(self):
        for a, b in product((-1, 0, 1), repeat=2):
            u, _, edge, _, _, check = quick.double(neighbor(0.2, a), neighbor(0.2, b), 4, 1)
            self.assertEqual(edge, 31 if b <= 0 else 30)
            self.assertEqual(u, neighbor(0.2, b) if b <= 0 else 0)
            self.assertEqual(check.send, a < 0 and b <= 0)
        self.assertEqual(quick.double(0.125, 0, 4, 1)[2], 30)

    def test_old_number_can_block_31_even_after_group_23(self):
        for n in (19, 20, 25):
            trial = quick.double(0.125, 0.125, n, 2)
            self.assertEqual(trial[2], 31)
            self.assertEqual(trial[-1], (True, True, False, False, False))

    def test_skill_gate_and_pending_motion_are_separate(self):
        args = (23, 4, 1, True, 0.125)
        for fields in ({'notification': 30}, {'phase': 5}, {'blocked': True}, {'pending': 42}, {'pending': 43}):
            self.assertFalse(any(quick.quick(*args, **fields)))
        for g, r, s in ((23, 4, 1), (2, 1, 1), (23, 0, 1), (23, 1, 0)):
            self.assertEqual(quick.quick(g, 4, r, s, 0.125), (True, False, False, False, False))

    def test_clear_both_actions_before_lookup_and_call(self):
        for n, r in product((4, 5, 6), (1, 2, 3)):
            args = (23, n, r, True, 0.125)
            self.assertEqual(quick.quick(*args, access=False), (True, True, True, False, False))
            self.assertEqual(quick.quick(*args, found=False), (True, True, True, True, False))
            self.assertTrue(all(quick.quick(*args)))

    def test_queue_order_controls_inheritance_not_delivery(self):
        direct = list(quick.ordered(0, 4, 1, (1013, 1041)))
        reverse = list(quick.ordered(0, 4, 1, (1041, 1013)))
        self.assertEqual(direct, [(1013, 0, 1, 4, 1, 1), (1041, 1, -1, 9, 1, 0)])
        self.assertEqual(reverse, [(1041, 0, -1, 10, 0, 0), (1013, 0, 1, 4, 1, 1)])
        self.assertEqual(list(quick.ordered(1, 5, 0, (1013, 1041)))[-1][3:], (10, 0, 0))
        with self.assertRaises(ValueError):
            list(quick.ordered(1, 4, 0, (1003,)))


class Search(TestCase):
    def setUp(self):
        self.people = targets.six()
        self.owner = self.people[2]._replace(group=23, no=4)
        self.people[2] = self.owner

    def find(self, **options):
        return targets.find(self.people.values(), self.owner, (0, 0, 1), **options)

    def test_distance_wins_even_if_behind_and_opponent_is_closer(self):
        result = self.find()
        self.assertEqual(result, ('三維', 1, self.people[1]))
        self.people[1] = self.people[1]._replace(group=23)
        self.assertEqual(self.find().key, 3)

    def test_raising_y_changes_search_but_not_flat_distance(self):
        self.people[1] = self.people[1]._replace(point=(0, 7, 0))
        self.assertEqual(self.find().key, 3)
        self.people[3] = self.people[3]._replace(ready=False)
        self.assertEqual(self.find().key, 1)

    def test_ties_keep_first_enumerated_player(self):
        self.people[3] = self.people[3]._replace(point=ZERO)
        self.assertEqual(self.find().key, 1)
        self.people = dict(reversed(list(self.people.items())))
        self.assertEqual(self.find().key, 3)

    def test_group_nine_only_for_fallback(self):
        self.people[1] = self.people[1]._replace(group=9)
        self.assertEqual(self.find(flag=True).key, 3)
        self.people[3] = self.people[3]._replace(group=23)
        self.assertEqual(self.find(), ('朝向', 0, None))
        self.assertEqual(self.find(flag=True), ('朝向', 1, self.people[1]))

    def test_fallback_can_choose_farther_better_aligned_target(self):
        self.people[1] = self.people[1]._replace(group=9)
        self.people[3] = self.people[3]._replace(group=9, point=(0, 0, 17))
        self.assertEqual(self.find(flag=True), ('朝向', 3, self.people[3]))

    def test_later_lookup_miss_does_not_rescan(self):
        self.assertEqual(self.find(absent=(1,)), ('三維', 1, None))

    def test_player_team_and_manager_team_can_diverge(self):
        self.assertEqual(self.find(team=1).key, 7)
        self.assertEqual(self.find(team=1, mode=2).key, 1)
        self.assertEqual(self.find(local=1).key, 3)

    def test_trace_emits_only_examined_loops(self):
        log = []

        def trace(name, *row):
            log.append(name)

        self.find(trace=trace)
        self.assertEqual(log, ['pick-targets'] * 6)
        log.clear()
        self.people[1] = self.people[1]._replace(group=9)
        self.people[3] = self.people[3]._replace(group=9)
        self.find(trace=trace)
        self.assertEqual(log, ['pick-targets'] * 6 + ['pick-fallback'] * 6)


class End(TestCase):
    def test_non_nine_uses_flag_and_phase_not_player_role(self):
        for flag, stand, run in ((0, 19, 25), (1, 6, 16)):
            self.assertEqual(finish.finish(4, flag, 1, True, 16)[1:3], (2, run))
            self.assertEqual(finish.finish(4, flag, 1, False, 16)[1:3], (1, stand))
            self.assertEqual(finish.finish(4, flag, 5, True, 16)[1:3], (1, stand))

    def test_test_for_ten_is_after_movement_proposal(self):
        failed = finish.finish(10, 0, 1, True, 16)
        self.assertTrue(failed.check)
        self.assertEqual(finish.resume(failed, 10, 3, 2, 1), (2, 25, False))
        after = finish.finish(4, 1, 1, True, 10)
        self.assertEqual(finish.resume(after, 4, 1, 2, 1), (2, 10, True))

    def test_nine_missing_target_and_missing_access_are_different(self):
        early = finish.finish(9, 1, 5, True, 16)
        denied = finish.finish(9, 1, 5, True, 16, found=True)
        self.assertEqual(early[1:3], (2, 16))
        self.assertFalse(early.check)
        self.assertEqual(finish.resume(early, 9, 1, 1, 5), (1, 6, False))
        self.assertEqual(denied[1:4], (None,) * 3)
        self.assertNotEqual(early.timer, denied.timer)
        self.assertNotEqual(early.flag, denied.flag)
        with self.assertRaises(ValueError):
            finish.resume(denied, 9, 1, 2, 1)

    def test_nine_with_target_and_access_can_pass_regardless_of_movement(self):
        for s, kind in ((False, 17), (True, 18)):
            path = finish.finish(9, 1, 1, False, 16, found=True, access=True, d=6.75, s19=s)
            self.assertEqual((path.kind, path.reset, path.check), (kind, True, False))
        with self.assertRaisesRegex(ValueError, 'target distance'):
            finish.finish(9, 1, 1, False, 16, found=True, access=True)

    def test_eight_and_eighteen_excluded_twelve_included(self):
        for v, expected in [(8, [NEAR, NEAR, MID]), (12, [MID, MID, MID]), (18, [MID, NEAR, NEAR])]:
            self.assertEqual([finish.branch(neighbor(v, i))[1] for i in (-1, 0, 1)], expected)
        self.assertNotEqual(finish.branch(neighbor(12, -1))[0], finish.branch(12)[0])

    def test_two_subtests_cannot_be_collapsed_when_length_changes(self):
        self.assertEqual(finish.branch(11, 7)[1], NEAR)
        self.assertEqual(finish.branch(12, 7)[1], MID)
        for d in (-1, float('inf')):
            with self.assertRaises(ValueError):
                finish.branch(d)


class Pass(TestCase):
    def test_direction_cases_ends_not_both_in_back_sector(self):
        self.assertEqual([angle(v, 0) for v in (45, 135, 179, 180)], [1, 2, 2, 3])
        self.assertEqual(angle(90, 1), 4)
        for i in range(1, 5):
            a = passes.decision(NEAR, 17, 1, i)
            b = passes.decision(MID, 17, 1, i)
            self.assertEqual((a.no, b.no), (185 + i, 189 + i))
            self.assertEqual((a.take, b.take), (16, 2))

    def test_custom_frame_is_isolated_from_ordinary_short_pass(self):
        code = [
            (0, 'push', '0xba'),
            (1, 'push', '9'),
            (2, 'mov', 'ecx, dword ptr [ebp - 0xcc]'),
            (3, 'call', '0x534cf0'),
            (4, 'ret', '8'),
        ]
        c = SimpleNamespace(asm=lambda _: code)

        def parse():
            return passing_launch.Flow(c, NEAR, None, frames={NEAR: passes.FRAME}, expected={NEAR: (0, 0, 0)})

        flow = parse()
        self.assertEqual(flow.number(3, 9, None), '186')
        self.assertIsNone(flow.frame.delay)
        self.assertEqual(passing_flight.FRAMES[SHORT].this, 0x338)
        code[2] = (2, 'mov', 'ecx, dword ptr [ebp - 0x338]')
        with self.assertRaises(ValueError):
            parse().number(3, 9, None)

    def test_replacement_cases_never_supplied_as_original_numbers(self):
        self.assertEqual([passes.result(True, True, i) for i in (0, 1)], [-4, -5])
        self.assertEqual(passes.result(True, True, 0, raw=32767), 0)
        self.assertEqual(passes.result(True, False, 0), 0)
        for n, kind, fn in product((0, -4, -5), (17, 18), (NEAR, MID)):
            p = passes.decision(fn, kind, n, 2)
            self.assertEqual((p.take, chain.pending(p.no, kind, n)), (10, 10))

    def test_positive_override_after_direction(self):
        self.assertEqual(passes.result(False, True, 0, inside=False), 1)
        self.assertEqual(passes.result(False, True, 0, inside=True, raw=32767), 1)
        for i, override in enumerate((40, 41, 39, 38)):
            n = passes.result(False, True, i, inside=True, flag=True, raw=32767)
            self.assertEqual(n, i + 6)
            self.assertEqual(passes.decision(MID, 18, n, 4).take, override)
            self.assertEqual(chain.pending(193, 18, n, 1), override)

    def test_status_and_motion_are_bounded(self):
        for value in ((NEAR, 17, -6, 1), (MID, 2, 0, 2), (NEAR, 17, 1, 5)):
            with self.assertRaises(ValueError):
                passes.decision(*value)
        for value in ((185, 17, 0), (194, 17, 1), (186, 18, 1)):
            with self.assertRaises(ValueError):
                chain.pending(*value)

    def test_branch_and_formula_can_use_different_players(self):
        a = passes.timing(6.75, 3, 0, 0.5, 0.25)
        b = passes.timing(12, 3, -4, 0.5, 0.25, bonus=5)
        self.assertEqual((a[0], b[0]), (NEAR, MID))
        self.assertEqual(a[1:], b[1:])
        self.assertAlmostEqual(a[1], 3 / 13.5 + 0.1)
        self.assertEqual(a[2], single(a[1] + 0.25))
        self.assertEqual(passes.timing(6.75, 6.75, 1, 0.5, 0.25), (NEAR, 0.5, 0.75))
        self.assertEqual(passes.timing(6.75, 6.75, 1, 0.5, 0.25, bonus=1.5)[1], single(0.45))

    def test_lookup_number_not_pending_number(self):
        for fn, m in ((NEAR, 186), (MID, 190)):
            p = passes.decision(fn, 18, 1, 1)
            self.assertEqual((p.take, p.no, chain.pending(p.no, 18, 1, 4)), (5, m, 8))
        self.assertEqual(play(8, True, False), (False, 8, 0))
        self.assertEqual(play(8, False, True), (True, 1, 0))
        self.assertEqual(play(8, False, False), (True, None, None))

    def test_sender_and_receiver_disagree_on_equality(self):
        self.assertTrue(delay(1, 0, 0.125, 0.125)[0])
        self.assertEqual(list(chain.watches(0.125, 0.125)), [(1, 0, False), (2, 0.125, True)])
        with self.assertRaisesRegex(ValueError, 'bounded'):
            list(chain.watches(10, 0.01))

    def test_original_key_timing_examples(self):
        for d, incoming, expected, step in ((6.75, 0.2, 0.8333334, 7), (12, 0.26666668, 1.1555556, 10)):
            combined = passes.timing(d, d, 1, 0.53333336, incoming)[2]
            self.assertEqual(combined, single(expected))
            checks = list(chain.watches(combined, 0.125))
            self.assertEqual(checks[-1], (step, (step - 1) * 0.125, True))
            self.assertFalse(any(t[-1] for t in checks[:-1]))


class Six(TestCase):
    def setUp(self):
        self.start = example.start(Rect(7.5, single(9.8), -7.5, single(-9.8)))
        self.series = example.windows(self.start)
        self.scenes = example.probes(self.start, self.series, 12, lambda *_: None)

    def test_previous_movement_step_is_replayed_not_typed(self):
        self.assertEqual(self.start.tick, 5)
        self.assertEqual(self.start.point, (single(1.661579e-7), 1, single(5.9506254)))
        self.assertNotEqual(self.start.point[2], single(5.950625))
        self.assertEqual(self.start.velocity, FALL)
        self.assertEqual(self.series[6].total, 0.125)

    def test_reader_windows_open_close_and_open_again(self):
        self.assertEqual([i for i, w in self.series.items() if w.new][:2], [8, 13])
        ok = []
        for i, w in self.series.items():
            trial = example.attempt(2, i, (30, 20), self.start.players[2], w.result.point)
            if trial.pc:
                ok.append(i)
        self.assertEqual(ok, [8, *range(11, 22)])

    def test_earlier_dive_only_after_changing_pose(self):
        (normal,) = self.scenes['卡位']
        (jump,) = self.scenes['撲球']
        self.assertEqual(normal, (2, 8, 0x5270AE, 1, 1, (23, 20)))
        self.assertEqual(jump, (2, 7, 0x4C8C5F, 4, 1, (23, 19)))
        for pair in ((29, 1), (30, 20), (4, 10)):
            still = example.attempt(2, 7, pair, self.start.players[2], self.series[7].result.point, press=True)
            self.assertIsNone(still.pc)

    def test_missing_and_locked_are_different_routes_to_zero(self):
        far = example.settle(self.scenes['遠處'])
        locked = example.settle(self.scenes['已鎖'], True)
        self.assertEqual(far.jobs, ((6, 4, 0),))
        self.assertEqual(locked.jobs, ((2, 4, 0),))
        self.assertNotEqual(far.replies[0].gate.locked, locked.replies[0].gate.locked)
        for result in (far, locked):
            self.assertEqual(result.ball, award.dropped())
            self.assertEqual(result.source, 'B+1212')
            self.assertIsNone(result.winner)

    def test_roll_and_dive_differ_at_backup_not_at_winner(self):
        roll = example.settle(self.scenes['滾地'])
        jump = example.settle(self.scenes['撲球'])
        self.assertEqual((roll.winner, jump.winner), (2, 2))
        self.assertEqual((roll.ball.backup, jump.ball.backup), (1, 2))
        self.assertEqual(roll.roles, jump.roles)

    def test_competing_successes_same_geometry_reversed_order(self):
        self.assertEqual(self.scenes['2先'], self.scenes['7先'][::-1])
        two = example.settle(self.scenes['2先'])
        seven = example.settle(self.scenes['7先'])
        self.assertEqual(two.ball, (2, 7, 1, 1, ()))
        self.assertEqual(seven.ball, (7, 7, 1, 2, ()))
        self.assertEqual(two.roles, (2, 1, 2, 3, 3, 3))
        self.assertEqual(seven.roles, (3, 3, 3, 2, 1, 2))
        for r in (two, seven):
            self.assertEqual([reply.fourth for reply in r.replies], [1, 0])
            self.assertEqual((r.winner, r.actor), (r.jobs[0][0], r.jobs[0][0]))
            self.assertEqual((r.mode, r.source), (0, 'D 的 BALL'))

    def test_both_history_entries_can_arrive_without_an_award(self):
        r = example.settle(self.scenes['都未過'], True)
        self.assertEqual(r.jobs, ((2, 1, 0), (7, 4, 0)))
        self.assertEqual(r.ball, award.dropped())
        self.assertEqual(r.roles, (3, 3, 3, 2, 2, 2))

    def test_reject_missing_offer_and_mixed_ticks(self):
        for group in (
            (),
            self.scenes['卡位'] + self.scenes['撲球'],
            (example.Attempt(2, 7, None, None, None, (29, 1)),),
        ):
            with self.assertRaisesRegex(ValueError, 'simultaneous'):
                example.settle(group)
