"""FreeCourt controls. Keep S's displayed choices apart from the I values used for suppression."""

from itertools import product

from client import BASE, instructions, require, row, table
from creation_ui import comparisons, csv, text, witnesses
from lobby_ui import panel, screen, sends
from room_probe import BUTTON, ENTER, FREE, document, immediate, translated
from ui_calls import bound_lookup
from wire import reads

TABLES = {
    'room-practice-panel': 'child id offset lookupVA target timeChild timeID timeTarget compareVA callVA direction',
    'room-practice-labels': 'field index formatVA setterVA key textLine text',
    'room-practice-keys': 'chief wait1853 method1392 detail1396 limit1296 nodes4496 tag4828 calls833E60 method8 detail8',
    'room-practice': 'sample chief method1392 detail1396 row direction saved7348 saved7352 proposedMethod proposedDetail id methodText detailText',
    'room-8805': 'entry dispatchVA route reader read0VA read4VA read8VA write7348VA write7352VA',
}
FIELDS = (
    'text_practice_method',
    'text_practice_method_detail',
    'button_practice_method_prev',
    'button_practice_method_next',
    'button_practice_method_detail_prev',
    'button_practice_method_detail_next',
)


def toggles(role, wait, method, detail, limit, nodes, tag):
    """M=5 only. Project 833E60 calls in 831840, assuming nonnegative example counts."""
    require(limit >= 0 and nodes >= 0, 'counts')
    order = [0]
    if role:
        if not wait:
            order.append(1)
        if method == 0 and (limit <= nodes or tag == 6):
            order.append(0)
    return tuple(order), order[-1], int(order[-1] == 1 and detail >= 0)


def choose(role, method, detail, which, right):
    """Values passed to v34 if already in the click branch. Visibility is NOT a precondition here."""
    require(
        0 <= method < 4 and -1 <= detail < 3 and which in ('method', 'detail') and right in (0, 1),
        'practice example',
    )
    if not role:
        return None
    if which == 'method':
        method = (method + (1 if right else -1)) % 4
        return method, 0 if method == 2 else -1
    value = detail + (1 if right else -1)
    return method, 2 if value < 0 else value % 3


def should_send(proposal, stored):
    return proposal is not None and proposal != stored


def bindings(c, sc, record):
    screen(c, 3, 'Room', {10: BUTTON, 34: 0x602AC0, 35: 0x602B50, 36: 0x8430C0})
    p = panel(sc, FREE)
    ids = {x.name: x for x in comparisons(c, 3, BUTTON) if not x.prefix}
    lines = table('子號', 'ID', 'S+', '查找', '目標矩形', '同位置子號', '呼叫')
    for j, name in enumerate(FIELDS):
        w = p[name]
        off = 2060 + 4 * j
        lookup = bound_lookup(c, ENTER, name, off)
        require(w.index == (23 + j if j < 2 else 38 + j), name)
        other = call = compare = label = rect = ''
        direction = None
        if j >= 2:
            direction = j % 2
            fn = 0x842ED0 if j < 4 else 0x842FE0
            pc = (0x81CD3F, 0x81CD66, 0x81CD8D, 0x81CDB4)[j - 2]
            label = name.replace('practice_method', 'matchroommode_time_score')
            other = p[label].index
            rect = p[label].targets[0][1]
            require(rect == w.targets[0][1] and w.kind == p[label].kind == 'normal', 'coincident button')
            require(immediate(c, pc, fn) == direction and ids[name].call < pc, 'click to practice')
            compare, call = f'{ids[name].call:X}', f'{pc:X}'
        args = (w.index, name, off, f'{lookup:X}', w.targets[0][1], other)
        record('room-practice-panel', *args, label, rect, compare, call, direction)
        lines.append(row(*args, call or '–'))
    return [
        '## 四個相同位置，兩組不同名稱',
        '',
        '只看 `ui_room_freecourt_2e.bml`。後四個按鈕的 normal 目標和 [time_score](clock-hud.md) 完全重合。v41 各自存指標，v10 仍然分開比對。',
        *lines,
        '',
        'M=5 才走 `833E60` 的四鍵 v8。這不同於 `833DD0` 的 S+2044…2056；按[開始](room-actions.md)的 M=5 分支會依次對兩組傳 0。',
    ]


def gates(c, record):
    instructions(
        c,
        {
            0x8321C6: 'push 0',
            0x8321CE: 'call 0x833e60',
            0x8333F0: 'cmp dword ptr [ebp - 0x10], 0',
            0x8333F4: 'je 0x8335d4',
            0x833515: 'movzx edx, byte ptr [ecx + 0x73d]',
            0x83351E: 'jne 0x83352d',
            0x833520: 'push 1',
            0x833528: 'call 0x833e60',
            0x833533: 'cmp dword ptr [eax + 0x570], 0',
            0x83353A: 'jne 0x8335b4',
            0x83355D: 'call 0x5a8c50',
            0x833568: 'cmp dword ptr [ecx + 0x510], eax',
            0x83356E: 'jbe 0x8335a7',
            0x83359B: 'movzx ecx, byte ptr [eax + 0x12dc]',
            0x8335A2: 'cmp ecx, 6',
            0x8335A5: 'jne 0x8335b4',
            0x8335A7: 'push 0',
            0x8335AF: 'call 0x833e60',
            0x833E6A: 'cmp dword ptr [eax + 0x4cc], 5',
            0x833E71: 'je 0x833e78',
            0x833E73: 'jmp 0x833f34',
            0x833E78: 'mov ecx, dword ptr [ebp + 8]',
            0x833E7F: 'mov eax, dword ptr [edx + 0x814]',
            0x833E90: 'mov eax, dword ptr [edx + 0x20]',
            0x833E93: 'call eax',
            0x833E9C: 'mov eax, dword ptr [edx + 0x818]',
            0x833EAD: 'mov eax, dword ptr [edx + 0x20]',
            0x833EB0: 'call eax',
            0x833EB9: 'mov eax, dword ptr [edx + 0x81c]',
            0x833ECA: 'mov eax, dword ptr [edx + 0x20]',
            0x833ECD: 'call eax',
            0x833ED6: 'mov eax, dword ptr [edx + 0x820]',
            0x833EE7: 'mov eax, dword ptr [edx + 0x20]',
            0x833EEA: 'call eax',
            0x833EEC: 'cmp dword ptr [ebp + 8], 1',
            0x833EF0: 'jne 0x833f34',
            0x833EF5: 'cmp dword ptr [ecx + 0x574], 0',
            0x833EFC: 'jge 0x833f34',
            0x833EFE: 'push 0',
            0x833F03: 'mov eax, dword ptr [edx + 0x81c]',
            0x833F14: 'mov eax, dword ptr [edx + 0x20]',
            0x833F17: 'call eax',
            0x833F19: 'push 0',
            0x833F1E: 'mov edx, dword ptr [ecx + 0x820]',
            0x833F2F: 'mov eax, dword ptr [edx + 0x20]',
            0x833F32: 'call eax',
        },
    )
    witnesses(
        c,
        {
            592824: '1853',
            592825: '833E60',
            592826: '1392',
            592829: '5A8C50',
            592831: '4828',
            592833: '833E60',
            592868: '1228',
            592874: '1396',
        },
    )
    lines = table('chief', '等待', '方法', '細項', '節點', '標籤', '四鍵參數序', '方法 v8', '細項 v8')
    for role, wait, pair, n, tag in product(
        range(3), range(2), ((0, -1), (1, -1), (2, 0), (3, -1)), (3, 4), (0, 6)
    ):
        order, group, detail = toggles(role, wait, *pair, 4, n, tag)
        record('room-practice-keys', role, wait, *pair, 4, n, tag, csv(order), group, detail)
        if (role, wait, pair[0], n, tag) in (
            (0, 0, 2, 3, 0),
            (1, 1, 2, 3, 0),
            (1, 0, 0, 3, 0),
            (1, 0, 0, 4, 0),
            (1, 0, 0, 3, 6),
            (1, 0, 1, 4, 6),
            (2, 0, 2, 4, 6),
        ):
            lines.append(row(role, wait, *pair, n, tag, csv(order), group, detail))
    return [
        '## 要求開啟不表示四鍵都開',
        '',
        '在 [831840](room-gates.md) 取 M=5、S+1296=4。等待是 S+1853，節點為 `5A8C50()`、標籤是 I+4828。只投影此函式內的三個直接呼叫。',
        *lines,
        '',
        '先 `8321CE` 關。chief 非零且不等待才 `833528` 開，方法為 0 時若節點數達到 S+1296 或標籤為 6，`8335AF` 再關。**傳 1 而 S+1396 是負數**，`833F17 / 833F32` 會重新關掉兩個細項鍵。這些都是啟用，不是顯示。',
    ]


def labels(c, sc, record):
    instructions(
        c,
        {
            0x82BB5D: 'cmp dword ptr [edx + 0x80c], 0',
            0x82BB66: 'push 0x111c4bc',
            0x82BB77: 'call 0xc440e0',
            0x82BB82: 'cmp dword ptr [ecx + 0x810], 0',
            0x82BB8B: 'push 0x111c4bc',
            0x82BB9C: 'call 0xc440e0',
            0x82BF80: 'cmp dword ptr [ecx + 0xc], 0x10',
            0x82BF84: 'jne 0x82c092',
            0x82C063: 'mov eax, dword ptr [edx + 0x570]',
            0x82C070: 'call 0x842d70',
            0x82C07B: 'mov edx, dword ptr [ecx + 0x574]',
            0x82C088: 'call 0x842e10',
            0x842D9D: 'mov ecx, dword ptr [ebp + 8]',
            0x842DA0: 'add ecx, 1',
            0x842DA4: 'push 0x10a10bc',
            0x842DAD: 'call 0xfe0cb2',
            0x842DC1: 'call 0x42ff80',
            0x842DD1: 'call 0x9b9890',
            0x842DE9: 'mov ecx, dword ptr [edx + 0x80c]',
            0x842DEF: 'call 0xc440e0',
            0x842E29: 'cmp dword ptr [ebp + 8], 0',
            0x842E2D: 'jge 0x842e47',
            0x842E2F: 'push 0x111c4bc',
            0x842E3A: 'mov ecx, dword ptr [eax + 0x810]',
            0x842E40: 'call 0xc440e0',
            0x842E5E: 'add edx, 1',
            0x842E62: 'push 0x10a10d8',
            0x842E6B: 'call 0xfe0cb2',
            0x842E7F: 'call 0x42ff80',
            0x842E8F: 'call 0x9b9890',
            0x842EA7: 'mov ecx, dword ptr [ecx + 0x810]',
            0x842EAD: 'call 0xc440e0',
        },
    )
    witnesses(
        c,
        {
            589720: '&Comp',
            589722: '&Comp',
            589725: '== 16',
            589747: '[348]',
            589748: '[349]',
            599756: 'PRACTICEMETHOD',
            599774: '< 0',
            599775: '&Comp',
            599777: 'PRACTICEDETAIL',
        },
    )
    require(c.pe[0x111C4BC - BASE] == 0, 'empty string')
    values = {}
    lines = table('欄', '值', '格式位置', '文字行', '鍵', '字串')
    for field, part, fmt, pc, setter, count in (
        (1392, 'METHOD', 0x10A10BC, 0x842DA4, 0x842DEF, 4),
        (1396, 'DETAIL', 0x10A10D8, 0x842E62, 0x842EAD, 3),
    ):
        pattern = 'T_MSG_PRACTICE' + part + '_%.2d'
        require(c.pe[fmt - BASE : fmt - BASE + len(pattern) + 1] == pattern.encode() + b'\0', 'practice format')
        for j in range(count):
            key = pattern % (j + 1)
            n, value = text(sc, key)
            values[field, j] = value
            record('room-practice-labels', field, j, f'{pc:X}', f'{setter:X}', key, n, value)
            lines.append(row(field, j, f'{pc:X}', n, key, value))
    return values, [
        '## 封阻才有灌籃、上籃、跳投三項',
        '',
        '`82BA60` 找到兩個指標時先各寫空字串。按[重畫時的房型](room-settings.md)分支，I+4740=16 才交 S+1392、1396 給 `842D70 / 842E10`。兩個鍵尾都由欄位加一，**細項負值改寫空字串**。',
        *lines,
        '',
        '這張表只解文字。下節用按鈕的提案值查字；不預設收到的兩數也一定是其中一組。',
    ]


def buttons(c, record, values):
    instructions(
        c,
        {
            0x842EF8: 'add ecx, 0xfd9',
            0x842F1A: 'call 0x5a8980',
            0x842F25: 'cmp dword ptr [ecx + 0x2e0], 0',
            0x842F2C: 'je 0x842fcc',
            0x842F35: 'mov eax, dword ptr [edx + 0x570]',
            0x842F41: 'mov edx, dword ptr [ecx + 0x574]',
            0x842F4A: 'cmp dword ptr [ebp + 8], 0',
            0x842F4E: 'je 0x842f6e',
            0x842F53: 'add eax, 1',
            0x842F5C: 'and ecx, 0x80000003',
            0x842F71: 'sub edx, 1',
            0x842F77: 'jns 0x842f80',
            0x842F79: 'mov dword ptr [ebp - 8], 3',
            0x842F83: 'and eax, 0x80000003',
            0x842F92: 'cmp dword ptr [ebp - 8], 0',
            0x842F96: 'je 0x842fa4',
            0x842F98: 'cmp dword ptr [ebp - 8], 1',
            0x842F9C: 'je 0x842fa4',
            0x842F9E: 'cmp dword ptr [ebp - 8], 3',
            0x842FA2: 'jne 0x842fad',
            0x842FA4: 'mov dword ptr [ebp - 0xc], 0xffffffff',
            0x842FAD: 'mov dword ptr [ebp - 0xc], 0',
            0x842FB4: 'mov ecx, dword ptr [ebp - 0xc]',
            0x842FB8: 'mov edx, dword ptr [ebp - 8]',
            0x842FC4: 'mov eax, dword ptr [edx + 0x88]',
            0x842FCA: 'call eax',
            0x843008: 'add ecx, 0xfd9',
            0x84302A: 'call 0x5a8980',
            0x843035: 'cmp dword ptr [ecx + 0x2e0], 0',
            0x84303C: 'je 0x8430ad',
            0x843041: 'mov eax, dword ptr [edx + 0x570]',
            0x84304D: 'mov edx, dword ptr [ecx + 0x574]',
            0x843056: 'cmp dword ptr [ebp + 8], 0',
            0x84305A: 'je 0x843075',
            0x84305F: 'add eax, 1',
            0x843069: 'mov ecx, 3',
            0x84306E: 'idiv ecx',
            0x843078: 'sub edx, 1',
            0x84307E: 'jns 0x843087',
            0x843080: 'mov dword ptr [ebp - 0xc], 2',
            0x84308B: 'mov ecx, 3',
            0x843090: 'idiv ecx',
            0x8430A5: 'mov eax, dword ptr [edx + 0x88]',
            0x8430AB: 'call eax',
        },
    )
    instructions(
        c,
        {
            0x602AE8: 'mov edx, dword ptr [ecx + 0x1cb4]',
            0x602AF4: 'cmp eax, dword ptr [ebp + 8]',
            0x602AF7: 'jne 0x602b2d',
            0x602B18: 'mov edx, dword ptr [ecx + 0x1cb8]',
            0x602B24: 'cmp eax, dword ptr [ebp + 0xc]',
            0x602B27: 'jne 0x602b2d',
            0x602B29: 'xor eax, eax',
            0x602B2B: 'jmp 0x602b4a',
            0x602B2D: 'mov ecx, dword ptr [ebp + 0xc]',
            0x602B31: 'mov edx, dword ptr [ebp + 8]',
            0x602B3D: 'mov eax, dword ptr [edx + 0x8c]',
            0x602B43: 'call eax',
            0x602B93: 'lea ecx, [ebp + 8]',
            0x602B9E: 'call 0xfe0cc4',
            0x602BB7: 'lea ecx, [ebp + 0xc]',
            0x602BC2: 'call 0xfe0cc4',
        },
    )
    witnesses(
        c,
        {
            599796: '5A8980',
            599797: '[184]',
            599802: '% 4',
            599811: '== 3',
            599812: '[34]',
            599814: '[34]',
            599834: '[184]',
            599839: '% 3',
            599845: '= 2',
            599848: '[34]',
            349928: '7348',
            349929: '7352',
            349933: '[35]',
            349949: 'Src',
            349950: 'a2',
            349951: '8804',
        },
    )
    sends(c, {0x602BF8: (8804, 8)})
    lines = table('例', 'chief', '原方法,細項', '箭頭', 'I 兩欄', '給 v34', '查字', '呼 8804')
    for role, (method, detail), which, direction, diff in product(
        range(3), ((0, -1), (1, -1), (2, 0), (2, 1), (2, 2), (3, -1)), ('method', 'detail'), range(2), range(2)
    ):
        if which == 'detail' and detail < 0:
            continue
        proposal = choose(role, method, detail, which, direction)
        saved = choose(1, method, detail, which, direction) if diff else (method, detail)
        op = 8804 if should_send(proposal, saved) else None
        labels = (values[1392, proposal[0]], values.get((1396, proposal[1]), '')) if proposal else ('', '')
        name = f'{role}-{method}-{detail}-{which}-{direction}-{diff}'
        record(
            'room-practice',
            name,
            role,
            method,
            detail,
            which,
            direction,
            *saved,
            *(proposal or (None, None)),
            op,
            *labels,
        )
        if (role, method, detail, which, direction, diff) in (
            (1, 1, -1, 'method', 1, 0),
            (1, 1, -1, 'method', 1, 1),
            (1, 2, 0, 'detail', 0, 0),
            (2, 2, 0, 'detail', 1, 0),
            (1, 2, 1, 'method', 1, 0),
            (1, 0, -1, 'method', 0, 0),
            (0, 1, -1, 'method', 1, 0),
        ):
            lines.append(
                row(
                    name,
                    role,
                    csv((method, detail)),
                    ('方法' if which == 'method' else '細項') + ('右' if direction else '左'),
                    csv(saved),
                    csv(proposal) if proposal else '–',
                    ' / '.join(filter(None, labels)) or '–',
                    int(op is not None),
                )
            )
    return [
        '## 有提案，還要比另一份值',
        '',
        '兩支都用 I+4057 查本機，假定命中。R+736 非零才進入算式。取表內範圍，方法左右循環四項，**新方法 2 才把細項設 0，其他三項設 −1**。細項鍵保持方法，循環三項。',
        *lines,
        '',
        'Room.v34 `602AC0` 不是拿提案和 S 的兩個原值比，而是比 **I+7348 / I+7352**。兩欄都同就返回，否則 `602B43` 呼 v35 `602B50`，`602BF8` 的 8804 依序複製兩個 DWORD。表中 I 不同的例子是為了分辨這個比較來源，不保證兩份值實際會分離。',
    ]


def readers(c, sc, routes, record):
    instructions(
        c,
        {
            0x5ED65A: 'mov eax, dword ptr [edx + 0x90]',
            0x5ED660: 'call eax',
            0x602CCE: 'mov dword ptr [ecx + 0x1cb4], edx',
            0x602CDA: 'mov dword ptr [eax + 0x1cb8], ecx',
            0x8430D5: 'lea edx, [ebp - 8]',
            0x8430D9: 'call 0xfe0cc4',
            0x8430E4: 'add eax, 4',
            0x8430F3: 'add edx, 0x570',
            0x8430FA: 'call 0xfe0cc4',
            0x843105: 'add eax, 4',
            0x843114: 'add edx, 0x574',
            0x84311B: 'call 0xfe0cc4',
            0x84312F: 'mov edx, dword ptr [ecx + 0x574]',
            0x84313B: 'mov ecx, dword ptr [eax + 0x570]',
            0x843166: 'mov dword ptr [eax + 0x1cb4], ecx',
            0x843172: 'mov dword ptr [edx + 0x1cb8], eax',
            0x84317B: 'call 0x831840',
            0x843183: 'call 0x82ba60',
            0x937650: 'cmp dword ptr [ebp - 8], -1',
            0x937654: 'jne 0x93769a',
            0x93765B: 'call 0x935890',
            0x937662: 'je 0x93769a',
            0x937695: 'call 0x5e9920',
            0x9376C8: 'mov dword ptr [ecx + 0x1cb4], edx',
            0x9376D4: 'mov dword ptr [eax + 0x1cb8], ecx',
            0x9376DD: 'call 0x936cf0',
            0x9376E7: 'call 0x936b20',
        },
    )
    witnesses(
        c,
        {
            349970: '7348',
            349971: '7352',
            599861: 'a2 + 4',
            599862: 'a2 + 8',
            599866: '7348',
            599867: '7352',
            599868: '831840',
            599869: '82BA60',
            712451: '935890',
            712457: 'T_MSG_PRACTICEROOM_ERR_01',
            712464: '7348',
            712465: '7352',
        },
    )
    selected = {r.fn: r for r in routes if r.scope == 'Common' and r.op == 8805}
    require(set(selected) == {0x602C40, 0x8430C0, 0x9375F0}, '8805 readers')
    lines = table('分支', '讀者', '首欄', '+4', '+8', '寫 I+7348', '寫 I+7352')
    for fn, a, b in (
        (0x602C40, 0x602CCE, 0x602CDA),
        (0x8430C0, 0x843166, 0x843172),
        (0x9375F0, 0x9376C8, 0x9376D4),
    ):
        r = selected[fn]
        sites = reads(c, fn, r.arg)
        require(r.pc == 0x5ED660 and [w for _, w in sites] == ['4'] * 3, 'v36 dispatch and widths')
        cols = (r.note, f'{fn:X}', *(f'{pc:X}' for pc, _ in sites), f'{a:X}', f'{b:X}')
        record('room-8805', f'{r.entry:X}', f'{r.pc:X}', *cols)
        lines.append(row(*cols))
    key, line, value = translated(c, sc, 0x937672)
    return [
        '## 收 8805 要從 Common 找',
        '',
        '`5ED660` 呼當前物件的 v36。三個候選都讀 4、4、4 B。',
        *lines,
        '',
        '- Room 的第一個 DWORD 在 PE 進暫存，C 沒列這次複製；其後兩個值依序寫 S+1392、1396，再寫 I 兩欄，`831840 → 82BA60`。另有 [4010](room-settings.md) 的 +75、+79 也寫這兩對欄位。',
        f'- 工廠 60 GamePlayGround 才有首值 −1 且 `935890(0)` 非零時的 {key}（L{line}「{value}」）。提示後仍接 I 的寫點。不能把這個條件或提示套到 Room。',
    ]


def report(c, sc, routes, record, check):
    values, description = labels(c, sc, record)
    document(
        'practice',
        '練習模式｜兩組重疊鍵、設定與收件',
        (
            bindings(c, sc, record),
            gates(c, record),
            description,
            buttons(c, record, values),
            readers(c, sc, routes, record),
        ),
        check,
    )
