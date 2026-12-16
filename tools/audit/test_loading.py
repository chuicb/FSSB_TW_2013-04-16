"""Small counterexamples for the load-rule supplements. No client or PAK files required."""

from collections import Counter
from struct import pack
from unittest import TestCase
from xml.etree.ElementTree import fromstring

import audio
import formats
import outfits
import stages
from assets import INVERT, Scan
from catalog import item_index


class ItemChecks(TestCase):
    def test_selection_excludes_ambiguous_and_wrong_pack_copies(self):
        sc = Scan(lambda *_: None)
        sc.txt['itemshop.txt'] = [('101', '2', '', ''), ('111', '2', '', ''), ('111', '3', '', '')]
        for group in ('item', 'icon'):
            for code in ('102', '111'):
                sc.ids[group][code].update([group + '2', group + '3'])
        sc.ids['icon']['101'].add('icon2')
        sc.ids['item']['101'].add('item3')
        _, counts = item_index(sc)
        self.assertEqual(counts['✓✓'], 2)
        self.assertEqual(sc.selected_items, {'102': ('尾1', 'item2/i102.bml')})

    def test_raw_literal_is_side_evidence_and_never_an_alias(self):
        rows = []
        sc = Scan(lambda *args: rows.append(args))
        name = b'Cap\xa1\xaf.smd'
        xml = (
            b'<root><channel>1</channel><character type="4"><object><type>normal</type>'
            b'<mesh>Res\\' + name + b'</mesh></object></character></root>'
        )
        sc.markup('item', 'i101.bml', xml.translate(INVERT))
        original = sc.refs.copy()
        (key,) = original
        sc.raw_names['other', name.lower()] = ('other/cap', 9)
        self.assertFalse(outfits.byte_matches(sc)[0])
        sc.raw_names['res', name.lower()] = ('res/cap', 12)
        matched, _ = outfits.byte_matches(sc)
        self.assertEqual(matched[key], 'res/cap')
        outcomes, _, _ = outfits.object_index(sc, matched, {key[0]})
        branches, c, _ = outcomes[key[0]]
        self.assertEqual((branches, c), ([('4', '原名')], {'原名': 1}))
        self.assertEqual(outfits.diagnosis(branches), '各分支均有缺口')
        self.assertEqual(outfits.diagnosis(branches, accept_raw=True), '列出分支均命中')
        self.assertEqual(sc.refs, original)
        self.assertEqual(sc.resolve()[0]['item.mesh'], {'未見': 1})
        with self.assertRaisesRegex(ValueError, 'literal bytes'):
            outfits.literal_name(b'<mesh>&#65290;.smd</mesh>', 'cp950', '＊.smd', 'res/＊.smd')

    def test_empty_omitted_and_repeated_character_nodes_are_preserved(self):
        rows = []
        sc = Scan(lambda *args: rows.append(args))
        xml = (
            b'<root><channel>2</channel><character type="2"><object><type>uskin</type>'
            b'<texture>Res\\Face.png</texture></object></character>'
            b'<character type="2"><object><type>normal</type><mesh/></object></character></root>'
        )
        sc.markup('item', 'i11.bml', xml.translate(INVERT))
        sc.entries.add('res/face.png')
        results, _, fields = outfits.object_index(sc, {}, set())
        states = results['item/i11.bml'][0]
        self.assertEqual(states, [('2', '齊'), ('2', '空')])
        self.assertEqual(outfits.diagnosis(states), '重複 type')
        self.assertEqual(fields, {('mesh', '省略'): 1, ('mesh', '空值'): 1, ('texture', '省略'): 1})
        self.assertEqual([r[5:8] for r in rows], [(0, '2', 0), (1, '2', 0)])
        self.assertEqual(rows[0][-4:], ('', '省略', 'res/face.png', '命中'))
        self.assertEqual(rows[1][-4:], ('', '空值', '', '省略'))

    def test_different_reasons_for_no_complete_branch(self):
        self.assertEqual(outfits.diagnosis(None), 'XML!')
        self.assertEqual(outfits.diagnosis([]), '無 character')
        self.assertEqual(outfits.diagnosis([('4', '空')]), '全無路徑')
        self.assertEqual(outfits.diagnosis([('4', '空'), ('5', '齊')]), '部分無路徑')
        self.assertEqual(outfits.diagnosis([('1', '缺'), ('5', '齊')]), '部分分支有缺口')
        self.assertEqual(outfits.branch_state(Counter({'命中': 2, '原名': 1, '異包同名': 1})), '缺')
        # A forward slash is valid for B36000, not the item path helpers.
        with self.assertRaisesRegex(ValueError, 'item path'):
            outfits.path_key('res/face.png')

    def test_copy_summary_compares_slot_order_and_contents_not_just_paths(self):
        sc = Scan(lambda *_: None)
        a, b = 'item/i1.bml', 'item2/i1.bml'
        sc.items = {k: ('1', '1', 2) for k in (a, b)}
        part = outfits.Part('uskin', None, 'res\\x.png')
        other = outfits.Part('fskin', None, 'res\\y.png')
        copy = part._replace(texture='res2\\x.png')
        sc.characters = {a: [('1', (part, other))], b: [('1', (copy, other))]}
        sc.digests = {'res/x.png': 'X', 'res2/x.png': 'X', 'res/y.png': 'Y'}
        self.assertEqual(outfits.copy_summary(sc, a), outfits.copy_summary(sc, b))
        sc.characters[b] = [('1', (other, copy))]
        self.assertNotEqual(outfits.copy_summary(sc, a), outfits.copy_summary(sc, b))
        sc.characters[b] = [('1', (copy, other))]
        del sc.digests['res2/x.png']
        self.assertNotEqual(outfits.copy_summary(sc, a), outfits.copy_summary(sc, b))


class StageChecks(TestCase):
    def test_geometry_id_is_not_the_record_number_or_the_second_name(self):
        def string(s):
            return pack('<I', len(s) + 1) + s + b'\0'

        data = b'NeoStage\0\0' + pack('<I', 5) + bytes(48) + pack('<II', 1, 1)
        data += string(b'older\\a.smd') + bytes(84) + pack('<I', 88)
        data += string(b'b.smd \t') + bytes(4) + string(b'older/b.sap') + bytes(12 + 5 * 4)
        (record,) = formats.stage(data)[0]
        self.assertEqual((record.offset, record.object_id, record.kind), (66, 88, 1))
        self.assertEqual(record.name, b'older\\a.smd')
        self.assertEqual(record.refs, (b'b.smd \t', b'', b'older/b.sap'))
        for bad in [data[:-1], data + b'\0', data.replace(b'a.smd\0', b'a.smd!')]:
            with self.assertRaises(ValueError):
                formats.stage(bad)

    def test_stage_resolution_compares_both_contents_and_keeps_absences(self):
        digests = {'here/a.smd': 'A', 'other/a.smd': 'B', 'copy/a.smd': 'A', 'other/z.smd': 'C'}
        for value, expected in [
            (b'HeRe/A.SMD', '同路徑'),
            (b'other\\a.smd', '跨包異內容'),
            (b'copy/A.SMD', '跨包同內容'),
            (b'\xb8\\nested/A.SMD', '僅場地包'),
            (b'Other/z.smd', '僅原路徑'),
            (b'not.smd', '皆缺'),
        ]:
            with self.subTest(value=value):
                self.assertEqual(stages.resolve('here', value, digests).result, expected)
        # Preserve spaces in the lookup name. Only the +112 comparison trims them.
        self.assertEqual(stages.resolve('here', b'a.smd ', digests).result, '皆缺')

    def test_bone_names_ignore_padding_but_not_order_or_multiplicity(self):
        def read(stride, pad):
            data = (
                bytes(65)
                + pack('<I', 1)
                + b'first\0'.ljust(65, pad)
                + b'second\0'.ljust(65, pad)
                + bytes(stride - 130)
            )
            c, names = formats.Cursor(data), []
            self.assertEqual(formats.skeleton(c, stride, names), 1)
            c.end()
            return names

        a, b = read(186, b'\0'), read(174, b'!')
        self.assertEqual(stages.skeleton_overlap(a, b), (1, 1, 1, '同序'))
        alt = [(b'first', b'other')]
        self.assertEqual(stages.skeleton_overlap(a, alt)[-1], '無交集')
        self.assertEqual(stages.skeleton_overlap(a + alt, alt + b)[-1], '異序')
        self.assertEqual(stages.skeleton_overlap(a + alt, b)[-1], '動畫子集')
        self.assertEqual(stages.skeleton_overlap(a + alt, b + b), (2, 2, 1, '部分'))


class AudioChecks(TestCase):
    def test_riff_sizes_padding_and_pcm_alignment(self):
        def riff(delta=0, samples=bytes(4)):
            fmt = pack('<4sIHHIIHH', b'fmt ', 16, 1, 1, 44100, 88200, 2, 16)
            chunks = b'WAVEJUNK\1\0\0\0A\0' + fmt + b'data' + pack('<I', len(samples)) + samples
            return b'RIFF' + pack('<I', len(chunks) + delta) + chunks

        self.assertEqual(formats.wave(riff()), formats.Audio('PCM', 44100, 1, 4, 16, 0))
        self.assertEqual(formats.wave(riff(8)).riff_delta, 8)
        for data in (
            riff(1),
            riff()[:-1],
            riff().replace(b'data\4', b'data\6'),
            riff(samples=b'abc'),
            riff().replace(b'fmt ', b'JUNK'),
            riff().replace(b'data', b'fmt '),
        ):
            with self.assertRaises(ValueError):
                formats.wave(data)

    def test_mpeg_steps_through_variable_frames_between_both_tags(self):
        # 128 kbps, then 160 kbps with a padding byte. Not audio samples.
        frames = b'\xff\xfb\x90\xc0' + bytes(413) + b'\xff\xfb\xa2\xc0' + bytes(519)
        v2 = b'ID3\3\0\0\0\0\1\1' + bytes(129)
        v1 = b'TAG' + bytes(125)
        result = formats.mpeg(v2 + frames + v1)
        self.assertEqual((result.frames, result.data_bytes, result.hz, result.channels), (2, 940, 44100, 1))
        self.assertEqual((result.id3v2, result.id3v1, result.bitrates), (139, 128, '128,160'))
        self.assertEqual(formats.mpeg(frames).id3v2, 0)
        for data in (
            v2 + v1,
            frames[:-1],
            frames + b'!',
            v2[:9] + b'\x80' + v2[10:] + frames,
            frames.replace(b'\xa2', b'\xf2'),
            frames.replace(b'\x90', b'\x9c'),
            frames[:417] + b'XX' + frames[419:],
            frames.replace(b'\xa2\xc0', b'\xa2\0'),
        ):
            with self.assertRaises(ValueError):
                formats.mpeg(data)

    def test_album_key_is_exact_and_track_is_not_position(self):
        rows = []
        sc = Scan(lambda *args: rows.append(args))
        sc.sound_markup[audio.SOUND] = fromstring(
            '<root><sound album="One"><file track="2">x.wav</file><file track="2">x.wav</file></sound>'
            '<sound album="One"><file track="1">x.mp3</file></sound>'
            '<sound album=" One"><file track="1">x.wav</file></sound></root>'
        )
        sc.sound_markup[audio.BGM] = fromstring(
            '<root><a><file>sound/x.wav</file></a><b><file>sound/y.wav</file></b><a><file>sound/z.wav</file></a></root>'
        )
        sc.audio_files = {'sound/x.wav': object()}
        sc.audio_paths = []
        sc.album_calls = [(10, 5, 'One'), (21, 16, 'one'), (30, 25, ' One'), (33, '', '')]
        refs = list(audio.references(sc))
        self.assertEqual([r.ordinal for r in refs], [0, 1, 0, 0, 0, 0, 1])
        self.assertEqual(refs[0].track, refs[1].track)
        self.assertEqual(audio.alternate(refs[2].target, sc.audio_files), 'sound/x.wav')
        audio.albums(sc, refs)
        self.assertEqual(
            [r[4:] for r in rows], [('0,1', '全中', '全缺'), ('', '', ''), ('2', '全中', '全中'), ('', '', '')]
        )

    def test_c_string_linkage_is_local_and_matches_the_variable(self):
        lines = [
            '',
            r'AIL_quick_load("sound\\ABC.wav");',
            r'other("sound\\%s.wav");',
            'sub_42FF80((size_t *)&v9, "First");',
            'sub_560270(v1, v9, v2);',
            'sub_42FF80(v20, "Different");',
            'sub_560270(v1, v2, v3);',
            'sub_42FF80(v9, "Not literal now");',
            'sub_42FF80(v9, text);',
            'sub_560270(v1, v9, v2);',
            'sub_42FF80(v9, "Before boundary");',
            '//----- (00553000)',
            'sub_560270(v1, v9, v2);',
            'sub_42FF80(v4, (size_t *)"Multiline");',
            'sub_560270(',
            ' v3,',
            ' (void *)v4[0], v10);',
        ]
        paths, calls = audio.source_evidence(lines)
        self.assertEqual([p.target for p in paths], ['sound/abc.wav'])
        self.assertEqual(
            calls, [(4, 3, 'First'), (6, '', ''), (9, '', ''), (12, '', ''), (14, 13, 'Multiline')]
        )
