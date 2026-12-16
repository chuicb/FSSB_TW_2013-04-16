"""Small offline regression cases. The full build is exercised separately by both --check commands."""

from io import BytesIO
from pathlib import Path
from struct import pack
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest import TestCase, main
from unittest.mock import patch
from xml.etree.ElementTree import fromstring

import markup
import packets
from assets import INVERT, Scan, parse_xml, records
from catalog import item_index, skill_pack
from client import Client, exports
from dispatch import COMMON, EXTRA, Route, bits, branch, dispatchers
from formats import animation, camera
from gaps import category, inspect_frame
from peer import READ, WRITE
from peer_review import markers, slices
from wire import SEND, Send, paths


def archive_bytes(*entries):
    result = pack('<4sI16sI', b'PGFN', 2, bytes(16), len(entries))
    for name, payload in entries:
        start = len(result) + 16 + len(name) + 1
        result += pack('<4I', len(name) + 1, start, len(payload), start + len(payload))
        result += name + b'\0' + payload
    return result + pack('<4sI8s', b'ICUS', 1, bytes(8))


class ResourceChecks(TestCase):
    def test_interleaved_data_raw_names_and_empty_pack(self):
        data = archive_bytes((b'one', b'x'), (b'\x81\xff', b''))
        self.assertEqual(list(records(BytesIO(data), len(data))), [(b'one', 48, b'x'), (b'\x81\xff', 68, b'')])
        self.assertEqual(list(records(BytesIO(archive_bytes()), 44)), [])

    def test_corruption_is_not_silently_accepted(self):
        valid = archive_bytes((b'one', b'data'))
        for offset in (0, 4, 24, 28, 32, 36, 40, 47, len(valid) - 16, len(valid) - 1):
            broken = bytearray(valid)
            broken[offset] ^= 1
            with self.subTest(offset=offset), self.assertRaises(ValueError):
                list(records(BytesIO(broken), len(broken)))
        with self.assertRaises(ValueError):
            list(records(BytesIO(valid + b'x'), len(valid) + 1))

    def test_inverted_xml_and_plain_backup(self):
        doc = '<root>測試</root>'.encode('cp950')
        for name, inverted in [('a.bml', True), ('a.xml', True), ('a.xml', False), ('a.bak', False)]:
            observed, enc, root, error = parse_xml(name, doc.translate(INVERT) if inverted else doc)
            self.assertEqual((observed, enc, root.text, error), (inverted, 'cp950', '測試', ''))
        self.assertIsNone(parse_xml('bad.bml', b'<a></b>'.translate(INVERT))[2])

    def test_animation_tail_requires_matching_counts_and_eof(self):
        # Synthetic empty skeleton, one clip with one track and two keys.
        main_part = b'SAMF\2\0\0\0' + bytes(65 + 8 + 65 + 4) + pack('<I', 1)
        main_part += bytes(65 + 4 + 8 + 65 + 5 + 4 * 65) + pack('<III', 0, 1, 2) + bytes(2 * 32)
        tail = bytes(65 + 4 + 4) + pack('<IIII', 1, 0, 1, 2) + bytes(2 * 52 + 28)
        self.assertEqual(animation(main_part), (0, [(b'', 0, 1, 2)], False))
        self.assertEqual(animation(main_part + tail), (0, [(b'', 0, 1, 2)], True))
        with self.assertRaises(ValueError):
            animation(main_part + tail[:-1])
        with self.assertRaisesRegex(ValueError, 'tail tracks'):
            animation(main_part + tail[:81] + pack('<I', 0) + tail[85:])

    def test_markup_control_preserves_values_and_child_order(self):
        a = fromstring('<r> <x a="1" b="2"> 0.4 </x> <y/> </r>')
        b = fromstring('<r><x b="2" a="1">0.4</x><y/></r>')
        self.assertEqual(markup.tree_key(a), markup.tree_key(b))
        b[0].text = '0.7'
        self.assertNotEqual(markup.tree_key(a), markup.tree_key(b))
        self.assertEqual(markup.tree_key(a, True), markup.tree_key(b, True))
        b[:] = reversed(b[:])
        self.assertNotEqual(markup.tree_key(a, True), markup.tree_key(b, True))

    def test_hypothetical_tag_edit_requires_both_siblings(self):
        prefix = b'<root>'.ljust(1019)
        item = prefix + b'<objet>' + b'<texture>i2216173.png</texture>' * 5 + b'</object></root>'
        trial = item.replace(b'<objet>', b'<object>')
        inputs = {markup.FACE: b'dalone="no"?>\r\n<root></root>', markup.ITEM: item}
        for i, key in enumerate(markup.SIBLINGS, 1):
            inputs[key] = trial.replace(b'3.png', f'{i}.png'.encode())
        self.assertEqual(markup.item_probe(inputs), {markup.FACE: b'<root></root>', markup.ITEM: trial})
        self.assertEqual(inputs[markup.ITEM], item)
        sc = Scan(lambda *_: None)
        sc.markup('item50', 'i2216173.bml', item.translate(INVERT))
        self.assertIn(markup.ITEM, sc.bad)
        self.assertFalse(sc.refs or sc.items)
        inputs[markup.SIBLINGS[1]] += b' '
        with self.assertRaisesRegex(ValueError, 'not corroborated'):
            markup.item_probe(inputs)

    def test_fragment_compares_events_and_keys_not_just_counts(self):
        # One bone-less clip; the track block has one key. Bytes after NUL
        # in name fields may differ. The second block has zero tracks.
        head = b'SAMF\2\0\0\0' + bytes(65 + 8)
        clip = bytes(65 + 4) + pack('<I', 1) + bytes(65 + 4 + 8 + 65 + 5 + 4 * 65)
        clip += pack('<II', 1, 123) + b'event\0'.ljust(65, b' ') + pack('<II', 1, 1) + bytes(32)
        tail = bytes(65 + 4 + 4) + pack('<III', 1, 0, 0) + bytes(28)
        probe = bytes(40) + clip.replace(b'event\0 ', b'event\0!') + tail
        self.assertEqual(markup.fragment(head + clip, probe)[-1], [(0, 1, 1, 0, 0)])
        with self.assertRaisesRegex(ValueError, 'tail tracks'):
            animation(head + clip + tail)
        for bad in (probe.replace(b'event', b'Event'), probe[: -len(tail) - 1] + b'X' + tail, probe + b'x'):
            with self.assertRaises(ValueError):
                markup.fragment(head + clip, bad)

    def test_camera_repeated_index_and_finite_values(self):
        block = b'data {\nindex 0\nname test\nsample 1 2 3 4 5 6 7\n}\n'
        data = b';Camera\texport data\nframe_count 1\ncamera_count 2\n' + block * 2 + b'eof\n'
        self.assertEqual(camera(data), (1, 2))
        with self.assertRaisesRegex(ValueError, 'sample'):
            camera(data.replace(b'6 7', b'6 nan'))

    def test_limited_rewrites_and_basename_only(self):
        sc = Scan(lambda *_: None)
        sc.entries.add('effect/f.bml')
        sc.byname['f.bml'].add('effect')
        sc.add_ref('effect/a.bml', 'effect.file', 'f.xml')
        sc.add_ref('effect/a.bml', 'other.file', 'f.xml')
        sc.add_ref('ui/a.bml', 'ui.file', 'f.bml')
        totals, gaps = sc.resolve()
        self.assertEqual(totals['effect.file'], {'轉 bml': 1})
        self.assertEqual(totals['other.file'], {'未見': 1})
        self.assertEqual(totals['ui.file'], {'異包同名': 1})
        self.assertEqual(len(gaps), 2)

    def test_item_tail_fallback_does_not_erase_duplicates_or_blank_pak(self):
        items = {}

        def collect(name, code, *fields):
            items[code] = fields

        sc = Scan(collect)
        sc.txt['itemshop.txt'] = [
            ('2115051', '72', ' 甲 ', ''),
            ('2115051', '73', '', ''),
            ('2115053', '', '', ''),
        ]
        sc.ids['item']['2115052'].add('item72')
        sc.ids['icon']['2115052'].add('icon72')
        sc.ids['icon']['2000000'].add('icon2')
        item_index(sc)
        self.assertEqual(items['2115052'][:6], ('尾1', '2,3', '72,73', '72', '72', '△△'))
        self.assertEqual(items['2115052'][-1], '甲；–')
        self.assertEqual(items['2115053'][5], '??')
        self.assertEqual(items['2000000'][:3], ('預設', '–', '2'))

    def test_skill_thresholds(self):
        self.assertEqual([skill_pack(2, 40, f) for f in (False, True)], ['skill', 'skill2'])
        for kind, n in ((2, 52), (3, 76)):
            self.assertEqual(skill_pack(kind, n - 1, False), 'skill2')
            self.assertEqual(skill_pack(kind, n, False), 'skill3')


class IndexChecks(TestCase):
    def test_prototypes_do_not_belong_to_the_last_function(self):
        c = Client.__new__(Client)
        c.lines = ['', 'prototype', 'first', 'body', 'second']
        c.starts, c.fns = [2, 4], [0x401050, 0x401060]
        for n in (-1, 0, 1, len(c.lines)):
            with self.subTest(n=n), self.assertRaisesRegex(ValueError, 'outside indexed functions'):
                c.fn(n)
        self.assertEqual([c.fn(n) for n in (2, 3, 4)], [0x401050, 0x401050, 0x401060])

    def test_dispatcher_depends_on_calls_not_listing_span(self):
        names = ('Mission', 'Empty', 'Relay', 'Other')
        layers = ['CInterfaceLayer_' + n for n in names]
        slots = {s: 1000 * (i + 1) for i, s in enumerate(layers)}
        code = {
            1: [(10, 'call', hex(EXTRA)), (11, 'call', hex(COMMON))],
            2: [(12, 'ret', '0xc')],
            3: [(13, 'call', hex(EXTRA))],
            4: [(14, 'call', 'eax')],
        }
        c = SimpleNamespace(
            vt=slots,
            u32={vt + 172: i for i, vt in enumerate(slots.values(), 1)}.__getitem__,
            sigs=dict(enumerate(layers, 1)),
            line={1: 1, 2: 9, 3: 29, 4: 49},
            stops={1: 9, 2: 29, 3: 49, 4: 57},
            asm=code.__getitem__,
        )
        self.assertEqual(list(dispatchers(c))[5:], [(1, 'Mission', layers[0]), (4, 'Other', layers[3])])

    def test_unsigned_rebased_switch_does_not_include_wrapped_ids(self):
        self.assertEqual(list(bits(branch('jbe', 6000, 2))), [6000, 6001, 6002])
        self.assertEqual(list(bits(branch('je', 39999, 1))), [40000])

    def test_exclusive_writes_are_not_summed(self):
        # Two arms writing 1 or 4 bytes; the same final 15 bytes in both.
        code = [
            (0, 'je', '3'),
            (1, 'mov', ''),
            (2, 'jmp', '4'),
            (3, 'mov', ''),
            (4, 'mov', ''),
            (5, 'call', ''),
        ]
        args = (code, 0, 5, [1, 3, 4], [1, 4, 15])
        self.assertEqual(paths(*args), {(1, 15), (4, 15)})
        self.assertEqual(paths(*args, forced={0: True}), {(4, 15)})
        code[2] = (2, 'jmp', '1')
        self.assertFalse(paths(*args))

    def test_only_receive_selectors_can_be_missing_read_evidence(self):
        outgoing = [Send(1, 2, SEND, 4001, '4,4', 8)]
        incoming = [Route(i, 'Common', 3, 4, 5, 1) for i in (1004, 1302)]
        with patch.object(packets, 'publish') as publish:
            packets.opcode_report(outgoing, incoming, {1004}, [], True)
        lines = publish.call_args.args[1]
        self.assertIn('1302。', lines)
        self.assertNotIn('4001、', '\n'.join(lines))

    def test_selector_slot_is_not_a_payload_reference(self):
        code = [
            (1, 'push', 'ebp'),
            (2, 'mov', 'ebp, esp'),
            (3, 'cmp', 'dword ptr [ebp + 8], 1'),
            (4, 'pop', 'ebp'),
            (5, 'ret', '0xc'),
        ]
        sig = 'int __thiscall action(int this, int a2, int a3, int a4)'
        lines = ['', sig, '{', '  return a2; // a3 and a4 are not used', '}']
        c = SimpleNamespace(
            asm=lambda _: code, sigs={1: sig}, line={1: 1}, body=lambda _: lines[1:], lines=lines
        )
        frame = inspect_frame(c, 1, 2)
        self.assertEqual((frame.kind, frame.data, frame.size, frame.cleanup), ('未見取用', (), (), 12))
        lines[3] = '  return a3;'
        with self.assertRaisesRegex(ValueError, 'C/PE disagreement'):
            inspect_frame(c, 1, 2)
        lines[3] = '  return a2;'
        code[2] = (3, 'mov', 'eax, dword ptr [ebp + 0x10]')
        with self.assertRaisesRegex(ValueError, 'C/PE disagreement'):
            inspect_frame(c, 1, 2)
        code[-1] = (5, 'ret', '8')
        with self.assertRaisesRegex(ValueError, 'frame'):
            inspect_frame(c, 1, 2)

    def test_empty_scope_does_not_override_active_scope(self):
        self.assertEqual(category({'空實作', '未見取用', '轉 UI62'}), '未見取用')
        self.assertEqual(category({'回傳指標', '未見取用'}), '回傳指標')
        self.assertEqual(category({'轉 UI62', '轉 UI76 / TournamentAlt'}), '只見轉派')

    def test_peer_mode_splits_relay_reader_from_writer(self):
        code = [
            (0, 'call', '0xc6f3e0'),
            (1, 'call', '0xc6f0e0'),
            (2, 'call', '0xc6f680'),
            (3, 'cmp', 'dword ptr [0x11b6a68], 0'),
            (4, 'je', '8'),
            (5, 'call', '0xc6f140'),
            (6, 'call', '0xc6f5c0'),
            (7, 'jmp', '10'),
            (8, 'call', '0xc6f2c0'),
            (9, 'call', '0xc6f880'),
            (10, 'call', '0xa57890'),
            (11, 'ret', '4'),
        ]
        client = SimpleNamespace(asm=lambda _: code)
        self.assertEqual(
            slices(client, 1, True), [('6A68 關', 0, 10, ('b', 'f')), ('6A68 開', 0, 10, ('b', 'w'))]
        )
        code[5] = (5, 'nop', '')
        self.assertEqual(slices(client, 1, False)[1], ('6A68 開', 0, 11, ('b',)))
        code[7] = (7, 'jmp', '1')
        with self.assertRaisesRegex(ValueError, 'peer slice'):
            slices(client, 1, True)

    def test_peer_raw_width_needs_an_explicit_argument(self):
        code = [(0, 'push', '0xf'), (1, 'push', 'eax'), (2, 'call', '0xc6f530')]
        self.assertEqual(markers(code, WRITE), {2: 'raw15'})
        self.assertFalse(markers(code, READ))
        code[0] = (0, 'push', '0xe')
        with self.assertRaisesRegex(ValueError, 'raw width'):
            markers(code, WRITE)

    def test_failed_export_preserves_previous_data(self):
        with TemporaryDirectory() as tmp, patch('client.ROOT', Path(tmp)):
            with exports(True, {'case': 'id length'}) as emit:
                emit('case', 1, 0)
            with self.assertRaises(ValueError), exports(True, {'case': 'id length'}) as emit:
                emit('case', 2, 4)
                raise ValueError('mismatch')
            self.assertEqual((Path(tmp) / '.cache/audit/case.tsv').read_bytes(), b'id\tlength\n1\t0\n')


if __name__ == '__main__':
    main()
