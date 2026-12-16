"""One DWORD, four Room routes. Text selection, cleanup, and button requests are separate observations."""

from itertools import product

from client import instructions, require, row, table
from creation_ui import csv, witnesses
from room_gates import Gate, project, read_bank
from room_probe import dispatch, document, immediate, translated
from room_ready import requested

TABLES = {
    'room-replies': 'id dispatchVA reader readVA Cline width',
    'room-reply-text': 'id condition keyVA Cline key textLine text targetVA',
    'room-start-values': 'mode first write2252 chat077 store2136 loading2 popupKey proposalVA typeVA finishVA reset1924 setupCalls zeroBranch',
    'room-returns': 'sample path mode chief flag690C flag5708 count4752 flag6604 blocks write1853 write1884 write1888 reset831840 start8 start9 pause8 pause9 cancel8 cancel9 readyCancel8 readyCancel9 afterStart8 afterStart9 afterPause8 afterPause9 afterCancel8 afterCancel9 afterReadyCancel8 afterReadyCancel9',
}
READERS = {
    6021: (0x80E3B0, 576813),
    6047: (0x819600, 581447),
    6025: (0x818590, 581094),
    8070: (0x818590, 581094),
}
# The last column is the call consuming the string, not necessarily the screen displaying it.
TEXT = (
    ('6021', '−4、−5', 0x80E404, 576824, 0x80E433),
    ('6021', '−6', 0x80E451, 576836, 0x80E480),
    ('6021', '其他負值', 0x80E495, 576843, 0x80E4C4),
    ('6047', '0，M=5', 0x819692, 581496, 0x81971B),
    ('6047', '0，M≠5', 0x8196CB, 581503, 0x81971B),
    ('6047', '1，M=5', 0x819746, 581459, 0x8197CF),
    ('6047', '1，M≠5', 0x81977F, 581466, 0x8197CF),
    ('6047', '非 0/1', 0x8197DE, 581480, 0x81982E),
    ('6025/8070', '非 −8，M=4', 0x81862D, 581102, 0x818697),
    *(
        ('6025/8070', str(code), pc, line, target)
        for code, pc, line, target in (
            (-1, 0x818F3A, 581173, 0x818F67),
            (-2, 0x818FA1, 581184, 0x818FCE),
            (-3, 0x8190E9, 581206, 0x819116),
            (-4, 0x819140, 581216, 0x81916D),
            (-5, 0x819194, 581226, 0x8191C1),
            (-6, 0x8192E7, 581248, 0x819314),
            (-7, 0x81933E, 581258, 0x81936B),
            (-10, 0x819392, 581268, 0x8193BF),
        )
    ),
)
POPUPS = (
    ((-1, -2), 0x818F06, 0x818F15, 0x818FEC),
    ((-3, -4, -5), 0x8190B5, 0x8190C4, 0x8191DF),
    ((-6, -7, -10), 0x8192B3, 0x8192C2, 0x8193F0),
)


def message_index(op, value, mode):
    if op == 6021:
        if value >= 0:
            return None
        return 0 if value in (-4, -5) else 1 if value == -6 else 2
    if op == 6047:
        return 3 + 2 * value + int(mode != 5) if value in (0, 1) else 7
    require(op in (6025, 8070), 'room result reader')
    # The separate MATCH_077 prefix is not the error dialog.
    return next((i for i in range(9, len(TEXT)) if TEXT[i][1] == str(value)), None)


def result_blocks(path, g, count):
    """The host's 6047 path calls 831840 *after* these groups; 818590 nonzero doesn't."""
    require(path in ('6047', 'nonzero'), 'button path')
    if g.chief == 1:
        yield path + 'Host' if path == 'nonzero' else '6047host'
        if g.mode == 4:
            yield path + 'M4'
    elif path == '6047':
        yield '6047other'
        if g.ready:
            if g.mode != 5:
                yield '6047hide'
            if g.f5708 != 1:
                yield '6047cancelOff' if count == 6 or g.mode == 5 else '6047cancelOn'
        if g.mode == 4 and g.chief == 2:
            yield '6047second'
    else:
        yield 'nonzeroOther'
        if g.mode == 4 and g.chief == 2:
            yield 'nonzeroSecond'
        if g.ready:
            yield 'nonzeroReady'


def readers(c, sc, routes, record):
    lines = table('收', '分派', '讀者', '取 4 B', 'C 行')
    for op, (fn, n) in READERS.items():
        via, (pc,) = dispatch(c, routes, op, fn, (4,))
        require(c.fn(n) == fn and '*a2' in c.lines[n], f'L{n}: first DWORD')
        args = (op, f'{via:X}', f'{fn:X}', f'{pc:X}', n)
        record('room-replies', *args, 4)
        lines.append(row(*args))
    instructions(
        c,
        {
            0x80E3E0: 'cmp dword ptr [ebp - 8], 0',
            0x80E3E4: 'jge 0x80e4c9',
            0x80E3EA: 'cmp dword ptr [ebp - 8], -4',
            0x80E3EE: 'je 0x80e3f6',
            0x80E3F0: 'cmp dword ptr [ebp - 8], -5',
            0x80E3F4: 'jne 0x80e43d',
            0x80E43D: 'cmp dword ptr [ebp - 8], -6',
            0x80E441: 'jne 0x80e487',
            0x819671: 'cmp dword ptr [ebp - 0x14], 0',
            0x819675: 'jne 0x819725',
            0x819681: 'cmp dword ptr [ecx + 0x4cc], 5',
            0x819688: 'jne 0x8196c3',
            0x819720: 'jmp 0x819833',
            0x819725: 'cmp dword ptr [ebp - 0x14], 1',
            0x819729: 'jne 0x8197d6',
            0x819735: 'cmp dword ptr [eax + 0x4cc], 5',
            0x81973C: 'jne 0x819777',
            0x8197D4: 'jmp 0x819833',
            0x8185E6: 'cmp dword ptr [ebp - 0x38], -8',
            0x8185EA: 'je 0x8186bc',
            0x8185F6: 'cmp dword ptr [ecx + 0x4cc], 4',
            0x8185FD: 'jne 0x8186bc',
            0x818609: 'mov dword ptr [edx + 0x8cc], 0',
            0x8186C5: 'mov dword ptr [eax + 0x858], ecx',
            0x818933: 'cmp dword ptr [ecx + 0x858], 0',
            0x81893A: 'jne 0x818d6d',
            0x818E5B: 'cmp dword ptr [eax + 0x858], -1',
            0x818E62: 'je 0x818e77',
            0x818E6A: 'cmp dword ptr [ecx + 0x858], -2',
            0x818E71: 'jne 0x818ffe',
            0x818F20: 'cmp dword ptr [edx + 0x858], -1',
            0x818F27: 'jne 0x818f81',
            0x818F87: 'cmp dword ptr [ecx + 0x858], -2',
            0x818F8E: 'jne 0x818fe6',
            0x819004: 'cmp dword ptr [ecx + 0x858], -3',
            0x81900B: 'jg 0x8191f1',
            0x819017: 'cmp dword ptr [edx + 0x858], -5',
            0x81901E: 'jl 0x8191f1',
            0x8190CF: 'cmp dword ptr [edx + 0x858], -3',
            0x8190D6: 'jne 0x819120',
            0x819126: 'cmp dword ptr [ecx + 0x858], -4',
            0x81912D: 'jne 0x819174',
            0x81917A: 'cmp dword ptr [eax + 0x858], -5',
            0x819181: 'jne 0x8191c6',
            0x8191F7: 'cmp dword ptr [eax + 0x858], -6',
            0x8191FE: 'je 0x819222',
            0x819206: 'cmp dword ptr [ecx + 0x858], -7',
            0x81920D: 'je 0x819222',
            0x819215: 'cmp dword ptr [edx + 0x858], -0xa',
            0x81921C: 'jne 0x819402',
            0x8192CD: 'cmp dword ptr [edx + 0x858], -6',
            0x8192D4: 'jne 0x81931e',
            0x819324: 'cmp dword ptr [ecx + 0x858], -7',
            0x81932B: 'jne 0x819372',
            0x819378: 'cmp dword ptr [eax + 0x858], -0xa',
            0x81937F: 'jne 0x8193d7',
        },
    )
    witnesses(
        c,
        {
            576816: '< 0',
            576818: '-5',
            576833: '-6',
            581452: '!= 0',
            581454: '== 1',
            581456: '[307]',
            581493: '[307]',
            581096: '-8',
            581098: '[563]',
            581117: '[534]',
            581138: 'nullptr',
            581159: '0xFFFFFFFE',
            581192: '>= -5',
            581234: '-10',
        },
    )
    lines += table('收', '首值與模式', '取鍵', '台版行', '鍵尾（省 T_MSG_）', '內容')
    for i, (op, cond, pc, n, target) in enumerate(TEXT):
        key, line, value = translated(c, sc, pc)
        require(c.fn_at(pc) == c.fn(n) and f'"{key}"' in c.lines[n], f'L{n}: text')
        callee = 0x5E9920 if i < 3 else 0xC538E0 if i <= 8 else 0x784FF0
        instructions(c, {target: f'call {callee:#x}'})
        record('room-reply-text', op, cond, f'{pc:X}', n, key, line, value, f'{target:X}')
        lines.append(row(op, cond, f'{pc:X}', line, key.removeprefix('T_MSG_'), value))
    return [
        '## 先選讀者再解首值',
        '',
        '僅工廠 3。四條分派只有三個讀者；直讀點各一。訊息用途依文案和後續呼叫判讀，沒有用相鄰號碼配對。',
        *lines,
        '',
        '- 6021 非負直接離開，沒有在此處換名單。−6 提示 5 人，和[換隊鍵](room-actions.md)的 `<3`、M=5 人數鍵不做這次比較，都不能單獨當成實際容量。',
        '- 6047 首值 0 和 1 選兩側文字，**不是成功與失敗**。另有共用復原段。',
        '- 6025 和 8070 共用分派與讀者。先看 **M=4 且首值≠−8**，這一支清 S+2252 並寫 MATCH_077 到聊天欄。再存首值到 S+2136 分零和非零；所以 0 也可以出該提示。',
    ]


def nonzero(c, sc, record):
    instructions(
        c,
        {
            0x818D7F: 'cmp dword ptr [ebp - 0x60], 0xa',
            0x818D83: 'jge 0x818ddc',
            0x818DA2: 'je 0x818dda',
            0x818DC5: 'push 0',
            0x818DD5: 'mov edx, dword ptr [eax + 0x24]',
            0x818DD8: 'call edx',
            0x818E03: 'push 4',
            0x818E13: 'mov eax, dword ptr [edx + 0x2c]',
            0x818E16: 'call eax',
            0x818E1B: 'cmp dword ptr [ebp - 0x5c], 0',
            0x818E1F: 'je 0x818e55',
            0x818E21: 'lea ecx, [ebp - 0x2064]',
            0x818E27: 'mov dword ptr [ebp - 0x2068], ecx',
            0x818E2D: 'mov edx, dword ptr [ebp - 0x2068]',
            0x818E33: 'lea eax, [ebp - 0x2064]',
            0x818E39: 'sub edx, eax',
            0x818E3B: 'push edx',
            0x818E43: 'push 2',
            0x818E4D: 'mov edx, dword ptr [eax + 0xa0]',
            0x818E53: 'call edx',
            0x818EDC: 'push 0x13',
            0x818FF7: 'mov byte ptr [eax + 0x784], 0',
            0x81908B: 'push 0x13',
            0x8191EA: 'mov byte ptr [edx + 0x784], 0',
            0x819289: 'push 0x13',
            0x8193D2: 'call 0x7855f0',
            0x8193E5: 'call 0x7855f0',
            0x8193FB: 'mov byte ptr [edx + 0x784], 0',
            0x6EB7C3: 'cmp dword ptr [eax + 0x90], 0',
            0x6EBB78: 'cmp dword ptr [ebp + 8], 2',
            0x6EBB7C: 'jne 0x6ebc07',
            0x6EBBFB: 'mov byte ptr [ecx + 0xf9], 1',
        },
    )
    witnesses(
        c,
        {
            581140: '< 10',
            581143: 'vartexgroup_ping',
            581149: '+ 36',
            581153: ', 4)',
            581157: '+ 160',
            581166: '784EB0',
            581190: '1924',
            581232: '1924',
            581271: '7855F0',
            581273: '7855F0',
            581275: '1924',
            450935: 'case 2:',
            450942: '249',
        },
    )
    for _, activate, kind, finish in POPUPS:
        instructions(c, {activate: 'call 0x596190', finish: 'call 0x788350'})
        require(immediate(c, kind, 0x784EB0) == 2, 'result type')
    for pc in (0x818F7A, 0x818FE1, 0x8191D4, 0x8193D2, 0x8193E5):
        require(all(immediate(c, pc, 0x7855F0, j) == 0 for j in range(1, 5)), 'popup setup')
    lines = table(
        '首值', '先清 2252 與 077', 'Loading 命令 2', '工廠 19 鍵尾', '清 1924', '7855F0 次數', '切層支'
    )
    for mode, x in product((0, 4), range(-10, 2)):
        prefix = mode == 4 and x != -8
        index = message_index(6025, x, mode)
        points = next((row[1:] for row in POPUPS if x in row[0]), ())
        require(bool(points) == (index is not None), 'dialog and text')
        key = translated(c, sc, TEXT[index][2])[0] if index is not None else ''
        count = int(bool(points)) + int(x == -10)
        record(
            'room-start-values',
            mode,
            x,
            0 if prefix else None,
            int(prefix),
            x,
            int(x != 0),
            key,
            *([f'{v:X}' for v in points] if points else [''] * 3),
            int(bool(points)),
            count,
            int(x == 0),
        )
        if mode == 4:
            lines.append(
                row(
                    x,
                    int(prefix),
                    int(x != 0),
                    key.removeprefix('T_MSG_') or '–',
                    int(bool(points)),
                    count,
                    int(x == 0),
                )
            )
    return [
        '## 同樣的文字，兩個設定點',
        '',
        '取 M=4。Loading 欄指查到指標便呼的分支，不表示已開啟畫面或一定會收到這些值。',
        *lines,
        '',
        '1. 非零先試十格 `vartexgroup_ping`，有子項才呼 v9(0)。其後取工廠 4，存在時 `818E53` 呼 v40(**2**, …, **0**)。這裡算出的長度為 0。Loading.v40 在自身 +144 非空才到命令處理，看 +249 的後續見[載入頁](room-loading.md)。',
        '2. PE 在 `818E5B / 818E6A` 分別比 −1、−2，C 是無號 ≥0xFFFFFFFE；`819004 / 819017` 則是有號範圍。三組都向工廠 19 提命令 1、設類型 2、經 `788350` 清 S+1924。表內 0 指未要求清除。',
        '3. −2 和 −10 都選 NET_025；只有 −10 有 `8193D2` 和 `8193E5` 兩次全零設定，仍只到 **一次** `788350`。−8、−9 不在三組內，仍能走下面的非零復原。零值另走[邏輯、繪製與畫面命令](room-transition.md)。',
    ]


def restores(c, record):
    instructions(
        c,
        {
            0x819839: 'cmp dword ptr [eax + 0x4cc], 4',
            0x819840: 'jne 0x819898',
            0x8198A0: 'call 0x834880',
            0x8198A5: 'cmp eax, 1',
            0x8198A8: 'jne 0x81999a',
            0x8198B4: 'mov byte ptr [ecx + 0x75c], 1',
            0x8198C1: 'mov byte ptr [edx + 0x73d], 0',
            0x8198D0: 'fstp dword ptr [eax + 0x760]',
            0x819960: 'cmp dword ptr [ecx + 0x4cc], 4',
            0x819967: 'jne 0x81998a',
            0x819990: 'call 0x831840',
            0x819995: 'jmp 0x819b49',
            0x8199BB: 'cmp dword ptr [0x11b690c], 0',
            0x8199C2: 'je 0x819b07',
            0x8199CE: 'cmp dword ptr [ecx + 0x4cc], 5',
            0x8199D5: 'je 0x8199f8',
            0x819A23: 'mov edx, dword ptr [ecx + 0x164c]',
            0x819A2F: 'cmp dword ptr [ebp - 0x104], 1',
            0x819A36: 'je 0x819b07',
            0x819A67: 'cmp dword ptr [ecx + 0x1290], 6',
            0x819A6E: 'je 0x819a7f',
            0x819A76: 'cmp dword ptr [edx + 0x4cc], 5',
            0x819A7D: 'jne 0x819ac5',
            0x819B0D: 'cmp dword ptr [ecx + 0x4cc], 4',
            0x819B14: 'jne 0x819b49',
            0x819B1E: 'call 0x834880',
            0x819B23: 'cmp eax, 2',
            0x819B26: 'jne 0x819b49',
            0x819B5B: 'cmp dword ptr [ebp - 0x28], 0xa',
            0x819B5F: 'jge 0x819bb8',
            0x819B77: 'call 0xc41690',
            0x819B7E: 'je 0x819bb6',
            0x819BA1: 'push 0',
            0x819BB1: 'mov eax, dword ptr [edx + 0x24]',
            0x819BB4: 'call eax',
            0x81940A: 'call 0x834880',
            0x81940F: 'cmp eax, 1',
            0x819412: 'jne 0x819551',
            0x81941E: 'mov byte ptr [eax + 0x75c], 1',
            0x81942B: 'mov byte ptr [ecx + 0x73d], 0',
            0x81943A: 'fstp dword ptr [edx + 0x760]',
            0x8194CC: 'cmp dword ptr [ecx + 0x4cc], 4',
            0x8194D3: 'jne 0x81954c',
            0x81954C: 'jmp 0x8195de',
            0x819578: 'cmp dword ptr [ecx + 0x4cc], 4',
            0x81957F: 'jne 0x8195b4',
            0x819589: 'call 0x834880',
            0x81958E: 'cmp eax, 2',
            0x819591: 'jne 0x8195b4',
            0x8195B4: 'cmp dword ptr [0x11b690c], 0',
            0x8195BB: 'je 0x8195de',
        },
    )
    witnesses(
        c,
        {
            581516: 'quickinventory',
            581518: 'skillbag',
            581521: '834880',
            581524: '1853',
            581532: '831840',
            581537: '11B690C',
            581546: '4752',
            581558: '== 2',
            581564: 'vartexgroup_ping',
            581570: '+ 36',
            581277: '834880',
            581280: '1853',
            581289: 'quickinventory',
            581291: 'skillbag',
            581301: '== (_DWORD *)2',
            581304: '11B690C',
        },
    )
    require(not any(a == '0x831840' for _, op, a in c.asm(0x818590) if op == 'call'), 'no direct reset here')
    bank = read_bank(c, lambda *_: None)
    lines = table('例', '分支', '開始', '暫停', '取消隊伍賽', '取消準備', '再呼 831840', '之後開始')
    for name, g, count in (
        ('host', Gate(0, 1), 4),
        ('hostF', Gate(0, 1, ready=1), 4),
        ('locked', Gate(0, 1, f6604=1), 4),
        ('guest', Gate(0, 0, ready=1), 4),
        ('six', Gate(0, 0, ready=1), 6),
        ('free', Gate(5, 0, ready=1), 4),
        ('second', Gate(4, 2, ready=1), 6),
        ('host4', Gate(4, 1), 6),
        ('club', Gate(0, 0, ready=1, f5708=1), 4),
    ):
        for path in ('6047', 'nonzero'):
            keys = tuple(result_blocks(path, g, count))
            before = requested(c, keys, ('gamestart', 'gamepause', 'cancelteamgame', 'ReadyCancel'))
            host = g.chief == 1
            reset = host and path == '6047'
            after = before
            if reset:
                r = project(bank, g._replace(wait=0))
                writes = (r.start8, r.start9, r.pause8, r.pause9, r.cancel8, r.cancel9, None, None)
                after = tuple(old if new is None else new for old, new in zip(before, writes, strict=True))
            record(
                'room-returns',
                name,
                path,
                g.mode,
                g.chief,
                g.ready,
                g.f5708,
                count,
                g.f6604,
                csv(keys),
                *((0, 1, 0) if host else (None,) * 3),
                int(reset),
                *before,
                *after,
            )

            def pair(vals):
                return '/'.join('–' if v is None else str(v) for v in vals)

            lines.append(
                row(name, path, *(pair(before[j : j + 2]) for j in range(0, 8, 2)), int(reset), pair(after[:2]))
            )
    return [
        '## 房長和非房長各自恢復什麼',
        '',
        '`nonzero` 只指 6025／8070 的非零分支，6047 不限首值。只記該段最後要求的 v8/v9，– 表示沒寫。假定兩隊未標各二人，其他條件用 [Gate](room-gates.md) 預設。',
        *lines,
        '',
        '- chief=1 兩路都設 S+1884=1、S+1853=0、S+1888=0，直接寫開始 0/1、暫停 0/0。6047 在 `819990` 另呼 831840；nonzero 沒有這個直呼。例 `host` 只在 6047 當次回到 1/1；`hostF` 開 F，`locked` 設 I+6604=1。**另有 [v50 的三](room-counter.md) 可能再改 v8**。',
        '- `guest` 取 chief=0、F 開、I+4752=4。`six` 換為 6、`free` 換 M=5、`club` 換 I+5708=1。6047 遇 6 或 M=5 會關取消準備兩值，I+5708=1 則跳過；nonzero 仍只要求取消準備 v8(1)，不寫 v9。',
        '- `second` 是 M=4、chief=2、F 開、人數欄 6；`host4` 換為 chief=1、F 關。M=4 另有 quickinventory、skillbag 的 v8(1)：6047 不限身分，nonzero 位於房長段。6047 在共用尾才清 ping。',
    ]


def report(c, sc, routes, record, check):
    document(
        'replies',
        '換隊、終止與開局讀者的分支',
        (readers(c, sc, routes, record), nonzero(c, sc, record), restores(c, record)),
        check,
    )
