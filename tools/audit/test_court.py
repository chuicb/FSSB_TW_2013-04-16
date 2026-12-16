"""Offline court evidence regressions with tiny invented records, clips and instruction sequences."""

from decimal import Decimal
from math import inf, nan, nextafter
from struct import pack, unpack_from
from types import SimpleNamespace
from unittest import TestCase
from xml.etree.ElementTree import Element, fromstring

import ball
import court_events
import court_queue
import origins
import peer
import releases
import scoring
import shot_inputs
import solutions
import timelines
from assets import INVERT, Scan
from client import single


def asm(*lines):
    return [(pc, s.partition(' ')[0], s.partition(' ')[2]) for pc, s in enumerate(lines)]


class SectorChecks(TestCase):
    grid = solutions.Grid((2.3, 3.5, 4.8, 6.0, 7.5), (34, 70, 106, 142))

    def test_both_axes_use_right_bin_at_an_edge(self):
        self.assertEqual(self.grid.ticks, (6189, 12743, 19296, 25850))
        for j, t in enumerate(self.grid.ticks, 1):
            self.assertEqual(self.grid.sector(0, t - 1), j)
            self.assertEqual(self.grid.sector(0, t), j + 1)
        for j, d in enumerate(self.grid.distances, 1):
            self.assertEqual(self.grid.sector(nextafter(d, 0), 0), (j - 1) * 5 + 1)
            self.assertEqual(self.grid.sector(d, 0), j * 5 + 1)
        self.assertEqual(self.grid.sector(6, 12743), 23)

    def test_direction_rollover_is_strict_and_uses_65535(self):
        self.assertEqual(self.grid.sector(3, 49152), 10)
        self.assertEqual(self.grid.sector(3, 49153), 6)
        self.assertEqual(self.grid.nominal((11, 0, 0)), (0.5, 49153, 1))
        self.assertEqual(self.grid.nominal((10, 0, 0)), (0.5, 16383, 3))

    def test_zero_horizontal_distance_is_not_full_equality(self):
        self.assertEqual(self.grid.nominal((10.5, 2.9, 0)), (0, '', 0))
        d, yaw, sector = self.grid.nominal((10.5, 1, 0))
        self.assertEqual(d, 0)
        self.assertNotEqual(sector, 0)
        self.assertEqual(self.grid.sector(d, yaw), sector)

    def test_far_range_no_longer_depends_on_direction(self):
        for distance, sector in [(7.5, 26), (10, 27), (12.5, 28), (15, 29), (17.5, 30), (20, 30), (40, 30)]:
            for tick in (0, 6189, 49152, 65535):
                self.assertEqual(self.grid.sector(distance, tick), sector)

    def test_unordered_edges_and_invalid_inputs(self):
        for distances, angles in [((2, 2), (1,)), ((20,), (90,)), ((2,), (50, 10)), ((), (1,)), ((1,), (nan,))]:
            with self.subTest(distances=distances, angles=angles), self.assertRaises(ValueError):
                solutions.Grid(distances, angles)
        for d, tick in [(-1, 0), (inf, 1), (nan, 2), (0, -1), (1, 65536)]:
            with self.subTest(d=d, tick=tick), self.assertRaises(ValueError):
                self.grid.sector(d, tick)

    def test_manifest_order_path_and_count(self):
        xml = (
            '<root><distance_range><distance>5.000000</distance></distance_range>'
            '<angle_range><degree>45.000000</degree></angle_range>'
            + ''.join(f'<sector><index>{i}</index><path>shoot_{i}.xml</path></sector>' for i in range(8))
            + '</root>'
        )
        grid, paths = solutions.manifest(fromstring(xml))
        self.assertEqual(len(paths), grid.near_count + 6)
        self.assertEqual(paths[7], ('simulator/shoot_7.xml', 'simulator/shoot_7.bml'))
        for before, after in [('<index>1', '<index>0'), ('shoot_1.xml', 'shoot_0.xml'), ('degree', 'tick')]:
            with self.subTest(before=before), self.assertRaises(ValueError):
                solutions.manifest(fromstring(xml.replace(before, after)))
        short = fromstring(xml)
        short.remove(short[-1])
        with self.assertRaisesRegex(ValueError, 'allocated sectors'):
            solutions.manifest(short)

    def test_simulator_capture_is_opt_in_without_extra_references(self):
        game, plain = (Scan(lambda *_: None, gameplay=v) for v in (True, False))
        for sc in (game, plain):
            sc.markup(
                'simulator', 'shootsolutionset.bml', b'<root><path>shoot_0.xml</path></root>'.translate(INVERT)
            )
        self.assertEqual(game.game_config[solutions.SET].findtext('path'), 'shoot_0.xml')
        self.assertEqual(plain.game_config, {})
        self.assertEqual(game.refs, plain.refs)
        self.assertEqual(game.refs[solutions.SET, 'simulator.path', 'simulator/shoot_0.xml'], 1)


def vector(*values):
    return ' '.join(f'{n:.6f}' for n in values)


def solution(tag='success', air=False, duration=0, curves=(), finish=(1, 2, 3)):
    return fromstring(
        f'<{tag}><init><position>{vector(1, 2, 3)}</position><velocity>{vector(2, 0, -1)}</velocity></init>'
        f'<time>{duration:.6f}</time><airball>{str(air).lower()}</airball>'
        + ''.join(f'<curve>{vector(*values)}</curve>' for values in curves)
        + f'<fin><position>{vector(*finish)}</position><velocity>{vector(0, 0, 0)}</velocity></fin></{tag}>'
    )


class CurveChecks(TestCase):
    xyz = (1, 2, 1, 0, 0, 2, 0, -1, 3)

    def test_decimal_text_is_strict_and_arity_matters(self):
        self.assertEqual(solutions.numbers(' -0.010000\t 2.000000 ', 2), (Decimal('-0.01'), 2))
        for bad in ('0.0', '1', '1.000000 2.000000', '1e-6', 'NaN', None):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                solutions.numbers(bad, 1)

    def test_local_polynomials_and_independent_join_and_end_errors(self):
        node = solution(
            duration=3, curves=[(1, *self.xyz), (2, 0, -1, 4.01, 1, 1, 2, 0, 1, 2)], finish=(2, 8, 4)
        )
        parsed = solutions.parse(4, node, 2)
        first, second = parsed.segments
        self.assertEqual(first.end, (4, 2, 2))
        self.assertEqual(second.start_error, Decimal('0.01'))
        self.assertEqual(second.end, (Decimal('2.01'), 8, 4))
        self.assertEqual((parsed.total, second.dt, parsed.end_error), (3, 2, Decimal('0.01')))

    def test_zero_duration_is_not_synonymous_with_no_segments(self):
        empty = solutions.parse(0, solution(), 0)
        zero = solutions.parse(0, solution(curves=[(0, *self.xyz)]), 0)
        self.assertEqual((empty.total, empty.delta32, empty.segments), (0, 0, ()))
        self.assertEqual((zero.total, zero.delta32, zero.segments[0].end), (0, 0, (1, 2, 3)))

    def test_binary32_accumulation_and_decimal_tolerance_are_independent(self):
        node = solution(duration=0.7, curves=[(0.1, *self.xyz), (0.6, *self.xyz)])
        parsed = solutions.parse(0, node, 0)
        self.assertEqual(parsed.total, parsed.duration)
        self.assertEqual(parsed.delta32, 2**-24)
        node.find('time').text = '0.700001'
        self.assertLess(solutions.parse(0, node, 0).total, Decimal('0.700001'))
        node.find('time').text = '0.700002'
        with self.assertRaisesRegex(ValueError, 'time mismatch'):
            solutions.parse(0, node, 0)

    def test_malformed_segment_metadata_and_first_key_rejected(self):
        for path, text in [
            ('init/position', vector(0, 2, 3)),
            ('init/velocity', vector(2, 0, 1)),
            ('airball', '1'),
            ('fin/velocity', vector(2, 3)),
            ('curve', vector(*self.xyz)),
            ('curve', vector(-1, *self.xyz)),
            ('time', '-1.000000'),
        ]:
            node = solution(duration=1, curves=[(1, *self.xyz)])
            node.find(path).text = text
            with self.subTest(path=path, text=text), self.assertRaises(ValueError):
                solutions.parse(0, node, 0)
        wrong = solution()
        wrong.append(Element('curve'))
        with self.assertRaisesRegex(ValueError, 'nodes'):
            solutions.parse(0, wrong, 0)

    def test_list_index_survives_filtering_in_interleaved_children(self):
        root = Element('root')
        root.extend([solution('fail'), solution(), solution('fail', True), solution(), solution('fail')])
        items = list(solutions.lists(root))
        self.assertEqual([(x.child, x.index) for x in items], [(0, 0), (1, 0), (2, 1), (3, 1), (4, 2)])
        self.assertEqual(solutions.pool(items, 2, 1), [0, 1])
        self.assertEqual(solutions.pool(items, 0, 0), [0, 2])
        self.assertEqual(solutions.pool(items, -1, 1), [1])
        self.assertEqual(solutions.pool(items, 0, 2), [0, 1, 2])
        self.assertEqual(solutions.pool(items[:2], -1, 1), [0])
        self.assertEqual(solutions.pool(items[2:4], 0, 0), [1])
        root.clear()
        root.append(solution())
        with self.assertRaisesRegex(ValueError, 'empty solution list'):
            list(solutions.lists(root))

    def test_render_label_priority_strict_board_edges_and_air_fallback(self):
        end = Decimal('10.68')
        tag = solutions.render_tag
        self.assertEqual(tag(0, True, False, True, end), 'DunkGoalIn')
        self.assertEqual(tag(0, False, False, True, end), 'DunkNoGoal')
        self.assertEqual(tag(3, True, False, True, end), 'GoalIn')
        self.assertEqual(tag(3, True, False, False, end), 'CollBoard')
        self.assertEqual(tag(3, False, True, True, end), 'CollBoard')
        for edge in (Decimal('10.66'), Decimal('10.70')):
            self.assertEqual(tag(3, False, False, True, edge), 'CollRim')
            self.assertEqual(tag(3, False, True, True, edge), '')


class ShotInputChecks(TestCase):
    def test_x87_keeps_reversal_grouping_and_reloaded_values(self):
        pe = pack('<df', 6.25, 0.4)
        code = asm(
            'fld dword ptr [ebp + 0x10]',
            'fsubr qword ptr [0x400000]',
            'fstp dword ptr [ebp - 4]',
            'fld dword ptr [ebp + 8]',
            'fmul dword ptr [0x400008]',
            'fld dword ptr [ebp - 4]',
            'fxch st(1)',
            'fmulp st(1)',
        )
        expected = shot_inputs.normalized('(6.25f - (double)a3) * (a1 * 0.40000000596)')
        text = shot_inputs.normalized(shot_inputs.expression(pe, code))
        self.assertEqual(text, expected)
        code[1] = (1, 'fsub', code[1][2])
        self.assertNotEqual(shot_inputs.normalized(shot_inputs.expression(pe, code)), expected)

    def test_nested_call_uses_last_stack_store_first(self):
        code = asm(
            'fldz', 'fstp dword ptr [esp]', 'fld dword ptr [ebp + 8]', 'fstp dword ptr [esp]', 'call 0x123abc'
        )
        self.assertEqual(shot_inputs.expression(b'', code), 'sub_123ABC(a1, 0)')
        for bad in (code[:-1], asm('fldz', 'fldz'), asm('fld dword ptr [eax]'), asm('fldz', 'fsin')):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                shot_inputs.expression(b'', bad)

    def test_formula_checks_c_operand_order_without_evaluation(self):
        code = asm('fld dword ptr [ebp + 8]', 'fsub dword ptr [ebp + 0xc]')
        c = SimpleNamespace(pe=b'', asm=lambda fn: code, body=lambda fn: ['return (double)a1 - a2;'])
        self.assertEqual(shot_inputs.formula(c, 1), 'a1 - a2')
        c.body = lambda fn: ['return a2 - a1;']
        with self.assertRaisesRegex(ValueError, 'C / x87'):
            shot_inputs.formula(c, 1)

    def test_preserves_local_alternatives_and_parameter_order(self):
        code = asm(
            'call 0x5807f0',
            'mov dword ptr [ebp - 4], eax',
            'mov edx, dword ptr [ecx + 0x4e8]',
            'mov dword ptr [ebp - 4], edx',
            'mov eax, dword ptr [ebp - 4]',
            'push ecx',
            'fild dword ptr [eax + 0x54]',
            'fstp dword ptr [esp]',
            'mov edx, dword ptr [ebp - 4]',
            'push ecx',
            'fild dword ptr [edx + 0x58]',
            'fstp dword ptr [esp]',
        )
        args = list(shot_inputs.inputs(code, len(code), 2))
        self.assertEqual(args, [('G/P+88', 10, 8, (1, 3)), ('G/P+84', 6, 4, (1, 3))])
        code[0] = 0, 'call', '0x580000'
        with self.assertRaisesRegex(ValueError, 'unresolved pointer'):
            list(shot_inputs.inputs(code, len(code), 1))

    def test_direct_field_requires_saved_receiver_and_correct_load_type(self):
        code = asm(
            'mov dword ptr [ebp - 8], ecx',
            'mov eax, dword ptr [ebp - 8]',
            'mov edx, dword ptr [eax + 0x4e8]',
            'push ecx',
            'fild dword ptr [edx + 0x4c]',
            'fstp dword ptr [esp]',
        )
        self.assertEqual(list(shot_inputs.inputs(code, len(code), 1)), [('P+76', 4, 2, ())])
        for at, op, arg in [(0, 'mov', 'dword ptr [ebp - 8], eax'), (4, 'fld', code[4][2]), (3, 'push', 'eax')]:
            changed = code.copy()
            changed[at] = at, op, arg
            with self.subTest(at=at), self.assertRaises(ValueError):
                list(shot_inputs.inputs(changed, len(changed), 1))

    def test_distance_is_not_a_constant_and_needs_a_unique_store(self):
        code = asm(
            'call 0x53a560',
            'fstp dword ptr [ebp - 8]',
            'push ecx',
            'fld dword ptr [ebp - 8]',
            'fstp dword ptr [esp]',
            'call 0x53b480',
            'push ecx',
            'fstp dword ptr [esp]',
        )
        self.assertEqual(list(shot_inputs.inputs(code, len(code), 2)), [('D', 5, 0, ()), ('D2', 3, 0, (1,))])
        code = code[:2] + code
        with self.assertRaisesRegex(ValueError, 'ambiguous scalar'):
            list(shot_inputs.inputs(code, len(code), 2))


def clip(*events, index=0):
    keys = tuple(timelines.Event(pack('<f', n), s, single(n)) for n, s in events)
    return timelines.Clip('sap/test.sap', index, 0, 'Shot', b'', 30, 30, b'', keys)


class CourtEventChecks(TestCase):
    def test_constant_names_and_lines_stay_in_separate_domains(self):
        text = b'-- STATE_NONE=1\nSTATE_SHOOT = 11 -- x\nBALLSTATE_SHOOT = 3\nSTATE_Shoot = 1\n'
        self.assertEqual(court_events.states(text, b'STATE'), {11: (2, 'SHOOT')})
        self.assertEqual(court_events.states(text, b'BALLSTATE'), {3: (3, 'SHOOT')})
        with self.assertRaisesRegex(ValueError, 'duplicate'):
            court_events.states(text + b'STATE_OTHER = 11', b'STATE')

    def test_candidate_order_and_gaps_do_not_select_first_clip(self):
        old, live = (SimpleNamespace(name='Shot', condition=c) for c in ('overwritten', 'direct'))
        a, b = clip(), clip(index=1)
        idx = SimpleNamespace(get=lambda bank, name: [a, b] if bank == 'M' else [])
        rows = list(court_events.candidates(idx, {(19, 14): [old, live], (1, 1): [live]}, {19}))
        self.assertEqual([r[2:] for r in rows], [(2, live, 'M', a), (2, live, 'M', b), (2, live, 'F', None)])

    def test_notice_order_is_not_sorted_or_deduplicated_like_time_lookup(self):
        shot = clip((0.5, 'ShootOut'), (0.4, 'Other'), (0.25, 'BlockIn'), (0, 'ShootOut'))
        order, *values = court_events.event_cells(shot)
        self.assertEqual(order, 'ShootOut,BlockIn,ShootOut')
        self.assertEqual(values[0], '0.5,0')
        self.assertEqual(shot.event_time('ShootOut'), 0.5)
        self.assertEqual(court_events.event_cells(None), ('',) * (len(court_events.NOTICES) + 1))

    def test_pair_mapping_shares_case_labels_and_zero_is_not_default(self):
        cases = ['case 2:', 'case 3:', '*a2 = 1;', 'result = 0;', 'default:', '*a2 = 0;', 'result = -1;']
        self.assertEqual(releases.c_mapping(cases), {2: (1, 0), 3: (1, 0)})
        for bad in [cases[:-3], ['case 3:'] + cases, cases[:2] + cases[3:]]:
            with self.assertRaises(ValueError):
                releases.c_mapping(bad)

    def test_class_switch_is_independent_and_rejects_unfinished_cases(self):
        lines = ['case 1:', 'case 2:', 'result = 4;', 'default:', 'result = 0;']
        self.assertEqual(releases.c_classes(lines), {1: 4, 2: 4})
        for bad in [lines[:-1], lines + ['case 9:'], lines[:2] + lines, lines[2:]]:
            with self.assertRaises(ValueError):
                releases.c_classes(bad)

    def test_skipped_lookup_missing_key_and_missing_clip_are_distinct(self):
        pairs = {71: (1, 0), 72: (1, 1)}
        exceptions = frozenset(range(71, 75))
        for n in (71, 72):
            self.assertEqual(releases.fields(11, n, clip(), pairs, exceptions)[2:], (1, '', '0'))
        for n in (73, 74):
            self.assertEqual(
                releases.fields(11, n, clip(), pairs, exceptions), (0, -1, 1, '49C1E3', '0.100000001')
            )
        self.assertEqual(releases.fields(11, 1, None, pairs, exceptions), (0, -1, 0, '49C1E3', None))
        self.assertEqual(
            releases.fields(12, 71, clip((0.5, 'ShootOut')), pairs, exceptions),
            (None, None, 0, '49C310', '0.600000024'),
        )
        self.assertTrue(all(v is None for v in releases.fields(18, 1, clip(), pairs, exceptions)))

    def test_hook_lookup_sums_before_subtracting_and_uses_two_different_windows(self):
        out, inside, lo, hi, delta, first, last = court_events.hook_window(1, 14 / 30, 11 / 30)
        self.assertEqual(
            (out, inside), (single(single(14 / 30) + single(0.1)), single(single(11 / 30) + single(0.1)))
        )
        self.assertEqual((lo, hi), (single(0.2), single(0.4)))
        self.assertEqual(delta, inside - out)
        self.assertEqual((first, last), (single(lo + delta), single(hi + delta)))
        for code in (21, 22):
            self.assertEqual(court_events.hook_window(code, 29 / 30, 11 / 30)[2:4], (single(0.7), single(0.9)))
        with self.assertRaisesRegex(ValueError, 'hook branch'):
            court_events.hook_window(2, 0, 0)


def sap(fraction=0.125, name=b'ORIGIN', tracks=2):
    def label(s):
        return (s + b'\0').ljust(65, b'-')

    data = b'SAMF\2\0\0\0' + bytes(65 + 8 + 65) + pack('<I', 2)
    data += label(b'Root') + bytes(109) + label(name) + bytes(109) + pack('<I', 1)
    data += label(b'Shot') + bytes(4) + pack('<fi', 30, 4) + label(b'None') + bytes(5) + 4 * label(b'None')
    data += pack('<I', 3) + pack('<f', 0) + label(b'Other')
    event_offset = len(data)
    data += pack('<f', fraction) + label(b'ShootOut') + pack('<f', 0) + label(b'ShootOut')
    data += pack('<II', tracks, 1) + bytes(32) + pack('<I', 4)
    second_key = len(data) + 32
    data += b''.join(pack('<4f16x', k / 4, k, 0, -k) for k in range(4))
    data += pack('<I', 0) * (tracks - 2)
    return data, event_offset, second_key


class OriginChecks(TestCase):
    def test_first_shootout_tie_and_second_track_relative_to_sap(self):
        data, event, key = sap()
        sc = Scan(lambda *_: None, gameplay=True)
        sc.entry('sap', 'x.sap', data)
        sample = sc.origins['sap/x.sap', 0]
        self.assertEqual((sample.event_offset, sample.origin.offset), (event, key))
        self.assertEqual((sample.origin.track, sample.tracks, sample.origin.keys), (1, 2, 4))
        self.assertEqual(
            (sample.position, sample.key, sample.origin.first, sample.origin.xyz), (0.5, 1, 0.25, (1, 0, -1))
        )
        self.assertEqual(unpack_from('<3f', data, sample.origin.offset + 4), sample.origin.xyz)
        self.assertNotEqual(sample.fraction, sample.origin.first)
        self.assertIsInstance(sample.origin.xyz, tuple)
        self.assertIsNone(sample.ball)

    def test_ball_uses_its_own_track_even_when_it_precedes_origin(self):
        raw, _, key = sap(fraction=0)
        # Only one BALL key; ORIGIN still has four. The two offsets use independent track lengths.
        raw = raw.replace(b'Root\0', b'BALL\0')
        raw = raw[: key - 64] + pack('<3f', 3, -2, 1) + raw[key - 52 :]
        sc = Scan(lambda *_: None, gameplay=True)
        sc.entry('sap', 'x.sap', raw)
        sample = sc.origins['sap/x.sap', 0]
        self.assertEqual(sample.ball, origins.TrackKey(0, 1, key - 68, 0, (3, -2, 1)))
        self.assertEqual(sample.origin, origins.TrackKey(1, 4, key - 32, 0, (0, 0, 0)))

    def test_ambiguous_short_or_nonfinite_ball_is_not_inferred_from_origin(self):
        with self.assertRaisesRegex(ValueError, 'ambiguous'):
            dict(origins.capture('x', [(b'ORIGIN', b''), (b'BALL', b''), (b'BALL', b'')], [], []))
        for fraction in (0.25, 0):
            raw, _, key = sap(fraction=fraction)
            raw = raw.replace(b'Root\0', b'BALL\0')
            raw = raw[: key - 64] + pack('<f', nan) + raw[key - 60 :]
            with self.subTest(fraction=fraction), self.assertRaisesRegex(ValueError, 'BALL'):
                Scan(lambda *_: None, gameplay=True).entry('sap', 'x.sap', raw)

    def test_position_does_not_quantize_event_time(self):
        for frames, fraction, key in [(71, 9 / 22, 29), (47, 24 / 49, 23)]:
            pos, actual = origins.nearest(frames, single(fraction))
            self.assertEqual(actual, key)
            self.assertGreater(pos, key)
            self.assertNotEqual(single(fraction), single(key / frames))
            self.assertNotEqual(releases.query_time(pos / 30), releases.query_time(key / 30))
        self.assertEqual(origins.nearest(4, 0.125 - 2**-28), (0.5, 1))
        self.assertEqual(origins.nearest(4, 0.125 - 2**-27)[1], 0)

    def test_tracks_are_not_assigned_when_absent_ambiguous_or_disabled(self):
        for name, n in [(b'Hand', 2), (b'ORIGIN', 3)]:
            sc = Scan(lambda *_: None, gameplay=True)
            sc.entry('sap_f2', 'test.sap', sap(name=name, tracks=n)[0])
            self.assertEqual(sc.origins, {})
        with self.assertRaisesRegex(ValueError, 'ambiguous'):
            dict(origins.capture('x', [(b'ORIGIN', b'')] * 2, [], []))
        plain = Scan(lambda *_: None)
        plain.entry('sap', 'test.sap', sap()[0])
        self.assertEqual(plain.origins, {})
        self.assertIsNone(plain.timelines)

    def test_only_explicit_finite_in_range_keys_are_sampled(self):
        for value in (nan, -1, inf, 1, 2):
            sc = Scan(lambda *_: None, gameplay=True)
            with self.subTest(value=value), self.assertRaises(ValueError):
                sc.entry('sap', 'x.sap', sap(value)[0])
        sc = Scan(lambda *_: None, gameplay=True)
        sc.entry('sap', 'x.sap', sap()[0].replace(b'ShootOut', b'ShootEnd'))
        self.assertFalse(sc.origins)

    def test_only_unpaired_shot_codes_with_events_and_unique_clip_identity(self):
        shot, other = (clip((0.25, 'ShootOut'), index=i) for i in (1, 2))
        rows = {
            (11, 71, 'M'): [shot],
            (11, 72, 'M'): [shot],
            (12, 1, 'F'): [other, clip()],
            (12, 2, 'F'): [other],
            (18, 1, 'F'): [other],
        }
        self.assertEqual(
            origins.selected(rows, {71: (2, 0)}), {shot: [('M', 11, 72)], other: [('F', 12, 1), ('F', 12, 2)]}
        )


class QueueChecks(TestCase):
    def test_writer_conversion_keeps_argument_and_reader_keeps_forced_middle_zero(self):
        send = [
            (10, 'sub_C6F640((int)v3, a2);'),
            (11, 'v4 = sub_9A7F70(a9);'),
            (12, 'sub_C6F580((int)v3, v4);'),
        ]
        self.assertEqual(list(court_queue.writes(send)), [('b', 'a2', 10), ('w', 'a9', 12)])
        with self.assertRaisesRegex(ValueError, 'argument'):
            list(court_queue.writes(send[2:]))
        lines = [
            (1, 'sub_C6F140(a1, &v4);'),
            (2, 'sub_C6F0E0(a1, a6);'),
            (3, 'a5[1] = 0.0;'),
            (4, 'a5[2] = sub_A424B0(v4);'),
        ]
        self.assertEqual(
            list(court_queue.outputs(lines)),
            [('w', 'a5', 2, 1, 4), ('b', 'a6', 0, 2, 2), ('zero', 'a5', 1, None, 3)],
        )
        for bad in (lines[:-1], lines[:2] + lines[3:], lines + lines[-1:]):
            with self.assertRaises(ValueError):
                list(court_queue.outputs(bad))

    def test_output_addresses_reverse_push_order_and_respect_record_bounds(self):
        code = asm(
            'mov eax, dword ptr [ebp - 4]',
            'add eax, 0x480',
            'push eax',
            'mov ecx, dword ptr [ebp - 4]',
            'add ecx, 0x470',
            'push ecx',
            'mov edx, dword ptr [ebp + 0xc]',
            'push edx',
            'mov ecx, dword ptr [ebp - 4]',
        )
        self.assertEqual(dict(court_queue.field_offsets(code, len(code), 3)), {'a2': 112, 'a3': 128})
        for arg in ('eax, 0x3fc', 'eax, 0x4a8', 'eax, 0x481', 'edx, 0x480'):
            code[1] = 1, 'add', arg
            with self.subTest(arg=arg), self.assertRaises(ValueError):
                list(court_queue.field_offsets(code, len(code), 3))

    def test_vector_is_three_contiguous_reads_and_matching_stack_stores(self):
        code = asm(
            'sub esp, 0xc',
            'mov eax, esp',
            'mov ecx, dword ptr [edx]',
            'mov dword ptr [eax], ecx',
            'mov ecx, dword ptr [edx + 4]',
            'mov dword ptr [eax + 4], ecx',
            'mov ecx, dword ptr [edx + 8]',
            'mov dword ptr [eax + 8], ecx',
        )
        self.assertEqual(court_queue.vector_loads(code, 'edx', 12), [(12, 4, 2), (16, 4, 4), (20, 4, 6)])
        code[5] = 5, 'mov', 'dword ptr [eax + 8], ecx'
        with self.assertRaisesRegex(ValueError, 'vector'):
            court_queue.vector_loads(code, 'edx', 12)

    def test_consumer_matches_iterator_slots_and_byte_extension(self):
        code = asm(
            'lea ecx, [ebp - 4]',
            'call 0x54b890',
            'mov dword ptr [ebp - 8], eax',
            'lea ecx, [ebp - 4]',
            'call 0x54b890',
            'mov dword ptr [ebp - 0xc], eax',
            'mov eax, dword ptr [ebp - 8]',
            'push ecx',
            'fld dword ptr [eax + 0x70]',
            'fstp dword ptr [esp]',
            'mov edx, dword ptr [ebp - 0xc]',
            'movzx ecx, byte ptr [edx + 0x54]',
            'push ecx',
            'mov edx, dword ptr [ebp - 0x10]',
            'mov ecx, dword ptr [edx + 0x28]',
            'call 0x234',
        )
        self.assertEqual(court_queue.payload(code, 0, 0x234), (15, [(84, 1, 11), (112, 4, 8)]))
        for i, op, arg in [
            (5, 'mov', code[2][2]),
            (8, 'fld', 'dword ptr [eax + 0x80]'),
            (11, 'mov', code[11][2]),
        ]:
            bad = code.copy()
            bad[i] = i, op, arg
            with self.subTest(i=i), self.assertRaises(ValueError):
                court_queue.payload(bad, 0, 0x234)

    def test_ball_queue_does_not_accept_arbitrary_state_writes(self):
        for offset, source in [('0x5d0', 'C+1488'), ('0x88', 'L+136')]:
            code = asm(
                'push 2',
                'mov eax, dword ptr [ebp - 8]',
                f'mov ecx, dword ptr [eax + {offset}]',
                'call 0x480650',
            )
            self.assertEqual(ball.queue_call(code, 3), (2, source, 2, 0))
            self.assertIsNone(ball.source(code[2], 'eax'))
        for i, op, arg in [
            (0, 'push', '0'),
            (0, 'push', '12'),
            (1, 'mov', 'edx, dword ptr [ebp - 8]'),
            (2, 'mov', 'ecx, dword ptr [eax + 0x4f8]'),
        ]:
            bad = code.copy()
            bad[i] = i, op, arg
            with self.subTest(arg=arg), self.assertRaises(ValueError):
                ball.queue_call(bad, 3)

    def test_c_candidates_keep_direct_and_deferred_changes_apart(self):
        c = SimpleNamespace(
            line={1: 0},
            stops={1: 6},
            lines=[
                '',
                '',
                '*(this + 1272) = 2;',
                'sub_480650(v7, 2);',
                'this[318] = 2;',
                '*(this + 1272) = 3;',
            ],
        )
        item = ball.Change(1, 1, 2, 'B')
        self.assertEqual(ball.clines(c, item), [2, 4])
        self.assertEqual(ball.clines(c, item._replace(push=9)), [3])


class ScoreChecks(TestCase):
    def test_field_sites_need_same_c_and_pe_reader_and_destination_register(self):
        code = asm('lea eax, [ebp - 0x10]', 'push eax', 'mov ecx, dword ptr [ebp + 8]', 'call 0xc6f0e0')
        c = SimpleNamespace(
            asm=lambda fn: code, line={1: 0}, stops={1: 3}, lines=['', '', 'sub_C6F0E0(a1, &v3);']
        )
        self.assertEqual(list(scoring.sites(c, 1, peer.READ, 'b')), [(3, 2, 'v3', '[ebp - 0x10]')])
        for bad in ('i', 'bb', ''):
            with self.assertRaises(ValueError):
                list(scoring.sites(c, 1, peer.READ, bad))
        code[1] = 1, 'push', 'edx'
        with self.assertRaisesRegex(ValueError, 'receiver local'):
            list(scoring.sites(c, 1, peer.READ, 'b'))

    def test_ui_copy_widths_cursor_increments_and_command_index(self):
        local = 'dword ptr [ebp - 0x2034]'
        lines = ['lea ecx, [ebp - 0x2018]', f'mov {local}, ecx']
        for width, offset in [(4, '0xc'), (1, '0x11')]:
            lines += [
                f'push {width}',
                f'lea edx, [ebp - {offset}]',
                'push edx',
                f'mov eax, {local}',
                'push eax',
                'call 0xfe0cc4',
                'add esp, 0xc',
                f'mov ecx, {local}',
                f'add ecx, {width}',
                f'mov {local}, ecx',
            ]
        lines += [
            f'mov edx, {local}',
            'lea eax, [ebp - 0x2018]',
            'sub edx, eax',
            'push edx',
            'lea ecx, [ebp - 0x2018]',
            'push ecx',
            'push 1',
            'mov eax, edx',
            'mov edx, eax',
            'mov eax, dword ptr [edx]',
            'mov edx, dword ptr [eax + 0xa0]',
            'call edx',
        ]
        end = len(lines) - 1
        self.assertEqual(
            list(scoring.local_copies(asm(*lines), 0, end)), [('[ebp - 0xc]', 4, 7), ('[ebp - 0x11]', 1, 17)]
        )
        for i, bad in [
            (2, 'push 2'),
            (10, 'add ecx, 1'),
            (28, 'push 2'),
            (32, 'mov edx, dword ptr [eax + 0xa4]'),
        ]:
            changed = lines.copy()
            changed[i] = bad
            with self.subTest(i=i), self.assertRaises(ValueError):
                list(scoring.local_copies(asm(*changed), 0, end))

    def test_digit_widget_requires_ten_distinct_pairs_from_one_atlas(self):
        def widget():
            return fromstring(
                '<spritevartexture><type>normal</type><source>'
                + ''.join(f'<texture>digits.png</texture><rect>{n} 1 2 3</rect>' for n in range(10))
                + '</source><target><rect>5 6 7 8</rect></target></spritevartexture>'
            )

        atlas, rects, target = scoring.digit_sources(widget())
        self.assertEqual((atlas, rects[0], rects[9], target), ('digits.png', '0 1 2 3', '9 1 2 3', '5 6 7 8'))
        for i, text in [(19, rects[0]), (2, 'other.png'), (17, None)]:
            node = widget()
            node.find('source')[i].text = text
            with self.assertRaises(ValueError):
                scoring.digit_sources(node)
        missing = widget()
        missing.find('source').remove(missing.find('source/texture'))
        with self.assertRaisesRegex(ValueError, 'atlas pairs'):
            scoring.digit_sources(missing)
