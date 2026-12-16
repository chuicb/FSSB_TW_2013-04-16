"""Loading: local progress digits and remote per-name rows use different commands, stores and draw paths."""

from itertools import product

from client import instructions, require, row, table
from creation_ui import csv, witnesses
from lobby_ui import panel, sends
from room_entry import resource
from room_loading import DIR
from room_probe import dispatch, document, translated
from ui_calls import literal_lookups
from wire import reads

TABLES = {
    'room-progress-panels': 'source child id images targets nameCells percentCells fullNames fullPercents',
    'room-progress-digits': 'image file rect label sha256',
    'room-progress': 'integer hundreds tens ones id bytes',
    'room-progress-text': 'second keyVA key textLine text',
    'room-7304': 'step incoming value before148 action list refresh',
    'room-progress-rows': 'layout4760 type4740 flags field6744 state268 short710 index value slot text',
}
PROGRESS = 'vartexgroup_progress'
ATLAS = DIR + 'loading_01.png'
DIGEST = '34979d93f08075032fe322e914faee62d576d084e3d587f4f670275236d96850'


def digits(value):
    """Already-converted integer in the illustrated range, not an input clamp."""
    require(isinstance(value, int) and 0 <= value <= 100, 'progress example')
    high, rest = divmod(value, 100)
    mid, low = divmod(rest, 10)
    return (high + 1 if high else 0, mid + 1 if high or mid else 0, low + 1), 7303 if value % 10 == 0 else None


def seed(names, local, room_type):
    return () if room_type == 64 else tuple((name, 0) for name in names if name != local)


def update(items, local, name, value, active):
    """Command 3 only. The test for refresh is outside the test for a nonlocal name."""
    refresh = active == 1
    if name == local:
        return items, 'self', refresh
    for i, (key, _) in enumerate(items):
        if key == name:
            return (*items[:i], (name, value), *items[i + 1 :]), 'replace', refresh
    return (*items, (name, value)), 'append', refresh


def remote(layout, room_type, flags, observer, state, short, index, value):
    """Matched unique name, both controls bound. Return the requested slot and percentage string."""
    require(0 <= index < (9 if layout == 2 else 5), 'remote row example')
    hide = flags and (observer == 1 or state == 2)
    if layout == 2:
        return 8 - index, '' if hide else f'{value}%'
    if hide:
        return 4 - index, ''
    slot = (5 if room_type & 0x20 else 4) - index
    if room_type & 0x27:
        return slot, ''
    if room_type == 128 and short:
        return slot, '100%'
    return slot, f'{value}%'


def panels(c, sc, record):
    require(sc.digests[ATLAS] == DIGEST and sc.images[ATLAS] == (512, 512), 'reviewed loading sheet')
    require(
        (0x6EB82D, PROGRESS) in {(pc, name) for _, pc, name in literal_lookups(c, 0x6EB7A0)}, 'digit lookup'
    )
    fields = ('text_gameid', 'text_progress', 'text_gameidfull', 'text_progressfull')
    for fn in (0x6EBF30, 0x6EC2D0):
        require(set(fields) <= {name for _, _, name in literal_lookups(c, fn)}, f'{fn:X}: both groups')
    controls = []
    for source in sorted(p for p in sc.interfaces if p.startswith(DIR)):
        w = panel(sc, source)
        if PROGRESS not in w:
            continue
        item = w[PROGRESS]
        require(item.tag == 'spritevartexgroup' and len(item.sources) == 11 and len(item.targets) == 3, source)
        cells = tuple(len(w[name].targets) for name in fields)
        require(cells == (6, 6, 10, 10), source)
        record(
            'room-progress-panels', source, item.index, PROGRESS, len(item.sources), len(item.targets), *cells
        )
        controls.append(item)
    require(len(controls) == 19 and all(w.sources == controls[0].sources for w in controls), 'same 11 sources')
    for i, (_, raw, rect) in enumerate(controls[0].sources):
        expected = f'{111 + (i - 1) * 23} 329 22 30' if i else '106 332 0 0'
        require(raw.removeprefix('./').lower() == ATLAS and rect == expected, rect)
        record('room-progress-digits', i, ATLAS, rect, i - 1 if i else '空', DIGEST)
    return [
        '## 自己是三格圖，別人是兩組文字',
        '',
        '讀 `ui_loading` 下的全部介面定義，19 份有 `vartexgroup_progress`。三個目標、11 個相同圖源。按 `loading_01.png` 的框目視核字並固定 SHA-256：圖 0 零面積，圖 1…10 是 **0…9**，並非圖 0 畫數字 0。',
        '',
        '同 19 份另有 `text_gameid / text_progress` 各六格、`text_gameidfull / text_progressfull` 各十格。只驗定義，不以此宣稱全部都會被[載入](room-loading.md)。',
    ]


def local(c, sc, record):
    witnesses(
        c,
        {
            450864: 'if ( *((_DWORD *)a1 + 36) != 0 )',
            450869: 'case 1:',
            450871: '*(float *)a4',
            450873: 'a4 + 4',
            450875: PROGRESS,
            450876: '(int)v38',
            450878: 'v6 / 100',
            450879: 'v6 / 10 % 10',
            450880: 'v6 % 10',
            450889: 'v46 % 10 == 0',
            450894: 'v34 = v46',
            450897: 'sub_C6E600(7303,',
            450901: 'v41 == 1',
            450908: 'v41 == 2',
            450981: 'text_loading',
            451069: '0.0',
            451070: '= 3',
            451075: '1,',
            450479: '100.0',
            450480: '0.0',
            450482: '[40])',
        },
    )
    instructions(
        c,
        {
            0x6EB7C3: 'cmp dword ptr [eax + 0x90], 0',
            0x6EB7CA: 'jne 0x6eb7d1',
            0x6EB7CC: 'jmp 0x6ebde3',
            0x6EB7DC: 'cmp dword ptr [ebp + 8], 1',
            0x6EB7E0: 'jne 0x6ebb78',
            0x6EB7E6: 'mov ecx, dword ptr [ebp + 0xc]',
            0x6EB7F2: 'lea eax, [ebp - 0x24]',
            0x6EB7F6: 'call 0xfe0cc4',
            0x6EB801: 'add ecx, 4',
            0x6EB80D: 'lea eax, [ebp - 0x18]',
            0x6EB811: 'call 0xfe0cc4',
            0x6EB835: 'fld dword ptr [ebp - 0x24]',
            0x6EB838: 'call 0xfe0cf0',
            0x6EB83D: 'mov dword ptr [ebp - 4], eax',
            0x6EB844: 'mov ecx, 0x64',
            0x6EB849: 'idiv ecx',
            0x6EB852: 'mov ecx, 0xa',
            0x6EB857: 'idiv ecx',
            0x6EB85F: 'idiv ecx',
            0x6EB861: 'mov dword ptr [ebp - 0x14], edx',
            0x6EB86D: 'idiv ecx',
            0x6EB872: 'push 0',
            0x6EB874: 'push 0',
            0x6EB879: 'call 0xc415f0',
            0x6EB87E: 'push 0',
            0x6EB880: 'push 1',
            0x6EB885: 'call 0xc415f0',
            0x6EB88A: 'push 0',
            0x6EB88C: 'push 2',
            0x6EB891: 'call 0xc415f0',
            0x6EB896: 'cmp dword ptr [ebp - 0x10], 0',
            0x6EB89A: 'je 0x6eb8ad',
            0x6EB89F: 'add edx, 1',
            0x6EB8A8: 'call 0xc415f0',
            0x6EB8AD: 'cmp dword ptr [ebp - 0x14], 0',
            0x6EB8B1: 'jne 0x6eb8b9',
            0x6EB8B3: 'cmp dword ptr [ebp - 0x10], 0',
            0x6EB8B7: 'je 0x6eb8ca',
            0x6EB8BC: 'add eax, 1',
            0x6EB8C5: 'call 0xc415f0',
            0x6EB8CD: 'add ecx, 1',
            0x6EB8D6: 'call 0xc415f0',
            0x6EB8DB: 'mov eax, dword ptr [ebp - 4]',
            0x6EB8DF: 'mov ecx, 0xa',
            0x6EB8E4: 'idiv ecx',
            0x6EB8E6: 'test edx, edx',
            0x6EB8E8: 'jne 0x6eb989',
            0x6EB912: 'push 4',
            0x6EB914: 'lea eax, [ebp - 4]',
            0x6EB91F: 'call 0xfe0cc4',
            0x6EB955: 'call 0xc6e600',
            0x6EB989: 'cmp dword ptr [ebp - 0x18], 1',
            0x6EB98D: 'jne 0x6eb9d1',
            0x6EB9C7: 'call 0x6ebe00',
            0x6EB9D1: 'cmp dword ptr [ebp - 0x18], 2',
            0x6EB9D5: 'jne 0x6eba6f',
            0x6EBA6A: 'call 0x6ebe00',
            0x6EBE13: 'call 0xc3b7f0',
            0x6EBE1A: 'call 0xc440e0',
            0x6EC222: 'fldz',
            0x6EC224: 'fstp dword ptr [ebp - 4]',
            0x6EC227: 'mov dword ptr [ebp - 0x2014], 3',
            0x6EC24A: 'call 0xfe0cc4',
            0x6EC271: 'call 0xfe0cc4',
            0x6EC29E: 'push 1',
            0x6EC2AE: 'mov eax, dword ptr [edx + 0xa0]',
            0x6EC2B4: 'call eax',
            0x6EA4C3: 'fld dword ptr [0x107cf10]',
            0x6EA4CF: 'mov dword ptr [ebp - 0x2064], 0',
            0x6EA4F5: 'call 0xfe0cc4',
            0x6EA51C: 'call 0xfe0cc4',
            0x6EA549: 'push 1',
            0x6EA559: 'mov eax, dword ptr [edx + 0xa0]',
            0x6EA55F: 'call eax',
        },
    )
    require(c.u32(0x107CF10) == 0x42C80000, '100f')
    sends(c, {0x6EB955: (7303, 4)})
    lines = table('第二個 DWORD', '取鍵', '鍵', '台版行', '寫 text_loading')
    for i, pc in enumerate((0x6EB99A, 0x6EBA3D), 1):
        key, line, value = translated(c, sc, pc)
        record('room-progress-text', i, f'{pc:X}', key, line, value)
        lines.append(row(i, f'{pc:X}', key, line, value))
    results = table('整數', '百位圖', '十位圖', '個位圖', '呼 7303')
    for v in range(101):
        ids, op = digits(v)
        record('room-progress', v, *ids, op, 4 if op else None)
        if v in (0, 1, 9, 10, 11, 90, 99, 100):
            results.append(row(v, *ids, int(bool(op))))
    return [
        '## Loading.v40(1) 可以在 0 時送 7303',
        '',
        '工廠 4，D+144 非空。命令 1 收兩個 4 B 本機欄位，第一個按 float 載入，再轉為整數。先對三格各設圖 0，必要時補百、十位，個位必寫。',
        *results,
        '',
        '`6EB8E4` 除 10 的餘數為 0，`6EB955` 送 7303 的 4 B 是**轉換後的整數**。這裡沒有與上次整數比對。0…100 是算例範圍，不是已找到的夾限。',
        *lines,
        '',
        '只有這兩個第二值在這段改 `text_loading`。例 `6EBF30` 的 `6EC2B4` 呼 v40(1)，內容 (0.0, 3)；[第一輪載入](room-complete.md)的 `6EA55F` 是 (100.0, 0)。兩者都可到 7303，都不選上表文字。**不是送了 7303 就完成開局**。',
    ]


def incoming(c, routes, record):
    dispatch(c, routes, 7304, 0x835F40, ())
    resource(c, 0x835F95, 4, 11)
    require(
        reads(c, 0x6EB7A0, 2) == [(0x6EB7F6, '4'), (0x6EB811, '4'), (0x6EBC2A, '15'), (0x6EBC51, '4')],
        'Loading physical copies',
    )
    witnesses(
        c,
        {
            593788: '(v7, 3, a2, a3)',
            450944: 'case 3:',
            450946: 'memcpy(Str2',
            450948: 'a4 + 15',
            450951: '+ 4057)',
            450953: 'sub_5F7F20(',
            450954: 'if ( result == (unsigned __int8 *)1 )',
            450955: 'sub_6EC2D0(',
            344523: '+ 148',
            450995: 'strcmp(i + 8',
            450997: '+ 6) = a3',
            451003: 'sub_6ECF70(this + 63',
            450015: 'sub_6EBF30(',
            450016: 'sub_6EC2D0(',
            451029: '+ 252',
            451032: '+ 4740) != 64',
            451035: 'sub_5A8B70(',
            451038: '+ 4057)',
            451041: 'v15 = 0',
            451042: 'sub_6ECF70(',
            451377: '+ 1) = 0',
            451401: '+ 4) = v5',
            451428: 'v7 + 2',
            451450: 'a2[4] = a3[4]',
        },
    )
    instructions(
        c,
        {
            0x835FA7: 'movzx ecx, word ptr [ebp + 0xc]',
            0x835FAB: 'push ecx',
            0x835FAC: 'mov edx, dword ptr [ebp + 8]',
            0x835FAF: 'push edx',
            0x835FB0: 'push 3',
            0x835FBA: 'mov eax, dword ptr [edx + 0xa0]',
            0x835FC0: 'call eax',
            0x6EBC07: 'cmp dword ptr [ebp + 8], 3',
            0x6EBC0B: 'jne 0x6ebce6',
            0x6EBC11: 'mov edx, dword ptr [ebp + 0xc]',
            0x6EBC1A: 'push 0xf',
            0x6EBC2A: 'call 0xfe0cc4',
            0x6EBC38: 'add edx, 0xf',
            0x6EBC41: 'push 4',
            0x6EBC51: 'call 0xfe0cc4',
            0x6EBC9A: 'add edx, 0xfd9',
            0x6EBCA1: 'call 0xfe0dc6',
            0x6EBCAB: 'je 0x6ebcc6',
            0x6EBCC1: 'call 0x6ebe30',
            0x6EBCCC: 'call 0x5f7f20',
            0x6EBCD1: 'cmp eax, 1',
            0x6EBCD4: 'jne 0x6ebce1',
            0x6EBCDC: 'call 0x6ec2d0',
            0x5F7F2A: 'movzx eax, byte ptr [eax + 0x94]',
            0x6EBE4D: 'mov ecx, dword ptr [eax + 0xfc]',
            0x6EBEB1: 'add edx, 8',
            0x6EBEBF: 'call 0xfe0dc6',
            0x6EBEC9: 'jne 0x6ebed6',
            0x6EBED1: 'mov dword ptr [edx + 0x18], eax',
            0x6EBED4: 'jmp 0x6ebf1e',
            0x6EBEE0: 'call 0xfe0da8',
            0x6EBEEB: 'mov dword ptr [ebp - 0xc], eax',
            0x6EBEF1: 'add ecx, 0xfc',
            0x6EBF19: 'call 0x6ecf70',
            0x6E92EC: 'call 0x6ebf30',
            0x6E92F7: 'call 0x6ec2d0',
            0x6EBF53: 'add ecx, 0xfc',
            0x6EBF59: 'call 0x6ecee0',
            0x6EBF95: 'cmp dword ptr [edx + 0xc], 0x40',
            0x6EBF9B: 'jmp 0x6ec2b6',
            0x6EBFD4: 'call 0x5a8b70',
            0x6EBFEE: 'call 0x5a8bc0',
            0x6EC031: 'add ecx, 0xfd9',
            0x6EC042: 'call 0xfe0dc6',
            0x6EC04C: 'jne 0x6ec050',
            0x6EC04E: 'jmp 0x6ebfe1',
            0x6EC069: 'mov dword ptr [ebp - 0x2028], 0',
            0x6EC0BF: 'call 0x6ecf70',
            0x6ECF09: 'mov dword ptr [eax], edx',
            0x6ECF15: 'mov dword ptr [ecx + 4], eax',
            0x6ECF1B: 'mov dword ptr [ecx + 4], 0',
            0x6ECF53: 'call 0xfe0bb6',
            0x6ECF91: 'call 0x6ed030',
            0x6ECFE5: 'mov dword ptr [edx + 4], eax',
            0x6ECFF7: 'mov dword ptr [eax], ecx',
            0x6ED07B: 'mov dword ptr [eax], ecx',
            0x6ED083: 'mov dword ptr [edx + 4], eax',
            0x6ED098: 'call 0x6ed100',
            0x6ED120: 'mov dword ptr [eax], ecx',
            0x6ED137: 'mov dword ptr [eax + 0x10], edx',
        },
    )
    lines = table('步', '名字', '值', 'D+148', '操作', 'D+252 示意', '呼重畫')
    items = seed(('Me', 'A', 'B'), 'Me', 0)
    for j, (name, value, active) in enumerate(
        (('A', 40, 0), ('Me', 90, 1), ('C', 20, 1), ('A', 10, 1), ('B', 100, 2)), 1
    ):
        items, action, refresh = update(items, 'Me', name, value, active)
        state = csv(f'{a}:{b}' for a, b in items)
        args = j, name, value, active, action, state, int(refresh)
        record('room-7304', *args)
        lines.append(row(*args))
    return [
        '## 7304 要看命令 3，不能把四次複製相加',
        '',
        'Room `80D838 → 835F40` 轉原資料和長度給工廠 4，呼 v40(**3**)。兩次讀是 `6EBC2A:15` 名、`6EBC51:4` 值，共 **19 B**。前兩次 4 B 屬命令 1。',
        '',
        'v41 也有 `6E92EC → 6EBF30`：先 `6ECEE0` 清 D+252 串列，I+4740≠64 才用 [I 的名單](room-roster.md) 補上非本機名和值 0，才有上面的 (0.0, 3)。v41 在 `6E92F7` 另呼一次 `6EC2D0`。',
        '',
        '命令 3 用 `strcmp` 比 I+4057。非本機才 `6EBE30` 逐節點比 +8 的名字，命中首筆改節點 +24，未命中 `6ECF70` 追加。**另查** `5F7F20()` 即 D+148 是否恰為 1 才呼 `6EC2D0`。取本機 Me、初列 A:0,B:0，假設已走進命令 3：',
        *lines,
        '',
        '步 1 可改不畫；步 2 可不改就畫；步 4 從 40 降到 10。這裡不保證實際收件順序，也不把未見的名字當成 I 的新成員。',
    ]


def rows(c, record):
    witnesses(
        c,
        {
            451049: 'Value < 9',
            451061: 'j < 5',
            451118: '+ 4760) == 2',
            451122: 'Value < 10',
            451144: '8 - v30',
            451146: '&Comp',
            451153: '%d%%',
            451195: 'k < 6',
            451208: '11B687C != 0 || dword_11B69A8 != 0',
            451210: '+ 6744) == 1',
            451211: '== 2',
            451213: '4 - k',
            451219: '& 0x20',
            451223: '& 0x27',
            451230: '== 128',
            451237: '100%%',
            451289: '+ 355) != 0',
            451290: '100%%',
            451308: '4 - k',
        },
    )
    instructions(
        c,
        {
            0x6EC100: 'cmp dword ptr [ebp - 0x2090], 2',
            0x6EC154: 'cmp dword ptr [ebp - 0x2044], 9',
            0x6EC1E1: 'cmp dword ptr [ebp - 0x2050], 5',
            0x6EC314: 'mov edx, dword ptr [ecx + 0x1298]',
            0x6EC320: 'cmp dword ptr [ebp - 0xa0], 2',
            0x6EC365: 'cmp dword ptr [ebp - 0x34], 0xa',
            0x6EC462: 'cmp dword ptr [0x11b687c], 0',
            0x6EC46B: 'cmp dword ptr [0x11b69a8], 0',
            0x6EC4A3: 'mov dl, byte ptr [ecx + 0x1a58]',
            0x6EC4B6: 'cmp eax, 1',
            0x6EC4C0: 'call 0xa01000',
            0x6EC4C5: 'cmp eax, 2',
            0x6EC4D7: 'mov edx, 8',
            0x6EC4DC: 'sub edx, dword ptr [ebp - 0x10]',
            0x6EC4EE: 'push 0x111c4bc',
            0x6EC537: 'push 0x1090aa8',
            0x6EC65C: 'push 0x1090aa8',
            0x6EC6C1: 'cmp dword ptr [ebp - 0x48], 0',
            0x6EC6C7: 'cmp dword ptr [ebp - 0x40], 0',
            0x6EC6E4: 'cmp dword ptr [ebp - 0x4c], 6',
            0x6EC722: 'mov edx, dword ptr [ecx + 0xfc]',
            0x6EC7B1: 'cmp dword ptr [0x11b687c], 0',
            0x6EC7BA: 'cmp dword ptr [0x11b69a8], 0',
            0x6EC7F2: 'mov dl, byte ptr [ecx + 0x1a58]',
            0x6EC805: 'cmp eax, 1',
            0x6EC814: 'cmp eax, 2',
            0x6EC820: 'mov edx, 4',
            0x6EC846: 'mov edx, 4',
            0x6EC896: 'and edx, 0x20',
            0x6EC8A2: 'mov ecx, 5',
            0x6EC8BC: 'mov eax, 4',
            0x6EC8FE: 'and edx, 0x27',
            0x6EC966: 'cmp dword ptr [ecx + 0x1284], 0x80',
            0x6EC9B6: 'call 0xfe0dc6',
            0x6EC9C5: 'movsx edx, word ptr [ecx + 0x2c6]',
            0x6EC9D0: 'push 0x109363c',
            0x6EC9EA: 'push 0x1090aa8',
            0x6ECB11: 'and edx, 0x20',
            0x6ECB1A: 'mov ecx, 5',
            0x6ECB31: 'mov eax, 4',
            0x6ECBE9: 'and edx, 0x27',
            0x6ECC66: 'cmp dword ptr [ecx + 0x1284], 0x80',
            0x6ECCD8: 'call 0xfe0dc6',
            0x6ECCE7: 'movsx ecx, word ptr [eax + 0x2c6]',
            0x6ECCF2: 'push 0x109363c',
            0x6ECD0C: 'push 0x1090aa8',
            0x6ECD6A: 'and edx, 0x20',
            0x6ECD73: 'mov ecx, 5',
            0x6ECD8A: 'mov eax, 4',
        },
    )
    lines = table('4760', '4740', 'F', '6744', 'Q', 'R+710', '格', '文字')
    wanted = {
        (0, 0, 1, 0, 0, 0),
        (0, 32, 1, 0, 0, 0),
        (0, 32, 1, 1, 0, 0),
        (0, 128, 1, 0, 0, 0),
        (0, 128, 1, 0, 0, 1),
        (0, 128, 1, 0, 2, 1),
        (0, 128, 0, 0, 2, 1),
        (2, 128, 1, 0, 0, 1),
        (2, 32, 1, 0, 0, 0),
        (2, 0, 1, 1, 0, 0),
    }
    for args in product((0, 2), (0, 16, 32, 128), (0, 1), (0, 1), (0, 2), (0, 1)):
        slot, value = remote(*args, 0, 30)
        record('room-progress-rows', *args, 0, 30, slot, value)
        if args in wanted:
            lines.append(row(*args, slot, value or '空'))
    return [
        '## 同樣存 30，怎麼顯示 100%',
        '',
        '取 `6EC2D0` 迴圈首筆 k=0，已綁元件、同名唯一且 [R](room-roster.md) 命中。**本表 F** 是 `11B687C` 或 `11B69A8` 非零，與 Room 的 Ready 開關不同。Q 是[另讀的狀態](room-transition.md)。',
        *lines,
        '',
        '- `6EBF30` 的 `C44330(…,17)` 上界 5 或 9。重畫清空的上界卻是 6 或 10。I+4760=2 用 full 的 8−k；一般是 4−k。',
        '- F 開且（I+6744=1 或 Q=2），保留名字、進度文字空。否則 full 格按值顯示；一般若 I+4740 含 bit `0x20` 改用 5−k，與 `0x27` 相交則文字空。',
        '- 一般組房型 128 還按名字查 R+710 的 short，**非零用固定 100%**。沒有看到在這個格式化點把節點 +24 改成 100。這也不是 [S+1853 的等待判斷](room-wait.md)。',
    ]


def report(c, sc, routes, record, check):
    document(
        'progress',
        '進度｜7303 的三個圖號和 7304 的異名列',
        [panels(c, sc, record), local(c, sc, record), incoming(c, routes, record), rows(c, record)],
        check,
    )
