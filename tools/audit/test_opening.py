"""Synthetic examples for Opening, tip-off and restarts. No executable, resource files or Capstone."""

from math import pi
from types import SimpleNamespace
from unittest import TestCase
from xml.etree.ElementTree import fromstring

import opening_after as after
import opening_angle as angle
import opening_cast as cast
import opening_control as control
import opening_formation as formation
import opening_full as full
import opening_half as half
import opening_host as host
import opening_hud as hud
import opening_pairs as pairs
import opening_player as player
import opening_popup as popup
import opening_probe as probe
import opening_reach as reach
import opening_render as render
import opening_reset as reset
import opening_rest as rest
import opening_return as returning
import opening_roster as roster
import opening_scenes as scenes
import opening_selection as select
import opening_spots as spots
import opening_start as start
import opening_tip as tip
import opening_toss as toss
import opening_touch as touch
import opening_vectors as vectors
import opening_wait as wait
import room_probe
from client import single
from formats import camera
from opening_host import State
from opening_scenes import Cut, Scene
from opening_selection import EMPTY


def scene_set():
    # Two candidates have only an XML comparison. No claim that a loader would fall back to them.
    return {
        (0, 6): Scene(1, 'A.bml', 'camera/a.xml', 3, (Cut(0, 'a', 'A', ()),)),
        (0, 7): Scene(2, 'B.bml', 'camera/b.xml', 2, (Cut(0, 'b', 'B', ()),)),
        (1, 6): Scene(3, 'C.bml', 'camera/c.bml', 2, (Cut(0, 'c', 'C', ()),)),
    }


def code(*ops):
    return [(i, *s.split(' ', 1)) for i, s in enumerate(ops)]


class Cameras(TestCase):
    def test_block_index_zero_is_not_a_path_number(self):
        block = b'data {\nindex 0\nname %s\nsample 1 2 3 4 5 6 7\n}\n'
        data = (
            b';Camera export data\nframe_count 1\ncamera_count 2\n' + block % b'"A B"' + block % b'C' + b'eof\n'
        )
        names = []
        self.assertEqual(camera(data, names=names), (1, 2))
        self.assertEqual(names, ['"A B"', 'C'])
        self.assertEqual([scenes.match(names, p) for p in ('A B', 'C')], [0, 1])

    def test_ambiguous_or_missing_paths_are_not_resolved(self):
        for names in (['a'], ['A', '"A"']):
            with self.assertRaises(ValueError):
                scenes.match(names, 'A')

    def test_declared_file_has_priority_over_same_stem_xml(self):
        names = {'camera/x.xml', 'camera/x.bml'}
        self.assertEqual(scenes.candidate(names, 'X.bml'), 'camera/x.bml')
        names.remove('camera/x.bml')
        self.assertEqual(scenes.candidate(names, 'X.bml'), 'camera/x.xml')
        with self.assertRaisesRegex(ValueError, 'no scene'):
            scenes.candidate(names, 'other.bml')
        with self.assertRaisesRegex(ValueError, 'extension'):
            scenes.candidate(names, 'X.xml')

    def test_ordinals_are_per_group_and_can_reuse_the_same_candidate(self):
        keys = ['openingAway', *scenes.GROUPS.values()]
        root = fromstring('<root>' + ''.join(f'<{k}>A.bml</{k}>' for k in keys) + '</root>')
        doc = fromstring(
            '<root><time>5</time><cut><time>1</time><camera><file>Y</file><path>Z</path></camera></cut></root>'
        )
        sc = SimpleNamespace(entries={'camera/a.xml'}, game_config={scenes.LIST: root, 'camera/a.xml': doc})
        found = scenes.collect(sc)
        self.assertEqual([found[k].dom for k in ((0, 0), (1, 0), (1, 1))], [1, 0, 2])
        self.assertFalse(found[0, 0].exact)
        self.assertEqual(found[1, 1].cuts, (Cut(1, 'Y', 'Z', ()),))

    def test_actor_slot_rotation_and_bool_are_read_independently(self):
        xml = (
            '<character><index>7</index><animation>X</animation><location>1.0  2 3</location>'
            '<rotation>0 32768 0</rotation><ball>false</ball></character>'
        )
        self.assertEqual(scenes.actor(fromstring(xml)), (7, 'X', '1.0,2,3', '0,32768,0', False))
        for a, b in (('>7<', '>10<'), ('false', '0'), ('32768 ', '')):
            with self.assertRaises(ValueError):
                scenes.actor(fromstring(xml.replace(a, b)))

    def test_opening_roles_use_iteration_order_not_the_key(self):
        slots = cast.bindings(((2, 0), (6, 1), (3, 0), (8, 1), (1, 0), (7, 1)))
        self.assertEqual(slots, (2, 3, 1, None, None, 6, 8, 7, None, None))

    def test_animation_label_comparison_does_not_rewind_on_mismatch(self):
        self.assertFalse(cast.has('HHOME', 'HOME'))
        self.assertTrue(cast.has('X_HOME_1', 'HOME'))

    def test_replacement_type_and_sound_lookup_type_are_different(self):
        self.assertEqual(cast.types('SCENE_OPENING_HOME_2_RE', True), (10, 9))
        self.assertEqual(cast.types('SCENE_OPENING_HOME_2', False), (None, 9))
        self.assertEqual(cast.types('SCENE_OPENING_HOME3_1', False), (None, 9))
        self.assertEqual(cast.types('SCENE_OPENING_AWAY_8', False), (14, 12))
        self.assertEqual(cast.types('SCENE_OPENING_AWAY_8', True), (19, 12))

    def test_ball_requires_person_mark_and_unchanged_key(self):
        self.assertTrue(cast.ball_arm(2, True, True))
        for args in ((None, 1, 1), (2, 0, 1), (2, 1, 0)):
            self.assertFalse(cast.ball_arm(*args))


class Sequence(TestCase):
    def test_room_only_replaces_both_keys_at_layout_one(self):
        for scope, k in (('Room', 0), ('Room', 2), ('VSLobby', 1)):
            self.assertEqual(select.opening(scope, k, 1, 2)[1], ((0, 1), (1, 2)))
        for b in (2, -1):
            self.assertEqual(select.opening('Room', 1, 1, b)[1], ((0, 6), (0, 7)))
        self.assertEqual(select.opening('Room', 1, 3, 1)[1], ((0, 8), EMPTY))

    def test_two_room_branches_produce_same_keys(self):
        a, b = (select.opening('Room', 1, x, 0) for x in (2, 0))
        self.assertNotEqual(a[0], b[0])
        self.assertEqual(a[1], b[1])
        self.assertEqual(b[1], ((0, 9), (0, 10)))

    def test_ai_counts_exactly_three_on_both_sides(self):
        self.assertEqual(select.ai(3, 3, 2), ((0, 3), (1, -1)))
        self.assertEqual(select.ai(3, 4, 2), ((0, 1), (1, 1)))
        self.assertEqual(select.ai(5, 6, 2), ((0, 0), (1, 0)))
        with self.assertRaises(ValueError):
            select.ai(3, 3, 3)

    def test_minus_one_is_an_index_not_the_type(self):
        self.assertEqual(select.normalize((0, -1), (1, 2)), ((1, 2), EMPTY))
        self.assertEqual(select.normalize((0, -1), (1, -1)), (EMPTY, EMPTY))
        self.assertEqual(select.normalize((0, -1), (3, 5)), ((3, 5), (4, 0)))
        self.assertEqual(select.normalize((2, 8), (3, -1)), ((2, 8), (4, 0)))

    def test_no_pending_scene_means_no_successor_search(self):
        self.assertEqual(select.chain(1, ((0, 7), EMPTY)), ((0, 7),))
        self.assertEqual(select.chain(1, (EMPTY, EMPTY)), ())
        self.assertEqual(select.chain(0, ((0, 6), (0, 7))), ((0, 6), (0, 7)))

    def test_estimate_and_continuation_are_not_the_same_list(self):
        self.assertEqual(
            select.compare(scene_set(), 1, ((0, 6), (0, 7))),
            ('0:6,0:7', '0:6,0:7', 5, '0:6,0:7,1:6', 7, '0:6,0:7'),
        )
        self.assertIsNone(select.seconds(scene_set(), [(0, 0)]))

    def test_ending_exchanges_inputs_before_using_team_and_result(self):
        self.assertEqual(select.ending(0, 1, 1, 2, 3), (1, 0xA2DDE5, ((2, 3), (3, 2))))
        self.assertEqual(select.ending(1, 1, 0, 0, 2), (0, 0xA2E005, ((3, 8), (2, 10))))

    def test_ending_continuation_sets_a_latch_before_following_the_other_team(self):
        pair = ((2, 8), (2, 12))
        self.assertEqual(select.estimate(1, pair), (*pair, (4, 1)))
        self.assertEqual(select.chain(1, pair), (*pair, (3, 9), (4, 1)))
        self.assertEqual(select.again(1, (3, 9), 0), ((2, 12), 1))
        self.assertEqual(select.again(1, (3, 9), 1), ((4, 1), 1))

    def test_jump_enabled_but_short_is_not_the_personal_placement(self):
        self.assertEqual(player.arrange(2, 5, 0, 1), 'A0DD10')
        self.assertEqual(player.arrange(2, 5, 0, 0), 'A0DB50')
        self.assertEqual(player.arrange(2, 5, 1, 1), 'A0E5C0')

    def test_special_branch_precedes_replay_after_placement(self):
        self.assertEqual(player.entrance(0, 0, 1, 6, 0, 1, 1, 1, 1, 2), ('A0E5C0', '6744', 1, None))
        self.assertEqual(player.entrance(0, 0, 1, 6, 0, 1, 0, 1, 1, 2), ('A0E5C0', 'Q', 2, None))
        self.assertEqual(player.entrance(0, 0, 1, 6, 0, 1, 0, 1, 1, 1)[-1], 'A0C619')
        self.assertEqual(player.entrance(0, 16, 1, 6, 0, 1, 1, 1, 1, 2), (None, '4740', 1, None))

    def test_cut_is_strictly_after_start_before_adding_delta(self):
        for t, i in ((0, None), (0.25, 0), (1, 0), (1.25, 1)):
            self.assertEqual(player.tick(2, [0, 1], t, 0.25, False, 0), ('advance', i, t + 0.25))

    def test_only_a_matching_camera_can_hold_the_finished_scene(self):
        self.assertEqual(player.tick(2, [0], 2, 1, True, 1), ('camera', None, 2))
        for same, t in ((False, 1), (True, 2)):
            self.assertEqual(player.tick(2, [0], 2.25, 1, same, t), ('stop', None, 0))

    def test_saved_type_controls_finish_not_the_next_scene(self):
        self.assertEqual(player.finish(1, 1, 1, 1), (5, 1, 1, 0, '2,7'))
        self.assertEqual(player.finish(0, 5, 1, 1), (4, 1, 0, 1, '7'))
        self.assertEqual(player.finish(0, -1, 1, 1), (4, 0, 0, 0, '7'))


class Overlay(TestCase):
    limits = tuple(map(single, (0.3, 0.6, 0.9, 20)))

    def test_command_seven_has_zero_one_or_five_bytes_read(self):
        args = (0, 0, 1, 0, 0, 0, 0)
        self.assertEqual(hud.command(1, 1, *args), (0, None, None, None, 0, 0))
        self.assertEqual(hud.command(0, 1, *args), (1, 1, 1, None, 0, 0))
        self.assertEqual(hud.command(0, 0, *args), (5, 0, 0, 1, 1, 1))
        self.assertEqual(hud.command(0, 0, 5, *args[1:]), (5, 0, 0, 0, 0, 0))

    def test_6744_is_compared_with_one_here_not_nonzero(self):
        self.assertFalse(hud.eligible(0, 1, 1, 0, 2))
        self.assertTrue(hud.eligible(0, 1, 2, 0, 2))
        self.assertFalse(hud.eligible(0, 1, 2, 1, 2))
        self.assertEqual([k for k in range(129) if hud.eligible(k, 0, 0, 0, 0)], [0, 64, 128])

    def test_audio_gate_is_layout_specific(self):
        self.assertEqual(hud.command(0, 0, 0, 64, 2, 0, 0, 0, 0)[-2:], (1, 0))

    def test_subimages_and_time_stages_are_different_keys(self):
        self.assertEqual(hud.overlay(1, single(0.3), self.limits)[-2:], ('1', ''))
        self.assertEqual(hud.overlay(1, single(0.6), self.limits)[-2:], ('1', '1'))
        self.assertEqual([hud.overlay(2, t, self.limits)[-1] for t in self.limits[:3]], ['3', '4', ''])
        self.assertEqual(hud.overlay(3, single(0.9), self.limits)[-1], '2')

    def test_at_twenty_seconds_hiding_is_not_the_last_request(self):
        self.assertEqual(hud.overlay(2, 20, self.limits), (3, 0, '0,1', 2, '3,4', ''))
        self.assertEqual(hud.overlay(0, 20, self.limits), (None, 1, '', None, '', ''))


class People(TestCase):
    def setUp(self):
        self.people = {key: int(key >= 6) for key in pairs.SIX}

    def test_name_first_and_reference_copies_are_separate(self):
        self.assertEqual(roster.identity(0, 0, 1, 2, 3, 2)[-4:], ('3', '3', 3, 3))
        self.assertEqual(roster.identity(1, 0, 1, 0, 3, 2)[-4:], ('-1', '-1,-1', -1, -1))
        self.assertEqual(roster.identity(0, 1, 0, 2, 3, 2)[-4:], ('-1,2', '-1,2,2', 2, 2))

    def test_snapshot_replaces_even_the_saved_pair(self):
        self.assertEqual(pairs.source(1, 2, 1, (2, 8), (3, 6), (1, 7)), ('saved', (3, 6), 'L', (1, 7)))

    def test_pair_limits_are_two_different_unsigned_intervals(self):
        self.assertEqual(pairs.valid(5, 10), (5, 10))
        for a, b in ((0, 11), (6, 5), (-1, -3)):
            self.assertEqual(pairs.valid(a, b), (1, 6))

    def test_reentry_only_fills_roles_still_zero(self):
        first = pairs.assign(self.people, (2, 8))
        self.assertEqual(tuple(first.values()), (2, 1, 3, 8, 7, 6))
        next_roles = pairs.assign(self.people, (3, 7), prior=first)
        self.assertEqual(tuple(next_roles.values()), (2, 1, 1, 8, 6, 6))
        self.assertEqual(tuple(pairs.assign(self.people, (3, 7), True, first).values()), (3, 2, 1, 7, 6, 8))

    def test_lookup_fallback_is_not_an_interval_test(self):
        self.assertEqual(tuple(pairs.assign(self.people, (4, 10), True).values()), pairs.SIX)
        with self.assertRaisesRegex(ValueError, 'requires both'):
            pairs.assign(self.people, (4, 10))

    def test_short_tables_close_the_gap_between_keys_three_and_six(self):
        self.assertEqual([formation.offset(0, 0, r) for r in pairs.SIX], [368, 380, 392, 404, 416, 428])
        self.assertEqual(formation.offset(1, 0, 6), 596)
        self.assertIsNone(formation.offset(0, 2, 4))
        self.assertIsNone(formation.offset(1, 0, 9))

    def test_long_tables_use_different_layout_predicates(self):
        self.assertEqual(formation.offset(0, 1, 10), 548)
        self.assertEqual(formation.offset(1, 2, 10), 740)
        self.assertIsNone(formation.offset(1, 2, 11))

    def test_personal_placement_checks_team_before_first_argument(self):
        self.assertEqual(formation.personal(0, 1), (840, single(3 * pi / 2), 1))
        self.assertEqual(formation.personal(1, 1), (888, single(pi / 2), 0))
        self.assertEqual(formation.personal(0, 0)[2], 0)
        self.assertEqual([i for i in range(1, 11) if formation.face(1, i) == single(pi)], [3, 4, 6, 7, 10])

    def test_virtual_call_must_use_the_loaded_register(self):
        op = 'mov eax, dword ptr [edx + 0x110]'
        self.assertEqual(formation.call(code(op, 'call eax'), 0), 1)
        with self.assertRaisesRegex(ValueError, 'virtual call'):
            formation.call(code(op, 'call edx'), 0)

    def test_binary32_values_round_trip_in_short_form(self):
        self.assertEqual(probe.compact(probe.float32(0x3DCCCCCD)), '0.1')
        for x in (3.69, -1.16, 0.21, pi, 0):
            self.assertEqual(single(probe.compact(single(x))), single(x))
        with self.assertRaises(ValueError):
            probe.compact(float('nan'))

    def test_vector_comparison_checks_signed_zero_and_offset(self):
        v = vectors.Vector(0, 1, 2, 368, 0, (0.0, 1.0, 2.0), ())
        self.assertEqual(vectors.compare(v, (71, 368, v.xyz)).line, 71)
        for off, xyz in ((368, (-0.0, 1, 2)), (380, v.xyz)):
            with self.assertRaises(ValueError):
                vectors.compare(v, (71, off, xyz))

    def test_loads_are_single_precision_constants_or_fldz(self):
        c = SimpleNamespace(u32=lambda address: 0x3F800000)
        self.assertEqual(vectors.value(c, (1, 'fld', 'dword ptr [0x7c]')), (1.0, '7C'))
        self.assertEqual(vectors.value(c, (0, 'fldz', '')), (0.0, 'fldz'))
        with self.assertRaisesRegex(ValueError, 'scalar'):
            vectors.value(c, (1, 'fld', 'dword ptr [eax]'))


class Handoff(TestCase):
    def test_construct_does_not_imply_handoff(self):
        self.assertEqual(wait.allowed(0, 0, 1, 2), (True, False))
        self.assertEqual(wait.allowed(1, 0, 1, 0), (False, False))
        self.assertEqual(wait.allowed(1, 0, 0, 0), (True, True))

    def test_6704_first_three_bytes_are_shared(self):
        self.assertEqual(wait.announces(0, 1, [(0, 0), (1, 1)], 2, 1), (0, 3, 0, 0))
        self.assertEqual(wait.announces(128, 1, [(0, 0), (1, 1)], 2, 1), (1, 22, 2, 44))
        self.assertEqual(wait.announces(128, 1, [(0, 1), (1, 0)], 2, 1), (0, 3, 0, 0))

    def test_extra_people_count_is_not_taken_from_the_inspected_roster(self):
        self.assertEqual(wait.announces(128, 1, [(1, 1)], 3, 0), (1, 0, 3, 66))
        self.assertEqual(wait.announces(128, 0, [(1, 1)], 3, 1), (1, 22, 0, 0))

    def test_128_initial_and_restore_limits_disagree(self):
        self.assertEqual([wait.threshold(f, 6) for f in (0, 1, 16, 17, 128)], [6, 1, 6, 1, 3])
        self.assertEqual(wait.threshold(128, 6, True), 1)

    def test_arming_checks_mode_and_other_limit(self):
        self.assertEqual([wait.armed(0, n, 1, 0) for n in (1, 2, 5, 6)], [0, 0, 0, 1])
        self.assertEqual([wait.armed(f, 2, 1, 1) for f in (0, 16, 128)], [1, 0, 0])

    def test_exact_increment_not_at_least_and_not_zero(self):
        self.assertEqual(wait.receive(6704, 2, 1, 0, 1), (0, 1, 1, 1, 1, None))
        self.assertEqual(wait.receive(6704, 2, 2, 0, 1), (3, 0, None, None, None, None))
        self.assertEqual(wait.receive(6704, 0, 0, 0, 1)[0], 1)

    def test_6632_only_shares_the_counter(self):
        self.assertEqual(wait.receive(6632, 3, 2, 0, 1), (0, 1, None, None, None, None))

    def test_6705_does_not_increment_and_checks_the_latch(self):
        self.assertEqual(wait.receive(6705, 3, 2, 0, 1), (2, None, None, None, None, 4))
        self.assertIsNone(wait.receive(6705, 3, 2, 1, 1)[-1])


class OpeningTime(TestCase):
    def test_first_bit_precedes_the_sixteen_path(self):
        self.assertEqual(
            [host.pending(f, 5)[1:4] for f in (0, 16, 17)], [(2, 5, 1), (4, 0, 3), (1, None, None)]
        )

    def test_exactly_one_carries_until_next_tick_but_excess_is_discarded(self):
        s = State(2, 5)
        for _ in range(8):
            s, _ = host.step(s, 0.125, 1)
        self.assertEqual((s.acc, s.scene), (1, 5))
        s, _ = host.step(s, 0.125, 1)
        self.assertEqual((s.acc, s.scene), (0, 4))
        s, _ = host.step(s, 3, 1)
        self.assertEqual((s.acc, s.scene), (0, 3))

    def test_ending_takes_precedence_over_rest_and_wait(self):
        s, calls = host.step(State(2, 1, 1), 0.5, 1, rest=1, ending=1, slow=1)
        self.assertEqual((s.phase, s.scene, s.wait), (13, 19, 10))
        self.assertEqual(calls, ('6640', '7051', '6608'))

    def test_debit_and_end_can_both_notify(self):
        s, calls = host.step(State(2, 1, 1), 0.25, 1, reason=8)
        self.assertEqual((s.phase, s.wait, calls), (4, 1.5, ('6610', '6611')))

    def test_jump_is_cleared_only_after_the_last_wait(self):
        s, calls = host.step(State(2, 1, 1, jump=1), 1, 1)
        self.assertEqual((s.wait, s.jump, calls), (3, 1, ()))
        s, calls = host.step(s, 3, 1)
        self.assertEqual((s.phase, s.jump, s.wait, calls), (1, 0, 3, ('A4A8C0', '6085', '6602')))

    def test_six_is_not_four_for_layout_two(self):
        for phase, expected in ((4, ('6085', '6602')), (6, ('6085', '6602', '6625'))):
            self.assertEqual(host.step(State(phase, 0), 1, 2)[1], expected)

    def test_estimate_can_end_before_natural_stop_or_after(self):
        for jump, n, d in ((0, 57, -2), (1, 69, 10)):
            result, steps = host.compare(scene_set(), 1, 1, 2, jump, 0.125)
            self.assertEqual(result[7:], (59, 45, 3 if jump else 1.5, n, d))
            first = dict(zip(host.TABLES['opening-steps'].split()[1:], steps[0], strict=True))
            self.assertEqual(
                (first['sceneBefore'], first['sceneAfter'], first['accBefore'], first['accAfter']),
                (5, 5, 0, 0.125),
            )
            self.assertEqual(len(steps), n)
            self.assertTrue(steps[-1][-1].endswith('6085,6602'))

    def test_nonprogressing_or_unmodeled_slice_is_rejected(self):
        for phase, dt in ((2, 0), (1, 1), (13, 1)):
            with self.assertRaisesRegex(ValueError, 'timing'):
                host.step(State(phase, 1), dt, 1)


class Relax(TestCase):
    def test_f8_has_three_conditions(self):
        self.assertEqual(rest.f8(0, 1, 1), 1)
        for args in ((16, 1, 1), (0, 2, 1), (0, 0, 0)):
            self.assertEqual(rest.f8(*args), 0)

    def test_4132_nonzero_does_not_open_popup(self):
        self.assertEqual(rest.answer(-1), ('5:48',))
        self.assertEqual(rest.answer(0), ('72:0', 'task1', '5:46(1)'))

    def test_4131_checks_the_old_auxiliary_value_and_is_not_repeated(self):
        s, calls = host.step(State(2, 0), 1, 1, rest=1)
        self.assertEqual((s.phase, s.live, s.aux, s.wait, calls), (4, 0, 2, 3, ('5011',)))
        for aux, expected in ((1, ()), (0, ()), (0, ('4131',)), (0, ())):
            s, calls = host.step(s, 1, 1)
            self.assertEqual((s.aux, s.wait, calls), (aux, 3, expected))

    def test_resume_needs_exactly_n_updates(self):
        self.assertEqual([rest.resume(i, 2) for i in range(3)], [(1, 0, 1), (0, 1, 0), (3, 0, 1)])

    def test_header_is_not_copied_twice_into_the_size(self):
        self.assertEqual(popup.starts(0), (8, 8, 8, 27))
        self.assertEqual(popup.starts(3), (8, 113, 218, 237))
        with self.assertRaises(ValueError):
            popup.starts(4)

    def test_shift_six_means_a_64_byte_object_stride_not_35(self):
        def destination(shift):
            seq = code(
                shift,
                'mov eax, dword ptr [ebp - 4]',
                'lea eax, [eax + edx + 0x30]',
                'push eax',
                'call 0xfe0cc4',
            )
            return room_probe.destination(seq, 4, {4: ('W', 0)})

        self.assertEqual(destination('shl edx, 6'), ('W', 48, 64))
        for op in ('shl eax, 6', 'shl edx, 5'):
            with self.assertRaisesRegex(ValueError, 'stride'):
                destination(op)

    def test_countdown_retains_previous_digit_when_skipping_past_25(self):
        self.assertEqual(popup.tick(24.75, 1, 0.25), (25, 25, 0, None, None, 1))
        self.assertEqual(popup.tick(24.75, 1, 1.25), (26, 26, 1, 0, 1, 0))
        self.assertEqual(popup.tick(1, 24, 0.75)[3:5], (2, 4))


class Cutover(TestCase):
    def test_clock_uses_rule_not_layout(self):
        self.assertEqual([start.clock(i, 170, 10)[0] for i in range(3)], [170, 10, 0])

    def test_only_an_active_scene_with_nonempty_type_gets_finish(self):
        for t, active in ((-1, 1), (0, 0), (1, 0)):
            self.assertEqual(start.cutover(1, t, active, 1, 1), (None, None, 0, '2'))
        self.assertEqual(start.cutover(1, 0, 1, 1, 1), ('A3517A', 5, 1, '2,7,2'))
        self.assertEqual(start.cutover(2, 5, 1, 1, 0), ('A3517A', 4, 0, '7,2'))

    def test_104_and_140_are_not_mutually_exclusive_lookups(self):
        self.assertEqual(start.starter(1, 1, 1), (1, 1, 140, 'A35616', 1))
        self.assertEqual(start.starter(1, 1, 0), (1, 0, 104, 'A35616', 0))
        self.assertEqual(start.starter(1, 0, 1), (0, 0, None, None, 0))

    def test_fourth_field_can_be_ignored(self):
        self.assertEqual(start.launch(0, 0, 4)[:3], (8, 7, 6.5))
        self.assertEqual(start.launch(1, 1, 0)[:3], (6, 6, 0))
        with self.assertRaises(ValueError):
            start.launch(1, 1, 5)

    def test_wait_limit_is_strict_and_can_be_suppressed(self):
        self.assertEqual(after.wait(1, 29, 1, 0, 0, 0), (30, 30, 1, None))
        self.assertEqual(after.wait(1, 30, 0.25, 0, 0, 0), (30.25, 30, 0, 'A15FCB'))
        self.assertEqual(after.wait(1, 60, 0.5, 1, 1, 1), (60.5, 60, 1, None))
        self.assertEqual(after.wait(0, 30, 1, 0, 0, 0), (30, None, 0, None))

    def test_team_source_changes_with_mode(self):
        self.assertEqual(after.early(0, 0, 0, 1, (1,)), ('M+132', 1, 0))
        for f in (1, 2, 4, 32, 128):
            self.assertEqual(after.early(0, f, 0, 1, (1,)), ('P+32', 0, 1))
        self.assertEqual(after.early(1, 0, 0, 1, (1,)), (None, None, 1))

    def test_997_release_is_strict_or_ball_four(self):
        self.assertEqual(after.release(0, 2, 1, 2), (3, 0))
        self.assertEqual(after.release(0, 2, 1, 4), (3, 1))
        self.assertEqual(after.release(0, 3, 0.25, 2), (3.25, 1))
        self.assertEqual(after.release(1, 2, 1, 4), (2, 1))

    def test_first_rate_is_after_605_updates(self):
        s = after.Sample()
        observations = []
        for n in range(1, 1206):
            s, value = after.sample(s, 1 / 32)
            if value is not None:
                observations.append((n, value))
            if n == 5:
                self.assertEqual(s, after.Sample(1))
        self.assertEqual(observations, [(605, 32), (1205, 32)])

    def test_a_count_already_at_600_is_not_advanced(self):
        s = after.Sample(1, 600, 1)
        self.assertEqual(after.sample(s, 1), (s, None))

    def test_closed_rate_interval_does_not_change_the_setting(self):
        for x in (24, 25, 30):
            self.assertEqual(after.update(x, 1, 1, 1, 1, 1), (1, None, None))
        self.assertEqual(after.update(23, 1, 1, 1, 1, 1), (0, 'A15056', 3))
        self.assertEqual(after.update(31, 1, 1, 3, 1, 0), (0, None, None))
        self.assertEqual(after.update(31, 1, 1, 2, 1, 0), (1, 'A15225', 2))


class Intent(TestCase):
    def test_two_calls_and_the_skill_check_are_distinct(self):
        args = (2, 2, 1, 0, 1, 1, 0)
        self.assertEqual(toss.gates(*args, 0), ('4CD252', None, 1))
        self.assertEqual(toss.gates(*args, 1), ('4CD252', '4CD5F8', 1))
        self.assertEqual(toss.gates(2, 3, 1, 0, 0, 0, 0, 1), (None, '4CD5F8', 1))

    def test_the_outer_condition_is_wider_than_the_inner(self):
        for sub in (25, 30, 46):
            self.assertEqual(toss.gates(2, 2, 4, sub, 1, 1, 0, 0), ('4CD252', None, 0))
        self.assertTrue(all(toss.ready(4, sub) for sub in (31, 32, 35, 36, 41, 45)))

    def test_ball_one_rejects_only_certain_substates_at_second_site(self):
        args = (1, 3, 23)
        self.assertIsNone(toss.gates(*args, 6, 1, 1, 1, 1)[1])
        self.assertEqual(toss.gates(*args, 7, 1, 1, 1, 1)[1], '4CD4C4')

    def test_eleven_preempts_twenty_but_depends_on_an_extra_flag(self):
        self.assertEqual(toss.intent(1, 1, 1, 1), (11, '4C8675', '5106B0'))
        self.assertEqual(toss.intent(1, 1, 1, 0), (11, '4C866B', '50FF30'))
        self.assertEqual(toss.intent(0, 1, 1, 1), (20, '4C86B6', '50FF30'))
        self.assertEqual(toss.intent(0, 1, 0, 1), (20, None, None))

    def test_reference_equality_does_not_override_replay(self):
        self.assertFalse(toss.permitted(0, 1, 2, 0, 0, 0, 1))
        self.assertTrue(toss.permitted(0, 1, 1, 0, 0, 0, 1))

    def test_distinct_references_check_exact_mode_before_mask(self):
        for f in (16, 128):
            self.assertTrue(toss.permitted(f, 0, 0, 1, 1, 1, 0))
            self.assertFalse(toss.permitted(f, 0, 0, 1, 1, 0, 0))
            self.assertFalse(toss.permitted(f, 0, 0, 0, 0, 1, 0))
        self.assertTrue(toss.permitted(17, 0, 0, 0, 0, 0, 0))
        self.assertFalse(toss.permitted(0, 0, 0, 1, 0, 0, 0))

    def test_first_held_direction_or_residue_plus_three(self):
        self.assertEqual(toss.direction((3, 7, 9), 1), (0, 7))
        self.assertEqual(toss.direction((3, 6), 1), (4, 3))
        self.assertEqual([toss.direction((), r)[1] for r in range(8)], list(range(3, 11)))
        with self.assertRaises(ValueError):
            toss.direction((), 8)


class Reach(TestCase):
    def test_alternate_handler_is_not_a_failed_distance_test(self):
        self.assertEqual(reach.next_call(False, False, 2), (None, None, 0))
        for blocked, state in ((True, 2), (False, 1), (False, 3)):
            self.assertEqual(reach.next_call(True, blocked, state), (17, '510D40', 0))
        self.assertEqual(reach.next_call(True, False, 2), (17, '510240', 1))

    def test_height_floor_does_not_raise_radius(self):
        r, h = reach.limits(0, 0)
        self.assertAlmostEqual(r, 1.1024, 6)
        self.assertEqual(h, single(3.1))

    def test_rebound_has_more_weight_than_jump_in_both_expressions(self):
        self.assertTrue(all(a < b for a, b in zip(reach.limits(60, 25), reach.limits(25, 60), strict=True)))

    def test_three_is_the_lower_height_bound_not_the_radius_check(self):
        r, h = reach.limits(25, 25)
        self.assertLess(r, 3)
        self.assertEqual(reach.checks(r, h, 0.7, 3.5, 0, 1), (1, 1, 1, 1, 1, None, 1))
        self.assertEqual(reach.checks(r, h, 0.7, 3, 0, 1)[-2:], ('51014D', 0))

    def test_first_failing_site_even_when_other_tests_also_fail(self):
        self.assertEqual(reach.checks(1, 3.1, 1, 4, 1, 0)[-2:], ('510129', 0))
        self.assertEqual(reach.checks(1, 3.1, 0.5, 3.1 + single(0.6), 1, 0)[-2:], ('51013E', 0))
        self.assertEqual(reach.checks(1, 3.1, 0.5, 3.5, 1, 0)[-2:], ('51015C', 0))
        self.assertEqual(reach.checks(1, 3.1, 0.5, 3.5, 0.01, 1)[-2:], ('51016C', 0))

    def test_x_equality_counts_only_on_positive_side(self):
        self.assertEqual(reach.facing(6, 6.3)[1:], (0, 1))
        self.assertEqual(reach.facing(-6, -6.3)[1:], (0, 0))
        self.assertEqual(reach.facing(0, -0.3)[1:], (0, 0))


class TurnAndTiming(TestCase):
    def test_view_seven_does_not_mean_an_angle_of_zero(self):
        for v in (0, 7, 13):
            self.assertIsNone(angle.branch(v, 1, 1, 1))
        self.assertEqual(angle.branch(1, 1, 1, 1), 0)

    def test_side_byte_exactly_one_vs_nonzero(self):
        self.assertEqual([angle.branch(3, 1, 1, s) for s in range(3)], [1, 0, 1])
        self.assertEqual([angle.branch(8, 1, 1, s) for s in range(3)], [10, 9, 9])

    def test_character_type_and_layout_are_independent_selectors(self):
        self.assertEqual([angle.branch(4, c, k, 1) for c, k in ((0, 0), (0, 1), (1, 0), (1, 1))], [6, 6, 5, 3])
        self.assertEqual([angle.branch(v, 0, 0, 1) for v in (5, 6, 12)], [8, 8, 11])

    def test_angle_units_require_an_exact_float_literal(self):
        for i in range(8):
            self.assertEqual(angle.units(single(i * pi / 4)), i)
        for x in (pi / 4, single(2 * pi), single(0.1)):
            with self.assertRaisesRegex(ValueError, 'angle'):
                angle.units(x)

    def test_tip_direction_prioritizes_z_then_tests_x_at_zero(self):
        self.assertEqual([tip.leaf(7, t, 1, -1, -0.01)[1] for t in (0, 1)], [6, 7])
        self.assertEqual([tip.leaf(7, t, 1, 1, 0.01)[1] for t in (0, 1)], [7, 6])
        for t in (0, 1):
            self.assertEqual([tip.leaf(7, t, 1, x, 0)[1] for x in (1, 0, -1)], [6, 7, 7])
            self.assertEqual([tip.leaf(7, t, 0, x, 0)[1] for x in (1, 0, -1)], [5, 1, 1])

    def test_zero_direction_is_not_a_zero_vector(self):
        self.assertEqual(tip.leaf(0, 0, 1, 0, 0), (16, 1))
        self.assertEqual(tip.speed(0, 0, 0), (0, 6, 0))
        self.assertEqual(tip.speed(3, 0, 0), (0, 2.5, 0))
        self.assertEqual(tip.speed(3, 1, -1), (single(3.1), 2.5, -single(3.1)))

    def test_prediction_rounds_the_query_before_subtracting_the_bias(self):
        raw = single(1 / 30)
        q, dt, a, b = tip.predict(raw, 0.125)
        self.assertEqual(q, single(raw + single(0.1)))
        self.assertNotEqual(dt, raw)
        self.assertEqual(dt, single(q - single(0.1)))
        self.assertEqual((a, b), (single(dt + 0.125 - 0.045), single(dt + 0.125)))


class Echo(TestCase):
    def test_relay_follows_load_order_not_numeric_offset(self):
        self.assertEqual(touch.relay(1, 0, 0, 1, 1, 1), (136, 0, 0, 0))
        self.assertEqual(touch.relay(1, 0, 0, 0, 0, 1), (108, 0, 0, 0))
        self.assertEqual(touch.relay(0, 0, 0, 0, 0, 0), (None, 0, 0, 0))

    def test_two_positive_results_without_an_intervening_clear(self):
        first = touch.relay(1, 0, 0, 0, 0, 0)
        self.assertEqual(first, (None, 1, 1, 1))
        self.assertEqual(touch.relay(1, 0, first[-1], 0, 0, 0), (132, 0, 0, 1))

    def test_clear_is_strict_and_requires_mode_two(self):
        self.assertEqual(touch.clear(2, 1, 0.75, 0.25), (1, 1))
        self.assertEqual(touch.clear(2, 1, 1, 0.25), (0, 0))
        self.assertEqual(touch.clear(1, 1, 1, 0.25), (1, 1))

    def test_only_two_codes_and_nonzero_echo_replace_origin(self):
        for no, flag in ((1, 1), (5, 1), (6, 0), (7, 0)):
            self.assertEqual(touch.movement(no, flag, 1, 0.5, 0.25), ('ORIGIN', None))
        for no in (6, 7):
            self.assertEqual(touch.movement(no, 1, -1, 0.5, 0.25), ('move', -0.5))
            self.assertEqual(touch.movement(no, 1, 0.001, 0.5, 0.25), ('stay', 0))

    def test_displacement_uses_the_query_not_prediction_dt(self):
        q, dt, *_ = tip.predict(8 / 30, 0)
        self.assertLess(touch.movement(6, 1, 1, q, 0.125)[1], touch.movement(6, 1, 1, dt, 0.125)[1])

    def test_event_effects_still_check_the_echo_and_phase(self):
        self.assertEqual(touch.notifications(6, 0, 1), (1, 0, 0, 0, 0, 0, None, None))
        self.assertEqual(touch.notifications(6, 1, 9), (0, 1, 1, 0, 1, 1, 1612, 1624))
        self.assertEqual(touch.notifications(1, 1, 1), (1, 1, 1, 1, 1, 0, 1612, 1624))

    def test_previous_and_current_1017_have_opposite_roles(self):
        first = control.change(1017, 1, 0, -1, 0, 1, 1)
        self.assertEqual(first, ('C+1808', 'B+1284', 0, 1017, 0))
        self.assertEqual(control.change(-1, 1, 0, *first[-2:], 1, 1), ('C+1808', 'L+952', 1, -1, 1))

    def test_armed_and_layout_zero_both_skip_the_vector_slice(self):
        for k, armed in ((0, 0), (1, 1)):
            self.assertEqual(control.change(1017, k, armed, 1017, 1, 0, 1), (None,) * 5)

    def test_missing_holder_only_initializes_the_unset_value_for_a_different_op(self):
        self.assertEqual(control.change(-1, 1, 0, -1, -1, None, 1)[2:], (1, -1, 1))
        self.assertEqual(control.change(1017, 1, 0, -1, -1, None, 1)[2:], (0, 1017, -1))

    def test_clear_can_happen_without_either_announcement(self):
        self.assertEqual(control.award(0, 1, 1, 1, 0), (1, 0, 0, 0))
        self.assertEqual(control.award(0, 1, 1, 0, 1), (1, 0, 0, 0))
        self.assertEqual(control.award(0, 1, 0, 1, 1), (0, 0, 0, 0))

    def test_primary_mode_check_does_not_control_the_other_call(self):
        for f in (0, 16, 128):
            self.assertEqual(control.award(f, 1, 1, 1, 1), (1, 1, 1, 1))
        self.assertEqual(control.award(17, 1, 1, 1, 1), (1, 1, 0, 1))


class Restart(TestCase):
    def test_seventeen_conditions_are_not_seventeen_distinct_calls(self):
        paths = list(reset.paths())
        self.assertEqual(len(paths), 17)
        self.assertEqual(len({p[3] for p in paths}), 9)
        self.assertEqual({p[-1] for p in paths if p[-2] == 6600}, {2, 5, 7, 8, 9, 10, 12})
        self.assertEqual({p[-1] for p in paths if p[-2] == 6601}, {2, 5, 6, 7})

    def test_signed_comparison_and_exact_one_gate(self):
        self.assertEqual(reset.verdict(-1, 0, 1, 1, 1, 0), (1, 1))
        self.assertEqual(reset.verdict(3, 1, 1, 1, 1, 1), (0, 0))
        for args in ((0, 1, 1), (1, 0, 1), (1, 1, 2)):
            self.assertEqual(reset.verdict(5, 5, *args, 0), (1, 1))

    def test_tied_special_case_uses_the_saved_side_or_two(self):
        for side, x in ((0, 2), (1, 1), (2, 2)):
            self.assertEqual(reset.verdict(4, 4, 1, 1, 1, side), (1, x))

    def test_last_field_same_value_at_distinct_sites_or_absent(self):
        self.assertEqual(reset.last(0, 2), (2, 'A46FF9', 20))
        self.assertEqual(reset.last(1, 2), (2, 'A470FC', 20))
        self.assertEqual(reset.last(2, 2), (None, None, 16))

    def test_full_exclusion_and_result_are_not_the_same_team(self):
        self.assertEqual(full.side(5, 1, 0)[1:], (0, 1, 0, 1))
        self.assertEqual(full.side(1, 0, 1)[1:], (1, 0, 1, 0))
        self.assertEqual(full.side(7, 1, 0)[1:], ('H+1564', 0, 1, 0))

    def test_full_reference_offset_can_change_without_a_new_move(self):
        self.assertEqual(full.spot(7, 0, 1, 0, 1), (912, 1, 0, 864, None))
        self.assertEqual(full.spot(9, 0, 1, 0, 1), (912, 1, 0, 876, None))
        self.assertEqual(full.spot(9, 0, 0, 0, 1), (864, 0, 1, None, 3))

    def test_full_jump_call_replaces_the_personal_vector_in_only_one_group(self):
        for n in (5, 8):
            self.assertIsNone(full.spot(n, 1, 1, 1, 1))
            self.assertEqual(full.spot(n, 0, 1, 1, 1), (852, 0, 1, None, 1))
        self.assertEqual(full.spot(6, 1, 1, 1, 1), (840, 0, 1, None, None))

    def test_full_ends_are_not_symmetric(self):
        self.assertEqual(full.ending(5)[2:6], (9, 2, '7', 1))
        self.assertEqual(full.ending(8)[2:6], (8, 4, '30,7', 0))
        self.assertEqual(full.ending(6)[0], 4)
        self.assertEqual(full.ending(2)[-2:], (0, None))


class Seats(TestCase):
    def test_pick_uses_the_last_tied_max_or_needs_a_retry(self):
        items = [(2, 3), (1, 3)]
        self.assertEqual(half.best(items, 1, 0), (1, 'max'))
        self.assertEqual(half.best(items, 2, 0), (2, 'residue'))
        self.assertEqual(half.best(items, 2, 2), (None, 'retry'))
        self.assertEqual(half.best([(3, -2), (1, -1)], 1, 0), (3, 'initial'))

    def test_flagged_override_is_in_iterator_order_and_clear_is_later(self):
        self.assertEqual(half.selection(5, 16, 1, (3, 1, 6), 1, 6, (1, 3)), (6, 3, None, 3, 0))
        self.assertEqual(half.selection(5, 0, 1, (3, 1, 6), 1, 6, (1, 3)), (6, None, None, 6, 0))

    def test_unresolved_key_uses_numeric_order_through_six_only(self):
        self.assertEqual(half.selection(6, 0, 1, (6, 3, 8), 1, None, ()), (1, None, 3, 3, 3))
        self.assertEqual(half.selection(6, 0, 1, (7, 8), 1, None, ()), (1, None, None, None, None))

    def test_six_group_zero_starts_at_one_selected_does_not_consume_index(self):
        rows = half.sample(0, 2, pairs.SIX)
        self.assertEqual([p.group for p in rows], [0, 0, 0, 1, 1, 1])
        self.assertEqual([p.index for p in rows], [1, 0, 2, 0, 1, 2])
        self.assertEqual([p.key for p in rows if p.selected], [2])
        self.assertEqual([p.key for p in rows if p.same], [1, 2, 3])

    def test_ten_group_one_covers_two_teams_and_counts_the_selected_person(self):
        rows = half.sample(16, 2, half.TEN)
        self.assertEqual([(p.key, p.index) for p in rows if p.group], [(4, 0), (5, 1), (6, 2), (7, 3), (8, 4)])
        self.assertEqual((rows[1].a, rows[1].b), (2, 0))
        self.assertEqual((rows[-1].a, rows[-1].b), (5, 5))

    def test_selected_zero_can_share_the_non_selected_group_one_zero(self):
        rows = half.sample(16, 5, half.TEN)
        self.assertEqual([(p.key, p.selected) for p in rows if p.group and p.index == 0], [(4, 0), (5, 1)])

    def test_assumptions_of_the_sample_are_enforced(self):
        for people in (((1, 0), (1, 0)), ((3, 0), (2, 1))):
            with self.assertRaisesRegex(ValueError, 'people'):
                tuple(half.rows(0, 1, people))

    def test_layout_zero_short_table_follows_group_then_index(self):
        rows = half.sample(0, 2, pairs.SIX)
        self.assertEqual([spots.offset(p.group, p.index) for p in rows], [380, 368, 392, 404, 416, 428])

    def test_second_jump_test_does_not_check_layout(self):
        self.assertEqual(spots.plan(5, 0, 1, 0, 6), (None, 1, 1))
        self.assertEqual(spots.plan(5, 1, 1, 0, 6), ('fixed6', 0, 1))
        self.assertEqual(spots.plan(5, 0, 1, 0, 5), ('A33BC5', 0, 0))
        self.assertEqual(spots.plan(5, 0, 1, 1, 2), (None, 1, 1))

    def test_an_unsupported_fixed_code_is_not_a_missing_short_table(self):
        self.assertEqual(spots.plan(2, 1, 0, 0, 6), (None, 0, 0))
        self.assertEqual(spots.plan(2, 0, 0, 0, 6), ('A33C87', 0, 0))
        self.assertEqual(spots.plan(2, 0, 1, 0, 6), ('A33C26', 0, 0))

    def test_angle_stores_are_distinct_from_the_first_turn(self):
        self.assertEqual(returning.angle(0, True, 1), (1, 3, 3))
        self.assertEqual(returning.angle(1, True, 0), (3, 3, None))
        self.assertEqual(returning.angle(2, False, 0), (1, 3, 3))
        self.assertNotEqual(returning.branch(0, False, 1), returning.branch(2, False, 1))

    def test_first_count_is_not_the_second_iteration_limit(self):
        self.assertEqual(returning.lengths(6, 6, 6, True), (132, 6, 148, 148, 'A3469A'))
        self.assertEqual(returning.lengths(7, 6, 4, True), (132, 4, 100, 100, 'A3488F'))
        self.assertEqual(returning.lengths(6, 6, 6, False), (132, 0, 4, 4, 'A3469A'))
        self.assertEqual(returning.lengths(5, 6, 6, True), (132, 6, 148, None, None))

    def test_thirteen_can_test_1245_but_does_not_set_the_other_team_switch(self):
        self.assertEqual(returning.commands(13, 1, 1, 0)[2:], (1, None, 'A34984', 0, None, '3,4,2'))
        self.assertEqual(returning.commands(6, 1, 1, 0)[-3:], (1, 1, '3,4,2'))
        self.assertEqual(returning.commands(7, 1, 0, 1)[-3:], (1, 0, '3,4,2'))

    def test_two_and_five_still_request_the_three_ui_commands(self):
        self.assertEqual(returning.commands(2, 1, None, None)[-1], '3,4,2')
        self.assertEqual(returning.commands(5, 1, None, None)[-1], '7,3,4,2')


class Render(TestCase):
    def test_actor_turn_is_not_an_angle_in_degrees(self):
        self.assertEqual([render.turn(x) for x in (1, 3)], [16384, 49152])
        with self.assertRaisesRegex(ValueError, 'angle'):
            render.turn(90)

    def test_one_chosen_person_three_same_team_actions(self):
        people = [(p, int(p >= 6)) for p in pairs.SIX]
        values = list(render.example(1, 2, people))
        self.assertEqual([r[1] for r in values], [4, 28, 52, 76, 100, 124])
        self.assertEqual([r[2] for r in values if r[4]], [2])
        self.assertEqual([r[2] for r in values if r[-3] == '926CA0'], [1, 2, 3])
        self.assertEqual([r[-1] for r in values], [1, 2, 3, 3, 3, 3])
        self.assertEqual(values[-1][1] + 24, returning.lengths(6, 6, 6, True)[3])

    def test_reversing_local_iteration_changes_last_not_selected(self):
        people = [(p, int(p >= 6)) for p in reversed(pairs.SIX)]
        rows = list(render.example(1, 2, people))
        self.assertEqual([r[-1] for r in rows], [None, None, None, 3, 2, 1])
        self.assertEqual([r[2] for r in rows if r[4]], [2])

    def test_layout_zero_uses_saved_not_first_angle(self):
        a, b = render.example(0, 7, [(7, 1), (1, 0)])
        self.assertEqual(a[6:8], (3, 49152))
        self.assertEqual(b[6:8], (1, 16384))
        self.assertEqual(b[-2:], (None, 7))

    def test_render_fixture_requires_a_unique_resolvable_key(self):
        for people in ([(3, 0)], [(2, 0), (2, 0)]):
            with self.assertRaisesRegex(ValueError, 'people'):
                list(render.example(1, 2, people))
