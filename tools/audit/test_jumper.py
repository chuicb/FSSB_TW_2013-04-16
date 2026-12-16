"""11:3 after 22:2. Synthetic records, clips and curves only; no file, PE, clock or client required."""

from dataclasses import replace
from decimal import Decimal
from itertools import product
from struct import pack
from unittest import TestCase
from xml.etree.ElementTree import fromstring

import jumper_attempt as inputs
import jumper_ball as ball
import jumper_curve as curve
import jumper_draw as rolls
import jumper_edges as edges
import jumper_example as example
import jumper_expiry as expiry
import jumper_flight as flight
import jumper_notices as notices
import jumper_order as order
import jumper_origin as origin
import jumper_play as play
import jumper_pool as pool
import jumper_relay as relay
import jumper_release as release
import jumper_route as route
import jumper_score as score
import jumper_shared as shared
import jumper_side as side
import jumper_sounds as sounds
import jumper_view as view
import solutions
from client import single
from jumper_edges import BOARD, GOAL, RIM
from opening_pairs import SIX
from origins import Sample, TrackKey
from passing_precision import value, word
from passing_ranges import neighbor
from passing_skills import draw
from pick_award import Possession
from releases import query_time
from steal_event import State
from steal_notices import sweep
from step_spatial import ZERO, vec
from timelines import Clip, Event

DT = 0.125
TIMES = notices.Timing(5, 12)


def clip(frames=42, key=15, name='ShootOut'):
    f = single(key / frames)
    return Clip('example', 1, 40, 'test', b'', 30, frames, b'', (Event(pack('<f', f), name, f),))


def marker():
    f = single(15 / 42)
    return Sample(
        451,
        42,
        f,
        15.0,
        15,
        61,
        TrackKey(59, 42, 2100, f, (0, 0, 0.75)),
        TrackKey(60, 42, 3100, f, (0, 1, 0.25)),
    )


def grid():
    return solutions.Grid((2.3, 3.5, 4.8, 6.0, 7.5), (34.0, 70.0, 106.0, 142.0))


def vector(*v):
    return ' '.join(f'{x:.6f}' for x in v)


# First segment: x = 1 + 2t, y = 2 + 2t − 4t², z = 0. Next has a deliberate jump.
FIRST = 0, 2, 1, -4, 2, 2, 0, 0, 0
NEXT = 0, -1, 7, 0, 1, 3, 0, 0, 5


def solution(
    tag='success', index=0, air=False, *, lengths=(0.5,), time=None, finish=(2, 2, 0), velocity=(4, -2, 1)
):
    duration = sum(lengths) if time is None else time
    segments = ''.join(f'<curve>{vector(t, *(NEXT if i else FIRST))}</curve>' for i, t in enumerate(lengths))
    data = fromstring(
        f'<{tag}><init><position>{vector(1, 2, 0)}</position><velocity>{vector(2, 2, 0)}</velocity></init>'
        f'<time>{duration:.6f}</time><airball>{str(air).lower()}</airball>{segments}'
        f'<fin><position>{vector(*finish)}</position><velocity>{vector(*velocity)}</velocity></fin></{tag}>'
    )
    return solutions.parse(10 + index, data, index)


class Counter(TestCase):
    def test_one_event_not_one_per_poll(self):
        n = inputs.notify(-1, True)
        self.assertEqual(n, 0)
        self.assertEqual(inputs.attempt(8, n, True)[:3], (0, 2, 5))
        self.assertEqual(inputs.notify(n, True), 1)

    def test_event_gates_individually(self):
        for kw in ({'state': 3}, {'phase': 4}, {'flagged': True}, {'role': 2}):
            self.assertEqual(inputs.notify(-1, True, **kw), -1)
        self.assertEqual(inputs.notify(-1, False), -1)
        self.assertEqual(inputs.notify(-1, True, phase=2), 0)

    def test_negative_is_not_clamped(self):
        self.assertEqual(inputs.attempt(8, -1, True), (-1, 2, 5.5, 0x4BEE92, 0x4BEEAF))
        self.assertEqual(inputs.attempt(8, -2, True).limit, 6)

    def test_event_does_not_clamp_but_attempt_writes_back(self):
        self.assertEqual(inputs.notify(6, True), 7)
        self.assertEqual(inputs.attempt(8, 7, True), inputs.attempt(8, 6, True))
        self.assertEqual(inputs.attempt(8, 7, True)[:3], (6, 2, 2))

    def test_two_other_calls_do_not_touch_the_counter(self):
        self.assertEqual(inputs.attempt(6, 9, True), (9, 2, 5, 0x4BEEC3, 0x4BEEE0))
        for area in (6, 8):
            self.assertEqual(inputs.attempt(area, 9, False), (9, 2, 5, 0x4BEEF4, 0x4BEF11))

    def test_stable_area_only(self):
        with self.assertRaises(ValueError):
            inputs.attempt(12, 0, True)


class Limits(TestCase):
    def test_floor_even_for_nonpositive(self):
        for x in (-8, 0, 2, 4.5, 4.9):
            self.assertEqual(rolls.limits(x), (single(x), single(4.9)))
        self.assertEqual(rolls.limits(105).effective, 105)

    def test_multiply_before_floor(self):
        self.assertEqual(rolls.limits(5, True), (3.5, single(4.9)))
        self.assertEqual(rolls.limits(80, True), (56, 56))

    def test_missing_object_not_the_zero_field(self):
        for flag, field in ((False, 0), (True, None), (True, 1)):
            self.assertEqual(rolls.limits(5, flag, field), (5, 5))

    def test_even_strict(self):
        x = draw(1606)
        self.assertFalse(rolls.compare(x, False, 1606))
        self.assertTrue(rolls.compare(neighbor(x, 1), False, 1606))

    def test_odd_equality_passes(self):
        r = 20971
        self.assertTrue(rolls.compare(100 - draw(r), True, r))

    def test_subtraction_does_not_round_to_float_before_compare(self):
        x = draw(20971)
        h = neighbor(100 - x, -1)
        self.assertEqual(single(100 - h), x)
        self.assertFalse(rolls.compare(h, True, 20971))

    def test_both_extremes_at_100(self):
        for parity in (0, 1):
            self.assertTrue(rolls.compare(100, parity, 0))
            self.assertTrue(rolls.compare(100, parity, 32767))
        self.assertFalse(rolls.compare(neighbor(100, -1), False, 32767))

    def test_finite_counts_from_boundaries(self):
        for h, n in ((4.9, 1606), (5, 1639), (5.5, 1803), (56, 18350), (80, 26214)):
            self.assertTrue(rolls.compare(h, 0, n - 1))
            self.assertFalse(rolls.compare(h, 0, n))
            self.assertTrue(rolls.compare(h, 1, 32768 - n))
            self.assertFalse(rolls.compare(h, 1, 32767 - n))

    def test_fifteen_bit_domain(self):
        for bad in (-1, 32768):
            with self.assertRaises(ValueError):
                rolls.compare(5, True, bad)

    def test_no_implicit_second_draw(self):
        samples = iter(((0, 1606), (1, 0)))
        self.assertEqual(rolls.resolve(23, 5, samples), (23, '保留', 23))
        self.assertEqual(next(samples), (1, 0))

    def test_first_counterexample(self):
        self.assertEqual(rolls.resolve(23, 5, iter(((0, 1606),)), enabled=True), (0, '保留', 0))
        self.assertEqual(rolls.resolve(23, 0, iter(((0, 0),))).tag, 'success')

    def test_replacement_is_not_best_of_two(self):
        q = rolls.resolve(77, 5, iter(((1, 32767), (1, 0))), again=True)
        self.assertEqual(q, (77, '再抽', 0))
        self.assertEqual(q.tag, 'fail')

    def test_replacement_wins_over_clear(self):
        q = rolls.resolve(77, 5, iter(((0, 32767), (0, 26213))), again=True, clear=True)
        self.assertEqual(q, (0, '再抽', 77))

    def test_second_draw_has_the_same_modifier(self):
        q = rolls.resolve(77, 5, iter(((0, 32767), (0, 18350))), again=True, enabled=True)
        self.assertEqual(q, (0, '再抽', 0))

    def test_clear_and_zero_token(self):
        self.assertEqual(rolls.resolve(9, 5, iter(((0, 0),)), clear=True), (9, '清零', 0))
        self.assertEqual(rolls.resolve(0, 100, iter(((0, 0),))).tag, 'fail')

    def test_draw_required(self):
        for again, data in ((False, ()), (True, ((0, 7),))):
            with self.assertRaises(ValueError):
                rolls.resolve(1, 5, iter(data), again=again)


class Instructions(TestCase):
    code = (
        (1, 'cmp', 'eax, 1'),
        (3, 'jne', '0x9'),
        (5, 'call', '0xa'),
        (7, 'jmp', '0xb'),
        (9, 'call', 'edx'),
        (11, 'ret', ''),
    )

    def test_follow_only_direct_branches(self):
        a = list(route.follow(self.code, 1, 11, ()))
        self.assertEqual([r[0] for r in a], [1, 3, 5, 7])
        self.assertEqual([r[3] for r in a], [3, 5, 7, 11])
        b = list(route.follow(self.code, 1, 11, {3}))
        self.assertEqual(b[-1], (9, 'call', 'edx', 11))

    def test_unused_and_nonlocal_targets(self):
        for start, taken in ((1, {3, 7}), (1, {9}), (2, set())):
            with self.assertRaises(ValueError):
                list(route.follow(self.code, start, 11, taken))

    def test_loop_exit_and_indirection_are_not_linear(self):
        for op, dest in (('jmp', '0x1'), ('jmp', '0x2'), ('jmp', 'eax'), ('ret', ''), ('int3', '')):
            with self.assertRaises(ValueError):
                list(route.follow(((1, op, dest), (3, 'nop', '')), 1, 3, ()))

    def test_local_and_interrupt_are_independent(self):
        a, b = route.choices(True, True)
        self.assertIn(0x4E2F27, a)
        self.assertNotIn(0x4E36AA, a)
        self.assertNotIn(0x49C333, b)
        c, d = route.choices(False, False)
        self.assertEqual(c - a, {0x4E36AA})
        self.assertTrue({0x49C333, 0x49D6BD} <= d)
        self.assertEqual(route.choices(False, True)[1], d)

    @staticmethod
    def code_for_j():
        code = []
        for offset, source in (
            (0, 1496),
            (4, 1500),
            (12, 1508),
            (13, 1509),
            (32, 1360),
            (36, 1364),
            (40, 1368),
            (48, None),
        ):
            byte = offset in (12, 13)
            reg = 'al' if byte else 'eax'
            kind = 'byte' if byte else 'dword'
            addr = f'{kind} ptr [ebp - {0x9C - offset:#x}]'
            if source:
                code.extend(
                    [
                        (100 + offset, 'mov', f'{reg}, {kind} ptr [edx + {source:#x}]'),
                        (101 + offset, 'mov', f'{addr}, {reg}'),
                    ]
                )
            else:
                code.extend([(148, 'fldz', ''), (149, 'fstp', addr)])
        return code

    def test_history_offsets_and_widths(self):
        entries = list(play.history(self.code_for_j()))
        self.assertEqual(len(entries), 8)
        self.assertEqual(entries[3][:4], (13, 6889, 1, 'C1509'))
        self.assertEqual(entries[4][:4], (32, 6908, 4, 'B1360'))
        self.assertEqual(entries[-1][:4], (48, 6924, 4, '零'))
        self.assertNotIn('B1372', [v[3] for v in entries])

    def test_wrong_field_and_width_fail(self):
        for i, src in ((0, 'eax, dword ptr [edx + 0x10]'), (4, 'eax, dword ptr [edx + 0x5e4]')):
            code = self.code_for_j()
            code[i] = (0, 'mov', src)
            if i == 4:
                code[i + 1] = (1, 'mov', 'dword ptr [ebp - 0x90], eax')
            with self.assertRaises(ValueError):
                list(play.history(code))


class Spatial(TestCase):
    def test_key_15_has_two_independent_parts(self):
        q = marker()
        self.assertIs(origin.checked(clip(), q), q)
        self.assertEqual(q.origin.track, 59)
        self.assertEqual(curve.marker((grid(), q)), (0, 1, 7))

    def test_mismatched_offsets_and_tracks(self):
        q = marker()
        for bad in (
            q._replace(event_offset=411),
            q._replace(key=16),
            q._replace(tracks=60),
            q._replace(ball=None),
            q._replace(origin=q.ball),
            q._replace(ball=q.ball._replace(first=0)),
            q._replace(origin=q.origin._replace(keys=41)),
        ):
            with self.assertRaises(ValueError):
                origin.checked(clip(), bad)

    def test_mismatched_slot_event(self):
        for c in (clip(key=14), clip(name='StealIn'), replace(clip(), events=())):
            with self.assertRaises(ValueError):
                origin.checked(c, marker())

    def test_turn_uses_character_minus_reference(self):
        for center, angle in (((0, 0, 1), 0), ((1, 0, 0), 16384), ((-1, 0, 0), 49152), ((0, 0, -1), 32768)):
            self.assertEqual(origin.turn(center, ZERO)[1], angle)

    def test_ground_before_rotating_and_scaling(self):
        self.assertEqual(origin.world((1, 7, 3), 0, (1, 2, 3), (1, 2, 3)), (2, 4, 12))
        x, y, z = origin.world(ZERO, 16384, (1, 2, 3), (0, 2, 1))
        self.assertAlmostEqual(x, 3)
        self.assertEqual(y, 4)
        self.assertAlmostEqual(z, 0, places=6)

    def test_only_literal_goal_matches_sector_zero(self):
        self.assertEqual(origin.sector(grid(), origin.GOAL), (origin.GOAL, 0, None, 0))
        self.assertEqual(origin.sector(grid(), (10.5, 0, 0))[1:], (0, 0, 1))

    def test_opposite_side(self):
        goal = origin.reflect(origin.GOAL, True)
        self.assertEqual(origin.sector(grid(), goal, True).index, 0)
        self.assertNotEqual(origin.sector(grid(), goal).index, 0)
        self.assertEqual(origin.reflect(goal, True), origin.GOAL)

    def test_do_not_mix_the_targets(self):
        center, reference, scale = origin.POSES['接續']
        point = origin.world(center, origin.turn(center, reference)[1], scale, marker().origin.xyz)
        self.assertEqual(origin.sector(grid(), center).index, 27)
        self.assertEqual(origin.sector(grid(), point).index, 28)
        self.assertNotEqual(origin.sector(grid(), point, goal=reference).index, 28)

    def test_negative_azimuth_wraps(self):
        q = origin.sector(grid(), (11.5, 2, 0))
        self.assertEqual(q.yaw, 49153)
        self.assertEqual(q.index, 1)


class Selection(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.book = {
            4: (solution(), solution(index=1), solution('fail'), solution('fail', 1, True), solution('fail', 2))
        }
        cls.items = cls.book[4]

    def test_skip_and_strict_tie(self):
        players = [(2, True, 0), (1, False, 1), (7, False, 1)]
        self.assertEqual(pool.nearest(players, {1: 1, 7: 1}), (1, 1, 1))
        self.assertEqual(pool.nearest(players[::-1], {1: 1, 7: 1}), (7, 1, 7))

    def test_no_second_best_when_lookup_fails(self):
        self.assertEqual(pool.nearest(((1, 0, 1), (7, 0, 2)), {7: 1}), (1, None, None))

    def test_no_first_match_still_looks_up_zero(self):
        self.assertEqual(pool.nearest(((7, 0, 100),), {0: 0.5}), (0, 0.5, 0))
        self.assertEqual(pool.nearest((), {}), (0, None, None))

    def test_only_second_distance_is_tested_against_2_8(self):
        self.assertIsNone(pool.nearest(((7, False, 1),), {7: 2.8})[-1])
        self.assertEqual(pool.nearest(((7, False, 9),), {7: neighbor(2.8, -1)})[-1], 7)

    def test_skips_percent_20(self):
        self.assertEqual(pool.prefer(8, True, 3.75, None), (None, 0))
        self.assertEqual(pool.prefer(8, False, 8, None), (None, 0))

    def test_zone_six_discards_only_the_result(self):
        self.assertEqual(pool.prefer(6, False, 1, 23), (3, 0))
        with self.assertRaises(ValueError):
            pool.prefer(6, False, 1, None)

    def test_zone_eight_needs_mod_three(self):
        self.assertEqual(pool.prefer(8, False, neighbor(8, -1), 43), (3, 1))
        self.assertEqual(pool.prefer(8, False, 5, 4), (4, 0))
        with self.assertRaises(ValueError):
            pool.prefer(8, False, 3, 32768)

    def test_success_ignores_air_preference(self):
        for mode in (0, 1):
            self.assertEqual(pool.select(self.items, 1, mode), (0x5540F7, False, (0, 1)))

    def test_indices_in_original_list_not_subset(self):
        self.assertEqual(pool.select(self.items, 0, 0), (0x554153, False, (0, 2)))
        self.assertEqual(pool.select(self.items, -1, 1), (0x55420D, False, (1,)))
        self.assertEqual(pool.choose(self.book, 4, 0, 0, 5).index, 2)
        self.assertEqual(pool.choose(self.book, 4, 0, 1, 32767).index, 1)

    def test_fallback_uses_all_failures(self):
        self.assertEqual(pool.select((self.items[3],), 0, 0), (0x5541B1, True, (1,)))
        self.assertEqual(pool.select((self.items[2], self.items[4]), 0, 1), (0x55426B, True, (0, 2)))

    def test_invalid_choices(self):
        for args in (((), 1, 1), (self.items, 1, 2), (self.items[:2], 0, 0)):
            with self.assertRaises(ValueError):
                pool.select(*args)
        with self.assertRaises(ValueError):
            pool.choose(self.book, 4, 1, 1, -1)

    def test_lookup_is_not_modulo(self):
        self.assertIs(pool.lookup(self.book, 4, -5, 2), self.items[4])
        for q in ((4, 1, 2), (4, 0, -1), (5, 1, 0)):
            self.assertIsNone(pool.lookup(self.book, *q))


class Transfer(TestCase):
    def test_all_fields_and_unused_time(self):
        self.assertEqual([r[3] for r in relay.FIELDS], [0, 80, 84, 12, 20, 128, 96, 92, 100, 104, 132, 156])
        self.assertEqual(relay.FIELDS[5][2:], (9, 128, '不交'))
        self.assertNotIn(112, [r[3] for r in relay.FIELDS])

    def test_query_seconds_are_not_the_slot_duration(self):
        seconds = clip().event_time('ShootOut')
        q = query_time(seconds)
        self.assertAlmostEqual(seconds, 0.5)
        self.assertEqual(q, single(0.6))
        self.assertEqual(value(word(q)), 0.599853515625)

    def test_peer_can_apply_and_copy(self):
        self.assertEqual(relay.delivery(0, 0, 0, 1, 1), (0, 1, 1, 1, 1, 1))

    def test_self_bypass_calls_without_copy(self):
        for flag, active in product(range(2), repeat=2):
            expected = (1, 1, 1, 1, 1, 0) if flag and active else (0,) * 6
            self.assertEqual(relay.delivery(flag, active, True, 1, True), expected)

    def test_peer_removed_even_if_not_found(self):
        self.assertEqual(relay.delivery(0, 0, False, 1, False), (0, 1, 1, 0, 1, 0))

    def test_phase_freeze_does_not_remove(self):
        for phase in (2, 4):
            self.assertEqual(relay.delivery(0, 0, False, phase, True), (0, 1, 0, 0, 0, 0))


class Notification(TestCase):
    def test_crossing_an_exact_frame(self):
        self.assertEqual(notices.timing(clip(), False, DT), (4, 11))
        self.assertEqual(notices.timing(clip(), True, DT), TIMES)

    def test_other_rates(self):
        for dt, plain, blend in (
            (0.0625, (8, 22), (10, 24)),
            (0.1, (5, 14), (6, 15)),
            (single(1 / 30), (15, 41), (18, 44)),
        ):
            self.assertEqual(notices.timing(clip(), False, dt), plain)
            self.assertEqual(notices.timing(clip(), True, dt), blend)

    def test_no_release_marker(self):
        with self.assertRaises(ValueError):
            notices.timing(clip(name='StealIn'), True, DT)

    def test_late_d_does_not_force_late_release(self):
        plain = notices.timing(clip(), False, DT)
        self.assertEqual(notices.align(TIMES, plain, 1), (5, 5, 0, 12, 12))
        self.assertEqual(notices.align(TIMES, plain, 0), (5, 4, -1, 12, 11))
        self.assertEqual(notices.align(plain, TIMES, 1), (4, 6, 2, 11, 13))

    def test_two_name_tests_differ(self):
        self.assertEqual(notices.dispatch('C', True, True, 'ShootOut'), 0x52F96C)
        self.assertEqual(notices.dispatch('D', True, False, 'ShootOut'), 0x91B9B7)
        self.assertIsNone(notices.dispatch('D', True, True, 'ShootOut'))
        self.assertIsNone(notices.dispatch('C', True, False, 'ShootOut', 21))
        self.assertIsNone(notices.dispatch('C', True, False, 'ShootIn'))

    def test_end_checks_hold_name(self):
        self.assertEqual(notices.dispatch('C', True, False, 'AnimEnd'), 0x52F5B4)
        self.assertIsNone(notices.dispatch('C', True, True, 'AnimEnd'))
        self.assertIsNone(notices.dispatch('D', True, False, 'AnimEnd'))

    def test_type_gate_wins(self):
        for obj, atom in product('CD', ('ShootOut', 'AnimEnd')):
            self.assertIsNone(notices.dispatch(obj, False, False, atom))

    def test_write_before_movement_call(self):
        self.assertEqual(notices.finish(True), ('套用', 0x4E8779, 2, 25, 0x4E87C5, None))
        self.assertEqual(notices.finish(False), ('直寫', 0x4E8971, 1, 19, None, 0x4E898C))


class Clocks(TestCase):
    def test_step_zero_already_counts(self):
        old = release.Clock()
        now, check, expired = release.tick(old, DT)
        self.assertEqual(now, (True, False, DT, DT, DT, 0))
        self.assertIsNone(check)
        self.assertFalse(expired)

    def test_continuing_and_cleared_clocks(self):
        before = release.Clock(early=0.625, extra=0.625, elapsed=0.625)
        a = release.notify(before, 1.713714)
        self.assertEqual(a, (False, True, 0.625, 0, 0, single(1.713714)))
        b, check, expired = release.tick(a, DT)
        self.assertEqual((b.elapsed, b.early, check, expired), (DT, 0.625, DT, False))

    def test_not_armed_still_clears_two(self):
        old = release.Clock(False, False, 0.5, 0.75, 1, 0.25)
        now = release.notify(old, 0.75)
        self.assertEqual(now, (False, False, 0.5, 0, 0, 0.25))
        self.assertEqual(release.tick(now, DT), (now, None, False))

    def test_duplicate_release_keeps_first_limit(self):
        old = release.Clock(False, True, 0.5, 0.25, 1, 2)
        self.assertEqual(release.notify(old, 3), (False, True, 0.5, 0, 0, 2))

    def test_no_solution_can_start_zero_time(self):
        now = release.notify(release.Clock(), None)
        self.assertTrue(now.active)
        self.assertEqual(release.tick(now, DT)[1:], (DT, True))

    def test_expire_strictly_not_equal(self):
        for limit, expire in ((neighbor(0.5, -1), True), (0.5, False), (neighbor(0.5, 1), False)):
            b, check, result = release.tick(release.Clock(False, True, 1, 0, 0.375, limit), DT)
            self.assertEqual((check, result), (0.5, expire))
            self.assertEqual((b.early, b.elapsed, b.limit), (0, 0, 0) if expire else (1, 0.5, limit))

    def test_float_store_can_lose_a_small_increment(self):
        b, check, result = release.tick(release.Clock(False, True, 0, 0, 0.5, 0.5), 2**-27)
        self.assertEqual((b.elapsed, check, result), (0.5, 0.5, False))

    def test_bad_step_and_clock_overlap(self):
        for state, dt in ((release.Clock(), 0), (release.Clock(), -DT), (release.Clock(True, True), DT)):
            with self.assertRaises(ValueError):
                release.tick(state, dt)

    def test_end_is_not_expiry(self):
        seq = list(release.simulate(TIMES, 1.713714, DT))
        self.assertEqual([i for i, a, *_ in seq if a], [5, 12])
        self.assertEqual(seq[5][2].elapsed, 0.625)
        self.assertEqual(seq[5][3].elapsed, DT)
        self.assertTrue(seq[12][3].active)
        self.assertEqual((seq[-1][0], *seq[-1][-2:]), (18, 1.75, True))
        self.assertEqual(seq[-1][3], release.Clock(False))

    def test_expiry_before_end(self):
        seq = list(release.simulate(TIMES, 0.562996, DT))
        self.assertEqual(seq[-1][0], 9)
        self.assertNotIn('AnimEnd', [q[1] for q in seq])

    def test_result_zero_does_not_suppress_f0_6703(self):
        self.assertEqual(release.actions(False, True, 0, 1, 0), (0, 1, 1, 1))
        self.assertEqual(release.actions(True, False, 0, 1, 20), (1, 0, 0, 0))

    def test_stats_has_another_flag_gate(self):
        for f in (16, 128):
            self.assertEqual(release.actions(True, True, f, 1, 1), (1, 1, 1, 1))
            self.assertEqual(release.actions(True, True, f, 1, 0), (1, 0, 0, 1))
            self.assertEqual(release.actions(True, True, f, 0, 1), (1, 0, 0, 1))
        self.assertEqual(release.actions(True, True, 4, 1, -1), (1, 1, 0, 1))

    def test_optional_lookup_call_is_not_a_flag_value(self):
        self.assertEqual(release.confirm(True, 8, 2, False, False, 8), 1)
        self.assertIsNone(release.confirm(True, 8, 2, True, False, 1))
        self.assertIsNone(release.confirm(True, 8, 2, False, True, 1))
        self.assertIsNone(release.confirm(False, 8, 2, False, False, 1))
        self.assertIsNone(release.confirm(True, 12, 2, False, False, 1))
        self.assertEqual(release.confirm(True, 12, 3, False, False, 8), 1)

    def test_mismatch_distance_boundary(self):
        self.assertEqual(release.confirm(True, 8, 3, True, True, neighbor(5, -1)), 0)
        self.assertIsNone(release.confirm(True, 8, 3, True, True, 5))


class Expiration(TestCase):
    def test_guard_excludes_both_arms(self):
        for v in (0, 33):
            self.assertEqual(expiry.decide(v, 33, blocked=True), expiry.Decision('2024'))

    def test_equal_positive_requires_three_other_conditions(self):
        for local, owner, enabled in product(range(2), repeat=3):
            r = expiry.decide(7, 7, local=local, owner=owner, enabled=enabled)
            self.assertEqual((r.clock, r.request), (24, 2))
            self.assertEqual(
                (r.site, r.points), (expiry.HIT, 2) if local and owner and enabled else (None, None)
            )

    def test_miss_checks_neither_owner_nor_enabled(self):
        for owner, enabled in product(range(2), repeat=2):
            self.assertEqual(
                expiry.decide(0, 7, owner=owner, enabled=enabled), ('不等', expiry.MISS, 0, True, 24, 2)
            )
        self.assertEqual(expiry.decide(0, 7, local=False), ('不等', None, None, False, 24, 2))

    def test_zero_token_is_not_positive_but_equal(self):
        self.assertEqual(expiry.decide(0, 0).site, expiry.HIT)
        self.assertEqual(expiry.decide(5, 6).site, expiry.MISS)

    def test_stats_gate_independent_of_6702(self):
        for f in (0, 16, 128, 1, 4, 32):
            for v in (0, 7):
                d = expiry.decide(v, 7, f=f)
                self.assertIsNotNone(d.site)
                self.assertEqual(d.stats, f in (0, 16, 128))

    def test_skipped_tail_can_still_request_two(self):
        for f in (1, 2, 4, 32, 33):
            d = expiry.decide(5, 5, f=f, enabled=False)
            self.assertEqual((d.reason, d.site, d.clock, d.request), ('相等略尾', None, None, 2))
            self.assertEqual(expiry.decide(0, 5, f=f, enabled=False).clock, 24)
        self.assertEqual(expiry.decide(5, 5, f=16, enabled=False).clock, 24)

    def test_miss_messages(self):
        for air, team in product(range(2), repeat=2):
            r = expiry.labels(False, team, air, 1, 2, True, True)
            self.assertEqual(r, (None, None, False) if air else (17, 2 if team else 6, False))

    def test_assist_strict_three_seconds_and_flag(self):
        self.assertEqual(expiry.labels(True, 0, False, 1, 2.999, True, True), (19, 0, True))
        self.assertEqual(expiry.labels(True, 1, False, 1, 3, True, True), (14, 2, False))
        self.assertEqual(expiry.labels(True, 1, False, 0, 2, True, True), (14, 2, False))
        self.assertEqual(expiry.labels(True, 1, False, 1, 2, True, False), (19, 2, False))


class Accounting(TestCase):
    def test_pending_and_hold_are_not_the_same(self):
        h = score.request(score.Host(game=0, pending=1))
        self.assertEqual((h.pending, h.hold), (0, 1))
        self.assertEqual((h.phase, h.state, h.totals), (1, 3, (8, 7)))

    def test_h100_clears_pending_but_preserves_hold(self):
        for h in (0, 1):
            old = score.Host(hold=h, pending=1)
            self.assertEqual(score.request(old, True), old._replace(pending=0))

    def test_nonzero_mode_even_when_game_has_ended(self):
        for mode in (0, 1, 2):
            h = score.request(score.Host(mode=mode, game=-1))
            self.assertEqual(h.pending, int(mode != 0))

    def test_unread_gate_keeps_pending(self):
        h = score.Host(pending=1, state=2, hold=1)
        self.assertEqual(score.award(h, 2, h.key), ('未讀', False, False, False, h))
        self.assertTrue(score.award(h, 2, h.key, h101=True).ok)

    def test_read_but_failed_consumes_pending(self):
        h = score.Host(pending=1, hold=1)
        for points, key, reason in ((0, h.key, '零'), (2, 0, 'H104'), (0, 0, '零')):
            result = score.award(h, points, key, 2)
            self.assertEqual(result, (reason, True, False, False, h._replace(pending=0, hold=0, state=2)))

    def test_phase_must_be_one(self):
        for phase in (0, 2, 5):
            h = score.Host(phase=phase, pending=1)
            self.assertEqual(score.award(h, 2, h.key).gate, '階段')

    def test_time_when_not_pending(self):
        for mode, game, want in ((0, 0, False), (0, -1, False), (0, 1, True), (1, 0, True), (2, 1, False)):
            h = score.Host(mode=mode, game=game)
            r = score.award(h, 2, h.key)
            self.assertEqual((r.ok, r.set204), (want, False))
            self.assertEqual(r.gate, '通過' if want else '時間')

    def test_game_at_zero_with_pending(self):
        h = score.Host(game=0, pending=1)
        r = score.award(h, 2, h.key)
        self.assertTrue(r.ok and r.set204)
        self.assertEqual((r.after.phase, r.after.pending, r.after.totals), (5, 0, (10, 7)))

    def test_both_teams_and_neither(self):
        h = score.Host()
        for team, new in ((0, (11, 7)), (1, (8, 10)), (2, h.totals)):
            r = score.award(h, 2, h.key, 1, team)
            self.assertEqual(r.after.totals, new)
            self.assertEqual(r.after.phase, 5)

    def test_duplicate_read_does_not_score_twice(self):
        h = score.Host()
        first = score.award(h, 2, h.key).after
        self.assertFalse(score.award(first, 2, h.key).read)
        self.assertEqual(score.award(first, 2, h.key, h101=True).gate, '階段')

    def test_both_addends_are_unsigned_bytes(self):
        h = score.Host(totals=(250, 0))
        self.assertEqual(score.award(h, 258, h.key, 257).after.totals, (253, 0))
        self.assertEqual(score.award(h, 2, h.key, 255).after.totals, (507, 0))
        self.assertEqual(score.award(h, 256, h.key, 255).gate, '零')

    def test_modifier_uses_whole_code_when_sent(self):
        self.assertEqual([score.bonus(True, k, 3) for k in (0, 1, 2, 3, 257)], [0, 1, 3, 2, 0])
        self.assertEqual(score.bonus(False, 1, 3), 0)

    def test_pending_vs_game_clock_order(self):
        first = list(score.closing('先通知'))
        self.assertEqual([p[2] for p in first], [0.875, 1.0, 0.0, 0.0])
        self.assertEqual(first[-1][3].totals, (10, 7))
        last = list(score.closing('先過門'))
        self.assertEqual(len(last), 2)
        self.assertTrue(last[-1][4])
        self.assertEqual(last[-1][3].totals, (8, 7))

    def test_overwrite_not_increment(self):
        self.assertEqual(score.copies((260, 17), logic=(5, 1), ui=(0, 9)), ((4, 17), 5, (4, 17), True))
        self.assertEqual(score.copies((8, 7)), ((8, 7), 5, (8, 7), True))

    def test_f16_and_screen257_are_different(self):
        self.assertEqual(score.copies((10, 7), f=17, ui=(9, 1)), ((8, 7), 1, (9, 1), False))
        self.assertEqual(score.copies((10, 7), blocked=True, ui=(9, 1)), ((10, 7), 5, (9, 1), False))

    def test_old_new_and_strict_finish(self):
        def at(t):
            return score.digits((8, 7), (10, 7), t)

        self.assertEqual(at(neighbor(0.12, -1)), ('舊', 1, (0, 8, 0, 7), True))
        self.assertEqual(at(0.12), ('新', 1, (1, 0, 0, 7), True))
        self.assertEqual(at(0.125), at(0.24))
        self.assertEqual(at(neighbor(0.24, 1)), ('完', 0, (1, 0, 0, 7), True))

    def test_score_byte_need_not_fit_two_digits(self):
        self.assertTrue(score.digits((9, 9), (100, 255), 0)[-1])
        self.assertEqual(score.digits((9, 9), (100, 255), 0.25)[2:], ((10, 0, 25, 5), False))


class Curves(TestCase):
    def test_parse_keeps_coefficients_and_fin_separately(self):
        q = solution(lengths=(0.5, 0.5), finish=(1, 2.3, 4))
        self.assertEqual(q.segments[0].coefficients, FIRST)
        self.assertEqual(q.segments[1].coefficients, NEXT)
        self.assertEqual(q.finish, (1, Decimal('2.3'), 4))
        self.assertEqual(q.exit_velocity, (4, -2, 1))
        self.assertEqual(q.segments[-1].end, (Decimal('6.5'), Decimal('3.5'), 5))

    def test_local_polynomial(self):
        q = solution()
        self.assertEqual(tuple(curve.axes(q.segments[0])), ((0, 2, 1), (-4, 2, 2), (0, 0, 0)))
        self.assertEqual(curve.evaluate(q.segments[0], DT), (1.25, 2.1875, 0))

    def test_initial_anchor_not_init(self):
        q = solution()
        self.assertEqual(curve.sample(q, 0).point, ZERO)
        r = curve.sample(q, 0, (3, 6, 4))
        self.assertEqual((r.raw, r.point, r.xz, r.y), ((1, 2, 0), (3, 6, 4), 1, 1))
        self.assertTrue(r.ok)
        self.assertIsNone(r.cache76)

    def test_two_distinct_weights(self):
        r = curve.sample(solution(), DT, (3, 6, 4))
        self.assertEqual((r.apex, r.xz, r.y), (0.25, 0.75, 0.5))
        self.assertEqual(r.point, (2.75, 4.1875, 3))

    def test_after_apex_y_stays_uncorrected(self):
        q = solution()
        for t in (0.25, 0.375, 0.5):
            r = curve.sample(q, t, (3, 6, 4))
            self.assertEqual(r.point[1], r.raw[1])
            self.assertEqual(r.y, 0)
        self.assertEqual(curve.sample(q, 0.5, (3, 6, 4)).point, q.finish)

    def test_after_first_segment_does_not_correct_or_use_fin(self):
        q = solution(lengths=(0.5, 0.5))
        r = curve.sample(q, 0.75, (99, 99, 99))
        self.assertEqual((r.kind, r.segment, r.u), ('後段', 1, 0.25))
        self.assertEqual(r.point, (6.75, 3.25, 5))
        self.assertEqual(curve.sample(q, 1).point, (6.5, 3.5, 5))

    def test_exact_seam_uses_first(self):
        q = solution(lengths=(0.5, 0.5))
        self.assertEqual(curve.sample(q, 0.5).segment, 0)
        self.assertEqual(curve.sample(q, neighbor(0.5, 1)).segment, 1)

    def test_overrun_writes_but_does_not_succeed(self):
        r = curve.sample(solution(), 0.75, (99, 99, 99))
        self.assertEqual((r.kind, r.ok, r.u, r.segment), ('外推', False, 0.25, None))
        self.assertEqual(r.point, vec((3, 1.19375, 0.25)))
        self.assertIsNone(r.cache76)

    def test_canonical_first_segment_and_mirrored_world(self):
        r = curve.sample(solution(), DT, (-3, 6, 4), True)
        self.assertEqual(r.point, (-2.75, 4.1875, 3))
        self.assertEqual(r.raw, (1.25, 2.1875, 0))
        self.assertEqual(curve.sample(solution(), 0.75, mirror=True).point[0], -3)

    def test_air_adjustment_and_world_cache(self):
        q = solution('fail', air=True)
        r = curve.sample(q, 0.25, (-3, 6, 4), True, goal=ZERO)
        self.assertEqual((r.kind, r.ok, r.cache64), ('air', True, (6, 2, 8)))
        self.assertEqual(r.cache76, (4.5, 4.25, 6))
        self.assertEqual(r.point, (-4.5, 4.25, 6))

    def test_air_initial_and_final(self):
        q = solution('fail', air=True)
        self.assertEqual(curve.sample(q, 0, (3, 6, 4), goal=ZERO).cache76, (3, 6, 4))
        self.assertEqual(curve.sample(q, 0.5, (3, 6, 4), goal=ZERO).cache76, (6, 2, 8))
        self.assertIsNone(curve.sample(q, neighbor(0.5, 1), goal=ZERO).cache76)

    def test_gap_at_duration(self):
        q = solution(time=0.500001)
        r = curve.sample(q, q.duration)
        self.assertEqual((r.kind, r.ok, r.point), ('空白', False, None))
        r = curve.sample(q, q.duration, mirror=True, previous=(1, 2, 3))
        self.assertEqual(r.point, (-1, 2, 3))
        self.assertEqual(curve.sample(q, 0.51).kind, '外推')

    def test_overrun_has_priority_over_extra_segment_time(self):
        q = solution(time=0.499999)
        self.assertEqual(curve.sample(q, 0.5).kind, '外推')

    def test_empty_and_zero_length_differ(self):
        self.assertEqual(curve.sample(solution(lengths=()), 0), curve.Sample('空白', False, None))
        r = curve.sample(solution(lengths=(0,)), 0)
        self.assertEqual((r.kind, r.ok, r.point), ('零長', None, None))
        self.assertEqual(r.raw, (1, 2, 0))

    def test_negative_time_and_zero_radius_rejected(self):
        with self.assertRaises(ValueError):
            curve.sample(solution(), -DT)
        with self.assertRaises(ValueError):
            curve.sample(solution('fail', air=True), 0.5, goal=(1, 0, 0))


class Ball(TestCase):
    def test_carry_independent_of_previous_accumulator(self):
        q = list(ball.carry(4))
        self.assertEqual([r[-1].total for r in q], [0.125, 0.25, 0.375, 0.5, 0.5])
        self.assertEqual(q[2][-1], ball.Clocks(2, 0.375, 0.375, 0))
        self.assertEqual(q[4][-1], ball.Clocks(1, 0.5, 0, DT))
        self.assertEqual(q[1:], list(ball.carry(0))[1:])

    def test_holding_only_moves_held_clock(self):
        q = ball.Clocks(1, 0.5, 0, 1)
        self.assertEqual(ball.advance(q, DT), ball.Clocks(1, 0.5, 0, 1.125))

    def test_queue_item_three_does_not_set_state_three(self):
        q = ball.Clocks(1, 0.5)
        self.assertEqual(ball.advance(q, DT, 3).state, 1)
        self.assertEqual(ball.advance(q._replace(state=3), DT), ball.Clocks(3, 0.625))
        with self.assertRaises(ValueError):
            ball.advance(q, DT, 4)

    def test_queued_two_resets_1280_before_adding(self):
        self.assertEqual(ball.advance(ball.Clocks(3, 2, 0.25, 1), DT, 2), ball.Clocks(2, 0.125, 0.375, 0))

    def test_fin_velocity_not_derivative(self):
        q = ball.launch(solution(), (88, 99, 44), (2, 4, 6), True)
        self.assertEqual(q, ((-2, 2, 0), (-2, 2, 0), (-4, -2, 1)))

    def test_air_without_cache_only_first_write_known(self):
        q = solution('fail', air=True)
        self.assertEqual(ball.launch(q), ((2, 2, 0), None, None))

    def test_air_overwrites_position_and_flattens_velocity(self):
        q = solution('fail', air=True)
        r = ball.launch(q, (1, -4, 2), (4, 2, 0))
        self.assertEqual(r, ((2, 2, 0), (4, 2, 0), (6, 0, -4)))
        self.assertEqual(ball.launch(q, (-1, -4, 2), (4, 2, 0), True).velocity, (-6, 0, -4))

    def test_ball_overruns_before_c(self):
        q = list(ball.path(solution(), TIMES, 0.5))
        self.assertEqual(q[4].after.state, 1)
        self.assertEqual((q[5].elapsed, q[5].after.total), (DT, 0.625))
        self.assertTrue(all(r.source == '外推' and not r.ok and r.point for r in q[5:9]))
        self.assertEqual((q[-1].step, q[-1].source, q[-1].after.state, q[-1].after.total), (9, '剛體', 2, DT))
        self.assertEqual(q[-1].point[0], 2.5)

    def test_new_launch_does_not_continue_from_overrun(self):
        a, b = (list(ball.path(solution(), TIMES, n)) for n in (0, 0.5))
        self.assertNotEqual(a[8].point, b[8].point)
        self.assertEqual(a[9].point, b[9].point)

    def test_air_overrun_requires_prior_sample(self):
        q = solution('fail', air=True)
        a, b = (list(ball.path(q, TIMES, n)) for n in (0, 0.5))
        self.assertEqual(a[-1].cache, a[8].point)
        self.assertIsNotNone(a[-1].point)
        self.assertEqual(b[-1].source, '未給76')
        self.assertIsNone(b[-1].point)


class Boundaries(TestCase):
    def test_success_precedes_board_and_dunk_precedes_success(self):
        self.assertEqual(edges.tag(28, 1, 0, 1, 10.68), GOAL)
        self.assertEqual(edges.tag(0, 1, 0, 1, 10.68), 'DunkGoalIn')
        self.assertEqual(edges.tag(0, 0, 0, 1, 10.68), 'DunkNoGoal')
        self.assertEqual(edges.tag(28, 1, 0, 0, 10.68), BOARD)

    def test_no_name_is_not_a_miss_event(self):
        self.assertEqual(edges.tag(28, 0, 1, 1, 10), '')
        self.assertEqual(edges.tag(28, 0, 1, 1, 10.68), BOARD)
        self.assertEqual(edges.tag(28, 0, 0, 1, 10), RIM)

    def test_board_threshold_uses_stored_x(self):
        self.assertEqual(edges.tag(1, 0, 0, 1, 10.66), RIM)
        self.assertEqual(edges.tag(1, 0, 0, 1, neighbor(10.66, 1)), BOARD)
        self.assertEqual(edges.tag(1, 0, 0, 1, neighbor(10.70, 1)), RIM)

    def test_derivative_to_next_slope(self):
        q = solution(lengths=(0.5, 0.5))
        a = edges.edge(1, q, 0)
        self.assertEqual((a.x, a.before, a.after, a.delta), (2, (2, -2, 0), (-1, 1, 0), (-3, 3, 0)))
        self.assertEqual(a, edges.edge(1, q, 0, True))

    def test_mirror_is_only_on_final_velocity(self):
        q = solution()
        a, b = edges.edge(1, q, 0), edges.edge(1, q, 0, True)
        self.assertEqual((a.delta, b.delta), ((2, 0, 1), (-6, 0, 1)))
        self.assertEqual((a.name, b.name), (GOAL, GOAL))

    def test_internal_equality_assigns_once(self):
        q = solution(lengths=(0.5, 0.5))
        self.assertEqual(tuple(edges.window(q, 0.25, 0.5)), (0,))
        self.assertEqual(tuple(edges.window(q, 0.5, 0.75)), ())
        self.assertEqual(tuple(edges.window(q, 0.5, 1)), (1,))
        self.assertEqual(curve.sample(q, 0.5).segment, 0)

    def test_last_boundary_can_repeat(self):
        q = solution(lengths=(0.25, 0.25))
        self.assertEqual(tuple(edges.window(q, 0.4, 0.5)), (1,))
        self.assertEqual(tuple(edges.window(q, 0.5, 0.625)), (1,))
        self.assertEqual(tuple(edges.window(q, neighbor(0.5, 1), 0.625)), ())

    def test_at_t_gap_can_report_all(self):
        q = solution(lengths=(0.25, 0.25), time=0.500001)
        self.assertEqual(tuple(edges.window(q, q.duration, 0.625)), (0, 1))
        self.assertEqual(curve.sample(q, q.duration).kind, '空白')

    def test_at_t_smaller_than_sum(self):
        q = solution(time=0.499999)
        self.assertEqual(tuple(edges.window(q, 0.375, q.duration)), ())
        self.assertEqual(tuple(edges.window(q, q.duration, 0.625)), (0,))

    def test_one_window_can_cross_many(self):
        q = solution(lengths=(0.01, 0.02, 0.03, 0.04))
        self.assertEqual(tuple(edges.window(q, 0, 0.125)), (0, 1, 2, 3))
        self.assertEqual(tuple(edges.window(solution(lengths=()), 0, 0.125)), ())

    def test_old_is_recovered_by_subtraction(self):
        q = solution('fail', lengths=(0.032,))
        events = list(edges.sweep(q, 0.016))
        self.assertEqual([t for t, *_ in events], [2, 3])
        self.assertEqual(events[0][2], single(0.032))
        self.assertEqual(events[1][1], neighbor(0.032, -1))
        self.assertEqual(events[0][3], events[1][3])

    def test_time_order_guard(self):
        with self.assertRaises(ValueError):
            edges.window(solution(), 0.25, 0.125)
        with self.assertRaises(ValueError):
            list(edges.sweep(solution(), 0))


class Keys(TestCase):
    def test_speed_boundary_for_both(self):
        for name, base in ((BOARD, 0), (RIM, 17)):
            self.assertEqual(sounds.key(name, 8), base + 1)
            self.assertEqual(sounds.key(name, neighbor(8, 1)), base)

    def test_key_zero_is_not_absence(self):
        self.assertEqual(sounds.cue(BOARD, 9, 1), sounds.Cue(0))
        for atom in ('', 'DunkGoalIn', 'DunkNoGoal'):
            self.assertEqual(sounds.cue(atom, 9, 1), sounds.Cue(None))

    def test_side_of_rim_uses_old_x(self):
        self.assertEqual(sounds.cue(RIM, 8, 0), (18, 184, 'R_S_SHOT_FAILED', 0x914F2B))
        self.assertEqual(sounds.cue(RIM, 10, 0.125), (17, 180, 'R_S_SHOT_FAILED', 0x914EC9))

    def test_four_goal_choices_same_sound(self):
        for r, name in enumerate(('FRONT', 'LEFT', 'RIGHT', 'BACK')):
            x = sounds.cue(GOAL, 0, -1, r)
            y = sounds.cue(GOAL, 9, 1, r)
            self.assertEqual((x.key, x.motion), (14, 'R_S_SHOT_S_' + name))
            self.assertEqual((x.offset, y.offset), (184, 180))
            self.assertNotEqual(x.request, y.request)
        for bad in (-1, 4, None):
            with self.assertRaises(ValueError):
                sounds.cue(GOAL, 1, 1, bad)


class Node(TestCase):
    def setUp(self):
        a = solution()
        b = solution('fail')
        self.book = {2: (a, b, solution(index=1)), 3: (a, b)}

    def test_not_token_equality(self):
        for x, y in ((1, 33), (0, -1)):
            self.assertEqual(shared.alias(self.book, True, (x, 2, 0), (y, 2, 0)), (True, True, True))

    def test_each_index_component_and_manager_matter(self):
        key = (1, 2, 0)
        for alt in ((0, 2, 0), (1, 3, 0), (1, 2, 1)):
            self.assertEqual(shared.alias(self.book, True, key, alt), (True, True, False))
        self.assertEqual(shared.alias(self.book, False, key, key), (True, True, False))

    def test_two_nulls_are_not_same_node(self):
        self.assertEqual(shared.alias(self.book, True, (9, 99, 0), (9, 2, 5)), (False, False, False))

    def test_only_previous_writes_are_visible_to_b(self):
        point = 1, 2, 3
        self.assertEqual(shared.visible(True, 5, 5, point), ZERO)
        self.assertEqual(shared.visible(True, 6, 5, point), point)
        self.assertEqual(shared.visible(True, 6, None, point), ZERO)
        self.assertEqual(shared.visible(False, 6, 5, point, (4, 5, 6)), (4, 5, 6))


class Drawing(TestCase):
    def test_outer_exits_do_not_clear(self):
        for args, reason in (((0, 2, 1), 'D空'), ((1, 2, 1), '1904'), ((1, 0, 1), '2124')):
            r = view.release(*args, True, True, None)
            self.assertEqual(r, view.Release(reason, mode=args[1]))

    def test_inner_exit_does_clear_d(self):
        self.assertEqual(view.release(True, 0, False, True, True, None), view.Release('2072', True))

    def test_not_found_still_starts_mode_two(self):
        r = view.release(True, 0, False, False, False, 7)
        self.assertEqual(r, ('啟動', True, 2, True, '空', 1, None))
        with self.assertRaises(ValueError):
            view.release(True, 0, False, False, False, None)

    def test_second_lookup_uses_actor_link(self):
        self.assertEqual(view.release(True, 0, False, False, True, 7), ('啟動', True, 2, True, '查得', 2, 7))

    def test_several_links_one_back_pointer(self):
        linked = list(view.links(True, 5, 9, 12))
        self.assertEqual(linked[4][1:6], (1, 1, 7, 0, 0))
        self.assertEqual(linked[5][1:7], (0, 1, 7, 2, 1, 7))
        self.assertEqual(linked[11][1:7], (0, 0, 7, 2, 1, 7))
        self.assertEqual(linked[14][1:7], (0, 0, 7, 2, 1, 7))
        self.assertEqual(list(view.links(False, 5, 9, 12))[5][1:7], (0, 0, 2, 2, 1, 2))

    def test_delayed_stand(self):
        self.assertEqual(view.stand_delay(DT), 2)
        self.assertEqual(view.stand_delay(0.13), 2)
        self.assertEqual(view.stand_delay(neighbor(0.13, 1)), 1)

    def test_goal_before_position_on_state_two(self):
        v = view.view(solution(), 28, 2, 2, 0.375)
        self.assertEqual((v.now, v.names, v.keys), (0.5, (GOAL,), (14,)))
        self.assertIsNone(v.ok)
        self.assertIsNone(v.point)
        self.assertEqual(v.choice, ('B+1212', 0x915535, 3, False))

    def test_valid_curve_returns_position(self):
        v = view.view(solution(), 28, 3, 2, 0.375)
        self.assertEqual((v.ok, v.point, v.names), (True, (2, 2, 0), (GOAL,)))
        self.assertEqual(v.choice, ('解', 0x915629, 2, False))

    def test_overrun_is_not_forwarded_to_v18(self):
        v = view.view(solution(), 28, 3, 2, 0.5)
        self.assertEqual((v.ok, v.point, v.choice.source, v.choice.mode), (False, None, '無', 3))
        self.assertEqual(v.names, (GOAL,))

    def test_no_solution_stays_in_mode_two(self):
        v = view.view(None, 28, 1, 2, 0.5)
        self.assertEqual((v.now, v.ok, v.choice.mode, v.choice.via), (0.625, None, 2, None))

    def test_other_modes_can_still_report_goal(self):
        for mode, source in ((0, 'D 的 BALL'), (3, '無')):
            v = view.view(solution(), 28, 1, mode, 0.375)
            self.assertEqual((v.names, v.choice.source, v.ok), ((GOAL,), source, None))

    def test_blank_name_is_an_actual_segment(self):
        v = view.view(solution('fail', air=True), 1, 3, 2, 0.375)
        self.assertEqual((v.segments, v.names, v.keys), ((0,), ('',), ()))
        self.assertEqual(v.cache76, v.point)
        self.assertIsNotNone(v.cache76)

    def test_draw_uses_supplied_ball_states_not_own_elapsed(self):
        values = list(view.drawing(solution(), 1, 2, [1, 1, 3, 2, 3, 3]))
        self.assertEqual([q[2] for q in values], [2, 2, 3, 3])
        self.assertEqual([q[3].now for q in values], [0.125, 0.25, 0.375, 0.5])
        self.assertEqual(values[-1][3].names, (GOAL,))
        self.assertIsNone(values[-1][3].point)


class Registration(TestCase):
    def test_fresh_slots_do_not_assume_key_order(self):
        slots = order.append(SIX, (0,) * 7)
        self.assertEqual((slots[2], slots[7], slots['V']), (2, 5, 7))
        other = order.append(SIX[::-1], (0,) * 7)
        self.assertEqual((other[2], other[7], other['V']), (5, 2, 7))
        self.assertEqual(order.first_window(slots, True, 5), (0, 4, 7, 5))
        self.assertEqual(order.first_window(other, True, 5), (0, 5, 7, 5))

    def test_nonadjacent_slots(self):
        slots = order.append(SIX, (5, 0, 7, 0, 10, 0, 3))
        self.assertEqual((slots[2], slots[7], slots['V']), (7, 27, 32))
        self.assertEqual(order.first_window(slots, False, 5), (0, 4, 2, 5))

    def test_earlier_slot_delays_first_window_only(self):
        self.assertEqual(order.first_window({'V': 1, 2: 3, 7: 2}, True, 4), (1, 4, 7, 5))
        self.assertEqual(order.first_window({2: 1, 'V': 2, 7: 3}, True, 4), (0, 3, 7, 4))

    def test_invalid_registration(self):
        for names, gaps in ((SIX[:-1], (0,) * 7), (SIX, (0,) * 6), (SIX, (0,) * 6 + (-1,))):
            with self.assertRaises(ValueError):
                order.append(names, gaps)
        with self.assertRaises(ValueError):
            order.first_window({2: 1, 7: 2, 'V': 1}, True, 4)

    def test_matrix_first_match_vs_fallback(self):
        self.assertEqual(order.match(('X', 'Y', 'Y'), 'Y'), (1, '[D+252]', 112))
        self.assertEqual(order.match(('X', 'Y', 'Y'), 'Z'), (None, 'D', 12))
        self.assertEqual(order.match((), 'Y'), (None, 'D', 12))


class Combined(TestCase):
    point = (7, 1, 2)

    def run_air(self, carry=0.5, write=5, **options):
        q = solution('fail', air=True, lengths=(0.5625,))
        return list(flight.together(q, 20, TIMES, carry, write, self.point, **options))

    def test_change_between_ball_calls(self):
        q = solution(lengths=(1.7,))
        seq = list(flight.together(q, 28, TIMES, 0.5, 5, self.point))
        one = seq[5]
        self.assertEqual((one.ball.after.total, one.drawing.now), (0.625, 0.125))
        self.assertEqual(one.origin, ZERO)
        self.assertEqual(one.ball.point, curve.sample(q, 0.625, ZERO).point)
        self.assertEqual(one.drawing.point, curve.sample(q, 0.125, self.point).point)
        self.assertEqual(seq[6].ball.point, curve.sample(q, 0.75, self.point).point)

    def test_nonidentical_nodes_keep_positions_separate(self):
        q = solution(lengths=(1.7,))
        a, b = (list(flight.together(q, 28, TIMES, 0.5, 5, self.point, same=s)) for s in (True, False))
        self.assertEqual(a[5].ball, b[5].ball)
        self.assertNotEqual(a[6].ball.point, b[6].ball.point)
        self.assertEqual(a[6].drawing, b[6].drawing)
        self.assertEqual(a[14].ball.point, b[14].ball.point)
        self.assertEqual(a[-1].ball, b[-1].ball)

    def test_all_ball_queries_overrun_but_v_writes(self):
        seq = self.run_air()
        self.assertTrue(all(j.ball.source == '外推' for j in seq[5:9]))
        self.assertIsNone(seq[5].ball.cache)
        self.assertEqual(seq[6].ball.cache, seq[5].drawing.cache76)
        self.assertEqual(seq[9].latest, ('V', 8, 0.5))
        self.assertEqual(seq[9].ball.cache, seq[8].drawing.point)
        self.assertEqual((seq[9].ball.source, seq[9].drawing.choice.source), ('剛體', 'B+1212'))
        self.assertIsNone(seq[9].drawing.cache76)

    def test_later_v_is_not_read_back_in_same_step(self):
        normal, late = self.run_air(), self.run_air(first=True)
        self.assertEqual(late[9].latest, ('V', 8, 0.375))
        self.assertNotEqual(late[9].ball.point, normal[9].ball.point)
        self.assertEqual(late[9].drawing.now, 0.5)
        self.assertIsNone(late[9].drawing.cache76)

    def test_v_may_be_the_last_writer_at_an_earlier_time(self):
        seq = self.run_air(carry=0, first=True)
        self.assertEqual(seq[8].latest, ('B', 8, 0.5))
        self.assertEqual(seq[9].latest, ('V', 8, 0.375))
        self.assertNotEqual(seq[8].ball.cache, seq[9].ball.cache)

    def test_same_data_does_not_mean_same_cache(self):
        seq = self.run_air(same=False)
        self.assertIsNotNone(seq[8].drawing.cache76)
        self.assertIsNone(seq[9].latest)
        self.assertEqual(seq[9].ball.source, '未給76')
        self.assertIsNone(seq[9].ball.point)

    def test_no_write_until_after_expiry(self):
        for write in (None, 9, 10):
            seq = self.run_air(write=write)
            self.assertIsNone(seq[-1].cache)
            self.assertEqual(seq[-1].origin, ZERO)
            self.assertIsNone(seq[-1].ball.point)
        self.assertEqual(self.run_air(0, None)[9].latest, ('B', 8, 0.5))


class Six(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.book = {
            28: tuple(
                solution(tag, i, lengths=(1.8 if i == 2 else 1.7,))
                for tag, n in (('success', 2), ('fail', 3))
                for i in range(n)
            )
        }
        cls.start = State(Possession(2, 7, 1, 1), (2, 1, 2, 3, 3, 3), 1)
        cls.new = sweep(clip(36, 35, 'StealIn'))[1]

    def proposal(self, t):
        return example.proposal(t, self.book, (grid(), marker()), clip(), 1, DT, not t.prev7, self.record)

    def setUp(self):
        self.rows = {}

    def record(self, key, *args):
        header = example.TABLES[key].split()
        self.rows.setdefault(key, []).append(dict(zip(header, args, strict=True)))

    def test_proposal_and_twelve_independent_results(self):
        self.assertEqual(len({t.label for t in example.CASES}), 12)
        for t in example.CASES:
            with self.subTest(case=t.label):
                p = self.proposal(t)
                self.assertEqual((p.actor, p.sector, p.points), (2 if t.prev7 else 7, 28, 2))
                self.assertEqual(p.item.tag, 'fail' if t.damp or t.raw == 1639 else 'success')
                end, goal, keys = example.timeline(t, self.start, p, self.new, TIMES, self.record)
                self.assertEqual(end, 19 if t.pick == 2 else 18)
                self.assertEqual(goal, (17 if not t.prev2 else 18) if p.value and t.match else None)
                self.assertEqual('14' in keys, bool(goal))
                d, _, res, copies = example.scores(t, p.value, 2)
                self.assertEqual(d.points, (2 if t.enabled else None) if p.value else 0)
                self.assertEqual(res.ok, bool(p.value and t.enabled and t.equal))
                self.assertEqual(copies.ui, (10, 7) if res.ok and not t.blocked else (8, 7))

    def test_seven_still_gets_a_notice_but_not_the_ball(self):
        t = example.Case('main')
        example.timeline(t, self.start, self.proposal(t), self.new, TIMES, self.record)
        q = self.rows['jumper-series']
        self.assertEqual((q[0]['C2pair'], q[0]['C7pair']), ('11:3', '21:5'))
        self.assertEqual((q[9]['C7atoms'], q[9]['C7pair']), ('StealIn,AnimEnd', '1:19'))
        self.assertTrue(all(b['C7request'] is None and b['B1284'] == 2 for b in q))
        self.assertEqual((q[12]['C2pair'], q[12]['C1828']), ('1:19', 1))
        self.assertEqual((q[18]['B1272'], q[18]['B1276']), (2, 3))

    def test_screen_uses_other_actor_after_clear(self):
        t = example.Case('main')
        example.timeline(t, self.start, self.proposal(t), self.new, TIMES, self.record)
        q = self.rows['jumper-screen']
        self.assertEqual((q[4]['source'], q[5]['source']), ('D 的 BALL', '解'))
        self.assertEqual((q[10]['D7link'], q[11]['D7link'], q[11]['V1812']), (1, 0, 7))
        self.assertEqual((q[18]['names'], q[18]['source']), (GOAL, 'B+1212'))

    def test_no_6702_preserves_pending_in_this_slice(self):
        t = example.Case('drop', enabled=False)
        d, before, outcome, _ = example.scores(t, example.TOKEN, 2)
        self.assertIsNone(d.points)
        self.assertEqual(outcome.after, before)
        self.assertTrue(outcome.after.pending)

    def test_zero_6702_clears_it_instead(self):
        t = example.Case('fail')
        d, before, outcome, _ = example.scores(t, 0, 2)
        self.assertEqual(d.points, 0)
        self.assertEqual((before.pending, outcome.after.pending), (1, 0))

    def test_reject_wrong_role_or_timer(self):
        for role, timer in ((3, DT), (1, 1)):
            with self.assertRaises(ValueError):
                example.proposal(
                    example.Case('x'), self.book, (grid(), marker()), clip(), role, timer, True, self.record
                )

    def test_two_valid_attempts_with_the_loaded_reference(self):
        book = {13: (solution(lengths=(0.969,)), solution('fail', lengths=(1.005,)))}
        pose = next(x for x in side.poses(1) if x.name == '新側')
        for t, expiry_step, event_step in zip(example.ON_COURT, (12, 13), (12, None), strict=True):
            with self.subTest(case=t.label):
                self.rows.clear()
                p = example.proposal(t, book, (grid(), marker()), clip(), 1, DT, True, self.record, pose=pose)
                self.assertEqual((p.mirror, p.point, p.sector), (True, (-5.75, 1, 0), 13))
                result = example.timeline(t, self.start, p, self.new, TIMES, self.record)
                self.assertEqual(result[:2], (expiry_step, event_step))
                q = self.rows['jumper-series']
                self.assertEqual((q[5]['node88'], q[6]['node88']), ('0,0,0', '5.75,1,0'))
                self.assertTrue(q[-1]['B1212'].startswith('-2.5,'))
                self.assertEqual((q[12]['C2atom'], q[12]['B1272']), ('AnimEnd', 2 if event_step else 3))
                self.assertEqual(self.rows['jumper-screen'][-1]['source'], 'B+1212')

    def test_held20_cannot_make_the_original_position_reach_entry(self):
        with self.assertRaises(ValueError):
            example.proposal(
                example.CASES[0],
                self.book,
                (grid(), marker()),
                clip(),
                1,
                DT,
                True,
                self.record,
                pose=next(side.poses(1)),
            )
        self.assertFalse(self.rows)


class LoadedEnd(TestCase):
    def setUp(self):
        self.places = {q.name: q for q in side.poses(1)}

    def test_1009_turn_and_append_are_separate(self):
        for team, val, held in product((0, 1), range(8), (False, True)):
            q = side.shift(team, val, held)
            self.assertEqual(q.call, 0xA26490 if val == 1 else None)
            self.assertEqual(q.append, 0xA264AB)
            self.assertEqual(q.write, val == 1 and not held)
            self.assertEqual(q.reference, q.actor if q.write else q.before)
            self.assertEqual(q.target, q.reference)
            self.assertEqual(q.positive, q.target[0] > 0)

    def test_end_is_from_7_not_from_the_previous_key(self):
        q = side.shift(1, 1)
        self.assertEqual(q.before, origin.GOAL)
        self.assertEqual(q.actor, (-10.5, single(2.9), 0))
        self.assertNotEqual(q.reference, q.before)
        self.assertEqual(q.reference, side.shift(0, 1, True).reference)

    def test_no_loaded_end_is_the_supplied_reference(self):
        for team in (0, 1):
            p = next(side.poses(team))
            self.assertEqual((p.center, p.other), (side.GIVEN.center, side.GIVEN.other))
            self.assertNotEqual(p.reference, side.GIVEN.reference)
            self.assertAlmostEqual(side.entry(p).length, 12.482488, places=5)
            self.assertEqual(side.entry(p).area, 12)
            self.assertFalse(side.entry(p).result.poll)
        self.assertEqual(side.entry(side.GIVEN).area, 8)

    def test_same_empty_poll_can_be_before_or_after_the_timer_gate(self):
        pos = self.places['原位']
        a, b = side.entry(pos), side.entry(pos, False)
        self.assertFalse(a.reset_d or b.reset_d)
        self.assertEqual((a.elapsed, a.result.path), (0.125, '區退'))
        self.assertEqual((b.elapsed, b.result.path), (1.5, '非此支'))
        self.assertEqual(side.entry(pos, False, 7).result.path, '區退')
        self.assertEqual(side.entry(pos, False, 8).result.path, '非此支')

    def test_zone_eight_resets_without_the_s_handler(self):
        p = self.places['新側']
        self.assertEqual(side.entry(p, False), side.entry(p, True))
        q = side.entry(p, False)
        self.assertEqual((q.area, q.reset_d, q.elapsed, q.result.via), (8, True, DT, 0x4BEF80))
        self.assertEqual(side.entry(self.places['舊側']).length, 17.25)

    def test_six_and_a_quarter_is_inclusive(self):
        for team in (0, 1):
            poses = {p.name: p for p in side.poses(team)}
            on = side.entry(poses['等距'])
            off = side.entry(poses['多一毫'])
            self.assertEqual((on.length, on.area, on.result.poll), (6.25, 8, True))
            self.assertGreater(off.length, 6.25)
            self.assertEqual((off.area, off.result.poll), (12, False))

    def test_near_court_face_vs_square(self):
        p = self.places['近框']
        a, b = side.entry(p), side.entry(p._replace(center=p.reference))
        self.assertEqual((a.area, a.blocked, a.result.path), (6, False, '11:3'))
        self.assertEqual((b.area, b.blocked, b.result.path), (6, True, '區退'))

    def test_sector_uses_canonical_point_not_an_inverted_basket(self):
        for team in (0, 1):
            pos = next(x for x in side.poses(team) if x.name == '新側')
            yaw, raw, q = side.target(pos, (grid(), marker()))
            self.assertEqual(yaw, 16384 if team else 49152)
            self.assertEqual(raw[0], -6 if team else 6)
            self.assertEqual((q.canonical[0], q.radius, q.index), (6, 4.5, 13))
            self.assertEqual(side.entry(pos).length, side.entry(side.GIVEN).length)
        self.assertEqual(side.target(side.GIVEN, (grid(), marker()))[-1].index, 28)

    def test_mirrored_flight_does_not_reflect_storage_twice(self):
        q = solution(lengths=(1.1,))
        pos = (5.75, 1, 0)
        a, b = (
            list(flight.together(q, 13, TIMES, 0.5, 5, origin.reflect(pos, m), mirror=m)) for m in (False, True)
        )
        for left, right in zip(a, b, strict=True):
            self.assertEqual(left.origin, right.origin)
            if left.drawing and left.drawing.point:
                self.assertEqual(right.drawing.point, origin.reflect(left.drawing.point, True))
            if left.ball.point:
                self.assertEqual(right.ball.point, origin.reflect(left.ball.point, True))
        self.assertEqual(right.ball.source, '剛體')

    def test_last_velocity_can_change_only_the_request_key(self):
        q = solution('fail', lengths=(0.5,), velocity=(10, -2, 0))
        self.assertEqual(edges.edge(13, q, 0).norm, 8)
        self.assertEqual(edges.edge(13, q, 0, True).norm, 12)
        a, b = (view.view(q, 13, 2, 2, 0.375, mirror=m) for m in (False, True))
        self.assertEqual((a.names, b.names), ((RIM,), (RIM,)))
        self.assertEqual((a.keys, b.keys), ((18,), (17,)))
        self.assertEqual(a.choice, b.choice)

    def test_invalid_inputs(self):
        for team, val in ((2, 1), (1, -1), (0, 8)):
            with self.assertRaises(ValueError):
                side.shift(team, val)
        with self.assertRaises(ValueError):
            side.entry(side.GIVEN, rounds=13)
