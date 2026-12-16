"""Trace slot labels to the same UI index as the icon, not to an item name or a creation option."""

from itertools import product

import channels
from client import instructions, publish, require, row, table
from creation_ui import csv, text, witnesses
from previews import OPTIONS
from ui_calls import literal, literal_lookups
from wardrobe import pushes
from wire import SEND, describe_write

TABLES = {
    'slot-titles': 'screen function slot mask labelID itemChild focusChild dispatch target push Cline key textRow text codeOffset passNo9 passWith9',
    'slot-focus': 'slot mask extra testVA lookupVA methodVA Cline id child rect',
    'slot-buttons': 'listed flags undress buy present',
}
# scope, event function, jump table, C line of first label, object offset of the code array
HANDLERS = (
    ('ItemShop', 0x6CDB70, 0x6CFF64, 438152, 5172),
    ('Lobby', 0x6F7F50, 0x6F9EF8, 456343, 484),
    ('MyItemShop', 0x741FB0, 0x7455B0, 488948, 1188),
)
BUTTON = 'button_lobby_userinfo_item_'
NAME = 'text_lobby_userinfo_item_name'
TITLE = 'text_lobby_userinfo_slot_name'
FOCUS = channels.ID + 'item_getfocus_'


def lobby(slot, propensity):
    """The preceding 0..7 loop plus 7240A0. Slot here is one-based."""
    require(1 <= slot <= 18, 'lobby slot')
    return 6 <= slot <= 8 or (slot == 1 and propensity != 0)


def focus(cells, extra):
    """610640 returns a mask only for state 2; 6CDF52 adds, it doesn't OR."""
    value = sum(mask for state, mask in cells if state == 2) & 0xFFFFFFFF
    return value, channels.slots(value, extra == 1)


def actions(listed, flags):
    """6CFFB0 +36 arguments in the balloon-on branch, not the later G conditions."""
    require(listed in (0, 1), 'list match byte')
    return int(listed), listed & (flags & 1), listed & ((flags >> 1) & 1)


def focus_sites(c, root, names, record):
    """For each icon compare the mask to L438018..295 and find its +36(1) focus write."""
    fn = 0x6CDB70
    code = c.asm(fn)
    sites = [p for p in literal_lookups(c, fn) if p[2].startswith(FOCUS)]
    for n, (mask, (i, lookup, key)) in enumerate(zip(channels.MASKS, sites, strict=True), 1):
        line = 438020 + (n - 1) * 5 + 2 * (n >= 17)
        pc, op, args = code[i - 4]
        reg, bit = args.split(', ')
        meth = code[i + 6][2]
        child = names[key]
        rect = root[child].findtext('target/rect')
        require(
            key == FOCUS + str(n)
            and op == 'and'
            and int(bit, 0) == mask
            and (pc > 0x6CE321) == (n >= 17)
            and code[i - 5][1:] == ('mov', reg + ', dword ptr [ebp - 0x14]')
            and code[i - 3][1:] == ('je', hex(code[i + 8][0]))
            and code[i + 2][1:] == ('push', '1')
            and code[i + 6][1] == 'mov'
            and meth.endswith(' + 0x24]')
            and code[i + 7][1:] == ('call', meth.split(',')[0])
            and key in c.lines[line]
            and f' & {bit})' in c.lines[line - 2]
            and c.lines[line + 1].endswith(', 1);')
            and root[child].tag == 'sprite'
            and rect == root[names[channels.ID + f'accitem_apply_{n}']].findtext('target/rect'),
            f'getfocus {n}',
        )
        record(
            'slot-focus',
            n,
            mask,
            int(n >= 17),
            f'{pc:X}',
            f'{lookup:X}',
            f'{code[i + 7][0]:X}',
            line,
            key,
            child,
            rect,
        )


def verify(c):
    require(OPTIONS[9][0] == 'PROPENSITY', 'selector 9')
    instructions(
        c,
        {
            0x6CE40B: 'cmp dword ptr [ebp - 0x1a4], 0x12',
            0x6CE60E: 'cmp dword ptr [ebp - 0x874], 0x11',
            0x6CE621: 'jmp dword ptr [eax*4 + 0x6cff64]',
            0x6F851E: 'cmp dword ptr [ebp - 0xec], 8',
            0x6F8525: 'jge 0x6f979c',
            0x6F8538: 'call 0x7240a0',
            0x6F854C: 'jmp 0x6f850f',
            0x6F86E5: 'jmp dword ptr [edx*4 + 0x6f9ef8]',
            0x7240CF: 'add ecx, 0xfd8',
            0x7240D8: 'cmp dword ptr [ebp + 8], 0',
            0x7240DE: 'mov dword ptr [ebp - 0xc], 9',
            0x7240EC: 'add eax, 0x14',
            0x7240F7: 'call 0xb13df0',
            0x72410D: 'cmp ecx, 6',
            0x724118: 'cmp edx, 8',
            0x74229D: 'cmp dword ptr [ebp - 0xd4], 0x12',
            0x7423CE: 'jmp dword ptr [edx*4 + 0x7455b0]',
            0x6F8C85: 'mov eax, dword ptr [edx + ecx*4 + 0x1e4]',
            0x6F8C93: 'call 0x557630',
            0x74296E: 'mov eax, dword ptr [edx + ecx*4 + 0x4a4]',
            0x74297C: 'call 0x557630',
            0x6106ED: 'lea edx, [ebp - 0xc4]',
            0x6106FE: 'call 0x557630',
            0x61070D: 'mov edx, dword ptr [ebp - 0xb4]',
            0x610713: 'mov dword ptr [ecx + 0x68], edx',
            0x61071E: 'mov dword ptr [eax + 0x68], 0',
            0x610656: 'call 0xc45290',
            0x61065B: 'cmp eax, 2',
            0x610663: 'mov eax, dword ptr [eax + 0x68]',
            0x6CDF3A: 'imul ecx, ecx, 0x254',
            0x6CDF4D: 'call 0x610640',
            0x6CDF52: 'add eax, dword ptr [ebp - 0x14]',
            0x6CDF55: 'mov dword ptr [ebp - 0x14], eax',
            0x6CDF78: 'cmp dword ptr [ebp - 0x11c], 0x12',
            0x6CDFB7: 'push 0',
            0x6CDFC7: 'mov eax, dword ptr [edx + 0x24]',
            0x6CE591: 'cmp edx, dword ptr [ebp - 0x1a4]',
            0x6CE597: 'je 0x6ceda5',
            0x6CE321: 'jne 0x6ce38e',
            0x6CE31A: 'cmp dword ptr [0x11b6ae0], 1',
            0x6CE5D0: 'lea eax, [ebp - 0x258]',
            0x6CE5E3: 'mov eax, dword ptr [edx + ecx*4 + 0x1434]',
            0x6CE5F1: 'call 0x557630',
            0x6CE5FC: 'mov dword ptr [ecx + 0x1408], eax',
            0x6CEB76: 'cmp dword ptr [ecx + 0x1408], 0',
            0x6CEB83: 'lea edx, [ebp - 0x228]',
            0x6CED08: 'mov edx, dword ptr [ebp - 0x1d0]',
            0x6CED0E: 'mov dword ptr [ecx + 0x1404], edx',
            0x6CED3A: 'call 0x5e9bf0',
            0x6CED9B: 'mov dword ptr [edx + 0x1404], 0',
            0x6CEDB1: 'mov dword ptr [eax + 0x1400], ecx',
            0x5E9C39: 'lea ecx, [ebp - 0x5c]',
            0x5E9CA1: 'call 0x9b5080',
            0x5E9CB5: 'call 0xfe0cac',
            0x5E9CCD: 'mov byte ptr [ebp + edx - 0x5d], 0x31',
            0x5E9D46: 'call 0x9b5080',
            0x5E9D59: 'mov byte ptr [ebp + ecx - 0x5d], 0x30',
            0x5E9DD2: 'call 0x9b5080',
            0x5E9E68: 'call 0x9b3db0',
            0x6CFD62: 'mov edx, dword ptr [ecx + 0x140c]',
            0x6CFE17: 'cmp edx, dword ptr [eax + ecx*4 + 0x1434]',
            0x6CFE37: 'mov ecx, dword ptr [eax + 0x1404]',
            0x6CFE4D: 'call 0x6cffb0',
            0x6D0082: 'and eax, 1',
            0x6D0092: 'and edx, 2',
            0x6D00B2: 'and ecx, dword ptr [ebp - 4]',
            0x6D00D6: 'and eax, dword ptr [ebp - 8]',
            0x6D1411: 'cmp dword ptr [ecx + 0x1400], 0',
            0x6D1431: 'mov edx, dword ptr [ecx + eax*4 + 0x1434]',
            0x6D1449: 'mov dword ptr [ebp - 0x4070], 0xb',
            0x6D14A4: 'call 0x557630',
            0x6D14BE: 'add ecx, 0x140c',
            0x6D14C4: 'call 0x45c3c0',
            0x6D1543: 'lea ecx, [ebp - 0x4118]',
            0x6D160E: 'call 0x6cffb0',
            0x6D169D: 'cmp dword ptr [eax + 0xf44], 1',
            0x6D16D7: 'mov ecx, dword ptr [eax + edx*4 + 0x1434]',
            0x6D1B41: 'cmp dword ptr [ecx + 0xf40], 1',
            0x6D1B7B: 'mov edx, dword ptr [ecx + eax*4 + 0x1434]',
            0x6D16E4: 'cmp dword ptr [ebp - 0x834c], 0x30d40',
            0x6D171B: 'mov dword ptr [eax + 0x19c8], 1',
            0x6D1750: 'mov dword ptr [ecx + 0x1a1c], 0x12c',
            0x6D175C: 'cmp dword ptr [ebp - 0x834c], 0x30d41',
            0x6D1793: 'mov dword ptr [eax + 0x19c8], 1',
            0x6D17C8: 'mov dword ptr [ecx + 0x1a1c], 0x133',
            0x6D17D2: 'cmp dword ptr [ebp - 0x834c], 0x3ba9e9',
            0x6D1809: 'mov dword ptr [eax + 0x1a1c], 0x12e',
            0x6D1815: 'cmp dword ptr [ebp - 0x834c], 0x3bad81',
            0x6D184C: 'mov dword ptr [ecx + 0x1a1c], 0x134',
            0x6D1914: 'push 1',
            0x6D1924: 'mov eax, dword ptr [edx + 0xa0]',
            0x6D1B8E: 'cmp dword ptr [eax + 0x13fc], 0x30d40',
            0x6D1BA0: 'cmp dword ptr [ecx + 0x13fc], 0x30d41',
            0x6D1BB2: 'cmp dword ptr [edx + 0x13fc], 0x3ba9e9',
            0x6D1BC4: 'cmp dword ptr [eax + 0x13fc], 0x3bad81',
            0x6D1BF9: 'push 8',
            0x6D1C39: 'push 9',
            0x6D1C54: 'xor ecx, ecx',
            0x6D1C56: 'mov word ptr [ebp - 0xa42c], cx',
            0x6D1C69: 'push 2',
            0x6D1CA6: 'push 3',
            0x6D1CD4: 'push 3',
            0x6D1D2A: 'lea eax, [ebp - 0x8418]',
            0x6D1D31: 'mov ecx, dword ptr [ebp - 0x841c]',
            0x6D1D3E: 'call 0x557630',
            0x6D1D5A: 'je 0x6d1d7d',
            0x6D1D7D: 'jmp 0x6d221e',
            0x6D1E5D: 'mov eax, dword ptr [edx + 0xa0]',
            0x6D1F4F: 'mov edx, dword ptr [eax + 0xa0]',
            0x6C9C9F: 'call 0x6ca430',
            0x6CAC6B: 'cmp dword ptr [ebp - 0x1c], 3',
            0x6CAC7E: 'mov dword ptr [edx + 0x13fc], eax',
            0x6CACE9: 'push 0x43',
            0x6D1D5C: 'cmp dword ptr [ebp - 0x8410], 9',
            0x6D1E77: 'mov dword ptr [ebp - 0x8364], 8',
        },
    )
    pushes(
        c,
        {
            **dict.fromkeys((0x6CE422, 0x6F8558, 0x7422B4), channels.ID + 'item_%d'),
            0x610647: 'button_item_image',
            0x6CDF8B: FOCUS + '%d',
            **dict.fromkeys((0x6CEB59, 0x6F8C1D, 0x742906, 0x6CFFDA), TITLE),
            **dict.fromkeys((0x6CEBA5, 0x6F8CC6, 0x7429AF, 0x6CFFFB), NAME),
            0x5E9C34: '%d',
            0x5E9C65: 'item',
            0x5E9D0A: 'item',
            0x5E9D96: 'item',
            0x5E9E4D: 'ItemName',
            0x6D005E: BUTTON + 'undress',
            0x6D009F: BUTTON + 'buy',
            0x6D00C3: BUTTON + 'present',
            0x6D13F2: BUTTON + 'undress',
            0x6D1618: BUTTON + 'present',
            0x6D1AFD: BUTTON + 'buy',
        },
    )
    witnesses(
        c,
        {
            356061: 'button_item_image',
            356092: 'v17[4]',
            436229: '6CA430',
            436791: 'v32[1279] = v148',
            437994: '== 512',
            438010: '610640',
            438118: 'n < 18',
            438139: 'PtInRect',
            438141: '!= n',
            438145: '5172',
            438418: TITLE,
            438422: 'v248',
            438479: 'v252',
            438483: '5E9BF0',
            438493: '1281',
            438824: 'v242[2]',
            438833: '1281',
            438878: 'a3',
            438880: 'a4 & 1',
            438882: 'a4 & 2',
            439348: '% 100 != 0',
            439349: '3908',
            439387: '= 3',
            439430: '3904',
            439432: '= 2',
            439467: 'v85[2] == 9',
            439546: '1280',
            439561: 'v106[4]',
            146944: 'v7[2]',
            146952: 'delete',
            456301: '0x200',
            456313: 'i < 8',
            456614: 'i + 121',
            475317: '<= 8',
            488916: '== 512',
            488931: 'i < 18',
            489219: '1188',
        },
    )
    hit = describe_write(c, 0x6D158A, SEND)
    require((hit.fn, hit.op, hit.length) == (0x6D0820, 6069, 12), 'undress site')


def report(c, sc, record, check):
    verify(c)
    root = sc.interfaces[channels.PANEL]
    controls = channels.panel(root)
    names = {w.findtext('id'): i for i, w in enumerate(root[2:], 2)}
    require(
        [names[key] for key in (TITLE, NAME, BUTTON + 'undress', BUTTON + 'present', BUTTON + 'buy')]
        == [94, 95, 98, 99, 100],
        'tooltip widgets',
    )
    lines = [
        '# 髮型是哪一格？從滑過圖示到按鈕',
        '',
        '[創角指南](../creation.md) · [基底和髮型模型](creation-hair.md) · [十八格原始寫點](channels.md) · [查詢值](wear-lists.md)',
        '',
        '## 槽名和物品名是兩個控制項',
        '',
        '`ui_lobby/ui_userinfo_item.bml` 的 #94 是 `text_lobby_userinfo_slot_name`，#95 是 `text_lobby_userinfo_item_name`。三處滑鼠移動（0x200）都按 0 起索引取槽名，圖示編號卻從 1 起。表中 VA 是推入文字鍵的位置，不保證三個畫面都能走到該格。',
        *table(
            '格',
            '遮罩',
            '圖示/焦點 #',
            '鍵尾碼',
            '台版槽名',
            'ItemShop',
            'MyItemShop',
            'Lobby',
            'Lobby 通過外測試',
        ),
    ]
    focus_sites(c, root, names, record)
    decode = {fn: {pc: literal(c, z) for pc, o, z in c.asm(fn) if o == 'push'} for _, fn, *_ in HANDLERS}
    for i, mask in enumerate(channels.MASKS):
        n = i + 1
        item, _ = controls[channels.ID + f'item_{n}']
        child = names[channels.ID + f'item_getfocus_{n}']
        key = f'T_INFO_DATA_{567 + i}'
        number, value = text(sc, key)
        places = {}
        for screen, fn, base, line, offset in HANDLERS:
            pc = base + 4 * i
            target = c.u32(pc)
            push = target + 11
            at = line + i * 14
            require(
                decode[fn][push] == key and key in c.lines[at] and f'case {i}:' in c.lines[at - 2],
                f'{fn:X}: slot {n}',
            )
            places[screen] = f'{push:X}'
            bits = [int(screen != 'Lobby' or lobby(n, b)) for b in (0, 1)]
            record(
                'slot-titles',
                screen,
                f'{fn:X}',
                n,
                mask,
                channels.ID + f'item_{n}',
                item,
                child,
                f'{pc:X}',
                f'{target:X}',
                places[screen],
                at,
                key,
                number,
                value,
                offset + 4 * i,
                *bits,
            )
        lines.append(
            row(
                n,
                mask,
                f'{item}/{child}',
                567 + i,
                value,
                places['ItemShop'],
                places['MyItemShop'],
                places['Lobby'],
                '是' if lobby(n, 0) else '另測 9' if lobby(n, 1) else '否',
            )
        )
    lines += [
        '',
        '- 三張跳表在 `6CFF64 / 6F9EF8 / 7455B0` 都有 18 項；但 Lobby `6F851E` 只迴圈 8 次，再以 `7240A0` 篩。第 6…8 格回 1；第 1 格限 G+4056+20 的臉以選擇器 9（PROPENSITY）查得非零。**第 2 格未過這道測試，第 9 格連迴圈都不進**。此處是 Lobby 的用途，與[特殊頁的按鈕](creation-options.md)不同。',
        '- ItemShop、MyItemShop 的這個迴圈上界都是 18。碼來源分別 +5172、+1188 再加 4×索引，Lobby 從 +484。下面只跟 ItemShop；有分支不表示已有物品、座標命中或提示框可見。',
        '',
        '## 同一個滑鼠事件有兩種焦點',
        '',
        '1. 店內格：`610670` 以碼問 `557630`，成功把查詢列 +16 存格 +104，失敗清零。`610640` 問 `button_item_image`，`C45290` 回 2 才取 +104。L438002–438016 對 +320 起、步長 596 的格逐一**加**（`6CDF52`），清 18 個 getfocus 再測 bit。17/18 另看 `11B6AE0==1`。',
        '2. 角色格：`6D7BA7` 寫碼後，`6CDB70` L438118–438148 依 `item_%d` 的矩形。落入、且不是 +5120 所記的格才刷新。`6CE5F1` 問 `557630`，記結果到 +5128。成功時取列 +48 顯名，+136 存到畫面 +5124；失敗呼 `5E9BF0`、清等級與價格文字、+5124 歸零。',
        '3. `5E9BF0` 以十進位碼查 `item`，有字串但查無列才依序改末字為 `1`、末字 `0`，成功查 `ItemName`，三次都失敗用空字串。`5E9CCD / 5E9D59` 寫 Buffer+strlen−1。這是**名字**的後備查詢，不是 [PakNum](catalog.md) 的尾 1／預設選包，更不會把 i 檔名改成尾 1。',
        '',
        '假設額外開關為 1，代入三格。末格狀態 1 不計，首兩格相加。首兩格的值都是 1 時，和為 2，反而不會亮第 2 格。',
        *table('(狀態,值)', '和', 'getfocus 格'),
    ]
    for v in (1, 512, 513):
        cells = [(2, v), (2, 1), (1, 512)]
        total, ons = focus(cells, True)
        lines.append(row(str(cells), total, csv(ons) or '無'))
    lines += [
        '',
        '## 浮窗開著，還有兩道分開的檢查',
        '',
        '`6CFE17` 在畫面 +5132 的串列比節點 +8 與目前圖示碼。帶著比對結果和 +5124 呼 `6CFFB0`。表中只列 **+36 的傳值**，不假定其他開關；+5124 只取低兩位。',
        *table('碼在串列', '低兩位', '卸 #98', '買 #100', '贈 #99'),
    ]
    for listed, flags in product((0, 1), range(4)):
        fields = (listed, flags, *actions(listed, flags))
        record('slot-buttons', *fields)
        lines.append(row(*fields))
    lines += [
        '',
        '按下是另一段 `6D0820`。三者均另見 +5120 所指格的讀碼，不能把浮窗圖示當成結果：',
        '',
        '- 卸：L439546–439566 索引非負、查詢成功才在 +5132 串列呼 `45C3C0` 移除同碼，`6D158A` 的 6069 為 11、碼、查詢列 +16 三個整數，後關浮窗。這不是刪除持有品的證據。',
        '- 買：`6D1B41` 另比 G+3904 == 1。`6D1D3E` 查目前碼，失敗就略過後面的命令；命中列 +8 為 9 改用首值 8，否則沿用 2。贈：要 G+3888 % 100 == 0 且 G+3908 == 1 才走取碼分支，首值 3。這些是本機命令 1 的不同資料，不是按鈕位元，更不是扣款或持有判定。',
        '',
        '### 四個創角相關物品，買和贈比的不是同一欄',
        '',
        '- 贈：L439390–439411 用目前碼。200000、200001 設 G+6600=1，G+6684 分別寫 300、307；3910121、3911041 只見寫 G+6684 為 302、308。對照[一般建立](creation-forms.md)，該頁是另有「其他碼取 300」的分支。',
        '- 買：L439435–439457 已取目前碼，卻另比 **ItemShop+5116**（`6D1B8E` 等）。這一欄是上述四碼之一才多給工廠 8、9 各一次命令 3，資料為兩個 byte 的零。`6C9C9F → 6CA430` L436789–436796 有首值 3 的分支存碼於 +5116 再找工廠 67；這不是依格號索引的 +5172。不能假定目前碼相同，或推成買任意髮型都會切回創角。',
        '',
        'G 的來源見 [8498](creation-gates.md)，交易畫面見 [物品單買](purchases.md)。`slot-titles.tsv` 按函式×格；`slot-focus.tsv` 逐格核對 ItemShop 遮罩、實際查找及與 apply 相同的目的矩形；`slot-buttons.tsv` 是代入例。',
    ]
    publish('creation-slots.md', lines, check)
