"""Synthetic match and Result checks. No client, disassembler, timing service or asset files."""

from collections import Counter
from math import nextafter
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import patch
from xml.etree.ElementTree import fromstring

import clock_hud
import clocks
import loose_ball
import periods
import restarts
import result_cursor as cursor
import result_records as records
import result_ui
import result_values as values
import results
import ui_calls
from assets import Scan
from client import single
from clocks import OTHER, Tick
from periods import END, Decision, Situation
from result_cursor import LOCAL, PRIMARY, Case, Copy


def asm(*lines):
    return [(pc, s.partition(' ')[0], s.partition(' ')[2]) for pc, s in enumerate(lines)]


class RoomAndClockHUD(TestCase):
    def test_type_arrows_toggle_the_same_bit(self):
        for step in (-1, 1):
            self.assertEqual(clock_hud.room_choice(8724, step, 0, 2, 6), 1)
            self.assertEqual(clock_hud.room_choice(8724, step, 1, 1, 1), 0)
            self.assertEqual(clock_hud.room_choice(8724, step, 256, 2, 5), 1)

    def test_detail_arrows_wrap_in_the_chosen_range(self):
        for mode, lo, hi in ((1, 1, 3), (2, 4, 6)):
            self.assertEqual(clock_hud.room_choice(8726, -1, 1, mode, lo), hi)
            self.assertEqual(clock_hud.room_choice(8726, 1, 1, mode, hi), lo)
            self.assertEqual(clock_hud.room_choice(8726, -1, 1, mode, hi), hi - 1)

    def test_byte_wrap_happens_before_comparison(self):
        self.assertEqual(clock_hud.room_choice(8726, -1, 1, 2, 0), 4)
        self.assertEqual(clock_hud.room_choice(8726, 1, 1, 2, 255), 6)
        self.assertEqual(clock_hud.room_choice(8726, -1, 2, 2, 258), 2)

    def test_no_send_is_not_index_zero(self):
        self.assertIsNone(clock_hud.room_choice(8726, 1, 0, 1, 1))
        for op in (8724, 8726):
            self.assertIsNone(clock_hud.room_choice(op, 1, 1, 1, 1, enabled=2))
        with self.assertRaisesRegex(ValueError, 'arrow'):
            clock_hud.room_choice(8727, 1, 1, 1, 1)

    def test_minutes_have_only_two_digits_and_no_sign(self):
        self.assertEqual(clock_hud.mmss(-1), (0, 0, 0, 0))
        self.assertEqual(clock_hud.mmss(5999), (9, 9, 5, 9))
        self.assertEqual(clock_hud.mmss(6065), (0, 1, 0, 5))

    def test_immediate_visibility_and_texture_are_different(self):
        for cmd, high in ((3, 9), (4, 3)):
            self.assertEqual(clock_hud.alert(cmd, -1), (0, None))
            self.assertEqual(clock_hud.alert(cmd, -2), (None, None))
            self.assertEqual(clock_hud.alert(cmd, 0), (1, 0))
            self.assertEqual(clock_hud.alert(cmd, high), (1, high))
            self.assertEqual(clock_hud.alert(cmd, high + 1), (None, None))

    def test_blink_changes_bank_not_seconds(self):
        self.assertEqual([clock_hud.pulse(3, i) for i in range(4)], [13, 3, 13, 3])
        self.assertEqual(clock_hud.pulse(0, 0), 10)
        self.assertIsNone(clock_hud.pulse(4, 0))
        self.assertIsNone(clock_hud.pulse(-1, 1))

    def test_target_order_is_dom_order_not_x_order(self):
        node = fromstring(
            '<spritevartexgroup><type>normal</type><source>'
            '<texture>clock</texture><rect>zero</rect><texture>clock</texture><rect>one</rect></source>'
            '<target><rect>right</rect><rect>left</rect></target></spritevartexgroup>'
        )
        self.assertEqual(clock_hud.atlas(node, 2, 2), ('clock', ['zero', 'one'], ['right', 'left']))
        node.find('source')[2].text = 'different'
        with self.assertRaisesRegex(ValueError, 'rectangles'):
            clock_hud.atlas(node, 2, 2)
        with self.assertRaisesRegex(ValueError, 'sources'):
            clock_hud.atlas(node, 3, 2)

    def test_container_and_group_loads_are_not_interchangeable(self):
        code = asm('push Pack', 'call 0xb323e0', 'push A.bml', 'call 0xb323e0', 'call 0x5e71c0')
        c = SimpleNamespace(asm=lambda _: code)
        with patch('ui_calls.literal', side_effect=lambda _, text: text):
            self.assertEqual(ui_calls.panel_at(c, 1, 4, ui_calls.GROUP), 'pack/a.bml')
            with self.assertRaisesRegex(ValueError, 'not a panel load'):
                ui_calls.panel_at(c, 1, 4)
        code[:] = asm('call 0x5e73c0')
        with self.assertRaisesRegex(ValueError, 'producer'):
            ui_calls.panel_at(c, 1, 0)

    @patch('ui_calls.literal', side_effect=lambda _, text: text)
    def test_a_literal_lookup_needs_a_unique_store(self, _literal):
        code = asm('push id', 'call 0xc3b7f0', 'mov edx, ecx', 'mov dword ptr [edx + 0xbc], eax')
        c = SimpleNamespace(asm=lambda _: code)
        self.assertEqual(ui_calls.bound_lookup(c, 1, 'id', 188), 1)
        with self.assertRaisesRegex(ValueError, 'offset'):
            ui_calls.bound_lookup(c, 1, 'id', 192)
        code.extend(asm('push id', 'call 0xc3b7f0'))
        with self.assertRaisesRegex(ValueError, 'lookup'):
            ui_calls.bound_lookup(c, 1, 'id', 188)


class ClockSlices(TestCase):
    def test_strictly_above_one_after_storage(self):
        self.assertEqual(clocks.accumulate(0.875, 0.125), (1, False))
        self.assertEqual(clocks.accumulate(1, 2**-24), (1, False))
        self.assertEqual(clocks.accumulate(1, 2**-23), (0, True))

    def test_big_delta_takes_one_step_and_drops_excess(self):
        self.assertEqual(clocks.clocks(Tick(dt=3.5))[:5], (0, 0, 5, 5, 5))
        self.assertEqual(clocks.clocks(Tick(dt=0.125))[:5], (1, 1, 6, 6, 4))

    def test_two_final_warnings_can_have_the_same_value(self):
        a, b, pulse = '6605(5)', '6604(5)', '7067(5)'
        self.assertEqual(clocks.clocks(Tick())[5], (a, a, b, pulse))
        self.assertEqual(clocks.clocks(Tick(OTHER))[5], (a, b, pulse, a))
        self.assertEqual(clocks.clocks(Tick(game=7))[5], (a, '6604(6)', pulse))

    def test_shot_warning_is_strict_but_game_warning_includes_equality(self):
        self.assertEqual(clocks.clocks(Tick(game=5, game_acc=0))[5], ())
        self.assertEqual(clocks.clocks(Tick(shot=5, shot_acc=0, elapsed=1))[5], ('6605(5)', '6604(5)'))

    def test_hold_clears_accumulator_but_no_owner_skips_it(self):
        for t, acc, shot in (
            (Tick(hold=1), 0, 6),
            (Tick(owner=0), 0.875, 6),
            (Tick(OTHER, owner=0, hold=1), 0, 5),
        ):
            out = clocks.clocks(t)
            self.assertEqual((out[1], out[3]), (acc, shot))

    def test_lose_state_is_counted_on_one_arm_only(self):
        self.assertEqual(clocks.clocks(Tick(ball=2))[3], 5)
        self.assertEqual(clocks.clocks(Tick(OTHER, ball=2))[3], 6)
        for ball in (0, 3):
            self.assertEqual(clocks.clocks(Tick(ball=ball))[3], 6)

    def test_zero_check_does_not_require_accumulation(self):
        out = clocks.clocks(Tick(dt=0, game=0, shot=0))
        self.assertEqual(out[2:], (0, 20, 4, ('6606',), True))
        self.assertEqual(clocks.clocks(Tick(dt=0, shot=0, ball=3))[3], 0)

    def test_tied_one_uses_the_already_reset_shot_clock(self):
        out = clocks.clocks(Tick(game=1, shot=1))
        self.assertEqual(out[3], 20)
        self.assertEqual(out[5], ('6605(0)', '6606', '6605(0)', '6604(0)', '7067(5)'))
        self.assertTrue(out[6])

    def test_pending_blocks_end_but_not_update_or_clamp(self):
        out = clocks.clocks(Tick(game=0, elapsed=0, pending=1, hold=1))
        self.assertEqual(out[2:], (0, 6, 1, ('6605(-1)', '6604(-1)'), False))

    def test_target_rule_uses_elapsed_only_on_normal_branch(self):
        out = clocks.clocks(Tick(mode=1, game=0, elapsed=3))
        self.assertEqual(out[2:], (0, 5, 4, ('6605(5)', '6604(4)'), False))
        other = clocks.clocks(Tick(OTHER, mode=1, game=0, elapsed=3))
        self.assertEqual(other[2:], (0, 5, 4, ('6604(-1)', '6605(-1)'), True))
        with self.assertRaisesRegex(ValueError, 'example'):
            clocks.clocks(Tick(mode=2))

    def test_integer_subtract_requires_matching_load(self):
        code = asm('mov eax, dword ptr [0x1188620]', 'sub eax, 1', 'mov dword ptr [0x1188620], eax')
        self.assertEqual(clocks.store_value(None, code, 2, clocks.SHOT), '--')
        code[0] = (0, 'mov', 'eax, dword ptr [0x11b6084]')
        with self.assertRaisesRegex(ValueError, 'shot countdown'):
            clocks.store_value(None, code, 2, clocks.SHOT)

    def test_float_updates_are_not_arbitrary_stores(self):
        code = asm('fld dword ptr [0x11b6088]', 'fsub dword ptr [ebp + 8]', 'fstp dword ptr [0x11b6088]')
        self.assertEqual(clocks.store_value(None, code, 2, 0x11B6088), '-dt')
        code[1] = (1, 'fsub', 'dword ptr [ebp + 0xc]')
        with self.assertRaisesRegex(ValueError, 'float update'):
            clocks.store_value(None, code, 2, 0x11B6088)
        code[1] = (1, 'fldz', '')
        self.assertEqual(clocks.store_value(None, code, 2, 0x11B6088), '0.0')

    def test_one_c_condition_can_give_two_store_candidates(self):
        c = SimpleNamespace(
            line={1: 0},
            stops={1: 4},
            lines=['', '', 'dword_11B6084 = (f & 0x20) == 0;', 'dword_11B6084 = 0;'],
        )
        self.assertEqual(clocks.assignments(c, 1, clocks.PHASE), {'0': [2, 3], '1': [2]})


class PossessionAndPeriod(TestCase):
    def test_height_is_inclusive_and_xz_distance_is_not(self):
        flag = loose_ball.dive_flag
        fn = loose_ball.DIVES
        self.assertEqual(flag(fn, 1.2, 2.39), 1)
        self.assertEqual(flag(fn, 1.2, 2.4), 0)
        self.assertEqual(flag(fn, 1.21, 1), 0)
        self.assertEqual(flag(fn, 0.9, 1, lowered=True), 1)
        self.assertEqual(flag(fn, 0.91, 1, lowered=True), 0)
        self.assertEqual(flag(fn, 0, nextafter(single(2.4), 0)), 0)

    def test_steal_metric_is_stored_before_strict_comparison(self):
        flag = loose_ball.dive_flag
        fn = loose_ball.STEAL_TEST
        self.assertEqual(flag(fn, 1.8, 2.39, steal=80), 1)
        self.assertEqual(flag(fn, 1.8, 2.4, steal=80), 0)
        self.assertEqual(flag(fn, 1, 1.3, steal=40), 0)
        self.assertIsNone(flag(fn, 1.81, 0.1, steal=80))

    def test_bypass_is_limited_to_the_skipped_interval(self):
        self.assertEqual(loose_ball.branch(loose_ball.BYPASS, 0x4DF53E), ('入口常真跳過', 1))
        with self.assertRaisesRegex(ValueError, 'jump'):
            loose_ball.branch(loose_ball.BYPASS, 0x4DF610)
        with self.assertRaisesRegex(ValueError, 'unreviewed'):
            loose_ball.branch(1, 1)

    def test_zone_is_open_and_has_only_one_x_bound(self):
        self.assertTrue(restarts.inside(9, 1, 100, 1))
        self.assertTrue(restarts.inside(-9, 1, -100, 1))
        self.assertFalse(restarts.inside(9, 1, 4.75, 1))
        self.assertFalse(restarts.inside(-9, 1, -4.75, 1))
        self.assertFalse(restarts.inside(0, 1, 1, 3))
        self.assertFalse(restarts.inside(0, 1, 1, -1))
        self.assertTrue(restarts.inside(0, 1, -4, -0.99))

    def test_zone_counts_categories_not_players(self):
        self.assertEqual(restarts.zone([1, 1, 2, 3], 1, False), (2, None))
        self.assertEqual(restarts.zone([1, 2, 2], 1, False), (3, 6627))
        self.assertEqual(restarts.zone([1, 2, 2], 1, True), (3, None))
        self.assertEqual(restarts.zone([2, 2, 2], 1, True), (2, 6628))
        self.assertEqual(restarts.zone([2, 2, 2], 4, False), (3, 6627))

    def test_peer_slots_use_receiving_layer_and_cursor(self):
        c = SimpleNamespace(vt={'CLogicLayer_Game': 100}, u32=lambda addr: {112: 1234}[addr])
        rx = [(6619, 'Game', 1234, 'd'), (6619, 'Host', 5678, '—')]
        mask = 1 << 6619

        def calls(_, fn):
            return ({(1, 'v3', 1): mask, (2, 1234, 0): mask} if fn == 10 else {(3, 5678, 1): mask}), None

        with patch('peer.LAYERS', {10: 'Game', 20: 'Host'}), patch('restarts.walk', side_effect=calls):
            ends = restarts.targets(c, rx)
        self.assertEqual(ends[6619, False], [('Game', 1, 'v3', 1234, 'd')])
        self.assertEqual(ends[6619, True], [('Host', 3, '', 5678, '—')])

    def test_only_first_period_of_full_court_uses_short_target(self):
        s = Situation(court=2, away=10)
        self.assertTrue(periods.target(s, 21, 10))
        self.assertFalse(periods.target(s._replace(period=2), 21, 10))
        self.assertFalse(periods.target(s._replace(court=1), 21, 10))
        self.assertTrue(periods.target(s._replace(period=2, home=22), 21, 10))

    def test_low_total_and_tie_are_alternatives_on_normal_arm(self):
        self.assertEqual(periods.decision(END, Situation()), Decision(12, (60,), 20))
        self.assertEqual(periods.decision(END, Situation(home=6)), Decision(11))
        self.assertEqual(periods.decision(END, Situation(home=10, away=10)), Decision(12, (60,), 20))
        self.assertEqual(periods.decision(OTHER, Situation()), Decision(11))

    def test_last_period_and_settings_are_separate_gates(self):
        for s in (Situation(period=2), Situation(court=2), Situation(gate=1), Situation(mode=1)):
            self.assertEqual(periods.decision(END, s), Decision(11))
        self.assertEqual(periods.decision(OTHER, Situation(mode=1, away=5)), Decision(12, (60,), 20))
        self.assertEqual(periods.decision(OTHER, Situation(gate=1, away=5)), Decision(11))

    def test_only_one_overtime_branch_overrides_sixty(self):
        s = Situation(feature=1, golden=1)
        self.assertEqual(periods.decision(END, s), Decision(12, (60, 30), 20, True))
        self.assertEqual(periods.decision(END, s._replace(golden=2)), Decision(12, (60,), 20))
        self.assertEqual(periods.decision(END, s._replace(court=2, period=2)), Decision(12, (60,), 24))
        self.assertEqual(periods.decision(OTHER, s._replace(away=5)), Decision(12, (60,), 20))

    def test_forward_walk_uses_signed_operands_and_stops_before_return(self):
        code = asm('cmp eax, 1', 'jge 4', 'mov ecx, 0', 'jmp 5', 'mov ecx, 1', 'ret')
        self.assertEqual([pc for pc, *_ in periods.forward(code, 0, 5, {1: (-1, 1)})], [0, 1, 2, 3])
        self.assertEqual([pc for pc, *_ in periods.forward(code, 0, 5, {1: (1, 1)})], [0, 1, 4])

    def test_forward_walk_rejects_unknown_branches_and_loops(self):
        with self.assertRaisesRegex(ValueError, 'bounds'):
            list(periods.forward(asm('nop'), 0, 1, {}))
        for ins in ('jl 3', 'jmp 0', 'jmp 5'):
            with self.subTest(ins=ins), self.assertRaises(ValueError):
                list(periods.forward(asm('cmp eax, 0', ins, 'nop', 'ret'), 0, 3, {1: (0, 0)}))


class ResultCursors(TestCase):
    def test_local_writer_matches_only_the_local_shape(self):
        self.assertEqual(cursor.sizes(results.BUILT), (41, 95, 50))
        self.assertEqual(cursor.sizes(Case(1, 1, 1, 0)), (111, 175, 50))
        self.assertEqual(cursor.sizes(Case(10, 1, 1, 0)), (107, 95, 50))

    def test_tag_tests_are_not_one_boolean(self):
        self.assertEqual(cursor.sizes(Case(1, 0, 3, 3)), (196, 0, 50))
        self.assertEqual(cursor.sizes(Case(1, 1, 3, 3)), (266, 175, 50))
        self.assertEqual(cursor.sizes(Case(1, 2, 3, 3)), (196, 175, 50))
        self.assertEqual(cursor.sizes(Case(2, 2, 3, 3)), (262, 175, 50))

    def test_counts_are_gated_and_fame_is_not_local(self):
        data = Case(2, 1, 1, 0, 1, 2, 1, 1)
        self.assertEqual(cursor.sizes(data), (111, 224, 50))
        self.assertEqual(cursor.sizes(data._replace(cmd=9)), (41, 119, 50))
        self.assertEqual(cursor.sizes(data._replace(tag=0)), (107, 0, 50))
        self.assertEqual(cursor.sizes(data._replace(gate=0, feature=0)), (111, 175, 50))
        self.assertEqual(cursor.sizes(data._replace(second=0)), (111, 216, 50))

    def test_same_lengths_can_have_different_read_positions(self):
        a = Case(2, 1, 3, 3, gate=1, feature=1, second=1)
        b = a._replace(count=2, second=0)
        self.assertEqual(cursor.sizes(a), (266, 216, 50))
        self.assertEqual(cursor.sizes(a), cursor.sizes(b))
        # A short graph for the count and B gates alone: two pairs of words vs two DWORDs.
        reads = [
            Copy(i, 0, width, 'EBP', 0, 0) for i, width in ((0, 4), (2, 2), (3, 2), (4, 1), (6, 4), (7, 4))
        ]
        edges = {0: (1,), 1: (2, 4), 2: (3,), 3: (1,), 4: (5,), 5: (6, 8), 6: (7,), 7: (8,)}
        gates = {1: ('count', ''), 5: ('second', '')}
        with patch.dict(cursor.GATES, {PRIMARY: gates}), patch.dict(cursor.END, {PRIMARY: 8}):
            self.assertEqual([r.width for r in cursor.path(a, reads, edges)], [4, 1, 4, 4])
            self.assertEqual([r.width for r in cursor.path(b, reads, edges)], [4, 2, 2, 2, 2, 1])

    def test_offsets_detect_a_shift_even_when_all_three_lengths_agree(self):
        # Collapse uninteresting runs into one width each, retaining the actual mark PCs.
        for n, b, second in ((0, 1, 435), (2, 0, 443)):
            x = Case(2, 1, 3, 3, 1, n, 1, b)
            items = [
                Copy(1, 571139, 266, 'Result', 0, 0),
                Copy(2, 571386, 136, 'Result', 0, 0),
                Copy(0x800F3B, 571463, 13, 'EBP', 0, 0),
                Copy(0x80105A, 571482, 20 + 4 * n, 'EBP', 0, 0),
                Copy(0x8011DE, 571507, 1 + 8 * b, 'EBP', 0, 0),
                Copy(0x8012D8, 571523, 38, 'Result', 0, 0),
                Copy(0x80162C, 571577, 50, 'Result', 0, 0),
            ]
            self.assertEqual(cursor.measure(x, items).offsets, (402, 415, second, 444, 482))
            with self.assertRaisesRegex(ValueError, 'positions'):
                cursor.measure(x._replace(count=2 - n, second=1 - b), items)

    def test_unread_marks_are_distinct_from_reading_a_zero(self):
        items = [
            Copy(1, 570674, 41, 'Result', 0, 0),
            Copy(2, 570766, 60, 'Result', 0, 0),
            Copy(0x7FEDDA, 570831, 1, 'EBP', 0, 0),
            Copy(0x7FEF77, 570863, 34, 'Result', 0, 0),
            Copy(0x7FEFE0, 570870, 50, 'Result', 0, 0),
        ]
        self.assertEqual(cursor.measure(results.BUILT, items).offsets, (101, None, None, 102, 136))
        short = [items[0]._replace(width=37), items[-1]]
        self.assertEqual(cursor.measure(Case(9, 0, 1, 0), short).offsets, (None, None, None, None, 37))
        with self.assertRaisesRegex(ValueError, 'repeated'):
            cursor.measure(results.BUILT, items + items[-1:])

    def test_rejects_unreviewed_command_and_negative_count_examples(self):
        for x in (Case(4, 1, 1, 0), Case(2, 1, 0, -1), Case(9, 1, 1, 0, 1, -1)):
            with self.assertRaises(ValueError):
                cursor.sizes(x)

    def test_expansion_grid_is_unique_and_does_not_vary_unread_gates(self):
        cases = list(cursor.examples())
        self.assertEqual(len(set(cases)), len(cases))
        self.assertEqual(Counter(x.fn for x in cases), {PRIMARY: 190, LOCAL: 70})
        for x in cases:
            self.assertFalse((not x.gate and x.count) or (not x.feature and x.second))
            self.assertFalse(x.fn == LOCAL and x.feature)
            self.assertFalse(x.tag == 0 and (x.gate or x.feature))

    def test_31_vs_27_is_independent_of_the_60_byte_stride(self):
        for fn, size in ((PRIMARY, 31), (LOCAL, 27)):
            rows = list(cursor.plan(fn))
            self.assertEqual([sum(w) for _, r, w in rows if r == '主'], [size] * (2 if fn == PRIMARY else 1))
            self.assertEqual(rows[-1][1:], ('4', (2,) * 5))
            self.assertEqual(sum(len(w) for _, _, w in rows), 89 if fn == PRIMARY else 67)

    def test_c_cursor_pairs_type_and_advance_including_memcpy(self):
        c = SimpleNamespace(
            lines=[
                '',
                'a = *(_WORD *)a3;',
                'Src = (char *)a3 + 2;',
                'memcpy(&dst, Src, 0xFu);',
                'Src = (char *)Src + 15;',
            ]
        )
        self.assertEqual(list(cursor.c_steps(c, 1, 3)), [(1, 2), (3, 15)])
        c.lines[1] = 'a = *(_DWORD *)a3;'
        with self.assertRaisesRegex(ValueError, 'width'):
            list(cursor.c_steps(c, 1, 3))

    def test_local_writer_first_word_and_wrong_base(self):
        c = SimpleNamespace(
            lines=['', 'v66 = Src;', 'v47 = &v67;', '*(_BYTE *)v47 = 0;', 'v47 = (char *)v47 + 1;']
        )
        self.assertEqual(list(cursor.c_steps(c, 1, 3, True)), [(1, 2), (3, 1)])
        c.lines[4] = 'v47 = (char *)Src + 1;'
        with self.assertRaisesRegex(ValueError, 'cursor at'):
            list(cursor.c_steps(c, 1, 3, True))

    def test_indexed_object_and_stack_destinations_are_distinct(self):
        code = asm(
            'imul ecx, ecx, 0x3c',
            'mov edx, dword ptr [ebp - 0x388]',
            'lea eax, [edx + ecx + 0x160]',
            'push eax',
            'call copy',
        )
        self.assertEqual(cursor.destination(PRIMARY, code, 4), ('Result', 352, 60))
        with self.assertRaisesRegex(ValueError, 'indexed base'):
            cursor.destination(LOCAL, code, 4)
        code = asm('imul eax, eax, 0x28', 'lea ecx, [ebp + eax - 0xe0]', 'push ecx', 'call copy')
        self.assertEqual(cursor.destination(PRIMARY, code, 3), ('EBP', -224, 40))
        code[0] = (0, 'imul', 'eax, eax, 0x3c')
        with self.assertRaisesRegex(ValueError, 'percentage stride'):
            cursor.destination(PRIMARY, code, 3)

    def test_nonreading_jumps_have_to_reconverge(self):
        code = asm('je 3', 'nop', 'jmp 4', 'nop', 'call copy', 'ret')
        pos = {pc: pc for pc, *_ in code}
        self.assertEqual(cursor.next_node(code, pos, {4, 5}, 0), 4)
        with self.assertRaisesRegex(ValueError, 'non-unique'):
            cursor.next_node(code, pos, {3, 4}, 0)
        with self.assertRaisesRegex(ValueError, 'early exit'):
            cursor.next_node(code, pos, {4}, 5)

    def test_no_finite_exit_or_undecoded_target_is_not_a_path(self):
        for ins in ('jmp 0', 'jmp 3', 'nop'):
            with self.subTest(ins=ins), self.assertRaises(ValueError):
                cursor.next_node(asm(ins), {0: 0}, {1}, 0)

    def test_copy_only_cycle_is_not_a_counted_loop(self):
        read = Copy(1, 0, 2, 'Result', 1258, 0)
        with self.assertRaisesRegex(ValueError, 'ungated'):
            cursor.path(results.BUILT, [read], {1: (1,)})

    def test_small_graph_expands_loops_and_keeps_the_other_arm_exclusive(self):
        # Make the branch instructions determine the successors. No precomputed path lengths.
        code = asm(
            'call copy',
            'cmp eax, 1',
            'jne 5',
            'call copy',
            'jmp 6',
            'call copy',
            'cmp ecx, edx',
            'jge 10',
            'call copy',
            'jmp 6',
            'ret',
        )
        c = SimpleNamespace(asm=lambda _: code)
        reads = [Copy(i, 0, 2, 'Result', 0, 0) for i in (0, 3, 5, 8)]
        gates = {2: ('non1', 'cmp eax, 1'), 7: ('home', 'cmp ecx, edx')}
        with patch.dict(cursor.GATES, {PRIMARY: gates}), patch.dict(cursor.END, {PRIMARY: 10}):
            edges = cursor.graph(c, PRIMARY, reads)
            self.assertEqual([r.pc for r in cursor.path(Case(1, 1, 2, 0), reads, edges)], [0, 3, 8, 8])
            self.assertEqual([r.pc for r in cursor.path(Case(1, 2, 0, 0), reads, edges)], [0, 5])
            with self.assertRaisesRegex(ValueError, 'bound'):
                cursor.path(Case(1, 1, 10, 0), reads, edges)
            code[2] = (2, 'jne', '13')
            with self.assertRaisesRegex(ValueError, 'edge'):
                cursor.graph(c, PRIMARY, reads)
            code[2] = (2, 'je', '5')
            with self.assertRaisesRegex(ValueError, 'gate'):
                cursor.graph(c, PRIMARY, reads)


class ResultDisplay(TestCase):
    def test_v41_ex_gate_is_equality_not_truthiness(self):
        for marker, variant in ((0, 1), (1, 0), (1, 2), (2, 1)):
            self.assertEqual(result_ui.panels(marker, variant, 2, 1, 1), (result_ui.FULL,))
        self.assertEqual(result_ui.panels(1, 1, 2, 1, 0), (result_ui.TWO,))
        self.assertEqual(result_ui.panels(1, 1, 2, 1, 2), (result_ui.FAME, result_ui.COUNT))

    def test_halftime_load_is_court_sensitive_only_on_one_branch(self):
        self.assertEqual(result_ui.panels(1, 1, 1, 0, 1), (result_ui.HALF,))
        self.assertEqual(result_ui.panels(0, 1, 1, 0, 1), (result_ui.BASE,))
        self.assertEqual(result_ui.panels(1, 0, 2, 0, 0), (result_ui.HALF,))

    def test_wait_checks_old_accumulator_not_new(self):
        self.assertEqual(result_ui.wait_step(6.75, 0.5), (7.25, False))
        self.assertEqual(result_ui.wait_step(7, 0.5), (0, True))

    def test_result_digit_groups_can_address_different_slots(self):
        self.assertEqual(result_ui.score_tiles(9, True), (0, 9))
        self.assertEqual(result_ui.score_tiles(9, False), (10, None, None))
        self.assertEqual(result_ui.score_tiles(-112, False), (None, 2, 3))
        self.assertEqual(result_ui.score_tiles(100, False), (1, None, None))

    def test_countdown_enable_compares_before_adding_one(self):
        self.assertEqual(result_ui.countdown(11, 5), ((0, 8), False, False))
        self.assertEqual(result_ui.countdown(11, 5.25), ((0, 7), True, False))
        self.assertEqual(result_ui.countdown(11, 0.25), ((2, 2), False, False))

    def test_timeout_is_strict_and_not_conditioned_on_finding_countdown(self):
        self.assertEqual(result_ui.countdown(11, 11), ((0, 2), True, False))
        self.assertEqual(result_ui.countdown(11, 11.25, has_control=False), (None, False, True))
        self.assertEqual(result_ui.countdown(11, 11.25, restricted=True), ((0, 2), False, True))
        self.assertEqual(result_ui.countdown(11, 11.25, latched=True), ((0, 2), False, False))

    def test_rank_bonus_includes_ties_but_never_both_offsets(self):
        ranks = [-1] * 6 + [1, 1, 2, 4]
        self.assertEqual(records.rank_tile(1, ranks, True), 16)
        self.assertEqual(records.rank_tile(2, ranks, True), 10)
        self.assertEqual(records.rank_tile(-1, ranks, False), 0)
        self.assertEqual(records.rank_tile(7, [7] * 10, False), 8)

    def test_c_stat_halfword_matches_the_byte_expression(self):
        self.assertEqual(records.c_word('SHIWORD(v30[15 * i + 98]),'), 394)
        self.assertEqual(records.c_word('SLOWORD(v30[15 * i + 99]),'), 396)
        self.assertEqual(records.c_word('*(__int16 *)(this + 60 * i + 394),'), 394)
        with self.assertRaisesRegex(ValueError, 'expression'):
            records.c_word('SLOWORD(v30[16 * i + 99]),')

    def test_stack_word_order_uses_one_row_only(self):
        code = []
        for off in (404, 394, 400, 402, 396, 398):
            code.extend(
                [
                    'mov ecx, dword ptr [ebp - 0x10]',
                    'imul ecx, ecx, 0x3c',
                    'mov edx, dword ptr [ebp - 0x24]',
                    f'movsx eax, word ptr [edx + ecx + {off:#x}]',
                    'push eax',
                ]
            )
        code.extend(['mov ecx, dword ptr [ebp - 0x24]', 'call record'])
        index, src = records.pushed(asm(*code), 31)
        self.assertEqual(index, -16)
        self.assertEqual([off for _, off in src], [398, 396, 402, 400, 394, 404])
        code[5] = 'mov ecx, dword ptr [ebp - 0x14]'
        with self.assertRaisesRegex(ValueError, 'stride'):
            records.pushed(asm(*code), 31)

    def test_personal_args_stop_at_a_branch(self):
        prefix = ['push -1'] * 4 + [
            'mov ecx, dword ptr [ebp - 0x9c]',
            'mov edx, dword ptr [ecx + 0x63c]',
            'push edx',
        ]
        self.assertEqual(records.personal_args(asm(*prefix), 7), (1596, -1, -1, -1, -1))
        prefix[2] = 'je 5'
        with self.assertRaisesRegex(ValueError, 'short'):
            records.personal_args(asm(*prefix), 7)

    def test_missing_personal_digits_and_no_write_are_not_the_same(self):
        self.assertEqual(records.record_digits((-1, 0, 9, 10, 25), 37), (None, 1, None, 10, 2, 1, 4, 6, 0, 0))
        self.assertEqual(records.record_digits((12, -1, -1, -1, -1), 99), (0,) * 8 + (2, 3))
        with self.assertRaisesRegex(ValueError, 'example'):
            records.record_digits((12, 100, 0, 0, 0), 0)

    def test_eighth_rate_reuses_converted_fifth_slot(self):
        data = results.display_group(75, (10, 0, 0, 0, 10, 0, 0, 10), 3)
        self.assertEqual(data, (75, 7, 0, 0, 0, 14, 0, 0, 3, 99))
        self.assertEqual(values.acquisition(data), ('75', '0', '7', '0', '0', '0', '14', '0', '99'))

    def test_add_before_second_truncation_and_total_clamp(self):
        data = results.display_group(50, (0, 0, 0, 0, 20, 0, 0, -3), 0)
        self.assertEqual((data[5], data[9]), (8, 58))
        self.assertEqual(results.display_group(4, (0,) * 8, -5)[8:], (-5, 0))
        with self.assertRaisesRegex(ValueError, 'rate count'):
            results.display_group(1, (0,) * 7, 0)

    def test_acquisition_low_word_and_selection_order(self):
        self.assertEqual(
            values.acquisition([65535, 2, 3, 4, 5, 6, 7, 32768, 8, 65537]),
            ('', '-32768', '2', '3', '4', '5', '6', '7', '1'),
        )

    def test_gain_prefix_and_zero_digits(self):
        self.assertEqual(values.gain_digits(0), (0,) * 6)
        self.assertEqual(values.gain_digits(105), (0, 0, 11, 2, 1, 6))
        self.assertEqual(values.gain_digits(10001), (11, 2, 1, 1, 1, 2))
        with self.assertRaises(ValueError):
            values.gain_digits(-1)

    def test_text_lookup_preserves_raw_spaces_and_line_not_filtered_index(self):
        sc = Scan(lambda *_: None)
        sc.tabular('text_data', 'text.txt', b'Key\tLabel\r\n\r\nT_1\tword \r\nT_2\t +%d\r\nT_3\tA\tB\r\n')
        self.assertEqual(sc.strings['T_1'], [(3, 'word')])
        self.assertEqual(values.text_field(sc, 'T_1'), (3, 'word '))
        self.assertEqual(values.text_field(sc, 'T_2'), (4, ' +%d'))
        sc.txt['text.txt'].append(['T_2', ' +%d'])
        for key in ('T_2', 'T_3', 'missing'):
            with self.assertRaisesRegex(ValueError, 'unique'):
                values.text_field(sc, key)
        sc.txt['text.txt'][0][1] = 'other'
        with self.assertRaisesRegex(ValueError, 'disagreement'):
            values.text_field(sc, 'T_1')

    def test_textgroup_pair_is_not_removed_for_zero_extent(self):
        rects = ['78 0 0 0' if i % 6 == 5 else '5 6 44 12' for i in range(30)]
        pairs = ''.join(f'<content/><rect>{rect}</rect>' for rect in rects)
        node = fromstring(
            f'<textgroup><id>textgroup_awayteam_record</id><target><child>{pairs}</child></target></textgroup>'
        )
        self.assertEqual(values.text_targets(node), rects)
        targets = list(enumerate(rects))
        self.assertEqual(result_ui.zero_size_targets(result_ui.FAME, node, targets), '5,11,17,23,29')
        with self.assertRaisesRegex(ValueError, 'sizes'):
            result_ui.zero_size_targets(result_ui.HALF, node, targets)
        group = node.find('target/child')
        group[0], group[1] = group[1], group[0]
        with self.assertRaisesRegex(ValueError, 'pairs'):
            values.text_targets(node)
        del group[0]
        with self.assertRaisesRegex(ValueError, 'pairs'):
            values.text_targets(node)

    def test_comparison_uses_dash_for_zero_only_after_first_row(self):
        formats = ('%d', ' +%d', ' -')
        self.assertEqual([values.comparison(0, v, formats) for v in (-5, 0, 5)], ['-5', '0', '5'])
        self.assertEqual([values.comparison(2, v, formats) for v in (-5, 0, 5)], ['-5', ' -', ' +5'])
        with self.assertRaisesRegex(ValueError, 'example'):
            values.comparison(4, 0, formats)
