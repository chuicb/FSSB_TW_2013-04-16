"""Local form guards, ItemPopup continuations, and the distinct create/change branches."""

from itertools import product

from catalog import item_rows
from client import instructions, publish, require, row, table
from creation_ui import NORMAL, TOP, buttons, controls, text, witnesses
from ui_assets import widgets
from ui_calls import panel_at
from wardrobe import pushes
from wire import SEND, describe_write, ida_length

TABLES = {
    'create-names': 'layer source id child maxchar strlen message textRow text',
    'create-normal': 'group page item shopRow name input6684 flag252 next output6684 field59',
    'create-special': 'group mode shared7244 flag252 confirm effective252 next fieldMode fieldA fieldB fieldC',
    'create-callbacks': 'layer entry popupCommand popupMode dispatch register select flagOffset callback okVA',
    'create-calls': 'layer fn id tag Cline callVA size fields arm',
}
CONFIRM = 'ui_createchar/ui_popup_change_conform.bml'
SHORT = 'T_MSG_RENAME_005'
LONG = 'T_MSG_RENAME_007'
EMPTY = 'T_MSG_CHAR_014'
CHANGE = 'T_INFO_CHANGE_CHARACTER_0'
ITEMS = {0x3BA9E9: 302, 0x3BAD81: 308, 0x30D41: 307}


def name_guard(n):
    """strlen of C59880 result; not Unicode length, account validity or the XML limit."""
    require(n >= 0, 'strlen')
    return EMPTY if n == 0 else SHORT if n < 4 else LONG if n > 14 else ''


def normal_slot(group, item, old):
    return old if group == 6 else ITEMS.get(item, 300)


def normal_mode(page):
    return 1 if page in (5, 6) else 2 if page == 4 else 0


def special_path(group, shared, flag, confirm):
    """Valid length for new names. For 15, confirm refers to a separate popup result."""
    if group == 15:
        return (
            flag,
            '30:14' if confirm is None else CHANGE + '8' if not confirm else '6201' if flag else '8043:6',
        )
    flag = 0 if shared else flag
    return flag, '6201' if flag else '8043:2'


def special_tail(mode, shared, x, y):
    """x=+484, y=+488. The preceding +480 belongs to a different call."""
    if mode == 15:
        return 3, -1, x, y
    return (2 if mode == 4 else 4 if shared == 1 else 1), y, x, -1


# Already indexed by wire.py; re-check sizes, but now group the calls by UI purpose.
CALLS = (
    (9, 0x663FEF, 393379, 6201, None, 8, '一般姓名通過、+252 非零'),
    (11, 0x672E18, 399671, 6201, None, 8, '非組 15、檢查後 +252 非零'),
    (11, 0x67169B, 398988, 6201, None, 8, '命令 10 非零、+252 非零'),
    (9, 0x6646EB, 393523, 8036, 0, 24, '位置、型、膚、身高'),
    (9, 0x664F8F, 393664, 8036, 1, 34, '外觀'),
    (9, 0x665121, 393695, 8036, 5, 20, '組 6 的數量'),
    (9, 0x664C48, 393603, 8036, 2, 73, '一般建立'),
    (9, 0x664D7C, 393635, 8036, 3, 4, '未見直呼'),
    (10, 0x668337, 394886, 8043, 0, 35, '點列'),
    (11, 0x673C1F, 399914, 8043, 0, 35, '進頁'),
    (11, 0x673DE2, 399940, 8043, 1, 47, '外觀'),
    (11, 0x676286, 400680, 8043, 4, 51, '數值改動'),
    (11, 0x674241, 400016, 8043, 2, 82, '特殊建立'),
    (11, 0x674556, 400072, 8043, 6, 51, '變更角色'),
    (11, 0x67465C, 400102, 8043, 3, 4, '未見直呼'),
)


def calls(c):
    empty = c.xrefs({0x664CC0, 0x6745A0})
    for layer, pc, n, op, tag, size, arm in CALLS:
        info = describe_write(c, pc, SEND)
        require(
            info.fn == c.fn(n) and (info.op, info.length) == (op, size) and ida_length(c, info.fn, n) == size,
            f'L{n} send',
        )
        require(f'sub_C6E600({op},' in c.lines[n] and (tag != 3 or not empty[info.fn]), f'L{n} selector')
        yield layer, f'{info.fn:X}', op, tag, n, f'{pc:X}', size, info.alternatives or info.fields, arm


def verify(c):
    instructions(
        c,
        {
            0x663BE3: 'call 0xfe0cac',
            0x663BED: 'jne 0x663ce4',
            0x663CF5: 'cmp eax, 4',
            0x663CF8: 'jae 0x663d44',
            0x663D55: 'cmp eax, 0xe',
            0x663D58: 'jbe 0x663da4',
            0x663DAA: 'movzx eax, byte ptr [edx + 0xfc]',
            0x663DB3: 'je 0x664025',
            0x663DF1: 'movsx ecx, word ptr [eax + 0x11c]',
            0x663DF8: 'cmp ecx, 6',
            0x663DFB: 'je 0x663f14',
            0x663F46: 'mov edx, dword ptr [ecx + 0x1a1c]',
            0x663FAB: 'add edx, 0x1c4',
            0x66402B: 'call 0x664730',
            0x66474D: 'mov dword ptr [ebp - 0x2020], 2',
            0x66475D: 'movzx ecx, byte ptr [eax + 0xfc]',
            0x66477A: 'cmp dword ptr [edx + 0xf8], 5',
            0x664789: 'cmp dword ptr [eax + 0xf8], 6',
            0x6647A4: 'cmp dword ptr [ecx + 0xf8], 4',
            0x6647AD: 'mov dword ptr [ebp - 0x2028], 2',
            0x6647FA: 'cmp ecx, 6',
            0x6647FD: 'je 0x664916',
            0x6649C8: 'push 0xf',
            0x664BFC: 'push 2',
            0x664CAB: 'mov edx, dword ptr [eax + 0x20]',
            0x66867A: 'mov byte ptr [eax + 0x17c], 0',
            0x672A69: 'cmp ecx, 0xf',
            0x672A6C: 'jne 0x672b0c',
            0x672AD4: 'push 0x1e',
            0x672AEF: 'mov dword ptr [ecx + 0x468], 0xe',
            0x672B15: 'call 0xfe0cac',
            0x672B1F: 'jne 0x672c18',
            0x672C29: 'cmp eax, 4',
            0x672C2C: 'jae 0x672c78',
            0x672C89: 'cmp eax, 0xe',
            0x672C8C: 'jbe 0x672cd8',
            0x672D03: 'mov ecx, dword ptr [eax + 0x1c4c]',
            0x672D0F: 'cmp dword ptr [ebp - 0x4108], 0',
            0x672D16: 'je 0x672d25',
            0x672D1E: 'mov byte ptr [edx + 0xfc], 0',
            0x672D2B: 'movzx ecx, byte ptr [eax + 0xfc]',
            0x672D34: 'je 0x672e4e',
            0x672D6F: 'mov ecx, dword ptr [eax + 0x1a1c]',
            0x672DD4: 'add ecx, 0x1e0',
            0x672E54: 'call 0x673e30',
            0x795720: 'cmp dword ptr [edx + 0x468], 0xe',
            0x79FF45: 'call 0xfe0dc6',
            0x79FFD5: 'call 0xfe0dc6',
            0x79FFE1: 'mov dword ptr [ebp - 0x2048], 1',
            0x79FFFB: 'call 0xfe0cc4',
            0x7A0037: 'push 0xb',
            0x7A0068: 'push 0xa',
            0x7A0078: 'mov eax, dword ptr [edx + 0xa0]',
            0x67159E: 'cmp dword ptr [ebp - 8], 0',
            0x6715A2: 'je 0x6716de',
            0x6715AE: 'movzx edx, byte ptr [ecx + 0xfc]',
            0x6715B7: 'je 0x6716d1',
            0x6715F2: 'mov edx, dword ptr [ecx + 0x1a1c]',
            0x671657: 'add edx, 0x1e0',
            0x6716D7: 'call 0x6742c0',
            0x67171E: 'call 0x5e9920',
            0x673E4D: 'mov dword ptr [ebp - 0x2024], 2',
            0x673EB7: 'mov edx, dword ptr [ecx + 0x1a1c]',
            0x673EEB: 'mov edx, dword ptr [ecx + 0x19c8]',
            0x673F4B: 'push 0xf',
            0x673F72: 'push 0x17',
            0x6740B1: 'cmp dword ptr [edx + 0x1dc], 0xf',
            0x6740C9: 'cmp dword ptr [eax + 0x1dc], 4',
            0x674106: 'mov edx, dword ptr [ecx + 0x1c4c]',
            0x674112: 'cmp dword ptr [ebp - 0x205c], 1',
            0x67415F: 'cmp dword ptr [eax + 0x1dc], 0xf',
            0x674195: 'mov edx, dword ptr [ecx + 0x1e8]',
            0x6742A4: 'mov eax, dword ptr [edx + 0x20]',
            0x6742DD: 'mov dword ptr [ebp - 0x2014], 6',
            0x6743C6: 'cmp dword ptr [ecx + 0x1dc], 0xf',
            0x6743DE: 'cmp dword ptr [edx + 0x1dc], 4',
            0x67441B: 'mov edx, dword ptr [ecx + 0x1c4c]',
            0x674427: 'cmp dword ptr [ebp - 0x2028], 1',
            0x674474: 'cmp dword ptr [eax + 0x1dc], 0xf',
            0x6744AA: 'mov edx, dword ptr [ecx + 0x1e8]',
        },
    )
    for add in (0, 0xA02):
        for (key, tag), a, b in zip(
            ITEMS.items(), (0x663E07, 0x663E53, 0x663E9C), (0x663E3E, 0x663E8A, 0x663ED3), strict=True
        ):
            instructions(
                c,
                {
                    a + add: f'cmp dword ptr [edx + 0x1c4], {key:#x}',
                    b + add: f'mov dword ptr [ecx + 0x1a1c], {tag:#x}',
                },
            )
        instructions(c, {0x663F0A + add: 'mov dword ptr [eax + 0x1a1c], 0x12c'})
    for fn, offs, reg in (
        (0x664730, [208, 212, 216, 220, 236, 240, 244, 460, 456, 452, 284], 'edx'),
        (0x673E30, [332, 208, 212, 216, 220, 240], 'edx'),
        (0x6742C0, [332, 220, 240], 'ecx'),
    ):
        actual = [
            int(z[5:], 0)
            for _, op, z in c.asm(fn)
            if op == 'add' and z.startswith(reg + ', 0x') and int(z[5:], 0) >= 188
        ]
        require(actual == offs, f'{fn:X}: form source offsets {actual}')
    for fn, slots in (
        (0x664590, [8, 12, 16, 20]),
        (0x664DC0, [8, 16, 12, 20, 24, 28]),
        (0x664FE0, [8, 12, 16]),
    ):
        order = [int(z.split('+ ')[1][:-1], 0) for _, op, z in c.asm(fn) if op == 'lea' and ', [ebp + ' in z]
        require(order == slots, f'{fn:X}: query argument order')
    require(panel_at(c, 0x795440, 0x7957CF) == CONFIRM, 'confirmation panel')
    pushes(
        c,
        {
            0x663C7E: EMPTY,
            0x663D0B: SHORT,
            0x663D6B: LONG,
            0x672BB2: EMPTY,
            0x672C3F: SHORT,
            0x672C9F: LONG,
            0x79FF3C: 'button_ok',
            0x79FF5F: 'textinput_conform',
            0x79FFA7: CHANGE + '7',
            0x6716EF: CHANGE + '8',
        },
    )
    witnesses(
        c,
        {
            392570: '664DC0',
            392578: '664FE0',
            393338: '>= 4',
            393341: '<= 0xE',
            393377: '113)',
            393548: 'Src = 2',
            393589: '0xFu',
            393602: '284)',
            393627: 'Src = 3',
            393658: '= a4;',
            393659: '= a3;',
            393683: 'Src = 5',
            394431: '65F110',
            394442: '380) = 1',
            395017: '0x48u',
            398986: '[120]',
            399027: '0x48u',
            399669: '[120]',
            399978: '0xFu',
            399979: '0x17u',
            400003: '[66]',
            400007: '[70] = -1',
            400014: '484)',
            400015: '= v4;',
            400038: '= 6;',
            400063: '[39] = -1',
            400070: '484)',
            400071: '= v3;',
            400094: 'Src = 3',
            528688: 'strcmp(Destination',
            528694: '10, v130',
        },
    )


def callbacks(c):
    instructions(
        c,
        {
            0x66289C: 'call 0x666ca0',
            0x671E6D: 'call 0x675fb0',
            0x6B52E9: 'call 0x6b6610',
            0x6BCA0D: 'mov dword ptr [eax + 0xbc], ecx',
            0x6BCA19: 'mov byte ptr [edx + 0x6a5], al',
            0x6C221D: 'mov dword ptr [eax + 0x9dc], ecx',
            0x6C2229: 'mov dword ptr [edx + 0x9e0], eax',
            0x6B662D: 'push 1',
            0x6B6636: 'add edx, 0x514',
            0x6B663D: 'call 0xfe0cc4',
            0x6BE0FC: 'cmp dword ptr [ecx + 0xbc], 1',
            0x6BF238: 'movzx edx, byte ptr [ecx + 0x6a5]',
            0x6BF241: 'je 0x6bf28a',
            0x6BF25F: 'mov ecx, dword ptr [eax + 0x9e0]',
            0x6BF26C: 'mov eax, dword ptr [edx + 0x9dc]',
            0x6BF280: 'mov eax, dword ptr [edx + 0xa0]',
            0x6BF286: 'call eax',
            0x6BF303: 'cmp dword ptr [ecx + 0xbc], 3',
            0x6BF541: 'movzx ecx, byte ptr [eax + 0x514]',
            0x6BF54A: 'je 0x6bf593',
            0x6BF568: 'mov eax, dword ptr [edx + 0x9e0]',
            0x6BF575: 'mov edx, dword ptr [ecx + 0x9dc]',
            0x6BF589: 'mov eax, dword ptr [edx + 0xa0]',
            0x6BF58F: 'call eax',
            0x661664: 'cmp dword ptr [ebp + 8], 1',
            0x661670: 'call 0x664730',
            0x66167A: 'cmp dword ptr [ebp + 8], 8',
            0x662122: 'cmp dword ptr [ebp + 8], 9',
            0x66212E: 'call 0x664730',
            0x6714B3: 'call 0x6762d0',
            0x6714C0: 'movsx edx, word ptr [ecx + 0x1d8]',
            0x6714C7: 'cmp edx, 0xf',
            0x6714CF: 'call 0x6742c0',
            0x6714D9: 'call 0x673e30',
            0x6714EC: 'call 0x671560',
        },
    )
    pushes(c, {0x6BCD94: 'button_ok'})
    witnesses(
        c,
        {
            394374: '0, a2, a3',
            400644: '0, a2, a3',
            392466: 'v22[0] = 1',
            400811: 'v16[0] = 1',
            392490: '1, v22',
            400835: '1, v16',
            428279: '1300)',
            431704: '1701)',
            431751: '1300)',
        },
    )
    for layer, first, second in ((9, 0x666D37, 0x661CBF), (11, 0x676047, 0x67693E)):
        instructions(
            c,
            {
                first - 7: 'push 1',
                first - 5: 'push 1',
                first: 'call 0x6bca00',
                first + 9: 'push 8',
                first + 18: 'call 0x6c2210',
                second - 7: 'push 1',
                second - 5: 'push 3',
                second: 'call 0x6bca00',
                second + 9: 'push 9',
                second + 21: 'call 0x6c2210',
                second + 26: 'mov byte ptr [ebp - 0x91], 1',
                second + 62: 'push 1',
                second + 78: 'call 0xfe0cc4',
            },
        )
        yield layer, '6080', 0, 1, f'{first - 9:X}', f'{first + 18:X}', f'{first:X}', 1701, 8, '6BF286'
        yield (
            layer,
            'v40:8',
            1,
            3,
            '66209B' if layer == 9 else '676D1A',
            f'{second + 21:X}',
            f'{second:X}',
            1300,
            9,
            '6BF58F',
        )


def inputs(c, sc, record):
    lines = table('層', '面板', '輸入框 #', 'maxchar', '條件')
    for src, layer in [
        (NORMAL, 9),
        *[
            (s, 11)
            for s in sorted(sc.interfaces)
            if s.startswith('ui_createchar_') and s.endswith('/group1.bml')
        ],
        (CONFIRM, 30),
    ]:
        key = 'textinput_conform' if layer == 30 else 'textinput_charid'
        i = controls(sc, src, 'textinput')[key]
        w = dict(widgets(src, sc.interfaces[src]))[i]
        lim = int(w.findtext('target/maxchar'))
        require(
            lim == {9: 14, 11: 12, 30: 10}[layer] and (layer == 30 or TOP + 'create' in buttons(c, layer)), src
        )
        if layer == 30:
            record('create-names', layer, src, key, i, lim, None, CHANGE + '7', *text(sc, CHANGE + '7'))
        else:
            for n in range(17):
                msg = name_guard(n)
                record('create-names', layer, src, key, i, lim, n, msg, *(text(sc, msg) if msg else (None, '')))
        lines.append(
            row(
                layer,
                f'`{src}`',
                i,
                lim,
                '逐字相同' if layer == 30 else '4…14' if layer == 9 else '非組 15：4…14',
            )
        )
    return lines


def report(c, sc, record, check):
    verify(c)
    lines = (
        [
            '# 按建立之後｜名稱、變更確認與第二次彈窗',
            '',
            '[創角指南](../creation.md) · [一般](creation-normal.md) · [特殊](creation-options.md) · [回覆](creation-results.md) · [物品彈窗](purchases.md)',
            '',
            '## 輸入框和比較點分開看',
            '',
            '9 與非組 15 的 11 在 L393331–393422／399634–399715 看 `strlen(C59880(...))`，單位是第一個 NUL 之前的 byte。下表是控制項的原值和按鍵處理的比較；未把 XML 的 `maxchar` 當 byte 數，也未把字串長度當名稱有效性。',
        ]
        + inputs(c, sc, record)
        + ['']
    )
    for condition, key in (
        ('空', EMPTY),
        ('1…3', SHORT),
        ('大於 14', LONG),
        ('組 15 確認對照', CHANGE + '7'),
        ('回傳 0', CHANGE + '8'),
    ):
        line, v = text(sc, key)
        lines.append(f'- {condition}：`{key}` 第 {line} 行 → ' + (f'「{v}」' if v else '空值（有此鍵）') + '。')
    lines += [
        '',
        '組 15 走 `672A69 → 30` 模式 14，不在這裡量姓名。`79FF3C` 比 `button_ok`，取 `textinput_conform` 和 `_07` 的譯文做 `strcmp`，相等才回 1；給 11.v40(10) 後關閉。`671560` 收 0 問 `_08`，非零才看 +252。沒有把另一段說明文字當作輸入值。',
        '',
        '## 先問 6201，還是直接建立？',
        '',
        '兩邊的 +252 都是 byte；一般來自 8 的 72 B 複製，特殊是 10 的 +380（+316 起第 64 byte，建構設 1、命令 1 清 0）。這是本機分流，不是持有資格。',
        '- 一般：姓名通過，非零先問 `6201(G+6684,+452)`，零直呼 `664730`。非組 6 兩個地方都會重算 G+6684；組 6 留原值。',
        '- 特殊非 15：姓名通過，G+7244 **非零**則清 +252。若仍非零先問 `6201(G+6684,+480)`，否則 `673E30`。組 15 的確認回呼沒有這次清除，+252 非零同樣先問，零走 `6742C0`。',
        '三個常數另查 `itemshop.txt` 原碼；不拿空名自填品名，也不把 G+6684 當成品號。',
    ] + table('+452', '十進位', '表列', '表名', '非組 6 的 G+6684')
    shop = item_rows(sc)
    for code in (*ITEMS, -1):
        ix, _, name = shop[str(code)][0] if code != -1 else (None, None, '')
        lines.append(
            row(
                f'{code:X}' if ix else '其餘',
                code if ix else '例 −1',
                ix or '–',
                name or '–',
                normal_slot(0, code, 0),
            )
        )
        for group, page, flag in product((0, 6), (1, 2, 3, 4, 5, 6), (0, 1)):
            record(
                'create-normal',
                group,
                page,
                code,
                ix,
                name,
                359,
                flag,
                '6201' if flag else '8036:2',
                normal_slot(group, code, 359),
                normal_mode(page),
            )
    lines += [
        '',
        '一般在 `664730` 把 +248 的 5/6、4、其餘映成 1、2、0。特殊則看 **+476，不是 +472 的組**；後兩支建立、變更共用以下尾段，X=+484，Y=+488。G+7244 在此要**恰為 1**。',
    ] + table('+476', 'G+7244', '模式', 'A', 'B', 'C')
    for mode, shared in product((15, 4, 0), (0, 1, 2)):
        lines.append(row(mode, shared, *special_tail(mode, shared, 'X', 'Y')))
        for group, flag in product((1, 15), (0, 1)):
            for confirm in (None, 0, 1) if group == 15 else (None,):
                record(
                    'create-special',
                    group,
                    mode,
                    shared,
                    flag,
                    confirm,
                    *special_path(group, shared, flag, confirm),
                    *special_tail(mode, shared, 'X', 'Y'),
                )
    lines += [
        '',
        '## 6080 確實能掛回呼，但不是以編號猜回覆',
        '',
        '`6080` 兩層各交給 17（ItemPopup）。第一階段派命令 0 後 `6BCA00(1,1)`；若第一個回呼進命令 8，再開 17，設 `(3,1)` 和命令 9，派 17 的命令 1。登記點 `6C2210` 存目標、命令於彈窗 +2524、+2528。',
        '',
        '只列按 `button_ok` 且抵達該臂、旗標非零時的 v40。模式 1 用 `6BCA00` 寫的 +1701；模式 3 **另看 +1300**，來自命令 1 第一 byte（`661CD9/676958` 都設 1，`6B663D` 收）。',
    ] + table('頁', '入口', '派 17', '模式', '派發 VA', '登記 VA', '設模式', '查 +', '回命令', 'OK VA')
    for result in callbacks(c):
        record('create-callbacks', *result)
        lines.append(row(*result))
    lines += [
        '',
        '9 的命令 1 和 9 均呼 `664730`。11 的命令 9 以組 15 分 `6742C0`，其餘 `673E30`。這是**可見的本機接線**；並未證明每次 6201 都回 6080、一定開兩次或每次按 OK 都會走到登記的回呼。',
        '',
        '## 各條路實際帶什麼',
        '',
        '重算 [主線表](primary-send.md) 的寫入量，首值針對 8036/8043。6201 無這個子類別。B 只算內容；首值 3 有函式體，不等於有 UI 直呼。',
    ] + table('層', '函式', 'ID', '首值', 'C 行', '呼叫 VA', 'B', '用途')
    for *fields, _widths, arm in calls(c):
        record('create-calls', *fields, _widths, arm)
        lines.append(row(*['–' if v is None else v for v in fields], arm))
    lines += [
        '',
        '- 8036 的 0、1、5 先帶 +252 擴為 4 B。0 後接位置、型、膚、身高。1 按複製點是 G+6684、**型再位置**、+236/240/244、組（2 B）；5 是 G+6684、型、位置。`664DC0` 的 a4 在 a3 之前。',
        '- 8036 的 2：+252、姓名區 15 B、位置、型、膚、身高、三索引、+460/456、頁映射、+452、G+6684、組。',
        '- 8043 的 2：姓名區 15 B、+332 的 23 B、G+6600、位置、型、FaceID、身高、風格、模式與 A/B/C。6 則只有 23 B、身高、風格、模式與 A/B/C。不要按相同長度把首值 4 和 6 合併。',
        '- 兩支首值 2 送後若找到建立鈕會呼 +32(0)。不能把寫入量當作欄位合法性，或把「按鈕停用」當作建立成功。',
        '',
        '`create-names.tsv`、`create-normal.tsv`、`create-special.tsv` 是條件例（一般以 359 示舊值，含未必同時出現的組合）。`create-callbacks.tsv`、`create-calls.tsv` 是實體點。',
    ]
    publish('creation-forms.md', lines, check)
