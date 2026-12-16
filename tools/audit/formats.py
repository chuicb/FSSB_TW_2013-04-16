"""Structural readers for the observed archive versions, not native C structs.

Parse counts, offsets and references; skip bulk vertex / animation values by
serialized stride. The per-record bounds and end positions are checked even
when a field's meaning isn't known. See docs/assets.md for C line evidence.
"""

from __future__ import annotations

import struct
import zlib
from typing import NamedTuple

from client import require


class Cursor:
    def __init__(self, data: bytes):
        self.data = data
        self.pos = 0

    def skip(self, n):
        require(0 <= n <= len(self.data) - self.pos, f'bytes={n} offset={self.pos} size={len(self.data)}')
        self.pos += n

    def take(self, n):
        pos = self.pos
        self.skip(n)
        return self.data[pos : self.pos]

    def count(self):
        n = int.from_bytes(self.take(4), 'little')
        require(n <= len(self.data) - self.pos, f'count {n} at {self.pos - 4}')
        return n

    def array(self, stride):
        n = self.count()
        self.skip(n * stride)
        return n

    def name(self):
        # B32590: 65-byte interned names. Bytes after the first NUL are not text.
        return self.take(65).partition(b'\0')[0]

    def string(self):
        data = self.take(self.count())
        require(not data or data.endswith(b'\0'), f'nonterminated string at {self.pos}')
        return data.rstrip(b'\0')

    def end(self):
        require(self.pos == len(self.data), f'{len(self.data) - self.pos} extra bytes at {self.pos}')


def skeleton(r, stride, names=None):
    r.name()
    # B449C0: 2 names + four DWORDs + vec3 + quat (+ vec3 for version <= 1).
    if names is None:
        return r.array(stride)
    n = r.count()
    for _ in range(n):
        names.append((r.name(), r.name()))
        r.skip(stride - 130)
    return n


def mesh(data, *, bone_names=None):
    r = Cursor(data)
    require(r.take(8) == b'SSKF\0\0\0\0', 'SSKF v0')
    r.name()
    bones = skeleton(r, 186, bone_names)
    textures = []
    for _ in range(r.count()):  # FEBFC0
        r.name()
        r.skip(11)
        textures.append(r.name())
    counts = [r.array(n) for n in (12, 12, 10, 7, 32)]
    r.skip(12)  # BB2FA0
    r.array(97)
    r.array(25)
    for _ in range(r.count()):
        r.skip(4)
        r.array(20)
    # DCollisionMesh BB92E0
    collision = [r.array(n) for n in (5, 12, 57)]
    for _ in range(r.count()):
        r.skip(57)
        r.array(4)
    r.array(2)
    r.array(2)
    for _ in range(r.count()):
        r.array(2)
        r.skip(4)
    r.array(2)
    r.skip(4)
    r.end()
    return bones, textures, counts, collision


def animation_main(r, *, bone_names=None, details=None):
    """From the skeleton onward. Keep views, not copies, of the serialized track arrays."""
    bones = skeleton(r, 174, bone_names)
    clips, blocks = [], []
    data = memoryview(r.data)
    for _ in range(r.count()):  # B44B90
        offset = r.pos
        name = r.name()
        header = r.take(4 + 8 + 65 + 5 + 4 * 65)
        events = [(r.take(4), r.name()) for _ in range(r.count())]  # B45370, not the padding after NUL
        start = r.pos
        tracks = r.count()
        keys = sum(r.array(32) for _ in range(tracks))
        if details is not None:
            # Do not retain track views (or entire SAP files) beyond this call.
            details.append((offset, name, header, events))
        clips.append((name, len(events), tracks, keys))
        blocks.append((events, data[start : r.pos]))
    return bones, clips, blocks


def animation_tail(r, bones, clips, *, allow_differences=False):
    """An empirical second track block. Only the isolated non-SAP probe may have different counts."""
    require(skeleton(r, 174) == bones and r.array(6) == bones, 'tail skeleton')
    require(r.count() == len(clips), 'tail clips')
    totals = []
    for _, _, tracks, keys in clips:
        r.skip(4)
        n = r.count()
        require(allow_differences or n == tracks, 'tail tracks')
        total = sum(r.array(52) for _ in range(n))
        require(allow_differences or total == keys, 'tail keys')
        totals.append((n, total))
    require(r.take(28) == bytes(28), 'tail padding')
    r.end()
    return totals


def animation(data, *, bone_names=None, details=None, track_blocks=None):
    r = Cursor(data)
    require(r.take(8) == b'SAMF\2\0\0\0', 'SAMF v2')
    r.name()
    r.skip(8)
    bones, clips, blocks = animation_main(r, bone_names=bone_names, details=details)
    extra = r.pos < len(data)
    if extra:
        animation_tail(r, bones, clips)  # includes EOF check
    if track_blocks is not None:
        # Views into this SAP, only for the duration of the caller's per-file inspection.
        track_blocks.extend(view for _, view in blocks)
    return bones, clips, extra


class StageObject(NamedTuple):
    offset: int  # Relative to this NSF, not the PAK
    kind: int
    name: bytes
    object_id: int
    refs: tuple[bytes, ...]


def stage(data):
    r = Cursor(data)
    require(r.take(10).startswith(b'NeoStage') and r.take(4) == b'\5\0\0\0', 'NeoStage v5')
    r.skip(48)
    groups = []
    for g in range(6):  # BD39C0
        group = []
        for _ in range(r.count()):
            start = r.pos
            kind = int.from_bytes(r.take(4), 'little')
            name = r.string()
            r.skip(84)
            object_id = int.from_bytes(r.take(4), 'little')  # BCC5E0, in-memory +104 for v5
            refs = []
            if g == 0:  # Geometry
                refs = [r.string() for _ in range(3)]
                r.skip(12)
            elif g == 2:  # EventVolume
                r.skip(4)
            elif g == 3:  # Effect
                r.skip(4)
                refs = [r.string()]
            elif g == 4:  # PathNode
                r.skip(4)
                r.array(8)
            elif g == 5:  # LightSource
                r.skip(56)
            group.append(StageObject(start, kind, name, object_id, tuple(refs)))
        groups.append(group)
    r.end()
    return groups


def alpha_rows(width, height, raw):
    """Only the alpha byte of each pixel of a non-interlaced RGBA8 PNG, in scanline order."""
    stride = width * 4 + 1
    require(len(raw) == stride * height, 'RGBA scanlines')
    prev = bytes(width)
    for start in range(0, len(raw), stride):
        kind = raw[start]
        require(kind <= 4, 'PNG filter')
        curr = bytearray(raw[start + 4 : start + stride : 4])
        for x, value in enumerate(curr):
            left = curr[x - 1] if x else 0
            top = prev[x]
            if kind == 4:
                diag = prev[x - 1] if x else 0
                p = left + top - diag
                delta = min(abs(p - left), abs(p - top), abs(p - diag))
                adjust = left if abs(p - left) == delta else top if abs(p - top) == delta else diag
            else:
                adjust = (0, left, top, (left + top) // 2)[kind]
            curr[x] = (value + adjust) & 255
        prev = bytes(curr)
        yield prev


def png(data, *, alpha=None):
    r = Cursor(data)
    require(r.take(8) == b'\x89PNG\r\n\x1a\n', 'PNG')
    wh, pixels = None, False
    compressed = bytearray() if alpha is not None else None
    while True:
        n = int.from_bytes(r.take(4), 'big')
        chunk = r.take(4)
        payload = r.take(n)
        require(
            zlib.crc32(payload, zlib.crc32(chunk)) == int.from_bytes(r.take(4), 'big'), f'PNG CRC at {r.pos}'
        )
        if not wh:
            require(chunk == b'IHDR' and n == 13, 'IHDR')
            wh = struct.unpack_from('>II', payload)
            require(min(wh) > 0, 'PNG size')
            if compressed is not None:
                require(payload[8:] == bytes((8, 6, 0, 0, 0)) and max(wh) <= 512, 'small RGBA8 atlas')
        if chunk == b'IDAT':
            pixels = True
            if compressed is not None:
                compressed.extend(payload)
        if chunk == b'IEND':
            require(not n and pixels, 'IEND')
            break
    r.end()
    if compressed is not None:
        stream = zlib.decompressobj()
        raw = stream.decompress(compressed, (4 * wh[0] + 1) * wh[1] + 1)
        require(stream.eof and not stream.unused_data, 'IDAT stream')
        alpha.extend(alpha_rows(*wh, raw))
    return wh


def camera(data, *, names=None):
    """B95A50 L996932–997004: each camera has frame_count samples of 1 + 3 + 3 floats."""
    import math

    require(data.partition(b'\n')[0].split() == [b';Camera', b'export', b'data'], 'camera signature')
    records = iter(
        line.split() for line in data.splitlines() if line.strip() and not line.lstrip().startswith(b';')
    )

    def read(key):
        record = next(records, [])
        require(record and record[0] == key, f'camera expected {key}')
        return record[1:]

    (frames,) = read(b'frame_count')
    (cameras,) = read(b'camera_count')
    n, m = int(frames), int(cameras)
    require(n > 0 and m > 0 and n * m < len(data), 'camera counts')
    # Even the five two-camera files use index 0 in both blocks.
    for _ in range(m):
        require(read(b'data') == [b'{'] and read(b'index') == [b'0'], 'camera index')
        label = read(b'name')
        require(label, 'camera name')
        if names is not None:
            # Use block order: index alone does not distinguish paths in this build.
            # Most are quoted, two in camera.pak are not. Preserve the tokens.
            names.append(b' '.join(label).decode('ascii'))
        for _ in range(n):
            sample = read(b'sample')
            require(len(sample) == 7 and all(math.isfinite(float(v)) for v in sample), 'camera sample')
        require(not read(b'}'), 'camera close')
    require(not read(b'eof') and next(records, None) is None, 'camera EOF')
    return n, m


def bitmap(data):
    # All 18 packed BMPs use this small, uncompressed layout (not the loose shaders).
    require(data[:2] == b'BM' and len(data) == struct.unpack_from('<I', data, 2)[0], 'BMP length')
    require(struct.unpack_from('<IIIIHHI', data, 10) == (54, 40, 64, 1, 1, 24, 0), 'BMP header')
    require(data[54 + 64 * 3 :] == b'\0\0', 'BMP tail')


class Audio(NamedTuple):
    container: str
    hz: int
    channels: int
    data_bytes: int
    bits: int | str = ''
    riff_delta: int | str = ''
    frames: int | str = ''
    id3v2: int | str = ''
    id3v1: int | str = ''
    bitrates: str = ''


def wave(data):
    """Walk actual chunks even when the top-level length includes the 8-byte header."""
    r = Cursor(data)
    require(r.take(4) == b'RIFF', 'RIFF')
    delta = int.from_bytes(r.take(4), 'little') + 8 - len(data)
    require(delta in (0, 8) and r.take(4) == b'WAVE', 'RIFF/WAVE bounds')
    fmt, size = None, None
    while r.pos < len(data):
        tag, n = r.take(4), r.count()
        if tag == b'fmt ':
            require(fmt is None and n in (16, 18, 50), 'WAVE fmt')
            fmt = r.take(n)
        else:
            if tag == b'data':
                require(size is None, 'duplicate WAVE data')
                size = n
            r.skip(n)
        r.skip(n % 2)
    r.end()
    require(fmt and size, 'WAVE missing fmt or data')
    tag, channels, hz, avg, align, bits = struct.unpack_from('<HHIIHH', fmt)
    require(channels in (1, 2) and hz and align and not size % align, 'WAVE alignment')
    if tag == 1:
        require(
            fmt[16:] in (b'', b'\0\0')
            and bits in (8, 16)
            and align * 8 == channels * bits
            and avg == hz * align,
            'PCM fmt',
        )
        kind = 'PCM'
    else:
        require(tag == 2 and bits == 4 and len(fmt) == 50 and fmt[16:18] == b'\x20\0', 'MS ADPCM fmt')
        kind = 'MS ADPCM'
    return Audio(kind, hz, channels, size, bits, delta)


def mpeg(data):
    """MPEG-1 Layer III, FF FB only. Check frame boundaries, not decoded samples."""
    rates = (0, 32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320)
    trailer = 128 if data[-128:-125] == b'TAG' else 0
    r = Cursor(memoryview(data)[: len(data) - trailer])
    if data.startswith(b'ID3'):
        require(r.take(6) == b'ID3\3\0\0', 'ID3v2.3 header')
        size = 0
        for b in r.take(4):
            require(b < 128, 'ID3 synchsafe size')
            size = (size << 7) | b
        r.skip(size)
    start = r.pos
    frames, kbps, params = 0, set(), set()
    while r.pos < len(r.data):
        sync, fields, mode = struct.unpack('>HBB', r.take(4))
        require(sync == 0xFFFB, 'MPEG sync/version/layer')
        rate, sample, pad = fields >> 4, (fields >> 2) & 3, (fields >> 1) & 1
        require(0 < rate < 15 and sample != 3, 'MPEG rate')
        hz = (44100, 48000, 32000)[sample]
        kbps.add(rates[rate])
        params.add((hz, 1 if mode >> 6 == 3 else 2))
        r.skip(144000 * rates[rate] // hz + pad - 4)
        frames += 1
    r.end()
    require(frames and len(params) == 1, 'MPEG frame parameters')
    ((hz, channels),) = params
    return Audio(
        'MPEG-1 III',
        hz,
        channels,
        r.pos - start,
        frames=frames,
        id3v2=start,
        id3v1=trailer,
        bitrates=','.join(map(str, sorted(kbps))),
    )
