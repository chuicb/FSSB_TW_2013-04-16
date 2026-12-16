"""Small offline counterexamples for selection, creation, preview and item-name joins."""

from collections import Counter
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import patch
from xml.etree.ElementTree import fromstring

import catalog
import creation_cards as cards
import creation_forms as forms
import creation_gates as gates
import creation_hair as hair
import creation_list as listing
import creation_menu as menu
import creation_normal as normal
import creation_options as options
import creation_pc as pc
import creation_preview as preview
import creation_results as results
import creation_roster as roster
import creation_slots as slots
import creation_ui as ui
import showroom
from assets import INVERT, Scan
from outfits import Part


class Channel(TestCase):
    def test_nonzero_first_stops_before_index(self):
        self.assertEqual(roster.size(1, None, None), 4)

    def test_fourth_tests_equality_not_signed_less_than(self):
        self.assertEqual([roster.size(0, k, 2) for k in (-1, 0, 1, 2, 3)], [16, 91, 91, 16, 16])

    def test_item_pair_has_only_one_read(self):
        self.assertEqual(roster.size(0, 0, 0), 83)
        self.assertEqual(roster.size(0, 1, 4), 99)
        self.assertEqual(roster.size(0, 1, 9), 119)
        with self.assertRaises(ValueError):
            roster.size(0, 1, -1)

    def test_detail_miss_is_not_the_placeholder_branch(self):
        self.assertEqual(roster.actor(1, False), ('', None, None))
        self.assertEqual(roster.actor(1, True), ('6159E9', 0, 1))
        self.assertEqual(roster.actor(2, True), ('615C0A', 1, 2))

    def test_only_three_preserves_the_other_marker(self):
        self.assertEqual([roster.actor(v, False)[2] for v in (3, 4, 17)], [3, 2, 2])

    def test_fill_asks_previous_before_next(self):
        self.assertEqual(roster.fill(6, 1), (1, 6, 2))
        self.assertEqual(roster.fill(6, 6), (6, 5, 1))
        self.assertEqual(roster.fill(2, 2), (2, 1))
        self.assertEqual(roster.fill(1, 1), (1,))

    def test_small_windows_are_not_circular(self):
        self.assertEqual(roster.window(1, 1), (1, -1, -1))
        self.assertEqual(roster.window(2, 1), (1, 0, 2))
        self.assertEqual(roster.window(2, 2), (2, 1, 3))
        self.assertEqual(roster.window(3, 3), (3, 2, 1))

    def test_query_two_steps_rotate_one(self):
        start = roster.fill(4, 1)
        self.assertEqual(start, (1, 4, 2))
        self.assertEqual(roster.turn(4, 1, start, 1), (3, 2, 4))
        self.assertEqual(roster.turn(4, 1, start, 2), (3, 2, 2))
        self.assertEqual(roster.turn(5, 1, (1, 5, 2), 2), (3, 2, 2))
        self.assertEqual(roster.turn(5, 1, (1, 5, 2), 1), (4, 3, 5))

    def test_queried_zero_is_not_no_query(self):
        self.assertEqual(roster.turn(6, 5, (4, 5, 6), 2), (1, 0, 6))
        self.assertEqual(roster.turn(3, 2, (1, 2, 3), 2), (1, None, 3))

    def test_busy_and_too_few_are_early_returns(self):
        self.assertIsNone(roster.turn(4, 1, (1,), 2))
        self.assertIsNone(roster.turn(4, 1, (1, 2), 1, busy=True))

    def test_direction_zero_keeps_center_and_checks_only_one_step(self):
        self.assertEqual(roster.turn(5, 1, (1, 2), 0), (5, 4, 1))
        self.assertEqual(roster.turn(5, 1, (5, 1), 0), (2, 1, 1))

    def test_thresholds_are_inclusive(self):
        self.assertEqual(
            [gates.update(n) for n in (15, 16, 26, 27, 40, 41)],
            [(0, 0, 0), (1, 0, 0), (1, 0, 0), (1, 1, 0), (1, 1, 0), (1, 1, 1)],
        )

    def test_lower_input_is_not_a_clear(self):
        self.assertEqual(gates.update(0, (1, 1, 0)), (1, 1, 0))
        self.assertEqual(gates.update(16, (0, 0, 1)), (1, 0, 1))

    def test_ordinary_requires_exact_one_and_positive_count(self):
        for flag, count in ((0, 1), (2, 1), (1, 0), (1, -1)):
            self.assertIsNone(gates.direct(flag, count, 1, (2,), 5))

    def test_vector_index_is_one_based_and_range_is_not_the_count_guard(self):
        self.assertEqual([gates.direct(1, 1, i, (3, 2, 1), 6) for i in range(5)], [6, 5, 1, 6, 6])

    def test_two_comparisons_may_share_a_mode_but_not_a_default(self):
        asm = [
            (0x6218D8, 'test', 'edx, edx'),
            (0x6218DF, 'mov', 'dword ptr [eax + 0x468], 1'),
            (0x621928, 'cmp', 'edx, 3'),
            (0x621931, 'cmp', 'edx, 4'),
            (0x621939, 'mov', 'dword ptr [eax + 0x468], 3'),
        ]
        self.assertEqual(
            [(v, m) for v, _, m, _ in gates.mode_sites(SimpleNamespace(asm=lambda _: asm))],
            [(0, 1), (3, 3), (4, 3)],
        )


class Routing(TestCase):
    def test_normal_and_special_groups_are_not_layer_numbers(self):
        self.assertEqual(menu.destination(0), (8, 9, 2))
        self.assertEqual(menu.destination(6), (8, 9, 2))
        self.assertEqual(menu.destination(11), (8, 9, 5))
        self.assertEqual(menu.destination(10), (10, 11, None))
        with self.assertRaises(ValueError):
            menu.destination(13)

    def test_confirmation_two_is_not_channel_two(self):
        self.assertEqual(menu.CONFIRM[2], (8, 3, 1))
        self.assertEqual(menu.destination(2), (10, 11, None))
        self.assertEqual(menu.CONFIRM[15], (10, None, 1))

    def test_only_two_middle_slots_swap(self):
        self.assertEqual(list(map(menu.normal_slot, range(4))), [0, 2, 1, 3])
        with self.assertRaises(ValueError):
            menu.normal_slot(-1)

    def test_defaults_are_not_all_one_page(self):
        self.assertEqual(normal.defaults(5), normal.defaults(6))
        self.assertEqual(normal.defaults(5), (1, 8, 180, 70, 170, 180, 0))
        self.assertEqual(normal.defaults(4), (2, 2, 180, 70, 170, 190, 0))

    def test_switching_type_looks_at_the_destination(self):
        self.assertEqual(normal.change_type(1, 5, 1), (2, 1))
        self.assertEqual(normal.change_type(4, 5, -1), (3, 1))
        self.assertEqual(normal.change_type(3, 5, 1), (4, 5))
        self.assertEqual(normal.change_type(5, 5, 1), (1, 5))
        self.assertEqual(normal.change_type(1, 5, -1), (5, 5))
        self.assertEqual(normal.change_type(1, 8, 1), (2, 8))

    def test_flag_predicates_differ(self):
        self.assertEqual(normal.bounds(6, 2, 2), (0, 6))
        self.assertEqual(normal.bounds(1, 2, -1), (1, 5))
        self.assertEqual(normal.bounds(1, 1, 0), (1, 7))

    def test_left_before_zero_is_adjacent_field_not_last_skin(self):
        self.assertEqual(normal.change_skin(0, -1, 1, 1, 1), (-1, 408, None, 7, 7))
        self.assertEqual(normal.change_skin(0, -1, 1, 1, 1, 88), (-1, 408, 88, 7, 7))

    def test_right_after_last_uses_written_cursor(self):
        self.assertEqual(normal.change_skin(7, 1, 1, 1, 1), (8, 444, 8, 0, 0))

    def test_right_after_lower_cap_keeps_early_value(self):
        self.assertEqual(normal.change_skin(5, 1, 1, 0, 0), (6, 436, 8, 1, 1))
        self.assertEqual(normal.change_skin(5, 1, 5, 0, 0), (6, 436, 8, 6, 8))

    def test_disallowed_current_only_checks_direction_of_travel(self):
        self.assertEqual(normal.change_skin(7, -1, 1, 0, 0), (6, 436, 8, 6, 8))
        self.assertEqual(normal.change_skin(1, -1, 1, 0, 0), (0, 412, 0, 5, 6))

    def test_height_only_proposes_a_different_value(self):
        self.assertIsNone(normal.height(170, -1, 170, 180))
        self.assertIsNone(normal.height(180, 1, 170, 180))
        self.assertEqual(normal.height(180, -1, 170, 180), 179)
        self.assertEqual(normal.height(191, -1, 170, 180), 190)

    def test_style_is_not_modulo_zero(self):
        self.assertEqual(normal.roll(0, -1, 0), -1)
        self.assertEqual(normal.roll(0, 1, 0), 0)
        self.assertEqual(normal.roll(2, 1, 3), 0)
        self.assertEqual(normal.roll(0, -1, 3), 2)


class CardsAndChoices(TestCase):
    def test_wire_stride_differs_from_storage_and_transfer(self):
        self.assertEqual(
            [(sum(w for w, _ in spec), stride) for _, _, stride, spec in listing.ROWS.values()],
            [(39, 40), (54, 56)],
        )
        self.assertEqual(sum(v[0] for v in listing.TRANSFER), 161)

    def test_message_on_click_does_not_replace_query(self):
        self.assertEqual(listing.decide(1, False), (True, True, True, 'T_INFO_CHANGE_CHARACTER_02'))
        self.assertEqual(listing.decide(1, True), (True, False, False, 'T_INFO_CHANGE_CHARACTER_02'))

    def test_status_two_is_not_an_ordinary_false_choice(self):
        self.assertEqual(listing.decide(2, False), (False, False, False, 'Position Error'))
        self.assertEqual(listing.decide(255, False), (False, True, True, '11'))
        with self.assertRaises(ValueError):
            listing.decide(256, True)

    def test_group_fifteen_skips_two_but_not_one(self):
        self.assertEqual(listing.first(15, [2, 1, 0]), 1)
        self.assertEqual(listing.first(1, [2, 1, 0]), 0)
        self.assertEqual(listing.first(15, [3, 2, 1]), 0)

    def test_group_fifteen_can_skip_all(self):
        self.assertIsNone(listing.first(15, [2, 2]))
        self.assertEqual(listing.first(5, [2, 2], 1), 1)

    def test_scrolling_may_query_same_absolute_card(self):
        self.assertEqual(listing.shift(3, 7, 1, 1, 1), (2, 0, True))
        self.assertEqual(listing.shift(3, 7, 1, 1, -1), (0, 2, True))

    def test_scroll_catches_selection_at_window_edge(self):
        self.assertEqual(listing.shift(3, 7, 1, 0, 1), (2, 0, True))
        self.assertEqual(listing.shift(5, 7, 1, 4, -1), (0, 4, True))

    def test_scrolling_stops_at_bounds(self):
        self.assertEqual(listing.shift(3, 7, 4, 0, 1), (4, 0, False))
        self.assertEqual(listing.shift(5, 2, 0, 1, 1), (0, 1, False))
        with self.assertRaises(ValueError):
            listing.shift(5, 2, 0, 2, 1)

    def test_two_teams_only_have_one_neighbor(self):
        self.assertEqual(listing.neighbors(0, 1), (None, None))
        self.assertEqual(listing.neighbors(1, 2), (None, 0))
        self.assertEqual(listing.neighbors(0, 3), (2, 1))

    def test_slot_picture_overrides_level_and_hide(self):
        self.assertEqual(cards.art('a', 9, 2, True, True, 6), ('a_button_disable.bml', 'slot6_disable.bml'))

    def test_card_styles_follow_selection_not_status_one(self):
        self.assertEqual(cards.art('a', 9, 1, True, False, 0), ('a_button_enable.bml', 'a_lv_9_enable.bml'))
        self.assertEqual(cards.art('a', 9, 0, False, True, 0), ('a_button_disable.bml', ''))

    def test_only_info_changes_for_group_fifteen(self):
        self.assertEqual(cards.description('z', 15), ('z_description.bml', 'changeavatar_info.bml'))
        self.assertEqual(cards.description('z', 1), ('z_description.bml', 'z_info.bml'))

    def test_level_files_witness_a_stem_not_an_entire_product(self):
        sc = SimpleNamespace(
            interfaces=[
                'p/one_lv_4_enable.bml',
                'p/one_lv_4_disable.bml',
                'p/one_lv_1_disable.bml',
                'p/two_button_enable.bml',
                'q/two_lv_1_enable.bml',
            ],
            txt={'special_text.txt': [('Two', '乙'), ('One', '甲')]},
        )
        with patch.object(cards, 'face_settings', return_value=({2: 'Two', 9: 'One'}, {})):
            self.assertEqual(list(cards.join(sc, {'p'})), [('p', 9, 'One', (3, '甲'), [1, 4])])

    def test_only_exact_ones_are_accepted_positions(self):
        self.assertEqual(options.positions(1, (1, 2, 1), 4), (0, 2))
        self.assertEqual(options.positions(1, (0, 0, 0), 4), ())
        self.assertEqual(options.positions(15, (1, 1, 1), 4), (4,))

    def test_position_must_be_present_before_stepping(self):
        self.assertIsNone(options.position_step((0, 2), 1, 1))
        self.assertIsNone(options.position_step((2,), 2, 1))
        self.assertEqual(options.position_step((0, 2), 2, 1), 0)
        self.assertEqual(options.position_step((0, 2), 0, -1), 2)

    def test_opposite_exact_one_setter_tests(self):
        self.assertEqual(options.option_args(1, 1), (0, 1))
        self.assertEqual(options.option_args(2, 2), (1, 0))
        self.assertEqual(options.option_args(0, 0), (1, 0))


def panel(keys):
    return fromstring(
        '<root><version>1.0</version><type>Component</type>'
        + ''.join(f'<button><id>{k}</id><type>normal</type><source/><target/></button>' for k in keys)
        + '<textinput><id>textinput_charid</id><type>normal</type><source/>'
        '<target><maxchar>12</maxchar></target></textinput></root>'
    )


def click_client(layer, lines, operations):
    fn = ui.SCREENS[layer][0]
    code = [(i, *op.split(' ', 1)) for i, op in enumerate(operations)]
    return SimpleNamespace(line={fn: 1}, stops={fn: len(lines) + 1}, lines=['', *lines], asm=lambda _: code)


class Widgets(TestCase):
    def test_duplicate_ids_do_not_silently_replace_each_other(self):
        with self.assertRaisesRegex(ValueError, 'duplicate'):
            ui.controls(SimpleNamespace(interfaces={'p': panel(['aa', 'aa'])}), 'p')

    @patch.object(ui, 'literal', lambda _, s: s)
    def test_two_tests_on_one_line_and_pe_order(self):
        lines = ['strcmp(Str1, "abc") || strncmp(Str1, "ab", 2)', 'strcmp(Str1, "last")']
        code = [
            'push last',
            'mov ecx, eax',
            'push ecx',
            'call 0xfe0dc6',
            'push abc',
            'mov ecx, eax',
            'push ecx',
            'call 0xfe0dc6',
            'push 0x2',
            'push ab',
            'mov ecx, eax',
            'push ecx',
            'call 0xfe0e86',
        ]
        out = ui.clicks(click_client(1, lines, code), 1)
        self.assertEqual(
            [(s.name, s.line, s.prefix) for s in out], [('last', 2, False), ('abc', 1, False), ('ab', 1, True)]
        )

    @patch.object(ui, 'literal', lambda _, s: s)
    def test_strlen_must_use_same_literal_as_prefix(self):
        lines = ['strncmp(Str1, "key", strlen("key"))']
        code = [
            'push key',
            'call 0xfe0cac',
            'add esp, 4',
            'push eax',
            'push key',
            'mov ecx, eax',
            'push ecx',
            'call 0xfe0e86',
        ]
        self.assertTrue(ui.clicks(click_client(1, lines, code), 1)[0].prefix)
        code[0] = 'push other'
        with self.assertRaisesRegex(ValueError, 'prefix length'):
            ui.clicks(click_client(1, lines, code), 1)

    @patch.object(ui, 'literal', lambda _, s: s)
    def test_repeat_preserves_line_but_not_unique_button(self):
        c = click_client(
            1, ['strcmp(Str1, "same")'] * 2, ['push same', 'mov ecx, eax', 'push ecx', 'call 0xfe0dc6'] * 2
        )
        self.assertEqual([s.line for s in ui.clicks(c, 1)], [1, 2])
        with self.assertRaisesRegex(ValueError, 'repeated button'):
            ui.buttons(c, 1)

    @patch.object(options, 'literal', lambda _, s: s)
    @patch.object(ui, 'literal', lambda _, s: s)
    def test_widget_setter_and_click_are_independent(self):
        # Both XML and the comparison function deliberately omit different pairs.
        def arrows(names):
            return [ui.TOP + name + '_' + d for name in names.split() for d in ('left', 'right')]

        keys = arrows('charactertype position skincolor height style') + [ui.TOP + 'create']
        names = arrows('position height style propensity') + [ui.TOP + 'create']
        sc = SimpleNamespace(interfaces={'a': panel(keys), 'b': panel(list(reversed(keys)))})
        c = click_client(
            11,
            [f'strcmp(Str1, "{key}")' for key in names],
            [op for key in names for op in (f'push {key}', 'mov ecx, eax', 'push ecx', 'call 0xfe0dc6')],
        )
        setters = []
        for name, yes, no in [
            ('charactertype', 0, 0),
            ('skincolor', 0, 0),
            ('skincolor', 0, 0),
            ('position', 1, 0),
            ('height', 1, 0),
            ('style', 0, 1),
            ('propensity', 1, 0),
        ]:
            for arg in (yes, no):
                for key in arrows(name):
                    setters.extend([f'push {arg}', f'push {key}', 'mov ecx, eax', 'call 0x5e9630'])
        other = c.asm
        c.asm = lambda f: (
            [(i, *op.split(' ', 1)) for i, op in enumerate(setters)] if f == 0x677CB0 else other(f)
        )
        data = []
        lines = options.panel_rows(c, sc, ['a', 'b'], lambda *r: data.append(r))
        cells = [[s.strip() for s in line.split('|')[1:-1]] for line in lines[-7:]]
        self.assertEqual([int(r[4]) for r in cells], [4, 4, 4, 4, 4, 4, 0])
        self.assertEqual([int(r[5]) for r in cells], [0, 0, 0, 2, 2, 2, 2])
        self.assertEqual(len(data), 28)
        self.assertEqual({r[4] for r in data if 'skincolor' in r[3]}, {196, 200})
        for r in data:
            self.assertEqual(r[2] is None, 'propensity' in r[3])
            self.assertEqual(r[-2] is None, 'charactertype' in r[3] or 'skincolor' in r[3])


class Forms(TestCase):
    def test_empty_short_and_long_are_separate(self):
        self.assertEqual(
            [forms.name_guard(n) for n in (0, 1, 3, 4, 12, 13, 14, 15)],
            [forms.EMPTY, forms.SHORT, forms.SHORT, '', '', '', '', forms.LONG],
        )
        with self.assertRaises(ValueError):
            forms.name_guard(-1)

    def test_byte_count_not_characters(self):
        name = '創角'
        self.assertEqual(forms.name_guard(len(name)), forms.SHORT)
        self.assertEqual(forms.name_guard(len(name.encode('big5'))), '')

    def test_group_six_does_not_map_item(self):
        self.assertEqual(forms.normal_slot(6, 200001, 77), 77)
        self.assertEqual(
            [forms.normal_slot(2, i, 77) for i in (200000, 200001, 3910121, 3911041, 8)],
            [300, 307, 302, 308, 300],
        )

    def test_field_59_is_page_dependent(self):
        self.assertEqual([forms.normal_mode(p) for p in (1, 2, 3, 4, 5, 6)], [0, 0, 0, 2, 1, 1])

    def test_change_waits_for_confirmation(self):
        self.assertEqual(forms.special_path(15, 1, 0, None), (0, '30:14'))
        self.assertEqual(forms.special_path(15, 0, 1, False), (1, 'T_INFO_CHANGE_CHARACTER_08'))
        self.assertEqual(forms.special_path(15, 0, 0, True), (0, '8043:6'))
        self.assertEqual(forms.special_path(15, 1, 1, True), (1, '6201'))

    def test_non_change_can_clear_the_guard(self):
        self.assertEqual(forms.special_path(1, 0, 1, None), (1, '6201'))
        self.assertEqual(forms.special_path(1, 1, 1, None), (0, '8043:2'))

    def test_tail_is_not_selected_by_group(self):
        self.assertEqual(forms.special_tail(15, 1, 13, 24), (3, -1, 13, 24))
        self.assertEqual(forms.special_tail(4, 1, 13, 24), (2, 24, 13, -1))
        self.assertEqual(forms.special_tail(3, 1, 13, 24), (4, 24, 13, -1))
        self.assertEqual(forms.special_tail(3, 2, 13, 24), (1, 24, 13, -1))


class Replies(TestCase):
    def test_three_and_six_are_not_special_retries(self):
        for first in (3, 6):
            self.assertEqual(results.branch(11, first), '結果')
            self.assertEqual(results.size(11, first), 8)
            self.assertEqual(results.size(9, first), 4)

    def test_same_first_different_meaning(self):
        self.assertEqual(results.size(9, 0), 128)
        self.assertEqual(results.size(11, 0), 104)
        self.assertEqual(results.size(11, 4), 104)
        self.assertEqual(results.size(9, 4), 4)
        self.assertEqual(results.branch(9, 5), '項數')
        self.assertEqual(results.branch(11, 5), '結果')

    def test_preview_counts_and_result_extra_are_not_global(self):
        self.assertEqual(results.size(9, 1, 2, event=True), 32)
        self.assertEqual(results.size(11, 1, 2), 28)
        self.assertEqual(results.size(9, 2, 2, True), 16)
        self.assertEqual(results.size(11, 2, 2), 8)
        with self.assertRaises(ValueError):
            results.size(9, 1, -1)

    def test_result_eleven_both_leave_but_only_special_restores(self):
        self.assertEqual(results.effect(9, 11), (1, 0, '', ''))
        self.assertEqual(results.effect(11, 11), (1, 1, '', ''))

    def test_result_one_is_opposite(self):
        self.assertEqual(results.effect(9, 1)[:2], (1, 1))
        self.assertEqual(results.effect(11, 1)[:2], (1, 0))
        self.assertEqual(results.effect(11, 2), (1, 0, '7(2)', ''))

    def test_grouped_errors_route_differently(self):
        for status in (-2, -5, -7):
            self.assertEqual(results.effect(9, status), (1, 1, '14(2)', 'T_MSG_CHAR_031'))
            self.assertEqual(results.effect(11, status), (0, 1, '', 'T_MSG_CHAR_013'))

    def test_extra_errors_and_unmatched_values(self):
        self.assertEqual(results.effect(9, -12), (0, 0, '', ''))
        self.assertEqual(results.effect(11, -12), (0, 1, '', 'T_MSG_ITEM_097'))
        self.assertEqual(results.effect(11, 99), (0, 1, '', ''))


class PCBang(TestCase):
    def test_nested_row_not_the_first_row_children(self):
        rows = [(2, 15, [6]), (1, 16, [0, 2])]
        self.assertEqual(pc.choose(rows, 1), (15, (1, 3)))
        self.assertEqual(pc.choose(rows, 2), (16, (7,)))

    def test_zero_cannot_index_last(self):
        with self.assertRaises(ValueError):
            pc.choose([(1, 16, [])], 0)
        with self.assertRaises(ValueError):
            pc.choose([(0, 16, [])], 1)

    def test_nested_byte_count_not_memory_stride(self):
        self.assertEqual(pc.size(2, [1, 3]), 72)
        self.assertEqual(pc.size(0, []), 24)
        self.assertEqual(pc.size(0, [0]), 36)
        with self.assertRaises(ValueError):
            pc.size(1, [-1])

    def test_upper_length_only_in_other_guards(self):
        self.assertEqual([pc.name_guard(n) for n in (0, 3, 4, 15)], [forms.EMPTY, forms.SHORT, '', ''])
        self.assertNotEqual(forms.name_guard(15), pc.name_guard(15))


class Preview(TestCase):
    def test_fallback_only_when_no_type_zero_row(self):
        values = {(4, 1): [preview.Option(1, 'other')], (5, 0): [preview.Option(2, 'absent')]}
        self.assertEqual(preview.candidates(values, 4), ((None, 'SHOWROOM_1'),))
        self.assertEqual(preview.candidates(values, 5), ((2, 'absent'),))

    def test_repeated_candidates_keep_multiplicity_and_source_positions(self):
        root = fromstring(
            '<root>'
            + ''.join(f'<row><Face>9</Face><Type>{i}</Type><MotionName>X</MotionName></row>' for i in (0, 2, 0))
            + '</root>'
        )
        sc = SimpleNamespace(game_config={'specialcharacter_info/charactermotion.bml': root})
        self.assertEqual(preview.candidates(preview.options(sc), 9), ((1, 'X'), (3, 'X')))

    def test_type_lookup_stops_at_first_binding(self):
        entries = [(2, 1), (3, 1), (2, 7)]
        self.assertEqual(showroom.first_binding(entries, 2), 1)
        self.assertIsNone(showroom.first_binding(entries, 1))

    def test_last_group_can_hide_an_earlier_hit(self):
        hit = SimpleNamespace(name='A')
        self.assertIsNone(showroom.active([(5, [hit]), (5, []), (9, [hit])], 5, 'A'))

    def test_last_exact_name_inside_last_group(self):
        first = SimpleNamespace(name='A')
        last = SimpleNamespace(name='A')
        group = [first, last, SimpleNamespace(name='a'), SimpleNamespace(name='A ')]
        self.assertIs(showroom.active([(3, group)], 3, 'A'), last)
        self.assertIsNone(showroom.active([(3, group)], 1, 'A'))

    def test_missing_script_path_is_not_rewritten_to_female_bank(self):
        markup = (
            '<root>'
            + ''.join(
                f'<character type="{i}"><animation><pack> SAP\\A.sap </pack></animation></character>'
                for i in range(1, 6)
            )
            + '</root>'
        )
        sc = Scan(None, gameplay=True)
        payload = markup.encode('ascii').translate(INVERT)
        sc.markup('script', 'char_type_anim.bml', payload)
        sc.markup('script', 'other.bml', payload)
        self.assertEqual(set(sc.game_config), {showroom.SCRIPT})
        sc.timelines['sap_f/a.sap'] = 1
        self.assertEqual(list(showroom.scripts(sc))[-1], (5, ' SAP\\A.sap ', 'sap/a.sap', 0))

    def test_binding_split(self):
        self.assertEqual(list(map(showroom.destination, range(1, 6))), [188, 188, 188, 192, 192])
        with self.assertRaises(ValueError):
            showroom.destination(0)

    def test_append_destination_is_not_inferred_from_filename(self):
        def decode(offset):
            seq = [
                (10, 'call', '0xb7c2d0'),
                (11, 'mov', 'eax, dword ptr [ebp - 0x46a4]'),
                (12, 'mov', f'edx, dword ptr [eax + {offset:#x}]'),
                (13, 'push', 'edx'),
                (14, 'call', '0xb7c490'),
            ]
            return SimpleNamespace(asm=lambda _: [(i, 'nop', '') for i in range(10)] + seq)

        for flag, offset in [('11B69C0', 192), ('11B6A4C', 192), ('11B6A54', 188)]:
            key = (flag, 'F', True)
            with patch.object(showroom, 'SITES', {key: (10, 14)}):
                self.assertEqual(showroom.targets(decode(offset))[key], (10, 14, 12, offset))
                with self.assertRaises(ValueError):
                    showroom.targets(decode(380 - offset))


class Appearance(TestCase):
    def test_lobby_slot_one_is_nonzero_not_equals_one(self):
        self.assertTrue(slots.lobby(1, 2))
        self.assertFalse(slots.lobby(1, 0))
        self.assertEqual([i for i in range(1, 19) if slots.lobby(i, 1)], [1, 6, 7, 8])

    def test_only_state_two_contributes(self):
        self.assertEqual(slots.focus([(0, 4), (1, 8), (2, 513), (3, 64)], 1), (513, (2, 9)))

    def test_carry_is_not_set_union(self):
        self.assertEqual(slots.focus([(2, 4), (2, 4)], 0), (8, (4,)))
        self.assertEqual(slots.focus([(2, 1), (2, 1)], 1), (2, ()))
        self.assertEqual(slots.focus([(2, 0xFFFFFFFF), (2, 1)], 1), (0, ()))

    def test_last_two_slots_require_exact_one(self):
        self.assertEqual(slots.focus([(2, 0xC0001)], 1)[1], (2, 17, 18))
        self.assertEqual(slots.focus([(2, 0xC0001)], 2)[1], (2,))

    def test_list_match_and_action_bits(self):
        self.assertEqual(slots.actions(0, 3), (0, 0, 0))
        self.assertEqual(slots.actions(1, 1), (1, 1, 0))
        self.assertEqual(slots.actions(1, 6), (1, 0, 1))

    def test_nonempty_original_wins(self):
        shop = {'10': [(4, '1', 'zero')], '11': [(5, '1', 'one')], '12': [(6, '1', 'two')]}
        self.assertEqual(hair.lookup(shop, '12'), (('12',), '原碼', (6,), '有名', 'two'))
        self.assertEqual(hair.lookup(shop, '13'), (('13', '11'), '尾1', (5,), '有名', 'one'))

    def test_empty_match_does_not_fall_through(self):
        shop = {'20': [(3, '1', 'alternate')], '21': [(4, '1', '')]}
        self.assertEqual(hair.lookup(shop, '22'), (('22', '21'), '尾1', (4,), '空名', ''))

    def test_duplicate_is_not_a_unique_label(self):
        shop = {'31': [(10, '1', 'A'), (11, '1', 'B')]}
        self.assertEqual(hair.lookup(shop, '33'), (('33', '31'), '尾1', (10, 11), '多列', ''))

    def test_tail_zero_is_for_name_not_pack(self):
        shop = {'30': [(7, '8', 'fallback')]}
        self.assertEqual(hair.lookup(shop, '31'), (('31', '31', '30'), '尾0', (7,), '有名', 'fallback'))
        self.assertEqual(catalog.item_candidates(shop, '31'), ('預設', [(0, '1', '')]))

    def test_attempts_not_deduplicated(self):
        self.assertEqual(hair.lookup({}, '40'), (('40', '41', '40'), '無', (), '無列', ''))
        for bad in ('', '０', '01', '1.0', '-1'):
            with self.assertRaises(ValueError):
                hair.lookup({}, bad)

    def test_icon_can_exist_without_a_model(self):
        sc = Scan(None)
        sc.images['icon8/u12342.png'] = (16, 16)
        loc, status, value, icon, branches = hair.item_files(sc, {'12341': [(2, '8', 'X')]}, '12342')
        self.assertEqual((loc.hint, loc.source), ('尾1', 'item8/i12342.bml'))
        self.assertEqual((status, value, icon, branches), ('未見', None, 1, None))

    def test_undetermined_pack_is_not_a_missing_icon(self):
        sc = Scan(None)
        sc.images['icon8/u12341.png'] = (16, 16)
        for rows in ([(2, '', 'X')], [(2, '8', 'X'), (3, '9', 'X')]):
            loc, *values = hair.item_files(sc, {'12341': rows}, '12341')
            self.assertEqual((loc.source, loc.icon), ('', ''))
            self.assertEqual(values, ['包未定', None, None, None])

    def test_wrong_pack_does_not_supply_channel_bits(self):
        sc = Scan(None)
        sc.byname['i12345.bml'].add('item7')
        sc.items['item7/i12345.bml'] = ('513', '4', 1)
        self.assertEqual(hair.item_files(sc, {}, '12345')[1:], ('異包同名', None, 0, None))

    def test_unparsed_zero_channel_and_empty_model_are_distinct(self):
        sc = Scan(None, gameplay=True)
        shop = {'12341': [(2, '1', 'A')]}
        for code, data in (
            ('12340', b'<root><channel>1</channel></root>'),
            ('12341', b'<root><channel>0</channel><character type="4"/></root>'),
            ('12342', b'<root><channel>1</channel>'),
        ):
            sc.markup('item', f'i{code}.bml', data.translate(INVERT))
        # All three share one fallback name, but not its model or its branch count.
        self.assertEqual(hair.lookup(shop, '12340').rows, hair.lookup(shop, '12341').rows)
        self.assertEqual(hair.item_files(sc, shop, '12340')[1:], ('有', 1, 0, 0))
        self.assertEqual(hair.item_files(sc, shop, '12341')[1:], ('有', 0, 0, 1))
        self.assertEqual(hair.item_files(sc, shop, '12342')[1:], ('XML!', None, 0, None))

    def test_fskin_image_is_not_a_normal_mesh(self):
        parts = [Part('normal', r'res\a.smd', r'res\a.png'), Part('fskin', None, r'res\b.png')]
        sc = SimpleNamespace(characters={'p': [('4', parts)]}, items={'p': ['513']})
        stats = Counter()
        data = []
        with patch.object(hair.wardrobe, 'paths', return_value=[]):
            hair.branch(sc, {}, '11', 'p', '4', 513, stats, lambda *row: data.append(row))
        self.assertEqual(data[0][7:11], ('normal,fskin', 1, '1', 'res/b.png'))
        self.assertEqual(stats['fskin'], 1)
        self.assertEqual(stats['only'], 0)
