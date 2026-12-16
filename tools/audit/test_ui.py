"""Small independent UI witnesses and counterexamples. No PAK, executable or disassembler needed."""

from collections import defaultdict
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import patch
from xml.etree.ElementTree import fromstring

import ui
import ui_assets
import ui_calls
import ui_groups
import ui_maps
import ui_registry
import ui_templates
from assets import INVERT, Scan, text_index
from ui_calls import ATOM, DIRECT, FIND_GROUP, FLAT, GROUP, PAIR, READ_XML, Link, Site


def code(*lines):
    return [(i, *line.split(' ', 1)) for i, line in enumerate(lines)]


class Registration(TestCase):
    def test_factory_argument_and_map_key_must_agree(self):
        seq = code(
            'mov dword ptr [ebp - 0x2c], 5',
            'mov eax, dword ptr [ebp - 0x7e4]',
            'mov ecx, dword ptr [eax + 4]',
            'mov edx, dword ptr [ebp - 0x7e4]',
            'mov eax, dword ptr [edx + 4]',
            'mov edx, dword ptr [ecx]',
            'mov ecx, eax',
            'mov eax, dword ptr [edx + 0x20]',
            'call eax',
            'mov dword ptr [ebp - 0x810], eax',
            'lea ecx, [ebp - 0x2c]',
            'push ecx',
            'mov ecx, dword ptr [ebp - 0x7e4]',
            'add ecx, 0x28',
            'call 0xb20390',
            'mov esi, eax',
            'push 5',
            'mov edx, dword ptr [ebp - 0x810]',
            'mov eax, dword ptr [edx]',
            'mov ecx, dword ptr [ebp - 0x810]',
            'mov edx, dword ptr [eax + 0x28]',
            'call edx',
            'mov dword ptr [esi], eax',
        )
        self.assertEqual(ui_registry.registration(seq, 14), (5, 14, 21, 22))
        for i, arg in [
            (10, 'ecx, [ebp - 0x28]'),
            (16, '4'),
            (19, 'ecx, dword ptr [ebp - 0x888]'),
            (22, 'dword ptr [edi], eax'),
        ]:
            other = seq.copy()
            other[i] = i, seq[i][1], arg
            with self.subTest(i=i), self.assertRaisesRegex(ValueError, 'screen registration'):
                ui_registry.registration(other, 14)
        with self.assertRaisesRegex(ValueError, 'truncated'):
            ui_registry.registration(seq[:-1], 14)

    def test_order_is_not_the_screen_id_and_slots_are_byte_offsets(self):
        screen = ui_registry.Screen('Example', 4, 123, 1, 2, 3, 4, 5, 6, 7, 0x1000)
        c = SimpleNamespace(u32=lambda va: va)
        rows = []
        ui_registry.emit(c, {5: screen}, lambda *r: rows.append(r))
        self.assertEqual(rows[0][:5], ('ui-registry', 5, 'Example', 4, 123))
        self.assertEqual(rows[0][-4:], ('1000', '10A0', '10A4', '10AC'))


class Components(TestCase):
    def test_raw_occurrences_match_reference_but_do_not_overwrite_it(self):
        sc = Scan(lambda *_: None)
        nodes = []
        for name, image in [('A', '../Ui_Atlas/Null.png'), ('A', ' ./Ui_Atlas/Null.png '), (' a ', '')]:
            nodes.append(
                f'<sprite><id>{name}</id><type>normal</type><source><texture>{image}</texture>'
                '<rect>0 0 5 4</rect></source><target><rect>1 2 5 4</rect></target></sprite>'
            )
        xml = '<interface><version>1.0</version><type>Component</type>' + ''.join(nodes) + '</interface>'
        sc.markup('ui_room', 'a.bml', xml.encode().translate(INVERT))
        sc.entries.add('ui_atlas/null.png')
        sc.byname['null.png'].add('ui_atlas')
        sc.images['ui_atlas/null.png'] = (5, 4)
        before = sc.refs.copy()
        rows = defaultdict(list)
        inv = ui_assets.Inventory(sc, lambda k, *args: rows[k].append(args), {}).collect()
        src = 'ui_room/a.bml'
        self.assertEqual(inv.ids[src, 'A'], [2, 3])
        self.assertEqual(inv.keys[' a '], [(src, 4)])
        self.assertNotIn('a', inv.keys)
        self.assertEqual(inv.empty, [(src, 4, ' a ', 'source')])
        self.assertEqual(
            [r[9:12] for r in rows['ui-textures']],
            [('異包同名', 'ui_atlas/null.png', '命中'), ('命中', 'ui_atlas/null.png ', '未見'), ('', '', '')],
        )
        self.assertEqual(sc.refs, before)
        self.assertEqual(inv.refs.total(), 2)
        self.assertEqual(len(rows['ui-widgets']), 3)
        # Same count, wrong source multiplicity must not pass the cross-check.
        a, b = before
        sc.refs[a] += 1
        sc.refs[b] -= 1
        with self.assertRaisesRegex(ValueError, 'asset edges'):
            ui_assets.Inventory(sc, lambda *_: None, {}).collect()

    def test_texture_rect_pairing_never_skips_over_a_sibling(self):
        bad = fromstring('<source><texture>a</texture><texture>b</texture><rect/></source>')
        with self.assertRaisesRegex(ValueError, 'unpaired'):
            list(ui_assets.textures(bad))
        with self.assertRaisesRegex(ValueError, 'outside probe'):
            ui_assets.suffix_key('only/one.png')

    def test_button_fallback_uses_normal_of_the_same_child(self):
        source = fromstring(
            '<source>' + '<child><focus><texture>x</texture><rect>s</rect></focus></child>' * 2 + '</source>'
        )
        target = fromstring(
            '<target><child><normal><rect>a</rect></normal></child>'
            '<child><normal><rect>b</rect></normal><focus><rect>c</rect></focus></child></target>'
        )
        layout = dict(ui_assets.layout(target))
        values = [ui_assets.button_target('radio', p, layout) for p, _, _ in ui_assets.textures(source)]
        self.assertEqual(values, [('沿用 normal', 'a'), ('明列', 'c')])
        self.assertEqual(ui_assets.button_target('anim', 'source/focus', layout), ('分支未取', ''))
        layout = {'target/normal/rect': 'n', 'target/diable/rect': 'typo'}
        self.assertEqual(ui_assets.button_target('normal', 'source/disable', layout), ('沿用 normal', 'n'))
        with self.assertRaisesRegex(ValueError, 'required'):
            ui_assets.button_target('check', 'source/disable', layout)

    def test_rectangle_test_is_exclusive_and_uses_extent(self):
        for rect, outcome in [
            ('0 0 8 6', '範圍內'),
            ('4 0 5 4', '超出'),
            ('0 1 3 6', '超出'),
            ('0 0 0 0', '零尺寸'),
            ('8 0 -8 0', '有負值'),
            ('8 0 _8 1', '非四數'),
            ('nan 1 2 3', '非四數'),
            ('1 2 3', '非四數'),
        ]:
            with self.subTest(rect=rect):
                self.assertEqual(ui_assets.box(rect, (8, 6)), outcome)
        self.assertEqual(ui_assets.box('0 0 0 0', None), '無圖可比')

    def test_string_index_preserves_rows_and_duplicate_keys(self):
        result = text_index('key\ttext\r\nT_A\t一\r\n\r\nT_A\t二\t三\r\n')
        self.assertEqual(result['T_A'], [(2, '一'), (4, '二\t三')])
        self.assertNotIn('t_a', result)


class Coverage(TestCase):
    def test_template_requires_an_existing_name_and_keeps_multiple_group_ids(self):
        groups = ui_templates.named_ids([('1', 'Mixed'), ('15', 'MIXED')])['mixed']
        self.assertEqual(groups, '1,15')
        cases = (groups, {'sasha': '49'}, {'north': '3'})
        self.assertIsNone(ui_templates.create_panel('shasa_description.bml', *cases))
        self.assertIsNone(ui_templates.create_panel('sasha_lv_31.bml', *cases))
        candidate = ui_templates.create_panel('sasha_lv_31_disable.bml', *cases)
        self.assertEqual((candidate.ids, candidate.groups, candidate.part), ('49', '1,15', 'lv_31_disable'))
        self.assertEqual(ui_templates.create_panel('north_smallicon.bml', *cases).rule, '隊名')
        self.assertIsNone(ui_templates.create_panel('changeavatar_info.bml', '115', {}, {}))

    def test_categories_are_disjoint_even_if_a_filename_matches_elsewhere(self):
        names = ['a/x.bml', 'b/x.bml', 'c/y.bml', 'd/z.bml']
        sc = SimpleNamespace(interfaces=dict.fromkeys(names))
        loads = [
            Site(10, 11, FLAT, ('A', 'X.bml'), ''),
            Site(20, 21, DIRECT, ('c', 'y.bml'), ''),
            Site(30, 31, GROUP, (None, 'z.bml'), ''),
        ]
        self.assertEqual(loads[-1].path, '')
        _, origins = ui_templates.coverage(sc, loads, {names[3]: object()})
        self.assertEqual(list(origins.values()), ['定名', '待查', '另讀', '模板'])
        with self.assertRaisesRegex(ValueError, 'overlap'):
            ui_templates.coverage(sc, loads, {names[0]: object()})

    def test_shortest_direct_path_per_slot_stops_after_two_edges(self):
        slots = {1: [(2, 41)], 2: [(3, 50)], 4: [(1, 41)], 5: [(8, 41)]}
        parents = {1: [(5, 500)], 2: [(1, 101), (1, 100)], 4: [(2, 201), (2, 203), (4, 401)]}
        links = ui_calls.paths(slots, parents, 4)
        self.assertEqual(
            links, [Link(1, 41, 4, 4, ()), Link(2, 41, 1, 4, (100, 201)), Link(3, 50, 2, 4, (201,))]
        )
        files = ui.setup_files({4: links}, [Site(4, 40, FLAT, ('a', 'b'), '')], {'a/b'})
        self.assertEqual(dict(files), {1: {'a/b'}, 2: {'a/b'}})


@patch('ui_calls.BASE', 0x106D000)
class Calls(TestCase):
    client = SimpleNamespace(pe=b'T_EXAMPLE\0button_x\0')

    def test_multiline_c_id_vs_dynamic_argument(self):
        lines = [
            '    a = sub_C3B7F0(',
            '        (_DWORD **)this,',
            '        (size_t *)"ID_x");',
            '    b = sub_C3B7F0(v, Name);',
            '    c = sub_C3B7F0(v, "Unrelated");',
        ]
        self.assertEqual(ui_calls.c_args(lines, 0, 0xC3B7F0), ('ID_x',))
        self.assertEqual(ui_calls.c_args(lines, 3, 0xC3B7F0), (None,))

    def test_both_calling_idioms_and_a_partial_pair(self):
        seq = code('push 0x106d00a', 'push 0x106d000', 'call pair', 'call load')
        s = ui_calls.read_site(self.client, 0, seq, 3, FLAT, [(2, PAIR)])
        self.assertEqual(s.args, ('T_EXAMPLE', 'button_x'))
        seq = code('push 0x106d000', 'call atom', 'push ecx', 'call atom', 'call read', 'call eax', 'call dom')
        tail = [(1, ATOM), (3, ATOM), (4, READ_XML), (5, None)]
        s = ui_calls.read_site(self.client, 0, seq, 6, DIRECT, tail)
        self.assertEqual(s.args, ('T_EXAMPLE', None))
        with self.assertRaisesRegex(ValueError, 'direct DOM'):
            ui_calls.read_site(self.client, 0, seq, 6, DIRECT, tail[:-1])
        self.assertEqual(
            ui_calls.arguments(self.client, code('push 0x106d000', 'jne 10', 'call x'), 2, 1), (None,)
        )

    def label_code(self, fmt):
        formatting = (
            [
                'lea edx, [ebp - 0x50]',
                'push edx',
                'call 0xfe0cb2',
                'add esp, 0xc',
                'lea eax, [ebp - 0x50]',
                'push eax',
            ]
            if fmt
            else []
        )
        return code(
            'sub esp, 0x1c',
            'mov ecx, esp',
            'mov dword ptr [ebp - 4], esp',
            'push 0x106d000',
            'call 0x42ff80',
            'mov dword ptr [ebp - 8], eax',
            'mov ecx, 0x11b1c40',
            'call 0x9b9890',
            'mov dword ptr [ebp - 0x10], eax',
            'mov ecx, dword ptr [ebp - 0x10]',
            'push ecx',
            *formatting,
            'push 0x106d00a',
            'mov ecx, dword ptr [ebp - 0x44]',
            'call 0xc3b7f0',
            'mov ecx, eax',
            'call 0xc440e0',
        )

    def test_localized_label_requires_the_same_key_result_and_receiver(self):
        seq = self.label_code(False)
        self.assertEqual(
            ui_calls.label_at(self.client, seq, 15), ui_calls.Label('T_EXAMPLE', 4, 7, None, 13, 15)
        )
        for i, ins in [(14, ('mov', 'ecx, edx')), (10, ('push', 'eax')), (1, ('mov', 'ecx, ebp'))]:
            altered = seq.copy()
            altered[i] = (i, *ins)
            self.assertIsNone(ui_calls.label_at(self.client, altered, 15))

    def test_sprintf_label_requires_the_same_buffer(self):
        seq = self.label_code(True)
        self.assertEqual(ui_calls.label_at(self.client, seq, 21).fmt_va, 13)
        seq[15] = (15, 'lea', 'eax, [ebp - 0x54]')
        self.assertIsNone(ui_calls.label_at(self.client, seq, 21))


class GroupsAndMaps(TestCase):
    def test_group_alternatives_are_not_matched_to_a_different_member(self):
        seq = code(
            'mov dword ptr [ebp - 0x40], ecx',
            'je 7',
            'mov ecx, dword ptr [ebp - 0x40]',
            'call group',
            'mov edx, dword ptr [ebp - 0x40]',
            'mov dword ptr [edx + 0xe8], eax',
            'jmp 11',
            'mov ecx, dword ptr [ebp - 0x40]',
            'call group',
            'mov edx, dword ptr [ebp - 0x40]',
            'mov dword ptr [edx + 0xe8], eax',
            'push key',
            'mov eax, dword ptr [ebp - 0x40]',
            'mov ecx, dword ptr [eax + 0xe8]',
            'call lookup',
        )
        sites = [Site(0, i, GROUP, ('a', str(i)), '') for i in (3, 8)] + [Site(0, 14, FIND_GROUP, ('id',), '')]
        self.assertEqual(
            [(dest, pc, ok) for _, dest, pc, _, ok in ui_groups.pairs(seq, sites)],
            [('[ebp-64]+232', 5, True), ('[ebp-64]+232', 10, True)],
        )
        seq[6] = (6, 'nop', '')  # now the first store is overwritten
        self.assertEqual([p[-1] for p in ui_groups.pairs(seq, sites)], [False, True])
        seq[4:6] = [(4, 'mov', 'eax, dword ptr [ebp - 0x40]'), (5, 'mov', 'dword ptr [eax + 0xe8], eax')]
        self.assertEqual([p[2] for p in ui_groups.pairs(seq, sites)], [10])  # EAX no longer holds the group
        seq[13] = (13, 'mov', 'ecx, dword ptr [eax + 0xe4]')
        self.assertFalse(list(ui_groups.pairs(seq, sites)))

    def test_local_receiver_may_not_be_reused(self):
        seq = code(
            'mov ecx, esi',
            'call group',
            'mov dword ptr [ebp - 0x10], eax',
            'mov ecx, edx',
            'push key',
            'mov ecx, dword ptr [ebp - 0x10]',
            'call lookup',
        )
        sites = [Site(0, 1, GROUP, ('a', 'file'), ''), Site(0, 6, FIND_GROUP, ('id',), '')]
        self.assertEqual(next(ui_groups.pairs(seq, sites))[1], '[ebp-16]')
        seq[3] = (3, 'mov', 'dword ptr [ebp - 0x10], ecx')
        with self.assertRaisesRegex(ValueError, 'reused'):
            list(ui_groups.pairs(seq, sites))

    def test_stage_selector_uses_dom_order_and_keeps_vs_separate(self):
        xml = fromstring(
            '<mapinfo><stage type="2"><pakname>Stage52</pakname></stage>'
            '<stage type="1"><pakname>Stage51</pakname></stage></mapinfo>'
        )
        cat = {1: ('甲', 'stage51'), 2: ('乙', 'stage52')}
        rows = list(ui_maps.selections(xml, 1, cat))
        self.assertEqual(rows[0], (0, '2', 1, '甲', 'stage51', 'stage52', '不同'))
        self.assertEqual(rows[1][5], 'stage51')
        self.assertEqual(next(ui_maps.selections(xml, 100, cat))[2:], (100, '', '', 'stage52', '表外'))
        with self.assertRaisesRegex(ValueError, 'pakname'):
            list(ui_maps.selections(fromstring('<mapinfo><stage/></mapinfo>'), 1, cat))

    def test_same_stage_set_and_ordered_types_can_still_reverse_9_and_17(self):
        catalog = {n: (str(n), f'stage{n:02}') for n in range(1, 21)}
        catalog.update({9: ('台北夜場', 'stage52'), 17: ('美國街頭球場', 'stage51')})
        swapped = {9: 17, 17: 9}
        nodes = ''.join(
            f'<stage type="{n}"><pakname>{catalog[swapped.get(n, n)][1]}</pakname></stage>' for n in catalog
        )
        rows = list(ui_maps.selections(fromstring(f'<mapinfo>{nodes}</mapinfo>'), 1, catalog))
        self.assertEqual({r[4] for r in rows}, {r[5] for r in rows})
        self.assertEqual(
            [r[2:6] for r in rows if r[-1] == '不同'],
            [(9, '台北夜場', 'stage52', 'stage51'), (17, '美國街頭球場', 'stage51', 'stage52')],
        )

    def test_pack_key_is_dereferenced_before_saving(self):
        seq = code(
            'call 0xb323e0',
            'mov dword ptr [ebp - 0x80], eax',
            'mov ecx, dword ptr [ebp - 0x80]',
            'mov edx, dword ptr [ecx]',
            'mov dword ptr [ebp - 0x10], edx',
        )
        self.assertEqual(ui_maps.atom_result(seq, 0), 'dword ptr [ebp - 0x10]')
        for i, arg in ((2, 'ecx, dword ptr [ebp - 0x84]'), (3, 'edx, ecx'), (4, 'dword ptr [ebp - 0x10], ecx')):
            changed = seq.copy()
            changed[i] = (i, 'mov', arg)
            with self.assertRaisesRegex(ValueError, 'name result'):
                ui_maps.atom_result(changed, 0)

    def test_pe_stage_subtraction_must_follow_the_field_read(self):
        seq = code(
            'add ecx, 0x1278',
            'mov dword ptr [ebp - 0x28], ecx',
            'mov edx, dword ptr [ebp - 0x28]',
            'mov eax, dword ptr [edx + 0x1c]',
            'sub eax, 1',
            'push eax',
            'lea ecx, [ebp - 0x88]',
            'push ecx',
            'mov ecx, ebx',
            'call 0x47f630',
        )
        self.assertEqual(ui_maps.index_call(seq), (9, 1))
        seq[3] = (3, 'mov', 'eax, dword ptr [edx + 0x20]')
        with self.assertRaisesRegex(ValueError, 'index field'):
            ui_maps.index_call(seq)
        seq[3:6] = [(3, 'mov', 'edx, dword ptr [ebp + 8]'), (4, 'sub', 'edx, 0x64'), (5, 'push', 'edx')]
        self.assertEqual(ui_maps.index_call(seq), (9, 100))
