"""Synthetic input only: table blocks, predicates, clocks, colors and a short made shot. No game files."""

from itertools import product
from types import SimpleNamespace
from unittest import TestCase

import gauge_atlas as atlas
import gauge_clock as clock
import gauge_cues as cues
import gauge_events as events
import gauge_hud as hud
import gauge_meter as meter
import gauge_order as order
import gauge_rate as rate
import gauge_series as series
import gauge_sound as sound
import gauge_source as source
import gauge_tags as tags
from assist_series import Case
from client import single as f
from gauge_meter import Factors, Meter, sample
from gauge_points import Points, result, save, their_index
from gauge_relay import Roster, View
from gauge_space import Press, ask
from gauge_start import setters
from jumper_draw import compare
from jumper_score import Host, award, request
from passing_ranges import neighbor
from step_dispatch import gates
from test_assist import sample as make_story

# Small invented book with the five opposing amounts at 33..37 and a 4 at index zero.
BOOK = (4, 8, 22, 22, 14) + (0,) * 28 + (8, 14, 18, 22, 22)
HOME = Factors(260, -1)
AWAY = Factors(260, 1)


def assignments():
    lines = []
    stores = []
    for i in range(45):
        n = 5 * i
        amount = 99 - i
        start = ('mov', f'eax, {i:#x}' if i >= 10 else f'eax, {i}') if i else ('xor', 'eax, eax')
        stores.extend(
            (
                (n, *start),
                (n + 1, 'shl', 'eax, 2'),
                (n + 2, 'mov', 'ecx, dword ptr [ebp - 4]'),
                (n + 3, 'mov', 'edx, dword ptr [ecx + 8]'),
                (n + 4, 'mov', f'dword ptr [eax + edx], {amount:#x}'),
            )
        )
        lhs = f'(*(this + 2))[{i}]' if i else '**(this + 2)'
        lines.append((i + 1000, f'   {lhs} = {amount};'))
    return stores, lines


class Opening(TestCase):
    def test_two_logic_paths_share_setup(self):
        for layer in ('Game', 'GamePlayGround'):
            self.assertEqual(setters(layer, 1, 0, 0), ((0xA0C952, 1),))

    def test_practice_has_its_own_zero(self):
        self.assertEqual(setters('GamePractice', 1, 0, 0), ((0x98648B, 0),))

    def test_not_every_k_takes_the_same_tail(self):
        self.assertEqual(
            [setters('Game', k, 0, 0)[-1] for k in (2, 0, 1)], [(0xA0CA6C, 0), (0xA0CA7C, 0), (0xA0C952, 1)]
        )

    def test_exact_sixteen_turns_it_off_after_enabling(self):
        self.assertEqual(setters('Game', 1, 16, 0), ((0xA0C952, 1), (0xA0C969, 0)))
        self.assertEqual(setters('Game', 1, 17, 0)[-1][1], 1)

    def test_setup_flag_precedes_room_test(self):
        self.assertEqual(setters('Game', 1, 16, 1), ((0xA0CA7C, 0),))

    def test_other_layer_is_not_a_fallback(self):
        with self.assertRaises(ValueError):
            setters('Lobby', 1, 0, 0)

    def test_xor_zero_hex_immediates_and_source_locations(self):
        values = source.decode(*assignments())
        self.assertEqual(values[0], (99, 0, 4, 1000))
        self.assertEqual(values[-1], (55, 220, 224, 1044))

    def test_incomplete_assignment_refused(self):
        ins, lines = assignments()
        with self.assertRaisesRegex(ValueError, '45 assignments'):
            source.decode(ins[1:], lines)

    def test_reordered_index_refused(self):
        ins, lines = assignments()
        ins[50] = (50, 'mov', 'eax, 0xb')
        with self.assertRaisesRegex(ValueError, 'table index'):
            source.decode(ins, lines)

    def test_change_of_base_refused(self):
        ins, lines = assignments()
        ins[3] = (3, 'mov', 'edx, dword ptr [ecx + 4]')
        with self.assertRaisesRegex(ValueError, 'A8'):
            source.decode(ins, lines)

    def test_disagreeing_c_value_refused(self):
        ins, lines = assignments()
        lines[0] = (1000, '**(this + 2) = 98;')
        with self.assertRaisesRegex(ValueError, '1000'):
            source.decode(ins, lines)


class Arithmetic(TestCase):
    def test_sampling_depends_on_own_team_not_team_order(self):
        self.assertEqual([sample(40, (8, 7), k) for k in (0, 1, None)], [HOME, AWAY, Factors(260, 0)])

    def test_every_new_time_term_uses_300(self):
        self.assertEqual([sample(t, (0, 0), 0).time for t in (0, 120, 180, 300, 301)], [300, 180, 120, 0, -1])

    def test_difference_keeps_its_sign(self):
        self.assertEqual(sample(180, (5, 9), 1), Factors(120, -4))
        self.assertEqual(sample(180, (5, 9), 0), Factors(120, 4))

    def test_initial_is_not_a_sample_at_300(self):
        self.assertEqual(sample(300, (0, 0), 0, phase=5), Factors(1, 0))
        self.assertNotEqual(sample(300, (0, 0), 0), Factors(1, 0))

    def test_do_not_resample_in_phase_five(self):
        self.assertIs(sample(39, (11, 7), 1, phase=5, prior=AWAY), AWAY)
        self.assertIs(sample(39, (11, 7), 1, enabled=False, prior=AWAY), AWAY)

    def test_change_rounded_once_at_the_local(self):
        self.assertEqual(HOME.change(4), 7.422800064086914)
        self.assertEqual(HOME.change(22), 41.2754020690918)
        self.assertEqual(AWAY.change(14), 26.429800033569336)

    def test_difference_is_paid_per_call(self):
        twice = Meter().credit((14,), HOME, 0).credit((14,), HOME, 0)
        self.assertEqual(twice.total, f(52.4596))
        self.assertAlmostEqual(HOME.change(28) - twice.total, 0.1, places=4)

    def test_predecessor_float_before_each_bucket(self):
        for q in (1, 2, 3):
            self.assertEqual(meter.split(neighbor(q * 100, -1)), (q - 1, 99))
            self.assertEqual(meter.split(q * 100), (q, 0))
            self.assertEqual(meter.split(neighbor(q * 100, 1)), (q, 0))

    def test_negative_idiv_is_not_python_floor(self):
        self.assertEqual(meter.split(-1.125), (0, -1))
        self.assertEqual(meter.split(-112.875), (-1, -12))

    def test_fraction_is_not_discarded_on_split(self):
        m = Meter(94).credit(BOOK, HOME, 0)
        self.assertEqual((m.total, m.stock, m.rem, m.dirty), (f(101.4228), 1, 1, True))

    def test_rounded_sum_decides_crossing(self):
        x = f(100 - HOME.change(4))
        self.assertEqual([Meter(neighbor(x, i)).credit(BOOK, HOME, 0).stock for i in (-1, 0, 1)], [0, 1, 1])

    def test_upper_cap_applies_but_no_lower_cap_on_gain(self):
        self.assertEqual(Meter(295).credit(BOOK, HOME, 0), Meter(300, dirty=True))
        self.assertEqual(Meter(300).credit(BOOK, HOME, 0), Meter(300))
        self.assertEqual(Meter().store(-0.5), Meter(-0.5))

    def test_zero_and_none_are_distinct(self):
        m = Meter(80, pending=13).credit(BOOK, HOME, 0)
        self.assertEqual((m.pending, m.stock), (13, 0))
        later = m.credit((), HOME, None)
        self.assertEqual(later, Meter(f(100.4228), dirty=True))
        self.assertEqual(later.credit(BOOK, AWAY, None), later)

    def test_no_negative_python_index(self):
        for i in (-1, len(BOOK)):
            with self.assertRaises(ValueError):
                Meter().credit(BOOK, HOME, i)

    def test_positive_application_never_costs_the_tier_count(self):
        for tier in (1, 2, 3):
            self.assertEqual(Meter(299.125).apply(tier), Meter(199.125, tier, True))

    def test_subtraction_floors_at_zero_even_below_one_unit(self):
        self.assertEqual(Meter(33.5, 1).apply(2), Meter(0, 2))
        self.assertEqual(Meter(100, 2).apply(3), Meter(0, 3, True))

    def test_clear_does_not_refund_or_drop_the_latch(self):
        self.assertEqual(Meter(45.5, 3, True, 12).apply(0), Meter(45.5, 0, True, 12))

    def test_cross_then_return_reports_last_even_if_it_is_zero(self):
        m = Meter(94).credit(BOOK, HOME, 0).apply(1)
        after, value = m.flush()
        self.assertEqual((m.stock, value, after.dirty), (0, 0, False))
        self.assertIsNone(after.flush()[1])

    def test_unrelated_update_preserves_dirty(self):
        m = Meter(194).apply(1).store(92)
        self.assertTrue(m.dirty)
        self.assertEqual(m.flush(enabled=False), (m, None))
        self.assertEqual(m.flush(k=2), (m, None))
        self.assertEqual(m.flush()[1], 0)

    def test_crossings_count_increments_not_absolute_points(self):
        self.assertEqual(meter.crossings(HOME.change(4)), (14, 27, 41))
        self.assertEqual(meter.crossings(150), (1, 2, 2))
        with self.assertRaises(ValueError):
            meter.crossings(0)


class Ownership(TestCase):
    def test_sender_and_receiver_see_different_indices(self):
        values = (-7, 0, 1, 5, 6)
        self.assertEqual([events.passing(n, 1, 0) for n in values], [6, 5, None, None, 10])
        self.assertEqual([events.passing(n, 0, 1) for n in values], [27, 26, None, None, None])

    def test_pass_priority_and_bystander(self):
        self.assertEqual(events.passing(0, 1, 1), 5)
        self.assertIsNone(events.passing(0, 0, 0))

    def test_independent_second_test_in_contact(self):
        self.assertEqual(events.contact(1, 0, 25, 2, 53, 1, 4, 9), ((14, 18), False))
        self.assertEqual(events.contact(1, 0, 25, 2, 53, 1, 4, 34), ((15, 19), False))
        self.assertEqual(events.contact(1, 0, 25, 2, 53, 1, 2, 9), ((18,), False))

    def test_state_three_suppresses_only_the_second(self):
        self.assertEqual(events.contact(1, 0, 25, 2, 53, 3, 4, 9), ((14,), False))
        self.assertEqual(events.contact(0, 1, 25, 2, 53, 3, 4, 9), ((), False))

    def test_other_role_of_contact(self):
        for n, i in ((7, 31), (9, 30), (34, 32), (39, 32), (3, 32)):
            self.assertEqual(events.contact(0, 1, 25, 2, 53, 1, 4, n), ((i,), False))
        self.assertEqual(events.contact(0, 1, 1, 2, 29, 1, 4, 10), ((21,), False))
        self.assertEqual(events.contact(0, 1, 1, 2, 29, 1, 4, 1), ((22,), False))

    def test_group_30_uses_37_not_34(self):
        self.assertEqual(events.contact(0, 1, 1, 2, 30, 1, 4, 37)[0], (43,))
        self.assertEqual(events.contact(1, 0, 1, 2, 30, 1, 4, 37)[0], (44,))
        self.assertFalse(events.contact(1, 0, 1, 2, 30, 1, 4, 34)[0])

    def test_clear_can_coexist_with_a_contact_credit(self):
        for n in (117, 118):
            self.assertEqual(events.contact(1, 0, 11, n, 53, 1, 4, 9), ((18,), True))
        self.assertFalse(events.contact(1, 0, 11, 116, 53, 1, 4, 9)[1])

    def test_block_target_precedes_blocker(self):
        self.assertEqual(events.block(7, 1, 1, 1, 2), (3, True))
        self.assertEqual(events.block(7, 1, 0, 1, 2), (28, False))
        self.assertEqual(events.block(7, 0, 0, 1, 2), (None, False))

    def test_only_two_target_tiers_clear(self):
        self.assertEqual([events.block(1, 0, 1, 0, i)[1] for i in range(4)], [False, True, True, False])

    def test_nonpositive_branch_needs_both_mark_and_own(self):
        for own, marked in product(range(2), repeat=2):
            self.assertEqual(events.block(0, own, 1, marked, 1), (29 if own and marked else None, False))

    def test_pickup_credit_order_not_sorted(self):
        self.assertEqual(events.pickup(4, 1, 1, 1, 1, 1, 1), (9, 40, 39))
        self.assertEqual(events.pickup(10, 1, 1, 0, 1, 1, 1), (9, 40, 38))
        self.assertEqual(events.pickup(4, 0, 1, 1, 1, 1, 1), (9,))

    def test_rebound_or_loose_is_not_sufficient(self):
        self.assertEqual(events.pickup(5, 1, 0, 1, 0, 1, 0), (39,))
        self.assertEqual(events.pickup(6, 1, 0, 0, 1, 0, 1), (39,))
        self.assertEqual(events.pickup(1, 1, 0, 0, 0, 1, 1), (38,))

    def test_board_two_is_excluded(self):
        self.assertEqual([events.board(1, 0, 1, 0, 0, 1, neighbor(2, j)) for j in (-1, 0, 1)], [41, None, None])

    def test_board_priority(self):
        self.assertIsNone(events.board(18, 1, 1, 1, 1, 1, 1))
        self.assertIsNone(events.board(1, 1, 1, 0, 1, 1, 1))
        self.assertEqual(events.board(1, 1, 0, 1, 1, 0, 3), 9)

    @staticmethod
    def code():
        return [
            (1, 'cmp', 'eax, 5'),
            (2, 'jle', '8'),
            (4, 'push', '0xa'),
            (5, 'call', '0x549ca0'),
            (6, 'mov', 'ecx, eax'),
            (7, 'call', '0x438e30'),
            (8, 'ret', ''),
        ]

    def test_slice_reads_literal_and_taken_path(self):
        check = events.slice_for(SimpleNamespace(asm=lambda _: self.code()), 1, 1, 8, {'n': (2,)})
        self.assertEqual(check((), n=5), '')
        self.assertEqual(check((10,), n=6), '7')
        with self.assertRaises(ValueError):
            check((11,), n=6)

    def test_slice_requires_every_conditional_to_be_accounted_for(self):
        with self.assertRaisesRegex(ValueError, 'guards'):
            events.slice_for(SimpleNamespace(asm=lambda _: self.code()), 1, 1, 8, {})

    def test_slice_refuses_backward_edges(self):
        code = self.code()
        code[1] = (2, 'jle', '1')
        check = events.slice_for(SimpleNamespace(asm=lambda _: code), 1, 1, 8, {'n': (2,)})
        with self.assertRaisesRegex(ValueError, 'forward'):
            check((), n=1)


class Space(TestCase):
    def test_press_needs_down_dispatch(self):
        def try_key(stage=1, replay=False, ui=0, blocked=0, pending=0):
            return gates(stage, 43, replay, True, ui, blocked, pending)

        for phase in (1, 4, 5, 7, 11, 12, 15):
            self.assertEqual(try_key(phase)[2], 0x4CCB80)
        self.assertEqual(try_key(replay=True), (0, 0, None, 0, None))
        self.assertIsNone(try_key(pending=43)[2])
        self.assertEqual(try_key(5, pending=43)[2], 0x4CCB80)
        self.assertEqual(try_key(ui=1), (0, 0, None, 1, 0x4841A0))
        self.assertEqual(try_key(blocked=1), (1, 0, None, 0, None))

    def test_first_failed_test(self):
        stuck = Press(2, False, False, 3, 11, 0, 3)
        reasons = []
        for field, value in Press()._asdict().items():
            reasons.append(stuck.refusal[1])
            stuck = stuck._replace(**{field: value})
        self.assertEqual(reasons, ['版型', '非本人', '未開', '球3', '組11', '無格', '三級'])
        self.assertEqual(stuck.request, 1)

    def test_k_and_own_precede_consumption(self):
        for pressed in (Press(k=2), Press(own=False)):
            self.assertIsNone(pressed.request)
            self.assertEqual(pressed.consumption(1), (False, False, False))

    def test_consumed_even_when_refused(self):
        for key in (
            Press(enabled=False),
            Press(ball=3),
            Press(group=11),
            Press(group=12),
            Press(stock=0),
            Press(tier=3),
        ):
            self.assertIsNone(key.request)
            self.assertEqual(key.consumption(1), (True, True, False))
            self.assertEqual(key.consumption(0), (True, False, True))

    def test_requested_number_depends_on_tier_not_stock(self):
        self.assertEqual([ask(Meter(x)) for x in (99.75, 100, 201, 300)], [None, 1, 1, 1])
        self.assertEqual([ask(Meter(100, t)) for t in range(4)], [1, 2, 3, None])

    def test_double_request_before_either_application(self):
        start = View(Meter(250))
        a, b = ask(start.meter), ask(start.meter)
        self.assertEqual((a, b, start.meter.total), (1, 1, 250))
        x = start.apply(1045, 2, a, local=True)
        last = x.apply(1045, 2, b, local=True)
        self.assertEqual(last.meter, Meter(50, 1, True))
        self.assertEqual(x.roster, last.roster)
        self.assertEqual(ask(x.meter), 2)

    def test_press_does_not_clear_elapsed(self):
        v = View(Meter(230, 1), 12.5)
        self.assertEqual(ask(v.meter), 2)
        self.assertEqual(v.elapsed, 12.5)
        self.assertEqual(v.apply(1045, 2, 2, local=True).elapsed, 0)


class Copies(TestCase):
    def setUp(self):
        self.view = View(Meter(194, 1), 12.5, Roster(((2, 1), (7, 1)), ((2, 2), (7, 3))))

    def test_positive_local(self):
        x = self.view.apply(1045, 2, 2, local=True)
        self.assertEqual((x.meter, x.elapsed), (Meter(94, 2, True), 0))
        self.assertEqual(x.roster, Roster(((7, 1), (2, 2)), self.view.roster.stocked))

    def test_local_zero_also_resets_clock(self):
        x = self.view.apply(1045, 2, 0, local=True)
        self.assertEqual((x.meter, x.elapsed, x.roster.acting), (Meter(194), 0, ((7, 1),)))
        self.assertEqual(x.roster.stocked, self.view.roster.stocked)

    def test_nonlocal_only_changes_acting(self):
        x = self.view.apply(1045, 7, 2, local=False)
        self.assertEqual(x[:2], self.view[:2])
        self.assertEqual(x.roster.lookup(7), 2)
        self.assertEqual(x.roster.lookup(3), 0)

    def test_newest_append_after_removing_all_old_matches(self):
        r = Roster(((2, 3), (2, 2), (5, 1), (2, 1)))
        self.assertEqual(r.lookup(2), 3)
        self.assertEqual(r.set_acting(2, 1).acting, ((5, 1), (2, 1)))
        self.assertEqual(r.set_acting(2, 0).acting, ((5, 1),))

    def test_stock_zero_keeps_entries_and_order(self):
        r = Roster(stocked=((1, 3), (2, 2), (1, 1)))
        self.assertEqual(r.set_stock(1, 0).stocked, ((1, 0), (2, 2), (1, 0)))
        self.assertEqual(r.set_stock(7, 0).stocked, (*r.stocked, (7, 0)))

    def test_absent_key_differs_between_1045_and_1046(self):
        self.assertEqual(self.view.apply(1046, 3, 1, local=False, found=False), self.view)
        x = self.view.apply(1045, 3, 1, local=False, found=False)
        self.assertEqual(x.roster.lookup(3), 1)
        self.assertEqual(x.meter, self.view.meter)

    def test_1046_on_local_cannot_spend(self):
        x = self.view.apply(1046, 2, 0, local=True)
        self.assertEqual(x, self.view._replace(roster=Roster(self.view.roster.acting, ((2, 0), (7, 3)))))

    def test_hearing_my_grade_and_reading_old_text(self):
        x = self.view.apply(1045, 2, 3, local=True)
        people = {2: ('甲', 0), 7: ('乙', 1)}
        self.assertEqual(x.roster.lookup(2), 3)
        self.assertEqual(x.roster.refresh(people, 0)[1], ('甲 X 2',))
        self.assertEqual(x.roster.refresh(people, 1)[1], ('乙 X 3',))

    def test_cleaning_touches_only_36(self):
        r, text = self.view.roster.set_stock(2, 0).refresh({2: ('甲', 0)}, 0)
        self.assertEqual((r.stocked, text), (((2, 0),), ()))
        self.assertEqual(r.lookup(7), 1)

    def test_refuse_combined_local_and_missing_actor(self):
        with self.assertRaises(ValueError):
            self.view.apply(1045, 2, 1, local=True, found=False)
        with self.assertRaises(ValueError):
            self.view.apply(1039, 2, 0, local=True)


class ClockTests(TestCase):
    def test_all_three_predicates_are_required(self):
        for on, phase, tier in product((False, True), (1, 5), range(4)):
            t = clock.tick(59.875, tier, 0.25, phase=phase, enabled=on)
            self.assertEqual(t, (60.125, True, 0) if on and phase == 1 and tier == 3 else (None, False, 59.875))

    def test_stored_sixty_is_not_late(self):
        self.assertEqual(clock.tick(59.875, 3, 0.125), (60, False, 60))
        self.assertEqual(clock.tick(60, 3, 0.125), (60.125, True, 0))

    def test_round_before_greater_than(self):
        self.assertEqual(clock.tick(60, 3, 1e-7), (60, False, 60))
        self.assertTrue(clock.tick(neighbor(60, 1), 3, 0).ask)

    def test_first_crossing_depends_on_float_history(self):
        self.assertEqual(clock.expiry(0.125), (481, 60, (60.125, True, 0)))
        i, t, z = clock.expiry(0.025)
        self.assertEqual((i, t, z.probe), (2400, 59.97636032104492, 60.00136184692383))
        self.assertAlmostEqual(2400 * 0.025, 60)
        self.assertEqual(clock.expiry(0.1)[0], 601)

    def test_nonpositive_step_is_not_a_search(self):
        with self.assertRaises(ValueError):
            clock.expiry(0)

    def test_score_increases_elapsed_by_tenth_of_gap(self):
        self.assertEqual(clock.goal(0, 3, True), (6, False))
        self.assertEqual(clock.goal(50, 3, True), (51, False))
        self.assertEqual(clock.goal(60, 3, True), (60, False))
        self.assertEqual(clock.goal(51, 3, True), (f(51.9), False))

    def test_goal_requests_clear_but_preserves_seconds_for_one_two(self):
        for d in (1, 2):
            self.assertEqual(clock.goal(34, d, True), (34, True))
        self.assertEqual(clock.goal(34, 0, True), (34, False))

    def test_no_time_change_for_other_or_off(self):
        for d in (1, 2, 3):
            self.assertEqual(clock.goal(50, d, False), (50, False))
            self.assertEqual(clock.goal(50, d, True, enabled=False), (50, False))

    def test_piece_visibility_uses_zero_origin(self):
        self.assertEqual(clock.timer(59.875, 3), (5, (6,)))
        self.assertEqual(clock.timer(60, 3), (6, ()))
        self.assertEqual(clock.timer(0, 0), (-1, ()))
        self.assertEqual(clock.timer(0, 3), (0, (1, 2, 3, 4, 5, 6)))

    def test_each_piece_boundary(self):
        for n in range(1, 7):
            self.assertEqual(clock.timer(neighbor(n * 10, -1), 3)[0], n - 1)
            self.assertEqual(clock.timer(n * 10, 3)[0], n)

    def test_nonlocal_clear_events_are_not_mine(self):
        for kind in ('6603', '到期相等', '到期不等', '碰撞117', '被封'):
            self.assertIsNone(clock.clear(kind, 25, 2, False)[1])
        with self.assertRaises(ValueError):
            clock.clear('超時', 60, 3, False)

    def test_two_kinds_of_expiry_and_three_sites(self):
        for i in (1, 2):
            self.assertIsNone(clock.clear('到期相等', 0, i, True)[1])
            self.assertEqual(clock.clear('到期不等', 0, i, True)[1], 0x4E5868)
            self.assertEqual(clock.clear('被封', 0, i, True)[1], 0x50D058)
            self.assertEqual(clock.clear('6603', 0, i, True)[1], 0xA35A22)

    def test_collision_is_not_timeout(self):
        self.assertEqual(clock.clear('碰撞117', 60, 0, True), ('5813C0', 0x4DCF4D, 60))
        self.assertEqual(clock.clear('超時', 60, 3, True), ('5807D0', 0xA16A19, 0))

    def test_elapsed_resets_before_confirmation(self):
        z = clock.tick(60, 3, 0.125)
        v = View(Meter(7, 3), z.after)
        self.assertEqual(clock.timer(v.elapsed, v.meter.tier)[0], 0)
        x = v.apply(1045, 2, 0, local=True)
        self.assertEqual(clock.timer(x.elapsed, x.meter.tier)[0], -1)


class ShotRate(TestCase):
    def test_on_one_arm_gate_changes_draw(self):
        _, a = rate.shot(5, 0, False, 0)
        _, b = rate.shot(5, 1, False, 0)
        self.assertEqual((a.added, b.added), (62.882354736328125, 81.74705505371094))
        self.assertFalse(compare(a.added, False, 21000))
        self.assertTrue(compare(b.added, False, 21000))

    def test_bracket_all_four_even_thresholds(self):
        for h, first in ((62.882355, 20605), (75.45883, 24726), (81.747055, 26787), (88, 28835)):
            self.assertEqual(rate.even_cut(h), first)
            self.assertTrue(compare(h, False, first - 1))
            self.assertFalse(compare(h, False, first))

    def test_equality_is_a_miss_except_for_the_special_hundred(self):
        self.assertEqual(rate.even_cut(64.0888671875), 21000)
        self.assertEqual(rate.even_cut(neighbor(64.0888671875, 1)), 21001)
        self.assertTrue(compare(100, False, 32767))
        with self.assertRaises(ValueError):
            rate.even_cut(100)

    def test_a_nonzero_tier_not_its_size(self):
        for p in (5, 6):
            self.assertEqual({rate.tail(50, p, i).multiplier for i in range(1, 4)}, {f(1.3)})

    def test_other_positions_have_no_second_multiplier(self):
        for i in range(5):
            self.assertEqual(rate.tail(50, i, 1).product, 50)

    def test_near_discards_power_and_extra_not_position(self):
        a, z = rate.shot(5, 2, True, 2, extra=4)
        self.assertEqual(z.added, 75.45883178710938)
        self.assertEqual((a.modified, z.multiplier, z.plus), (z.added, 1, 0))

    def test_strict_eight_loads_both_or_neither(self):
        for d in (8, neighbor(8, 1), 8 - 1e-9):
            self.assertEqual(rate.tail(50, 6, 1, dist=d, extra=7).added, 50)
        self.assertEqual(rate.tail(50, 6, 1, dist=neighbor(8, -1), extra=7).added, 72)

    def test_support_can_supply_first_of_two_multipliers(self):
        a, b = rate.shot(5, 1, False, 2)
        self.assertEqual((a.modified, b.product, b.added), (81.74705505371094, 106.27116394042969, 88))
        self.assertEqual(rate.shot(5, 1, False, 0)[1].product, a.modified)

    def test_do_not_cap_before_multiplication(self):
        r = rate.tail(62.882355, 5, 1, flag=True, extra=3)
        self.assertEqual((r.pre, r.product, r.capped, r.added), (67.88235473632812, 88.24705505371094, 88, 91))

    def test_flag_and_kind_both_needed_for_five(self):
        self.assertEqual(rate.tail(10, 0, 0, flag=True, kind=0).pre, 10)
        self.assertEqual(rate.tail(10, 0, 0, flag=False, kind=7).pre, 10)
        self.assertEqual(rate.tail(10, 0, 0, flag=True, kind=7).pre, 15)

    def test_non_one_keeps_loaded_multiplier_but_skips_product(self):
        r = rate.tail(40, 5, 1, k=2, extra=4)
        self.assertEqual((r.multiplier, r.product, r.added), (f(1.3), 40, 44))

    def test_both_area_12_caps_are_lower(self):
        self.assertEqual([rate.tail(100, 5, 1, k=k, area=12, extra=3).added for k in (1, 2)], [78, 80])
        with self.assertRaises(ValueError):
            rate.tail(100, 5, 1, area=6)

    def test_tier_zero_reduces_to_previous_scenario(self):
        for p, near, bonus in product(range(7), range(2), range(3)):
            previous, new = rate.shot(p, 0, near, bonus)
            self.assertEqual(previous.added, new.added)


class AtExpiry(TestCase):
    def test_short_window_wins_over_every_lookup(self):
        for predicate, keyed in product((None, *cues.TESTS), range(4)):
            self.assertEqual(cues.first(predicate, True, keyed), 19)

    def test_nonwindow_normal_and_power(self):
        for key in (1, 2, 3):
            self.assertEqual(cues.first(None, False, key), 29 + key)
            self.assertEqual(cues.first(cues.TESTS[0], False, key), 29 + key)
        self.assertEqual(cues.first(None, False, 0), 14)
        self.assertEqual(cues.first(cues.TESTS[0], False, 0), 15)
        self.assertEqual(cues.first(None, False, 1, enabled=False), 14)

    def test_exceptions_keep_twenty(self):
        for n in (53, 55, 64, 54, 56):
            pc = cues.style(11, n, 0, 2)
            self.assertEqual(cues.first(pc, False, 2), 20)

    def test_first_true_style(self):
        self.assertEqual(cues.style(11, 53, 4, 2), 0x53EE00)
        self.assertEqual(cues.style(11, 1, 5, 3), 0x53EE00)
        self.assertEqual(cues.style(11, 1, 0, 3), 0x53E870)
        self.assertIsNone(cues.style(11, 1, 0, 2))
        self.assertIsNone(cues.style(1, 19, 4, 2))

    def test_style_twelve_is_not_contiguous(self):
        self.assertEqual(
            [cues.style(12, n, None, 3) for n in (1, 2, 4, 5, 20, 21, 26, 27)],
            [0x53F1D0, 0x53F250, None, 0x53E930, 0x53E930, None, 0x53E930, None],
        )

    def test_keyed_effect_without_local_tier(self):
        self.assertEqual(cues.later(2, 0, 1), (6, (15,), True, True))
        self.assertEqual(cues.later(2, 1, 0), (7, (15, 10), False, False))

    def test_no_coalescing_two_fifteens(self):
        self.assertEqual(cues.later(2, 1, 1), (7, (15, 10, 15), True, True))
        self.assertEqual(cues.later(3, 1, 1), (15, (10, 15), True, True))

    def test_missed_lookup_is_not_skipped_check(self):
        self.assertEqual(cues.later(2, 0, 2, available=False), (6, (), True, False))
        self.assertEqual(cues.later(2, 0, 0, available=False), (6, (), False, False))

    def test_local_code_ignores_second_key_grade(self):
        for k in range(4):
            self.assertEqual(cues.later(2, 2, k, special=True).op, 12)
            self.assertEqual(cues.later(3, 2, k, special=True).op, 16)

    def test_disabled_means_no_late_calls(self):
        self.assertEqual(cues.later(2, 1, 1, enabled=False), (None, (), False, False))


class SoundTests(TestCase):
    def test_direct_active_ignores_render_gates(self):
        for d, flag, busy in product((1, 2, 3), range(2), range(2)):
            self.assertEqual(sound.cue(1045, d, flag, busy), (False, False, False, True, 58))

    def test_clear_is_not_an_activation(self):
        self.assertEqual(sound.cue(1045, 0, 0, 0), (False, False, False, False, None))

    def test_render_gate_discards_either_kind_without_a_busy_check(self):
        for kind, arg in ((3, 10), (6, 19)):
            self.assertEqual(sound.cue(kind, arg, 1, 0), (True, False, False, False, None))

    def test_busy_discards_assist_and_goal_after_dispatch(self):
        for arg in (19, 30):
            self.assertEqual(sound.cue(6, arg, 0, 1), (True, True, True, False, None))
            self.assertTrue(sound.cue(6, arg, 0, 0).album)

    def test_two_late_fifteens_are_two_handle_lookups_despite_busy(self):
        tags = cues.later(2, 1, 1).tags
        asked = [sound.cue(3, arg, 0, 1) for arg in (0, *tags)]
        self.assertFalse(any(q.check_busy or q.album for q in asked))
        self.assertEqual([q.key for q in asked], [54, 59, 54, 59])
        self.assertEqual(sound.cue(3, 2, 0, 0).key, 56)

    def test_dont_turn_a_stock_report_or_unknown_argument_into_a_command(self):
        for route, arg in ((1046, 2), (1045, 4), (3, 19), (6, 0)):
            with self.assertRaises(ValueError):
                sound.cue(route, arg, 0, 0)


class Scores(TestCase):
    def test_1007_saves_difference_not_value(self):
        self.assertEqual([save(1007, 3, d) for d in range(4)], [0, 1, 3, 2])
        self.assertEqual([save(1007, 2, d) for d in range(4)], [0, 1, 2, 2])

    def test_1016_has_a_separate_fixed_operand(self):
        self.assertEqual(save(1016, 3, 2), 2)
        self.assertEqual(save(1007, 3, 2), 3)
        self.assertEqual(save(1007, 3, 2, enabled=False), 0)
        with self.assertRaises(ValueError):
            save(1008, 3, 2)

    def test_independent_low_bytes(self):
        self.assertEqual(result(2, 257, 258), Points(2, 1, 2))
        self.assertEqual(result(2, 0, 1).total, 2)

    def test_host_uses_saved_difference_not_code(self):
        h = request(Host())
        for code in range(4):
            p = result(3, save(1007, 3, 2), code)
            self.assertEqual(award(h, p.base, h.key, p.extra).after.totals, (14, 7))
            self.assertEqual(award(h, p.base, h.key, p.extra, team=1).after.totals, (8, 13))

    def test_missed_shot_does_not_score_on_extra_alone(self):
        h = request(Host())
        self.assertFalse(award(h, 0, h.key, 2).ok)
        self.assertEqual(award(h, 0, h.key, 2).after.totals, h.totals)

    def test_opposing_map_uses_sum(self):
        self.assertEqual([their_index(Points(2, i, 0), 1, 0) for i in range(6)], [33, 34, 35, 36, 37, None])
        self.assertIsNone(their_index(Points(1, 0, 3), 1, 0))
        self.assertEqual(their_index(Points(3, 3, 2), 0, 1), 37)

    def test_two_missing_player_cases_are_not_symmetric(self):
        p = Points(2, 1, 1)
        self.assertIsNone(their_index(p, None, 1))
        self.assertEqual(their_index(p, 1, None), 34)
        self.assertIsNone(their_index(p, 0, None))

    def test_bit_gate_is_not_setup_equality(self):
        p = Points(2, 1, 1)
        self.assertIsNone(their_index(p, 1, 0, f=17))
        self.assertIsNone(their_index(p, 1, 0, enabled=False))
        self.assertEqual(their_index(p, 1, 0, f=1), 34)

    def test_using_new_score_too_soon_would_change_the_stock(self):
        i, opponent, report = series.peer_meter(BOOK, Points(2, 0, 1), 1)
        self.assertEqual((i, opponent.total, report), (33, f(99.8956), None))
        wrong = Meter(84.75).credit(BOOK, sample(40, (10, 7), 1), i)
        self.assertEqual(wrong.flush()[1], 1)


class Ordering(TestCase):
    def test_send_guards_win_over_local_route(self):
        self.assertIsNone(order.send(1, 0, 0, 1, 1))
        self.assertIsNone(order.send(0, 1, 1, 1, 1))
        self.assertEqual(order.send(0, 1, 0, 1, 1), 0xA1A999)
        self.assertEqual(order.send(0, 0, 1, 1, 1), 0xA1A999)

    def test_mask_excludes_sixteen_and_flag_is_exactly_one(self):
        for j in (1, 2, 4, 8, 32):
            self.assertEqual(order.send(0, 0, 0, j, 0), 0xA1A999)
        self.assertEqual(order.send(0, 0, 0, 16, 2), 0xA1A9C6)
        self.assertEqual(order.send(0, 0, 0, 0, 1), 0xA1A999)

    def test_apply_first_changes_only_the_request(self):
        view = View(Meter(194))
        first = order.batch(view, 1, False)
        last = order.batch(view, 1, True)
        self.assertEqual((first.at_goal, first.ask, first.report), (1, True, 0))
        self.assertEqual((last.at_goal, last.ask, last.report), (0, False, 0))
        self.assertEqual(first.after, last.after)

    def test_three_is_reset_either_way(self):
        view = View(Meter(194, 3), 50)
        first = order.batch(view, 0, False)
        last = order.batch(view, 0, True)
        self.assertEqual((first.first.elapsed, last.first.elapsed), (0, 51))
        self.assertEqual(first.after, last.after)
        self.assertEqual((last.after.elapsed, last.report), (0, None))

    def test_new_three_uses_remaining_fraction_but_no_tick_in_phase_five(self):
        view = View(Meter(194, 2))
        early = order.batch(view, 3, False)
        late = order.batch(view, 3, True)
        self.assertEqual((early.after.elapsed, late.after.elapsed), (6, 0))
        self.assertEqual((early.ask, late.ask), (False, True))


class Schedule(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inside = make_story(Case(18))
        cls.edge = make_story(Case(19))

    def test_one_step_delay_between_asks_changes_the_home_score(self):
        a = series.run(self.inside, BOOK, 0, 1)
        b = series.run(self.inside, BOOK, 0, 2)
        self.assertEqual((a.cache, b.cache), ((1, 1), (0, 0)))
        self.assertEqual((a.tag11, b.tag11), (27, 9))
        self.assertEqual((a.values, b.values), ((2, 1, 1), (2, 0, 1)))
        self.assertEqual((a.totals, b.totals), ((11, 7), (10, 7)))
        self.assertEqual(a.frames[-1].current, b.frames[-1].current)
        self.assertEqual(a.cues, b.cues)

    def test_delay_changes_the_other_sides_crossing(self):
        early, late = (series.run(self.inside, BOOK, 0, i) for i in (1, 2))
        self.assertEqual((early.rival_index, early.rival.total, early.report), (34, f(111.1798), 1))
        self.assertEqual((late.rival_index, late.rival.total, late.report), (33, f(99.8956), None))

    def test_three_seconds_replaces_only_the_window_label(self):
        a, b = (series.run(x, BOOK, 0, 2) for x in (self.inside, self.edge))
        self.assertEqual((a.tag6, b.tag6), (19, 30))
        self.assertEqual((a.values, a.totals), (b.values, b.totals))
        self.assertEqual((self.inside.end.result.arg, self.edge.end.result.arg), (1, None))

    def test_capture_release_due_are_distinct(self):
        a = series.run(self.inside, BOOK, 0, 2)
        self.assertEqual(
            [(r.t, r.events) for r in a.frames if r.events],
            [
                (-1, ('按43',)),
                (0, ('D',)),
                (1, ('1007:2', '1007:1')),
                (2, ('套1045',)),
                (5, ('6703',)),
                (11, ('1:19',)),
                (12, ('6702', '加0', '另加')),
                (13, ('讀6603',)),
            ],
        )
        self.assertEqual([(r.t, r.ask) for r in a.frames if r.ask is not None], [(-1, 1), (13, 0)])

    def test_same_tick_debit_and_credit_is_one_notice(self):
        a = series.run(self.inside, BOOK, 0, 12)
        self.assertEqual([(r.t, r.report) for r in a.frames if r.report is not None], [(12, 1)])
        prev = a.frames[-2]
        self.assertEqual((prev.old.meter.stock, prev.current.meter.stock), (1, 1))
        self.assertEqual(prev.events, ('套1045', '6702', '加0', '另加'))

    def test_cost_after_score_is_one_stored_float_away(self):
        a, b = (series.run(self.inside, BOOK, 0, i) for i in (12, 13))
        self.assertEqual(neighbor(a.frames[-1].current.meter.total, 1), b.frames[-1].current.meter.total)
        self.assertEqual([(r.t, r.report) for r in b.frames if r.report is not None], [(12, 2), (13, 1)])

    def test_no_art_but_goal_can_request_clear(self):
        a = series.run(self.edge, BOOK, 0, 13)
        self.assertEqual((a.tag6, a.values, a.frames[-1].ask), (14, (2, 0, 0), 0))
        self.assertIsNone(hud.art(a.values))

    def test_no_application_no_cost(self):
        a = series.run(self.edge, BOOK, 0, None)
        self.assertEqual(a.frames[-1].current.meter, Meter(f(201.4228)))
        self.assertIsNone(a.frames[-1].ask)

    def test_twelve_ticks_before_local_score_on_three(self):
        a = series.run(self.inside, BOOK, 2, 1)
        self.assertEqual(a.frames[-2].current.elapsed, 1.5)
        self.assertEqual(a.frames[-1].current.elapsed, f(7.35))
        self.assertEqual((a.frames[-1].phase, a.frames[-1].ask), (5, None))

    def test_all_schedules_read_latest_available_tier(self):
        for a, z, t in product((self.inside, self.edge), range(3), (*range(14), None)):
            r = series.run(a, BOOK, z, t)
            old = z + int(t is not None and t <= 1)
            new = z + int(t is not None and t <= 12)
            self.assertEqual(r.values, (2, (0, 1, 2, 2)[old], new))
            self.assertEqual(len(r.frames), 15)
            self.assertEqual(r.totals[0], 10 + r.values.extra)
            self.assertFalse(any(x.current.meter.dirty for x in r.frames))

    def test_only_verified_schedule_in_fixture(self):
        for a, z, t in (
            (make_story(Case(3)), 0, 1),
            (self.edge, 0, -1),
            (self.inside, 3, 1),
            (self.inside, 0, 14),
        ):
            with self.assertRaises(ValueError):
                series.run(a, BOOK, z, t)


class TagTests(TestCase):
    def test_all_name_matches_not_just_the_first_or_the_first_key(self):
        self.assertEqual(tags.match((0, 0, 2), ('A', 'A', 'B'), 'A', 3), (3, 3, 2))

    def test_exact_name_match_and_null_skip(self):
        self.assertEqual(tags.match((1, 2, 3, 1), ('A', 'a', None, 'A '), 'A', 0), (0, 2, 3, 1))

    def test_enabled_mode_zero_reaches_pair(self):
        self.assertEqual(
            tags.draw(True, 0, 2, False, False, True, True, parent=False), (True, True, True, True, True, True)
        )
        self.assertEqual(
            tags.draw(False, 0, 2, False, False, True, True, parent=False),
            (True, False, False, True, False, False),
        )

    def test_other_mode_still_reaches_pair_when_off(self):
        for mode in (1, 2, 3):
            x = tags.draw(False, mode, 0, False, False, True, True)
            self.assertTrue(x.position and x.call)
            self.assertFalse(x.grade)

    def test_both_render_bytes_needed_to_keep_parent(self):
        for first, second in ((True, False), (False, True), (False, False)):
            x = tags.draw(True, 1, 2, False, False, first, second)
            self.assertEqual(x, (True, False, False, True, False, False))

    def test_blocked_step_preserves_parent_but_does_not_call_draw(self):
        x = tags.draw(True, 0, 3, True, False, False, False)
        self.assertEqual(x, (False, False, True, False, False, False))

    def test_nine_suppresses_draw_not_position(self):
        x = tags.draw(True, 0, 2, False, True, True, True)
        self.assertEqual(x, (True, True, True, False, False, False))

    def test_parent_can_change_without_grade(self):
        self.assertEqual(
            tags.draw(True, 1, 0, False, False, True, True, parent=False), (True, True, True, True, True, False)
        )


class Controls(TestCase):
    def test_gauge_names_not_positional_numbers(self):
        self.assertEqual(atlas.labels(atlas.SYSTEM, 22)[0], 'null')
        self.assertEqual(atlas.labels(atlas.SYSTEM, 20), ('+1pt', '×2pt', '+2pt 1min', 'Fever'))
        for sheet in atlas.SIDES:
            self.assertEqual(atlas.labels(sheet, 5), ('+', '×'))
            self.assertEqual(atlas.labels(sheet, 4), atlas.labels(sheet, 6))
            self.assertEqual(atlas.labels(sheet, 8), tuple('0123456'))
            self.assertEqual(atlas.labels(sheet, 8), atlas.labels(sheet, 9))

    def setUp(self):
        self.image = SimpleNamespace(
            alpha={atlas.ATLAS: [b'\x00\x01\x00', b'\x0a\x00\xff']},
            digests={atlas.ATLAS: 'image', atlas.NULL: 'null'},
        )
        self.rows = []

    def crop(self, box='1 0 2 2', path='./ui_game/ingameNewMode.png', label='1'):
        return atlas.texture(
            self.image,
            lambda *r: self.rows.append(r),
            'test',
            1,
            'number',
            0,
            ('source', path, box),
            '0 0 2 2',
            label,
        )

    def test_nonzero_alpha_including_translucent_pixels(self):
        self.assertEqual(self.crop(), 2)
        self.assertEqual(self.rows[0][-5:], ('0 0 2 2', 4, 2, '1', 'image'))

    def test_empty_prompt_is_not_a_transparent_crop(self):
        self.assertEqual(self.crop('0 0 0 0', './ui_totalicon/null.png', 'null'), '')
        self.assertEqual(self.rows[0][-4:], (0, '', 'null', 'null'))

    def test_revoked_crops(self):
        with self.assertRaises(ValueError):
            self.crop('0 0 1 1')
        with self.assertRaises(ValueError):
            self.crop('1 0 3 2')
        with self.assertRaises(ValueError):
            self.crop(path='other.png')
        self.assertFalse(self.rows)

    def test_no_full_units_default_is_three_not_zero(self):
        self.assertEqual(hud.bars(Meter(99.875)), ((99, 0, 0), (), (3, 3, 3), False))

    def test_full_unit_is_one_based_and_next_bar_gets_integer_remainder(self):
        self.assertEqual(hud.bars(Meter(194)), ((100, 94, 0), (1,), (0, 3, 3), True))
        self.assertEqual(hud.bars(Meter(201.4228, 2)), ((100, 100, 1), (1, 2), (2, 3, 3), True))

    def test_full_stock_never_writes_fourth_bar(self):
        for d, expected in enumerate(((0, 1, 2), (1, 2, 3), (2, 3, 3), (3, 3, 3))):
            self.assertEqual(hud.bars(Meter(300, d)), ((100, 100, 100), (1, 2, 3), expected, d != 3))

    def test_stock_conserved_among_integer_percentages(self):
        for n, d in product(range(301), range(4)):
            b = hud.bars(Meter(n, d))
            self.assertEqual(sum(b.percent), n)
            self.assertEqual(len(b.lit), n // 100)
            self.assertTrue(all(0 <= v < 4 for v in b.desc))

    def test_visible_space_need_not_mean_accepted(self):
        m = Meter(194)
        self.assertTrue(hud.bars(m).prompt)
        self.assertIsNone(ask(m, ball=3))
        self.assertIsNone(ask(m, group=11))

    def test_prompt_threshold_inclusive_end_exclusive(self):
        y = hud.Cycle()
        seq = []
        for _ in range(7):
            y, probe, index = y.advance(0.1, True)
            seq.append((index, probe, y.space))
        self.assertEqual([x[0] for x in seq], [1, 1, 1, 2, 2, 2, 2])
        self.assertEqual(seq[5], (2, f(0.6), f(0.6)))
        self.assertEqual(seq[6][-1], 0)

    def test_paused_prompt_hides_not_resets(self):
        y, t, index = hud.Cycle(0, 0.375).advance(0.125, False)
        self.assertEqual((y.space, t, index), (0.375, None, 0))
        self.assertGreater(y.angle, 0)
        self.assertEqual(y.advance(0.125, True)[1:], (0.5, 2))

    def test_reset_angle_does_not_keep_excess(self):
        self.assertEqual(hud.Cycle(6, 0.1).advance(0.125, False)[0].angle, 0)


class ExtraArt(TestCase):
    def test_base_and_sum_at_different_indices(self):
        self.assertEqual(hud.art(Points(3, 3, 2)), (3, 1, 2, 6, 6))
        self.assertEqual(hud.art(Points(3, 3, 2)).expression, '3×2')

    def test_no_code_no_panel_even_with_extra(self):
        self.assertIsNone(hud.art(Points(2, 1, 0)))
        self.assertIsNone(hud.art(Points(2, 1, 1), enabled=False))

    def test_every_equal_tier_expression_agrees(self):
        for base, d in product((2, 3), (1, 2, 3)):
            self.assertTrue(hud.art(result(base, save(1007, base, d), d)).agrees)

    def test_stale_difference_can_disagree(self):
        a = hud.art(Points(2, 0, 1))
        self.assertEqual((a.expression, a.score, a.blink, a.agrees), ('2+1', 2, 2, False))
        b = hud.art(Points(3, 2, 2))
        self.assertEqual((b.expression, b.score, b.agrees), ('3×2', 5, False))

    def test_different_tiers_can_coincidentally_agree(self):
        a = hud.art(result(2, save(1007, 2, 2), 3))
        self.assertEqual((a.expression, a.score, a.agrees), ('2+2', 4, True))

    def test_fit_only_reviewed_indices(self):
        with self.assertRaises(ValueError):
            hud.art(Points(3, 4, 1))
        with self.assertRaises(ValueError):
            hud.art(Points(2, 1, 4))

    def test_hold_has_separate_thresholds(self):
        pulse, side, c = hud.Pulse(hold=1.875).visit(hud.Side(2, 0.375), 0.125)
        self.assertEqual((pulse.hold, side.phase, side.local, c.plus), (2, 2, 0.5, None))
        pulse, side, c = pulse.visit(side, 0.125)
        self.assertEqual((pulse.hold, pulse.flip, side.phase, c.score, c.blink, c.plus), (0, 0, 0, 0, 1, 1))

    def test_exact_half_enters_two_but_does_not_advance_it(self):
        pulse, side, c = hud.Pulse(0.375).visit(hud.Side(1), 0.125)
        self.assertEqual((pulse, side, c), (hud.Pulse(), (2, 0), (1, 255, None, None, None)))

    def test_flip_uses_old_byte(self):
        pulse, side, c = hud.Pulse(flip=1).visit(hud.Side(2, 0.5), 0.125)
        self.assertEqual((pulse.flip, side.local, c.score, c.blink, c.plus), (0, 0, 1, 0, 0))

    def test_absent_side_preserves_shared_times(self):
        prior = hud.Pulse(0.125, 0.625, 1)
        self.assertEqual(prior.visit(hud.Side(), 0.125), (prior, hud.Side(), hud.Changes()))

    def test_side_one_reads_side_zero_clock_in_same_step(self):
        a, b = hud.loop(0.125, {1: (0, 1)}, 1)
        self.assertEqual(a[-1], b[4])
        self.assertEqual((a[5].intensity, b[5].intensity), (178, 204))

    def test_drop_times_differ_for_overlapping_panels(self):
        def stops(events):
            return [
                (i, k)
                for i, _, k, old, _, _, new, _ in hud.loop(0.125, events, 36)
                if old.phase and not new.phase
            ]

        self.assertEqual(stops({1: (0,)}), [(21, 0)])
        self.assertEqual(stops({1: (0, 1)}), [(13, 0), (29, 1)])
        self.assertEqual(stops({1: (0,), 3: (0,), 12: (0,)}), [(25, 0)])
