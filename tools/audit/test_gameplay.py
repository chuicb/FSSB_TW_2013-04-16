"""Synthetic edge cases for the local gameplay evidence. No binary, disassembler, Lua or PAK needed."""

from pathlib import Path
from struct import pack
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import patch
from xml.etree.ElementTree import fromstring

import abilities
import bonuses
import dispatch
import formats
import gameplay
import motion_codes as codes
import npc
import previews
import skill_flags as flags
import timelines
from assets import INVERT, Scan
from client import exports


def asm(*instructions):
    return [(pc, *s.split(' ', 1)) for pc, s in enumerate(instructions)]


class StatChecks(TestCase):
    def test_negative_delta_changes_only_base_input(self):
        self.assertEqual(abilities.display(50, 3, -5), (48, (45, 48, 53), (24, 28)))
        self.assertEqual(abilities.display(50, 5, -3), (52, (50, 52, 55), (15, 12)))
        self.assertEqual(abilities.display(50, 2, -2), (50, (50, 50, 52), (5, 0)))

    def test_digit_selection_does_not_clamp_total(self):
        self.assertEqual(abilities.display(95, 10, 0), (105, (95, 105, 105), (10, 15)))
        self.assertEqual(abilities.display(0, 0, -12).digits, (19, 18))  # -12 IDIV 10 -> -1,-2
        with self.assertRaisesRegex(ValueError, 'signed range'):
            abilities.display(5, 1, 0xFFFF)

    def test_tags_require_both_reader_orders(self):
        lines = [
            f'sub_47EF40(v1, (OLECHAR *)L"./{root}stat_x{i}");' for root in ('root/', '') for i in range(14)
        ]
        c = SimpleNamespace(lines=lines, line={0x6FE7A0: 0, 0x953790: 14}, stops={0x6FE7A0: 14, 0x953790: 28})
        self.assertEqual(abilities.stat_tags(c)[-1], ('x13', 13, 27))
        lines[-2:] = reversed(lines[-2:])
        with self.assertRaisesRegex(ValueError, 'NPC stat paths'):
            abilities.stat_tags(c)

    def test_npc_path_requires_same_destination_on_fallback(self):
        pe = './stat_pass\0'.encode('utf-16le')
        tags = [('pass', 1, 2)]
        calls = ['push 0x400000', 'call 0x47ef40'] + ['lea ecx, [ebp - 0x40]', 'call 0x47df50'] * 2
        self.assertEqual(
            npc.stat_inputs(pe, asm(*calls), tags, './', '0x47df50'), {'pass': (0, '[ebp - 0x40]')}
        )
        with self.assertRaisesRegex(ValueError, 'PE stat keys'):
            npc.stat_inputs(pe[:-2], asm(*calls), tags, './', '0x47df50')
        calls[-2] = 'lea ecx, [ebp - 0x44]'
        with self.assertRaisesRegex(ValueError, 'value/default'):
            npc.stat_inputs(pe, asm(*calls), tags, './', '0x47df50')

    def test_npc_match_needs_all_five_stores_and_right_vector(self):
        sources = {'run': (0, '[ebp - 0x40]'), 'jump': (1, '[ebp - 0x44]')}
        lines = []
        for src, dst in [('0x40', '0x4c8'), ('0x44', '0x4c4')]:
            lines += [
                f'lea ecx, [ebp - {src}]',
                'call 0x9605d0',
                'mov edx, dword ptr [eax]',
                f'mov dword ptr [ebp - {dst}], edx',
            ]
        self.assertEqual(
            npc.stat_stores(asm(*lines * 5), sources, 0x4FC, False)['jump'], ['7', 'F', '17', '1F', '27']
        )
        with self.assertRaisesRegex(ValueError, 'counts'):
            npc.stat_stores(asm(*lines * 4), sources, 0x4FC, False)
        lines[0], lines[4] = lines[4], lines[0]
        with self.assertRaisesRegex(ValueError, 'run store'):
            npc.stat_stores(asm(*lines * 5), sources, 0x4FC, False)

    def test_fixed_load_chain_rejects_wrong_register_size_and_gaps(self):
        prefix = [
            'mov dword ptr [ebp - 8], ecx',
            'mov eax, dword ptr [ebp - 8]',
            'mov edx, dword ptr [eax + 0x4e8]',
        ]
        sample = asm(*prefix, 'fild dword ptr [edx + 0x34]', *prefix[1:], 'movzx ecx, byte ptr [edx + 0x2e0]')
        self.assertEqual([(r.pc, r.offset) for r in abilities.scan_reads(1, sample)], [(3, 52), (6, 736)])
        for extra in [
            ('movzx ecx, byte ptr [edx + 0x34]',),
            ('fild dword ptr [eax + 0x34]',),
            ('mov ecx, eax', 'fild dword ptr [edx + 0x34]'),
            ('fild dword ptr [edx + 0x35]',),
            ('mov dword ptr [edx + 0x34], eax',),
        ]:
            with self.subTest(extra=extra):
                self.assertFalse(list(abilities.scan_reads(1, asm(*prefix, *extra))))

    def test_training_preserves_unknown_magnitude_and_source_conflict(self):
        labels = {'跳': 1, '跑': 0}
        self.assertEqual(
            bonuses.training_text('跳強化訓練 II', '跳+、跑-2', labels), (1, 1, None, 0, -2, '缺增量')
        )
        self.assertEqual(
            bonuses.training_text('跑訓練III', '跳+1', labels), (0, 1, 1, None, None, '名稱與正項不同')
        )
        self.assertEqual(bonuses.training_text('跑 訓練? IV', '跑+1', labels)[-1], '名稱含問號')
        with self.assertRaisesRegex(ValueError, 'unrecognized'):
            bonuses.training_text('跑訓練 III', '跑+1、跳+2', labels)

    def test_individual_popup_fields_have_distinct_names(self):
        self.assertEqual(abilities.panel_ids('power')[2:], ['bar_str', 'bar_addstr', 'bar_minusstr'])
        self.assertEqual(
            abilities.panel_ids('drivein')[:2], ['s_vartexture_stat_drive_10', 's_vartexture_stat_drive_1']
        )

    def test_panel_is_selected_at_a_load_site_not_just_by_function(self):
        seq = asm(
            'push pack',
            'call 0xb323e0',
            'push panel1',
            'call 0xb323e0',
            'call 0x5e73c0',
            'push pack',
            'call 0xb323e0',
            'push panel2',
            'call 0xb323e0',
            'call 0x5e73c0',
        )
        c = SimpleNamespace(asm=lambda _: seq)
        with patch('ui_calls.literal', side_effect=lambda client, arg: arg):
            self.assertEqual(abilities.panel_at(c, 123, 4), 'pack/panel1')
            self.assertEqual(abilities.panel_at(c, 123, 9), 'pack/panel2')
            with self.assertRaisesRegex(ValueError, 'not a panel load'):
                abilities.panel_at(c, 123, 6)
            with self.assertRaisesRegex(ValueError, 'missing panel load'):
                abilities.panel_at(c, 123, 12)

    def test_hud_uses_the_bar_not_a_background_or_global_match(self):
        panel = fromstring(
            '<interface><sprite/><progressbar><id>bar_str</id><type>horizontal</type>'
            '<source><background><rect>0 0 0 0</rect></background>'
            '<bar><texture>./ui_game/game_05.png</texture><rect>1 2 3 4</rect></bar></source>'
            '<target><bar><rect>5 6 3 4</rect></bar></target></progressbar></interface>'
        )
        self.assertEqual(abilities.hud_bar(panel, 'bar_str'), (1, '1 2 3 4', '5 6 3 4'))
        with self.assertRaisesRegex(ValueError, 'HUD ID'):
            abilities.hud_bar(panel, 'bar_stamina')
        panel[1].find('source/bar/texture').text = './ui_lobby/other.png'
        with self.assertRaisesRegex(ValueError, 'HUD bar'):
            abilities.hud_bar(panel, 'bar_str')
        panel.append(panel[1])
        with self.assertRaisesRegex(ValueError, 'HUD ID'):
            abilities.hud_bar(panel, 'bar_str')


class TableChecks(TestCase):
    def test_two_reports_cannot_publish_the_same_table(self):
        a = SimpleNamespace(TABLES={'input': 'key', 'window': 'dt action'})
        b = SimpleNamespace(TABLES={'window': 'clip step'})
        with self.assertRaisesRegex(ValueError, 'Duplicate table: window'):
            gameplay.table_schemas(a, b)

    def test_batched_export_preserves_headers_empty_tables_and_row_order(self):
        schemas = {'first': 'id value', 'empty': 'step', 'last': 'key'}
        with TemporaryDirectory() as tmp, patch('client.ROOT', Path(tmp)), patch('client.MAX_OPEN_TABLES', 1):
            with exports(True, schemas) as record:
                record('first', 1, 'Q')
                record('last', 7)
                record('first', 2, 'E')
            out = Path(tmp) / '.cache/audit'
            self.assertEqual((out / 'first.tsv').read_bytes(), b'id\tvalue\n1\tQ\n2\tE\n')
            self.assertEqual((out / 'empty.tsv').read_bytes(), b'step\n')
            self.assertEqual((out / 'last.tsv').read_bytes(), b'key\n7\n')

    def test_bad_late_row_preserves_files_from_prior_run_across_batches(self):
        schemas = {'first': 'key', 'second': 'key'}
        with TemporaryDirectory() as tmp, patch('client.ROOT', Path(tmp)), patch('client.MAX_OPEN_TABLES', 1):
            with exports(True, schemas) as record:
                record('first', 2)
            with self.assertRaisesRegex(ValueError, 'second'), exports(True, schemas) as record:
                record('first', 7)
                record('second', 1, 2)
            out = Path(tmp) / '.cache/audit'
            self.assertEqual((out / 'first.tsv').read_bytes(), b'key\n2\n')
            self.assertEqual((out / 'second.tsv').read_bytes(), b'key\n')
            self.assertEqual(len(list(out.iterdir())), 2)

    def test_failed_schema_check_does_not_publish_partial_tables(self):
        with TemporaryDirectory() as tmp, patch('client.ROOT', Path(tmp)):
            with self.assertRaisesRegex(ValueError, 'motion-files'), exports(True, gameplay.TABLES) as record:
                record('motion-files', 1, 2, 3)
            self.assertEqual(list(Path(tmp).rglob('*.tsv')), [])


class FlagChecks(TestCase):
    def test_unsigned_high_bit_and_not_a_mask(self):
        self.assertEqual(flags.bit_of('eax, 0x80000000', 'eax'), 31)
        for value in (0, -1, 3, 1 << 32):
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, 'single bit'):
                flags.bit_of(f'eax, {value}', 'eax')

    def test_branch_must_skip_one_flag_store(self):
        code = asm(
            'mov edx, dword ptr [ebp + 0xc]',
            'and edx, 2',
            'je 0x5',
            'mov eax, dword ptr [ebp + 8]',
            'mov byte ptr [eax + 0x21], 1',
            'jmp 0x10',
        )
        self.assertEqual(flags.test_bit(code, 0, False), flags.Flag(33, 1, 1, 4))
        code[2] = (2, 'je', '0x4')
        with self.assertRaisesRegex(ValueError, 'bit guard'):
            flags.test_bit(code, 0, False)

    def test_index_query_is_not_expansion(self):
        code = asm(
            'mov eax, dword ptr [ebp + 8]',
            'and eax, 1',
            'je 0x5',
            'mov eax, 0x20',
            'jmp 0x5ba938',
            'jmp 0x5ba935',
        )
        self.assertEqual(flags.test_bit(code, 0, True), flags.Flag(32, 0, 1, 3))
        with self.assertRaisesRegex(ValueError, 'load'):
            flags.test_bit(code, 0, False)

    def test_copy_through_is_not_an_or(self):
        prefix = ['mov edx, dword ptr [ebp + 8]', 'movzx ecx, byte ptr [edx + 0x45]', 'cmp ecx, 1']
        a = 'mov eax, dword ptr [ebp + 0xc]'
        b = 'mov edx, dword ptr [ebp + 0xc]'
        noop = asm(*prefix, 'jne 0x8', a, b, 'mov ecx, dword ptr [edx]', 'mov dword ptr [eax], ecx', 'jmp 0x10')
        normal = asm(
            *prefix,
            'jne 0x9',
            a,
            'mov ecx, dword ptr [eax]',
            'or ecx, 0x20',
            b,
            'mov dword ptr [edx], ecx',
            'jmp 0x10',
        )
        self.assertEqual(flags.test_byte(noop, 0), (flags.Flag(69, None, 1, 7), 8))
        self.assertEqual(flags.test_byte(normal, 0), (flags.Flag(69, 5, 1, 6), 9))
        normal[2] = (2, 'cmp', 'ecx, 0')
        with self.assertRaisesRegex(ValueError, 'byte guard'):
            flags.test_byte(normal, 0)

    def test_listing_merges_two_cases_and_handles_pointer_slot_zero(self):
        stmts = ['case 0u:', 'case 3u:', '*a1 = 1;', 'case 1u:', 'a1[33] = 1;', 'case 2u:', 'case 4u:', '']
        c = SimpleNamespace(lines=stmts, line={flags.UNPACK: 0}, stops={flags.UNPACK: len(stmts)})
        incoming, _ = flags.listing(c, flags.UNPACK)
        self.assertEqual(incoming[0], {0: 2})
        self.assertEqual(incoming[3], incoming[0])
        self.assertEqual(incoming[1], {33: 4})

    def test_slot_must_belong_to_the_expected_bank(self):
        code = asm(
            'mov edx, dword ptr [ebp + 0xc]',
            'and edx, 1',
            'je 0x5',
            'mov eax, dword ptr [ebp + 8]',
            'mov byte ptr [eax], 1',
            'ret ',
        )
        c = SimpleNamespace(asm=lambda fn: code, u32={0x1010: 0}.__getitem__)
        with patch.dict(flags.BOUNDS, {flags.UNPACK: (0x1010, 1, 5)}):
            self.assertEqual(flags.pe_modes(c, flags.UNPACK)[0][0].bit, 0)
            code[4] = (4, 'mov', 'byte ptr [eax + 0x20], 1')
            with self.assertRaisesRegex(ValueError, '5B9560/0'):
                flags.pe_modes(c, flags.UNPACK)

    def test_lua_assignment_is_not_a_substring_or_comment(self):
        code = b'-- SKILL_X = 4\r\nSKILL_A = 128 -- note\nSOME_SKILL_X = 8\nSKILL_B=1\n'
        self.assertEqual(list(flags.constants(code)), [(2, b'SKILL_A', 7), (4, b'SKILL_B', 0)])
        with self.assertRaisesRegex(ValueError, 'Lua flag'):
            list(flags.constants(b'SKILL_C=9'))

    def test_npc_starting_bits_and_word_split(self):
        self.assertEqual(npc.masks([]), (1, 1))
        self.assertEqual(npc.masks([0, 3, 3, 31, 32, 40, 63]), (0x80000009, 0x80000101))
        for n in (-1, 64):
            with self.assertRaisesRegex(ValueError, 'two-word'):
                npc.masks([n])
        bank = {3: {0: flags.Flag(0, 0, 2, 4)}, 4: {32: flags.Flag(32, 0, 3, 5), 43: flags.Flag(43, 11, 4, 6)}}
        self.assertEqual(npc.slots(bank, 3, npc.masks([42, 43])), [0, 32, 43])

    def test_npc_position_is_a_value_only_in_tutorial(self):
        t = fromstring('<root><position>2</position></root>')
        m = fromstring('<root><matchchar id="8"><position/><position/></matchchar></root>')
        rows = list(npc.profiles({npc.TUTORIAL: t, npc.MATCH: m}))
        self.assertEqual([r[1:3] for r in rows], [(None, 2), (8, 0), (8, 1)])


class SelectionChecks(TestCase):
    def test_start_inside_function_with_seeded_second_switch(self):
        code = asm(
            'int3 ',
            'mov eax, dword ptr [ebp + 0x10]',
            'sub eax, 2',
            'cmp eax, 1',
            'ja 0x9',
            'jmp dword ptr [eax*4 + 0x400100]',
            'call 0x1234',
            'ret ',
            'call 0x3456',
            'ret ',
        )
        c = SimpleNamespace(asm=lambda fn: code, u32={0x400100: 6, 0x400104: 8}.__getitem__)
        env = {'[ebp + 0x10]': dispatch.Selector()}
        calls, tables = dispatch.follow(c, 0, 1, env)
        self.assertEqual(tables, {5})
        self.assertEqual(dict(calls), {(6, 0x1234, 0): 1 << 2, (8, 0x3456, 0): 1 << 3})
        self.assertNotIn('eax', env)

    def test_shared_outer_labels_quoted_case_and_goto(self):
        lines = [
            '    case 1:',
            '    case 2:',
            "        case '!':",
            '          goto LABEL_1;',
            '        case 3:',
            'LABEL_1:',
            '          sub_4459C0((int)v5, "MOVE");',
            '          if ( a4 != nullptr )',
            '            *a4 = 0;',
            '          break;',
        ]
        result = codes.c_selectors(lines, 0, len(lines), False)
        self.assertEqual(set(result), {(1, 33), (2, 33), (1, 3), (2, 3)})
        self.assertEqual(result[2, 33], ([('MOVE', 0, 6)], False))
        lines[6] = 'goto LABEL_1;'
        with self.assertRaisesRegex(ValueError, 'unterminated'):
            codes.c_selectors(lines, 0, len(lines), False)

    def test_two_writes_are_not_always_alternatives(self):
        lines = ['case 1:', 'sub_4459C0((int)v5, "A");', 'case 2:', 'sub_4459C0((int)v5, "B");', 'break;']
        items, conditional = codes.c_arm(lines, 0, len(lines), {})
        self.assertEqual(items, [('A', None, 1), ('B', None, 3)])
        self.assertEqual(
            codes.paths([], {20: 10, 40: 13}, [20, 40], conditional), ['overwritten', 'fallthrough']
        )
        with self.assertRaisesRegex(ValueError, 'sequential'):
            codes.paths([], {20: 10, 40: 14}, [20, 40], conditional)

    def test_distinguish_conditional_and_sequential_assignments(self):
        code = asm(
            'call 0x445880',
            'cmp dword ptr [eax + 0x304], 0',
            'je 0x7',
            'push 1',
            'lea ecx, [ebp - 0x18]',
            'call 0x4459c0',
            'jmp 0xa',
            'push 2',
            'lea ecx, [ebp - 0x18]',
            'call 0x4459c0',
            'ret ',
        )
        self.assertEqual(codes.paths(code, {5: 5, 9: 9}, [5, 9], True), ['flag!=0', 'flag=0'])
        with self.assertRaisesRegex(ValueError, 'second name'):
            codes.paths(code, {5: 5}, [5], True)

    def test_unguarded_optional_output_is_not_trusted(self):
        code = asm(
            'call 0x4459c0',
            'mov dword ptr [ebp - 0x1c], 2',
            'cmp dword ptr [ebp + 0x14], 0',
            'je 0x7',
            'mov eax, dword ptr [ebp + 0x14]',
            'mov ecx, dword ptr [ebp - 0x1c]',
            'mov dword ptr [eax], ecx',
            'ret ',
        )
        self.assertEqual(codes.output_value(code, {}, 0), 2)
        code[3] = (3, 'je', '0x6')
        with self.assertRaisesRegex(ValueError, 'aux guard'):
            codes.output_value(code, {}, 0)

    def test_c_event_queries_preserve_ambiguity_and_dynamic_arguments(self):
        lines = [''] * 5 + [
            '  v4 = sub_B323E0(&v1, "PassOut");',
            '  a = sub_534CF0(this, 9, 0x33u, *v4);',
            '  b = sub_534CF0(this, 9, 51, *v4);',
            '  c = sub_534CF0(this, 9, v3, *v4);',
        ]
        queries = codes.c_queries(SimpleNamespace(lines=lines, fn=lambda _: 1))
        self.assertEqual(dict(queries), {(1, 'PassOut', 9, 51): [6, 7], (1, 'PassOut', 9, None): [8]})

    def test_skill_key_includes_kind_but_not_title(self):
        rows = [('6', '2', 'A'), ('6', '3', '')]
        sc = SimpleNamespace(txt={'skillshop.txt': rows})
        self.assertEqual(previews.skill_shop(sc), {(2, 6): (2, 'A'), (3, 6): (3, '')})
        rows.append(('6', '3', 'B'))
        with self.assertRaisesRegex(ValueError, 'SkillShop'):
            previews.skill_shop(sc)

    def test_action_parity_and_branch(self):
        self.assertEqual(previews.action_code(20000000, 3), 20000000)
        self.assertEqual(previews.action_code(20000000, 4), 20000003)
        self.assertEqual(previews.action_code(20100000, 5), 20100001)
        self.assertEqual(previews.action_code(10020000, 5), 10020001)
        self.assertEqual(previews.action_code(10010000, 5), 10010000)
        with self.assertRaisesRegex(ValueError, 'positive'):
            previews.action_code(0, 4)


def name(raw):
    return (raw + b'\0').ljust(65, b'X')


def header(rate=30.0, frames=60):
    return b'ABCD' + pack('<fi', rate, frames) + name(b'None') + b'flags' + 4 * name(b'None')


class TimelineChecks(TestCase):
    def test_details_are_opt_in_and_preserve_offsets_and_float_bytes(self):
        data = b'SAMF\2\0\0\0' + bytes(65 + 8 + 65) + pack('<II', 0, 1)
        start = len(data)
        data += name(b'Clip') + header() + pack('<I', 1) + pack('<f', 0.25) + name(b'Key') + pack('<I', 0)
        details = []
        self.assertEqual(formats.animation(data), formats.animation(data, details=details))
        self.assertEqual(details, [(start, b'Clip', header(), [(b'\x00\x00\x80>', b'Key')])])
        clip = timelines.decode('a.sap', 0, details[0])
        self.assertEqual(
            (clip.name, clip.unknown, clip.flags, clip.event_time('Key')), ('Clip', b'ABCD', b'flags', 0.5)
        )
        with self.assertRaises(ValueError):
            formats.animation(data[:-1], details=[])

    def test_first_duplicate_wins_and_special_end_is_not_typo(self):
        events = [
            (pack('<f', v), n) for v, n in [(0.75, b'Pass'), (0.1, b'Pass'), (1.5, b'AniEnd'), (0, b'Zero')]
        ]
        clip = timelines.decode('a.sap', 1, (0, b'Move', header(), events))
        self.assertEqual(clip.event_time('Pass'), 1.5)
        self.assertEqual(clip.event_time('AnimEnd'), 2)
        self.assertEqual(clip.event_time('AniEnd'), 3)
        self.assertEqual(clip.event_time('Zero'), 0)
        self.assertIsNone(clip.event_time('pass'))

    def test_bad_timing_fails_before_join(self):
        for wrong in (
            header(float('inf')),
            header(0),
            header(frames=-2),
            header()[:-1],
            header().replace(b'None', b'Name', 1),
        ):
            with self.subTest(header=wrong[:12]), self.assertRaises(ValueError):
                timelines.decode('a', 0, (0, b'X', wrong, []))
        with self.assertRaisesRegex(ValueError, 'non-finite'):
            timelines.decode('a', 0, (0, b'X', header(), [(pack('<f', float('nan')), b'Y')]))

    def test_paired_queries_use_game_clips_only_and_keep_all_matches(self):
        def clip(n, event, when):
            return timelines.decode('a', n, (0, b'X', header(), [(pack('<f', when), event)]))

        rows = {
            'X': [clip(1, b'PassOut', 0.25)],
            'Y': [clip(2, b'PassIn', 0)],
            'Z': [clip(3, b'PassIn', 0.5), clip(4, b'PassIn', 0.75)],
        }
        idx = SimpleNamespace(get=lambda group, key: rows[key], hits=lambda *args: [clip(0, b'Other', 1)])
        game = {
            k: [codes.Assignment(v, None, 1, 1, 'direct')]
            for k, v in [((9, 51), 'X'), ((7, 10), 'Y'), ((7, 25), 'Z')]
        }
        preview = {('D2', 24): game[9, 51]}
        sites = [
            codes.Query(0x4A84E0, 0x4A6430, 0, 'PassOut', 9, 51, ()),
            codes.Query(0x4A852E, 0x4A6430, 0, 'PassIn', 7, None, ()),
        ]
        report = timelines.pass_report(idx, game, preview, sites)
        deltas = [r.split(' | ')[-1] for r in report if r.startswith('| M |')]
        self.assertEqual(deltas, ['+0.500000 |', '-0.500000 |', '-1.000000 |'])
        rows['Y'] = [clip(2, b'PassOut', 0)]
        with self.assertRaisesRegex(ValueError, 'no PassIn'):
            timelines.pass_report(idx, game, preview, sites)

    def test_numbered_search_stops_at_first_gap(self):
        entries = {'test/m.sap', 'test2/m.sap', 'test4/m.sap'}
        self.assertEqual(
            list(timelines.numbered(entries, 'test', 'm.sap')), ['test/m.sap', 'test2/m.sap', 'test3/m.sap']
        )

    def test_action_and_skill_keep_separate_cameras_and_man_clips(self):
        sc = SimpleNamespace(
            cameras=[('skill/x', 12, None), ('skill3/x', 18, None), ('actionslot/x', 44, None)],
            timelines={s: [(0, b'X', header(), [])] for s in ('skill/man.sap', 'actionslot/man.sap')},
        )
        files = [
            timelines.File('man', n, 1, 'BML', s.split('/')[0], 'man.sap', 'exact', s)
            for n, s in enumerate(sc.timelines, 1)
        ]
        with patch('timelines.sources', return_value=files):
            idx = timelines.Index(sc)
        self.assertEqual(idx.cameras_for('X'), [('skill', 12), ('skill3', 18)])
        self.assertEqual(idx.cameras_for('X', True), [('actionslot', 44)])
        self.assertEqual([v.key for v in idx.hits('man', 'X', False)], ['skill/man.sap#0'])
        self.assertEqual(len(idx.get('all', 'X')), 2)
        self.assertFalse(idx.get('all', 'x'))

    def test_config_scan_does_not_add_new_asset_references(self):
        a, b = (Scan(lambda *_: None, gameplay=val) for val in (True, False))
        for scan in (a, b):
            scan.markup(
                'ui_singleplay_npc',
                'tutorial_npc_setting.bml',
                b'<root><position>2</position></root>'.translate(INVERT),
            )
        self.assertEqual(a.game_config[npc.TUTORIAL].findtext('position'), '2')
        self.assertEqual(b.game_config, {})
        self.assertEqual(a.refs, b.refs)
