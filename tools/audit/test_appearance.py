"""Small synthetic counterexamples for the appearance reports. No client, packs, Capstone or media."""

from collections import Counter
from fractions import Fraction
from itertools import product
from struct import pack, unpack
from types import SimpleNamespace
from typing import ClassVar
from unittest import TestCase
from xml.etree.ElementTree import fromstring

import appearances
import audio
import catalog
import channels
import costume_sound as sound
import costumes
import layers
import pigments
import previews
import uniforms
import voice_sites
import wardrobe
import wear_lists as wear
from assets import INVERT, Scan
from outfits import Part


def asm(*lines):
    return [(i, s.partition(' ')[0], s.partition(' ')[2]) for i, s in enumerate(lines)]


class LocalCatalog(TestCase):
    banks: ClassVar[dict[str, tuple[wear.Entry, ...]]] = {
        'A': (
            wear.Entry(0, (10, 11, 12, 13, 14)),
            wear.Entry(4, (20, 21, 21, 22, 23)),
            wear.Entry(8, (21, 31, 32, 33, 34)),
        ),
        'B': (wear.Entry(1, (51, 52, 53, 54, 21)),),
    }

    def test_only_one_prefers_b(self):
        self.assertEqual(wear.find(self.banks, 1, 21), ('B', 0, 4, 1, 1))
        for k in (0, 2, -1):
            self.assertEqual(wear.find(self.banks, k, 21), ('A', 1, 1, 2, 4))

    def test_count_rows_once_then_stop_at_first_matching_bank(self):
        self.assertEqual(wear.find(self.banks, 0, 21).matches, 2)
        self.assertEqual(wear.find(self.banks, 1, 21).matches, 1)

    def test_fallback_in_both_directions(self):
        self.assertEqual(wear.find(self.banks, 1, 14), ('A', 0, 4, 1, 0))
        self.assertEqual(wear.find(self.banks, 0, 51), ('B', 0, 0, 1, 1))

    def test_zero_result_does_not_identify_a_miss(self):
        self.assertEqual(wear.find(self.banks, 0, 10), ('A', 0, 0, 1, 0))
        self.assertEqual(wear.find(self.banks, 0, 35), ('', None, None, 0, 0))

    def test_no_tail_rewrite_in_this_lookup(self):
        self.assertEqual(wear.find(self.banks, 1, 55).matches, 0)
        self.assertEqual(catalog.item_candidates({'51': [(9, '1', '')]}, '55')[0], '尾1')

    def test_width_is_not_inferred_from_the_query(self):
        with self.assertRaisesRegex(ValueError, 'five codes'):
            wear.find({'A': [wear.Entry(1, (7,))], 'B': []}, 0, 7)

    def test_by_value_predicate_uses_row_relative_offsets(self):
        code = []
        for off in (36, 40, 44, 48, 52):
            code += [f'mov ecx, dword ptr [ebp + {off:#x}]', 'cmp ecx, dword ptr [ebp + 0xb8]', 'je 0x557039']
        self.assertEqual(wear.predicate(asm(*code)), [28, 32, 36, 40, 44])
        code[3] = code[0]
        with self.assertRaisesRegex(ValueError, 'offsets'):
            wear.predicate(asm(*code))

    def test_only_the_value_beside_the_code_is_inserted(self):
        code = asm(
            'lea ecx, [ebp - 0xc0]',
            'push ecx',
            'mov eax, dword ptr [ebp - 0x20]',
            'push eax',
            'mov ecx, edx',
            'call 0x557630',
            'mov edx, dword ptr [ebp - 0xb0]',
            'mov dword ptr [ebp - 0x1c], edx',
            'lea ecx, [ebp - 0x20]',
            'push ecx',
            'call 0x45c800',
        )
        self.assertEqual(wear.check_pair(code, -32, 5, 10), 7)
        code[7] = (7, 'mov', 'dword ptr [ebp - 0x18], edx')
        with self.assertRaisesRegex(ValueError, 'pair'):
            wear.check_pair(code, -32, 5, 10)

    def test_trace_identity_is_not_a_c_line_or_expression(self):
        lines = ['ignored', 'sub_90CC30(ptr, v1, v2,', 'v3, &list, 1, "A.cpp", "B::Open", 91);']
        key, expr = wear.arguments(lines, 1)
        self.assertEqual(key, ('A.cpp', 'B::Open', 91, 1))
        self.assertEqual(expr, ('ptr', 'v1', 'v2', 'v3', '&list'))
        lines[-1] = lines[-1].replace('&list, 1', '&list, flag')
        with self.assertRaisesRegex(ValueError, 'arguments'):
            wear.arguments(lines, 1)


class CostumeGroups(TestCase):
    def test_counter_slot_is_relative_to_first_not_case_order(self):
        def counter(off):
            slot = f'dword ptr [ebp - {off:#x}]'
            return asm(f'mov eax, {slot}', 'add eax, 1', f'mov {slot}, eax')

        self.assertEqual([costumes.counter_index(counter(i), 0) for i in (0x54, 0x34, 0x18)], [1, 9, 16])
        for off in (0x58, 0x55, 0x14):
            with self.assertRaisesRegex(ValueError, 'offset'):
                costumes.counter_index(counter(off), 0)
        code = counter(0x54)
        code[2] = counter(0x50)[2]
        with self.assertRaisesRegex(ValueError, 'increment'):
            costumes.counter_index(code, 0)

    def test_threshold_is_equality_including_identical_codes(self):
        self.assertEqual([costumes.classify([2111651] * n).group for n in range(4)], [0, 0, 1, 0])
        self.assertEqual(costumes.classify([2111659, 2212261]).counts, {1: 2})
        self.assertEqual(costumes.classify([2115301, 2115302]).group, 0)

    def test_last_matching_group_not_last_input(self):
        for ids in ((2115651, 2111181, 2111192), (2111192, 2111181, 2115651)):
            result = costumes.classify(ids)
            self.assertEqual((result.eligible, result.group), ((1, 16), 16))

    def test_prefix_and_threshold_tables_are_not_interchangeable(self):
        self.assertNotIn(3, costumes.NEED)
        self.assertEqual(costumes.classify([2215941]).group, 9)
        self.assertEqual(costumes.classify([2215931]).group, 10)
        self.assertEqual(costumes.classify([2215641, 2511731]).group, 8)
        self.assertEqual(costumes.classify([2315273, 2412791]).group, 13)

    def test_first_special_stops_all_later_counting(self):
        result = costumes.classify([2115591, 2211093, 2211081, 2115651], 7)
        self.assertEqual((result.stop, result.variant, result.group), (1, 3, 15))
        self.assertEqual(result.counts, {15: 1})

    def test_zero_tail_also_stops(self):
        result = costumes.classify([2211080, 2211092, 2115301], 4)
        self.assertEqual((result.stop, result.variant, result.group), (0, 0, 0))

    def test_only_an_empty_scan_preserves_the_old_digit(self):
        self.assertEqual(costumes.classify([], 7).variant, 7)
        self.assertEqual(costumes.classify([1234], 7).variant, 0)
        with self.assertRaises(ValueError):
            costumes.classify([-1])

    def test_d_switch_and_bounds_are_independent_of_the_file_set(self):
        self.assertEqual([costumes.base(12, n) for n in (0, 1, 7, 8, 9)], ['c12', 'd121', 'd127', 'c12', 'c12'])
        self.assertEqual(costumes.base(12, 7, False), 'c12')


class Refresh(TestCase):
    first, second = (2111651, 1), (2212261, 12)

    def setUp(self):
        self.old, self.reasons = costumes.refresh(costumes.Actor(), 3, 1, 50, (self.first, self.second))

    def test_new_actor_gets_base_before_items(self):
        self.assertEqual(self.reasons, ('type', 'face', 'count'))
        self.assertEqual(self.old.rows, ((0, 'c1', 2), (2111651, 'i2111651', 1), (2212261, 'i2212261', 12)))
        self.assertEqual(self.old.group, 1)

    def test_minimum_width_is_neither_zero_padding_nor_a_limit(self):
        self.assertEqual(costumes.item(71).stem, 'i  71')
        self.assertEqual(costumes.item(12345678).stem, 'i12345678')
        for code, value in ((-1, 1), (2**31, 0), (1, -1), (1, 2**32)):
            with self.assertRaises(ValueError):
                costumes.item(code, value)

    def test_append_replaces_only_first_stem_and_moves_to_end(self):
        a = costumes.PartRequest(1, 'aa', 0)
        b = costumes.PartRequest(1, 'bb', 0)
        c = costumes.PartRequest(2, 'aa', 4)
        self.assertEqual(costumes.append((a, b, a), c), (b, a, c))

    def test_reversal_override_and_lookup_alone_do_not_rebuild(self):
        actor, reasons = costumes.refresh(self.old, 3, 1, 80, ((self.second[0], 512), self.first))
        self.assertFalse(reasons)
        self.assertEqual(actor, self.old)

    def test_no_consumption_of_matched_old_row(self):
        actor, reasons = costumes.refresh(self.old, 3, 1, 50, (self.first, self.first))
        self.assertFalse(reasons)
        self.assertEqual(actor.rows[-1].code, self.second[0])

    def test_membership_passes_while_group_changes(self):
        old, _ = costumes.refresh(costumes.Actor(), 3, 1, 50, (self.first, (12345, 0)))
        actor, why = costumes.refresh(old, 3, 1, 50, (self.first, self.first))
        self.assertEqual((why, old.group, actor.group), ((), 0, 1))
        self.assertEqual(actor.rows, old.rows)

    def test_each_rebuild_trigger_refreshes_the_other_argument(self):
        pairs = (self.first, self.second)
        for who, face, request, why in (
            (2, 1, pairs, 'type'),
            (3, 2, pairs, 'face'),
            (3, 1, pairs[:1], 'count'),
            (3, 1, (self.first, (2222, 4)), 'code'),
        ):
            actor, reasons = costumes.refresh(self.old, who, face, 80, request)
            self.assertEqual((actor.arg, reasons), (80, (why,)))

    def test_rebuild_deduplicates_stem_but_next_input_count_does_not(self):
        pairs = (self.first, self.second, (self.first[0], 64))
        actor, _ = costumes.refresh(self.old, 3, 1, 50, pairs)
        self.assertEqual(actor.rows[1:], (costumes.item(*self.second), costumes.item(*pairs[-1])))
        self.assertEqual(costumes.refresh(actor, 3, 1, 50, pairs)[1], ('count',))

    def test_reordering_specials_changes_digit_but_not_base(self):
        pairs = ((2211082, 0), (2211091, 0))
        old, _ = costumes.refresh(costumes.Actor(), 3, 1, 50, pairs)
        actor, why = costumes.refresh(old, 3, 1, 50, pairs[::-1])
        self.assertEqual((why, actor.variant, actor.rows[0].stem), ((), 1, 'd12'))
        cleared, why = costumes.refresh(old, 3, 1, 50, ())
        self.assertEqual((why, cleared.variant, cleared.rows), (('count',), 2, ((0, 'd12', 2),)))

    def test_flag_zero_clears_group_but_skips_digit_scan(self):
        old = self.old._replace(variant=2)
        actor, _ = costumes.refresh(old, 3, 2, 50, (self.first, self.second), flag=0)
        self.assertEqual((actor.group, actor.variant, actor.rows[0].stem), (0, 2, 'd22'))
        other, _ = costumes.refresh(old, 3, 2, 50, (self.first, self.second), flag=2)
        self.assertEqual((other.group, other.variant, other.rows[0].stem), (1, 0, 'c2'))

    def test_switch_only_affects_a_rebuild(self):
        codes = ((2211081, 1),)
        old, _ = costumes.refresh(self.old, 3, 1, 50, codes)
        hot, _ = costumes.refresh(old, 3, 1, 50, codes, enabled=False)
        cold, _ = costumes.refresh(self.old, 3, 1, 50, codes, enabled=False)
        self.assertEqual((hot.rows[0].stem, cold.rows[0].stem), ('d11', 'c1'))
        self.assertEqual(hot.variant, cold.variant)


class ChannelUses(TestCase):
    def test_ui_uses_sparse_one_based_slot_numbers(self):
        bits = [17, 0, 2, 3, 4, *range(6, 17), 18, 19]
        for n, b in enumerate(bits, 1):
            self.assertEqual(channels.slots(1 << b), (n,))
        self.assertEqual(channels.slots(2 | 32 | (1 << 20)), ())
        self.assertEqual(channels.slots(0xFFFFFFFF, False), tuple(range(1, 17)))

    def test_extra_slot_switch_is_not_applied_to_marker_masks(self):
        v = (1 << 18) | (1 << 19)
        self.assertEqual(channels.slots(v, False), ())
        self.assertEqual(channels.indicators([v], [1 << 18]).remaining, (18,))

    def test_sums_carry_and_wrap_instead_of_oring(self):
        self.assertEqual(channels.slots(4), (3,))
        self.assertEqual(channels.indicators([4, 4], []), (8, 0, (4,), (), (), (4,)))
        self.assertEqual(channels.indicators([1, 1], []).on, ())
        self.assertEqual(channels.indicators([0xFFFFFFFF, 2], [0xFFFFFFFF, 1]).applied, 1)
        self.assertEqual(channels.indicators([], [0xFFFFFFFF, 1]).trying, 0)

    def test_try_turns_off_even_previously_clear_slots(self):
        marks = channels.indicators([4, 8], [4, 16])
        self.assertEqual((marks.on, marks.trial, marks.off, marks.remaining), ((3, 4), (3, 5), (3, 5), (4,)))

    def test_rank_zero_is_not_the_zero_key(self):
        self.assertEqual((channels.winner(0), channels.priority(0)), (0, 1))
        self.assertEqual((channels.winner(2), channels.priority(2)), (2, 0))
        self.assertEqual(channels.slots(0), channels.slots(2))

    def test_high_initialized_keys_are_not_compared(self):
        self.assertEqual(channels.RANK[1 << 21], 22)
        self.assertEqual(channels.priority((1 << 20) | (1 << 21)), -1)
        self.assertEqual(channels.winner((1 << 21) | 2), 2)
        self.assertEqual(channels.winner(0xFFFFFFFF), 1 << 17)

    def test_compound_channel_uses_max_rank_not_max_bit_or_sum(self):
        self.assertEqual((channels.slots(12), channels.winner(12), channels.priority(12)), ((3, 4), 4, 12))
        self.assertEqual((channels.slots(3612), channels.winner(3612)), ((3, 4, 5, 9, 10, 11), 512))
        self.assertEqual(channels.priority(32), 19)
        for n in (-1, 2**32):
            with self.assertRaises(ValueError):
                channels.winner(n)

    def test_panel_uses_document_indices_and_rejects_duplicate_ids(self):
        parts = [
            f'<sprite><id>sprite_lobby_userinfo_{tag}_{n}</id><type>a</type><source/><target><rect>r</rect></target></sprite>'
            for tag in ('item', 'item_blank', 'item_try', 'accitem_apply')
            for n in range(1, 19)
        ]
        panel = fromstring(
            '<interface><version>1.0</version><type>Component</type>' + ''.join(parts) + '</interface>'
        )
        self.assertEqual(channels.panel(panel)['sprite_lobby_userinfo_item_try_1'], (38, 'r'))
        panel.append(panel[2])
        with self.assertRaisesRegex(ValueError, 'item_1'):
            channels.panel(panel)


def markup(sc, name, xml):
    pack_name, file_name = name.split('/')
    sc.markup(pack_name, file_name, xml.encode('ascii').translate(INVERT))


class ModelChoice(TestCase):
    src = 'item4/i1002.bml'

    def setUp(self):
        self.sc = Scan(None, gameplay=True)
        self.sc.txt['itemshop.txt'] = [
            ('1001', '4', ' hat ', ''),
            ('2001', '', '', ''),
            ('3001', '5', '', ''),
            ('3001', '6', '', ''),
        ]
        self.shop = catalog.item_rows(self.sc)
        markup(
            self.sc,
            self.src,
            r"""<root><channel>4</channel>
          <character type="1"/>
          <character type="3"><object><type>normal</type><mesh>Res\A.smd</mesh><texture/></object></character>
          <character type="3"><object><type>fskin</type><texture>res\t.png</texture></object></character>
          </root>""",
        )

    def test_tail_key_does_not_rename_the_item_or_icon(self):
        loc = wardrobe.locate(self.shop, costumes.item(1002))
        self.assertEqual(loc, ('尾1', 2, self.src, 'icon4/u1002.png'))
        self.assertNotIn('1002', self.shop)
        self.shop['1002'] = [(7, '1', 'other')]
        self.assertEqual(
            wardrobe.locate(self.shop, costumes.item(1002)), ('原碼', 7, 'item/i1002.bml', 'icon/u1002.png')
        )

    def test_default_uses_code_not_face_or_stem(self):
        self.assertEqual(wardrobe.locate({}, costumes.item(1999999)).source, 'item/i1999999.bml')
        self.assertEqual(wardrobe.locate({}, costumes.item(2000000)).source, 'item2/i2000000.bml')
        base = costumes.PartRequest(0, 'c1001', 2)
        self.assertEqual(wardrobe.locate(self.shop, base), ('預設', None, 'item/c1001.bml', ''))

    def test_empty_zero_and_ambiguous_are_not_defaults(self):
        self.shop['1002'] = [(6, '0', '')]
        for code, hint in ((2001, '空包號'), (1002, '空包號'), (3002, '重鍵')):
            loc = wardrobe.locate(self.shop, costumes.item(code))
            self.assertEqual((loc.hint, loc.source, loc.icon), (hint, '', ''))

    def test_predictions_do_not_require_icons_or_take_wrong_pack_copies(self):
        self.sc.ids['item']['1002'].update(('item', 'item4'))
        self.sc.entries.add('item/i1002.bml')
        self.assertFalse(list(wardrobe.predictions(self.sc, self.shop)))
        self.sc.entries.add(self.src)
        code, location = next(wardrobe.predictions(self.sc, self.shop))
        self.assertEqual((code, location.source), ('1002', self.src))

    def test_duplicate_type_preserves_all_indices_but_uses_one_branch(self):
        out = wardrobe.select(self.sc, self.src, 3)
        self.assertEqual((out.state, out.indices), ('重複 type', (1, 2)))
        self.assertEqual(out.objects, (Part('normal', r'Res\A.smd', ''),))
        self.assertEqual(wardrobe.select(self.sc, self.src, 1).state, '單支')

    def test_nonzero_replaces_even_before_a_type_miss(self):
        out = wardrobe.select(self.sc, self.src, 5, 8)
        self.assertEqual((out.state, out.file_value, out.channel, out.objects), ('無 type', 4, 8, ()))
        self.assertEqual(wardrobe.select(self.sc, self.src, 3, 0).channel, 4)

    def test_bad_file_absent_file_and_unresolved_pack(self):
        markup(self.sc, 'item/bad.bml', '<root>')
        for src, status in (('item/bad.bml', 'XML!'), ('item/no.bml', '未見檔'), ('', '包未定')):
            result = wardrobe.select(self.sc, src, 1, 12)
            self.assertEqual(result, (src, status, (), None, None, ()))

    def test_projection_only_accepts_one_root_channel(self):
        for xml in (
            '<item><channel>1</channel></item>',
            '<root/>',
            '<root><channel>1</channel><channel>2</channel></root>',
        ):
            with self.assertRaisesRegex(ValueError, 'root/channel'):
                markup(self.sc, 'item/x.bml', xml)
        markup(self.sc, 'item/y.bml', '<root><channel>2x</channel></root>')
        with self.assertRaisesRegex(ValueError, 'channel'):
            wardrobe.select(self.sc, 'item/y.bml', 3)

    def test_sixth_slot_retained_by_inventory_but_outside_examples(self):
        obj = '<object><type>normal</type></object>'
        markup(
            self.sc,
            'item/x.bml',
            '<root><channel>0</channel><character type="2">' + 6 * obj + '</character></root>',
        )
        self.assertEqual(len(self.sc.characters['item/x.bml'][0][1]), 6)
        self.assertEqual(wardrobe.select(self.sc, 'item/x.bml', 3).channel, 0)
        with self.assertRaisesRegex(ValueError, '5-slot'):
            wardrobe.select(self.sc, 'item/x.bml', 2)

    def test_paths_skip_empty_fields_and_verify_each_header(self):
        choice = wardrobe.select(self.sc, self.src, 3)
        self.sc.entries.add('res/a.smd')
        with self.assertRaisesRegex(ValueError, 'header'):
            list(wardrobe.paths(self.sc, {}, choice))
        self.sc.mesh_headers['res/a.smd'] = (2, 1, 17)
        self.assertEqual(list(wardrobe.paths(self.sc, {}, choice)), [('res/a.smd', '命中', (2, 1, 17))])
        self.assertEqual(wardrobe.evidence(self.sc, {}, self.src, 'mesh', None).state, '省略')
        self.assertEqual(wardrobe.evidence(self.sc, {}, self.src, 'texture', '').state, '空值')

    def test_byte_hit_not_applied_to_same_name_in_another_item(self):
        self.sc.images['res/original'] = (16, 8)
        self.sc.byname['t.png'].add('other')
        raw = {(self.src, 'item.texture', 'res/t.png'): 'res/original'}
        self.assertEqual(
            wardrobe.evidence(self.sc, raw, self.src, 'texture', r'Res\T.png'),
            ('res/original', '原名', (16, 8)),
        )
        self.assertEqual(
            wardrobe.evidence(self.sc, raw, 'item/i7.bml', 'texture', r'res\t.png'),
            ('res/t.png', '異包同名', None),
        )


def choice(value, *objects):
    return wardrobe.Choice('x', '單支', (0,), value, value, objects)


class SkinLayers(TestCase):
    def test_normal_is_not_a_skin_pass(self):
        parts = [choice(8, Part('normal', 'mesh', 'texture'))]
        self.assertEqual(layers.meshes(parts), ((0, 0),))
        with self.assertRaisesRegex(ValueError, 'role'):
            layers.plane(parts, 'normal')
        self.assertEqual(layers.plane(parts, 'uskin'), ((), (), (), ()))

    def test_mesh_and_texture_may_come_from_different_rows(self):
        parts = [
            choice(2, Part('uskin', None, 'base')),
            choice(4, Part('uskin', 'body', '')),
            choice(8, Part('uskin', '', 'paint')),
        ]
        p = layers.plane(parts, 'uskin')
        self.assertEqual((p.users, p.front, p.order), (((1, 0),), (2, 0), (0, 2)))
        self.assertEqual([r.object(parts).texture for r in p.textures], ['base', 'paint'])
        self.assertEqual((p.reads, p.mixes), (2, 1))

    def test_unused_candidate_textures_do_not_incur_reads(self):
        parts = [
            choice(0, Part('lskin', '', 'paint'), Part('lskin', None, 'more'), Part('uskin', 'body', None))
        ]
        p = layers.plane(parts, 'lskin')
        self.assertEqual((p.textures, p.users, p.reads, p.mixes), (((0, 0), (0, 1)), (), 0, 0))
        u = layers.plane(parts, 'uskin')
        self.assertEqual((u.users, u.textures, u.mixes), (((0, 2),), (), 0))

    def test_one_insert_per_row_followed_by_every_matching_slot(self):
        a = Part('lskin', 'leg', 'paint')
        parts = [choice(2, Part('lskin', None, 'base')), choice(12, a, Part('fskin', None, 'not here'), a)]
        p = layers.plane(parts, 'lskin')
        self.assertEqual((p.front, p.order), ((1, 0), (0, 1)))
        self.assertEqual(tuple(map(str, p.textures)), ('0.0', '1.0', '1.2'))
        self.assertEqual((p.reads, p.mixes), (6, 4))

    def test_rank_ties_reverse_rows_but_not_slots(self):
        t = Part('uskin', 'm', 'a')
        extra = Part('uskin', None, 'b')
        parts = [choice(2, extra), choice(4, t, extra), choice(12, t, extra)]
        tied = layers.plane(parts, 'uskin')
        self.assertEqual((tied.front, tied.order), ((2, 1, 0), (0, 2, 1)))
        self.assertEqual(tied.textures, ((0, 0), (2, 0), (2, 1), (1, 0), (1, 1)))
        self.assertEqual(tied.mixes, 8)
        parts[2] = parts[2]._replace(channel=512)
        self.assertEqual(layers.plane(parts, 'uskin').order, (0, 1, 2))

    def test_rank_tie_can_put_base_last(self):
        p = layers.plane(
            [choice(2, Part('fskin', 'm', 'base')), choice(2, Part('fskin', None, 'top'))], 'fskin'
        )
        self.assertEqual(p.textures, ((1, 0), (0, 0)))

    def test_merge_bins_keep_ties_across_different_bucket_sizes(self):
        for length in range(7):
            front = tuple(reversed(range(length)))
            for rank in product((-1, 0, 1), repeat=length):
                expected = tuple(i for k in (-1, 0, 1) for i in front if rank[i] == k)
                self.assertEqual(layers.merge_order(front, rank), expected)
        seq = tuple(range(65))
        self.assertEqual(layers.merge_order(seq, [3] * len(seq)), seq)


class ColorWord(TestCase):
    def test_zero_alpha_copies_even_the_lower_alpha(self):
        self.assertEqual(pigments.pixel(0x027F23EF, 0x00FFFFFF, 4), 0x027F23EF)
        self.assertEqual(pigments.pixel(0x3276, 0x0FFF, 2), 0x3276)

    def test_full_weight_is_the_upper_word(self):
        self.assertEqual(pigments.pixel(0x00010203, 0xFF332211, 4), 0xFF332211)
        self.assertEqual(pigments.pixel(0xFEDC, 0xF123, 2), 0xF123)

    def test_nonzero_alpha_overrides_lower_alpha(self):
        for a in (0, 31, 254, 255):
            self.assertEqual(pigments.pixel((a << 24) + 0xFFFFFF, 0x01000000, 4), 0xFFFDFDFD)

    def test_truncate_after_storing_weight_not_before(self):
        for size, lo, hi, stored, exact in (
            (4, 0xFF0000, 0x800000FF, 0xFF7E0080, 0xFF7F0080),
            (2, 0x0F00, 0x800F, 0xF608, 0xF708),
        ):
            self.assertEqual(pigments.pixel(lo, hi, size), stored)
            self.assertEqual(pigments.pixel(lo, hi, size, exact=True), exact)

    def test_every_positive_alpha_against_rational_after_storage(self):
        # Independent, no rounded intermediate products after observing the stored bits.
        for size, mask in ((2, 15), (4, 255)):
            radix = mask + 1
            for a in range(1, radix):
                weight = Fraction(unpack('<f', pack('<f', a / mask))[0])
                lo, hi = (mask, 7, 0), (1, 5, mask)
                lower = sum(x * radix**i for i, x in enumerate(lo))
                upper = sum(x * radix**i for i, x in enumerate(hi)) + a * radix**3
                mixed = [int(x + (y - x) * weight) for x, y in zip(lo, hi)]
                expected = sum(x * radix**i for i, x in enumerate(mixed)) + mask * radix**3
                self.assertEqual(pigments.pixel(lower, upper, size), expected)

    def test_word_range_and_format(self):
        for args in ((0, 0, 3), (65536, 0, 2), (0, -1, 4), (0, 2**32, 4)):
            with self.assertRaises(ValueError):
                pigments.pixel(*args)


class UniformPath(TestCase):
    atlas = frozenset({'res/unf_bknum_b01.png', 'res/unf_bknum_a01.png'})

    def test_normal_and_bit_gate_even_for_compound_channels(self):
        self.assertFalse(uniforms.overlay(8, 0, 1, 1, 8, self.atlas).logo)
        self.assertTrue(uniforms.overlay(12, 0, 1, 1, 8, self.atlas).logo)
        for role in (2, 3, 4):
            self.assertEqual(uniforms.overlay(4, role, 1, 1, 8, self.atlas).branch, '合成型')

    def test_no_number_branch_and_zero_digit_are_different(self):
        first = uniforms.overlay(4, 0, 0, 0, 0, self.atlas)
        zero = uniforms.overlay(4, 0, 0, 1, 0, self.atlas)
        self.assertEqual((first.logo, first.tiles), (True, ()))
        self.assertEqual(zero.tiles, ((0, 0, 0, 283),))

    def test_negative_input_below_the_upstream_gate(self):
        self.assertEqual(
            uniforms.overlay(4, 0, 1, 1, -1, self.atlas), (True, '再取隊徽', uniforms.LOGO, uniforms.LOGO, ())
        )
        self.assertEqual(uniforms.overlay(4, 0, 1, 0, -1, self.atlas).branch, '只加首圖')
        with self.assertRaisesRegex(ValueError, 'number'):
            uniforms.positions(-1)

    def test_side_reverses_letter_but_filename_is_style_not_number(self):
        self.assertEqual(uniforms.overlay(4, 0, 0, 1, 23, self.atlas).selected, 'res/unf_bknum_b01.png')
        self.assertEqual(uniforms.overlay(4, 0, 1, 1, 23, self.atlas).selected, 'res/unf_bknum_a01.png')
        self.assertEqual(uniforms.overlay(4, 0, 2, 1, 23, self.atlas).branch, '字母未定')

    def test_no_tiles_when_the_atlas_is_missing(self):
        r = uniforms.overlay(4, 0, 0, 2, 9, self.atlas)
        self.assertEqual(
            (r.request, r.selected, r.tiles), ('res/unf_bknum_b02.png', 'ui_totalicon/null.png', ())
        )

    def test_one_and_two_digit_positions(self):
        self.assertEqual(uniforms.positions(7), ((7, 180, 84, 283),))
        self.assertEqual(uniforms.positions(23), ((2, 120, 0, 255), (3, 180, 0, 311)))
        self.assertEqual(uniforms.positions(99), ((9, 60, 168, 255), (9, 60, 168, 311)))

    def test_only_two_requests_outside_99_and_no_modulo_on_tens(self):
        self.assertEqual(uniforms.positions(123), ((12, 0, 0, 255), (3, 180, 0, 311)))
        self.assertEqual(uniforms.positions(100), ((10, 0, 0, 255), (0, 0, 0, 311)))

    def test_operand_requires_same_register_not_a_nearby_load(self):
        code = asm('mov edx, dword ptr [eax + 0x394]', 'push edx', 'push 1', 'push eax')
        self.assertEqual(uniforms.operand(code, 1), 'eax + 0x394')
        self.assertEqual(uniforms.operand(code, 2), '1')
        bad = asm('mov edx, dword ptr [eax + 0x394]', 'push eax')
        with self.assertRaisesRegex(ValueError, 'uniform argument'):
            uniforms.operand(bad, 1)


class AppearanceSources(TestCase):
    def test_stage_with_empty_list_does_not_inherit(self):
        cast = fromstring('<c><itemlist><itemcode>9</itemcode></itemlist></c>')
        self.assertEqual(appearances.episode_codes(fromstring('<c/>'), cast), (9,))
        self.assertEqual(appearances.episode_codes(fromstring('<c><itemlist/></c>'), cast), ())
        stage = fromstring(
            '<c><itemlist><itemcode>4</itemcode><itemcode>1</itemcode><itemcode>4</itemcode></itemlist></c>'
        )
        self.assertEqual(appearances.episode_codes(stage, cast), (4, 1, 4))

    def test_roster_indices_and_type_face_sources_are_distinct(self):
        config = {
            'episode/episode.bml': fromstring("""<root><characterlist><character><name>TEST</name><position>6</position>
                <chartype>3</chartype><facetype>7</facetype><itemlist><itemcode>43</itemcode></itemlist>
                </character></characterlist></root>"""),
            'episode/episode_stage.bml': fromstring("""<root><stages><ep><st><map>9</map>
                <character><name>TEST</name><level>3</level></character>
                <character><name>TEST</name><level>4</level></character></st></ep></stages></root>"""),
            'ui_singleplay_npc/tutorial_npc_setting.bml': fromstring(
                '<root><position>2</position><chartype>4</chartype><face>8</face></root>'
            ),
            'ui_singleplay_npc/match_npc_setting.bml': fromstring("""<root><matchchar id="8"><position><chartype>1</chartype>
                <face>3</face><item><code>3</code><code>2</code></item></position></matchchar></root>"""),
        }
        result = list(appearances.roster(config))
        self.assertEqual([r.key for r in result], ['E/0/0/1', 'E/0/0/2', 'T/2', 'M/8/0'])
        self.assertEqual(result[1][2:], (0, 'TEST', 3, 7, (43,)))
        self.assertEqual(result[2][4:], (4, 8, ()))
        self.assertEqual(result[3][4:], (1, 3, (3, 2)))

    def setUp(self):
        self.sc = Scan(None, gameplay=True)
        self.person = appearances.Profile('T/3', 'tutorial', None, '', 3, 7, (1002,))
        self.shop = {'1001': [(9, '4', '')]}
        markup(
            self.sc,
            'item/c7.bml',
            r"""<root><channel>2</channel><character type="3">
            <object><type>fskin</type><mesh>res\face.smd</mesh><texture>res\base.png</texture></object>
            <object><type>uskin</type><texture>res\base.png</texture></object>
            <object><type>lskin</type><texture>res\lower.png</texture></object></character></root>""",
        )
        markup(
            self.sc,
            'item4/i1002.bml',
            r"""<root><channel>8</channel><character type="3">
            <object><type>normal</type><mesh>res\hat.smd</mesh><texture>res\hat.png</texture></object>
            <object><type>uskin</type><mesh>res\arm.smd</mesh><texture>res\top.png</texture></object>
            <object><type>uskin</type><mesh>res\sleeve.smd</mesh></object></character></root>""",
        )
        for mesh in ('face', 'hat', 'arm', 'sleeve'):
            self.sc.mesh_headers[f'res/{mesh}.smd'] = (3, 0, 12)
        for image in ('base', 'lower', 'hat', 'top'):
            self.sc.images[f'res/{image}.png'] = (64, 32)
        self.sc.entries.update(self.sc.mesh_headers, self.sc.images)
        self.counts, self.shapes, self.gaps = Counter(), Counter(), Counter()
        self.records = []

    def project(self):
        def record(table, *values):
            self.records.append((table, dict(zip(appearances.TABLES[table].split(), values, strict=True))))

        appearances.project(
            self.sc,
            self.shop,
            {},
            self.person,
            costumes.classify(self.person.codes),
            'c7',
            record,
            self.counts,
            self.shapes,
            self.gaps,
            [],
            [],
        )

    def test_baseline_submits_zero_for_items_but_not_the_base(self):
        rows = list(appearances.choices(self.sc, self.shop, self.person, 'c7'))
        self.assertEqual([r.override for r, _, _ in rows], [2, 0])
        self.assertEqual([c.channel for _, _, c in rows], [2, 8])
        self.assertEqual(rows[1][1].hint, '尾1')

    def test_icon_gap_does_not_drop_model_and_no_user_does_not_drop_texture(self):
        self.project()
        self.assertEqual(self.gaps, {(1002, 9, '尾1'): 1})
        self.assertEqual(self.shapes, {('fskin', 1, 1): 1, ('uskin', 2, 2): 1, ('lskin', 0, 1): 1})
        self.assertEqual(
            [self.counts[k] for k in ('hits', 'normal', 'planes', 'multiple', 'unused', 'reads', 'mixes')],
            [9, 1, 2, 1, 1, 5, 2],
        )
        self.assertEqual(len(self.records), 6)
        u = next(r for t, r in self.records if t == 'appearance-planes' and r['role'] == 'uskin')
        self.assertEqual(
            (u['users'], u['slots'], u['readsIfAll'], u['callsIfAll']), ('1.1,1.2', '0.1,1.1', 4, 2)
        )

    def test_header_mismatch_disallows_the_aggregate(self):
        self.sc.images['res/top.png'] = (64, 64)
        with self.assertRaisesRegex(ValueError, 'headers'):
            self.project()

    def test_cross_pack_candidates_are_not_accepted_as_literal_hits(self):
        self.sc.entries.remove('res/top.png')
        del self.sc.images['res/top.png']
        self.sc.byname['top.png'].add('elsewhere')
        with self.assertRaisesRegex(ValueError, 'non-literal'):
            self.project()

    def test_a_missing_branch_is_not_a_zero_geometry_outfit(self):
        self.person = self.person._replace(who=4)
        with self.assertRaisesRegex(ValueError, 'branch ambiguity'):
            self.project()


class CostumeSound(TestCase):
    def test_only_setting_one_uses_either_group_or_name(self):
        for byte in (0, 2, 255):
            self.assertEqual(sound.choose('SnYell', byte, 2, 3, 'GARCIA'), ('B', 'mv2_yell'))
            self.assertEqual(sound.choose('SnYell', byte, 14, 3, 'GARCIA'), ('B', 'mv2_yell'))
        self.assertEqual(sound.choose('SnYell', 1, 2, 3, 'GARCIA'), ('2', 'usb_yell'))

    def test_missing_name_uses_type_not_group_for_ordinary_arms(self):
        expected = ['gv1', 'mv1', 'mv1', 'mv2', 'gv1', 'gv1', 'gv1']
        for t, prefix in enumerate(expected):
            self.assertEqual(sound.choose('SnGroaning', 1, 16, t, None).key, prefix + '_groaning')

    def test_group_six_falls_through_for_outside_types(self):
        for t, arm, number in (
            (0, '7', 301),
            (1, '6a', 201),
            (3, '6a', 201),
            (4, '6b', 202),
            (5, '6b', 202),
            (6, '7', 301),
        ):
            self.assertEqual(sound.special(6, t), arm)
            self.assertEqual(sound.number(6, t), number)
        self.assertIsNone(sound.number(14, 1))

    def test_different_literal_case_and_nonmonotonic_jump_table(self):
        self.assertEqual(sound.choose('SnGroaning', 1, 9, 4, None), ('9', 'wan_Groaning'))
        self.assertEqual(sound.choose('SnGroaning', 1, 10, 4, None), ('10', 'nyan_Groaning'))
        self.assertEqual(sound.choose('SnGroaning', 1, 6, 2, None), ('6a', 'NIN_mv1_Groaning'))
        self.assertEqual(sound.choose('SnGroaning', 1, 2, 2, None).key, 'usb_groaning')
        self.assertEqual((sound.number(9, 4), sound.number(10, 4)), (501, 401))

    def test_exact_event_name_including_spaces(self):
        for atom in ('SnGroaning ', 'snyell', 'SnYell\t'):
            with self.assertRaisesRegex(ValueError, 'exact sound'):
                sound.choose(atom, 1, 0, 2, 'ALICE')

    def test_dynamic_name_lowercasing_and_name_specific_decorations(self):
        for name, k, stem in (
            ('GARCIA', 14, 'garciamask'),
            ('Lisa', 15, 'lisacabesa'),
            ('coco', 16, 'cocoheadphones'),
        ):
            self.assertEqual(sound.choose('SnGroaning', 1, k, 1, name), ('face', stem + '_groaning'))
            self.assertEqual(sound.choose('SnYell', 1, 0, 1, name), ('face', name.lower() + '_yell'))
        self.assertEqual(sound.choose('SnYell', 1, 14, 3, 'LISA'), ('face', 'lisa_yell'))
        self.assertEqual(sound.choose('SnYell', 1, 15, 3, 'LISA2'), ('face', 'lisa2_yell'))

    def test_stop_prefix_changes_selected_key(self):
        pair = (2111671, 2212281)
        for codes, k, key in (
            (pair, 2, 'usb_yell'),
            (pair + (2115301,), 14, 'garciamask_yell'),
            ((2211081,) + pair, 0, 'garcia_yell'),
        ):
            group = costumes.classify(codes).group
            self.assertEqual(group, k)
            self.assertEqual(sound.choose('SnYell', 1, group, 3, 'GARCIA').key, key)

    def test_no_implicit_retry_when_name_has_no_matching_album(self):
        self.assertEqual(sound.choose('SnYell', 1, 0, 3, 'NO_KEY'), ('face', 'no_key_yell'))
        self.assertEqual(sound.choose('SnYell', 1, 0, 3, None), ('B', 'mv2_yell'))
        self.assertEqual(sound.Evidence().short(), '無同鍵')

    def test_option_join_by_id_not_by_document_order(self):
        options = fromstring(
            '<root>'
            + ''.join(
                f'<Character><FaceID>{i}</FaceID><INGAMESOUND>{i % 2}</INGAMESOUND></Character>'
                for i in reversed(range(104))
            )
            + '</root>'
        )
        sc = SimpleNamespace(
            actors={'characterstring.bml': [(str(i), f'P{i}') for i in range(104)]},
            game_config={'specialcharacter_info/characteroption.bml': options},
        )
        names, fields = previews.face_settings(sc)
        self.assertEqual((names[4], fields[4]['INGAMESOUND']), ('P4', 0))
        options.append(options[0])
        with self.assertRaisesRegex(ValueError, 'identities'):
            previews.face_settings(sc)

    def test_album_keys_are_case_sensitive_paths_are_normalized(self):
        entries = [
            audio.Ref(audio.SOUND, 'sound', 0, 0, 'K', '', '1', 'Up.WAV'),
            audio.Ref(audio.SOUND, 'sound', 1, 0, 'k', '', '1', 'Up.MP3'),
            audio.Ref(audio.BGM, 'sound', 0, 0, 'K', '', '1', 'fake.mp3'),
        ]
        albums = sound.evidence(entries, {'sound/up.wav'})
        self.assertEqual(albums['K'], ('0', '全中', '全中', 'sound/up.wav'))
        self.assertEqual(albums['k'], ('1', '全缺', '全缺', 'sound/up.mp3'))
        self.assertEqual(voice_sites.literal('SnGroaning', 'face'), '')

    def test_duplicate_keys_are_not_merged_sorted_by_track_or_repaired(self):
        entries = [
            audio.Ref(audio.SOUND, 'sound', node, order, 'group', '', '1', name)
            for node, order, name in ((1, 0, 'ok.wav'), (5, 0, 'ok.mp3'), (5, 1, 'b.mp3'), (5, 2, 'b.mp3'))
        ]
        missing = sound.evidence(entries, {'sound/ok.wav'})['group']
        self.assertEqual(missing, ('1,5', '全中', '全缺', 'sound/ok.mp3,sound/b.mp3,sound/b.mp3'))
        partial = sound.evidence(entries, {'sound/ok.wav', 'sound/b.mp3'})['group']
        self.assertEqual(partial.short(), '1,5 全中→部分')
