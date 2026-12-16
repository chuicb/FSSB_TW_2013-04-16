"""Check the B79090 stage-relative model/animation rule, independent of literal NSF references."""

import re
from collections import Counter, defaultdict
from typing import NamedTuple

from client import BASE, image, publish, require, row, table

TABLES = {
    'geometry': 'source index offset objectId modelRaw modelLocal modelResult labelHex labelMatch animRaw animLocal animResult modelBones animBones commonBones comparison modelHex animHex',
}
OUTCOMES = ('同路徑', '僅場地包', '跨包同內容', '跨包異內容', '僅原路徑', '皆缺')


class Match(NamedTuple):
    original: str
    local: str
    result: str


def resolve(pack, value, digests):
    # B36000, 69C060: split before escaping bytes so a rendered \xNN is not a path separator.
    path = value.replace(b'\\', b'/').lower().decode('ascii', 'backslashreplace')
    original = path if '/' in path else pack + '/' + path
    local = pack + '/' + path.rpartition('/')[2]
    if local not in digests:
        result = '僅原路徑' if original in digests else '皆缺'
    elif original == local:
        result = '同路徑'
    elif original not in digests:
        result = '僅場地包'
    else:
        result = '跨包同內容' if digests[original] == digests[local] else '跨包異內容'
    return Match(original, local, result)


def skeleton_overlap(model, anim):
    """Compare both NUL-trimmed names per bone. Preserve order, case and multiplicity."""
    n = sum((Counter(model) & Counter(anim)).values())
    if model == anim:
        result = '同序'
    elif n == len(model) == len(anim):
        result = '異序'
    elif not n:
        result = '無交集'
    elif n == len(anim):
        result = '動畫子集'
    else:
        result = '部分'
    return len(model), len(anim), n, result


def stage_index(sc):
    catalog = {f'stage{int(num):02}': (idx, name) for idx, num, name in sc.txt['stage.txt']}
    packs = sorted(p for p in sc.packs if re.fullmatch('stage[0-9]+', p))
    require(
        len(catalog) == len(sc.txt['stage.txt']) == 20 and len(packs) == 25 and catalog.keys() <= set(packs),
        'stage packs',
    )
    lines = [
        '',
        '## 表列、縮圖與環境檔',
        '',
        '索引來自 map_text/stage.txt，– 為沒列出或沒找到；縮圖按 `{包}/{包}.png`。環境檔欄是各檔 SHA-256 前 10 碼，不是載入順序。',
    ] + table('索引', '表名', '包', '縮圖', 'stage.occ', 'default.ev2', 'stage.ev2')
    for pack in sorted(packs, key=lambda p: int(catalog.get(p, ('999',))[0])):
        key, name = catalog.get(pack, ('–', '–'))
        size = sc.images.get(f'{pack}/{pack}.png')
        occ = pack + '/stage.occ' in sc.entries
        ev = [sc.digests.get(f'{pack}/{file}.ev2', '–')[:10] for file in ('default', 'stage')]
        require(pack + '/stage.nsf' in sc.geometry, f'default NSF {pack}')
        if pack in catalog:
            require(occ and size == (227, 114) and ev[1] != '–', f'catalog stage: {pack}')
        lines.append(row(key, name, pack, '×'.join(map(str, size)) if size else '–', '✓' if occ else '–', *ev))
    evs = Counter()
    for (_, kind, dst), n in sc.refs.items():
        if kind.startswith('EV2.'):
            evs[kind, dst.rpartition('/')[2], sc.ref_status(kind, dst)] += n
    lines += ['', 'EV2 仍按寫明的檔名查同包，不套 NSF 規則。未區分環境開關。'] + table(
        '欄位', '檔名', '結果', '次'
    )
    lines.extend(row(*key, n) for key, n in sorted(evs.items()))
    return catalog, lines


def stage_markup(sc, catalog):
    # 5816C0: ball.bml and rim.bml have distinct consumers. Do not pool them with config.*.
    totals, targets = defaultdict(Counter), defaultdict(set)
    for (src, kind, dst), n in sc.refs.items():
        if not kind.startswith('stage.'):
            continue
        pack, file = src.split('/')
        key = file, kind
        totals[key][sc.ref_status(kind, dst)] += n
        targets[key].add(dst.removeprefix(pack + '/'))
    lines = [
        '',
        '## 球、籃框及其他場景標記',
        '',
        '原參照按來源檔名拆開，仍去頭尾空白。裸名按同包，保留寫明的路徑。`ball` 的 sap/path 只見讀值，不把文字缺口升格成載入失敗。',
    ] + table('來源檔名', '欄位', '目標', '次數', '命中', '異包同名', '未見')
    for key, c in sorted(totals.items()):
        lines.append(row(*key, ', '.join(sorted(targets[key])), c.total(), c['命中'], c['異包同名'], c['未見']))
    packs, sides = set(), Counter()
    for src, (_, root) in sorted(sc.stage_markup.items()):
        if not src.endswith('/rim.bml'):
            continue
        pack = src.partition('/')[0]
        packs.add(pack)
        for side in root.findall('rim/*'):
            sides[side.tag] += 1
            require((side.findtext('smd').strip(), side.findtext('sap').strip()) == ('rim.smd', 'rim.sap'), src)
        m = sc.bone_names[pack + '/rim.smd']
        a = sc.bone_names[pack + '/rim.sap']
        require(m == a and len(m) == 60, f'rim bone names: {src}')
    require(catalog.keys() <= packs and {p + '/rim.sap' for p in packs} == sc.rim_clips.keys(), 'rim packs')
    require(len(sc.rim_calls) == 9 and all(len(v) == 9 for v in sc.rim_clips.values()), 'rim clips')
    lines += [
        '',
        '### 籃框動畫：包內有 SAP 也要再核對片段鍵',
        '',
        f'{len(packs)} 份 rim.bml 含 home {sides["home"]}、away {sides["away"]}。每包的 rim.smd / rim.sap 主骨架皆為 60 骨且兩名欄逐筆同序。',
        '以 C 中 B323E0 的 R_S_SHOT_* / R_S_DUNK_* 字面鍵與這批 rim.sap 的 clip 首名逐 byte 比較；各包計一次，不按 home、away 加倍。只對照名稱，不推論播放。',
    ] + table('鍵', 'C 行', '命中包', '表列場地命中包', '未命中位置')
    for key, calls in sorted(sc.rim_calls.items()):
        hits = {p for p in packs if key in sc.rim_clips[p + '/rim.sap']}
        lines.append(
            row(
                f'`{key}`',
                ', '.join(map(str, calls)),
                len(hits),
                len(hits & catalog.keys()),
                ', '.join(sorted(packs - hits)) or '–',
            )
        )
    for src, labels in sorted(sc.rim_clips.items()):
        for i, label in enumerate(labels):
            if label not in sc.rim_calls:
                lines += ['', f'另見 `{src}` 第 {i} 段（從 0 起）為 `{label}`，未列入上述 C 字面鍵。']
    return lines


def geometry(sc, catalog):
    by_file = defaultdict(Counter)
    literal = Counter()
    populations = defaultdict(Counter)
    labels, skeletons, different = Counter(), Counter(), []
    misses, contrasts, name_examples = [], [], []
    for src, group in sorted(sc.geometry.items()):
        pack, file = src.split('/')
        c = by_file[src]
        require(len({o.object_id for o in group}) == len(group), f'object IDs: {src}')
        for index, obj in enumerate(group):
            label, unused, animation = obj.refs
            m = resolve(pack, obj.name, sc.digests)
            a = resolve(pack, animation, sc.digests) if animation else None
            literal[src, 'NSF.path', m.original] += 1
            other = resolve(pack, label.strip(), sc.digests)
            literal[src, 'NSF.local', other.original] += 1
            if a:
                literal[src, 'NSF.local', a.original] += 1
            base = m.local.partition('/')[2]
            require(
                obj.kind == 1
                and not unused
                and base.endswith('.smd')
                and not base.startswith(('occ_', 'glow_', 'bnd_')),
                f'special geometry: {src}',
            )
            require(
                not a or (m.local in sc.digests and a.local.endswith('.sap')), f'animation before model: {src}'
            )
            location = (f'`{src}`', index, obj.object_id, f'0x{obj.offset:x}')
            for tag, hit in [('SMD', m), ('SAP', a)]:
                if not hit:
                    continue
                c[tag] += 1
                c[tag, hit.result] += 1
                if hit.local not in sc.digests:
                    misses.append(row(*location, hit.original, hit.local))
                if hit.result == '跨包異內容' and c[tag, hit.result] == 1:
                    contrasts.append(
                        row(
                            *location,
                            hit.original,
                            hit.local,
                            sc.digests[hit.original][:10],
                            sc.digests[hit.local][:10],
                        )
                    )
            # +112 is retained as counterevidence, not used for the B79090 lookup.
            label_state = '同名' if m.local == other.local else '異名'
            if label != label.strip():
                label_state += '尾空白'
            labels[label_state] += 1
            if other.local != m.local:
                c['異名'] += 1
                if c['異名'] == 1:
                    name_examples.append(row(*location, m.local, other.local))
            comparison = ('', '', '', '')
            if a and a.local in sc.digests:
                comparison = skeleton_overlap(sc.bone_names[m.local], sc.bone_names[a.local])
                skeletons[comparison[-1]] += 1
                if comparison[-1] != '同序':
                    different.append(row(*location, base, a.local.partition('/')[2], *comparison))
            sc.export(
                'geometry',
                src,
                index,
                obj.offset,
                obj.object_id,
                *m,
                label.hex(),
                label_state,
                *(a or ('', '', '')),
                *comparison,
                obj.name.hex(),
                animation.hex(),
            )
        c['NSF'] = 1
        populations['全體'].update(c)
        if file == 'stage.nsf':
            populations['預設'].update(c)
            if pack in catalog:
                populations['表列預設'].update(c)
    require(literal == {k: n for k, n in sc.refs.items() if k[1].startswith('NSF.')}, 'NSF literal census')
    overall = populations['全體']
    require((overall['NSF'], overall['SMD'], overall['SAP']) == (38, 1881, 279), 'geometry counts')
    require(skeletons.total() == overall['SAP'] and len(misses) == 2, 'stage-local misses')
    lines = [
        '# 場景：對照 NSF 原路徑與場地包內檔名',
        '',
        '[欄位與呼叫證據](../asset-loading.md) · [原統計](references.md) · [同名 XML/BML](markup.md) · [音效](audio.md)',
        '',
        '只試 B79090 的一般物件分支。SMD 取記憶體 +8 的末段、SAP 取非空 +136 的末段，回到 NSF 所在包比對；+112 只作對照。命中指找到檔，不表示實際載入。',
        '',
        '三組範圍相互包含：全體、只取 stage.nsf、只取表列場地的 stage.nsf。次數含重複；跨包同／異內容都要求兩邊各有一份，再比完整 SHA-256。',
    ] + table('範圍', 'NSF', '欄', '次數', *OUTCOMES, '場地包命中')
    for scope, c in populations.items():
        for tag in ['SMD', 'SAP']:
            numbers = [c[tag, result] for result in OUTCOMES]
            require(sum(numbers) == c[tag], 'stage outcomes')
            lines.append(row(scope, c['NSF'], tag, c[tag], *numbers, sum(numbers[:4])))
    lines += (
        [
            '',
            '## 場地包未命中',
            '',
            '以下序號從 0 起。ID 是物件 +104 的值，不拿序號替代；offset 從 NSF 起算，指向 type DWORD。',
        ]
        + table('NSF', '序號', 'ID', 'offset', '原路徑', '場地包候選')
        + misses
    )
    lines += ['', '## 原路徑也存在但內容不同：每個 NSF、每欄各取首例', '', '末兩欄是 SHA-256 前 10 碼。']
    lines += table('NSF', '序號', 'ID', 'offset', '原路徑', '場地包', '原 SHA', '場 SHA') + contrasts
    lines += (
        [
            '',
            '## +112 若被當成模型名',
            '',
            f'忽略 ASCII 大小寫與頭尾空白後，仍有 {sum(n for k, n in labels.items() if k.startswith("異名"))} 筆不同；原欄位帶空白 {sum(n for k, n in labels.items() if k.endswith("空白"))} 筆。+124 全空。下表每個有差異的 NSF 取首例。',
        ]
        + table('NSF', '序號', 'ID', 'offset', '+8 末段', '+112 對照')
        + name_examples
    )
    lines += (
        [
            '',
            '## 同場 SMD / SAP 主骨架',
            '',
            f'{skeletons.total()} 對中 {skeletons["同序"]} 對的每骨兩個 name65（截到 NUL）逐筆同序。其餘列在下表，共通數按兩名組合取重數交集。只比較名稱，未驗矩陣、軌道映射或播放。',
        ]
        + table('NSF', '序號', 'ID', 'offset', 'SMD', 'SAP', '模型骨', '動畫骨', '共通', '對照')
        + different
    )
    lines += [
        '',
        '## 逐檔明細',
        '',
        '「僅場地」與「異內容」依 SMD / SAP 排列；末欄為 +112 與 +8 的末段異名筆數。',
    ]
    lines += table('NSF', 'SMD', 'SAP', '僅場地', '異內容', '場地包缺', '異名')
    for src, c in by_file.items():
        diffs = [f'{c["SMD", key]} / {c["SAP", key]}' for key in ['僅場地包', '跨包異內容']]
        missing = sum(c[tag, result] for tag in ('SMD', 'SAP') for result in ('皆缺', '僅原路徑'))
        lines.append(row(f'`{src}`', c['SMD'], c['SAP'], *diffs, missing, c['異名']))
    return lines


def report(sc, check):
    # The second delimiter is an unnamed rdata constant in the C file.
    pe = image()
    rva = 0x1072864 - BASE
    require(pe[rva : rva + 2] == b'/\0', 'B36000 delimiter')
    # 9278A0: the C listing misgroups the pushed arguments between two calls (L705264–705265).
    call = 0x927E36 - BASE
    disp = int.from_bytes(pe[call + 1 : call + 5], 'little', signed=True)
    require(pe[call] == 0xE8 and BASE + call + 5 + disp == 0xB7C2D0, 'rim animation call')
    catalog, index = stage_index(sc)
    lines = geometry(sc, catalog)
    normal = sc.geometry['stage57/stage.nsf']
    no_flash = sc.geometry['stage57/stage_noflash.nsf']
    changes = [(i, a, b) for i, (a, b) in enumerate(zip(normal, no_flash, strict=True)) if a[1:] != b[1:]]
    ((i, a, b),) = changes
    require(
        a.kind == b.kind
        and a.object_id == b.object_id
        and a.refs[1:] == b.refs[1:]
        and all(o.name.endswith(o.refs[0]) for o in (a, b)),
        'NoFlash counterpart',
    )
    lines += [
        '',
        '### stage57 的 NoFlash 對照',
        '',
        f'兩版各 {len(normal)} 筆。只比 type、ID 與四個字串，差別只見於序號 {i}（ID {a.object_id}）：+8、+112 的檔名由 `{a.refs[0].decode("ascii")}` 改為 `{b.refs[0].decode("ascii")}`。未比較未解數值或判定實際選路。',
    ]
    publish('stage-models.md', lines + index + stage_markup(sc, catalog), check)
