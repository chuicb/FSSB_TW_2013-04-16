"""Synthetic Room / Loading examples. No client, resource extraction or disassembler required."""

from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import patch

import creation_ui
import room_actions as actions
import room_chief as chief
import room_complete as complete
import room_counter as counter
import room_dropdown as dropdown
import room_entry as entry
import room_gates as gates
import room_handoff as handoff
import room_layers as layers
import room_loading as loading
import room_members as members
import room_options as options
import room_panel as panel
import room_practice as practice
import room_probe as probe
import room_progress as progress
import room_ready as ready
import room_replies as replies
import room_roster as roster
import room_settings as settings
import room_slots as slots
import room_transition as transition
import room_wait as wait
from room_gates import Gate
from room_loading import Loading
from room_members import Member
from room_options import Players
from room_slots import Cell


def fake(*lines):
    code = [(i, *line.split(' ', 1)) for i, line in enumerate(lines)]
    return SimpleNamespace(fn_at=lambda pc: 0, asm=lambda fn: code)


class Evidence(TestCase):
    def test_only_three_known_room_non_ids_are_ignored(self):
        def compare(pc, layer):
            c = fake('mov eax, ecx', 'mov ecx, eax', 'push ecx', 'call 0xfe0dc6')
            c.line, c.stops, c.lines = {0: 0}, {0: 1}, ['']
            c.asm(0)[3] = pc, 'call', '0xfe0dc6'
            with patch.object(creation_ui, 'literal', return_value=None):
                return creation_ui.comparisons(c, layer, 0)

        for pc in (0x81D4B1, 0x81DF74, 0x81E24C):
            self.assertEqual(compare(pc, 3), [])
        for pc, layer in ((0x81D4B0, 3), (0x81E24C, 4)):
            with self.assertRaisesRegex(ValueError, 'nonliteral'):
                compare(pc, layer)

    def test_pushes_are_numbered_from_the_call_and_not_across_other_calls(self):
        c = fake('push 1', 'call 0x10', 'push eax', 'push 0x14', 'call 0x20')
        self.assertEqual(probe.immediate(c, 4, 0x20), 20)
        for n in (2, 3):
            with self.assertRaisesRegex(ValueError, 'literal argument'):
                probe.immediate(c, 4, 0x20, n)
        with self.assertRaisesRegex(ValueError, 'callee'):
            probe.immediate(c, 4, 0x10)

    def destination(self, *lines):
        code = fake(*lines, 'push eax', 'call 0xfe0cc4').asm(0)
        return probe.destination(code, len(code) - 1, {8: ('I', 4728), 4: ('R', 0)})

    def test_destinations_count_from_the_information_object_not_its_subobject(self):
        self.assertEqual(self.destination('mov eax, dword ptr [ebp - 8]', 'add eax, 0xc'), ('I', 4740, 0))
        with self.assertRaisesRegex(ValueError, 'base pointer'):
            self.destination('mov eax, dword ptr [ebp - 0xc]', 'add eax, 0xc')

    def test_local_array_requires_the_index_register(self):
        load = 'mov ecx, dword ptr [ebp - 4]'
        self.assertEqual(self.destination(load, 'lea eax, [ebp + ecx*2 - 0x60]'), ('EBP', -96, 2))
        with self.assertRaisesRegex(ValueError, 'index'):
            self.destination(load, 'lea eax, [ebp + edx*2 - 0x60]')

    def test_field_stride_follows_the_instruction_not_the_input(self):
        base = 'mov eax, dword ptr [ebp - 4]'
        self.assertEqual(self.destination(base, 'lea eax, [eax + edx*4 + 0x34]'), ('R', 52, 4))
        dst = 'lea eax, [eax + edx + 0x30]'
        self.assertEqual(self.destination('imul edx, edx, 0xc', base, dst), ('R', 48, 12))
        with self.assertRaisesRegex(ValueError, 'stride'):
            self.destination('imul edx, edx, 0xa', base, dst)

    def test_pe_only_copies_stay_in_order_and_keep_a_blank_source_line(self):
        c = fake('lea eax, [ebp - 8]', 'push eax', 'call 0xfe0cc4')
        (item,) = probe.copied(c, [2], [4], [None], {})
        self.assertEqual((item.line, probe.address(item)), (None, 'EBP-8'))
        with self.assertRaises(ValueError):
            list(probe.copied(c, [2], [4, 4], [None], {}))

    def test_control_from_a_lookup_local_and_from_a_room_field(self):
        local = fake(
            'push 0',
            'mov eax, dword ptr [ebp - 8]',
            'mov edx, dword ptr [eax]',
            'mov ecx, dword ptr [ebp - 8]',
            'mov eax, dword ptr [edx + 0x24]',
            'call eax',
        )
        self.assertEqual(probe.setter(local, 5), (-8, 9, 0))
        field = fake(
            'push 1',
            'mov eax, dword ptr [ebp - 8]',
            'mov ecx, dword ptr [eax + 0x6f8]',
            'mov edx, dword ptr [ebp - 8]',
            'mov eax, dword ptr [edx + 0x6f8]',
            'mov edx, dword ptr [ecx]',
            'mov ecx, eax',
            'mov eax, dword ptr [edx + 0x20]',
            'call eax',
        )
        self.assertEqual(probe.setter(field, 8), (1784, 8, 1))
        field.asm(0)[4] = 4, 'mov', 'eax, dword ptr [edx + 0x6fc]'
        with self.assertRaisesRegex(ValueError, 'same field'):
            probe.setter(field, 8)

    def test_nonliteral_setter_is_specifically_the_wait_field_inversion(self):
        c = fake(
            'movzx edx, byte ptr [ecx + 0x73d]',
            'neg edx',
            'sbb edx, edx',
            'add edx, 1',
            'push edx',
            'mov eax, dword ptr [ebp - 4]',
            'mov edx, dword ptr [eax]',
            'mov ecx, dword ptr [ebp - 4]',
            'mov eax, dword ptr [edx + 0x20]',
            'call eax',
        )
        self.assertEqual(probe.setter(c, 9), (-4, 8, None))
        c.asm(0)[0] = 0, 'movzx', 'edx, byte ptr [ecx + 0x73c]'
        with self.assertRaisesRegex(ValueError, '!1853'):
            probe.setter(c, 9)

    def test_system_map_and_queued_pointer_must_match_both_locals(self):
        c = fake(
            'mov eax, dword ptr [edx + 0x2c]',
            'call eax',
            'mov dword ptr [ebp - 4], eax',
            'push 1',
            'mov ecx, dword ptr [ebp - 4]',
            'mov edx, dword ptr [ecx]',
            'mov ecx, dword ptr [ebp - 4]',
            'mov eax, dword ptr [edx + 0x28]',
            'call eax',
            'mov dword ptr [ebp - 8], eax',
            'mov eax, dword ptr [ebp - 8]',
            'push eax',
            'push 1',
            'mov ecx, dword ptr [ebp - 0xc]',
            'call 0x5960d0',
        )

        def queued():
            return entry.lookup(c, 3, 1, 14, 1, slot=10, queue=0x5960D0)

        self.assertEqual(queued(), 'dword ptr [ebp - 8]')
        with self.assertRaisesRegex(ValueError, 'resource lookup'):
            entry.resource(c, 3, 1, 11)
        c.asm(0)[10] = 10, 'mov', 'eax, dword ptr [ebp - 4]'
        with self.assertRaisesRegex(ValueError, 'queued resource'):
            queued()
        c.asm(0)[6] = 6, 'mov', 'ecx, dword ptr [ebp - 8]'
        with self.assertRaisesRegex(ValueError, 'resource lookup'):
            queued()


class EntrySettings(TestCase):
    def test_free_tag_six_overwrites_the_first_layout(self):
        self.assertEqual(entry.bootstrap(5, 6, 1)[:4], ([0x806329, 0x806357], 1, 3, 6))
        self.assertEqual(entry.bootstrap(0, 6, 1)[:4], ([0x806329], 0, 3, 4))

    def test_team_mode_zero_count_is_not_no_store(self):
        self.assertEqual(entry.bootstrap(1, 6, 1)[1:4], (2, 5, 0))
        self.assertEqual(entry.bootstrap(2, 6, 1)[1:4], (2, 5, None))
        self.assertEqual(entry.bootstrap(4, 6, 0)[1:4], (1, 3, None))

    def test_entry_query_order_depends_on_mode(self):
        by_site = {pc: op for op, sites in entry.QUERIES.values() for pc in sites}
        for mode, ids in (
            (0, [6018, 6034]),
            (1, [6018, 8023]),
            (2, [6018]),
            (4, [6018, 7302, 6034]),
            (5, [6018, 6034]),
        ):
            self.assertEqual([by_site[pc] for pc in entry.bootstrap(mode, 0, 0)[-1]], ids)
        with self.assertRaises(ValueError):
            entry.bootstrap(3, 0, 0)

    def test_4010_input_stride_and_optional_dword(self):
        self.assertEqual([settings.size4010(n, f) for n in (0, 3) for f in (0, 1)], [111, 115, 141, 145])
        positions = list(settings.positions(4010))
        self.assertEqual(positions[14:17], [(91, 10, 'i'), (95, 10, 'i'), (97, 10, 'i')])
        self.assertEqual(positions[-3], (103, 10, 'n'))

    def test_8024_five_interleaved_pairs_then_count(self):
        pos = list(settings.positions(8024))
        self.assertEqual(pos[5:8], [(62, 4, 'i'), (64, 4, 'i'), (82, 0, '')])
        self.assertEqual(pos[-1][0] + 4, 105)

    def test_6033_reads_third_dword_even_on_the_short_path(self):
        self.assertEqual([settings.size6033(a, b) for a, b in [(0, 0), (1, 0), (1, 1)]], [12, 24, 12])

    def test_selector_one_with_limit_six_has_opposite_effects(self):
        self.assertEqual(settings.set_layout(4010, 1, 0, 6)[0], 0)
        self.assertEqual(settings.set_layout(6033, 1, 0, 6)[0], 1)

    def test_selector_one_tag_six_only_precedes_limit_ten_on_4010(self):
        self.assertEqual(settings.set_layout(4010, 1, 6, 10)[0], 1)
        self.assertEqual(settings.set_layout(6033, 1, 6, 10)[0], 2)
        for op in (4010, 6033):
            self.assertEqual(settings.set_layout(op, 0, 6, 10)[0], 1)
            self.assertEqual(settings.set_layout(op, 1, 0, 4), (None, None))
            self.assertEqual(settings.set_layout(op, 2, 6, 6), (None, None))

    def test_intermediate_16_is_not_the_type_after_redraw(self):
        value, _ = settings.header_type(5, 4)
        self.assertEqual(value, 16)
        self.assertEqual(settings.redraw_type(5, 4, value)[0], 128)
        self.assertEqual(settings.redraw_type(5, 3, value)[0], 0)
        self.assertEqual(settings.redraw_type(5, 6, value), (16, None))


class Roster(TestCase):
    def test_header_is_shared_not_a_sum_of_all_arms(self):
        self.assertEqual([roster.size6017(op) for op in range(5)], [8, 150, 43, 23, 8])
        self.assertEqual(roster.size6017(2, matched=False), 27)
        self.assertEqual(roster.size6017(1, n=3), 162)
        with self.assertRaises(ValueError):
            roster.size6017(2, n=1)

    def test_only_two_arms_read_a_status_at_27(self):
        rows = list(roster.paths6017())
        self.assertEqual(
            [(op, width, cond) for op, width, start, _, _, cond in rows if start == 27],
            [(1, 4, ''), (2, 4, '查到名字')],
        )

    def test_6017_item_count_does_not_drive_the_mission_loop(self):
        rows = [(pos, step, term) for arm, _, pos, step, term, _ in roster.paths6017() if arm == 1]
        self.assertEqual(rows[15:17], [(69, 4, 'i'), (69, 4, 'n')])
        self.assertEqual(rows[21:23], [(102, 4, 'n'), (126, 4, 'n')])
        self.assertEqual(rows[-1], (146, 4, 'n'))

    def test_6030_counts_people_and_trailing_pairs_separately(self):
        self.assertEqual(roster.size6030(0, 0), 12)
        self.assertEqual(roster.size6030(2, 3), 262)
        self.assertEqual(roster.size6030(2, 3) - roster.size6030(1, 4), 105)

    def setUp(self):
        self.a = Member('A', 0, 1, 1)
        self.b = Member('B', 1, 0)
        self.pair = [self.a, self.b]

    def test_mark_excludes_a_node_from_both_counts_but_not_the_name_lookup(self):
        marked = members.change(self.pair, 0)
        self.assertEqual([members.count(marked, t) for t in (-1, 0, 1)], [0, 0, 0])
        self.assertEqual(members.chief(marked, 'A'), 1)
        self.assertEqual(members.chief(marked, 'B'), members.chief(marked, 'missing'))
        self.assertEqual(members.count(self.pair), 2)

    def test_partial_change_keeps_the_mark_full_change_clears_it(self):
        marked = members.change(self.pair, 0)
        current = members.change(marked, 1, self.a)
        b = Member('B', 0, 1, 2, 1)
        changed = members.change(current, 2, b)
        self.assertEqual((len(changed), members.count(changed, 0), members.chief(changed, 'B')), (2, 1, 2))
        self.assertEqual(members.change(changed, 4), [self.a])
        self.assertEqual(members.change(members.change(current, 1, b), 4), [self.a, b])

    def test_same_name_replaces_in_place_and_only_full_can_insert(self):
        c = Member('C', 1, 1)
        self.assertEqual(members.change(self.pair, 2, c), self.pair)
        self.assertEqual(members.change(self.pair, 3, c), self.pair)
        more = members.change(self.pair, 1, c)
        move = self.a._replace(team=1)
        self.assertEqual(members.change(more, 1, move), [move, self.b, c])
        self.assertEqual(members.change(more, 3, move), [self.b, c])

    def test_synthetic_rosters_are_unambiguous(self):
        with self.assertRaisesRegex(ValueError, 'unique'):
            members.change([self.a, self.a], 0)
        with self.assertRaises(ValueError):
            members.change(self.pair, 4, self.a)

    def test_layout_two_and_five_nodes_has_its_own_rule(self):
        self.assertTrue(members.flag1632(2, 5, 0, 0))
        self.assertFalse(members.flag1632(2, 3, 0, 1))
        self.assertTrue(members.flag1632(2, 3, 1, 0))

    def test_first_flag_changes_which_count_test_runs(self):
        self.assertTrue(members.flag1632(1, 0, 0, 1))
        self.assertFalse(members.flag1632(1, 0, 1, 1))
        self.assertTrue(members.flag1632(0, 3, 0, 0))
        self.assertFalse(members.flag1632(0, 4, 0, 0))


FOUR = [Member('A', 0, 1, 1, 1), Member('B', 1, 0, 0, 1), Member('C', 0, 0, 0, 1), Member('D', 1, 1, 0, 1)]


class Placement(TestCase):
    def names(self, mode, layout=0, people=FOUR):
        return ''.join(x.member.name if x.member else '.' for x in slots.place(people, mode, layout, 6))

    def test_three_modes_three_orders(self):
        self.assertEqual(self.names(0), 'AC....DB..')
        self.assertEqual(self.names(1), 'CA....DB..')
        self.assertEqual(self.names(5), 'ABCD..')

    def test_only_slot_mode_uses_the_wide_right_origin(self):
        self.assertEqual(self.names(0, 2), self.names(0))
        self.assertEqual(self.names(1, 2), 'CA......DB')
        self.assertEqual(self.names(1, 2, FOUR[::-1]), self.names(1, 2))
        self.assertEqual(self.names(0, 2, FOUR[::-1]), 'CA....BD..')

    def test_equal_sides_fill_right_first(self):
        cells = slots.place([], 0, 0, 3)
        self.assertEqual([(i, x.team) for i, x in enumerate(cells) if x.filled], [(0, 0), (6, 1), (7, 1)])
        self.assertTrue(all(not x.member for x in cells))

    def test_fill_in_slot_mode_can_write_over_a_team_without_clearing_its_name(self):
        a = Member('A', 0, 7)
        cell = slots.place([a], 1, 0, 1)[7]
        self.assertEqual(cell, Cell(a, 1, True))
        self.assertEqual(cell.member.team, 0)

    def test_collision_replaces_the_display_name_not_the_roster(self):
        pair = [FOUR[0], FOUR[2]._replace(slot=1)]
        self.assertEqual(self.names(1, people=pair), '.C........')
        self.assertEqual(members.count(pair, 0), 2)

    def test_non_team_and_unset_slot_are_different(self):
        self.assertEqual(slots.cell_index(4, 2, 1, -1, 1, 1)[0], 9)
        self.assertEqual(slots.cell_index(4, 2, 1, 10, 1, 1)[0], 9)
        self.assertIsNone(slots.cell_index(1, 0, 2, 0, 0, 0)[0])
        self.assertEqual(slots.cell_index(5, 0, 2, 4, 1, 0)[0], 1)

    def test_frame_positions_and_only_minus_one_writes_back(self):
        pair = [Member('A', 0, 10), Member('B', 1, -1)]
        args = list(slots.frame_args(slots.place(pair, 1, 0, 2), 1, 0, {}))
        self.assertEqual(args[0][1:], (-50, -225, None))
        self.assertEqual(args[7][1:], (734, -225, 7))
        args = list(slots.frame_args(slots.place(pair, 5, 0, 2), 5, 0, {}))
        self.assertEqual(args[1][1:], (104, -225, 1))

    def test_wide_frame_uses_supplied_coordinates_no_slot_writeback(self):
        cells = slots.place([Member('B', 1, -1)], 1, 2, 2)
        args = list(slots.frame_args(cells, 1, 2, {9: (642, 86)}))
        self.assertEqual(args[9][1:], (642, 86, None))

    def test_no_icon_request_differs_from_frame_zero(self):
        self.assertEqual(slots.icons(Cell(), 0, 0, 'A'), (2, 0, None))
        self.assertEqual(slots.icons(Cell(None, 1, True), 0, 0, 'A'), (0, 2, None))
        self.assertEqual(slots.icons(Cell(FOUR[0], 0), 1, 2, 'A'), (None, None, None))
        self.assertEqual(slots.icons(Cell(FOUR[1], 1), 5, 0, 'A'), (0, None, 2))
        self.assertEqual(slots.icons(Cell(FOUR[0], 0), 5, 0, 'A'), (1, None, 1))


class PositionMenu(TestCase):
    def test_second_role_has_a_different_badge_and_can_enable_other_combos(self):
        self.assertEqual(panel.badges(1, 1, True, 1, 3), (1, 1, ()))
        self.assertEqual(panel.badges(1, 2, True, 1, 3), (0, 1, (0, 2)))
        self.assertEqual(panel.badges(1, 2, False, 1, 3), (0, 1, ()))
        self.assertEqual(panel.badges(1, 2, True, 3, 3), (0, 1, ()))
        self.assertEqual(panel.badges(5, 1, True, 0, 3), (1, None, ()))

    def test_8024_preserves_seven_and_seventeen_only_on_its_own_path(self):
        self.assertEqual(
            [panel.translate_position(v, 1) for v in (-1, 2, 3, 7, 10, 17, 20)], [-1, 2, 1, 7, -1, 17, 4]
        )
        self.assertEqual(panel.translate_position(20, 0), 20)
        self.assertEqual(panel.member_position(17, 1, 1), (8, None))
        self.assertEqual(panel.member_position(20, 1, 1), (9, None))

    def test_free_and_regular_icons_have_different_bases(self):
        self.assertEqual(panel.member_position(4, 0, 1), (None, 6))
        self.assertEqual(panel.member_position(4, 0, 5), (None, 5))

    def test_five_suffixes_but_only_three_local_lookup_cells(self):
        self.assertEqual(dropdown.combo_field(4, 1)[:2], (0, 2232))
        self.assertEqual(dropdown.combo_field(2, 1)[:2], (2, 2236))
        self.assertEqual(dropdown.combo_field(1, 3), (1, None, None))
        self.assertEqual(dropdown.combo_field(1, 1), (1, None, None))

    def test_empty_cell_has_only_one_call(self):
        self.assertEqual(dropdown.change(-1, 21), (0, (6185,)))
        self.assertEqual(dropdown.change(5, 21), (5, (6185, 4005)))
        for old in (0, 3):
            self.assertEqual(dropdown.change(old, 21), (None, ()))

    def test_first_matching_test_and_the_two_special_pairs(self):
        self.assertEqual(dropdown.change(0, 20)[0], 1)
        self.assertEqual(dropdown.change(3, 20)[0], 4)
        for old in (4, 6):
            self.assertEqual(dropdown.change(old, 20)[1], ())
        self.assertEqual(dropdown.change(3, 1)[1], ())
        self.assertEqual(dropdown.change(3, 2)[0], 2)
        self.assertEqual(dropdown.change(3, 4)[0], 3)

    def test_all_and_close_are_not_uniformly_cancel_actions(self):
        self.assertFalse(any(dropdown.change(old, 7)[1] for old in range(7)))
        self.assertEqual([old for old in range(7) if dropdown.change(old, 8)[1]], [0, 1, 2])

    def test_menu_role_two_can_block_only_one_button(self):
        self.assertEqual(chief.permission(1, 2, 1, 0, 2), (1, 1, 0))
        self.assertEqual(chief.permission(5, 1, 1, 0, 0), (1, 1, 1))
        for args in ((4, 1, 1, 0, 0), (1, 0, 1, 0, 0), (1, 1, 0, 0, 0), (1, 1, 1, 1, 0)):
            self.assertEqual(chief.permission(*args), (0, 0, 0))


class Waiting(TestCase):
    def test_last_cell_write_is_not_the_room_accumulator(self):
        pairs = [('A', 0), ('A', 1)]
        self.assertEqual(wait.apply('AB', pairs), ((0, 0), (), 1))
        self.assertEqual(wait.apply('AB', pairs[::-1]), ((0, 0), (0,), 1))
        self.assertEqual(wait.apply('AB', [('B', 2)]), ((1,), (), 0))

    def test_new_count_old_prefix(self):
        old = [('A', 0), ('B', 1)]
        data, displayed = wait.through_cache([old, [('B', 0)]])
        self.assertEqual(data, (*old, ('B', 0)))
        self.assertEqual(displayed, (('A', 0),))
        self.assertEqual(wait.through_cache([old, []]), (tuple(old), ()))

    def test_example_excludes_unmatched_and_ambiguous_cells(self):
        for names, row in (('AB', ('C', 0)), ('AA', ('A', 1)), ('AB', ('A', 256))):
            with self.assertRaises(ValueError):
                wait.apply(names, [row])


class ControlGates(TestCase):
    def blocks(self, mode, role, **kwargs):
        return list(gates.active(Gate(mode, role, **kwargs)))

    def test_m0_check_order_and_role_two_is_not_one(self):
        self.assertEqual(
            self.blocks(0, 1, ready=1, wait=1, left=1),
            ['TWN', 'base', 'team', 'host', 'ready', 'unequal', 'arrows'],
        )
        self.assertEqual(self.blocks(0, 2), ['TWN', 'base', 'team', 'guest'])
        self.assertEqual(self.blocks(0, 0, ready=1)[-1], 'guestReady')

    def test_m1_alternative_player_branches_do_not_stack(self):
        self.assertEqual(self.blocks(1, 2, f6701=1)[2:], ['M1show', 'M1enable'])
        self.assertEqual(self.blocks(1, 0, f6701=1)[2:], ['M1show'])
        self.assertEqual(self.blocks(1, 1, f6701=1, f5708=1, f1640=1)[2:], [])
        self.assertEqual(self.blocks(1, 1, f5708=1, f1640=1)[2:], ['M1toggle'])
        self.assertEqual(self.blocks(1, 1, f6701=1, layout=2)[2:], [])

    def test_m4_map_and_start_are_independent(self):
        self.assertEqual(self.blocks(4, 1, wait=1)[2:], ['M4host', 'M4map'])
        self.assertEqual(self.blocks(4, 1, layout=1)[2:], ['M4go', 'M4host', 'M4fixed'])
        self.assertEqual(self.blocks(4, 2, ready=1)[2:], ['M4pause', 'M4hide', 'M4second'])
        self.assertEqual(self.blocks(4, 2, f5708=1)[2:], ['M4second'])

    def test_free_mode_skips_twn_and_locks_after_the_earlier_choice(self):
        self.assertEqual(
            self.blocks(5, 2, tag=6, f69f8=1),
            ['base', 'M5side', 'M5host', 'M5go', 'M5map', 'M5fixed', 'M5lock'],
        )
        self.assertEqual(self.blocks(5, 0), ['base', 'M5side', 'M5guest'])

    def test_lock_and_combo_do_not_partition_the_cases(self):
        self.assertNotIn('lock', self.blocks(0, 1, f69f8=1, f188=1, f189=1))
        self.assertNotIn('combo', self.blocks(0, 1, f69f8=1, f188=1, f189=1))
        self.assertIn('combo', self.blocks(0, 1, f69f8=1, f189=1))
        self.assertEqual(
            self.blocks(0, 1, f69f8=1, f1632=1, f188=1, f6604=1, f6852=0)[-3:], ['6604', 'lock', '6852']
        )

    def test_last_write_wins_per_slot_and_absent_is_not_zero(self):
        bank = {block: [] for block in gates.BLOCKS}
        bank['host'] = [('gamestart', 9, 1)]
        bank['go'] = [('gamestart', 8, 1)]
        bank['arrows'] = [('map_left', 8, None), ('map_right', 8, None)]
        bank['unequal'] = [('gamestart', 8, 0)]
        result = gates.project(bank, Gate(0, 1, left=1))
        self.assertEqual((result.start8, result.start9, result.map8, result.players8), (0, 1, 1, None))
        self.assertEqual(gates.project(bank, Gate(0, 1, wait=1)).map8, 0)
        bank['arrows'].pop()
        with self.assertRaisesRegex(ValueError, 'paired arrows'):
            gates.project(bank, Gate(0, 1))


class Ready(TestCase):
    def draw(self, people=FOUR, mode=0, role=1, local=1, **kwargs):
        g = Gate(mode, role, ready=1, left=members.count(people, 0), right=members.count(people, 1), **kwargs)
        return ready.redraw(slots.place(people, mode, g.layout, 6), g, local)

    def test_local_status_write_requires_both_flag_and_name_match(self):
        self.assertIsNone(ready.local_write(0, True, 1))
        self.assertIsNone(ready.local_write(1, False, 1))
        self.assertEqual([ready.local_write(1, True, s) for s in (0, 1, 2)], [0, 1, 0])

    def test_equal_sides_and_all_four_ready_enable_start_without_v9(self):
        d = self.draw()
        self.assertEqual(d.clear, (0, 1, 2, 5, 6, 7))
        self.assertEqual(d.counted, (0, 1, 6, 7))
        self.assertEqual((d.start, d.ready, d.cancel), (1, 0, 0))
        self.assertIsNone(self.draw(wait=1).start)
        self.assertEqual(self.draw(f6604=1).start, 1)

    def test_exact_status_one_not_truthiness(self):
        for status in (0, 2):
            d = self.draw([*FOUR[:3], FOUR[3]._replace(status=status)])
            self.assertEqual(d.counted, (0, 1, 7))
            self.assertIsNone(d.start)

    def test_marked_pair_is_still_drawn_but_excluded_from_both_team_counts(self):
        marked = [*FOUR[:2], *(m._replace(marked=True) for m in FOUR[2:])]
        all_ready = self.draw(marked)
        self.assertEqual((all_ready.after, all_ready.start), (4, None))
        only_two = self.draw([m._replace(status=0) if m.marked else m for m in marked])
        self.assertEqual((only_two.counted, only_two.start), ((0, 7), 1))

    def test_total_match_without_balance_is_not_enough(self):
        three = [*FOUR[:3], FOUR[3]._replace(marked=True, status=0)]
        self.assertEqual(self.draw(three).after, members.count(three))
        self.assertIsNone(self.draw(three).start)
        cells = slots.place(three, 0, 0, 4)
        self.assertEqual(ready.redraw(cells, Gate(0, 1, right=1), 0).start, 0)

    def test_club_suppresses_sprites_but_not_the_count(self):
        d = self.draw(f5708=1)
        self.assertEqual((d.after, d.show, d.start), (4, (), 1))
        self.assertEqual(self.draw(layout=2).counted, ())
        self.assertEqual(self.draw(mode=5).counted, ())

    def test_extra_cells_not_required_to_have_a_sprite_to_count(self):
        a = FOUR[0]._replace(slot=3)
        d = self.draw([a], mode=1)
        self.assertEqual((d.counted, d.show), ((3,), ()))

    def test_guest_alternates_ready_and_cancel_but_second_role_does_neither(self):
        for role, local, expected in ((0, 0, (1, 0)), (0, 1, (0, 1)), (2, 1, (None, None))):
            d = self.draw(role=role, local=local)
            self.assertEqual((d.ready, d.cancel), expected)

    def test_six_extra_increments_in_mode_four_are_not_six_more_players(self):
        d = self.draw(mode=4, f5708=1)
        self.assertEqual((len(d.counted), d.show, d.extra, d.after), (4, (), (), 10))
        d = self.draw([], mode=4)
        self.assertEqual((d.clear, d.counted, d.extra, d.after), ((), (), (0, 1, 2, 5, 6, 7), 6))


class ButtonsAndSettings(TestCase):
    def test_change_team_gate_only_when_both_flags_active(self):
        self.assertTrue(actions.permitted(0, 1, 2, 1))
        self.assertTrue(actions.permitted(1, 0, 0, 1))
        self.assertTrue(actions.permitted(1, 1, 1, 0))
        self.assertFalse(actions.permitted(1, 1, 2, 0))
        self.assertFalse(actions.permitted(1, 1, 1, 1))

    def test_proposal_precedes_direct_cancel(self):
        self.assertEqual(actions.cancel(1, 128, 4, 1, 4, 1, 0), (21, None))
        self.assertEqual(actions.cancel(0, 128, 0, 1, 4, 1, 0), (None, 8702))
        self.assertEqual(actions.cancel(0, 0, 4, 1, 4, 1, 0), (None, 8702))
        self.assertEqual(actions.cancel(0, 0, 0, 1, 4, 1, 0), (32, None))
        self.assertEqual(actions.cancel(0, 0, 0, 1, 4, 0, 0), (None, 8011))

    def test_confirmation_requires_a_nonzero_first_value_and_uses_current_mode(self):
        for command in (21, 22, 23, 32):
            self.assertEqual(actions.after_confirm(command, 4, 0), ())
        self.assertEqual(actions.after_confirm(22, 0, 1), (4001,))
        self.assertEqual(actions.after_confirm(22, 4, 1), (8007,))
        self.assertEqual(actions.after_confirm(32, 4, 1), (6046, 8011))

    def test_both_player_directions_advance_the_same_cycle_from_distinct_calls(self):
        for count, target in ((2, 4), (4, 6), (6, 2), (10, 2)):
            left, right = [options.players(Players(count=count), d) for d in (0, 1)]
            self.assertNotEqual(left[0], right[0])
            self.assertEqual(left[1:], right[1:])
            self.assertEqual(left[1:], (6032, (1, 0, 0, target)))
        self.assertEqual(options.players(Players(kind=128), 0)[1:], (None, ()))

    def test_in_free_court_player_buttons_change_team(self):
        for direction in (0, 1):
            self.assertEqual(options.players(Players(mode=5, team=1, kind=16), direction)[1:], (6020, (0,)))

    def test_club_mode_checks_role_before_other_player_settings(self):
        p = Players(mode=1, club=1, chief=2, uniform=1, unlocked=1)
        self.assertEqual(options.players(p, 0)[1:], (6089, (0,)))
        self.assertEqual(options.players(p._replace(chief=0), 0)[1:], (8710, (6,)))
        self.assertEqual(options.players(p._replace(club=0, unlocked=0), 0)[1:], (None, ()))

    def test_tag_and_b1c_select_the_byte_not_the_count(self):
        p = Players(mode=1, unlocked=1, count=10)
        self.assertEqual(options.players(p._replace(b1c=0), 1)[1:], (8710, (4,)))
        self.assertEqual(options.players(p._replace(tag=6), 1)[1:], (8710, (0,)))

    def test_tag_six_resets_4748_not_4740(self):
        self.assertEqual(options.from8711(6), (None, 0, 1))
        self.assertEqual(options.from8711(4), (128, None, 0))
        self.assertEqual(options.from8711(3), (0, None, 0))
        self.assertEqual(options.from8711(1), (None, None, 0))

    def test_practice_method_zero_can_override_the_open_request(self):
        self.assertEqual(practice.toggles(1, 0, 0, -1, 4, 4, 0), ((0, 1, 0), 0, 0))
        self.assertEqual(practice.toggles(1, 0, 0, -1, 4, 3, 6), ((0, 1, 0), 0, 0))
        self.assertEqual(practice.toggles(1, 0, 0, -1, 4, 3, 0), ((0, 1), 1, 0))
        self.assertEqual(practice.toggles(2, 0, 2, 0, 4, 4, 6), ((0, 1), 1, 1))
        self.assertEqual(practice.toggles(1, 1, 2, 0, 4, 3, 0), ((0,), 0, 0))

    def test_method_wrap_resets_detail_only_two_has_a_default(self):
        self.assertEqual(practice.choose(1, 3, -1, 'method', 1), (0, -1))
        self.assertEqual(practice.choose(1, 0, -1, 'method', 0), (3, -1))
        self.assertEqual(practice.choose(2, 3, -1, 'method', 0), (2, 0))
        self.assertEqual(practice.choose(1, 2, 2, 'method', 0), (1, -1))

    def test_detail_cycle_and_no_proposal_without_role(self):
        self.assertEqual(practice.choose(1, 2, 2, 'detail', 1), (2, 0))
        self.assertEqual(practice.choose(1, 2, 0, 'detail', 0), (2, 2))
        self.assertIsNone(practice.choose(0, 2, 0, 'detail', 1))

    def test_practice_change_compared_with_stored_pair_not_current_screen(self):
        proposed = practice.choose(1, 2, 0, 'detail', 1)
        self.assertFalse(practice.should_send(None, (2, 0)))
        self.assertFalse(practice.should_send(proposed, (2, 1)))
        self.assertTrue(practice.should_send(proposed, (2, 0)))
        self.assertTrue(practice.should_send(proposed, (1, 1)))


class CounterAndReturn(TestCase):
    def test_only_type_two_uses_the_counter_branch(self):
        self.assertEqual(counter.counter(1, 5), (None, False, None, ()))
        self.assertEqual(counter.counter(2, 3)[1:], (True, 47, (68, 70, 17, 94, 36, 30)))
        self.assertEqual(counter.counter(2, 0)[1:], (False, 48, (19,)))

    def test_common_tail_is_not_enough_to_infer_a_chat_line(self):
        results = [counter.counter(2, k) for k in (-1, 2, 4, 6)]
        self.assertEqual({r[0] for r in results}, {0x818476})
        self.assertEqual([r[1] for r in results], [False, True, True, False])

    def test_counter_five_special_cancel_does_not_require_the_armed_byte(self):
        self.assertEqual(list(counter.blocks(Gate(4, 1), 1)), ['hostNormal', 'hostPause', 'hostCancel'])
        self.assertEqual(list(counter.blocks(Gate(4, 1, layout=2), 1))[-1], 'hostNoCancel')
        self.assertEqual(list(counter.blocks(Gate(4, 2, f6604=1), 0)), ['secondPause', 'counter6604'])
        self.assertEqual(list(counter.blocks(Gate(0, 0, ready=1, f5708=1), 1)), ['otherF5708'])

    def test_auto_compares_after_single_precision_store_and_strictly_above_five(self):
        g = Gate(4, 1)
        self.assertEqual(counter.auto(g, 1, 1, 1, 4.75, 0.25), (5, 1, False))
        self.assertEqual(counter.auto(g, 1, 1, 1, 5, 2**-23), (5, 1, False))
        self.assertEqual(counter.auto(g, 1, 1, 1, 5, 0.25), (5.25, 0, True))

    def test_auto_can_disarm_without_starting(self):
        self.assertEqual(counter.auto(Gate(4, 2), 1, 1, 1, 5, 0.25), (5.25, 0, False))
        self.assertEqual(counter.auto(Gate(4, 1), 0, 1, 1, 5, 0.25), (5.25, 1, False))
        self.assertEqual(counter.auto(Gate(4, 1), 1, 0, 1, 5, 0.25), (5.25, 1, False))
        self.assertEqual(counter.auto(Gate(4, 1), 1, 1, 0, 6, 0.25), (6, 0, False))

    def test_resume_at_exactly_three_uses_nodes_including_marked(self):
        people = members.change(FOUR[:3], 0)
        self.assertEqual(members.count(people), 0)
        self.assertEqual(counter.resume(0, 1, len(people), 1, 2.5, 0.5), (3, 0, False))
        self.assertEqual(counter.resume(0, 1, 4, 1, 2.5, 0.5), (3, 0, True))
        self.assertEqual(counter.resume(5, 1, 3, 1, 2.5, 0.5), (3, 0, True))
        self.assertEqual(counter.resume(5, 2, 3, 1, 2.5, 0.5), (3, 0, False))

    def test_6021_only_negative_and_6047_different_branches_by_mode(self):
        self.assertEqual([replies.message_index(6021, x, 0) for x in (-4, -5, -6, -7, 0)], [0, 0, 1, 2, None])
        self.assertEqual(
            [replies.message_index(6047, x, m) for x in (0, 1, 2) for m in (5, 0)], [3, 4, 5, 6, 7, 7]
        )

    def test_no_dialog_does_not_mean_success(self):
        for op in (6025, 8070):
            self.assertIsNone(replies.message_index(op, 0, 4))
            self.assertIsNone(replies.message_index(op, -8, 4))
            self.assertIsNone(replies.message_index(op, -9, 4))
            self.assertNotEqual(replies.message_index(op, -2, 4), replies.message_index(op, -10, 4))

    def test_recovery_branches_do_not_share_the_six_player_test(self):
        g = Gate(0, 0, ready=1)
        self.assertEqual(list(replies.result_blocks('6047', g, 6))[-1], '6047cancelOff')
        self.assertEqual(list(replies.result_blocks('6047', g, 4))[-1], '6047cancelOn')
        self.assertEqual(list(replies.result_blocks('nonzero', g, 6)), ['nonzeroOther', 'nonzeroReady'])
        self.assertEqual(list(replies.result_blocks('6047', g._replace(f5708=1), 6)), ['6047other', '6047hide'])


class LoadingPanel(TestCase):
    def test_club_preserves_the_old_key_even_over_priority_ten(self):
        self.assertEqual(loading.setting(1, 1, 1, 4, 2, 1, 1), (None, None))
        self.assertEqual(loading.setting(0, 1, 1, 0, 0, 0, 0)[1], 10)

    def test_nonpositive_value_precedes_second_equals_two(self):
        self.assertEqual(loading.setting(0, 0, 1, 0, 2, 1, 1)[1], 4)
        self.assertEqual(loading.setting(0, 0, 1, 2, 2, 1, 1)[1], 10)
        self.assertEqual(loading.setting(0, 0, 1, 6, 0, 1, 1)[1], 11)

    def test_inactive_requires_both_other_flags_to_select_five(self):
        for a, b in ((0, 0), (1, 0), (0, 1), (1, 1)):
            self.assertEqual(loading.setting(0, 0, 0, 3, 2, a, b)[1], 5 if a and b else 4)

    def test_club_and_alternate_precede_vs_but_no_premium_for_vs(self):
        p = Loading(group=1, room_type=64, key=3, alternate=1, premium=1)
        self.assertEqual(loading.select(p), (3, (0x6E785E,)))
        self.assertEqual(loading.select(p._replace(group=0)), (3, (0x6E7C2D,)))
        self.assertEqual(loading.select(p._replace(group=0, alternate=0)), (3, (0x6E7E7E,)))

    def test_prefix_can_load_five_twice_at_distinct_sites(self):
        self.assertEqual(loading.select(Loading(prefix=1)), (4, (0x6E8098, 0x6E8522)))

    def test_event_precedes_replacement_by_ten_and_random_choice(self):
        p = Loading(layout=1, kind=2, event=0, premium=1)
        self.assertEqual(loading.select(p), (4, (0x6E824F, 0x6E9533)))
        self.assertEqual(loading.select(p._replace(event=-1)), (10, (0x6E89E9, 0x6E9533)))
        self.assertEqual(loading.select(p._replace(event=-1, layout=0)), (10, (0x6E8A9C, 0x6E9533)))

    def test_default_is_shared_by_two_three_and_outside_keys(self):
        self.assertEqual({loading.numbered(key, 0) for key in (-1, 2, 3, 11)}, {0x6E8B4F})
        self.assertEqual([loading.leave(n) for n in (0, 1, 4, 10)], [2, 1, 2, 2])


class Progress(TestCase):
    def test_zero_and_one_hundred_both_use_7303_but_not_the_same_frames(self):
        self.assertEqual(progress.digits(0), ((0, 0, 1), 7303))
        self.assertEqual(progress.digits(100), ((2, 1, 1), 7303))
        self.assertEqual(progress.digits(9), ((0, 0, 10), None))
        self.assertEqual(progress.digits(10), ((0, 2, 1), 7303))

    def test_all_examples_round_trip_without_leading_zero_and_no_deduplication(self):
        for n in range(101):
            frames, op = progress.digits(n)
            self.assertEqual(''.join(str(i - 1) for i in frames if i), str(n))
            self.assertEqual(bool(op), n in range(0, 101, 10))
        self.assertEqual([progress.digits(n)[1] for n in (10, 10, 9, 0)], [7303, 7303, None, 7303])
        for value in (3.5, -1, 101):
            with self.assertRaises(ValueError):
                progress.digits(value)

    def test_seed_omits_self_and_vs_skips_the_list(self):
        self.assertEqual(progress.seed(['A', 'Me', 'B'], 'Me', 0), (('A', 0), ('B', 0)))
        self.assertEqual(progress.seed(['A', 'Me', 'B'], 'Me', 64), ())

    def test_can_update_without_refresh_and_refresh_without_update(self):
        rows = progress.seed(['A', 'Me'], 'Me', 0)
        rows, action, draw = progress.update(rows, 'Me', 'A', 40, 0)
        self.assertEqual((rows, action, draw), ((('A', 40),), 'replace', False))
        self.assertEqual(progress.update(rows, 'Me', 'Me', 90, 1), (rows, 'self', True))
        self.assertEqual(progress.update(rows, 'Me', 'C', 20, 2), ((('A', 40), ('C', 20)), 'append', False))

    def test_progress_can_decrease_only_first_matching_node_changes(self):
        rows = (('A', 40), ('A', 80))
        self.assertEqual(progress.update(rows, 'Me', 'A', 10, 1), ((('A', 10), ('A', 80)), 'replace', True))

    def test_same_stored_thirty_three_display_results(self):
        rows, _, draw = progress.update((), 'Me', 'A', 30, 1)
        self.assertTrue(draw)

        def displayed(layout, state, flag=1):
            return progress.remote(layout, 128, flag, 0, state, 1, 0, rows[0][1])

        self.assertEqual(displayed(0, 0), (4, '100%'))
        self.assertEqual(displayed(2, 0), (8, '30%'))
        self.assertEqual(displayed(0, 2), (4, ''))
        self.assertEqual(displayed(0, 2, 0), (4, '100%'))
        self.assertEqual(rows, (('A', 30),))

    def test_bit_twenty_offsets_the_slot_except_when_suppressed_or_full(self):
        self.assertEqual(progress.remote(0, 32, 1, 0, 0, 0, 1, 30), (4, ''))
        self.assertEqual(progress.remote(0, 32, 1, 1, 0, 0, 1, 30), (3, ''))
        self.assertEqual(progress.remote(2, 32, 1, 0, 0, 0, 1, 30), (7, '30%'))
        self.assertEqual(progress.remote(2, 32, 1, 1, 0, 0, 1, 30), (7, ''))

    def test_nonzero_short_only_overrides_the_regular_128_path(self):
        self.assertEqual(progress.remote(0, 128, 0, 0, 0, -1, 4, 30), (0, '100%'))
        self.assertEqual(progress.remote(0, 128, 0, 0, 0, 0, 4, 30), (0, '30%'))
        self.assertEqual(progress.remote(0, 16, 0, 0, 0, 1, 4, 30), (0, '30%'))
        self.assertEqual(progress.remote(0, 4, 0, 0, 0, 1, 4, 30), (0, ''))


class LoadingEnd(TestCase):
    def test_first_flag_set_even_when_render_or_ui_is_skipped(self):
        self.assertEqual(complete.checked(0, 0, 0), (1, 1, 1, 1, 1, 1))
        self.assertEqual(complete.checked(0, 1, 0), (1, 0, 0, 0, 0, 1))
        self.assertEqual(complete.checked(0, 0, 1), (1, 1, 0, 0, 0, 1))
        self.assertEqual(complete.checked(1, 0, 0), (0, 0, 0, 0, 0, 1))

    def test_room_and_replay_use_different_commands_and_sixteen_ignores_state(self):
        for kind in (0, 128):
            self.assertEqual(complete.notify(kind, 0, 2), (80, 0, 0x6EA7C6))
            self.assertEqual(complete.notify(kind, 0, 1), (3, 1, 0x6EA836))
        self.assertEqual(complete.notify(16, 0, 2), (3, 1, 0x6EA8B2))

    def test_group_two_direct_except_type_sixty_four(self):
        self.assertEqual(complete.notify(128, 2, 2), (None, None, 0x6EA6E8))
        self.assertEqual(complete.notify(64, 2, 2), (53, 0, 0x6EA922))

    def test_followup_checks_another_type_read(self):
        self.assertEqual(complete.more(32, 0, 32), 'I×,L0,L2,R1,I52')
        self.assertEqual(complete.more(32, 0, 128), '')
        self.assertEqual(complete.more(32, 1, 32), 'B0B0A0')
        self.assertEqual(complete.more(16, 0, 16), '')

    def test_field_7280_has_priority_over_removal(self):
        self.assertEqual(complete.end(1, 1, 2, 64, 1), ('to62', 0x6EAECF, None, None, '', None))
        self.assertEqual(complete.end(0, 1, 2, 64, 1), ('fail62', 0x6EB244, 1, None, '', None))
        self.assertEqual(complete.end(0, 1, 0, 64, 1), ('remove', 0x6EB4A0, None, 0, 'I−4', None))

    def test_9210_requires_the_separate_vs_queue_branch(self):
        self.assertEqual(complete.end(0, 0, 2, 64, 1)[-2:], ('I×,I62,L4,R1', 9210))
        self.assertEqual(complete.end(0, 0, 2, 64, 0)[-2:], ('I×,I62,L4,R1', None))
        self.assertEqual(complete.end(0, 0, 0, 64, 1)[-2:], ('I×,I62,L4,R1', None))
        self.assertEqual(complete.end(0, 0, 2, 0, 1)[0], 'return')

    def test_command_three_resumes_the_last_remaining_pointer_not_necessarily_room(self):
        self.assertEqual(complete.remove(('Room', 'D'), 'D'), (1, ('Room',), 'Room'))
        self.assertEqual(complete.remove(('Room', 'D', 'Popup'), 'D'), (1, ('Room', 'Popup'), 'Popup'))

    def test_no_resume_without_both_a_hit_and_a_surviving_layer(self):
        self.assertEqual(complete.remove(('Room',), 'D'), (0, ('Room',), None))
        self.assertEqual(complete.remove(('D',), 'D'), (1, (), None))


class LayersAndTransition(TestCase):
    def test_submit_and_process_order_differ_even_for_empty_queues(self):
        batch, write = layers.plan(0, 1)
        self.assertEqual([str(x) for x in batch], ['I×', 'L0', 'R1', 'L1', 'I5'])
        self.assertEqual(write, 1)
        order, calls = layers.process(batch)
        self.assertEqual([str(x) for x in order], ['L0', 'L1', 'R1', 'I×', 'I5'])
        self.assertEqual([str(x) for x in calls], ['L0', 'L1', 'R1', 'I5'])

    def test_interface_clear_does_not_free_existing_logic_or_render_slots(self):
        batch, _ = layers.plan(0, 1)
        self.assertEqual(layers.process(batch, logic=1, render=1)[1], (('Logic', 0), ('Interface', 5)))
        self.assertEqual(layers.process(batch, logic=2, render=1)[1], (('Interface', 5),))
        self.assertEqual(layers.process(batch, system=False)[1], ())

    def test_sixteen_skips_the_store_other_types_do_not(self):
        batch, write = layers.plan(16, 0)
        self.assertEqual(batch[-2:], (('Logic', 3), ('Interface', 60)))
        self.assertIsNone(write)
        self.assertEqual(layers.plan(64, 0), layers.plan(0, 0))
        self.assertEqual(layers.plan(128, 0)[0][-2:], (('Logic', 2), ('Interface', 52)))

    def test_host_unsatisfied_branches_are_not_resets(self):
        self.assertEqual(transition.host_branch(True, 0)[0], 1)
        self.assertEqual(transition.host_branch(True, 1), (None, 'AEECC0'))
        self.assertEqual(transition.host_branch(False, 0), (None, '32113'))

    def test_state_selector_off_does_not_store_zero(self):
        self.assertIsNone(transition.select(0, 1, 0, 0, 0))
        self.assertEqual(transition.select(1, 1, 0, 0, 0), 1)
        for args in ((0, 0, 0, 0), (1, 1, 0, 0), (1, 0, 1, 0), (1, 0, 0, 5)):
            self.assertEqual(transition.select(1, *args), 0)

    def test_game_first_stage_same_second_stage_decides_6024(self):
        self.assertEqual(transition.steps(1, 1, 2, 0), ((32117, 32117), (1, 2)))
        self.assertEqual(transition.steps(1, 0, 2, 0), ((32117, 32117), (1, 3)))
        self.assertEqual(transition.steps(1, 0, 1, 0), ((32117, 32117, 6024), (1, 4)))

    def test_recheck_in_practice_but_not_playground(self):
        before, _ = settings.header_type(5, 4)
        after, _ = settings.redraw_type(5, 4, before)
        batch, _ = layers.plan(after, 0)
        logic = batch[-2].key
        self.assertEqual((before, after, logic), (16, 128, 2))
        self.assertEqual(transition.steps(logic, 0, 0, before), ((), ()))
        self.assertEqual(transition.steps(logic, 0, 0, after), ((6024,), ()))
        self.assertEqual(transition.steps(3, 1, 2, 0), ((6024,), ()))


class Handoff(TestCase):
    def test_replay_requires_a_second_positive_selector_test(self):
        self.assertEqual(complete.notify(128, 0, 2)[:2], (80, 0))
        self.assertEqual(handoff.replay(1), ())
        self.assertEqual([str(x) for x in handoff.replay(2)], ['I×', 'L0', 'L1', 'R1', 'I5'])

    def test_vs_direct_call_differs_from_room_for_sixteen(self):
        batch, write = handoff.vs_after(16, 1)
        self.assertEqual(batch[-2:], (('Logic', 1), ('Interface', 5)))
        self.assertEqual(write, 1)
        self.assertNotEqual((batch, write), layers.plan(16, 1))

    def test_loading_queues_sixty_two_but_vs_does_not(self):
        self.assertEqual(complete.end(0, 0, 2, 64, 1)[-2], 'I×,I62,L4,R1')
        batch, _ = handoff.vs_after(64, 0)
        self.assertEqual([str(x) for x in batch], ['I×', 'R1', 'L1', 'I5'])

    def test_vs_128_matches_the_other_plan_for_equal_host_flags(self):
        for host in (0, 1):
            self.assertEqual(handoff.vs_after(128, host), layers.plan(128, host))
