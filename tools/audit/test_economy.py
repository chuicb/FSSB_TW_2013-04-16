"""Synthetic character, shop and inventory checks. No PE, PAK, client, traffic or Capstone."""

from collections import Counter, defaultdict
from math import nextafter
from types import SimpleNamespace
from unittest import TestCase
from xml.etree.ElementTree import fromstring

import advancement as level
import bag_flags as masks
import balances
import char_feature as profile
import growth
import inventory
import purchases
import receipts
import shop_fields as fields
import skill_bag as bag
import skill_lists as skills
from assets import INVERT, Scan
from skill_flags import Flag


def asm(*lines):
    return [(i, line.partition(' ')[0], line.partition(' ')[2]) for i, line in enumerate(lines)]


class LocalGrowth(TestCase):
    def test_each_divisor_row_has_its_own_sentinel(self):
        flat = ([2, 3] + [-1] * 8) * 4 + list(range(1, 11))
        self.assertEqual(list(growth.divisor_rows(flat)), [(2, 3)] * 4 + [tuple(range(1, 11))])
        with self.assertRaisesRegex(ValueError, 'five rows'):
            list(growth.divisor_rows(flat[:-1]))

    def test_invalid_divisor_or_non_sentinel_after_end(self):
        for row in [[-1], [0], [-2], [3, -1, 7]]:
            with self.subTest(row=row), self.assertRaisesRegex(ValueError, 'sentinel'):
                list(growth.divisor_rows((row + [-1] * (10 - len(row))) * 5))

    def test_fill_width_is_bytes_not_elements(self):
        lines = ['', 'u[0] = 5;', 'memset(&u[1], 255, 8);', 'u[3] = 7;']
        self.assertEqual(growth.c_array(lines, 1, 'u', 4), [(5, 1), (-1, 2), (-1, 2), (7, 3)])
        with self.assertRaisesRegex(ValueError, 'overshoot'):
            growth.c_array(lines, 1, 'u', 2)
        lines[2] = 'memset(&u[1], 255, 7);'
        with self.assertRaisesRegex(ValueError, 'array'):
            growth.c_array(lines, 1, 'u', 3)

    def test_pairing_requires_value_and_advance(self):
        code = asm('mov dword ptr [ebp - 0x20], 5', 'mov dword ptr [ebp - 0x1c], 0xffffffff')
        pairs = [(5, 3), (-1, 4)]
        self.assertEqual(list(growth.paired(code, 0x20, pairs)), [(5, 0, 3), (-1, 1, 4)])
        with self.assertRaisesRegex(ValueError, 'initializer'):
            list(growth.paired(code, 0x20, pairs[::-1]))
        with self.assertRaisesRegex(ValueError, 'base'):
            list(growth.paired(code, 0x1C, pairs))

    def test_inclusive_level_and_common_multiples_only_once(self):
        self.assertEqual(growth.increments(1, 12, (2, 3)), (2, 3, 4, 6, 8, 9, 10, 12))
        self.assertEqual(growth.increments(16, 15, (2,)), ())

    def test_advanced_position_does_not_replay_first_fifteen_levels(self):
        bases = {p: [growth.Base(i, 1, (2,)) for i in range(14)] for p in (2, 3)}
        self.assertEqual(growth.evaluate(bases, 2, 16), tuple(range(8, 20)) + (12, 13))
        self.assertEqual(growth.evaluate(bases, 3, 15), tuple(range(14)))
        self.assertEqual(growth.evaluate(bases, 3, 16), tuple(range(1, 13)) + (12, 13))

    def test_no_default_position(self):
        self.assertEqual([growth.first(p) for p in range(7)], [1, 1, 1, 16, 16, 16, 16])
        for p in (-1, 7):
            with self.assertRaisesRegex(ValueError, 'position'):
                growth.first(p)

    def test_episode_is_only_collected_by_gameplay(self):
        a, b = [Scan(lambda *_: None, gameplay=opt) for opt in (True, False)]
        for sc in (a, b):
            sc.markup('episode', 'episode.bml', b'<root><characterlist/></root>'.translate(INVERT))
        self.assertIn(growth.CAST, a.game_config)
        self.assertNotIn(growth.CAST, b.game_config)
        self.assertEqual(a.refs, b.refs)

    def test_episode_uses_stage_level_and_cast_position_not_name_suffix(self):
        cast = fromstring('<c><p><name>A_SG</name><position>1</position><level>4</level></p></c>')
        stages = fromstring(
            '<s><ep><st><map>3</map><character><name>A_SG</name><level>8</level></character>'
            '<character><name>A_SG</name><level>9</level></character></st></ep></s>'
        )
        self.assertEqual(
            list(growth.roster(cast, stages)),
            [
                (0, 0, 3, 1, 2, 0, 'A_SG', 1, 8),
                (0, 0, 3, 2, 2, 0, 'A_SG', 1, 9),
            ],
        )
        cast[0].find('name').text = 'a_sg'
        with self.assertRaisesRegex(ValueError, 'no characterlist'):
            list(growth.roster(cast, stages))

    def test_cast_tie_or_explicit_statlist_needs_new_review(self):
        p = '<p><name>A</name><position>1</position></p>'
        with self.assertRaisesRegex(ValueError, 'tie'):
            list(growth.roster(fromstring('<c>' + p * 2 + '</c>'), ()))
        with self.assertRaisesRegex(ValueError, 'statlist'):
            list(growth.roster(fromstring('<c><p><statlist/></p></c>'), ()))

    def test_each_side_has_a_first_slot(self):
        for n in (2, 4, 6):
            self.assertEqual(growth.slots(1, n), (0, 1, 1))
            self.assertEqual(growth.slots(n // 2 + 1, n), (1, 6, 1))
        self.assertEqual(growth.slots(6, 6), (1, 8, 0))
        for i, n in ((0, 2), (3, 2), (3, 5)):
            with self.assertRaisesRegex(ValueError, 'seat'):
                growth.slots(i, n)


class ResultLevels(TestCase):
    def test_no_level_fields_without_gate(self):
        self.assertEqual(
            level.project(False, 0, 30, None, None, 1, 100, None, 3),
            (False, 30, False, False, '—', False, False, 30),
        )
        with self.assertRaisesRegex(ValueError, 'A fields'):
            level.project(False, 0, 30, 31, 30, 0, 100, 110, 3)
        with self.assertRaisesRegex(ValueError, 'A fields'):
            level.project(False, 1, 30, 31, None, 1, 100, 110, 3)

    def test_reading_does_not_mean_either_level_store(self):
        result = level.project(False, 2, 43, 44, 43, 0, 100, 150, 3)
        self.assertEqual(result.action, '本頁')
        self.assertFalse(result.early or result.late)
        self.assertEqual((result.at_tick, result.final), (43, 43))

    def test_old_vs_new_level_at_the_45_boundary(self):
        args = 1, 43, 45, 43, 0, 100, 150, 3
        regular, ex = (level.project(b, *args) for b in (False, True))
        self.assertEqual((regular.early, regular.at_tick, regular.active), (True, 45, False))
        self.assertEqual((ex.early, ex.at_tick, ex.action), (False, 43, '79:0'))
        self.assertTrue(regular.late and ex.late)
        self.assertEqual(regular.final, ex.final)

    def test_ex_alone_accepts_equal_upper_bound(self):
        for ex in (False, True):
            self.assertEqual(
                [level.project(ex, 1, 30, 31, 31, 0, 100, hi, 3).active for hi in (99, 100, 101)],
                [False, ex, True],
            )

    def test_time_interval_includes_left_but_not_right(self):
        times = (nextafter(2.5, 0), 2.5, nextafter(5, 0), 5)
        for ex in (False, True):
            self.assertEqual(
                [level.project(ex, 1, 30, 31, 30, 0, 100, 110, t).active for t in times],
                [False, True, True, False],
            )

    def test_channel_limit_is_a_distinct_strict_comparison(self):
        for enabled, limit, expect in ((0, 40, False), (1, 41, False), (1, 40, True)):
            x = level.project(False, 1, 40, 41, limit, enabled, 90, 110, 3)
            self.assertEqual(x.notice, expect)
            self.assertEqual(x.action, '頻道提示' if expect else '本頁')

    def test_only_active_ex_notice_is_cleared(self):
        for ex, t, remaining in ((True, 3, False), (True, 5, True), (False, 3, True)):
            x = level.project(ex, 1, 40, 41, 40, 1, 100, 101, t)
            self.assertTrue(x.notice)
            self.assertEqual(x.after, remaining)

    def test_title_and_value_have_different_index_spaces(self):
        self.assertEqual(list(level.requests(False, 11, 7, 12)), [(level.TITLE, 11, 8), (level.VALUE, 23, 13)])
        self.assertEqual(
            list(level.requests(True, 11, 7, 12)),
            [(level.TITLE, 11, 8), (level.VALUE, 23, 3), (level.VALUE, 22, 2)],
        )

    def test_popup_increments_before_division_and_keeps_zero_request(self):
        self.assertEqual(list(level.requests(True, 1, 3, 9))[1:], [(level.VALUE, 3, 0), (level.VALUE, 2, 2)])
        self.assertEqual(list(level.requests(True, 1, 3, 8))[1:], [(level.VALUE, 3, 9)])

    def test_sign_extension_and_remainder_truncate_toward_zero(self):
        self.assertEqual(list(level.requests(True, 0, -1, -12)), [(level.TITLE, 0, 0), (level.VALUE, 1, -1)])
        for y in (-32769, 32768):
            with self.assertRaisesRegex(ValueError, 'pair'):
                list(level.requests(True, 0, 0, y))


class ProfileAndBalance(TestCase):
    def test_6011_gate_precedes_the_count(self):
        for scope in ('Lobby', 'ClubLobby', 'Item', *profile.SHOPS):
            self.assertEqual(profile.size(scope, 0, -1), 4)
            self.assertEqual(profile.size(scope, 2, 7), 4)
        with self.assertRaisesRegex(ValueError, 'count'):
            profile.size('Item', 1, -1)
        with self.assertRaisesRegex(ValueError, 'scope'):
            profile.shape('Unknown')

    def test_119_bytes_three_different_reasons(self):
        cases = [('Lobby', 8), ('SkillShop', 8), ('Item', 10)]
        self.assertEqual([profile.size(scope, 1, n) for scope, n in cases], [119] * 3)
        self.assertEqual([profile.size(scope, 1, 0) for scope, n in cases], [87, 79, 79])
        self.assertEqual(len({profile.shape(scope) for scope, n in cases}), 3)

    def test_prefix_word_and_loop_relative_positions(self):
        lobby = list(profile.offsets('Lobby'))
        self.assertEqual(lobby[5], (15, 'prefix', 20, 0))
        self.assertEqual(lobby[15:18], [(2, 'prefix', 71, 0), (2, 'prefix', 73, 0), (4, 'prefix', 75, 0)])
        self.assertEqual(lobby[18:], [(4, 'i', 79, 4), (4, 'n', 79, 4), (4, 'n', 83, 4)])
        self.assertEqual(list(profile.offsets('ItemShop'))[18:], [(4, 'i', 79, 5), (1, 'i', 83, 5)])

    def test_same_loop_shape_does_not_mean_same_stores(self):
        self.assertEqual(profile.direct('ItemShop'), {})
        self.assertEqual(profile.direct('MyItemShop'), {16: 4268})
        self.assertEqual(profile.direct('SkillShop')[10], 3912)
        self.assertEqual(profile.direct('MySkillShop')[11], 3916)
        self.assertNotIn(19, profile.direct('SkillShop'))
        self.assertEqual(profile.direct('Lobby')[19], 4240)

    def test_induction_can_skip_lookup_not_item(self):
        code = asm(
            'mov dword ptr [ebp - 4], 0',
            'jmp 0x5',
            'mov edx, dword ptr [ebp - 4]',
            'add edx, 1',
            'mov dword ptr [ebp - 4], edx',
            'mov eax, dword ptr [ebp - 4]',
            'cmp eax, dword ptr [ebp - 8]',
            'jge 0xd',
            'call copy',
            'je 0xb',
            'call lookup',
            'call copy',
            'jmp 0x2',
            'ret',
        )
        pos = {i: i for i, _, _ in code}
        profile.iteration(code, pos, 6, 13, [8, 11])
        code[9] = (9, 'je', '0xc')
        with self.assertRaisesRegex(ValueError, 'skipped copy'):
            profile.iteration(code, pos, 6, 13, [8, 11])
        code[3] = (3, 'add', 'edx, 2')
        with self.assertRaisesRegex(ValueError, 'induction'):
            profile.iteration(code, pos, 6, 13, [8, 11])

    def test_pointer_adjustment_is_applied_once(self):
        code = asm(
            'mov edx, dword ptr [ecx + 0x5c]',
            'call edx',
            'mov dword ptr [ebp - 8], eax',
            'mov ecx, dword ptr [ebp - 8]',
            'add ecx, 0xfd8',
            'mov dword ptr [ebp - 0x14], ecx',
            'mov eax, dword ptr [ebp - 0x14]',
            'add eax, 0xb4',
            'push eax',
            'call copy',
        )
        self.assertEqual(fields.destination(code, 9), (4236, 1))
        self.assertEqual(fields.info_base(code, 6, 'eax'), (1, 4056))
        code[4] = (4, 'add', 'ecx, 0x20')
        with self.assertRaisesRegex(ValueError, 'info base'):
            fields.destination(code, 9)

    def test_wrong_manager_slot_is_not_v23(self):
        code = asm(
            'mov edx, dword ptr [ecx + 0x5c]',
            'call edx',
            'mov dword ptr [ebp - 8], eax',
            'mov ecx, dword ptr [ebp - 8]',
            'add ecx, 1',
        )
        self.assertEqual(balances.lobby_input(code, 4), 1)
        code[0] = (0, 'mov', 'edx, dword ptr [ecx + 0x60]')
        with self.assertRaisesRegex(ValueError, 'v23'):
            balances.lobby_input(code, 4)

    def test_local_copy_needs_the_correct_later_load(self):
        code = asm(
            'lea ecx, [ebp - 0x10]',
            'push ecx',
            'call copy',
            'mov edx, dword ptr [ecx + 0x5c]',
            'call edx',
            'mov dword ptr [ebp - 8], eax',
            'mov ecx, dword ptr [ebp - 8]',
            'mov edx, dword ptr [ebp - 0x10]',
            'mov dword ptr [ecx + 0x1158], edx',
        )
        f = fields.Field(2, 4, False, *fields.destination(code, 2))
        self.assertEqual((f.offset, f.base), (-16, 'EBP'))
        self.assertEqual(balances.skill_store(code, f, 4440), (4, 8))
        code[7] = (7, 'mov', 'edx, dword ptr [ebp - 0x14]')
        with self.assertRaisesRegex(ValueError, 'temp'):
            balances.skill_store(code, f, 4440)

    def test_emblem_first_closed_interval_wins(self):
        a, b = (4, 8, 12), (2, 12, 15)
        self.assertEqual([balances.emblem(i, [a, b]) for i in (7, 8, 12, 13, 15, 16)], [0, 3, 3, 1, 1, 0])
        self.assertEqual(balances.emblem(12, [b, a]), 1)
        self.assertEqual(balances.emblem(12, [(-1, 10, 15), a]), 0)


class ReadSites(TestCase):
    def test_branch_fallthrough_and_mutually_exclusive_ordinals(self):
        code = asm('je 7', 'call 0xfe0cc4', 'je 5', 'call 0xfe0cc4', 'jmp 6', 'call 0xfe0cc4', 'jne 1', 'ret')
        edges = fields.copy_edges(code, [1, 3, 5])
        fields.check_order(edges, ())
        fields.check_order(edges, (0, 1, 0, 2))
        for bad in ((0,), (1, 0, 2), (0, 1, 2), (0, 0)):
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, 'non-adjacent'):
                fields.check_order(edges, bad)

    def test_repeat_same_site_with_an_inner_non_reading_cycle(self):
        edges = fields.copy_edges(asm('call 0xfe0cc4', 'jne 1', 'jne 0', 'ret'), [0])
        self.assertEqual(edges, {(None, 0), (0, 0), (0, None)})
        fields.check_order(edges, (0,) * 5)

    def test_indirect_jump_and_missing_return_do_not_imply_empty_path(self):
        for lines in (('call 0xfe0cc4', 'jmp eax'), ('call 0xfe0cc4',), ('call other', 'ret')):
            with self.assertRaises(ValueError):
                fields.copy_edges(asm(*lines), [0])

    def test_byte_header_is_not_a_dword_header(self):
        lines = ['', 'n = *a2;', 'p = a2[1];', 'm = *(_WORD *)Src;', 'Src = (char *)Src + 2;']
        for typ, width in [('_DWORD', 4), ('unsigned int', 4), ('_BYTE', 1)]:
            c = SimpleNamespace(sigs={9: f'f({typ} *a2, int b)'}, lines=lines, line={9: 1}, stops={9: 5})
            self.assertEqual(list(fields.source_steps(c, 9)), [(1, width), (2, width), (3, 2)])
        # The cast converts the fetched value, not the type of the cursor (621AE0 and 6666C0).
        lines[1] = 'tag = (_DWORD *)*a2;'
        c.sigs[9] = 'f(_DWORD *a2, int b)'
        self.assertEqual(list(fields.source_steps(c, 9)), [(1, 4), (2, 4), (3, 2)])
        lines[4] = 'Other = (char *)Src + 2;'
        with self.assertRaisesRegex(ValueError, 'cursor step'):
            list(fields.source_steps(c, 9))

    def test_reordered_equal_width_arms_and_merged_triplet(self):
        fn = 0x858540
        lines = defaultdict(str)
        for i in (609273, 609275, 609277, 609300, 609374, 609376):
            lines[i] = 'v = *(_DWORD *)Src;'
            lines[i + 1] = 'Src = (char *)Src + 4;'
        c = SimpleNamespace(sigs={fn: 'f(int *a2, int b)'}, lines=lines, line={fn: 609273}, stops={fn: 609378})
        self.assertEqual([i for i, _ in fields.source_steps(c, fn)][3:], [609374, 609376, 609300])
        fn = 0x643D60
        for i in range(379437, 379460, 2):
            lines[i] = 'v = *Src;'
            lines[i + 1] = f'Src = (char *)Src + {1 if i == 379459 else 4};'
        c = SimpleNamespace(sigs={fn: 'f(int *a2, int b)'}, lines=lines, line={fn: 379437}, stops={fn: 379461})
        self.assertEqual(list(fields.source_steps(c, fn))[9:], [(379455, 4), (379457, 4), (379459, 1)] * 2)


class Offer(TestCase):
    def test_command_first_word_not_display_mode(self):
        for kind in (2, 3, 8):
            self.assertEqual(purchases.length(kind, 0, -1), 41)
        self.assertEqual(purchases.length(4, 2, 4), 8)

    def test_option_stop_range_is_inclusive(self):
        for option in (-1, 3, 4100, 4200):
            self.assertEqual(purchases.length(2, 2, option), 81)
        for option in (0, 4099, 4201):
            self.assertEqual(purchases.length(2, 2, option), 82)

    def test_pairs_use_the_product_not_the_sum(self):
        self.assertEqual(purchases.length(3, 3, 1, ((), ())), 41 + 60 + 1 + 9 * 6 + 5 * 2)
        self.assertEqual(purchases.length(3, 0, 1, ((), ())), 52)

    def test_rows_choices_and_leaves_are_distinct(self):
        self.assertEqual(purchases.length(2, 2, 5, (((1, 2), ()),)), 179)
        self.assertEqual(purchases.length(2, 2, 5, (((0,),),)), 121)
        with self.assertRaisesRegex(ValueError, 'leaf count'):
            purchases.length(2, 2, 5, (((-1,),),))

    def test_width_of_counts_is_not_the_size_of_their_elements(self):
        with self.assertRaisesRegex(ValueError, 'group byte'):
            purchases.length(2, 1, 1, ((),) * 256)
        with self.assertRaisesRegex(ValueError, 'signed choice'):
            purchases.length(2, 1, 1, (((0,) * 32768,),))

    def test_item_exemption_does_not_erase_basic_amount(self):
        for code in (3001301, 3001401, 3001411):
            self.assertEqual(purchases.quote(code, 1, 90, 0, (8, 11)), (0, 90, 0, None, None))
        self.assertEqual(purchases.quote(3001412, 1, 90, 0, (8, 11))[:3], (8, 90, 0))

    def test_total_cash_and_total_point_are_not_reversed(self):
        self.assertEqual(purchases.quote(1, 0, 100, 1, (7, 12)), (100, 12, 0, 12, 'T_INFO_DATA_011'))
        self.assertEqual(purchases.quote(1, 0, 100, 0, (7, 12)), (107, 0, 0, 7, 'T_INFO_DATA_010'))
        self.assertEqual(purchases.quote(1, 2, 100, None, None), (0, 0, 100, None, None))

    def test_minus_one_still_has_a_format_key(self):
        self.assertEqual(purchases.quote(1, 2, 100, 0, (-1, 7)), (0, 0, 100, -1, 'T_INFO_DATA_010'))
        self.assertEqual(purchases.quote(1, 2, 100, 1, (7, 0)), (0, 0, 100, 0, 'T_INFO_DATA_011'))


class Receipt(TestCase):
    def test_sentinel_stops_before_status(self):
        for scope in receipts.LOOKAHEAD:
            self.assertEqual(receipts.ordinals(scope, -1, 11), (0,))
        with self.assertRaisesRegex(ValueError, 'reviewed first tag'):
            receipts.ordinals('SpecialClothesShop', 2)

    def test_status_eleven_and_twelve_have_layer_specific_width(self):
        for r in (11, 12):
            self.assertEqual(receipts.ordinals('ItemShop', 2, r), (0, 1, 2, 3, 4, 8))
            self.assertEqual(receipts.ordinals('ItemShop', 0, r), (0, 1, 5, 6, 7, 8))
            self.assertEqual(receipts.ordinals('Channel', 2, r), (0, 1, 2, 3, 4, 5))
            self.assertEqual(receipts.ordinals('Item', 2, r), (0, 1, 2, 3, 4))

    def test_my_item_shop_two_bytes_precede_the_optional_word(self):
        for t in (0, 1):
            self.assertEqual(receipts.ordinals('MyItemShop', t, 11), tuple(range(7)))
            self.assertEqual(receipts.ordinals('MyItemShop', t, 0), (0, 1, 2, 3, 4, 6))
        self.assertEqual(receipts.ordinals('MyItemShop', 4, 11), (0, 1, 2, 5, 6))

    def test_next_tag_is_not_necessarily_last(self):
        self.assertEqual(receipts.ordinals('Item', 3, 0), (0, 1, 2, 4, 5, 6))
        p = (0, 1, 5, 8, 9, 10)
        for byte, gate in ((23, False), (22, True), (243, True)):
            self.assertEqual(receipts.ordinals('ItemShop', 3, 0, byte, gate), p)
        self.assertEqual(receipts.ordinals('ItemShop', 3, 0, 23, True), p + (11,))

    def test_byte_dispatch_does_not_wrap_the_sum(self):
        indices = [i % 25 for i in range(41)]
        targets = list(range(25))
        self.assertEqual(receipts.dispatch_byte(27, indices, targets), 15)
        for b in (28, 243, 244, 255):
            self.assertEqual(receipts.dispatch_byte(b, indices, targets), 0x6DAF59)
        indices[36] = 25
        with self.assertRaisesRegex(ValueError, 'jump table'):
            receipts.dispatch_byte(23, indices, targets)

    def test_pe_prefix_follows_compare_instead_of_concatenating(self):
        code = asm(
            'call copy',
            *(['nop'] * 4),
            'mov ecx, 1',
            'test ecx, ecx',
            'je 0x12',
            'cmp dword ptr [ebp - 4], -1',
            'jne 0xb',
            'jmp 0x12',
            'call copy',
            'call copy',
            'cmp dword ptr [ebp - 8], 0xb',
            'je 0x10',
            'jmp 0x11',
            'call copy',
            'call copy',
            'ret',
        )
        sites = [
            fields.Site(pc, 4, True, 0, fields.frame(-4 * (i + 1))) for i, pc in enumerate((0, 11, 12, 16, 17))
        ]
        self.assertEqual(receipts.prefix(code, sites, 4, -1, 0), (0,))
        self.assertEqual(receipts.prefix(code, sites, 4, 2, 0), (0, 1, 2, 4))
        self.assertEqual(receipts.prefix(code, sites, 4, 2, 11), (0, 1, 2, 3, 4))
        code[13] = (13, 'cmp', 'dword ptr [ebp - 0x4c], 1')
        code[14] = (14, 'jle', '0x10')
        with self.assertRaisesRegex(ValueError, 'ambiguous'):
            receipts.prefix(code, sites, 4, 2, 0)

    def test_complete_physical_coverage_without_a_single_full_read(self):
        paths = [receipts.ordinals('ItemShop', *args) for args in receipts.cases('ItemShop')]
        self.assertEqual(set().union(*paths), set(range(12)))
        self.assertLess(max(map(len, paths)), 12)


class Inventory(TestCase):
    def test_catalog_prefix_does_not_always_have_a_count(self):
        for scope in ('Lobby', 'ClubLobby', 'ItemShop'):
            for tag, expected in ((5, (0,)), (4, (0, 1)), (1, (0, 1)), (2, (0, 1, 2))):
                self.assertEqual(inventory.catalog(scope, tag, 0), expected)
        self.assertEqual(inventory.catalog('Item', None, 0), (0, 1, 2, 3))

    def test_club_uses_one_triplet_per_row(self):
        a, b = [inventory.catalog('ClubLobby', 2, 2, f) for f in (1, 0)]
        self.assertEqual(len(a), len(b))
        self.assertEqual(set(a) - set(b), {9, 10, 11})
        self.assertEqual(set(b) - set(a), {12, 13, 14})
        self.assertEqual((a.count(7), a.count(9), b.count(12)), (10, 2, 2))

    def test_catalog_row_progress_varies_by_consumer(self):
        def first(scope):
            return next(
                size for tag, _, n, _, _, size in inventory.variants(6068, scope) if tag in (None, 2) and n == 1
            )

        self.assertEqual([first(s) for s in inventory.CATALOG], [70, 122, 122, 118])

    def test_68_bytes_only_one_has_an_option_triple(self):
        paths = [path for *_, path, size in inventory.variants(6066, 'MyItemShop') if size == 68]
        self.assertEqual(len(paths), 3)  # tags 1 and -2 have the same width
        a, b = inventory.owned('MyItemShop', ((1, 0),)), inventory.owned('MyItemShop', ((0, 1),))
        self.assertEqual(set(paths), {a, b})
        self.assertEqual((len(a), len(b)), (19, 19))
        self.assertEqual((a[-2:], b[-5:]), ((21, 22), (18, 19, 20, 21, 22)))

    def test_trailing_byte_is_outside_row_loop(self):
        self.assertEqual(inventory.owned('MyItemShop', ()), (0, 1, 2, 3, 22))
        p = inventory.owned('MyItemShop', ((0, 1), (2, 2)))
        self.assertEqual([p.count(i) for i in (13, 18, 19, 20, 21, 22)], [1, 3, 3, 3, 2, 1])

    def test_item_zero_count_has_a_fixed_pair_unless_skipped(self):
        self.assertEqual(inventory.owned('Item', ((0, 0),))[-2:], (13, 14))
        self.assertEqual(inventory.owned('Item', ((0, 2),))[-4:], (15, 16, 15, 16))
        self.assertEqual(inventory.owned('Item', (), True), ())
        with self.assertRaisesRegex(ValueError, 'nonnegative'):
            inventory.owned('Item', ((0, -1),))

    def test_action_checks_mark_before_the_other_field(self):
        for other in (0, 1):
            self.assertEqual(inventory.action(10, other), 0x74EED2)
            self.assertEqual(inventory.action(1, other), 0x74F2AA)
        self.assertEqual(inventory.action(0, 1), 0x74EFC2)
        self.assertEqual(inventory.action(0, 0), 0x74F0DD)

    def test_store_in_a_different_arm_does_not_reach_the_compare(self):
        slot = 'dword ptr [ebp - 4]'
        code = asm(f'mov {slot}, 0', 'je 4', f'mov {slot}, 1', 'ret', f'cmp {slot}, 0', 'ret')
        self.assertEqual(inventory.reaching_values(code, 0, 4, slot), {0})
        code[3] = (3, 'jmp', '4')
        self.assertEqual(inventory.reaching_values(code, 0, 4, slot), {0, 1})
        code[2] = (2, 'mov', slot + ', ecx')
        self.assertEqual(inventory.reaching_values(code, 0, 4, slot), {0, None})


class SkillLists(TestCase):
    def test_receipt_arm_ordinals_follow_pe_order(self):
        self.assertEqual(skills.response(6108, 11), (0, 1, 2, 3, 4))
        self.assertEqual(skills.response(6108, -3), (0, 1, 2, 5))
        self.assertEqual(skills.response(6118, -3), (0, 1, 2, 3))
        self.assertEqual(skills.response(6118, 11), (0, 1, 2))

    def test_unequipped_stats_are_counted_per_row(self):
        self.assertEqual(skills.listing(6114, None, 0, (0, 2)), (0, 1, 2, 3, 4, 1, 2, 3, 4, 5, 6, 5, 6))
        with self.assertRaisesRegex(ValueError, '6114 prefix'):
            skills.listing(6114, 1, 0, ())

    def test_long_and_short_arms_include_three_words_even_without_rows(self):
        for flag, base in ((1, 0), (0, 11)):
            path = skills.listing(6116, flag, 0, ())
            self.assertEqual(path, tuple(base + i for i in (0, 1, 3, 3, 3, 4)))
        with self.assertRaisesRegex(ValueError, 'short arm'):
            skills.listing(6116, 0, 0, (1,))

    def test_38_bytes_can_describe_one_or_two_entries(self):
        rows = {
            flag: (groups, path)
            for flag, _, p, groups, path, size in skills.samples(6116)
            if size == 38 and p == 1
        }
        self.assertEqual(rows[1], (((0,),), (0, 1, 2, 3, 3, 3, 4, 5, 6, 7, 8)))
        self.assertEqual(rows[0], (((0, 0),), (11, 12, 13, 14, 14, 14, 15, 16, 17, 16, 17)))

    def test_bag_empty_sublists_still_have_headers(self):
        self.assertEqual(skills.bag(((),) * 4), (0, 1, 2, 3, 4, 5, 4, 5, 3, 4, 5, 4, 5))
        for groups in (((),) * 3, ((0,) * 256, (), (), ()), ((), (), (-1,), ())):
            with self.assertRaises(ValueError):
                skills.bag(groups)

    def test_bag_stat_pairs_are_not_a_fixed_suffix(self):
        path = skills.bag(((2, 0), (), (1,), (1, 0)))
        widths = (1,) * 8 + (2, 4, 4, 4, 4)
        self.assertEqual((len(path), sum(widths[i] for i in path)), (46, 105))
        self.assertEqual(path[6:15], (6, 7, 8, 9, 10, 11, 12, 11, 12))


class BagControls(TestCase):
    def test_init_sources_and_offsets_are_zero_based(self):
        self.assertEqual(bag.digits(0), (1, 2, 0, 0))
        self.assertEqual(bag.digits(19), (3, 1, 284, 270))
        with self.assertRaisesRegex(ValueError, 'slot index'):
            bag.digits(20)

    def test_redraw_does_not_reuse_the_initial_units_formula(self):
        self.assertEqual([i for i in range(20) if bag.digits(i)[:2] != bag.page_digits(i, 1)], [9, 19])
        self.assertEqual(
            (bag.digits(9)[:2], bag.page_digits(9, 1), bag.page_digits(9, 2)), ((2, 1), (2, 11), (4, 11))
        )
        with self.assertRaisesRegex(ValueError, 'page digits'):
            bag.page_digits(1, 0)

    def test_last_page_multiple_of_twenty_is_not_interchangeable_with_twenty(self):
        self.assertEqual(bag.page_counts(0, 0, 0, 1), (1, 0, 0))
        self.assertEqual(bag.page_counts(15, 5, 0, 1), (1, 20, 0))
        self.assertEqual(bag.page_counts(20, 20, 0, 1), (2, 0, 0))
        self.assertEqual(bag.page_counts(0, 0, 4, 1), (1, 4, 0))

    def test_button_and_overlay_handle_c_differently(self):
        self.assertEqual(bag.page_counts(20, 0, 1, 0), (1, 20, 19))
        self.assertEqual(bag.page_counts(20, 0, 1, 1), (2, 1, 19))
        self.assertEqual(bag.consider((20, 0, 1), 20, 6, 6, -1, {}, 1), 'select')

    def test_full_message_precedes_cost_and_compares_a_not_sum(self):
        self.assertEqual(bag.consider((15, 3, 2), 20, 1, 6, -1, {}, 1), '055')
        self.assertEqual(bag.consider((20, 0, 0), 20, 1, 6, -1, {}, 1), '072')
        self.assertEqual(bag.consider((20, 0, 0), 19, 1, 6, -1, {}, 1), '111')

    def test_exact_cost_and_feature_gate(self):
        for cost, flag, want in [(6, 1, 'select'), (7, 1, '111'), (7, 0, 'select'), (0, 1, 'select')]:
            self.assertEqual(bag.consider((15, 0, 0), 3, 6, cost, -1, {}, flag), want)

    def test_requires_an_equipped_kind_two_key_not_just_a_number(self):
        def decide(known, cost=0):
            return bag.consider((5, 0, 0), 2, 4, cost, 24, known, 1)

        self.assertEqual(decide({24: 1, 31024: 1}), 'missing')
        self.assertEqual(decide({21024: 0}), '012')
        self.assertEqual(decide({21024: 1}), 'select')
        self.assertEqual(decide({21024: 0}, 5), '111')

    def test_recount_visits_both_collections_only_status_one(self):
        groups = (((1, 4), (0, 9)), ((2, 3), (1, 3)))
        self.assertEqual(bag.recount(13, groups), (6, 7))
        self.assertEqual(bag.recount(13, (groups[0], (*groups[1], (1, 6)))), (0, 13))
        with self.assertRaisesRegex(ValueError, 'two skill indexes'):
            bag.recount(13, groups[:1])

    def test_no_new_point_projection_on_a_failed_click_or_disabled_flag(self):
        calls = []
        bag.examples(lambda *r: calls.append(r))
        for name, *r in calls:
            self.assertEqual(name, 'bag-tests')
            if r[9] and r[10] == 'select':
                self.assertEqual(r[11] + r[12], 13)
            else:
                self.assertEqual(r[11:13], [None, None])


class SelectionMasks(TestCase):
    def test_first_two_words_and_unused_middle_word(self):
        self.assertEqual(masks.bit(2, 31), (536, 31))
        self.assertEqual(masks.bit(2, 32), (540, 0))
        self.assertEqual(masks.bit(3, 63), (552, 31))
        self.assertEqual(masks.snapshot([(2, 31), (2, 32), (3, 63)]), (2**31, 1, 0, 0, 2**31, 0))

    def test_third_word_subtracts_63_and_shifts_modulo_32(self):
        self.assertEqual([masks.bit(3, no)[1] for no in (64, 74, 83, 95, 96, 127)], [1, 11, 20, 0, 1, 0])
        self.assertEqual(masks.snapshot([(3, 64), (3, 96)])[-1], 2)

    def test_ignored_out_of_range_numbers_are_not_extended(self):
        self.assertIsNone(masks.bit(2, 64))
        self.assertIsNone(masks.bit(3, 128))
        self.assertIsNone(masks.bit(1, 0))
        self.assertEqual(masks.changes([], [(2, 64), (3, 128)]), 0)

    def test_change_result_compares_the_two_groups_independently(self):
        a, b = (2, 24), (3, 24)
        self.assertEqual([masks.changes((), after) for after in ((), (a,), (b,), (a, b))], [0, 1, 2, -1])
        self.assertEqual(masks.changes((a, b), (b, a, a)), 0)
        self.assertEqual(masks.changes((a, b), (a,)), 2)

    def test_missing_shop_entry_icon_and_room_read_are_independent(self):
        calls = {}

        def record(_, kind, no, *r):
            calls[kind, no] = r

        decoded = [{} for _ in range(5)]
        decoded[2][74] = Flag(74, 10, 100, 200)
        decoded[3][0] = Flag(0, 0, 101, 201)
        _, stats, missing = masks.mask_rows(
            {(2, 40): (1, ''), (2, 0): (2, 'A')},
            decoded,
            {'skill/s21040.png', 'skill2/s21040.png', 'skill2/s31074.png'},
            record,
        )
        self.assertEqual(stats, Counter(same=1, different=1, absent=146))
        self.assertEqual(missing, ['S0'])
        self.assertEqual(calls[2, 40][1:7], (1, '', 21040, 's21040.png', 'skill skill2', 'skill skill2'))
        # No Room test is different from an actual test of bit zero.
        self.assertEqual(calls[2, 40][-4:], (4, None, '', 'absent'))
        self.assertEqual(calls[2, 0][-4:], (3, 0, '65', 'same'))
        self.assertIsNone(calls[3, 74][1])
        self.assertEqual(calls[3, 74][6], 'skill2')
        self.assertEqual(calls[3, 74][-4:], (2, 10, '64', 'different'))
