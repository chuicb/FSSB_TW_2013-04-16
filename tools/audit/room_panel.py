"""Room control bindings, reviewed atlas crops, and three writers to S+316+72k."""

import re
from itertools import product

from client import instructions, require, row, table
from creation_ui import csv, witnesses
from lobby_ui import panel
from room_probe import ENTER, FREE, MAIN, at, dispatch, document
from ui_calls import literal_lookups

TABLES = {
    'room-groups': 'source child id cells lookupVA lookupLine childVA storeVA storeLine field kind gate',
    'room-targets': 'source child id cell field rect',
    'room-icons': 'source child id image file rect label sha256',
    'room-badges': 'mode chief local cell limit1968 chiefImage teamImage combos',
    'room-position-cases': 'id dispatchVA key index caseVA callVA image label',
    'room-positions': 'mode flag5714 input first8024 key8024 image8024 label8024 temp829260 image829260 label829260',
}
ART = {
    'ui_lobby/lobby_roomlist.png': 'e3c31057ab29e026a900b64419d12520412b7d342dcb4f7be1e5b84be51f8ee8',
    'ui_result/newpopresult_button01.png': '93e2c2c24a8ea6be33e5ac6ab50d49f5abb31399665145c24c8a674f0b32fbaa',
    'ui_room/match_selectpop02.png': '82c036fe0aee560d6a5123e4d7de96a3b0c7b798f5b422b7f6f62431c4b9bacf',
    'ui_room/match_teampop2.png': '3c804a16eab97fa41df04d624eca0d4e3f2b3bce6936e1c04dc75568c20aba4c',
    'ui_room/match_teampop3.png': 'f1873038e897cdff67c8b6562f16084bafd1ad86db0804f185801dd36596db9c',
    'ui_singleplay/training_base02.png': 'bb0df70e84a48b6fe7204d79c609ea52ce7782427333db19730f870451e01b42',
    'ui_totalicon/null.png': '7f9d691fc81269020c425bc91284236ee017f549b066152bf95ba9b9eff5cc9a',
}
POSITIONS = ('C', 'F', 'G', 'PF', 'SF', 'PG', 'SG')
# Labels are visual transcriptions pinned to both the BML and atlas hashes, not OCR.
LABELS = {
    MAIN: {
        24: ('空框', '空框', 'CLOSED'),
        25: ('null', 'WAITING...'),
        26: ('空框', '正在等待其他玩家（紅）', '正在等待其他玩家（藍）'),
        29: ('空框', '房長', '房長'),
        30: ('空框', '隊長'),
        37: ('空框', 'All', *POSITIONS, '−', 'SG/SF', 'PF/C'),
        82: ('換到另一隊', '空框'),
        84: ('遊戲開始', '遊戲開始（灰）'),
        86: ('暫停', '暫停（灰）'),
    },
    FREE: {
        13: ('空框', '空框', 'CLOSED'),
        15: ('空框', *POSITIONS, '−'),
        16: ('空框', '房長', '房長'),
        18: ('空框', 'LEFT SIDE', 'RIGHT SIDE'),
    },
}
# Child indices for normal/practice; lookup, C line; element call and store (or group store); C line, offset.
GROUPS = (
    (24, None, 0x806F57, 574045, 0x807654, 0x807665, 574155, 288),
    (None, 13, 0x806F57, 574045, 0x807630, 0x807641, 574151, 288),
    (25, None, 0x807071, 574066, 0x8076DA, 0x8076BC, 574158, 328),
    (26, None, 0x80705B, 574065, 0x807695, 0x8076A6, 574157, 304),
    (27, 19, 0x807F87, 574280, 0x807F8E, None, None, None),
    (28, None, 0x807084, 574067, 0x80759C, 0x8075AD, 574144, 312),
    (None, 17, 0x806FFC, 574058, 0x80759C, 0x8075AD, 574144, 312),
    (29, 16, 0x806F1E, 574042, 0x80757D, 0x80758E, 574143, 296),
    (30, None, 0x806F31, 574043, 0x807673, 0x807684, 574156, 300),
    (37, 15, 0x806F44, 574044, 0x8075BB, 0x8075CC, 574145, 316),
    (44, 20, 0x806FC7, 574054, 0x8075E3, 0x8075F4, 574147, 324),
    (None, 18, 0x806FE9, 574057, 0x807611, 0x807622, 574150, 320),
)


def groups(c, sc, record):
    instructions(
        c,
        {
            0x806FD5: 'cmp dword ptr [eax + 0x4cc], 5',
            0x806FDC: 'jne 0x807018',
            0x8073CE: 'cmp dword ptr [ebp - 0x18], 0xa',
            0x8073D8: 'cmp dword ptr [ebp - 0x18], 5',
            0x8073E4: 'cmp dword ptr [edx + 0x4cc], 5',
            0x8073ED: 'jmp 0x807826',
            0x8073FA: 'imul eax, eax, 0x48',
            0x8075D3: 'cmp dword ptr [0x11b6aa0], 0',
            0x8075DA: 'je 0x8075fb',
            0x807601: 'cmp dword ptr [eax + 0x4cc], 5',
            0x807608: 'jne 0x80764d',
            0x807648: 'jmp 0x807821',
            0x8076B0: 'imul eax, eax, 0x48',
            0x8076B9: 'mov edx, dword ptr [ebp - 0x68]',
            0x8076BC: 'mov dword ptr [ecx + eax + 0x148], edx',
            0x8076D3: 'mov ecx, dword ptr [edx + ecx + 0x148]',
            0x807713: 'call 0xc415f0',
            0x807724: 'mov byte ptr [edx + ecx + 0x14c], 0',
            0x807F54: 'cmp dword ptr [ebp - 0x18], 0xa',
            0x807F5E: 'cmp dword ptr [ebp - 0x18], 5',
            0x807F6A: 'cmp dword ptr [edx + 0x4cc], 5',
            0x807F7B: 'push eax',
            0x807F8C: 'mov ecx, eax',
            0x807F99: 'push 0',
            0x807FAC: 'call eax',
        },
    )
    witnesses(
        c,
        {
            574118: 'k < 10',
            574159: 'C41690',
            574161: 'C415F0',
            574277: 'k < 10',
            574281: 'C41690',
            1078326: 'itoa',
            1078864: 'itoa',
        },
    )
    lookups = {pc: (i, k) for i, pc, k in literal_lookups(c, ENTER)}
    code = c.asm(ENTER)
    lines = table('組名', 'TWN / Free', '取組', '取子件', '存入', 'S+', '存什麼')
    views = {p: panel(sc, p) for p in (MAIN, FREE)}
    for a, b, pc, line, child, store, stline, field in GROUPS:
        i, name = lookups[pc]
        witnesses(c, {line: f'"{name}"'})
        _, j = at(c, child)
        target = '0xc422e0' if field == 312 else '0xc41690'
        require(code[j][1:] == ('call', target), f'{child:X}: child call')
        if field:
            slot = code[i + 1][2].split(',')[0]
            require(code[i + 1][1:] == ('mov', slot + ', eax') and slot.startswith('dword ptr [ebp - '), name)
            witnesses(c, {stline: f'72 * k + {field}'})
            if field == 328:
                require(slot == 'dword ptr [ebp - 0x68]', name)
            else:
                require(code[j - 1][1:] == ('mov', 'ecx, ' + slot), f'{child:X}: group local')
                reg = code[j - 3][2].split(',')[0]
                require(
                    code[j - 3][1:] == ('mov', f'{reg}, dword ptr [ebp - 0x18]')
                    and code[j - 2][1:] == ('push', reg),
                    name,
                )
                v, op, z = code[j + 4]
                require(
                    (v, op) == (store, 'mov')
                    and re.fullmatch(r'dword ptr \[e.x \+ e.x \+ ' + hex(field) + r'\], eax', z)
                    and code[j + 2][1] == 'imul'
                    and code[j + 2][2].endswith(', 0x48'),
                    f'{store:X}: indexed element',
                )
        kind = '整組' if field == 328 else '子件' if field else '只取用'
        gate = '11B6AA0≠0' if field == 324 else ''
        for p, num, n in ((MAIN, a, 10), (FREE, b, 6)):
            if not num:
                continue
            t = views[p][name]
            require((t.index, len(t.targets)) == (num, n), name)
            record(
                'room-groups',
                p,
                num,
                name,
                n,
                f'{pc:X}',
                line,
                f'{child:X}',
                f'{store:X}' if store else None,
                stline,
                field,
                kind,
                gate,
            )
            for k, (_, rect) in enumerate(t.targets):
                record('room-targets', p, num, name, k, field + 72 * k if field else None, rect)
        lines.append(
            row(
                name.removeprefix('vartexgroup_'),
                f'{a or "–"} / {b or "–"}',
                f'{pc:X}',
                f'{child:X}',
                f'{store:X}' if store else '–',
                field or '–',
                kind + ('，' + gate if gate else ''),
            )
        )
    return [
        '## 一格 72 B，並非每一欄都存子件',
        '',
        '工廠 3 v41 `806050`。以 `C3B7F0` 的 ID、存放群組的暫存、取子件和回存指令對 BML。TWN 十格，FreeCourt 六格，`S+` 欄還要加 72k。`room-targets.tsv` 保留定義矩形，不是移動後座標。',
        *lines,
        '',
        '`text_gameid` 用 `C422E0`，餘用 `C41690`，兩者都把索引轉成十進位字串。`wait` 先存組，再取其中第 k 個，另有 S+332+72k 的 byte。`ping` 此圈直接對子件呼 v9(0)。',
    ]


def icons(sc, record):
    lines = table('版面', '子項', 'ID', '圖號從 0 起')
    for p, sha in (
        (MAIN, '829bd3444ca9ef8fe604b8b93fcd0888ec1fe85d24f15581af4d84b8b5976d4d'),
        (FREE, '5d284842214101db6a0dd097d0f5d3f62a419d86e6789e0bc1c7952cb923b164'),
    ):
        require(sc.digests[p] == sha, f'{p}: image order')
        w = panel(sc, p)
        for name, t in w.items():
            if t.index not in LABELS[p]:
                continue
            labels = LABELS[p][t.index]
            for i, ((_, path, rect), label) in enumerate(zip(t.sources, labels, strict=True)):
                key = path.removeprefix('./').lower()
                require(sc.digests[key] == ART[key], key)
                x, y, b, h = map(int, rect.split())
                if b * h:
                    width, height = sc.images[key]
                    require(0 <= x < x + b <= width and 0 <= y < y + h <= height and label != '空框', key)
                else:
                    require(label == '空框', key)
                record('room-icons', p, t.index, name, i, key, rect, label, ART[key])
            lines.append(
                row(
                    'TWN' if p == MAIN else 'Free',
                    t.index,
                    name.removeprefix('vartexgroup_'),
                    '、'.join(labels),
                )
            )
        require(
            w['vartexgroup_chief'].sources[1:] == (w['vartexgroup_chief'].sources[1],) * 2, 'same chief crop'
        )
    return [
        '## 圖集核對',
        '',
        '逐張對裁切範圍讀字，重建時核原圖及 BML SHA。空框是來源寬高為零；null 是指向 null.png；不是以顏色猜使用權限。按鈕列的是來源次序。',
        *lines,
        '',
        '在[排格](room-slots.md)的普通窄版，隊 −1 才選 slot 圖 2，其餘先選 0，本機名再選 1。無人且隊 0、1，slotwait 選隊+1。它不是顯示 WAITING... 的 wait 組。',
    ]


def badges(mode, chief, local, cell, limit):
    """Requests on 829260, from its own reset pass; not final compositing or click permission."""
    owner = int(chief == 1)
    captain = None if mode == 5 else int(chief == 2 or (owner and mode not in (0, 4)))
    buttons = ()
    if chief == 2 and local and cell < limit and mode not in (0, 2, 4, 5):
        buttons = tuple(i for i in range(limit) if i != cell)
    return owner, captain, buttons


def roles(c, record):
    instructions(
        c,
        {
            0x829427: 'push 0',
            0x829435: 'mov ecx, dword ptr [ecx + eax + 0x128]',
            0x82943C: 'call 0xc407f0',
            0x82945E: 'cmp dword ptr [ecx + 0x4cc], 5',
            0x82946B: 'push 0',
            0x829479: 'mov ecx, dword ptr [eax + edx + 0x12c]',
            0x829480: 'call 0xc407f0',
            0x829485: 'cmp dword ptr [ebp - 0x14], 5',
            0x8294B0: 'push 0x109fa8c',
            0x8294BC: 'call 0xfe0cb2',
            0x8294DC: 'push 0',
            0x8294EC: 'mov edx, dword ptr [eax + 0x20]',
            0x8294EF: 'call edx',
            0x829509: 'push 0',
            0x829519: 'mov eax, dword ptr [edx + 0x24]',
            0x82951C: 'call eax',
            0x82AA4E: 'cmp dword ptr [eax + 0x2e0], 1',
            0x82AA57: 'push 1',
            0x82AA68: 'mov ecx, dword ptr [edx + ecx + 0x128]',
            0x82AA6F: 'call 0xc407f0',
            0x82AA7A: 'cmp dword ptr [eax + 0x4cc], 0',
            0x82AA89: 'cmp dword ptr [ecx + 0x4cc], 5',
            0x82AA98: 'cmp dword ptr [edx + 0x4cc], 4',
            0x82AAA1: 'push 1',
            0x82AAB2: 'mov ecx, dword ptr [ecx + eax + 0x12c]',
            0x82AAB9: 'call 0xc407f0',
            0x82AAC6: 'cmp dword ptr [edx + 0x2e0], 2',
            0x82AAD9: 'cmp dword ptr [eax + 0x4cc], 5',
            0x82AAE6: 'push 1',
            0x82AAF7: 'mov ecx, dword ptr [edx + ecx + 0x12c]',
            0x82AAFE: 'call 0xc407f0',
            0x82AB2E: 'add ecx, 0xfd9',
            0x82AB44: 'lea ecx, [eax + edx + 0x108]',
            0x82AB4C: 'call 0xfe0dc6',
            0x82AB56: 'jne 0x82ac89',
            0x82AB68: 'cmp eax, dword ptr [edx + 0x7b0]',
            0x82AB6E: 'jge 0x82ac89',
            0x82AB7A: 'cmp dword ptr [ecx + 0x4cc], 0',
            0x82AB8D: 'cmp dword ptr [edx + 0x4cc], 4',
            0x82ABA0: 'cmp dword ptr [eax + 0x4cc], 2',
            0x82ABD4: 'cmp eax, dword ptr [edx + 0x7b0]',
            0x82ABE6: 'cmp ecx, dword ptr [ebp - 0x240]',
            0x82ABEC: 'je 0x82ac84',
            0x82AC16: 'push 0x109fa8c',
            0x82AC22: 'call 0xfe0cb2',
            0x82AC42: 'push 1',
            0x82AC52: 'mov eax, dword ptr [edx + 0x20]',
            0x82AC55: 'call eax',
            0x82AC6F: 'push 1',
            0x82AC7F: 'mov edx, dword ptr [eax + 0x24]',
            0x82AC82: 'call edx',
        },
    )
    witnesses(
        c,
        {
            588850: 'button_combo_position_%d',
            589284: '== 1',
            589290: '== 2',
            589295: '492',
            589302: '!= k',
            589305: 'button_combo_position_%d',
        },
    )
    lines = table('M', 'chief', 'k', '上限', '房長圖', '隊長圖', '另開的 combo 尾碼')
    for m, role, local, k, limit in product((0, 1, 2, 4, 5), range(3), range(2), (0, 2, 3), (3, 5)):
        a, b, other = badges(m, role, local, k, limit)
        record('room-badges', m, role, local, k, limit, a, b, csv(other))
        if local and role and ((k, limit) == (0, 3) or (m, role, k) == (1, 2, 3)):
            lines.append(row(m, role, k, limit, a, '–' if b is None else b, csv(other) or '–'))
    return [
        '## 房長與隊長可以同時要求圖 1',
        '',
        '看 `829260` 自己的清圖和重畫。chief 為 R+736，不是圖號。表取本機名字命中，k 是**畫面格**，上限取 S+1968。– 表示沒有該要求。',
        *lines,
        '',
        'chief=2 不是 chief 組圖 2。非 FreeCourt 才有 teammaster；即使兩組都選圖 1，也不能推出最後誰蓋住誰。只有 chief=2 那支另比本機名、格、模式，對其他位置按鈕呼 v8(1)、v9(1)。參見[位置選單](room-dropdown.md)。',
    ]


def translate_position(value, flag):
    """8024 only, signed first short of each pair. When transformed, the numerator is non-negative."""
    if not flag or value < 3 or value in (7, 17):
        return value
    return (value - (10 if value >= 10 else 0) + 1) // 2 - 1


def member_position(value, flag, mode):
    if flag:
        return value if value < 3 else (value + 1) // 2 - 1, None
    return None, value + (1 if mode == 5 else 2)


def position_table(c, routes, record):
    instructions(
        c,
        {
            0x813550: 'cmp dword ptr [ebp - 0x194], 5',
            0x81356E: 'call 0xfe0cc4',
            0x813590: 'call 0xfe0cc4',
            0x8135A7: 'cmp dword ptr [eax + 0x4cc], 0',
            0x8135AE: 'je 0x81386b',
            0x8135DF: 'mov dl, byte ptr [ecx + 0x1652]',
            0x8135F4: 'je 0x8136c8',
            0x813600: 'movsx edx, word ptr [ebp + ecx*2 - 0x14]',
            0x813605: 'cmp edx, 0xa',
            0x813615: 'cmp ecx, 3',
            0x813625: 'cmp eax, 7',
            0x813635: 'cmp edx, 0x11',
            0x813645: 'add eax, 1',
            0x81364B: 'sar eax, 1',
            0x81364D: 'sub eax, 1',
            0x813663: 'cmp edx, 0xa',
            0x813673: 'cmp ecx, 7',
            0x813683: 'cmp eax, 0x11',
            0x813693: 'sub edx, 0xa',
            0x8136A2: 'add eax, 1',
            0x8136A8: 'sar eax, 1',
            0x8136AA: 'sub eax, 1',
            0x8136BB: 'movsx ecx, word ptr [ebp + eax*2 - 0x14]',
            0x8136CE: 'movsx eax, word ptr [ebp + edx*2 - 0x14]',
            0x8136E5: 'cmp dword ptr [ebp - 0x1c8], 0x1f',
            0x8136EC: 'ja 0x81386b',
            0x8136F8: 'movzx eax, byte ptr [edx + 0x813c3c]',
            0x8136FF: 'jmp dword ptr [eax*4 + 0x813c0c]',
            0x81386B: 'jmp 0x813541',
        },
    )
    witnesses(
        c,
        {
            578903: 'i < 5',
            578905: 'v27',
            578913: '== 17',
            578918: '- 10 + 1',
            578922: '/ 2 - 1',
            578927: 'v27',
            578974: 'default:',
        },
    )
    instructions(
        c,
        {
            0x81AA6F: 'push 2',
            0x81AA79: 'call 0xfe0cc4',
            0x81AA8A: 'push 2',
            0x81AA94: 'call 0xfe0cc4',
            0x81AAA5: 'movsx ecx, word ptr [ebp - 8]',
            0x81AAAC: 'cmp dword ptr [ebp - 0x14], 0x1f',
            0x81AAB0: 'ja 0x81abf5',
            0x81AAB9: 'movzx eax, byte ptr [edx + 0x81ac2c]',
            0x81AAC0: 'jmp dword ptr [eax*4 + 0x81abfc]',
            0x81AAC9: 'movsx ecx, word ptr [ebp - 0xc]',
            0x81AACD: 'imul ecx, ecx, 0x48',
            0x81AAD3: 'mov ecx, dword ptr [edx + ecx + 0x13c]',
            0x81ABF5: 'mov esp, ebp',
        },
    )
    witnesses(c, {582134: '*a2', 582135: 'a2[1]', 582141: '79', 582192: '11)'})
    via, pair = dispatch(c, routes, 6186, 0x81AA60, (2, 2))
    require(pair == (0x81AA79, 0x81AA94), '6186 fields')
    short = decode_table(c, record, 6186, via, 0x81AC2C, 0x81ABFC, 0x81ABF5)
    (room,) = [r for r in routes if r.scope == 'Room' and r.op == 8024]
    require(room.fn == 0x8132F0 and room.pc == 0x80D7E0, '8024 Room')
    full = decode_table(c, record, 8024, room.pc, 0x813C3C, 0x813C0C, 0x81386B)
    require(full == short, 'Room: two independent position tables')
    return full


def decode_table(c, record, op, via, indices, base, stop):
    result = {}
    for k in range(32):
        index = c.u32(indices + k) & 255
        require(index <= 11, f'{op} byte index')
        pc = c.u32(base + 4 * index)
        image = call = label = None
        if index == 11:
            require(pc == stop, f'{op} skip')
        else:
            code, i = at(c, pc)
            require(
                code[i][1] == 'push'
                and code[i + 2][2].endswith(', 0x48')
                and code[i + 4][2].endswith('+ 0x13c]')
                and code[i + 5][1:] == ('call', '0xc407f0'),
                f'{pc:X}: position',
            )
            image = int(code[i][2], 0)
            call = f'{code[i + 5][0]:X}'
            label = LABELS[MAIN][37][image]
            result[k] = image
        record('room-position-cases', op, f'{via:X}', k, index, f'{pc:X}', call, image, label)
    return result


def positions(c, routes, record):
    instructions(
        c,
        {
            0x829383: 'cmp dword ptr [eax + 0x4cc], 0',
            0x829392: 'cmp dword ptr [ecx + 0x4cc], 5',
            0x829399: 'jne 0x829407',
            0x8293EB: 'push 0',
            0x829400: 'call 0xc407f0',
            0x829407: 'cmp dword ptr [ebp - 0x14], 5',
            0x82940D: 'push 0',
            0x829422: 'call 0xc407f0',
            0x82A960: 'mov dl, byte ptr [ecx + 0x1652]',
            0x82A975: 'je 0x82a9b3',
            0x82A97A: 'cmp dword ptr [ecx + 0x2b0], 3',
            0x82A98C: 'add eax, 1',
            0x82A992: 'sar eax, 1',
            0x82A994: 'sub eax, 1',
            0x82A997: 'mov dword ptr [ebp - 0x23c], eax',
            0x82A9A8: 'mov dword ptr [ebp - 0x23c], ecx',
            0x82A9AE: 'jmp 0x82aa4b',
            0x82A9B3: 'push 1',
            0x82A9C4: 'mov ecx, dword ptr [eax + edx + 0x13c]',
            0x82A9E5: 'mov edx, dword ptr [eax + 0x24]',
            0x82A9E8: 'call edx',
            0x82A9F0: 'cmp dword ptr [eax + 0x4cc], 5',
            0x82A9FC: 'mov edx, dword ptr [ecx + 0x2b0]',
            0x82AA02: 'add edx, 1',
            0x82AA1C: 'call 0xc407f0',
            0x82AA26: 'mov eax, dword ptr [edx + 0x2b0]',
            0x82AA2C: 'add eax, 2',
            0x82AA46: 'call 0xc407f0',
            0xC407FD: 'cmp dword ptr [eax + 0xe0], 0',
            0xC40810: 'call 0xc409f0',
            0xC4081B: 'cmp ecx, dword ptr [ebp - 0x14]',
            0xC4081E: 'jge 0xc40826',
            0xC40820: 'cmp dword ptr [ebp + 8], 0',
            0xC40824: 'jge 0xc4082d',
            0xC40826: 'xor eax, eax',
        },
    )
    witnesses(
        c, {588836: '79', 588839: 'i >= 5', 589272: '/ 2 - 1', 589280: '+ 1', 589282: '+ 2', 1077850: 'C409F0'}
    )
    require(
        [pc for pc, _, z in c.asm(0x829260) if '0x23c]' in z] == [0x82A997, 0x82A9A8],
        'unused local in position branch',
    )
    mapping = position_table(c, routes, record)
    lines = table('輸入', '旗', '8024 鍵', '8024 圖', '有 R：暫值', 'TWN 圖', 'Free 圖')
    for value, flag in product(range(-1, 33), range(2)):

        def label(labels, image):
            if image is None:
                return None
            return labels[image] if 0 <= image < len(labels) else '超出圖數'

        def cell(image, name):
            return '–' if image is None else f'{image} {name}'

        key = translate_position(value, flag)
        image = mapping.get(key)
        name = label(LABELS[MAIN][37], image)
        choices = []
        for m in (0, 1, 5):
            labels = LABELS[FREE][15] if m == 5 else LABELS[MAIN][37]
            temp, requested = member_position(value, flag, m)
            other = label(labels, requested)
            record(
                'room-positions',
                m,
                flag,
                value,
                value if m else None,
                key if m else None,
                image if m else None,
                label(labels, image) if m else None,
                temp,
                requested,
                other,
            )
            if m:
                choices.append(cell(requested, other))
        if value in (0, 3, 7, 8, 10, 17, 20, 21, 30, 31):
            lines.append(row(value, flag, key, cell(image, name), '–' if temp is None else temp, *choices))
    return [
        '## 同一位置組，三條路',
        '',
        '把同一個整數分別帶入兩支，**不是說兩欄相等**。旗是 I+5714。8024 圖欄取 M=1、TWN，右兩欄取有 R 的 `829260`。– 表示本段不要求該圖或未寫暫值。',
        *lines,
        '',
        '- [8024](room-settings.md) 的五對 short，M 非零才用每對**第一個有號值**決定 S+316+72i 的圖。旗開時小於 3 或等於 7、17 保留原值；其餘若 ≥10 先減 10，再加 1 除 2 取整、減 1。鍵不在 0…31 或索引 11 就到下一對。`room-position-cases.tsv` 從 `813C3C` 的 byte 與 `813C0C` 的跳表取出，並非用按鈕順序排的。',
        '- **6186** `80DA24 → 81AA60` 只讀兩個 short，前者作格號，後者直接查 `81AC2C / 81ABFC`。32 個鍵逐一比對，選圖和略過的結果都與 8024 **換算之後**的跳表相同。未見前面的旗判斷。例如 20 在這裡是圖 10，8024 旗開時卻是圖 6。不能由此斷言 [6185](room-dropdown.md) 必收 6186。',
        '- `829260` 先清圖：M=0、5 全清為 0；其餘只清 k≥5。找到 R 且旗關，對位置子件呼 v9(1)，再按 R+688 要求圖號。旗開只在 `82A997 / 82A9A8` 存暫值，`82A9AE` 跳過兩個選圖點。並非把換算值拿去畫。',
        '- `C407F0` 比範圍，不在範圍就回 0。「超出圖數」只比較 BML 來源數，不代表轉為圖 0。若 8024 改格數又重畫，還須考慮這些清圖和寫圖條件。',
    ]


def report(c, sc, routes, record, check):
    document(
        'panel',
        '畫面格｜房長、隊長與位置圖',
        (
            groups(c, sc, record),
            icons(sc, record),
            roles(c, record),
            positions(c, routes, record),
        ),
        check,
    )
