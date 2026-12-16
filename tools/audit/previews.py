"""Shop and ActionSlot name selection, camera candidates and special-character associations."""

import re
from collections import Counter, defaultdict

from client import counts, instructions, publish, require, row, table
from timelines import LINKS, refs
from ui_calls import literal

# B126B0 inserts the options in a different order from both the XML and B13DF0.
# Each tuple gives the B13DF0 selector's XML tag and map offset in DWORDs.
OPTIONS = (
    ('INGAMEMOTION', 25),
    ('POSITIONSPECIALCEREMORY', 21),
    ('INGAMESOUND', 29),
    ('FACEOFF', 17),
    ('SUBTITLE', 33),
    ('STYLECOUNT', 37),
    ('LOBBYMOTION', 45),
    ('INGAMENOTE', 49),
    ('SNSDITEMSHOP', 53),
    ('PROPENSITY', 41),
)
TABLES = {
    'previews': 'kind no variant shopRow title call Cline name man rim cameraPacks cameraFrames numberedMan numberedRim M F',
    'actions': 'shopRow code title branch candidate man rim cameraFrames',
    'faces': 'face name local motionRows types exact ' + ' '.join(tag for tag, _ in OPTIONS),
    'face-motions': 'row face type name rotate ordinal groupSize repeated exact M F trimmed',
}


def action_code(code, info):
    """76A190, for the positive decimal ActionSlot codes only. 'info' is the value at +4072."""
    require(0 < code <= 0x7FFFFFFF - 3, 'expected positive ActionSlot code')
    if info not in (4, 5) or code // 10000 % 2:
        return code
    return code + (1 if code // 10000000 == 1 or code // 100000 % 2 else 3)


def skill_shop(sc):
    shop = {}
    for i, (no, kind, name, *_) in enumerate(sc.txt['skillshop.txt'], 2):
        key = int(kind), int(no)
        require(key not in shop and key[0] in (2, 3), f'SkillShop {key}')
        shop[key] = i, name
    return shop


def verify(c):
    instructions(
        c,
        {
            0xB10583: 'call 0xb105b0',
            0xB105A3: 'call 0xb126b0',
            0xB10C3C: 'call 0xb14bc0',
            0xB10DEF: 'call 0xb18520',
            0xB13B54: 'call 0x567000',
            0xB13E18: 'cmp dword ptr [ebp - 0x11c], 9',
            0xB13E2B: 'jmp dword ptr [edx*4 + 0xb14130]',
            0x90C5BA: 'mov eax, dword ptr [eax + 0x714]',
            0x85F11A: 'call 0x90c5b0',
            0x85F132: 'call 0x445b00',
            0x85F15A: 'je 0x85f19e',
            0x85F193: 'call 0x85ebe0',
            0x85F19E: 'push 0x109647c',
            0x85F1D0: 'call 0x85ebe0',
            0x85ED1F: 'call 0xb30090',
            0x85ED3C: 'je 0x85ed61',
            0x85ED42: 'push 0x1095f08',
            0x85ED5C: 'jmp 0x85ec93',
            0x85ED71: 'call 0xb95a50',
            0x766752: 'call 0x90c5b0',
            0x76676A: 'call 0x445b00',
            0x766792: 'je 0x7667c7',
            0x7667BC: 'call 0x766210',
            0x7667C7: 'push 0x109647c',
            0x7667EA: 'call 0x766210',
            0x76634F: 'call 0xb30090',
            0x76638C: 'jmp 0x7662c3',
            0x7663A1: 'call 0xb95a50',
            0x7656D0: 'call 0x7689e0',
            0x768A18: 'call 0x76a190',
            0x768A30: 'push 0x107259c',
            0x768AB2: 'call 0x768bd0',
            0x768C83: 'push 0x1083638',
            0x768CFE: 'call 0xb30090',
            0x768D1B: 'call 0xb95a50',
            0x76A1C9: 'mov edx, dword ptr [ecx + 0xfe8]',
            0x76A1E3: 'cmp dword ptr [ebp - 8], 4',
            0x76A1ED: 'cmp dword ptr [ebp - 8], 5',
            0x76A1FD: 'mov ecx, 0x2710',
            0x76A21F: 'mov ecx, 0x989680',
            0x76A250: 'mov ecx, 0x186a0',
            0x76A240: 'add ecx, 1',
            0x76A27A: 'add ecx, 3',
            0x76A289: 'add ecx, 1',
        },
    )
    for addr, word in [
        ('0x109647c', 'STOP'),
        ('0x1095f08', 'skill%d'),
        ('0x107259c', '%d'),
        ('0x1083638', 'ActionSlot'),
    ]:
        require(literal(c, addr) == word, f'preview literal {word}')
    for count, rand, slot in [
        (0xB13896, 0xB138C7, 0x1C),
        (0xB139D6, 0xB13A07, 0x1C),
        (0xB13B9C, 0xB13BCD, 0x28),
    ]:
        instructions(
            c, {count: 'call 0xb14ea0', rand: 'call 0xfe0dfc', rand + 6: f'idiv dword ptr [ebp - {slot:#x}]'}
        )
    opts = '\n'.join(c.body(0xB13DF0))
    # Match XML lookups and insertions in source order; PE selector uses a different order.
    reader = '\n'.join(c.body(0xB126B0))
    tags = re.findall(r'sub_55CC10\(v24, "(\w+)"\)', reader)
    offsets = re.findall(r'v\d+ = v88 \+ (\d+);', reader)
    require(
        tags[0] == 'FaceID' and dict(zip(tags[1:], map(int, offsets), strict=True)) == dict(OPTIONS),
        'face option insertions',
    )
    for i, (_, offset) in enumerate(OPTIONS):
        pc = c.u32(0xB14130 + 4 * i) + 14
        instructions(c, {pc: f'add ecx, {offset * 4:#x}', pc + (3 if offset * 4 < 128 else 6): 'call 0xb14a40'})
        require(re.search(rf'case {i}:\s+v25 = \*sub_B14A40\(this \+ {offset},', opts), f'Face option {i}')


def skill_report(idx, previews, shop, record):
    keys = {(int(group[1]), no) for group, no in previews}
    rows = []
    names = set()
    stats = Counter()
    for kind, no in sorted(keys | shop.keys()):
        shop_row, title = shop.get((kind, no), (None, ''))
        default = ''
        for variant in ('D', 'W'):
            choices = previews.get((variant + str(kind), no), ())
            if choices:
                (choice,) = choices
                name, pc, line = choice.name, f'{choice.va:X}', choice.line
                names.add(name)
                if variant == 'D':
                    default = name
                else:
                    require(name == default + '_W', f'preview suffix {kind}:{no}')
            else:
                require((kind, no) not in keys, 'one-sided preview')
                name, pc, line = 'STOP', '', None
            man, rim = (idx.hits(k, name, False) for k in ('man', 'rim'))
            cameras = idx.cameras_for(name)
            packs = ','.join(p for p, _ in cameras)
            frames = ','.join(str(n) for _, n in cameras)
            numbered = [idx.get('#' + k, name) for k in ('man', 'rim')]
            m, f = (idx.get(g, name) for g in ('M', 'F'))
            if choices:
                require(len(man) == len(rim) == 1 and cameras, f'preview evidence {name}')
                stats['multi'] += len(cameras) > 1
                stats['game'] += bool(m or f)
                stats['first'] += man[0].source.split('/')[0] == rim[0].source.split('/')[0] == cameras[0][0]
                stats['same'] += man[0].frames == rim[0].frames == cameras[0][1]
            record(
                'previews',
                kind,
                no,
                variant,
                shop_row,
                title,
                pc,
                line,
                name,
                refs(man),
                refs(rim),
                packs,
                frames,
                *map(refs, numbered),
                refs(m),
                refs(f),
            )
            if variant == 'D':
                d_pack, d_pc = packs, pc
            else:
                require(d_pack == packs, f'camera pack differs {name}')
                rows.append(
                    row(
                        kind,
                        no,
                        shop_row or '–',
                        title or ('空' if shop_row else '–'),
                        f'`{default or "STOP"}`',
                        d_pc or '–',
                        pc or '–',
                        packs or '–',
                    )
                )
    require(len(keys) == 136 and len(previews) == 272 and len(names) == 250, 'preview key count')
    out = (
        [
            '# 技能、ActionSlot 與特殊角色的動作候選',
            '',
            LINKS + ' · [兩種圖示](catalog.md) · [技能位元](skill-flags.md)',
            '',
            '## 技能預覽：以 Kind、No 接 `SkillShop.txt`',
            '',
            f'表中 {len(shop)} 鍵，`445B00` 選名 {len(keys)} 鍵，交集 {len(keys & shop.keys())}。D 是 `90C5B0` 其餘值、W 是 4／5。逐一驗證同鍵 W 名為 D 加 `_W`。沒有選名的列在兩個上游都回退到 `STOP`（不是 `STOP_W`）。',
            f'{len(previews)} 個有選名分支、{len(names)} 種逐字名。合查三個 skill 包，每個分支恰有一個人段、一個框段，皆有同名無尾碼鏡頭；{stats["first"]} 個兩段與首個鏡頭同包，{stats["multi"]} 個另有後續包同名鏡頭。三者幀數都相同 {stats["same"]} 個，另在 M 或 F 清單見同名 {stats["game"]} 個。',
            '表列從 2 起（含標頭）。「空」為有鍵但空名，– 為無此鍵或無賦值呼叫。鏡頭按 `skill → skill2 → skill3` 檔案順序，非圖示分包公式。完整 D／W 名、兩路 SAP、鏡頭幀數及 M／F 另見 `previews.tsv`。',
        ]
        + table('Kind', 'No', '表列', '名稱', 'D 名或回退', 'D call', 'W call', '鏡頭包')
        + rows
    )
    return out


def action_report(idx, sc, record):
    rows = []
    changed = 0
    stats = defaultdict(Counter)
    for i, (raw, title, _) in enumerate(sc.txt['actionslot.txt'], 2):
        code = int(raw)
        require(str(code) == raw, 'action decimal spelling')
        candidates = []
        for branch, info in [('other', 1), ('4/5', 4)]:
            name = str(action_code(code, info))
            man, rim = (idx.hits(k, name, True) for k in ('man', 'rim'))
            cameras = idx.cameras_for(name, True)
            frames = cameras[0][1] if cameras else None
            stats[branch]['both'] += bool(cameras and man)
            stats[branch]['rim'] += bool(rim)
            changed += name != raw
            record('actions', i, code, title, branch, name, refs(man), refs(rim), frames)
            candidates.extend([name, '/'.join(str(n) for n in (len(man), len(rim), len(cameras)))])
        rows.append(row(i, title, *candidates))
    return (
        [
            '',
            '## `ActionSlot.txt` 的正整數碼',
            '',
            f'按表列 {len(rows)} 筆各試兩條分支。`info+4072` 為 4／5 時 {changed} 筆變號；其餘原碼有 {stats["other"]["both"]} 筆同時見人段與鏡頭，變號規則下有 {stats["4/5"]["both"]} 筆。見框段分別為 {stats["other"]["rim"]}／{stats["4/5"]["rim"]} 筆。',
            '三個數依序為 ActionSlot 包內 `skill_list` 所列人段、固定框段、無尾碼鏡頭命中數。原始表號不一定直接到達呼叫點；缺框段不推論動作無效。',
        ]
        + table('表列', '名稱', '原碼', '人/框/鏡', '4／5 候選', '人/框/鏡')
        + rows
    )


def face_settings(sc):
    """Join the two character tables by FaceID, never by row number or a translated name."""
    strings = sc.actors['characterstring.bml']
    options = sc.game_config['specialcharacter_info/characteroption.bml']
    names = {int(k): v for k, v in strings}
    opts = {int(x.findtext('FaceID')): {e.tag: int(e.text) for e in x if e.tag != 'FaceID'} for x in options}
    require(
        len(names) == len(strings) == len(opts) == len(options) == 104 and names.keys() == opts.keys(),
        'face identities',
    )
    return names, opts


def face_report(idx, sc, record):
    folder = 'specialcharacter_info/'
    names, opts = face_settings(sc)
    local = {key: title for key, title, *_ in sc.txt['special_text.txt']}
    motions = [
        (int(v.findtext('Face')), int(v.findtext('Type')), v.findtext('MotionName'), v.findtext('MotionRotate'))
        for v in sc.game_config[folder + 'charactermotion.bml']
    ]
    repeats = Counter(motions)
    size = Counter((f, t) for f, t, _, _ in motions)
    sequence = Counter()
    hits = Counter()
    stats = defaultdict(Counter)
    groups = defaultdict(Counter)
    for i, entry in enumerate(motions, 1):
        face, kind, name, rotate = entry
        require(face in names and name and name.isascii(), f'CharacterMotion #{i}')
        groups[face][kind] += 1
        sequence[face, kind] += 1
        t = stats[kind]
        t['rows'] += 1
        all_hits, m, f = (idx.get(g, name) for g in ('all', 'M', 'F'))
        trimmed = idx.get('all', name.strip()) if name.strip() != name else ()
        t['space'] += name.strip() != name
        t['exact'] += bool(all_hits)
        t['M'] += bool(m)
        t['F'] += bool(f)
        hits[face] += bool(all_hits)
        record(
            'face-motions',
            i,
            face,
            kind,
            name,
            rotate,
            sequence[face, kind],
            size[face, kind],
            repeats[entry],
            refs(all_hits),
            refs(m),
            refs(f),
            refs(trimmed),
        )
    require(len(motions) == 2207 and hits.total() == 1090, 'face motion coverage')
    out = [
        '',
        '## 角色設定：Face → Type → 多筆',
        '',
        f'{len(names)} 個 FaceID、{len(groups)} 個有動作。{len(size):,} 組 Face/Type，其中 {sum(v > 1 for v in size.values())} 組多筆。原列 {len(motions):,}，四欄完全相同若去重只剩 {len(repeats):,}，此處不去重。',
        f'逐字命中全庫 {hits.total():,} 列，首尾有空白 {sum(t["space"] for t in stats.values())} 列。`face-motions.tsv` 的 trimmed 僅旁列修剪後命中，不改原鍵；重複列也保留 DOM 次序。',
        '動作列參照 `CharacterMotion.bml`，選項來自 `CharacterOption.bml` 而非動作 Type。`MotionRotate` 原文分布：'
        + counts(Counter(v or '空' for *_, v in motions))
        + '。',
    ] + table('Type', 'Face 數', '原列', '有空白', '全庫命中', 'M', 'F')
    for kind, t in sorted(stats.items()):
        out.append(
            row(
                kind,
                sum(kind in group for group in groups.values()),
                *(t[k] for k in ('rows', 'space', 'exact', 'M', 'F')),
            )
        )
    out += [
        '',
        '### `B13DF0` 選項查找',
        '',
        '欄序與 `CharacterOption.bml` 不同。位移以 DWORD 計，統計原值，非有效人數。',
    ] + table('選值', '欄', '+DWORD', '值=次數')
    for key, (tag, offset) in enumerate(OPTIONS):
        out.append(row(key, tag, offset, counts(Counter(str(v[tag]) for v in opts.values()))))
    out += [
        '',
        '### 逐 Face',
        '',
        '中文只取 `special_text.CharID` 等於 `CharacterName` 者；選項列值為 1 的序號，另列非布林 STYLECOUNT。',
    ] + table('Face', '鍵', '本地名', '設定列', '同名列', '選項（除 5）', '5', 'Type 集合')
    for face, name in sorted(names.items()):
        tags = ','.join(str(i) for i, (tag, _) in enumerate(OPTIONS) if i != 5 and opts[face][tag] == 1)
        types = ','.join(map(str, sorted(groups[face])))
        record(
            'faces',
            face,
            name,
            local.get(name),
            groups[face].total(),
            types,
            hits[face],
            *(opts[face][tag] for tag, _ in OPTIONS),
        )
        out.append(
            row(
                face,
                name,
                local.get(name, '–'),
                groups[face].total(),
                hits[face],
                tags,
                opts[face]['STYLECOUNT'],
                types,
            )
        )
    return out


def report(c, sc, idx, previews, shop, record, check):
    verify(c)
    out = (
        skill_report(idx, previews, shop, record)
        + action_report(idx, sc, record)
        + face_report(idx, sc, record)
    )
    publish('previews.md', out, check)
