"""Group lookup candidates tied to a particular saved loader result, not just a screen."""

import re
from collections import Counter, defaultdict

from client import require, row, table
from ui_calls import FIND_GROUP, GROUP
from wire import integer, paths

TABLES = {
    'ui-groups': 'loadVA function storage storeVA lookupVA id source origin children result forward',
}
LOCAL = r'dword ptr \[ebp - (0x[0-9a-f]+|\d+)\]'
FIELD = r'dword ptr \[(e[acd]x) \+ (0x[0-9a-f]+|\d+)\]'


def location(code, i, store):
    """Return (stack distance, member offset or None), and the instruction that accesses it."""
    if i < (1 if store else 2) or (store and i + 2 >= len(code)):
        return
    if store:
        # EAX returned by 5E71C0. Either kept as a local, or stored through the same receiver.
        a, b = code[i + 1 : i + 3]
        if a[1] != 'mov':
            return
        if m := re.fullmatch(LOCAL + ', eax', a[2]):
            return (integer(m[1]), None), i + 1
        base, _, slot = a[2].partition(', ')
        m = re.fullmatch(FIELD + ', eax', b[2])
        if base == 'eax' or b[1] != 'mov' or not m or code[i - 1][1:] != ('mov', 'ecx, ' + slot):
            return
        pos = i + 2
    else:
        # C4A190 receiver in ECX; the ID is a separate push.
        a, b = code[i - 2 : i]
        if b[1] != 'mov':
            return
        if m := re.fullmatch('ecx, ' + LOCAL, b[2]):
            if a[1] == 'push':
                return (integer(m[1]), None), i - 1
            return
        base, _, slot = a[2].partition(', ')
        m = re.fullmatch('ecx, ' + FIELD, b[2])
        if i < 3 or a[1] != 'mov' or not m or code[i - 3][1] != 'push':
            return
        pos = i - 1
    local = re.fullmatch(LOCAL, slot)
    if local and m[1] == base:
        return (integer(local[1]), integer(m[2])), pos


def pairs(code, calls):
    """One function only. Keep both stores when the same member is assigned in different arms."""
    index = {pc: i for i, (pc, _, _) in enumerate(code)}
    stores = defaultdict(list)
    for s in sorted(calls, key=lambda site: site.va):
        save = s.target == GROUP
        if not (where := location(code, index[s.va], save)):
            continue
        key, pos = where
        if save:
            stores[key].append((s, pos))
            continue
        distance, offset = key
        for load, start in stores.get(key, ()):
            # Reject reused locals. This does not detect writes through aliases or callbacks.
            slot = 'dword ptr [ebp - ' + (hex(distance) if distance >= 10 else str(distance)) + ']'
            writes = [
                (i, arg)
                for i, (_, op, arg) in enumerate(code[:pos])
                if op == 'mov' and arg.startswith(slot + ', ')
            ]
            if offset is None:
                require(writes == [(start, slot + ', eax')], 'group local reused')
            else:
                require(
                    len(writes) == 1 and writes[0][0] < start and writes[0][1] == slot + ', ecx',
                    'group receiver reused',
                )
            intervening = [j for _, j in stores[key] if start < j < pos]
            simple = () in paths(code, start + 1, pos, intervening, [1] * len(intervening))
            dest = f'[ebp-{distance}]' + (f'+{offset}' if offset is not None else '')
            yield load, dest, code[start][0], s, simple


def report(c, inv, calls, templates, record):
    by_fn, candidates = defaultdict(list), defaultdict(list)
    for site in calls:
        if site.target in (GROUP, FIND_GROUP):
            by_fn[site.fn].append(site)
    for src, template in sorted(templates.items()):
        candidates[template.site].append(src)
    summary, gaps = defaultdict(Counter), defaultdict(set)
    uses, forward, stores = set(), set(), set()
    pairs_found = 0
    for fn, group in sorted(by_fn.items()):
        if not any(s.target == GROUP for s in group):
            continue
        for load, dest, store, query, simple in pairs(c.asm(fn), group):
            stores.add(load.va)
            uses.add(query.va)
            pairs_found += 1
            if simple:
                forward.add(query.va)
            (key,) = query.args
            for src in [load.path] if load.path else candidates[load.va]:
                origin = inv.origins.get(src, '')
                children = inv.ids.get((src, key), ())
                status = '無定義' if not origin else '動態 ID' if not key else '同名' if children else '未見'
                record(
                    'ui-groups',
                    f'{load.va:X}',
                    f'{fn:X}',
                    dest,
                    f'{store:X}',
                    f'{query.va:X}',
                    key,
                    src,
                    origin,
                    ','.join(map(str, children)),
                    status,
                    int(simple),
                )
                bucket = load.va, dest, src
                summary[bucket][status] += 1
                if status == '未見':
                    gaps[bucket].add(key)
    totals = Counter()
    for result in summary.values():
        totals.update(result)
    lines = [
        '',
        '### 群組：同函式內的存取位置',
        '',
        f'共 {len(uses)} 個 `C4A190` 點與在前的 `5E71C0` 回傳值使用同一區域變數或物件欄位。其中 {len(forward)} 個至少有一條無回邊的候選路徑。`ui-groups.tsv` 的 `forward=0` 表示未判定，不是不可達。',
        '位置以十進位表示：`[ebp-64]+232` 是從區域變數取指標，再看物件內的 +232。只比同函式，不跨事件追蹤物件，也不排除間接改寫。',
        f'{len(stores)} 個載入點，合計 {pairs_found} 對存取，按候選定義展開 {totals.total()} 列：同名 {totals["同名"]}、動態 ID {totals["動態 ID"]}、無定義 {totals["無定義"]}、未見 ID {totals["未見"]}。',
        '同一個查找可能對應互斥檔案；「無定義」優先於動態 ID，其他才逐字比對檔內節點。',
    ] + table('載入 VA', '位置', '候選定義', '同名', '動態 ID', '無定義', '未見 ID')
    for bucket, t in sorted(summary.items()):
        va, dest, src = bucket
        lines.append(
            row(
                f'{va:X}',
                f'`{dest}`',
                src,
                t['同名'],
                t['動態 ID'],
                t['無定義'],
                ', '.join(sorted(gaps[bucket])) or '–',
            )
        )
    return lines
