"""Special-character roster: row copies, moving window, and the two distinct status decisions."""

import re
from itertools import product
from typing import NamedTuple

from client import instructions, publish, require, row, table
from creation_ui import buttons, csv, text, witnesses
from wardrobe import pushes
from wire import reads

TABLES = {
    'special-fields': 'id function readVA field width rowOffset memoryOffset step role',
    'special-select': 'status already popup change query select goesTo11',
    'special-window': 'width count start selected oldAbsolute delta nextStart nextSelected nextAbsolute query',
    'special-first': 'group statuses select query',
    'special-transfer': 'commandOffset width from10 to11 role pushVA copyVA',
}

# Stack-row base magnitudes and vector strides. Roles refer to subsequent uses only.
ROWS = {
    8717: (0x6691F0, 52, 40, ((4, 'DWORD'), (2, '隊鍵'), (33, '33 B'))),
    8052: (
        0x668E70,
        64,
        56,
        (
            (4, 'DWORD'),
            (23, '查詢鍵'),
            (4, '+28'),
            (4, '+32'),
            (4, 'FaceID'),
            *((2, '位置 ' + str(i) if i < 3 else '短值 ' + str(i)) for i in range(7)),
            (1, '狀態'),
        ),
    ),
}
# L395016-395029 and L399026-399034. The last two payloads are copied into locals, not adjacent object fields.
TRANSFER = (
    (2, '+512', '+472', '組', 0x668735, 0x66874B),
    (72, '+316', '+188', '首值 0 數值區（含間隙）', 0x668762, 0x668778),
    (56, '列', '+260', '記憶體列，含填充', 0x66878F, 0x6687C0),
    (23, '列+4', '+332', '重複查詢鍵', 0x6687D7, 0x66880C),
    (4, '+500', 'v12', '本頁數值', 0x668823, 0x668839),
    (4, '+484', 'v11', '組 15 的位置來源', 0x668850, 0x668866),
)


class Decision(NamedTuple):
    popup: bool
    change: bool
    query: bool
    select: str


def decide(status, already):
    """A valid row. select means a *separate* press with that row current, not a continuation."""
    require(0 <= status < 256, '8052 byte')
    change = status != 2 and not already
    return Decision(
        status == 1, change, change, {2: 'Position Error', 1: 'T_INFO_CHANGE_CHARACTER_02'}.get(status, '11')
    )


def first(group, statuses, selected=0):
    """Fresh window with start=0 and at least one returned row."""
    require(0 <= selected < len(statuses), 'initial row')
    if group != 15:
        return selected
    return next((j for j, b in enumerate(statuses) if b != 2), None)


def shift(width, count, start, selected, delta):
    require(
        width > 0
        and 0 <= start <= max(0, count - width)
        and 0 <= selected < min(width, count - start)
        and delta in (-1, 1),
        'roster window',
    )
    if delta < 0 and start > 0:
        return start - 1, min(width - 1, selected + 1), True
    if delta > 0 and start + width < count:
        return start + 1, max(0, selected - 1), True
    return start, selected, False


def neighbors(index, count):
    require(0 <= index < count, 'current team')
    return (index - 1) % count if count > 2 else None, (index + 1) % count if count > 1 else None


def copies(c, op):
    fn, base, stride, layout = ROWS[op]
    code = c.asm(fn)
    events = reads(c, fn, 1)
    require([w for _, w in events] == ['2', '4'] + ['↻' + str(n) for n, _ in layout], f'{op} physical reads')
    where = {pc: i for i, (pc, _, _) in enumerate(code)}
    off = 0
    for field, ((pc, _), (size, label)) in enumerate(zip(events[2:], layout, strict=True)):
        _, inst, arg = code[where[pc] - 2]
        m = re.fullmatch(r'lea edx, \[ebp - (0x\w+)\]', inst + ' ' + arg)
        require(m, f'{pc:X}: row destination')
        at = base - int(m[1], 16)
        yield pc, field, size, off, at, stride, label
        off += size


def verify(c):
    instructions(
        c,
        {
            0x666F19: 'mov dword ptr [ecx + 0x294], 0',
            0x66E8AA: 'mov dword ptr [eax + 0x294], 1',
            0x667225: 'call 0xb13d70',
            0x6674AE: 'call 0x5e73c0',
            0x6676DD: 'call 0x667760',
            0x6676F6: 'call 0x668030',
            0x667708: 'cmp ecx, 0xf',
            0x667713: 'call 0x667f80',
            0x668DA8: 'add edx, 0x1f4',
            0x668DEE: 'mov dword ptr [ecx + 0x19c8], edx',
            0x668DFD: 'add ecx, 0x1e4',
            0x668E39: 'lea ecx, [eax + edx*8 + 0xdc]',
            0x668E58: 'mov dword ptr [ecx + eax*8 + 0xe0], 0x64',
            0x6692D8: 'lea ecx, [ebp - 0x34]',
            0x6692E5: 'call 0x66e910',
            0x6692F5: 'imul eax, eax, 0x28',
            0x669301: 'movzx eax, word ptr [edx + eax + 4]',
            0x66930A: 'call 0x668100',
            0x66816D: 'add ecx, 0x200',
            0x668E93: 'call 0x66eb20',
            0x668EC2: 'add edx, 0x1f0',
            0x669065: 'lea ecx, [ebp - 0x40]',
            0x669072: 'call 0x66ea40',
            0x669086: 'cmp eax, 0xf',
            0x6690B7: 'imul edx, edx, 0x38',
            0x6690C3: 'movzx edx, byte ptr [ecx + edx + 0x28]',
            0x6690C8: 'cmp edx, 2',
            0x6690ED: 'call 0x668200',
            0x6690F8: 'mov dword ptr [edx + 0x1ec], eax',
            0x66912A: 'call 0x668200',
            0x66827C: 'push 0x17',
            0x6682A8: 'add ecx, 0x1f4',
            0x6682DA: 'cmp edx, 0xf',
            0x6682E5: 'mov ecx, dword ptr [eax + 0x1e4]',
            0x668337: 'call 0xc6e600',
            0x6693AD: 'cmp dword ptr [edx + 0x1e8], 0',
            0x669420: 'cmp dword ptr [edx + 0x1ec], eax',
            0x669493: 'call 0x668200',
            0x669566: 'cmp dword ptr [eax + 0x1ec], 0',
            0x6695B1: 'call 0x668200',
            0x6695BB: 'push 0x1e',
            0x6695C6: 'call 0xfe0e86',
            0x669616: 'movzx edx, byte ptr [ecx + edx + 0x28]',
            0x66961B: 'cmp edx, 2',
            0x66963E: 'cmp eax, 1',
            0x669683: 'call 0x5e9920',
            0x6696A2: 'mov dword ptr [ecx + 0x1ec], edx',
            0x6696F4: 'call 0x668200',
            0x6698C8: 'call 0x668100',
            0x6699E0: 'call 0x668100',
            0x669A3B: 'cmp ecx, 2',
            0x669A53: 'call 0x5e9920',
            0x669A79: 'cmp edx, 1',
            0x669ABE: 'call 0x5e9920',
            0x669AED: 'push 0xb',
            0x669B19: 'add edx, 0x200',
            0x669B54: 'push 3',
            0x66A09E: 'jne 0x66a2a1',
            0x66A263: 'cmp dword ptr [ebp - 0xc], 0xc',
            0x66A275: 'lea edx, [ecx + eax*8 + 0x184]',
            0x66A294: 'mov dword ptr [edx + ecx*8 + 0x188], 0x64',
            0x66A2A4: 'call 0x66a2f0',
            0x66889D: 'mov edx, dword ptr [eax + 0xa0]',
            0x6688DC: 'call 0x676070',
            0x671758: 'add edx, 0x1d8',
            0x671779: 'add edx, 0xbc',
            0x67179A: 'add edx, 0x104',
            0x6717BB: 'add edx, 0x14c',
        },
    )
    pushes(
        c,
        {
            0x669654: 'T_INFO_CHANGE_CHARACTER_02',
            0x669A46: 'Position Error',
            0x669A8F: 'T_INFO_CHANGE_CHARACTER_02',
        },
    )
    witnesses(
        c,
        {
            394523: '488) = 0',
            394524: '492) = 0',
            394526: '504) = 0',
            394528: '6600',
            394529: '500)',
            394857: '[0] = Src',
            394858: '+ 256)',
            394877: 'v4 = -1',
            394880: 'v5 = 0',
            394886: '8043',
            395199: '+ 500)',
            395236: 'v7[0]',
            395273: '+ 40) != 2',
            395275: '668200',
            395330: '0x21u',
            395398: ' + 123)',
            395412: ' + 122)',
            395439: ' + 123)',
            395444: 'v56 < result',
            395464: 'button_team_chargedpopup_left',
            395476: ' + 122)',
            395508: '3,',
            395610: '66A2F0',
            398803: 'v40, 0)',
            399029: '0x17u',
        },
    )
    keys = buttons(c, 10)
    prefix = 'button_character_chargedpopup_'
    require(
        keys[prefix].prefix and keys[prefix].push < keys[prefix + '8'].push and len(prefix) == 30,
        'numbered slot prefix',
    )
    for fn, widths in ((0x668D90, ['4', '4', '↻4']), (0x66A070, ['4'] * 14 + ['↻4'])):
        require([w for _, w in reads(c, fn, 1)] == widths, f'{fn:X} roster updates')
    state = [
        int(z.split(', ')[1], 0)
        for pc, op, z in c.asm(0x66A070)
        if 0x66A0A0 <= pc <= 0x66A239 and op == 'add' and z.startswith('edx, 0x')
    ]
    require(state == [316, 320, 324, 328, 332, 384, 336, 340, 344, 348, 356, 360, 352], 'first-page 13 writes')


def report(c, sc, record, check):
    verify(c)
    lines = [
        '# 特殊角色第一頁｜選到一列，能不能繼續？',
        '',
        '[創角指南](../creation.md) · [入口](creation-menu.md) · [卡片與版面](creation-cards.md) · [下一頁](creation-options.md)',
        '',
        '## 先取隊，再取列',
        '',
        '工廠 10：L394523–394529 清起點 +488、相對游標 +492、筆數 +496、隊索引 +504，G+6600 → +500，+512 是組。L394618–394621 取版位，`8716(組)`；組 15 再呼 `8053`。這是本地呼叫順序，不是回覆順序。',
        '- `8717`：頭 2 B、筆數 4 B，每列 39 B → 40 B 物件。`6691F0` 追加至 +188，取當前列 +4 的短值和組交 `668100`（8051），不是用 33 B 當檔名。',
        '- `8052`：`668E70` 先對 +204 呼 `66EB20`，頭 2 B、筆數 4 B，每列 54 B → 56 B 物件。下表的來源、目的皆從**列頭**起算，不含 6 B 頭。用途按消費端，不猜空白欄意義。',
    ] + table('ID', '序', '讀 VA', '寬', '來源', '物件', '用途')
    for op, (fn, _, stride, _) in ROWS.items():
        items = list(copies(c, op))
        positions = [r[4] for r in items]
        require(
            positions == ([0, 4, 6] if op == 8717 else [0, 4, 28, 32, 36, 42, 44, 46, 48, 50, 52, 54, 40]),
            f'{op} offsets',
        )
        require(
            sum(x[2] for x in items) == (39 if op == 8717 else 54)
            and all(x[4] + x[2] <= stride for x in items),
            'row length',
        )
        for pc, j, n, off, at, step, label in items:
            record('special-fields', op, f'{fn:X}', f'{pc:X}', j, n, off, at, step, label)
            lines.append(row(op, j, f'{pc:X}', n, off, at, label))
    lines += [
        '',
        '狀態是列末單 byte，落在物件 +40，並不在七個短值後面。`66A940` 取 +36 查名字；`668200` 卻從 +4 複製 23 B，配首值 0、+500、組 15 的 +484（其餘 −1）問 8043。兩個鍵不能調換。',
        '`8054` 把第一個值放 +500 及 G+6600、第二個放 +484，之後 12 個值進 +220 每 8 B 一格，相鄰寫 100。`8044` 在 10 的 `66A070` 只有首值 0 續寫 13 欄與 +388 起 12 格（亦補 100），其他首值仍跳到 `66A2F0` 重畫。沒有在這一支讀造型物品。',
        '',
        '## 初次、換列、確認是三個判斷',
        '',
        '只代入已存在的列，初始起點 0；表列為合成狀態序列。非 15 用目前起點＋游標，不先查狀態。15 在 L395270–395279 掃第一個不是 2 的列，包括 1；全 2 時這段不發查詢。',
    ] + table('狀態序列', '組 1 查第幾列', '組 15 查第幾列')
    for statuses in ((1, 0), (2, 1, 0), (2, 2), (0, 2, 1), (3, 2, 1)):
        targets = []
        for group in (1, 15):
            j = first(group, statuses)
            record('special-first', group, csv(statuses), j, int(j is not None))
            targets.append('–' if j is None else j)
        lines.append(row(csv(statuses), *targets))
    lines += [
        '',
        'L395421–395449 是前綴 30 字元再讀數字，`_8` 的額外逐字比較在後，不能多算一格。點列只在索引改變且狀態不為 2 時重問；1 彈訊息後**繼續比游標**。末欄獨立測「當前列為此狀態時按 select」，不是說剛點 2 會移到該列。',
    ] + table('狀態', '同格', '點列提示', '移游標', '問 8043', '另按 select')
    for status, already in product((0, 1, 2, 3, 255), (0, 1)):
        d = decide(status, already)
        record(
            'special-select',
            status,
            already,
            int(d.popup),
            int(d.change),
            int(d.query),
            d.select,
            int(d.select == '11'),
        )
        lines.append(row(status, already, int(d.popup), int(d.change), int(d.query), d.select))
    key = 'T_INFO_CHANGE_CHARACTER_02'
    n, title = text(sc, key)
    lines += [
        '',
        f'`{key}` 的台版文字行 {n} 是 `{title}`，不能從字面推理由。2 給 `Position Error`，其餘路徑是對 11 發命令 3 再排切頁；都不代表伺服器同意。',
        '',
        '## 捲動不是再點一次',
        '',
        '以 (起點, 相對游標) 定位。上：起點>0 才減一，游標加一且不超過末格；下：起點＋格數小於筆數才加一，游標減一且不低於 0。成功都會呼 `668200`，即使絕對列沒變；這兩點不走上述狀態比較。左右隊鍵則把起點與游標都清 0、隊索引循環、重問 8051。',
    ] + table('寬', '筆數', '可測步', '有效捲動', '仍同一列且重問', '改列且重問')
    for width in (3, 5):
        for count in (width - 1, width, width + 2):
            steps = queries = same = 0
            for start, selected, d in product(
                range(max(count - width, 0) + 1), range(min(width, count)), (-1, 1)
            ):
                new, ix, query = shift(width, count, start, selected, d)
                steps += 1
                queries += query
                same += query and start + selected == new + ix
                record(
                    'special-window',
                    width,
                    count,
                    start,
                    selected,
                    start + selected,
                    d,
                    new,
                    ix,
                    new + ix,
                    int(query),
                )
            lines.append(row(width, count, steps, queries, same, queries - same))
    lines += [
        '',
        '## 10 → 11 的本機傳遞',
        '',
        '11 在 L398800–398803 回問 10.v40(0)。`668690` 的六次複製，由 `671740` 讀回。這是同一程式內的資料，不能按 54 B 的外部列拆。',
    ] + table('起點', 'B', '10', '11', '內容', '複製 VA')
    off = 0
    for size, src, dst, label, push, pc in TRANSFER:
        instructions(c, {push: f'push {size if size < 10 else hex(size)}', pc: 'call 0xfe0cc4'})
        record('special-transfer', off, size, src, dst, label, f'{push:X}', f'{pc:X}')
        lines.append(row(off, size, src, dst, label, f'{pc:X}'))
        off += size
    require(off == 161, 'local transfer')
    lines += [
        '',
        '共 161 B。另由 `676070` 傳 +516…528 四值至下一頁 +476…488。這些不是第七段。清單 23 B 鍵、顯示用 FaceID、跨頁數值中的 +216 可能來自不同寫點，不預設三者一致。',
        '',
        '`special-fields.tsv`、`special-first.tsv`、`special-select.tsv`、`special-window.tsv`、`special-transfer.tsv`。序皆 0 起，不對空名單、缺頁或畫面並發給出執行保證。',
    ]
    publish('creation-list.md', lines, check)
