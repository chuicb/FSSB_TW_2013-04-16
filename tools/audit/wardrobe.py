"""9041E0: distinguish a model-pack prediction, a single character node and actual named paths."""

import re
from collections import Counter, defaultdict
from typing import NamedTuple

import catalog
import channels
import costumes
import outfits
from client import BASE, counts, instructions, publish, require, row, table
from wire import integer

TABLES = {
    'base-files': 'source template face number packByZero status types branches objects channel exact raw other missing gaps',
    'face-bases': 'face name predicted status types copies cVariants dVariants',
    'part-choices': 'id lookup shopRow source icon hasIcon charType selection indices usedIndex channel rank objects mesh normal skin layers exact raw other missing',
    'part-channels': 'channel models withIcon slots winningKey rank firstCode',
}
# These are filenames, not all files starting with c or d in an item pack.
BASE_FILE = re.compile(r'item\d*/(?:c(\d+)(?:_(\d+))?|d(\d+)(\d))\.bml')


def pushes(c, expected, wide=False):
    """Verify the literal *at* the specified PUSH, preserving case and the terminating zero."""
    for pc, value in expected.items():
        ((op, arg),) = [(op, z) for va, op, z in c.asm(c.fn_at(pc)) if va == pc]
        addr = integer(arg)
        require(op == 'push' and addr is not None and 0x106D000 <= addr < 0x1181000, f'{pc:X}: constant')
        buf = (value + '\0').encode('utf-16le' if wide else 'ascii')
        require(c.pe[addr - BASE : addr - BASE + len(buf)] == buf, f'{pc:X}: key {value}')


def verify(c):
    instructions(
        c,
        {
            0x90505F: 'push 0x9050c0',
            0x905064: 'push 5',
            0x905066: 'push 0x1c',
            0x90506B: 'add eax, 0x14',
            0x905084: 'mov dword ptr [edx + 0x10], 0',
            0x90510C: 'mov dword ptr [eax], 0xffffffff',
            0x90511A: 'add ecx, 4',
            0x90512A: 'add ecx, 0x10',
            0x9043F3: 'mov eax, dword ptr [ebp + 8]',
            0x9043F6: 'mov dword ptr [edx], eax',
            0x904412: 'mov edx, dword ptr [ebp + 8]',
            0x904416: 'push 0',
            0x90441C: 'call 0x9a9850',
            0x9A990E: 'call 0x9b5080',
            0x9A996E: 'mov byte ptr [ebp + eax - 0x85], 0x31',
            0x9A99D8: 'call 0x9b5080',
            0x9A9A16: 'cmp dword ptr [ebp + 0x10], 0x1e8480',
            0x9A9A1D: 'jge 0x9a9a51',
            0x9A9A8C: 'cmp dword ptr [ebp + 0x10], 0x1e8480',
            0x9A9A93: 'jge 0x9a9ac7',
            0x9A9BCF: 'cmp dword ptr [ebp - 0x88], 0',
            0x9A9C0E: 'cmp dword ptr [ebp - 0x88], 1',
            0x9A9C6F: 'cmp dword ptr [ebp - 0x88], 1',
            0x9044FB: 'call 0x904f80',
            0x9045B7: 'cmp dword ptr [0x11b67f0], 1',
            0x9045BE: 'sete cl',
            0x9045D1: 'call 0x58e1d0',
            0x9046B9: 'call 0x47f540',
            0x904750: 'call 0xfe0e80',
            0x90475B: 'mov dword ptr [edx + 0x10], eax',
            0x90475E: 'cmp dword ptr [ebp + 0x10], 0',
            0x904762: 'je 0x90476d',
            0x904767: 'mov ecx, dword ptr [ebp + 0x10]',
            0x90476A: 'mov dword ptr [eax + 0x10], ecx',
            0x9047B1: 'mov edx, dword ptr [ecx + 0x714]',
            0x904827: 'call 0x47f540',
            0x47F5A5: 'mov ecx, dword ptr [edx + 0x94]',
            0x90486A: 'cmp dword ptr [ebp - 0x10], 0',
            0x904880: 'je 0x90497a',
            0x9048D1: 'mov dword ptr [ebp - 0xd0], 0',
            0x9049CD: 'call 0x47f450',
            0x47F4B5: 'mov ecx, dword ptr [edx + 0x90]',
            0x904A00: 'mov dword ptr [ebp - 0x58], 0',
            0x904A31: 'call 0x47f6c0',
            0x904A36: 'cmp dword ptr [ebp - 0x58], eax',
            0x904A39: 'jge 0x904ed2',
            0x904A66: 'call 0x47f630',
            0x904ABF: 'call 0x47f540',
            0x904CAF: 'call 0x47f540',
            0x904CCC: 'je 0x904d78',
            0x904D5D: 'imul edx, edx, 0x1c',
            0x904D63: 'lea ecx, [eax + edx + 0x18]',
            0x904D67: 'call 0x4459c0',
            0x904DC8: 'call 0x47f540',
            0x904DE5: 'je 0x904e91',
            0x904E76: 'imul eax, eax, 0x1c',
            0x904E7C: 'lea ecx, [ecx + eax + 0x24]',
            0x904E80: 'call 0x4459c0',
            0x904EED: 'mov dword ptr [ebp - 0x120], 1',
        },
    )
    pushes(
        c,
        {
            0x9A98D2: 'item',
            0x9A999C: 'item',
            0x9A9A1F: 'item',
            0x9A9A51: 'item2',
            0x9A9A95: 'icon',
            0x9A9AC7: 'icon2',
            0x9A9B5F: 'PakNum',
            0x9A9C50: 'item%d',
            0x9A9CAE: 'icon%d',
            0x9044EC: '.bml',
            0x9047B8: '/root/character[@type="%d"]',
            0x90447F: 'face LoadXML Fail!0',
            0x9045F8: 'face LoadXML Fail!1',
            0x904898: 'face LoadXML Fail!2',
        },
    )
    pushes(
        c,
        {
            0x904672: '/root/channel',
            0x904983: './object',
            0x904A78: './type',
            0x904C68: './mesh',
            0x904D81: './texture',
        },
        True,
    )
    roles = []
    for key, pc, line, name in [
        (0x904B4F, 0x904B70, 687604, 'normal'),
        (0x904B9D, 0x904BBE, 687615, 'fskin'),
        (0x904BEB, 0x904C0C, 687626, 'uskin'),
        (0x904C36, 0x904C57, 687637, 'lskin'),
    ]:
        kind = outfits.ROLES[name]
        pushes(c, {key: name})
        instructions(c, {pc - 6: 'imul ecx, ecx, 0x1c', pc: f'mov dword ptr [edx + ecx + 0x14], {kind}'})
        require(
            f'"{name}"' in c.lines[line - 3] and f'v116[7 * j + 5] = {kind};' in c.lines[line], f'L{line}: role'
        )
        roles.append(row(name, kind, f'{key:X}', f'{pc:X}', line))
    return roles


class Location(NamedTuple):
    hint: str
    line: int | None
    source: str
    icon: str


def locate(shop, request):
    """A prediction only when the existing catalog has a single nonempty PakNum or a default."""
    hint, candidates = catalog.item_candidates(shop, str(request.code))
    if len(candidates) != 1:
        return Location('重鍵', None, '', '')
    ((line, num, _),) = candidates
    if not num or not int(num):
        return Location('空包號', line, '', '')
    suffix = '' if int(num) == 1 else str(int(num))
    icon = f'icon{suffix}/u{request.code}.png' if request.code else ''
    return Location(hint, line or None, f'item{suffix}/{request.stem}.bml', icon)


class Choice(NamedTuple):
    source: str
    state: str
    indices: tuple[int, ...]
    file_value: int | None
    channel: int | None
    objects: tuple[outfits.Part, ...]


def select(sc, source, who, override=0):
    """One node only. Keep every matching index so that a duplicate is not an unqualified hit."""
    require(0 <= override < 2**32, 'channel override')
    if source not in sc.characters:
        state = 'XML!' if source in sc.bad else '未見檔' if source else '包未定'
        return Choice(source, state, (), None, None, ())
    raw = sc.items[source][0]
    require(raw.isascii() and raw.isdecimal() and int(raw) < 2**31, f'{source}: decimal channel')
    chars = sc.characters[source]
    hits = tuple(i for i, (t, _) in enumerate(chars) if t == str(who))
    objects = chars[hits[0]][1] if hits else ()
    require(len(objects) <= 5, f'{source}: outside 5-slot examples')
    status = '無 type' if not hits else '單支' if len(hits) == 1 else '重複 type'
    return Choice(source, status, hits, int(raw), override or int(raw), objects)


class File(NamedTuple):
    path: str
    state: str
    header: tuple[int, ...] | None


def evidence(sc, raw, source, tag, value):
    require(tag in ('mesh', 'texture'), 'object field')
    if not value:
        return File('', '省略' if value is None else '空值', None)
    dst = outfits.path_key(value)
    k = source, 'item.' + tag, dst
    actual = raw.get(k, dst)
    state = '原名' if k in raw else sc.ref_status(k[1], dst)
    header = (sc.mesh_headers if tag == 'mesh' else sc.images).get(actual)
    require((header is not None) == (state in ('命中', '原名')), f'{source}: {tag} header {actual}')
    return File(actual, state, header)


def paths(sc, raw, choice):
    for o in choice.objects:
        for tag, value in (('mesh', o.mesh), ('texture', o.texture)):
            if value:
                yield evidence(sc, raw, choice.source, tag, value)


def index_bases(sc, shop, raw, record):
    hits = defaultdict(Counter)
    files = defaultdict(list)
    gaps = []
    variants = defaultdict(list)
    names = {int(k): v for k, v in sc.actors['characterstring.bml']}
    for src in sorted(sc.entries):
        m = BASE_FILE.fullmatch(src)
        if not m:
            continue
        face = int(m[1] or m[3])
        num = m[2] or m[4]
        tag = 'd' if m[3] else 'c_' if m[2] else 'c'
        stem = src.split('/')[1][:-4]
        loc = locate(shop, costumes.PartRequest(0, stem, 2))
        predicted = loc.source == src
        if tag == 'c':
            files[face].append(src)
        elif predicted:
            variants[tag, face].append(int(num))
        chars = sc.characters.get(src, ())
        kinds = [t for t, _ in chars]
        require(len(set(kinds)) == len(kinds) and (chars or src in sc.bad), f'{src}: base types')
        refs = []
        for t in kinds:
            b = select(sc, src, t, 2)
            require(b.file_value == 2, 'unexpected base channel')
            refs.extend(paths(sc, raw, b))
        absent = sorted({r.path for r in refs if r.header is None})
        status = (
            'XML!'
            if not chars
            else '缺'
            if absent
            else '原名'
            if any(r.state == '原名' for r in refs)
            else '齊'
        )
        per = Counter(r.state for r in refs)
        bucket = hits[tag, predicted]
        bucket.update(files=1, branches=len(kinds), objects=sum(len(x) for _, x in chars))
        bucket.update(per)
        bucket[status + '檔'] += 1
        if status != '齊':
            gaps.append(
                row(
                    src,
                    ','.join(kinds) or '—',
                    status,
                    '、'.join(absent[:2]) + ('…' if len(absent) > 2 else '') or '—',
                )
            )
        record(
            'base-files',
            src,
            tag,
            face,
            num,
            int(predicted),
            status,
            ','.join(kinds),
            len(kinds),
            sum(len(x) for _, x in chars),
            sc.items[src][0] if chars else None,
            *(per[k] for k in outfits.OUTCOMES),
            ','.join(absent),
        )
    faces = Counter()
    other = []
    var = []
    for face, name in sorted(names.items()):
        src = locate(shop, costumes.PartRequest(0, f'c{face}', 2)).source
        state = '有檔' if src in sc.entries else '異包' if files[face] else '未見'
        faces[state] += 1
        if state == '異包':
            other.extend(files[face])
        copies = ','.join(p for p in files[face] if p != src)
        record(
            'face-bases',
            face,
            name,
            src,
            state,
            sc.items.get(src, ('', ''))[1],
            copies,
            *(channels.csv(sorted(variants.get((tag, face), ()))) for tag in ('c_', 'd')),
        )
    for key, items in sorted(variants.items()):
        if key[0] == 'd':
            require(sorted(items) == [1, 2, 3], 'd suffix range')
            var.append(key[1])
    require(sum(v['files'] for v in hits.values()) == 172 and faces.total() == 104, 'base-files census')
    return [
        '## code 0 的基底查哪個包？',
        '',
        '`90CC30`、`90D0A0` 和 `90C710` 的這些基底呼叫用 **code 0、第二值 2**，不是以 face 查表。此表無 `0`，改尾查 `1` 也未見，走預設 `item`。其餘包同 stem 不自動補上。`base-files.tsv` 對所有包中符合三種數字模板的檔逐一列出；不含 `c99cobi.bml`。`c_` 指 `c{face}_{數字}`。只依檔名分組，沒有聲稱每種都能由上述入口得到。',
        *table('模板', 'code 0 所指', '檔', 'XML!', '分支', 'object', '文字中', '原名', '異包同名', '未見'),
        *(
            row(
                tag,
                '是' if hit else '否',
                v['files'],
                v['XML!檔'],
                v['branches'],
                v['objects'],
                *(v[k] for k in outfits.OUTCOMES),
            )
            for (tag, hit), v in sorted(hits.items())
        ),
        '',
        f'- 就 `item/d{{face}}{{尾數}}.bml` 而言，只有 {channels.csv(var)} 這 {len(var)} 個 face，各見 1、2、3。程式判 1…7，並不保證七個 stem 都有檔。',
        f'- 另取 [角色文字表](previews.md) 的 {faces.total()} 個 FaceID 試 `c{{FaceID}}`，{counts(faces)}。只見異包的是 {"、".join(other)}。這是同號比較，未把 `STYLECOUNT` 直接解為後綴，也不把重名副本當成命中。',
        '- 下表只列 XML 未解、需原名比對或存在路徑缺口的檔，每檔最多示兩個缺口。齊、原名與缺按**全部列出分支**統計；一支有缺口不一定是要求的那一支。完整非空引用可接 `item-objects.tsv`。',
        *table('實檔', 'types', '狀態', '缺口例'),
        *gaps,
    ]


def predictions(sc, shop):
    for code in sorted(sc.ids['item'], key=lambda k: (int(k), k)):
        require(code == str(int(code)) and len(code) >= 4, 'numeric item stem')
        loc = locate(shop, costumes.item(int(code)))
        if loc.source in sc.entries:
            yield code, loc


def item_tests(sc, shop, raw, record):
    totals = Counter()
    lookup = Counter()
    physical = 0
    empty, bad = [], []
    stats = defaultdict(Counter)
    bychannel = defaultdict(list)
    duplicate = []
    objects = Counter()
    doubled = Counter()
    without = Counter()
    strict = {}
    present = Counter()
    for code, loc in predictions(sc, shop):
        src = loc.source
        has = loc.icon in sc.images
        if has:
            strict[code] = loc.hint, src
        totals[has] += 1
        lookup[loc.hint] += 1
        if src in sc.items:
            bychannel[int(sc.items[src][0])].append((code, has))
            physical += len(sc.characters[src])
            if not sc.characters[src]:
                empty.append(code)
        else:
            require(src in sc.bad, f'{src}: no item data')
            bad.append(src)
        for t in outfits.TYPES:
            item = select(sc, src, t)
            branch = stats[has, t]
            branch[item.state] += 1
            if len(item.indices) > 1:
                duplicate.append(code + ':' + t)
            refs = list(paths(sc, raw, item))
            u = Counter(r.state for r in refs)
            geometry = [o for o in item.objects if o.mesh]
            normal = sum(o.role == 'normal' for o in geometry)
            textures = Counter(o.role for o in item.objects if o.role != 'normal' and o.texture)
            if item.indices:
                branch.update(u)
                branch['空支'] += not refs
                branch['缺支'] += any(r.header is None for r in refs)
                objects[len(item.objects)] += 1
                doubled.update(role for role, v in textures.items() if v > 1)
                present[bool(geometry), bool(textures)] += 1
                if not has and any(r.header is None for r in refs):
                    without[code] += 1
            record(
                'part-choices',
                code,
                loc.hint,
                loc.line,
                src,
                loc.icon,
                int(has),
                t,
                item.state,
                channels.csv(item.indices),
                item.indices[0] if item.indices else None,
                item.file_value,
                channels.priority(item.channel) if item.channel is not None else None,
                len(item.objects),
                len(geometry),
                normal,
                len(geometry) - normal,
                textures.total(),
                *(u[k] for k in outfits.OUTCOMES),
            )
    require(strict == sc.selected_items and totals == {True: 9218, False: 123}, 'model vs two-file selection')
    for v, items in sorted(bychannel.items()):
        record(
            'part-channels',
            v,
            len(items),
            sum(has for _, has in items),
            channels.csv(channels.slots(v)),
            channels.winner(v),
            channels.priority(v),
            items[0][0],
        )
    noicon = sum((v for (h, _), v in stats.items() if not h), Counter())
    require(physical == objects.total() + len(duplicate) == 34978, 'one extra branch per duplicate')
    return [
        '## 選到模型包，不代表有圖示；有檔，也不代表有該 type',
        '',
        f'從 [目錄](catalog.md) 的第一格 ✓ 取單一預測包，不以圖示為條件，共 **{totals.total():,}** 個 ID（{counts(lookup)}）。每個分別試 type 1…5 一次（`part-choices.tsv` 共 {totals.total() * 5:,} 列）；未列者仍計「無 type」，不是指該物品應適用五種角色。',
        '',
        f'只有 `{channels.csv(bad)}` 解析失敗，五種測試都保留 XML!；`{channels.csv(empty)}` 則能解析但沒有 character。其餘檔案合計 {physical:,} 個 character 節點，未去掉重複 type。',
        *table('圖示', 'type', '單支', '重複', '無 type', 'XML!', '選中但無非空路徑', '選中有缺口'),
        *(
            row(
                '有' if h else '未見',
                t,
                *(stats[h, t][k] for k in ('單支', '重複 type', '無 type', 'XML!', '空支', '缺支')),
            )
            for h in (True, False)
            for t in outfits.TYPES
        ),
        '',
        f'- `47F540`（虛表 +148）取一個節點，`47F450`（+144）才取清單。重複的 `{", ".join(duplicate)}`（ID:type）保留全部索引，為代算取文件首支，不串接兩個 character。例 `50610361` 的第一支有 normal 模型和貼圖，第二支只有 type。',
        f'- {totals[False]} 個無圖示的預測模型有 {noicon["單支"]} 個 type 命中。非空路徑按文字命中 {noicon["命中"]:,} 次，未見 {noicon["未見"]} 次；有缺口的 ID 與支數：{counts(without)}。不能由無圖示推斷模型成敗。',
        f'- 以上選中 {objects.total():,} 支，各支 object 數分布：{counts(objects)}。按有無非空 mesh 和供合成的非空 texture 分，兩者都有 {present[True, True]:,}、只見 mesh {present[True, False]:,}、只見合成 texture {present[False, True]:,}、兩者皆無 {present[False, False]:,} 支。這裡**不把 normal 的自用貼圖算進合成**。同一支同型有多張合成貼圖：{counts(doubled)}。',
        f'- `part-channels.tsv` 有 {len(bychannel)} 個檔內值，均按第二值 0 試算，含沒有 character 的檔；slots 僅供與同值的 [UI 測試](channels.md) 比較，不是預測本機目錄的值。',
    ]


def report(c, sc, record, check):
    roles = verify(c)
    shop = catalog.item_rows(sc)
    raw = outfits.byte_matches(sc)[0]
    require(
        locate(shop, costumes.PartRequest(0, 'c1', 2)) == Location('預設', None, 'item/c1.bml', ''), 'base pack'
    )
    out = [
        '# 從請求 stem 到角色分支和五個物件槽',
        '',
        '[判讀](../appearance.md) · [重建](costumes.md) · [原始選包與路徑](item-models.md) · [逐人代入](appearances.md) · [合成](layers.md)',
        '',
        '## 先建列，後讀欄位',
        '',
        '以下只查包內 BML。`90441C` 以 kind 0 查 `9A9850`，`9044EC/4FB` 在原 stem 接 `.bml`；`9045B7` 比 `11B67F0 == 1`，交 `58E1D0`。L288792–288834 還有另作 XML 檔名的分支。兩次表查 `9A990E/99D8` 之間只改查表鍵尾 byte 為 1（`9A996E`）；查無才按 2,000,000 分預設，查到但 PakNum 為 0 或空不套預設。保留重鍵，不任選一列。',
        '',
        '列長 160 B。`905020 → 9050C0` 初始化 code、+16 為零，+4 是 stem。`904672–76A` 以 `atoi` 讀 `/root/channel` 寫 +16，**若第二值非零，再整個覆寫**，不是 OR。`9047B1` 取角色 +1812 代 `/root/character[@type="%d"]`；face 影響檔名，不是此參數。',
        '',
        'L687564–687695 按 `./object` 順序，j 從 0 算。`+20+28j` 的初值 −1，模型字串在 `+24+28j`，貼圖字串在 `+36+28j`，初始均空。建構器設五槽，這批選中分支均不超過五；讀物件的迴圈比的是 DOM 長度。',
        *table('type 原文', '整數', '字面 PUSH', '欄位寫點', 'C 行'),
        *roles,
        '',
        '`face LoadXML Fail!0/1/2` 三個字面鍵分別在 `90447F/45F8/4898`，對應空包名、文件讀取不成、找不到該 type。第三種在 +16 已賦值之後。成功讀完節點 `904EED` 寫 1，仍不是 mesh 或貼圖載入結果。這些記錄字串是分支證據，沒有讀到執行期日誌。',
        '',
        *index_bases(sc, shop, raw, record),
        '',
        *item_tests(sc, shop, raw, record),
    ]
    publish('wardrobe.md', out, check)
    return shop, raw
