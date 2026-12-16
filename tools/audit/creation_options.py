"""Special page 2: distinguish widget presence, the control argument, the click and the reply."""

from collections import Counter
from itertools import product

from client import instructions, publish, require, row, table
from creation_cards import join
from creation_normal import TYPE_KEYS, roll
from creation_ui import TOP, buttons, controls, csv, text, witnesses
from previews import face_settings
from ui_assets import widgets
from ui_calls import literal
from wardrobe import pushes
from wire import reads

TABLES = {
    'special-controls': 'source child id offset condition firstArg otherArg setterVA1 setterVA2 Cline compareVA',
    'special-labels': 'field offset value pushVA key textRow text',
    'special-positions': 'group first second third incoming current choices foundIndex raw188 enable step left right',
    'special-options': 'face name local cardPack cTypes styles propensity styleArg propArg propButton',
    'special-styles': 'face styles index delta proposal key text',
}
# In PE order. For selector 5 and 9 the first arm is equality, for others it is nonzero.
GATES = (
    ('charactertype', 192, '!=0', 0, 0),
    ('skincolor', 200, '!=0', 0, 0),
    ('skincolor', 196, '!=0', 0, 0),
    ('position', 188, '!=0', 1, 0),
    ('height', 204, '!=0', 1, 0),
    ('style', 216, '5==1', 0, 1),
    ('propensity', 216, '9==1', 1, 0),
)
STYLE = ('T_INFO_DATA_106', 'T_INFO_DATA_107', 'T_INFO_DATA_108')


def positions(group, flags, incoming):
    require(len(flags) == 3, 'position shorts')
    return (incoming,) if group == 15 else tuple(i for i, bit in enumerate(flags) if bit == 1)


def position_step(choices, current, delta):
    """Test from the index found on entry. A failed search does not imply a zero cursor."""
    if len(choices) <= 1 or current not in choices:
        return None
    return choices[roll(choices.index(current), delta, len(choices))]


def option_args(styles, propensity):
    return int(styles != 1), int(propensity == 1)


def setter_calls(c):
    code = c.asm(0x677CB0)
    calls = []
    for j, (pc, op, arg) in enumerate(code):
        if (op, arg) != ('call', '0x5e9630'):
            continue
        bit, key, _ = code[j - 3 : j]
        require(bit[1] == key[1] == 'push', f'{pc:X}: setter arguments')
        calls.append((literal(c, key[2]), int(bit[2], 0), pc))
    require(len(calls) == 4 * len(GATES), 'two arms per arrow')
    for i, (stem, off, cond, yes, no) in enumerate(GATES):
        for k, direction in enumerate(('left', 'right')):
            key = TOP + stem + '_' + direction
            a, b = calls[4 * i + k], calls[4 * i + 2 + k]
            require(a[:2] == (key, yes) and b[:2] == (key, no), f'677CB0: {key}')
            yield key, off, cond, yes, no, a[2], b[2]


def verify(c):
    instructions(
        c,
        {
            0x670BE7: 'call 0xb13d70',
            0x670D1C: 'call 0x5e73c0',
            0x671028: 'cmp ecx, 0xf',
            0x671077: 'add eax, 0xfd9',
            0x67108B: 'mov eax, dword ptr [edx + 0x88]',
            0x6710A3: 'mov eax, dword ptr [edx + 0x20]',
            0x6710CD: 'call 0xc3bfc0',
            0x67110A: 'call 0x673aa0',
            0x671156: 'call 0x673c70',
            0x671812: 'call 0x678110',
            0x671821: 'cmp edx, 0xf',
            0x67183B: 'call 0x678030',
            0x671865: 'movsx eax, word ptr [edx + 0x12e]',
            0x67186C: 'cmp eax, 1',
            0x67188C: 'movsx ecx, word ptr [eax + 0x130]',
            0x671893: 'cmp ecx, 1',
            0x6718B6: 'movsx edx, word ptr [ecx + 0x132]',
            0x6718BD: 'cmp edx, 1',
            0x67191F: 'cmp ecx, dword ptr [edx + 0xd0]',
            0x67192D: 'mov dword ptr [eax + 0x1d4], ecx',
            0x671F79: 'jmp dword ptr [edx*4 + 0x672740]',
            0x6721CB: 'jmp dword ptr [eax*4 + 0x67275c]',
            0x672353: 'mov edx, dword ptr [ecx + 0xd8]',
            0x67237D: 'call 0x5b8bf0',
            0x672387: 'je 0x67244a',
            0x6726A1: 'cmp dword ptr [ecx + 0x100], 1',
            0x672E83: 'sub eax, 1',
            0x672E8C: 'jns 0x672ec1',
            0x672EB3: 'call 0xb13df0',
            0x672EB8: 'sub eax, 1',
            0x672F02: 'call 0x673c70',
            0x672F31: 'add edx, 1',
            0x672F5F: 'call 0xb13df0',
            0x672F6D: 'jle 0x672f79',
            0x672FBA: 'call 0x673c70',
            0x6734D0: 'cmp ecx, 1',
            0x6734D3: 'jbe 0x673594',
            0x673543: 'push 0',
            0x673584: 'movsx edx, word ptr [ecx + edx*2]',
            0x67358F: 'call 0x6760b0',
            0x6735D7: 'cmp ecx, 1',
            0x6735DA: 'jbe 0x67369f',
            0x67364E: 'push 0',
            0x67368F: 'movsx edx, word ptr [ecx + edx*2]',
            0x67369A: 'call 0x6760b0',
            0x6736DE: 'cmp ecx, dword ptr [eax + 0xe4]',
            0x673719: 'push 4',
            0x67374F: 'call 0x6760b0',
            0x673793: 'cmp ecx, dword ptr [eax + 0xe8]',
            0x6737CE: 'push 4',
            0x673804: 'call 0x6760b0',
            0x673840: 'sete dl',
            0x673850: 'push 5',
            0x67388C: 'call 0x6760b0',
            0x6738D2: 'call 0x673c70',
            0x67390E: 'sete dl',
            0x67391E: 'push 5',
            0x67395A: 'call 0x6760b0',
            0x6739A0: 'call 0x673c70',
            0x673AC7: 'mov dword ptr [ebp - 0x2014], 0xffffffff',
            0x673B24: 'add ecx, 0x14c',
            0x673B74: 'mov edx, dword ptr [ecx + 0x19c8]',
            0x673BBA: 'cmp edx, 0xf',
            0x673BC9: 'mov edx, dword ptr [ecx + 0x1c4]',
            0x673C1F: 'call 0xc6e600',
            0x673CEA: 'add ecx, 0x14c',
            0x673DE2: 'call 0xc6e600',
            0x67612A: 'add ecx, 0x14c',
            0x67619E: 'mov edx, dword ptr [ecx + 0x19c8]',
            0x676286: 'call 0xc6e600',
            0x6746F6: 'cmp dword ptr [ebp - 0x14], 0',
            0x6746FC: 'cmp dword ptr [ebp - 0x14], 4',
            0x6748E7: 'cmp edx, 0xf',
            0x6748F2: 'mov dword ptr [eax + 0xbc], 0',
            0x67490E: 'cmp dword ptr [ebp - 0x18], 0xc',
            0x674923: 'lea edx, [ecx + eax*8 + 0x164]',
            0x674945: 'mov dword ptr [edx + ecx*8 + 0x168], 0x64',
            0x674958: 'call 0x671f00',
            0x674963: 'call 0x677cb0',
            0x674990: 'call 0x677800',
            0x67499B: 'call 0x676dc0',
            0x6749A5: 'cmp dword ptr [ebp - 0x14], 1',
            0x674A29: 'call 0x439850',
            0x674AF4: 'add ecx, 0x13c',
            0x674AFA: 'call 0x554580',
            0x674B07: 'call 0x677840',
            0x674B12: 'call 0x671f00',
            0x677CBC: 'cmp dword ptr [eax + 0xc0], 0',
            0x677D06: 'cmp dword ptr [ecx + 0xc8], 0',
            0x677D50: 'cmp dword ptr [edx + 0xc4], 0',
            0x677D9A: 'cmp dword ptr [eax + 0xbc], 0',
            0x677DA1: 'je 0x677dc3',
            0x677DE4: 'cmp dword ptr [ecx + 0xcc], 0',
            0x677DEB: 'je 0x677e0d',
            0x677E2B: 'mov dword ptr [ebp - 4], 5',
            0x677E46: 'call 0xb13df0',
            0x677E4B: 'cmp eax, 1',
            0x677E4E: 'jne 0x677e70',
            0x677E8E: 'mov dword ptr [ebp - 8], 9',
            0x677EAA: 'call 0xb13df0',
            0x677EAF: 'cmp eax, 1',
            0x677EB2: 'jne 0x677ed4',
            0x5E9647: 'je 0x5e968b',
            0x5E9665: 'mov eax, dword ptr [edx + 0x20]',
            0x5E9686: 'mov eax, dword ptr [edx + 0x24]',
            0xB14125: 'mov eax, dword ptr [eax + 0x10]',
        },
    )
    pushes(
        c,
        {
            0x670CD1: 'group1.bml',
            0x672311: 'text_skincolor',
            0x6723C3: 'CharName',
            0x672564: 'text_style',
            0x672678: 'text_propensity',
        },
    )
    witnesses(
        c,
        {
            398810: '4057',
            398819: '677640',
            399033: '157',
            399046: '302)',
            399051: '304)',
            399056: '306)',
            399447: '5B8BF0',
            399508: 'v53[60]',
            399538: 'v53[64]',
            399732: 'v65, (int)v38[52]',
            399742: 'v64, (int)v38[52]',
            399845: 'v52 !=',
            399857: 'v51 !=',
            399863: 'v38[64] ==',
            399870: 'v38[64] ==',
            399912: '452)',
            399934: '0x17u',
            399939: '[43] = a6',
            400276: '677840',
            400614: '236)',
            400673: '[27] = a6',
            400678: '[43] = a5',
            934475: '37,',
            934492: '41,',
            934496: 'result = 0',
        },
    )
    for fn, expected in ((0x673C70, [8, 12, 16, 20, 24]), (0x6760B0, [24, 8, 12, 20, 28])):
        slots = [
            int(z.split('+ ')[1][:-1], 0)
            for _, op, z in c.asm(fn)
            if op == 'lea' and z.startswith('ecx, [ebp + ')
        ]
        require(slots == expected, f'{fn:X}: source argument order')
    code = c.asm(0x6746A0)
    require(
        [w for _, w in reads(c, 0x6746A0, 1)][:20] == ['4'] * 14 + ['↻4'] + ['4'] * 4 + ['↻4'],
        '8044 stats, codes',
    )
    for a, b, expected in (
        (0x674712, 0x6748C2, [188, 192, 196, 200, 204, 256, 208, 212, 216, 220, 228, 232, 224]),
        (0x674A3A, 0x674A82, [212, 216, 240]),
    ):
        actual = [
            int(z[5:], 0) for pc, op, z in code if a <= pc <= b and op == 'add' and z.startswith('edx, 0x')
        ]
        require(actual == expected, '8044 destinations')


def label_rows(c, sc):
    # Stop before the two jump tables and the unlabeled block, irrespective of the C listing boundary.
    code = [(pc, literal(c, z)) for pc, op, z in c.asm(0x671F00) if pc < 0x67273E and op == 'push']
    for stem, off, start, keys, base in [
        ('position', 208, 0, [f'T_INFO_DATA_{i}' for i in range(317, 324)], 0x672740),
        ('charactertype', 212, 1, ['T_INFO_DATA_' + k for k in TYPE_KEYS], 0x67275C),
        ('style', 240, 0, STYLE, None),
        ('propensity', 256, 1, ('T_INFO_DATA_610', 'T_INFO_DATA_611'), None),
    ]:
        for i, key in enumerate(keys):
            ((pc, _),) = [v for v in code if v[1] == key]
            if base is not None:
                target = c.u32(base + 4 * i)
                require(target <= pc < target + 24, f'{key} jump table')
            value = '!=1' if stem == 'propensity' and i else i + start
            yield stem, off, value, f'{pc:X}', key, *text(sc, key)


def panel_rows(c, sc, sources, record):
    comparisons = buttons(c, 11)
    setters = list(setter_calls(c))
    require(len(comparisons) == 9, 'special2 comparisons')
    lines = table('畫面欄', '條件欄', '判斷', '參數 真/假', '兩檔按鈕數', '點擊分支', '第一臂 VA（左/右）')
    counts = Counter()
    for source in sources:
        ids = controls(sc, source)
        ((_, input_box),) = [(i, w) for i, w in widgets(source, sc.interfaces[source]) if w.tag == 'textinput']
        require(
            input_box.findtext('id') == 'textinput_charid' and input_box.findtext('target/maxchar') == '12',
            source,
        )
        require(
            set(ids) == {TOP + 'create'} | {k for k, *_ in setters if 'propensity' not in k},
            f'{source} buttons',
        )
        require('text_propensity' not in controls(sc, source, 'text'), f'{source} text')
        counts.update(ids.keys())  # count controls, not the child indices from the mapping
        for key, off, cond, yes, no, a, b in setters:
            site = comparisons.get(key)
            record(
                'special-controls',
                source,
                ids.get(key),
                key,
                off,
                cond,
                yes,
                no,
                f'{a:X}',
                f'{b:X}',
                site.line if site else None,
                f'{site.call:X}' if site else '',
            )
    require(sum(counts.values()) == 22, '11 direct buttons on each panel')
    for j, (field, off, cond, yes, no) in enumerate(GATES):
        pair = setters[2 * j : 2 * j + 2]
        lines.append(
            row(
                field,
                off,
                cond,
                f'{yes}/{no}',
                sum(counts[k] for k, *_ in pair),
                sum(k in comparisons for k, *_ in pair),
                csv(f'{v[-2]:X}' for v in pair),
            )
        )
    return lines


def report(c, sc, record, check):
    verify(c)
    sources = sorted(p for p in sc.interfaces if p.startswith('ui_createchar_') and p.endswith('/group1.bml'))
    require(len(sources) == 2, 'group1 panels')
    lines = [
        '# 特殊角色第二頁｜按鈕、選項值與回寫',
        '',
        '[創角指南](../creation.md) · [跨頁欄位](creation-list.md) · [卡片](creation-cards.md) · [模型](creation-preview.md) · [建立](creation-forms.md)',
        '',
        '## 選了誰，不等於能換什麼',
        '',
        '11 的 `670AE0` 找 `group1.bml`。兩份實檔 KARA、SpecialCharacter 都有 11 個主按鈕，輸入框 `target/maxchar=12`。組 15 用 G+4057 填字並呼 +32(0)，其餘走 `C3BFC0`（L398804–398817）。',
        '`677CB0` 每個判斷都有左右兩點。`5E9630` 先找 ID，找到才把相同 byte 交給 +32 與 +36。表中個數為兩份檔合計；點擊只算 `672A00` 自己逐字比較的左右分支。5、9 指以 +216 為鍵的 `B13DF0` 選值。',
    ] + panel_rows(c, sc, sources, record)
    lines += [
        '',
        '前三列不是依旗標開放的三種選項。**28 個實體呼叫點，單一路徑經過 14 個**：`skincolor` 有兩次判斷，兩臂都給 0；`charactertype` 同樣固定 0。兩種按鈕有實檔、這個點擊函式卻沒有對應比較。`propensity` 則相反。',
        '',
        '## 位置另有清單',
        '',
        '跨頁 `671740` 把 8052 記憶體列 +42/44/46 對到這頁 +302/304/306；僅短值**等於 1** 才依序添入 0/1/2。組 15 改取跨頁 +157 的低 16 位，且 8044 首值 0/4 會把 +188 歸零。+208 在清單命中才把索引寫 +468。',
        '點擊還要長度 >1。這裡固定目前位置 0、+188 回值 1，**合成**範例，左／右只從搜尋成功的位置試一步，並不從缺省索引猜結果。',
    ] + table('組', '三短值', '清單', '+188 生效值', '找到索引', '左', '右')
    for group, flags in product((1, 15), product((0, 1), repeat=3)):
        items = positions(group, flags, 4)
        for current, raw in product(range(5), (0, 1)):
            i = items.index(current) if current in items else None
            enabled = int(bool(raw) and group != 15)
            steps = [position_step(items, current, d) for d in (-1, 1)]
            record(
                'special-positions',
                group,
                *flags,
                4,
                current,
                csv(items),
                i,
                raw,
                enabled,
                int(len(items) > 1),
                *steps,
            )
            if current == 0 and raw and (group == 1 or all(flags)):
                lines.append(
                    row(
                        group,
                        csv(flags),
                        csv(items) or '空',
                        enabled,
                        *[t if t is not None else '–' for t in (i, *steps)],
                    )
                )
    lines += [
        '',
        '## 文字按回值，不按列號',
        '',
        '`671F00` +208 與 +212 用 `672740/67275C` 兩個表。`text_skincolor` 沿用一般創角的控制項名稱，但拿 +216 問 `5B8BF0`，成功分支查 `CharName`。不是把 104 臉接在一般九個膚色之後。',
    ] + table('欄', '位移', '值', 'PE', '文字鍵', '台版行', '顯示')
    for fields in label_rows(c, sc):
        record('special-labels', *fields)
        lines.append(row(*fields))
    lines += [
        '',
        '## 104 個 FaceID 的兩個選值',
        '',
        '依欄值測試，即使沒有這張卡也保留。卡以實檔 `LV` 名稱為證；c 只認同號、同包、可解析的 `item/c%d.bml`。後兩欄是呼叫參數，**不是**介面上有幾人可選。',
    ] + table('STYLECOUNT', 'PROPENSITY', '設定筆數', '有卡', '有 c', '風格參數', 'propensity 參數')
    faces, opts = face_settings(sc)
    local = {k: title for k, title, *_ in sc.txt['special_text.txt']}
    cards = {face: pack for pack, face, *_ in join(sc, {p.split('/')[0] for p in sources})}
    require(len(cards) == 47, 'second-page card names')
    stats = Counter()
    for f, name in sorted(faces.items()):
        count, flag = opts[f]['STYLECOUNT'], opts[f]['PROPENSITY']
        types = csv(t for t, _ in sc.characters.get(f'item/c{f}.bml', ()))
        record(
            'special-options',
            f,
            name,
            local.get(name),
            cards.get(f),
            types,
            count,
            flag,
            *option_args(count, flag),
            0,
        )
        stats[count, flag, 'face'] += 1
        stats[count, flag, 'card'] += int(f in cards)
        stats[count, flag, 'base'] += int(bool(types))
        for v, d in product(range(count), (-1, 1)):
            proposal = roll(v, d, count)
            key = STYLE[proposal]
            record('special-styles', f, count, v, d, proposal, key, text(sc, key)[1])
    pairs = {(n, p): v for (n, p, k), v in stats.items() if k == 'face'}
    require(pairs == {(1, 0): 65, (1, 1): 9, (2, 0): 13, (3, 0): 17}, 'option counts')
    for n, p in sorted(pairs):
        lines.append(row(n, p, *(stats[n, p, k] for k in ('face', 'card', 'base')), *option_args(n, p)))
    lines += (
        [
            '',
            '30 筆風格大於 1。L399723–399742：左減一若負取項數減一，右加一若大於末項回 0，向 `673C70` 提案。`special-styles.tsv` 連項數 1 都列算術例，不聲稱按得到。`B13DF0` 找不到回 0，不能因此算出一個有效末項。',
            '另 9 筆選值 9 為 1，但兩檔都缺該對按鈕及文字。若單讀處理碼，兩方向都把 +256 等於 0 轉成 1、其餘轉 0，先問 4 再問 1。身高 ±1 分別只限 +228 下界、+232 上界，改變才問 4。',
            '',
            '## 8043 與 8044 不是同一種排列',
            '',
            '進頁在 `67110A/1156` 依序問 0、1。三支都從 +332 複製 23 B；按實際複製點列後續 DWORD，不用函式原型推欄位。',
        ]
        + table('8043 首值', '函式', '後續欄（依序）', 'C 行')
        + [
            row(0, '673AA0', 'G+6600、組 15 的清單首值（其餘 −1）', '399907–399914'),
            row(1, '673C70', '型、FaceID、風格、位置、propensity', '399933–399940'),
            row(4, '6760B0', '子值、G+6600、位置、型、身高、propensity', '400671–400680'),
            '',
            '4 的子值 0/4/5 分別為位置、身高、propensity。雖呼叫者傳入 FaceID，`6760B0` 沒有複製那個參數。',
            '- `6746A0` 收首值 0/4：依序寫 +188/192/196/200/204/256/208/212/216/220/228/232/224，+356 起 12 對各補 100；再更新文字、按鈕、身高比例與能力。',
            '- 收 1：重置 +316 起的碼表，回填 +212/216/240 與件數、物品碼，呼 `677840`、`671F00`，**不再呼 `677CB0`**。僅憑這次重建的臉，無法推論上一輪控制項用的是同一個鍵。',
            '',
            '`special-controls.tsv`、`special-labels.tsv`、`special-positions.tsv`、`special-options.tsv`、`special-styles.tsv`。',
        ]
    )
    publish('creation-options.md', lines, check)
