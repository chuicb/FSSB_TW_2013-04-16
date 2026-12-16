"""Loading.v50: setup, local completion callbacks, and removal are not a single success/failure branch."""

from itertools import product

from client import instructions, require, row, table
from creation_ui import csv, witnesses
from lobby_ui import screen, sends
from room_entry import lookup, resource
from room_layers import BUILDERS, SLOTS, plan
from room_probe import at, command_case, document, translated

TABLES = {
    'room-loading-phases': 'roomType logic lookupLogic logicCall logicFunction renderCall interface lookupUI uiCall uiFunction exitLogic exitRender exitUI',
    'room-loading-checks': 'before248 afterLogic249 afterRender249 enterHelper render interface progress100 notify after248',
    'room-notify': 'type4740 group5708 state268 field6744 target v40 command callVA send6031 value queue',
    'room-loading-end': 'field7280 byte249 group5708 type4740 byte250 path callVA write7280 write249 queue id',
    'room-loading-remove': 'before hits call42 after top54',
}


def checked(before, after_logic, after_render):
    """Keep the two reads of +249 independent. Flags mean reachability within the selected projection."""
    start = int(not before)
    render = int(start and not after_logic)
    ui = int(render and not after_render)
    return start, render, ui, ui, ui, 1 if start else before


def notify(kind, group, state):
    """Branch in 6E9BA0 after D.v40(1). None is a *direct* 6031, not an absent call."""
    if group == 2 and kind != 64:
        return None, None, 0x6EA6E8
    if kind in (0, 128):
        return (80, 0, 0x6EA7C6) if state == 2 else (3, 1, 0x6EA836)
    if kind == 16:
        return 3, 1, 0x6EA8B2
    return 53, 0, 0x6EA922


def more(kind, observer, later):
    if observer:
        return 'B0B0A0'
    if kind & 0x2F and later != 128:
        return 'I×,L0,L2,R1,I52'
    return ''


def end(field, flag, group, kind, extra):
    """v50 after the optional helper. Assume I+7280 does not change between its two reads."""
    if field:
        return 'to62', 0x6EAECF, None, None, '', None
    if flag == 1:
        if group == 2:
            return 'fail62', 0x6EB244, 1, None, '', None
        return 'remove', 0x6EB4A0, None, 0, 'I−4', None
    if kind == 64:
        return 'queue62', 0x6EB622, None, None, 'I×,I62,L4,R1', 9210 if group == 2 and extra else None
    return 'return', None, None, None, '', None


def remove(stack, ptr):
    """Interface command 3 matches pointers, not integers. Inputs are symbolic pointer aliases."""
    after = tuple(x for x in stack if x != ptr)
    hits = len(stack) - len(after)
    return hits, after, after[-1] if hits and after else None


def phases(c, sc, record):
    require(c.xrefs({0x6E9BA0})[0x6E9BA0] == [0x6EAD9F], 'Loading first setup')
    witnesses(
        c,
        {
            450667: '+ 248) == 0',
            450669: 'sub_6E9BA0(',
            450670: '+ 248) = 1',
            450403: '+ 24))(v85',
            450412: 'sub_A5D640(',
            450418: '+ 24))(v87',
            450426: '+ 24))(v89',
            450428: 'LogicLayer Loading OK',
            450431: '+ 249) == 0',
            450435: 'sub_5E3020(',
            450436: 'RenderLayer Loading OK',
            450439: '+ 249) == 0',
            450450: 'sub_934510(',
            450458: '(v19, 62)',
            450465: 'sub_93B5B0(',
            450473: 'sub_688850(',
            450475: 'InterfaceLayer Loading OK',
            450479: '100.0',
            450482: '[40])',
            450538: '+ 248) = 1',
        },
    )
    instructions(
        c,
        {
            0x6EAD8E: 'movzx ecx, byte ptr [eax + 0xf8]',
            0x6EAD97: 'jne 0x6eadb1',
            0x6EAD9F: 'call 0x6e9ba0',
            0x6EADAA: 'mov byte ptr [edx + 0xf8], 1',
            0x6E9D3A: 'call 0x6ebe00',
            0x6E9F73: 'cmp dword ptr [ecx + 0x1284], 0',
            0x6E9F7A: 'jne 0x6e9fe8',
            0x6E9FDE: 'mov eax, dword ptr [edx + 0x18]',
            0x6E9FE1: 'call eax',
            0x6EA013: 'cmp dword ptr [ecx + 0x1284], 0x10',
            0x6EA01A: 'jne 0x6ea088',
            0x6EA07E: 'mov eax, dword ptr [edx + 0x18]',
            0x6EA081: 'call eax',
            0x6EA0B3: 'cmp dword ptr [ecx + 0x1284], 0x40',
            0x6EA0BA: 'jne 0x6ea117',
            0x6EA110: 'call 0xa5d640',
            0x6EA179: 'mov eax, dword ptr [edx + 0x18]',
            0x6EA17C: 'call eax',
            0x6EA17E: 'push 0x10934f8',
            0x6EA1A3: 'movzx ecx, byte ptr [eax + 0xf9]',
            0x6EA1AC: 'je 0x6ea1b3',
            0x6EA1AE: 'jmp 0x6eabba',
            0x6EA20D: 'call 0x5e3020',
            0x6EA212: 'push 0x10934dc',
            0x6EA237: 'movzx ecx, byte ptr [eax + 0xf9]',
            0x6EA240: 'je 0x6ea247',
            0x6EA242: 'jmp 0x6eabba',
            0x6EA272: 'cmp dword ptr [eax + 0x1284], 0',
            0x6EA279: 'jne 0x6ea2db',
            0x6EA2D1: 'call 0x688850',
            0x6EA306: 'cmp dword ptr [ecx + 0x1284], 0x10',
            0x6EA30D: 'jne 0x6ea3a3',
            0x6EA399: 'call 0x934510',
            0x6EA3CE: 'cmp dword ptr [ecx + 0x1284], 0x40',
            0x6EA3D5: 'jne 0x6ea419',
            0x6EA414: 'jmp 0x6ea4a4',
            0x6EA49F: 'call 0x93b5b0',
            0x6EA4A4: 'push 0x10934c0',
            0x6EA55F: 'call eax',
            0x6EA95C: 'call 0x6ebe00',
            0x6EA967: 'mov byte ptr [edx + 0xf8], 1',
        },
    )
    lines = table('I+4740', 'Logic 鍵', '呼叫→方法', 'Render', 'UI 鍵', '呼叫→方法', '移除支兩側呼叫點')
    resource(c, 0x6EA1D8, 1, 7)
    for kind, logic, lp, lc, fn, ui, up, uc, init, exit_l, exit_ui in (
        (0, 1, 0x6E9FA1, 0x6E9FE1, 0xA11CB0, 5, 0x6EA2A0, 0x6EA2D1, 0x688850, 0x6EB292, 0x6EB3A0),
        (16, 3, 0x6EA041, 0x6EA081, 0x97CEB0, 60, 0x6EA338, 0x6EA399, 0x934510, 0x6EB2E0, 0x6EB3EE),
        (64, 4, 0x6EA0E1, 0x6EA110, 0xA5D640, 62, 0x6EA3FC, None, None, 0x6EB32B, 0x6EB439),
        ('other', 2, 0x6EA13C, 0x6EA17C, 0x9883B0, 52, 0x6EA43E, 0x6EA49F, 0x93B5B0, 0x6EB342, 0x6EB450),
    ):
        resource(c, lp, logic, 10)
        resource(c, up, ui, 11)
        if logic != 4:
            cls = {1: 'Game', 2: 'GamePractice', 3: 'GamePlayGround'}[logic]
            require(c.u32(c.vt['CLogicLayer_' + cls] + 24) == fn, f'{cls}.v6')
        record(
            'room-loading-phases',
            kind,
            logic,
            f'{lp:X}',
            f'{lc:X}',
            f'{fn:X}',
            '6EA20D',
            ui,
            f'{up:X}',
            f'{uc:X}' if uc else None,
            f'{init:X}' if init else None,
            f'{exit_l:X}',
            '6EB357',
            f'{exit_ui:X}',
        )
        lines.append(
            row(
                kind if kind != 'other' else '其他（含 128）',
                logic,
                f'{lc:X}→{fn:X}',
                '5E3020',
                ui,
                f'{uc:X}→{init:X}' if uc else '查後跳過',
                f'{exit_l:X}、{exit_ui:X}',
            )
        )
    require(plan(64, 0)[0][-2:] == (('Logic', 1), ('Interface', 5)), 'Room default is different')
    for a, b, d in product((0, 1), repeat=3):
        record('room-loading-checks', a, b, d, *checked(a, b, d))
    before, after = (translated(c, sc, pc) for pc in (0x6E9D0D, 0x6EA92F))
    return [
        '## v50 的首次工作和後續工作',
        '',
        f'D 是 [Loading 4](room-loading.md)。v50 `6EAD60` 若 D+248 為 0 才 `6EAD9F` 呼 `6E9BA0`。其中有 {before[0]}（L{before[1]}「{before[2]}」），以下列三個 Loading OK 附近的操作。假設 I+4740 穩定。',
        *lines,
        '',
        '- Logic 鍵 1、2、3 走 v6，4 直接呼 `A5D640`。**不是** [切層時的 v1](room-layers.md)。Render 取鍵 1。UI 鍵 62 這支在查找後直接跳至 `6EA4A4`，也能到 InterfaceLayer Loading OK 字串。',
        '- Logic 之後、Render 之後各看一次 D+249，非零就不再往下做到下一段。都為 0 才走 UI 與 [v40(1) 的 (100.0, 0)](room-progress.md)。外層 `6EADAA` 在呼叫返回時仍會寫 D+248=1。**248 不是完成三階段的證明**。',
        '- 注意兩套分流不同。I+4740=64 這裡查 Logic 4、UI 62，但若只把同一數字帶入 Room `818590` 零分支，既不是 16 也不是 128，會選 1、5。沒有斷言 64 實際走過該 Room 分支。',
        '',
        f'進度 100 之後先走下一節分流，匯合後才 `6EA92F` 取 {after[0]}（L{after[1]}「{after[2]}」）寫給 `6EBE00`。',
    ]


def callbacks(c, record):
    screen(c, 3, 'Room', {40: 0x82DBC0, 54: 0x830870})
    screen(c, 53, 'Room_AI', {40: 0x950BA0})
    screen(c, 80, 'ReplayRoom', {40: 0x7EBEE0})
    require(command_case(c, 1) == 0x82DCE5 and c.xrefs({0x8125D0})[0x8125D0] == [0x82DCF6], 'Room complete')
    sends(c, {0x812654: (6031, 4), 0x6EA6E8: (6031, 4)})
    witnesses(
        c,
        {
            450487: 'v41 != 2',
            450490: 'v83 != 0 && v83 != 128',
            450492: 'v83 == 16',
            450496: '(v88, 1, v68, v67 - v68)',
            450502: '(v82, 0, v68, v67 - v68)',
            450509: '(v92, 0, v68, v67 - v68)',
            450515: '(v88, 1, v68, v67 - v68)',
            450527: 'v72 = 1',
            450530: 'sub_C6E600(6031,',
            590732: 'case 1:',
            590734: 'sub_8125D0(1)',
            590735: 'Loading Complete',
            578641: 'sub_C6E600(6031,',
            450541: 'v37 != 0',
            450546: 'v83 & 4',
            450550: 'v83 & 0x20',
            450554: 'result[1185] != 128',
            450562: '(v96, 4, 0)',
            450568: '(v96, 1, v65)',
        },
    )
    instructions(
        c,
        {
            0x6EA58C: 'mov edx, dword ptr [ecx + 0x1284]',
            0x6EA5C3: 'mov edx, dword ptr [ecx + 0x164c]',
            0x6EA5CF: 'cmp dword ptr [ebp - 0x621c], 2',
            0x6EA5D6: 'jne 0x6ea72d',
            0x6EA607: 'cmp dword ptr [ecx + 0x1284], 0x40',
            0x6EA60E: 'je 0x6ea72d',
            0x6EA66B: 'mov dword ptr [ebp - 0x4118], 1',
            0x6EA69F: 'push 4',
            0x6EA6A1: 'lea edx, [ebp - 0x4118]',
            0x6EA6AF: 'call 0xfe0cc4',
            0x6EA6E8: 'call 0xc6e600',
            0x6EA728: 'jmp 0x6ea924',
            0x6EA72D: 'lea edx, [ebp - 0x6124]',
            0x6EA733: 'mov dword ptr [ebp - 0x6128], edx',
            0x6EA739: 'cmp dword ptr [ebp - 0x2068], 0',
            0x6EA740: 'je 0x6ea752',
            0x6EA742: 'cmp dword ptr [ebp - 0x2068], 0x80',
            0x6EA74C: 'jne 0x6ea83d',
            0x6EA752: 'mov ecx, 0x11b5ed8',
            0x6EA757: 'call 0xa01000',
            0x6EA75C: 'cmp eax, 2',
            0x6EA75F: 'jne 0x6ea7ca',
            0x6EA7AC: 'sub ecx, edx',
            0x6EA7B6: 'push 0',
            0x6EA7C0: 'mov eax, dword ptr [edx + 0xa0]',
            0x6EA7C6: 'call eax',
            0x6EA816: 'sub ecx, edx',
            0x6EA820: 'push 1',
            0x6EA830: 'mov eax, dword ptr [edx + 0xa0]',
            0x6EA836: 'call eax',
            0x6EA83D: 'cmp dword ptr [ebp - 0x2068], 0x10',
            0x6EA844: 'jne 0x6ea8b6',
            0x6EA892: 'sub ecx, edx',
            0x6EA89C: 'push 1',
            0x6EA8AC: 'mov eax, dword ptr [edx + 0xa0]',
            0x6EA8B2: 'call eax',
            0x6EA902: 'sub ecx, edx',
            0x6EA90C: 'push 0',
            0x6EA91C: 'mov eax, dword ptr [edx + 0xa0]',
            0x6EA922: 'call eax',
            0x82DC08: 'call 0x600990',
            0x82DCE5: 'mov dword ptr [ebp - 0x18], 1',
            0x82DCEC: 'mov ecx, dword ptr [ebp - 0x18]',
            0x82DCEF: 'push ecx',
            0x82DCF6: 'call 0x8125d0',
            0x82DCFB: 'push 0x10a07d4',
            0x82DD05: 'call 0xb35720',
            0x812613: 'lea ecx, [ebp + 8]',
            0x81261E: 'call 0xfe0cc4',
            0x812654: 'call 0xc6e600',
            0x6EA999: 'mov dl, byte ptr [ecx + 0x1a58]',
            0x6EA9AE: 'je 0x6ea9f4',
            0x6EA9EA: 'call 0xb0b0a0',
            0x6EA9FA: 'and edx, 4',
            0x6EAA05: 'and eax, 1',
            0x6EAA10: 'and ecx, 2',
            0x6EAA1B: 'and edx, 8',
            0x6EAA26: 'and eax, 0x20',
            0x6EAA29: 'je 0x6eabba',
            0x6EAA5A: 'cmp dword ptr [ecx + 0x1284], 0x80',
            0x6EAA64: 'je 0x6eabba',
            0x6EAB2A: 'push 0',
            0x6EAB2C: 'push 4',
            0x6EAB31: 'call 0x596190',
        },
    )
    for key, pc in ((80, 0x6EA788), (3, 0x6EA7EF), (3, 0x6EA86B), (53, 0x6EA8DB)):
        resource(c, pc, key, 11)
    for layer, key, push, pc in (
        ('Logic', 0, 0x6EAB5B, 0x6EAB82),
        ('Logic', 2, 0x6EAA8F, 0x6EAB93),
        ('Render', 1, 0x6EAACF, 0x6EABA4),
        ('Interface', 52, 0x6EAB0F, 0x6EABB5),
    ):
        lookup(c, push, key, pc, 1, slot=SLOTS[layer], queue=BUILDERS[layer])
    lines = table('4740', '5708', 'Q', '6744', '回呼／送點', '6031 VA', '後段')
    for kind, group, state, observer in product((0, 16, 32, 64, 128), (0, 2), (0, 2), (0, 1)):
        target, cmd, pc = notify(kind, group, state)
        vt = {3: 0x82DBC0, 80: 0x7EBEE0, 53: 0x950BA0}.get(target)
        send = {None: '6EA6E8', 3: '812654'}.get(target)
        extra = more(kind, observer, kind)
        record(
            'room-notify',
            kind,
            group,
            state,
            observer,
            target,
            f'{vt:X}' if vt else None,
            cmd,
            f'{pc:X}',
            send,
            1 if send else None,
            extra,
        )
        if (
            (not state and not observer and (not group or kind in (0, 64)))
            or (state and not group and not observer and kind in (16, 128))
            or (kind == 32 and observer and not state and not group)
        ):
            route = f'{target}.v40({cmd})' if target else '直接'
            lines.append(row(kind, group, state, observer, f'{pc:X} {route}', send or '–', extra or '–'))
    return [
        '## 6E9BA0 直接或經 Room 到 6031',
        '',
        'Q 是 `A01000(11B5ED8)` 所讀的欄位，見[開局前後](room-transition.md)。下表僅列這個函式直接送的 6031 和它交給 Room 的一跳。– 是這兩條都沒走。其他收件者與獨立的第三個送點見[載入交接](room-handoff.md)。',
        *lines,
        '',
        '1. I+5708=2 且 I+4740≠64，`6EA6E8` 直接到 6031。其餘呼畫面 v40，參數長度為 0。0、128 先查 Q 是否為 2，是則選 ReplayRoom；16 不受這個比較影響。其他走 Room_AI。',
        '2. **Room.v40(1)** 到 `82DCE5` → `82DCF6` 呼 `8125D0(1)`，再寫 Loading Complete。`812654` 和上面直接送的點都是 **4 B，值 1**。這不是 **Loading.v40(1)** 的兩個欄位，也不是 [6024](room-transition.md)。',
        '3. 後段 I+6744 非零另到 `B0B0A0`；否則這次讀到的房型與 `0x2F` 相交、再讀不等於 128，還有一批 [I×、Logic 0、Logic 2、Render 1、UI 52](room-layers.md)。不是所有練習都經 Room 的開局讀者。',
    ]


def finish(c, record):
    witnesses(
        c,
        {
            450935: 'case 2:',
            450942: 'v17[249] = 1;',
            450957: 'case 4:',
            450965: '*((_DWORD *)result + 1820) = 1;',
            450674: '+ 7280) != 0',
            450681: 'sub_AAB260(v43)',
            450683: '+ 249) == 1',
            450706: '+ 5708) != 2',
            450707: '+ 7280) != 0',
            450742: '(v41, 3, this)',
            450743: '+ 160) = 1',
            450746: '+ 249) = 0',
            450751: 'LoadingFail true',
            450753: '+ 7280) = 1',
            450760: '+ 4740) == 64',
            450770: '(v44, 4, 0)',
            450775: '+ 5708) == 2',
            450778: '+ 250) != 0',
            450783: 'sub_C6E600(9210, 0',
            450786: '+ 250) = 0',
        },
    )
    instructions(
        c,
        {
            0x6EBB78: 'cmp dword ptr [ebp + 8], 2',
            0x6EBBFB: 'mov byte ptr [ecx + 0xf9], 1',
            0x6EBCE6: 'cmp dword ptr [ebp + 8], 4',
            0x6EBDD9: 'mov dword ptr [eax + 0x1c70], 1',
            0x6EAE0F: 'cmp dword ptr [eax + 0x1c70], 0',
            0x6EAE16: 'je 0x6eaed9',
            0x6EAECF: 'call 0xaab260',
            0x6EAEDF: 'movzx edx, byte ptr [ecx + 0xf9]',
            0x6EAEE6: 'cmp edx, 1',
            0x6EAEE9: 'jne 0x6eb4e4',
            0x6EB1B4: 'mov edx, dword ptr [ecx + 0x164c]',
            0x6EB1C0: 'cmp dword ptr [ebp - 0x2088], 2',
            0x6EB1C7: 'jne 0x6eb24e',
            0x6EB1EE: 'cmp dword ptr [eax + 0x1c70], 0',
            0x6EB1F5: 'jne 0x6eb24e',
            0x6EB237: 'mov dword ptr [eax + 0x1c70], 1',
            0x6EB244: 'call 0xaab260',
            0x6EB249: 'jmp 0x6eb736',
            0x6EB279: 'cmp dword ptr [ecx + 0x1284], 0',
            0x6EB2C7: 'cmp dword ptr [ecx + 0x1284], 0x10',
            0x6EB312: 'cmp dword ptr [ecx + 0x1284], 0x40',
            0x6EB387: 'cmp dword ptr [eax + 0x1284], 0',
            0x6EB3D5: 'cmp dword ptr [ecx + 0x1284], 0x10',
            0x6EB420: 'cmp dword ptr [ecx + 0x1284], 0x40',
            0x6EB494: 'mov ecx, dword ptr [ebp - 0x20b0]',
            0x6EB49A: 'push ecx',
            0x6EB49B: 'push 3',
            0x6EB49D: 'mov ecx, dword ptr [ebp - 0x10]',
            0x6EB4A0: 'call 0x596190',
            0x6EB4AB: 'mov byte ptr [edx + 0xa0], 1',
            0x6EB4D8: 'mov byte ptr [eax + 0xf9], 0',
            0x6EB4DF: 'jmp 0x6eb736',
            0x6EB51B: 'cmp dword ptr [edx + 0xc], 0x40',
            0x6EB51F: 'jne 0x6eb736',
            0x6EB61D: 'push 4',
            0x6EB622: 'call 0x596190',
            0x6EB67C: 'mov edx, dword ptr [ecx + 0x164c]',
            0x6EB688: 'cmp dword ptr [ebp - 0x20ac], 2',
            0x6EB68F: 'jne 0x6eb736',
            0x6EB69B: 'movzx ecx, byte ptr [eax + 0xfa]',
            0x6EB6A4: 'je 0x6eb736',
            0x6EB6AD: 'call 0xa8a1a0',
            0x6EB6F5: 'call 0xc6e600',
            0x6EB72F: 'mov byte ptr [eax + 0xfa], 0',
        },
    )
    sends(c, {0x6EB6F5: (9210, 0)})
    resource(c, 0x6EAEB4, 62, 11)
    resource(c, 0x6EB47C, 1, 9)
    for layer, key, push, pc, fn in (
        ('Logic', 1, 0x6EAF89, 0x6EB292, 0xA13590),
        ('Logic', 3, 0x6EB0BA, 0x6EB2E0, 0xA13590),
        ('Logic', 4, 0x6EB134, 0x6EB32B, 0xA5D620),
        ('Logic', 2, 0x6EB040, 0x6EB342, 0xA13590),
        ('Render', 1, 0x6EAFC6, 0x6EB357, 0x5E32C0),
        ('Interface', 5, 0x6EB003, 0x6EB3A0, 0x68E7B0),
        ('Interface', 60, 0x6EB0F7, 0x6EB3EE, 0x68E7B0),
        ('Interface', 62, 0x6EB171, 0x6EB439, 0xA82340),
        ('Interface', 52, 0x6EB07D, 0x6EB450, 0x68E7B0),
    ):
        dest = resource(c, push, key, SLOTS[layer])
        code, i = at(c, pc)
        require(
            code[i - 1][1:] == ('mov', f'ecx, {dest}') and code[i][1:] == ('call', hex(fn)),
            f'{pc:X}: exit call',
        )
    for layer, key, push, pc in (
        ('Interface', 62, 0x6EB589, 0x6EB630),
        ('Logic', 4, 0x6EB5C6, 0x6EB63E),
        ('Render', 1, 0x6EB603, 0x6EB64C),
    ):
        lookup(c, push, key, pc, 1, slot=SLOTS[layer], queue=BUILDERS[layer])
    lines = table('7280', '249', '5708', '4740', '250', '分支', '位置', '寫 7280/249', '提交', '送')
    for args in product((0, 1), (0, 1), (0, 2), (0, 64), (0, 1)):
        path, pc, field, flag, queue, op = end(*args)
        call = f'{pc:X}' if pc else ''
        record('room-loading-end', *args, path, call, field, flag, queue, op)
        if args in (
            (1, 1, 0, 0, 0),
            (0, 1, 2, 0, 0),
            (0, 1, 0, 0, 0),
            (0, 0, 0, 0, 0),
            (0, 0, 0, 64, 1),
            (0, 0, 2, 64, 1),
        ):
            writes = '/'.join('–' if x is None else str(x) for x in (field, flag))
            lines.append(row(*args, path, call or '–', writes, queue or '–', op or '–'))
    return [
        '## 命令 2 之後不一定有移除',
        '',
        '回到 v50，**首次工作返回之後**先判 I+7280，再判 D+249 是否 1。若原先 D+248 非零，跳過首次工作直接到這裡。假設重讀不變。',
        *lines,
        '',
        '- `to62`：7280 非零直接對工廠 62 呼 [AAB260](room-handoff.md)。Loading.v40(4) 就有寫這個欄位的例子。',
        '- `fail62`：7280=0、249=1 且 I+5708=2，再次讀 7280 仍是 0，見 LoadingFail true，設 7280=1 再呼 AAB260。',
        '- `remove`：另一路依首表分支，先 Logic（64 用 `A5D620`，其餘 `A13590`）、Render `5E32C0`、UI（64 用 `A82340`，其餘 `68E7B0`）。然後才提 Interface 命令 3 指向 D、寫 D+160=1、清 D+249。',
        '- `queue62`：249≠1、房型 64，另有這批命令；I+5708=2 且 D+250 非零才另見 9210 並清 250。`return` 指不走這幾個尾段，並不表示回房。',
    ]


def removal(c, record):
    require(c.u32(0x596F90) == 0x596CE5, 'Interface command 3')
    witnesses(
        c, {292863: 'case 3:', 292878: '+ 168)', 292881: '-= v7', 292883: '+ 216)', 591680: 'sub_C3BCF0('}
    )
    instructions(
        c,
        {
            0x596D04: 'cmp eax, dword ptr [edx + 0xe0]',
            0x596D26: 'cmp ecx, dword ptr [eax + 8]',
            0x596D29: 'jne 0x596d36',
            0x596D2E: 'add edx, 1',
            0x596D36: 'cmp dword ptr [ebp - 0x2c], 0',
            0x596D3F: 'sub eax, dword ptr [ebp - 0x2c]',
            0x596D52: 'mov dword ptr [ecx + eax*4 + 0xc0], edx',
            0x596D5B: 'cmp dword ptr [ebp - 0x2c], 0',
            0x596D5F: 'jle 0x596e1b',
            0x596D72: 'mov eax, dword ptr [edx + 8]',
            0x596D82: 'mov ecx, dword ptr [ecx + 8]',
            0x596D87: 'mov eax, dword ptr [edx + 0xa8]',
            0x596D8D: 'call eax',
            0x596DBB: 'mov dword ptr [edx + ecx*4 + 0xc0], 0',
            0x596DD7: 'mov dword ptr [edx + 0xe0], ecx',
            0x596DE0: 'cmp dword ptr [eax + 0xe0], 0',
            0x596DE7: 'jle 0x596e1b',
            0x596DF5: 'mov ecx, dword ptr [eax + edx*4 + 0xbc]',
            0x596E13: 'mov eax, dword ptr [edx + 0xd8]',
            0x596E19: 'call eax',
            0x83087A: 'call 0x5e77d0',
            0x830882: 'call 0xc3bcf0',
        },
    )
    lines = table('處理前', '命中數', 'D.v42 次數', '處理後', 'v54 對象')
    for stack in (('Room', 'D'), ('Room', 'D', 'Popup'), ('Room',), ('D',)):
        hits, after, resume = remove(stack, 'D')
        record('room-loading-remove', csv(stack), hits, int(bool(hits)), csv(after), resume)
        lines.append(row(csv(stack), hits, int(bool(hits)), csv(after) or '空', resume or '–'))
    return [
        '## 最後一層才收到 v54',
        '',
        '[開局非零分支](room-replies.md)的 v40(2) 最多先到 `6EBBFB` 寫 D+249=1。若之後 v50 走到 remove、命令也入列，`5969A0` 命令 3 還要比畫面指標。下表用名稱代替不同的指標。',
        *lines,
        '',
        '逐格比較時把未移除的指標前移。至少命中一次才 `596D8D` 呼被移除者的 [v42](room-loading.md)，清尾、扣數量；剩下非空才 `596E19` 呼最後者 v54。Room 的 v54 是 `830870 → 5E77D0、C3BCF0`。**這條路不是再提一次進房命令，也沒有固定指定 Room 接手**。',
    ]


def report(c, sc, record, check):
    document(
        'complete',
        'Loading｜第一次工作、6031 與畫面返回',
        [phases(c, sc, record), callbacks(c, record), finish(c, record), removal(c, record)],
        check,
    )
