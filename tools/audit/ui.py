"""Regenerate offline UI evidence from the audited C / PE and the original PAKs. No cached inputs."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict

import ui_assets
import ui_calls
import ui_groups
import ui_maps
import ui_registry
import ui_templates
from assets import Scan, load_packs
from client import Client, exports, publish, require, row, table
from ui_calls import EXTRA_LOADS, LOADS, LOOKUPS

TABLES = {
    'ui-links': 'factory class slot entry function depth callPath loads lookups',
    'ui-loads': 'callVA function loader builder pack file source result Clines note via41 viaAny otherPacks',
    'ui-lookups': 'callVA function lookup id Clines peCount cCount via41 viaAny result definitions files same41',
    'ui-labels': 'writeVA function lookupVA id keyVA key readVA sprintfVA keyClines textRows via41 same41',
    **ui_registry.TABLES,
    **ui_groups.TABLES,
    **ui_assets.TABLES,
    **ui_maps.TABLES,
}


def csv(values):
    return ','.join(map(str, values))


def layers(links, fn, slot=None):
    return sorted({link.layer for link in links[fn] if slot is None or link.slot == slot})


def setup_files(links, loads, definitions):
    """Per-v41 literal union, for comparison only. Different branches needn't coexist."""
    result = defaultdict(set)
    for site in loads:
        if site.path in definitions:
            for layer in layers(links, site.fn, 41):
                result[layer].add(site.path)
    return result


def same_setup(links, site, definitions, files):
    result = set()
    for layer in layers(links, site.fn, 41):
        result.update(src for src, _ in definitions if src in files[layer])
    return sorted(result)


def factory_report(record, screens, links, calls, files, inv):
    by_fn = defaultdict(list)
    for site in calls:
        by_fn[site.fn].append(site)
    setup = defaultdict(Counter)
    shared = len(layers(links, 0x5E6F50, 42))
    for fn, group in links.items():
        n = sum(s.target in LOADS for s in by_fn[fn])
        for link in group:
            depth = len(link.chain)
            name = screens[link.layer][0]
            record(
                'ui-links',
                link.layer,
                name,
                link.slot,
                f'{link.entry:X}',
                f'{fn:X}',
                depth,
                csv(f'{v:X}' for v in link.chain),
                n,
                len(by_fn[fn]) - n,
            )
            if link.slot != 41:
                continue
            tally = setup[link.layer]
            tally[depth] += n
            for site in by_fn[fn]:
                if site.target in LOOKUPS and site.args[0]:
                    tally['names'] += 1
                    hits = inv.keys.get(site.args[0], ())
                    tally['same'] += any(src in files[link.layer] for src, _ in hits)
    lines = [
        '## 工廠 → v41 → 介面載入',
        '',
        '工廠編號不是網路 ID。`+164` 是 v41 的入口。0、1、2 是**抵達載入點所在函式**的最短直接呼叫邊數；最後那個載入 call 不算一邊。欄值為各深度的 PE 點數，含動態、重複及未命中。',
        '定義欄只數該入口下的固定名稱命中檔（含另讀 DOM），不含模板。查找欄分母為同一入口下的字面 ID 查找點，分子為其中至少在一份該入口定義見同名者。跨分支取聯集，不證明實際綁定。',
        f'`ui-links.tsv` 共 {sum(map(len, links.values())):,} 列，選每個（工廠、槽、所在函式）的一條最短直接路徑。例：有 {shared} 類的 v42 可連到 `5E6F50`，不把該處有條件的共用載入併入 v41。',
        '同一函式可連到多個畫面，**不可跨列求和當實體呼叫數**。0 也不表示沒有介面，例如 Login 另從 v50 載入。',
    ] + table('工廠', '類別', '+164', '0', '1', '2', '定義', '查找同名 / 字面')
    for layer, (cls, entry) in sorted(screens.items()):
        t = setup[layer]
        lines.append(
            row(layer, cls, f'{entry:X}', t[0], t[1], t[2], len(files[layer]), f'{t["same"]} / {t["names"]}')
        )
    return lines


def load_report(sc, record, loads, links, clines):
    tallies = defaultdict(Counter)
    rows = []
    fixed = {s.path for s in loads if s.path and s.target != ui_calls.DIRECT}
    fixed_results = Counter(sc.ref_status('ui', src) for src in fixed)
    for s in loads:
        status = sc.ref_status('ui', s.path) if s.path else '動態'
        if status == '命中':
            require(s.path in sc.interfaces, f'not an interface: {s.path}')
        others = sorted(sc.byname[s.path.split('/')[1]]) if status == '異包同名' else []
        t = tallies[s.target]
        t[status] += 1
        v41, any_slot = csv(layers(links, s.fn, 41)), csv(layers(links, s.fn))
        t['v41'] += bool(v41)
        t['any'] += bool(any_slot)
        note = EXTRA_LOADS.get(s.va, '')
        nums = csv(clines.get(s.token, ())) if not note else ''
        if s.va in ui_calls.LOADING:
            fmt, line = ui_calls.LOADING[s.va]
            note = f'{fmt} → L{line}'
        require(note or nums, f'unknown load {s.va:X}')
        record(
            'ui-loads',
            f'{s.va:X}',
            f'{s.fn:X}',
            f'{s.target:X}',
            s.builder,
            *s.args,
            s.path,
            status,
            nums,
            note,
            v41,
            any_slot,
            csv(others),
        )
        path = '/'.join(x or '?' for x in s.args)
        rows.append(
            row(
                f'{s.va:X}',
                f'{s.fn:X}',
                nums or '–',
                LOADS[s.target],
                v41 or '–',
                f'`{path}`',
                status,
                note or csv(others),
            )
        )
    lines = [
        '# 介面工廠、載入點與控制項查找',
        '',
        '[方法與案例](../ui.md) · [定義與貼圖](ui-assets.md) · [地圖](ui-maps.md) · [工廠 +160 / +172](dispatchers.md)',
        '',
        'PE 以實體 E8 點計，C 以反編譯呼叫計。每個載入點按包／檔小寫查找；只有兩個實參都已知才判斷。',
        f'一般與群組兩入口共有 {len(fixed)} 組不同的固定包／檔，其中 {fixed_results["命中"]} 份命中、{fixed_results["異包同名"]} 個僅異包同名、{fixed_results["未見"]} 個未見。另讀 DOM 是四個獨立槽位函式，不重計兩個入口本身。',
        'v41、任一槽分別為從 v41 或 v0–64 經至多兩個 E8 找到該點所在函式的數量。多畫面共享一點仍只數一次。',
    ] + table('入口', 'C', 'PE', '命中', '異包同名', '未見', '動態', 'v41', '任一槽')
    for target, title in LOADS.items():
        t = tallies[target]
        n = sum(len(v) for (_, dest, _), v in clines.items() if dest == target)
        lines.append(
            row(
                f'{target:X} {title}',
                n,
                sum(s.target == target for s in loads),
                *(t[k] for k in ('命中', '異包同名', '未見', '動態', 'v41', 'any')),
            )
        )
    detail = (
        [
            '',
            '## 全部載入點',
            '',
            'C 行為同函式、同入口、同字面實參的候選集合，不靠第幾次出現硬配。問號為動態；v41 欄為工廠 ID，其他虛槽與各跳 VA 見 `ui-links.tsv`。',
            '`8058E6` 與 `78C21D` 是比 C 多出的實體點，依條件另註。`6E824F`、`6E89E9` 的順序與 C 相反，按各自的 `sprintf` 格式與緩衝區另註。異包只列同檔名包鍵，不代換。',
        ]
        + table('PE call', '所在 VA', 'C 行', '方式', 'v41', '原實參', '結果', '註 / 異包')
        + rows
    )
    return lines, detail


def lookup_report(inv, record, lookups, links, clines, files):
    stats = defaultdict(Counter)
    multi = Counter(s.token for s in lookups)
    missing = defaultdict(list)
    keys = set()
    via41 = names41 = same41 = 0
    for s in lookups:
        (key,) = s.args
        hits = inv.keys.get(key, ())
        local = same_setup(links, s, hits, files)
        screens = layers(links, s.fn, 41)
        via41 += bool(screens)
        names41 += bool(screens and key)
        same41 += bool(local)
        status = '動態' if not key else '未見' if not hits else '唯一' if len(hits) == 1 else '多筆'
        if key:
            keys.add(key)
            if not hits:
                missing[key].append(s)
        stats[s.target][status] += 1
        nums = clines.get(s.token, ())
        record(
            'ui-lookups',
            f'{s.va:X}',
            f'{s.fn:X}',
            f'{s.target:X}',
            key,
            csv(nums),
            multi[s.token],
            len(nums),
            csv(screens),
            csv(layers(links, s.fn)),
            status,
            len(hits) if key else None,
            len({p for p, _ in hits}) if key else None,
            csv(local),
        )
    lines = [
        '',
        '## 兩個查找函式的直接呼叫',
        '',
        f'共 {len(lookups):,} 個 PE 點；不同字面 ID {len(keys):,} 個，其中 {len(keys & inv.keys.keys()):,} 個在定義中見原字串。唯一／多筆按**全庫節點**計，不是某一容器內的命中。',
        f'按實體點去重，有 {via41:,} 處能由 v41 連到，包括 {names41:,} 處字面查找。其中 {same41:,} 處至少有一個畫面的 v41 也連到同名定義（不含模板）。',
        '未見可來自其他載入方式、程式建立或條件分支。動態實參（包括上層包裝函式傳入的變數）不猜名稱。',
    ] + table('查找', 'C', 'PE', '唯一', '多筆', '未見', '動態')
    for fn, title in LOOKUPS.items():
        t = stats[fn]
        n = sum(len(v) for (_, dest, _), v in clines.items() if dest == fn)
        lines.append(row(f'{fn:X} {title}', n, t.total(), *(t[k] for k in ('唯一', '多筆', '未見', '動態'))))
    differences = [
        (fn, target, key, n, len(clines.get((fn, target, (key,)), ())))
        for (fn, target, (key,)), n in multi.items()
        if n != len(clines.get((fn, target, (key,)), ()))
    ]
    lines += [
        '',
        '### C 與 PE 次數不同的查找',
        '',
        f'按所在函式、入口、原 ID 分組。這 {len(differences)} 組在 PE 比 C 共多 {sum(e - n for _, _, _, e, n in differences)} 處。有重複名稱時不替個別點猜行號。',
    ] + table('所在 VA', '入口', 'ID', 'PE', 'C')
    lines.extend(row(f'{fn:X}', f'{target:X}', f'`{name}`', e, n) for fn, target, name, e, n in differences)
    folded = defaultdict(list)
    for key in inv.keys:
        folded[key.lower()].append(key)
    lines += [
        '',
        '### 未見原 ID',
        '',
        '以下列出前 15 名及全部只差大小寫者。例示一個 PE 點，其餘見 `ui-lookups.tsv`。',
    ]
    lines += table('原 ID', '次數', '所在函式', '查找點', '只差大小寫')
    for i, (key, sites) in enumerate(sorted(missing.items(), key=lambda it: (-len(it[1]), it[0]))):
        alt = folded.get(key.lower())
        if i < 15 or alt:
            lines.append(
                row(f'`{key}`', len(sites), f'{sites[0].fn:X}', f'{sites[0].va:X}', csv(alt) if alt else '–')
            )
    return lines


def label_report(c, inv, record, lookups, labels, links, files):
    sites = {s.va: s for s in lookups}
    keys = {flow.key for flow in labels}
    formatted = sum(bool(flow.fmt_va) for flow in labels)
    lines = [
        '',
        '## 文案 → 控制項的短指令序列',
        '',
        f'只列符合限定樣式的 {len(labels)} 次寫入、{len(keys)} 種文案鍵。直接 {len(labels) - formatted} 次，經 `sprintf` {formatted} 次。非所有文字寫入。',
        '取 `text_data/text.txt` 原鍵第一筆前 48 字；表列為 CRLF 行號，從 1 起。顯示的是模板，不執行替換。最後欄只列與查找點同 v41 候選的同名檔。',
    ] + table('寫入 VA', '查找 VA', 'ID', '文案鍵', '表列', '格式化', '文字片段', '同 v41 定義')
    for flow in labels:
        s = sites[flow.lookup_va]
        (key,) = s.args
        local = csv(same_setup(links, s, inv.keys.get(key, ()), files))
        nums = [i for i in range(c.line[s.fn], c.stops[s.fn]) if f'"{flow.key}"' in c.lines[i]]
        strings = inv.sc.strings.get(flow.key, ())
        require(nums and strings, f'label key absent: {flow.key}')
        rows = csv(i for i, _ in strings)
        text = strings[0][1]
        fmt = f'{flow.fmt_va:X}' if flow.fmt_va else ''
        record(
            'ui-labels',
            f'{flow.write_va:X}',
            f'{s.fn:X}',
            f'{s.va:X}',
            key,
            f'{flow.key_va:X}',
            flow.key,
            f'{flow.read_va:X}',
            fmt,
            csv(nums),
            rows,
            csv(layers(links, s.fn, 41)),
            local,
        )
        lines.append(
            row(
                f'{flow.write_va:X}',
                f'{s.va:X}',
                key,
                flow.key,
                rows or '–',
                fmt or '–',
                text[:48] + ('…' if len(text) > 48 else ''),
                local or '–',
            )
        )
    return lines


def run(check=False, export=False):
    c = Client()
    calls, labels, clines = ui_calls.sites(c)
    loads = [s for s in calls if s.target in LOADS]
    lookups = [s for s in calls if s.target in LOOKUPS]
    registry = ui_registry.registry(c)
    screens, links = ui_calls.screen_links(c, {s.fn for s in calls}, registry)
    sc = Scan(lambda *_: None)
    load_packs(sc)
    templates = ui_templates.candidates(sc, loads)
    literal, origins = ui_templates.coverage(sc, loads, templates)
    files = setup_files(links, loads, sc.interfaces)
    with exports(export, TABLES) as record:
        ui_registry.emit(c, registry, record)
        inv = ui_assets.Inventory(sc, record, origins).collect()
        ui_assets.report(inv, ui_calls.handlers(c), literal, templates, check)
        ui_maps.report(c, sc, record, check)
        lines, detail = load_report(sc, record, loads, links, clines)
        lines += [''] + factory_report(record, screens, links, calls, files, inv)
        lines += lookup_report(inv, record, lookups, links, clines, files)
        lines += ui_groups.report(c, inv, calls, templates, record)
        lines += label_report(c, inv, record, lookups, labels, links, files)
        publish('ui-calls.md', lines + detail, check)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--check', action='store_true', help='Compare Markdown instead of replacing files')
    cli.add_argument('--export', action='store_true', help='Write local UI evidence tables to .cache/audit')
    args = cli.parse_args()
    run(args.check, args.export)
