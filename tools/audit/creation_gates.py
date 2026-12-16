"""Channel entry conditions, slot selectors, and independent evidence for the build's initializer."""

import re
from collections import defaultdict

from client import instructions, publish, require, row, table
from creation_menu import menu_loads
from creation_normal import SKINS, bounds
from creation_ui import clicks, controls, csv, received, witnesses
from ui_calls import panel_at
from wire import SEND, describe_write

CHANNEL = 'ui_channel/ui_channel.bml'
BASE_FLAGS = 0x11B67F0
THRESHOLDS = (16, 27, 41)
# Relevant reads only. Do not infer current values from zero-filled PE address space.
CHECKS = {
    0x11B6888: (0x795A4C,),
    0x11B69C8: (0x661046,),
    0x11B6A0C: (0x6632DC,),
    0x11B6A10: (0x663652, 0x6637CE),
    0x11B6A00: (0x57C7B3, 0x57DA21),
    BASE_FLAGS: (0x57C94A, 0x57DAFD),
    0x11B69AC: (0x57D5BD,),
    0x11B6A50: (0x57D7B4,),
    0x11B69C0: (0x57E870,),
    0x11B6A4C: (0x57EA67,),
    0x11B6A54: (0x57EC5E,),
}
TABLES = {
    'create-init': 'global offset stores last comparisons',
    'create-gates': 'third6135 previous local277 local278 local279',
    'create-channel': 'Cline compareVA id prefix shadowed matchChildren checkVA field selectorCalls selectors',
    'create-popup': 'first compareVA mode storeVA branchVA panel loadVA present',
}


def update(level, previous=(0, 0, 0)):
    """Only the writes inside 61E530. Clearing on screen setup is a different function."""
    return tuple(1 if level >= cut else old for cut, old in zip(THRESHOLDS, previous, strict=True))


def direct(g3896, count, selected, kinds, previous):
    """Channel button, not the paid-slot path. kinds contains +204 of each 396-byte entry."""
    if g3896 != 1 or count < 1:
        return None
    kind = kinds[selected - 1] if 1 <= selected <= len(kinds) else 0
    return {2: 1, 3: 5}.get(kind, previous)


def initial(c, checks=CHECKS, byte_flags=(), *, starts_on=()):
    """Require an explicit exception for initial 1 (e.g. 11B6B20), not a default final value."""
    instructions(
        c,
        {
            0x105CE63: 'mov ecx, 0x11b67f0',
            0x105CE68: 'call 0xae8e10',
            0x445883: 'mov eax, 0x11b67f0',
            0xAE8E14: 'mov dword ptr [ebp - 4], ecx',
        },
    )
    require(c.u32(0x106DC00) == 0x105CE60, 'initializer reference')
    code = c.asm(0xAE8E10)
    require(not any(op.startswith(('call', 'j')) for _, op, _ in code), 'straight-line initializer')
    stores = defaultdict(list)
    for i, (pc, op, z) in enumerate(code):
        m = re.fullmatch(r'(?:byte|dword) ptr \[(e.x)(?: \+ (\w+))?\], ([01])', z)
        if op == 'mov' and m:
            address = BASE_FLAGS + int(m[2] or '0', 0)
            if address in checks:
                require(z.startswith('byte') == (address in byte_flags), f'{pc:X}: flag width')
                require(code[i - 1][1:] == ('mov', m[1] + ', dword ptr [ebp - 4]'), f'{pc:X}: initializer base')
                stores[address].append((pc, int(m[3])))
    for address, pcs in checks.items():
        size = 'byte' if address in byte_flags else 'dword'
        for at in pcs:
            ((op, arg),) = [(o, z) for p, o, z in c.asm(c.fn_at(at)) if p == at]
            require(op == 'cmp' and arg.startswith(f'{size} ptr [{address:#x}], '), f'{at:X}: flag read')
        path = stores[address]
        require(path and path[0][1] == int(address in starts_on), f'{address:X}: initial store')
        yield address, path, pcs


def mode_sites(c):
    """Signed first short of 6206. 3 and 4 share a store. Default has no mode write."""
    pending = []
    for pc, op, z in c.asm(0x621840):
        if not 0x6218D8 <= pc <= 0x6219CC:
            continue
        if op == 'test' and z == 'edx, edx':
            pending.append((0, pc))
        if op == 'cmp':
            pending.append((int(z.split(', ')[1], 0), pc))
        if op == 'mov' and ' + 0x468],' in z:
            for tag, at in pending:
                yield tag, at, int(z.split(', ')[1], 0), pc
            pending.clear()
    require(not pending, 'unpaired popup selector')


def offers(c, panel):
    """Map a literal comparison to its local guard and *physical* calls, not to a guessed reply."""
    code = c.asm(0x61B360)
    tests = [
        (pc, int(z.split(' + ')[1].split(']')[0], 0))
        for pc, op, z in code
        if op == 'cmp' and re.fullmatch(r'dword ptr \[e.x \+ 0xf3[48]\], 1', z)
    ]
    calls = []
    for i, (pc, op, z) in enumerate(code):
        if (op, z) == ('call', '0x623e10'):
            require(code[i - 2][1] == 'push', f'{pc:X}: slot short')
            calls.append((pc, int(code[i - 2][2], 0)))
    require([v for _, v in calls] == [0, 2, 1, 3, 4, 5, 7, 8, 10, 6], '6205 selectors')
    require(c.xrefs({0x623E10})[0x623E10] == [pc for pc, _ in calls], '6205 direct callers')
    writes = [pc for pc, op, z in code if op == 'mov' and z.endswith(' + 0x144], 2')]
    require(len(writes) == len(tests) - 3 == 9, 'Channel +324')
    seen = set()
    for hit in clicks(c, 1):
        if not hit.name.startswith('button_buy_slot') and hit.name not in (
            'button_create_character',
            'button_avatarsupply',
            'button_specialavatarsupply',
        ):
            continue
        n = next(j for j, (p, _) in enumerate(tests) if p > hit.call)
        guard, off = tests[n]
        end = tests[n + 1][0]
        values = [(at, x) for at, x in calls if guard < at < end]
        if off == 3892:
            require(values and sum(guard < at < values[0][0] for at in writes) == 1, 'slot gate')
        else:
            require(not values, 'different button')
        children = [
            j for key, j in panel.items() if (key.startswith(hit.name) if hit.prefix else key == hit.name)
        ]
        yield hit, hit.name in seen, children, guard, off, values
        seen.add(hit.name)


def verify(c, routes):
    for scope, op, fn, site, widths in (
        ('Common', 8498, 0x5EEDF0, 0x5ED41D, ['4', '↻4']),
        ('Common', 5203, 0x5F4CC0, 0x5ED2A7, ['4'] * 7),
        ('Channel', 6135, 0x61E530, 0x61739C, ['4'] * 4),
        ('Channel', 6206, 0x621840, 0x617436, ['2']),
        ('Channel', 8318, 0x61B200, 0x61760C, []),
    ):
        require(received(c, routes, scope, op, fn, widths)[0] == site, f'{op}: primary')
    for at, op, size in ((0x623E94, 6205, 2), (0x61B1B0, 8317, 0)):
        info = describe_write(c, at, SEND)
        require((info.op, info.length) == (op, size), f'{op}: fields')
    instructions(
        c,
        {
            0x5EEE3D: 'cmp dword ptr [ebp - 0x24], 5',
            0x5EEE97: 'mov dword ptr [edx + ecx*4 + 0xf34], eax',
            0x5EEEC2: 'mov dword ptr [ecx + 0xf30], edx',
            0x5F4DE6: 'cmp dword ptr [ebp - 0x20], 1',
            0x5F4E11: 'mov byte ptr [ecx + 0x1a29], 1',
            0x5F4E4A: 'cmp dword ptr [ebp - 0x24], 1',
            0x5F4E75: 'mov byte ptr [ecx + 0x1a2b], 1',
            0x612842: 'mov byte ptr [ecx + 0x115], 0',
            0x61284F: 'mov byte ptr [edx + 0x116], 0',
            0x61287C: 'mov byte ptr [edx + 0x117], 0',
            0x614198: 'mov dword ptr [ecx + 0x1c4c], 0',
            0x61E5B3: 'add edx, 0x14c',
            0x61E660: 'mov byte ptr [edx + 0x115], 1',
            0x61E670: 'mov byte ptr [eax + 0x116], 1',
            0x61E680: 'mov byte ptr [ecx + 0x117], 1',
            0x61E6B5: 'mov byte ptr [ecx + 0x1a20], dl',
            0x61E6E9: 'mov byte ptr [eax + 0x1a21], cl',
            0x61E71D: 'mov byte ptr [ecx + 0x1a22], dl',
            0x61E74B: 'mov dword ptr [ecx + 0x1a24], edx',
            0x61E754: 'cmp dword ptr [eax + 0xf0], 0',
            0x61E780: 'mov edx, dword ptr [eax + 0x20]',
            0x61B3D4: 'cmp dword ptr [ecx + 0xf38], 1',
            0x61B3E7: 'cmp dword ptr [edx + 0xf0], 1',
            0x61B42C: 'add eax, 0x18c',
            0x61B499: 'cmp eax, dword ptr [edx + 0xf8]',
            0x61B4A7: 'mov edx, dword ptr [ecx + 0xcc]',
            0x61B4C7: 'mov dword ptr [eax + 0x144], 1',
            0x61B4E2: 'mov dword ptr [ecx + 0x144], 5',
            0x61B54E: 'push 8',
            0x61B58B: 'push 9',
            0x61B5BA: 'add edx, 0x144',
            0x61B5D6: 'add ecx, 4',
            0x61B5F5: 'push 2',
            0x61B60B: 'push 1',
            0x61B61D: 'xor ecx, ecx',
            0x61B644: 'add ecx, 2',
            0x61B663: 'push 3',
            0x61B68B: 'push 3',
            0x61D706: 'push 0x2d',
            0x61D715: 'call 0x7855f0',
            0x61AEAE: 'cmp dword ptr [ebp + 8], 0x2d',
            0x61AEF5: 'call 0x61b150',
            0x6218B4: 'push 0x1e',
            0x6218D4: 'movsx edx, word ptr [ebp - 0x10]',
            0x6219ED: 'push 0',
            0x621A02: 'cmp dword ptr [eax + 0xf0], 0',
            0x621A09: 'jle 0x621a21',
            0x621A0F: 'push 2',
            0x79BCC1: 'mov byte ptr [eax + 0xbc], 1',
            0x79D97E: 'mov byte ptr [edx + 0xbc], 0',
            0x795A53: 'jne 0x795ed7',
            0x795A8D: 'cmp dword ptr [eax + edx*4 + 0xe0], -1',
            0x795ABC: 'cmp dword ptr [ebp - 0x50], 3',
            0x795C91: 'movzx ecx, byte ptr [eax + 0xbc]',
        },
    )
    for k, cut in enumerate(THRESHOLDS):
        at = 0x61E657 + 16 * k
        instructions(c, {at: f'cmp dword ptr [ebp - 8], {cut:#x}', at + 4: 'jl 0x61e687'})
    witnesses(
        c,
        {
            340035: '3892',
            343069: 'a2[2]',
            343084: '6697',
            343096: '6699',
            357230: '277',
            362046: 'a2[1]',
            362047: 'a2[2]',
            362048: '332',
            362080: '6692',
            361055: '++v271',
            361056: '+ 204',
            361072: 'v138[81]',
            361084: 'v265',
            361091: '% 100 == 2',
            361097: 'T_MSG_MENTOR_001',
            361694: '45',
            360645: 'v66 != 0',
            360646: '61B150',
            360730: '10008, a2, a3',
            363419: 'case 6',
            363434: 'case 12',
            363446: 'a2, a3',
            363449: '2, 0, 0',
            525180: 'if ( v459[Value + 56] == (void *)-1 )',
            525184: 'button_extraslot_second',
            525218: '188',
            525227: 'button_basicslot_second',
            527198: '188',
        },
    )


def report(c, sc, routes, record, check):
    verify(c, routes)
    require(panel_at(c, 0x6125F0, 0x61277A) == CHANNEL, 'Channel panel')
    panel = controls(sc, CHANNEL)
    lines = [
        '# 從選角進創角｜三個不同的條件來源',
        '',
        '[創角指南](../creation.md) · [選角與 6100](creation-roster.md) · [槽位按鈕](creation-menu.md) · [網咖頁](creation-pc.md) · [一般頁](creation-normal.md)',
        '',
        '這裡把 Channel 記作 C、由 v23 取得的共用物件記作 G、PopupCreate 記作 P。三者 +位移都是十進位 byte；不要把 G 當下面的絕對位址。',
        '',
        '## 進畫面前後的寫點',
        '',
        '- Common `8498 → 5EEDF0`：首個整數給 G+3888，另五個給 +3892 起（有管理物件才寫）。點建立比 **+3896**，點欄位比 **+3892**，都要恰等 1。未過時另見 G+3888 % 100 == 2 才取 `T_MSG_MENTOR_001`。',
        '- Common `5203 → 5F4CC0`：七個整數中的前 3 個分別等於 1 時寫 G+6697/6698/6699 = 1；這三支不是用 0 覆寫。',
        '- Channel `6135 → 61E530`：四個整數依序給 C+252、C+240、暫存、C+332。第三個值再寫 G+6692。`61E657/667/677` 三個有號門檻依序置 C+277/278/279，再複製到 G+6688/6689/6690；另依 C+240 > 0 對建立鍵呼 +32(1 或 0)。',
        '- C+277…279 在 `6125F0` 設頁可清零。**只看這次處理**，已置 1 的格不因輸入變小就歸零。這跟結果 −6 顯示的 Lv16 文字不是同一筆證據。',
        *table('6135 第三欄例', '從 000 起', '從 110 起'),
    ]
    for level in (0, 15, 16, 26, 27, 40, 41, 42):
        samples = []
        for prev in ((0, 0, 0), (1, 1, 0)):
            bits = update(level, prev)
            record('create-gates', level, csv(prev), *bits)
            samples.append(''.join(map(str, bits)))
        lines.append(row(level, *samples))
    lines += [
        '',
        '## 直接建立與詢問欄位，按鈕不同',
        '',
        'C.v10 `61B360`。`button_create_character` 還要 C+240 ≥ 1。沿 C+6124…6128 的向量，每列 396 B；以 **1 起算**比 C+248，取命中列 +204。值 2 → C+324 設 1；3 → 設 5；未中或別值這裡不寫。',
        '把 C+324 的 4 B 給 8 命令 2，再給 8 命令 1、加 2 B 零後把 6 B 給 8 和 9 命令 3（`61B5BA–61B69B`）。這是同一塊緩衝的兩種讀法；不是先開 30。',
        '',
        '以下按**程式比較順序**對 `ui_channel/ui_channel.bml` 的子號，省 button_；星號比前綴，空白用 –。欄位路徑另設 C+324=2，列 `623E10`（6205）短值。只列所在分支，不由此預測回覆。',
        *table('比較 VA', 'ID', '子號', '比 G+', '6205 分支值或另路'),
    ]
    used = set()
    for hit, shadow, kids, guard, field, values in offers(c, panel):
        used.update(kids)
        tags = csv(tag for _, tag in values)
        record(
            'create-channel',
            hit.line,
            f'{hit.call:X}',
            hit.name,
            int(hit.prefix),
            int(shadow),
            csv(kids),
            f'{guard:X}',
            field,
            csv(f'{a:X}' for a, _ in values),
            tags,
        )
        where = tags or ('工廠 8' if hit.name == 'button_create_character' else '工廠 19 回命令 45')
        lines.append(
            row(
                f'{hit.call:X}',
                hit.name[7:] + ('*' if hit.prefix else ''),
                csv(kids) or '–',
                field,
                '前臂已比' if shadow else where,
            )
        )
    extra = [j for key, j in panel.items() if key.startswith('button_buy_slot') and j not in used]
    require(extra == list(range(69, 77)), 'unpaired Channel slot keys')
    lines += [
        '',
        f'- KBL 同支先後 3、4；Wondergirls 前綴在 KARA 又比一次，但前面已先處理。反過來，#{extra[0]}…{extra[-1]} 的 `button_buy_slot_Tara` 與七個 `tara_icon_` 在這批比較無對應。',
        '- `button_specialavatarsupply` 有比較、此面板沒鍵。它在條件成立時經 19 登記回 45；`618C30` L360641–360646 讀首 byte 非零才呼 `61B150`（8317）。[8318 的 31 頁](creation-menu.md) 另有收點，不由號碼相鄰推配對。',
        '',
        '## 6206 首個有號短值才決定 P+1128',
        '',
        '`617436 → 621840`。先排程關 30，再按下表寫 P+1128；未列的值**沒有這個寫入**，後面仍排程開 30、給命令 0。若 C+240 > 0 另給 2。`79BCA0` 入口先設 P+188=1，命令 2 又清成 0。',
        *table('首值', '比較 VA', '模式', '寫 VA', '795440 子面板', '本包'),
    ]
    loads = menu_loads(c)
    modes = {}
    for key, test, mode, store in mode_sites(c):
        modes[key] = mode
        pc, path = loads[mode]
        present = int(path in sc.interfaces)
        record('create-popup', key, f'{test:X}', mode, f'{store:X}', '621840', path, f'{pc:X}', present)
        lines.append(row(key, f'{test:X}', mode, f'{store:X}', path, '有' if present else '未見'))
    require(modes == {0: 1, 1: 10, 2: 2, 3: 3, 4: 3, 6: 5, 7: 6, 8: 7, 9: 8, 10: 9, 12: 12}, '6206 mode table')
    lines += [
        '',
        '**例：5 不是模式 4 的證據。** 6205 有值 5 的實體呼叫，6206 這段卻不測 5，也不寫模式 4。另有測 9、12，不表示本頁就有相應送點。',
        '',
        '## 初始化函式能告訴我們什麼',
        '',
        '`106DC00` 有 `105CE60` 指標，後者以 `11B67F0` 為 this 呼 `AE8E10`；`445880` 也回這個基址。逐筆保留這段直線程式對所選 DWORD 的寫入，不能只看第一次清零，也不將最後一次當成玩家點擊時的記憶體。',
        *table('位址', '偏移', '依次寫入 VA:值', '比較 VA'),
    ]
    last = {}
    for addr, path, pcs in initial(c):
        stores = csv(f'{a:X}:{v}' for a, v in path)
        loc = csv(f'{p:X}' for p in pcs)
        last[addr] = path[-1][1]
        record('create-init', f'{addr:X}', addr - BASE_FLAGS, stores, last[addr], loc)
        lines.append(row(f'{addr:X}', addr - BASE_FLAGS, stores, loc))
    require(list(last.values()) == [0, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0], 'reviewed initializer')
    lo, hi = bounds(2, last[0x11B6A0C], last[0x11B6A10])
    lines += [
        '',
        '- **若只沿用這些末值**：模式 1 走 `11B6888=0` 的 L525174–525253。看 P+224 起四個價格，−1 隱對應圖示底，索引 3 另隱第二額外鍵等；非 −1 的臂再看 P+188，零對兩個基本鍵呼 +32(0)，非零對第一鍵呼 +32(1)。不是另一臂的 G+6697/6688 測試。',
        f'- 同一假設：`11B69C8=1`，一般第二頁 L392193–392204 對位置左右鍵各呼 +32(0)、+36(0)。膚色上下界 {lo}…{hi} → `{csv(SKINS[lo : hi + 1])}`。`11B6A00=1` 則 [動作載入](creation-preview.md) 看清單臂。',
        '- 這不是帳號或營運設定快照。以上不證明能按、可購或可建立，亦未執行客戶端。',
        '',
        '`create-gates.tsv`、`create-channel.tsv`、`create-popup.tsv`、`create-init.tsv`。',
    ]
    publish('creation-gates.md', lines, check)
