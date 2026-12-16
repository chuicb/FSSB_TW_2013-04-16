"""Do not sum mutually exclusive Room user-list arms or promote temporary fields to R."""

import re

from client import instructions, require, row, table
from creation_ui import witnesses
from lobby_ui import calls
from room_probe import address, at, copied, dispatch, document
from ui_calls import literal

TABLES = {
    'room-6017': 'dispatchVA index arm readVA Cline width start step term base offset stride field condition',
    'room-log-fields': 'offset loadVA formatVA Cline name',
    'room-6017-sizes': 'operation matched n bytes',
    'room-6030': 'dispatchVA index region readVA Cline width expression base offset stride use',
    'room-6030-sizes': 'n m header people pairs tail bytes',
}
HEADER = (4, 4)
# One copy site per loop, not one execution.
FULL = (15, 4, 4, 2, 2, 1, 1, *(4,) * 13, 17, *(4,) * 7)
CHANGE = (15, 4, 4, 2, 2, 4, 4)
DROP = (15,)
GAME = (4, 15, 1, 1, *(4,) * 15)
# R offset -> (PE fetch for log argument, format-literal push, line in the listing).
LOG = {
    1: (0x8143DF, 0x8143E3, 579421),
    16: (0x8151B0, 0x8151B4, 579761),
    736: (0x8143F8, 0x8143FF, 579425),
    700: (0x814414, 0x81441C, 579429),
    701: (0x814431, 0x814439, 579433),
    684: (0x81444E, 0x814455, 579437),
    688: (0x81446A, 0x8144C9, 579447),
    24: (0x8144FE, 0x814502, 579455),
    28: (0x814517, 0x81451B, 579459),
    32: (0x814530, 0x814534, 579463),
    904: (0x814549, 0x814550, 579467),
    908: (0x814565, 0x81456C, 579471),
    912: (0x814581, 0x814588, 579475),
    916: (0x81459D, 0x8145A4, 579479),
    952: (0x814C86, 0x814C8C, 579612),
    928: (0x8145E3, 0x8145F5, 579486),
    48: (0x81460C, 0x814610, 579491),
    696: (0x814625, 0x81462C, 579495),
}


def size6017(op, *, n=0, matched=True):
    require(op in (0, 1, 2, 3, 4) and n >= 0 and (op == 1 or n == 0), '6017 example')
    if op == 1:
        # Items and six missions are different loops.
        return sum(HEADER) + sum(FULL) + (n - 1) * FULL[15] + 5 * FULL[21]
    if op == 2:
        return sum(HEADER) + sum(CHANGE if matched else CHANGE[:2])
    return sum(HEADER) + (sum(DROP) if op == 3 else 0)


def size6030(n, m):
    require(n >= 0 and m >= 0, '6030 counts')
    return GAME[0] + n * (sum(GAME[1:15]) + 13 * GAME[9]) + GAME[15] + m * sum(GAME[16:18]) + GAME[18]


def paths6017():
    for arm, widths, offset in (('all', HEADER, 0), (1, FULL, 8), (2, CHANGE, 8), (3, DROP, 8)):
        for i, width in enumerate(widths):
            step = 0
            term = condition = ''
            if arm == 1:
                if i == 15:
                    step, term, condition = width, 'i', 'i=0…n−1'
                elif i > 15:
                    step, term = FULL[15], 'n'
                    if i == 21:
                        condition = '六次，另加 4j'
            if arm == 2 and i >= 2:
                condition = '查到名字'
            yield arm, width, offset, step, term, condition
            if arm != 1 or i != 15:
                offset += width * (6 if arm == 1 and i == 21 else 1)


def logs(c, record):
    names = {}
    for offset, (load, pc, line) in LOG.items():
        code, i = at(c, pc)
        fmt = literal(c, code[i][2])
        require(code[i][1] == 'push' and fmt and fmt.endswith('\n'), f'{pc:X}: Room log')
        name = re.split(r'\s*[:=]', fmt)[0]
        require(name in c.lines[line], f'L{line}: log label')
        _, j = at(c, load)
        _, op, z = code[j]
        if offset in (1, 952):
            require(op == 'add' and int(z.split(', ')[1], 0) == offset, f'{load:X}: string field')
        else:
            require(op in ('mov', 'movzx') and z.endswith(f' + {offset:#x}]'), f'{load:X}: log field')
        require(code[j - 1][2].endswith(', dword ptr [ebp - 0x38]'), f'{load:X}: R source')
        record('room-log-fields', offset, f'{load:X}', f'{pc:X}', line, name)
        names[offset] = name
    return names


def users(c, routes, record):
    widths = HEADER + FULL + CHANGE + DROP
    lines = (
        579285,
        579287,
        579297,
        579339,
        579341,
        579343,
        *range(579349, 579370, 2),
        579376,
        *range(579392, 579401, 2),
        579404,
        *range(579407, 579418, 2),
        579920,
        579922,
        579938,
        579940,
        579946,
        579948,
        579950,
        580110,
    )
    pc, sites = dispatch(c, routes, 6017, 0x813C60, widths, (17, 23))
    instructions(
        c,
        {
            0x813CFE: 'cmp dword ptr [ebp - 0x18], 0',
            0x813D37: 'cmp dword ptr [ebp - 0x18], 1',
            0x813D3B: 'jne 0x815724',
            0x813D41: 'lea ecx, [ebp - 0x464]',
            0x813D53: 'mov eax, dword ptr [ebp - 0x30]',
            0x813D56: 'mov dword ptr [ebp - 0x454], eax',
            0x813EC0: 'mov eax, dword ptr [ebp - 0x30]',
            0x813EC3: 'mov dword ptr [edx + 0x10], eax',
            0x8140EB: 'add ecx, 0x24',
            0x814114: 'cmp ecx, dword ptr [ebp - 0x40]',
            0x814117: 'jge 0x81421e',
            0x814219: 'jmp 0x8140ff',
            0x8142D9: 'cmp dword ptr [ebp - 0x468], 6',
            0x8142E0: 'jge 0x81430c',
            0x81430A: 'jmp 0x8142ca',
            0x8145D1: 'cmp dword ptr [ebp - 0x468], 6',
            0x815724: 'cmp dword ptr [ebp - 0x18], 2',
            0x815728: 'jne 0x815f01',
            0x8157FF: 'cmp dword ptr [ebp - 0x698], 0',
            0x815806: 'je 0x815efc',
            0x81593E: 'cmp ecx, dword ptr [ebp - 0x30]',
            0x815941: 'je 0x815e8e',
            0x815950: 'mov dword ptr [edx + 0x10], eax',
            0x815E94: 'mov edx, dword ptr [ebp - 0x14]',
            0x815E97: 'mov dword ptr [ecx + 0x2e0], edx',
            0x815F01: 'cmp dword ptr [ebp - 0x18], 3',
            0x815F05: 'jne 0x8161ab',
            0x8161AB: 'cmp dword ptr [ebp - 0x18], 4',
            0x8161AF: 'jne 0x816499',
        },
    )
    calls(
        c,
        {
            0x45C1D0: (0x8140EE,),
            0x557630: (0x8141B0, 0x8147F0),
            0x45C800: (0x814214, 0x814854),
            0x5A9060: (0x814499,),
        },
    )
    witnesses(
        c,
        {
            579338: '*((_DWORD *)m + 4) = v243;',
            579371: '45C1D0',
            579372: 'v239',
            579383: '557630',
            579390: '45C800',
            579402: 'j < 6',
            579443: '5A9060',
            579500: 'if ( v137 != 0 && *((int *)m + 248) > 0 )',
            579537: '557630',
            579685: '*((_DWORD *)m + 12) = -1;',
            579952: 'v243',
            580102: 'v246',
        },
    )
    labels = logs(c, record)
    temp = {
        0: '操作',
        1: labels[16] + ' → R+16',
        2: labels[1] + ' → 查名',
        16: 'n',
        17: '查目錄 → R+36',
        30: '查名',
        31: labels[736] + ' → 命中寫 R+736',
        37: '查名',
    }
    result = table('操作', '輸入 +', '寬', '複製 VA', '直接目的', '欄名／用法', '附帶條件')
    rows = copied(c, sites, widths, lines, {0x38: ('R', 0), 0x698: ('R', 0)})
    for index, (p, (arm, width, start, step, term, cond)) in enumerate(zip(rows, paths6017(), strict=True)):
        require(p.width == width, f'6017 #{index}: width')
        field = labels.get(p.offset, '') if p.base == 'R' else temp[index]
        record(
            'room-6017',
            f'{pc:X}',
            index,
            arm,
            f'{p.pc:X}',
            p.line,
            width,
            start,
            step,
            term,
            p.base,
            p.offset,
            p.step,
            field,
            cond,
        )
        expr = str(start) + (f'+{step}{term}' if term else '')
        target = address(p).replace('4i', '4j')
        result.append(row(arm, expr, width, f'{p.pc:X}', target, field or '未定', cond))
    return [
        '## 6017：依操作拆開 38 個複製點',
        '',
        f'工廠 3 Room `{pc:X} → 813C60`。起點相對本次輸入。R 為名單節點 +8，EBP 為暫存。`all` 兩欄是共用前段，**其他臂不串接**。i 是目錄圈，j 是 Mission 圈，皆自零起。',
        *result,
        '',
        f'- `room-log-fields.tsv` 把 {len(labels)} 個欄名逐一接到格式字串、取值 VA 和 C 行。`iPosition` 的 R+688 經 `5A9060` 再印；R+692 不能跟著命名。欄名說明用途，非承諾檔案真的有寫出。',
        '- `813D69` 複製到暫列的 +1，並非對已找到的 R 再寫名字。操作 2 的 `iChief` 先進暫存，命中才在 `815E97` 寫 R。R+704、+708、+710 都和 chief 分開。+704 未見這批日誌欄名，但有比 1 的[準備判斷](room-ready.md)。',
        '- `45C1D0` 處理 R+36 後，圈內讀一鍵，可查 `557630` 再 `45C800`。另有不讀本文的查表及插入點 `8147F0 / 814854`（L579500–579545），不能拿最後的項數反推 n。R+48 也有 L579685 的後寫。',
    ]


def gameplay(c, routes, record):
    lines = (
        580446,
        580465,
        *range(580487, 580500, 2),
        580503,
        *range(580508, 580517, 2),
        580552,
        580556,
        580558,
        580567,
    )
    pc, sites = dispatch(c, routes, 6030, 0x816B00, GAME, (*range(1, 15), 16, 17))
    instructions(
        c,
        {
            0x816B90: 'add ecx, 0xfd8',
            0x816C5A: 'cmp edx, dword ptr [ebp - 0x74]',
            0x816C5D: 'jge 0x817135',
            0x816CB4: 'cmp dword ptr [ecx + 0x10], 0',
            0x816CC0: 'movsx eax, word ptr [edx + 0x2c6]',
            0x816CD2: 'mov edx, dword ptr [ecx + 0x1c]',
            0x816CFB: 'cmp dword ptr [ecx + 0x10], 1',
            0x816D07: 'movsx eax, word ptr [edx + 0x2c6]',
            0x816D65: 'cmp dword ptr [ebp - 0xa4], 0',
            0x816D6C: 'je 0x817119',
            0x816E7A: 'cmp dword ptr [ebp - 0xc8], 0xe',
            0x816E81: 'jge 0x816ee1',
            0x816EB6: 'call 0xfe0dc6',
            0x816EC0: 'jne 0x816edf',
            0x816ED7: 'mov ecx, dword ptr [esi + ecx*4 + 0x34]',
            0x816EDB: 'mov dword ptr [eax + edx*4 + 0x28], ecx',
            0x816EDF: 'jmp 0x816e6b',
            0x817130: 'jmp 0x816c45',
            0x817196: 'cmp ecx, dword ptr [ebp - 0x24]',
            0x8171DF: 'jmp 0x817181',
            0x81721B: 'mov dword ptr [eax + 0x1b10], ecx',
            0x817221: 'push 0xc',
            0x81722D: 'add eax, 0x1b14',
            0x81723B: 'push 0xc',
            0x817247: 'add edx, 0x1b20',
            0x817298: 'mov dword ptr [ecx + 0x54], edx',
        },
    )
    calls(
        c,
        {
            0x5A8980: (0x816CA3,),
            0x582490: (0x816CD9, 0x816D20),
            0x59A800: (0x816D60,),
            0x5B94E0: (0x816FA9, 0x816FDE),
            0x5B9560: (0x81701C, 0x81705A, 0x817098, 0x8170D6, 0x817114),
            0x549CA0: (0x817281,),
        },
    )
    witnesses(
        c,
        {
            580468: '5A8980',
            580469: 'if ( *((_DWORD *)v39 + 4) != 0 || *((__int16 *)v39 + 355) >= 1 )',
            580485: 'v39',
            580501: 'j < 14',
            580506: '40',
            580563: '1732',
            580570: '84',
        },
    )
    uses = {
        0: 'n',
        1: '查名',
        6: '隊',
        7: '覆寫 iHeight 所在欄',
        9: '14 欄，本機另寫 U+40+4j',
        10: 'R+744 mode 3',
        11: 'R+744 mode 4',
        12: 'R+808 mode 0',
        13: 'R+808 mode 1',
        14: 'R+808 mode 2',
        15: 'm → I+6928',
        16: '暫陣列 → I+6932',
        17: '暫陣列 → I+6944',
        18: '549CA0() +84',
    }
    result = table('完整臂輸入 +', '寬', '複製 VA', '目的', '用途')
    offset = 0
    stride = sum(GAME[1:15]) + 13 * GAME[9]
    for i, p in enumerate(copied(c, sites, GAME, lines, {0xA4: ('R', 0)})):
        if i == 15:
            require(offset == GAME[0] + stride, '6030 row cursor')
            offset = GAME[0]
        if i == 18:
            offset = GAME[0] + GAME[15]
        block = 'n' if i == 0 else 'row' if i < 15 else 'm' if i == 15 else 'pair' if i < 18 else 'tail'
        expr = str(offset)
        if i:
            expr += f'+{stride}' + ('i' if i < 15 else 'n')
        if i == 9:
            expr += '+4j'
        if i in (16, 17):
            expr += '+8k'
        if i == 18:
            expr += '+8m'
        use = uses.get(i, '')
        record(
            'room-6030', f'{pc:X}', i, block, f'{p.pc:X}', p.line, p.width, expr, p.base, p.offset, p.step, use
        )
        result.append(row(expr, p.width, f'{p.pc:X}', address(p).replace('4i', '4j' if i == 9 else '4k'), use))
        offset += p.width * (14 if i == 9 else 1)
    return [
        '## 6030：按名字找 R，再寫隊、14 欄與兩組旗標',
        '',
        f'Room `{pc:X} → 816B00`。取 n 人都已有物件的情形，i 為人、j 為 14 欄、k 為末段 m 對。`817233 / 81724E` 是各 12 B 的**本機**複製，不多算輸入。',
        *result,
        '',
        '1. `816CA3` 查 R，先在 R+16、R+710 判斷分組（隊 0 或 1 且有號短值 <1），可取 R+28 交 `582490`。**此時尚未從同一列讀新的隊值**。名字另交 `59A800`。',
        '2. C 的 `if (v39)` 和 PE `816D65` 在上述使用之後，故不為缺名虛構安全的短列長度。完整臂 `816E0F` 才寫 R+16。字串等於 U+1 才另寫 U+40 起；U=I+4056。',
        '3. 後五值的**讀序**是 3,4,0,1,2，呼 `5B9560` 卻先處理 0,1,2。詳見[技能位元](skill-flags.md)與[14 欄進比賽](../gameplay.md#名單與面板)。',
    ]


def sizes(record):
    lines = table('Room ID', '條件例', '讀到幾 B')
    for op, matched, n in (
        (0, None, 0),
        (1, None, 0),
        (1, None, 1),
        (1, None, 3),
        (2, False, 0),
        (2, True, 0),
        (3, None, 0),
        (4, None, 0),
    ):
        length = size6017(op, n=n, matched=matched)
        record('room-6017-sizes', op, None if matched is None else int(matched), n if op == 1 else None, length)
        note = f'操作 {op}' + (
            f'，n={n}' if op == 1 else ('，命中' if matched else '，缺名') if op == 2 else ''
        )
        lines.append(row(6017, note, length))
    for n in (0, 1, 2, 6, 10):
        for m in (0, 1, 3):
            length = size6030(n, m)
            record(
                'room-6030-sizes',
                n,
                m,
                GAME[0],
                n * (size6030(1, 0) - size6030(0, 0)),
                m * sum(GAME[16:18]),
                GAME[15] + GAME[18],
                length,
            )
            if n in (1, 6) and m != 1:
                lines.append(row(6030, f'n={n}, m={m}', length))
    return [
        '## 每次輸入從零重算',
        '',
        f'6017 操作 1：`{size6017(1)}+{FULL[15]}n`，含六次 Mission；6030 物件齊全：`{size6030(0, 0)}+{size6030(1, 0) - size6030(0, 0)}n+{sum(GAME[16:18])}m`。n 意義不同。這是各路徑讀取量，不是幀長或人數規則。',
        *lines,
        '',
        '共用尾段即使不再前進游標，仍有狀態與畫面操作，見[標記與刪除](room-members.md)。',
    ]


def report(c, sc, routes, record, check):
    document(
        'roster',
        '房內名單｜6017 與 6030 共用哪一列',
        (
            sizes(record),
            users(c, routes, record),
            gameplay(c, routes, record),
        ),
        check,
    )
