"""Trace ORIGIN and BALL independently of the event-time lookup. Never keep full track data."""

import math
import struct
from collections import defaultdict
from typing import NamedTuple

from client import BASE, instructions, require, row, single, table
from formats import Cursor

TABLES = {
    'shot-origins': 'source index name list codes eventOffset frames fraction position key '
    'track tracks keys keyOffset firstAsFloat x y z '
    'ballTrack ballKeys ballKeyOffset ballFirstAsFloat ballX ballY ballZ',
}


class TrackKey(NamedTuple):
    track: int
    keys: int
    offset: int
    first: float
    xyz: tuple[float, float, float]


class Sample(NamedTuple):
    event_offset: int
    frames: int
    fraction: float
    position: float
    key: int
    tracks: int
    origin: TrackKey
    ball: TrackKey | None


def nearest(frames, fraction):
    """B3B1D7–250 for nonnegative positions: prefer the next key on an exact tie."""
    require(frames > 0 and math.isfinite(fraction) and 0 <= fraction <= 1, 'invalid frame or ratio')
    position = single(frames * fraction)
    lower = int(position)
    return position, lower + (position - lower >= 0.5)


class Layout(NamedTuple):
    # (track ordinal, key count) per target. Missing events have a layout but no sample.
    tracks: int
    spans: dict[bytes, tuple[int, int]]
    sample: Sample | None


DIVE_NAMES = (b'N_DIVECATCH_DIVE_1', b'N_DIVECATCH_DIVE_PASS_2')
BOARD_NAMES = tuple(
    b'N_REBOUND_' + direction + b'_HIGH' + variant
    for direction in (b'FRONT', b'BACK', b'LEFT', b'RIGHT')
    for variant in (b'', b'_2')
) + (b'N_JUMP_LOSEBALL_1', b'N_JUMP_LOSEBALL_2')
STEAL_NAMES = (
    b'N_STEAL_RIGHT_1',
    b'N_STEAL_LEFT_1',
    b'N_STAND_3SECOND_STEAL_1',
    b'N_STAND_3SECOND_STEAL_2',
    b'N_STAND_3SECOND_STEAL_3',
    b'N_BACKDOWN_STEAL_LEFT_1',
    b'N_BACKDOWN_STEAL_LEFT_2',
    b'B_STEAL_1',
    b'B_STAND_3SECOND_STEAL_1',
    b'B_STEAL_2',
)


def capture(src, bones, details, blocks):
    """Shot queries retain explicit samples only, as before."""
    for pair, layout in lookup(src, bones, details, blocks, b'ShootOut'):
        if layout.sample is not None:
            yield pair, layout.sample


def lookup(src, bones, details, blocks, event, labels=None):
    """Walk the first block in bone order. Never read a key on a fallback ratio."""
    targets = set()
    for name, _ in bones:
        if name in (b'ORIGIN', b'BALL'):
            require(name not in targets, f'ambiguous {name!r}: {src}')
            targets.add(name)
    if b'ORIGIN' not in targets:
        return
    for index, (detail, block) in enumerate(zip(details, blocks, strict=True)):
        offset, label, header, events = detail
        if labels is not None and label not in labels:
            continue
        order = next((i for i, (_, name) in enumerate(events) if name == event), None)
        if order is None and labels is None:
            continue
        event_base = offset + 65 + len(header) + 4
        track_base = event_base + 69 * len(events)
        (frames,) = struct.unpack_from('<i', header, 8)
        if order is not None:
            (fraction,) = struct.unpack('<f', events[order][0])
            position, key = nearest(frames, fraction)
        cur = Cursor(block)
        tracks = cur.count()
        if tracks != len(bones):
            # Some clips outside this selection (e.g. sap8 #50) have extra tracks. Do not assign them by ordinal.
            continue
        samples = {}
        spans = {}
        for track, (name, _) in enumerate(bones):
            start = cur.pos + 4
            keys = cur.array(32)
            if name not in targets:
                continue
            spans[name] = track, keys
            if order is None:
                continue
            require(key < keys, f'{name!r} key {key}/{keys}: {src}#{index}')
            at = start + key * 32
            first, *xyz = struct.unpack_from('<4f', block, at)
            require(all(math.isfinite(n) for n in (first, *xyz)), f'non-finite {name!r}: {src}#{index}')
            samples[name] = TrackKey(track, keys, track_base + at, first, tuple(xyz))
        cur.end()
        sample = None
        if order is not None:
            sample = Sample(
                event_base + 69 * order,
                frames,
                fraction,
                position,
                key,
                tracks,
                samples[b'ORIGIN'],
                samples.get(b'BALL'),
            )
        yield (src, index), Layout(tracks, spans, sample)


def checked_sample(clip, layout, marker):
    """Common 61-track player layout only. Tie the binary lookup back to the decoded clip."""
    events = [(i, e) for i, e in enumerate(clip.events) if e.name == marker]
    sample = layout.sample
    require(len(events) == int(sample is not None), 'marker count')
    require(
        layout.tracks == 61 and layout.spans == {b'ORIGIN': (59, clip.frames), b'BALL': (60, clip.frames)},
        'selected tracks',
    )
    if sample is not None:
        i, e = events[0]
        require(
            sample.ball is not None
            and sample.fraction == e.fraction
            and sample.frames == clip.frames
            and sample.event_offset == clip.offset + 65 + 342 + 4 + i * 69,
            'event location',
        )
        require((sample.position, sample.key) == nearest(clip.frames, e.fraction), 'nearest sample')
    return sample


def verify(c):
    for va, name in [(0x107E5BC, b'ORIGIN'), (0x107E5C4, b'ShootOut'), (0x107ECD0, b'BALL')]:
        require(c.pe.startswith(name + b'\0', va - BASE), f'position atom {name!r}')
    instructions(
        c,
        {
            0x49C0DD: 'push 0x107e5c4',
            0x49C106: 'push 0x107e5bc',
            0x49C144: 'movzx eax, byte ptr [edx + 0x5f8]',
            0x49C152: 'mov edx, dword ptr [ecx + 0x5f4]',
            0x49C166: 'call 0x534dc0',
            0x49C16D: 'mov dword ptr [ebp - 0xac], ecx',
            0x49C20A: 'push 0x107e5c4',
            0x49C233: 'push 0x107e5bc',
            0x49C271: 'movzx ecx, byte ptr [eax + 0x5f8]',
            0x49C27F: 'mov eax, dword ptr [edx + 0x5f4]',
            0x49C293: 'call 0x534dc0',
            0x49C29A: 'mov dword ptr [ebp - 0xac], edx',
            # Unlike the two time queries, these two position lookups take ECX from the target.
            0x4E9F31: 'push 0x107e5c4',
            0x4E9F5A: 'push 0x107ecd0',
            0x4E9F92: 'movzx ecx, byte ptr [ebp - 0xd]',
            0x4E9F97: 'mov edx, dword ptr [ebp - 0x3c]',
            0x4E9F9B: 'lea eax, [ebp - 0x14c]',
            0x4E9FA2: 'mov ecx, dword ptr [ebp + 8]',
            0x4E9FA5: 'mov ecx, dword ptr [ecx + 0x28]',
            0x4E9FA8: 'call 0x534dc0',
            0x4E9FB8: 'push 0x107e5c4',
            0x4E9FE1: 'push 0x107e5bc',
            0x4EA019: 'movzx edx, byte ptr [ebp - 0xd]',
            0x4EA01E: 'mov eax, dword ptr [ebp - 0x3c]',
            0x4EA022: 'lea ecx, [ebp - 0x140]',
            0x4EA029: 'mov edx, dword ptr [ebp + 8]',
            0x4EA02C: 'mov ecx, dword ptr [edx + 0x28]',
            0x4EA02F: 'call 0x534dc0',
            0x4EA03F: 'fld dword ptr [ebp - 0x148]',
            0x4EA045: 'fadd dword ptr [ebp - 0x13c]',
            0x4EA04B: 'fstp dword ptr [ebp - 0x148]',
            0x4EA05D: 'cmp dword ptr [ecx + 0x518], 0',
            0x4EA06B: 'mov eax, dword ptr [ebp - 0x14c]',
            0x4EA073: 'mov ecx, dword ptr [ebp - 0x148]',
            0x4EA07C: 'mov eax, dword ptr [ebp - 0x144]',
            0x4EA097: 'call 0x5dde50',
            0x4EA0CA: 'add eax, 0x598',
            0x5DDE5A: 'add eax, 0x58',
            0x5DDE71: 'mov ecx, dword ptr [edx + 0x64]',
            0x5DDE74: 'call 0x5544c0',
            0x5544CA: 'mov al, byte ptr [eax + 0x28]',
            0x5DDE7E: 'jne 0x5dde8e',
            0x5DDE86: 'fchs',
            0x5DDE8B: 'fstp dword ptr [edx + 0x58]',
            0x534E0D: 'call 0x43e550',
            0x534E26: 'call 0xb323e0',
            0x534E49: 'mov edx, dword ptr [ecx + 0x600]',
            0x534E57: 'call 0xb3b080',
            0x534E8E: 'call 0xb3b810',
            0xB44BE1: 'call 0xb45370',
            0xB44BEA: 'call 0xb45530',
            0xB4565A: 'call 0xb45940',
            0xB45A1F: 'push 0x20',
            0xB45A49: 'call 0xb45ab0',
            0xB45AD0: 'add edx, 4',
            0xB45AD8: 'call 0xb3c4d0',
            0xB3B113: 'imul ecx, ecx, 0x44',
            0xB3B175: 'fld1',
            0xB3B1B4: 'cmp ecx, dword ptr [ebp + 0x18]',
            0xB3B1CA: 'fld dword ptr [edx + eax*8]',
            0xB3B1D0: 'jmp 0xb3b1d4',
            0xB3B1D7: 'fild dword ptr [ecx + 0xc]',
            0xB3B1DA: 'fmul dword ptr [ebp - 0x10]',
            0xB3B1DD: 'fstp dword ptr [ebp - 0x18]',
            0xB3B1E3: 'call 0xfe0cf0',
            0xB3B1EE: 'add edx, 1',
            0xB3B243: 'fcomp qword ptr [ebp - 0x5c]',
            0xB3B248: 'test ah, 0x41',
            0xB3B24B: 'jne 0xb3b253',
            0xB3B27C: 'imul eax, eax, 0x34',
            0xB3B29F: 'imul eax, eax, 0xc',
            0xB3B2A5: 'add eax, dword ptr [ecx + 0x38]',
            0xB3B2AE: 'shl edx, 5',
            0xB3B2B6: 'lea edx, [ecx + edx + 4]',
            0xB3B82F: 'add eax, 0x24',
            0xB3B849: 'add ecx, 0xc',
            0xB3B89A: 'fdiv qword ptr [0x107dd48]',
            0xB3B8B6: 'call 0xb1a320',
            0xB3B8C7: 'call 0xb1a31a',
            0xB3B919: 'call 0x487cb0',
            0x49CB27: 'mov eax, dword ptr [ebp - 0xac]',
            0x49CB2F: 'mov ecx, dword ptr [ebp - 0xa8]',
            0x49CB38: 'mov eax, dword ptr [ebp - 0xa4]',
            0x49CB88: 'call 0x553d10',
            0x49CF8F: 'mov ecx, dword ptr [ebp - 0xac]',
            0x49CFF1: 'call 0x553d10',
            0x49D4F1: 'mov eax, dword ptr [ebp - 0xac]',
            0x49D552: 'call 0x553d10',
        },
    )


def selected(clips, pairs):
    """Aggregate references, not values: never deduplicate different files by motion name or XYZ."""
    rows = defaultdict(list)
    for (group, no, bank), items in sorted(clips.items()):
        if group != 12 and (group != 11 or no in pairs):
            continue
        for clip in items:
            if clip.event_time('ShootOut') is not None:
                rows[clip].append((bank, group, no))
    return rows


def report(c, samples, clips, pairs, record):
    verify(c)
    rows = selected(clips, pairs)
    for clip in rows:
        require((clip.source, clip.index) in samples, f'missing ORIGIN: {clip.key}')
    subset = {v: samples[v.source, v.index] for v in rows}
    n_files = len({v.source for v in rows})
    data = list(subset.values())
    require(data and all(s.ball and s.origin.keys == s.ball.keys == s.frames for s in data), 'shot key counts')
    geometry = {(s.origin.track, s.ball.track, s.tracks) for s in data}
    require(len(geometry) == 1, 'shot bone order varies')
    ((track, ball_track, tracks),) = geometry
    require(all(s.origin.first == s.ball.first for s in data), 'ORIGIN/BALL time mismatch')
    different = sum(s.origin.first != s.fraction for s in data)
    equal = sum(s.origin.first == single(s.key / s.frames) for s in data)
    ball_rows = []
    out = [
        '',
        '## 同一個 ShootOut，位置另算',
        '',
        '`49C166 / 49C293` 先查 `534DC0` L242426–242440，傳入 `ORIGIN`、`ShootOut`。`B3B080` L954125–954164 選中段後找第一筆同鍵事件。把幀數乘比例，存成單精度，再取最近整數（此處非負，恰在中間取較大者）。沒有除以 rate，也沒有加 0.1。',
        '',
        '按 `B44B90 → B45530 → B45940 → B45AB0` 重走第一組軌。以檔內 `ORIGIN`、`BALL` 的骨序 m 對同序軌；`B3B29F–2CA` 從第 k 筆取 XYZ。`keyOffset / ballKeyOffset` 是該筆 32 B 紀錄在 **SAP 內**的起點，XYZ 在其 +4/+8/+12。骨、軌和鍵索引皆從 0 算。',
        '',
        f'只取前節 11、12 走查詢且有 `ShootOut` 的 {sum(map(len, rows.values()))} 列。依來源和段號去重，得到 {n_files} 份檔、{len(data)} 段；各有 {tracks} 軌，`ORIGIN` m={track}、`BALL` m={ball_track}，兩軌鍵數都等於幀數。`shot-origins.tsv` 合併同一段的動作碼，不合併同名異段。無鍵時位置函式用預設比例 1，這裡不取樣，也不以時間查詢的 0 代入。',
        '',
        f'兩軌同一 k 的鍵首 4 B 試讀為 float 都相等，{equal} 段等於單精度的 k / 幀數；對照事件比例則有 {different} 段不同。下表列出這些差異和幾組對照。',
    ] + table('段', '碼', '幀數', '事件比例', '乘積', 'k', '鍵首 float', 'keyOffset', 'ORIGIN 鍵內 XYZ')
    for clip, s in sorted(subset.items(), key=lambda item: (item[0].source, item[0].index)):
        refs = rows[clip]
        banks = ','.join(sorted({b for b, _, _ in refs}))
        codes = ','.join(f'{g}:{n}' for _, g, n in refs)
        require(
            clip.frames == s.frames and clip.event_time('ShootOut') == s.fraction * s.frames / clip.rate,
            f'ORIGIN timeline {clip.key}',
        )
        origin, ball = s.origin, s.ball
        values = (
            s.event_offset,
            s.frames,
            s.fraction,
            s.position,
            s.key,
            origin.track,
            s.tracks,
            origin.keys,
            origin.offset,
            origin.first,
            *origin.xyz,
            ball.track,
            ball.keys,
            ball.offset,
            ball.first,
            *ball.xyz,
        )
        record(
            'shot-origins',
            clip.source,
            clip.index,
            clip.name,
            banks,
            codes,
            *(format(v, '.9g') if isinstance(v, float) else v for v in values),
        )
        hook = any(g == 12 and n in (1, 21, 22) for _, g, n in refs)
        if origin.first != s.fraction or hook or any(g == 11 and n in (115, 118) for _, g, n in refs):
            out.append(
                row(
                    clip.key,
                    codes,
                    s.frames,
                    f'{s.fraction:.9f}',
                    f'{s.position:.6f}',
                    s.key,
                    f'{origin.first:.9f}',
                    origin.offset,
                    ', '.join(f'{n:.6g}' for n in origin.xyz),
                )
            )
            if hook:
                ball_rows.append(
                    row(clip.key, codes, s.key, ball.offset, ', '.join(f'{v:.7g}' for v in ball.xyz))
                )
    out += (
        [
            '',
            '`B3B810` L954327–954348 還要看物件縮放、繞 Y 軸的旋轉、平移。`49CB27 / 49CF8F / 49D4F1` 有取三格局部值交給 [553D10](solutions.md) 的路徑。這些檔內值不能直接當球場座標；也未證明執行時合併後仍選此段、同一骨序及同一組軌。',
            '',
            '### 火鍋分支改用誰的位置',
            '',
            '`4E9590` L210320–210324、210559–210579：在下節時間條件之內，`4E9FA8 / 4EA02F` 都從參數 `[ebp+8]` 的 +40 取 **被防守者** 作 `534DC0` 的 ECX，分別查 `BALL`、`ORIGIN` 的 `ShootOut`。這裡與兩次時間查詢的 ECX 不同。',
            '',
            '`4EA03F–4B` 只把第二次結果的 y 加進第一次的 y。若球 +1304 有解，`4EA097 → 5DDE50` L330411–330416 把 `(BALL.x, BALL.y + ORIGIN.y, BALL.z)` 寫到解 +88…+96；管理器 +40 為零再反轉 x。兩個向量都已經過變換，不能把下表和上表的原值直接相加代入。`4EA0BF` 再以 u 查曲線，結果存防守者 +1432…+1440。',
        ]
        + table('段', '碼', 'k', 'ballKeyOffset', 'BALL 鍵內 XYZ')
        + ball_rows
    )
    return out
