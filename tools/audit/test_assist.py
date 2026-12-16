"""Invented clips, clocks, coordinates and initial cells. No archives, PE, disassembler or live client."""

from itertools import product
from math import inf, nextafter
from struct import pack
from types import SimpleNamespace
from unittest import TestCase

import assist_aim as aim
import assist_ball as ball
import assist_board as board
import assist_clock as clock
import assist_extra as extra
import assist_kind as kind
import assist_pass as passing
import assist_paths as paths
import assist_series as series
import assist_shot as shot
import assist_sides as sides
import assist_turn as turn
from assist_ball import Ball
from assist_clock import FAKE, PIVOT, SHOT, Steps
from assist_probe import display
from assist_records import Mode, Shot, due, game, release
from block_records import seeded
from client import single
from jumper_notices import Timing
from jumper_score import Host
from origins import Sample, TrackKey
from passing_dribble import zone
from passing_precision import value, word
from passing_ranges import neighbor
from pick_award import Possession
from pick_notices import sweep
from play_totals import nonzero, pages
from solutions import Grid
from timelines import Clip, Event

DT = 0.125
TOKEN = 10000


def clip(n, *keys):
    events = tuple(Event(pack('<f', k / n), name, single(k / n)) for k, name in keys)
    return Clip('template', 0, 40, 'dummy', b'', 30, n, b'', events)


def motions(f=False, marker=3):
    return {
        PIVOT: clip(2),
        FAKE: clip(10 + int(f), (marker, 'FakeEnd'), (7, 'SFakeEnd')),
        SHOT: clip(38 if f else 35, (11 if f else 10, 'ShootOut')),
    }


def mid():
    return Ball(held=2.875).queue(4).advance(DT).catch(2)


def line(success, n=0, duration=0.96, air=False):
    return SimpleNamespace(index=n, tag='success' if success else 'fail', air=air, duration=duration)


def sample(x):
    clips = motions(x.tag == 'F')
    seq = tuple(clock.pushes(clips, x.dt, held=x.down, blend=x.blend))
    pairs = {(x.tag, i): SimpleNamespace(data=SimpleNamespace(index=i)) for i in (2, 1)}
    # Deliberately make the paired solution much longer. Only the other one is used at release.
    pool = {2: (line(True, duration=3), line(False, duration=4)), 1: (line(True), line(False, duration=1))}
    return series.story(x, mid(), clock.steps(seq), passing.lane(x.k, x.x), pairs, pool, 6, crosscheck=True)


class BallTests(TestCase):
    def test_blank_is_not_a_zero_value(self):
        self.assertEqual(list(map(display, (None, 0, (), (0, 2)))), ['—', 0, '—', '0,2'])

    def test_passin_changes_owner_before_the_state(self):
        b = mid()
        self.assertEqual(b, Ball(Possession(2, 1, 4, 1, (1,)), 0, True))
        self.assertEqual(b.advance(DT), Ball(Possession(2, 1, 1, 4), DT, True))

    def test_passin_changes_flag_even_when_no_award(self):
        for p in (2, 4, 7, 15):
            b = Ball().catch(2, phase=p)
            self.assertEqual(b, Ball(flag=True))

    def test_phase_nine_queues_one_but_does_not_replace_keys(self):
        self.assertEqual(Ball().catch(2, phase=9), Ball(flag=True).queue(1))

    def test_pass_away_from_intended_receiver_can_queue_two(self):
        b = Ball().catch(2, n=7)
        self.assertEqual(b, Ball(flag=True).queue(2))
        self.assertFalse(b.advance(DT).flag)

    def test_give_again_copies_same_key(self):
        b = Ball().give(2).give(2)
        self.assertEqual(b.keys, Possession(2, 2, 1, 2, (1, 1)))
        self.assertEqual(b.advance(DT).held, DT)

    def test_four_resets_only_one_of_these_fields(self):
        b = Ball(held=2, flag=True, lob=True).queue(4).advance(DT)
        self.assertEqual(b, (Possession(1, 3, 4, 1), 0, True, True))

    def test_one_clears_lob_not_the_other_flag_or_seconds(self):
        b = Ball(held=2, flag=True, lob=True).queue(1).advance(DT)
        self.assertEqual(b[1:], (2.125, True, False))

    def test_drain_all_then_add_only_once(self):
        b = Ball(held=2.875, flag=True)
        self.assertEqual(b.queue(4).queue(1).advance(DT).held, DT)
        self.assertEqual(b.queue(1).queue(4).advance(DT).held, 0)
        self.assertEqual(b.queue(1).queue(1).advance(DT).held, 3)

    def test_consumption_order_changes_second_reset(self):
        b = Ball(lob=True)
        self.assertEqual(b.queue(1).queue(2).advance(DT)[1:], (0, False, False))
        self.assertEqual(b.queue(2).queue(1).advance(DT)[1:], (DT, True, False))

    def test_two_clears_then_optionally_restores(self):
        for gate, air, lob in product((False, True), (None, False, True), (False, True)):
            b = Ball(held=3, flag=True, lob=lob).queue(2).advance(DT, gate=gate, air=air)
            self.assertEqual(b[1:], (0, lob or (gate and air is True), lob))

    def test_three_via_queue_is_not_a_direct_store(self):
        b = Ball(held=1)
        self.assertEqual(b.queue(3).advance(DT), b.advance(DT))
        self.assertEqual(b.shoot().advance(DT), Ball(Possession(1, 3, 3, 2), 1))

    def test_direct_store_does_not_erase_pending(self):
        b = Ball().give(2).shoot()
        self.assertEqual(b.keys, Possession(2, 1, 3, 2, (1,)))
        self.assertEqual(b.advance(DT).keys, Possession(2, 1, 1, 3))

    def test_float_step_and_double_accumulator(self):
        b = Ball()
        for _ in range(300):
            b = b.advance(0.01)
        self.assertEqual(b.held, 300 * single(0.01))
        self.assertLess(b.held, 3)
        self.assertEqual(single(b.held), 3)
        self.assertGreater(b.advance(0.01).held, 3)

    def test_first_closed_step(self):
        self.assertEqual([ball.boundary(t) for t in (DT, 0.1, 0.06, 0.01, 1 / 60)], [24, 30, 51, 301, 180])

    def test_bad_updates(self):
        for dt in (0, -1, inf, float('nan')):
            with self.assertRaises(ValueError):
                Ball().advance(dt)
        with self.assertRaises(ValueError):
            Ball().queue(5)
        with self.assertRaises(ValueError):
            ball.boundary(0.0001)

    def test_only_five_numbers_on_twelve(self):
        changed = {(g, n) for g, n in product((11, 12, 18), range(256)) if ball.clear(g, n, 2)}
        self.assertEqual(changed, {(12, n) for n in (1, 2, 23, 24, 25)})

    def test_clear_sites_and_strict_upper_limit(self):
        self.assertEqual(ball.clear(12, 2, nextafter(3, 0)), 0x4E6A01)
        self.assertEqual(ball.clear(12, 24, 0), 0x4E6A4C)
        self.assertIsNone(ball.clear(12, 1, 3))
        self.assertIsNone(ball.clear(12, 1, 2, True))


class PassTests(TestCase):
    send = tuple(SimpleNamespace(notices=n) for n in ((), (), ('PassOut',), ('AnimEnd',)))
    catch = tuple(SimpleNamespace(notices=n) for n in ((), ('PassIn', 'AnimEnd')))

    def plan(self, origin='讀回', dt=DT, u=0.6):
        return passing.schedule(single(u), dt, origin, self.send, self.catch)

    def test_quarter_turn(self):
        a = (7, 2, 5)
        self.assertEqual(passing.rotate(a), (5, 2, -7))
        for _ in range(4):
            a = passing.rotate(a)
        self.assertEqual(a, (7, 2, 5))

    def test_recompute_weight_for_k(self):
        a, b = [passing.lane(k, 4.05) for k in (1, 2)]
        self.assertEqual((a.weight, b.weight), (0x53D0A0, 0x53D000))
        self.assertEqual(a.width, b.width)
        self.assertLess(a.limit, b.limit)
        self.assertEqual(a.choice, b.choice)
        self.assertEqual(a.choice[:3], (0x4A81BC, 51, 1))

    def test_k1_width_is_measured_at_candidates_not_the_passer(self):
        rows = {}

        def record(name, *values):
            row = dict(zip(passing.TABLES[name].split(), values, strict=True))
            rows[row['player']] = row

        for x in passing.X7:
            rows.clear()
            a = passing.lane(1, x, record)
            self.assertEqual(a.width, single(1.5 * single(0.45)))
            self.assertEqual([i for i, row in rows.items() if row['width']], [6, 7])
            self.assertEqual(float(rows[1]['refXZ']), 10.5)
            self.assertAlmostEqual(float(rows[6]['refXZ']), 7.8, places=5)
            self.assertAlmostEqual(float(rows[7]['refXZ']), 10.5 - x, places=5)

    def test_three_includes_neither_equality_nor_other_team_shortcut(self):
        near, far = [passing.lane(1, x) for x in (4.05, 3.75)]
        self.assertEqual((far.player, far.gap, far.near, far.prefer), (7, 3, False, False))
        self.assertEqual((near.player, near.near, near.prefer, near.basket), (7, True, True, 3.75))
        with self.assertRaises(ValueError):
            passing.lane(1, 3)

    def test_first_pusher_depends_on_the_origin(self):
        self.assertEqual(self.plan('一先'), (4, 3, 0, 4, 6, 6, 7))
        self.assertEqual(self.plan('二先'), (4, 3, 1, 5, 7, 7, 8))
        self.assertEqual(self.plan(), (3, 2, 0, 4, 6, 6, 7))

    def test_equality_and_short_repr(self):
        self.assertEqual(self.plan(dt=0.1).apply, 6)
        short = value(word(0.6))
        self.assertEqual(short, 0.599853515625)
        self.assertEqual(self.plan('短值', 0.1, short).apply, 5)
        self.assertEqual(self.plan('短值', DT, short), self.plan())

    def test_crossing_cannot_retroactively_push_receiver(self):
        s = self.plan()
        result = tuple(passing.arrive(s, DT, self.send, self.catch))
        self.assertTrue(result[4].start)
        self.assertEqual(result[4].catch, ())
        self.assertEqual(result[6].catch, ('PassIn', 'AnimEnd'))
        self.assertEqual(result[6].mid, mid())
        self.assertEqual(result[6].after.held, 0.125)

    def test_separate_end_can_be_the_press_step(self):
        ticks = tuple(SimpleNamespace(notices=(x,)) for x in ('PassIn', 'end', 'AnimEnd'))
        s = passing.schedule(0.6, DT, '讀回', self.send, ticks)
        self.assertEqual((s.capture, s.end_in, s.earliest), (5, 7, 7))

    def test_late_passout_is_outside_this_fixture(self):
        with self.assertRaisesRegex(ValueError, 'PassOut'):
            passing.schedule(0, DT, '讀回', self.send, self.catch)
        with self.assertRaises(ValueError):
            self.plan('未給')
        with self.assertRaises(ValueError):
            self.plan(u=100)

    def test_success_and_failure_are_adjacent_inputs(self):
        self.assertEqual(passing.support(True, 16383), (0x519C46, 0x519CDE, 2, True, 0x519CD6))
        self.assertEqual(passing.support(True, 16384), (0x519C46, None, 0, False, None))
        self.assertEqual(passing.support(False, 16383), (0x519C46, 0x519CDE, 2, True, None))

    def test_two_timer_boundaries(self):
        self.assertEqual(series.timers(2, DT, 2)[:4], (2, 0.25, 1, 0.25))
        self.assertEqual(series.timers(2, DT, 3)[:4], (2, 0.375, 0, 0))
        self.assertEqual(series.timers(2, DT, 8)[:4], (2, 1, 0, 0))
        self.assertEqual(series.timers(2, DT, 9), series.start(0))

    def test_tenth_second_read_is_not_double(self):
        self.assertEqual(series.timers(2, 0.1, 3).short, single(0.3))
        self.assertEqual(series.timers(2, 0.1, 10), series.start(0))
        with self.assertRaises(ValueError):
            series.start(3)


class AttemptTests(TestCase):
    def test_second_poll_decides(self):
        for first in (False, True):
            self.assertEqual(shot.press(first, False, True), (False, False, 40, None))
            self.assertEqual(shot.press(first, True, True), (True, False, 22, 2))
            self.assertEqual(shot.press(first, True, False), (True, True, 40, None))

    def test_weighted_middle_not_symmetric(self):
        self.assertEqual(shot.middle(3.75), 62.882354736328125)
        self.assertAlmostEqual(shot.middle(3.75, 20, 80), 55.8235321)
        self.assertAlmostEqual(shot.middle(3.75, 80, 20), 69.9411774)
        self.assertEqual(shot.middle(6.25), 45)

    def test_area8_only(self):
        for d in (2, single(2.425), neighbor(6.25, 1)):
            with self.assertRaises(ValueError):
                shot.middle(d)
        self.assertGreater(shot.middle(neighbor(2.425, 1)), 0)

    def test_four_marks_without_a_change_to_the_input(self):
        x = [shot.adjust(50, 0, n, b) for n, b in ((1, 0), (0, 0), (1, 2), (0, 2))]
        self.assertEqual([u.mark for u in x], list(range(4)))
        self.assertEqual([u.added for u in x], [50] * 4)

    def test_both_bonus_values_take_same_arm(self):
        for p, n in product(range(7), range(2)):
            self.assertEqual(shot.adjust(50, p, n, 1), shot.adjust(50, p, n, 2))

    def test_first_fourth_and_sixth_position_without_bonus(self):
        for p in range(7):
            a = shot.adjust(50, p, False, 0)
            self.assertEqual(a.modified, single(50 * single(1.2)) if p in (1, 4, 6) else 50)

    def test_cap_then_extra_on_open_arm(self):
        self.assertEqual(shot.adjust(38, 1, False, 2, extra=9), (3, 100, 88, 97))
        self.assertEqual(shot.adjust(38, 1, True, 2, extra=9), (2, 100, 88, 88))

    def test_one_switch_only_changes_two_positions(self):
        diffs = {
            (p, n, b)
            for p, n, b in product(range(7), range(2), range(3))
            if shot.adjust(40, p, n, b) != shot.adjust(40, p, n, b, flag=True)
        }
        self.assertEqual(diffs, set(product((1, 4), (1,), (1, 2))))
        self.assertEqual(shot.adjust(40, 1, True, 1, flag=True).added, 70)

    def test_open_bonus_multipliers(self):
        self.assertEqual(
            [shot.adjust(50, p, False, 2).modified for p in range(7)], [50, 100, 70, 65, 100, 65, 70]
        )
        with self.assertRaises(ValueError):
            shot.adjust(50, 7, True, 2)
        with self.assertRaises(ValueError):
            shot.adjust(50, 0, True, 3)

    def test_one_unit_before_and_at_turn_distance(self):
        low, x = neighbor(2.425, -1), single(2.425)
        self.assertEqual((zone(low), zone(x)), (6, 6))
        self.assertEqual(turn.pick(low, 6, 0, 0, 0, 44), (2, 44, False, 44, 0x52C111))
        self.assertEqual(turn.pick(x, 6, 0, 0, 0, 44), (None, None, False, 2, 0x52C60A))

    def test_direct_choice_is_not_a_slot_number(self):
        self.assertEqual(turn.pick(3.75, 8, 0, 0, 0).no, 2)
        self.assertEqual(turn.pick(6.75, 12, 0, 1, 0), (None, None, False, 167, 0x52C2FC))
        self.assertEqual(turn.pick(2, 6, 2, 1, 0).no, 156)
        self.assertEqual(turn.pick(2, 6, 2, 0, 0).no, 16)

    def test_given_draw_can_be_replaced(self):
        for area, p, slot, raw in ((8, 2, 13, 163), (8, 4, 10, 165), (12, 2, 12, 163), (12, 4, 11, 165)):
            for flag, pos in product(range(2), (0, 4, 5, 6)):
                a = turn.pick(3 if area == 8 else 7, area, p, flag, pos, raw)
                on = bool(flag and pos in (4, 5))
                self.assertEqual(a[:4], (slot, raw, on, 2 if on else raw))

    def test_profile_not_position(self):
        self.assertEqual(turn.pick(7, 12, 1, 1, 0).no, 165)
        self.assertEqual(turn.pick(7, 12, 1, 1, 4).no, 2)
        self.assertEqual(turn.pick(2, 6, 1, 1, 4, 14).slot, 26)

    def test_slot_needs_byte(self):
        for x in (None, -1, 256):
            with self.assertRaises(ValueError):
                turn.pick(3, 8, 1, 0, 0, x)

    def test_local_and_pressed_are_separate(self):
        self.assertEqual(turn.change({}, 2, False, True), (0, False, False, False, None, None))
        self.assertEqual(turn.change({}, 2, True, False), (1, False, True, False, None, None))
        self.assertEqual(turn.change({}, 2, True, True), (1, True, False, False, None, None))

    def test_two_positive_pair_arms(self):
        pairs = {2: (1, 1), 58: (57, 0)}
        self.assertEqual(turn.change(pairs, 2, True, True), (1, True, False, True, 0x4E65B4, 1))
        self.assertEqual(turn.change(pairs, 58, True, True), (1, True, False, False, 0x4E660F, 57))


class PlaybackTests(TestCase):
    def test_residual_of_turn_is_input_of_fake_same_step(self):
        a, b, c, *_ = clock.pushes(motions(), DT)
        self.assertEqual((a.step, a.part, a.pair, a.atoms, a.new), (1, 1, PIVOT, ('AnimEnd',), FAKE))
        self.assertEqual(a.tick.probe, 3.28125)
        self.assertAlmostEqual(a.residual, 0.10595238)
        self.assertEqual((b.step, b.part, b.dt, b.atoms, b.new), (1, 2, a.residual, ('FakeEnd',), SHOT))
        self.assertEqual((c.step, c.part, c.pair, c.dt), (2, 1, SHOT, DT))

    def test_new_file_event_does_not_receive_a_second_remainder(self):
        q = tuple(clock.pushes(motions(), 0.375))
        old = q[1]
        self.assertEqual(old.atoms, ('FakeEnd',))
        self.assertEqual(old.skipped, ('SFakeEnd', 'AnimEnd'))
        self.assertIsNone(old.residual)
        self.assertLess(old.start, 0)
        self.assertEqual(q[2].tick.old, old.start)
        self.assertEqual(clock.steps(q), (1, 1, None, 3, 5))

    def test_fake_only_does_not_suppress_old_keys(self):
        q = tuple(clock.pushes(motions(), 0.375, held=False))
        self.assertEqual(q[-1].atoms, ('FakeEnd', 'SFakeEnd', 'AnimEnd'))
        self.assertEqual(clock.steps(q), (1, 1, 1, None, 1))
        self.assertFalse(any(a.pair == SHOT for a in q))

    def test_last_copy_can_change_the_step(self):
        first, last = (clock.steps(tuple(clock.pushes(motions(True, k), DT))) for k in (4, 3))
        self.assertEqual(first, (1, 2, None, 6, 13))
        self.assertEqual(last, (1, 1, None, 5, 12))

    def test_two_tables_diverge_at_one_sixteenth(self):
        a, b = [clock.steps(tuple(clock.pushes(motions(f), DT / 2))) for f in range(2)]
        self.assertEqual(a, (1, 2, None, 9, 22))
        self.assertEqual(b, (1, 2, None, 10, 24))

    def test_equal_transition_tags_only_affect_real_slot(self):
        a, b = [clock.steps(tuple(clock.pushes(motions(), DT, blend=m))) for m in range(2)]
        self.assertEqual(a, (1, 1, None, 4, 11))
        self.assertEqual(b, (1, 1, None, 5, 11))

    def test_two_resets_one_pre_release_tick(self):
        a, *_ = clock.checks(Steps(1, 1, None, 5, 11), DT, 0.96)
        self.assertEqual((a.resets, a.after.elapsed, a.after.early, a.after.armed), (2, DT, DT, True))

    def test_separate_resets_replace_instead_of_add(self):
        a, b, *_ = clock.checks(Steps(1, 2, None, 5, 11), DT, 0.96)
        self.assertEqual(a.after, b.after)
        self.assertEqual(b.resets, 1)

    def test_limit_itself_does_not_expire(self):
        q = tuple(clock.checks(Steps(1, 1, None, 5, 11), DT, 1))
        self.assertEqual((q[4].after.elapsed, q[4].after.active), (DT, True))
        self.assertEqual((q[-2].step, q[-2].probe, q[-2].expired), (12, 1, False))
        self.assertEqual((q[-1].step, q[-1].probe, q[-1].after.elapsed), (13, 1.125, 0))

    def test_expiry_can_precede_a_nominal_end_in_the_isolated_clock(self):
        q = tuple(clock.checks(Steps(1, 1, None, 5, 11), DT, 0))
        self.assertEqual(len(q), 5)
        self.assertTrue(q[-1].expired)

    def test_missing_or_duplicate_anchors_are_not_timing_zero(self):
        p = tuple(clock.pushes(motions(), DT))
        for q in ((), p[:-1], (p[0], p[1], *p[1:])):
            with self.assertRaises(ValueError):
                clock.steps(q)
        with self.assertRaises(ValueError):
            tuple(clock.checks(Steps(1, 2, 3, None, 4), DT, 1))

    def test_cannot_claim_excess_on_ordinary_push(self):
        p = tuple(clock.pushes(motions(), DT))
        with self.assertRaises(ValueError):
            clock.excess(p[1].tick, 1)


class AimTests(TestCase):
    grid = Grid((5, 8), (60, 120))
    q = clip(40, (1, 'SnJump'), (10, 'ShootOut'))
    obs = Sample(40 + 411 + 69, 40, 0.25, 10, 10, 61, TrackKey(59, 40, 612, 0.25, (0, 0, 0)), None)

    def test_paired_arm_uses_raw_zero(self):
        a = aim.focus(self.grid, 2, motions()[FAKE], None)
        self.assertEqual((a.data.canonical, a.data.radius, a.time), ((0, 0, 0), 10.5, 0))
        with self.assertRaises(ValueError):
            aim.focus(self.grid, 2, self.q, None)

    def test_unpaired_arm_transforms_origin_even_if_zero(self):
        a = aim.focus(self.grid, 1, self.q, self.obs)
        self.assertEqual((a.data.canonical, a.data.radius), ((6.75, 0, 0), 3.75))
        self.assertAlmostEqual(a.time, 0.43333333)

    def test_wrong_marker_or_bone_is_rejected(self):
        r = self.obs
        for other in (
            r._replace(event_offset=451),
            r._replace(key=11),
            r._replace(origin=r.origin._replace(track=60)),
        ):
            with self.assertRaises(ValueError):
                aim.focus(self.grid, 1, self.q, other)

    def test_preference_is_consumed_even_on_a_positive_list(self):
        rows = (line(True), line(True, 1), line(False))
        p = aim.pick({2: rows}, 2, passing.lane(1, 3.75), TOKEN, 3, 23)
        self.assertEqual((p.residue, p.mode, p.pool.indices), (3, 1, (0, 1)))
        self.assertIs(p.item, rows[1])

    def test_empty_requested_air_subset_falls_back(self):
        a, b = line(False), line(False, 1)
        p = aim.pick({2: (a, b)}, 2, passing.lane(1, 3.75), 0, 0, 3)
        self.assertEqual((p.pool.fallback, p.pool.indices, p.item), (True, (0, 1), a))
        with self.assertRaises(ValueError):
            aim.pick({2: (a, b)}, 2, passing.lane(1, 3.75), 0, 0)

    def test_near_uses_no_preference_draw(self):
        a, b = line(False, air=True), line(False, 1)
        p = aim.pick({2: (a, b)}, 2, passing.lane(1, 4.05), 0, 0)
        self.assertEqual((p.residue, p.pool.indices, p.item), (None, (1,), b))

    def test_retry_has_priority_and_needs_its_own_input(self):
        self.assertEqual(aim.again(0, True, True, 0), ('再抽', TOKEN))
        self.assertEqual(aim.again(TOKEN, False, True, None), ('清零', 0))
        self.assertEqual(aim.again(0, False, False, None), ('保留', 0))
        with self.assertRaises(ValueError):
            aim.again(0, True, False, None)

    def test_second_visit_sees_first_override(self):
        lane = passing.lane(1, 4.05)
        a = aim.repeated(lane, 2, 5000, (0, 1, 0, 0), (None, None))
        self.assertEqual(a[1:], (2, TOKEN, '清零', 0, '保留', 0))
        b = aim.repeated(lane, 0, 5000, (1, 0, 1, 1), (30000, 5000))
        self.assertEqual(b[1:], (0, TOKEN, '再抽', 0, '再抽', TOKEN))

    def test_initial_threshold_is_distinct_from_the_retest(self):
        h, m, v = aim.verdict(passing.lane(1, 4.05), 2, 24000)
        self.assertLess(h, 80)
        self.assertEqual((m, v), (2, 0))
        self.assertEqual(aim.again(v, True, False, 24000)[1], TOKEN)


class KindTests(TestCase):
    def test_categories_use_dwords(self):
        self.assertEqual([kind.kind(i) for i in range(22, 32)], [0, 3, 2, 3, 2, 0, 4, 1, 4, 4])
        self.assertEqual(
            [kind.kind(i) for i in (33, 41, 45, 46, 49, 50, 279, 0xFFFFFFFF)], [5, 2, 3, 2, 4, 0, 0, 0]
        )
        for i in (-1, 1 << 32):
            with self.assertRaises(ValueError):
                kind.kind(i)

    def test_first_switch_precedes_second(self):
        for odd in (0, 1):
            self.assertEqual(kind.override(22, 1, 1, odd), kind.override(22, 1, 0, odd))
            self.assertEqual(kind.override(22, 0, 1, odd)[0], 24 + 2 * odd)
            self.assertEqual(kind.override(22, 0, 0, odd), (22, None))

    def test_local_dispatch_does_not_change_a_saved_dword(self):
        local, site = kind.override(22, 1, 0, 1)
        s = Shot(saved=22)
        self.assertEqual((local, site, kind.kind(local)), (25, 0x53F2B8, 3))
        self.assertEqual(finish(shot=s).body, (2, 2, 0))

    def test_first_remainder_can_stop_before_copy(self):
        self.assertEqual(paths.side(True, 3, 0, True, 2), (1, 0, 0, False))
        self.assertEqual(paths.side(True, 0, 0, True, 2), (2, 0, 0, True))

    def test_second_draw_depends_on_the_byte(self):
        self.assertEqual(paths.side(True, 0, 1, True, 2), (3, 36, 2, True))
        self.assertEqual(paths.side(False, 0, 0, False, 1), (2, 36, 16, True))
        with self.assertRaises(ValueError):
            paths.side(False, 4, 0, False, 0)

    def test_census_rejects_wrong_low_byte_even_with_correct_cell(self):
        rows = [
            (1, 'mov', 'eax, dword ptr [ebp - 4]'),
            (2, 'mov', 'al, byte ptr [eax + 0x252]'),
            (3, 'add', 'cl, 1'),
            (4, 'mov', 'edx, dword ptr [ebp - 4]'),
            (5, 'mov', 'byte ptr [edx + 0x252], al'),
        ]
        c = SimpleNamespace(line={paths.FUNCTIONS[0]: 1}, asm=lambda _: rows, body=lambda _: ['++v1[594];'])
        with self.assertRaisesRegex(ValueError, 'same byte'):
            next(paths.stores(c))
        rows[2] = (3, 'add', 'al, 1')
        self.assertEqual(next(paths.stores(c))[1:], (5, 1, 594, 'dword ptr [ebp - 4]', 2, 3))


def finish(
    *, mode=None, shot=None, local=True, owner=True, prev=1, former=False, held=2.875, flag=True, mark=2, **kw
):
    return due(mode or game(1), shot or Shot(), local, owner, prev, former, held, flag, mark, **kw)


class ReleaseTests(TestCase):
    def test_unarmed_can_still_have_both_calls(self):
        r = release(game(1), Shot(), True, 2, armed=False)
        self.assertFalse(r.launch)
        self.assertEqual((r.v86, r.main, r.peer, r.stores), (0x4E6B5B, 2, 2, (594, 596)))

    def test_unarmed_18_is_instead_fourth(self):
        r = release(game(1), Shot(), True, 3, group=18, armed=False)
        self.assertEqual(r, (True, 0x51363D, 2, None, None, (594,), 0))
        self.assertEqual(
            release(game(1), Shot(), True, 3, group=18, fourth=0), (False, None, None, None, None, (), 3)
        )

    def test_marker_clear_on_18_precedes_pointer(self):
        m = game(1, present=False)
        self.assertEqual(release(m, Shot(), True, 3, group=18)[-2:], ((), 0))
        self.assertEqual(release(game(2), Shot(), True, 3, group=18)[-2:], ((), 3))
        self.assertEqual(release(m, Shot(), True, 3)[-2:], ((), 3))

    def test_all_three_release_cells_and_default(self):
        a = [release(game(1), Shot(), True, i, group=12).stores for i in (0, 1, 2, 3, 255)]
        self.assertEqual(a, [(594,), (594, 598), (594, 596), (594, 600), (594,)])

    def test_remote_starts_clock_not_local_call(self):
        r = release(game(1), Shot(), False, 1)
        self.assertEqual(r, (True, None, None, None, None, (), 1))

    def test_nonzero_f_caller_and_callee_differ(self):
        for f in (4, 16, 32, 36, 128):
            r = release(game(1, f=f), Shot(), True, 0)
            self.assertEqual((r.v86, r.peer, r.stores), (0x4E6C89, 2, ()))
            self.assertEqual(r.main, 2 if f in (16, 128) else None)

    def test_nonzero_f_on_eleven_still_needs_kind_and_value(self):
        for person, v in ((0, TOKEN), (1, 0)):
            a = release(game(1, f=128), Shot(v), True, 1, person=person)
            self.assertEqual((a.v86, a.main, a.peer), (None, None, 2))
        self.assertEqual(release(game(1), Shot(0), True, 0, person=0).main, 2)

    def test_other_mask_and_role_for_eighteen(self):
        for f, flag, v in product((4, 16, 32, 128), range(2), (0, TOKEN)):
            r = release(game(1, f=f), Shot(v), False, 3, group=18, flag1392=flag)
            ok = bool(f != 16 and not flag and v)
            self.assertEqual(r.v86, 0x513703 if ok else None)
            self.assertEqual(r.main, 2 if ok and f == 128 else None)
            self.assertIsNone(r.peer)

    def test_practice_word_can_change_without_7014(self):
        p = Mode('GamePractice', 0, False, False, saved=0)
        self.assertEqual(release(p, Shot(points=3), True, 1, word=65534)[2:4], (None, 1))
        self.assertEqual(release(p._replace(saved=128), Shot(points=3), True, 1, word=65534)[2:4], (3, 1))

    def test_invalid_group_or_mark(self):
        for g, m in ((17, 0), (11, 256)):
            with self.assertRaises(ValueError):
                release(game(1), Shot(), True, m, group=g)


class ExpiryTests(TestCase):
    def test_blocked_resets_mark_and_skips_queue(self):
        r = finish(blocked=True, former=True, aux=True)
        self.assertEqual((r.branch, r.mark, r.stores, r.queue, r.peer), ('2024', 0, (), None, None))
        self.assertFalse(r.tag or r.byte11 or r.v88 or r.other)

    def test_tag_does_not_require_either_local_gate(self):
        r = finish(local=False, owner=False)
        self.assertTrue(r.tag)
        self.assertEqual((r.byte11, r.arg, r.peer, r.body, r.stores, r.queue), (False, None, None, None, (), 2))

    def test_byte_without_word(self):
        r = finish(person=0, former=True, aux=True)
        self.assertTrue(r.byte11 and r.other)
        self.assertFalse(r.v88)
        self.assertEqual((r.arg, r.stores), (None, (605, 597)))

    def test_no_refetch_gate_on_v88(self):
        r = finish(prev=0, former=False, aux=True)
        self.assertEqual((r.v88, r.arg, r.main, r.other, r.stores), (True, 0, 4, False, (597, 609)))

    def test_605_has_no_shooter_gate(self):
        r = finish(local=False, former=True, aux=True)
        self.assertEqual((r.stores, r.other, r.arg), ((605,), False, None))
        self.assertEqual(finish(local=False, former=True, owner=False).stores, ())

    def test_both_gate_tests_pass_for_same_key(self):
        r = finish(prev=2, former=True, aux=True)
        self.assertEqual((r.other, r.arg, r.body, r.stores), (True, 2, (2, 2, 0), (605, 597, 609)))

    def test_independent_count_gates(self):
        for m in (game(2), game(1, present=False), game(1, master=False), game(1, q=2), game(1, flag6744=1)):
            r = finish(mode=m, former=True, aux=True)
            self.assertEqual((r.other, r.arg, r.stores, r.points, r.main), (True, 1, (), 2, 4))

    def test_enabled_is_later_than_v88_and_605(self):
        r = finish(enabled=False, former=True)
        self.assertEqual((r.v88, r.stores, r.peer, r.v110, r.queue), (True, (605,), None, None, 2))

    def test_the_length_is_not_the_argument(self):
        r = finish(prev=65536)
        self.assertEqual((r.arg, r.main), (65536, 4))
        with self.assertRaises(ValueError):
            finish(prev=-1)

    def test_shot_window_is_strict(self):
        self.assertTrue(finish(held=nextafter(3, 0)).v88)
        for r in (finish(held=3), finish(flag=False)):
            self.assertEqual((r.tag, r.points, r.stores), (False, 2, (597,)))

    def test_different_release_and_finish_mark(self):
        self.assertEqual(release(game(1), Shot(), True, 3).stores, (594, 600))
        self.assertEqual(finish(mark=1).stores, (599, 609))
        self.assertEqual(finish(mark=3, flag=False).stores, (601,))
        self.assertEqual(finish(mark=255).stores, (609,))

    def test_equal_is_not_a_positivity_test(self):
        self.assertTrue(finish(shot=Shot(0, reference=0)).tag)
        self.assertFalse(finish(shot=Shot(1)).tag)

    def test_miss_by_shooter_is_not_silence(self):
        r = finish(shot=Shot(0, points=3, saved=33), former=True, owner=False, enabled=False)
        self.assertEqual((r.v88, r.stores, r.points, r.body, r.v110), (False, (), 0, (0, 3, 5), 0x4E58BF))
        self.assertIsNone(finish(shot=Shot(0), local=False).points)

    def test_f4_call_can_fail_to_reach_main(self):
        r = finish(mode=game(1, f=4))
        self.assertEqual((r.v88, r.arg, r.main, r.points, r.v110, r.body), (True, 1, None, 2, 0x4E4FF7, None))
        self.assertEqual(finish(mode=game(1, f=4), enabled=False).branch, '相等略尾')

    def test_practice_10320_adds_one_not_points(self):
        for f in (0, 128):
            p = Mode('GamePractice', f, False, False)
            r = finish(mode=p, word=65535, shot=Shot(points=3, saved=25))
            self.assertEqual((r.word, r.main, r.body), (0, 4 if f else None, (3, 3, 3)))

    def test_branch_table_respects_short_circuit_order(self):
        a = paths.window(game(1, master=False), False, False, False, 1, True)
        self.assertEqual(a, {0x4E447D, 0x4E4549, 0x4E45A4})
        b = paths.window(game(1), True, True, False, 0, True)
        self.assertEqual(b, {0x4E44AE, 0x4E458D, 0x4E4612})


class AuxiliaryTests(TestCase):
    def test_operations_and_two_distinct_slots(self):
        ops, pc = extra.effects(Shot(), True, True, True, True, True, True, True)
        self.assertEqual((ops, pc), ((4, 0, '另加', 8), 0x4E5592))
        ops, _ = extra.effects(Shot(points=3), True, True, False, True, True, True, True)
        self.assertEqual(ops, (1, '另加'))

    def test_eight_uses_toss_not_window_or_shooter(self):
        ops, pc = extra.effects(Shot(), False, False, True, False, True, True, True)
        self.assertEqual((ops, pc), ((8,), 0x4E5592))
        self.assertEqual(extra.effects(Shot(), True, True, True, True, False, True, True), ((4,), None))

    def test_only_miss_by_local_with_object_clears(self):
        for local, aux in product(range(2), repeat=2):
            self.assertEqual(
                extra.effects(Shot(0), local, False, True, True, True, aux, True),
                ((2,), 0x4E5876) if local and aux else ((), None),
            )

    def test_hit_clear_without_object(self):
        self.assertEqual(extra.effects(Shot(), False, True, False, False, True, False, True), ((), 0x4E5592))

    def test_indexed_value_not_an_increment(self):
        self.assertEqual(extra.delta(5, 1, 0), single(5.0005))
        self.assertEqual(extra.delta(0, 25, 5), 0.5)
        self.assertEqual(extra.delta(-1, 1, 0), single(-1.0001))

    def test_apply_pending_only_when_increment_is_none(self):
        b = extra.Level()
        self.assertEqual(extra.level(b, 10, 0), (8, 8, 0, b))
        self.assertEqual(extra.level(b, 10), (12, 2, 1, extra.Level(12, 0, True)))

    def test_cap_before_integer_division_and_changed_is_sticky(self):
        x, r, q, b = extra.level(extra.Level(29), 10, 4)
        self.assertEqual((x, r, q, b), (33, 0, 3, extra.Level(30, 4, True)))
        self.assertTrue(extra.level(b, 10, 1)[3].changed)
        self.assertEqual(extra.level(extra.Level(11), 10, -1.25)[1:3], (9, 0))
        with self.assertRaises(ValueError):
            extra.level(b, 0)

    def test_18_state_two_skips_clock_on_both_arms(self):
        b = mid().advance(DT).queue(2).advance(DT)
        for v, pc in ((0, 0x4E5960), (TOKEN, 0x4E562F)):
            jumps = extra.jumps(1, Shot(v), True, False, b, 0, 18, True, True, False)
            self.assertIn(pc, jumps)
            self.assertFalse(jumps & {0x4E566F, 0x4E59A0})
            self.assertNotIn(0x4E4B38, jumps)

    def test_18_does_not_take_group_one_side_branch(self):
        x = extra.jumps(1, Shot(), True, False, mid().advance(DT), 0, 18, True, True, False)
        self.assertIn(0x4E4B56, x)
        self.assertIn(0x4E566F, x)
        self.assertNotIn(0x4E4BE0, x)


class SeriesTests(TestCase):
    def test_first_frame_and_first_input(self):
        a = sample(series.Case())
        self.assertEqual(a.frames[0].events, ('PassIn',))
        self.assertEqual(a.frames[0].before, mid())
        self.assertEqual(a.d.events, ('D',))
        self.assertEqual(a.d.before.held, DT)
        self.assertEqual((a.event + a.d.step, a.d.mark, a.d.timer.bonus), (7, 2, 2))

    def test_two_visits_one_release_one_due(self):
        a = sample(series.Case())
        self.assertEqual(a.frames[2].events, ('33尾', 'FakeEnd'))
        self.assertEqual(a.copies, (2, 2))
        self.assertEqual(a.duration, single(0.96))
        self.assertEqual([f.step for f in a.frames if f.out], [6])
        self.assertEqual([f.step for f in a.frames if f.result], [13])
        self.assertEqual(a.end.events, ('到期',))
        self.assertEqual(a.end.before.held, 0.75)
        self.assertEqual(a.end.after.held, 0)

    def test_only_13_changes_the_terminal_segment(self):
        a = sample(series.Case(down=False))
        self.assertEqual(a.copies, (2,))
        self.assertIsNone(a.duration)
        self.assertFalse(a.out or a.end.result or a.end.clock.active)
        self.assertIsNone(a.label)
        self.assertEqual(a.end.events, ('SFakeEnd', '1:6'))
        self.assertEqual(a.end.after.keys.state, 1)
        self.assertTrue(a.end.after.flag)

    def test_two_different_ends_one_expiry_step(self):
        m, f = [sample(series.Case(tag=t)) for t in 'MF']
        self.assertEqual((m.timing.end, f.timing.end), (11, 12))
        self.assertEqual((m.end.step, f.end.step), (13, 13))
        self.assertEqual(f.end.events, ('1:19', '到期'))

    def test_early_release_changes_only_remaining_state_one_updates(self):
        a = sample(series.Case(19))
        b = sample(series.Case(19, blend=False))
        self.assertEqual(a.d.before.held, b.d.before.held)
        self.assertEqual(a.d.before.held, 2.375)
        self.assertEqual((a.end.before.held, a.label, a.end.result.arg), (3, 14, None))
        self.assertEqual((b.end.before.held, b.label, b.end.result.arg), (2.875, 19, 1))

    def test_last_allowed_step_not_last_input_bonus(self):
        a = sample(series.Case(18))
        self.assertEqual((a.d.timer.bonus, a.d.mark, a.copies, a.label), (0, 0, (0, 0), 19))
        self.assertEqual(a.end.result.stores, (609,))

    def test_copies_after_threshold_crossing_do_not_reclassify(self):
        a = sample(series.Case(8))
        self.assertEqual((a.d.timer.elapsed, a.d.timer.bonus, a.d.mark), (1, 2, 2))
        self.assertEqual(a.copies, (0, 0))
        self.assertEqual(a.out.stores, (594, 596))
        self.assertEqual(a.end.result.stores, (597, 609))
        self.assertEqual(sample(series.Case(9)).out.stores, (594,))

    def test_short_bonus_is_not_long_bonus(self):
        a = sample(series.Case(3))
        self.assertEqual((a.d.timer.flag, a.d.timer.bonus, a.d.mark), (0, 2, 2))

    def test_opponent_position_changes_only_bucket_here(self):
        a, b = [sample(series.Case(x=x)) for x in (4.05, 3.75)]
        self.assertEqual(a.shot, b.shot)
        self.assertEqual((a.out.stores, b.out.stores), ((594, 596), (594, 600)))
        self.assertEqual((a.end.result.stores, b.end.result.stores), ((597, 609), (601, 609)))

    def test_failing_receive_test_is_not_a_veto(self):
        a = sample(series.Case(receive=16384))
        self.assertEqual(
            (a.d.mark, a.out.stores, a.end.result.arg, a.end.result.stores), (0, (594,), 1, (609,))
        )

    def test_missed_shot_differs_from_failing_receive_test(self):
        a = sample(series.Case(raw=30000))
        self.assertEqual((a.end.step, a.shot.value, a.label), (14, 0, 17))
        self.assertEqual(a.out.stores, (594, 596))
        self.assertEqual((a.end.result.body, a.end.result.stores), ((0, 2, 0), ()))

    def test_count_off_retains_v88(self):
        a = sample(series.Case(k=2))
        self.assertEqual((a.out.stores, a.end.result.stores, a.end.result.arg), ((), (), 1))
        self.assertEqual((a.out.main, a.end.result.body), (2, (2, 2, 0)))

    def test_half_step_one_extra_hold_is_decisive(self):
        m, f = (sample(series.Case(38, tag=t, dt=DT / 2)) for t in 'MF')
        self.assertEqual((m.end.before.held, m.label), (2.9375, 19))
        self.assertEqual((f.end.before.held, f.label), (3, 14))

    def test_last_deadline_by_steps(self):
        self.assertEqual(series.deadline(Steps(1, 1, None, 5, 11), DT), (3, 9, 19))
        self.assertEqual(series.deadline(Steps(1, 2, None, 10, 24), DT / 2), (5, 17, 38))
        self.assertEqual(series.deadline(Steps(2, 12, None, 56, 136), 0.01), (31, 101, 245))
        with self.assertRaises(ValueError):
            series.deadline(Steps(1, 1, 3, None, 3), DT)

    def test_assumptions_are_checked_not_silently_repaired(self):
        s = Steps(1, 1, None, 5, 11)
        for x, b, t in (
            (series.Case(0), mid(), 1),
            (series.Case(), mid().advance(DT), 1),
            (series.Case(down=False), mid(), 1),
            (series.Case(), mid(), 0),
        ):
            with self.assertRaises(ValueError):
                tuple(series.simulate(x, b, s, 2, 2, TOKEN, t))


class MachineTests(TestCase):
    def peer(self, r, me=1, k=1):
        return sides.remote(mid(), game(k), me, Shot(), r, Timing(4, 10), 0.96)

    def test_receive_counts_lookup_different_key(self):
        self.assertEqual(sides.catch_writes(game(1), 1, 2, 1), (604,))
        self.assertEqual(sides.catch_writes(game(1), 1, 2, 3), ())
        self.assertEqual(sides.catch_writes(game(1), 2, 2, 3), (607, 608))
        self.assertFalse(sides.by_key(0, 0))

    def test_remote_launch_neither_v86_nor_6703(self):
        x = self.peer(3)
        self.assertEqual((x.start, x.shoot, x.step, x.ball.held), (3, 6, 13, 0.75))
        self.assertTrue(x.out.launch)
        self.assertEqual((x.out.peer, x.out.v86, x.result.peer), (None, None, None))
        self.assertEqual(x.result.stores, (605,))

    def test_same_remote_application_different_local_gate(self):
        p, t = self.peer(3, 1), self.peer(3, 7)
        self.assertEqual(p.ball, t.ball)
        self.assertTrue(t.result.tag)
        self.assertEqual((p.result.stores, t.result.stores), ((605,), ()))
        self.assertEqual(self.peer(3, k=2).result.stores, ())

    def test_r_is_not_set_from_w(self):
        a, b = sample(series.Case(18)), sample(series.Case(19))
        early, late = self.peer(20), self.peer(21)
        self.assertEqual((a.end.result.arg, late.result.stores), (1, ()))
        self.assertEqual((b.end.result.arg, early.result.stores), (None, (605,)))
        self.assertEqual((early.ball.held, late.ball.held), (2.875, 3))

    def test_remote_start_must_be_positive_and_nonlocal(self):
        for me, r in ((2, 1), (7, 0)):
            with self.assertRaises(ValueError):
                self.peer(r, me)

    def test_sender_can_miss_604_but_keep_605(self):
        v = self.peer(3)
        self.assertEqual(sides.account(1, 1, 2, v), ((603,), (604,), (), (605,)))
        self.assertEqual(sides.account(1, 1, 0, v), ((603,), (), (), (605,)))
        self.assertEqual(sides.account(2, 1, 2, self.peer(3, k=2)), ((), (), (), ()))

    def test_total_order_differs_from_event_order(self):
        groups = ((), (607, 608), (594, 596), (597, 609))
        changes, s, code, diff = sides.project(groups)
        self.assertEqual([v[2] for v in changes], [607, 608, 594, 596, 597, 609])
        self.assertEqual((code, diff), (0, False))
        self.assertEqual(nonzero(s.data)[:2], ((6, 0, 0, 1), (6, 0, 2, 1)))
        self.assertEqual(pages(len(nonzero(s.data)))[0].length, 28)

    def test_counter_wrap_not_saturation(self):
        groups = ((603,), (604,), (), (605,))
        changes, s, code, diff = sides.project(groups, seeded({603: 255, 604: 255, 605: 255}, {}))
        self.assertEqual((nonzero(s.data), code, diff), ((), 0, False))
        self.assertEqual(changes[-1], ('到', 1, 605, 255, 0))

    def test_intervening_write_kept_distinct(self):
        changes, s, _, _ = sides.project(((603,), (), (603,), ()), seeded({603: 255}, {}))
        self.assertEqual([x[-2:] for x in changes], [(255, 0), (0, 1)])
        self.assertEqual(s.data[603], 1)
        with self.assertRaises(ValueError):
            sides.project(((), (), ()))

    def test_host_can_score_after_window_closed(self):
        a = sample(series.Case(19))
        h, r = sides.score(a, Host())
        self.assertEqual((h.pending, a.end.result.arg, r.after.totals), (1, None, (10, 7)))

    def test_host_does_not_use_7030_as_its_key(self):
        a = sample(series.Case())
        _, r = sides.score(a, Host(key=1))
        self.assertEqual((a.end.result.arg, r.gate, r.after.totals), (1, 'H104', (8, 7)))
        self.assertFalse(sides.score(a, Host(state=2))[1].read)

    def test_missing_first_call_not_always_fatal(self):
        a = sample(series.Case())
        h, r = sides.score(a, Host(), arrived=False)
        self.assertEqual((h.pending, r.ok, r.set204), (0, True, False))
        self.assertEqual(sides.score(a, Host(game=0), arrived=False)[1].gate, '時間')
        with self.assertRaises(ValueError):
            sides.score(sample(series.Case(down=False)), Host())


class BoardTests(TestCase):
    def trace(self, lob=True, previous=False, dt=DT, seed=None):
        c = clip(42, (1, 'BallIn'), (22, 'ShootOut')) if lob else clip(23, (1, 'BallIn'), (1, 'ShootOut'))
        _, ticks = sweep(c, previous, dt)
        return tuple(board.trace(seed or board.Seed(up=lob), ticks, dt, 0.79 if lob else 0.73))

    def test_old_solution_and_lob_are_distinct_sources(self):
        for up, air, gate in product(range(2), repeat=3):
            s = board.Seed(up, air, gate)
            x = s.initial(DT)
            self.assertEqual((x.keys.key, x.keys.prev, x.held, x.flag), (1, 7, 0, bool(up or air and gate)))
            self.assertEqual(s.no, 28 if up else 9)

    def test_lob_cleared_after_first_push(self):
        x = self.trace()[0]
        self.assertTrue(x.before.lob and x.mid.lob)
        self.assertFalse(x.after.lob)
        self.assertTrue(x.after.flag)
        self.assertEqual(x.f.award, 0x5127ED)
        self.assertIn('BallIn', x.f.atoms)

    def test_early_award_retains_original_passer(self):
        q = self.trace()
        self.assertEqual([x.f.step for x in q if x.f.award], [1])
        self.assertEqual(q[-1].mid.keys[:2], (2, 1))

    def test_second_award_moves_current_to_previous(self):
        q = self.trace(previous=True)
        self.assertEqual([x.f.award for x in q if x.f.award], [0x5127ED, 0x530078])
        self.assertEqual(q[1].before.keys[:2], (2, 1))
        self.assertEqual(q[1].after.keys[:2], (2, 2))
        self.assertTrue(q[-1].mid.flag)
        self.assertFalse(q[-1].after.flag)

    def test_step_alone_can_change_key_result(self):
        ticks = tuple(SimpleNamespace(notices=n) for n in ((), ('BallIn',), ('ShootOut',), ('AnimEnd',)))
        q = tuple(board.trace(board.Seed(up=True), ticks, 0.05, 0.2))
        self.assertEqual([x.f.step for x in q if x.f.award], [1, 2])
        self.assertEqual(q[-1].mid.keys.prev, 2)

    def test_same_local_actor_reaches_both_increments(self):
        b = self.trace(previous=True)[-1].mid
        r = series.finish(game(1), Shot(), True, sides.by_key(2, b.keys.prev), b, 0)
        self.assertEqual((r.arg, r.stores), (2, (605, 609)))

    def test_new_store_of_three_can_be_overwritten(self):
        q = self.trace(lob=False)
        self.assertEqual((q[0].mid.keys.state, q[0].after.keys.state), (3, 1))
        self.assertEqual(q[-1].mid.held, 0.625)
        self.assertTrue(q[-1].f.expired)
        self.assertFalse(q[-1].mid.flag)

    def test_prior_air_preserves_window_through_new_shot(self):
        q = self.trace(lob=False, seed=board.Seed(air=True, gate=True))
        b = q[-1].mid
        self.assertTrue(b.flag)
        self.assertEqual(series.finish(game(1), Shot(), True, False, b, 0).arg, 1)
        self.assertEqual(q[-1].after.held, 0)
