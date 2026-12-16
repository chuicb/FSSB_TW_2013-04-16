"""Resolve the audited phase tuples against both ordered SAP lists. Keep duplicate clips."""

from itertools import product
from typing import NamedTuple

from client import instructions, require, row, single, table
from creation_ui import witnesses
from opening_probe import compact, string
from passing_probe import document, hx, literal
from releases import query_time

TABLES = {
    'passing-clips': 'group no selectVA name list source index frames rate event ordinal offset raw fraction position seconds readTime',
    'passing-deltas': 'outNo inNo list outClip inClip rawOut rawIn returnOut returnIn difference',
    'passing-timing': 'launch outNo inNo motion Wdiv list outClip inClip shift',
}
LISTS = ('M', 'F')


class Timing(NamedTuple):
    key: str
    raw: float
    returned: float


def read_time(value):
    """The outer +0.1 applies even when B3B450 falls through to zero."""
    return query_time(value)


def adjusted(t, w, out, take):
    return single(single(t) + single(w) + single(out) - single(take))


def verify(c):
    instructions(
        c,
        {
            0x43E57F: 'push 0x1079008',
            0x43E587: 'call 0x445920',
            0x534D2E: 'call 0x43e550',
            0x534D47: 'call 0xb323e0',
            0x534D5B: 'mov edx, dword ptr [ecx + 0x600]',
            0x534D61: 'push edx',
            0x534D65: 'call 0xb3b450',
            0x534D6A: 'fstp dword ptr [ebp - 0x20]',
            0x534D6D: 'fld dword ptr [ebp - 0x20]',
            0x534D70: 'fadd qword ptr [0x107dda8]',
            0x534D76: 'fstp dword ptr [ebp - 0x24]',
            0xB3B4C4: 'mov ecx, dword ptr [ebp + 8]',
            0xB3B52D: 'mov ecx, dword ptr [ebp + 0xc]',
            0xB3B554: 'push 0x107f5d4',
            0xB3B57F: 'fild dword ptr [edx + 0xc]',
            0xB3B585: 'fdiv dword ptr [eax + 8]',
            0xB3B5D8: 'cmp ecx, dword ptr [ebp + 0x10]',
            0xB3B5E8: 'fild dword ptr [ecx + 0xc]',
            0xB3B5EE: 'mov eax, dword ptr [edx + 0x2c]',
            0xB3B5F4: 'fmul dword ptr [eax + ecx*8]',
            0xB3B5FA: 'fdiv dword ptr [edx + 8]',
            0xB3B5FD: 'fstp dword ptr [ebp - 0x38]',
            0xB3B61E: 'fldz',
            0xB3B620: 'fstp dword ptr [ebp - 0x3c]',
            0xB3B62E: 'fld dword ptr [ebp - 0x3c]',
            0x4A84E0: 'call 0x534cf0',
            0x4A84E5: 'fstp dword ptr [ebp - 0x18]',
            0x4A852E: 'call 0x534cf0',
            0x4A8533: 'fstp dword ptr [ebp - 0x14]',
            0x4A853D: 'fld dword ptr [ebp - 0x10]',
            0x4A8540: 'fadd dword ptr [ebp - 0x18]',
            0x4A8543: 'fsub dword ptr [ebp - 0x14]',
            0x4A8546: 'fstp dword ptr [ebp - 0x30]',
            0x4A8585: 'fld dword ptr [ebp - 0x10]',
            0x4A858C: 'fld dword ptr [ebp - 0x30]',
            0x4A8593: 'fldz',
            0x4A85CA: 'call 0x5137e0',
        },
    )
    witnesses(
        c,
        {
            133451: '"NULL"',
            242405: '384',
            242406: '0.1000',
            954249: '8 * k',
            954259: '0.0;',
            179975: '5137E0',
            179985: 'v172',
            179986: 'v180',
        },
    )
    require(
        string(c, 0x43E57F) == 'NULL'
        and string(c, 0xB3B554) == 'AnimEnd'
        and literal(c, 0x534D70)[3] == single(0.1),
        'event lookup',
    )


def candidates(idx, motions, g, n, group):
    (assignment,) = motions[g, n]
    require(assignment.condition == 'direct', f'conditional selection {g}:{n}')
    event = 'PassIn' if g == 7 else 'PassOut'
    clips = idx.get(group, assignment.name)
    require(clips, f'no clip {group} {g}:{n}')
    for clip in clips:
        ordinal, e = next((i, e) for i, e in enumerate(clip.events) if e.name == event)
        t = clip.event_time(event)
        require(t == clip.frames * e.fraction / clip.rate, clip.key)
        yield assignment, clip, ordinal, e, Timing(clip.key, t, read_time(t))


def catalog(idx, motions, codes, record):
    data = {}
    for (g, n), group in product(sorted(codes), LISTS):
        items = []
        for a, c, i, e, t in candidates(idx, motions, g, n, group):
            record(
                'passing-clips',
                g,
                n,
                hx(a.va),
                a.name,
                group,
                c.source,
                c.index,
                c.frames,
                compact(c.rate),
                e.name,
                i,
                c.offset + 411 + 69 * i,
                e.raw.hex(),
                compact(e.fraction),
                f'{c.frames * e.fraction:.9g}',
                f'{t.raw:.9g}',
                compact(t.returned),
            )
            items.append(t)
        data[g, n, group] = tuple(items)
    return data


def deltas(data, out, take):
    for group in LISTS:
        for a, b in product(data[9, out, group], data[7, take, group]):
            yield group, a, b, a.returned - b.returned


def report(c, idx, motions, launches, record, check):
    verify(c)
    choices = {item.choice for item in launches}
    codes = (
        {(9, n) for ch in choices for n in (ch.out, ch.motion)}
        | {(7, ch.take) for ch in choices}
        | {(24, 7), (24, 8)}
        | {(9, n) for n in (71, 72, 73, 74, 99, 100)}
    )
    data = catalog(idx, motions, codes, record)
    reads = sorted({(ch.out, ch.take) for ch in choices})
    rows = []
    for out, take in reads:
        results = []
        for group, a, b, diff in deltas(data, out, take):
            record(
                'passing-deltas',
                out,
                take,
                group,
                a.key,
                b.key,
                f'{a.raw:.9g}',
                f'{b.raw:.9g}',
                compact(a.returned),
                compact(b.returned),
                f'{diff:.9g}',
            )
            results.append(f'{diff:+.6f}')
        if (out, take) in (
            (51, 1),
            (51, 10),
            (52, 2),
            (52, 11),
            (41, 17),
            (65, 21),
            (65, 22),
            (70, 26),
            (88, 5),
        ):
            rows.append(
                row(
                    out,
                    take,
                    *(
                        ' / '.join(
                            sorted({f'{v:+.6f}' for group, _, _, v in deltas(data, out, take) if group == g})
                        )
                        for g in LISTS
                    ),
                    len(results),
                )
            )
    for ch in sorted(choices):
        for group, a, b, diff in deltas(data, ch.out, ch.take):
            record('passing-timing', hx(ch.pc), *ch[1:], group, a.key, b.key, f'{diff:.9g}')
    require((len(choices), len({x.pc for x in choices}), len(reads)) == (95, 50, 72), 'timing branch coverage')
    document(
        'timing',
        '同一個角色查兩份時間，原值還要加多少？',
        [
            [
                '## 一對段的讀法',
                '',
                '限[較近兩支](passing-short.md)與[較遠兩支](passing-long.md)列的型號分支。90 個呼叫點中 50 個在此集，去掉類型、方向等重複條件後得到 95 組（呼叫、查出、查入、動作、W 除數），共 72 對查碼。餘下呼叫點仍有[實參表](passing-launch.md)。',
                '',
                '每次 `534CF0` 都以同一個傳者為 ECX，用 `43E550` 選名，`534D5B…65` 給 `B3B450` 的是該 C+1536，不是新目標的角色。M、F 分開比。依 `motion-files.tsv` 的 BML 清單展開，**同名段全部保留**；不據此認定實際裝入了哪一段。`passing-clips.tsv` 另列[時間特例](passing-adjust.md)和[第 24 組](passing-special.md)作對照。',
                '',
                '讀取第一筆同鍵，原時間 `幀數 × 比例 / rate`。`B3B5FD` 存 float，`534D70…76` 加約 0.1 後再存 float。不命中走 `B3B61E` 回 0，外面仍會加 0.1。此處 72 對均另查到包內實際事件，沒有拿未命中補值來湊。',
            ],
            [
                '## 選例，秒',
                '',
                '以兩個回值相減。差可能為負，必須再和 T、W 一起看；未在 `4A8540…46` 看到先夾為零。最後一欄計 M、F 各自的配對筆數再加總，而不是播放次數。',
                *table('查 9', '查 7', 'M 差', 'F 差', '段對'),
                *rows,
                '',
                '`7:26` 有複數同名候選，表中相同的六位小數只顯示一次，TSV 按檔、段保留。`4A84E0 / 4A852E` 對照見[兩個距離的算例](passing-example.md)。[接球端](passing-receiver.md)自己又查一次 `PassIn`，不能把本表的 7 組號碼想當然地套給它。',
            ],
        ],
        check,
    )
    return data
