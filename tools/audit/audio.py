"""Cross-check ordered audio lists, C literals and loose files, without loading any audio library."""

import re
from collections import Counter, defaultdict
from typing import NamedTuple

from client import counts, publish, require, row, table

SOUND = 'sound/sound.bml'
BGM = 'sound/bgm.bml'
EPISODE = 'sound/episode_bgm.bml'
TABLES = {
    'audio-files': 'path format sampleHz channels dataBytes bits riffDelta frames id3v2Bytes id3v1Bytes kbps xmlUses cUses',
    'audio-refs': 'source section node ordinal album channel track literal target format alternate alternateFormat',
    'audio-calls': 'callLine keyLine key albumNodes first last',
}
C_PATH = re.compile(r'"((?:\.\\\\)?sound(?:\\\\|/)[^"%]+?\.(?:wav|mp3))"', re.IGNORECASE)
CALL = re.compile(r'sub_560270\(\s*[^,]+,\s*(?:\(void \*\))?(v\d+)(?:\[0\])?,')
ASSIGN = re.compile(r'sub_42FF80\((?:\(size_t \*\))?&?(v\d+), (?:\(size_t \*\))?"([^"\\]+)"\);')


class Ref(NamedTuple):
    source: str
    section: str
    node: int
    ordinal: int
    album: str
    channel: str
    track: str
    literal: str

    @property
    def target(self):
        path = self.literal.strip().replace('\\', '/').lower().removeprefix('./')
        return path if '/' in path else 'sound/' + path


def source_evidence(lines):
    paths, calls = [], []
    for i, line in enumerate(lines):
        if 'sound' in line.lower():
            for name in C_PATH.findall(line):
                kind = 'AIL_quick_load' if 'AIL_quick_load(' in line else 'C 字串'
                paths.append(Ref('C', kind, i, 0, '', '', '', name.replace('\\\\', '\\')))
        if 'sub_560270(' not in line or '__thiscall' in line:
            continue
        # The decompiler sometimes wraps the first arguments across three lines.
        call = CALL.search(' '.join(lines[i : i + 3]))
        require(call, f'album call L{i}')
        key_line, key = '', ''
        for j in range(i - 1, max(i - 7, -1), -1):
            if lines[j].startswith('//-----') or 'sub_560270(' in lines[j]:
                break
            if 'sub_42FF80(' in lines[j]:
                match = ASSIGN.search(lines[j])
                if match and match[1] == call[1]:
                    key_line, key = j, match[2]
                break
        calls.append((i, key_line, key))
    return paths, calls


def bgm_selectors(c):
    """Keep direct XPath selection in 5597A0 separate from the switch in 55CD20."""
    direct, cases, invoked = {}, {}, set()
    path = re.compile(r'"\./root/(\w*bgm)"')
    for i in range(260971, 261549):
        if m := path.search(c[i]):
            direct[m[1]] = i
        if 'sub_55CD20(' in c[i]:
            value = re.search(r'v94\[0\] = (?:\(BSTR \*\))?(nullptr|\d+);', c[i - 6])[1]
            invoked.add(0 if value == 'nullptr' else int(value))
    for i in range(262258, 262412):
        if m := path.search(c[i]):
            selector = int(re.search(r'case (\w+)u:', c[i - 3])[1], 0)
            cases[m[1]] = (selector, i)
    require(invoked == {n for n, _ in cases.values()} | {9, 10} and len(cases) == 10, '55CD20 selectors')
    return direct, cases


def references(sc):
    for i, node in enumerate(sc.sound_markup[SOUND]):
        require(
            node.tag == 'sound' and node.get('album') and node.get('album').isascii() and len(node),
            'sound album',
        )
        for j, f in enumerate(node):
            require(f.tag == 'file' and f.get('track') and f.text and f.text == f.text.strip(), 'sound file')
            yield Ref(SOUND, 'sound', i, j, node.get('album'), node.get('channel', ''), f.get('track'), f.text)
    ordinal = Counter()
    for i, node in enumerate(sc.sound_markup[BGM]):
        (f,) = node.findall('file')
        yield Ref(BGM, node.tag, i, ordinal[node.tag], '', '', '', f.text)
        ordinal[node.tag] += 1
    for src, (_, root) in sorted(sc.stage_markup.items()):
        for j, node in enumerate(root.iter('sound')):
            if node.text and node.text.strip().lower().endswith(('.wav', '.mp3')):
                yield Ref(src, 'sound', j, 0, '', '', '', node.text)
    yield from sc.audio_paths


def alternate(target, files):
    other = target[:-3] + ('mp3' if target.endswith('.wav') else 'wav')
    return other if target not in files and other in files else ''


def file_index(sc, refs):
    files = sc.audio_files
    source_counts = defaultdict(Counter)
    xml, direct, containers = Counter(), Counter(), Counter()
    variants, absent, spaces = [], [], Counter()
    for ref in refs:
        name = ref.target
        hit = files.get(name)
        alt = alternate(name, files)
        if ref.source == 'C':
            direct[name] += 1
            if not hit:
                absent.append(row(ref.node, ref.section, name))
        else:
            xml[ref.source, 'sound', name] += 1
            if alt:
                variants.append(row(f'`{ref.album}`', ref.node, name, alt, files[alt].container))
        if ref.source.startswith('stage'):
            group = ref.source.split('/')[1]
            spaces[group] += int(ref.literal != ref.literal.strip())
        else:
            group = ref.section if ref.source == 'C' else ref.source
        source_counts[group]['命中' if hit else '異尾碼' if alt else '未見'] += 1
        sc.export(
            'audio-refs', *ref, name, hit.container if hit else '', alt, files[alt].container if alt else ''
        )
    require(xml == {k: n for k, n in sc.refs.items() if k[1] == 'sound'}, 'sound reference census')
    uses, kinds = Counter(), Counter()
    for (_, _, name), n in xml.items():
        uses[name] += n
    frames = anomalies = unused = tagged = 0
    for path, info in sorted(files.items()):
        sc.export('audio-files', path, *info, uses[path], direct[path])
        ext = path[-4:]
        kinds[ext, info.container, info.hz, info.channels, info.bits] += 1
        containers[info.container] += 1
        frames += info.frames or 0
        anomalies += info.riff_delta == 8
        tagged += bool(info.id3v2 and info.id3v1)
        unused += not (uses[path] or direct[path])
    require(
        len(files) == 1651 and len(variants) == 22 and xml.total() == 2935 and direct.total() == 61,
        'audio file census',
    )
    lines = [
        '# 聲音：路徑、播放鍵、曲目順序與實體格式',
        '',
        '[載入證據與限制](../asset-loading.md) · [原參照](references.md) · [散檔](media.md) · [場景](stage-models.md)',
        '',
        '## 檔案對照',
        '',
        f'原標記 {xml.total():,} 次；另找 C 完整字面路徑 {direct.total()} 次、{len(direct)} 種，**不合併**進原統計。命中按斜線、小寫及去頭尾空白；異尾碼與未見都不是命中。',
        f'sound 目錄的 {len(files):,} 份 WAV/MP3 中，{unused} 份不在這兩組路徑；不能據此認定沒有其他使用者。',
    ] + table('來源', '次數', '命中', '僅異尾碼', '其他未見', '原值有頭尾空白')
    for src, c in sorted(source_counts.items()):
        lines.append(row(src, c.total(), c['命中'], c['異尾碼'], c['未見'], spaces.get(src, '–')))
    lines += [
        '',
        '### 內容結構，不以副檔名選解碼器',
        '',
        f'{counts(containers)}。RIFF 的 size + 8 有 {anomalies} 份比實長多 8，其餘等於實長；每個子 chunk 仍逐一核對到 EOF。',
        f'MPEG 有 {tagged} 份同時含 ID3v2.3 頭和 ID3v1 尾。略過可辨的 ID3 標籤後按每幀位元率、取樣率與 padding 走到結尾，共 {frames:,} 幀。只查結構，沒有解碼聲音或驗證播放。',
    ] + table('尾碼', '內容', 'Hz', '聲道', 'WAVE bits', '檔數')
    lines.extend(row(ext, fmt, hz, ch, bits or '–', n) for (ext, fmt, hz, ch, bits), n in sorted(kinds.items()))
    lines += ['', '### 僅換尾碼能找到檔案的標記引用', '', '候選的容器按檔內資料判定；不假設客戶端會代換。']
    lines += table('album', '節點', '指定路徑', '另有', '候選內容') + variants
    lines += ['', '### C 完整路徑未命中'] + table('C 行', '位置', '路徑') + absent
    return lines


def coverage(tracks, files):
    hits = sum(t.target in files for t in tracks)
    return '全中' if hits == len(tracks) else '部分' if hits else '全缺'


def album_index(refs):
    """Keep node order within each literal key, and file order within each node."""
    nodes, positions = defaultdict(list), defaultdict(list)
    for ref in refs:
        if ref.source == SOUND:
            nodes[ref.node].append(ref)
            if ref.ordinal == 0:
                positions[ref.album].append(ref.node)
    return nodes, positions


def albums(sc, refs):
    nodes, positions = album_index(refs)
    state = {i: coverage(ts, sc.audio_files) for i, ts in nodes.items()}
    calls, repeated, partial = defaultdict(list), [], []
    for site, line, key in sc.album_calls:
        ids = positions.get(key, ())
        if key:
            calls[key].append(site)
        sc.export(
            'audio-calls',
            site,
            line,
            key,
            ','.join(map(str, ids)),
            state[ids[0]] if ids else '',
            state[ids[-1]] if ids else '',
        )
    nonseq = repeat = 0
    for i, ts in nodes.items():
        tracks = [t.track for t in ts]
        nonseq += tracks != [str(j + 1) for j in range(len(ts))]
        repeat += len(tracks) != len(set(tracks))
        if state[i] == '部分':
            partial.append(
                row(
                    i,
                    ts[0].album,
                    len(ts),
                    ', '.join(f'{t.ordinal}: {t.target}' for t in ts if t.target not in sc.audio_files),
                )
            )
    for name, ids in positions.items():
        if len(ids) < 2:
            continue
        first, last = ids
        seq = [tuple((t.channel, t.track, t.literal) for t in nodes[j]) for j in ids]
        note = '欄位相同' if seq[0] == seq[1] else f'{state[first]} → {state[last]}'
        repeated.append(
            row(
                f'`{name}`',
                first,
                last,
                len(nodes[first]),
                len(nodes[last]),
                note,
                ', '.join(map(str, calls.get(name, ()))) or '–',
            )
        )
    n = sum(map(len, calls.values()))
    spaces = '、'.join('`' + s + '`' for s in positions if s != s.strip())
    channel = Counter(ts[0].channel or '無屬性' for ts in nodes.values())
    lines = [
        '',
        '## sound.bml：以節點和以鍵計數是兩件事',
        '',
        f'{len(nodes)} 個 sound 節點、{len(positions)} 個逐字 album 鍵，channel：{counts(channel)}。含前置空白的鍵保留原樣：{spaces}。',
        f'以每節點的 file 順序對照，{nonseq} 組 track 屬性不是 1 到 n，含 {repeat} 組屬性值重複。節點與檔案序號由 0 起。',
        '',
        '全中／部分／全缺指該清單中指定檔名存在的情形。兩種重鍵選法只是對照，後者較符合 561930；兩者都不刪原列。',
    ] + table('口徑', '清單', '全中', '部分', '全缺', '檔名次數', '命中次數')
    for label, ids in [
        ('全部', list(nodes)),
        ('首筆', [v[0] for v in positions.values()]),
        ('末筆', [v[-1] for v in positions.values()]),
    ]:
        c = Counter(state[i] for i in ids)
        paths = [t.target for i in ids for t in nodes[i]]
        lines.append(
            row(
                label,
                len(ids),
                c['全中'],
                c['部分'],
                c['全缺'],
                len(paths),
                sum(p in sc.audio_files for p in paths),
            )
        )
    lines += ['', '### 部分命中'] + table('節點', 'album', '檔名次數', '未命中的檔案序號及路徑') + partial
    lines += [
        '',
        f'### {len(repeated)} 個重鍵',
        '',
        '「欄位相同」比較 channel、依序的 track 與檔名。C 行為下方模式找到的播放呼叫。',
    ]
    lines += table('album', '前節點', '後節點', '前檔數', '後檔數', '對照', 'C 行') + repeated
    groups = {key: state[positions[key][-1]] if key in positions else '無同鍵' for key in calls}
    lines += [
        '',
        '### C → 560270 → album',
        '',
        f'{len(sc.album_calls)} 個呼叫中，{n} 處能在前 6 行以同變數配到 42FF80 的直接字串。共 {len(calls)} 種，末筆口徑：{counts(Counter(groups.values()))}。只作局部關聯，不追動態拼名。',
        '下表只列沒有同鍵、全缺或部分命中的鍵。大小寫及空白只作提示，不改查找結果。',
    ] + table('C 字串', 'C 呼叫行', '末筆', '僅調整大小寫或空白可見')
    for key, group in sorted(groups.items()):
        if group != '全中':
            near = ', '.join(
                f'`{v}`' for v in positions if v != key and v.lower().strip() == key.lower().strip()
            )
            lines.append(row(f'`{key}`', ', '.join(map(str, calls[key])), group, near or '–'))
    return lines


def music(sc, refs):
    direct, cases = sc.bgm_selectors
    playlists, gaps = defaultdict(list), Counter()
    for ref in refs:
        if ref.source == BGM:
            playlists[ref.section].append(ref)
            if ref.target not in sc.audio_files:
                gaps[ref.target] += 1
    same = ('bgm', 'lobbybgm', 'clubbgm', 'gamebgm')
    require(len({tuple(t.literal for t in playlists[k]) for k in same}) == 1, 'shared BGM lists')
    lines = [
        '',
        '## bgm.bml：標籤、選擇器與缺口',
        '',
        f'{len(playlists)} 組，{gaps.total()} 次未命中、{len(gaps)} 個不同目標。`bgm`、`lobbybgm`、`clubbgm`、`gamebgm` 的 file 文字及順序逐一相同。',
        '直接＝5597A0 內 XPath 行；case＝55CD20 的選擇器與 XPath 行。初始化還傳了 9、10，該 switch 未見對應 case。序號在各標籤內從 0 起。',
    ] + table('標籤', '直接', 'case / 行', '總次', '命中', '缺口序號')
    for key in sorted(playlists.keys() | direct.keys() | cases.keys()):
        ts = playlists.get(key, ())
        miss = [str(t.ordinal) for t in ts if t.target not in sc.audio_files]
        case = ' / '.join(map(str, cases[key])) if key in cases else '–'
        lines.append(row(key, direct.get(key, '–'), case, len(ts), len(ts) - len(miss), ', '.join(miss) or '–'))
    lines += ['', '### BGM 未命中路徑'] + table('路徑', '次數')
    lines.extend(row(name, n) for name, n in sorted(gaps.items()))
    lines += [
        '',
        '### episode_bgm.bml（獨立的序號表）',
        '',
        '從 5E13B0、942570 的節點序號取用與旗標分支，只能確認 stagebgm 文字可能以兩種方式傳下去。**不當成 Music_XX.mp3 的 XX**，不另計入檔案參照。',
    ] + table('episode 序號', 'num 屬性', 'stagebgm 文字（依序）')
    for i, node in enumerate(sc.sound_markup[EPISODE]):
        require(node.tag == 'episode' and all(t.tag == 'stagebgm' for t in node), 'episode list')
        lines.append(row(i, node.get('num'), ', '.join(t.text for t in node)))
    return lines


def report(sc, check):
    linked = [key for _, _, key in sc.album_calls if key]
    require((len(sc.album_calls), len(linked), len(set(linked))) == (310, 269, 173), '560270 literal linkage')
    refs = list(references(sc))
    lines = file_index(sc, refs) + albums(sc, refs) + music(sc, refs)
    publish('audio.md', lines, check)
