"""Active steals. Synthetic poses, calls, clips and replies; no files, decoder, clocks or network."""

from itertools import product
from math import nan
from struct import pack
from types import SimpleNamespace
from unittest import TestCase

import origins
import steal_adjust as adjust
import steal_calls as calls
import steal_clips as clips
import steal_clock as clock
import steal_counter as counter
import steal_draw as draws
import steal_drop as drops
import steal_effects as effects
import steal_event as event
import steal_example as example
import steal_finish as finish
import steal_host as host
import steal_keys as keys
import steal_modes as modes
import steal_notices as notices
import steal_odds as odds
import steal_pass as passes
import steal_pop as pop
import steal_probe as probe
import steal_sounds as sounds
import steal_space as space
import steal_targets as targets
import steal_track as track
import steal_view as view
import steal_zone as zone
from client import single
from opening_pairs import SIX
from passing_launch import Flow
from passing_ranges import neighbor
from pick_award import Possession
from pick_notices import at
from pick_view import source
from steal_apply import action, again, pairs
from steal_history import flagged, speed
from steal_odds import Stats, cuts
from timelines import Clip, Event

ZERO = (0, 0, 0)
NEXT = (0, 0, 1)
HOLD = (1, 6)
REST = (1, 19)
DT = 0.125


class Entry(TestCase):
    def test_two_entry_points(self):
        self.assertEqual(keys.entry(1, 2), (True, False, None, None))
        self.assertEqual(keys.entry(1, 1), (False, True, None, None))
        self.assertEqual(keys.entry(1, 3, s8=True), (False, False, None, 0x4D1956))

    def test_other_ball_dive(self):
        for role in (2, 3):
            self.assertEqual(keys.entry(2, role, s8=True), (False, False, 0x4D19D4, None))
        self.assertFalse(any(keys.entry(2, 3)))
        self.assertFalse(any(keys.entry(2, 1, s8=True)))

    def test_dive_not_steal_with_1338(self):
        self.assertEqual(keys.entry(1, 3, b1338=1, s8=True), (False, False, 0x4D1906, None))
        self.assertFalse(any(keys.entry(1, 3, phase=4, s8=True)))
        self.assertFalse(any(keys.entry(4, 3, s8=True)))

    def test_permission_and_mask(self):
        self.assertEqual(keys.poll(REST, 1, 1, local=False).reads, 0)
        self.assertEqual(keys.poll(REST, 1, 1, mask=32).reads, 0)
        self.assertEqual(keys.poll(REST, 1, 1, mask=32, kind=0).reads, 1)
        self.assertEqual(keys.poll(REST, 1, 1, mask=16).reads, 1)

    def test_pair_whitelist(self):
        for group in (1, 2, 4, 23, 26):
            allowed = [i for i in range(256) if keys.poll((group, i), 0, False).reads]
            self.assertEqual(allowed, {4: [35, 36], 26: [7, 12], 23: []}.get(group, list(range(256))))

    def test_crash_not_ready(self):
        self.assertEqual(example.press((4, 10), 3), (128, keys.Poll(), None))
        self.assertEqual(example.press(REST, 3), (128, keys.Poll(2, True, 0x4B5B7E), 0x4B5B86))

    def test_two_reads_are_distinct(self):
        self.assertIsNone(keys.poll(REST, True, False, second=False).clear)
        p = keys.poll(REST, False, True, second=True)
        self.assertEqual(p, keys.Poll(2, False, 0x4B5B7E))
        self.assertIsNone(p.lookup)

    def test_directed_lookup(self):
        p = keys.poll(REST, True, True, second=False)
        self.assertEqual((p.reads, p.lookup), (1, 0x4B591C))
        self.assertEqual(keys.branch(p)[0], 0x4B5B59)
        self.assertEqual(keys.branch(p, HOLD)[0], 0x4B5B4F)

    def test_group27_does_not_rejoin_try(self):
        p = keys.poll(REST, True, True)
        self.assertEqual(keys.branch(p, (27, 5)), (None, None, None))
        self.assertEqual(keys.branch(p, (27, 5), closer=True, cross=1), (None, 3, 0x4B5B48))
        self.assertEqual(keys.branch(p, (27, 7), closer=True, cross=0), (None, 4, 0x4B5B48))
        self.assertEqual(keys.branch(p, (27, 8), closer=True, cross=-1), (None, 4, None))

    def test_cross_uses_world_xz(self):
        self.assertEqual(keys.compare(ZERO, (0, 50, 1), (0, -2, 3), (1, 0, 0)), (3, 2, -1))


class Clocks(TestCase):
    def test_opens_after_and_not_at_two(self):
        sequence = list(clock.opening())
        self.assertEqual(sequence[15], (16, 1.875, 0, 2, 0, 2))
        self.assertEqual(sequence[16], (17, 2, 0, 0, 1, 2.125))
        self.assertEqual(sequence[17], (18, 0, 1, 0, 1, 2.25))

    def test_prior_value_not_time_in_this_state(self):
        self.assertEqual(list(clock.opening(1.875, count=2))[-1][1:], (2, 0, 0, 1, 0.25))

    def test_stored_single_not_elapsed_double(self):
        self.assertEqual(next(r[0] for r in clock.opening(0, 0.1, 22) if r[4]), 20)
        self.assertEqual(next(r[0] for r in clock.opening(0.5, 1 / 60, 100) if r[4]), 91)

    def test_count_conditions(self):
        self.assertEqual(clock.count(0, DT, False, (31, 6)), (True, DT))
        self.assertEqual(clock.count(0, DT, False, (31, 7)), (False, 0))
        self.assertEqual(clock.count(1, DT, True, (31, 6)), (True, 1.125))
        self.assertEqual(clock.count(1, DT, True, (31, 6), False), (False, 1))

    def test_third_second_changes_after_first_actor(self):
        a = list(clock.pass_through(True, (), SIX))
        self.assertEqual(a[24], (5, 1, 1, 3, 0, 1, 3.125, 1))
        self.assertEqual(a[25][3:5], (3.125, 1))
        self.assertEqual(a[28][2:5], (7, 3.5, 1))

    def test_limited_walks_not_six_times_dt(self):
        self.assertEqual(list(clock.pass_through(True, (), (2, 7)))[-1][6], 1.25)
        self.assertEqual(list(clock.pass_through(False, (2,), SIX))[-1][6], 0.625)
        self.assertEqual(list(clock.pass_through(False, (), SIX, rounds=25))[-1][6], 0)

    def test_adjacent_floats(self):
        self.assertFalse(clock.late(3 + 1e-9))
        self.assertTrue(clock.late(neighbor(3, 1)))


class Holder(TestCase):
    def test_first_role_one_only(self):
        players = ((2, 2), (8, 1), (1, 1))
        self.assertEqual(targets.first(players), 8)
        self.assertEqual(targets.first(reversed(players)), 1)
        self.assertIsNone(targets.first(((2, 2), (7, 3))))

    def test_no_target_before_clock(self):
        self.assertEqual(targets.route(None, False, 10, {}), '無人')
        self.assertEqual(targets.route(HOLD, False, 10, {}), '未開')

    def test_25_exceptions(self):
        self.assertEqual([i for i in range(256) if targets.eligible(25, i)], [*range(114, 168), 169, 172])

    def test_regular_pairs_both_sides(self):
        for p in ((1, 0), (2, 255), (33, 6), (25, 169)):
            self.assertEqual(targets.route(p, True, 3, {}), '一般')
            self.assertEqual(targets.route(p, True, 3.125, {}), '過三')

    def test_passenger_never_group_23(self):
        self.assertEqual([targets.route((23, 1), 1, t, {}) for t in (1, 4)], ['未列', '過三未列'])

    def test_backdown_splits_at_six(self):
        for i in range(1, 12):
            self.assertEqual(targets.route((31, i), 1, 0, {}), '未列' if i == 6 else '背框')
            self.assertEqual(targets.route((31, i), 1, 4, {}), '過三' if i == 6 else '過三未列')

    def test_pair_membership_not_truth_of_result(self):
        matched = {58: 0, 57: 1}
        for i in (73, 74):
            self.assertEqual(targets.route((11, i), 1, 3, matched), '假動作')
            self.assertEqual(targets.route((11, i), 1, 4, matched), '過三未列')
        self.assertEqual(targets.route((11, 58), 1, 4, matched), '過三')
        self.assertEqual(targets.route((11, 58), 1, 3, matched), '未列')

    def test_slide_only_before_switch(self):
        self.assertEqual(
            [targets.route((4, i), 1, 0, {}) for i in (17, 18, 19, 20)], ['未列', '滑停', '滑停', '未列']
        )
        self.assertEqual(targets.route((4, 19), 1, 4, {}), '過三未列')


class Distance(TestCase):
    def test_float_preservation(self):
        self.assertEqual(probe.number(None), '')
        self.assertEqual(probe.number(90.0), '90')
        for x in (30, 1.5, 2.425, 4.9, 10.8, 6.25):
            for i in (-1, 0, 1):
                v = neighbor(x, i)
                self.assertEqual(single(probe.number(v)), v)

    def test_y_only_used_for_orientation(self):
        g = space.measure('一般', ZERO, (0, 9, 1), forward=(0, 2, 1), axis=NEXT)
        self.assertEqual((g.result, g.gap, g.flag), ('近', 1, 1))
        self.assertAlmostEqual(g.angle, 63.43495, places=4)

    def test_headings_not_the_player_ray(self):
        a = space.measure('一般', NEXT, ZERO, forward=NEXT, axis=(1, 0, 0))
        b = space.measure('一般', (-1, 0, 0), ZERO, forward=NEXT, axis=(1, 0, 0))
        self.assertEqual(a, b)
        self.assertEqual(a.angle, 90)

    def test_all_five_strict(self):
        for path in ('過三', '一般', '背框', '假動作', '滑停'):
            a, b, c = (space.evaluate(path, neighbor(1.5, d), code=14) for d in (-1, 0, 1))
            self.assertEqual((a.result, b.result, c.result), ('近', '遠', '遠'))
            self.assertEqual(a.flag, int(path != '過三'))
            self.assertEqual(b.flag, 0)

    def test_ball_joint_can_be_nearer(self):
        for path in ('背框', '假動作'):
            a = space.measure(path, (0, 0, 2), ZERO, hoop=NEXT, ball=(0, 3, 2.5))
            self.assertEqual((a.gap, a.source, a.sector, a.result), (0.5, 'BALL', 14, '近'))
        self.assertEqual(space.measure('一般', (0, 0, 2), ZERO, ball=(0, 3, 2.5)).result, '遠')

    def test_ball_joint_can_be_farther(self):
        a = space.measure('假動作', NEXT, ZERO, hoop=NEXT, ball=(0, 0, 3))
        self.assertEqual(a.result, '遠')
        self.assertEqual(space.measure('過三', NEXT, ZERO).result, '近')

    def test_fake_gate_precedes_ball(self):
        a = space.measure('假動作', NEXT, ZERO, hoop=(0, 0, -1))
        self.assertEqual((a.sector, a.source, a.gap, a.result), (15, '', None, '方位外'))
        self.assertTrue(space.allow('假動作', 15, 0, 1))
        self.assertFalse(space.allow('假動作', 15, 30, 0))

    def test_backdown_unsigned_code_or_radius(self):
        self.assertTrue(space.allow('背框', 15, 0, False))
        self.assertTrue(space.allow('背框', 0, 0, True))
        self.assertFalse(space.allow('背框', 0, neighbor(10.8, -1), False))
        self.assertTrue(space.allow('背框', 0, 10.8, False))

    def test_sector_sides(self):
        self.assertEqual(
            [space.sector(t) for t in (-1, 0, 90, neighbor(90, 1), 180, 181)], [0, 14, 14, 15, 15, 0]
        )

    def test_band_edges(self):
        self.assertEqual(
            [space.band(neighbor(a, d)) for a in (30, 180) for d in (-1, 0, 1)],
            [False, True, True, True, True, False],
        )
        with self.assertRaises(ValueError):
            space.band(nan)

    def test_only_measured_paths_accept_distance(self):
        self.assertEqual(space.evaluate('未列', None).result, '略過')
        with self.assertRaises(ValueError):
            space.evaluate('滑停', -1)
        with self.assertRaises(ValueError):
            space.evaluate('背框前置', 0)


class Adjustment(TestCase):
    rules = (
        adjust.Rule(0, 10, 12, 3, 6, 2.5),
        adjust.Rule(0, 11, 14, 4, 8, 7),
        adjust.Rule(2, 10, 12, 6, 6, -1.5),
    )

    def test_trailing_team(self):
        self.assertEqual([adjust.standing(team, 1, 2) for team in (0, 1)], [1, 0])
        self.assertEqual([adjust.standing(team, 2, 1) for team in (0, 1)], [0, 1])
        self.assertEqual(adjust.standing(1, 1, 1), 2)

    def test_conditions_are_conjunctive(self):
        self.assertTrue(adjust.consult(1))
        self.assertFalse(adjust.consult(2))
        for name, v in (
            ('mode', 17),
            ('blocked', True),
            ('enabled', False),
            ('stop', 1),
            ('replay', 2),
            ('table', False),
        ):
            self.assertFalse(adjust.consult(1, **{name: v}), name)

    def test_first_match_inclusive(self):
        for t, d in product((10, 12), (3, 6)):
            self.assertEqual(adjust.find(self.rules, 0, t, d), 1)
        self.assertEqual(adjust.find(self.rules, 0, 13, 6), 2)
        self.assertIsNone(adjust.find(self.rules, 0, 11, 2))

    def test_short_kind_unsigned_time(self):
        self.assertEqual(adjust.find(self.rules, 65536, 2**32 + 12, 4), 1)
        self.assertIsNone(adjust.find(self.rules, 0, -1, 4))
        self.assertEqual(adjust.find(self.rules, 65538, 0, 6), 3)

    def test_bypassing_check_preserves_old(self):
        old = adjust.Extra(1, 4)
        self.assertEqual(adjust.update(old, False, self.rules, 0, 0, 0), (None, None, old))
        self.assertEqual(adjust.update(old, True, self.rules, 0, 0, 0), (None, 0xA3D6BB, adjust.Extra()))

    def test_miss_does_not_write_if_inactive(self):
        old = adjust.Extra(0, 5)
        self.assertEqual(adjust.update(old, True, (), 2, 0, 6), (None, None, old))
        self.assertEqual(adjust.update(old, True, self.rules, 2, 0, 6), (3, 0xA3D67C, adjust.Extra(1, -1.5)))


class Countdown(TestCase):
    def test_closest_does_not_need_role_one(self):
        players = ((1, True, 0), (2, False, 1), (3, False, 1))
        self.assertEqual(zone.nearest(players, {2: 1.5}), (2, 1.5, True))
        self.assertEqual(zone.nearest(players, {3: 1}), (2, None, False))

    def test_recheck_strict(self):
        self.assertEqual(zone.nearest(((7, False, 1),), {7: 2}), (7, 2, False))
        self.assertEqual(zone.nearest(((7, False, 100),), {}), (0, None, False))

    def test_specific_layout_and_distance(self):
        old = zone.Zone(0, 0.5, 0, 1)
        self.assertEqual(zone.countdown(old, 2, DT, 3, 3, True), zone.Step(old))
        self.assertEqual(zone.countdown(old, 1, DT, 3, 3, False).state.elapsed, 0.625)
        self.assertEqual(zone.countdown(old, 1, DT, neighbor(3, 1), 3, False).reset, 0x5485DB)

    def test_only_visible_flag_resets_on_loose(self):
        for state in (2, 3):
            a = zone.Zone(0, 0.5, 1, 1)
            self.assertEqual(zone.countdown(a, 1, DT, 3, 3, False, state=state).state, zone.Zone())
            z = a._replace(visible=0)
            self.assertEqual(zone.countdown(z, 1, DT, 3, 3, False, state=state).state, z)

    def test_zero_is_not_expired(self):
        z = zone.Zone()
        result = []
        for _ in range(36):
            r = zone.countdown(z, 1, DT, 3, 3, False)
            result.append(r)
            z = r.state
        self.assertEqual(result[7].state, zone.Zone(3, 1, 0, 1))
        self.assertEqual(result[8].state, zone.Zone(2, 0, 0, 1))
        self.assertEqual(result[34].state, zone.Zone(0, 1, 0, 1))
        self.assertEqual(z, zone.Zone(-1, 0, 1, 1))
        self.assertEqual([u for s in result for u in s.ui], [3, 2, 1, 0])

    def test_raise_then_reset_same_tick(self):
        r = zone.countdown(zone.Zone(0, 1, 0, 1), 1, DT, 3, 3, True)
        self.assertEqual((r.state, r.raised, r.reset, r.ui), (zone.Zone(), 1, 0x548458, (-1,)))

    def test_ball_holder_contact_not_an_attempt(self):
        z = zone.Zone(0, 1, 0, 1)
        self.assertEqual(zone.countdown(z, 1, DT, 3, 1, False).contact, 10)
        self.assertIsNone(zone.countdown(z, 1, DT, 3, 1, False, local=False).contact)
        self.assertIsNone(zone.countdown(z, 1, DT, 3, 1, False, no=9).reset)
        self.assertIsNone(zone.countdown(z, 1, DT, 3, 1, False, same=False).reset)


class Limits(TestCase):
    def test_short_circuit_layout_reads(self):
        self.assertEqual([modes.initial(i) for i in (0, 1, 2, 3)], [0, 1, 1, 0])
        self.assertEqual([modes.initial(i, j) for i, j in ((2, 0), (1, 0), (0, 1))], [1, 0, 1])

    def test_default_inner_does_not_call_followup(self):
        u = cuts('一般', HOLD, angle=30)
        self.assertEqual((u.branch, u.low, u.high, u.first, u.next), (0x51D82F, 5, 25, single(7.5000005), 0))
        self.assertEqual(u, cuts('一般', HOLD, angle=180, ad8=1))
        self.assertIsNone(modes.second(1, 1, True)[2])

    def test_default_outer(self):
        u = cuts('一般', HOLD, angle=neighbor(30, -1))
        self.assertEqual((u.branch, u.low, u.high, u.first, u.next), (0x51DA35, 2, 25, 4.5, 0))

    def test_nondefault_mode_two_functions(self):
        for angle, first, fn in ((0, 21, 0x51E840), (45, single(30.000002), 0x51E810)):
            u = cuts('一般', HOLD, angle=angle, mode=0)
            self.assertEqual((u.low, u.high, u.first, u.next), (15, 45, first, 50))
            self.assertEqual(modes.second(0, 0, bool(angle))[2], fn)

    def test_ad8_no_clamp(self):
        for s in (Stats(0, 101), Stats(101, 0)):
            u = cuts('一般', HOLD, s, mode=0, ad8=1, angle=45)
            self.assertEqual((u.low, u.high, u.first), (None, None, u.raw))
        self.assertLess(cuts('一般', HOLD, Stats(0, 101), mode=0, ad8=1, angle=45).first, 0)

    def test_25_limits_do_not_replace_6049(self):
        for no, lo, hi in ((114, 20, 55), (167, 20, 55), (169, 10, 15), (172, 10, 15)):
            self.assertEqual(cuts('一般', (25, no), mode=0, angle=0)[2:4], (lo, hi))
            self.assertEqual(cuts('一般', (25, no), angle=0)[2:4], (2, 25))
        with self.assertRaises(ValueError):
            odds.limits((25, 168))

    def test_adjustment_order(self):
        u = cuts('一般', HOLD, Stats(10, 40, 100, 10, 2.5, True), angle=0)
        self.assertEqual(u[1:6], (90, 2, 25, 25, 27.5))
        self.assertEqual(u.first, single(27.5 * single(0.3)))

    def test_no_reclamp(self):
        u = cuts('一般', HOLD, Stats(0, 99, 0, 50, -4), angle=0)
        self.assertEqual((u.clamped, u.added, u.first), (2, -2, -2))
        self.assertEqual(cuts('一般', HOLD, Stats(extra=50), angle=0).first, 54.5)

    def test_backdown_sector_caps(self):
        for code, base in ((0, 0), (14, 15), (15, single(30.000002))):
            u = cuts('背框', None, Stats(extra=2.5), code=code)
            self.assertEqual((u.clamped, u.added, u.next), (base, single(base + 2.5), 50))

    def test_fake_ignores_mode(self):
        u = cuts('假動作', None, code=14)
        self.assertEqual(u, cuts('假動作', None, code=15, mode=0, ad8=1))
        self.assertEqual((u.low, u.high, u.next), (15, 45, 50))
        self.assertGreater(u.first, 30)

    def test_followup_not_clamped(self):
        self.assertEqual(odds.followup(Stats(101, 0)), 100.5)
        self.assertEqual(odds.followup(Stats(0, 101)), -0.5)

    def test_late_only_698c(self):
        for flag, v in ((0, 100), (1, 25), (2, 100)):
            u = cuts('過三', HOLD, Stats(0, 100, 1, 2, 100, True), flag=flag)
            self.assertEqual((u.raw, u.first, u.next), (None, v, None))

    def test_slide_not_a_trial(self):
        with self.assertRaises(ValueError):
            cuts('滑停', None)
        self.assertEqual(calls.select('滑停', '近'), (1, 0x51D408))


class Sampling(TestCase):
    def test_zero_and_negative_are_not_lifted(self):
        for limit, odd, raw in product((-10, 0), (0, 1), (0, 32767)):
            t = draws.trial(1, limit, odd, raw)
            self.assertEqual((t.x, t.threshold, t.passed), (100 if raw else 0, None, False))

    def test_floor_both_ends(self):
        x = draws.trial(1, 2, 0, 1605)
        self.assertTrue(x.passed)
        self.assertEqual(x.threshold, single(4.9))
        self.assertFalse(draws.trial(1, 2, 0, 1606).passed)
        self.assertFalse(draws.trial(1, 2, 1, 31161).passed)
        self.assertTrue(draws.trial(1, 2, 1, 31162).passed)

    def test_exceptions_at_hundred(self):
        for odd, raw in product((0, 1), (0, 32767)):
            self.assertTrue(draws.trial(1, 100, odd, raw).passed)
        with self.assertRaises(ValueError):
            draws.trial(1, 0, 0, 32768)

    def test_enumerated_intervals(self):
        domain = [draws.draw(i) for i in range(32768)]
        limit = cuts('一般', HOLD, angle=30).first
        self.assertEqual(draws.interval(limit, 0, domain), (2458, 0, 2457))
        self.assertEqual(draws.interval(limit, 1, domain), (2458, 30310, 32767))
        self.assertEqual(draws.interval(0, 0, domain), (0, None, None))

    def test_stop_after_first_miss(self):
        data = iter(((0, 32767), (1, 0)))
        label, log = draws.decide('一般', cuts('一般', HOLD, angle=0), data)
        self.assertEqual((label, len(log), next(data)), ('首未過', 1, (1, 0)))

    def test_zero_second_still_consumes(self):
        data = iter(((0, 0), (1, 32767), (1, 7)))
        label, log = draws.decide('一般', cuts('一般', HOLD, angle=0), data)
        self.assertEqual((label, len(log), log[-1].value, next(data)), ('次未過', 2, 0, (1, 7)))
        with self.assertRaises(ValueError):
            draws.decide('一般', cuts('一般', HOLD, angle=0), iter(((0, 0),)))

    def test_two_clocks_independent(self):
        limit = cuts('假動作', None)
        for odd, label in ((1, '雙過'), (0, '次未過')):
            self.assertEqual(draws.decide('假動作', limit, iter(((0, 1), (odd, 32767))))[0], label)

    def test_late_failure_not_miss(self):
        u = cuts('過三', HOLD, flag=1)
        self.assertEqual(draws.decide('過三', u, iter(((0, 8191),)))[0], '取')
        self.assertEqual(draws.decide('過三', u, iter(((0, 8192),)))[0], '撥')


class Calls(TestCase):
    def test_all_physical_sites(self):
        sites = [v for a in calls.ARMS.values() for v in a.calls]
        self.assertEqual((len(calls.ARMS), len(sites), len(set(sites))), (22, 64, 64))

    def test_f39_choices(self):
        for (path, result), arm in calls.ARMS.items():
            if len(arm.calls) == 1:
                continue
            sel = [calls.select(path, result, r) for r in (0, 1, None)]
            self.assertEqual([x[0] for x in sel], [1, 6, 1])
            self.assertEqual(tuple(x[1] for x in sel), arm.calls)

    def test_late_shared_site_no_f39(self):
        self.assertEqual(calls.select('過三', '取'), (3, 0x51B693))
        self.assertEqual(calls.select('過三', '撥'), (9, 0x51B693))
        with self.assertRaises(ValueError):
            calls.select('過三', '取', 0)

    def test_zero_can_have_a_target(self):
        for path in ('假動作', '一般', '背框'):
            a = calls.ARMS[path, '首未過']
            self.assertEqual((a.value, a.target), ('0', path == '一般'))

    def test_push_symbolic_vector(self):
        code = [(1, 'mov', 'ecx, dword ptr [ebp - 0x2a0]'), (2, 'add', 'ecx, 0x4bc'), (3, 'sub', 'esp, 0xc')]
        for i in range(0, 12, 4):
            code.extend(
                ((i + 4, 'mov', f'edx, dword ptr [ecx + {i}]'), (i + 5, 'mov', f'dword ptr [esp + {i}], edx'))
            )
        code.extend(
            [
                (14, 'push', 'dword ptr [ebp - 0x4c]'),
                (15, 'push', '0'),
                (16, 'movzx', 'eax, byte ptr [ebp - 0x45]'),
                (17, 'push', 'eax'),
                (18, 'push', '0x15'),
                (19, 'mov', 'ecx, dword ptr [ebp - 0x2a0]'),
                (20, 'mov', 'eax, dword ptr [ecx + 0x4e8]'),
                (21, 'push', 'dword ptr [eax]'),
                (22, 'mov', 'ecx, dword ptr [ecx + 0x5cc]'),
                (23, 'mov', 'eax, dword ptr [ecx]'),
                (24, 'mov', 'eax, dword ptr [eax + 0x80]'),
            ]
        )
        self.assertEqual(
            calls.stack(code, 0, len(code)),
            [(14, ('bp', -76)), (15, 0), (17, ('bp', -69)), (18, 21), (21, ('bp', -672, 1256, 0))],
        )
        code[7] = (12, 'mov', 'edx, dword ptr [ecx + 4]')
        with self.assertRaises(ValueError):
            calls.stack(code, 0, len(code))

    def test_multiple_last_stores(self):
        f = flow(
            [
                (1, 'je', '0x4'),
                (2, 'mov', 'dword ptr [ebp - 0xc], 1'),
                (3, 'jmp', '0x5'),
                (4, 'mov', 'dword ptr [ebp - 0xc], 0'),
                (5, 'ret', ''),
            ]
        )
        self.assertEqual(set(calls.definitions(f, 4, -12)), {(2, '1'), (4, '0')})
        with self.assertRaises(ValueError):
            list(calls.definitions(f, 4, -8))

    def test_offset_draw_store(self):
        code = [
            (1, 'call', '0xaeaa00'),
            (2, 'cdq', ''),
            (3, 'mov', 'ecx, 3'),
            (4, 'idiv', 'ecx'),
            (5, 'add', 'edx, 5'),
            (6, 'mov', 'dword ptr [ebp - 0x4], edx'),
            (7, 'ret', ''),
        ]
        self.assertEqual(list(calls.definitions(flow(code), 6, -4)), [(6, '5…7')])
        code[2] = (3, 'mov', 'ecx, 2')
        with self.assertRaises(ValueError):
            list(calls.definitions(flow(code), 6, -4))


def flow(code):
    return Flow(SimpleNamespace(asm=lambda _: code), 1, None, frames={1: None}, expected={1: (0,)})


class Host(TestCase):
    def test_two_preconditions(self):
        b = host.Board()
        for v in range(8):
            for pending, code in ((b._replace(wait=1), 'H144'), (b._replace(flag=2, wait=1), '65C0')):
                r = host.resolve(pending, 7, 2, v, ZERO, NEXT)
                self.assertEqual((r.value, r.cause, r.distance, r.after), (0, code, None, pending))

    def test_h128_irrelevant(self):
        b = host.Board()
        for lock in (0, 1):
            board = b._replace(latch=b.latch._replace(locked=lock))
            self.assertEqual(host.resolve(board, 7, 2, 3, ZERO, NEXT).value, 3)

    def test_zero_no_mutation(self):
        r = host.resolve(host.Board(), 7, 0, 0, ZERO, ZERO)
        self.assertEqual(r, host.Reply(0, '零', None, host.Board()))

    def test_wait_expiration_on_ninth_tick(self):
        b = host.Board(wait=1)
        for _ in range(8):
            b = host.advance(b, DT)
        self.assertEqual((b.wait, b.elapsed, b.latch.locked), (1, 1, 1))
        c = host.advance(b, DT)
        self.assertEqual((c.wait, c.elapsed, c.latch.locked, c.latch.elapsed), (0, 0, 0, 0))

    def test_two_timers_expire_separately(self):
        b = host.advance(host.Board(wait=1, elapsed=1), DT)
        self.assertEqual((b.wait, b.latch.locked, b.latch.elapsed), (0, 1, DT))

    def test_third_axis_and_inclusive_boundary(self):
        for v in range(1, 5):
            for t in (-1, 0, 1):
                r = host.resolve(host.Board(), 7, 2, v, ZERO, (0, neighbor(2, t), 0))
                self.assertEqual(r.value, 0 if t > 0 else v)
                self.assertEqual(r.clear, None if t > 0 else 0)

    def test_unmarked_not_absent(self):
        zero = host.resolve(host.Board(nodes=((2, 0),)), 7, 2, 3, ZERO, NEXT)
        none = host.resolve(host.Board(nodes=()), 7, 2, 3, ZERO, NEXT)
        self.assertEqual((zero.cause, zero.value), ('節點', 0))
        self.assertEqual((none.value, none.clear), (3, None))

    def test_take(self):
        for k, t in ((0, 20), (1, 20), (2, 24)):
            r = host.resolve(host.Board(), 7, 2, 1, ZERO, NEXT, k)
            self.assertEqual((r.clear, r.give, r.mark, r.clock, r.pending), (0, 1, 1, t, 0))
            self.assertEqual((r.after.latch.key, r.after.flag), (7, 1))
            self.assertEqual(dict(r.after.nodes), {2: 0, 7: 1, 8: 0})

    def test_second_offer_after_a_take(self):
        first = host.resolve(host.Board(), 7, 2, 1, ZERO, NEXT)
        after = host.resolve(first.after, 8, 2, 1, ZERO, NEXT)
        self.assertEqual((after.cause, after.after), ('節點', first.after))

    def test_clear_latch_for_ordinary_loss(self):
        for v in (2, 3, 4):
            r = host.resolve(host.Board(), 7, 2, v, ZERO, NEXT)
            self.assertEqual((r.clear, r.give, r.pending, r.mark, r.clock), (0, None, 0, 1, None))
            self.assertEqual((r.after.latch.locked, r.after.latch.key, r.after.flag), (0, 2, 2))
            self.assertEqual(host.resolve(r.after, 8, 2, 1, ZERO, NEXT).cause, '65C0')

    def test_late_loss_skips_distance_and_node(self):
        b = host.Board()
        for v in (5, 6, 7):
            r = host.resolve(b, 7, 2, v, ZERO, (0, 8, 0))
            self.assertEqual((r.distance, r.pending, r.reset, r.value), (None, 1, 0, v))
            self.assertEqual((r.after.flag, r.after.nodes), (2, b.nodes))

    def test_restrict_witness(self):
        with self.assertRaises(ValueError):
            host.resolve(host.Board(), 7, 7, 1, ZERO, NEXT)
        with self.assertRaises(ValueError):
            host.resolve(host.Board(), 7, 2, 8, ZERO, NEXT)


class Receive(TestCase):
    def test_side_filter_for_game(self):
        for value in range(8):
            a, token, append = pop.received('Game', 0, value)
            self.assertEqual(append, 0xA264AB)
            self.assertEqual((a, token), (0xA26490, 1009) if value == 1 else (None, None))

    def test_side_filter_for_alternate_layers(self):
        for layer in ('GamePlayGround', 'GamePractice'):
            self.assertIsNone(pop.received(layer, 128, 0)[0])
            self.assertEqual(pop.received(layer, 0, 2)[1], -1)
        self.assertEqual(pop.received('GamePractice', 128, 5), (0x98AD3C, 1009, 0x98AD72))
        self.assertEqual(pop.received('GamePlayGround', 128, 5), (0x97AC1E, -1, 0x97AC38))

    def test_missing_character(self):
        self.assertEqual(pop.pop('Game', 0, 1, False), (True, None, True))
        self.assertEqual(pop.pop('GamePractice', 0, 1, False), (True, None, False))
        self.assertEqual(pop.pop('GamePractice', 128, 1, False), (True, None, True))

    def test_paused_queue(self):
        for phase in (2, 4):
            self.assertEqual(pop.pop('Game', 0, phase, True), (False, None, False))
        self.assertEqual(pop.pop('Game', 0, 1, True), (True, 0xA18FCD, True))
        self.assertEqual(pop.pop('GamePractice', 0, 1, True), (True, 0x98EBD0, True))

    def test_first_21_3_not_nearest_or_specific_key(self):
        a = ((7, (21, 1)), (3, (22, 2)), (8, (21, 3)), (1, (21, 3)))
        self.assertEqual(pop.interrupt(a), 8)
        self.assertEqual(pop.interrupt(reversed(a)), 1)
        self.assertIsNone(pop.interrupt(a[:2]))

    def test_three_ignores_value(self):
        self.assertEqual(action(3, 0), action(3, 1))
        a = action(3, 0)
        self.assertEqual((a.name, a.no, a.other, a.queue), ('延取', 3, 2, None))
        self.assertFalse(again(3, 0))

    def test_direct_four_replaced_by_five(self):
        a = action(4, 0)
        self.assertEqual((a.no, a.other, a.queue, a.early), (5, None, None, False))
        self.assertFalse(again(4, 0))

    def test_miss_repeats_f39_even_if_previously_6(self):
        for n in (1, 6, 9):
            self.assertTrue(again(n, 0))
            self.assertEqual([action(n, 0, p).no for p in (None, 0, 1)], [2, 2, 6])
        with self.assertRaises(ValueError):
            action(3, 0, 1)

    def test_same_no_different_effects(self):
        for n in (1, 6):
            a = action(n, 1)
            self.assertEqual((a.no, a.other, a.queue, a.strips, a.face), (n, 1, 1, False, 'R.BALL'))
            for v in (2, 3, 4):
                d = action(n, v)
                self.assertEqual((d.no, d.other, d.queue, d.strips, d.face), (n, 1, 2, True, 'V+12'))

    def test_nine_not_ordinary(self):
        for value in (5, 6, 7):
            a = action(9, value)
            self.assertEqual((a.no, a.other, a.strips, a.early, a.queue), (9, 3, True, True, None))
        self.assertEqual(action(9, 0).name, '未中')
        with self.assertRaises(ValueError):
            action(9, 1)

    def test_previous_number_not_current_number(self):
        self.assertEqual(pairs(action(1, 0), False, REST, (2, 25), (1, 10)), ((1, 25), (21, 2), (1, 10)))
        self.assertEqual(pairs(action(3, 1), False, (21, 19), (2, 25), (1, 10)), ((21, 25), (21, 3), (0, 0)))

    def test_other_untouched_on_miss(self):
        self.assertEqual(pairs(action(6, 0), True, HOLD, (23, 1), (2, 4)), ((23, 1), HOLD, (2, 4)))
        self.assertEqual(pairs(action(9, 7), True, HOLD, (23, 1), (2, 4)), ((1, 1), (22, 3), (0, 0)))


class Effects(TestCase):
    def test_both_eligible_other_wins_token(self):
        for v, token in ((1, 16), (2, 17)):
            a = effects.assists(action(1, v), 1, 1, 1, 1)
            self.assertEqual(a[:2], (1, 1))
            self.assertEqual(a[3:5], (token, 20))

    def test_loss_still_counts(self):
        self.assertEqual(effects.assists(action(1, 3), 1, 0, 1, 1), (1, 0, 0, 25, 20, 0, 0))
        self.assertEqual(effects.assists(action(9, 6), 1, 0, 1, 0), (1, 0, 0, None, None, 0, 0))

    def test_counters_not_v91(self):
        self.assertEqual(effects.assists(action(1, 1), 1, 0, 0, 1), (0, 0, 1, 24, 20, 1, 1))

    def test_delayed_stat_and_ui(self):
        a = action(3, 0)
        self.assertEqual(effects.assists(a, 1, 1, 1, 1), (0, 1, 0, None, None, 0, 0))
        self.assertEqual(effects.assists(a, 1, 1, 1, 1, event=True), (1, 0, 1, None, None, 1, 1))
        with self.assertRaises(ValueError):
            effects.assists(action(4, 0), 1, 0, 1, 1, event=True)

    def test_31_filter_compares_different_keys(self):
        players = ((2, (31, 12)), (7, (31, 14)), (6, (31, 15)))
        self.assertEqual(effects.release(0, False, 2, 7, players), 7)
        self.assertEqual(effects.release(128, False, 2, 7, players), 2)
        self.assertEqual(effects.release(0, True, 2, 7, players), 2)
        self.assertIsNone(effects.release(0, False, 2, 7, players[2:]))


INITIAL = event.State(Possession(2, 7, 1, 1), (2, 1, 2, 3, 3, 3), 1)
SWITCHED = (3, 3, 3, 2, 1, 2)
STRIPPED = (2, 2, 2, 3, 3, 3)


class Logic(TestCase):
    def test_string_and_type_filter(self):
        self.assertEqual(event.event((21, 3), matching=False), event.Result())
        self.assertEqual(event.event((21, 3), atom='SnSteal'), event.Result())
        self.assertEqual(event.event((21, 1)), event.Result(True))

    def test_event_pairs(self):
        self.assertEqual(
            [event.event((21, i)).queue for i in range(1, 10)], [None, None, 1, None, None, None, None, None, 2]
        )
        self.assertEqual([n for n in range(16) if event.event((26, n)).queue == 1], [3, 4, 8, 9])
        self.assertEqual(event.event((21, 3), k=2).clock, 24)
        self.assertEqual(event.event((26, 9), k=1).clock, 20)

    def test_immediate_take_changes_key_before_drain(self):
        s = event.change(INITIAL, action(1, 1))
        self.assertEqual(s, event.State(Possession(7, 2, 1, 1, (1,)), SWITCHED, 0))
        self.assertEqual(list(event.trace(INITIAL, 1, 1))[-1][-1].ball, Possession(7, 2, 1, 1))

    def test_ordinary_strip_changes_role_not_key(self):
        s = event.change(INITIAL, action(1, 3))
        self.assertEqual(s.roles, STRIPPED)
        self.assertEqual(s.ball, Possession(2, 7, 1, 1, (2,)))
        self.assertEqual(list(event.trace(INITIAL, 1, 3))[-1][-1].ball, Possession(2, 7, 2, 1))

    def test_no_award_on_proposal_or_without_notice(self):
        self.assertEqual(list(event.trace(INITIAL, 3, 1, cue=False)), [('套用', (21, 3), 1, INITIAL)])

    def test_event_takes_even_with_zero(self):
        _, step, last = event.trace(INITIAL, 3, 0)
        self.assertEqual(step[-1].ball, Possession(7, 2, 1, 1, (1,)))
        self.assertEqual(last[-1].roles, SWITCHED)

    def test_four_before_stealin(self):
        history = list(event.trace(INITIAL, 3, 1, interrupted=True))
        self.assertEqual([x[0] for x in history], ['套用', '直呼', 'StealIn'])
        self.assertEqual(history[-1][1:], ((21, 5), 0, INITIAL))
        with self.assertRaises(ValueError):
            list(event.trace(INITIAL, 9, 7, interrupted=True))

    def test_delayed_strip_not_delayed_role(self):
        a, b, c = event.trace(INITIAL, 9, 5)
        self.assertEqual(a[-1], INITIAL._replace(roles=STRIPPED))
        self.assertEqual(b[-1].ball.pending, (2,))
        self.assertEqual(c[0], '480730')
        self.assertEqual(c[-1].ball, Possession(2, 7, 2, 1))

    def test_two_distinct_exceptions(self):
        p = event.apply(INITIAL, 7, 1, phase=9)
        self.assertEqual((p.ball.key, p.roles), (2, SWITCHED))
        s = event.apply(INITIAL, 7, 1, protected=True)
        self.assertEqual((s.ball.key, s.roles), (7, (2, 1, 2, 3, 1, 3)))

    def test_existing_queue_drained_in_order(self):
        s = event.apply(INITIAL, 2, 2)
        history = list(event.trace(s, 1, 1, cue=False))
        self.assertEqual(history[0][-1].ball.pending, (2, 1))
        self.assertEqual(history[-1][-1].ball, Possession(7, 2, 1, 2))


class Trajectories(TestCase):
    def test_value_two_no_write(self):
        a = drops.ordinary(2, (3, 2, 1))
        self.assertIsNone(a.write)
        self.assertEqual((a.start, a.velocity((4, 3, 2))), ((3, 2, 1), (4, 3, 2)))

    def test_three_and_four(self):
        self.assertEqual(drops.ordinary(3, ZERO).velocity(ZERO), (1, -1, 0))
        self.assertEqual(drops.ordinary(4, ZERO).velocity(ZERO), (1, -1, 1))
        with self.assertRaises(ValueError):
            drops.ordinary(5, ZERO)

    def test_late_source_not_display_when_found(self):
        a = drops.delayed(7, ZERO, (0, 0, 10), NEXT)
        b = drops.delayed(7, None, (0, 0, 10), NEXT)
        self.assertEqual((a.start, a.write), ((0, 1, 0), (0, 6.5, 1)))
        self.assertEqual((b.start, b.write), ((0, 1, 10), (0, 6.5, -1)))

    def test_rotation_sign(self):
        a, b = (drops.delayed(i, ZERO, ZERO, NEXT).write for i in (5, 6))
        self.assertEqual(a, (-b[0], b[1], b[2]))
        self.assertAlmostEqual(a[0], 0.963558, places=5)
        self.assertAlmostEqual(a[2], 0.267499, places=5)

    def test_not_merely_horizontal_unit(self):
        p = drops.delayed(7, (0, 3, 0), ZERO, (0, 9, 4))
        self.assertEqual(p.start, (0, 1, 0))
        self.assertEqual(p.write, (0, 6.5, single(0.8)))

    def test_zero_direction(self):
        self.assertEqual(drops.delayed(6, ZERO, ZERO, ZERO).write, (0, 6.5, 0))

    def test_distinct_ground_steps(self):
        for i, launch in ((3, drops.ordinary(3, (0, 1, 0))), (12, drops.delayed(6, ZERO, ZERO, NEXT))):
            w = drops.samples(launch.start, launch.write, [DT] * 16)
            self.assertEqual(next(j for j, p in enumerate(w, 1) if p.new), i)


def clip(frames, *markers):
    events = tuple(Event(pack('<f', i / frames), name, single(i / frames)) for i, name in markers)
    return Clip('fake', 0, 100, 'NAME', b'', 30, frames, b'', events)


def layout(q):
    """Synthetic block with ORIGIN/BALL last and unequal track data. No source assets."""
    bones = [(b'a', None)] * 59 + [(b'ORIGIN', None), (b'BALL', None)]
    h = pack('<ifi', 0, 30, q.frames) + bytes(330)
    details = [(q.offset, origins.STEAL_NAMES[0], h, [(e.raw, e.name.encode()) for e in q.events])]
    block = pack('<I', 61) + b''.join(
        pack('<I', q.frames) + b''.join(pack('<4f16x', i, i, axis, -i) for i in range(q.frames))
        for axis in range(61)
    )
    return dict(origins.lookup('fake', bones, details, [block], b'StealIn', origins.STEAL_NAMES))['fake', 0]


class Tracks(TestCase):
    def test_last_exact_candidate(self):
        data = (clip(8), clip(10))
        idx = SimpleNamespace(get=lambda *_: data)
        all_, last = clips.candidates(idx, 'F', 'NAME')
        self.assertEqual(all_, data)
        self.assertIs(last, data[1])
        with self.assertRaises(ValueError):
            clips.candidates(idx, 'F', 'name')

    def test_event_file_order_and_offset(self):
        rows = []
        q = clip(10, (5, 'SnSteal'), (2, 'StealIn'))
        clips.atoms(lambda *a: rows.append(a), 21, 3, 'M', 1, q)
        self.assertEqual([r[6:9] for r in rows], [(0, 511, 'SnSteal'), (1, 580, 'StealIn')])
        self.assertEqual(rows[1][10], pack('<f', 0.2).hex())

    def test_nearest_key_tie_goes_up(self):
        q = clip(4, (0, 'SnTouch'), (1.5, 'StealIn'))
        sample = track.checked(q, layout(q))
        self.assertEqual((sample.key, sample.event_offset), (2, 580))
        self.assertEqual((sample.origin.xyz, sample.ball.xyz), ((2, 59, -2), (2, 60, -2)))

    def test_no_fallback_without_marker(self):
        q = clip(4, (1, 'SnSteal'))
        self.assertIsNone(track.checked(q, layout(q)))

    def test_invalid_ordinals(self):
        q = clip(4, (1, 'StealIn'))
        entry = layout(q)
        with self.assertRaises(ValueError):
            track.checked(q, entry._replace(tracks=62))
        with self.assertRaises(ValueError):
            track.checked(q, entry._replace(sample=entry.sample._replace(key=3)))
        with self.assertRaises(ValueError):
            track.checked(q, entry._replace(sample=None))

    def test_duplicate_stealin_not_in_scope(self):
        q = clip(4, (1, 'StealIn'), (2, 'StealIn'))
        with self.assertRaises(ValueError):
            track.checked(q, layout(q))


class Playback(TestCase):
    def test_rates_separate(self):
        self.assertEqual(speed(21, 50), single(1.02))
        self.assertEqual(speed(21, 50, 0.125), single(1.145))
        self.assertEqual(speed(22, 50, 0.125), 1)

    def test_21_only_history(self):
        for g, v in product((21, 22), range(8)):
            self.assertEqual(flagged(g, v), int((g, v) == (21, 1)))

    def test_transition_changes_notice_step(self):
        q = clip(61, (45, 'StealIn'))
        for prev, expected in ((True, (13, 17)), (False, (12, 16))):
            _, ticks = notices.sweep(q, previous=prev)
            self.assertEqual((at(ticks, 'StealIn'), at(ticks, 'AnimEnd')), expected)

    def test_22_has_no_stealin_by_default(self):
        _, ticks = notices.sweep(clip(81), 22)
        self.assertIsNone(at(ticks, 'StealIn'))
        self.assertEqual(at(ticks, 'AnimEnd'), 23)

    def test_last_frame_then_end(self):
        _, ticks = notices.sweep(clip(36, (35, 'StealIn')))
        self.assertEqual(ticks[-1].notices, ('StealIn', 'AnimEnd'))

    def test_replacement_cancels_old_notice(self):
        old = notices.sweep(clip(61, (45, 'StealIn')))[1]
        new = notices.sweep(clip(36, (35, 'StealIn')))[1]
        changed = list(notices.shift(old, old, new, 13, 1))
        self.assertIsNone(changed[12][4])
        self.assertEqual(changed[12][1:4], (5, 1, ''))
        self.assertEqual(changed[12][5:7], (3, 12))
        self.assertTrue(all(r[4] is None for r in changed))

    def test_later_replacement_still_leaves_d_cue(self):
        old = notices.sweep(clip(61, (45, 'StealIn')))[1]
        new = notices.sweep(clip(36))[1]
        changed = list(notices.shift(old, old, new, 14, 1))
        self.assertEqual(changed[12][4], 1)
        self.assertEqual(changed[13][7:11], ('StealIn', 1, 1, 5))
        lost = list(notices.shift(old, old, new, 14, 0))
        self.assertEqual(lost[12][4], 1)
        self.assertEqual(lost[13][9], 0)


class Rendering(TestCase):
    def test_two_j_relinks(self):
        chosen = {(g, n) for g, n in clips.PAIRS if view.visual('J', (g, n), 0, True).archive}
        self.assertEqual(chosen, {(21, 1), (22, 2)})

    def test_22_clears_previous_if_linked(self):
        self.assertEqual(view.visual('J', (22, 1), 0, True).clear, 0)
        self.assertIsNone(view.visual('J', (22, 1), 0, False).clear)

    def test_actor_changes_before_or_after_stealin(self):
        self.assertEqual(view.actors(action(6, 1), 1), (None, 7))
        self.assertEqual(view.actors(action(1, 3), 3), (7, None))
        self.assertEqual(view.actors(action(3, 0), 0), (2, None))
        self.assertEqual(view.actors(action(3, 1), 1), (2, 7))
        self.assertEqual(view.actors(action(3, 1), 1, False), (2, None))

    def test_logic_state_two_overrides_link(self):
        self.assertEqual(source(2, 0, True).source, 'B+1212')
        self.assertEqual(source(1, 0, True).source, 'D 的 BALL')

    def test_flag_required_for_just_two_sounds(self):
        for atom, (_, key, _) in sounds.CUES.items():
            self.assertEqual(sounds.sound(atom, 1), key)
            self.assertEqual(sounds.sound(atom, 0), None if atom in ('SnTouch', 'SnCatch') else key)
        self.assertIsNone(sounds.sound('StealIn', 1))

    def test_miss_can_still_sound(self):
        q = clip(17, (3, 'SnSteal'), (7, 'SnCatch'), (7, 'SnTouch'), (7, 'StealIn'))
        self.assertEqual(sounds.keys(q, 0), (28,))
        self.assertEqual(sounds.keys(q, 1), (28, 8, 23))
        self.assertEqual(sounds.keys(clip(61, (45, 'StealIn')), 1), ())


class End(TestCase):
    def test_still_uses_value_not_role(self):
        for v, no in ((0, 19), (1, 1), (3, 19)):
            a = finish.finish(21, v, False)
            self.assertEqual((a.group, a.no), (1, no))
            self.assertIsNotNone(a.v99)
            self.assertEqual(finish.resume(a, 21, 3, 1, 2, 1), ('直寫', 1, no))

    def test_22_never_uses_1752(self):
        self.assertEqual(finish.finish(22, 1, False)[:2], REST)
        self.assertEqual(finish.finish(22, 1, True)[:2], (2, 25))

    def test_direction_v108(self):
        self.assertEqual(finish.finish(21, 1, True, 16), finish.End(2, 16, 0x51F67D))
        self.assertEqual(finish.finish(21, 7, True, 16), finish.End(2, 25, 0x51F6D8))

    def test_queue_after_end(self):
        self.assertEqual(finish.tail(1, 'AnimEnd', 0, 21, 1, 21)[3:], (0x52F604, 0x52F76F, 0x52E775, 0x52EE45))
        self.assertEqual(finish.tail(1, 'AnimEnd', 0, 22, 1, 23)[3:], (0x52F614, 0x52F76F, None, 0x52EE45))
        self.assertEqual(finish.tail(1, 'AnimEnd', 0, 21, 0, 21)[3:], (0x52F604, 0x52F76F, None, None))

    def test_no_end_callback(self):
        for args in ((1, 'StealIn', 0), (0, 'AnimEnd', 0), (1, 'AnimEnd', 1)):
            self.assertEqual(finish.tail(*args, 21, 1, 21)[3:], (None,) * 4)


class Counter(TestCase):
    def test_22_2_only_and_below_one(self):
        self.assertFalse(counter.shot(1, 0, 8, 0, 1, 1).poll)
        self.assertFalse(counter.shot(2, 1, 8, 0, 1, 1).poll)
        self.assertTrue(counter.shot(2, neighbor(1, -1), 8, 0, 1, 1).poll)

    def test_area_before_input(self):
        self.assertFalse(counter.shot(2, 0, 12, 0, 1, 1).poll)
        self.assertFalse(counter.shot(2, 0, 6, 1, 1, 1).poll)
        self.assertEqual(counter.shot(2, 0, 8, 1, 1, 1).path, '11:3')

    def test_gate_after_consumption(self):
        self.assertEqual(counter.shot(2, 0, 8, 0, 0, 1), counter.Response('讀零', True))
        self.assertEqual(counter.shot(2, 0, 8, 0, 1, 0), counter.Response('3,3,0', True, True, 0x4BEDE4))
        self.assertEqual(counter.shot(2, 0, 8, 0, 1, 1), counter.Response('11:3', True, True, 0x4BEF80))

    def test_box_closed(self):
        self.assertTrue(counter.near((0.3, 9, -0.3), ZERO).square)
        self.assertFalse(counter.near((neighbor(0.3, 1), 9, -0.3), ZERO).square)
        self.assertTrue(counter.near((0.15, 0, 0), ZERO).first)

    def test_opposite_comparisons_at_exact_offsets(self):
        self.assertFalse(counter.near((-0.3, 0, 1), ZERO).side)
        self.assertTrue(counter.near((6.3, 0, 1), (6, 0, 0)).side)
        self.assertFalse(counter.near((-6.3, 0, 1), (-6, 0, 0)).side)

    def test_distance_not_timer_or_y(self):
        self.assertEqual(counter.near((-1.5, 10, 0), ZERO), counter.Near(1.5, False, False, True, False))
        self.assertEqual(counter.near((-1.6, 0, 0), ZERO), counter.Near(single(1.6), False, False, False, True))
        self.assertFalse(counter.near((-2.425, 0, 0), ZERO).second)

    def test_tick_without_buttons(self):
        for d, s in product((0, 1), repeat=2):
            xs = list(counter.ticks(DT, d, s))
            self.assertEqual(xs[8][1], DT if d or s else 1)
            self.assertEqual(xs[-1][-1], DT if d or s else 1.25)

    def test_oversized_step(self):
        self.assertEqual(list(counter.ticks(1, True, True, 2))[-1], (2, 1, 1, 1, 2))

    def test_s_same_clock_gate(self):
        self.assertEqual(passes.special(1, 2, 1, 1), (False, None, 0x4B169B, 0x4B1F4A))
        self.assertEqual(passes.special(0, 2, 0, 1), (True, None, 0x4B16FC, 0x4B1BEA))

    def test_lookup_either_way_exits(self):
        self.assertEqual(passes.special(0.75, 2, 1, 0)[1:], (0x4B1708, 0x4B1714, 0x4B1716))
        self.assertEqual(passes.special(0.75, 2, 1, 1)[1:], (0x4B1708, 0x4B1714, 0x4B171B))

    def test_dead_island_with_internal_edges(self):
        graph = flow(
            [
                (1, 'jne', '0x3'),
                (2, 'jmp', '0x6'),
                (3, 'jmp', '0x6'),
                (4, 'push', '0xc'),
                (5, 'call', '0x541b60'),
                (6, 'ret', ''),
            ]
        )
        self.assertEqual(passes.reach(graph), {0, 1, 2, 5})
        self.assertEqual(graph.before[4], [3])

    def test_jump_over_one_exit_can_reconnect(self):
        graph = flow(
            [
                (1, 'jne', '0x3'),
                (2, 'jmp', '0x6'),
                (3, 'jmp', '0x4'),
                (4, 'push', '0xc'),
                (5, 'call', '0x541b60'),
                (6, 'ret', ''),
            ]
        )
        self.assertEqual(passes.reach(graph), set(range(6)))


class Continuation(TestCase):
    carrier = (0, 0, 6.75)
    game = SimpleNamespace(ball=INITIAL.ball, roles=INITIAL.roles, actor=2, mode=0)

    def setUp(self):
        self.rows = {}
        self.moments = example.timeline((self.carrier, self.game, 9, 15, HOLD, 12), {}, self.write)

    def write(self, table, *fields):
        self.assertEqual(len(example.TABLES[table].split()), len(fields))
        self.rows.setdefault(table, []).append(fields)

    def witness(self, t):
        m = self.moments[t.tick, t.early, t.marked]
        return example.propose(t, m, 2, self.carrier, {}, self.write)

    def test_opening_tick(self):
        m = self.moments
        self.assertIsNone(m[11, False, False].call)
        self.assertEqual(m[12, False, False].target, (23, 1))
        self.assertEqual(m[15, False, False].target, HOLD)
        self.assertEqual(m[25, False, False][3:5], (2, 0))
        self.assertEqual(m[26, False, False][3:5], (0, 1))
        self.assertEqual(m[26, False, True].counted, 3.5)

    def test_different_zero_paths(self):
        self.assertEqual(self.witness(example.Case('a', 12)), ('未開', '略過', 1, 0, 0))
        self.assertEqual(self.witness(example.Case('b', 12, early=True)), ('未列', '略過', 1, 0, 0))
        self.assertEqual(self.witness(example.Case('c', raw=32767)), ('一般', '首未過', 1, 2, 0))

    def test_proposals(self):
        self.assertEqual(self.witness(example.Case('a')), ('一般', '次未過', 1, 2, 3))
        self.assertEqual(self.witness(example.Case('b', marked=True)), ('過三', '取', 3, 2, 1))
        self.assertEqual(self.witness(example.Case('c', marked=True, raw=32767)), ('過三', '撥', 9, 2, 6))
        self.assertEqual(self.witness(example.Case('d', opponent=(11, 73), f39=1)), ('假動作', '雙過', 6, 2, 1))

    def test_host_difference_after_proposal(self):
        for raw, expected in ((1000, 0), (32767, 6)):
            t = example.Case('a', marked=True, height=2, raw=raw)
            r = example.relay(t, host.Board(), self.carrier, self.witness(t), self.write)
            self.assertEqual(r.value, expected)

    def test_zero_reply_link_and_owner_can_diverge(self):
        t = example.Case('a', marked=True, height=2)
        p = self.witness(t)
        r = example.relay(t, host.Board(), self.carrier, p, self.write)
        library = {(21, 3, 'M'): clip(61, (45, 'StealIn'))}
        _, s, i, req, next_, actor = example.settle(
            t, self.moments[26, False, True], self.game, p, r, library, self.write
        )
        self.assertEqual((i, req, s.ball.key, next_, actor), (13, 1, 7, '1:19', 2))
        self.assertEqual([a[2] for a in self.rows['steal-sequence']], ['套用', 'StealIn', '4806A0', 'B後'])

    def test_interrupt_only_on_middle_path(self):
        example.counter(self.carrier, 13, self.write)
        self.assertEqual(
            [r[-4:] for r in self.rows['steal-break']],
            [(0, '21:3', 13, 1), (1, '21:5', None, None), (0, '21:3', 13, 1), (0, '21:3', 13, 1)],
        )


class LastRound(TestCase):
    def setUp(self):
        self.q = clip(61, (45, 'StealIn'))
        self.before = notices.sweep(self.q)[1]
        self.no_blend = notices.sweep(self.q, previous=False)[1]
        self.after = notices.sweep(clip(36, (35, 'StealIn')))[1]

    def test_drawing_can_relink_first(self):
        r = example.race(INITIAL, (2, 7), True, DT, self.before, self.after, self.no_blend, 13)
        self.assertEqual(r, (1, '11:3', 1, 5, 1, 0, None, 2, 12, 1, 1))

    def test_drawing_also_has_blend(self):
        r = example.race(INITIAL, (2, 7), True, DT, self.before, self.after, self.before, 13)
        self.assertEqual((r.queue, r.relink), (None, 0))

    def test_reverse_order_changes_holders_role(self):
        r = example.race(INITIAL, (7, 2), True, DT, self.before, self.after, self.before, 13)
        self.assertEqual(r, (3, '非角色1', 0, 3, 13, 1, 1, 7, 12, 0, 0))

    def test_no_d_input(self):
        r = example.race(INITIAL, (2, 7), False, DT, self.before, self.after, self.before, 13)
        self.assertEqual((r.role, r.shot, r.queue, r.key), (1, '讀零', 1, 7))

    def test_cross_both_orders(self):
        clips = {(21, 3, 'M'): self.q, (21, 5, 'M'): clip(36, (35, 'StealIn')), (22, 2, 'M'): clip(81)}
        rec = []
        example.crossing(INITIAL, clips, 13, lambda *a: rec.append(a))
        self.assertEqual(len(rec), 8)
        self.assertTrue(all(len(a) == 1 + len(example.TABLES[a[0]].split()) and a[5] == DT for a in rec))
        self.assertEqual(sum(x[-1] for x in rec), 4)
