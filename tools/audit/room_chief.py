"""Room right-click, PopupSelect type 3, chief request and separate Popup confirmation path."""

from itertools import product

from client import instructions, require, row, table
from creation_ui import witnesses
from lobby_ui import panel, screen, sends
from room_probe import FREE, MAIN, at, command_case, dispatch, document, translated
from ui_calls import GROUP, literal, panel_at
from ui_registry import registry

MENU = 'ui_pop_select/ui_popup_selectroom.bml'
ATLAS = 'ui_pop_select/etc_ballon02.png'
TABLES = {
    'room-zones': 'source child cell rect frame waitFlag',
    'room-right-click': 'mode chief other busy role1272 menu1271 banish giveChief',
    'room-menu': 'source child id label normal compareVA Cline valueVA arg commandVA callbackVA roomCase targetVA idOut sendVA',
    'room-notices': 'function keyVA key textLine text',
    'room-chief': 'direction id scope function callVA bytes copies rule',
    'room-confirm': 'flag6974 target command arg0 arg1 displayTarget displayCommand display0 display1',
    'room-dismiss': 'self mode write1893 callVA id body',
}


def permission(mode, chief, other, busy, role):
    """Only reached for a matched actor with R+710=0 and a clear per-cell wait flag."""
    allow = not busy and mode in (0, 1, 5) and chief != 0 and other
    return int(allow), int(allow), int(allow and role != 2)


def zones(c, sc, record):
    screen(c, 3, 'Room', {53: 0x8102F0, 40: 0x82DBC0})
    p = registry(c)[29]
    require([c.u32(p.vt + 4 * v) for v in (10, 40, 41)] == [0x893A60, 0x893360, 0x890E20], 'PopupSelect slots')
    require(c.u32(0x8118D4 + 4 * 4) == 0x810509, 'Room WM_RBUTTONDOWN')
    instructions(
        c,
        {
            0x810368: 'sub ecx, 0x200',
            0x810387: 'jmp dword ptr [edx*4 + 0x8118d4]',
            0x81054F: 'call 0xc3ab10',
            0x810557: 'shr edx, 0x10',
            0x81055A: 'and edx, 0xffff',
            0x810575: 'mov ecx, dword ptr [ebp + 0x14]',
            0x810578: 'and ecx, 0xffff',
            0x810599: 'call 0x82f9b0',
            0x82FA14: 'cmp dword ptr [ebp - 0x1c], 0xa',
            0x82FA2A: 'push 0x10a0804',
            0x82FA35: 'call 0xc3b7f0',
            0x82FA62: 'cmp dword ptr [edx + 0x4cc], 5',
            0x82FA6B: 'cmp dword ptr [ebp - 0x1c], 5',
            0x82FA80: 'call 0xc41690',
            0x82FAE7: 'call 0xc41690',
            0x82FB45: 'cmp ecx, dword ptr [ebp + 8]',
            0x82FB48: 'jge 0x82fb66',
            0x82FB4D: 'cmp edx, dword ptr [ebp + 8]',
            0x82FB50: 'jle 0x82fb66',
            0x82FB55: 'cmp eax, dword ptr [ebp + 0xc]',
            0x82FB58: 'jle 0x82fb66',
            0x82FB5D: 'cmp ecx, dword ptr [ebp + 0xc]',
            0x82FB60: 'jge 0x82fb66',
            0x82FB7E: 'mov ecx, dword ptr [ecx + eax + 0x118]',
            0x82FB85: 'call 0xb93310',
            0x82FB97: 'call 0x5a8b70',
            0x82FBA8: 'call 0x5a8bc0',
            0x82FBC3: 'cmp edx, dword ptr [ecx + 0x2d0]',
            0x82FBD2: 'movsx ecx, word ptr [eax + 0x2c6]',
            0x82FBDD: 'jmp 0x830072',
            0x82FBEE: 'movzx ecx, byte ptr [eax + edx + 0x14c]',
            0x82FBFA: 'jmp 0x830072',
            0x82FC24: 'push 1',
            0x82FC37: 'call eax',
            0x82FC64: 'push 0x1d',
            0x82FC74: 'mov eax, dword ptr [edx + 0x2c]',
            0x82FC77: 'call eax',
            0x82FC86: 'push 1',
            0x82FC8E: 'call 0x596190',
            0x82FC99: 'mov dword ptr [edx + 0xc0], 3',
            0x82FCCB: 'call 0x5b73d0',
            0x82FCFE: 'call 0x5b7900',
            0x82FD4C: 'cmp eax, 2',
            0x82FD57: 'mov dword ptr [ecx + 0x4f8], 2',
            0x82FE63: 'call 0xfe0dc6',
            0x82FEC4: 'call 0xfe0cc4',
            0x82FEE8: 'call 0xfe0cc4',
            0x82FF15: 'push 3',
            0x82FF25: 'mov edx, dword ptr [eax + 0xa0]',
            0x82FF2B: 'call edx',
            0x82FF30: 'add eax, 1',
            0x82FF3A: 'call 0x896540',
            0x82FF3F: 'push 0',
            0x82FF47: 'call 0x896520',
            0x82FF52: 'movzx edx, byte ptr [ecx + 0xbd]',
            0x82FF59: 'cmp edx, 1',
            0x82FF64: 'movzx ecx, byte ptr [eax + 0xbc]',
            0x82FF6B: 'cmp ecx, 1',
            0x82FF6E: 'jne 0x82ffd8',
            0x82FF78: 'call 0x834880',
            0x82FFBA: 'call 0xfe0dc6',
            0x82FFC6: 'push 0',
            0x82FFCE: 'call 0x896520',
            0x82FFDE: 'cmp dword ptr [edx + 0x4cc], 1',
            0x82FFED: 'cmp dword ptr [eax + 0x4cc], 0',
            0x82FFFC: 'cmp dword ptr [ecx + 0x4cc], 5',
            0x830003: 'jne 0x830068',
            0x83000D: 'call 0x834880',
            0x830012: 'test eax, eax',
            0x830048: 'add ecx, 0xfd9',
            0x83004F: 'call 0xfe0dc6',
            0x830059: 'je 0x830068',
            0x83005B: 'push 1',
            0x830063: 'call 0x896520',
            0x8934A1: 'cmp dword ptr [ebp + 8], 3',
            0x8934B9: 'add ecx, 0xcc',
            0x8934C0: 'call 0xfe0cc4',
            0x8934DD: 'add ecx, 0xd0',
            0x8934E4: 'call 0xfe0cc4',
            0x89652D: 'mov byte ptr [eax + 0x4f7], cl',
            0x89654E: 'add ecx, 0x4e8',
            0x896555: 'call 0xfe0da8',
            0x890EC1: 'mov edx, dword ptr [ecx + 0xc0]',
            0x890EE0: 'movzx ecx, byte ptr [eax + 0x893308]',
            0x890EE7: 'jmp dword ptr [ecx*4 + 0x8932e0]',
            0x891B54: 'movzx edx, byte ptr [ecx + 0x4f7]',
            0x891B5D: 'jne 0x891bba',
            0x891B75: 'push 0',
            0x891BA0: 'push 0',
            0x891BD0: 'push 1',
            0x891BEB: 'cmp dword ptr [ecx + 0x4f8], 2',
            0x891C0A: 'push 1',
            0x891C37: 'push 0',
        },
    )
    witnesses(
        c,
        {
            578240: 'case 0x204u:',
            578244: '82F9B0',
            591312: 'vartexgroup_selectzone',
            591344: '< Src',
            591347: '< a3',
            591356: '180',
            591359: '355',
            591362: '332',
            591367: ', 29)',
            591369: '= 3',
            591424: '896540',
            591426: '189',
            591435: '834880',
            591439: '896520',
            635537: '1271',
            635541: '1272',
        },
    )
    require((c.u32(0x893308 + 3) & 255) == 3 and c.u32(0x8932E0 + 12) == 0x8910CE, 'menu type 3')
    require(panel_at(c, 0x890E20, 0x891161, GROUP) == MENU, 'Room popup file')
    for path, n in ((MAIN, 10), (FREE, 6)):
        g = panel(sc, path)['vartexgroup_selectzone']
        require(len(g.targets) == n, path)
        for k, (_, rect) in enumerate(g.targets):
            record('room-zones', path, g.index, k, rect, 280 + 72 * k, 332 + 72 * k)
    lines = table('M', '本機 chief', '異名', '忙', 'P+1272', 'P+1271', '驅逐 v8', '給權 v8')
    for m, chief, other, busy, role in product((0, 1, 2, 4, 5), (0, 1, 2), (0, 1), (0, 1), (0, 2)):
        values = (m, chief, other, busy, role, *permission(m, chief, other, busy, role))
        record('room-right-click', *values)
        if (
            (other and not busy and not role and chief == 1)
            or (m == 0 and chief == 2 and other + busy + role in (0, 1, 3) and not busy)
            or (m, chief, other, busy, role) == (0, 1, 1, 1, 0)
        ):
            lines.append(row(*values))
    return [
        '## 右鍵先比角色指標，再看名字',
        '',
        'v53 `8102F0` 的 `0x204` 在 `C3AB10` 後呼 `82F9B0(x,y)`。先看 `vartexgroup_selectzone` 子件當時的四界，**不含邊界**。`room-zones.tsv` 是定義矩形，不代替執行時矩形。',
        '',
        '1. `[S+280+72k] → B93310` 取角色，遍歷名單比 R+720。命中時若 R+710（short）或 S+332+72k（byte）非零，直接返回。後者另見[等待](room-wait.md)。',
        '2. 取工廠 29（P），`82FC8E` 提畫面命令 1，寫 P+192=3；與[大廳](lobby-selection.md)同工廠而非同一套內容。P.v40 命令 3 收兩座標；`896540` 另複製 R+1 的名字到 P+1256。',
        '3. `896520` 先清 P+1271；「忙」指 S+188 或 +189 **等於 1**。不忙、M=0/1/5、本機 chief 非零、名字不同才見寫 1。P+1272 另有 `5B73D0 / 5B7900` 等分支，例如 `82FD57` 寫 2。',
        *lines,
        '',
        '後兩欄是 P.v41 載入 `ui_popup_selectroom.bml` 後的 v8 引數。P+1272=2 可以只擋給權。以下按鈕處理和 Room 收到本機命令時還有別的判斷。',
    ]


def notices(c, sc, record):
    lines = table('函式', '取鍵 VA', '鍵', '文字行', '文字')
    for pc in (0x895A4F, 0x82DE2B, 0x83BE8A, 0x830768):
        values = (f'{c.fn_at(pc):X}', f'{pc:X}', *translated(c, sc, pc))
        record('room-notices', *values)
        lines.append(row(*values))
    return lines


def actions(c, sc, record):
    require(c.u32(0x8964D0 + 12) == 0x8951E4 and command_case(c, 2) == 0x82DD12, 'popup 3 to Room 2')
    instructions(
        c,
        {
            0x893C3F: 'push 3',
            0x893C4F: 'mov eax, dword ptr [edx + 0x2c]',
            0x893C52: 'call eax',
            0x893C54: 'mov dword ptr [ebp - 0x18], eax',
            0x893C5D: 'mov edx, dword ptr [ecx + 0xc0]',
            0x893C7C: 'jmp dword ptr [eax*4 + 0x8964d0]',
            0x89532E: 'push 4',
            0x89533E: 'call 0xfe0cc4',
            0x895355: 'push 0xf',
            0x89535D: 'add eax, 0x4e8',
            0x89536A: 'call 0xfe0cc4',
            0x895399: 'mov eax, dword ptr [ebp - 0x18]',
            0x8953A1: 'mov eax, dword ptr [edx + 0xa0]',
            0x8953DD: 'push 4',
            0x8953ED: 'call 0xfe0cc4',
            0x895404: 'push 0xf',
            0x89540C: 'add eax, 0x4e8',
            0x895419: 'call 0xfe0cc4',
            0x895448: 'mov eax, dword ptr [ebp - 0x18]',
            0x895450: 'mov eax, dword ptr [edx + 0xa0]',
            0x895A2B: 'mov eax, dword ptr [ecx + 0xf30]',
            0x895A32: 'mov ecx, 0x64',
            0x895A37: 'idiv ecx',
            0x895A39: 'cmp edx, 2',
            0x895A3C: 'jne 0x895a88',
            0x895A7E: 'call 0x5e9920',
            0x895A9E: 'push 4',
            0x895AAE: 'call 0xfe0cc4',
            0x895AC5: 'push 0xf',
            0x895ACD: 'add ecx, 0x4e8',
            0x895ADB: 'call 0xfe0cc4',
            0x895B0A: 'mov ecx, dword ptr [ebp - 0x18]',
            0x895B12: 'mov eax, dword ptr [edx + 0xa0]',
            0x82DD18: 'push 4',
            0x82DD22: 'call 0xfe0cc4',
            0x82DD33: 'push 0xf',
            0x82DD3D: 'call 0xfe0cc4',
            0x82DD4E: 'cmp dword ptr [ebp - 0x20], 1',
            0x82DD58: 'push 0x11b13f0',
            0x82DD65: 'push 1',
            0x82DD6D: 'call 0x836260',
            0x82DD77: 'cmp dword ptr [ebp - 0x20], 4',
            0x82DD89: 'call 0x834880',
            0x82DD90: 'jle 0x82de73',
            0x82DDC5: 'add edx, 0xfd9',
            0x82DDCC: 'call 0xfe0dc6',
            0x82DDD6: 'je 0x82de73',
            0x82DE07: 'mov eax, dword ptr [ecx + 0xf30]',
            0x82DE0E: 'mov ecx, 0x64',
            0x82DE13: 'idiv ecx',
            0x82DE15: 'cmp edx, 2',
            0x82DE18: 'jne 0x82de64',
            0x82DE5A: 'call 0x5e9920',
            0x82DE6E: 'call 0x830090',
            0x82DE75: 'cmp dword ptr [ebp - 0x20], 5',
            0x82DE83: 'call 0x834880',
            0x82DE8A: 'jle 0x82dedd',
            0x82DEBB: 'add edx, 0xfd9',
            0x82DEC2: 'call 0xfe0dc6',
            0x82DECC: 'je 0x82dedd',
            0x82DED8: 'call 0x83bcf0',
            0x83BD3A: 'call 0xfe0da8',
            0x83BD66: 'push 0xf',
            0x83BD76: 'call 0xfe0cc4',
        },
    )
    witnesses(
        c,
        {
            636313: ', 3)',
            636401: '3u:',
            636522: '= 5',
            590739: 'case 2:',
            590743: '0xFu',
            590775: '> 0',
            590779: '83BCF0',
            596326: '6131',
        },
    )
    require(c.xrefs({0x83BCF0})[0x83BCF0] == [0x82DED8], 'chief sender')
    require(
        sc.digests[MENU] == 'b860903b78705bd756e2d46a8270d92f979fa4d597a45dd351c7a20880a19100'
        and sc.digests[ATLAS] == 'dd6599291152be2fee7dc25fe6c370252ffd72db8bc73ad893fdb431d0a55a0e',
        'room popup art',
    )
    w = panel(sc, MENU)
    lines = table('子項', 'ID', '圖中文字', '比按鈕', '首值', '呼 Room.v40', 'Room 內呼叫', '送 ID')
    # In the PE the whisper literal occurs in several switch arms. Use the comparison inside *this* arm.
    for name, label, compare, line, store, value, cmd, callback, pc, op, tx in (
        ('button_whisper', '悄悄話', 0x895308, 636415, 0x895318, 1, 0x895397, 0x8953A7, 0x82DD6D, None, None),
        (
            'button_give_chief',
            '給予室長權限',
            0x8959F0,
            636508,
            0x895A88,
            5,
            0x895B08,
            0x895B18,
            0x82DED8,
            6131,
            0x83BDAC,
        ),
        ('button_banish', '驅逐', 0x8953B7, 636423, 0x8953C7, 4, 0x895446, 0x895456, 0x82DE6E, 4005, 0x83012A),
    ):
        code, j = at(c, compare)
        require(0x8951E4 < compare < 0x895C1F and literal(c, code[j - 3][2]) == name, name)
        instructions(
            c,
            {
                compare: 'call 0xfe0dc6',
                store: f'mov dword ptr [ebp - {0x3224C if value == 5 else 0x201D4:#x}], {value}',
                cmd: 'push 2',
                callback: 'call eax',
            },
        )
        witnesses(c, {line: name})
        item = w[name]
        part, path, rect = item.sources[0]
        require(part == 'source/normal' and path[2:].lower() == ATLAS, name)
        record(
            'room-menu',
            MENU,
            item.index,
            name,
            label,
            rect,
            f'{compare:X}',
            line,
            f'{store:X}',
            value,
            f'{cmd:X}',
            f'{callback:X}',
            '82DD12',
            f'{pc:X}',
            op,
            f'{tx:X}' if tx else None,
        )
        lines.append(row(item.index, name, label, f'{compare:X}', value, f'{callback:X}', f'{pc:X}', op or '–'))
    return [
        '## 工廠 29 的 case 3 → Room 命令 2',
        '',
        '`893A60` 另取工廠 3（`893C52`）。以 **P+192=3 的分支**找按鈕，不以同名比較的出現次序配 C。都以一個 DWORD 加 P+1256 的 15 B 名字回呼。',
        *lines,
        '',
        '悄悄話另呼 `836260(1)`。後兩個動作都在 Room 比 `834880(0)>0` 和異名。`I+3888 % 100 == 2` 的提示，給權在 P 按鈕裡判斷，驅逐在 Room 裡判斷。`4005` 另見[位置條件](room-dropdown.md)。',
        *notices(c, sc, record),
    ]


def handoff(c, routes, record):
    screen(c, 19, 'Popup', {10: 0x7856A0, 41: 0x783950})
    screen(c, 1, 'Channel', {41: 0x6125F0})
    require(command_case(c, 26) == 0x82EA7F, 'Room callback 26')
    instructions(
        c,
        {
            0x83BDFF: 'push 0xf',
            0x83BE08: 'add edx, 0x6a7',
            0x83BE3C: 'push 1',
            0x83BE6A: 'push 0x13',
            0x83BE77: 'call eax',
            0x83BEAB: 'call 0x784ff0',
            0x83BEB0: 'push 1',
            0x83BEB2: 'push 4',
            0x83BEB7: 'call 0x784eb0',
            0x83BEBC: 'push 0',
            0x83BEBE: 'push 0',
            0x83BEC0: 'push 0x1a',
            0x83BEC9: 'call 0x7855f0',
            0x83BED1: 'call 0x788350',
            0x83BEDA: 'push 1',
            0x83BEDF: 'call 0x596190',
            0x7855F7: 'cmp dword ptr [0x11b6974], 0',
            0x785606: 'mov dword ptr [eax + 0x238], ecx',
            0x785612: 'mov dword ptr [edx + 0x23c], eax',
            0x78561E: 'mov dword ptr [ecx + 0x240], edx',
            0x78562A: 'mov dword ptr [eax + 0x244], ecx',
            0x785638: 'mov dword ptr [edx + 0x2f0], eax',
            0x785644: 'mov dword ptr [ecx + 0x2f4], edx',
            0x785650: 'mov dword ptr [eax + 0x2f8], ecx',
            0x78565C: 'mov dword ptr [edx + 0x2fc], eax',
            0x78835C: 'cmp dword ptr [eax + 0x260], 0',
            0x788368: 'add ecx, 0xdc',
            0x788372: 'add ecx, 0xc4',
            0x788378: 'call 0x78ca70',
            0x788386: 'call 0x782360',
            0x7839C1: 'cmp dword ptr [0x11b6974], 0',
            0x7839D4: 'cmp dword ptr [edx + 0x260], 0',
            0x783A5E: 'cmp dword ptr [ecx + 0x25c], 0',
            0x783A6D: 'mov eax, dword ptr [edx + 0xd4]',
            0x783A88: 'call 0x783150',
            0x7831B4: 'call 0x78ccf0',
            0x783221: 'call 0x7835b0',
            0x7835EB: 'mov eax, dword ptr [edx + 4]',
            0x7835EE: 'mov dword ptr [ecx + 0x268], eax',
            0x7837CF: 'mov eax, dword ptr [edx + 0x15c]',
            0x7837D5: 'mov dword ptr [ecx + 0x2f0], eax',
            0x7837E1: 'mov eax, dword ptr [edx + 0x160]',
            0x7837E7: 'mov dword ptr [ecx + 0x2f4], eax',
            0x7837F3: 'mov eax, dword ptr [edx + 0x168]',
            0x7837F9: 'mov dword ptr [ecx + 0x2fc], eax',
            0x783805: 'mov eax, dword ptr [edx + 0x164]',
            0x78380B: 'mov dword ptr [ecx + 0x2f8], eax',
            0x785713: 'cmp dword ptr [ecx + 0x268], 0x2a',
            0x78571A: 'jne 0x7857ff',
            0x7857FF: 'push 0x107a424',
            0x785808: 'call 0xfe0dc6',
            0x78582D: 'mov byte ptr [ebp - 5], 1',
            0x7859F3: 'push 0x107cd58',
            0x7859FC: 'call 0xfe0dc6',
            0x785A0C: 'mov byte ptr [ebp - 5], 0',
            0x785AD3: 'push 0x108eddc',
            0x785ADC: 'call 0xfe0dc6',
            0x785AF2: 'cmp dword ptr [ecx + 0x268], 2',
            0x785B01: 'cmp dword ptr [edx + 0x268], 0x10',
            0x785B10: 'cmp dword ptr [eax + 0x268], 0x27',
            0x785B19: 'mov byte ptr [ebp - 5], 1',
            0x785B1F: 'mov byte ptr [ebp - 5], 0',
            0x78794A: 'cmp dword ptr [edx + 0x2f0], 0',
            0x787963: 'push 1',
            0x787965: 'lea ecx, [ebp - 5]',
            0x787970: 'call 0xfe0cc4',
            0x787987: 'push 4',
            0x78798F: 'add ecx, 0x2f8',
            0x78799D: 'call 0xfe0cc4',
            0x7879B4: 'push 4',
            0x7879BC: 'add ecx, 0x2fc',
            0x7879CA: 'call 0xfe0cc4',
            0x7879FD: 'mov edx, dword ptr [ecx + 0x2f4]',
            0x787A0A: 'mov ecx, dword ptr [eax + 0x2f0]',
            0x787A20: 'mov eax, dword ptr [edx + 0xa0]',
            0x787A26: 'call eax',
            0x82EA8F: 'push 1',
            0x82EA9F: 'call 0xfe0cc4',
            0x82EAB6: 'push 4',
            0x82EAC6: 'call 0xfe0cc4',
            0x82EADD: 'push 4',
            0x82EAED: 'call 0xfe0cc4',
            0x82EB04: 'movzx ecx, byte ptr [ebp - 0x40ed]',
            0x82EB0D: 'je 0x82ebcb',
            0x82EB3D: 'push 0xf',
            0x82EB45: 'add eax, 0x6a7',
            0x82EB52: 'call 0xfe0cc4',
            0x82EB86: 'push 0x17f5',
            0x612AC0: 'call 0x61e480',
        },
    )
    witnesses(
        c,
        {
            596351: '1703',
            596363: '4, 1',
            596364: '26, 0, 0',
            517472: '11B6974',
            518516: '78CA70',
            516802: '604',
            516635: '7835B0',
            516750: '348',
            517710: 'button_ok',
            517741: 'button_cancel',
            517757: '39',
            518241: '188',
            518249: '160',
            591122: '26:',
            591131: 'v95',
            591136: '1703',
            591138: '6133',
            357270: '61E480',
            362025: '6134',
        },
    )
    require(c.xrefs({0x61E480})[0x61E480] == [0x612AC0], 'Channel 6134')
    require(all(r.op != 6134 for r in routes if r.scope == 'Room'), '6134 not a Room receive in this inventory')
    sends(c, {0x83BDAC: (6131, 15), 0x82EB8B: (6133, 15), 0x61E4E0: (6134, 0), 0x83012A: (4005, 15)})
    via, sites = dispatch(c, routes, 6132, 0x83BDF0, (15,))
    kicked, reads = dispatch(c, routes, 4006, 0x8306A0, (15, 15))
    lines = table('方向', 'ID', '畫面', '函式', '送或分派', 'B', '證據')
    for direction, op, scope, fn, pc, n, copies, note in (
        ('送', 6131, 'Room', 0x83BCF0, 0x83BDAC, 15, (0x83BD76,), '命令 2 首值 5 的目標名字'),
        ('收', 6132, 'Room', 0x83BDF0, via, 15, sites, '存 S+1703；工廠 19 提問'),
        ('送', 6133, 'Room', 0x82DBC0, 0x82EB8B, 15, (0x82EB52,), '命令 26 首 byte 非零，取 S+1703'),
        ('送', 6134, 'Channel', 0x61E480, 0x61E4E0, 0, (), '612AC0，空本文'),
        ('送', 4005, 'Room', 0x830090, 0x83012A, 15, (0x8300F4,), '命令 2 首值 4 或命令 20 條件分支'),
        ('收', 4006, 'Room', 0x8306A0, kicked, 30, reads, '取第二段比 I+4057'),
    ):
        values = direction, op, scope, f'{fn:X}', f'{pc:X}', n
        record('room-chief', *values, ','.join(f'{v:X}' for v in copies), note)
        lines.append(row(*values, note))
    record('room-confirm', 0, 752, 756, 760, 764, 752, 756, 760, 764)
    record('room-confirm', 1, 568, 572, 576, 580, 752, 756, 760, 764)
    return [
        '## 6134 不在這條 Room 回覆鏈上',
        '',
        '送與收各自核對，不按相鄰數字配對。',
        *lines,
        '',
        '1. `83BDF0` 對工廠 19 呼 `784EB0(4,1)`、`7855F0(S,26,0,0)`、`788350()` 再提命令 1。兩個 15 B 名字來源不同，未假定相同。',
        '2. `11B6974` 關時回呼欄在 Popup+752/756/760/764；開時先寫 +568/572/576/580。`788350` 看 +608，`783950` 看 +604、+212；若經 `783150 → 7835B0` 取到該筆，記錄 +348/352/356/360 才能對回顯示欄。不能假定佇列隨到隨開。',
        '3. 在 Popup+616=4、回呼對象仍為 S 的一般路徑，`7856A0` 的 OK 寫 1，取消寫 0，關閉只在類型 2、16、39 寫 1。`787A26` 傳 1+4+4 B。Room 三欄都讀，首 byte 為零就跳過 `82EB8B`。',
        '4. 這些按鈕及送點沒有直接把 R+736 改為 1。房內名單改值另查 [6017](room-roster.md)。這版可見的 6134 是 **Channel 的送點**，不是 Room 的成功回覆。',
    ]


def dismissal(c, record):
    instructions(
        c,
        {
            0x8306E1: 'call 0xfe0cc4',
            0x8306FC: 'call 0xfe0cc4',
            0x830736: 'add edx, 0xfd9',
            0x83073D: 'call 0xfe0dc6',
            0x830747: 'je 0x8307f6',
            0x83075C: 'lea eax, [ebp - 0x24]',
            0x8307A6: 'call 0xc3b7f0',
            0x8307CF: 'call 0xc538e0',
            0x8307FC: 'mov byte ptr [ecx + 0x765], 1',
            0x830809: 'cmp dword ptr [edx + 0x4cc], 0',
            0x830818: 'cmp dword ptr [eax + 0x4cc], 5',
            0x830827: 'call 0x8123d0',
            0x830834: 'cmp dword ptr [ecx + 0x4cc], 1',
            0x830843: 'call 0x8124f0',
            0x8123F7: 'mov dword ptr [ebp - 0x201c], 0',
            0x812407: 'cmp dword ptr [eax + 0x4cc], 5',
            0x812410: 'mov dword ptr [ebp - 0x201c], 1',
            0x81243E: 'push 4',
            0x81244E: 'call 0xfe0cc4',
            0x812465: 'push 4',
            0x812475: 'call 0xfe0cc4',
            0x81250D: 'mov dword ptr [ebp - 0x2014], 0',
            0x81253B: 'push 4',
            0x81254B: 'call 0xfe0cc4',
        },
    )
    witnesses(
        c,
        {
            591634: 'Str2',
            591637: '4057',
            591639: '1893',
            591643: '8124F0',
            591647: '8123D0',
            578596: '== 5',
            578600: '= 0',
            578620: '= 0',
        },
    )
    sends(c, {0x8124AB: (4001, 8), 0x812581: (8007, 4)})
    for local, m in product((0, 1), (0, 1, 2, 4, 5)):
        args = (None, None, None)
        if local and m in (0, 5):
            args = ('830827', 4001, f'{int(m == 5)},0')
        if local and m == 1:
            args = ('830843', 8007, '0')
        record('room-dismiss', local, m, 1 if local else None, *args)
    return [
        '## 4006 比的是後 15 B',
        '',
        '異名時 `8307CF` 交 `textscroll_chat`。同名時寫 S+1893=1，M=0 或 5 呼 `8123D0` 送 4001，兩 DWORD 分別是 `(M==5)` 和 0；M=1 呼 `8124F0` 送 8007，一 DWORD 零。不能把這段視為 4005 已移除節點，更不是用名稱判定服務端授權。',
    ]


def report(c, sc, routes, record, check):
    document(
        'chief',
        '房內右鍵｜室長權限、確認與驅逐',
        (
            zones(c, sc, record),
            actions(c, sc, record),
            handoff(c, routes, record),
            dismissal(c, record),
        ),
        check,
    )
