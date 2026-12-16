"""Join both fixed switch arms to every match in M and F. Preserve repeated names, event order and raw ratios."""

import origins
from client import instructions, require, row, single, table
from creation_ui import csv, witnesses
from opening_probe import string
from passing_probe import hx, indexed
from passing_timing import LISTS
from showroom import active
from steal_probe import document, number

TABLES = {
    'steal-motion': 'group no applyOutput sameAsPrior namePushVA copyVA line name',
    'steal-clips': 'group no list copy chosen source index name frames rate markers names',
    'steal-atoms': 'group no list copy key ordinal offset name fraction raw position seconds',
    'steal-lists': 'group no framesM framesF nM nF identicalEvents StealInM StealInF',
}
PAIRS = tuple((21, n) for n in range(1, 10)) + tuple((22, n) for n in range(1, 4))


def names(c, motions):
    require(tuple(indexed(c, 0x4444A8, i) for i in (20, 21)) == (0x443800, 0x44389A), 'two switch arms')
    for g, n in PAIRS:
        (s,) = motions[g, n]
        if g == 21:
            pc = indexed(c, 0x445644, n - 1)
        else:
            pc = (0x4438C0, 0x4438CF, 0x4438DE)[n - 1]
        instructions(c, {s.va: 'call 0x4459c0'})
        require(s.condition == 'direct' and s.va == pc + 8 and string(c, pc) == s.name, 'motion literal')
        witnesses(c, {s.line: '"' + s.name + '"'})
        yield g, n, s, pc


def candidates(idx, tag, name):
    options = idx.get(tag, name)
    chosen = active([(tag, options)], tag, name)
    require(
        options and chosen is options[-1] and all(q.name == name and q.rate == 30 for q in options), 'SAP match'
    )
    return options, chosen


def atoms(record, g, n, tag, i, clip):
    for j, e in enumerate(clip.events):
        pos = single(clip.frames * e.fraction)
        record(
            'steal-atoms',
            g,
            n,
            tag,
            i,
            clip.key,
            j,
            clip.offset + 65 + 342 + 4 + j * 69,
            e.name,
            number(e.fraction),
            e.raw.hex(),
            number(pos),
            repr(clip.frames * e.fraction / clip.rate),
        )


def report(c, idx, motions, record, check):
    instructions(
        c,
        {
            0x43E5A9: 'sub ecx, 1',
            0x43E5B2: 'cmp dword ptr [ebp - 0x174], 0x36',
            0x43E5B9: 'ja 0x444474',
            0x43E5C5: 'jmp dword ptr [edx*4 + 0x4444a8]',
            0x443800: 'mov ecx, dword ptr [ebp + 0x10]',
            0x44380F: 'sub edx, 1',
            0x443818: 'cmp dword ptr [ebp - 0x1e0], 8',
            0x44381F: 'ja 0x443895',
            0x443827: 'jmp dword ptr [eax*4 + 0x445644]',
            0x44389A: 'mov ecx, dword ptr [ebp + 0x10]',
            0x4438A3: 'cmp dword ptr [ebp - 0x1e4], 1',
            0x4438AA: 'je 0x4438c0',
            0x4438AC: 'cmp dword ptr [ebp - 0x1e4], 2',
            0x4438B3: 'je 0x4438cf',
            0x4438B5: 'cmp dword ptr [ebp - 0x1e4], 3',
            0x4438BC: 'je 0x4438de',
            0x4438BE: 'jmp 0x4438eb',
        },
    )
    witnesses(
        c,
        {
            135725: 'sub_4459C0((int)v5, "N_STEAL_RIGHT_1");',
            135728: 'sub_4459C0((int)v5, "N_STAND_3SECOND_STEAL_1");',
            135732: 'sub_4459C0((int)v5, "N_STAND_3SECOND_STEAL_2");',
            135735: 'sub_4459C0((int)v5, "N_STEAL_LEFT_1");',
            135738: 'sub_4459C0((int)v5, "N_BACKDOWN_STEAL_LEFT_1");',
            135741: 'sub_4459C0((int)v5, "N_BACKDOWN_STEAL_LEFT_2");',
            135744: 'sub_4459C0((int)v5, "N_STAND_3SECOND_STEAL_3");',
            135755: 'sub_4459C0((int)v5, "B_STEAL_1");',
            135758: 'sub_4459C0((int)v5, "B_STAND_3SECOND_STEAL_1");',
            135762: 'sub_4459C0((int)v5, "B_STEAL_2");',
        },
    )
    require({(g, n) for g, n in motions if g in (21, 22)} == set(PAIRS), 'selected motion range')
    rows = table('組號', '43E550 內', '名', 'M、F 幀數', 'M 事件／約幀位', 'F 差異')
    extra = table('組號', '表', '依序候選，最後一段為本表採用者', '幀數、率和事件相同')
    result = {}
    prev = None
    for g, n, s, pc in names(c, motions):
        record(
            'steal-motion',
            g,
            n,
            int(g != 21 or n not in (4, 7, 8)),
            int(pc == prev),
            hx(pc),
            hx(s.va),
            s.line,
            s.name,
        )
        prev = pc
        for tag in LISTS:
            options, chosen = candidates(idx, tag, s.name)
            require(len(options) == (2 if (g, n) in ((21, 9), (22, 3)) else 1), 'copies')
            result[g, n, tag] = chosen
            for i, q in enumerate(options, 1):
                record(
                    'steal-clips',
                    g,
                    n,
                    tag,
                    i,
                    int(q is chosen),
                    q.source,
                    q.index,
                    q.name,
                    q.frames,
                    number(q.rate),
                    len(q.events),
                    csv(e.name for e in q.events),
                )
                atoms(record, g, n, tag, i, q)
            if len(options) > 1:
                same = all(
                    (q.frames, q.rate, q.events) == (chosen.frames, chosen.rate, chosen.events) for q in options
                )
                extra.append(row(f'{g}:{n}', tag, '、'.join(q.key for q in options), '是' if same else '否'))
        m, f = (result[g, n, tag] for tag in ('M', 'F'))

        def desc(q):
            return '、'.join(f'{e.name}／{e.fraction * q.frames:.6g}' for e in q.events) or '無'

        same = m.events == f.events
        rows.append(
            row(f'{g}:{n}', hx(s.va), s.name, f'{m.frames}、{f.frames}', desc(m), '同' if same else desc(f))
        )
        record(
            'steal-lists',
            g,
            n,
            m.frames,
            f.frames,
            len(m.events),
            len(f.events),
            int(same),
            *(q.event_time('StealIn') for q in (m, f)),
        )
    require(set(origins.STEAL_NAMES) == {z.name.encode() for z in result.values()}, 'asset filters')
    document(
        'clips',
        '出手相同，不表示抄到；同一個名字，也可能沒有 StealIn',
        [
            [
                '## 十二碼對，十個名字',
                '',
                '`43E550` 組減 1 查 `4444A8`，21 從號減 1 查 `445644`，22 直接比三個號。`steal-motion` 的 applyOutput 指[這幾條回應](steal-apply.md)能寫的現號，並非全遊戲可達性。4 被寫成 5；7、8 不在本次提案。',
                *rows,
                '',
                'M、F 是兩份 SAP 名單；以各一個同名群組、零延遲的[查名方式](timelines.md)試取。Sn 開頭的是[聲音線索](steal-sounds.md)，表中「無」是不含標記，片尾不是必須寫在段裡的事件。不能只以幀位除以 30 推程式時點，另有[倍率](steal-history.md)、過渡與離散步序。',
            ],
            [
                '## 同名多段',
                '',
                '沿[預覽](previews.md)同一個 `active` 函式，取最後一筆精確同名；原始列全留在 `steal-clips`。下表只比較三項，不能反推全部軌道逐位相同。',
                *extra,
                '',
                '1、2 同段；4、5 也同段。**4/5 的 M 有 StealIn，但 F 無**，兩者都是 36 幀；22:1 的 `SnSkid` 相差約一幀。`steal-atoms` 不合併同一幀的事件。另看[取樣](steal-track.md)與[時序](steal-notices.md)。',
            ],
        ],
        check,
    )
    return result
