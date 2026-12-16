"""Compare literal, localized and packet-fed display data without treating prose as an effect table."""

import re
from collections import Counter, defaultdict

from abilities import LINKS, item_keys
from client import counts, instructions, publish, require, row, table
from dispatch import factory
from ui_calls import arguments, literal

TABLES = {
    'training': 'row no name comment titleStat positive gain negative loss note',
    'skill-text': 'row kind no name comment description',
    'bonus-text': 'source function case keyVA key textRow value',
}
POPUP = 'ui_shop/ui_skillshop_popbuy.bml'
SETS = {
    0x752D90: 'MyItemShop',
    0x83C210: 'Room',
    0x8BC580: 'TournamentMatchList',
    0x8CC6C0: 'TOTournamentWholeList',
    0xA92AC0: 'VSLobby',
}


def verify(c):
    name = factory(c)[49]
    require(
        name == 'CInterfaceLayer_SkillPopup'
        and c.u32(c.vt[name] + 160) == 0x84D4D0
        and c.u32(c.vt[name] + 164) == 0x84DCA0,
        'SkillPopup vtable',
    )
    instructions(
        c,
        {
            0x6652DE: 'cmp dword ptr [ebp - 0x18], 0xc',
            0x6652F6: 'lea edx, [ecx + eax + 0x1d8]',
            0x665321: 'lea ecx, [eax + edx + 0x1dc]',
            0x66534D: 'call 0x6631c0',
            0x66324A: 'fild dword ptr [edx + ecx + 0x1d8]',
            0x663265: 'call 0xc4e920',
            0x66A263: 'cmp dword ptr [ebp - 0xc], 0xc',
            0x66A275: 'lea edx, [ecx + eax*8 + 0x184]',
            0x66A294: 'mov dword ptr [edx + ecx*8 + 0x188], 0x64',
            0x66A2A4: 'call 0x66a2f0',
            0x66A312: 'call 0x66bbb0',
            0x66BBC9: 'cmp ecx, 0xf',
            0x66BBD1: 'call 0x66d1d0',
            0x66BBD9: 'call 0x66c850',
            0x66BBE3: 'call 0x66db50',
            0x67490E: 'cmp dword ptr [ebp - 0x18], 0xc',
            0x674923: 'lea edx, [ecx + eax*8 + 0x164]',
            0x674945: 'mov dword ptr [edx + ecx*8 + 0x168], 0x64',
            0x67499B: 'call 0x676dc0',
            0x85684C: 'call 0x8576f0',
            0x857AA5: 'call 0x5ea1a0',
            0x857AC5: 'call 0x5ea480',
            0x857B75: 'call 0x5f6da0',
            0x857C50: 'call 0x863ae0',
            0x857DFE: 'call 0x5f69d0',
            0x857E54: 'call 0x863ba0',
            0x857F12: 'call 0x863eb0',
            0x85B2EC: 'push 0x31',
            0x85B3B4: 'cmp dword ptr [eax + 0x14c], 1',
            0x85B532: 'mov edx, dword ptr [ecx + 0x160]',
            0x85B57E: 'mov edx, dword ptr [ecx + 0x15c]',
            0x85B68E: 'mov ecx, dword ptr [eax + 0x154]',
            0x85B6DA: 'mov ecx, dword ptr [eax + 0x150]',
            0x85B7E9: 'push 1',
            0x85B7F3: 'mov eax, dword ptr [edx + 0xa0]',
            0x85B7F9: 'call eax',
            0x84D597: 'call 0x5ea1a0',
            0x84D5C8: 'call 0x5ea480',
            0x84D737: 'call 0x850e60',
            0x84D820: 'call 0x850da0',
            0x84DDB3: 'call 0x5e73c0',
            0x84DF07: 'mov eax, dword ptr [edx + 0x228]',
            0x84DF56: 'cmp dword ptr [ebp - 0x600], 0xb',
            0x84DF69: 'jmp dword ptr [edx*4 + 0x84f6a0]',
            0x84E332: 'call 0xc440e0',
            0x84E36E: 'mov ecx, dword ptr [eax + 0x21c]',
            0x84E3BD: 'cmp dword ptr [ebp - 0x664], 6',
            0x84E3D0: 'jmp dword ptr [eax*4 + 0x84f6d0]',
            0x84E609: 'call 0xc440e0',
            0x84EA42: 'call 0x4473c0',
            0x84EB2B: 'add edx, 0xed',
            0x84EB4B: 'call 0xc3ce70',
            0x75F9F9: 'call 0x5f69d0',
            0x762291: 'cmp dword ptr [0x11b6820], 0',
            0x76262A: 'call 0x5f69d0',
            0x763155: 'call 0x5ea1a0',
            0x7631AE: 'call 0x5ea480',
            0x7C688A: 'call 0x5f69d0',
            0x5F6A20: 'call 0x5f6940',
            0x740E22: 'call 0x749330',
            0x749835: 'cmp dword ptr [ebp - 0x138], 0x14',
            0x74984C: 'cmp dword ptr [ebp - 0x138], 0x15',
            0x749861: 'cmp dword ptr [ebp - 0xd4], 1',
            0x749876: 'mov dword ptr [ebp + ecx*4 - 0xc4], edx',
            0x749889: 'mov dword ptr [ebp + eax*4 - 0x94], ecx',
            0x74989C: 'mov dword ptr [ebp + edx*4 - 0x64], eax',
            0x74990C: 'call 0x754dd0',
            0x74993F: 'call 0x74c330',
            0x74DD18: 'cmp dword ptr [edx + 0x100], 2',
            0x74DD28: 'cmp dword ptr [eax + 0x5c], 0x14',
            0x74DF15: 'cmp dword ptr [edx + 0xc], 0x2dcc39',
            0x74DF21: 'cmp dword ptr [eax + 0xc], 0x2dcc43',
            0x74DF2F: 'cmp dword ptr [ecx + 0x5c], 0x3bd',
            0x74DF3D: 'cmp dword ptr [edx + 0x5c], 0x1004',
            0x74DF49: 'cmp dword ptr [eax + 0x5c], 0x1068',
            0x74E3F6: 'cmp ecx, 0x2b',
            0x74E405: 'cmp eax, 0x2d',
            0x74EA40: 'cmp dword ptr [eax + 4], 0x2dcc39',
            0x74EB83: 'cmp dword ptr [eax + 4], 0x2dcc43',
            0x5EB605: 'call 0x5fbbc0',
            0xA288F9: 'call 0x5fbbc0',
            0x5FBE61: 'call 0x5b90a0',
            0x5FBE8D: 'call 0x5f8260',
            0x5B90DE: 'cmp dword ptr [ecx + 0x19f0], 0x193',
            0x5B90FC: 'cmp dword ptr [eax + 0x19f0], 0x194',
            0x5B9135: 'cmp dword ptr [ebp - 4], 3',
            0x5B914A: 'mov dword ptr [ecx + eax*4 + 0x19fc], edx',
            0x5B9160: 'mov dword ptr [ecx + eax*4 + 0x1a08], edx',
            0x5F8341: 'call 0x5b9170',
            0x5FAC86: 'lea edx, [ebp - 0x4b8]',
            0x5FAC8D: 'lea eax, [ebp - 0x4c4]',
            0x5FACCA: 'call 0x5b9170',
            0x5FAEE2: 'mov ecx, dword ptr [ebp - 0x4b8]',
            0x5FAF31: 'mov edx, dword ptr [ebp - 0x4b4]',
            0x5FAFE8: 'mov edx, dword ptr [ebp - 0x4b8]',
            0x5FB037: 'mov eax, dword ptr [ebp - 0x4b4]',
            0x5FB088: 'mov edx, dword ptr [ebp - 0x4b0]',
        },
    )
    for va, label in [
        (0x5EA222, 'training'),
        (0x5EA2FE, 'skill'),
        (0x5EA3D1, 'Name'),
        (0x5EA6B4, 'Comment'),
        (0x44753D, 'Description'),
        (0x5F68EC, 'T_INFO_STAT_%03d'),
        (0x5F697C, 'T_INFO_STAT_NEW_%03d'),
        (0x5FAD0F, 'T_INFO_STAT_NEW_%.3d'),
        (0x5F8385, 'vartexture_user_premiumslot_powerup_icon'),
        *((va, '%s + %d') for va in [0x5FAF1D, 0x5FAF6C, 0x5FB023, 0x5FB074, 0x5FB0C3]),
    ]:
        (arg,) = (s for pc, op, s in c.asm(c.fn_at(va)) if pc == va and op == 'push')
        require(literal(c, arg) == label, f'lookup {label}')


def training_text(name, comment, labels):
    """Constrained textual comparison only. Never fill in an absent magnitude from neighboring rows."""
    title = re.fullmatch(r'(.+?)\s*(?:強化)?訓練\??\s*[IV]+', name)
    note = re.fullmatch(r'([^+]+)\+([0-9]*)(?:、([^-]+)-([0-9]+))?', comment)
    require(title and note, f'unrecognized training text {name}/{comment}')
    heading = labels[title[1]]
    plus = labels[note[1]]
    minus = labels[note[3]] if note[3] else None
    gain = int(note[2]) if note[2] else None
    loss = -int(note[4]) if note[4] else None
    issues = []
    if '?' in name:
        issues.append('名稱含問號')
    if gain is None:
        issues.append('缺增量')
    if heading != plus:
        issues.append('名稱與正項不同')
    return heading, plus, gain, minus, loss, '、'.join(issues)


def training_report(sc, record):
    labels = {sc.strings[f'T_INFO_STAT_NEW_{i + 1:03}'][0][1]: i for i in range(12)}
    labels.update({'三分球': labels['3分球'], '灌籃/帶球上籃': labels['灌籃/上籃']})
    rows = []
    ids = set()
    by_name = defaultdict(set)
    stats = Counter()
    for r, (no, name, comment) in enumerate(sc.txt['trainingshop.txt'], 2):
        k = int(no)
        ids.add(k)
        by_name[name].add(comment)
        a, b, n, d, m, note = training_text(name, comment, labels)
        stats['雙項' if d is not None else '單項'] += 1
        if note:
            stats[note] += 1
        record('training', r, k, name, comment, a, b, n, d, m, note)
        rows.append(row(r, k, name, comment, a, b, '–' if d is None else d, note))
    require(len(ids) == len(rows) and ids == set(range(96)), 'training ID range')
    out = (
        [
            '## TrainingShop.txt · 依原列、不重排',
            '',
            f'共 {len(rows)} 列；{counts(stats)}。待核項已計入單項或雙項。首列為標頭。「名、正、負」對照 NEW 的 0 起索引，僅為文案核對；三分球視同 3分球，灌籃/帶球上籃視同灌籃/上籃。',
            '同名異說明：'
            + '、'.join(k for k, v in by_name.items() if len(v) > 1)
            + '。保留名稱、順序及缺字，不按號碼更正。',
        ]
        + table('表列', 'No', 'Name', 'Comment', '名', '正', '負', '待核')
        + rows
    )
    return out


def text_rows(sc, record):
    fields = defaultdict(Counter)
    for r, (no, kind, name, comment, desc) in enumerate(sc.txt['skillshop.txt'], 2):
        record('skill-text', r, kind, no, name, comment, desc)
        fields[kind].update(
            {'n': 1, 'Name': int(bool(name)), 'Comment': int(bool(comment)), 'Description': int(bool(desc))}
        )
    out = [
        '',
        '## SkillShop.txt · 有列不等於有三欄',
        '',
        '`5EA1A0` 取 Name、`5EA480` 取 Comment。`4473C0` 查的是 Description，不應將有說明與有操作提示合併。以下計非空原欄；`skill-text.tsv` 保留所有列。',
    ] + table('Kind', '列', '有 Name', '有 Comment', '有 Description')
    for kind, values in sorted(fields.items()):
        out.append(row(kind, values['n'], values['Name'], values['Comment'], values['Description']))
    cards = sc.txt['coachcardshop.txt']
    descriptions = [desc for _, _, _, desc in cards]
    digits = sum(bool(re.search('[0-9]', desc)) for desc in descriptions)
    out += [
        '',
        f'另表 `CoachCardShop.txt` 有 {len(cards)} 列、{len({cat for _, _, cat, _ in cards if cat})} 個非空 Category，{sum(not cat for _, _, cat, _ in cards)} 列空分類。欄為 CardCode / CardName / Category / Description。{len(set(descriptions))} 種敘述中，含數字的共 {digits} 列（3分線或 Lv.）；不能當作加成幅度。',
    ]
    return out


def popup_keys(c, kind):
    base, n, line = (0x84F6A0, 12, 604816) if kind == 1 else (0x84F6D0, 7, 604918)
    code = c.asm(0x84DCA0)
    pos = {pc: i for i, (pc, _, _) in enumerate(code)}
    for i in range(n):
        start = c.u32(base + 4 * i)
        block = code[pos[start] : pos[start] + 20]
        ((pc, key),) = ((v, literal(c, s)) for v, op, s in block if op == 'push' and literal(c, s))
        require(
            key.startswith('T_INFO_DATA_')
            and f'case {i}:' in c.lines[line + 7 * i - 3]
            and f'"{key}"' in c.lines[line + 7 * i],
            f'popup {kind}:{i}',
        )
        require(
            block[1][1] == 'mov'
            and block[1][2].endswith(' + 4]')
            and block[2][1:] == ('push', block[1][2].split(',')[0]),
            f'raw 2nd word {start:X}',
        )
        yield i, pc, key


def text_entry(sc, record, source, fn, case, pc, key):
    ((n, text),) = sc.strings[key]
    record('bonus-text', source, f'{fn:X}', case, f'{pc:X}', key, n, text)
    return row(source, case, f'{pc:X}', key, n, text)


def popup_report(c, sc, record):
    out = [
        '',
        '## #49 SkillPopup：同一個 text_itemlevel',
        '',
        '比對 `ui_shop/ui_skillshop_popbuy.bml` 的直屬節點與 `84DCA0` 的取元件呼叫。`84D4D0` 收本地命令 1；兩個顯示分支各查一種串列的首對，不把第二欄相同寬度解釋成相同單位。',
    ] + table('DOM 序號', '類別', 'ID', '查找 VA')
    code = c.asm(0x84DCA0)
    for child, node in enumerate(sc.interfaces[POPUP]):
        name = node.findtext('id')
        if name in ('text_itemname', 'text_itemlevel', 'textrect_explain', 'sprite_skill_buy'):
            (call,) = (
                va
                for i, (va, op, arg) in enumerate(code)
                if (op, arg) == ('call', '0xc3b7f0') and arguments(c, code, i, 1) == (name,)
            )
            out.append(row(child, node.tag, name, f'{call:X}'))
    out += [
        '',
        'Kind 1：與 `74C330` 的 12 個物品選項鍵逐項相同；Kind 2/3：七個位置與等級字串。VA 為推入鍵字串位址的指令。',
    ] + table('Kind', '首值', 'push VA', '鍵', 'Text 行', '格式')
    item = item_keys(c)
    for kind, label in [(1, '1'), (2, '2/3')]:
        for i, pc, key in popup_keys(c, kind):
            if kind == 1:
                require(key == item[i][1], f'popup and inventory label {i}')
            out.append(text_entry(sc, record, label, 0x84DCA0, i, pc, key))
    return out


def special_options(c, sc, record):
    out = [
        '',
        '## MyItemShop · `74C330` 另處理的選項',
        '',
        '不是基本能力值 0…11，也不是 ItemID。選項 0 另看 20、21，分別使用 `T_INFO_DATA_058`、`184`。下表由直接比較與其後的字串取出。末兩項經 `754D10` 先加 8，所以 `+84` 和前面 `+92` 是同欄。',
    ] + table('處理', '選項', 'push VA', '鍵', 'Text 行', '內容')
    code = c.asm(0x74C330)
    found = []
    for j, (pc, op, x) in enumerate(code):
        if not (
            0x74E474 <= pc <= 0x74E9BA
            and op == 'cmp'
            and x.startswith('dword ptr [')
            and re.search(r'\+ 0x5[4c]\], 0x', x)
        ):
            continue
        case = int(x.split(', ')[1], 0)
        found.append(case)
        va, key = next(
            (va, literal(c, s)) for va, ins, s in code[j + 1 : j + 10] if ins == 'push' and literal(c, s)
        )
        out.append(text_entry(sc, record, '選項', 0x74C330, case, va, key))
    require(found == [957, *range(4101, 4111)], 'special option switch')
    out += [
        '',
        '`3001401` / `3001411` 是物品碼；下列為 `item_text/ItemShop.txt` 原文，與狀態碼 `403/404` 不在相同編號空間。',
    ] + table('表列', '物品碼', '包', '名稱', '文案')
    for i, (code, pack, name, desc) in enumerate(sc.txt['itemshop.txt'], 2):
        if code in ('3001401', '3001411'):
            out.append(row(i, code, pack, name, desc))
    return out


def status_text(c, sc, record):
    out = [
        '',
        '## 套裝與力量提升 · 不同顯示分支',
        '',
        '取 `752D90` 等五處套裝通知的 `T_MSG_SETITEM_` 和 `5FA480` 的 `T_MSG_EXPOSE_POWERUP_` 直接字串。五處各自核對鍵與次數，套裝只在下表列 MyItemShop，`bonus-text.tsv` 列全五處。',
    ] + table('來源', '分支', 'push VA', '鍵', 'Text 行', '內容')
    for fn, source in [*SETS.items(), (0x5FA480, '力量提升')]:
        prefix = 'T_MSG_SETITEM_' if fn in SETS else 'T_MSG_EXPOSE_POWERUP_'
        hits = Counter()
        for pc, op, arg in c.asm(fn):
            if op != 'push' or not (key := literal(c, arg)) or not key.startswith(prefix):
                continue
            suffix = key.removeprefix(prefix)
            hits[suffix] += 1
            if fn in SETS:
                case = 1 if int(suffix) <= 4 else 2 if int(suffix) <= 6 else 3
            else:
                case = 0 if suffix.startswith('NONE_') else 2 if suffix == 'PLUS_NAME' else 1
            entry = text_entry(sc, record, source, fn, case, pc, key)
            if fn in (0x752D90, 0x5FA480):
                out.append(entry)
        if fn in SETS:
            require(hits == Counter(f'{i:03}' for i in [*range(1, 12), 10]), f'set messages {fn:X}')
        else:
            require(
                hits == Counter(['NAME', 'PLUS_NAME', 'NONE_NAME', 'NONE_ADD01', 'NONE_ADD02', 'NONE_ADD03']),
                'power-up strings',
            )
    return out


def report(c, sc, record, check):
    verify(c)
    out = [
        '# 訓練文案、技能視窗和加成提示',
        '',
        LINKS + ' · [預覽](previews.md) · [資源表與圖示](catalog.md)',
        '',
        '這是顯示資料的對照，不是關於學習資格、價格、效果疊加或比賽結算的規格。',
        '',
    ]
    out += (
        training_report(sc, record)
        + text_rows(sc, record)
        + popup_report(c, sc, record)
        + special_options(c, sc, record)
        + status_text(c, sc, record)
    )
    publish('bonuses.md', out, check)
