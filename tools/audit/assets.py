"""Scan the local client, including the split ZIP. No game data is written back."""

from __future__ import annotations

import argparse
import re
import shutil
import struct
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from contextlib import contextmanager
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryFile
from zipfile import ZipFile

import audio
import formats
import markup
import origins
import outfits
import stages
from catalog import catalog
from client import ROOT, counts, exports, publish, require, row, source, table

INVERT = bytes(range(255, -1, -1))
PNG = b'\x89PNG\r\n\x1a\n'
XML = {'.bml', '.bml_old', '.xml', '.bak'}
GAME_CONFIG_PACKS = {
    'animation_list',
    'camera',
    'episode',
    'simulator',
    'specialcharacter_info',
    'ui_singleplay_npc',
}
PACK_FAMILY = re.compile(r'(icon|item|res|sap|stage|skill)\d*')
ENDING = re.compile(
    r'\.(?:lub|smd|sap|png|jpg|bmp|dds|tga|wav|mp3|cam|nsf|occ|ev2|ppi|pps|xml|bml|vs|ps)$', re.IGNORECASE
)


def text(raw):
    # Don't merge unclassified non-ASCII bytes using a replacement character.
    return raw.decode('ascii', errors='backslashreplace')


def family(pack):
    m = PACK_FAMILY.fullmatch(pack)
    if pack.startswith('sap_'):
        return 'sap'
    return m[1] if m else 'ui' if pack.startswith('ui_') else pack


@contextmanager
def archive():
    """Only read the one expected member. Never use a filename from the ZIP as a path."""
    with TemporaryFile() as joined, TemporaryFile() as pak:
        parts = []
        for i in range(1, 4):
            part = ROOT / f'res.zip.{i:03}'
            digest = sha256()
            with part.open('rb') as stream:
                while block := stream.read(1 << 20):
                    joined.write(block)
                    digest.update(block)
            parts.append((part.name, part.stat().st_size, digest.hexdigest()))
        with ZipFile(joined) as z:
            require(z.namelist() == ['res.pak'], 'unexpected split ZIP members')
            info = z.getinfo('res.pak')
            require(info.file_size < 400_000_000, 'unexpected ZIP size')
            with z.open(info) as f:
                shutil.copyfileobj(f, pak, length=1 << 20)  # EOF also verifies the member CRC
            require(pak.tell() == info.file_size, 'ZIP size')
        pak.seek(0)
        yield pak, parts, info.CRC


def records(f, size):
    require(size >= 44, 'PAK too short')
    sig, version, reserved, n = struct.unpack('<4sI16sI', f.read(28))
    require((sig, version, reserved) == (b'PGFN', 2, bytes(16)), 'PAK v2 header')
    for i in range(n):
        offset = f.tell()
        require(offset + 16 <= size - 16, f'entry {i} truncated index')
        length, start, count, end = struct.unpack('<4I', f.read(16))
        require(1 < length <= 4096 and start == offset + 16 + length, f'entry {i} name/offset')
        require(start + count == end <= size - 16, f'entry {i} bounds')
        label = f.read(length)
        require(label.endswith(b'\0') and b'\0' not in label[:-1], f'entry {i} name')
        data = f.read(count)
        require(f.tell() == end, f'entry {i} short payload')
        yield label[:-1], start, data
    require(f.read(17) == b'ICUS\1' + bytes(11) and f.tell() == size, 'footer / EOF')


def parse_xml(name, data):
    invert = name.endswith(('.bml', '.bml_old')) or data[:1] == b'\xc3'
    decoded = data.translate(INVERT) if invert else data
    # Decode strictly. Codec choice is NOT a claim about the client machine's ACP.
    for encoding in ('ascii', 'cp950', 'cp949', 'gbk'):
        try:
            s = decoded.decode(encoding)
            break
        except UnicodeDecodeError:
            continue
    else:
        return invert, 'binary', None, '無法嚴格解碼'
    require('<!DOCTYPE' not in s.upper(), 'unexpected DTD')
    try:
        return invert, encoding, ET.fromstring(s), ''
    except ET.ParseError as e:
        return invert, encoding, None, str(e)


def reference(src, tag, value, default=None):
    # Normalize real separators before escaping non-ASCII stage paths.
    v = text(value.replace(b'\\', b'/')) if isinstance(value, bytes) else value.replace('\\', '/')
    v = v.strip().lower().removeprefix('./')
    if not v or not ENDING.search(v):
        return
    if v.endswith(('.wav', '.mp3')):
        tag, default = 'sound', 'sound'
    if '/' not in v:
        v = (default or src.split('/')[0]) + '/' + v
    return src, tag, v


def text_index(contents):
    # Preserve physical CRLF line numbers even when there are blank records.
    result = defaultdict(list)
    for i, line in enumerate(contents.split('\r\n'), 1):
        key, _, value = line.partition('\t')
        result[key].append((i, value.strip()))
    return result


class Scan:
    def __init__(self, output, *, gameplay=False):
        self.export = output
        self.packs = {}
        self.entries = set()
        self.digests = {}
        self.raw_names = {}
        self.encoded = {}
        self.byname = defaultdict(set)
        self.content = Counter()
        self.ext = Counter()
        self.sizes = Counter()
        self.stats = Counter()
        self.roots = Counter()
        self.enc = Counter()
        self.bad = {}
        self.witnesses = {}
        self.effects = []
        self.ids = defaultdict(lambda: defaultdict(set))
        self.items = {}
        self.selected_items = {}
        self.characters = {}
        self.txt = {}
        self.refs = Counter()
        self.stages = []
        self.geometry = {}
        self.mesh_headers = {} if gameplay else None
        self.bone_names = {}
        self.rim_clips = {}
        self.rim_calls = defaultdict(list)
        self.images = {}
        self.alpha = {}
        self.interfaces = {}
        self.ui_config = {}
        self.strings = {}
        self.sound_markup = {}
        self.audio_files = {}
        self.stage_markup = {}
        self.game_config = {}
        self.timelines = {} if gameplay else None
        self.origins = {}
        self.dive_tracks = {}
        self.steal_tracks = {}
        self.board_tracks = {}
        self.block_tracks = {}
        self.drive_tracks = {name: {} for name in ('Block', 'BlockStart')}
        self.alley_tracks = {name: {} for name in ('PassOut', 'PassIn', 'Alleyoop', 'AniEnd')}
        self.track_gaps = {}
        self.anim = []
        self.loose = set()
        self.kinds = Counter()
        self.names = []
        self.signature = Counter()
        self.cameras = []
        self.camera_paths = {}
        self.camera_inverted = {}
        self.loose_summary = defaultdict(Counter)
        self.line_breaks = {}
        self.skin = Counter()
        self.channel = Counter()
        self.pngs = Counter()
        self.bones = Counter()
        self.surfaces = Counter()
        self.flags = Counter()
        self.tables = []
        self.types = Counter()
        self.extras = []
        self.maxlen = 0
        self.actors = {}
        self.motions = defaultdict(list)
        self.labels = Counter()
        self.shortcuts = Counter()
        self.xml_keys = Counter()

    def add_ref(self, src, tag, value, default=None):
        key = reference(src, tag, value, default)
        if key is None:
            return
        self.refs[key] += 1
        return key

    def markup(self, pack, name, payload):
        src = pack + '/' + name
        invert, enc, root, error = parse_xml(name, payload)
        self.enc[Path(name).suffix, invert, enc] += 1
        if error:
            self.bad[src] = (len(payload), error)
            return
        self.roots[root.tag] += 1
        group = family(pack)
        if root.tag == 'interface':
            self.interfaces[src] = root
        if src in {
            'ui_login/skin.bml',
            'ui_map/mapinfo.bml',
            'ui_map/vslobbymapinfo.bml',
            'specialcharacter_info/teamstring.bml',
            'specialcharacter_info/groupstring.bml',
        }:
            self.ui_config[src] = root
        if self.timelines is not None and (
            pack in GAME_CONFIG_PACKS
            or src in {'script/char_type_anim.bml', 'script/logicedit.bml', 'script/character.bml'}
        ):
            self.game_config[src] = root
            if pack == 'camera':
                self.camera_inverted[src] = invert
        if src == 'effect/effectlist.bml':
            self.effects = [(t.findtext('key'), t.findtext('file')) for t in root.findall('effect')]
        if pack == 'specialcharacter_info':
            self.actors[name] = [
                (e.findtext('FaceID') or e.findtext('Face'), e.findtext('CharacterName'))
                for e in root.iter('Character')
            ]
            for e in root.iter('Character'):
                if name == 'charactermotion.bml':
                    self.motions[e.findtext('Face')].append(
                        (e.findtext('Type'), e.findtext('MotionName') or '')
                    )
        if group == 'stage' and name.endswith(('.bml', '.xml')):
            self.stage_markup[src] = (payload.translate(INVERT) if invert else payload, root)
        if pack == 'sound':
            self.sound_markup[src] = root
        if group == 'item':
            if self.timelines is not None:
                require(root.tag == 'root' and len(root.findall('channel')) == 1, f'{src}: /root/channel')
            self.characters[src] = outfits.characters(root)
            channel = (root.findtext('channel') or '').strip()
            self.channel[channel] += 1
            chars = [t.get('type', '') for t in root.findall('character')]
            self.skin.update(chars)
            types = [t.text.strip() for t in root.iter('type') if t.text]
            self.types.update(types)
            self.items[src] = (channel, ''.join(sorted(set(chars))), len(types))
        defaults = {elem: li.get('name', pack).lower() for li in root.iter('filelist') for elem in li}
        if src == 'animation_list/npc_amin_list.bml':  # L320407,320431
            defaults.update(dict.fromkeys(root.iter('files'), 'sap_npc'))
        self.xml_keys.update((group, t.tag) for t in root)
        for t in root.iter():
            if not t.text or not ENDING.search(t.text.strip()):
                continue
            key = self.add_ref(src, group + '.' + t.tag, t.text, defaults.get(t))
            if not t.text.isascii():
                # Side evidence only: never rewrite the original decoded reference key.
                plain = payload.translate(INVERT) if invert else payload
                leaf = outfits.literal_name(plain, enc, t.text, key[2])
                require(self.encoded.setdefault(key, (enc, leaf)) == (enc, leaf), f'byte name: {key}')

    def tabular(self, pack, name, data):
        encoding = {'managername.txt': 'cp932', 'managerscript.txt': 'cp932', 'curse.txt': 'cp949'}.get(
            name, 'cp950'
        )
        contents = data.decode(encoding)
        if pack == 'text_data' and name == 'text.txt':
            self.strings = text_index(contents)
        # Keep lone LF inside comments. Not all .txt files are TSV or even have headers.
        lines = [s.split('\t') for s in contents.split('\r\n') if s.strip()]
        require(lines and name not in self.txt, name)
        self.txt[name] = lines[1:]
        # Compare with the byte delimiters in 9BBD40/9BBDA0, without
        # simulating conversion of column values or malformed rows.
        parts = [r.split(b'\t') for r in re.split(rb'[\r\n]', data) if r]
        lone = [i for i, r in enumerate(data.split(b'\r\n'), 1) if b'\r' in r or b'\n' in r]
        if lone or len(parts) != len(lines):
            self.line_breaks[name] = (len(lines), len(parts), lone)
        if name == 'itemshop.txt':
            keys = [
                (r[0].decode('ascii'), r[1].decode('ascii'))
                for r in parts[1:]
                if len(r) >= 2 and r[0].isdigit()
            ]
            require(keys == [(r[0], r[1]) for r in lines[1:]], 'itemshop CR/LF key disagreement')
            require(all(r.strip() for r in contents.split('\r\n')[: len(lines)]), 'itemshop CRLF line numbers')
        hdr = ' / '.join(x for x in lines[0] if x) if len(lines[0]) > 1 and name != 'curse.txt' else '非標準表'
        self.tables.append(
            (
                pack + '/' + name,
                encoding if not data.isascii() else 'ASCII',
                len(lines),
                counts(Counter(map(len, lines[1:]))),
                hdr,
            )
        )

    def script(self, src, ext, data):
        if ext == '.ev2':
            require(data.splitlines()[0] == b'$EnvironemntSettingFileVersion = 1;', 'environment version')
            for kind, name in re.findall(rb'\$(\w+)\s*=\s*"([^"]*)"', data):
                self.add_ref(src, 'EV2.' + text(kind), text(name))
        elif ext == '.pps':
            require(data.startswith(b";EffectActor's schedule script ver1.0"), 'effect schedule')
            keys = re.findall(rb'^key_info\s+"([^"]+)"\s+"(\w+)"', data, re.MULTILINE)
            require(len(keys) == int(re.search(rb'key_count\s+(\d+)', data)[1]), 'key_count')
            for key, mode in keys:
                self.stats[text(mode)] += 1
                self.add_ref(src, 'PPS.key_info', text(key) + '.ppi')
        else:
            require(ext == '.ppi' and data.startswith(b';ParticleParent Script ver1.2'), 'particle version')
            images = re.findall(rb'^dress_image\s+"([^"]+)"', data, re.MULTILINE)
            require(len(images) == 1, 'particle image')
            self.add_ref(src, 'PPI.dress_image', text(images[0]))

    def entry(self, pack, name, data):
        ext = Path(name).suffix.lower()
        src = pack + '/' + name
        self.ext[ext] += 1
        self.sizes[ext] += len(data)
        self.byname[name].add(pack)
        for group, pattern in (('item', r'i(\d+)\.bml'), ('icon', r'u(\d+)\.png')):
            m = re.fullmatch(pattern, name)
            if m and family(pack) == group:
                self.ids[group][m[1]].add(pack)
        if ext in XML:
            self.markup(pack, name, data)
        elif ext == '.txt':
            self.tabular(pack, name, data)
        elif ext == '.png' or data.startswith(PNG):
            plane = None
            if self.timelines is not None and src in ('ui_game/game_01.png', 'ui_game/ingamenewmode.png'):
                plane = self.alpha[src] = []
            size = formats.png(data, alpha=plane)
            self.pngs[size] += 1
            self.images[src] = size
            self.stats['png'] += 1
        elif ext == '.bmp':
            formats.bitmap(data)
        elif ext in ('', '.cam'):
            names = [] if pack == 'camera' and self.timelines is not None else None
            frames, cameras = formats.camera(data, names=names)
            if names is not None:
                self.camera_paths[src] = tuple(names)
            self.cameras.append((src, frames, cameras))
        elif ext in ('.ev2', '.ppi', '.pps'):
            self.script(src, ext, data)
        elif ext == '.smd':
            names = self.bone_names.setdefault(src, []) if family(pack) == 'stage' else None
            bones, textures, arrays, collision = formats.mesh(data, bone_names=names)
            if self.mesh_headers is not None:
                self.mesh_headers[src] = bones, len(textures), arrays[3]
            self.bones[bones] += 1
            self.surfaces.update(Path(text(x).lower()).suffix or '無副檔名' for x in textures)
            self.stats['materials'] += len(textures)
            self.stats['tri7'] += arrays[3]
            self.stats['collision'] += bool(collision[2])
        elif ext == '.sap':
            names = self.bone_names.setdefault(src, []) if family(pack) == 'stage' else None
            details = self.timelines.setdefault(src, []) if self.timelines is not None else None
            blocks = None
            if details is not None and family(pack) == 'sap':
                names, blocks = [], []
            bones, clips, extra = formats.animation(
                data, bone_names=names, details=details, track_blocks=blocks
            )
            if blocks is not None:
                self.origins.update(origins.capture(src, names, details, blocks))
                self.dive_tracks.update(
                    origins.lookup(src, names, details, blocks, b'CatchIn', origins.DIVE_NAMES)
                )
                self.steal_tracks.update(
                    origins.lookup(src, names, details, blocks, b'StealIn', origins.STEAL_NAMES)
                )
                self.board_tracks.update(
                    origins.lookup(src, names, details, blocks, b'TipIn', origins.BOARD_NAMES)
                )
                self.block_tracks.update(origins.lookup(src, names, details, blocks, b'BlockOut'))
                for marker, tracks in self.drive_tracks.items():
                    tracks.update(origins.lookup(src, names, details, blocks, marker.encode('ascii')))
                for marker, tracks in self.alley_tracks.items():
                    key = marker.encode('ascii')
                    labels = {
                        label
                        for _, label, _, events in details
                        if (b'ALLEY' in label or b'HOOKUP' in label) and any(e == key for _, e in events)
                    }
                    if labels:
                        tracks.update(origins.lookup(src, names, details, blocks, key, labels))
            if names is not None and name == 'rim.sap':
                self.rim_clips[src] = [label.decode('ascii') for label, *_ in clips]
            self.stats['clips'] += len(clips)
            self.stats['tracks'] += sum(v[2] for v in clips)
            self.stats['events'] += sum(v[1] for v in clips)
            self.stats['keys'] += sum(v[3] for v in clips)
            if extra:
                self.extras.append(src)
            self.anim.append((src, bones, len(clips), sum(v[3] for v in clips), '+' if extra else ''))
            self.labels.update(text(c[0]).lower() for c in clips)
            for k, (label, events, tracks, keys) in enumerate(clips):
                if blocks is not None and tracks != bones:
                    self.track_gaps[src, k] = (bones, tracks)
                self.export('clips', src, k, label.hex(), text(label), events, tracks, keys)
        elif ext == '.nsf':
            groups = formats.stage(data)
            self.stages.append((src, *(len(g) for g in groups)))
            self.geometry[src] = groups[0]
            for group in groups:
                for obj in group:
                    self.kinds[obj.kind] += 1
                    self.add_ref(src, 'NSF.path', obj.name)
                    for ref in obj.refs:
                        self.add_ref(src, 'NSF.local', ref)
        elif ext == '.occ':
            require(data == b'OCCD\1' + bytes(135), 'OCCD v1 empty')
        else:
            self.signature[ext, data[:4].hex()] += 1

    def pack(self, path, stream):
        size = stream.seek(0, 2)
        stream.seek(0)
        h = sha256()
        while chunk := stream.read(1 << 20):
            h.update(chunk)
        stream.seek(0)
        pack = Path(path).stem.lower()
        require(pack not in self.packs, path)
        exts, payload = Counter(), 0
        for index, (raw, start, data) in enumerate(records(stream, size)):
            name = text(raw.lower())
            src = pack + '/' + name
            require(src not in self.entries, f'case collision: {src}')
            self.entries.add(src)
            if src in markup.WITNESSES:
                self.witnesses[src] = (start, data.translate(INVERT) if name.endswith('.bml') else data)
            self.maxlen = max(self.maxlen, len(raw))
            if not raw.isascii():
                self.names.append((pack, start, raw.hex()))
                self.raw_names[pack, raw.lower()] = (src, start)
            try:
                self.entry(pack, name, data)
            except Exception as e:
                raise ValueError(f'{path}@{start} {name}: {e}') from e
            digest = sha256(data).hexdigest()
            self.content[digest] += 1
            self.digests[src] = digest
            self.export('entries', path, index, raw.hex(), text(raw), start, len(data), digest)
            payload += len(data)
            exts[Path(name).suffix] += 1
        self.packs[pack] = (path, size, sum(exts.values()), payload, counts(exts) or '空', h.hexdigest())

    def files(self, c):
        for group in ['sound', 'shader', 'dreamAI', 'work_dreamAI', 'BroadCast', 'replay']:
            for p in sorted((ROOT / group).rglob('*')):
                if not p.is_file():
                    continue
                data = p.read_bytes()
                src = p.relative_to(ROOT).as_posix()
                self.loose.add(src.lower())
                self.loose_summary[group, p.suffix.lower()].update(files=1, bytes=len(data))
                ext = p.suffix.lower()
                if ext in ('.wav', '.mp3'):
                    if data[:4] == b'RIFF' and data[8:12] == b'WAVE':
                        kind = 'RIFF/WAVE'
                    elif data[:3] == b'ID3':
                        kind = 'ID3'
                    elif data[:2] == b'\xff\xfb':
                        kind = 'FF FB'
                    else:
                        kind = '?'
                    self.flags[ext + ' ' + kind] += 1
                    require(group == 'sound' and src.lower() not in self.audio_files, src)
                    self.audio_files[src.lower()] = (
                        formats.wave(data) if kind == 'RIFF/WAVE' else formats.mpeg(data)
                    )
                elif ext == '.lub':
                    require(data[:12].hex() == '1b4c75615001040404060809', src)
                self.export('loose', src, len(data), sha256(data).hexdigest())
        self.audio_paths, self.album_calls = audio.source_evidence(c)
        self.bgm_selectors = audio.bgm_selectors(c)
        require('"call_straight_victory"' in c[826420] and 'sub_58BC10(' in c[826425], '6086 GameLogic effect')
        for i, line in enumerate(c):
            if 'R_S_' in line and 'sub_B323E0(' in line:
                for key in re.findall(r'"(R_S_(?:DUNK|SHOT)_\w+)"', line):
                    self.rim_calls[key].append(i)
            if 'shader' in line.lower():
                for v in re.findall(r'"(shader[\\/]+[^"%]+\.(?:bmp|vs|ps))"', line, re.IGNORECASE):
                    self.add_ref('C:' + str(i), 'Shader.literal', v.replace('\\\\', '/'))
            if 'dreamai/' not in line.lower():
                continue
            for v in re.findall(r'"(dreamai/[^"%]+\.lub)"', line, re.IGNORECASE):
                self.add_ref('C:' + str(i), 'DreamAI.literal', v)

    def ref_status(self, tag, dst):
        # L256189,287266: the 3rd last character in filenames becomes 'b'.
        if (
            tag in ('effect.file', 'simulator.path')
            and dst.endswith('.xml')
            and dst[:-3] + 'bml' in self.entries
        ):
            return '轉 bml'
        if dst in self.entries or dst in self.loose:
            return '命中'
        return '異包同名' if self.byname.get(dst.rpartition('/')[2]) else '未見'

    def resolve(self):
        totals, gaps = defaultdict(Counter), defaultdict(Counter)
        for (src, tag, dst), n in sorted(self.refs.items()):
            alt = sorted(self.byname.get(dst.rpartition('/')[2], ()))
            result = self.ref_status(tag, dst)
            totals[tag][result] += n
            if result not in ('命中', '轉 bml'):
                if tag == 'NSF.path' and src.split('/')[0] in alt:
                    self.shortcuts['stage'] += n
                if tag == 'sound' and any(dst[:-3] + ext in self.loose for ext in ('mp3', 'wav')):
                    self.shortcuts['audio'] += n
                gaps[tag, dst, result][src] += n
            self.export('refs', src, tag, dst, n, result, ','.join(alt) if result != '命中' else '')
        return totals, gaps


def assets_report(sc, parts, crc, check):
    require(
        len(sc.packs) == 812 and len(sc.entries) == 55363 and sum(sc.sizes.values()) == 2326509050,
        'build pack totals',
    )
    groups = defaultdict(Counter)
    for pack, (_, file_size, n, size, _, _) in sc.packs.items():
        groups[family(pack)].update(files=1, entries=n, bytes=size, overhead=file_size - size)
    report = [
        '# PAK 內容普查',
        '',
        '[讀法與限制](../assets.md) · [跨包缺口](references.md) · [表與 ID](catalog.md)',
        '',
        '只適用此 checkout；位移以各自 PAK 的開頭為 0。`res.pak` 只計一次；不是把 ZIP 分卷當成三個 PAK。',
        f'ZIP 成員 CRC32 `{crc:08x}`。下列雜湊皆為 SHA-256。',
    ] + table('分卷', 'bytes', 'SHA-256')
    report.extend(row(p, n, f'`{digest}`') for p, n, digest in parts)
    report += ['', '## 家族（忽略大小寫；sap 含底線後綴；res_char_fix 分列）'] + table(
        '系列', '包', '項', '內容 bytes', '封裝 bytes'
    )
    for grp, g in sorted(groups.items()):
        report.append(row(grp, g['files'], g['entries'], g['bytes'], g['overhead']))
    report.append(
        row(
            '合計',
            len(sc.packs),
            len(sc.entries),
            sum(sc.sizes.values()),
            sum(g['overhead'] for g in groups.values()),
        )
    )
    report += [
        '',
        '## 檔名與內容',
        '',
        f'不計結尾 NUL，名稱最長 {sc.maxlen} bytes。包內 ASCII 小寫化後無重名；跨包 {sum(len(v) > 1 for v in sc.byname.values()):,} 個名稱不唯一。',
        f'內容 SHA-256 共 {len(sc.content):,} 種，其中 {sum(n > 1 for n in sc.content.values()):,} 種出現多次（不同路徑仍各自計數）。',
        f'依簽名驗到 {sum(sc.pngs.values()):,} 份 PNG（含非標準副檔名），{len(sc.pngs):,} 種尺寸。',
    ]
    report += table('副檔名', '項數', '內容 bytes', '未深解者前 4 bytes (hex)')
    for ext, n in sc.ext.most_common():
        report.append(row(ext or '無', n, sc.sizes[ext], ','.join(sig for x, sig in sc.signature if x == ext)))
    report += ['', '### 非 ASCII 名稱（不猜顯示字串）'] + table('包', '內容 offset', '原始名稱 hex（不含 NUL）')
    report.extend(row(*v) for v in sc.names)
    report += ['', '## 812 包明細', '', '內容為目錄中 length 總和；檔案長度另含表頭、各筆索引、名稱和表尾。']
    report += table('原始檔名', '檔案 bytes', '項數', '內容 bytes', '副檔名分布', 'SHA-256')
    report.extend(row(*info[:-1], f'`{info[-1]}`') for _, info in sorted(sc.packs.items()))
    publish('packs.md', report, check)

    report = [
        '# 序列化內容與引用核對',
        '',
        '[回資源筆記](../assets.md) · [明細](packs.md) · [鏡頭、特效與散檔](media.md)',
        '',
        '## 二進位',
        '',
        '讀完的欄位數量，不代表每個欄位的語意都已解出。',
        '',
        f'- SSKF：{sum(sc.bones.values()):,}，骨數範圍 {min(sc.bones)}–{max(sc.bones)}，材質記錄 {sc.stats["materials"]:,}；最後一個 name65 的尾碼：{counts(sc.surfaces)}。',
        f'- FEC0B0 的 7-byte 元素 {sc.stats["tri7"]:,}；DCollisionMesh 第三組陣列非空 {sc.stats["collision"]:,}。',
        f'- SAMF：{len(sc.anim)}，clip {sc.stats["clips"]:,}（ASCII 小寫名 {len(sc.labels):,} 種）、事件陣列 {sc.stats["events"]:,} 筆、軌 {sc.stats["tracks"]:,}、32-byte key {sc.stats["keys"]:,}。額外區塊 {len(sc.extras)}，詳見下表。',
        f'- NeoStage：{len(sc.stages)}，物件 type 分布 {counts(sc.kinds)}。',
        f'- PAK 外聲音起始位元組：{counts(sc.flags)}。',
        '',
        '## 標記文件',
        '',
        '嚴格嘗試的第一種可解碼字集，非編碼鑑定。含 `.bml_old`、`.bak`，不含自動修復。',
    ]
    report += table('副檔名', '逐 byte 取反', '解碼', '文件')
    for (ext, inv, enc), n in sorted(sc.enc.items()):
        report.append(row(ext, '是' if inv else '否', enc, n))
    report += [
        '',
        f'成功 {sum(sc.roots.values()):,} 份；root：{counts(sc.roots)}。',
        '',
        f'未通過 {len(sc.bad)} 份，保留原始診斷；另見[兩個標記假設、空檔與動畫片段的隔離試讀](markup.md)。',
    ]
    report += table('來源', 'bytes', '診斷')
    report.extend(row('`' + src + '`', *msg) for src, msg in sorted(sc.bad.items()))
    report += ['', '### XML 根節點下一層（各族按出現次數取前 12 種）'] + table('系列', '直接子標籤次數')
    for grp in sorted({g for g, _ in sc.xml_keys}):
        tags = Counter({k: n for (g, k), n in sc.xml_keys.items() if g == grp})
        report.append(row(grp, counts(dict(tags.most_common(12)))))
    totals, gaps = sc.resolve()
    all_refs = sum(totals.values(), Counter())
    report += [
        '',
        '## 參照統計',
        '',
        '以引用次數計，含重複。僅比對認得的標記文字尾碼、NSF 名稱、EV2/PPS/PPI 部分欄位與 C 中 DreamAI、Shader 字面路徑；非完整執行期載入圖。',
        '「轉 bml」限兩個見到改副檔名的入口；異包同名不當成命中。未見不表示一定損壞。',
        '',
        f'NSF.path 未精確對到、但同一 stage 包有該檔名 {sc.shortcuts["stage"]} 次；音檔僅改副檔名可找到 {sc.shortcuts["audio"]} 次，仍列缺口。',
    ]
    report += ['', f'共有 {len(sc.refs):,} 種（來源、類型、候選目標）組合。']
    report += table('引用來源', '總次', '命中', '轉 bml', '異包同名', '未見')
    for tag, cnt in sorted(totals.items()) + [('合計', all_refs)]:
        report.append(row(tag, sum(cnt.values()), *(cnt[k] for k in ('命中', '轉 bml', '異包同名', '未見'))))
    report += ['', '### 聲音來源拆分（僅識別路徑尾碼，非所有標籤）'] + table(
        '來源', '引用', '不同目標', '未命中次數', '未命中不同目標'
    )
    for name in sorted({src for src, tag, dst in sc.refs if tag == 'sound'}):
        files = {dst: n for (src, tag, dst), n in sc.refs.items() if src == name and tag == 'sound'}
        missing = [f for f in files if f not in sc.loose and f not in sc.entries]
        report.append(row(name, sum(files.values()), len(files), sum(files[f] for f in missing), len(missing)))
    report += ['', '## 場景群組'] + table(
        '包/檔', 'Geometry', 'Object', 'EventVolume', 'Effect', 'PathNode', 'LightSource'
    )
    report.extend(row(*values) for values in sorted(sc.stages))
    report += ['', '## 動畫段', '', '`+` 為額外結構；key 不重計尾段。'] + table(
        '包/檔', '骨', '片段', 'key', '尾段'
    )
    report.extend(row(*values) for values in sorted(sc.anim))
    report += [
        '',
        '## 引用缺口',
        '',
        f'共 {len(gaps):,} 個（來源類型、目標、結果）組合。路徑為正規化候選；僅列一個來源，完整逐邊表用 `--export`。',
    ]
    report += table('來源類型', '目標', '結果', '次數', '來源示例')
    report.extend(
        row(tag, '`' + dst + '`', result, sum(owners.values()), next(iter(owners)))
        for (tag, dst, result), owners in sorted(gaps.items())
    )
    publish('references.md', report, check)
    print('references', all_refs, 'shortcuts', sc.shortcuts)


def media_report(sc, check):
    def lua_candidate(path):
        return 'work_' + path[:-3] + 'lua'

    info = [
        '# 附屬素材與散檔',
        '',
        '[格式與限制](../assets.md) · [硬性路徑核對](references.md) · [原包](packs.md)',
        '',
        '## 散檔',
        '',
        '只掃下列六個目錄的普通檔案。可用 `--export` 產生 `loose.tsv`（路徑、bytes、SHA-256）。',
        '未執行外部程式、腳本或著色器，未將任何連線或帳號設定用於執行。',
    ]
    info += table('目錄', '副檔名', '數量', 'bytes')
    for (folder, ext), stat in sorted(sc.loose_summary.items()):
        info.append(row(folder, ext, stat['files'], stat['bytes']))
    info.append(row('合計', '', len(sc.loose), sum(v['bytes'] for v in sc.loose_summary.values())))
    lub = sorted(s for s in sc.loose if s.endswith('.lub'))
    info += [
        '',
        '### DreamAI',
        '',
        f'{len(lub)} 份 LUB 的前 12 bytes 符合 `1b4c75615001040404060809`。其中 {sum(lua_candidate(k) in sc.loose for k in lub)} 份在 work_dreamAI 以相同相對路徑及 .lua 尾碼可對上。',
        '只比對路徑，非原始碼與位元組碼等價性。C 行只採用字面完整路徑。',
    ]
    calls = defaultdict(list)
    for src, tag, dst in sc.refs:
        if tag in ('DreamAI.literal', 'Shader.literal'):
            calls[dst].append(int(src[2:]))
    info += table('路徑（小寫）', '同路徑 .lua', 'C 行')
    for k in lub:
        info.append(
            row(k, '✓' if lua_candidate(k) in sc.loose else '–', ', '.join(map(str, sorted(calls[k]))) or '–')
        )
    info += ['', '### Shader'] + table('路徑（小寫）', 'C 行')
    for k in sorted(k for k in sc.loose if k.endswith(('.vs', '.ps'))):
        info.append(row(k, ', '.join(map(str, sorted(calls[k]))) or '–'))
    key = 'call_straight_victory'
    (path,) = [dest for k, dest in sc.effects if k == key]
    require(
        path == f'effect/{key}.xml' and sc.refs['effect/effectlist.bml', 'effect.file', path] == 1, 'effect key'
    )
    src = path[:-3] + 'bml'
    textures = {
        dst: n for (owner, kind, dst), n in sc.refs.items() if owner == src and kind == 'effect.texture'
    }
    require(
        src in sc.entries
        and textures == {'effect/message.png': 2, 'effect/message2.png': 2}
        and textures.keys() <= sc.entries,
        '6086 textures',
    )
    info += [
        '',
        '## 粒子、環境與圖像',
        '',
        '### 主線 6086 → 特效資源',
        '',
        f'GameLogic L826420–826425 的字面鍵 `{key}` 在 `effect/effectlist.bml` 的 {len(sc.effects)} 個 effect 中恰好出現一次。',
        f'對應 `{path}`，按檔名轉換規則命中 `{src}`。其 texture 路徑均命中：{counts(textures)}。',
        '這些是既有參照統計的一部分；未確認實際顯示，也不能反推出訊息長度。見[主線接收例外](receive-gaps.md)。',
        '',
        '### 其他格式',
        '',
        f'- {sc.ext[".pps"]} 份 PPS 宣告 key_count 均符合 key_info 筆數（finite {sc.stats["finite"]}、infinite {sc.stats["infinite"]}）。每個鍵追加 `.ppi` 查同包。',
        f'- {sc.ext[".ppi"]} 份 PPI 均為 ParticleParent 1.2、各一個 dress_image。{sc.ext[".ev2"]} 份 EV2 版本 1，採用引號中的檔名候選。',
        f'- {sc.ext[".bmp"]} 個包內 BMP 均為 64×1、24 bpp、54-byte 檔頭與資訊區、192-byte 圖像與 2 個 00；不含 shader 目錄的 BMP。',
        '',
        '## 相機',
        '',
        f'{len(sc.cameras)} 個檔、{sum(m for _, n, m in sc.cameras)} 個 data 區段、{sum(n * m for _, n, m in sc.cameras):,} 筆 sample。',
        '每段都是 index 0，不能當主鍵。每筆核對 7 個有限數值；不推定座標系或實際選用鏡頭。',
    ]
    info += table('檔名', '幀數', '鏡頭', 'sample')
    info.extend(row(src, n, m, n * m) for src, n, m in sorted(sc.cameras))
    publish('media.md', info, check)


ASSET_TABLES = {
    'entries': 'pack index raw_name_hex display offset length sha256',
    'refs': 'source kind candidate count result other_packs',
    'clips': 'source index name_hex display events tracks keys',
    'loose': 'path bytes sha256',
    'items': 'id lookup shopRows expected itemPacks iconPacks status bml shopNames',
    **outfits.TABLES,
    **stages.TABLES,
    **audio.TABLES,
}


def load_packs(sc):
    """One traversal shared by the asset, UI and gameplay audits, including the archived PAK."""
    with archive() as (pak, parts, crc):
        sc.pack('res.pak', pak)
    for p in sorted(ROOT.iterdir()):
        if p.is_file() and p.suffix.lower() == '.pak':
            with p.open('rb') as f:
                sc.pack(p.name, f)
    return parts, crc


def scan(check=False, export=False):
    with exports(export, ASSET_TABLES) as record:
        sc = Scan(record)
        parts, crc = load_packs(sc)
        sc.files(source())
        assets_report(sc, parts, crc, check)
        markup.report(sc, check)
        media_report(sc, check)
        catalog(sc, check)
        outfits.report(sc, check)
        stages.report(sc, check)
        audio.report(sc, check)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Compare Markdown instead of replacing files')
    parser.add_argument('--export', action='store_true', help='Write local per-entry TSVs to .cache/audit')
    args = parser.parse_args()
    scan(args.check, args.export)
