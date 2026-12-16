"""Distinguish a v40 command from Loading's direct call on the same VSLobby object."""

from itertools import product

from client import BASE, instructions, require, row, table
from creation_ui import csv, witnesses
from lobby_ui import screen, sends
from room_entry import lookup, resource
from room_layers import BUILDERS, SLOTS, Request, plan
from room_probe import at, command_case, document, immediate, translated
from wire import SEND

TABLES = {
    'room-6031': 'screen handler command caseVA callVA writer copyVA sendVA Cline bytes value followReadVA',
    'room-handoff-requests': 'function condition map command key lookupPush taskLocal submitVA Cline',
    'room-handoff': 'path type4740 host1608 reread268 requests write160 comparedRoom roomWrite160',
}


def replay(state):
    """ReplayRoom.v40(0) rechecks the selector. Only this callback's submissions."""
    if state != 2:
        return ()
    return (
        Request('Interface', None),
        Request('Logic', 0),
        Request('Logic', 1),
        Request('Render', 1),
        Request('Interface', 5),
    )


def vs_after(room_type, host):
    """AAB260 on VSLobby. Compare with Room.plan, but do not inherit its branch for 16."""
    branch = [Request('Interface', None)]
    if host:
        branch.append(Request('Logic', 0))
    logic, ui = (2, 52) if room_type == 128 else (1, 5)
    return (*branch, Request('Render', 1), Request('Logic', logic), Request('Interface', ui)), 1


def writers(c, sc, record):
    screen(c, 62, 'VSLobby', {40: 0xA91D30})
    refs = c.xrefs({SEND, 0x8125D0, 0xAAE300, 0xAAB260})
    literal = b'\x68' + (6031).to_bytes(4, 'little')
    sites = [pc for pc in refs[SEND] if c.pe[pc - BASE - 5 : pc - BASE] == literal]
    require(sites == [0x6EA6E8, 0x812654, 0xAAE384], 'literal 6031 sites')
    sends(c, {pc: (6031, 4) for pc in sites})
    require(refs[0x8125D0] == [0x82DCF6] and refs[0xAAE300] == [0xA91E79], 'two callback writers')
    require(refs[0xAAB260] == [0x6EAECF, 0x6EB244], 'Loading.v50 direct calls')
    require(command_case(c, 1) == 0x82DCE5, 'Room.v40 case 1')
    for cmd, target in ((2, 0xA91E68), (3, 0xA91E7E)):
        i = c.u32(0xA92A48 + cmd) & 255
        require(c.u32(0xA929F4 + 4 * i) == target, 'VSLobby.v40 jump')
    witnesses(
        c,
        {
            450527: 'v72 = 1',
            450530: 'sub_C6E600(6031,',
            590732: 'case 1:',
            590734: 'sub_8125D0(1)',
            578640: 'v2 = Src',
            578641: 'sub_C6E600(6031,',
            873560: 'case 2:',
            873562: 'sub_AAE300(1)',
            873563: 'case 3:',
            873565: 'v73 = *a3',
            873567: 'v73 != 0',
            873573: 'T_MSG_MATCH_067',
            873575: 'sub_5E9920(',
            885915: 'v2 = Src',
            885916: 'sub_C6E600(6031,',
        },
    )
    instructions(
        c,
        {
            0x6EA66B: 'mov dword ptr [ebp - 0x4118], 1',
            0x6EA69F: 'push 4',
            0x6EA6A1: 'lea edx, [ebp - 0x4118]',
            0x6EA6AF: 'call 0xfe0cc4',
            0x82DCE5: 'mov dword ptr [ebp - 0x18], 1',
            0x82DCEC: 'mov ecx, dword ptr [ebp - 0x18]',
            0x82DCEF: 'push ecx',
            0x82DCF6: 'call 0x8125d0',
            0x812611: 'push 4',
            0x812613: 'lea ecx, [ebp + 8]',
            0x81261E: 'call 0xfe0cc4',
            0xA91D78: 'call 0x600990',
            0xA91D86: 'cmp dword ptr [ebp - 0x41e0], 0x3e7',
            0xA91D90: 'jg 0xa91dc3',
            0xA91DA2: 'cmp dword ptr [ebp - 0x41e0], 0x2d',
            0xA91DA9: 'ja 0xa929d7',
            0xA91DB5: 'movzx edx, byte ptr [ecx + 0xa92a48]',
            0xA91DBC: 'jmp dword ptr [edx*4 + 0xa929f4]',
            0xA91E68: 'mov dword ptr [ebp - 0x1c], 1',
            0xA91E6F: 'mov edx, dword ptr [ebp - 0x1c]',
            0xA91E72: 'push edx',
            0xA91E79: 'call 0xaae300',
            0xAAE341: 'push 4',
            0xAAE343: 'lea ecx, [ebp + 8]',
            0xAAE34E: 'call 0xfe0cc4',
            0xA91E7E: 'mov eax, dword ptr [ebp + 0xc]',
            0xA91E84: 'push 1',
            0xA91E8E: 'call 0xfe0cc4',
            0xA91E9F: 'movzx ecx, byte ptr [ebp - 0x21]',
            0xA91EA3: 'test ecx, ecx',
            0xA91EA5: 'je 0xa91eec',
            0xA91EE7: 'call 0x5e9920',
        },
    )
    lines = table('畫面', '所在函式', '命令', '分支', '呼寫者', '寫者', '複製 4 B', '送點', 'C 行')
    for name, fn, command, arm, call, writer, copy, send, line, follow in (
        ('Loading', '6E9BA0', None, '6EA66B', None, '6E9BA0', '6EA6AF', '6EA6E8', 450530, None),
        ('Room', '82DBC0', 1, '82DCE5', '82DCF6', '8125D0', '81261E', '812654', 578641, None),
        ('VSLobby', 'A91D30', 2, 'A91E68', 'A91E79', 'AAE300', 'AAE34E', 'AAE384', 885916, 'A91E8E'),
    ):
        require(c.fn(line) == c.fn_at(int(send, 16)) == int(writer, 16), f'{name}: 6031')
        record('room-6031', name, fn, command, arm, call, writer, copy, send, line, 4, 1, follow)
        lines.append(row(name, fn, command or '–', arm, call or '直接', writer, copy, send, line))
    key, line, label = translated(c, sc, 0xA91EB8)
    return [
        '## 同一個 6031，三個直接送點',
        '',
        '只列 `.text` 中在 `call C6E600` 前直接 `push 6031` 的位置。三處都是 **4 B，值 1**。Loading 一列是函式內的賦值點，後兩列用各自 v40 的分支入口。',
        *lines,
        '',
        '- 前兩列見 [Loading 首次工作](room-complete.md)：一條直接送，一條經 Room.v40(1)。第三列**不在那組 v40 目標**。',
        f'- VSLobby.v40(2) 呼完 `AAE300(1)`，下一條 `A91E7E` 正是命令 3 的入口，接著 `A91E8E` 讀 1 B。非零時 `A91EB8` 取 {key}（L{line}「{label}」）。從命令 3 進來不經剛才的送點。',
        '- [Loading.v40(2)](room-complete.md) 寫的是 D+249；不是把命令 2 再轉給 VSLobby。`6EAECF / 6EB244` 對工廠 62 呼的其實是 `AAB260`，不是 `A91D30`。',
    ]


def requests(c, record):
    screen(c, 80, 'ReplayRoom', {40: 0x7EBEE0})
    screen(c, 53, 'Room_AI', {40: 0x950BA0})
    witnesses(
        c,
        {
            725384: 'sub_600990(',
            725386: 'a2 <= 999',
            725390: 'case 1:',
            725427: 'default:',
            348843: 'case 302:',
            348854: 'case 1022:',
            348864: 'default:',
            562644: 'a2 != 0',
            562659: 'sub_A01000(',
            562660: 'result == 2',
            450681: 'sub_AAB260(v43)',
            450754: 'sub_AAB260((int)v40)',
            884760: 'Process_StartGame New',
            884778: '+ 1608) != 0',
            884784: 'vslobby failafter startGame',
            884788: '+ 4740) == 128',
            884798: '+ 160) = 1',
            884801: '11B69A8 != 0',
            884803: '+ 4830) == 0',
            884804: '+ 4760) != 0',
            884805: '+ 6744) != 0',
            884811: 'sub_A00C90(dword_11B5ED8, 1)',
            884813: 'sub_A01000(',
            884824: 'sub_A02D90(',
            884829: 'sub_A023C0(',
        },
    )
    instructions(
        c,
        {
            0x950BB9: 'call 0x600990',
            0x950BBE: 'mov eax, dword ptr [ebp + 8]',
            0x950BC4: 'cmp dword ptr [ebp - 0x30], 0x3e7',
            0x950BDA: 'mov ecx, dword ptr [ebp - 0x30]',
            0x950BDD: 'sub ecx, 1',
            0x950BE3: 'cmp dword ptr [ebp - 0x30], 6',
            0x950BE7: 'ja 0x950dfe',
            0x950DFE: 'mov esp, ebp',
            0x950E01: 'ret 0xc',
            0x6009A6: 'mov eax, dword ptr [ebp + 8]',
            0x6009AC: 'cmp dword ptr [ebp - 0x70], 0x2729',
            0x6009B3: 'jg 0x6009e1',
            0x6009C2: 'cmp dword ptr [ebp - 0x70], 0x12e',
            0x6009CF: 'cmp dword ptr [ebp - 0x70], 0x3fe',
            0x6009DC: 'jmp 0x600d2f',
            0x600D2F: 'mov ecx, dword ptr [ebp - 0x44]',
            0x7EBEEF: 'cmp dword ptr [ebp - 0x24], 0',
            0x7EBEF3: 'je 0x7ebf07',
            0x7EBF07: 'mov ecx, 0x11b5ed8',
            0x7EBF0C: 'call 0xa01000',
            0x7EBF11: 'cmp eax, 2',
            0x7EBF14: 'jne 0x7ec044',
            0x7EC044: 'jmp 0x7ec0a5',
            0x6EAECF: 'call 0xaab260',
            0x6EB244: 'call 0xaab260',
            0xAAB2A0: 'push 0x10b3a7c',
            0xAAB4D1: 'movzx edx, byte ptr [ecx + 0x648]',
            0xAAB4D8: 'test edx, edx',
            0xAAB4DA: 'je 0xaab4f0',
            0xAAB544: 'push 0x10b3a3c',
            0xAAB594: 'cmp dword ptr [ecx + 0x1284], 0x80',
            0xAAB59E: 'jne 0xaab5ca',
            0xAAB5C8: 'jmp 0xaab5f2',
            0xAAB5F8: 'mov byte ptr [eax + 0xa0], 1',
            0xAAB624: 'cmp dword ptr [0x11b69a8], 0',
            0xAAB62B: 'je 0xaab829',
            0xAAB65C: 'movzx edx, byte ptr [ecx + 0x12de]',
            0xAAB665: 'je 0xaab709',
            0xAAB696: 'mov edx, dword ptr [ecx + 0x1298]',
            0xAAB6A2: 'cmp dword ptr [ebp - 0xc8], 0',
            0xAAB6A9: 'jne 0xaab6fb',
            0xAAB6D6: 'mov dl, byte ptr [ecx + 0x1a58]',
            0xAAB6EB: 'jne 0xaab6fb',
            0xAAB6ED: 'push 1',
            0xAAB6F4: 'call 0xa00c90',
            0xAAB6FB: 'push 0',
            0xAAB702: 'call 0xa00c90',
            0xAAB709: 'push 0',
            0xAAB710: 'call 0xa00c90',
            0xAAB71A: 'call 0xa01000',
            0xAAB71F: 'cmp eax, 1',
            0xAAB722: 'jne 0xaab829',
            0xAAB753: 'mov dl, byte ptr [ecx + 0x1a58]',
            0xAAB768: 'jne 0xaab829',
            0xAAB7BC: 'mov edx, dword ptr [ecx + 0x1294]',
            0xAAB7CF: 'call 0xa02d90',
            0xAAB7E1: 'call 0x5a8b70',
            0xAAB7FB: 'call 0x5a8bc0',
            0xAAB822: 'call 0xa023c0',
        },
    )
    for push, call in ((0x6EAEB4, 0x6EAECF), (0x6EB171, 0x6EB244)):
        dest = resource(c, push, 62, 11)
        code, i = at(c, call)
        require(code[i - 1][1:] == ('mov', f'ecx, {dest}'), 'VSLobby receiver')
    tasks = {0x7EBEE0: resource(c, 0x7EBF36, 1, 9), 0xAAB260: resource(c, 0xAAB2E1, 1, 9)}
    resource(c, 0xAAB421, 4, 11)  # no corresponding submit here
    lines = table('函式', '條件', '取層', '提交', '呼叫', 'C 行')
    for cond, layer, key, push, site, line in (
        ('Q=2', 'Interface', None, None, 0x7EBFD9, 562670),
        ('Q=2', 'Logic', 0, 0x7EBFFA, 0x7EC015, 562673),
        ('Q=2', 'Logic', 1, 0x7EBF64, 0x7EC023, 562674),
        ('Q=2', 'Render', 1, 0x7EBF92, 0x7EC031, 562675),
        ('Q=2', 'Interface', 5, 0x7EBFC0, 0x7EC03F, 562676),
        ('共用', 'Interface', None, None, 0xAAB4C6, 884777),
        ('V+1608 非零', 'Logic', 0, 0xAAB321, 0xAAB4EB, 884779),
        ('共用', 'Render', 1, 0xAAB3A1, 0xAAB4FF, 884780),
        ('128', 'Logic', 2, 0xAAB4A1, 0xAAB5AF, 884790),
        ('128', 'Interface', 52, 0xAAB461, 0xAAB5C3, 884791),
        ('非 128', 'Logic', 1, 0xAAB361, 0xAAB5D9, 884795),
        ('非 128', 'Interface', 5, 0xAAB3E1, 0xAAB5ED, 884796),
    ):
        fn = c.fn_at(site)
        code, i = at(c, site)
        req = Request(layer, key)
        require(c.fn(line) == fn and layer + 'LayerCommand::' in c.lines[line], f'{site:X}: submission')
        require(code[i - 1][1:] == ('mov', f'ecx, {tasks[fn]}'), f'{site:X}: task')
        if push is None:
            require(
                immediate(c, site, BUILDERS[layer]) == 4 and immediate(c, site, BUILDERS[layer], 2) == 0,
                'clear UI',
            )
        else:
            lookup(c, push, key, site, 1, slot=SLOTS[layer], queue=BUILDERS[layer])
        pc = f'{push:X}' if push else ''
        record(
            'room-handoff-requests', f'{fn:X}', cond, layer, req.command, key, pc, tasks[fn], f'{site:X}', line
        )
        lines.append(row(f'{fn:X}', cond, pc or '–', str(req), f'{site:X}', line))
    return [
        '## 同樣交命令 0，兩個收件者',
        '',
        '1. Room_AI `950BA0` 先呼 `600990`，命令 0 在共用處走 `6009DC`。回到本類，`950BDD` 減 1，無號比較後 `950BE7` 跳到返回，不進 1…7 跳表。這不排除 **Loading 自己**後續的命令。',
        '2. ReplayRoom `7EBEE0` 收 0 在 `7EBF0C` **再取 Q**，仍是 2 才有下表前五列。這裡直接提 Logic 0，沒有 Room 的 S+1644 判斷。',
        '3. 以下另列兩個 Loading.v50 分支呼叫的 `AAB260`。V 表示 VSLobby。`AAB421` 有取 UI 4 的指令，不在這段的提交列。縮寫與[實際處理序](room-layers.md)相同。',
        *lines,
    ]


def compare(record):
    lines = table('路徑', '4740', 'V+1608', '再讀 Q', '本段提交', '寫 +160', '對照 Room 提交', 'Room 寫 +160')

    def add(path, t, host, q, batch=(), write=None, other=(), old=None):
        fields = path, t, host, q, csv(batch), write, csv(other), old
        record('room-handoff', *fields)
        lines.append(row(*('–' if x in (None, '') else x for x in fields)))

    add('53.v40(0)', None, None, None)
    for q in (0, 2):
        add('80.v40(0)', None, None, q, replay(q))
    for t, h in product((0, 16, 64, 128), (0, 1)):
        add('AAB260', t, h, None, *vs_after(t, h), *plan(t, h))
    return [
        '## 交到 62 是否就是顯示 62',
        '',
        '不是。取 [Loading 返回分支](room-complete.md) `to62` 或 `fail62`，`AAB260` 內仍是另一套提交。右兩欄只將同一組數字帶入 Room 開局零分支（以 h 代入 S+1644），不是連續執行，兩個物件的旗也沒有當成同址。',
        *lines,
        '',
        '- 例如房型 16 代入 `AAB260` 會取 L1/I5 並寫 V+160，代入 `818590` 則是 L3/I60、未經 S+160 寫點。房型 64 也不要與 Loading 本身 `queue62` 那組 L4/I62 混用。',
        '- `AAB624` 若 11B69A8 非零，以 I+4830 非零、I+4760=0、I+6744=0 決定是否寫 Q=1，否則寫 0。這裡沒有 [Room 的 M≠5 條件](room-transition.md)。再讀 Q=1 且 I+6744=0 才有 `AAB7CF` 和按名單呼 `AAB822` 的路。',
        '- 只算這些方法的直接命令。未把取資源當成啟動、未假定命令能入列，也不由日誌中的 fail 判斷實際連線。',
    ]


def report(c, sc, record, check):
    document(
        'handoff',
        '載入交接｜三處 6031、命令 0 與另兩套切層',
        [writers(c, sc, record), requests(c, record), compare(record)],
        check,
    )
