"""Contrast Room's keyed preview with the indexed DOM consumers in the logic layers."""

from client import publish, require, row, table
from ui_calls import ATOM, literal
from wire import integer

TABLES = {
    'ui-maps': 'source ordinal type selector stageName previewPack previewPNG previewHash scenePack defaultNSF sceneHash noFlash status namedNSF namedPacks',
}
MAP = 'ui_map/mapinfo.bml'
VS = 'ui_map/vslobbymapinfo.bml'


def selections(root, base, catalog):
    """Never index by @type, silently reorder the XML, or turn a missing selector into [-1]."""
    require(root.tag == 'mapinfo', 'mapinfo root')
    for index, node in enumerate(root.findall('stage')):
        selector = index + base
        require(len(node.findall('pakname')) == 1 and node.findtext('pakname'), 'stage pakname')
        pack = node.findtext('pakname').lower()
        title, preview = catalog.get(selector, ('', ''))
        status = '表外' if not preview else '相同' if preview == pack else '不同'
        yield index, node.get('type', ''), selector, title, preview, pack, status


def index_call(code):
    """Confirm the index passed to 47F630, including the integer operation hidden by BSTR* in C."""
    (i,) = [j for j, (_, op, arg) in enumerate(code) if (op, arg) == ('call', '0x47f630')]
    require(i >= 7, 'stage index prefix')
    reg, _, imm = code[i - 5][2].partition(', ')
    base = integer(imm)
    require(code[i - 5][1] == 'sub' and code[i - 4][1:] == ('push', reg), 'stage index subtraction')
    _, op, arg = code[i - 6]
    if base == 1:
        (j,) = [n for n, (_, ins, value) in enumerate(code[:i]) if (ins, value) == ('add', 'ecx, 0x1278')]
        slot, _, value = code[j + 1][2].partition(', ')
        addr, _, src = code[i - 7][2].partition(', ')
        require(
            code[j + 1][1] == code[i - 7][1] == op == 'mov'
            and value == 'ecx'
            and src == slot
            and arg == f'{reg}, dword ptr [{addr} + 0x1c]',
            'stage index field +4728+28',
        )
    else:
        require(base == 100 and (op, arg) == ('mov', f'{reg}, dword ptr [ebp + 8]'), 'VS index argument')
    return code[i][0], base


def atom_result(code, at):
    """B323E0 returns a pointer, not the final integer key. Follow the dereference."""
    a, b, d, store = code[at + 1 : at + 5]
    temp, _, pointer = a[2].partition(', ')
    reg, _, src = b[2].partition(', ')
    val, _, deref = d[2].partition(', ')
    slot, _, key = store[2].partition(', ')
    require(
        a[1] == b[1] == d[1] == store[1] == 'mov'
        and pointer == 'eax'
        and temp == src
        and temp.startswith('dword ptr [ebp - ')
        and deref == f'dword ptr [{reg}]'
        and val == key
        and slot.startswith('dword ptr [ebp - '),
        'stage name result',
    )
    return slot


def scene_calls(c, code, pc, fallback):
    """Locate the *same* pack-key local at the DOM/fallback join and at the virtual calls."""
    start = next(j for j, x in enumerate(code) if x[0] == pc)
    (end,) = [j for j in range(start, len(code)) if code[j][1:] == ('call', '0x5a1550')]
    first, second, *_ = [j for j in range(start, end) if code[j][1:] == ('call', hex(ATOM))]
    slot = atom_result(code, first)
    require(
        slot == atom_result(code, second)
        and any(ins[1:] == ('je', hex(code[second - 2][0])) for ins in code[start:first])
        and code[first + 5][1:] == ('jmp', hex(code[second + 5][0]))
        and code[first - 3][1:] == ('call', '0x47f040')
        and code[first - 2][1:] == ('push', 'eax')
        and code[second - 2][1] == 'push'
        and literal(c, code[second - 2][2]) == fallback,
        'stage name join',
    )
    normal, alternate = [], []
    for j in range(second + 5, end):
        _, op, args = code[j]
        if op != 'mov' or not args.endswith((' + 0x38]', ' + 0x34]')):
            continue
        standard = args.endswith(' + 0x38]')
        prev = j - (5 if standard else 6)
        reg = code[prev][2].split(', ')[0]
        require(
            code[j + 1][1:] == ('call', args.split(', ')[0])
            and code[prev][1:] == ('mov', f'{reg}, {slot}')
            and code[prev + 1][1:] == ('push', reg),
            f'stage argument {code[j][0]:X}',
        )
        va = code[j + 1][0]
        if standard:
            _, ins, flag = code[prev - 1]
            require(
                ins == 'push'
                and flag in ('0', '1')
                and code[prev - 8][1] == 'push'
                and literal(c, code[prev - 8][2]) == ''
                and code[prev - 7][1:] == ('call', '0x445920'),
                'stage NoFlash flag / empty suffix',
            )
            normal.append(f'{va:X} / {flag}')
        else:
            ptr = code[prev - 10][2].split(', ')[0]
            saved = code[prev - 8][2].split(', ')[0]
            require(
                code[prev - 11][1:] == ('call', '0x928390')
                and code[prev - 10][1:] == ('mov', f'{ptr}, eax')
                and code[prev - 9][1:] == ('mov', f'ecx, {ptr}')
                and code[prev - 8][1:] == ('mov', f'{saved}, ecx')
                and code[prev - 3][1:] == ('mov', f'edx, {saved}')
                and code[prev - 2][1:] == ('mov', 'eax, dword ptr [edx]')
                and code[prev - 1][1:] == ('push', 'eax'),
                'stage alternate key',
            )
            alternate.append(f'{va:X}')
    require(normal, 'no +56 stage call')
    return ', '.join(normal), ', '.join(alternate) or '–', f'{code[end][0]:X}'


def verify_room(c):
    arrows = {pc: (op, arg) for pc, op, arg in c.asm(0x81BD40)}
    for button, name, value, step, call in (
        ('button_map_left', 0x81C9A5, '-1', 0x81C9BA, 0x81C9C2),
        ('button_map_right', 0x81C9CC, '1', 0x81C9E1, 0x81C9E9),
    ):
        require(
            arrows[name][0] == 'push'
            and literal(c, arrows[name][1]) == button
            and arrows[step] == ('push', value)
            and arrows[call] == ('call', '0x82daf0'),
            f'Room arrow: {button}',
        )
    send = c.asm(0x82DAF0)
    require(
        (0x82DB6F, 'push', hex(6040)) in send
        and (0x82DB74, 'call', '0xc6e600') in send
        and (0x80D746, 'call', '0x81bac0') in c.asm(0x80D250),
        'Room send / receive calls',
    )
    ctor = {pc: (op, arg) for pc, op, arg in c.asm(0x806050)}
    room = {pc: (op, arg) for pc, op, arg in c.asm(0x81BAC0)}
    require(
        ctor[0x807E37] == ('call', '0xc3b7f0')
        and literal(c, ctor[0x807E2C][1]) == 'sprite_court_map'
        and ctor[0x807E42] == ('mov', 'dword ptr [ecx + 0x754], eax')
        and room[0x81BAF7] == ('push', '4')
        and room[0x81BB01] == ('call', '0xfe0cc4')
        and room[0x81BB12] == ('cmp', 'dword ptr [ebp - 0x14], 0')
        and room[0x81BB16] == ('jne', '0x81bb1d')
        and room[0x81BB18] == ('jmp', '0x81bd1d')
        and room[0x81BB28] == ('call', '0xc3b7f0')
        and literal(c, room[0x81BB1D][1]) == 'text_map'
        and room[0x81BB34] == ('je', '0x81bce9')
        and room[0x81BB48] == ('call', '0x5eaed0')
        and room[0x81BB54] == ('call', '0xc440e0')
        and room[0x81BB63] == ('call', '0x5eb090')
        and room[0x81BC74] == ('call', '0xb895f0')
        and room[0x81BCDE] == ('mov', 'ecx, dword ptr [ecx + 0x754]')
        and room[0x81BCE4] == ('call', '0xc46080')
        and room[0x81BD03] == ('mov', 'edx, dword ptr [eax + 0x5c]')
        and room[0x81BD14] == ('mov', 'ecx, dword ptr [ebp - 0x14]')
        and room[0x81BD17] == ('mov', 'dword ptr [eax + 0x1294], ecx'),
        'Room preview / store',
    )


def verify(c):
    vtables = {
        0x10B9FCC: {28: 0xB24F00, 92: 0xB25080},  # CSystemWin32Imp
        0x10BA114: {96: 0xB26DA0, 152: 0xB27440},  # CFactorySysWin32Imp
        0x10BA54C: {4: 0xB2FE60, 12: 0xB30090, 80: 0xB30110},  # DFileGPack
        0x1083ABC: {52: 0xB7A690, 56: 0xB79090},  # CGControlSys
        0x10BB774: {52: 0xB7A690, 56: 0xB79090},  # GControl
        c.vt['CInterfaceLayer_Room']: {40: 0x81BD40, 164: 0x806050, 172: 0x80D250},
    }
    for cls, fn in [('Game', 0xA11CB0), ('GamePractice', 0x9883B0), ('GamePlayGround', 0x97CEB0)]:
        vtables[c.vt['CLogicLayer_' + cls]] = {24: fn}
    for vt, methods in vtables.items():
        for offset, fn in methods.items():
            require(c.u32(vt + offset) == fn, f'court vtable {vt:X}+{offset}')
    require(literal(c, '0x1083828') == 'map', 'Stage table key')
    verify_room(c)
    game = {pc: (op, arg) for pc, op, arg in c.asm(0xA11CB0)}
    alt = {pc: (op, arg) for pc, op, arg in c.asm(0xB7A690)}
    require(
        game[0xA12540] == ('call', '0x928390')
        and literal(c, game[0xA12504][1]) == ''
        and game[0xA12712] == ('push', '0x11')
        and alt[0xB7A83E] == ('mov', 'eax, dword ptr [ebp + 0xc]')
        and alt[0xB7A844] == ('mov', 'ecx, dword ptr [ebp + 8]')
        and literal(c, alt[0xB7A8A6][1]) == '.nsf'
        and alt[0xB7A8AE] == ('call', '0x552d10')
        and alt[0xB7A903] == ('call', 'eax'),
        'stage alternate filename',
    )
    vs = {pc: (op, arg) for pc, op, arg in c.asm(0xA692E0)}
    require(
        vs[0xA692FD] == ('mov', 'dword ptr [ebp - 0x200c], 0x64') and vs[0xA69314] == ('call', '0xa5d770'),
        'VS 100',
    )
    result = []
    for entry, fn, xml, fallback in [
        ('Game v6', 0xA11CB0, MAP, 'stage57'),
        ('GamePractice v6', 0x9883B0, MAP, 'stage02'),
        ('GamePlayGround v6', 0x97CEB0, MAP, 'stage02'),
        ('另一路徑', 0xA13610, MAP, 'stage02'),
        ('VS', 0xA5D770, VS, 'stage02'),
    ]:
        code = c.asm(fn)
        pc, base = index_call(code)
        require(base == (100 if xml == VS else 1), 'stage selector base')
        args = {literal(c, arg) for _, op, arg in code if op == 'push'}
        require({'ui_map', xml.split('/')[1], fallback} <= args, 'map literals')
        (line,) = [i for i in range(c.line[fn], c.stops[fn]) if 'L"./pakname"' in c.lines[i]]
        result.append(
            row(
                entry,
                f'{fn:X}',
                xml.split('/')[1],
                f'{pc:X}',
                f'輸入 − {base}',
                line,
                fallback,
                *scene_calls(c, code, pc, fallback),
            )
        )
    return result


def report(c, sc, record, check):
    paths = verify(c)
    catalog = {int(idx): (name, f'stage{int(pak):02}') for idx, pak, name in sc.txt['stage.txt']}
    require(len(catalog) == len(sc.txt['stage.txt']), 'duplicate stage key')
    mismatch = {}
    named = {}
    lines = [
        '# 房間縮圖與場景包：同索引，兩個來源',
        '',
        '[程式路徑與限制](../ui.md) · [原始表列](catalog.md) · [場景包內模型](stage-models.md) · [主線路由](primary-receive.md)',
        '',
        '左側依 `StageIndex` 查 `StageName / StagePakNum`；右側依 `./stage` 的**文件順序**取 `./pakname`。表列輸入相同時的兩個候選，不等於實際發生過同一場比賽。',
        'DOM 序號從 0 起，`type` 只列出核對，未拿來排序。PNG 是左包同名圖，NSF 是右包 `stage.nsf`，均列 SHA-256 前 12 碼。NoFlash 欄只看右包 `stage_noflash.nsf` 是否在。',
    ]
    for src, base in ((MAP, 1), (VS, 100)):
        lines += ['', f'## `{src}`'] + table(
            '序號', 'type', '輸入', '文字表名稱', '圖包', 'PNG', '場景包', 'NSF', 'NoFlash', '包鍵'
        )
        found = set()
        for index, typ, key, name, preview, pack, status in selections(sc.ui_config[src], base, catalog):
            found.add(key)
            png = f'{preview}/{preview}.png' if preview else ''
            nsf = f'{pack}/stage.nsf'
            alternate = f'{pack}/stage_noflash.nsf' in sc.geometry
            other = pack + '.nsf'
            named[other] = ','.join(sorted(sc.byname.get(other, ())))
            require(nsf in sc.geometry and (not png or sc.images.get(png) == (227, 114)), 'court resources')
            preview_hash, scene_hash = sc.digests.get(png, ''), sc.digests[nsf]
            if status == '不同':
                mismatch[key] = (preview, pack)
            record(
                'ui-maps',
                src,
                index,
                typ,
                key,
                name,
                preview,
                png,
                preview_hash,
                pack,
                nsf,
                scene_hash,
                int(alternate),
                status,
                other,
                named[other],
            )
            lines.append(
                row(
                    index,
                    typ,
                    key,
                    name or '–',
                    preview or '–',
                    preview_hash[:12] or '–',
                    pack,
                    scene_hash[:12],
                    '✓' if alternate else '–',
                    status,
                )
            )
        require(found == (catalog.keys() if src == MAP else {100}), f'court inputs {src}')
    require(mismatch == {9: ('stage52', 'stage51'), 17: ('stage51', 'stage52')}, 'court mapping differences')
    court = sc.interfaces['ui_map/ui_room_court.bml']
    (sprite,) = [w for w in court.findall('sprite') if w.findtext('id') == 'sprite_court_map']
    placeholder = sprite.findtext('source/texture').removeprefix('./')
    same = sorted(p for p, h in sc.digests.items() if h == sc.digests[placeholder] and p != placeholder)
    require(same == ['stage09/stage09.png'], 'default preview witness')
    lines += (
        [
            '',
            '## 選取呼叫',
            '',
            'Room v10 兩鍵分別傳 −1、+1 給 `82DAF0`（主線 6040）。v43 的 6041 分支呼叫 `81BAC0`，非零首值寫 `+4756`；`text_map` 查到才有取名與換圖路徑。這不是已證實的一問一答。',
            '以下另由 PE 核對同一區域變數：一臂由 DOM 文字組鍵，另一臂用後備字面鍵，再作為 +56 或 +52 的第一個實參。所列 +56 呼叫後綴均為空，第二參數非零選 NoFlash。`5A1550` 是另一路天空選擇。',
            '若選到的 stage 節點為空，這些分支另給包鍵。**不**表示缺包、缺 NSF、缺 `pakname` 或 DOM 失敗會走同一後備路徑。`A13610` 不在三個 v6 入口中，未證實啟用。',
        ]
        + table(
            '入口',
            '函式',
            'ui_map 檔名',
            '47F630 call',
            '序號',
            '取 pakname 行',
            '空節點',
            '+56 call / 第二參數',
            '+52 call',
            '5A1550 call',
        )
        + paths
    )
    require(not any(named.values()), 'named .nsf counterpart')
    lines += [
        '',
        f'初始圖 `{placeholder}` 與 `{same[0]}` 位元組相同（SHA-256 `{sc.digests[placeholder]}`）。圖檔名、圖像內容與索引 20 的 `stage57` 是三個不同線索。',
        '上述 NSF 只驗存在與預設檔內容。`CGControlSys` 虛表 `1083ABC` 的 +56 為 `B79090`，+52 為 `B7A690`，不能對兩條分支都假設載入 `stage.nsf`。',
        f'後者用第一個鍵的文字再接 `.nsf`，第二個鍵另作包候選。按這兩份表的 {len(named)} 個不同 `pakname` 組 `stageXX.nsf`（含 `stage100.nsf`），全部 PAK 都沒找到這些檔名。未推定該分支有被選中。',
    ]
    publish('ui-maps.md', lines, check)
