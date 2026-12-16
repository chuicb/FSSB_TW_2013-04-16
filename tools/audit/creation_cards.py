"""Special page one: verify anchor positions, then evaluate filename branches on observed stems only."""

import re
from collections import Counter, defaultdict
from typing import NamedTuple

from client import instructions, publish, require, row, table
from creation_list import neighbors
from creation_ui import buttons, csv, witnesses
from previews import face_settings
from ui_assets import widgets
from ui_templates import names
from wardrobe import pushes

PREFIX = 'button_character_chargedpopup_'
LAYOUT = 'Layout_Character_Button_'
TABLES = {
    'special-layout': 'source groupIDs ordinal layoutChild id child rect levelChild notOpenChild',
    'special-cards': 'pack groups face name localRow local hasC types levels enable disable description info changeInfo',
    'special-paint': 'pack face name level status selected hide absolute main second mainPresent secondPresent',
    'special-teams': 'id name large small',
}


class Paint(NamedTuple):
    main: str
    second: str


def art(stem, level, status, selected, hide, absolute):
    """66A940. Stems already lowercased as in the pack index. Empty means no second call."""
    require(0 <= status <= 255 and absolute >= 0, 'current row status')
    if status == 2:
        return Paint(stem + '_button_disable.bml', f'slot{absolute}_disable.bml')
    style = 'enable' if selected else 'disable'
    return Paint(f'{stem}_button_{style}.bml', '' if hide else f'{stem}_lv_{level}_{style}.bml')


def description(stem, group):
    return stem + '_description.bml', 'changeavatar_info.bml' if group == 15 else stem + '_info.bml'


def verify(c):
    pushes(
        c,
        {
            0x667463: 'group0.bml',
            0x6676AD: PREFIX + '%d',
            0x667B15: LAYOUT,
            0x66795C: 'Layout_Team_LargeIcon',
            0x6679EF: 'Layout_Team_Left',
            0x667A82: 'Layout_Team_Right',
            0x667C10: 'Layout_Character_Description',
            0x667CB3: 'Layout_Character_Info',
            0x66A498: '_LargeIcon.bml',
            0x66A65D: '_SmallIcon.bml',
            0x66A823: '_SmallIcon.bml',
            0x66A972: PREFIX,
            0x66A989: 'sprite_character_notopen_',
            0x66AE1F: '_button_disable.bml',
            0x66AEAC: '_disable.bml',
            0x66AED2: 'slot',
            0x66B12D: '_button_enable.bml',
            0x66B1C6: '_enable.bml',
            0x66B1EC: '_LV_',
            0x66B4DD: '_button_disable.bml',
            0x66B576: '_disable.bml',
            0x66B59C: '_LV_',
            0x66B948: '_description.bml',
            0x66BA7A: 'ChangeAvatar_info.bml',
            0x66BA8C: '_info.bml',
            0x66BD21: 'TEXT1',
            0x66BDF5: 'TEXT2',
            0x6723C3: 'CharName',
            0x5B8C66: 'sp_text',
            0x599365: 'CharID',
            0x5993BF: 'Special_text.txt',
            0x59941B: 'sp_text',
        },
    )
    instructions(
        c,
        {
            0x667B1D: 'call 0x5ca350',
            0x667B9B: 'add ecx, 0x26c',
            0x667BA1: 'call 0x66ebc0',
            0x667BB3: 'add ecx, 0x27c',
            0x667BB9: 'call 0x66ebc0',
            0x66A473: 'movsx eax, word ptr [edx + eax + 4]',
            0x66A493: 'call 0xb13cf0',
            0x66A590: 'cmp eax, 2',
            0x66A658: 'call 0xb13cf0',
            0x66A756: 'cmp eax, 1',
            0x66A81E: 'call 0xb13cf0',
            0x66AC1A: 'mov edx, dword ptr [ecx + 0x19c8]',
            0x66AD43: 'jbe 0x66b771',
            0x66AD6A: 'mov ecx, dword ptr [eax + ecx + 0x24]',
            0x66AD95: 'mov al, byte ptr [edx + eax + 0x28]',
            0x66ADB4: 'call 0xb13c70',
            0x66ADC0: 'cmp eax, 2',
            0x66AE0A: 'mov eax, dword ptr [edx + 0x1e8]',
            0x66AE10: 'add eax, dword ptr [ebp - 0x2b8]',
            0x66AE17: 'call 0xfe1740',
            0x66B0E9: 'mov ecx, dword ptr [eax + 0x1ec]',
            0x66B0F5: 'jne 0x66b4ab',
            0x66B3C0: 'cmp dword ptr [edx + 0x294], 0',
            0x66B3C7: 'jne 0x66b456',
            0x66B491: 'push 0',
            0x66B4A1: 'mov eax, dword ptr [edx + 0x20]',
            0x66B726: 'cmp dword ptr [eax + 0x294], 0',
            0x66B72D: 'jne 0x66b76f',
            0x66B92D: 'mov edx, dword ptr [ecx + eax + 0x24]',
            0x66B943: 'call 0xb13c70',
            0x66BA5B: 'cmp eax, 0xf',
            0x66BCA6: 'mov edx, dword ptr [ecx + 0x24]',
            0x66BCCD: 'call 0x5b8bf0',
            0x5B8C59: 'call 0xb13c70',
            0x5B8CB0: 'call 0x9b5080',
            0x66E5E6: 'add edx, 0x214',
            0x66E66F: 'call 0x5e71c0',
        },
    )
    for pc, value in (
        (0x66ADC9, 1),
        (0x66ADE2, 0),
        (0x66B0FB, 1),
        (0x66B114, 0),
        (0x66B4AB, 1),
        (0x66B4C4, 0),
        (0x66B771, 0),
        (0x66B78A, 1),
    ):
        instructions(c, {pc: f'push {value}', pc + 20: 'call 0x5e9630'})
    witnesses(
        c,
        {
            394613: 'k < 8',
            394721: '620',
            394722: '636',
            395726: '> 2',
            395756: '> 1',
            395977: '6600',
            396019: '[122] + j',
            396135: '[165]',
            396206: '[165]',
            396345: '!= 15',
            397493: '5E71C0',
            397500: '+ 68)',
        },
    )
    expected = [
        0x66A560,
        0x66A724,
        0x66A8EA,
        0x66B050,
        0x66B0D9,
        0x66B3B5,
        0x66B451,
        0x66B71B,
        0x66B76A,
        0x66BA12,
        0x66BB56,
    ]
    require(c.xrefs({0x66E5A0})[0x66E5A0] == expected, 'eleven art loads')
    instructions(c, {pc: 'call 0x66e5a0' for pc in expected})


def layout(sc, c, record):
    packs = {}
    groups = names(sc, 'Group')
    handlers = buttons(c, 10)
    rows = []
    for source in sorted(
        p for p in sc.interfaces if p.startswith('ui_createchar_') and p.endswith('/group0.bml')
    ):
        pack = source.split('/')[0]
        ids = groups[pack.removeprefix('ui_createchar_')]
        packs[pack] = ids
        slots = list(widgets(source, sc.interfaces[source]))
        parts = {w.findtext('id'): (i, w) for i, w in slots}
        require(len(parts) == len(slots), source)
        anchors = [(i, w) for i, w in slots if LAYOUT in w.findtext('id')]
        keys = [k for k, (_, w) in parts.items() if w.tag == 'button']
        controls = [k for k in keys if k in handlers]
        total = len(anchors)
        require(len(controls) + total == len(keys), f'{source}: unresolved button')
        for j, (i, w) in enumerate(anchors):
            key = PREFIX + str(j)
            pos = w.findtext('target/rect')
            child, button = parts[key]
            require(
                w.findtext('id') == LAYOUT + str(j)
                and pos
                and key in keys
                and pos == button.findtext('target/normal/rect'),
                key,
            )
            extra = parts.get('Layout_Character_Lv_' + str(j), (None,))[0]
            missing = parts.get('sprite_character_notopen_' + str(j), (None,))[0]
            require(not missing and bool(extra) == (total == 3), 'layout auxiliaries')
            record('special-layout', source, ids, j, i, key, child, pos, extra, missing)
        rows.append(
            row(
                pack,
                ids,
                total,
                csv(i for i, _ in anchors),
                csv(parts[PREFIX + str(j)][0] for j in range(total)),
                csv(controls),
            )
        )
    require(packs == {'ui_createchar_kara': '5', 'ui_createchar_specialcharacter': '1,15'}, 'first page panels')
    return packs, rows


def join(sc, packs):
    """Use one real level filename as a witness. Do not invent every possible cross-product."""
    faces, _ = face_settings(sc)
    lookup = {k.lower(): f for f, k in faces.items()}
    require(len(lookup) == len(faces), 'case-insensitive face stems')
    levels = defaultdict(set)
    for src in sorted(sc.interfaces):
        pack, name = src.split('/')
        if pack not in packs:
            continue
        if match := re.fullmatch(r'(.+)_lv_(\d+)_(?:en|dis)able\.bml', name):
            require(match[1] in lookup, src)
            levels[pack, lookup[match[1]]].add(int(match[2]))
    local = {k: (r, title) for r, (k, title, *_) in enumerate(sc.txt['special_text.txt'], 2)}
    require(len(local) == len(sc.txt['special_text.txt']), 'unique CharID')
    for (pack, face), variants in sorted(levels.items()):
        yield pack, face, faces[face], local.get(faces[face], (None, '')), sorted(variants)


def test_cards(sc, packs, record):
    costs = Counter()
    rows = []
    for pack, face, name, (line, title), levels in join(sc, packs):
        stem = name.lower()

        def hit(leaf, pack=pack):
            return int(f'{pack}/{leaf}' in sc.interfaces) if leaf else None

        src = f'item/c{face}.bml'
        types = csv(t for t, _ in sc.characters.get(src, ()))
        enabled, disabled = [hit(art(stem, 1, 0, focus, 0, 0).main) for focus in (1, 0)]
        desc, info = description(stem, 1)
        alternate = hit(description(stem, 15)[1]) if '15' in packs[pack].split(',') else None
        record(
            'special-cards',
            pack,
            packs[pack],
            face,
            name,
            line,
            title,
            int(src in sc.entries),
            types,
            csv(levels),
            enabled,
            disabled,
            hit(desc),
            hit(info),
            alternate,
        )
        require(all((enabled, hit(info), hit(desc))) and alternate != 0, f'listed card {name}')
        costs['count'] += 1
        costs['base'] += bool(types)
        costs['text'] += line is not None
        costs['off'] += disabled
        for level in levels:
            costs['pairs'] += 1
            for status, selected, hide, absolute in (
                (0, 1, 0, 0),
                (1, 1, 0, 0),
                (0, 0, 0, 1),
                (1, 0, 0, 1),
                (1, 1, 1, 0),
                (2, 1, 1, 0),
                (2, 0, 0, 3),
                (2, 0, 1, 6),
            ):
                paint = art(stem, level, status, selected, hide, absolute)
                main, second = map(hit, paint)
                if status != 2 and not hide:
                    require(second, f'{name} level pair')
                record(
                    'special-paint',
                    pack,
                    face,
                    name,
                    level,
                    status,
                    selected,
                    hide,
                    absolute,
                    *paint,
                    main,
                    second,
                )
        rows.append(
            row(
                packs[pack],
                face,
                name,
                title or '–',
                types or '–',
                csv(levels),
                enabled,
                disabled,
                hit(desc),
                hit(info),
            )
        )
    require(costs == {'count': 47, 'base': 45, 'text': 45, 'off': 46, 'pairs': 186}, 'card stem coverage')
    return rows


def report(c, sc, record, check):
    verify(c)
    packs, slots = layout(sc, c, record)
    rows = test_cards(sc, packs, record)
    lines = (
        [
            '# 特殊角色卡片｜圖檔的 enable 不是解鎖旗標',
            '',
            '[創角指南](../creation.md) · [點擊與頁面傳遞](creation-list.md) · [第二頁](creation-options.md) · [由檔名反查模板](ui-calls.md)',
            '',
            '## 先定位置，再載群組',
            '',
            '`667100` 先對 0…7 的編號按鈕呼 `5E9630(0)`。`667760` 以 `Layout_Character_Button_` 尋位置，取兩個座標值，**同一筆**推到 +620 和 +636 兩個 12 B 列陣列。這裡按各 group0 實檔順序比對編號與按鈕 normal 目的矩形，未假定執行時容器一定按該順序走訪。',
        ]
        + table('包', '組', '位置', 'Layout #', '按鈕 #', '另有逐字按鈕')
        + slots
        + [
            '',
            'SpecialCharacter 的 3 個 `Layout_Character_Lv_` 並未另算三位；KARA 沒有這組 Lv 錨點。`66E5A0` 取 +532 包名、`66E66F` 呼群組載入，非空才設 +68 座標。',
            '',
            '## 同一列在三種畫法之間切換',
            '',
            'L395976–396211：先取 G+6600 的十進位字串。用起點＋j 決定有無列；有列用列 +36 問 `B13C70` 得名字 N，列 +40 測 2；其餘才比較相對游標和 j。下列 0/1 是 `5E9630` 對 `button_character_chargedpopup_j` 與 `sprite_character_notopen_j` 的參數。後者在這兩份 group0 都未見，找不到就沒有該次寫入。',
        ]
        + table('分支', '兩值', '主圖', '第二張', '兩個載入點')
        + [
            row('無此列', '0 / 1', '–', '–', '–'),
            row('狀態 2', '1 / 0', 'N_button_disable', 'slot〈起點+j〉_disable', '66B050 / 66B0D9'),
            row('其餘且選中', '1 / 0', 'N_button_enable', 'N_LV_〈G+6600〉_enable', '66B3B5 / 66B451'),
            row('其餘未選', '1 / 0', 'N_button_disable', 'N_LV_〈G+6600〉_disable', '66B71B / 66B76A'),
            '',
            '省 `.bml`。後兩排 +660 非 0 時皆略過第二張；狀態 2 不查它。選中的動態主圖物件非空還會收到 +32(0)，不是對下方編號按鈕再傳 0。狀態 1 可以用 enable 圖，但另按 select 只出訊息。',
            '`66B840` 對當前列另組 N_description；組 15 配 ChangeAvatar_info，其餘 N_info。`66BBF0` L396402–396478 再以 +36 找 `TEXT1/TEXT2`。`5B8BF0` 先問名字，再查 sp_text（L294243–294275 的 Special_text.txt / CharID）；不是直接解碼列 +4 的 23 B。',
            '',
            '## 只用實檔見過的名字與等級作見證',
            '',
            '找實檔 `N_LV_數字_狀態`，再對名字、按鈕與說明。47 組包／名字，186 組包／名字／數值皆有兩種 LV 圖；不是 186 個商品。按組合列 8 種條件測項，包含重問相同圖的情況。`slot` 代入的 0/3/6 只為測名稱，不推算可見名單長度。',
            '台版 CharID 逐字相符 45，同時可見 `item/c值.bml` 的也是這 45 個。SOYEON、BORAM 兩組都有名牌卻不在其中；BORAM 還沒有 button_disable。組 15 使用的共同 info 在包內，並非每人再各一張。',
        ]
        + table('組', '+36 候選', '名稱', 'CharName', 'c 型', 'LV 數字', '選中', '未選', '說明', '個人 info')
        + rows
    )
    team = []
    for t in sc.ui_config['specialcharacter_info/teamstring.bml']:
        name = t.findtext('TeamName')
        paths = [
            [p for p in packs if f'{p}/{name.lower()}_{size}icon.bml' in sc.interfaces]
            for size in ('large', 'small')
        ]
        require(paths[0] == paths[1], name)
        record('special-teams', int(t.findtext('TeamID')), name, *map(csv, paths))
        if paths[0]:
            team.append(name)
    require(len(team) == 12, 'paired team definitions')
    lines += [
        '',
        '## 隊鍵用另一張表',
        '',
        '`66A330` 以 40 B 列 +4 問 `B13CF0`。當前用 LargeIcon，左鄰須筆數大於 2、右鄰只要大於 1；兩側用 SmallIcon。TeamString 的 39 鍵按上列兩包查大小圖，有 12 鍵成對：'
        + csv(team)
        + '。',
    ] + table('隊數', '目前', '左', '右')
    for n in range(1, 5):
        for j in range(n):
            lines.append(row(n, j, *('–' if v is None else v for v in neighbors(j, n))))
    lines += [
        '',
        '`special-layout.tsv`、`special-cards.tsv`、`special-paint.tsv`（空欄＝該分支不問，0＝該檔未見）、`special-teams.tsv`。包內檔名比對取 ASCII 小寫。',
    ]
    publish('creation-cards.md', lines, check)
