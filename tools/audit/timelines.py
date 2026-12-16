"""Bind SAMF clip/event offsets to the two manifest lists and the actual event-name queries."""

import math
import struct
from collections import Counter, defaultdict
from dataclasses import dataclass
from typing import NamedTuple

from assets import text
from client import BASE, instructions, publish, require, row, table
from outfits import byte_matches

MANIFEST = 'animation_list/amin_list.bml'
LINKS = '[判讀](../gameplay.md) · [動作碼](motions.md) · [預覽與角色](previews.md) · [事件與來源](timelines.md)'
TABLES = {
    'motion-files': 'list group file mode pack origin status source clips events',
    'timelines': 'source index offset name raw4 rate frames flags duration events distinct',
    'events': 'source index name ordinal offset event occurrence raw4 fraction position seconds',
    'event-calls': 'call fn atom event group no Clines names M F M_event F_event',
    'motions': 'group no ordinal condition call Cline name aux M F preview other numberedM numberedF',
}


class File(NamedTuple):
    group: str
    outer: int
    inner: int
    mode: str
    pack: str
    origin: str
    status: str
    source: str


class Event(NamedTuple):
    raw: bytes
    name: str
    fraction: float


@dataclass(frozen=True)
class Clip:
    source: str
    index: int
    offset: int
    name: str
    unknown: bytes
    rate: float
    frames: int
    flags: bytes
    events: tuple[Event, ...]

    @property
    def key(self):
        return f'{self.source}#{self.index}'

    def event_time(self, name):
        """B3B450 within one matched clip. Keep a miss distinct from a real time of zero."""
        if name == 'AnimEnd':
            return self.frames / self.rate
        for event in self.events:
            if event.name == name:
                return self.frames * event.fraction / self.rate
        return None


def decode(src, index, detail):
    offset, label, header, events = detail
    require(len(header) == 342, f'B44B90 header {src}')
    rate, frames = struct.unpack_from('<fi', header, 4)
    require(math.isfinite(rate) and rate > 0 and frames > 0, f'invalid timing {src}#{index}')
    # First NUL, not the often nonzero contents of fixed-size padding.
    for i in (12, 82, 147, 212, 277):
        require(header[i : i + 65].partition(b'\0')[0] == b'None', f'secondary name {src}#{index}')
    result = []
    for raw, name in events:
        (fraction,) = struct.unpack('<f', raw)
        require(math.isfinite(fraction), f'non-finite event {src}#{index}')
        result.append(Event(raw, text(name), fraction))
    return Clip(src, index, offset, text(label), header[:4], rate, frames, header[77:82], tuple(result))


def numbered(entries, family, name):
    """Probe the base and consecutive numbered candidates up to and including the first gap."""
    n = 1
    while True:
        pack = family if n == 1 else family + str(n)
        target = f'{pack}/{name}'
        yield target
        if target not in entries:
            return
        n += 1


def sources(sc):
    root = sc.game_config[MANIFEST]
    raw, _ = byte_matches(sc)
    require([e.tag for e in root] == ['sap_list', 'sap_f_list', 'skill_list'], 'animation manifest lists')
    for group, section in zip(('M', 'F', 'man'), root, strict=True):
        for i, pack in enumerate(section, 1):
            family = pack.attrib['name'].lower()
            require(pack.tag == 'filelist' and (i != 1 or len(pack) == 1), f'filelist {family}')
            for j, node in enumerate(pack, 1):
                require(node.tag == 'files' and node.text, family)
                target = f'{family}/{node.text.lower()}'
                src = raw.get((MANIFEST, 'animation_list.files', target), target)
                require(src in sc.timelines, f'not a SAP: {target}')
                yield File(group, i, j, 'BML', family, node.text, 'raw' if src != target else 'exact', src)
            if group == 'man':
                # 8523F0 uses the filelist's pack name but substitutes a literal for the rim.
                src = family + '/skill_rim.sap'
                require(src in sc.timelines, src)
                yield File('rim', i, 1, 'BML', family, 'skill_rim.sap', 'literal', src)
    for group, family, name in [
        ('M', 'sap', 'c_common_3.sap'),
        ('F', 'sap_f', 'c_female_1.sap'),
        ('man', 'skill', 'skill_man.sap'),
        ('rim', 'skill', 'skill_rim.sap'),
    ]:
        for i, src in enumerate(numbered(sc.entries, family, name), 1):
            yield File(
                group, i, 1, 'numbered', src.split('/')[0], name, 'exact' if src in sc.timelines else 'gap', src
            )
    for group, flag, family in [
        ('M', '11B69AC', 'sap_kbl'),
        ('M', '11B6A50', 'sap_mudo'),
        ('F', '11B69C0', 'sap_kara'),
        ('F', '11B6A4C', 'sap_fx'),
        ('F', '11B6A54', 'sap_tara'),
    ]:
        name = 'c_common_3.sap' if group == 'M' else 'c_female_1.sap'
        src = f'{family}/{name}'
        yield File(group, 0, 1, flag, family, name, 'exact' if src in sc.timelines else 'gap', src)


def verify(c):
    require((c.u32(0x1082B98), c.u32(0x1082B9C)) == (0xB3CB60, 0xB3CC60), 'DAnimation +8/+12')
    instructions(
        c,
        {
            0x57C969: 'call 0x58e1d0',
            0x57DB1F: 'call 0x58e1d0',
            0x57CFC2: 'call 0xb7c2d0',
            0x57D0E9: 'call 0xb7c490',
            0x85318F: 'call 0x58e1d0',
            0x85437D: 'call 0x58e1d0',
            0x853B01: 'call 0xb7c2d0',
            0x854989: 'call 0xb7c490',
            0xB7C4A3: 'mov eax, dword ptr [edx + 0xc]',
            0xB32BDB: 'call 0xfe0dc6',
            0x534D21: 'movzx eax, byte ptr [ebp + 0xc]',
            0x534D2E: 'call 0x43e550',
            0x534D5B: 'mov edx, dword ptr [ecx + 0x600]',
            0x534D65: 'call 0xb3b450',
            0x534D70: 'fadd qword ptr [0x107dda8]',
            0x534D9E: 'fld dword ptr [ebp - 0x24]',
            0xB3B57F: 'fild dword ptr [edx + 0xc]',
            0xB3B585: 'fdiv dword ptr [eax + 8]',
            0xB3B5E8: 'fild dword ptr [ecx + 0xc]',
            0xB3B5F4: 'fmul dword ptr [eax + ecx*8]',
            0xB3B5FA: 'fdiv dword ptr [edx + 8]',
        },
    )
    require(struct.unpack_from('<d', c.pe, 0x107DDA8 - BASE)[0] == 0.10000000149011612, 'event wrapper addend')


class Index:
    def __init__(self, sc):
        self.files = list(sources(sc))
        self.clips = {
            src: [decode(src, i, d) for i, d in enumerate(items)] for src, items in sorted(sc.timelines.items())
        }
        self.groups = defaultdict(lambda: defaultdict(list))
        self.cameras = {src: n for src, n, _ in sc.cameras}
        for items in self.clips.values():
            for clip in items:
                self.groups['all'][clip.name].append(clip)
        for f in self.files:
            if f.status == 'gap' or f.mode not in ('BML', 'numbered'):
                continue
            group = f.group if f.mode == 'BML' else '#' + f.group
            for clip in self.clips[f.source]:
                self.groups[group][clip.name].append(clip)

    def get(self, group, name):
        return self.groups[group].get(name, ())

    def hits(self, group, name, action):
        return [v for v in self.get(group, name) if v.source.startswith('actionslot/') == action]

    def cameras_for(self, name, action=False):
        packs = ['actionslot'] if action else ['skill', 'skill2', 'skill3']
        return [(p, self.cameras[key]) for p in packs if (key := p + '/' + name.lower()) in self.cameras]


def refs(clips):
    return ','.join(v.key for v in clips)


def decimal(n):
    return format(n, '.9g')


def file_report(idx, record):
    out = [
        '',
        '## 兩條選包路徑',
        '',
        'M／F 分別指 `sap_list`／`sap_f_list`，man 是 `skill_list`，rim 是同包固定名。BML 順序從 1 起，`包.檔` 保留多檔；同一檔跨清單可重複計。',
        'exact 按包／檔小寫，raw 另查 XML 的原始檔名 bytes，literal 是 `skill_rim.sap`。numbered 是非 BML 的連號探測，gap 是第一個未見候選。其餘五行是各有條件的附加包，不推定旗標開啟。',
        'BML 各組的「重名」按名稱逐字、同名至少兩段計。未在這些清單出現的 SAP 仍納入全庫比對。',
    ] + table('組', 'filelist', '來源數', '段數', '不同名', '重名', '事件')
    rows = []
    for group in ('M', 'F', 'man', 'rim'):
        subset = [v for v in idx.files if v.group == group and v.mode == 'BML']
        names = idx.groups[group]
        out.append(
            row(
                group,
                len({v.outer for v in subset}),
                len(subset),
                sum(map(len, names.values())),
                len(names),
                sum(len(v) > 1 for v in names.values()),
                sum(len(v.events) for clips in names.values() for v in clips),
            )
        )
    for f in idx.files:
        items = idx.clips.get(f.source, [])
        events = sum(len(v.events) for v in items)
        record('motion-files', *f, len(items), events)
        rows.append(
            row(
                f.group,
                f.mode,
                f'{f.outer}.{f.inner}' if f.outer else '–',
                f'`{f.source}`',
                f.status,
                len(items),
                events,
            )
        )
    return out + table('組', '途徑／旗標', '序', '包／檔', '比對', '段數', '事件') + rows


def event_report(idx, record):
    names = Counter()
    repeated = Counter()
    times = defaultdict(list)
    fractions = []
    flags = Counter()
    frame_counts = []
    labels = set()
    rates = Counter()
    beyond = []
    for items in idx.clips.values():
        for clip in items:
            frame_counts.append(clip.frames)
            rates[clip.rate] += 1
            flags[clip.flags.hex()] += 1
            labels.add(clip.name)
            seen = Counter()
            for j, e in enumerate(clip.events):
                # N + B44B90's 4 + B44C00's 338 + array count. Event ordinal is zero-based.
                offset = clip.offset + 65 + 342 + 4 + 69 * j
                value = clip.frames * e.fraction
                seconds = value / clip.rate
                seen[e.name] += 1
                names[e.name] += 1
                fractions.append(e.fraction)
                if seen[e.name] == 1:
                    times[e.name].append(seconds)
                elif seen[e.name] == 2:
                    repeated[e.name] += 1
                if not 0 <= e.fraction <= 1:
                    beyond.append(
                        row(
                            f'`{clip.key}`',
                            clip.name,
                            j,
                            e.name,
                            e.raw.hex(),
                            decimal(e.fraction),
                            decimal(seconds),
                            decimal(clip.frames / clip.rate),
                        )
                    )
                record(
                    'events',
                    clip.source,
                    clip.index,
                    clip.name,
                    j,
                    offset,
                    e.name,
                    seen[e.name],
                    e.raw.hex(),
                    decimal(e.fraction),
                    decimal(value),
                    decimal(seconds),
                )
            record(
                'timelines',
                clip.source,
                clip.index,
                clip.offset,
                clip.name,
                clip.unknown.hex(),
                decimal(clip.rate),
                clip.frames,
                clip.flags.hex(),
                decimal(clip.frames / clip.rate),
                len(clip.events),
                len(seen),
            )
    total = len(frame_counts)
    with_events = sum(bool(clip.events) for items in idx.clips.values() for clip in items)
    require(
        (len(idx.clips), total, len(fractions), len(labels)) == (310, 4630, 4167, 2258),
        'clip and event coverage',
    )
    out = (
        [
            '# SAP 來源、片段時長與事件查詢',
            '',
            LINKS,
            '',
            f'逐檔重讀 {len(idx.clips)} 份 SAMF，{total:,} 段、{len(labels):,} 種原名，{with_events:,} 段有事件。記憶體物件 `+8` 的 rate × 段數：{"、".join(f"{n:g}×{count:,}" for n, count in sorted(rates.items()))}；物件 `+12` 的 frames 範圍 {min(frame_counts)}–{max(frame_counts)}。五個後續名稱欄皆為 `None`。',
            '5-byte 區段（hex：段數）：'
            + '、'.join(f'`{flag}`：{n:,}' for flag, n in sorted(flags.items()))
            + '。',
            f'共 {names.total():,} 次事件、{len(names)} 種逐字鍵、{sum(map(len, times.values())):,} 個「段、鍵」組合，{repeated.total()} 組有多筆。`B3B450` 在一段內先遇到的同鍵即回傳，不是按時間排序。`AnimEnd` 是特判；`AniEnd` 是檔內另一個鍵。',
            '相對 `timelines.tsv` 的段起點，檔內 rate、frames 分別在 `+69`、`+73`，不是物件位移。時間為 `frames × fraction / rate` 的估值，未加 `534CF0` 常數或播放倍率。`events.tsv` 另保留檔內順序、原始小端 4 bytes、同鍵第幾次與相對 SAP 開頭位移。',
            '',
            '## 比例不在 0–1 的事件',
            '',
            '不剪裁，不據此認定一定觸發或資料已損壞。',
        ]
        + table('來源#段', '段名', '事件序', '鍵', '原值', '比例', '時間', '段長')
        + beyond
    )
    out += [
        '',
        '## 逐鍵統計',
        '',
        '段數只計含此鍵的段；重複指該段中此鍵多於一次。最小／最大只取各段檔內首筆。',
    ] + table('鍵', '出現', '段數', '重複', '最小', '最大')
    for name, n in sorted(names.items(), key=lambda x: (-x[1], x[0])):
        hits = times[name]
        out.append(row(f'`{name}`', n, len(hits), repeated[name], decimal(min(hits)), decimal(max(hits))))
    return out


def query_report(idx, game, sites, record):
    stats = defaultdict(Counter)
    exceptions = []
    pairs = set()
    for q in sites:
        pair = q.group, q.number
        static = None not in pair
        names = [v.name for v in game.get(pair, []) if v.condition != 'overwritten']
        if static:
            pairs.add(pair)
        fields = []
        matched = []
        t = stats[q.event]
        t['calls'] += 1
        t['group'] += q.group is not None
        t['pair'] += static
        t['name'] += bool(names)
        for group in ('M', 'F'):
            hits = [v for n in names for v in idx.get(group, n)]
            times = [v.key + '@' + decimal(value) for v in hits if (value := v.event_time(q.event)) is not None]
            t[group] += bool(times)
            fields.append(refs(hits))
            matched.append(','.join(times))
        record(
            'event-calls',
            f'{q.va:X}',
            f'{q.fn:X}',
            f'{q.atom:X}',
            q.event,
            *pair,
            ','.join(map(str, q.lines)),
            ','.join(names),
            *fields,
            *matched,
        )
        if static and (not all(matched) or not q.lines):
            exceptions.append(
                row(
                    f'{q.va:X}',
                    f'{q.fn:X}',
                    q.event,
                    f'{q.group}:{q.number}',
                    ','.join(names) or '–',
                    *('✓' if v else '–' for v in matched),
                    len(q.lines),
                )
            )
    total = sum(stats.values(), Counter())
    out = [
        '',
        '## 直接呼叫 `534CF0` 的事件鍵',
        '',
        f'{len(sites)} 個 PE 呼叫點，{len({s.fn for s in sites})} 個所在函式。取前一個 `B323E0` 的原鍵；只認直接 push 常數，兩參數皆固定時有 {len(pairs)} 種不同碼對。按「所在函式、事件、兩參數常數或非定值」分組核對 C 的呼叫數，重複不硬配行。',
        'M／F 欄按**點**計：固定碼對有對應選名，且該清單內至少一段同名、段內有此鍵。未知值不猜；缺鍵或多段同名時尤其不能當成實際回傳值。',
    ] + table('事件', 'PE 點', '固定組', '固定碼對', '可選名', 'M 有事件', 'F 有事件')
    for k, t in [*sorted(stats.items()), ('合計', total)]:
        out.append(row(k, *(t[v] for v in ('calls', 'group', 'pair', 'name', 'M', 'F'))))
    out += (
        [
            '',
            '### 固定碼對中，未在兩清單都見同鍵或沒有 C 呼叫行者',
            '',
            '「C 候選」為同組行數；0 表示 PE 獨有。完整明細見 `event-calls.tsv`。',
        ]
        + table('call', '所在', '事件', '碼對', '名稱', 'M', 'F', 'C 候選')
        + exceptions
    )
    return out


def verify_pass(c):
    """A single worked branch with a nonliteral second query. Leave the generic census unchanged."""
    for read, cmd in [(0x4D1860, 15), (0x4CE1A0, 16), (0x4CE230, 17), (0x4CE2C0, 18)]:
        instructions(
            c,
            {
                read - 0x3E: 'cmp dword ptr [ecx + 0x4f8], 1',
                read - 0x32: 'cmp dword ptr [edx + 0x5dc], 9',
                read - 0x26: 'cmp dword ptr [eax + 0x5dc], 0xa',
                read - 0x1A: 'mov edx, dword ptr [ecx + 0x5a4]',
                read - 0x11: 'cmp dword ptr [ebp - 8], 1',
                read: 'movzx edx, byte ptr [ecx + 0x2b8]',
                read + 7: 'test edx, edx',
                read + 9: f'je {read + 0x2D:#x}',
                read + 0xE: 'cmp dword ptr [eax + 0x5f4], 0x2a',
                read + 0x1A: 'cmp dword ptr [ecx + 0x5f4], 0x2b',
                read + 0x23: f'push {cmd:#x}',
                read + 0x28: 'call 0x4cd8b0',
            },
        )
    instructions(
        c,
        {
            0x4CD918: 'call 0x5813c0',
            0x4CD935: 'mov eax, dword ptr [edx + 0x154]',
            0x4CD95B: 'mov eax, dword ptr [edx + 0x61c]',
            0x4CD979: 'mov edx, dword ptr [ecx + 0x620]',
            0x4CD997: 'mov ecx, dword ptr [eax + 0x624]',
            0x4CD9B5: 'mov eax, dword ptr [edx + 0x628]',
            0x4CE143: 'ret 4',
            0x4CDCC4: 'call 0x57b2b0',
            0x4CDD84: 'call 0x53a510',
            0x4CDDB5: 'movzx eax, byte ptr [edx + 0x2b3]',
            0x4CDDC3: 'cmp dword ptr [ecx + 0x594], 5',
            0x4CDDD8: 'call 0x4cbf20',
            0x4CDE2B: 'mov dword ptr [ebp - 0x20], 3',
            0x4CDE32: 'cmp dword ptr [0x11b6a30], 0',
            0x4CDE44: 'movzx eax, byte ptr [edx + 0x32a]',
            0x4CDE5A: 'call 0x4b0aa0',
            0x4CDE66: 'mov dword ptr [ebp - 0x20], 7',
            0x4CDE95: 'cmp dword ptr [ebp - 0x68], 1',
            0x4CDEA8: 'fild dword ptr [ecx + 0x40]',
            0x4CDEAF: 'call 0x4b28c0',
            0x4CDFD5: 'mov dword ptr [ebp - 0x20], 2',
            0x4CE004: 'cmp dword ptr [ebp - 0x70], 1',
            0x4CE017: 'fild dword ptr [eax + 0x40]',
            0x4CE01E: 'call 0x4b28c0',
            **dict.fromkeys([0x4CDF26, 0x4CDFCB, 0x4CE095, 0x4CE13A], 'call 0x4a6430'),
            0x53A531: 'call 0x487d10',
            0x53A539: 'fstp dword ptr [edx]',
            0x4B28C7: 'fsubr qword ptr [0x107ddb0]',
            0x4B28CD: 'fmul qword ptr [0x107e6e0]',
            0x4B28D3: 'fsubr qword ptr [0x107e6d8]',
            0x4B28D9: 'fcomp qword ptr [0x107e6d0]',
            0x4CDF33: 'fcomp qword ptr [0x107e660]',
            0x4CDFA1: 'fcomp qword ptr [0x107e658]',
            0x4A648C: 'call 0x5813c0',
            0x4A656E: 'call 0x53c7a0',
            0x4A6578: 'je 0x4a6633',
            # The C listing calls 53B2E0 void. ST(0) survives the return and is used as numerator.
            0x53B30E: 'call 0x57b2b0',
            0x53B343: 'call 0x477f30',
            0x53B348: 'fldz',
            0x53B34A: 'fstp dword ptr [ebp - 8]',
            0x53B350: 'call 0x487d10',
            0x53B358: 'ret 4',
            0x4A65A5: 'call 0x53b2e0',
            0x4A65BC: 'fild dword ptr [ecx + 0x40]',
            0x4A65C3: 'fstp qword ptr [ebp - 0x340]',
            0x4A65C9: 'call 0x4a3e00',
            0x4A65D1: 'fdivr qword ptr [ebp - 0x340]',
            0x4A65D7: 'fadd qword ptr [0x107dda8]',
            0x4A65EC: 'call 0x53b2e0',
            0x4A6610: 'call 0x4a3e00',
            0x4A6618: 'fdivr qword ptr [ebp - 0x348]',
            0x4A661E: 'fadd qword ptr [0x107dda8]',
            0x4A6627: 'mov dword ptr [ebp - 0x3c], 0',
            0x4A6662: 'call 0x53b2e0',
            0x4A6674: 'fld dword ptr [edx + 0x120]',
            0x4A6696: 'call 0x4a3e00',
            0x4A669E: 'fdivr qword ptr [ebp - 0x350]',
            0x4A66B3: 'call 0x53b2e0',
            0x4A66C5: 'fld dword ptr [ecx + 0x120]',
            0x4A66E7: 'call 0x4a3e00',
            0x4A66EF: 'fdivr qword ptr [ebp - 0x358]',
            0x4A66F8: 'mov dword ptr [ebp - 0x3c], 1',
            0x4A6708: 'mov dword ptr [ecx + 0x690], edx',
            0x4A3E07: 'fmul qword ptr [0x107dda8]',
            0x4A3E0D: 'fadd qword ptr [0x107e688]',
            0x4A3E13: 'fadd dword ptr [ebp + 0xc]',
            0x53BD39: 'call 0x53b6d0',
            0x53BD6D: 'fcomp qword ptr [0x107ecb0]',
            0x53BD78: 'jne 0x53bd93',
            0x53BD7D: 'fcomp qword ptr [0x107ec60]',
            0x53BD88: 'jp 0x53bd93',
            0x53BD8A: 'mov eax, 2',
            # The apparent -6 write is skipped for equality: fldz vs 4A3D70's fldz.
            0x4A670E: 'cmp dword ptr [0x11b6858], 0',
            0x4A6721: 'cmp dword ptr [eax + 0x690], 0',
            0x4A3D73: 'fldz',
            0x4A6737: 'call 0x4a3d70',
            0x4A673C: 'fstp dword ptr [ebp - 0x60]',
            0x4A674E: 'call 0x4cbf20',
            0x4A6758: 'je 0x4a67b2',
            0x4A675A: 'fld dword ptr [ebp - 0x60]',
            0x4A675D: 'fldz',
            0x4A675F: 'fucompp',
            0x4A6761: 'fnstsw ax',
            0x4A6763: 'test ah, 0x44',
            0x4A6766: 'jnp 0x4a677a',
            0x4A676E: 'mov dword ptr [edx + 0x690], 0xfffffffa',
            0xAEAA2A: 'and edx, 0x7fff',
            0x4A677A: 'call 0xaeaa00',
            0x4A677F: 'and eax, 0x80000001',
            0x4A678B: 'add eax, 4',
            0x4A6794: 'imul eax, eax, -1',
            0x4A679D: 'mov dword ptr [ecx + 0x690], eax',
            0x4A67C9: 'cmp dword ptr [ecx + 0x690], 1',
            0x4A68A8: 'call 0xaeaa00',
            0x4A68AD: 'and eax, 0x80000003',
            0x4A68B9: 'add eax, 6',
            0x4A68C2: 'mov dword ptr [ecx + 0x690], eax',
            # Local -0x35 gets 10 or 25. Test mode and the second arm of 4A9EE0.
            0x4A6941: 'call 0x53bca0',
            0x4A6946: 'mov dword ptr [ebp - 0x5c], eax',
            0x4A6949: 'mov byte ptr [ebp - 0x35], 0xa',
            0x4A6953: 'cmp dword ptr [eax + 0x690], -6',
            0x4A695A: 'jne 0x4a6960',
            0x4A695C: 'mov byte ptr [ebp - 0x35], 0x19',
            0x4A6960: 'cmp dword ptr [ebp + 0xc], 7',
            0x4A6964: 'jne 0x4a6d8f',
            0x4A6D9E: 'sub edx, 1',
            0x4A6DBA: 'jmp dword ptr [eax*4 + 0x4a9ee0]',
            0x4A7D9A: 'cmp dword ptr [ebp - 0x3c], 0',
            0x4A7D9E: 'jle 0x4a8494',
            0x4A8494: 'cmp dword ptr [ebp + 0xc], 2',
            0x4A849A: 'cmp dword ptr [ebp + 0xc], 3',
            0x4A84E5: 'fstp dword ptr [ebp - 0x18]',
            0x4A8521: 'movzx edx, byte ptr [ebp - 0x35]',
            0x4A8525: 'push edx',
            0x4A8533: 'fstp dword ptr [ebp - 0x14]',
            0x4A853D: 'fld dword ptr [ebp - 0x10]',
            0x4A8540: 'fadd dword ptr [ebp - 0x18]',
            0x4A8543: 'fsub dword ptr [ebp - 0x14]',
            0x4A8546: 'fstp dword ptr [ebp - 0x30]',
            0x4A8585: 'fld dword ptr [ebp - 0x10]',
            0x4A858C: 'fld dword ptr [ebp - 0x30]',
            0x4A85C0: 'push 0x33',
            0x4A85C2: 'push 9',
            0x4A85CA: 'call 0x5137e0',
            0x513878: 'fld dword ptr [ebp + 0x28]',
            0x51387B: 'fstp dword ptr [ecx + 0x670]',
            0x513887: 'fld dword ptr [ebp + 0x2c]',
            0x51388A: 'fstp dword ptr [edx + 0x674]',
        },
    )
    require(c.u32(0x4A9EE4) == 0x4A7D9A, 'pass selector 2')
    for addr, value in [
        (0x107E688, 8.5),
        (0x107E6D0, 8.199999809265137),
        (0x107E6D8, 11.5),
        (0x107E6E0, 0.05000000074505806),
        (0x107E660, 12.0),
        (0x107E658, 18.0),
        (0x107ECB0, 135.0),
        (0x107EC60, 180.0),
    ]:
        require(struct.unpack_from('<d', c.pe, addr - BASE) == (value,), f'pass constant {addr:X}')
    stores = [
        pc for pc, op, arg in c.asm(0x4A6430) if op == 'mov' and arg.startswith('byte ptr [ebp - 0x35], ')
    ]
    require(stores == [0x4A6949, 0x4A695C], 'PassIn literal assignments')
    writes = [pc for pc, op, arg in c.asm(0x4A6430) if pc < 0x4A6953 and op == 'mov' and ' + 0x690],' in arg]
    require(writes == [0x4A6708, 0x4A676E, 0x4A679D, 0x4A68C2], 'explicit actor+1680 writes before selection')


def pass_report(idx, game, previews, sites):
    by_pc = {v.va: v for v in sites}
    send, receive = by_pc[0x4A84E0], by_pc[0x4A852E]
    require(
        (send.fn, send.event, send.group, send.number) == (0x4A6430, 'PassOut', 9, 51)
        and (receive.fn, receive.event, receive.group, receive.number) == (0x4A6430, 'PassIn', 7, None),
        'paired event calls',
    )
    (motion,) = game[9, 51]
    (preview,) = previews['D2', 24]
    require(motion.name == preview.name, 'pass example shares a name, not a segment')
    (man,) = idx.hits('man', motion.name, False)
    out = [
        '',
        '### 傳球實例：`4A84E0` 與 `4A852E`',
        '',
        f'`9:51` 與預覽 Kind 2、No 24 的 D 名都是 `{motion.name}`，但預覽人段 `{man.key}` 有 {man.frames} 幀、{len(man.events)} 個事件。下表只用 M／F 各自的場上候選。',
        '只算 `4A6430` 收到 2 或 3、`53BCA0` 依角度落入 case 2、`v169 ≤ 0` 的臂。能走到這裡還取決於動作狀態、對象及距離；見[實例條件](../gameplay.md)。',
        '`4A852E` 的號碼不是直接常數。只在這一例追到 `4A6949…4A695C` 的兩個寫入：`角色+1680` 為 −6 選 25，否則 10。`event-calls.tsv` 的 no 仍留空。',
        '**25 僅作條件對照。** `4A3D70` 固定回 0，與 0 比較相等時 `4A6766` 跳過直接寫 −6 的 `4A676E`。其餘明寫值為 0／1、−4／−5 或 6…9。只循這些寫入支持 10，未排除間接改寫。',
        '時間估值以秒列出。兩次 `534CF0` 在相減時各加的同一常數抵銷（未模擬浮點捨入）。末欄是 `4A8540…43` 加到原值的差，不是總時長。`51387B / 51388A` 分別存調整值與原值到 `角色+1648 / +1652`。保留 `7:25` 的同名段。',
    ] + table('清單', '9:51 段', '幀數', 'PassOut', '接球碼', '接球段', 'PassIn', '差')
    for group in ('M', 'F'):
        (throw,) = idx.get(group, motion.name)
        start = throw.event_time(send.event)
        for no in (10, 25):
            (choice,) = game[7, no]
            matches = idx.get(group, choice.name)
            require(start is not None and matches, f'pass example {group}/{no}')
            for catch in matches:
                end = catch.event_time(receive.event)
                require(end is not None, f'no PassIn in {catch.key}')
                out.append(
                    row(
                        group,
                        f'`{throw.key}`',
                        throw.frames,
                        decimal(start),
                        f'7:{no}',
                        f'`{catch.key}`',
                        decimal(end),
                        f'{start - end:+.6f}',
                    )
                )
    return out


def motion_report(idx, game, previews, record):
    preview_names = {v.name for vs in previews.values() for v in vs}
    scores = defaultdict(Counter)
    rows = []
    names = set()
    calls = set()
    aux = Counter()
    conditions = Counter()
    for (group, no), choices in game.items():
        t = scores[group]
        t['pairs'] += 1
        for j, choice in enumerate(choices, 1):
            name = choice.name
            names.add(name)
            calls.add(choice.va)
            conditions[choice.condition] += 1
            aux[choice.aux] += 1
            m, f, man, rim = (idx.get(k, name) for k in ('M', 'F', 'man', 'rim'))
            known = {v.key for vs in (m, f, man, rim) for v in vs}
            other = [v for v in idx.get('all', name) if v.key not in known]
            extra = [idx.get('#' + k, name) for k in ('M', 'F')]
            flags = [m, f, [*man, *rim], other, *extra]
            for key, li in zip(('M', 'F', 'preview', 'other', '#M', '#F'), flags, strict=True):
                t[key] += bool(li)
            t['none'] += not any(flags)
            t['both'] += bool(m and f)
            t['rows'] += 1
            record(
                'motions',
                group,
                no,
                j,
                choice.condition,
                f'{choice.va:X}',
                choice.line,
                name,
                choice.aux,
                *map(refs, flags),
            )
            rows.append(
                row(
                    group,
                    no,
                    choice.condition if choice.condition != 'direct' else '',
                    f'{choice.va:X}',
                    choice.line,
                    f'`{name}`',
                    '' if choice.aux is None else choice.aux,
                    *(len(v) or '–' for v in flags[:4]),
                )
            )
    require(len(game) == 1160 and len(calls) == 1095 and len(names) == 985, 'motion selectors')
    totals = sum(scores.values(), Counter())
    out = [
        '# `43E550` · 一般動作選名',
        '',
        LINKS,
        '',
        f'{len(game):,} 個碼對、{totals["rows"]:,} 列賦值、{len(calls):,} 處 `4459C0`、{len(names)} 種逐字名。其中 {len(preview_names & names)} 種也由 `445B00` 選到。兩張表不能按數字接合。',
        '每個碼對的名稱序列和可選輸出都經 C 與 PE 各算一次。空的 `a4` 是未見賦值，不是 0。條件欄的 flag 指 `11B6AF4`；overwritten、fallthrough 是同次路徑先後寫入。',
        f'一般 {conditions["direct"]:,} 列，條件 {conditions["flag=0"] + conditions["flag!=0"]} 列，先後覆寫 {conditions["overwritten"] + conditions["fallthrough"]} 列。a4 無／0／1／2：'
        + ' / '.join(f'{aux[v]:,}' for v in (None, 0, 1, 2))
        + '。',
        '',
        '## 依組統計',
        '',
        '第一欄數字是外層選值。除「碼對」外按賦值列計，不合併條件或覆寫。M、F 為兩份 BML 清單，#M、#F 為非 BML 的連號候選（不含額外旗標包）。兩邊指 M 與 F 都有；未見指全庫無原名。',
    ] + table('組', '碼對', '列', 'M', 'F', '兩邊', '#M', '#F', '未見')
    for g, t in [(g, scores[g]) for g in range(1, 56)] + [('合計', totals)]:
        out.append(row(g, *(t[k] for k in ('pairs', 'rows', 'M', 'F', 'both', '#M', '#F', 'none'))))
    out += (
        [
            '',
            '## 逐碼選名',
            '',
            '最後四欄為同一原名的段數。預覽含 skill_list 的人與同包框；其他是上述來源以外。各清單可重合，不可直接相加。段定位見 `motions.tsv`（檔#零基序號）。',
        ]
        + table('組', '號', '條件', 'call', 'C 行', '名稱', 'a4', 'M', 'F', '預覽', '其他')
        + rows
    )
    return out


def report(c, idx, game, previews, sites, record, check):
    verify(c)
    verify_pass(c)
    out = event_report(idx, record) + query_report(idx, game, sites, record)
    out += pass_report(idx, game, previews, sites) + file_report(idx, record)
    publish('timelines.md', out, check)
    publish('motions.md', motion_report(idx, game, previews, record), check)
