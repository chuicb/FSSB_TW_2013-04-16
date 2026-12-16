"""UI component definitions and texture occurrences. Never merge controls by ID."""

import math
from collections import Counter, defaultdict

import ui_templates
from assets import family, reference
from client import counts, publish, require, row, table

TABLES = {
    'ui-panels': 'source origin literalVAs templateVA rule groupIDs subjectIDs stem part widgets uniqueIDs textures literalGaps suffixHits',
    'ui-widgets': 'source child tag id type visible enable font size maxchar contentNodes nonblank textures targetRects layout',
    'ui-textures': 'source child id ordinal part raw rect refKind candidate result suffix suffixResult width height box buttonRule buttonTarget',
}
BOXES = ('範圍內', '零尺寸', '有負值', '超出', '非四數', '無圖可比', '空節點')
BUTTONS = {
    'normal': {'normal', 'disable', 'focus', 'click'},
    'check': {'normal', 'disable', 'check'},
    'radio': {'normal', 'disable', 'check', 'focus'},
    'anim': {'normal', 'disable'},
}


def children(node, prefix):
    """Address repeated child nodes by ordinal, including the single-child radio case."""
    totals = Counter(t.tag for t in node)
    pos = Counter()
    for i, t in enumerate(node):
        path = prefix + '/' + t.tag
        if t.tag == 'child' or totals[t.tag] > 1:
            path += f'[{pos[t.tag]}]'
        pos[t.tag] += 1
        yield i, t, path


def textures(node, prefix='source'):
    for i, t, path in children(node, prefix):
        if t.tag == 'texture':
            require(i + 1 < len(node) and node[i + 1].tag == 'rect', f'unpaired texture: {prefix}')
            yield prefix, t.text or '', node[i + 1].text or ''
        elif len(t):
            yield from textures(t, path)


def layout(node, prefix='target'):
    for _, t, path in children(node, prefix):
        if t.tag in ('rect', 'mainrect'):
            yield path, t.text or ''
        elif len(t):
            yield from layout(t, path)


def button_target(kind, part, targets):
    """C200E0. The fallback supplies a destination rectangle, not a source texture."""
    head, _, state = part.replace('source/', 'target/', 1).rpartition('/')
    if state not in BUTTONS[kind]:
        return '分支未取', ''
    path = head + '/' + state + '/rect'
    if path in targets:
        return '明列', targets[path]
    require(state != 'normal' and kind != 'check', f'required target: {path}')
    return '沿用 normal', targets[head + '/normal/rect']


def suffix_key(raw):
    # C3B830: on this input set there are always two slashes, or an empty element.
    # Don't extend the rule to a single slash (L1075163–1075165), or assume DOM whitespace removal.
    if not raw:
        return ''
    require(raw.isascii() and raw.count('/') == 2 and '\\' not in raw, f'UI path outside probe: {raw!r}')
    return '/'.join(raw.rsplit('/', 2)[-2:]).lower()


def box(rect, size):
    """Diagnostic only: treat the four source values as x, y, width, height."""
    if not size:
        return '無圖可比'
    try:
        x, y, w, h = map(float, rect.split())
    except ValueError:
        return '非四數'
    if not all(map(math.isfinite, (x, y, w, h))):
        return '非四數'
    if min(x, y, w, h) < 0:
        return '有負值'
    if w == 0 or h == 0:
        return '零尺寸'
    if x + w > size[0] or y + h > size[1]:
        return '超出'
    return '範圍內'


def widgets(src, root):
    require(
        [t.tag for t in root[:2]] == ['version', 'type']
        and root[0].text.strip() == '1.0'
        and root[1].text.strip() == 'Component',
        f'interface header: {src}',
    )
    for index, w in enumerate(root[2:], 2):
        require(all(len(w.findall(tag)) == 1 for tag in ('id', 'type', 'source', 'target')), f'{src}#{index}')
        require(w.findtext('id') and w.findtext('type'), f'interface key: {src}#{index}')
        yield index, w


class Inventory:
    def __init__(self, sc, record, origins):
        self.sc, self.record, self.origins = sc, record, origins
        self.keys = defaultdict(list)
        self.files = defaultdict(Counter)
        self.tags = defaultdict(Counter)
        self.measure = Counter()
        self.gaps = Counter()
        self.missing = Counter()
        self.samples = Counter()
        self.pairs = Counter()
        self.comparisons = Counter()
        self.padded_paths = Counter()
        self.empty = []
        self.buttons = defaultdict(Counter)
        self.types = Counter()
        self.ids = defaultdict(list)
        self.var_groups = Counter()
        self.refs = Counter()

    def texture(self, src, index, w, targets, ordinal, part, raw, rect):
        key = w.findtext('id')
        family_key = family(src.split('/')[0]) + '.texture'
        candidate = status = result = ''
        dst = suffix_key(raw)
        if not dst:
            self.empty.append((src, index, key, part))
        else:
            ref = reference(src, family_key, raw)
            require(ref and ref[1] == family_key, f'UI reference {src}')
            self.refs[ref] += 1
            candidate = ref[2]
            status = self.sc.ref_status(family_key, candidate)
            result = self.sc.ref_status(family_key, dst)
            if raw != raw.strip():
                self.padded_paths[src, raw, status, result] += 1
            if status != '命中':
                self.gaps[src] += 1
                self.missing[src, candidate, status, dst, result] += 1
            if result == '命中':
                require(dst in self.sc.images, f'expected UI PNG: {dst}')
                self.files[src]['suffix'] += 1
            self.comparisons[family_key, status, result] += 1
        size = self.sc.images.get(dst)
        outcome = box(rect, size) if raw else '空節點'
        if family_key == 'ui.texture' and status != '命中' and result == '命中':
            self.measure['recovered'] += 1
            self.measure['allZero'] += rect.split() == ['0'] * 4
        if outcome in ('非四數', '超出'):
            self.samples[src, key, dst, rect, size, outcome] += 1
        self.files[src]['textures'] += 1
        self.tags[w.tag][outcome] += 1
        rule = target = ''
        if w.tag == 'button':
            kind = w.findtext('type').strip()
            rule, target = button_target(kind, part, targets)
            self.buttons[kind][rule] += 1
        self.record(
            'ui-textures',
            src,
            index,
            key,
            ordinal,
            part,
            raw,
            rect,
            family_key,
            candidate,
            status,
            dst,
            result,
            *(size or ('', '')),
            outcome,
            rule,
            target,
        )

    def widget(self, src, index, w):
        key, kind = w.findtext('id'), w.findtext('type')
        self.ids[src, key].append(index)
        self.keys[key].append((src, index))
        self.tags[w.tag]['controls'] += 1
        self.files[src]['controls'] += 1
        self.measure['padded'] += key != key.strip()
        self.measure['textKeys'] += sum((e.text or '').strip().startswith('T_') for e in w.iter())
        contents = list(w.iter('content'))
        filled = sum(bool((t.text or '').strip()) for t in contents)
        self.measure.update(content=len(contents), filled=filled)
        source, target = w.find('source'), w.find('target')
        targets = dict(layout(target))
        self.measure['targets'] += len(targets)
        if w.tag == 'button':
            self.types[kind.strip()] += 1
            if kind.strip() == 'radio':
                require(
                    len(source) == len(target) and all(t.tag == 'child' for t in [*source, *target]),
                    'radio pair',
                )
                self.measure['radio'] += len(source)
            if 'target/diable/rect' in targets:
                require(targets['target/diable/rect'] == targets['target/normal/rect'], 'diable spelling')
                self.measure['diable'] += 1
        pairs = list(textures(source))
        self.pairs[src] += len(pairs)
        if w.tag in ('spritevartexture', 'spritevartexgroup'):
            require(len(source) == 2 * len(pairs) and all(t.tag == 'texture' for t in source[::2]), 'UI vartex')
            if w.tag == 'spritevartexgroup':
                n = len(pairs) - len(targets)
                self.var_groups['多' if n > 0 else '少' if n < 0 else '相同'] += 1
        for ordinal, values in enumerate(pairs):
            self.texture(src, index, w, targets, ordinal, *values)
        self.record(
            'ui-widgets',
            src,
            index,
            w.tag,
            key,
            kind,
            w.findtext('visible'),
            w.findtext('enable'),
            source.findtext('font'),
            source.findtext('size'),
            target.findtext('maxchar'),
            len(contents),
            filled,
            len(pairs),
            len(targets),
            ';'.join(f'{k}={v}' for k, v in targets.items()),
        )

    def collect(self):
        for src, root in sorted(self.sc.interfaces.items()):
            for index, w in widgets(src, root):
                self.widget(src, index, w)
            require(self.pairs[src] == len(list(root.iter('texture'))), f'textures outside source: {src}')
        # Match the full edge multiset, not just aggregate counts or distinct filenames.
        baseline = Counter(
            {
                k: n
                for k, n in self.sc.refs.items()
                if k[1] == 'ui.texture' or (k[0] in self.sc.interfaces and k[1].endswith('.texture'))
            }
        )
        require(self.refs == baseline, 'UI occurrences disagree with asset edges')
        require(not self.measure['textKeys'], 'unexpected T_ value in definition')
        return self


def component_report(inv, handlers):
    backups = [src for src in inv.files if src.endswith('.bak')]
    require(inv.tags.keys() <= handlers.keys(), 'unknown component tag')
    duplicates = {k: v for k, v in inv.ids.items() if len(v) > 1}
    m = inv.measure
    by_tag = Counter()
    for c in inv.tags.values():
        by_tag.update(c)
    lines = [
        '# 介面定義、控制項與圖集',
        '',
        '[讀法與程式證據](../ui.md) · [工廠與呼叫點](ui-calls.md) · [地圖選擇](ui-maps.md) · [原始引用](references.md)',
        '',
        f'所有 `interface` 根共 {len(inv.files):,} 份，含 {len(backups)} 份 `.bak`。各檔先見 `version`、`type`，去頭尾空白均為 `1.0`、`Component`。下表取其餘直接子節點，序號自 2 開始。',
        f'{by_tag["controls"]:,} 筆控制項，{len(inv.keys):,} 個不同原 ID，最長 {max(map(len, inv.keys))} 字元。`content` 節點 {m["content"]:,} 個，去空白後有值 {m["filled"]:,} 個；控制項裡沒有以 `T_` 起頭的節點值。',
        '',
        '兩條 `./interface` 路徑分派到同一批函式。「貼圖」及其右側各欄以 `texture` **出現次數**計，含重複狀態與空節點；不按 PNG 去重。',
    ] + table('節點', '分派 VA', '控制項', '貼圖', *BOXES)
    for tag, fn in [*handlers.items(), ('合計', None)]:
        tally = inv.tags.get(tag, Counter()) if fn else by_tag
        lines.append(
            row(
                tag,
                f'{fn:X}' if fn else '–',
                tally['controls'],
                sum(tally[b] for b in BOXES),
                *(tally[b] for b in BOXES),
            )
        )
    lines += [
        '',
        '以未修剪的最後兩段查包。只對有圖者試算 `x y w h`，依非四個有限數、負分量、零寬高、`x+w` 或 `y+h` 超出 IHDR、範圍內的順序互斥歸類。非四數不表示已知原解析器的輸出。',
        f'`target` 另有 {m["targets"]:,} 個 rect / mainrect。`spritevartexgroup` 的來源組數相對目的矩形：{counts(inv.var_groups)}；兩組索引不能強制一對一。',
        '',
        '### 同一份定義內的重複 ID',
        '',
        f'共 {len(duplicates)} 組。另有 {m["padded"]} 個 ID 帶頭尾空白，留在 `ui-widgets.tsv` 原欄。',
    ] + table('包/定義', '原 ID', '根下序號')
    lines.extend(row(src, f'`{key}`', ','.join(map(str, idx))) for (src, key), idx in duplicates.items())
    lines += [
        '',
        '### 按鈕目的矩形',
        '',
        f'按去空白的 `type` 分組。radio 共 {m["radio"]} 對 `child`，按各自序號再分狀態。`diable` 拼法有 {m["diable"]} 個，均與 normal 矩形同值，不當成 `disable` 路徑。',
        '「沿用」是 C 中找不到該目的狀態時複用 normal 的分支。「分支未取」指該 type 的消費處未查的來源狀態，仍算進原始引用。',
    ] + table('type', '按鈕數', '來源貼圖', '明列目的', '沿用 normal', '分支未取')
    for typ, tally in sorted(inv.buttons.items()):
        lines.append(
            row(typ, inv.types[typ], tally.total(), tally['明列'], tally['沿用 normal'], tally['分支未取'])
        )
    lines += ['', '### 正尺寸超出或格式例外', '', '按檔、ID、末段包鍵與原矩形歸併；負分量與零尺寸不列在這裡。']
    lines += table('包/定義', 'ID', '貼圖', '來源 rect', 'IHDR', '試算', '次')
    for (src, key, dst, rect, (w, h), outcome), n in sorted(inv.samples.items()):
        lines.append(row(src, key, dst, f'`{rect}`', f'{w}×{h}', outcome, n))
    return lines


def reference_report(inv):
    empty = '、'.join(f'`{src}#{i}` 的 `{key}`（{part}）' for src, i, key, part in inv.empty)
    gaps = Counter()
    for (kind, status, _), n in inv.comparisons.items():
        if status != '命中':
            gaps[kind] += n
    lines = [
        '',
        '## 兩套鍵的交集',
        '',
        '左為 `refs.tsv` 原規則（修剪、去開頭 `./`）；右為 `C3B830` 取最後兩段的候選，不修剪。兩者都用小寫查包；不推定 DOM 是否先去空白，也沒有模擬 `B89EF0` 散檔後備路徑。',
        f'空 texture：{empty}。這 {len(inv.empty)} 次不進任一引用分母。',
    ] + table('來源', '原規則', '最後兩段', '次')
    for keys, n in sorted(inv.comparisons.items()):
        lines.append(row(*keys, n))
    ui_gaps = [k for k in inv.missing if k[0].startswith('ui_')]
    lines += [
        '',
        f'`ui.texture` 的 {gaps["ui.texture"]} 次原始缺口分布於 {len({k[0] for k in ui_gaps})} 份定義、{len({k[1] for k in ui_gaps})} 個候選目標。',
        f'改用末段由非命中轉為命中的 {inv.measure["recovered"]} 次中，來源 rect 為 `0 0 0 0` 的有 {inv.measure["allZero"]} 次。這不是實際繪製的張數。',
        '',
        '### 頭尾帶空白的 texture',
        '',
        '以下標出首尾邊界（`␠` 為一個空格）；原規則已修剪，末段候選仍保留檔名的尾空白。',
    ] + table('來源', '節點文字', '原規則', '末段', '次')
    for (src, raw, status, result), n in sorted(inv.padded_paths.items()):
        lines.append(row(src, f'`{raw.replace(" ", "␠")}`', status, result, n))
    lines += [
        '',
        '### 原始未精確命中逐來源',
        '',
        f'保留原始 {gaps["ui.texture"]} 次 `ui.texture`，另有 {gaps["episode.texture"]} 次 `episode.texture`；末欄只列其他包的同檔名，非搜尋順序。',
    ]
    lines += table('定義', '依據', '原候選', '原結果', '末段結果', '次', '異包')
    for (src, key, status, dst, result), n in sorted(inv.missing.items()):
        others = inv.sc.byname.get(key.rsplit('/', 1)[1], set()) - {key.rsplit('/', 1)[0]}
        lines.append(
            row(
                src,
                inv.origins[src],
                f'`{key}`',
                status,
                result if dst == key else f'{dst}：{result}',
                n,
                ', '.join(sorted(others)) or '–',
            )
        )
    return lines


def report(inv, handlers, literal, templates, check):
    lines = component_report(inv, handlers) + reference_report(inv)
    lines += ui_templates.report(inv.sc, templates, inv.gaps)
    totals = defaultdict(Counter)
    all_files = []
    ids = Counter(src for src, _ in inv.ids)
    for src, tally in sorted(inv.files.items()):
        origin = inv.origins[src]
        calls = ','.join(f'{s.va:X}' for s in literal.get(src, ()))
        t = templates.get(src)
        fields = (f'{t.site:X}', *t[1:]) if t else ('',) * 6
        inv.record(
            'ui-panels',
            src,
            origin,
            calls,
            *fields,
            tally['controls'],
            ids[src],
            tally['textures'],
            inv.gaps[src],
            tally['suffix'],
        )
        totals[origin].update(tally)
        totals[origin].update(files=1, gaps=inv.gaps[src])
        all_files.append(
            row(
                f'`{src}`',
                origin,
                calls or fields[0] or '–',
                tally['controls'],
                ids[src],
                tally['textures'],
                inv.gaps[src],
                tally['suffix'],
            )
        )
    summary = [
        '',
        '定名＝兩個共用入口的字面對；另讀＝四個槽位函式直接讀 DOM 的命中；模板＝動態候選；待查＝未由本次規則連接。四類按檔互斥，不代表啟用。',
    ]
    summary += table('依據', '定義', '控制項', '貼圖', '原始缺口（含 episode）', '末段命中')
    summary.extend(
        row(k, t['files'], t['controls'], t['textures'], t['gaps'], t['suffix'])
        for k, t in sorted(totals.items())
    )
    lines[5:5] = summary + ['']
    lines += [
        '',
        '## 逐份定義',
        '',
        'VA 是呼叫點，模板列是動態入口。ID 按檔內去重；貼圖含空節點，原始缺口及末段命中均排除空節點。',
    ]
    lines += table('包/定義', '依據', 'VA', '控制項', 'ID', '貼圖', '原始缺口', '末段命中')
    publish('ui-assets.md', lines + all_files, check)
