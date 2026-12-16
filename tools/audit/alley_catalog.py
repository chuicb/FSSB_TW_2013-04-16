"""Keep selector calls, physical clips, manifest matches, and exact callbacks in distinct domains."""

from collections import Counter, defaultdict

from alley_probe import GROUPS, PAIRS, document
from client import instructions, require, row, table
from creation_ui import csv, witnesses
from opening_probe import string
from origins import checked_sample
from passing_probe import hx
from passing_timing import LISTS
from steal_probe import number
from step_spatial import fmt

TABLES = {
    'alley-motion': 'group no literalVA copyVA Cline name aux M F',
    'alley-clips': 'source index name list pairs exactCodes offset frames rate order',
    'alley-atoms': 'source index ordinal offset name word fraction frame seconds',
    'alley-tracks': 'source index marker eventOffset key track count keyOffset first x y z',
}


def relevant(name):
    return 'ALLEY' in name or 'HOOKUP' in name


def events(clip):
    for i, e in enumerate(clip.events):
        frame = clip.frames * e.fraction
        yield i, clip.offset + 411 + 69 * i, e, frame, frame / clip.rate


def report(c, idx, motions, clips, tracks, record, check):
    selected = tuple(p for p, items in sorted(motions.items()) if any(relevant(a.name) for a in items))
    require(selected == PAIRS, 'ALLEY and HOOKUP selector coverage')
    codes = defaultdict(list)
    motion_rows = []
    for g, n in PAIRS:
        (a,) = motions[g, n]
        codes[a.name].append(f'{g}:{n}')
        instructions(c, {a.va: 'call 0x4459c0'})
        require(string(c, a.va - 8) == a.name, 'literal at selector')
        witnesses(c, {a.line: f'"{a.name}"'})
        hits = [clips[g, n, tag].key if (g, n, tag) in clips else '' for tag in LISTS]
        record('alley-motion', g, n, hx(a.va - 8), hx(a.va), a.line, a.name, a.aux, *hits)
        motion_rows.append(row(f'{g}:{n}', hx(a.va), a.name, *(v.split('#')[-1] if v else '—' for v in hits)))
    require(
        [v for v in codes.values() if len(v) > 1] == [['9:59', '9:63', '24:1'], ['9:60', '9:64']],
        'name overlaps',
    )
    order = {q.key: tag for tag in LISTS for qs in idx.groups[tag].values() for q in qs}
    counts = Counter()
    hits = Counter()
    subset = set(clips.values())
    missed = []
    for src, items in sorted(idx.clips.items()):
        for q in items:
            keep = relevant(q.name)
            require(
                keep or not any(e.name in ('SnAlleyoop', 'Alleyoop') for e in q.events), 'unseen event source'
            )
            if not keep:
                continue
            tag = order.get(q.key, '')
            matches = codes.get(q.name, ())
            actual = csv(matches) if tag else ''
            require(bool(actual) == (q in subset), 'manifest vs literal')
            counts['選到' if actual else '旁名' if tag else '別檔'] += 1
            record(
                'alley-clips',
                src,
                q.index,
                q.name,
                tag,
                actual,
                csv(matches),
                q.offset,
                q.frames,
                number(q.rate),
                csv(e.name for e in q.events),
            )
            if tag and not matches:
                missed.append(row(q.key, q.name, csv(e.name for e in q.events) or '—'))
            for i, offset, e, frame, seconds in events(q):
                record(
                    'alley-atoms',
                    src,
                    q.index,
                    i,
                    offset,
                    e.name,
                    e.raw.hex(),
                    format(e.fraction, '.9g'),
                    format(frame, '.10g'),
                    format(seconds, '.10g'),
                )
                hits[e.name] += 1
    require(
        counts == {'選到': 51, '旁名': 7, '別檔': 16} and hits['Alleyoop'] == 8 and hits['SnAlleyoop'] == 10,
        'clip census',
    )
    require(tuple(tracks) == ('PassOut', 'PassIn', 'Alleyoop', 'AniEnd'), 'marker scope')
    for marker, layouts in tracks.items():
        for (src, i), layout in sorted(layouts.items()):
            q = idx.clips[src][i]
            v = checked_sample(q, layout, marker)
            for part, k in [('ORIGIN', v.origin), ('BALL', v.ball)]:
                record(
                    'alley-tracks',
                    src,
                    i,
                    marker,
                    v.event_offset,
                    v.key,
                    part,
                    k.keys,
                    k.offset,
                    k.first,
                    *k.xyz,
                )
        require(len(layouts) == hits[marker], f'{marker}: SAP samples')
    require(len(clips) == 57 and len(subset) == 51 and len(codes) == 27, 'lookup domain')
    sample = tracks['Alleyoop']['sap/c_common_3.sap', 328].sample
    document(
        'catalog',
        '30 個號，51 段，兩種不同的 Alleyoop',
        [
            [
                '## 從選名反查，不能只搜片名',
                '',
                '把 [43E550](motions.md) 內含 `ALLEY` 或 `HOOKUP` 的直接指派全部取出，讀 `4459C0` 前的字串並核對 C。表末兩欄是按 [BML](timelines.md) M、F 逐字查到的段序，從 0 起，**不是跨檔的編號**。完整檔名見 `alley-motion`。',
                '',
                *table('組:號', '複製 VA', '逐字名', 'M', 'F'),
                *motion_rows,
                '',
                f'* {len(GROUPS)} 組共 {len(PAIRS)} 個號，只有 {len(codes)} 個名字。`9:59 / 63 / 24:1`、`9:60 / 64` 各組同名；不是同一個選名呼點。F 缺 7:18、11:53、54。其餘 {len(clips)} 格各一段，合併同檔同段才是 {len(subset)}。不替缺段猜替代名。',
                '* `9:61/62` 叫 HOOKUP。它們與 `9:59/60` 都能在[接者](alley-link.md)寫 7:19。`24:1` 同名也不代表 [5488B0](passing-special.md) 會選 1。',
            ],
            [
                '## 反過來從檔案查',
                '',
                f'同條件掃所有檔名下的段名，有 {sum(counts.values())} 段、{sum(hits.values())} 個檔內鍵。M/F 外另有 {counts["別檔"]} 段在 skill、skill2，連同下列 {len(missed)} 段都不計入前述 51。`exactCodes` 純對名，`pairs` 還要求 M/F。',
                '',
                *table('檔#段', 'M/F 另名', '檔序'),
                *missed,
                '',
                '* 全目錄只取事件名精確相等：`Alleyoop` 8 筆，`SnAlleyoop` 10 筆，全部落在這 74 段。前者含 `---q`，後者含兩段 HOOKUP 另名。見[三種聲音來源](alley-sound.md)。`AniEnd` 也有 8 筆，拼法與程式合成的 `AnimEnd` 不同。',
                f'* `alley-atoms` 的 offset 是該筆 69 B 記錄之首，word 為檔序四 byte。另讀 {sum(hits[m] for m in tracks)} 次 [ORIGIN 與 BALL](jumper-origin.md) 兩軌，限 61 軌、第 59、60 軌的鍵數都等於幀數（從 0 起算軌號）。M 的 7:19 在 `Alleyoop` 近鍵 {sample.key}，ORIGIN 為 `{fmt(sample.origin.xyz)}`。這些是**檔內樣本**，不是當步 C+1212 或球位。',
            ],
        ],
        check,
    )
