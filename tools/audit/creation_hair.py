"""The fallback name table, c-face slots, and models with channel bits 1 and/or 512.

No inference from a hair-like filename to a UI control, a product category or a returned loadout.
"""

from collections import Counter, defaultdict
from typing import NamedTuple

import channels
import costumes
import layers
import outfits
import wardrobe
from client import instructions, publish, require, row, table
from creation_ui import csv, text, witnesses
from previews import face_settings

TABLES = {
    'slot-names': 'id attempts match key shopRows nameState name packLookup model source channel bits hasIcon branches',
    'hair-types': 'id type channel bits source charIndex roles normalMeshes fskinSlots fskinTextures paths other missing',
    'face-branches': 'screen face name type source charIndex roles firstMesh firstTexture firstSize meshes textures paths other missing',
    'hair-tests': 'face type id base item channel normalMeshes normalTextures users textureSlots textures sizes readsIfAll mixesIfAll',
}
MASK = channels.MASKS[1] | channels.MASKS[8]
GROUPS = (1, 512, 513)


class Label(NamedTuple):
    attempts: tuple[str, ...]
    how: str
    rows: tuple[int, ...]
    state: str
    value: str


def lookup(shop, code):
    """5E9BF0. A hit with an empty ItemName is still a hit. Preserve repeated attempts and duplicate rows."""
    require(code.isascii() and code.isdecimal() and str(int(code)) == code, 'decimal item code')
    attempted = []
    for how, key in (('原碼', code), ('尾1', code[:-1] + '1'), ('尾0', code[:-1] + '0')):
        attempted.append(key)
        rows = shop.get(key, ())
        if rows:
            value = rows[0][2] if len(rows) == 1 else ''
            state = '多列' if len(rows) > 1 else '有名' if value else '空名'
            return Label(tuple(attempted), how, tuple(r[0] for r in rows), state, value)
    return Label(tuple(attempted), '無', (), '無列', '')


def verify(c, sc):
    require((channels.MASKS[1], channels.MASKS[8]) == (1, 512), 'hair comparison masks')
    require(
        [text(sc, 'T_INFO_DATA_' + str(k))[1] for k in (568, 575)] == ['<髮型>', '<髮型裝飾>'], 'two UI names'
    )
    wardrobe.pushes(
        c,
        {
            0x598C2A: 'ItemCode',
            0x598C7B: 'ItemShop.txt',
            0x598CA6: 'item_text',
            0x598CD7: 'item',
            0x5E9E4D: 'ItemName',
        },
    )
    instructions(
        c,
        {
            0x598C6B: 'call 0x9b5050',
            0x598CC0: 'call 0x9b49d0',
            0x598D02: 'call 0x9b7020',
            0x5E9CAB: 'jne 0x5e9e17',
            0x5E9D50: 'jne 0x5e9e17',
            0x5E9DDC: 'jne 0x5e9e17',
            0x5E9DE7: 'call 0xfe0da8',
            0x5E9E12: 'jmp 0x5e9ef1',
            0x5E9EB2: 'call 0xfe0da8',
            0x9B510C: 'imul ecx, ecx, 0x30',
            0x9B5157: 'call 0x562c00',
            0x9B5175: 'call 0x9b5230',
        },
    )
    witnesses(
        c,
        {
            293979: 'ItemCode',
            293987: 'ItemShop.txt',
            294011: '"item"',
            337308: '"%d"',
            337322: 'strlen',
            337359: 'ItemName',
            337383: 'strcpy',
            337393: '&Comp',
            767850: 'v4 == 0',
            767851: '9B5230',
        },
    )


def face_rows(sc, shop, raw, record):
    faces, _ = face_settings(sc)
    shapes = Counter()
    paths = Counter()
    missing = []
    first = defaultdict(list)
    for f in [*range(9), *sorted(faces)]:
        source = wardrobe.locate(shop, costumes.PartRequest(0, f'c{f}', 2)).source
        for t, _ in sc.characters.get(source, ()):
            chosen = wardrobe.select(sc, source, t, 2)
            (i,) = chosen.indices
            objects = chosen.objects
            roles = tuple(o.role for o in objects)
            shapes[roles] += 1
            files = list(wardrobe.paths(sc, raw, chosen))
            states = Counter(r.state for r in files)
            paths.update(states)
            require(objects[0].mesh and objects[0].texture and chosen.file_value == 2, 'first face object')
            if f < 9:
                first[t].append((f, files[0].path, files[1].path))
            if any(r.header is None for r in files):
                missing.append(f)
            record(
                'face-branches',
                9 if f < 9 else 11,
                f,
                faces.get(f),
                t,
                source,
                i,
                csv(roles),
                files[0].path,
                files[1].path,
                'x'.join(map(str, files[1].header or ())),
                sum(bool(o.mesh) for o in objects),
                sum(bool(o.texture) for o in objects),
                len(files),
                states['異包同名'],
                states['未見'],
            )
    require(
        shapes == {layers.SKINS: 109, ('normal', 'uskin', 'lskin'): 2, (*layers.SKINS, 'normal'): 1},
        'base shapes',
    )
    require(missing == [96, 97, 98, 100, 113, 114, 115], 'selected base paths')
    lines = [
        '## c 的第一個物件',
        '',
        '在 [預覽測例](creation-preview.md) 的 9 個一般值及 104 個特殊臉中，只取 code 0 預測包有同號 `c%d.bml`、又列出該型的分支。表內只比較一般的 0…8；數字是第一個物件的**不同路徑數**，不是問了幾次或能選幾次。',
        *table('型', '有分支的 c 值', '網格', '貼圖', 'c2 / c4 同網格', 'c2 / c4 同貼圖'),
    ]
    for t, seen in sorted(first.items()):
        by = {f: (m, p) for f, m, p in seen}
        lines.append(
            row(
                t,
                csv(sorted(by)),
                len({m for m, p in by.values()}),
                len({p for m, p in by.values()}),
                *[int(x == y) for x, y in zip(by[2], by[4], strict=True)],
            )
        )
    require(sum(map(len, first.values())) == 41, '41 ordinary branch hits')
    lines += [
        '',
        '- 型 2 的 c2、c4 同用 `res/m_face_n02.smd`，卻配 `res/m_face_n02_mp01.png`、`res/m_face_n04_mp01.png`。反過來，同膚色換型也可能換網格。不能把 +216 簡化成塗色值。',
        f'- 連同特殊的 71 支共 {shapes.total()} 支，{shapes[layers.SKINS]} 支依序 `fskin,uskin,lskin`；c38 在這之後另有 `normal` 的眼睛網格。c41、c107 則第一個就是 `normal`，不是 `fskin`。三者都是型 2。',
        f'- {paths.total()} 次非空引用，有 {paths["未見"] + paths["異包同名"]} 次未取到同包檔頭，集中於 c 值 `{csv(missing)}`。這七臉連同 **99** 都屬於「有同包 c、未見專用預覽段」；99 的模型引用卻有檔。判斷缺口要指出是哪一層。',
    ]
    return lines


def branch(sc, raw, code, src, t, bits, stats, record):
    picked = wardrobe.select(sc, src, t)
    (index,) = picked.indices
    require(picked.file_value & MASK == bits, 'channel bits')
    roles = tuple(o.role for o in picked.objects)
    slots = [i for i, v in enumerate(roles) if v == 'fskin']
    paint = [picked.objects[i] for i in slots]
    require(all(o.texture and not o.mesh for o in paint), 'face components are texture-only in this subset')
    files = list(wardrobe.paths(sc, raw, picked))
    states = Counter(r.state for r in files)
    n = sum(bool(o.mesh) for o in picked.objects if o.role == 'normal')
    stats[t] += 1
    stats['only'] += int(bool(roles) and set(roles) == {'normal'})
    stats['fskin'] += bool(slots)
    stats['gaps'] += any(o.header is None for o in files)
    record(
        'hair-types',
        code,
        t,
        picked.file_value,
        bits,
        src,
        index,
        csv(roles),
        n,
        csv(slots),
        csv(outfits.path_key(o.texture) for o in paint),
        len(files),
        states['異包同名'],
        states['未見'],
    )


class ItemFiles(NamedTuple):
    location: wardrobe.Location
    status: str
    channel: int | None
    has_icon: int | None
    branches: int | None  # 0 is a parsed BML without character nodes, not a missing BML.


def item_files(sc, shop, code):
    """Predict the two paths independently of name fallback and of each other's presence."""
    loc = wardrobe.locate(shop, costumes.item(int(code)))
    if not loc.source:
        return ItemFiles(loc, '包未定', None, None, None)
    icon = int(loc.icon in sc.images)
    if loc.source in sc.items:
        return ItemFiles(loc, '有', int(sc.items[loc.source][0]), icon, len(sc.characters[loc.source]))
    if loc.source in sc.bad:
        return ItemFiles(loc, 'XML!', None, icon, None)
    status = sc.ref_status('item', loc.source)
    require(status in ('未見', '異包同名'), f'{loc.source}: unclassified model')
    return ItemFiles(loc, status, None, icon, None)


def inventory(sc, shop, raw, record):
    scope = shop.keys() | sc.ids['item'].keys() | sc.ids['icon'].keys()
    names, models = Counter(), Counter()
    hair_labels = {}
    without_model = []
    empty_models = {}
    groups = defaultdict(Counter)
    examples = []
    exceptions = []
    for code in sorted(scope, key=int):
        title = lookup(shop, code)
        names[title.how] += 1
        names[title.state] += 1
        loc, status, value, icon, branches = item_files(sc, shop, code)
        models[status] += 1
        bits = value & MASK if value is not None else None
        has_word = '髮型' in title.value
        if has_word:
            hair_labels[code] = title
            if value is None:
                without_model.append(code)
        key = title.attempts[-1] if title.rows else ''
        record(
            'slot-names',
            code,
            csv(title.attempts),
            title.how,
            key,
            csv(title.rows),
            title.state,
            title.value,
            loc.hint,
            status,
            loc.source,
            value,
            bits,
            icon,
            branches,
        )
        if title.how == '尾0':
            exceptions.append(code)
        if code in (
            '100000',
            '100001',
            '100304',
            '199999',
            '331301',
            '1000001',
            '2113011',
            '2113861',
            '2115051',
            '2213761',
            '2710831',
            '50112011',
        ):
            examples.append(
                row(
                    code,
                    csv(title.attempts),
                    csv(title.rows) or '–',
                    title.value or title.state,
                    loc.hint,
                    loc.source or '–',
                    status,
                    value if value is not None else '–',
                    icon if icon is not None else '–',
                    branches if branches is not None else '–',
                )
            )
        if value is None:
            continue
        stats = groups[bits]
        stats['files'] += 1
        stats['exact'] += int(value == bits)
        stats['icon'] += icon
        stats['word'] += has_word
        stats[title.how] += 1
        if bits:
            if branches == 0:
                require(value == 1 and icon == 1, f'{loc.source}: expected channel 1 and an icon')
                empty_models[code] = (sc.digests[loc.source], sc.digests[loc.icon])
            for t, _ in sc.characters[loc.source]:
                branch(sc, raw, code, loc.source, t, bits, stats, record)
    require(
        len(scope) == 11160 and models == {'有': 9340, 'XML!': 1, '異包同名': 31, '未見': 1781, '包未定': 7},
        'scope of name table',
    )
    require(
        set(empty_models) == {'100000', '199999'} and len(set(empty_models.values())) == 1,
        'two empty models with matching BML and icon hashes',
    )
    bml, png = empty_models['100000']
    masked = sum(groups[b]['files'] for b in GROUPS)
    word_models = sum(group['word'] for group in groups.values())
    require(word_models + len(without_model) == len(hair_labels), 'name and model partitions')
    distinct_rows = len({label.rows for label in hair_labels.values()})
    distinct_names = len({label.value for label in hair_labels.values()})
    require(
        {k: v['files'] for k, v in groups.items()} == {0: 6551, 1: 1976, 512: 630, 513: 183}, 'hair-bit groups'
    )
    require(exceptions == ['1000001', '1000101', '1000201', '1000601', '1000801'], 'name-only fallback')
    lines = [
        '## 品名能找到，不一定能用同一列選包',
        '',
        '`598190` L293979–294016 以 `ItemCode` 設鍵，`item_text/ItemShop.txt` 登記為 `item`。`9B5080` 逐筆比記憶體的 48 B 列，遇相等交 `9B5230`。下表只試 [查詢失敗後的取名](creation-slots.md)；不猜實際載入次序，重鍵保留全部行號。',
        '',
        f'對[物品聯集](catalog.md)的 {len(scope):,} 碼，照原碼、尾 1、尾 0 的先後比「有無列」：{names["原碼"]:,}、{names["尾1"]:,}、{names["尾0"]:,}，另 {names["無"]} 碼都沒有。命中後有 {names["空名"]:,} 碼僅一列但品名去兩端空白後是空的；{names["多列"]} 碼命中重鍵。沒有為空名再試下一個鍵。',
        *table(
            '輸入',
            '依次試的鍵',
            '文字行',
            'ItemName 或狀態',
            '選包',
            '預測 BML',
            '檔況',
            '檔內值',
            '圖示',
            '分支',
        ),
        *examples,
        '',
        f'- 只有五個碼需試到尾 0 才命中：`{csv(exceptions)}`。第一個輸入以 1 結尾，第二次查的**還是原碼**。品名能用 1000000，選包卻已走預設。本欄判斷不會更改請求的數字檔名。',
        '- `2115051`、`2115052`、`2115053` 命中同一重鍵，不能從檔案的第一列斷定哪一包生效。`2113011` 則是兩包**皆有檔**，表指 8，非依目錄遇到的第一包 6。',
        f'- `slot-names.tsv` 的 `source` 是預測路徑。`model` 分可解析 {models["有"]:,}、`XML!` {models["XML!"]}、異包同名 {models["異包同名"]}、未見 {models["未見"]:,}、包未定 {models["包未定"]}（3 重鍵、4 空包號）。`hasIcon` 獨立檢查圖示，包未定才留空。',
        '',
        '## 有這兩個 bit 的模型，跟品名含「髮型」的物品有多少重合？',
        '',
        f'先查品名：只有命中單列且 `ItemName` 含「髮型」才算。共 {len(hair_labels)} 個輸入碼，對到 {distinct_rows} 個文字行、{distinct_names} 種品名。其中 {word_models} 碼可比檔內值；另外 `{csv(without_model)}` 沒有可解析的預測 BML，不能歸到 AND=0。最後一碼有圖示。',
        '',
        '從 [9,341 個預測包命中](wardrobe.md) 去掉未解析的 `2216173`。以下取 BML 的 channel **與 513 做位元 AND**。1、512 是第 2、9 格的遮罩，作對照用；「恰等」才要求原值等於第一欄。檔內值 5 落 1 組，不能說是純髮型物品。',
        *table('AND', '碼', '恰等', '有圖示', '品名含髮型', '原碼有列', '尾1有列', '尾0有列', '無列'),
    ]
    for b in (0, *GROUPS):
        st = groups[b]
        lines.append(row(b, *(st[k] for k in ('files', 'exact', 'icon', 'word', '原碼', '尾1', '尾0', '無'))))
    lines += [
        '',
        f'例：{groups[0]["word"]} 個碼的品名含髮型但兩位都沒設，包括 `2113861` 高冠髮型（256）；`2710831` 蝴蝶翅膀則是 512。不是看見「髮」或 `hair` 就算一個可換的造型。',
        '',
        '### 再按型與物件槽拆開',
        '',
        f'後三組共 {masked:,} 碼，但只有 {masked - len(empty_models):,} 碼至少有一列 `character`。`100000` 與 `199999` 的 `branches` 都是 0（不是空欄）。兩份 BML 都只有 channel 1，SHA-256 前 12 碼同為 `{bml[:12]}`，兩張圖示也同為 `{png[:12]}`。`100000` 以尾 1 找到 `100001` 的名字，並沒有借用後者的三個分支。',
        '',
        '按檔內實列的 type 統計。不列無此型的測項，各檔內未見重複 type。缺口是該支任一非空引用未得同包檔頭的支數；有缺口也照算該支。',
        *table('AND', *('型' + t for t in outfits.TYPES), '合計', '只有 normal', '有 fskin', '有缺口'),
    ]
    for b in GROUPS:
        st = groups[b]
        counts = [st[t] for t in outfits.TYPES]
        lines.append(row(b, *counts, sum(counts), st['only'], st['fskin'], st['gaps']))
    total = sum(groups[b]['fskin'] for b in GROUPS)
    lines += [
        '',
        f'有 `fskin` 的 {total} 支，這類槽全都只有 texture、沒有 mesh。若另有 `normal` 網格，其自用貼圖仍走另一條路。同一支同時有兩種用途的實例是 `2213761`。',
    ]
    return lines


def examples(sc, shop, raw, record):
    lines = [
        '## 代入一個基底加一件物品',
        '',
        '用 [合成順序](layers.md) 試算，並非從風格號碼推到物品。先放 c 列、再放 i 列；物品第二值假設為 0，才使用檔內值。只計 `fskin` 使用者和供圖，假定讀取全成功。表中 normal 的網格、貼圖僅列 i 檔，省略包名。',
        *table('基底:型', '物品', 'normal 網格', 'normal 貼圖', 'fskin 使用槽', '供圖槽', '取圖', '合成'),
    ]
    variants = {}
    for f, t, code in [
        *((2, 2, n) for n in range(100301, 100305)),
        (4, 2, 100304),
        (2, 2, 710501),
        (2, 4, 2113011),
        (2, 4, 2113861),
        (20, 2, 2213761),
        (38, 2, 2213761),
        (41, 2, 2213761),
    ]:
        requests = (costumes.PartRequest(0, f'c{f}', 2), costumes.item(code))
        base, item = choices = tuple(
            wardrobe.select(sc, wardrobe.locate(shop, q).source, t, q.override) for q in requests
        )
        require(
            all(b.state == '單支' and all(p.header for p in wardrobe.paths(sc, raw, b)) for b in choices),
            'two loaded branches',
        )
        (own,) = [o for o in item.objects if o.role == 'normal' and o.mesh]
        mesh = outfits.path_key(own.mesh)
        tex = outfits.path_key(own.texture)
        if f == 2 and 100301 <= code <= 100304:
            variants[code] = (mesh, sc.images[tex], sc.digests[tex])
        face = layers.plane(choices, 'fskin')
        images = [outfits.path_key(j.object(choices).texture) for j in face.textures]
        sizes = csv('x'.join(map(str, sc.images[path])) for path in images)
        a, b = csv(face.users), csv(face.textures)
        record(
            'hair-tests',
            f,
            t,
            code,
            base.source,
            item.source,
            item.channel,
            mesh,
            tex,
            a,
            b,
            csv(images),
            sizes,
            face.reads,
            face.mixes,
        )
        lines.append(
            row(
                f'c{f}:{t}',
                code,
                mesh.split('/')[1],
                tex.split('/')[1],
                a or '–',
                b or '–',
                face.reads,
                face.mixes,
            )
        )
    require(
        {m for m, _, _ in variants.values()} == {'res/m_hair_a02_n.smd'}
        and {s for _, s, _ in variants.values()} == {(128, 128)}
        and len({h for _, _, h in variants.values()}) == 4,
        '100301…100304: same mesh, four different PNGs',
    )
    lines += [
        '',
        f'- `100301…100304` 在型 2 用同一網格，後三碼以尾 1 命中同一品名。四張 128×128 PNG 的 SHA-256 前 12 碼依序是 `{csv(h[:12] for _, _, h in variants.values())}`，不只檔名不同。這不是創角 `upper` 的四個索引。',
        '- `2213761` 另有 `res31/c20_hair.png`。配 c20 時，基底網格需要的兩張 512×256 圖依序來自 0.0（`res31/c20.png`）與 1.1（`res31/c20_hair.png`），合成一次。換成 c41，1.1 供圖仍在，但沒有使用者，取圖為 0。這些配對只測供圖邏輯，沒有認定可裝、已持有或實際顯示。',
    ]
    return lines


def report(c, sc, shop, raw, record, check):
    verify(c, sc)
    lines = [
        '# 臉和髮型｜同名、同網格、同一格是三種不同的比較',
        '',
        '[創角指南](../creation.md) · [一般頁](creation-normal.md) · [預覽](creation-preview.md) · [槽名與後備品名](creation-slots.md) · [外觀清單](wear-lists.md)',
        '',
        '**創角預覽用 c 基底與回來的物品碼。** 髮型與髮型裝飾是角色裝備格的文案。下面用檔案驗證能組出哪些候選，不把 `557630` 的輸出 +16 當成檔內值，也不以某件物品的名字填一個創角欄位。',
        '',
        *face_rows(sc, shop, raw, record),
        '',
        *inventory(sc, shop, raw, record),
        '',
        *examples(sc, shop, raw, record),
        '',
        '`face-branches.tsv` 以 `source + charIndex` 對 `item-objects.tsv`。c110、111 的首模型與 c112 的首圖要看「原名」：前表列包內路徑，後表列 BML 文字，檔名字串不同，原始位元組可對上（ASCII 不分大小寫）。',
        '`slot-names.tsv` 以 id 對 `items.tsv`；`hair-types.tsv` 以 id、type 對 `part-choices.tsv` 的 id、charType。`hair-tests.tsv` 的槽號是列.物件，兩者從 0 起。',
    ]
    publish('creation-hair.md', lines, check)
