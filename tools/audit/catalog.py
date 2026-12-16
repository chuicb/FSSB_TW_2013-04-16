"""Cross-check client tables against filenames; do not infer the server's product catalog."""

from collections import Counter, defaultdict

from client import counts, publish, require, row, table


def item_rows(scan):
    shop = defaultdict(list)
    for i, (code, num, name, _) in enumerate(scan.txt['itemshop.txt'], 2):
        require(code.isdecimal() and (num.isdecimal() or not num), 'item row')
        shop[code].append((i, num, name.strip()))
    return shop


def item_candidates(shop, code):
    """9A9850 lookup keys. Neither a second lookup nor a default changes the requested stem."""
    fallback = code[:-1] + '1'
    if code in shop:
        return '原碼', shop[code]
    if fallback in shop:
        return '尾1', shop[fallback]
    return '預設', [(0, '2' if int(code) >= 2000000 else '1', '')]


def item_index(scan):
    shop = item_rows(scan)
    ids = set(shop) | scan.ids['item'].keys() | scan.ids['icon'].keys()
    rows, statuses = [], Counter()
    scan.selected_items.clear()
    for code in sorted(ids, key=lambda k: (int(k), k)):
        hint, candidates = item_candidates(shop, code)
        suffixes = [n if n != '1' else '' for _, n, _ in candidates if n and int(n)]
        marks = []
        for typ in ('item', 'icon'):
            actual = scan.ids[typ].get(code, set())
            ok = [typ + s in actual for s in suffixes]
            mark = '✓' if ok and all(ok) else '△' if any(ok) else ('異' if actual else '–')
            if not suffixes:
                mark = '?'
            marks.append(mark)
            scan.stats[typ + '_' + mark] += 1
            if len(actual) > 1:
                scan.stats[typ + '_multi'] += 1
        statuses[hint] += 1
        statuses[''.join(marks)] += 1
        if marks == ['✓', '✓'] and len(suffixes) == len(candidates) == 1:
            # Only this build's unambiguous predictions, never just the first physical copy.
            scan.selected_items[code] = (hint, f'item{suffixes[0]}/i{code}.bml')
        locations = []
        for typ in ('item', 'icon'):
            locations.append(
                ','.join(p[len(typ) :] or '1' for p in sorted(scan.ids[typ].get(code, set()))) or '–'
            )
        info = []
        for pack in sorted(scan.ids['item'].get(code, set())):
            props = scan.items.get(f'{pack}/i{code}.bml')
            info.append('/'.join(map(str, props)) if props else 'XML!')
        fields = (
            code,
            hint,
            ','.join(str(i) if i else '–' for i, _, _ in candidates),
            ','.join(n or '空' for _, n, _ in candidates),
            *locations,
            ''.join(marks),
            ','.join(info),
            '；'.join(name or '–' for _, _, name in candidates),
        )
        scan.export('items', *fields)
        rows.append(row(*fields))
    return rows, statuses


def skill_pack(kind, number, flag):
    """5F6DA0. The two arms disagree only for kind=2, number=40."""
    if (kind == 2 and number >= 52) or (kind == 3 and number >= 76):
        return 'skill3'
    if (kind == 2 and number >= (40 if flag else 41)) or (kind == 3 and number >= 64):
        return 'skill2'
    return 'skill'


def icon_catalog(sc):
    def packs(file):
        return ','.join(sorted(sc.byname.get(file, ()))) or '–'

    lines = [
        '',
        '## skillshop 與 trainingshop',
        '',
        '技能鍵依 L294029–294038 為 SkillNo + Kind；訓練以 TrainingNo 及推定 Kind 1 檢查（L337555–337590）。',
        '名稱以 10000 × Kind + No 及另加 1000 的兩種形式（L605009、545817）；預測包按 5F6DA0 分別列 11B6934 關 / 開。',
        '✓✓ 依序指基本、+1000 兩種檔名都在所預測的包（有兩候選時須皆有），非可學習判定。',
    ]
    for name, title in [('skillshop', '技能'), ('trainingshop', '訓練')]:
        items = sc.txt[name + '.txt']
        pairs = set()
        nums = set()
        results = Counter()
        rows = []
        for r in items:
            n = int(r[0])
            kind, label = (int(r[1]), r[2]) if name == 'skillshop' else (1, r[1])
            nums.add(n)
            pairs.add((n, kind))
            options = list(dict.fromkeys(skill_pack(kind, n, m) for m in (False, True)))
            images = [f's{10000 * kind + n + off}.png' for off in (0, 1000)]
            match = ''.join('✓' if all(p + '/' + f in sc.entries for p in options) else '–' for f in images)
            results[match] += 1
            a, b = images
            rows.append(row(f'{n}+{kind}', label, ' / '.join(options), a, packs(a), b, packs(b), match))
        lines += [
            '',
            f'### {title}',
            '',
            f'{len(items)} 筆、{len(nums)} 個號碼、{len(pairs)} 種組合。{counts(results)}。',
        ]
        lines += table('No + Kind', '表名', '預測包', '基本', '實包', '加 1000', '實包', '對照') + rows
    lines += [
        '',
        '## actionslot',
        '',
        'L504903、505333 兩種圖名；另查同號無副檔名相機，不假定每個動作都要有三份。',
    ]
    lines += table('Code', '名稱', 'a{Code}.png', 'as{Code}.png', '相機幀數')
    cameras = {src: frames for src, frames, _ in sc.cameras}
    for n, label, _ in sc.txt['actionslot.txt']:
        lines.append(
            row(
                n, label, packs('a' + n + '.png'), packs('as' + n + '.png'), cameras.get('actionslot/' + n, '–')
            )
        )
    lines += ['', '## coachcardshop', '', 'L338069 的字面檔名候選，不含未列在此表的圖。']
    lines += table('CardCode', '名稱', '檔名', '有同名圖的包')
    for n, label, *_ in sc.txt['coachcardshop.txt']:
        file = 'c' + n + '.png'
        lines.append(row(n, label, file, packs(file)))
    return lines


def catalog(sc, check):
    items, statuses = item_index(sc)
    names = Counter(name.strip() for _, _, name, _ in sc.txt['itemshop.txt'] if name.strip())
    summary = [
        '# 用戶端 ID、文字與資源對照',
        '',
        '[方法](../assets.md) · [引用問題](references.md)',
        '',
        '## 文字表',
        '',
        '非空 CRLF 記錄數含第一列；欄數分布去掉第一列，保留尾端空欄。僅作離線稽核：客戶端也會把單獨的 CR 或 LF 當成分隔。',
    ]
    summary += table('包/檔', '解碼選擇', '記錄數', '欄數=筆數', '第一列非空欄')
    summary.extend(row(*v) for v in sorted(sc.tables))
    summary += [
        '',
        '### 兩種斷行法有差異的表',
        '',
        '前欄同上，後欄以 CR 或 LF 任一 byte 為界、保留純空白列但略過零長片段。兩者皆含第一列。',
        'itemshop 在兩種斷行下可辨為數字的 ItemCode、PakNum 序列相同；此檢查不保證文字或其他表相同。',
    ]
    summary += table('表', 'CRLF 非空白列', '分隔 byte 非零長列', '有單獨換行的 CRLF 列')
    for name, (n, m, positions) in sorted(sc.line_breaks.items()):
        summary.append(row(name, n, m, ', '.join(map(str, positions)) or '–'))
    summary += [
        '',
        '### 文字與物品重鍵、空包號',
        '',
        '列從 1 起算（含首列，略過全空白）；保留歧義，不用後一列覆蓋前一列。',
    ]
    summary += table('表', '鍵', '列', '觀察')
    for name in ('text.txt', 'itemshop.txt'):
        group = defaultdict(list)
        for i, r in enumerate(sc.txt[name], 2):
            group[r[0]].append((i, r[1]))
            if name == 'itemshop.txt' and not r[1]:
                summary.append(row(name, r[0], i, '空 PakNum'))
            if name == 'text.txt' and len(r) != 2:
                summary.append(row(name, r[0], i, f'{len(r)} 欄'))
        for k, values in sorted(group.items()):
            if len(values) > 1:
                summary.append(
                    row(
                        name,
                        k,
                        ','.join(str(i) for i, n in values),
                        'PakNum ' + ','.join(n for i, n in values) if name == 'itemshop.txt' else '重鍵',
                    )
                )
    summary += [
        '',
        '## 物品對照分冊',
        '',
        '每列一個十進位 ID。聯集為 ItemShop 第一欄、item 系列 `i數字.bml` 及 icon 系列 `u數字.png`；非數字命名、`c*`、`d*` 和 XML 備份不強行併入。',
        '',
        f'- 聯集 {len(items):,}。查表途徑與結果（兩組各自合計等於聯集）：{counts(statuses)}。',
        f'- 原表 ItemName 去頭尾空白後有 {sum(names.values()):,} 列非空、{len(names):,} 種字串，{sum(n > 1 for n in names.values())} 種不只一列。包含原表佔位字串，不能用名稱當主鍵。',
        f'- 同一 ID 出現在多包：BML {sc.stats["item_multi"]}、PNG {sc.stats["icon_multi"]}。',
        f'- item 系列有效 XML {len(sc.items):,}：channel {counts(sc.channel)}；character type {counts(sc.skin)}；object type {counts(sc.types)}。',
        '',
    ]
    for k in range(0, len(items), 2500):
        batch = items[k : k + 2500]
        name = f'items-{k // 2500 + 1}.md'
        start, end = [s.split('|')[1].strip() for s in (batch[0], batch[-1])]
        label = f'{start}–{end}（{len(batch):,} 筆）'
        summary.append(f'- [{label}]({name})')
        report = [
            f'# 物品 ID {label}',
            '',
            '[回總表](catalog.md) · [命名規則](../assets.md)',
            '',
            'Shop 列是以 CRLF 計且起算 1 的原表位置。「尾1」指只把查表用 ID 末位換 1，檔名仍用原 ID；預設看 200 萬門檻。',
            '預期與實際欄皆為包號（1 代表無後綴）。兩記號依序核對 BML、PNG：✓ 所有候選包皆有，△ 部分，異 僅其他包有，– 未見，? PakNum 空。',
            'ItemName 是對應 Shop 列的物品名稱（去頭尾空白）；重鍵以「；」依原順序並列，– 代表空白或無列。尾1 的名稱只屬於查表鍵。',
            'BML 欄為 channel / 有哪些 character type（逐位） / object 數；多個 BML 按實包順序。存在不代表可用、可購買或 XML 解析成功。',
        ]
        report += (
            table('ID', '途徑', 'Shop 列', '預期', '實 item', '實 icon', '對照', 'BML', 'ItemName') + batch
        )
        publish(name, report, check)
    summary += [
        '',
        '## StageIndex → StagePakNum',
        '',
        '索引不是包號；NSF 是該包全部候選，含編輯備份，不等於一律載入。',
    ]
    summary += table('索引', '名稱', '包', 'NSF', 'OCC')
    for idx, num, name in sc.txt['stage.txt']:
        pack = f'stage{int(num):02}'
        nsf, occ = [
            sorted(p.split('/')[1] for p in sc.entries if p.startswith(pack + '/') and p.endswith(ext))
            for ext in ('.nsf', '.occ')
        ]
        summary.append(row(idx, name, pack, ', '.join(nsf) or '–', len(occ)))
    summary += [
        '',
        '## 特殊角色',
        '',
        '只做字面關聯。比對角色 key 與 special_text.CharID，動作名以 ASCII 小寫對所有 SAP 的第一個 clip name65 欄，不判斷實際選包與角色可用性。',
    ]
    actors = sc.actors['characterstring.bml']
    options = Counter(v[0] for v in sc.actors['characteroption.bml'])
    names = {r[0] for r in sc.txt['special_text.txt']}
    faces = {v[0] for v in actors}
    summary += [
        '',
        f'角色字串 {len(actors)}、選項 {sum(options.values())}、動作 {sum(map(len, sc.motions.values())):,}。只在選項或動作出現的 Face：{sorted((set(options) | sc.motions.keys()) - faces)}。',
    ]
    summary += table('FaceID', 'CharacterName', '文字鍵', '選項列', '動作列', '不同 Type', '動作名命中次')
    for key, name in actors:
        motions = sc.motions[key]
        summary.append(
            row(
                key,
                name,
                '✓' if name in names else '–',
                options[key],
                len(motions),
                len({m[0] for m in motions}),
                sum(n.lower() in sc.labels for _, n in motions),
            )
        )
    summary += icon_catalog(sc)
    publish('catalog.md', summary, check)
    print('items', statuses)
