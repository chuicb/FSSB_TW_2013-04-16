"""Item XML branches and their explicit paths. No implicit cross-pack fallback."""

import re
from collections import Counter, defaultdict
from typing import NamedTuple

from client import counts, publish, require, row, table

TABLES = {
    'item-objects': 'source id selected channel charIndex charType objectIndex type mesh meshStatus texture textureStatus',
    'item-models': 'id lookup source characters objects status byteStatus paths exact raw other missing type1 type2 type3 type4 type5',
}
ROLES = {'normal': 0, 'fskin': 2, 'uskin': 3, 'lskin': 4}
TYPES = ('1', '2', '3', '4', '5')
OUTCOMES = ('命中', '原名', '異包同名', '未見')


class Part(NamedTuple):
    role: str
    mesh: str | None  # None = absent, '' = present but empty
    texture: str | None


def characters(root):
    """Keep document order, including repeated character/@type values."""
    result = []
    for ch in root.findall('character'):
        who = ch.get('type')
        require(who in TYPES, 'character type')
        objects = []
        for obj in ch.findall('object'):
            role = obj.findtext('type')
            tags = [x.tag for x in obj]
            require(
                role in ROLES and len(set(tags)) == len(tags) and set(tags) <= {'type', 'mesh', 'texture'},
                'object fields',
            )
            objects.append(Part(role, obj.findtext('mesh'), obj.findtext('texture')))
        result.append((who, tuple(objects)))
    return tuple(result)


def literal_name(plain, encoding, value, target):
    """Recover a non-ASCII basename only for a byte-exact literal in a round-trippable document."""
    raw = value.encode(encoding)
    require(
        plain.decode(encoding).encode(encoding) == plain and b'>' + raw + b'<' in plain, 'XML literal bytes'
    )
    prefix, _, leaf = raw.rpartition(b'\\')
    pack, name = target.split('/')
    require(not prefix or prefix.lower() == pack.encode('ascii'), 'XML pack')
    require(leaf.decode(encoding).lower() == name and not leaf.isascii(), 'XML basename')
    return leaf.lower()  # bytes.lower, never Unicode case folding on the raw key


def byte_matches(sc):
    matches, lines = {}, []
    for key, (codec, leaf) in sorted(sc.encoded.items()):
        src, kind, target = key
        pack = target.partition('/')[0]
        require(sc.ref_status(kind, target) == '未見', f'already matched {target}')
        hit = sc.raw_names.get((pack, leaf))
        if hit:
            matches[key] = hit[0]
        lines.append(row(src, kind, codec, pack, f'`{leaf.hex()}`', sc.refs[key], hit[1] if hit else '–'))
    return matches, lines


def path_key(value):
    # 57BEA0 / 57C350 split on the last backslash. All observed item paths have exactly one.
    prefix, sep, leaf = value.rpartition('\\')
    require(
        sep and prefix and leaf and '\\' not in prefix and '/' not in value and value.strip() == value,
        'item path',
    )
    return (prefix + '/' + leaf).lower()


def branch_state(c):
    if c['異包同名'] or c['未見']:
        return '缺'
    if c['原名']:
        return '原名'
    return '齊' if c['命中'] else '空'


def diagnosis(branches, *, accept_raw=False):
    if branches is None:
        return 'XML!'
    if not branches:
        return '無 character'
    if len({k for k, _ in branches}) < len(branches):
        return '重複 type'
    states = [s for _, s in branches]
    missing = states.count('缺') + (0 if accept_raw else states.count('原名'))
    if missing:
        return '各分支均有缺口' if missing == len(states) else '部分分支有缺口'
    if '空' in states:
        return '全無路徑' if set(states) == {'空'} else '部分無路徑'
    return '列出分支均命中'


def object_index(sc, raw, chosen):
    """Reconcile a traversal of direct character/object children with the older all-text census."""
    seen, shapes, fields = Counter(), Counter(), Counter()
    results = {}
    for src, chars in sorted(sc.characters.items()):
        m = re.fullmatch(r'item\d*/i(\d+)\.bml', src)
        code = m[1] if m else ''
        channel, _, total = sc.items[src]
        require(sum(len(objects) for _, objects in chars) == total, f'object count: {src}')
        file_counts, branches, problems = Counter(), [], set()
        for i, (who, objects) in enumerate(chars):
            hits = Counter()
            for j, part in enumerate(objects):
                shapes[part.role, bool(part.mesh), bool(part.texture)] += 1
                values = []
                for tag, value in zip(('mesh', 'texture'), part[1:], strict=True):
                    if not value:
                        status = '省略' if value is None else '空值'
                        fields[tag, status] += 1
                        values.extend(('', status))
                        continue
                    dst = path_key(value)
                    key = src, 'item.' + tag, dst
                    seen[key] += 1
                    status = '原名' if key in raw else sc.ref_status(key[1], dst)
                    hits[status] += 1
                    if status != '命中':
                        alt = ','.join(sorted(sc.byname.get(dst.partition('/')[2], ())))
                        problems.add(dst + (' → ' + alt if alt else ''))
                    values.extend((dst, status))
                sc.export('item-objects', src, code, int(src in chosen), channel, i, who, j, part.role, *values)
            branches.append((who, branch_state(hits)))
            file_counts.update(hits)
        results[src] = (branches, file_counts, sorted(problems))
    require(seen == {k: n for k, n in sc.refs.items() if k[1].startswith('item.')}, 'item path census')
    return results, shapes, fields


def copy_summary(sc, src):
    """Compare ordered object slots, not merely sets of filenames or a generic XML normalization."""

    def slot(value):
        if not value:
            return value
        dst = path_key(value)
        return sc.digests.get(dst, ('missing', dst))

    return sc.items[src][0], tuple(
        (who, tuple((obj.role, slot(obj.mesh), slot(obj.texture)) for obj in objects))
        for who, objects in sc.characters[src]
    )


def copies(sc, selected):
    lines, summary = [], defaultdict(Counter)
    ids = {code for group in ('item', 'icon') for code, packs in sc.ids[group].items() if len(packs) > 1}
    for code in sorted(ids, key=lambda k: (int(k), k)):
        cols = []
        for group, name in [('item', f'i{code}.bml'), ('icon', f'u{code}.png')]:
            packs = sorted(sc.ids[group].get(code, ()))
            if len(packs) < 2:
                cols.extend(('–', '–'))
                continue
            paths = [pack + '/' + name for pack in packs]
            verdict = '異檔'
            if len({sc.digests[p] for p in paths}) == 1:
                verdict = '同檔'
            elif group == 'item' and len({copy_summary(sc, p) for p in paths}) == 1:
                verdict = '異檔同欄'
            summary[group][verdict] += 1
            cols.extend((','.join(p[len(group) :] or '1' for p in packs), verdict))
        candidate = '–'
        if code in selected:
            candidate = selected[code][1].partition('/')[0].removeprefix('item') or '1'
        lines.append(row(code, candidate, *cols))
    return (
        [
            '',
            '## 重號：不能挑第一個同名檔',
            '',
            f'跨包重複的 ID：BML {summary["item"].total()}（{counts(summary["item"])}）；PNG {summary["icon"].total()}（{counts(summary["icon"])}）。',
            '同檔：該 ID 的所有副本 SHA-256 一致。異檔同欄：BML 不同，但 channel、依序的角色 type、object 類型與兩個路徑槽所指的內容雜湊一致（省略、空值及未命中的路徑各自保留）。未比較渲染效果。',
            '只列重複的一側或兩側；– 不表示一定沒檔。預測包只填目錄 ✓✓，1 為無後綴。',
        ]
        + table('ID', '預測包', 'BML 包', 'BML 對照', '圖示包', '圖示對照')
        + lines
    )


def report(sc, check):
    selected = sc.selected_items
    raw, raw_rows = byte_matches(sc)
    chosen = {src for _, src in selected.values()}
    require(
        len(selected) == len(chosen) == 9218 and chosen <= sc.characters.keys() | sc.bad.keys(),
        'strict item set',
    )
    results, shapes, fields = object_index(sc, raw, chosen)
    statuses, types = defaultdict(Counter), defaultdict(Counter)
    totals, raw_totals, exceptions = Counter(), Counter(), []
    present = Counter()
    for code, (lookup, src) in selected.items():
        branches, c, gaps = results.get(src, (None, Counter(), []))
        status = diagnosis(branches)
        revised = diagnosis(branches, accept_raw=True)
        statuses[status][lookup] += 1
        raw_totals[revised] += 1
        totals.update(c)
        by_type = defaultdict(list)
        for who, value in branches or ():
            by_type[who].append(value)
            types[who][value] += 1
        details = [','.join(by_type[t]) or '–' for t in TYPES]
        n = sc.items[src][2] if branches is not None else ''
        sc.export(
            'item-models',
            code,
            lookup,
            src,
            len(branches) if branches is not None else '',
            n,
            status,
            revised,
            c.total(),
            *(c[k] for k in OUTCOMES),
            *details,
        )
        if status == '列出分支均命中':
            parts = [part for _, objects in sc.characters[src] for part in objects]
            present[any(p.mesh for p in parts), any(p.texture for p in parts)] += 1
        else:
            exceptions.append(row(code, src, status, ' / '.join(details), '；'.join(gaps) or '–'))
    require(totals.total() == 98491 and totals['命中'] == 98391 and totals['原名'] == 12, 'selected item refs')
    require(sum(sc.refs[k] for k in raw) == sum(sc.refs[k] for k in sc.encoded) == 19, 'raw name matches')
    lines = [
        '# 物品：從預測包到角色分支、模型與貼圖',
        '',
        '[載入證據與限制](../asset-loading.md) · [物品分冊](catalog.md) · [原路徑統計](references.md) · [壞檔試讀](markup.md)',
        '',
        f'只取目錄 ✓✓ 的 {len(chosen):,} 個 ID，各有一個預測包號。其餘實包副本不代入。先驗 XML，再按文件順序逐支核對非空 mesh 與 texture。**沒有列出的角色不測；不是可用物品數。**',
        '',
        f'此子集共 {totals.total():,} 次非空路徑：文字命中 {totals["命中"]:,}、異包同名 {totals["異包同名"]}、其餘未見 {totals["原名"] + totals["未見"]}。後者含 {totals["原名"]} 次可按原始檔名位元組對上。右欄僅在這個補充口徑下重算。',
    ] + table('文字判讀', '原碼', '尾 1', '預設', '文字合計', '另認原名後合計')
    for name, c in sorted(statuses.items(), key=lambda kv: -kv[1].total()):
        lines.append(row(name, c['原碼'], c['尾1'], c['預設'], c.total(), raw_totals[name]))
    lines += [
        '',
        f'文字已全中的 {present.total():,} 個 ID，按整份 BML 看，{present[True, True]:,} 個兩類路徑都有、{present[False, True]} 個僅有 texture、{present[True, False]} 個僅有 mesh。不能要求每個物品自帶完整模型。',
        '',
        '## 按角色 type 計（重複節點也分列）',
        '',
        '齊＝有路徑且全命中；原名＝加上原名才全中；缺＝仍有缺口；空＝此支無非空路徑。判讀次序為 XML!、無角色、重複 type、有缺、無路徑、均命中。',
    ] + table('type', '節點', '齊', '原名', '缺', '空')
    lines.extend(row(t, types[t].total(), *(types[t][s] for s in ('齊', '原名', '缺', '空'))) for t in TYPES)
    lines += (
        [
            '',
            f'## 文字口徑的 {len(exceptions)} 個例外',
            '',
            '分支欄依 1 / 2 / 3 / 4 / 5 排；– 是未列，逗號是同 type 的多節點。路徑去重，箭頭只指異包同名候選，不能當成回退。',
        ]
        + table('ID', '來源', '分類', '分支', '文字未命中的目標')
        + exceptions
    )
    lines += (
        [
            '',
            '## 補充：標記中含非 ASCII 的路徑',
            '',
            '擴至所有已解析標記，含非數字物品和 ActionSlot。核對整份文件解碼再編碼不變、元素文字的實際 bytes 及同包 raw_name_hex。只將 ASCII A–Z 轉小寫；offset 從該 PAK 起算。沒有把解碼選擇當成語系證據。',
        ]
        + table('來源', '欄', '試用編碼', '包', '檔名 hex', '次', 'offset')
        + raw_rows
    )
    lines += [
        '',
        '## 全部 item 系列（不再限 ✓✓）',
        '',
        f'{len(sc.characters):,} 棵樹、{sum(len(v) for v in sc.characters.values()):,} 個角色節點、{shapes.total():,} 個 object。下表依**非空值**分欄。',
        f'mesh 省略 {fields["mesh", "省略"]:,}、空值 {fields["mesh", "空值"]}；texture 省略 {fields["texture", "省略"]:,}、空值 {fields["texture", "空值"]}。不把省略當資源缺檔。',
    ] + table('type', 'C 值', '都有', '僅 mesh', '僅 texture', '皆無')
    for role, number in ROLES.items():
        lines.append(
            row(
                role,
                number,
                *(shapes[role, m, t] for m, t in [(True, True), (True, False), (False, True), (False, False)]),
            )
        )
    lines += copies(sc, selected)
    publish('item-models.md', lines, check)
