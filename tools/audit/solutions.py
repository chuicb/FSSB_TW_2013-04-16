"""Index the simulator's two ordered solution lists per sector. No random draws or client execution."""

import math
import re
import struct
from bisect import bisect_right
from collections import Counter
from dataclasses import dataclass
from decimal import Decimal

from client import BASE, instructions, publish, require, row, single, table

SET = 'simulator/shootsolutionset.bml'
TABLES = {
    'sectors': 'sector xml source sha256 range angle success fail airIndices curves zeroTime emptyCurves otherSector',
    'solutions': 'sector list index child source airball curves time sumDt delta delta32 initX initY initZ dXZ yaw16 nominalSector maxJoinError endError',
    'curves': 'sector list index segment dt sumDt sum32 startError endX endY endZ nominalEvent',
}


def numbers(text, count):
    tokens = (text or '').split()
    require(
        len(tokens) == count and all(re.fullmatch(r'-?\d+\.\d{6}', x) for x in tokens),
        f'curve data: {text}',
    )
    return tuple(map(Decimal, tokens))


@dataclass(frozen=True)
class Grid:
    distances: tuple[float, ...]
    degrees: tuple[float, ...]

    def __post_init__(self):
        for values, cap in ((self.distances, 20), (self.degrees, 360)):
            require(
                values and values[-1] < cap and all(x < y for x, y in zip((0, *values), values)),
                'sector thresholds',
            )

    @property
    def ticks(self):
        # The table and the direction vector deliberately use different multipliers.
        return tuple(int(d / 360 * 65536) for d in self.degrees)

    @property
    def near_count(self):
        return len(self.distances) * (1 + len(self.degrees))

    @property
    def far_edges(self):
        start = self.distances[-1]
        return tuple(start + (20 - start) * i / 5 for i in range(5))

    def sector(self, distance, tick):
        """553D10 after the *separate* exact 3-vector test. A horizontal distance of 0 isn't enough."""
        require(
            math.isfinite(distance) and distance >= 0 and 0 <= tick <= 65535,
            'sector input',
        )
        ring = bisect_right(self.distances, distance)
        if ring == len(self.distances):
            return self.near_count + bisect_right(self.far_edges, distance)
        angle = 0 if tick > 49152 else bisect_right(self.ticks, tick)
        return ring * (1 + len(self.degrees)) + angle + 1

    def nominal(self, position):
        """Diagnostic only: use the unshifted init as if it were the caller position, goal at +10.5."""
        x, y, z = position
        dx, dz = 10.5 - float(x), -float(z)
        if (dx, float(y), dz) == (0, 2.9, 0):
            return 0.0, '', 0
        distance = math.hypot(dx, dz)
        tick = int(math.atan2(dx, dz) * 65535 / math.tau) & 0xFFFF
        return distance, tick, self.sector(distance, tick)

    def label(self, key):
        if key == 0:
            return '三軸相等', '–'
        if key > self.near_count:
            i = key - self.near_count - 1
            edges = self.far_edges
            return (
                f'[{edges[i]:g}, {edges[i + 1] if i + 1 < len(edges) else "∞"})',
                '不分角',
            )
        i, j = divmod(key - 1, 1 + len(self.degrees))
        d = (0, *self.distances)
        a = (0, *self.ticks, 49153)
        return f'[{d[i]:g}, {d[i + 1]:g})', f'{a[j]}–{a[j + 1] - 1}' + (' 或 >49152' if j == 0 else '')


def manifest(root):
    distance, angle, *sectors = root
    require(
        root.tag == 'root' and (distance.tag, angle.tag) == ('distance_range', 'angle_range'),
        SET,
    )
    require(
        all(v.tag == 'distance' for v in distance) and all(v.tag == 'degree' for v in angle),
        SET,
    )
    grid = Grid(*(tuple(float(numbers(v.text, 1)[0]) for v in node) for node in (distance, angle)))
    paths = []
    for i, sector in enumerate(sectors):
        # +56/+72 are appended in file order, whereas +28 uses the declared index.
        require(
            sector.tag == 'sector' and sector.findtext('index') == str(i),
            f'sector order {i}',
        )
        xml = sector.findtext('path')
        require(xml == f'shoot_{i}.xml', f'sector path {i}')
        paths.append(('simulator/' + xml, 'simulator/' + xml.removesuffix('.xml') + '.bml'))
    require(len(paths) == grid.near_count + 6, 'allocated sectors')
    return grid, paths


def max_diff(left, right):
    return max(abs(x - y) for x, y in zip(left, right, strict=True))


@dataclass(frozen=True)
class Segment:
    dt: Decimal
    total: Decimal
    total32: float
    start_error: Decimal
    end: tuple[Decimal, ...]
    coefficients: tuple[Decimal, ...]  # x, y, z triples; retain the BML values before float storage


@dataclass(frozen=True)
class Solution:
    child: int
    tag: str
    index: int
    air: bool
    duration: Decimal
    start: tuple[Decimal, ...]
    segments: tuple[Segment, ...]
    end_error: Decimal
    finish: tuple[Decimal, ...]
    exit_velocity: tuple[Decimal, ...]

    @property
    def total(self):
        return self.segments[-1].total if self.segments else Decimal(0)

    @property
    def delta32(self):
        return (self.segments[-1].total32 if self.segments else 0) - single(self.duration)


def parse(child, node, index):
    key = (node.tag, index)
    require(node.tag in ('success', 'fail'), f'wrong list {key}')
    curves = node.findall('curve')
    require(
        [x.tag for x in node] == ['init', 'time', 'airball', *(['curve'] * len(curves)), 'fin'],
        f'nodes {key}',
    )
    air = node.findtext('airball')
    require(air in ('true', 'false'), f'airball {key}')
    (duration,) = numbers(node.findtext('time'), 1)
    require(duration >= 0, f'negative duration {key}')
    start = last = numbers(node.findtext('init/position'), 3)
    velocity = numbers(node.findtext('init/velocity'), 3)
    finish = numbers(node.findtext('fin/position'), 3)
    exit_velocity = numbers(node.findtext('fin/velocity'), 3)  # not necessarily the last derivative
    total, total32 = Decimal(0), 0.0
    segments = []
    for i, curve in enumerate(curves):
        dt, *xyz = numbers(curve.text, 10)
        require(dt >= 0, f'negative dt {key}')
        # L330574–330580 uses the *local* time. No release, airball, or mirror correction here.
        error = max_diff(last, xyz[2::3])
        if not i:
            require(error == 0 and tuple(xyz[1::3]) == velocity, f'init mismatch {key}')
        last = tuple(a * dt * dt + b * dt + c for a, b, c in zip(xyz[::3], xyz[1::3], xyz[2::3], strict=True))
        total += dt
        total32 = single(total32 + single(dt))
        segments.append(Segment(dt, total, total32, error, last, tuple(xyz)))
    require(abs(duration - total) <= Decimal('0.000001'), f'time mismatch {key}')
    return Solution(
        child,
        node.tag,
        index,
        air == 'true',
        duration,
        start,
        tuple(segments),
        max_diff(finish, last),
        finish,
        exit_velocity,
    )


def lists(root):
    require(root.tag == 'root', 'solution root')
    by_tag = Counter()
    for child, node in enumerate(root):
        yield parse(child, node, by_tag[node.tag])
        by_tag[node.tag] += 1
    require(by_tag['success'] and by_tag['fail'], 'empty solution list')


def pool(items, value, mode):
    """Return selectable indices in their own list, not DOM offsets, weights, or observed frequencies."""
    subset = [x for x in items if x.tag == ('success' if value > 0 else 'fail')]
    if value <= 0 and mode in (0, 1):
        subset = [x for x in subset if x.air == bool(mode)] or subset
    return [x.index for x in subset]


def render_tag(sector, success, air, last, x):
    """5DE830: label candidate for an unshifted segment end, not a playback/score simulation."""
    if last and sector == 0:
        return 'DunkGoalIn' if success else 'DunkNoGoal'
    if last and success:
        return 'GoalIn'
    if abs(x - Decimal('10.68')) < Decimal('0.02'):
        return 'CollBoard'
    return '' if air else 'CollRim'


def verify(c):
    wide = {
        0x55164C: (0x1081014, 'root/distance_range/distance'),
        0x551855: (0x1080FE0, 'root/angle_range/degree'),
        0x551B0A: (0x1080FC0, 'root/sector'),
        0x551C1A: (0x1080FB4, 'index'),
        0x551CA0: (0x1080FA8, 'path'),
        0x552E3F: (0x1081084, 'root/success'),
        0x55301A: (0x1081070, 'root/fail'),
        0x5DBE4A: (0x1086E10, './init/position'),
        0x5DBFCF: (0x1086DF0, './init/velocity'),
        0x5DC166: (0x1086DE0, './time'),
        0x5DC28E: (0x1086DCC, './airball'),
        0x5DC3B6: (0x1086DBC, './curve'),
        0x5DC5DD: (0x1086D7C, './fin/position'),
        0x5DC7AB: (0x1086D5C, './fin/velocity'),
    }
    for addr, path in wide.values():
        require(c.pe.startswith((path + '\0').encode('utf-16le'), addr - BASE), path)
    require(
        c.pe.startswith(b'simulator\0', 0x1080F9C - BASE)
        and c.pe.startswith(b'shootsolutionset.bml\0', 0x1080F84 - BASE),
        SET,
    )
    require(
        c.pe.startswith(b' '.join([b'%f'] * 10) + b'\0', 0x1086D9C - BASE),
        'curve fields',
    )
    labels = {
        0x5DEBBB: (0x1086EC4, 'DunkGoalIn'),
        0x5DEC08: (0x1086EB8, 'DunkNoGoal'),
        0x5DEC4A: (0x1086EB0, 'GoalIn'),
        0x5DEC95: (0x1086E90, 'CollBoard'),
        0x5DECB6: (0x1086E88, 'CollRim'),
    }
    for va, label in labels.values():
        require(c.pe.startswith(label.encode('ascii') + b'\0', va - BASE), label)
    for va, fmt, value in (
        (0x1086EA8, 'd', single(10.68)),
        (0x1086EA0, 'd', 0.02),
        (0x1080FD8, 'd', 360),
        (0x107DD48, 'd', 65536),
        (0x10BA608, 'd', 65535),
        (0x107E408, 'd', math.tau),
        (0x107E480, 'f', 20),
        (0x107A3B8, 'd', 5),
        (0x1079E80, 'f', single(-9.8)),
    ):
        require(
            struct.unpack_from('<' + fmt, c.pe, va - BASE)[0] == value,
            f'solution constant {va:X}',
        )
    instructions(
        c,
        {
            **{pc: f'push {addr:#x}' for pc, (addr, _) in wide.items()},
            0x551509: 'push 0x1080f9c',
            0x551521: 'push 0x1080f84',
            0x55155A: 'call 0x5515c0',
            0x5519FE: 'fdiv qword ptr [0x1080fd8]',
            0x551A04: 'fmul qword ptr [0x107dd48]',
            0x551A0A: 'call 0xfe0cf0',
            0x551A90: 'add eax, 6',
            0x551ABA: 'push 0x18',
            0x551EEF: 'mov byte ptr [ecx - 3], 0x62',
            0x551FCD: 'call 0x552da0',
            0x552F1A: 'push 1',
            0x552F53: 'call 0x5dbdd0',
            0x552F62: 'call 0x5dece0',
            0x552FAA: 'call 0x555040',
            0x5530F8: 'push 0',
            0x55314C: 'call 0x5dbdd0',
            0x55315B: 'call 0x5dece0',
            0x55316F: 'lea ecx, [eax + ecx + 0xc]',
            0x5531C0: 'call 0x555040',
            0x5531CB: 'call 0x5ded00',
            0x553221: 'call 0x5547b0',
            0x553233: 'call 0x5547b0',
            0x5DBE35: 'mov byte ptr [ecx + 9], dl',
            0x5DC253: 'fstp dword ptr [eax + 4]',
            0x5DC382: 'mov byte ptr [ecx + 8], al',
            0x5DC54B: 'push 0x1086d9c',
            0x5DC599: 'call 0x5563c0',
            0x5DECED: 'mov dword ptr [eax + 0xc], ecx',
            0x5DED0A: 'mov al, byte ptr [eax + 8]',
            0x5DDFBA: 'mov al, byte ptr [eax + 9]',
            0x5DE81A: 'fld dword ptr [eax + 4]',
            # 447BA0: a constant branch skips the apparent third (6.3) setting.
            0x447BE7: 'mov edx, 1',
            0x447BEC: 'test edx, edx',
            0x447BEE: 'je 0x447c9f',
            0x447C33: 'add edx, 0x54',
            0x447EFA: 'add eax, 0xa0',
            0x553885: 'mov ecx, dword ptr [eax + 0x20]',
            0x553894: 'sub edx, 1',
            0x5538B9: 'jge 0x553ac8',
            0x553AE0: 'jge 0x553d04',
            0x553A9F: 'fstp dword ptr [eax + 0x14]',
            0x553CD5: 'fstp dword ptr [edx + 0x14]',
            0x553D30: 'fchs',
            0x553D40: 'call 0x447ef0',
            0x553D96: 'mov dword ptr [ecx], 0',
            0x553DB9: 'call 0x487d10',
            0x553DC8: 'call 0xb33d20',
            0x553DD6: 'and eax, 0xffff',
            0xB33D40: 'call 0xb33bd0',
            0xB33D48: 'fmul qword ptr [0x10ba608]',
            0xB33D4E: 'fdiv qword ptr [0x107e408]',
            0xB33D54: 'call 0xfe0cf0',
            0x553E90: 'test ah, 0x41',
            0x553F13: 'fld dword ptr [0x107e480]',
            0x553F22: 'fdiv qword ptr [0x107a3b8]',
            0x554084: 'jge 0x554088',
            0x554093: 'cmp dword ptr [ebp - 0x1c], 0xc000',
            0x55409A: 'jle 0x5540a3',
            0x5540CF: 'jle 0x55410e',
            0x55412D: 'add edx, dword ptr [eax + 0x38]',
            0x554151: 'jle 0x55418b',
            0x5541E7: 'add edx, dword ptr [eax + 0x48]',
            0x55420B: 'jle 0x554245',
            0x5542CD: 'call 0x5542e0',
            0x554320: 'cmp dword ptr [ebp + 0xc], 0',
            0x554324: 'jle 0x5543ba',
            # 540830 supplies the fail-list preference, not the success flag.
            0x49CAFC: 'mov ecx, dword ptr [eax + 0x62c]',
            0x49CB09: 'call 0x540830',
            0x49CB0E: 'push eax',
            0x540856: 'cmp edx, 0x39',
            0x540865: 'cmp ecx, 0x14',
            0x540874: 'cmp eax, 0x2e',
            0x54088F: 'cmp eax, 2',
            0x540894: 'call 0xaeaa00',
            0x540899: 'and eax, 0x80000003',
            0x5408A5: 'cmp eax, 3',
            0x5408E2: 'call 0x53ad80',
            0x54092F: 'call 0x53a560',
            0x540934: 'fstp dword ptr [ebp - 8]',
            0x540937: 'cmp dword ptr [ebp - 0xc], 0',
            0x54093D: 'fld dword ptr [ebp - 8]',
            0x540940: 'fcomp qword ptr [0x107ab28]',
            0x540948: 'test ah, 5',
            0x54094B: 'jp 0x54096f',
            0x54094D: 'call 0xaeaa00',
            0x540953: 'mov ecx, 0x14',
            0x540958: 'idiv ecx',
            0x54095A: 'cmp edx, 3',
            0x540975: 'cmp dword ptr [ebp - 0x14], 6',
            0x5409F5: 'cmp ecx, 0x15',
            0x540A04: 'cmp eax, 0x16',
            0x540A36: 'mov eax, dword ptr [ebp - 4]',
            0x540A3D: 'xor eax, eax',
            0x480CF7: 'call 0x5de030',
            0x5DE06C: 'fld dword ptr [0x1079e80]',
            0x5DE1D8: 'fstp dword ptr [ebp - 0xc]',
            0x5DE1F1: 'fsub dword ptr [ebp - 0x10]',
            0x5DE211: 'fadd dword ptr [edx + 0xc]',
            0x5DE233: 'fadd dword ptr [eax + 0x18]',
            0x5DE256: 'fadd dword ptr [ecx + 0x24]',
            0x5DE265: 'call 0x5ded00',
            **{pc: f'push {addr:#x}' for pc, (addr, _) in labels.items()},
            0x5DEA3F: 'fstp dword ptr [ebp - 0x44]',
            0x5DEB85: 'cmp dword ptr [ecx + 0xc], 0',
            0x5DEB91: 'call 0x5ddfb0',
            0x5DEBB6: 'cmp dword ptr [ebp - 0x2c], edx',
            0x5DEBD3: 'cmp dword ptr [eax + 0xc], 0',
            0x5DEBDF: 'call 0x5ddfb0',
            0x5DEC03: 'cmp dword ptr [ebp - 0x2c], ecx',
            0x5DEC20: 'call 0x5ddfb0',
            0x5DEC45: 'cmp dword ptr [ebp - 0x2c], edx',
            0x5DEC59: 'fld dword ptr [ebp - 0x44]',
            0x5DEC5C: 'fsub qword ptr [0x1086ea8]',
            0x5DEC88: 'fcomp qword ptr [0x1086ea0]',
            0x5DEC93: 'jp 0x5deca4',
            0x5DECAA: 'call 0x5ded00',
            0x5DECB4: 'jne 0x5decc3',
            0x5DECC3: 'mov al, 1',
            0x914DB8: 'call 0x5de830',
            0x5DE5F4: 'fchs',
        },
    )


def direct_calls(c):
    lines = [
        '',
        '## 誰在選表，誰只按索引取表',
        '',
        '逐一驗證 `.text` 的 E8 落在指令邊界；C 行按呼叫者列候選集，不能按順序硬配。下表只數直接呼叫，不是命中數或播放數。',
    ] + table('目標', '所在函式', 'PE 呼叫點', 'C 行')
    targets = {0x553D10, 0x5542E0, 0x5DE030, 0x5DE830}
    for dest, pcs in sorted(c.xrefs(targets).items()):
        instructions(c, {pc: f'call {dest:#x}' for pc in pcs})
        for fn in sorted({c.fn_at(pc) for pc in pcs}):
            addrs = [f'{pc:X}' for pc in pcs if c.fn_at(pc) == fn]
            calls = [str(i) for i in range(c.line[fn] + 2, c.stops[fn]) if f'sub_{dest:X}(' in c.lines[i]]
            require(
                len(addrs) == len(calls) + (fn == 0x49BDC0 and dest == 0x553D10),
                f'call sites {fn:X} → {dest:X}',
            )
            lines.append(row(f'{dest:X}', f'{fn:X}', ', '.join(addrs), ', '.join(calls)))
    return lines


def signs(values):
    counts = Counter((v > 0) - (v < 0) for v in values)
    return ' / '.join(str(counts[sign]) for sign in (-1, 0, 1))


def report(c, sc, record, check):
    verify(c)
    grid, paths = manifest(sc.game_config[SET])
    require(grid == Grid((2.3, 3.5, 4.8, 6.0, 7.5), (34, 70, 106, 142)), 'sector ranges')
    unused = {s for s in sc.game_config if s.startswith('simulator/')} - {
        SET,
        *(s for _, s in paths),
    }
    require(
        unused == {'simulator/shoot.bml', 'simulator/simulator.bml'},
        'unindexed simulator markup',
    )
    rows, all_items = [], []
    changes, labels = Counter(), Counter()
    blanks = []
    for key, (xml, src) in enumerate(paths):
        require(
            sc.refs[SET, 'simulator.path', xml] == 1 and sc.ref_status('simulator.path', xml) == '轉 bml',
            xml,
        )
        items = list(lists(sc.game_config[src]))
        all_items.extend(items)
        hits = pool(items, 1, 2)
        misses = pool(items, 0, 2)
        air = [x.index for x in items if x.air]
        require(not any(x.air and x.tag == 'success' for x in items), src)
        require(pool(items, 0, 1) == (air or misses), src)
        require(pool(items, 0, 0) == ([i for i in misses if i not in air] or misses), src)
        n_curves = sum(len(x.segments) for x in items)
        other = 0
        for item in items:
            distance, tick, sector = grid.nominal(item.start)
            if sector != key:
                changes[key, sector] += 1
                other += 1
            ident = key, item.tag, item.index
            if not item.segments:
                blanks.append(':'.join(map(str, ident)))
            for i, seg in enumerate(item.segments):
                label = render_tag(
                    key,
                    item.tag == 'success',
                    item.air,
                    i + 1 == len(item.segments),
                    seg.end[0],
                )
                labels[item.tag, label] += 1
                record(
                    'curves',
                    *ident,
                    i,
                    seg.dt,
                    seg.total,
                    f'{seg.total32:.9g}',
                    f'{seg.start_error:.9f}',
                    *(f'{v:.9f}' for v in seg.end),
                    label,
                )
            join_error = max((s.start_error for s in item.segments[1:]), default=None)
            record(
                'solutions',
                *ident,
                item.child,
                src,
                int(item.air),
                len(item.segments),
                item.duration,
                item.total,
                item.total - item.duration,
                f'{item.delta32:.9g}',
                *item.start,
                f'{distance:.6f}',
                tick,
                sector,
                '' if join_error is None else f'{join_error:.9f}',
                f'{item.end_error:.9f}' if item.segments else '',
            )
        band, angle = grid.label(key)
        indices = ','.join(map(str, air))
        zero = sum(x.duration == 0 for x in items)
        empty = sum(not x.segments for x in items)
        record(
            'sectors',
            key,
            xml,
            src,
            sc.digests[src],
            band,
            angle,
            len(hits),
            len(misses),
            indices,
            n_curves,
            zero,
            empty,
            other,
        )
        rows.append(
            row(
                key,
                band,
                angle,
                len(hits),
                len(misses),
                indices or '–',
                n_curves,
                f'{zero} / {empty}',
                other,
            )
        )
    segments = [s for x in all_items for s in x.segments]
    join = max(s.start_error for s in segments)
    end = max(x.end_error for x in all_items if x.segments)
    counts = Counter(x.tag for x in all_items)
    # references.md counts the direct children of *all* simulator roots, not just the manifest.
    extra = Counter(child.tag for src in unused for child in sc.game_config[src])
    totals = {tag: sc.xml_keys['simulator', tag] for tag in ('success', 'fail')}
    for tag, n in totals.items():
        require(n == counts[tag] + extra[tag] and extra[tag] == 1, f'simulator {tag} totals')
    outside = sc.game_config['simulator/shoot.bml']
    require([child.tag for child in outside] == ['success', 'fail'] and not len(outside[1]), 'shoot.bml')
    out = (
        [
            '# 投籃分區、選表與曲線',
            '',
            '[判讀](../court.md) · [原始引用](references.md) · [工具](../../tools/audit/solutions.py)',
            '',
            f'`simulator.pak` 的 {len(paths)} 個 sector 共 **{len(all_items)}** 筆解：success {counts["success"]}、fail {counts["fail"]}（其中 airball {sum(x.air for x in all_items)}）。合計 {len(segments)} 段 curve。**這些是軌跡庫存，不是命中率。**',
            '',
            '## 由出手點分區',
            '',
            '`5514C0 → 5515C0` L255814–255824、255970–256206：`shootsolutionset.bml` 依序取兩串門檻及 `sector/index,path`，`551EEF` 改倒數第三個字元為 b。逐筆查 `simulator/shoot_N.bml`；同包 `shoot.bml`、`simulator.bml` 不在此索引中。',
            '',
            f'[資源總表](references.md)統計整包根節點下的標籤，故有 success {totals["success"]}、fail {totals["fail"]}。多出的各一筆都在未列入的 `shoot.bml`，其中 `fail` 甚至是空節點。不能當作另一個 sector。',
            '',
            f'`553D10` L257325–257399：必要時先反轉輸入 x；三軸等於 `447EF0` 給的目標才直接選第 0 區。否則用目標減輸入，y 歸零。角門檻用 `度 / 360 × 65536` 截斷：{list(grid.ticks)}；向量則是 `atan2(dx,dz) × 65535 / (2π)` 轉整數取低 16 位（`B33D20`、`553DD6`）。嚴格大於 49152 才重設角格為 0。',
            '',
            '近區依已跨過的距離門檻數 r、角門檻數 j，取 `5r+j+1`。距離達 7.5 後不再分角，餘下以 `(20−7.5)/5` 分段，超出 20 仍取末格。這不是二／三分分界。',
            '',
            '各列用 `sector` 連 `sectors.tsv`。success／fail 為筆數，air 是 **fail 內從 0 起的索引**；「零／空」為 time=0／無 curve。末欄只是假設把檔內 init 位置反投影到未平移、目標 `(10.5,2.9,0)` 時會落在別區的筆數。',
        ]
        + table(
            'sector',
            '水平距離',
            '方向碼',
            'success',
            'fail',
            'air 索引',
            '段',
            '零／空',
            '反投影異區',
        )
        + rows
    )
    out += [
        '',
        f'用十進位原值做幾何對照，有 {sum(changes.values())} 筆異區：'
        + '、'.join(f'{a}→{b} ×{n}' for (a, b), n in sorted(changes.items()))
        + '。真正分區輸入來自呼叫者；不能用模板 init 重編 sector。',
        '',
        '## 同一 sector 有兩套序號',
        '',
        '`552DA0` 先取 `root/success`（L256806–256841，傳 1），再取 `root/fail`（L256863–256912，傳 0）。`555040` 插在串列哨兵之前；`5542E0` 由首節點往後走。查表鍵是 **sector、list、index**，不是 XML 全部子節點的序號 `child`。',
        '',
        '- `5DBDD0` L329432–329699：解 +4 是 time，+8 是 airball，+9 才是 success 參數；+12 由 `5DECE0` 填 sector。+16/+28 是 init 位置、速度，+40/+52 是 fin，+88 是另填的起點，+100 指向管理器，+104 是曲線串列。',
        '- `553D10` L257402–257450：第七參數正值用 success；非正用 fail，第八參數為 0 優先非 air、1 優先 air，該子集空或其他值則從全部 fail 中選。子集保存原 fail 序號。`5542E0` L257462–257490 再以同一正值條件及索引取解，越界回空。',
        '- 例 `49CB09` 先把角色 +1580 傳給 `540830`，結果交第八參數。L247629–247667：11:57、子碼 20 或 46、12:2 看 `AEAA00() % 4 == 3`；其餘要 `53AD80` 回空且水平距離 < 8 才試 `% 20 == 3`（`54092F–54094D` 真正在比距離，不是 C 的常數 2.8）。若傳入 6，只保留 11:12…15、12:1 或 12:21…25 的結果，其他回 0。**這是失投時的選表偏好，不是投進的條件**。',
        '- `447BA0` L138377–138432、`447EF0`：模式欄 +4760 為 1 時正側 x 取 8.3，其他所列路徑取 10.5；`447BE7–447BEE` 常數 1 跳不進 6.3 那臂。`A0C6D0` L814045–814072 另有條件地傳負位移，`A13B60` L817328–817333 傳正位移。`553870` 的兩個外迴圈上界是數量 **減 1**（L257207–257274），31 格時只平移 0–29 的起終點 x 和段常數，不能假設 30 一定同步。',
        '',
        '## 時間與接縫',
        '',
        '`5DE030` L330561–330672：在 time 內依序累加 dt，取首個累積值 ≥ t 的段，局部時間 u = t − 前段累積。每段讀 10 個 float：dt 加三組 `(a,b,c)`，每軸算 `a·u² + b·u + c`。首段另依實際起點修正；airball 有自己的修正，還有 x 鏡射。超過 time 另由 fin 位置、速度及 y 加速度 −9.8 外推；回傳 0 不一定沒有寫座標。',
        '',
        f'- {sum(bool(x.segments) for x in all_items)} 筆有段，首段常數與一次項逐軸等於 init 位置與速度。{sum(s.dt == 0 for s in segments)} 段 dt=0。無段：{", ".join(blanks)}；保留空串列，不補點、不以 0 作除數。',
        f'- `Σdt − time` 依負／零／正計：原始十進位 {signs([x.total - x.duration for x in all_items])}（絕對差最多 0.000001）；若逐項及每次加法均取 binary32，為 {signs([x.delta32 for x in all_items])}。這是捨入對照，非實測步進。',
        f'- 用檔內十進位原係數計每段末點，不套動態修正。與下段常數的逐軸最大絕對差 {join:.9f}，與 fin 的最大差 {end:.9f}；不要求跨段速度連續。',
    ]
    out += [
        '',
        '## 曲線端點的 GoalIn 不是比分事件',
        '',
        '`914DB8` 是 `CRenderBall` 在 L695657–695704 逐次呼叫 `5DE830` 的位置，傳上次與本次時間及序號。後者先找跨過的段界（L330816–330851），再算段末座標及速度差，按 L330894–330923 決定寫哪個字串。這不是 `52EF50` 的角色動畫通知。',
        '',
        '1. 最後一段且 sector 0，依 success 選 DunkGoalIn 或 DunkNoGoal；其他 sector 的成功末段是 GoalIn。',
        '2. 剩下的端點若 x 與約 10.68 相差 **小於** 0.02，寫 CollBoard；否則非 air 才寫 CollRim。air 且沒寫字串仍可回 1，不能把它說成另一個事件。',
        '',
        '`curves.tsv` 的 `nominalEvent` 只以十進位原係數逐段代入，不平移，不排除 dt=0，也不測試時間是否跨過段界。空白表示這一支沒寫字串。成功軌跡也能有碰框、碰板的端點。',
    ] + table('所在串列', 'DunkGoalIn', 'DunkNoGoal', 'GoalIn', 'CollBoard', 'CollRim', '未寫')
    for tag in ('success', 'fail'):
        out.append(
            row(
                tag,
                *(
                    labels[tag, label]
                    for label in (
                        'DunkGoalIn',
                        'DunkNoGoal',
                        'GoalIn',
                        'CollBoard',
                        'CollRim',
                        '',
                    )
                ),
            )
        )
    out += direct_calls(c)
    out += [
        '',
        '`49BDC0` 的 `49CB88`、`49CFF1` 都出現同形選表；C 的 `LABEL_95`（L174968–174978，另見 L175026–175027）合併了分支。`5DE030` 的讀者還包括預估位置與繪圖，不能全當每幀球體更新。',
    ]
    publish('solutions.md', out, check)
