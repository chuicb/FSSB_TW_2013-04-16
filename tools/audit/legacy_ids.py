"""Compare names by direction and number, not by numeric proximity or guessed request/reply pairs."""

from collections import Counter, defaultdict
from typing import NamedTuple

from client import publish, require, row, table
from legacy import FILES, artifact, declarations

TABLES = {
    'legacy-files': 'file bytes lines decoder sha256',
    'legacy-defines': 'file line direction id name otherIDs',
    'legacy-ids': 'direction id occurrences labels names sources primaryCalls primaryRoutes peerWrites peerReads oldOther twOther match',
}
DIRECTIONS = ('C2S', 'S2C', 'C2H', 'H2C')


class Evidence(NamedTuple):
    calls: int = 0
    routes: int = 0
    writes: int = 0
    reads: int = 0


def current(tx, rx, grouped):
    # The exact primary and court populations used in opcodes.md and peer.md.
    result = {}
    for op, n in Counter(s.op for s in tx if isinstance(s.op, int)).items():
        result['C2S', op] = Evidence(calls=n)
    for op, n in Counter(r.op for r in rx).items():
        result['S2C', op] = Evidence(routes=n)
    for op, (ch, host, hc, game) in grouped.items():
        for direction, writers, readers in (('C2H', ch, host), ('H2C', hc, game)):
            if writers or readers:
                result[direction, op] = Evidence(writes=len(writers), reads=len(readers))
    return result


def join(old, tw):
    """Union, keeping every declaration, including duplicates and keys outside the comparison scope."""
    by_key = defaultdict(list)
    directions = defaultdict(set)
    for d in old:
        by_key[d.direction, d.op].append(d)
        directions[d.op].add(d.direction)
    seen = defaultdict(set)
    for direction, op in tw:
        seen[op].add(direction)
    for key in sorted(by_key.keys() | tw.keys()):
        direction, op = key
        entries = tuple(by_key.get(key, ()))
        if direction not in DIRECTIONS:
            status = '不對讀'
        elif not entries:
            status = '只見台表'
        elif key in tw:
            status = '同向同號'
        elif seen[op]:
            status = '台表僅別向'
        else:
            status = '台表未列'
        yield (
            key,
            entries,
            tw.get(key, Evidence()),
            ','.join(sorted(directions[op] - {direction})),
            ','.join(sorted(seen[op] - {direction})),
            status,
        )


def inventory(record):
    rows = table('old_sourcefile/', 'bytes', '行', '讀法', 'SHA-256')
    total = 0
    for name, (encoding, digest) in FILES.items():
        text = artifact(name)
        size = len(text.encode(encoding))
        n = text.count('\n') + int(not text.endswith('\n'))
        total += size
        record('legacy-files', name, size, n, encoding, digest)
        rows.append(row(f'`{name}`', f'{size:,}', f'{n:,}', encoding, f'`{digest}`'))
    return [
        '## 舊檔輸入',
        '',
        f'{len(FILES)} 檔、{total:,} B。讀法是無替代字元的解碼選擇，不推定作者環境。行號從 1 起；先核 SHA-256 再讀。',
        *rows,
    ]


def report(tx, rx, grouped, record, check):
    files = inventory(record)
    old, tw = declarations(), current(tx, rx, grouped)
    nums = defaultdict(set)
    for d in old:
        nums[d.name].add(d.op)
    for d in old:
        record('legacy-defines', *d, ','.join(map(str, sorted(nums[d.name] - {d.op}))))
    old_keys = {(d.direction, d.op) for d in old}
    decisions = Counter()
    ambiguous = table('方向', '號', '舊名（保留拼法）', '舊檔:行', '對照')
    examples = table('方向', '號', '舊名', '主送點', '主收路由', '場上寫', '場上讀', '台表另見', '對照')
    total = count = 0
    for (direction, op), entries, evidence, other, also, status in join(old, tw):
        labels = sorted({d.name for d in entries})
        names = ','.join(labels)
        sources = ','.join(f'{d.file}:{d.line}' for d in entries)
        record(
            'legacy-ids',
            direction,
            op,
            len(entries),
            len(labels),
            names,
            sources,
            *evidence,
            other,
            also,
            status,
        )
        decisions[direction, status] += 1
        total += 1
        if len(labels) > 1:
            count += 1
            ambiguous.append(row(direction, op, '、'.join(labels), sources, status))
        if op in (
            0,
            1004,
            1007,
            1008,
            1011,
            1013,
            1014,
            1016,
            1017,
            1029,
            1030,
            1200,
            1201,
            1242,
            1243,
            1244,
            6602,
            6603,
            6702,
            6703,
            7014,
            7028,
            7030,
            7032,
            7034,
            7036,
            7070,
            7900,
            9001,
            9002,
        ):
            examples.append(row(direction, op, names or '—', *evidence, also or '—', status))
    require(len(old) == 822 and len(nums) == 552 and count == 43, 'historical declaration census')
    require(total == len(old_keys | tw.keys()) and len(old_keys) == 510, 'direction/ID union')
    counts = table('前綴', '宣告行', '舊鍵', '台表鍵', '同向同號', '台表僅別向', '台表未列', '只見台表')
    for direction in DIRECTIONS:
        a, b, c, d = (decisions[direction, k] for k in ('同向同號', '台表僅別向', '台表未列', '只見台表'))
        counts.append(row(direction, sum(s.direction == direction for s in old), a + b + c, a + d, a, b, c, d))
    require(sum(decisions[k, '同向同號'] for k in DIRECTIONS) == len(old_keys & tw.keys()), 'common keys')
    other = Counter(d.direction for d in old if d.direction not in DIRECTIONS)
    repeats = '、'.join(f'`{k}`：{sorted(v)}' for k, v in sorted(nums.items()) if len(v) > 1)
    publish(
        'legacy-ids.md',
        [
            '# 舊標頭與台版：先分方向，再找號碼',
            '',
            '[跨版判讀](../legacy.md) · [主線](opcodes.md) · [場上](peer.md) · [舊檔](#舊檔輸入) · [抽取](../../tools/audit/legacy.py) · [聯查](../../tools/audit/legacy_ids.py)',
            '',
            f'`legacy-defines`：五個標頭共 {len(old)} 行方向巨集、{len(nums)} 種名稱、{len(old_keys)} 個方向鍵。`legacy-ids`：按 **前綴、十進位 ID** 聯集 {total:,} 列；台表 {len(tw):,} 鍵中有 {len(old_keys & tw.keys())} 鍵能對到舊名。相同鍵只表示值得核對，不保證同用途、欄位、長度或線上相容。',
            *counts,
            '',
            '* 左側只讀 `FSCommon.h`、`FSGameCommon.h`、`FSLoginCommon.h`、`NexusCommon.h`、`PacketDef.h`。排除行註解及區塊註解；只計 `#define X2Y_名稱 十進位數`，不展開 include、巨集或編譯條件，不把兩份標頭視為同一編譯單元。',
            '* 右側 C2S 取主線數字直送點，不重加 wrapper、動態號或副線；S2C 取主線分派路由，**不是**展開轉交後的複製列數。收送分列。',
            '* C2H、H2C 沿用場上表兩欄方向，有讀或有寫即列入；寫端排除僅建構、重設前的 0 和未定號。H2C 也含單送及副線路徑，讀可含 inline。次數為靜態列數，不代表封包次數。',
            '* 另列而不比對：'
            + '、'.join(f'{k} {n}' for k, n in sorted(other.items()))
            + '。`oldOther`、`twOther` 各指同號的其他方向；「未列」不是證實不存在。',
            '',
            '## 同號、換向與缺列',
            *examples,
            '',
            '舊 `H2C_HOST_CONNECT` 的 0 不用來命名台版的建構初值。`1244` 有 C2H 證據，Host 端的同號建構不多算一筆 H2C。`7028`、`7034` 各有兩個主送點；[先分層](play-modes.md)才能比較長度。',
            '',
            '## 舊檔自己也不唯一',
            '',
            f'舊名跨號：{repeats}。反過來，{count} 個方向鍵有多個拼法或意義。`sources` 是所有出處，與去重排序的 `names` 不按位置配對；逐筆看 `legacy-defines`。',
            *ambiguous,
            '',
            *files,
        ],
        check,
    )
