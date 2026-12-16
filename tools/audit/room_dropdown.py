"""From a Room combo suffix to Dropdown type, command 20 and conditional position writes."""

from collections import defaultdict

from client import instructions, require, row, table
from creation_ui import comparisons, csv, witnesses
from lobby_ui import panel, screen, sends
from room_panel import ART, POSITIONS
from room_probe import BUTTON, MAIN, at, command_case, document
from ui_calls import GROUP, literal, panel_at

TABLES = {
    'room-combos': 'cell child id compareVA Cline layerVA commandVA valueVA copyVA v40VA',
    'room-dropdowns': 'type196 flag6840 branchVA callVA function loadVA source test4248 controls restricted',
    'room-dropdown': 'source child id normal target label disable4248zero compareVA Cline valueVA commandValue roomCase position',
    'room-combo-fields': 'localCell scannedAs cell field storeVA',
    'room-position-choice': 'old new branch firstCall secondCall ids',
}
NORMAL = 'ui_pop_dropdown/ui_pop_dropdown_room_position.bml'
EX = 'ui_pop_dropdown/ui_pop_dropdown_room_position_ex.bml'
# P+196, helper call, target, group load, test for the reduced set of buttons.
LOADS = (
    (6, 0x67A3E3, 0x683020, 0x6830BA, 0x6830E8),
    (6, 0x67A3D6, 0x6833B0, 0x68344D, 0x68347B),
    (10, 0x67A40F, 0x683800, 0x68389A, 0x6838C8),
    (10, 0x67A402, 0x683C40, 0x683CDD, 0x683D0B),
)
# Ordered by the value used by Room. Photograph text and icon independently.
LABELS = ('中鋒', '前鋒', '後衛', '大前鋒', '小前鋒', '控球後衛', '得分後衛', '全部', '關閉')
COMBINED = {20: '分衛&小前鋒', 21: '控衛&大前鋒'}


def combos(c, sc, record):
    screen(c, 3, 'Room', {10: BUTTON, 40: 0x82DBC0})
    screen(c, 50, 'Dropdown', {10: 0x682290, 40: 0x67B7C0, 41: 0x6786D0})
    instructions(
        c,
        {
            0x67B7DD: 'cmp dword ptr [ebp + 8], 0',
            0x67B7E1: 'jne 0x67b812',
            0x67B7E9: 'push 4',
            0x67B7F5: 'add edx, 0xc8',
            0x67B7FC: 'call 0xfe0cc4',
        },
    )
    witnesses(
        c,
        {
            583174: '50)',
            583178: '== 2',
            583179: '10;',
            583181: '6;',
            583185: '= 0',
            583277: '= 4',
            402697: '*a3',
        },
    )
    sites = [s for s in comparisons(c, 3, BUTTON) if s.name.startswith('button_combo_position_')]
    w = panel(sc, MAIN)
    lines = table('尾碼', '子項', '比按鈕', '取 50', '命令 1', '存尾碼', 'P.v40')
    for k, s in zip(range(5), sites, strict=True):
        require(s.name == f'button_combo_position_{k}' and w[s.name].index == 38 + k, s.name)
        # Five instances of the same compiler idiom; relative to the first comparison, not C order.
        d = s.call - 0x81D6BB
        selected = 0x60C4 + 0x2018 * k
        src = 0x40B8 + 0x2018 * k
        anchors = {
            0x81D6F0: 'push 1',
            0x81D700: 'mov eax, dword ptr [edx + 0x24]',
            0x81D730: 'push 0x32',
            0x81D740: 'mov eax, dword ptr [edx + 0x2c]',
            0x81D743: 'call eax',
            0x81D757: 'mov dword ptr [ecx + 0xc0], edx',
            0x81D788: 'mov edx, dword ptr [ecx + 0x1298]',
            0x81D794: f'cmp dword ptr [ebp - {0x1233C + 8 * k:#x}], 2',
            0x81D79D: f'mov dword ptr [ebp - {selected:#x}], 0xa',
            0x81D7A9: f'mov dword ptr [ebp - {selected:#x}], 6',
            0x81D7B9: f'mov ecx, dword ptr [ebp - {selected:#x}]',
            0x81D7BF: 'mov dword ptr [eax + 0xc4], ecx',
            0x81D7CC: 'push 1',
            0x81D7D4: 'call 0x596190',
            0x81D7D9: f'mov dword ptr [ebp - {src:#x}], {k}',
            0x81D7EF: 'push 4',
            0x81D7F1: f'lea ecx, [ebp - {src:#x}]',
            0x81D7FF: 'call 0xfe0cc4',
            0x81D82C: 'push 0',
            0x81D83C: 'mov eax, dword ptr [edx + 0xa0]',
            0x81D842: 'call eax',
        }
        instructions(c, {pc + d: inst for pc, inst in anchors.items()})
        layer, cmd, value, copy, send = (
            f'{pc + d:X}' for pc in (0x81D743, 0x81D7D4, 0x81D7D9, 0x81D7FF, 0x81D842)
        )
        record('room-combos', k, w[s.name].index, s.name, f'{s.call:X}', s.line, layer, cmd, value, copy, send)
        lines.append(row(k, 38 + k, f'{s.call:X}', layer, cmd, value, send))
    return [
        '## Room → 50 → Room',
        '',
        '[隊長選圖](room-panel.md)另有一圈對其他位置開按鈕。這裡從 `81BD40` 比到 `button_combo_position_` 加尾碼開始。P 為工廠 50 Dropdown。',
        *lines,
        '',
        '五處都存 P+192=S、P+196=(I+4760 是 2 ? 10 : 6)，送畫面命令 1，另呼 P.v40(0,…)；`67B7FC` 把 **4 B 尾碼**存 P+200。不要把類型 6、10 當作這次點的格號。',
    ]


def reduced(c, fn):
    code = c.asm(fn)
    masks = defaultdict(list)
    for j, (pc, op, z) in enumerate(code):
        if (op, z) != ('call', '0xc4a190') or code[j + 2][1:] != ('push', '0'):
            continue
        name = literal(c, code[j - 2][2])
        reg = code[j + 6][2]
        require(
            name
            and reg in ('eax, dword ptr [edx + 0x24]', 'eax, dword ptr [edx + 0x20]')
            and code[j + 7][1:] == ('call', 'eax'),
            f'{pc:X}: group control',
        )
        masks[name].append(9 if '0x24' in reg else 8)
    require(all(s == [9, 8] for s in masks.values()), 'zero calls in reduced menu')
    return tuple(masks)


def loads(c, sc, record):
    instructions(
        c,
        {
            0x67872F: 'cmp dword ptr [0x11b6840], 0',
            0x67873E: 'mov dword ptr [edx + 0xbc], 1',
            0x678750: 'mov dword ptr [eax + 0xbc], 0',
            0x678760: 'mov edx, dword ptr [ecx + 0xc4]',
            0x67877F: 'jmp dword ptr [eax*4 + 0x67b710]',
            0x67A3C7: 'cmp dword ptr [ecx + 0xbc], 1',
            0x67A3CE: 'jne 0x67a3dd',
            0x67A3F3: 'cmp dword ptr [edx + 0xbc], 1',
            0x67A3FA: 'jne 0x67a409',
        },
    )
    witnesses(
        c,
        {
            401888: '11B6840',
            402045: 'case 6:',
            402102: 'case 0xA:',
            405495: 'button_pf',
            405500: 'button_g',
            405518: 'button_sf',
            405527: 'button_close',
        },
    )
    lines = table('P+196', '11B6840', '進分支', '呼叫 → 函式', '載入', '檔', '定義數', 'I+4248=0：兩次傳 0')
    for i, (kind, call, fn, pc, gate) in enumerate(LOADS):
        branch = c.u32(0x67B710 + kind * 4)
        require(branch == (0x67A3C1 if kind == 6 else 0x67A3ED), 'type case')
        instructions(c, {call: f'call {fn:#x}', gate: 'cmp dword ptr [ecx + 0x1098], 0'})
        p = panel_at(c, fn, pc, GROUP)
        require(p == (EX if i % 2 else NORMAL), 'room dropdown path')
        n = len(panel(sc, p))
        disabled = reduced(c, fn)
        require(n - len(disabled) == 5, p)
        record(
            'room-dropdowns',
            kind,
            i % 2,
            f'{branch:X}',
            f'{call:X}',
            f'{fn:X}',
            f'{pc:X}',
            p,
            f'{gate:X}',
            n,
            csv(disabled),
        )
        lines.append(
            row(
                kind,
                '非零' if i % 2 else 0,
                f'{branch:X}',
                f'{call:X} → {fn:X}',
                f'{pc:X}',
                'ex' if i % 2 else '一般',
                n,
                csv(d[7:] for d in disabled),
            )
        )
    return [
        '## 兩份定義，四種入口',
        '',
        'P.v41 的跳表 `67B710`。先看 P+196，再看 `11B6840≠0` 寫成的 P+188。這兩支用 **room_position**，不是同函式 case 0 的 position。',
        *lines,
        '',
        '末欄逐項對 v9、v8 傳 0；另取 PF、SF 的位置給 G、close。定義有十一個按鈕不代表十一個都可點。',
    ]


def mapping(c, sc, record):
    require(command_case(c, 20) == 0x82E4A9, 'room.v40 command 20')
    instructions(
        c,
        {
            0x6822CB: 'cmp dword ptr [eax + 0xc4], 6',
            0x6822DA: 'cmp dword ptr [ecx + 0xc4], 0xa',
            0x6822E7: 'mov dword ptr [ebp - 0x10], 0',
            0x682448: 'cmp dword ptr [ebp - 0x10], -1',
            0x68245E: 'push 4',
            0x682466: 'add edx, 0xc8',
            0x682474: 'call 0xfe0cc4',
            0x68248B: 'push 4',
            0x68248D: 'lea edx, [ebp - 0x10]',
            0x682498: 'call 0xfe0cc4',
            0x6824C5: 'push 0x14',
            0x6824CD: 'mov eax, dword ptr [edx + 0xc0]',
            0x6824E1: 'mov eax, dword ptr [edx + 0xa0]',
            0x6824E7: 'call eax',
            0x82E4B2: 'push 4',
            0x82E4C2: 'call 0xfe0cc4',
            0x82E4D9: 'push 4',
            0x82E4E9: 'call 0xfe0cc4',
            0x82E506: 'movzx edx, byte ptr [ecx + 0x94]',
            0x82E50F: 'je 0x82e8da',
            0x82E521: 'cmp dword ptr [ebp - 0x103dc], 0x15',
            0x82E534: 'movzx edx, byte ptr [ecx + 0x82f8c0]',
            0x82E53B: 'jmp dword ptr [edx*4 + 0x82f890]',
        },
    )
    witnesses(
        c,
        {
            404978: '== 6',
            405025: '[50]',
            405028: ', 20,',
            590898: 'case 20:',
            590904: '148',
            590910: '= 7',
            590913: '= 0',
            590940: '= 21',
        },
    )
    choices = {}
    for s in comparisons(c, 50, 0x682290):
        if s.call >= 0x682448:
            continue
        code, i = at(c, s.call)
        va, op, z = code[i + 4]
        require(op == 'mov' and z.startswith('dword ptr [ebp - 0x10], '), s.name)
        value = int(z.split(', ')[1], 0)
        idx = c.u32(0x82F8C0 + value) & 255
        require(idx <= 10, s.name)
        pc = c.u32(0x82F890 + 4 * idx)
        arm, j = at(c, pc)
        _, op, z = arm[j]
        require(op in ('mov', 'xor') and arm[j + 1][2].startswith('word ptr [ebp - 0x20c0], '), s.name)
        choice = 0 if op == 'xor' else int(z.split(', ')[1], 0)
        choices[s.name] = (f'{s.call:X}', s.line, f'{va:X}', value, f'{pc:X}', choice)
    lines = table('ex 子項', 'ID', 'normal 圖中文字', '比對', '命令值', 'Room 分支', '職位值')
    for p, sha in (
        (NORMAL, '77704c86ac08d9d5a907db3e517cf2d97e17838f3eb965056070aec2960fa532'),
        (EX, '010eb0a6c01b4d810ee1b38d1b12a3ba996bb285d11ebeeb8b3c8e788c212313'),
    ):
        require(sc.digests[p] == sha, 'dropdown image order')
        disabled = reduced(c, 0x6833B0 if p == EX else 0x683020)
        for name, t in panel(sc, p).items():
            part, path, rect = t.sources[0]
            path = path.removeprefix('./').lower()
            require(part.endswith('normal') and sc.digests[path] == ART[path], name)
            compare, _, _, value, pc, choice = choices[name]
            label = LABELS[choice] if choice < 9 else COMBINED[choice]
            record(
                'room-dropdown',
                p,
                t.index,
                name,
                rect,
                t.targets[0][1],
                label,
                int(name in disabled),
                *choices[name],
            )
            if p == EX:
                lines.append(row(t.index, name, label, compare, value, pc, choice))
    return sorted(v[-1] for v in choices.values()), [
        '## 本機命令 20 是兩個 DWORD',
        '',
        '`682290` 的 P+196=6 或 10 分支以 P+200 和按鈕值呼 P+192 所指畫面的 v40（`6824E7`）。Room `82E4A9` 讀兩欄，還要 S+148 非零才查 `82F8C0 / 82F890` 換為 short。**命令 20**、**其中一個按鈕值 20** 和**送件 ID** 是三件事。',
        *lines,
        '',
        '以 `Training_Base02.png` 的一般狀態讀字。`button_pf_c` 的 `308 451 153 23` 左邊是 **PF/C**，右邊卻寫「控衛&大前鋒」。不要把字樣反推成比較的是 PG；下節看 21 的實際條件。`button_close` 也是一個值，不可一律當作取消。',
    ]


def combo_field(local, target):
    # Suffixes 3 and 4 are valid on the wide panel, but outside this three-iteration search.
    found = local if local in (0, 1, 2) else 0
    if (found, target) in ((0, 1), (1, 0), (2, 0)):
        return found, 2232, 0x82E726
    if (found, target) in ((0, 2), (1, 2), (2, 1)):
        return found, 2236, 0x82E771
    return found, None, None


def change(old, new):
    """Indexed reasons in order, assuming a nonempty name when old != -1."""
    if old == -1:
        return 0, (6185,)
    tests = (
        old < 3 and old != new and new not in (7, 21),
        old > 2 and new < 3 and (old - 1) // 2 != new,
        old > 2 and 2 < new <= 7 and old != new and new != 7,
        new == 20 and old not in (4, 6),
        new == 21 and old not in (0, 3),
    )
    for i, matched in enumerate(tests, 1):
        if matched:
            return i, (6185, 4005)
    return None, ()


def choice(c, record, choices):
    instructions(
        c,
        {
            0x82E5DA: 'mov dword ptr [ebp - 0x20c4], 0xffffffff',
            0x82E5EA: 'imul edx, edx, 0x48',
            0x82E5F3: 'lea ecx, [eax + edx + 0x108]',
            0x82E5FB: 'call 0xfe0cac',
            0x82E605: 'je 0x82e650',
            0x82E63F: 'call 0x5a8980',
            0x82E644: 'mov ecx, dword ptr [eax + 0x2b0]',
            0x82E650: 'mov dword ptr [ebp - 0x20bc], 0',
            0x82E675: 'cmp dword ptr [ebp - 0x20c8], 3',
            0x82E6A9: 'add ecx, 0xfd9',
            0x82E6C7: 'call 0xfe0dc6',
            0x82E6D9: 'mov dword ptr [ebp - 0x20bc], edx',
            0x82E6E3: 'cmp dword ptr [ebp - 0x20bc], 0',
            0x82E6EC: 'cmp dword ptr [ebp - 0x20b4], 1',
            0x82E6F5: 'cmp dword ptr [ebp - 0x20bc], 1',
            0x82E6FE: 'cmp dword ptr [ebp - 0x20b4], 0',
            0x82E707: 'cmp dword ptr [ebp - 0x20bc], 2',
            0x82E710: 'cmp dword ptr [ebp - 0x20b4], 0',
            0x82E726: 'mov dword ptr [ecx + 0x8b8], eax',
            0x82E72E: 'cmp dword ptr [ebp - 0x20bc], 0',
            0x82E737: 'cmp dword ptr [ebp - 0x20b4], 2',
            0x82E740: 'cmp dword ptr [ebp - 0x20bc], 1',
            0x82E749: 'cmp dword ptr [ebp - 0x20b4], 2',
            0x82E752: 'cmp dword ptr [ebp - 0x20bc], 2',
            0x82E75B: 'cmp dword ptr [ebp - 0x20b4], 1',
            0x82E771: 'mov dword ptr [eax + 0x8bc], edx',
            0x82E777: 'cmp dword ptr [ebp - 0x20c4], -1',
            0x82E780: 'movzx ecx, word ptr [ebp - 0x20c0]',
            0x82E788: 'movzx edx, word ptr [ebp - 0x20b4]',
            0x82E796: 'call 0x837080',
            0x82E79B: 'jmp 0x82e8da',
            0x82E7A0: 'cmp dword ptr [ebp - 0x20c4], 3',
            0x82E7B0: 'cmp dword ptr [ebp - 0x20c4], eax',
            0x82E7BF: 'cmp ecx, 7',
            0x82E7CB: 'cmp edx, 0x15',
            0x82E7CE: 'jne 0x82e87a',
            0x82E7D4: 'cmp dword ptr [ebp - 0x20c4], 2',
            0x82E7E4: 'cmp eax, 3',
            0x82E7EF: 'sub eax, 1',
            0x82E7F5: 'sar eax, 1',
            0x82E7FE: 'cmp eax, ecx',
            0x82E800: 'jne 0x82e87a',
            0x82E802: 'cmp dword ptr [ebp - 0x20c4], 2',
            0x82E812: 'cmp edx, 2',
            0x82E81E: 'cmp eax, 7',
            0x82E82A: 'cmp dword ptr [ebp - 0x20c4], ecx',
            0x82E839: 'cmp edx, 7',
            0x82E83C: 'jne 0x82e87a',
            0x82E845: 'cmp eax, 0x14',
            0x82E84A: 'cmp dword ptr [ebp - 0x20c4], 4',
            0x82E853: 'cmp dword ptr [ebp - 0x20c4], 6',
            0x82E85A: 'jne 0x82e87a',
            0x82E863: 'cmp ecx, 0x15',
            0x82E868: 'cmp dword ptr [ebp - 0x20c4], 0',
            0x82E871: 'cmp dword ptr [ebp - 0x20c4], 3',
            0x82E878: 'je 0x82e8da',
            0x82E87A: 'movzx edx, word ptr [ebp - 0x20c0]',
            0x82E882: 'movzx eax, word ptr [ebp - 0x20b4]',
            0x82E890: 'call 0x837080',
            0x82E8AC: 'call 0xfe0cac',
            0x82E8B6: 'je 0x82e8da',
            0x82E8C7: 'lea eax, [edx + ecx + 0x108]',
            0x82E8D5: 'call 0x830090',
            0x8370C1: 'push 2',
            0x8370C3: 'lea ecx, [ebp + 8]',
            0x8370CE: 'call 0xfe0cc4',
            0x8370E5: 'push 2',
            0x8370E7: 'lea ecx, [ebp + 0xc]',
            0x8370F2: 'call 0xfe0cc4',
            0x8300B8: 'call 0xfe0da8',
            0x8300E4: 'push 0xf',
            0x8300F4: 'call 0xfe0cc4',
        },
    )
    witnesses(
        c,
        {
            590950: 'v105 = *((_DWORD *)sub_5A8980(v4, v11) + 172);',
            590953: 'i < 3',
            590965: '559',
            590969: '558',
            590973: '837080',
            590975: '!= 21',
            590976: '/ 2',
            590977: '<= 7',
            590978: '== 20',
            590979: '== 21',
            590981: '837080',
            590983: '830090',
            591463: '4005',
            594353: '6185',
        },
    )
    require(c.xrefs({0x837080})[0x837080] == [0x82E796, 0x82E890], 'Room position calls')
    sends(c, {0x837128: (6185, 4), 0x83012A: (4005, 15)})
    for local in range(5):
        for k in range(5):
            found, field, pc = combo_field(local, k)
            record('room-combo-fields', local, found, k, field, f'{pc:X}' if pc else None)
    lines = table('新值', '舊值 −1', '哪些舊值不送', '哪些舊值另送名字')
    for new in choices:
        yes = []
        no = []
        for old in range(-1, 7):
            reason, ids = change(old, new)
            record(
                'room-position-choice',
                old,
                new,
                reason,
                '82E796' if reason == 0 else '82E890' if ids else None,
                '82E8D5' if len(ids) == 2 else None,
                csv(ids),
            )
            if old != -1:
                (yes if ids else no).append(POSITIONS[old])
        lines.append(row(new, 6185, csv(no) or '–', csv(yes) or '–'))
    return [
        '## 舊職位也參與決策',
        '',
        '先以尾碼 k 找 S+264+72k 的名字。空名的舊值為 −1；有名取 `5A8980` 結果 R+688。找本機名卻只掃 **k=0…2**，預設 0。這一對格號先決定是否把新值存 S+2232 / +2236，再決定是否送件。',
        '',
        '- 本機 0 選 1、2 分別寫 +2232、+2236；本機 1 選 0、2 亦然；本機 2 選 0、1 亦然。選 3、4 不到這兩個寫點。',
        '- `82E796 / 82E890 → 837080 → 837128` 送 **6185**，兩個 short 是 k、新值。只有後一路還比名字長度，非空才經 `82E8D5 → 830090 → 83012A` 另送 **4005**（名字 15 B）。',
        *lines,
        '',
        '表取舊 0…6 皆有名字，職位縮寫依[位置圖](room-panel.md)旗關時的次序。例：新值 21，舊 0、3（C、PF）都不送，舊 5（PG）則送兩次。新值 8，舊 0…2 會進比較，舊 3…6 反而不送。只列客戶端決策，不替伺服端決定調位或移除。',
    ]


def report(c, sc, record, check):
    values, mapped = mapping(c, sc, record)
    document(
        'dropdown',
        '位置選單｜按鈕、回傳與舊職位',
        (
            combos(c, sc, record),
            loads(c, sc, record),
            mapped,
            choice(c, record, values),
        ),
        check,
    )
