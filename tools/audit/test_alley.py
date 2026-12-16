"""Synthetic selector, graph, clip, pose, clock and possession probes. No PE, SAP or client files."""

from dataclasses import replace
from itertools import product
from math import nextafter
from struct import pack
from types import SimpleNamespace as Record
from unittest import TestCase

import alley_aim as aim
import alley_board as board
import alley_catalog as catalog
import alley_clock as clock
import alley_entry as entry
import alley_follow as follow
import alley_launch as launch
import alley_link as link
import alley_lob as lob
import alley_probe as probe
import alley_score as score
import alley_sound as sound
import alley_window as window
from alley_cover import Band, Person, Power, pressure
from alley_entry import HOOK, NORMAL, THREE, Player
from alley_finish import count_adjust, finish, scales
from alley_guard import Rival, decide, draws, guard, site
from alley_rate import base, rate
from assist_ball import Ball
from assist_records import Shot
from board_finish import choose
from board_host import Host, accept
from board_predict import Actor, Read
from board_return import apply
from client import single as f
from jumper_origin import GOAL, UNIT
from origins import Layout, Sample, TrackKey, nearest
from passing_flight import local
from passing_ranges import neighbor
from pick_award import Possession
from solutions import Grid
from timelines import Clip, Event

DT = 1 / 16
AXIS = (1, 0, 0)
BASE = (7.5, 0, 0)
UP = (9, 0, 0)
GRID = Grid((1, 2, 3, 4), (90, 180, 270))


def clip(length, **markers):
    def event(name, key):
        t = f(key / length)
        return Event(pack('<f', t), name, t)

    return Clip(
        'example',
        1,
        80,
        'example',
        bytes(4),
        30.0,
        length,
        bytes(5),
        tuple(event(k, v) for k, v in markers.items()),
    )


def layout(q, marker, origin, ball):
    ((i, off, e, _, _),) = (t for t in catalog.events(q) if t[2].name == marker)
    pos, key = nearest(q.frames, e.fraction)
    a = TrackKey(59, q.frames, 5000 + i * 32, e.fraction, origin)
    b = TrackKey(60, q.frames, 10000 + i * 32, e.fraction, ball)
    return Layout(
        61,
        {b'ORIGIN': (59, q.frames), b'BALL': (60, q.frames)},
        Sample(off, q.frames, e.fraction, pos, key, 61, a, b),
    )


def passes():
    # Labels, event proportions and lengths suffice for the two independent clocks.
    q = clip(59, PassIn=18, Alleyoop=27, BlockStart=28, AniEnd=51)
    return {
        (7, 19, 'M'): q,
        (7, 19, 'F'): q,
        (7, 20, 'M'): q,
        (7, 42, 'M'): clip(41, PassIn=15, Alleyoop=20, AniEnd=27),
        (9, 59, 'M'): clip(17, PassOut=4),
        (9, 63, 'M'): clip(17, PassOut=4),
        (9, 62, 'M'): clip(43, PassOut=27),
        (9, 62, 'F'): clip(51, PassOut=26),
        (9, 92, 'M'): clip(13, PassOut=5),
    }


def taps(m=59, start=17, held=1, n=1, mask=0):
    _, p = link.plan(passes(), m)
    return list(window.sequence(p, n, DT, {start: '+', start + held: '-'}, blocked=mask))


class Catalog(TestCase):
    def manifest(self):
        src = {}
        records = {}
        for i, (g, n) in enumerate(probe.PAIRS):
            label = f'LOB_{i}'
            src[g, n] = [Record(name=label, condition='direct')]
            for tag in ('M', 'F'):
                if (g, n, tag) not in probe.MISSING:
                    records[tag, label] = [replace(clip(17), name=label, source=tag, index=i)]
        return src, records

    def test_alley_and_hookup_match_case(self):
        self.assertTrue(catalog.relevant('3PALLEYOOP'))
        self.assertTrue(catalog.relevant('MOVE_HOOKUP'))
        self.assertFalse(catalog.relevant('SnAlleyoop'))

    def test_offset_includes_header_and_first_atom(self):
        a, b = list(catalog.events(clip(25, PassOut=7, SnAlleyoop=8)))
        self.assertEqual((a[1], b[1]), (491, 560))
        self.assertAlmostEqual(b[3], 8, places=6)
        self.assertAlmostEqual(b[4], 8 / 30)

    def test_sparse_manifest_keeps_exact_pairs(self):
        s, r = self.manifest()
        idx = Record(get=lambda t, n: r.get((t, n), ()))
        q = probe.collect(idx, s)
        self.assertEqual(len(q), 57)
        self.assertEqual({n for g, n, t in q if g == 7 and t == 'F'}, {19, 20, 42})

    def test_one_gap_filled_is_drift(self):
        s, r = self.manifest()
        r['F', s[11, 54][0].name] = [clip(17)]
        with self.assertRaisesRegex(ValueError, 'expected gap'):
            probe.collect(Record(get=lambda t, n: r.get((t, n), ())), s)

    def test_duplicate_candidates_are_not_silently_merged(self):
        s, r = self.manifest()
        r['M', s[7, 18][0].name] *= 2
        with self.assertRaisesRegex(ValueError, 'first and last'):
            probe.collect(Record(get=lambda t, n: r.get((t, n), ())), s)

    def test_conditional_literal_is_not_a_direct_assignment(self):
        s, r = self.manifest()
        s[7, 18][0].condition = 'conditional'
        with self.assertRaisesRegex(ValueError, 'conditional name'):
            probe.collect(Record(get=lambda t, n: r.get((t, n), ())), s)


class Entry(TestCase):
    def test_early_requires_both_reads(self):
        self.assertEqual(
            [entry.early(a, b, 23, DT) for a, b in product(range(2), repeat=2)], [False] * 3 + [True]
        )

    def test_exact_actions(self):
        self.assertEqual([i for i in range(50) if entry.early(1, 1, i, 0.2)], [23, 24, 25, 26, 33])

    def test_nonzero_is_not_positive(self):
        self.assertTrue(entry.early(1, 1, 23, -DT))
        self.assertFalse(entry.early(1, 1, 23, -0.0))

    def test_hook_includes_point_two(self):
        self.assertTrue(entry.early(1, 1, 23, f(0.2)))
        self.assertFalse(entry.early(1, 1, 23, neighbor(0.2, 1)))

    def test_s28_wins_even_if_both_receiver_tests_pass(self):
        self.assertEqual(entry.fork(2, 1, 1, 1, 1, 7), ('S28', 0x4BA640))

    def test_neither_flag_means_no_entry(self):
        self.assertEqual(entry.fork(1, 1, 0, 0, 0, 7), ('其他', None))

    def test_k_one_toggles_instead_of_selecting_24(self):
        self.assertEqual(entry.fork(1, 1, 0, 1, 1, 7), ('反轉', 0xA38D40))

    def test_just_s50_can_take_the_near_arm(self):
        self.assertEqual(entry.fork(2, 0, 0, 0, 1, 6.5)[1], NORMAL)
        self.assertIsNone(entry.fork(2, 1, 0, 0, 1, 3)[1])

    def test_three_beats_near_at_both_edges(self):
        x = (neighbor(6.25, -1), 6.25, f(7.1), neighbor(7.1, 1))
        self.assertEqual([entry.fork(2, 1, 0, 1, 1, r)[1] for r in x], [NORMAL, THREE, THREE, NORMAL])

    def test_s14_alone_stays_near(self):
        self.assertEqual(entry.fork(2, 1, 0, 1, 0, 6.5)[1], NORMAL)

    def test_earliest_equal_angle_not_nearest_wins(self):
        pair = [Player(2, BASE), Player(3, UP)]
        self.assertEqual([entry.select(s, (3, 0, 0), AXIS)[0] for s in (pair, pair[::-1])], [2, 3])

    def test_elevation_is_part_of_the_first_angle(self):
        k, rows = entry.select([Player(2, (7.5, 1, 0)), Player(3, UP)], (3, 0, 0), AXIS)
        self.assertEqual(k, 3)
        self.assertAlmostEqual(rows[0][1], 12.52879, places=4)

    def test_missing_d_self_and_team_filter_before_rank(self):
        players = [Player(1, BASE), Player(2, UP, visible=False), Player(3, BASE, team=False)]
        k, rows = entry.select(players, (3, 0, 0), AXIS)
        self.assertIsNone(k)
        self.assertTrue(all(angle is None for _, angle, _ in rows))

    def test_postselection_rejection_does_not_retry(self):
        for g, n in ((54, 19), (4, 32)):
            a, b = Player(2, BASE, g, n), Player(3, UP)
            self.assertEqual(entry.select([a, b], (3, 0, 0), AXIS)[0], 2)
            self.assertEqual([entry.eligible(x, NORMAL) for x in (a, b)], ['組退', '續量'])

    def test_rim_check_not_shared_by_three(self):
        a = Player(2, (10.5, 0, 0))
        self.assertEqual([entry.eligible(a, p) for p in (NORMAL, HOOK, THREE)], ['近框退', '4CCD80', '續量'])


class Defense(TestCase):
    front = Rival(7, (8.75, 0, 0))
    side = Rival(8, (7.5, 0, 1))

    def test_side_displaces_closer_to_axis(self):
        a, _, _ = guard(BASE, [self.front])
        b, _, _ = guard(BASE, [self.front, self.side])
        self.assertEqual((a.key, a.angle, b.key, b.angle), (7, 0, 8, 90))
        self.assertEqual([decide(NORMAL, 4.5, 3, True, x.angle).mode for x in (a, b)], [16, 13])

    def test_half_is_closed_strict_gap_retains_first(self):
        r = self.side._replace(point=(7.5, 0, 1.25))
        self.assertEqual([guard(BASE, s)[0].key for s in ([r, self.front], [self.front, r])], [8, 7])

    def test_back_and_same_do_not_compete(self):
        self.assertEqual(guard(BASE, [Rival(7, (7, 0, 0)), self.side._replace(same=True)])[:2], (None, None))

    def test_relookup_does_not_promote_runner_up(self):
        winner, gap, rows = guard(BASE, [self.front, self.side], reread={7: self.front.point})
        self.assertEqual((winner, gap, rows[-1][2].key), (None, None, 8))

    def test_exact_1_8_is_out(self):
        x, gap, _ = guard(BASE, [self.front, self.side], reread={8: (7.5, 1, 1.8)})
        self.assertIsNone(x)
        self.assertEqual(gap, f(1.8))

    def test_relookup_changes_second_angle(self):
        x, _, _ = guard(BASE, [self.side], reread={8: (8.5, 0, 0)})
        self.assertEqual((x.half, x.angle), (90, 0))

    def test_short_and_long_both_become_thirteen(self):
        for path in (NORMAL, HOOK):
            x, y = [decide(path, d, 4, True) for d in (neighbor(3.5, -1), 3.5)]
            self.assertEqual((x.after, y.after, x.mode, y.mode), (12, 13, 13, 13))

    def test_angle_is_strict(self):
        self.assertEqual([decide(NORMAL, 7, 4, True, a).n for a in (neighbor(60, -1), 60)], [5, 1])

    def test_seven_is_included(self):
        self.assertEqual(decide(NORMAL, 7, 3, True).n, 1)
        self.assertIsNone(decide(NORMAL, neighbor(7, 1), 3, True).n)

    def test_radius_overwrites_front_threat(self):
        for d, mode in ((3, 10), (4, 11)):
            q = decide(NORMAL, d, neighbor(4, 1), True, 0)
            self.assertEqual((q.tentative, q.after, q.mode, q.alternate), (16, mode, None, 0x4B4A99))

    def test_hook_threat_exits_without_16(self):
        a, b = [decide(HOOK, d, 3, True, 0) for d in (3, 3.5)]
        self.assertIsNone(a.mode)
        self.assertEqual((a.alternate, b.alternate), (0x4B2B7F, 0x4B2D0C))

    def test_three_uses_the_whole_half(self):
        self.assertEqual([decide(THREE, 12, 6.5, 1, a).mode for a in (None, 90)], [14, 16])
        self.assertEqual(decide(THREE, neighbor(12, 1), 6.5, 1).after, 15)

    def test_no_1342_means_no_alley(self):
        self.assertEqual([decide(p, 2, 3, 0, 0).after for p in (NORMAL, HOOK, THREE)], [11, 11, 15])

    def test_area_exactly_six_only(self):
        self.assertEqual([site(13, area=r).out for r in (5, 6, 8)], [61, 62, 61])

    def test_no_draw_92_different_pcs(self):
        a, b = site(14), site(16)
        self.assertEqual(a[1:], b[1:])
        self.assertNotEqual(a.pc, b.pc)

    def test_one_draw_on_16_even_with_f28(self):
        self.assertEqual([site(16, i, wheel=True)[1:] for i in (0, 1)], [(59, 19), (60, 19)])

    def test_f28_uses_first_roll_for_the_pair(self):
        self.assertEqual(
            [site(13, i, j, wheel=True).out for i, j in product((0, 1), repeat=2)], [63, 64, 59, 60]
        )

    def test_unexpected_rolls_rejected(self):
        for k, a, b, w in [
            (13, 0, None, True),
            (13, 0, 0, False),
            (16, None, 1, False),
            (14, 1, None, False),
            (16, 0, 1, True),
        ]:
            with self.assertRaises(ValueError):
                site(k, a, b, wheel=w)

    def test_domain_not_truncated(self):
        for k, v in ((13, -1), (16, 32768), (10, 1), (13, 2.5)):
            with self.assertRaises(ValueError):
                site(k, v)

    def test_twelve_retained_sites_and_no_jump_18(self):
        cases = {site(k, a, b, wheel=w, area=r) for _, k, w, a, b, r in draws()}
        self.assertEqual(len(cases), 12)
        self.assertEqual({x.out for x in cases}, set(probe.PASSES))
        self.assertTrue(all(link.jump(x.out) == x.jump != 18 for x in cases))


class Propagation(TestCase):
    def collect(self, asm, events=()):
        edges = []
        trace = launch.propagate(
            [(i, *a) for i, a in enumerate(asm)], 52, 32, dict(events), lambda *v: edges.append(v)
        )
        return trace, edges

    def test_forced_assignment_prunes_short(self):
        m = local(52)
        graph, edges = self.collect(
            [
                ('mov', m + ', 0xc'),
                ('mov', m + ', 0xd'),
                ('cmp', m + ', 0xc'),
                ('je', '5'),
                ('jmp', '6'),
                ('call', 'eax'),
                ('ret', ''),
            ]
        )
        self.assertFalse(graph[5])
        self.assertEqual(graph[6], {launch.State(13)})
        self.assertFalse(edges[0][-2])

    def test_other_branch_remains_split_until_cmp(self):
        m = local(52)
        graph, edges = self.collect(
            [
                ('jne', '3'),
                ('mov', m + ', 0xc'),
                ('jmp', '4'),
                ('mov', m + ', 0xd'),
                ('cmp', m + ', 0xc'),
                ('jne', '8'),
                ('mov', local(32) + ', 5'),
                ('jmp', '9'),
                ('mov', local(32) + ', 1'),
                ('ret', ''),
            ]
        )
        self.assertEqual(graph[9], {launch.State(12, 5), launch.State(13, 1)})
        self.assertEqual(launch.types(edges[0][-3]), '12,13')

    def test_last_query_for_each_side_survives(self):
        q = {1: Record(group=7), 2: Record(group=9), 3: Record(group=7)}
        states, _ = self.collect([('call', 'eax')] * 4 + [('ret', '')], q)
        self.assertEqual(states[4], {launch.State(out=2, take=3)})

    def test_missing_constant_for_local_rejected(self):
        with self.assertRaisesRegex(ValueError, 'not resolved'):
            self.collect([('cmp', local(52) + ', 4'), ('jne', '2'), ('ret', '')])

    def test_unmodeled_local_write_rejected(self):
        for op, arg in (('mov', local(32) + ', eax'), ('add', local(52) + ', 1')):
            with self.assertRaisesRegex(ValueError, 'local write'):
                self.collect([(op, arg), ('ret', '')])

    def test_escaped_local_rejected(self):
        with self.assertRaises(ValueError):
            self.collect([('lea', 'eax, [ebp - 0x34]'), ('ret', '')])

    def test_back_edge_rejected(self):
        with self.assertRaisesRegex(ValueError, 'non-forward'):
            self.collect([('nop', ''), ('jne', '0'), ('ret', '')])


class PairedClocks(TestCase):
    def test_hidden_trailing_branch_only_on_16(self):
        for k, m in ((13, 59), (13, 63), (14, 92), (16, 92), (16, 60)):
            self.assertEqual(0x516224 in link.choices(k, m, True), k == 16)
        with self.assertRaises(ValueError):
            link.choices(16, 63, True)

    def test_distinct_schedules_at_exact_limit(self):
        self.assertEqual(link.scheduled(link.delay, DT, 2 * DT), 2)
        self.assertEqual(link.scheduled(link.elapsed, DT, 2 * DT), 3)

    def test_bad_increment_and_horizon(self):
        for dt, x in ((0, 1), (DT, 9)):
            with self.assertRaises(ValueError):
                link.scheduled(link.elapsed, dt, x)

    def test_throw_does_not_clamp_negative_u(self):
        t, p = link.plan(passes(), 59)
        self.assertEqual(t.t, f(1 / 3))
        self.assertLess(t.u, 0)
        self.assertEqual(p[:5], (1, 1, 5, 13, 18))

    def test_short_projection_is_not_a_second_lookup(self):
        t, _ = link.plan(passes(), 59)
        self.assertEqual(t.read().u, -0.13330078125)
        self.assertEqual(t.read()[2:4], t[2:4])

    def test_sender_turn_can_finish_after_receiver_delay(self):
        t, p = link.plan(passes(), 59, w=0.125)
        self.assertLess(t.u, 0)
        self.assertEqual(p[:5], (2, 1, 6, 13, 18))

    def test_alternate_sender_uses_own_data_to_compute_u(self):
        a, p = link.plan(passes(), 62)
        b, q = link.plan(passes(), 62, sender='F')
        self.assertGreater(a.u, b.u)
        self.assertEqual((p.rx, p.first, p.alley), (11, 23, 28))
        self.assertEqual((q.rx, q.first, q.alley), (10, 22, 27))

    def test_changing_receiver_does_not_feed_back_into_u(self):
        d = passes()
        d[7, 19, 'F'] = clip(50, PassIn=20, Alleyoop=30)
        a, p = link.plan(d, 59)
        b, q = link.plan(d, 59, receiver='F')
        self.assertEqual((a, p.rx), (b, q.rx))
        self.assertNotEqual(p.first, q.first)

    def test_missing_query_adds_only_outer_delay(self):
        self.assertEqual(launch.timing(0, None, None), (0, 0, f(0.1), f(0.1), 0))

    def test_zero_net_for_three(self):
        t, p = link.plan(passes(), 92)
        self.assertEqual(t.u, 0)
        self.assertEqual(p[:5], (1, 1, 6, 11, 14))
        self.assertEqual(link.plan(passes(), 92, w=0.125)[1][:5], (2, 3, 7, 13, 16))

    def test_previous_slot_and_blend_are_not_identical(self):
        a = link.notices(passes()[7, 19, 'M'], DT, False)
        b = link.notices(passes()[7, 19, 'M'], DT, True, transition=0)
        self.assertEqual(a, b)
        self.assertEqual((link.step(a, 'PassIn'), link.step(a, 'Alleyoop')), (10, 15))

    def test_no_implicit_choice_for_missing_notification(self):
        with self.assertRaises(ValueError):
            link.step(link.notices(clip(5), DT), 'PassIn')

    def test_unsupported_motion_does_not_imply_19(self):
        with self.assertRaises(ValueError):
            link.jump(58)


class Arm(TestCase):
    def test_open_interval(self):
        times = (-DT, 0, DT, neighbor(0.3, -1), f(0.3), neighbor(0.3, 1))
        self.assertEqual([window.Gate().reachable(t) for t in times], [False, False, True, True, False, False])

    def test_early_gates_are_not_zero_reads(self):
        for change in (
            {'state': 4},
            {'role': 2},
            {'same': False},
            {'tip': True},
            {'pending': 42},
            {'pending': 43},
            {'mask': 1},
        ):
            self.assertEqual(window.Gate(**change).poll(DT, 1, True), (None, None, False))

    def test_remote_lookups_read_zero(self):
        self.assertEqual(window.Gate(local=False).poll(DT, 1, True), (0, None, False))

    def test_consume_before_n5_check(self):
        self.assertEqual(window.Gate().poll(DT, 5, True), (1, 52, False))
        self.assertEqual(window.Gate(kind=0, mask=1).poll(DT, 1, True), (1, 2440, True))
        self.assertEqual(window.Gate(mask=2).poll(DT, 1, True), (1, 52, True))

    def test_pass_in_does_not_zero_timer(self):
        x = window.Latch(clock=0.25).enter().update(DT)
        self.assertEqual(x, window.Latch(True, 0.3125, False))
        self.assertFalse(window.Gate().reachable(x.clock))

    def test_accept_stops_and_clears_clock(self):
        x = window.Latch(True, DT).update(DT, True)
        self.assertEqual(x.update(DT), window.Latch(False, 0, True))
        self.assertEqual(x.event(), (True, window.Latch()))

    def test_full_near_window(self):
        self.assertEqual([i for i in range(13, 19) if window.tap(13, 18, DT, i).begin], [14, 15, 16, 17])

    def test_one_tick_late_not_even_consumed(self):
        x = window.tap(13, 18, DT, 18)
        self.assertEqual(x.clock, 0.3125)
        self.assertEqual((x.read, x.used, x.later), (None, False, False))

    def test_late_but_consumed_three(self):
        x = window.tap(11, 14, DT, 14)
        self.assertEqual(x, (0.1875, 1, True, True, False, False, True))
        self.assertTrue(window.tap(11, 14, DT, 13).begin)

    def test_clock_saturates_before_same_traversal_can_help(self):
        self.assertFalse(window.tap(4, 5, 0.25, 5).begin)
        self.assertTrue(window.tap(4, 5, 0.25, 5).later)

    def test_tap_out_of_bounds(self):
        for k in (12, 19):
            with self.assertRaises(ValueError):
                window.tap(13, 18, DT, k)

    def test_role_and_key_change_before_ball_drains(self):
        t = next(x for x in taps() if x.pass_in)
        self.assertEqual((t.i, t.role, t.clock, t.read), (13, 1, 0, None))
        self.assertEqual(t.before.keys, Possession(2, 1, 4, 1, (1,)))
        self.assertEqual(t.after, Ball(Possession(2, 1, 1, 4), DT, True))

    def test_press_and_release_on_next_poll(self):
        steps = taps(start=13)
        self.assertEqual([x.i for x in steps if x.high], [13])
        self.assertFalse(any(x.used or x.begin for x in steps))

    def test_retained_down_from_reception(self):
        steps = taps(start=13, held=2)
        self.assertEqual([x.i for x in steps if x.used], [14])
        self.assertTrue(steps[-1].begin)
        self.assertFalse(steps[-1].latch.ready)

    def test_n5_drops_instead_of_giving(self):
        steps = taps(start=14, n=5)
        t = next(x for x in steps if x.pass_in)
        self.assertEqual(
            (t.before.flag, t.role, t.after.keys, t.after.flag), (True, 2, Possession(1, 3, 2, 4), False)
        )
        self.assertFalse(steps[-1].begin)

    def test_mask_prevents_even_late_read(self):
        self.assertFalse(any(x.read is not None for x in taps(mask=1)))

    def test_last_and_same_tick_separated(self):
        a, b = [taps(92, i)[-1] for i in (13, 14)]
        self.assertEqual((a.i, a.begin, a.used), (14, True, False))
        self.assertEqual((b.i, b.begin, b.used, b.latch.ready), (14, False, True, True))

    def test_blend_changes_which_second_poll_wins(self):
        results = {
            tag: (plan.first, plan.alley, ticks[-1].begin)
            for tag, _, _, _, plan, ticks in window.examples(passes())
        }
        self.assertEqual(results['無過渡'], (6, 9, True))
        self.assertEqual(results['有過渡'], (7, 9, False))


class Finish(TestCase):
    def test_no_draws_in_direct_arms(self):
        for j, n in ((20, 64), (42, 142)):
            for pos, dist in product(range(7), (2, 5)):
                self.assertEqual(finish(j, pos, dist), (n, False, None, None))

    def test_18_and_19_share_the_rule_not_the_numbers(self):
        for p in (0, 2, 3, 6):
            a, b = [finish(j, p, 4) for j in (18, 19)]
            self.assertEqual(a.no, 53 + int(p in (2, 6)))
            self.assertEqual(b.no, a.no + 2)

    def test_beyond_four_has_an_earlier_attempt(self):
        self.assertEqual(finish(19, 1, neighbor(4, 1)), (56, True, None, None))
        self.assertEqual(finish(18, 0, 5).no, 54)

    def test_position_five_uses_seventy(self):
        u = [finish(19, p, 3, (False, 19661)) for p in (1, 4, 5)]
        self.assertEqual([x.limit for x in u], [60, 60, 70])
        self.assertEqual([x.no for x in u], [55, 55, 56])

    def test_odd_direction_only_changes_style(self):
        self.assertEqual([finish(18, 5, 4, (odd, 0)).no for odd in (0, 1)], [54, 53])

    def test_reject_misplaced_draw(self):
        for args in ((42, 1, 5, (False, 0)), (19, 1, 2), (20, 5, 2, (True, 1)), (19, 2, 5, (False, 1))):
            with self.assertRaises(ValueError):
                finish(*args)

    def test_count_cap_only_inside_eight(self):
        self.assertEqual(count_adjust(5, True, 8, 7), (6, 2))
        self.assertEqual(count_adjust(5, False, 8, 7), (7, 5))
        self.assertEqual(count_adjust(5, True, 6, 7), (7, 5))

    def test_aniend_and_alleyoop_take_different_samples(self):
        q = passes()[7, 19, 'M']
        d = {
            'AniEnd': {('example', 1): layout(q, 'AniEnd', (0, 2, -2), (0, 3, 4))},
            'Alleyoop': {('example', 1): layout(q, 'Alleyoop', (0, 1, -1), (0, 1, 1))},
        }
        a, b = scales({(7, 19, 'M'): q, (7, 42, 'M'): q}, d)
        self.assertEqual(a[4:6], (6, 0.5))
        self.assertAlmostEqual(a[-1], 2.5)
        self.assertEqual(b[4:6], (None, None))
        self.assertAlmostEqual(b[-1], 2)


class Adjustment(TestCase):
    def test_shot_base_not_the_same_as_rim_set(self):
        self.assertIn(64, aim.GOAL_ARM)
        self.assertEqual(
            [base(i, 2, 0, 3)[0] for i in (53, 54, 55, 56, 64)],
            [0x49D890, 0x49D840, 0x49D890, 0x49D840, 0x49D840],
        )

    def test_short_addends_do_not_mix(self):
        p = Power(p112=-8, p140=3)
        self.assertEqual(p.short(False)[1], 86)
        self.assertAlmostEqual(p.short(True)[1], 95.6, places=5)

    def test_142_selects_far_only_above_threshold(self):
        self.assertEqual(base(142, 2, 0, 6.5), (0x4B7200, f(30.983517)))
        for pos, limit in ((1, 7.1), (6, 7.45)):
            self.assertEqual([base(142, k, pos, limit)[0] for k in (1, 2)], [0x4B7250, 0x4B7200])
            self.assertEqual([base(142, k, pos, neighbor(limit, 1))[0] for k in (1, 2)], [0x4B7300] * 2)

    def test_first_cap_only_in_one_branch(self):
        p = Power(p196=100)
        self.assertEqual(base(142, 1, 0, 6.5, p)[1], 75)
        self.assertGreater(base(142, 2, 0, 6.5, p)[1], 100)
        self.assertGreater(base(142, 1, 0, 7.6, p)[1], 100)

    def test_families(self):
        self.assertEqual(
            [Person(g, n).family() for g, n in ((1, 23), (1, 24), (1, 25), (1, 26), (52, 9), (34, 3), (34, 2))],
            ['甲', '乙', '甲', '甲', '甲', '乙', '外'],
        )

    def test_outside_family_leaves_original_value(self):
        q = pressure(56, 40, Power(), Person(5, 9), three=False)
        self.assertEqual(q.apply(), ('略', 1, 40))

    def test_22_5_is_neither_band(self):
        for x in (Person(), Person(34, 3)):
            u = [
                pressure(142, 40, Power(), x._replace(angle=neighbor(22.5, i)), three=True) for i in (-1, 0, 1)
            ]
            self.assertIsNotNone(u[0].x)
            self.assertIsNone(u[1].x)
            self.assertIsNotNone(u[2].x)

    def test_no_three_recalculation_at_ninety(self):
        self.assertEqual(pressure(142, 40, Power(), Person(angle=90, less=11), three=True).apply()[2], 40)

    def test_26_special_ends_at_75(self):
        p = Person(no=26, angle=75, less=2)
        a, b = [pressure(142, 40, Power(), p._replace(angle=x), three=True) for x in (neighbor(75, -1), 75)]
        self.assertEqual((a.offer, a.minus, a.apply()[2]), (0x4B656A, 0, 6))
        self.assertEqual((b.offer, b.minus, b.apply()[2]), (None, 2, 2))

    def test_special_preempts_gap(self):
        self.assertEqual(pressure(142, 40, Power(), Person(52, 26, 22.5), three=True).offer, 0x4B656A)

    def test_side_constants_are_not_the_endpoints(self):
        b = Band(5, 10, 10, 20)
        self.assertEqual(b.scale(neighbor(5, -1)), ('下', f(0.1)))
        self.assertEqual(b.scale(neighbor(10, 1)), ('上', f(0.2)))
        self.assertEqual([b.scale(x) for x in (5, 10)], [('內', 5 * f(0.01)), ('內', 10 * f(0.01))])

    def test_two_arm_recomputes_non_shot_64(self):
        a = pressure(64, 40, Power(), Person(less=2), three=False)
        self.assertEqual((a.site, a.base, a.apply()[2]), (0x49D890, 94, 45))

    def test_26_on_a_shot_can_offer_meter(self):
        q = pressure(54, 40, Power(), Person(no=26), three=False)
        self.assertEqual((q.x, q.band.low, q.offer), (65, 30, 0x4B6E07))
        self.assertEqual(q.site, 0x49D840)

    def test_other_shot_defense_reloads_non_shot_base(self):
        q = pressure(54, 40, Power(), Person(34, 3, less=20), three=False)
        self.assertEqual((q.site, q.x, q.minus, q.band.low), (0x49D890, 90, 0, 50))

    def test_angle_sixty_rejects_before_reloading(self):
        self.assertIsNone(pressure(56, 40, Power(), Person(angle=60), three=False).site)
        self.assertIsNotNone(pressure(56, 40, Power(), Person(angle=neighbor(60, -1)), three=False).site)

    def test_crossed_branch_selection_rejected(self):
        with self.assertRaises(ValueError):
            pressure(64, 10, Power(), None, three=True)

    def test_disabled_142_keeps_initial_site_but_takes_two_arm(self):
        q = rate(142, r=6.5, flag=False, first=Person(), extra=10, last=28, add14=True)
        self.assertEqual((q.site, q.modified, q.result, q.points), (0x4B7200, 47, 47, 2))

    def test_four_distinct_marks(self):
        self.assertEqual(
            [rate(142, r=6.5, near=near, bonus=bonus).mark for bonus in (0, 1) for near in (True, False)],
            [0, 1, 2, 3],
        )

    def test_bonus_repeats_slope_only_when_alone(self):
        for near in (0, 1):
            a, b = [rate(142, r=6.5, pos=5, bonus=i, near=near) for i in (1, 2)]
            self.assertEqual(a.result == b.result, not near)

    def test_mark_and_extra_require_strictly_less_than_eight(self):
        a, b = [rate(142, r=r, bonus=1, extra=7) for r in (neighbor(8, -1), 8)]
        self.assertEqual((a.mark, a.plus, b.mark, b.plus), (3, 7, 0, 0))

    def test_near_only_has_no_extra(self):
        q = rate(142, r=6.5, near=True, bonus=2, extra=7)
        self.assertEqual((q.mark, q.plus, q.reset), (2, 0, False))

    def test_unmodified_band_still_resets_catch_values(self):
        q = rate(142, r=6.5, near=True, first=Person(angle=22.5), bonus=1)
        self.assertEqual((q.base, q.mark, q.reset), (q.result, 0, True))

    def test_other_group_multipliers_follow_limit_and_plus(self):
        for k, cap in ((1, 75), (2, 77)):
            for g, y in ((None, 1), (28, 0.85), (2, 0.6)):
                v = rate(142, k=k, r=6.5, p=Power(p196=65), last=g, extra=7, add14=True)
                self.assertEqual(v.before, f(v.modified + 10))
                self.assertEqual((v.cap, v.limited, v.plus, v.result), (cap, cap, 7, f((cap + 7) * y)))

    def test_count_adjustment_follows_the_defender(self):
        q = rate(55, first=Person(less=2), gate=True, count=5)
        self.assertEqual((q.modified, q.result), (45, 22.5))

    def test_even_and_odd_comparisons_remain_separate(self):
        q = rate(64)
        self.assertEqual([q.roll(x, 0, token=123)[2] for x in (False, True)], [123, 0])

    def test_floor_does_not_change_the_base_in_the_report(self):
        q = rate(142, r=6.5, first=Person(less=10), near=True)
        self.assertLess(q.result, 0)
        self.assertEqual(q.roll(False, 0), (f(4.9), True, 10000))


def sample(xyz=(0, 1, -1), ball=(0, 2, -2)):
    return layout(clip(24, ShootOut=4), 'ShootOut', xyz, ball).sample


class Handoff(TestCase):
    def test_half_unit_shift_only_on_54_and_56(self):
        self.assertEqual([aim.measure(n, UP) for n in probe.SHOTS], [1.5, 1, 1.5, 1, 1.5, 1.5])

    def test_shifted_point_can_pass_the_center(self):
        self.assertEqual(aim.measure(56, (10.25, 0, 0)), 0.25)

    def test_goal_ignores_sample_for_choice_not_for_scale(self):
        a = aim.aim(GRID, 64, UP, UNIT, sample())
        self.assertEqual((a.source, a.index, a.width, a.xyz), (GOAL, 0, 3, (1, 1, 0.5)))
        self.assertNotEqual(a.projected, a.source)

    def test_shot_origin_is_not_ball(self):
        a = aim.aim(GRID, 56, UP, UNIT, sample())
        self.assertEqual(a.source, a.projected)
        self.assertAlmostEqual(a.source[0], 10)
        self.assertNotEqual(a.index, 0)

    def test_same_horizontal_point_not_enough_for_zero_sector(self):
        a = aim.aim(GRID, 56, UP, UNIT, sample((0, 0, -1.5)))
        self.assertEqual(a.projected[0], 10.5)
        self.assertGreater(a.index, 0)

    def test_previous_scale_changes_choice_not_next_scale(self):
        a, b = [aim.aim(GRID, 56, BASE, (1, 1, z), sample((0, 1, -1.5)), height=144) for z in (1, 0.5)]
        self.assertNotEqual(a.index, b.index)
        self.assertEqual(a.xyz, b.xyz)
        self.assertEqual(a.xyz[1], 1.25)

    def test_zero_denominator_not_guessed(self):
        with self.assertRaisesRegex(ValueError, 'denominator'):
            aim.aim(GRID, 55, UP, UNIT, sample(AXIS, AXIS))

    def test_goal_rejects_preference_draw(self):
        a = aim.aim(GRID, 55, UP, UNIT, sample())
        with self.assertRaisesRegex(ValueError, 'preference draw'):
            aim.choose_one(a, {}, 10000, 0, raw20=0)

    def test_goal_skips_air_filter(self):
        a = aim.aim(GRID, 55, UP, UNIT, sample())
        seq = [Record(index=i, tag='fail', air=bool(i)) for i in range(2)]
        self.assertEqual(aim.choose_one(a, {0: seq}, 0, 3), (None, 2, seq[1]))

    def test_shot_preference_is_separate_from_the_slot(self):
        a = aim.aim(GRID, 142, (4, 0, 0), UNIT, sample())
        seq = [Record(index=i, tag='fail', air=bool(i)) for i in range(2)]
        for area, near, key, mode in ((8, False, 3, 1), (6, False, 3, 0), (8, True, None, 0)):
            self.assertEqual(
                aim.choose_one(a, {a.index: seq}, 0, 0, area=area, near=near, raw20=23), (key, mode, seq[mode])
            )


def relative(no, t):
    q = {55: clip(32, ShootOut=10), 56: clip(32, ShootOut=11), 142: clip(25, ShootOut=9)}[no]
    return list(clock.run(no, link.notices(q, DT, transition=0), DT, t))


class Expiry(TestCase):
    def test_restart_cuts_the_next_ordinary_event(self):
        old = passes()[7, 19, 'M']
        all_steps = link.notices(old, DT)
        atoms = all_steps[16].notices
        self.assertEqual(clock.split(atoms, old.events, 0), (('Alleyoop',), ('BlockStart',)))

    def test_earlier_key_in_same_batch_is_preserved(self):
        e = clip(12, PassIn=2, Alleyoop=3, Block=4).events
        a, b = clock.split(tuple(x.name for x in e), e, 0)
        self.assertEqual((a, b), (('PassIn', 'Alleyoop'), ('Block',)))

    def test_unreviewed_cut_rejected(self):
        e = clip(12, Alleyoop=3, Block=4).events
        for atoms, t in ((('AnimEnd',), 0), (('Alleyoop', 'Alleyoop'), 0), (('Alleyoop',), 0.5)):
            with self.assertRaises(ValueError):
                clock.split(atoms, e, t)

    def test_only_142_gets_extra_time(self):
        self.assertEqual([clock.duration(n, 0) for n in probe.SHOTS], [0] * 5 + [f(0.1)])

    def test_armed_on_handoff_without_shoot_tick(self):
        frames = relative(55, 0)
        self.assertEqual((frames[0].atoms, frames[0].clock.elapsed), (('Alleyoop',), DT))
        self.assertTrue(all(x.clock.armed and x.probe is None for x in frames[:-1]))

    def test_zero_time_expires_on_shoot_not_switch(self):
        last = relative(55, 0)[-1]
        self.assertEqual((last.step, last.atoms, last.probe, last.expired), (6, ('ShootOut',), DT, True))

    def test_strict_comparison_not_ceil(self):
        self.assertEqual([relative(55, t)[-1].step for t in (neighbor(DT, -1), DT, neighbor(DT, 1))], [6, 7, 7])

    def test_same_end_tick_already_in_idle(self):
        end = relative(56, 0.736994)[-1]
        self.assertEqual((end.step, end.atoms, end.group), (17, ('AnimEnd',), 1))
        self.assertEqual(relative(56, 0.607148)[-1].group, 11)

    def test_clock_runs_past_clip(self):
        u = relative(142, 1.15309)
        self.assertEqual((u[5].probe, u[13].atoms, u[-1].step, u[-1].probe), (DT, ('AnimEnd',), 25, 1.3125))
        self.assertTrue(all(x.group == 1 for x in u[13:]))

    def test_player_and_ball_join_on_same_step(self):
        x = taps()[-1]
        trace = list(score.play(x.before, relative(55, 0), DT))
        self.assertEqual(trace[0].after, x.after)
        self.assertEqual(x.i + len(trace) - 1, 24)
        last = trace[-1]
        self.assertEqual((last.old.held, last.live.held), (0.6875, 0.6875))
        self.assertEqual(last.live.keys, Possession(2, 1, 3, 4, (2,)))
        self.assertEqual(last.after, Ball(Possession(2, 1, 2, 3)))

    def test_three_hold_freezes_at_half_a_second(self):
        x = taps(92, 13)[-1]
        trace = list(score.play(x.before, relative(142, 1.15309), DT))
        self.assertEqual(x.i + len(trace) - 1, 39)
        self.assertEqual({b.live.held for b in trace[5:]}, {0.5})
        self.assertEqual(trace[5].after.keys.state, 3)
        self.assertTrue(all(b.role == 2 for b in trace[5:]))

    def test_bad_start_refused(self):
        with self.assertRaisesRegex(ValueError, 'holding'):
            list(score.play(Ball().queue(4), relative(55, 0), DT))

    def test_assist_precedes_current_motion(self):
        for pair in ((11, 55), (11, 142), (1, 19)):
            self.assertEqual(score.cue(pair, Shot(), Ball(flag=True, held=nextafter(3, 0))), 19)

    def test_exact_three_uses_current_number(self):
        x = Ball(flag=True, held=3)
        self.assertEqual([score.cue((11, n), Shot(), x) for n in probe.SHOTS], [20] * 5 + [14])
        self.assertEqual(score.cue((1, 19), Shot(), x), 14)

    def test_flag_not_just_duration(self):
        self.assertEqual(score.cue((11, 64), Shot(), Ball()), 20)

    def test_miss_and_air_are_not_the_same_cue(self):
        self.assertEqual(
            [score.cue((11, 142), Shot(value=0), Ball(flag=True), air=x) for x in (0, 1)], [17, None]
        )


def arc(name='等五', short=False, dt=DT):
    # Two made-up BALL samples on opposite sides of the second five-unit cutoff.
    if name == '多四分一':
        n, q, b = 7, clip(17, PassOut=7), (0.022, 2, -0.4325)
    else:
        n, q, b = 8, clip(25, PassOut=6), (-0.076, 3, -0.7274)
    t = layout(q, 'PassOut', (0, 0, 0), b)
    return lob.build(
        {(24, n, 'M'): q}, {'PassOut': {(q.source, q.index): t}}, name, 'M', short, dt, lambda *_: None
    )


def recover(case='等五灌'):
    spec = board.CASES[case]
    q = clip(33, TipIn=3)
    t = layout(q, 'TipIn', (0, 0.5, -0.1), (0, 2, -0.4))
    return board.play(spec, arc(spec.name, spec.short, spec.dt), {(16, 1, 'M'): (q,)}, {(q.source, q.index): t})


class LooseBall(TestCase):
    def test_aim_in_the_direction_of_reference(self):
        t = lob.toss((2, 0, 0), (7, 0, 0), (0, 4, -0.7))
        self.assertAlmostEqual(t.aim[0], 7.597297, places=5)
        self.assertEqual(t.yaw, 49152)
        self.assertEqual((t.sampled[1], t.start[1], t.velocity[1]), (4, 1, f(7.3)))

    def test_height_of_input_not_reused_for_velocity(self):
        x, y = [lob.toss((2, 0, 0), (7, 0, 0), (0.1, h, -1)) for h in (0.5, 2.5)]
        self.assertNotEqual(x.sampled, y.sampled)
        self.assertEqual(x.pair(False), y.pair(False))

    def test_prior_scale_acts_before_start_y_override(self):
        t = lob.toss((2, 0, 0), (7, 0, 0), (0, 2, -1), prior=(1, 1, 0.5))
        self.assertEqual(t.start[:2], (2.5, 1))
        self.assertGreater(t.gap, 5)
        self.assertEqual(t.velocity[1], 6.5)

    def test_short_projection_distinct_axes(self):
        a = arc().path
        self.assertEqual(a.pair(0), (a.start, a.velocity))
        self.assertNotEqual(a.pair(0), a.pair(1))
        self.assertEqual(a.pair(1)[0][1], 1)

    def test_does_not_reuse_initial_five_as_gap(self):
        x = arc('外接')
        self.assertEqual((x.out, x.target[0] - x.sender[0]), (5, 4))
        self.assertGreater(x.path.gap, 5)
        self.assertEqual(x.path.velocity[1], 6.5)

    def test_first_d_reads_previous_b(self):
        x = arc()
        self.assertEqual((x.out, min(x.trials)), (5, 6))
        self.assertEqual([x.trials[i].ball.clock for i in (6, 13, 14)], [DT, 0.5, 0.5625])

    def test_equal_five_offer_window(self):
        self.assertEqual(arc().eligible, tuple(range(14, 26)))
        self.assertEqual(arc(short=True).eligible, tuple(range(14, 26)))

    def test_more_than_five_disjoint_windows(self):
        x = arc('多四分一')
        self.assertEqual(x.out, 6)
        self.assertEqual(x.eligible, (*range(11, 17), *range(19, 25)))
        self.assertGreater(x.trials[18].ball.point[0], x.trials[19].ball.point[0])

    def test_early_return_can_still_replace_zero(self):
        a, b = [arc().trials[i] for i in (13, 14)]
        for x in (a, b):
            self.assertEqual((x.first.ret, x.first.wrote16, x.first.direction, x.first.flag), (0, False, 1, 0))
        self.assertEqual((a.offer.value, b.offer.value), (0, 1))
        self.assertIsNone(a.offer.target)
        self.assertEqual(b.offer.target, b.ball.point)

    def offer(self, point, *, role=2, up=1, enabled=0):
        b = Read(point, 0.5, backup=1, f1348=up)
        return lob.trial(Actor((7, 0, 0), role=role), b, (2, 0, 0), enabled=enabled).offer

    def test_again_exact_height_is_out(self):
        self.assertEqual([self.offer((6, h, 0)).value for h in (2, neighbor(2, 1))], [0, 1])

    def test_opposite_point_exactly_180(self):
        a = self.offer((8.5, 2.5, 0))
        self.assertEqual((a.test.angle, a.value), (180, 0))

    def test_role_three_has_a_ceiling(self):
        a, b = [self.offer((6, 6, 0), role=r) for r in (2, 3)]
        self.assertEqual((a.value, b.value), (1, 0))
        self.assertIsNone(a.test.height)
        self.assertIsNotNone(b.test.height)

    def test_backup_one_not_enough_with_flag_off(self):
        self.assertIsNone(self.offer((6, 2.5, 0), up=0).test)
        self.assertEqual(self.offer((6, 2.5, 0), up=0, enabled=1).test.upper, 45)


class SecondPress(TestCase):
    def test_1018_clears_four_of_six_only(self):
        h = Host(1, 1, 1, 1, 1, 1, key=1, nodes=((1, 1), (2, 1)))
        r = board.reset(h)
        self.assertEqual(r[:6], (1, 0, 0, 0, 0, 1))
        self.assertEqual((r.node(1), r.node(2), r.h148), (0, 1, 1))
        self.assertEqual(accept(r, 2, 1, k=1).cause, 'H116')
        self.assertEqual(accept(r._replace(h116=0), 2, 1, k=1).cause, 'H108')

    def test_missing_sender_node_not_modeled(self):
        with self.assertRaises(ValueError):
            board.reset(Host())

    def test_1011_then_key_batch_before_first_push(self):
        z = recover()
        self.assertEqual((z.next_step, z.tip, z.reason), (15, 18, '進'))
        self.assertEqual(z.delivery, (-20, -13, -20, 21))
        self.assertEqual((z.change.old, z.change.new, z.change.set1349), ((1, 19), (16, 1), True))
        self.assertEqual((z.action.dunk, z.action.value), (1, 1))

    def test_delayed_application_loses_21_not_1011(self):
        z = recover('提早未取')
        self.assertEqual((z.reply.value, z.reason, z.action, z.tip), (1, '未取', None, 19))

    def test_locked_and_early_are_different_zeroes(self):
        early, blocked = recover('早一步'), recover('有鎖')
        self.assertEqual([x.trial.offer.value for x in (early, blocked)], [0, 1])
        for z in (early, blocked):
            self.assertEqual((z.change.new, z.change.value, z.change.set1349), ((16, 1), 0, False))
            self.assertEqual((z.action.group, z.action.ret, z.action.site), (18, 0, None))

    def test_skill_ten_allows_a_zero_zero_call(self):
        self.assertEqual(recover('早有補').action, (18, 0, 0x511E5D, 0, 0))

    def test_same_distance_not_eligible_for_twice(self):
        z = recover('外接')
        self.assertEqual((z.trial.offer.value, z.reply.value, z.reason, z.action), (1, 1, '距', None))

    def test_exact_timer_point_two_blocked(self):
        z = recover('恰二成')
        self.assertEqual((z.change.value, z.reason, z.action), (1, '秒', None))

    def test_threshold_on_both_sides(self):
        for odd, raw in ((0, 11478), (1, 21288)):
            calls = [board.second(1, r, odd=odd)[1] for r in (raw, raw + 1)]
            self.assertEqual([x.dunk for x in calls], [1 - odd, odd])
            self.assertEqual([x.value for x in calls], [1, 1])

    def test_tipped_skips_upgrade(self):
        read, action = board.second(1, 0, tipped=1)
        self.assertEqual((read, action.site, action.group), (False, None, 16))

    def test_fresh_roll_and_fresh_modulus(self):
        for name, period, low in (('等五灌', 6, 22), ('等五補', 4, 28)):
            x = recover(name).action
            self.assertEqual(
                [choose(x.dunk, 1, up=True, value=x.value, extra=i).no for i in range(period + 1)],
                [*range(low, low + period), low],
            )


class DoubleAward(TestCase):
    def test_rim_selection_does_not_require_known_origin(self):
        self.assertEqual(follow.aim(GRID, 22, BASE, 49152, UNIT, None), (None, lob.RIM, 0, 0))

    def test_other_shot_needs_origin(self):
        with self.assertRaisesRegex(ValueError, 'needs a known track'):
            follow.aim(GRID, 28, BASE, 49152, UNIT, None)

    def test_old_16_pose_moves_18_choice(self):
        z = recover('等五補')
        a = follow.aim(GRID, 28, z.change.point, 49152, z.pose.scale, (0, 0, -3))
        self.assertEqual(a.point, a.origin)
        self.assertNotEqual(a.sector, a.unit)

    def replay(self, value=1, time=0, previous=True):
        z = recover()
        choice = apply((10000, 0, 0), (10000, 0, 0), value, 1, None, 0, None, up=True)
        ticks = link.notices(clip(34, BallIn=2, ShootOut=15, SnDunk=16), DT, previous)
        return list(follow.replay_case(z, ticks, choice, time))

    def test_double_give_replaces_previous_key(self):
        series = self.replay()
        grants = [(x.f.step, x.f.award, x.mid.keys[:2]) for x in series if x.f.award]
        self.assertEqual(grants, [(1, 0x5127ED, (2, 1)), (3, 0x530078, (2, 2))])

    def test_first_queue_clears_lob_not_assist(self):
        t = self.replay()[0]
        self.assertEqual((t.mid.lob, t.after.lob, t.after.flag, t.after.held), (True, False, True, DT))

    def test_fourth_zero_skips_both_grants_and_the_release(self):
        steps = self.replay(value=0)
        self.assertFalse(any(x.f.award or x.f.shot or x.f.expired for x in steps))
        self.assertEqual(steps[-1].after.keys, Possession(1, 7, 2, 1))
        self.assertIn('SnDunk', {a for x in steps for a in x.f.atoms})

    def test_release_expiry_and_queue_same_step(self):
        x = self.replay()[-1]
        self.assertEqual((x.f.step, x.f.shot, x.f.expired, x.mid.held), (10, True, True, 0.5625))
        self.assertEqual(x.after.keys, Possession(2, 2, 2, 3))

    def test_expiry_can_wait_beyond_end(self):
        series = self.replay(time=1.25)
        self.assertEqual((series[-1].f.group, series[-1].f.step), (1, 30))
        self.assertEqual(series[-1].mid.held, 0.5625)


class IndependentSounds(TestCase):
    def test_flag_does_not_reach_either_arm(self):
        for k, n in product((1, 2), sound.NAMES):
            self.assertEqual(sound.route(k, n, flag=True), (None, False, ''))

    def test_busy_bit_checked_in_one_arm_only(self):
        self.assertEqual(sound.route(1, 20, busy=True), (0x5E4D40, True, ''))
        self.assertEqual(sound.route(2, 20, busy=True), (0x5E40B0, False, 'cv_alleyoop'))

    def test_albums_are_not_handle_names(self):
        self.assertEqual(
            [sound.route(1, i).album for i in (14, 15, 17, 19, 20)],
            ['st_cv_point', 'st_cv_goodpoint', 'st_cv_nogoal', 'st_cv_assist', 'st_cv_alleyoop'],
        )

    def test_direct_keys_in_both_directions(self):
        self.assertEqual(sound.keys('SnAlleyoop', False), ((36, 0x91C3C0),))
        self.assertEqual(sound.keys('SnAlleyoop', True), ((37, 0x91C3EC),))

    def test_unprefixed_notice_is_not_a_sound_key(self):
        with self.assertRaises(ValueError):
            sound.keys('Alleyoop')

    def test_signed_dunk_value(self):
        for v in (-1, 0, -(2**31)):
            self.assertEqual([k for k, _ in sound.keys('SnDunk', True, v)], [26, 27, 15])
        self.assertEqual([k for k, _ in sound.keys('SnDunk', False, 1)], [11, 14])
        with self.assertRaises(ValueError):
            sound.keys('SnDunk', True, 2**31)

    def test_key_fifteen_can_repeat_at_different_sites(self):
        a = sound.keys('SnDunk')[-1]
        b = sound.keys('SnParrr')[0]
        self.assertEqual((a, b), ((15, 0x91C26D), (15, 0x91C452)))

    def test_failed_rim_has_no_second_draw(self):
        self.assertEqual(sound.rim(0, False), ('R_S_DUNK_FAILED', 0x91C2EA, 0x5816A0, 0x91C341))
        self.assertEqual(sound.rim(-1, True, True), sound.rim(-1, True, False))

    def test_side_and_second_draw_are_independent(self):
        for odd, positive in product((0, 1), repeat=2):
            name, _, side, _ = sound.rim(1, positive, odd)
            self.assertEqual(name, 'R_S_DUNK_S_' + str(1 + odd))
            self.assertEqual(side, 0x581680 if positive else 0x5816A0)

    def test_v_hypotheses_only_for_the_positive_arm(self):
        cases = list(sound.dunk_cases())
        self.assertEqual(len(set(cases)), 96)
        for _, v, _, second, _, hits in cases:
            self.assertEqual((second is not None, hits is not None), (v > 0, v > 0))
