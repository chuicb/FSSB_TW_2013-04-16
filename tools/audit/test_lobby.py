"""Offline counterexamples for channel selection, Lobby lists and actions. No client or packs needed."""

from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import patch
from xml.etree.ElementTree import fromstring

import creation_gates
import creation_ui
import lobby_actions as actions
import lobby_channels as channels
import lobby_choice as choice
import lobby_entry as entry
import lobby_join as join
import lobby_lists as lists
import lobby_menu as menu
import lobby_pages as pages
import lobby_panel as panel
import lobby_queries as queries
import lobby_quick as quick
import lobby_replies as replies
import lobby_rows as rows
import lobby_selection as selection
import lobby_shortcut as shortcut
import lobby_switches as switches
import lobby_tabs as tabs
import lobby_ui as ui
import lobby_updates as updates
from lobby_lists import State
from lobby_updates import Entry


class Evidence(TestCase):
    def test_partial_prefix_needs_explicit_pc_and_source_length(self):
        code = [
            (1, 'push', '0x3'),
            (2, 'push', '0x10a0000'),
            (3, 'mov', 'edx, esi'),
            (4, 'push', 'edx'),
            (5, 'call', '0xfe0e86'),
        ]
        c = SimpleNamespace(
            asm=lambda fn: code, line={8: 1}, stops={8: 2}, lines=['', 'strncmp(Str1, "test", 0x3u)']
        )
        with patch.object(creation_ui, 'literal', return_value='test'):
            with self.assertRaisesRegex(ValueError, 'prefix length'):
                creation_ui.comparisons(c, 62, 8)
            (site,) = creation_ui.comparisons(c, 62, 8, partial={5: 3})
            self.assertEqual((site.name, site.prefix, site.call), ('tes', True, 5))
            c.lines[1] = c.lines[1].replace('0x3', '0x2')
            with self.assertRaisesRegex(ValueError, 'partial prefix'):
                creation_ui.comparisons(c, 62, 8, partial={5: 3})

    def test_initial_one_is_not_the_final_store(self):
        addr = creation_gates.BASE_FLAGS + 8
        load = ('mov', 'eax, dword ptr [ebp - 4]')
        code = [
            (1, *load),
            (2, 'mov', 'dword ptr [eax + 8], 1'),
            (3, *load),
            (4, 'mov', 'dword ptr [eax + 8], 0'),
        ]
        c = SimpleNamespace(asm=lambda fn: code, u32=lambda offset: 0x105CE60)
        with patch.object(creation_gates, 'instructions'):
            with self.assertRaisesRegex(ValueError, 'initial store'):
                list(creation_gates.initial(c, {addr: ()}))
            self.assertEqual(
                list(creation_gates.initial(c, {addr: ()}, starts_on=(addr,))), [(addr, [(2, 1), (4, 0)], ())]
            )
            with self.assertRaisesRegex(ValueError, 'flag width'):
                list(creation_gates.initial(c, {addr: ()}, (addr,), starts_on=(addr,)))

    def copies(self, fn, source, code, width=4, *, loop=True, expected=4):
        c = SimpleNamespace(asm=lambda fn: code + [(100, 'push', 'ecx'), (101, 'call', '0xfe0cc4')])
        with (
            patch.object(ui, 'reads', return_value=[(101, source)]),
            patch.object(ui, 'advances', return_value=[(11, width)]),
        ):
            (point,) = ui.copies(c, fn, [expected], (0,) if loop else ())
            return point

    def test_loop_can_reuse_one_destination(self):
        local = [(1, 'lea', 'ecx, [ebp - 0x5c]')]
        self.assertEqual(self.copies(1, '↻4', local), ui.Copy(101, 11, 4, 'EBP', -92, 0))
        with self.assertRaisesRegex(ValueError, 'advance'):
            self.copies(1, '↻4', local, loop=False)
        with self.assertRaisesRegex(ValueError, 'advance'):
            self.copies(1, '↻4', local, expected=2)

    def test_page_is_relative_to_lobby_not_the_stack(self):
        code = [(1, 'mov', 'ecx, dword ptr [ebp - 0x8484]'), (2, 'add', 'ecx, 0x23c')]
        self.assertEqual(self.copies(0x709E00, '4', code, loop=False), ui.Copy(101, 11, 4, 'Lobby', 572, 0))
        with self.assertRaisesRegex(ValueError, 'Lobby'):
            self.copies(0x719430, '4', code, loop=False)

    def test_room_and_lookup_have_different_iteration_locals(self):
        code = [
            (1, 'mov', 'eax, dword ptr [ebp - 0xe0]'),
            (2, 'imul', 'eax, eax, 0xc'),
            (3, 'lea', 'ecx, [ebp + eax - 0x8c]'),
        ]
        self.assertEqual(self.copies(0x71A320, '↻4', code), ui.Copy(101, 11, 4, 'EBP', -140, 12))
        with self.assertRaisesRegex(ValueError, 'index'):
            self.copies(0x709E00, '↻4', code)
        code[1] = (2, 'imul', 'eax, eax, 0xa')
        with self.assertRaisesRegex(ValueError, 'stride'):
            self.copies(0x71A320, '↻4', code)

    def test_two_short_arrays_are_interleaved_in_the_input_only(self):
        code = [(1, 'mov', 'edx, dword ptr [ebp - 0x94]'), (2, 'lea', 'ecx, [ebp + edx*2 - 0x44]')]
        self.assertEqual(self.copies(0x719430, '↻2', code, 2, expected=2).step, 2)
        with self.assertRaisesRegex(ValueError, 'index'):
            self.copies(0xA8B1B0, '↻2', code, 2, expected=2)

    def test_panel_preserves_root_index_and_zero_width(self):
        button = '<button><id>b</id><type>radio</type><source><child><texture>x</texture><rect>0 0 5 5</rect></child></source><target><child><rect>50 10 0 0</rect></child></target></button>'

        def load(body):
            root = fromstring('<r><version>1.0</version><type>Component</type>' + body + '</r>')
            return ui.panel(SimpleNamespace(interfaces={'test': root}), 'test')

        b = load(button)['b']
        self.assertEqual((b.index, b.children, b.targets), (2, 1, (('target/child[0]/rect', '50 10 0 0'),)))
        with self.assertRaises(ValueError):
            load(button + button)
        with self.assertRaises(ValueError):
            load(button.replace('<target>', '<target><child/>'))

    def test_short_call_arguments_are_read_nearest_first(self):
        code = [
            (1, 'push', '-1'),
            (2, 'push', '0'),
            (3, 'push', '0xa'),
            (4, 'mov', 'ecx, dword ptr [ebp - 0x80]'),
            (5, 'call', '0x713b10'),
        ]
        self.assertEqual(queries.pushed(code, 4), ('10', '0', '-1'))
        code[3] = (4, 'mov', 'edx, dword ptr [ebp - 0x80]')
        with self.assertRaisesRegex(ValueError, 'receiver'):
            queries.pushed(code, 4)

    def test_field_and_scroll_locals_are_not_immediates(self):
        field = 'dword ptr [ebp - 0x18]'
        code = [
            (1, 'mov', 'eax, dword ptr [ebp - 0xc]'),
            (2, 'push', 'eax'),
            (3, 'mov', 'edx, ' + field),
            (4, 'mov', 'edx, dword ptr [edx + 0x23c]'),
            (5, 'sub', 'edx, 1'),
            (6, 'push', 'edx'),
            (7, 'push', '1'),
            (8, 'mov', 'ecx, ' + field),
            (9, 'call', '0x713b10'),
        ]
        self.assertEqual(queries.pushed(code, 8), ('1', 'L+572-1', 'sign'))
        code[2] = (3, 'mov', 'edx, dword ptr [ebp - 0x10]')
        with self.assertRaisesRegex(ValueError, 'screen field'):
            queries.pushed(code, 8)

    def test_c_dword_index_converts_to_byte_offset(self):
        self.assertEqual(
            queries.c_args('sub_713B10(v63, 1, v63[143] + 1, 0);'), (queries.ROOM, ('1', 'L+572+1', '0'))
        )
        self.assertEqual(
            queries.c_args('sub_714170(this, 6, *(_DWORD *)(this + 580), -1);'),
            (queries.TEAM, ('6', 'L+580', '-1')),
        )
        self.assertIsNone(queries.c_args('sub_715470(0, value);'))


class FromChannel(TestCase):
    def test_missing_status_and_status_zero_differ(self):
        for target in (51, 63):
            for status in (None, 1, -1):
                self.assertEqual(entry.entry(status, target, True, 1), (19, False))
            self.assertEqual(entry.entry(0, target, False, 1), (target, False))
        with self.assertRaises(ValueError):
            entry.entry(0, 62, True, 1)

    def test_optional_extra_does_not_choose_the_screen(self):
        self.assertEqual(
            [entry.entry(0, 63, True, p) for p in range(4)], [(63, False), (63, True), (63, True), (63, False)]
        )

    def test_marker_and_zero_are_different_textures(self):
        calls = list(entry.digit_calls(108, 120))
        self.assertEqual(len(calls), 8)
        self.assertEqual(dict(calls), dict(enumerate([2, 1, 9, 0, 2, 3, 1])))
        self.assertEqual(dict(entry.digit_calls(9, 12)), {2: 10, 3: 0, 4: 2, 5: 3})

    def test_repeated_digit_setters_do_not_extend_the_field(self):
        calls = list(entry.digit_calls(123, 456))
        self.assertEqual(calls[:6], [(0, 2), (1, 3), (2, 4), (1, 3), (2, 4), (2, 4)])
        self.assertEqual(len(dict(calls)), 7)
        for pair in ((0, 1), (2, 1), (10, 1000)):
            with self.assertRaises(ValueError):
                list(entry.digit_calls(*pair))

    def test_title_is_decimal_not_padded(self):
        self.assertEqual(entry.title_path(0, 10017), 'title/s110017.png')
        self.assertEqual(entry.title_path(1, 0), 'title/s20.png')
        self.assertEqual(entry.title_path(2, 9), entry.title_path(3, 9))
        self.assertIsNone(entry.title_path(4, 9))

    def test_four_rows_are_not_four_local_structures(self):
        self.assertEqual([channels.size(k, 4) for k in (51, 62, 63)], [320, 320, 248])
        self.assertEqual([channels.size(k, 0) for k in (51, 62, 63)], [8, 8, 4])
        with self.assertRaises(ValueError):
            channels.size(63, -1)

    def test_sort_key_is_not_the_current_channel_comparison(self):
        self.assertEqual(channels.visual(64, 20, 20), (True, 1))
        self.assertEqual(channels.visual(64, -2, -2), (True, 0))
        self.assertEqual(channels.visual(63, 20, 20), (False, 0))
        self.assertEqual(channels.visual(64, 20, 0), (False, 0))

    def test_bar_target_saturates_not_the_quotient(self):
        self.assertEqual(channels.progress(5, 4), (1.25, 125, 1))
        self.assertEqual(channels.progress(-1, 2), (-0.5, -50, 0))
        self.assertEqual(channels.progress(1, 3)[0], 0.3333333432674408)
        with self.assertRaises(ValueError):
            channels.progress(1, 0)

    def test_speed_is_not_capacity(self):
        target = channels.progress(3, 4)[2]
        self.assertEqual([channels.one_step(target, 120, m, 1 / 64) for m in (100, 1000)], [15.625, 90])
        self.assertEqual(channels.one_step(target, 120, 1000, 0), 0)

    def test_tab_index_is_not_sent_as_is(self):
        self.assertEqual([tabs.tab(51, p)[1] for p in range(4)], [0, 1, 3, 2])
        self.assertEqual([tabs.tab(62, p)[1] for p in range(3)], [2, 0, 1])
        self.assertIsNone(tabs.tab(51, 3)[0])
        self.assertIsNone(tabs.tab(62, 0)[0])
        with self.assertRaises(ValueError):
            tabs.tab(63, 0)

    def test_opening_page_two_would_not_match_an_echo(self):
        page, image, request = tabs.opening(0x631060, 2)
        self.assertEqual((page, image, request), (2, 2, 2))
        self.assertEqual(tabs.tab(51, page), (2, 3, 3, 3))
        self.assertEqual(tabs.tab(51, 4), (4, 8, 0, 4))

    def test_two_vs_openers_do_not_send_the_same_thing(self):
        self.assertEqual(tabs.opening(0xA80430, 2), (0, 0, None))
        self.assertEqual(tabs.opening(0xAAD550, 2), (0, 0, 2))
        self.assertEqual(tabs.opening(0xA80430, 3), (3, None, None))
        self.assertEqual(tabs.opening(0xAAD550, 3), (0, 0, 3))

    def test_zero_count_is_not_a_scroll_reset(self):
        self.assertEqual(tabs.scroll(0, 2, -1), 2)
        self.assertEqual(tabs.scroll(3, 2, -1), 0)
        self.assertEqual(tabs.scroll(9, 2, 6), 5)
        self.assertEqual(tabs.scroll(9, 2, -5), 0)

    def test_selection_uses_one_based_button_and_zero_based_scroll(self):
        self.assertEqual(choice.selected(2, 3), 4)
        self.assertEqual(choice.selected(4, tabs.scroll(9, 2, 6)), 8)
        with self.assertRaises(ValueError):
            choice.selected(5, 0)


class ChannelBranches(TestCase):
    @staticmethod
    def decide(first=1, index=0, found=True, name=True, level=16, kind=0, marker=0, extra=0):
        return choice.decision(first, index, found, name, level, 16, 20, kind, marker, extra)

    def test_no_slot_before_name(self):
        self.assertEqual([self.decide(index=i, name=False) for i in (-1, 7, 8)], ['stop', 'CHAR_001', 'stop'])
        self.assertEqual(self.decide(found=False, name=False), 'stop')

    def test_zero_first_still_checks_name(self):
        self.assertEqual(self.decide(0, name=False), 'CHAR_001')
        self.assertEqual(self.decide(0, level=15, kind=102, extra=1), '6320D0')

    def test_level_before_mentor_and_extra(self):
        self.assertEqual(
            [self.decide(-1, level=k, kind=102, extra=1) for k in (15, 16, 20, 21)],
            ['MATCH_018', 'MENTOR_003', 'MENTOR_003', 'MATCH_018'],
        )

    def test_signed_remainder_and_nonzero_marker(self):
        self.assertEqual(self.decide(kind=-98, extra=1), 'UI81')
        self.assertEqual(self.decide(kind=102, marker=2, extra=1), 'UI81')
        self.assertEqual(choice.choice_fields(0, 2), (0, 1))
        self.assertEqual(choice.choice_fields(-1, 0), (1, 0))

    def test_tournament_first_match_wins(self):
        self.assertEqual(
            [choice.tournament(1, 1, s, 2) for s in (2, 3, 4, 5)], ['TOURNAMENT_016'] + ['TOURNAMENT_014'] * 3
        )
        self.assertEqual(choice.tournament(1, -1, 5, 2), 'TOURNAMENT_016')
        self.assertEqual(choice.tournament(0, 1, 4, 0), '600E80')

    def test_same_first_value_two_readers(self):
        self.assertEqual(replies.indices(6009, 'Channel', -42), (0, 1, 2, 3, 4))
        self.assertEqual(replies.indices(6009, 'VSLogic', -42), (0, 1, 2, 3))
        self.assertEqual(replies.indices(6009, 'Channel', -41)[-1], 5)
        with self.assertRaises(ValueError):
            replies.indices(6009, 'IDCheck', -42)

    def test_minus_four_and_minus_five_are_mutually_exclusive(self):
        for scope, k in (('Channel', 6), ('VSLogic', 5)):
            self.assertEqual(replies.indices(6009, scope, -4), (0, 1, 2, 3, k))
            self.assertEqual(replies.indices(6009, scope, -5), (0, 1, 2, 3, k + 1))

    def test_shared_is_the_only_extra_branch_for_one(self):
        for scope in ('Shared', 'Channel'):
            self.assertEqual(replies.indices(9185, scope, 1), (0,))
            self.assertEqual(replies.indices(9185, scope, 0), (0, 1, 2))
            self.assertEqual('9190' in replies.branch(9185, scope, 1), scope == 'Shared')

    def test_9199_has_one_shared_text_site(self):
        self.assertEqual(
            [replies.indices(9199, 'VSLobby', v) for v in (0, -42, -41, -1)], [(0, 1, 2), (0, 3), (0, 3), (0,)]
        )


class ListCopies(TestCase):
    def test_tab_two_does_not_exclude_either_reader(self):
        self.assertEqual(lists.path(3002, 1, 4), ())
        self.assertEqual(lists.path(8002, 0, 4), ())
        for t in (2, 3, 4):
            self.assertEqual(lists.path(3002, t, 4), (0, 1))
            self.assertEqual(lists.path(8002, t, 4), (0,))

    def test_header_page_uses_new_mode(self):
        old = State(0, 2, 0)
        self.assertEqual(lists.header(3002, old, 0, 0), (State(0, 1, 0), 368, 572))
        self.assertEqual(lists.header(3002, old, 1, 1), (State(0, 10, 0), 392, None))
        self.assertEqual(lists.header(3002, old, 2, 0), (old, None, None))
        self.assertEqual(lists.header(3002, old, 0, 4), (old, 368, None))

    def test_page_read_has_two_possible_physical_sites(self):
        self.assertEqual(lists.path(3002, 2, 0, first=0, page=True), (0, 1, 2, 4))
        self.assertEqual(lists.path(3002, 2, 0, first=1, page=True), (0, 1, 2, 3))
        self.assertEqual(lists.path(3002, 2, 0, first=1), (0, 1, 2))
        with self.assertRaises(ValueError):
            lists.path(3002, 2, 0, first=3, page=True)

    def test_alt_preserves_mode_when_picking_page_field(self):
        for m, page in ((5, 580), (6, None)):
            self.assertEqual(lists.header(8002, State(3, m, 1), 0, 2, 0, 1), (State(4, m, 2), 380, page))
        self.assertEqual(lists.header(8002, State(3, 5, 1), 0, 4, 1, 1), (State(3, 5, 1), 380, 580))

    def test_negative_third_falls_back_to_fourth(self):
        old = State(3, 5, 1)
        self.assertEqual(lists.header(8002, old, 0, -1, 1, 1), (State(3, 6, 1), 380, None))
        self.assertEqual(lists.header(8002, old, 0, 2, 3, 2), (State(3, 8, 1), 380, 580))
        with self.assertRaises(ValueError):
            lists.header(8002, State(0, 0, 0), 0, 2)

    def test_room_byte_count_and_member_stride_differ(self):
        for n in range(7):
            path = lists.path(3002, 0, 1, n=n)
            self.assertEqual(path, lists.path(3002, 2, 2, n=n))
            self.assertEqual((len(path), lists.size(3002, path)), (16 + 3 * n, 99 + 10 * n))
        self.assertEqual(lists.locations(3002, 21), ('1/2', 105, 10))
        with self.assertRaises(ValueError):
            lists.path(3002, 0, 1, n=7)

    def test_team_reads_five_pairs_not_two_blocks(self):
        steps = lists.path(8002, 1, 1)
        self.assertEqual(steps[6:16], (10, 11) * 5)
        self.assertEqual((len(steps), lists.size(8002, steps)), (21, 101))
        self.assertEqual([lists.locations(8002, i)[1:] for i in (10, 11, 12)], [(66, 4), (68, 4), (86, 0)])

    def test_only_case_three_reads_one_more_key(self):
        for op, start in ((3002, 8), (8002, 4)):
            self.assertEqual(
                [lists.size(op, lists.path(op, 2, n)) for n in (3, 4, 5)], [start + 4, start, start]
            )

    def test_team_conversions_are_two_distinct_passes(self):
        self.assertEqual(
            [lists.team_value(1, v) for v in (20, 30, 21, 31, 17, -1)],
            [(18, 18), (18, 18), (19, 19), (19, 19), (17, 7), (-1, -1)],
        )
        self.assertEqual(lists.team_value(2, 30), (30, 30))
        self.assertEqual(lists.team_value(0, 17), (17, 7))


class ListUpdates(TestCase):
    def test_fill_only_before_existing_keys(self):
        start = [Entry(21, 1), Entry(24, 2)]
        result = updates.fill(start)
        self.assertEqual(result, [Entry(20, None), start[0], Entry(22, None), Entry(23, None), start[1]])
        self.assertEqual(updates.fill(result), result)
        self.assertEqual(updates.fill([]), [])
        self.assertEqual(len(start), 2)

    def test_do_not_extrapolate_fill(self):
        for keys in ((21, 21), (29, 30), (25, 24), (-1,)):
            with self.assertRaises(ValueError):
                updates.fill([Entry(k, 1) for k in keys])

    def test_fill_requires_both_caller_and_helper(self):
        self.assertEqual(
            [updates.fill_enabled(380, m, 2) for m in (1, 2, 5, 6, 7)], [False, False, True, False, True]
        )
        self.assertEqual([updates.fill_enabled(380, 5, a) for a in range(4)], [True, False, True, False])
        self.assertTrue(updates.fill_enabled(392, 9, 1))
        self.assertFalse(updates.fill_enabled(368, 9, 0))

    def test_cases_one_and_two_both_replace(self):
        for flag in (0, 1):
            current = [Entry(20, None), Entry(24, 1)]
            for case in (1, 2):
                result, action, *_ = updates.update(current, 368, 2, 0, flag, case, 20, 9)
                self.assertEqual((result, action), ([Entry(20, 9), Entry(24, 1)], 'replace'))
                self.assertIsNone(current[0].rev)

    def test_insert_and_append_at_capacity_remove_different_tails(self):
        start = [Entry(i, 1) for i in range(21, 31)]
        before, action, removed, _ = updates.update(start, 368, 2, 0, 0, 2, 20)
        self.assertEqual((action, removed, before[0].key), ('insert', 30, 20))
        after, action, removed, _ = updates.update(start, 368, 2, 0, 1, 1, 20)
        self.assertEqual((action, removed, after), ('append', 20, start))

    def test_insertion_does_not_sort_existing_nodes(self):
        start = [Entry(k, 1) for k in (24, 21)]
        result = updates.update(start, 380, 6, 0, 0, 1, 22)[0]
        self.assertEqual([x.key for x in result], [22, 24, 21])

    def test_case_three_erases_now_but_four_may_fill_later(self):
        initial = updates.update([], 392, 9, 0, 0, 1, 24)[0]
        erased, action, removed, filled = updates.update(initial, 392, 9, 0, 0, 3, 21)
        self.assertEqual((action, removed, filled), ('empty+erase', 21, ()))
        self.assertEqual(updates.update(erased, 392, 9, 0, 0, 4), (initial, 'draw', None, (21,)))

    def test_case_three_with_flag_retains_key(self):
        result = updates.update([Entry(24, 1), Entry(21, 2)], 392, 10, 0, 1, 3, 21)
        self.assertEqual(result, ([Entry(24, 1), Entry(21, None)], 'empty', None, ()))
        self.assertEqual(updates.update(result[0], 392, 10, 0, 1, 4)[0], result[0])

    def test_clear_and_missing_are_different(self):
        start = [Entry(1, 1)]
        self.assertEqual(updates.update(start, 380, 5, 0, 0, 3, 9), (start, 'miss', None, ()))
        self.assertEqual(updates.update(start, 380, 5, 0, 0, 0), ([], 'clear', None, ()))
        with self.assertRaises(ValueError):
            updates.update(start, 380, 5, 0, 0, 1)


class Drawing(TestCase):
    def test_sixty_icons_belong_to_ten_radio_children(self):
        self.assertEqual(panel.target(6, 4), (4, None))
        self.assertEqual(panel.target(13, 4), (0, 4))
        self.assertEqual(panel.target(13, 29), (4, 5))
        self.assertEqual(panel.target(13, 59), (9, 5))
        for child, i in ((6, 10), (13, 60), (13, -1)):
            with self.assertRaises(ValueError):
                panel.target(child, i)

    def test_layout_exception_is_not_a_change_of_source(self):
        original = {
            str(i): ui.Control(
                i, 'button', 'normal', (('x', 'y', '10 10 5 5'),), (('rect', '20 20 5 5'),), None
            )
            for i in range(2, 39)
        }
        alt = {
            n: (c._replace(targets=(('rect', '20 20 0 0'),)) if c.index >= 35 else c)
            for n, c in original.items()
        }
        self.assertEqual(panel.compare_groups(original, alt), [35, 36, 37, 38])
        alt['38'] = alt['38']._replace(sources=())
        with self.assertRaisesRegex(ValueError, 'group difference'):
            panel.compare_groups(original, alt)

    def test_hidden_by_mode_even_if_populated(self):
        for which, m in ((380, 1), (380, 2), (368, 5), (392, 6)):
            self.assertEqual(rows.place(which, m, 2, 1, 2, 5, 24, True), ('mode', None, None, 5))

    def test_signed_slot_limits(self):
        results = [rows.place(368, 1, 0, 1, 2, 0, key, True) for key in (19, 20, 29, 30)]
        self.assertEqual([r[1] for r in results], [-1, 0, 9, 10])
        self.assertEqual([r[2:] for r in results], [(None, 0), (0, 1), (9, 1), (None, 0)])

    def test_skipped_node_does_not_advance_visible_count(self):
        self.assertEqual(rows.place(392, 10, 0, 1, 2, 1, 21, False), ('skip', None, None, 1))
        self.assertEqual(rows.place(392, 10, 0, 1, 2, 1, 24, True), ('order', 1, 1, 2))

    def test_ordinary_counter_increment_is_conditional(self):
        self.assertEqual([rows.place(368, 2, 0, f, 0, 0, 21, True)[3] for f in (0, 1, 2)], [0, 1, 0])
        self.assertEqual(rows.place(392, 10, 0, 0, 0, 0, 21, True)[3], 1)

    def test_team_key_placement_does_not_imply_fill(self):
        self.assertFalse(updates.fill_enabled(380, 6, 2))
        self.assertEqual(rows.place(380, 6, 2, 0, 2, 1, 24, True), ('key', 4, 4, 2))
        self.assertEqual(rows.place(380, 6, 0, 0, 2, 1, 24, True), ('order', 1, 1, 2))

    def test_room_uses_two_inward_cursors(self):
        values = (2, 4, 1)
        self.assertEqual(
            rows.positions(368, values, capacity=4, sides=(0, 1, 0)), ((7, 2), (7, 1), (7,), (7, 4), (), ())
        )
        self.assertEqual(rows.positions(368, values, capacity=6, sides=(0, 2, 0))[-1], (7, 4))

    def test_repeated_side_writes_stop_at_inner_slot(self):
        self.assertEqual(rows.positions(368, (2, 4, 1), capacity=4, sides=(0, 0, 0))[1], (7, 4, 1))
        self.assertEqual(rows.positions(368, (1, 2, 3), capacity=4, sides=(1, 1, 1))[2], (7, 2, 3))
        self.assertEqual(rows.positions(368, (2, 3), capacity=2, sides=(0, 0))[0], (7, 2, 3))
        self.assertEqual(rows.positions(368, (2,), capacity=2, flag=0), ((),) * 6)

    def test_practice_order_overwrites_cross_then_all(self):
        self.assertEqual(
            rows.positions(392, (2, 4, 1), capacity=4, flag=0),
            ((8, 7, 2), (8, 7, 4), (8, 7, 1), (8, 7), (8,), (8,)),
        )

    def test_team_uses_five_of_six_slots(self):
        values = (20, -1, 17, 21, 0)
        self.assertEqual(rows.positions(380, values), ((18,), (7,), (7,), (19,), (0,), ()))
        self.assertEqual(rows.positions(380, values, local=0)[0], (20,))
        self.assertEqual(rows.positions(380, values, g5714=1), ((),) * 6)
        self.assertEqual(rows.positions(380, values, row80=0), ((),) * 6)
        with self.assertRaises(ValueError):
            rows.positions(380, (-1,) * 5)

    def test_state_icon_and_enable_are_separate(self):
        self.assertEqual(rows.status(368, 0, True), (False, 1))
        self.assertEqual(rows.status(392, 3, True), (True, 3))
        self.assertEqual(rows.status(380, -1, True), (False, None))
        self.assertEqual(rows.status(380, 3, True), (True, None))
        self.assertEqual(rows.status(380, 1, False), (True, 2))

    def test_ordinary_observer_has_two_flag_paths(self):
        self.assertEqual(rows.badges(368, 3, 1, 0, 1, 0, 0, 1, 0, 0), (True, None))
        self.assertEqual(rows.badges(368, 3, 1, 1, 2, 1, 0, 1, 0, 0), (False, None))
        self.assertEqual(rows.badges(368, 3, 0, 1, 2, 1, 0, 1, 0, 0), (True, None))
        self.assertEqual(rows.badges(392, 3, 1, 1, 1, 0, 0, 1, 0, 0), (False, None))

    def test_team_mode_and_observer_test_different_values(self):
        self.assertEqual(
            [rows.badges(380, 1, 1, 0, 0, 0, 1, 1, 0, v) for v in (0, 3, 4, 6)],
            [(True, 0), (True, None), (False, 1), (True, 2)],
        )
        self.assertEqual(rows.badges(380, 1, 1, 0, 1, 0, 1, 1, -1, 6), (False, 2))


class Queries(TestCase):
    @staticmethod
    def ask(fn, mode, direction, flag=0, keys=(21, 28), current=None, filter4=False):
        return queries.query(
            fn,
            mode,
            3,
            direction,
            current=mode if current is None else current,
            keys=keys,
            flag=flag,
            filter4=filter4,
        )

    def test_explicit_page_even_when_empty(self):
        for fn, mode in ((queries.ROOM, 1), (queries.PRACTICE, 9), (queries.TEAM, 5), (queries.ALT, 2)):
            result = self.ask(fn, mode, -1, keys=(), current=0)
            self.assertEqual(result[2:], ('page', 3, -1))

    def test_both_3001_functions_accept_ten_but_read_different_lists(self):
        self.assertEqual(self.ask(queries.ROOM, 10, 1, keys=(20, 24)).middle, 25)
        self.assertEqual(self.ask(queries.PRACTICE, 10, 1, keys=(40, 47)).middle, 48)
        self.assertEqual([queries.QUERIES[fn][2] for fn in (queries.ROOM, queries.PRACTICE)], [368, 392])

    def test_first_last_are_not_min_max(self):
        for flag, expected in ((0, (27, 28, 22)), (1, (28, -1, 21))):
            seq = [self.ask(queries.ROOM, 2, d, flag, (28, 21)) for d in (-1, 0, 1)]
            self.assertEqual(tuple(r.middle for r in seq), expected)
            self.assertEqual([r.direction for r in seq], [-1, 1, 1])

    def test_switch_or_empty_resets_even_negative_direction(self):
        self.assertEqual(self.ask(queries.TEAM, 6, -1, 1, current=5)[2:], ('reset', 0, 1))
        self.assertEqual(self.ask(queries.ALT, 1, -1, keys=())[2:], ('reset', 0, 1))

    def test_omitted_middle_is_not_zero(self):
        for fn, m, short in ((queries.ROOM, 3, 12), (queries.TEAM, 8, 8), (queries.PRACTICE, 11, 12)):
            result = self.ask(fn, m, 0, keys=())
            self.assertEqual((result.width, result.middle, result.direction), (short, None, 1))
            other = self.ask(fn, m, 0, flag=1, keys=())
            self.assertEqual((other.width, other.middle), (short + 4, 0))

    def test_filter_applied_before_choosing_a_cursor(self):
        result = self.ask(queries.ROOM, 9, 1, filter4=True)
        self.assertEqual(result, (11, (1, 2), 'omit', None, 1))
        other = self.ask(queries.TEAM, 6, -1, 1, current=8, filter4=True)
        self.assertEqual(other, (8, (3,), 'first', 21, -1))

    def test_alternate_prefix_and_direction_are_independent_of_flag(self):
        for a, value in enumerate((1, 1, 0, 1, 2, 2)):
            result = self.ask(queries.ALT, a, 1, 1)
            self.assertEqual(result.prefix, (a, value))
            self.assertEqual((result.middle, result.width), (3 if a == 2 else 29, 16))
            self.assertEqual(result, self.ask(queries.ALT, a, 1))

    def test_only_model_reviewed_modes_and_directions(self):
        for fn, m, d in (
            (queries.PRACTICE, 1, 0),
            (queries.ROOM, 5, 1),
            (queries.TEAM, 6, 2),
            (queries.ALT, 6, -1),
        ):
            with self.assertRaises(ValueError):
                self.ask(fn, m, d)


class PagesAndButtons(TestCase):
    def test_clamp_thumb_not_page(self):
        cursor = ui.viewport(3, 0, 7, 1)
        self.assertEqual(cursor, 2)
        self.assertEqual(pages.release(7, cursor, 1), -1)
        self.assertIsNone(pages.release(7, cursor, 0))
        self.assertIsNone(pages.release(2, cursor, 1))
        self.assertEqual(ui.viewport(0, 3, 7, 1), 3)

    def test_same_page_field_different_targets(self):
        self.assertEqual(pages.page_target(0, 1), (572, 648, queries.ROOM))
        self.assertEqual(pages.page_target(2, 1), (572, 648, queries.PRACTICE))
        for t in (1, 3, 4):
            self.assertEqual(pages.page_target(t, 1), (580, 652, queries.ALT))
            self.assertEqual(pages.page_target(t, 2), (580, 648, queries.TEAM))

    def test_wheel_handles_every_sixth_qualifying_event(self):
        old, c = 2, 0
        changes = []
        for i in range(1, 14):
            delta, old, c = pages.wheel(c, 120 if i == 1 else -240 if i < 13 else 60, 4, old)
            if delta is not None:
                changes.append((i, delta, old))
        self.assertEqual(changes, [(1, -1, 1), (7, 2, 3), (13, 0, 3)])

    def test_wheel_uses_signed_division_not_floor(self):
        self.assertEqual(pages.wheel(0, -119, 4, 1), (0, 1, 1))
        self.assertEqual(pages.wheel(0, 239, 4, 1), (-1, 0, 1))
        self.assertEqual(pages.wheel(0, -240, 0, 2), (2, 2, 1))
        with self.assertRaises(ValueError):
            pages.wheel(0, 65535, 4, 1)

    def test_pending_mode_is_consumed_only_when_present(self):
        self.assertEqual(actions.setup(-1, 1, 1), (1, 1, -1))
        self.assertEqual(actions.setup(1, 1, 1), (1, 0, -1))
        self.assertEqual(actions.setup(2, 1, 0), (2, 1, -1))

    def test_radio_order_is_not_tab_order(self):
        self.assertEqual([actions.change(i, 3, 0) for i in range(3)], [1, 0, 2])
        self.assertIsNone(actions.change(1, 0, 0))
        self.assertIsNone(actions.change(1, 2, 1))
        self.assertEqual([actions.change(i, 2, 1, club=True) for i in (0, 1, 2)], [3, 4, 4])

    def test_periodic_and_click_refresh_differ(self):
        for m, fn in ((2, queries.ROOM), (6, queries.TEAM), (10, queries.PRACTICE)):
            self.assertEqual(actions.refresh(m, 0, 0, tick=True), fn)
            self.assertEqual(actions.refresh(m + 2, 0, 0), fn)
            self.assertIsNone(actions.refresh(m + 2, 0, 0, tick=True))
        self.assertEqual(actions.refresh(2, 3, 1, tick=True), queries.ALT)
        self.assertIsNone(actions.refresh(2, 2, 1))

    def test_filtered_mode_is_normalized_only_for_the_buttons(self):
        for m in (1, 2, 5, 6, 9, 10):
            filtered = actions.filter_target(m, 4)
            self.assertEqual((filtered, switches.normalize(filtered)), (m + 2, m))
            self.assertEqual(actions.filter_target(filtered, 0), m)
            self.assertIsNone(actions.filter_target(filtered, 4))
            self.assertIsNone(actions.filter_target(m, 1))

    def test_opening_direct_requires_all_three_conditions(self):
        self.assertEqual(switches.phases(1, 5, 0, 0, 0), ['clear', 'direct', 'options3', 'm5'])
        self.assertEqual(switches.phases(1, 6, 0, 2, 0), ['clear', 'ordinary', 'm6'])
        self.assertEqual(switches.phases(1, 0, 0, 0, 0), ['clear'])
        self.assertEqual(switches.phases(1, 5, 3, 0, 1), ['clear', 'odd'])
        self.assertEqual([switches.child(k) for k in (328, 332)], [37, 38])

    def test_setters_last_write_and_untouched(self):
        sites = [
            switches.Setter(p, 0, 0, k, 32, v)
            for p, k, v in [('clear', 336, 0), ('options', 336, 1), ('m9', 336, 1), ('direct', 328, 1)]
        ]
        result = switches.apply(sites, switches.phases(2, 9, 0, 2, 0))
        self.assertEqual(result, {336: 1})
        self.assertNotIn(328, result)

    def test_team_create_buttons_are_mutually_exclusive(self):
        sites = [switches.Setter('m5', 0, 0, k, 36, 1) for k in (316, 320)]
        self.assertEqual(switches.apply(sites, ['direct', 'm5']), {320: 1})
        self.assertEqual(switches.apply(sites, ['ordinary', 'm5']), {316: 1})


class ActionsOnRows(TestCase):
    keys = (20, 24, 26)

    def test_popup_keeps_slot_not_room_key(self):
        self.assertEqual(menu.popup(0, 1, 410, 258, 4), (0, 0, (410, 258, 4)))
        self.assertEqual(menu.popup(3, 1, 410, 258, 4), (1, 2, (410, 258, 4)))
        self.assertEqual(menu.popup(2, 1, 410, 258, 4), (2, 0, (410, 258, 4)))

    def test_key_and_order_differ_at_same_slot(self):
        find = selection.room_key
        self.assertEqual(find(0, 1, 2, 1, self.keys), ('key', None))
        self.assertEqual(find(0, 2, 2, 1, self.keys), ('order', 24))
        self.assertEqual(find(2, 9, 2, 4, self.keys), ('key', 24))
        self.assertEqual(find(2, 10, 2, 4, self.keys), ('order', None))

    def test_inspection_minus_one_is_not_no_match(self):
        for t, m in ((0, 3), (0, 4), (2, 11), (2, 12)):
            self.assertEqual(selection.room_key(t, m, 2, 1, self.keys, info=True), ('default', -1))
            self.assertEqual(selection.room_key(t, m, 2, 1, self.keys), ('order', 24))
        self.assertEqual(selection.room_key(0, 1, 2, 1, self.keys, info=True), ('key', None))
        with self.assertRaises(ValueError):
            selection.room_key(0, 2, 2, 3, self.keys, info=True)

    def test_draw_skips_empty_but_ordinal_lookup_includes_it(self):
        for t, m in ((0, 2), (2, 10)):
            seen = selection.placed_keys(t, m, 2, self.keys, empty=(20,))
            self.assertEqual(seen, {0: 24, 1: 26})
            self.assertEqual(selection.room_key(t, m, 2, 0, self.keys)[1], 20)
            self.assertEqual(selection.room_key(t, m, 2, 1, self.keys, info=True)[1], 24)
            self.assertEqual(selection.placed_keys(t, m - 1, 2, self.keys, empty=(20,)), {4: 24, 6: 26})

    def test_empty_node_from_update_then_draw(self):
        nodes = [Entry(k, i) for i, k in enumerate(self.keys, 1)]
        new = updates.update(nodes, 368, 2, 0, 1, 3, 20)[0]
        remaining = [r.key for r in new]
        empty = [r.key for r in new if r.rev is None]
        self.assertEqual(remaining, list(self.keys))
        self.assertEqual(selection.placed_keys(0, 2, 2, remaining, empty=empty)[0], 24)
        self.assertEqual(selection.room_key(0, 2, 2, 0, remaining)[1], 20)

    def test_pointer_test_is_not_the_source_of_the_key(self):
        self.assertEqual(selection.enter(0, 1, False, 1, False), 'pointer')
        self.assertEqual(selection.enter(0, 1, False, 0, False), '7127C0')
        self.assertEqual(selection.enter(2, 1, False, 1, False), '7131B0')

    def test_enabled_state_three_still_stops(self):
        self.assertEqual(rows.status(368, 3, False), (True, 3))
        for t in (0, 2):
            self.assertEqual(selection.enter(t, 3, True, 0, True), 'state')
            self.assertEqual(selection.enter(t, 0, False, 0, True), 'state')

    def test_second_string_proposes_different_dialog_modes(self):
        self.assertEqual([selection.enter(t, 1, True, 0, True) for t in (0, 2)], ['18:2', '18:7'])
        self.assertEqual(selection.team(selection.TEAM, selection.Team(second=True)), ('18:5', None))

    def test_observer_check_is_tab_one_only_and_precedes_club_prompt(self):
        self.assertEqual(
            [selection.double(t, 1, 1, 1, 0) for t in range(5)],
            [selection.ORDINARY, selection.WATCH, selection.PRACTICE, selection.CLUB, selection.CLUB],
        )
        self.assertEqual(selection.double(1, 0, 1, 1, 7), selection.TEAM)
        self.assertEqual(selection.double(1, 1, 2, 1, 0), selection.CLUB)

    def test_team_state_and_watch_state_differ(self):
        x = selection.Team(state=1, row98=3)
        self.assertEqual(selection.team(selection.TEAM, x), ('state', None))
        self.assertEqual(selection.team(selection.WATCH, x), ('712F50', None))
        for v in (-4, -3, -2, -1):
            x = selection.Team(row92=v)
            self.assertEqual(selection.team(selection.WATCH, x), ('row92', None))
            self.assertEqual(selection.team(selection.TEAM, x), ('712AE0', None))

    def test_mode_write_can_precede_club_mismatch(self):
        x = selection.Team(row98=6, g5708=1, g4256=7, row4=8)
        self.assertEqual(selection.team(selection.WATCH, x), (selection.OTHER, 1))
        self.assertEqual(selection.team(selection.WATCH, x._replace(g5713=1)), (selection.OTHER, None))
        self.assertEqual(selection.team(selection.TEAM, x), (selection.OTHER, None))
        self.assertEqual(selection.team(selection.WATCH, x._replace(pointer=False)), ('pointer', None))


class QuickActions(TestCase):
    def test_one_immediate_button_across_three_tabs(self):
        result = [quick.quick(18, t, 0, 1, 1) for t in range(3)]
        self.assertEqual(
            [(x.op, x.mark, x.write) for x in result], [(3007, 0, None), (7099, 1, None), (3007, 1, None)]
        )
        self.assertEqual(quick.quick(18, 2, 1, 1, 1).mark, 1)

    def test_direct_writes_before_reading_the_three_dwords(self):
        a, b = [quick.quick(n, 1, 0, 1, 1, old=3) for n in (37, 38)]
        self.assertEqual((a.write, a.fields), (0, (6776, 6788, 6796, 6780)))
        self.assertEqual((b.write, b.fields), (6, (6776, 6792, 6800, 6784)))
        self.assertEqual((a.room, b.room), ((6788, 6796), (6792, 6800)))
        self.assertEqual(quick.quick(18, 1, 1, 1, 1, old=6).fields, b.fields)

    def test_7099_does_not_require_mark_or_flag_a(self):
        for p, a in ((0, 0), (1, 1)):
            q = quick.quick(38, 1, p, a, 1)
            self.assertEqual((q.op, q.width, q.mark), (7099, 15, 0))
        self.assertEqual(quick.quick(38, 1, 2, 1, 1).op, 8005)

    def test_two_lengths_for_the_same_8005_arm(self):
        q = quick.quick(38, 1, 0, 1, 0)
        self.assertEqual((q.op, q.width, q.fields, q.arg, q.mark), (8005, 14, (6776, 6792, 6800), 1, 1))
        q = quick.quick(38, 1, 0, 0, 2)
        self.assertEqual((q.op, q.width, q.fields, q.write, q.first), (8005, 4, (), 6, None))
        self.assertEqual(join.team_sources(1, 3), (6776, 6788, 6796))

    def test_club_stop_does_not_touch_mode(self):
        for t in (1, 3, 4):
            self.assertEqual(quick.quick(37, t, 0, 1, 1, 1, 0), quick.Quick(quick.CLUB))
        self.assertEqual(quick.quick(37, 2, 0, 1, 1), quick.Quick('–'))

    def test_settings_are_not_always_dialogs(self):
        for child in (19, 35):
            self.assertEqual(
                [quick.quick(child, t, 1, 1, 1).target for t in (0, 1, 2)], ['–', '18:13', '18:12']
            )
            self.assertEqual(quick.quick(child, 1, 1, 1, 0).target, '18:10')
            q = quick.quick(child, 1, 2, 1, 1)
            self.assertEqual((q.op, q.arg, q.mark), (8005, 0, 0))

    def test_room_creation_checks_signed_remainder_on_tab_zero_only(self):
        self.assertEqual(quick.create(21, 0, 102, 0, 0, 0, 0, 0)[0], 'T_MSG_MENTOR_007')
        self.assertEqual(quick.create(21, 0, -98, 0, 0, 0, 0, 0), ('18', 1, 0, 0))
        self.assertEqual(quick.create(21, 2, 102, 0, 0, 0, 0, 0), ('18', 6, 0, 0))

    def test_team_creation_uses_nonzero_not_equality_to_one(self):
        self.assertEqual(quick.create(20, 1, 0, 2, 0, 1, 0, 2)[0], quick.CLUB)
        self.assertEqual(quick.create(36, 1, 0, 2, 7, 1, 1, 2), ('18+cmd2', 4, 1, 0))
        self.assertEqual(quick.create(36, 1, 0, 1, -1, 1, 1, 2), ('18', 4, 0, 6))
        self.assertEqual(quick.create(36, 1, 0, 0, 0, 1, 2, 2), ('18', 4, 0, 0))

    def test_success_like_branch_is_layer_specific(self):
        self.assertEqual(
            [quick.reply(scope, 1, 0) for scope in ('Lobby', 'Room', 'VSLobby')], ['19:33', '+189=1', '+1068=4']
        )
        self.assertEqual(quick.reply('Room', 0, 0), '+189=0')
        self.assertEqual(quick.reply('Room', 0, -1), '–')
        self.assertEqual(
            [quick.reply('Lobby', 1, n) for n in (-20, -10, -1)],
            ['T_MSG_MATCH_073', 'T_MSG_MATCH_074', 'T_MSG_MATCH_075'],
        )

    def test_active_popup_skips_mark_clear(self):
        self.assertEqual(quick.notice(3008, 1, 1, 1, 0, 0), quick.Notice(clear1028=1))
        self.assertEqual(quick.notice(8006, 1, 1, 0, 0, 0), quick.Notice())
        self.assertEqual(quick.notice(3008, 0, 0, 1, 0, 0), quick.Notice())

    def test_mark_clear_precedes_conditional_popup_store(self):
        for old in (8, 31):
            self.assertEqual(quick.notice(3008, 1, 0, 0, 1, old), quick.Notice(clear756=1, argument=41))
        self.assertEqual(quick.notice(8006, 1, 0, 0, 1, 0), quick.Notice(1, 0, 32, 1, 224, 220))
        self.assertEqual(quick.notice(7100, None, None, None, 0, 8), quick.Notice(0, 0, 33, 0, 616, 644))


class ByNumber(TestCase):
    def test_prefix_before_digit_classification(self):
        self.assertEqual(shortcut.shortcut(0, '01234'), ('0123', '715470', 0, 123))
        self.assertEqual(shortcut.shortcut(1, '1234a'), ('1234', '715470', 1, 1234))
        self.assertEqual(shortcut.shortcut(1, '0000'), ('0000', '715470', 1, 0))
        self.assertEqual(shortcut.shortcut(2, '0024'), ('0024', '715470', 2, 24))

    def test_empty_non_digit_and_outside_example_domain(self):
        self.assertEqual(shortcut.shortcut(0, '')[1], 'empty')
        for v in (' 42', '-1', '3a'):
            self.assertEqual(shortcut.shortcut(1, v, 1, 0)[1], 'MATCH_039')
        for v in ('１', '2\x004'):
            with self.assertRaises(ValueError):
                shortcut.shortcut(0, v)

    def test_team_only_prompt(self):
        self.assertEqual(
            [shortcut.shortcut(t, '0024', 1, 0)[1] for t in range(5)],
            ['715470', 'CLUB_022', '715470', 'CLUB_022', 'CLUB_022'],
        )
        self.assertEqual(shortcut.shortcut(4, '0024', 1, 7)[2:], (1, 24))

    def test_status_without_details_stops_after_eight_bytes(self):
        for t in (0, 1, 2, 3):
            self.assertEqual(shortcut.path(t, -20), (0, 1))
        self.assertEqual(shortcut.path(3, 0), (0, 1))
        self.assertEqual(shortcut.outcome(1, -5, None, None, None, None, None), 'CLUB_023')

    def test_101_bytes_can_be_two_different_reads(self):
        steps = shortcut.path(2, 0, 1)
        team = lists.path(8002, 1, 1)
        self.assertEqual((len(steps), sum(shortcut.WIDTHS[i] for i in steps)), (17, 101))
        self.assertEqual((len(team), lists.size(8002, team)), (21, 101))

    def test_shorter_lists_for_the_lookup(self):
        for t, n, width in ((0, 0, 91), (2, 2, 111), (0, 6, 151), (1, 0, 86)):
            self.assertEqual(sum(shortcut.WIDTHS[i] for i in shortcut.path(t, 0, n)), width)
        self.assertNotIn(14, shortcut.path(1, 0))
        with self.assertRaises(ValueError):
            shortcut.path(0, 0, 7)

    def test_level_gate_inclusive_both_ways(self):
        self.assertEqual(
            [shortcut.outcome(0, 0, 1, 0, 3, 19, level) for level in (15, 16, 22, 23)],
            ['MATCH_037', '7127C0', '7127C0', 'MATCH_037'],
        )
        self.assertEqual(shortcut.outcome(0, 0, 1, 0, -1, 19, 6), '7127C0')

    def test_practice_lookup_does_not_follow_double_click(self):
        self.assertEqual([shortcut.outcome(2, 0, 1, s, -1, 19, 6) for s in (0, 1)], ['7127C0', '18:2'])
        self.assertEqual([selection.enter(2, 1, s, 0, True) for s in (0, 1)], ['7131B0', '18:7'])

    def test_team_state_one_and_two(self):
        self.assertEqual(shortcut.outcome(1, 0, 1, 0, None, None, None), '712AE0')
        self.assertEqual(selection.team(selection.TEAM, selection.Team(state=1))[0], 'state')
        self.assertEqual(shortcut.outcome(1, 0, 2, 0, None, None, None), 'MATCH_045')
        self.assertEqual(shortcut.outcome(0, 0, 2, 0, 0, 19, 6), 'MATCH_043')
