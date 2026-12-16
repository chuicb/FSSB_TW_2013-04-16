"""Follow a selection as an interface operation. Never use live data or infer permission."""

from itertools import product

from client import instructions, publish, require, row, table
from creation_ui import comparisons, csv, received, witnesses
from lobby_channels import PANELS
from lobby_tabs import SELECT
from lobby_ui import calls, panel, screen, sends
from shop_fields import message
from ui_calls import panel_at
from wire import reads

TABLES = {
    'channel-picks': 'factory button suffix child index storeVA guard callVA function sendVA id bytes',
    'channel-15402': 'first index found name G4236 low high G3888 row72 row80 branch reenable',
    'channel-tournament': 'state204 state192 state128 state4 branch localCommand write1412 saveName',
    'channel-messages': 'branch function Cline pushVA key textLine text',
}


def decision(first, index, found, name, level, low, high, kind, marker, extra):
    """6317E0: assume the screen is active. index is the saved slot, not a list key."""
    if not 0 <= index < 8 or not found:
        return 'stop'
    if not name:
        return 'CHAR_001'
    if first != 0:
        if not low <= level <= high:
            return 'MATCH_018'
        # x86 idiv: a negative dividend cannot have positive remainder 2.
        if kind >= 0 and kind % 100 == 2 and not marker:
            return 'MENTOR_003'
        if extra:
            return 'UI81'
    return '6320D0'


def choice_fields(v68, v72):
    """The two byte stores are nonzero tests. Neither is the marker image test (==1)."""
    return int(v68 != 0), int(v72 != 0)


def tournament(active, group, state, other):
    """First 600D40 call only; local command 10029 is separate."""
    if active and group != -1 and state in (3, 4, 5):
        return 'TOURNAMENT_014'
    if other == 2:
        return 'TOURNAMENT_016'
    return '600E80'


def selected(button, scroll):
    require(1 <= button <= 4 and scroll >= 0, 'four visible buttons')
    return button - 1 + scroll


def picks(c, sc, record):
    sends(c, {0x631782: (15401, 41), 0x600F68: (9184, 8), 0xA99B01: (9198, 4)})
    instructions(
        c,
        {
            0x631736: 'push 0x29',
            0x63173E: 'add ecx, 0x588',
            0x6317B6: 'push 0',
            0x632DBA: 'cmp dword ptr [0x11b68b8], 0',
            0x632DED: 'cmp dword ptr [0x11b68b8], 0',
            0xA97F3C: 'push 0x1b',
            0xA97FBE: 'push 0x29',
            0xA97FCD: 'sub edx, 1',
            0xA97FD7: 'mov ecx, dword ptr [eax + 0x454]',
            0xA97FF3: 'jbe 0xa98024',
            0xA9802A: 'mov edx, dword ptr [ecx + 0x4a0]',
            0xA98036: 'lea ecx, [eax + edx - 1]',
            0xA999FC: 'mov ecx, dword ptr [eax + 0x484]',
            0xA99A4C: 'cmp ecx, dword ptr [ebp + 8]',
            0xA99A76: 'mov ecx, 0x15',
            0xA99A7E: 'rep movsd dword ptr es:[edi], dword ptr [esi]',
            0x5A7F6E: 'add ecx, 0x1620',
            0x5A7F0E: 'add ecx, 0x15f7',
        },
    )
    calls(
        c,
        {
            0x6331E0: (0x6317BE,),
            0xFE0E86: (0xA97F47,),
            0xFE0EAA: (0xA97F71,),
            0xC42020: (0xA97FDD,),
            0x5A7F60: (0xA9801F,),
            0xA999D0: (0xA98041,),
        },
    )
    witnesses(
        c,
        {
            371413: '1416',
            371417: '6331E0',
            372134: 'i < 6',
            372140: 'a2',
            876364: 'button_channel_list_select_%d',
            876383: 'A999D0',
            876932: '84',
            876935: 'v9[0]',
            864100: 'i < 6',
        },
    )
    lines = table('工廠', '本檔子號', '尾號', '索引', '呼叫', '第一個送點候選')
    for k, at, fn, send, op, width, offset in (
        (51, [0x632D22, 0x632D4C, 0x632D76, 0x632DA0, 0x632DD3, 0x632E06], 0x6316D0, 0x631782, 15401, 41, 220),
        (62, [0xA98041] * 4, 0xA999D0, 0xA99B01, 9198, 4, None),
        (63, [0xA7C4A2, 0xA7C4CC, 0xA7C4F6, 0xA7C520], 0xA7B940, 0x600F68, 9184, 8, 188),
    ):
        w = panel(sc, PANELS[k])
        children = []
        calls(c, {fn: at})
        for i, pc in enumerate(at):
            name = SELECT + str(i + 1)
            child = w[name].index if name in w else None
            if child is not None:
                children.append(child)
            store = pc - 13 if offset is not None else None
            if store:
                (operand,) = [arg for p, o, arg in c.asm(c.fn_at(pc)) if p == store and o == 'mov']
                require(
                    operand.startswith('dword ptr [e') and operand.endswith(f' + {offset:#x}], {i}'),
                    f'{pc:X}: selected slot',
                )
            ix = str(i) if offset else f'{i}+scroll'
            record(
                'channel-picks',
                k,
                name,
                i + 1,
                child,
                ix,
                f'{store:X}' if store else None,
                '11B68B8' if i >= 4 else None,
                f'{pc:X}',
                f'{fn:X}',
                f'{send:X}',
                op,
                width,
            )
        lines.append(
            row(
                k,
                csv(children),
                f'1…{len(at)}',
                f'+{offset} ← 尾號−1' if offset else '尾號−1 加 +1184',
                f'{fn:X}',
                f'{op} / {width} B',
            )
        )
    return [
        '## 取哪一列',
        '',
        '`channel-picks.tsv` 的 callVA 是按鈕分支內的呼叫；sendVA 是這條路可能到的主線送點。**不是每次都會到。**',
        *lines,
        '',
        '- 51：L371953–371981 存格號，`6316D0` 取的是 **G+1416 的 41 B**，不是被選列的 41 B 名稱。之後 `6331E0(0)`；這個幫手對頁籤、六個選鍵、exit、cancel 逐一找元件，有才呼 +32，沒有上下鍵。實檔只見前四個選鍵。',
        f'- 62：L876361–876383 以尾號−1 從文字組取 41 B，非空才 `5A7F60` 存到 G+5664；接下來的 `A999D0` 不在非空條件內。例選鍵 2、起點 3，第 {selected(2, 3)} 列（0 起）。它從 +1156 **重走串列**，拷貝 84 B，再取第一個 DWORD。不是直接從顯示名或 +1168 取這個值。',
        '- 63：從 +208 的指標找**畫面格**，另有 +296 和錦標賽分支；+188 不是資料中的列鍵。',
    ]


def tests51(c, routes, record):
    for scope, fn in [('Channel', 0x618250), ('VSLogic', 0xA723B0)]:
        received(c, routes, scope, 15402, fn, [])
    require(reads(c, 0x6317E0, 1) == [(0x631806, '4')], '15402 reader')
    calls(
        c,
        {
            0x633310: (0x6182BA, 0xA7240E),
            0x6317E0: (0x6182D2, 0xA72426),
            0x6331E0: (0x63199E, 0x631B41, 0x631BF3),
            0x596190: (0x631CAF,),
            0x6320D0: (0x631CDB,),
        },
    )
    instructions(
        c,
        {
            0x6182A5: 'push 0x33',
            0xA723F9: 'push 0x33',
            0x6182C4: 'je 0x6182d7',
            0xA72418: 'je 0xa7242b',
            0x63181B: 'cmp dword ptr [ebp - 0xc], 0',
            0x631821: 'mov byte ptr [ebp - 5], 1',
            0x631831: 'cmp dword ptr [ecx + 0xdc], 8',
            0x631838: 'jge 0x631e52',
            0x631844: 'cmp dword ptr [edx + 0xdc], 0',
            0x63184B: 'jl 0x631e52',
            0x631863: 'cmp dword ptr [edx + ecx*4 + 0xf0], 0',
            0x63186B: 'je 0x631e52',
            0x631896: 'add ecx, 0xfd9',
            0x63189D: 'call 0xfe0cac',
            0x6318A7: 'jne 0x6319ad',
            0x6319AD: 'movzx eax, byte ptr [ebp - 5]',
            0x6319B5: 'jmp 0x631bfd',
            0x6319F8: 'mov eax, dword ptr [edx + 0x108c]',
            0x6319FE: 'cmp eax, dword ptr [ecx + 0x3c]',
            0x631A01: 'jg 0x631a50',
            0x631A47: 'cmp eax, dword ptr [ecx + 0x38]',
            0x631A4A: 'jge 0x631b50',
            0x631B75: 'mov eax, dword ptr [ecx + 0xf30]',
            0x631B7C: 'mov ecx, 0x64',
            0x631B81: 'idiv ecx',
            0x631B83: 'cmp edx, 2',
            0x631B86: 'jne 0x631bfd',
            0x631BA1: 'movzx eax, byte ptr [edx + 0x48]',
            0x631BA7: 'jne 0x631bfd',
            0x631BFD: 'movzx edx, byte ptr [ebp - 5]',
            0x631C03: 'jne 0x631cb9',
            0x631C22: 'cmp dword ptr [eax + 0x50], 0',
            0x631C26: 'je 0x631cb9',
            0x631C8E: 'push 0x51',
        },
    )
    instructions(c, {p: 'push 1' for p in (0x631996, 0x631B39, 0x631BEB)})
    witnesses(
        c,
        {
            371469: 'v38 == 0',
            371495: 'v39',
            371496: 'goto LABEL_13',
            371520: '% 100',
            371523: 'v39 ||',
            371525: '6320D0',
            371557: '81',
        },
    )
    outcomes = {}
    examples = [(i, found, 1, 20, 0, 1, 0) for i, found in [(-1, 1), (8, 1), (1, 0)]]
    examples.extend(
        (1, 1, name, level, kind, marker, extra)
        for name, level, kind, marker, extra in product(
            (0, 1), (15, 16, 20, 21), (0, 102, -98), (0, 1, 2), (0, 1)
        )
    )
    for index, found, name, level, kind, marker, extra in examples:
        for first in [0, 1, -1]:
            args = (first, index, found, name, level, 16, 20, kind, marker, extra)
            end = decision(*args)
            outcomes[first, index, found, name, level, kind, marker, extra] = end
            record('channel-15402', *args, end, int(end in ('CHAR_001', 'MATCH_018', 'MENTOR_003')))
    lines = table('G+4057', 'G+4236', 'G+3888', '列+72', '列+80', '首 0', '首 1', '首 −1')
    for key in [(0, 16, 0, 1, 0), (1, 15, 0, 1, 0), (1, 20, 102, 0, 1), (1, 20, 102, 2, 1), (1, 20, 102, 1, 0)]:
        lines.append(row('有名' if key[0] else '空', *key[1:], *(outcomes[v, 1, 1, *key] for v in (0, 1, -1))))
    return [
        '## 15402 的三段檢查',
        '',
        '`618250 / A723B0` 都先看 51+277。非零才到 `6317E0`，**先讀一個 DWORD**，再檢 `0 ≤ +220 < 8` 和該格的指標。這是讀者條件，不是八格 UI。以下假設第 1 格有列、列+56…+60 的兩值為 16、20。',
        *lines,
        '',
        '1. 沒名字先提示。名字非空時，首 0 經 `6319B5` 到 `631BFD`，再跳 `631CB9`；首非零才查 G+4236 是否在含端點的範圍內。',
        '2. 經過區間檢查後，G+3888 有號除 100 餘 2 且列+72 為 0 才出 mentor 提示。三種提示都再呼 `6331E0(1)`。',
        '3. 通過前兩項，首非零且列+80 非零才提案開 81；另一支呼 `6320D0`。`channel-15402.tsv` 也列不進入後段的 stop。欄 reenable 指有此呼叫，不表示已能操作或加入成功。',
    ]


def entrance(c, sc):
    screen(c, 81, 'ChannelEntrance', {10: 0x630950, 17: 0x630B90, 41: 0x630800})
    path = panel_at(c, 0x630800, 0x6308CE)
    require(path == 'ui_popup/ui_channelentrancepw.bml' and path not in sc.entries, '81 panel absent')
    require(
        [p.name for p in comparisons(c, 81, 0x630950)] == ['button_ok', 'button_cancel', 'button_exit'],
        '81 buttons',
    )
    sends(c, {0x631F08: (6010, 21), 0x632188: (6010, 21)})
    calls(
        c,
        {
            0x631F50: (0x630A4F, 0x630C48),
            0x6331E0: (0x630AF4, 0x630B84),
            0x631E60: (0x631F93,),
            0x5A7F00: (0x631D41, 0x631FEA),
        },
    )
    instructions(
        c,
        {
            0x6320ED: 'push 0xf',
            0x6320F1: 'lea eax, [ebp - 0x18]',
            0x6320F5: 'call 0xfe0cb8',
            0x632145: 'push 0x11',
            0x632147: 'lea edx, [ebp - 0x18]',
            0x632152: 'call 0xfe0cc4',
            0x631EC5: 'push 0x11',
            0x631F7D: 'mov edx, dword ptr [ecx + 0xdc]',
            0x631F86: 'mov ecx, dword ptr [eax + edx*4 + 0xf0]',
            0x631CE0: 'push 0x29',
            0x631D05: 'add edx, 0x116',
            0x631D5F: 'cmp dword ptr [ecx + 0x44], 0',
            0x631DC4: 'mov byte ptr [ecx + 0x1652], 1',
            0x631DE4: 'movzx eax, byte ptr [edx + 0x48]',
            0x631E17: 'mov byte ptr [ecx + 0x19c2], 1',
            0x632002: 'cmp dword ptr [ecx + 0x44], 0',
            0x63204F: 'mov byte ptr [ecx + 0x1652], 1',
            0x632069: 'movzx eax, byte ptr [edx + 0x48]',
            0x632090: 'mov byte ptr [ecx + 0x19c2], 1',
        },
    )
    witnesses(c, {371607: '0x29u', 371609: '5A7F00', 371610: '5714', 371611: '72', 371638: '0x11u'})
    a, b = choice_fields(0, 2)
    return [
        '## 回呼不是相同的複製來源',
        '',
        f'工廠 81 的 v41 `630800` 請求 `{path}`，**包內未見**。v10 比對 OK、cancel、exit；取消和退出提案關閉並呼 `6331E0(1)`。OK 和 v17 有到 `631F50` 的呼叫，但未確認本版可呈現此介面。',
        '',
        '- `6320D0 / 631E60` 都見 `6010` 的 4、17 B；前者的暫存只見先清 15 B，不能宣稱 17 B 全零。後者由 `631F50` 依當前格取值，與 `6320D0` 的複製來源不同。',
        f'- `6317E0` 的 `6320D0` 分支及 `631F50` 都有名稱 41 B 到 51+278，`5A7F00` 再把字串存到 G+5623。兩個 byte 依列+68、+72 **是否非零** 寫 G+5714、+6594，例 (0,2) 會寫 ({a},{b})，不是照抄 2，也不是圖組的等於 1。',
    ]


def tests63(c, record):
    screen(c, 63, 'VisualLobbyList', {40: 0xA7B530})
    calls(
        c,
        {
            0x600D40: (0xA7BAD8,),
            0x600E80: (0x600E6B, 0x600C1B),
            0x600990: (0xA7B547,),
            0x5A7F00: (0xA7BB30,),
            0xA7C820: (0xA7B74C, 0xA7BA9E),
        },
    )
    instructions(
        c,
        {
            0xA7B6CE: 'mov byte ptr [eax + 0x128], 0',
            0xA7B94C: 'movzx ecx, byte ptr [eax + 0x128]',
            0xA7B957: 'jmp 0xa7bb35',
            0xA7B961: 'mov byte ptr [edx + 0x128], 1',
            0xA7B96B: 'cmp dword ptr [eax + 0xbc], 8',
            0xA7B972: 'jge 0xa7bb35',
            0xA7B982: 'jl 0xa7bb35',
            0xA7B994: 'cmp dword ptr [ecx + eax*4 + 0xd0], 0',
            0xA7B9C1: 'add eax, 0xfd9',
            0xA7BABB: 'mov ecx, dword ptr [eax + 4]',
            0xA7BAD2: 'mov eax, dword ptr [edx]',
            0xA7BADF: 'je 0xa7bb35',
            0xA7BAE1: 'push 0x29',
            0xA7BAF6: 'add ecx, 0xc',
            0xA7BAFD: 'add edx, 0xf6',
            0x600D5A: 'add eax, 0x5c',
            0x600D63: 'mov edx, dword ptr [ecx + 0x24]',
            0x600D74: 'mov cl, byte ptr [eax + 0xcc]',
            0x600D90: 'mov ecx, dword ptr [eax + 0xc0]',
            0x600D99: 'cmp dword ptr [ebp - 0x3c], -1',
            0x600E04: 'mov ecx, dword ptr [eax + 4]',
            0x600E0A: 'cmp dword ptr [ebp - 0x68], 2',
            0x600E18: 'push 0x272d',
            0x600E70: 'mov eax, 1',
            0x600ED7: 'mov dword ptr [ecx + 0x584], edx',
            0x6009F7: 'cmp dword ptr [ebp - 0x70], 0x272d',
            0x600BA3: 'push 1',
            0x600BBE: 'push 4',
            0x600BD9: 'push 4',
            0x600C06: 'je 0x600c20',
        },
    )
    witnesses(
        c,
        {
            348898: 'v23 == 5',
            348921: '5E9920',
            348922: 'return 0',
            348941: '1412',
            348945: 'v4[1] = a3',
            348816: 'v14 != 0',
            348819: '600E80',
            863691: '4057',
            863696: '0x29u',
        },
    )
    lines = table('第一個相符條件', '分支', '本次存 G+1412', '返回後存名')
    for active, group, state, other in product((0, 1), (-1, 0), range(2, 7), (0, 2)):
        end = tournament(active, group, state, other)
        call = int(end == '600E80')
        record(
            'channel-tournament',
            active,
            group,
            state,
            other,
            end,
            10029 if end == 'TOURNAMENT_016' else None,
            call,
            call,
        )
    lines.extend(
        [
            row('T+204 非零、+192 ≠ −1、+128 為 3/4/5', 'TOURNAMENT_014', '否', '否'),
            row('T+4 = 2', 'TOURNAMENT_016', '否', '否'),
            row('其餘', '600E80 → 9184', '列+4', '是'),
        ]
    )
    return [
        '## 63 的狀態與本地命令',
        '',
        '`A7B940` 先看 +296 是否為零，為零才寫 1、查索引 0…7 及指標。G+4057 空時提示 `CHAR_001` 並呼 `A7C820(1)`。這是對選鍵、exit 和 cancel 的 +32 操作，**不是清 +296**。',
        '',
        '有名字則把列+0、+4 交 `600D40`。T 指 `603770` 的回傳，`channel-tournament.tsv` 只驗這次呼叫。',
        *lines,
        '',
        '只有第三支直接走 `600E80`、存 G+1412、送 `9184` 並返回 1；`A7B940` 才拷貝名稱 41 B 到 63+246、用 `5A7F00` 存到 G+5623。這個 1 不是遠端結果。',
        '',
        '第二支另提到 10029。工廠 63 的 v40 `A7B530 → 600990` L348803–348819 的**本地命令** 10029 有 1、4、4，第一項非零再到 `600E80`，不經 `A7B940` 的存名後段。不能把它當成 TCP ID，也不能由提示斷言收到哪個回呼。',
    ]


def labels(c, sc, record):
    lines = table('分支', '比較後取字 VA', '文字行', '台版內容')
    for name, pc, n in [
        ('51 空名', 0x631943, 371487),
        ('51 區間', 0x631AE6, 371511),
        ('51 mentor', 0x631BB7, 371567),
        ('63 空名', 0xA7BA4F, 863713),
        ('600D40 一', 0x600DBF, 348904),
        ('600D40 二', 0x600E25, 348919),
        ('5E9130 一', 0x5E91E8, 336968),
        ('5E9130 二', 0x5E925C, 336983),
    ]:
        key, line, text = message(c, sc, pc, n)
        record('channel-messages', name, f'{c.fn_at(pc):X}', n, f'{pc:X}', key, line, text)
        lines.append(row(name, f'{pc:X}', line, text))
    return [
        '## 台版表實字',
        *lines,
        '',
        '`T_MSG_MENTOR_003` 只讀到代碼，不代填說明。`5E9130` 在[清單後的讀者](lobby-replies.md)也能看到；共用兩個提示不表示共用後面的動作。',
    ]


def report(c, sc, routes, record, check):
    lines = [
        '# 頻道選鍵｜從哪裡取值',
        '',
        '[頻道與大廳](../lobby.md) · [四格清單](lobby-channels.md) · [兩個開關](lobby-tabs.md) · [結果分支](lobby-replies.md)',
        '',
    ]
    for section in (
        picks(c, sc, record),
        tests51(c, routes, record),
        entrance(c, sc),
        tests63(c, record),
        labels(c, sc, record),
    ):
        lines.extend([*section, ''])
    publish('lobby-choice.md', lines, check)
