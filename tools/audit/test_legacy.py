"""No artifacts or Capstone: invented headers, disassemblies, counters and event observations."""

from itertools import product
from types import SimpleNamespace
from unittest import TestCase

import block_records as blocks
import legacy
import legacy_court as court
import legacy_ids as ids
import legacy_layout as layout
import play_modes as modes
import play_totals as totals
import play_writes as writes
import playdata as play
from block_drive import Window
from board_records import Readings, account


class OldNames(TestCase):
    def test_comments_do_not_supply_another_number_or_move_lines(self):
        text = """// #define C2H_NONE 12
/*
#define C2H_NO 23
*/   #  define C2H_ONE 6093//6087
#define H2C_ZERO 0  /* 10 */
#define OTHER 11
"""
        self.assertEqual(
            list(legacy.defines('h', text)), [('h', 4, 'C2H', 6093, 'C2H_ONE'), ('h', 5, 'H2C', 0, 'H2C_ZERO')]
        )

    def test_not_a_preprocessor(self):
        for bad in ('', '0x12', '1 2', '1 + 1', 'other', '1u'):
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, 'file:2'):
                list(legacy.defines('file', '\r\n#define C2S_A ' + bad))

    def test_direction_is_part_of_identity(self):
        old = list(legacy.defines('a', '#define C2S_LOGIN 13\n#define C2H_CATCH 13'))
        tw = {('C2H', 13): ids.Evidence(writes=2), ('H2C', 13): ids.Evidence(reads=1)}
        rows = {k: (x, y, other, also, status) for k, x, y, other, also, status in ids.join(old, tw)}
        self.assertEqual(rows['C2H', 13], ((old[1],), ids.Evidence(writes=2), 'C2S', 'H2C', '同向同號'))
        self.assertEqual(rows['C2S', 13][2:], ('C2H', 'C2H,H2C', '台表僅別向'))
        self.assertEqual(rows['H2C', 13][2:], ('C2H,C2S', 'C2H', '只見台表'))

    def test_identical_macros_and_aliases_are_all_preserved(self):
        a, b = legacy.defines('h', '#define C2S_OLD 66\n#define C2S_NEW 66')
        (x,) = ids.join([a, b, b], {})
        self.assertEqual(x[1], (a, b, b))
        self.assertEqual(x[-1], '台表未列')

    def test_empty_group_and_non_numeric_are_not_occurrences(self):
        tx = [SimpleNamespace(op=x) for x in (10, 10, 'unknown', None)]
        result = ids.current(tx, [SimpleNamespace(op=10)], {20: ([0], [], [], [0, 1]), 30: ([], [], [], [])})
        self.assertEqual(
            result,
            {
                ('C2S', 10): ids.Evidence(calls=2),
                ('S2C', 10): ids.Evidence(routes=1),
                ('C2H', 20): ids.Evidence(writes=1),
                ('H2C', 20): ids.Evidence(reads=2),
            },
        )

    def test_uncompared_prefix_has_its_own_status(self):
        (x,) = ids.join(legacy.defines('h', '#define U2H_ADDR 123'), {('U2H', 123): ids.Evidence()})
        self.assertEqual(x[-1], '不對讀')


class OldClasses(TestCase):
    @staticmethod
    def source(size='0x30'):
        return [
            'class Actor : public Base// Size=' + size + ' (Id=2)',
            '{',
            'union',
            '{',
            '  int x;',
            '};',
            '  float m_clock;// Offset=0x18 Size=0x8',
            '  void Test(unsigned x, Vector& v);',
            '  void TestExtra();',
            '};',
        ]

    def test_nested_close_and_method_not_a_field(self):
        part = self.source()
        cls = court.get_class(['', *part, *part], 'Actor')
        self.assertEqual((cls.size, cls.lines), (48, (1, 11)))
        self.assertEqual(cls.fields(), {'m_clock': (7, 24, 8, 'float')})
        self.assertEqual(cls.method('Test'), (8, 2))
        self.assertEqual(cls.method('TestExtra'), (9, 0))

    def test_conflicting_repeat_is_not_last_wins(self):
        part = self.source()
        for other in (self.source('0x34'), [*part[:-2], '  void Other();', '};']):
            with self.assertRaises(ValueError):
                court.get_class(['', *part, *other], 'Actor')

    def test_partial_declarations_fail_closed(self):
        src = ['', *self.source()]
        with self.assertRaisesRegex(ValueError, 'unclosed'):
            court.get_class(src[:-1], 'Actor')
        with self.assertRaisesRegex(ValueError, 'size'):
            court.get_class(src, 'Actor')

    def test_repeated_fields_and_overloads_are_ambiguous(self):
        cls = court.Class(
            (1,),
            20,
            (
                (2, 'int m_id;// Offset=0x4 Size=0x4'),
                (3, 'int m_id;// Offset=0x8 Size=0x4'),
                (4, 'void Put(int);'),
                (5, 'void Put();'),
            ),
        )
        with self.assertRaisesRegex(ValueError, 'duplicate'):
            cls.fields()
        with self.assertRaisesRegex(ValueError, 'simple declaration'):
            cls.method('Put')

    def test_enum_keeps_each_line_number(self):
        data = ['enum Action', '{', 'A=0,', 'X=7', '};']
        self.assertEqual(court.enum(['', *data, *data], 'Action'), {0: ('A', 3, 8), 7: ('X', 4, 9)})
        with self.assertRaises(ValueError):
            court.enum(['', *data[:3], 'B=0', '};'], 'Action')

    def test_lua_keeps_ball_and_character_independent(self):
        states = court.lua_states(b'STATE_A=1 -- example\nBALLSTATE_B=1\nINPUT_SIGNAL = 3\nSTATE_Start = 4')
        self.assertEqual(
            states, {'C': {1: ('STATE_A', 1), 3: ('INPUT_SIGNAL', 3)}, 'B': {1: ('BALLSTATE_B', 2)}}
        )
        with self.assertRaisesRegex(ValueError, 'duplicate'):
            court.lua_states(b'STATE_A=1\nINPUT_SIGNAL=1')

    def test_two_assignments_one_key(self):
        result = court.motion_counts(
            {(1, 1): ['a', 'b'], (1, 128): ['c'], (1, 141): ['d', 'e'], (2, 1): ['x']}, 128
        )
        self.assertEqual(result, {1: (3, 5, 141, 1, 2), 2: (1, 1, 1, 0, 0)})


class FieldChecks(TestCase):
    def test_width_and_direction_are_based_on_the_operand(self):
        for op, arg, action, width in (
            ('cmp', 'dword ptr [edx + 0x10], 0', '讀', 4),
            ('mov', 'byte ptr [ecx + 0x10], al', '寫', 1),
            ('movzx', 'edx, byte ptr [ecx + 0x10]', '讀', 1),
            ('fld', 'qword ptr [eax + 0x10]', '讀', 8),
            ('fstp', 'qword ptr [eax + 0x10]', '寫', 8),
            ('add', 'ecx, 0x10', '取址', None),
        ):
            with self.subTest(op=op):
                self.assertEqual(layout.access(op, arg, 16), (action, width))

    def test_wrong_displacement_or_width_is_not_evidence(self):
        for arg in ('edx, byte ptr [ecx + 0x100]', 'edx, word ptr [ecx + 0x10]', 'eax, 0x10'):
            with self.assertRaises(ValueError):
                layout.access('mov', arg, 16)

    def test_index_unit_is_not_access_width(self):
        c = SimpleNamespace(
            lines=['', 'read a[6];'],
            fn=lambda _: 0xA,
            fn_at=lambda _: 0xA,
            asm=lambda _: [(0xB, 'fld', 'qword ptr [ecx + 0x18]')],
        )
        r = layout.observe(c, 'B', 'old', 24, 1, 0xB, 4)
        self.assertEqual((r[4], r[8]), (8, 4))
        with self.assertRaisesRegex(ValueError, 'L1'):
            layout.observe(c, 'B', 'old', 24, 1, 0xB, 8)
        c.fn_at = lambda _: 0xD
        with self.assertRaisesRegex(ValueError, 'scope'):
            layout.observe(c, 'B', 'old', 24, 1, 0xB, 4)


class Maps(TestCase):
    def test_apply_zeroes_full_extent_and_remembers_overwrites(self):
        a = play.Init(3254, 11, 1, 2)
        b = play.Init(3254, 41, 3, 4)
        mapping, history = play.apply([a, b])
        self.assertEqual((len(mapping), sum(mapping.values())), (223, 41))
        self.assertEqual(history[11, 46], [a, b])
        self.assertEqual(mapping[11, 46], 41)
        self.assertEqual(mapping[12, 27], 0)

    def test_unrecognized_address_or_row(self):
        for off, k in ((3207, 0), (3431, 0), (3405, 83), (3405, -1)):
            with self.assertRaisesRegex(ValueError, 'initializer'):
                play.apply([play.Init(off, k, 1, 2)])

    def test_strict_upper_bound_fallback_vs_adjacent_zero(self):
        # A deliberately nonzero row 0 differentiates fallback from the next table's first byte.
        for group, limit in ((11, 195), (12, 28)):
            mapping = {(group, 0): 7, (group, limit - 1): 82}
            self.assertEqual(
                [play.lookup(mapping, group, n) for n in (limit - 1, limit, limit + 1, 255)], [82, 0, 7, 7]
            )
        for no in (-1, 256):
            with self.assertRaises(ValueError):
                play.lookup({}, 11, no)

    def test_special_group_is_not_a_direct_lookup(self):
        mapping = {(11, 64): 22, (11, 142): 68}
        self.assertEqual([play.lookup(mapping, 18, n) for n in (18, 19, 20, 42)], [12, 12, 22, 68])
        self.assertEqual([play.lookup(mapping, 7, n) for n in (18, 19, 20, 42)], [12, 12, 22, 0])
        self.assertEqual(play.lookup(mapping, 15, 20), 0)

    def test_checked_row_and_column(self):
        self.assertEqual((play.cell(0), play.cell(76), play.cell(76, 6), play.cell(82, 6)), (2, 534, 540, 582))
        for k, j in ((-1, 6), (83, 0), (0, 7), (1, -1)):
            with self.assertRaises(ValueError):
                play.cell(k, j)

    def test_compare_order_is_not_offset_order(self):
        other = blocks.seeded({86: 2, 541: 3, 534: 7, 555: 22}, {})
        snapshot = other
        for code in (5, 6, 9, 13, 0):
            current, new = snapshot.read()
            self.assertEqual(current, code)
            self.assertEqual(new.data, other.data)
            self.assertEqual(sum(x != y for x, y in zip(new.seen, snapshot.seen, strict=True)), int(bool(code)))
            snapshot = new
        self.assertEqual(other.seen, play.EMPTY)

    def test_one_based_code_is_not_the_row_or_count(self):
        state = blocks.seeded({play.cell(17): 255}, {})
        code, after = state.read()
        self.assertEqual((code, after.seen[13], after.read()[0]), (14, 255, 0))

    def test_dword_comparison_even_when_low_byte_matches(self):
        state = blocks.seeded({534: 1}, {5: 257})
        code, after = state.read()
        self.assertEqual((code, after.seen[5]), (6, 1))

    def test_nonzero_to_zero_is_a_change(self):
        state = blocks.seeded({}, {5: 3})
        self.assertEqual(state.read(), (6, blocks.Ledger()))
        self.assertEqual(totals.nonzero(state.data), ())

    def test_every_offset_has_only_one_watch_or_none(self):
        rows = (50, 74, 72, 40, 77, 76, 69, 58, 79, 16, 23, 75, 12, 17)
        keys = {2 + 7 * k: i for i, k in enumerate(rows, 1)}
        for p in range(totals.SIZE):
            code, _ = blocks.Ledger().change(p).read()
            self.assertEqual(code, keys.get(p, 0), p)

    def test_invalid_inputs(self):
        for seen in ([0] * 13, [0] * 15, [-1] * 14, [1 << 32] * 14):
            with self.assertRaises(ValueError):
                play.select(bytes(752), seen)
        with self.assertRaises(ValueError):
            play.select(bytes(555), play.EMPTY)
        for p, i in ((-1, 0), (752, 1), (0, -1), (0, 14)):
            with self.assertRaises(ValueError):
                blocks.seeded({p: 0}, {i: 0})

    def test_only_the_last_compare_falls_through(self):
        arm = play.watch_arm(0, 352, 0x200)
        self.assertEqual(arm[2], ('xor', 'edx, edx'))
        self.assertEqual(arm[7], ('je', '0x200'))
        self.assertEqual(arm[15], ('mov', 'edx, 1'))
        self.assertEqual(arm[-1], ('jmp', '0xa3e548'))
        end = play.watch_arm(13, 121, 0xA3E548)
        self.assertEqual(end[15], ('mov', 'edx, 0xe'))
        self.assertEqual(end[-1], ('mov', 'word ptr [ebp - 4], dx'))


class LayerChecks(TestCase):
    def test_game_and_ground_same_seven_slots(self):
        for layer, f in product(('Game', 'GamePlayGround'), (0, 1, 4, 16, 32, 36, 128, 144)):
            widths = [modes.size(layer, i, f) for i in (86, 87, 88, 89, 90, 91, 110)]
            self.assertEqual(widths, [4, 0, 4, 2, 0, 0, 12] if f in (0, 16, 128) else [None] * 7)

    def test_practice_body_zero_does_not_mean_unreached(self):
        def sizes(f):
            return [modes.size('GamePractice', i, f) for i in (86, 87, 88, 89, 90, 91, 110)]

        self.assertEqual(sizes(0), [None] * 6 + [12])
        self.assertEqual(sizes(128), [4, 0, 4, 0, None, 0, 12])
        self.assertEqual(sizes(4), [None] * 7)

    def test_practice_86_uses_two_reads(self):
        self.assertIsNone(modes.size('GamePractice', 86, 128, saved=16))
        self.assertEqual(modes.size('GamePractice', 86, 16, saved=128), 4)
        self.assertIsNone(modes.size('GamePractice', 86, 4, saved=128))

    def test_word_add_vs_increment(self):
        self.assertEqual(modes.practice_word(86, 65535, 65538), 1)
        self.assertEqual(modes.practice_word(89, 65535, 2), 0)
        with self.assertRaises(ValueError):
            modes.practice_word(90, 0)

    def test_master_off_preserves_old_flag_but_stops_counting(self):
        for prior in (True, False):
            self.assertEqual(modes.stage(0, 1, 0, 0, False, prior), (False, prior, False, False))

    def test_master_on_has_multiple_clear_paths(self):
        for f, k, flag, q, reset in (
            (0, 2, 0, 0, True),
            (128, 1, 0, 0, True),
            (0, 1, 1, 0, False),
            (0, 0, 0, 2, False),
        ):
            self.assertEqual(modes.stage(f, k, flag, q, True, True), (reset, False, False, False))

    def test_collect_does_not_require_counting(self):
        self.assertEqual(modes.stage(0, 3, 0, 0, True, False), (True, False, False, True))
        self.assertEqual(modes.stage(0, 1, 2, 0, True, False), (False, False, False, True))
        for k in (0, 1):
            self.assertEqual(modes.stage(0, k, 0, 0, True, False), (True, True, True, True))

    def test_unknown_layer_and_slot_fail(self):
        for layer, slot in (('Other', 89), ('Game', 92)):
            with self.assertRaises(ValueError):
                modes.size(layer, slot, 0)


class OutputChecks(TestCase):
    def test_extents_and_coordinates(self):
        fields = list(totals.fields())
        self.assertEqual([i for i, *_ in fields], list(range(752)))
        self.assertEqual(len({t[1:] for t in fields}), 752)
        self.assertEqual(
            [fields[i][1:] for i in (2, 582, 583, 587, 607, 746, 751)],
            [(2, 0, 0), (2, 82, 6), (3, 0, 0), (3, 0, 4), (7, 1, 0), (8, 33, 3), (10, 0, 1)],
        )

    def test_nonzero_order_and_absence(self):
        self.assertEqual(totals.nonzero(None), ())
        self.assertEqual(totals.nonzero(bytes(752)), ())
        s = blocks.seeded({585: 3, 540: 1, 751: 255}, {})
        self.assertEqual(totals.nonzero(s.data), ((2, 76, 6, 1), (3, 0, 2, 3), (10, 0, 1, 255)))
        self.assertEqual(s.read()[0], 0)

    def test_nonzero_is_not_a_delta(self):
        s = blocks.seeded({352: 7, 534: 3}, {0: 7, 5: 3})
        self.assertEqual(s.read()[0], 0)
        self.assertEqual(totals.nonzero(s.data), ((2, 50, 0, 7), (2, 76, 0, 3)))

    def test_page_boundaries(self):
        for n, expected in (
            (0, ()),
            (1, ((0, 1),)),
            (200, ((0, 200),)),
            (201, ((0, 200), (200, 1))),
            (400, ((0, 200), (200, 200))),
            (401, ((0, 200), (200, 200), (200, 1))),
        ):
            self.assertEqual(totals.pages(n), expected)

    def test_start_is_previous_count_not_previous_end(self):
        spans = totals.pages(752)
        self.assertEqual([x.start for x in spans], [0, 200, 200, 200])
        self.assertEqual([x.length for x in spans], [804, 804, 804, 612])
        self.assertEqual(len({p for s in spans for p in range(s.start, s.start + s.count)}), 400)

    def test_valid_byte_and_count_ranges(self):
        for v in (bytes(751), [256] * 752, [-1] * 752):
            with self.assertRaises(ValueError):
                totals.nonzero(v)
        for n in (-1, 753):
            with self.assertRaises(ValueError):
                totals.pages(n)


class PairedIncrements(TestCase):
    @staticmethod
    def example(j=0, edit='add'):
        src = f'byte ptr [ecx + eax + {2 + j}]'
        lookup = [
            ('movzx', 'eax, byte ptr [ebp - 0xc]'),
            ('imul', 'eax, eax, 7'),
            ('mov', 'ecx, dword ptr [ebp - 4]'),
        ]
        code = [*lookup, ('mov', 'dl, ' + src), (edit, 'dl, 1'), *lookup, ('mov', src + ', dl')]
        return [(i, op, arg) for i, (op, arg) in enumerate(code, 100)]

    def test_seven_columns_both_directions(self):
        for j, (op, amount) in product(range(7), (('add', 1), ('sub', -1))):
            (s,) = writes.increments(self.example(j, op))
            self.assertEqual(s, (j, amount, 103, 104, 108, 'ebp - 4', 'ebp - 0xc'))

    def test_same_destination_with_different_sources_is_not_evidence(self):
        for i, arg in (
            (0, 'eax, byte ptr [ebp - 8]'),
            (2, 'ecx, dword ptr [ebp - 8]'),
            (3, 'dl, byte ptr [ecx + eax + 3]'),
            (4, 'al, 1'),
            (4, 'dl, 2'),
        ):
            code = self.example()
            code[i] = (*code[i][:2], arg)
            with self.assertRaises(ValueError):
                list(writes.increments(code))

    def test_stride_checked_even_if_both_addresses_match(self):
        code = self.example()
        for i in (1, 6):
            code[i] = (*code[i][:2], 'eax, eax, 8')
        with self.assertRaises(ValueError):
            list(writes.increments(code))

    def test_same_column_different_branches_do_not_follow_c_order(self):
        fake = SimpleNamespace(
            line={10: 1},
            stops={10: 3},
            lines=['', '++*(_BYTE *)(b + 7 * i + 2);', '++*(_BYTE *)(b + 7 * i + 2);'],
            asm=lambda fn: self.example() + self.example(),
        )
        with self.assertRaises(ValueError):
            list(writes.join(fake, 10))


class Proposals(TestCase):
    window = Window(1.0, 0.2, 0.5)

    def test_diagnostic_columns(self):
        for d, t, j in ((1, 0.25, 1), (2, 0.25, 2), (1, 0.125, 3), (2, 0.125, 4)):
            m = blocks.measure(self.window, t, d=d)
            self.assertEqual(m.col, j)
            self.assertEqual(m.success is not None, j == 1)
            state = blocks.proposal(blocks.Ledger(), 40, m)
            self.assertEqual((state.data[0], state.data[282 + j]), (1, 1))
            self.assertEqual(state.read()[0], 4 if j == 1 else 0)

    def test_diagnostic_written_before_lock(self):
        m = blocks.measure(self.window, 0.25, locked=True)
        self.assertEqual((m.col, m.call.value, m.success), (1, 0, None))
        s = blocks.proposal(blocks.Ledger(), 40, m)
        self.assertEqual(totals.nonzero(s.data), ((0, 0, 0, 1), (2, 40, 1, 1)))

    def test_time_strict_at_either_limit(self):
        for t in (0.2, 0.5):
            self.assertEqual(blocks.measure(self.window, t).col, 3)

    def test_counter_flag_does_not_select_proposal(self):
        x = blocks.measure(self.window, 0.25, enabled=False)
        self.assertEqual((x.col, x.call.value, x.success), (None, 7, None))
        self.assertEqual(blocks.proposal(blocks.Ledger(), 40, x), blocks.Ledger())

    def test_an_alternative_and_rescue_do_not_double_add(self):
        for args, value, pc in (
            ({}, 7, 0x500B05),
            ({'will': False}, 2, 0x500B05),
            ({'main': 32767, 'rescue': True}, 2, 0x501ED1),
            ({'main': 32767}, 0, None),
        ):
            m = blocks.measure(self.window, 0.25, **args)
            self.assertEqual((m.call.value, m.success), (value, pc))
            self.assertEqual(blocks.proposal(blocks.Ledger(), 40, m).data[282], int(bool(pc)))

    def test_same_proposal_different_rows(self):
        m = blocks.measure(self.window, 0.25)
        self.assertEqual([blocks.proposal(blocks.Ledger(), k, m).read()[0] for k in (0, 40, 77)], [0, 4, 5])

    def test_second_press_checks_nonzero_and_exact_site(self):
        for enabled, pc, b0 in product(range(2), (0x4E8F72, 0x4E8E19, 0x4E940E, None), range(3)):
            s = blocks.seeded({534: b0, 535: 255}, {5: b0})
            after = blocks.move(s, 76, enabled, pc)
            if enabled and pc == 0x4E8F72 and b0:
                self.assertEqual(after.data[534:536], bytes((b0 - 1, 0)))
                self.assertEqual(after.read()[0], 6)
                self.assertEqual(len(totals.nonzero(after.data)), b0 - 1)
            else:
                self.assertEqual(after, s)

    def test_wrap_is_one_byte(self):
        s = blocks.seeded({534: 255, 535: 44}, {5: 255})
        self.assertEqual(s.change(534).data[534:536], b'\0,')
        self.assertEqual(s.change(534).read()[0], 6)
        with self.assertRaises(ValueError):
            s.change(534, 2)


class NoticeChecks(TestCase):
    @staticmethod
    def send(state, *, me=7, n=10, event='BlockIn', value=7, enabled=True, **kw):
        return blocks.notice(
            state, (19, n), event, value, 76, own=me == 7, other=me == 2, enabled=enabled, **kw
        )

    def test_two_sides_do_not_share_a_ledger(self):
        start = blocks.seeded({534: 1}, {})
        a = self.send(start)
        b = self.send(start, me=2)
        self.assertEqual((a.v89, a.length, a.code, a.store, a.offset, a.after), (0x4F4431, 2, 6, None, None, 6))
        self.assertEqual(
            (b.v89, b.length, b.code, b.store, b.offset, b.after), (None, None, None, 0x4F48B0, 540, 6)
        )
        self.assertEqual((start.seen[5], a.ledger.seen[5], b.ledger.seen[5]), (0, 1, 0))
        self.assertEqual((start.data[540], a.ledger.data[540], b.ledger.data[540]), (0, 0, 1))

    def test_original_number_before_replacement(self):
        for k, offset, code in ((0, 8, 0), (40, 288, 4), (77, 547, 5)):
            state = blocks.Ledger().change(play.cell(k))
            (me, prior, a), (_, b0, b), (key, c0, c) = blocks.views(state, 7, k, True)
            self.assertEqual((me, prior, a.code, a.store), (7, state, code, None))
            self.assertEqual((b0, b.offset, b.code), (blocks.Ledger(), offset, None))
            self.assertEqual((key, c0, c.ledger), (8, blocks.Ledger(), blocks.Ledger()))

    def test_in_no_count_still_reads_guard_snapshot(self):
        views = list(blocks.views(blocks.seeded({534: 7}, {}), 7, 0, False))
        self.assertEqual([a.code for _, _, a in views], [6, None, None])
        self.assertTrue(all(a.ledger.data == b.data for _, b, a in views))

    def test_neither_side(self):
        a = self.send(blocks.Ledger(), me=8)
        self.assertEqual((a.ledger, a.v89, a.after), (blocks.Ledger(), None, 6))

    def test_tail_alone_is_not_code_six(self):
        after = self.send(blocks.Ledger(), me=2).ledger
        self.assertEqual(after.read()[0], 0)
        self.assertEqual(totals.nonzero(after.data), ((2, 76, 6, 1),))

    def test_earlier_difference_stays_first(self):
        a = self.send(blocks.seeded({534: 7, 352: 2}, {}))
        self.assertEqual((a.code, a.ledger.seen[0], a.ledger.seen[5]), (1, 2, 0))
        self.assertEqual(blocks.different(a.ledger), (5,))
        self.assertEqual(a.ledger.read()[0], 6)

    def test_check_precedes_counter_enable_and_number(self):
        for n in (10, 17):
            a = self.send(blocks.seeded({534: 6}, {}), n=n, enabled=False)
            self.assertEqual((a.code, a.store), (6, None))
            self.assertIsNone(self.send(blocks.Ledger(), n=n, me=2, enabled=False).store)
        self.assertEqual(self.send(blocks.Ledger(), n=17).after, 7)

    def test_current_number_filters_tail_stores(self):
        for n, v in product((1, 10, 13, 17, 18, 19, 20), (2, 7, 8)):
            want = (n in (10, 13, 18, 20) and v in (2, 7)) or (n == 17 and v == 8)
            self.assertEqual(bool(self.send(blocks.Ledger(), me=2, n=n, value=v).store), want)
        self.assertIsNone(blocks.write_site((11, 10), 'BlockIn', 7))

    def test_catch_does_not_consume_own_eight(self):
        x = self.send(blocks.Ledger(), n=17, value=8, event='CatchIn')
        self.assertEqual((x.after, x.code), (8, None))
        y = self.send(x.ledger, n=17, value=x.after, event='BlockOk')
        self.assertEqual((y.v89, y.code), (0x530144, 0))
        self.assertEqual(self.send(blocks.Ledger(), me=2, n=17, value=8, event='CatchIn').store, 0x4F4B69)

    def test_blockout_one_and_three_only_touch_tail(self):
        for v, pc in ((1, 0x50DDA3), (3, 0x50E063), (7, None)):
            a = self.send(blocks.Ledger(), me=2, n=1, value=v, event='BlockOut')
            self.assertEqual((a.store, a.v89), (pc, None))
            self.assertIsNone(self.send(blocks.Ledger(), n=1, value=v, event='BlockOut').v89)

    def test_blockok_one_uses_other_call_and_kind_gate(self):
        for kind in (0, 1):
            a = self.send(blocks.Ledger(), event='BlockOk', value=1, kind=kind)
            self.assertEqual(a.v89, 0x5301BE if kind else None)
        self.assertIsNone(self.send(blocks.Ledger(), event='BlockOk', value=6).v89)

    def test_call_and_actual_size_are_separate(self):
        for f, kind, pc, b in (
            (0, 0, 0x4F4431, 2),
            (4, 1, 0x4F447B, None),
            (16, 1, None, None),
            (128, 0, None, None),
            (128, 1, 0x4F447B, 2),
        ):
            a = self.send(blocks.Ledger(), f=f, kind=kind)
            self.assertEqual((a.v89, a.length), (pc, b))
            self.assertEqual(a.code, 0 if b else None)

    def test_practice_keeps_d_and_increments_first(self):
        for f in (0, 128):
            src = blocks.seeded({534: 1}, {})._replace(practice=65535)
            a = self.send(src, layer='GamePractice', f=f)
            self.assertEqual((a.length, a.code, a.ledger.practice), (0 if f else None, None, 0))
            self.assertEqual(a.ledger.seen, src.seen)


class ReboundChecks(TestCase):
    def test_two_entry_points_same_zero_length(self):
        for group, pc, write in ((16, 0x50FB81, 0x50FB5B), (18, 0x5124E8, 0x5124C2)):
            x = account(group, 1, Readings())
            self.assertEqual((x.slot, x.pc, x.op, x.length, x.counter, x.write), (87, pc, 7028, 0, 585, write))

    def test_slot_and_counter_are_independent(self):
        for g in (16, 18):
            x = account(g, 1, Readings(), count=False)
            self.assertEqual((x.slot, x.counter), (87, None))
            x = account(g, 0, Readings())
            self.assertEqual((x.slot, x.counter), (None, 586))

    def test_missing_solution_and_air_do_not_count_as_success(self):
        for group, air in product((16, 18), (None, 1)):
            x = account(group, 1, Readings(air=air))
            self.assertEqual((x.slot, x.counter), (None, None))
            self.assertEqual(account(group, 0, Readings(air=air)).counter, 586)

    def test_the_two_pairs_of_flags_are_not_interchangeable(self):
        for flags, first, second in (
            ({'f1339': 1}, None, 87),
            ({'f1340': 0}, None, 87),
            ({'f1347': 1}, 87, None),
            ({'f1348': 1}, 87, None),
        ):
            b = Readings(**flags)
            self.assertEqual((account(16, 1, b).slot, account(18, 1, b).slot), (first, second))

    def test_zero_and_up(self):
        b = Readings(f1348=1)
        self.assertEqual(account(16, 0, b).write, 0x50FDA7)
        self.assertIsNone(account(18, 0, b).write)
        self.assertEqual(account(18, 0, Readings()).write, 0x512883)

    def test_missing_1340_can_use_slot_91(self):
        b = Readings(f1340=0, role=3)
        x = account(16, 1, b)
        self.assertEqual((x.slot, x.pc, x.op, x.counter), (91, 0x50FC4A, 7032, None))
        for q in (b._replace(role=1), b._replace(flag6a24=0), b._replace(f1339=1)):
            self.assertIsNone(account(16, 1, q).slot)

    def test_7029_and_1244_are_not_v87(self):
        b = Readings(f1347=1)
        for group, slot in ((16, 87), (18, None)):
            x = account(group, 1, b)
            self.assertEqual((x.slot, x.clear, x.primary, x.peer), (slot, 1, 1, 1))
            off = account(group, 1, b._replace(flag6a6c=0))
            self.assertEqual((off.slot, off.clear, off.primary, off.peer), (slot, 0, 0, 0))
            y = account(group, 1, b, f=4)
            self.assertEqual((y.clear, y.primary, y.peer), (1, 0, 1))

    def test_flag_can_clear_even_when_not_local(self):
        for group, value in product((16, 18), (1, 0)):
            x = account(group, value, Readings(f1347=1), local=False)
            self.assertEqual((x.slot, x.counter, x.clear, x.primary, x.peer), (None, None, value, 0, 0))

    def test_mode_and_kind_gates(self):
        for group in (16, 18):
            for f, kind, want, op in (
                (0, 0, 87, 7028),
                (16, 1, None, None),
                (128, 0, None, None),
                (32, 1, 87, None),
                (128, 1, 87, 7028),
            ):
                x = account(group, 1, Readings(), f=f, kind=kind)
                self.assertEqual((x.slot, x.op, x.counter), (want, op, 585 if not f else None))

    def test_practice_override_can_skip_primary(self):
        for f in (0, 128):
            x = account(16, 1, Readings(), layer='GamePractice', f=f)
            self.assertEqual((x.word, x.length), (10318, 0 if f else None))
            y = account(16, 1, Readings(f1340=0, role=3), layer='GamePractice', f=f)
            self.assertEqual(y.word, 10324)

    def test_no_extrapolation_to_17(self):
        with self.assertRaisesRegex(ValueError, 'record path'):
            account(17, 1, Readings())
