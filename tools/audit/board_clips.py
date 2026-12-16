"""Three adjacent motion tables. The first copy used for a query may not be the last one played."""

from collections import Counter

from board_probe import NUMBERS, document
from client import instructions, require, row, single, table
from creation_ui import csv, witnesses
from opening_probe import string
from passing_probe import hx, indexed
from passing_timing import LISTS
from pick_notices import at, sweep
from releases import query_time
from steal_clips import candidates
from steal_probe import number

TABLES = {
    'board-motion': 'group no entryVA nameVA callVA line name on50ED70 countM countF',
    'board-clips': 'group no list copy first last source index frames rate eventNames TipIn BallIn TipOut ShootOut',
    'board-events': 'clip ordinal offset name raw fraction position seconds',
    'board-choice': 'group no list queryClip playbackClip queryName firstSeconds Q playbackSeconds',
    'board-notices': 'clip previous dt blend SnJump SnCatch TipIn BallIn TipOut ShootOut SnLanding AnimEnd',
    'board-ticks': 'clip previous dt step old afterTransition positiveDt probe end names',
}
ARMS = {16: (0x4438F0, 0x445668, 1, 14), 17: (0x443A06, 0x4456A0, 1, 7), 18: (0x443AA0, 0x4456BC, 9, 31)}
MARKERS = ('TipIn', 'BallIn', 'TipOut', 'ShootOut')


def names(c, motions):
    instructions(
        c,
        {
            0x4438FF: 'sub eax, 1',
            0x443908: 'cmp dword ptr [ebp - 0x1e8], 0xd',
            0x44390F: 'ja 0x443a01',
            0x44391B: 'jmp dword ptr [ecx*4 + 0x445668]',
            0x443A15: 'sub eax, 1',
            0x443A1E: 'cmp dword ptr [ebp - 0x1ec], 6',
            0x443A25: 'ja 0x443a9b',
            0x443A2D: 'jmp dword ptr [ecx*4 + 0x4456a0]',
            0x443AAF: 'sub eax, 9',
            0x443AB8: 'cmp dword ptr [ebp - 0x1f0], 0x16',
            0x443ABF: 'ja 0x443c53',
            0x443ACB: 'jmp dword ptr [ecx*4 + 0x4456bc]',
        },
    )
    for g, (entry, switch, low, high) in ARMS.items():
        require(indexed(c, 0x4444A8, g - 1) == entry, '43E550 group')
        for n in range(low, high + 1):
            pc = indexed(c, switch, n - low)
            (s,) = motions[g, n]
            require(s.va == pc + 8 and s.condition == 'direct' and string(c, pc) == s.name, 'direct name')
            instructions(c, {s.va: 'call 0x4459c0'})
            witnesses(c, {s.line: '"' + s.name + '"'})
            yield g, n, entry, pc, s


def seconds(q, name):
    return number(q.event_time(name))


def markers(q, record):
    for j, e in enumerate(q.events):
        record(
            'board-events',
            q.key,
            j,
            q.offset + 65 + 342 + 4 + j * 69,
            e.name,
            e.raw.hex(),
            number(e.fraction),
            number(single(q.frames * e.fraction)),
            number(q.frames * e.fraction / q.rate),
        )
    for prev in (0, 1):
        for dt in (0.125, 0.05):
            w, ticks = sweep(q, prev, dt)
            key = q.key, prev, dt
            record(
                'board-notices',
                *key,
                number(w.transition),
                *(at(ticks, k) for k in ('SnJump', 'SnCatch', *MARKERS, 'SnLanding', 'AnimEnd')),
            )
            for i, t in enumerate(ticks, 1):
                record('board-ticks', *key, i, *map(number, t[:4]), int(t.end), csv(t.notices))


def report(c, idx, motions, record, check):
    clips = {}
    rows = table('組:號', '動作名', 'M 順序', 'F 順序', '末段欄名（M／F）')
    seen = set()
    counts = Counter()
    for g, n, entry, pc, s in names(c, motions):
        sizes = []
        ids = []
        atoms = []
        for tag in LISTS:
            matches = idx.get(tag, s.name)
            sizes.append(len(matches))
            ids.append(csv(q.index for q in matches) or '—')
            counts[g] += len(matches)
            if not matches:
                continue
            options, selected = candidates(idx, tag, s.name)
            clips[g, n, tag] = tuple(options)
            atoms.append(csv(e.name for e in selected.events if e.name in MARKERS))
            for i, q in enumerate(options):
                require(q.key not in seen, 'clip alias')
                seen.add(q.key)
                record(
                    'board-clips',
                    g,
                    n,
                    tag,
                    i,
                    int(i == 0),
                    int(q is selected),
                    q.source,
                    q.index,
                    q.frames,
                    int(q.rate),
                    csv(e.name for e in q.events),
                    *(seconds(q, k) for k in MARKERS),
                )
                markers(q, record)
            for atom in MARKERS:
                first = options[0].event_time(atom)
                record(
                    'board-choice',
                    g,
                    n,
                    tag,
                    options[0].key,
                    selected.key,
                    atom,
                    number(first),
                    number(query_time(first)),
                    seconds(selected, atom),
                )
        record(
            'board-motion',
            g,
            n,
            hx(entry),
            hx(pc),
            hx(s.va),
            s.line,
            s.name,
            int(g == 16 and n in NUMBERS),
            *sizes,
        )
        if g == 16 or len(set(sizes)) > 1 or max(sizes) > 1 or n in (1, 5, 6, 9, 13, 18, 22):
            rows.append(row(f'{g}:{n}', s.name, *ids, '／'.join(atoms) or '—'))
    require(counts == {16: 24, 17: 8, 18: 46} and len(clips) == 68, 'M/F rebound names')
    require(
        all({n for g, n, t in clips if g == 16 and t == tag} == {*NUMBERS, 13, 14} for tag in LISTS),
        '16 gaps',
    )
    require(
        [(g, n, t) for (g, n, t), qs in clips.items() if g == 18 and qs[-1].event_time('BallIn') is None] == [],
        'final 18 events',
    )
    document(
        'clips',
        '同一個 18:16，查到 TipIn 卻播出 BallIn',
        [
            [
                '## 44 個直選名，78 個段',
                '',
                '`43E550` 三組分別減 1、1、9 查 14、7、23 個跳點。依[M、F 各自掛組順序](passing-playback.md)查所有精確同名；不是看技能預覽。`board-motion` 包括兩表皆缺的 LOW 等號碼；缺段不由缺鍵推時間。表中列 16 全部、另兩組節選；數字是同組各檔從零數的 index，完整鍵帶 source。',
                *rows,
            ],
            [
                '## 先問首段，另交末段',
                '',
                '* 限一個符合的組、零延後。`B3B450` 問首段的第一筆同鍵；`534CF0` 即使沒問到也會加 .1f。`board-choice` 把四種查詢**假設各做一次**，不表示有四個呼叫點。`B40680` 交末段，和 [B3B080 取骨軌](board-shape.md) 不一定同一份。',
                '* `16:13/14` 在 sap2 和 sap3 都有。普通[方向分支](board-style.md)不選它們。`18:16/17` 兩表及 `18:14` 的 F，首段是 TipIn、末段是 BallIn。末段 **18 全有 BallIn**；在邏輯角色，[TipIn 不給組 18 授球](board-touch.md)。',
                '* `board-events` 依檔序保留 raw 與第一個比例 byte 的位移。`board-notices`、`board-ticks` 對每個實檔段單獨跑[一次槽](passing-notices.md)，不循環、倍率 1、零偏移，有等組舊段用 .1f，否則無過渡。每欄記首次通知，步數從交付後第一次推進起。是時窗對照，不假設每個 17／18 都這樣交付。',
                '* [16:1 的查詢](board-predict.md)M #320 第 3 格，F #327 第 4 格。改選 F 的 5、7 或 9…12，實播 TipIn 是第 3 格。即使用同份清單，預測也不能直接改成這一格。',
            ],
        ],
        check,
    )
    return clips
