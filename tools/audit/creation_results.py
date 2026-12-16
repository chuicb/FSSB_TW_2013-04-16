"""UI consequences of 8037 and 8044. Preserve physical sites separately from possible branches."""

import struct

from client import BASE, instructions, publish, require, row, table
from creation_ui import TOP, text, witnesses
from ui_calls import literal
from wardrobe import pushes
from wire import SEND, describe_write, reads

TABLES = {
    'create-replies': 'layer id first branch exampleBytes',
    'create-status': 'layer value compareVA Cline changePage reenable command key keyVA textLine text',
    'create-unlabeled': 'start site copy width offset source',
}
# Branch group associated with each comparison, not packet order. The normal -2 group goes via Channel.
MESSAGES = {
    -1: 'CHAR_012',
    -2: 'CHAR_013',
    -5: 'CHAR_013',
    -7: 'CHAR_013',
    -3: 'CHAR_044',
    -4: 'CHAR_045',
    -6: 'CHAR_046',
    -10: 'ITEM_024',
    -11: 'ITEM_098',
    -12: 'ITEM_097',
    -15: 'ITEM_099',
    -22: 'ITEM_043',
    -110: 'ITEM_106',
}
LINES = {
    9: (393890, 393931, 393956, 393975, 393976, 393977, 393994, 394013, 394032, 394051, 394070, 394089, 394108),
    11: (
        400283,
        400322,
        400331,
        400347,
        400368,
        400368,
        400368,
        400389,
        400410,
        400431,
        400452,
        400473,
        400494,
        400515,
        400536,
        400557,
    ),
}


def branch(layer, first):
    if layer == 9:
        return {0: '數值', 1: '建模', 2: '結果', 5: '項數'}.get(first, '略過')
    require(layer == 11, 'creation reply layer')
    if first in (0, 4):
        return '數值'
    return '建模' if first == 1 else '結果'


def size(layer, first, count=0, event=False):
    """Reads on one branch of a complete example only, not a declared or minimum protocol length."""
    what = branch(layer, first)
    if what == '數值':
        return 4 * (1 + 7 + 24 if layer == 9 else 1 + 13 + 12)
    if what == '建模':
        require(count >= 0, 'preview count')
        return 4 * ((6 if layer == 9 else 5) + count)
    if what == '結果':
        return 16 if event else 8
    return 8 if what == '項數' else 4


def effect(layer, status):
    """Only the named reply branches. The trailing string is a Channel command, not a TCP id."""
    require(layer in (9, 11), 'creation result')
    special = layer == 11
    command = ''
    message = ''
    if status == 1:
        command = '' if special else '組 6 才 40(1)'
    elif status == 2 and special:
        command = '7(2)'
    elif status in (-2, -5, -7) and not special:
        command = '14(2)'
        message = 'T_MSG_CHAR_031'
    elif status in MESSAGES and (special or status not in (-12, -15)):
        message = 'T_MSG_' + MESSAGES[status]
    restore = (status not in (1, 2)) if special else bool(message or status == 1)
    return int(status in (1, 11) or bool(command)), int(restore), command, message


def verify(c, routes):
    require(
        {
            (r.scope, r.op, r.fn)
            for r in routes
            if r.scope in ('CreateChar_2', 'CreateChar_Special2') and r.op in (8037, 8044, 6080)
        }
        == {
            ('CreateChar_2', 8037, 0x665170),
            ('CreateChar_2', 6080, 0x666CA0),
            ('CreateChar_Special2', 8044, 0x6746A0),
            ('CreateChar_Special2', 6080, 0x675FB0),
        },
        'form dispatch',
    )
    require(not any(r.op == 6202 for r in routes), 'no independent 6202 route')
    instructions(
        c,
        {
            0x662870: 'call 0x665170',
            0x671E57: 'call 0x6746a0',
            0x6651C6: 'cmp dword ptr [ebp - 0x14], 0',
            0x6651CA: 'jne 0x6653b6',
            0x6652DE: 'cmp dword ptr [ebp - 0x18], 0xc',
            0x6653B6: 'cmp dword ptr [ebp - 0x14], 1',
            0x6653BA: 'jne 0x6656be',
            0x6656BE: 'cmp dword ptr [ebp - 0x14], 2',
            0x6656C2: 'jne 0x666662',
            0x6656D5: 'call 0xfe0cc4',
            0x666662: 'cmp dword ptr [ebp - 0x14], 3',
            0x666668: 'jmp 0x6666a4',
            0x66666A: 'cmp dword ptr [ebp - 0x14], 5',
            0x66666E: 'jne 0x6666a4',
            0x6658BF: 'cmp dword ptr [ebp - 0x1e8], 1',
            0x6658CE: 'call 0x5f5210',
            0x6659EA: 'movsx ecx, word ptr [eax + 0x11c]',
            0x6659F1: 'cmp ecx, 6',
            0x665A8D: 'push 0x28',
            0x665D42: 'push 0xe',
            0x6746FA: 'je 0x674706',
            0x674700: 'jne 0x6749a5',
            0x6749A9: 'jne 0x674b1c',
            0x674B1C: 'cmp dword ptr [ebp - 0x14], 2',
            0x674B20: 'je 0x674b2f',
            0x674B22: 'mov ecx, 6',
            0x674B27: 'test ecx, ecx',
            0x674B29: 'je 0x675d28',
            0x674B39: 'call 0xfe0cc4',
            0x674CF0: 'cmp dword ptr [ebp - 0x30], 1',
            0x674CFC: 'call 0x5f5210',
            0x674EC7: 'push 7',
            0x675BBA: 'jne 0x675cef',
            0x675D0E: 'push 1',
            0x675D21: 'call eax',
            0x675D23: 'jmp 0x675f92',
            0x675D28: 'cmp dword ptr [ebp - 0x14], 3',
            0x675D3F: 'call 0xfe0cc4',
            0x675D50: 'cmp dword ptr [ebp - 0x20ec], 1',
            0x675D5F: 'call 0x673e30',
            0x675D69: 'cmp dword ptr [ebp - 0x20ec], -1',
            0x675E7F: 'cmp dword ptr [ebp - 0x20ec], -2',
            0x5F529C: 'push 0x17be',
            0x5F52A1: 'call 0xc6e600',
            0x67273E: 'ret',
            0x4436C8: 'lea ecx, [ebp - 0x18]',
            0x4436CB: 'call 0x4459c0',
        },
    )
    witnesses(
        c,
        {
            360440: 'case 14:',
            360451: 'T_MSG_CHAR_031',
            393892: 'v112 = ',
            393894: 'v113 = ',
            393904: '> 0',
            393913: '> 0',
            393921: '> 1',
            393942: '== 6',
            393951: '40,',
            393991: '14,',
            399553: 'return result;',
            400281: 'v131 = ',
            400297: '> 0',
            400306: '> 0',
            400314: '> 1',
            400343: '7,',
            400579: 'top_create',
        },
    )
    pushes(
        c,
        {
            0x61A36C: 'T_MSG_CHAR_031',
            0x665804: 'T_EVENT_DUMNDUM_001',
            0x66586F: 'T_EVENT_DUMNDUM_002',
            0x674C47: 'T_EVENT_DUMNDUM_001',
            0x674CA6: 'T_EVENT_DUMNDUM_002',
            0x675CEF: TOP + 'create',
            0x675E07: 'T_MSG_CHAR_012',
            0x675F1F: 'T_MSG_CHAR_013',
        },
    )
    for fn, spec in (
        (0x665170, ['4'] * 8 + ['↻4'] * 2 + ['4'] * 5 + ['↻4'] + ['4'] * 4),
        (0x6746A0, ['4'] * 14 + ['↻4'] + ['4'] * 4 + ['↻4'] + ['4'] * 4),
    ):
        require([w for _, w in reads(c, fn, 1)] == spec, f'{fn:X}: physical read sites')
    incoming = [
        pc
        for pc, op, z in c.asm(0x6746A0)
        if op.startswith('j') and z.startswith('0x') and 0x675D28 <= int(z, 16) < 0x675F92 and pc < 0x675D28
    ]
    require(incoming == [0x674B29], 'constant branch, other direct predecessors')


def comparisons(c, sc, layer):
    fn, offset = (0x665170, 0x1E0) if layer == 9 else (0x6746A0, 0x28)
    code = c.asm(fn)
    target = f'dword ptr [ebp - {offset:#x}], '
    tests = [(pc, int(z[len(target) :], 0)) for pc, op, z in code if op == 'cmp' and z.startswith(target)]
    expect = (
        [11, 1] + ([2] if layer == 11 else []) + [k for k in MESSAGES if layer == 11 or k not in (-12, -15)]
    )
    require([v for _, v in tests] == expect, f'{fn:X}: status tests')
    last = 0x666662 if layer == 9 else 0x675D28
    keys = {
        literal(c, arg): pc
        for pc, op, arg in code
        if op == 'push' and pc < last and (literal(c, arg) or '').startswith('T_MSG_')
    }
    # Match -2/-5/-7 to a shared body. Other messages have one distinct push each.
    restored = [
        pc
        for pc, op, arg in code
        if tests[0][0] < pc < last and op == 'push' and literal(c, arg) == TOP + 'create'
    ]
    require(len(restored) == (10 if layer == 9 else 12), f'{fn:X}: re-enable sites')
    for (pc, value), n in zip(tests, LINES[layer], strict=True):
        require(
            (f'case {value}:' if layer == 9 and value != 11 else f'== {value} ')
            in c.lines[n].replace('(_DWORD *)', ''),
            f'{fn:X} L{n}: {value}',
        )
        switch, restore, cmd, key = effect(layer, value)
        # Special event 11 returns to the 1/2/negative tests and finally the unmatched arm.
        start = 0x675CED if layer == 11 and value == 11 else pc
        if value in (-2, -5, -7):
            start = tests[expect.index(-7)][0]
        end = next((p for p, _ in tests if p > start), last)
        require(any(start < k < end for k in restored) == bool(restore), f'{pc:X} restore')
        loc = None
        if key:
            loc = 0x61A36C if cmd else keys[key]
            require(cmd or start < loc < end, f'{pc:X}: {key}')
        yield (
            value,
            f'{pc:X}',
            n,
            switch,
            restore,
            cmd,
            key,
            f'{loc:X}' if loc else '',
            *(text(sc, key) if key else (None, '')),
        )


def unlabeled(c):
    """IDA has no function here. A fresh stream is essential following the two switch tables."""
    entry, stop = 0x672770, 0x672A00
    require(c.fn_at(entry) == 0x671F00 and c.ends[0x671F00] == stop and entry not in c.line, 'missing boundary')
    require(all(0x671F00 <= c.u32(p) < 0x67273E for p in range(0x672740, entry, 4)), '12 switch targets')
    code = list(c.md.disasm_lite(c.pe[entry - BASE : stop - BASE], entry))
    ops = {pc: f'{op} {arg}'.strip() for pc, _, op, arg in code}
    for pc, inst in {
        entry: 'push ebp',
        entry + 1: 'mov ebp, esp',
        0x6727B8: 'mov edx, dword ptr [ecx + 0x19c8]',
        0x6727CA: 'mov dword ptr [ebp - 0x10], eax',
        0x6727EF: 'push 0x108cb90',
        0x672802: 'push 0xe',
        0x672807: 'call 0xc59880',
        0x672840: 'push 0xf',
        0x672869: 'lea ecx, [ebp - 0x10]',
        0x6729B3: 'push 0x207f',
        0x6729B8: 'call 0xc6e600',
        0x6729F9: 'ret',
    }.items():
        require(ops.get(pc) == inst, f'{pc:X} separate decode')
    require(
        literal(c, '0x108cb90') == 'textinput_charid'
        and not c.xrefs({entry})[entry]
        and struct.pack('<I', entry) not in c.pe,
        '672770 literal or references',
    )
    require(
        [pc for pc, inst in ops.items() if inst == 'call 0xfe0cc4']
        == [0x672850, 0x672874, 0x6728A1, 0x6728CE, 0x6728FB, 0x672928, 0x672955, 0x672982],
        '8319 copies',
    )
    off = 0
    for i, (pc, _, op, z) in enumerate(code):
        if (op, z) != ('call', '0xfe0cc4'):
            continue
        size = 15 if not off else 4
        if off > 15:
            step = int(code[i - 4][3].split(', ')[1], 0)
            require(
                ops[code[i - 4][0]] == f'add ecx, {step:#x}' and ops[code[i - 6][0]] == 'push 4', '8319 member'
            )
            src = f'+{step}'
        else:
            src = 'textinput_charid' if off == 0 else 'G+6600'
        yield f'{entry:X}', '6729B8', f'{pc:X}', size, off, src
        off += size
    info = describe_write(c, 0x6729B8, SEND)
    require((info.op, info.length, off) == (8319, 43, 43), '8319 physical length')


def report(c, sc, routes, record, check):
    verify(c, routes)
    lines = [
        '# 創角回覆｜結果碼、按鈕復原與兩個容易誤連的區塊',
        '',
        '[創角指南](../creation.md) · [按建立](creation-forms.md) · [收點總表](primary-receive.md) · [送點總表](primary-send.md)',
        '',
        '## 第一欄決定如何讀第二欄',
        '',
        '按 9 的 8037 和 11 的 8044 各自追蹤。只測完整的單臂，B 包含首值，不含外層頭；模型例假設有兩個碼，結果例不用事件追加。10 的同號 [8044](creation-list.md) 是另一個入口。',
    ] + table('首值例', '9 的分支', 'B', '11 的分支', 'B')
    for first in (0, 1, 2, 3, 4, 5, 6, -1, 99):
        cols = [first]
        for layer, op in ((9, 8037), (11, 8044)):
            what, n = branch(layer, first), size(layer, first, 2)
            cols.extend([what, n])
            record('create-replies', layer, op, first, what, n)
        lines.append(row(*cols))
    lines += [
        '',
        '- 9 的 0 是 7 個欄位、12 對值，11 的 0/4 是 13 個欄位、12 個值各補 100。1 的總量分別 `24+4n`、`20+4n`。第二欄不是一律為結果碼。',
        '- `674B1C` 比 2，等於就去結果；否則是 **`mov ecx,6; test ecx,ecx; je 675D28`**。常數非零，所以不是「只收 2 或 6」。排除 0、4、1 後都走結果；舉 99 是為了分辨條件，不是聲稱有這種訊息。',
        '- `675D28` 的實體碼的確測首值 3，另讀 `675D3F`、等於 1 會呼 `673E30`，−1/−2 另有兩個文字鍵。但從 `6746A0` 往下，前面唯一直接跳入的是上述不成立的條件，`675D23` 也跳過。**不把它算成另一次送出**。原 `receive.tsv` 的最後一個 4 仍是實體讀點。',
        '',
        '## 進了結果分支才看這一欄',
        '',
        '「回 1」指排程關閉本頁、開 Channel；「復」指若取得建立鈕，這一支對它呼 +32(1)。命令是給 Channel.v40；不是命令代碼代表的伺服器規則。比較 VA 與 C 行對應該筆判斷。',
    ]
    for layer in (9, 11):
        lines += ['', f'### 工廠 {layer}'] + table(
            '值', '比較 VA', 'C 行', '回 1', '復', '另派', '文字鍵', '台版文字'
        )
        for fields in comparisons(c, sc, layer):
            record('create-status', layer, *fields)
            lines.append(row(*fields[:5], fields[5] or '–', fields[6] or '–', fields[-1] or '–'))
    lines += [
        '',
        '一般 −2/−5/−7 的訊息是再跟 `618C30` 命令 14 到 L360451，不是把特殊 −2 的文案複製過來。特殊結果 2 給 Channel 命令 7；不挪用內層另一個 `case 7` 解讀。未列值：9 此處沒有復原，11 末支仍嘗試復原。',
        '結果 11 先多讀兩個 DWORD（合計 16 B）：各自大於 0 才取 `T_EVENT_DUMNDUM_001/002`，第二個大於 1 還呼 `5F5210`（6078）。之後再進後續判斷，所以 11 這一頁也會到末支。',
        '−6 有 Lv16 文案，−11/−12 可同文不同鍵，−22 只有代稱。這些都是**收到某值後的畫面反應**；不能拿來計算帳號可開欄數、門檻是否通過或扣款。另有 6201 實體點，但既有分派索引沒有 6202 的獨立入口，不按相鄰數字造配對。',
        '',
        '## 8319 的 43 B 算對了，邊界要分開',
        '',
        '`send.tsv` 把 `6729B8` 列在最近的反編譯起點 `671F00`，無 C 行。後者是文字更新，L399553 返回、PE `67273E ret`。接著 `672740` 七個、`67275C` 五個 DWORD 全回到前面的標籤；不能把表當連續指令。',
        '從 `672770` 的獨立序言重新解碼，至 `6729F9 ret`，再六個填充 byte 到 `672A00`。`6727EF` 查輸入框、`672802` 有 14，複製區仍是 15。以下**只列實體證據**。',
    ] + table('複製 VA', '起點', 'B', '來源')
    sources = []
    for fields in unlabeled(c):
        record('create-unlabeled', *fields)
        sources.append(fields[-1])
        lines.append(row(fields[2], fields[4], fields[3], fields[5]))
    require(sources[2:] == ['+208', '+220', '+224', '+288', '+292', '+240'], '8319 offsets')
    lines += [
        '',
        '未見 `.text` E8 直呼 `672770`，映像也未見該入口的完整小端 DWORD。把 `4436CA` 誤讀為 E8 的候選其實在 `4436C8 lea` 內。未排除所有間接入口；不能把這塊接成更新文字必發 8319，也不以相鄰號接到 8318。',
        '',
        '`create-replies.tsv`、`create-status.tsv`、`create-unlabeled.tsv`。數值與訊息鍵可依 `keyVA` 回到原檔；`_031` 是經 Channel 的取字點。',
    ]
    publish('creation-results.md', lines, check)
