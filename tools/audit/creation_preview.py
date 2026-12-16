"""Creation preview: choice of name, asset coverage, and projected binding are separate questions."""

from collections import Counter, defaultdict
from typing import NamedTuple

import showroom
from client import instructions, publish, require, row, table
from costumes import PartRequest
from creation_cards import join
from creation_ui import csv, witnesses
from previews import face_settings
from timelines import refs
from wardrobe import locate, pushes, select

DEFAULT = 'SHOWROOM_1'
TABLES = {
    'showroom-types': 'type packText normalized file bindingOffset firstFile',
    'showroom-files': 'mode list filelist item source coverage clips loadVA appendVA destVA destOffset',
    'showroom-faces': 'face name card base baseType optionRow motion fallback exact M F numberedM numberedF baseAndBML baseAndNumbered baseAndKara',
    'showroom-tests': 'screen face type source status channel objects motion offset hits bmlLast numberedLast numberedKaraLast scriptLast',
}


class Option(NamedTuple):
    number: int | None
    name: str


def candidates(options, face):
    """B13960(face,0): preserve multiplicity. Never replace an unsuccessful file match here."""
    return tuple(options.get((face, 0), ())) or (Option(None, DEFAULT),)


def options(sc):
    rows = defaultdict(list)
    for i, x in enumerate(sc.game_config['specialcharacter_info/charactermotion.bml'], 1):
        rows[int(x.findtext('Face')), int(x.findtext('Type'))].append(Option(i, x.findtext('MotionName')))
    return rows


def verify(c):
    showroom.verify(c)
    instructions(
        c,
        {
            0x674B07: 'call 0x677840',
            0x674B12: 'call 0x671f00',
            0x677877: 'mov ecx, dword ptr [eax + 0xd4]',
            0x6778DD: 'mov ecx, dword ptr [eax + 0xd8]',
            0x677907: 'mov dword ptr [ecx + 0x718], edx',
            0x67792E: 'push 2',
            0x67799C: 'mov edx, dword ptr [ecx + 0x13c]',
            0x677AAD: 'mov dword ptr [ecx + 0x718], edx',
            0x677AF9: 'mov dword ptr [ebp - 0x1e8], 0',
            0x677B0A: 'lea ecx, [ebp - 0x1e8]',
            0x677B17: 'add edx, 0xd8',
            0x677B25: 'call 0xb13960',
            0x677B2C: 'je 0x677be9',
            0x677B89: 'mov eax, dword ptr [edx + 0x71c]',
            0x677BDB: 'mov eax, dword ptr [edx + 0x2c]',
            0x677C1B: 'mov ecx, dword ptr [eax + 0x71c]',
            0x677C6D: 'mov edx, dword ptr [eax + 0x2c]',
            0x665650: 'mov edx, dword ptr [ecx + 0x71c]',
            0x6656A2: 'mov eax, dword ptr [edx + 0x2c]',
            0x8999D8: 'mov ecx, dword ptr [eax + 0x71c]',
            0x899A2A: 'mov edx, dword ptr [eax + 0x2c]',
            0xB13980: 'call 0xb14bc0',
            0xB139BF: 'xor eax, eax',
            0xB139D6: 'call 0xb14ea0',
            0xB139FA: 'cmp dword ptr [ebp - 0x1c], 0',
            0xB13A00: 'xor eax, eax',
            0xB13A07: 'call 0xfe0dfc',
            0xB13A0D: 'idiv dword ptr [ebp - 0x1c]',
            0xB13A80: 'call 0x424830',
            0xB13A85: 'mov eax, 1',
        },
    )
    for calls in (
        (0x66549E, 0x6654C0, 0x6654D1, 0x66550E, 0x6655BF, 0x665600, 0x665616),
        (0x67789F, 0x6778C1, 0x6778D2, 0x677945, 0x677A3E, 0x677A73, 0x677ABF),
        (0x899826, 0x899848, 0x899859, 0x899896, 0x899962, 0x899988, 0x89999E),
    ):
        functions = (0x57B400, 0x904100, 0x905640, 0x9041E0, 0x557630, 0x9041E0, 0x905660)
        instructions(c, {pc: f'call {fn:#x}' for pc, fn in zip(calls, functions, strict=True)})
    pushes(
        c,
        {
            **dict.fromkeys([0x6654E3, 0x67791A, 0x89986B], r'customize\item\c%d.xml'),
            **dict.fromkeys([0x6655CB, 0x6779AC, 0x8998ED], r'customize\item\i%4d.xml'),
            **dict.fromkeys([0x66561B, 0x677BE9, 0x8999A3], DEFAULT),
        },
    )
    witnesses(
        c,
        {
            393840: 'v58[53]',
            393853: 'v58[178]',
            393855: 'v58[54]',
            393869: 'v116[4]',
            393877: '[455]',
            400276: '677840',
            401163: '492',
            401165: '216',
            401169: '0, Buffer, 2',
            401181: 'v21[4]',
            401192: '549C10',
            401193: '&v20',
            401203: '1820',
            401219: '1820',
            638508: '232',
            638510: '240',
            638523: 'v14[4]',
            638532: '1820',
            934311: 'return 0',
            934318: 'return 0',
            934319: 'rand() % v8',
        },
    )


def files(c, sc, idx, record):
    paths = showroom.banks(c, idx, record)
    script = {}
    lines = [
        '## 說的是同一個 XML，卻不是同一路',
        '',
        '兩處都有 `./script/char_type_anim.xml`，但 `A0BE22` 呼 `57B460`，`72A4AA` 呼 `57C720`。兩者分別在 `57BDA7`、`57EF8C` 經 `583BF0` 加 8 B 列。不能把兩份清單接起來，也不能假定兩個呼叫必依序發生。',
        '',
        '1. `57B460` 用路徑參數（`57B4B7`、物件 +232）。逐型找 `animation/path` 與 `animation/pack`；後者非空先走分隔與 `57BABB`，否則才可能用 path。下表是包內 `script/char_type_anim.bml` 的**對照**，不證明那個 XML 的載入會去讀這個 BML。',
        '2. `57C720` 沒看到讀第一個路徑參數的 `[ebp+8]`。兩度測 `11B6A00`，非零經 `57C969 / 57DB1F` 查 `animation_list/amin_list.bml` 的 sap_list 和 sap_f_list；零走基本包、連號和條件包。最後把型 1…3 指向管理物件 +188，4…5 指向 +192。',
        *table('型', 'script 的 pack 去外空白、斜線化', '包內有檔', '57C720 型表指向', '清單首檔'),
    ]
    for t, source, key, found in showroom.scripts(sc):
        script[t] = idx.clips.get(key, ())
        dst = showroom.destination(t)
        first = paths['BML', dst][0].source
        record('showroom-types', t, source, key, found, dst, first)
        lines.append(row(t, key, found, '+' + str(dst), first))
    require([bool(v) for v in script.values()] == [True] * 3 + [False] * 2, 'script reference probes')
    lines += [
        '',
        '兩行 `sap/c_female_1.sap` 不補 `_f`。這個比對失敗不能推論 4/5 型沒有預覽。`showroom-types.tsv` 留原文含空白。',
        '',
        '### 檔名不是目的物件',
        '',
        '`B7C2D0` 直接讀第一組的檔。後續先讀暫存，再由 `B7C490` 合入；下表取最後一個實參 push 所指的成員，區分基本檔、同名連號、條件附加。**VA 是呼叫點存在，不是每檔都已載入**。',
        *table('分支', '檔名組', '階段', '讀 VA', '合入 VA', '成員讀 VA', '目標'),
    ]
    for (mode, group, more), d in showroom.targets(c).items():
        lines.append(
            row(
                mode,
                group,
                '追加' if more else '基本',
                f'{d.load:X}',
                f'{d.append:X}' if d.append else '–',
                f'{d.at:X}',
                f'+{d.offset}',
            )
        )
    lines += [
        '',
        '- 兩清單各 31、33 檔次；零臂的兩個連號檔名各在 4 首缺。女性連號、KARA、FX 追加目標都是 **+192**；只有 `sap_tara` 臂（`57EE11`，L280753）用女性檔名卻指 **+188**。五條有條件附加路徑中只有 KARA 的同包同名檔命中。它也在 F 清單；這不是同一路重複載入。',
        '- 以下「清單」只算 BML；「連號」排除五個旗標；「另加 KARA」只改連號臂。依[初始化末值](creation-gates.md)試算應先看清單。',
        '',
        '## 進入 actor 後：先找型，後找組，最後找名',
        '',
        '- `57B400` 取**第一**個符合型的 8 B 列，未中回零；此處不猜預設型。`904100` 寫 actor+1812，將列 +4 交 v10，回值存 +1820。`903E5A` 的虛表 `10A8C44`：v10 `B3FEB0` 在 20 B 組列比 +4 指標，已掛就回該列首值；新掛另見計數與寫入。**+1820 是回來的組鍵，不是型或 FaceID。**',
        '- v11 `B40680` 比組首值，再比該動畫內 68 B 列的首值。兩輪命中都更新指標並回迴圈（`B40702/705`、`B40784/787`），故用最後符合的組、組內最後符合的動作。記憶體比的是名字鍵；檔案側用[逐字名稱](timelines.md)當代理。',
        '- 這幾個呼叫延遲 0；有組無動作，v26 `B40A80` 在 `B40A89/8F` 以空指標直接跳尾，沒有再選一次名字。若組本身沒找到，v11 前段就略過。都不是保證播哪一段或停止原動作。',
        '- 合入 `B3CC60 → B43550` 依來源順序對 68 B 列配置、複製，後續 `B435D0` 兩指標相同可略過。試算假設每個來源都讀到、依列表順序合入、同名都保留，且該型只掛對應的那組；不模擬骨架、快取或 scene 中已掛的組。',
    ]
    return paths, script, lines


def probe(sc, idx, paths, script, source, t, label):
    b = select(sc, source, t, 2)
    dst = showroom.destination(t)
    table = [(kind, showroom.destination(kind)) for kind in range(1, 6)]
    key = showroom.first_binding(table, t)
    normal = paths['BML', dst]
    serial = paths['numbered', dst]
    variants = (normal, serial, serial + paths.get(('11B69C0', dst), []), script[t])
    targets = tuple(showroom.active([(dst, clips)], key, label) for clips in variants)
    hits = idx.get('M' if t <= 3 else 'F', label)
    require(targets[0] == (hits[-1] if hits else None), 'per-object vs manifest')
    return b, dst, refs(hits), [x.key if x else '' for x in targets]


def coverage(sc, idx, shop, paths, script, record):
    names, _ = face_settings(sc)
    chosen = options(sc)
    packs = {
        p.split('/')[0] for p in sc.interfaces if p.startswith('ui_createchar_') and p.endswith('/group0.bml')
    }
    cards = {face: pack for pack, face, *_ in join(sc, packs)}
    totals = Counter()
    groups = defaultdict(list)
    ordinary = Counter()
    missing = []
    for face in [*range(9), *sorted(names)]:
        plain = face < 9
        (opt,) = (Option(None, DEFAULT),) if plain else candidates(chosen, face)
        label = opt.name
        source = locate(shop, PartRequest(0, 'c' + str(face), 2)).source
        types = []
        found = [''] * 4
        for t in range(1, 6):
            b, dst, hits, last = probe(sc, idx, paths, script, source, t, label)
            if b.state == '單支':
                types.append(t)
                found = last
            if plain:
                ordinary[b.state] += 1
            record(
                'showroom-tests',
                9 if plain else 11,
                face,
                t,
                source,
                b.state,
                b.channel,
                len(b.objects),
                label,
                dst,
                hits,
                *last,
            )
        if plain:
            continue
        require(len(types) <= 1, 'one observed c type per special base')
        exact, m, f, sm, sf = (refs(idx.get(bank, label)) for bank in ('all', 'M', 'F', '#M', '#F'))
        record(
            'showroom-faces',
            face,
            names[face],
            cards.get(face, ''),
            source,
            csv(types),
            opt.number,
            label,
            int(opt.number is None),
            exact,
            m,
            f,
            sm,
            sf,
            *found[:3],
        )
        kind = '通用' if opt.number is None else '專名命中' if exact else '專名未見'
        groups[kind, label].append(face)
        if types and not exact:
            missing.append(face)
        for pop in ('全部', *(['有卡'] if face in cards else [])):
            for i, v in enumerate([True, types, *found[:3]]):
                totals[pop, kind, i] += bool(v)
    require(ordinary == {'單支': 41, '無 type': 4} and len(cards) == 47, 'normal pairs and cards')
    lines = [
        '## 104 臉：沒選到，和選到了卻沒有檔，是兩回事',
        '',
        '`677840` 以 +216、固定 Type=0 問 `B13960`。L934306–934323 找不到臉或該 Type 筆數 0 才回 0；否則在該範圍用 rand 的餘數選一列。`677B2C` 只在回零才跳 `677BE9` 用 `SHOWROOM_1`。這裡的 Type **不是**模型型 1…5。',
        '',
        '用 [CharacterMotion](previews.md) 與 [c 基底](wardrobe.md) 交叉。每臉測 5 型，c 欄只算代入 0 號預設包、同檔有該型；本批同一特殊臉至多一型。右三欄進一步要求那一型在該路有同名段。卡是 [LV 圖](creation-cards.md) 檔名證據；下半部是上半部的子集。',
        *table('範圍', 'Type 0 選名', 'FaceID', '有 c', 'c＋清單', 'c＋連號', 'c＋連號另加 KARA'),
    ]
    for pop in ('全部', '有卡'):
        for status in ('通用', '專名命中', '專名未見'):
            lines.append(row(pop, status, *(totals[pop, status, i] for i in range(5))))
    require(
        [sum(v for (p, _, k), v in totals.items() if p == '全部' and k == i) for i in range(5)]
        == [104, 71, 63, 45, 50],
        'projected faces',
    )
    lines += [
        '',
        f'- 60 臉各一列 Type 0，20 種專名：23 臉在全庫 {len(idx.clips)} 份 SAP 命中（M 12、F 11），37 臉沒命中。這 37 臉仍有 **{len(missing)}** 個同包 c：`{csv(missing)}`。例 99 的 c 型是 2，不能靠團名推男女型。',
        '- 另 44 臉沒有 Type 0，才用通用名；40 個有同包 c。一般頁的 9 個值 × 5 型中，41 對有分支，缺的四對都是 `c5` 的 1…4 型。這是對照矩陣，不是按鍵可達性。',
        '- `showroom-tests.tsv` 每列把模型分支與候選動作**並排保留**；即使 c 沒中仍核對該型的名稱，因 `9041E0` 的回值不是 `B13960` 的條件。`showroom-faces.tsv` 的 baseAnd… 欄才取交集。',
        *table('專名（省 SHOWROOM_1_）', 'FaceID', 'M/F 清單逐字命中'),
    ]
    for (kind, label), faces in sorted(groups.items()):
        if kind != '通用':
            lines.append(
                row(
                    label.removeprefix(DEFAULT + '_'),
                    csv(faces),
                    refs([*idx.get('M', label), *idx.get('F', label)]) or '–',
                )
            )
    wg = DEFAULT + '_WG'
    require(
        [(v.source, v.index, v.frames, v.rate) for v in idx.get('F', wg)]
        == [('sap_f2/c_female_1.sap', 28, 301, 30), ('sap_wondergirls/group.sap', 0, 301, 30)],
        'WG duplicate',
    )
    lines += [
        '',
        '例如 91…95 同問 `SHOWROOM_1_WG`。F 清單第 2 組與第 25 組第 1 檔都有 301 幀、30 fps 的同名段；下文的清單合入假設下取後者 `group.sap#0`，連號試算只有前者 `sap_f2/c_female_1.sap#28`。**名字和幀數相同，不足以判同一來源**。',
        *table('通用名來源', '幀數', 'fps', '秒', '事件'),
    ]
    common = idx.get('all', DEFAULT)
    require([x.frames for x in common] == [237, 239], 'two ordinary clips')
    for clip in common:
        lines.append(
            row(clip.key, clip.frames, f'{clip.rate:g}', f'{clip.frames / clip.rate:.3f}', len(clip.events))
        )
    return lines


def report(c, sc, idx, shop, record, check):
    verify(c)
    paths, script, details = files(c, sc, idx, record)
    lines = [
        '# 創角預覽｜先問用什麼名字，再問哪個動作組找得到',
        '',
        '[創角指南](../creation.md) · [一般頁](creation-normal.md) · [特殊頁](creation-options.md) · [網咖頁](creation-pc.md) · [臉型與物品](creation-hair.md) · [SAP](timelines.md)',
        '',
        '## 先確定建模用的輸入',
        '',
        '三處都以型問 `57B400`、`904100` 掛組、`905640` 清部件，再把 `customize\\item\\c%d.xml` 連同 (0,2) 交 `9041E0`。碼列用 `i%4d.xml`，見 `557630` 的輸出 +16 作通道參數；`905660` 後才呼 actor v11。檔案推算沿用 [選包規則](wardrobe.md)，不是改寫原檔。',
        *table('頁', '入口', 'actor', '型', 'c 的數字', '取組 VA', '動作來源'),
        row('9', '8037 首 1', '+712', '+212', '既有 +216 膚色', '66549E', '66561B 固定'),
        row('11', '8044 首 1 → 677840', '+492', '+212', '回值 +216 FaceID', '67789F', '677B25 問設定'),
        row('12', '8503', '+208', '+232', '+240', '899826', '8999A3 固定'),
        '',
        '固定名為 `SHOWROOM_1`。特殊頁在 `677907` 與 `677AAD` 兩次寫 actor+1816；兩邊都取本頁 +216。`+316` 是碼列開頭。不要用特殊頁 +208 或網咖頁 +236 猜檔名。',
        '',
        *coverage(sc, idx, shop, paths, script, record),
        '',
        *details,
        '',
        '`showroom-types.tsv`、`showroom-files.tsv`、`showroom-faces.tsv`、`showroom-tests.tsv`。前三張用原型／清單／臉作單位，最後一張是 45＋520 個假設輸入。不是執行紀錄、缺檔修復建議或解鎖表。',
    ]
    publish('creation-preview.md', lines, check)
