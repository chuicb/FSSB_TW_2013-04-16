"""Separate the visible tag, profile snapshots and three short balance updates."""

import re
from collections import Counter

import char_feature
import wire
from client import instructions, publish, require, row, table
from dispatch import factory
from shop_fields import fields, frame, info_base, message
from ui_calls import FIND_GROUP, GROUP, arguments, panel_at

TABLES = {
    **char_feature.TABLES,
    'balance-copies': 'id scope callVA function arg note start pc base displacement v23VA infoOffset storeVA mirrorOffset mirrorVA flagVA',
    'tag-bindings': 'factory function loadVA groupOffset child id Cline lookupVA storeVA widgetOffset rect',
}
PANEL = 'ui_lobby/ui_userinfo_tag.bml'
LOADS = {0x4526DB: 88, 0x45F5AB: 90, 0x6C7D6B: 15, 0x6ED6AB: 2, 0x73D4AB: 16, 0x7D0CCB: None, 0x851AAB: 20}
LOBBY = 0x70F350
# One or two input instructions per widget. +1 is an address, not the first byte of a number.
INPUTS = {
    4: ((0x70F408, 0x70F3FB), (4057, 4236), '名稱、級'),
    5: ((0x70F4BA, 0x70F51F), (3916, 3916), 'SP／點數'),
    6: ((0x70F55D,), (3912,), 'BP／遊戲貨幣'),
    11: ((0x70F5A4,), (4272,), '獎盃'),
    12: ((0x70F5E2,), (4440,), '剩餘技能點'),
    9: ((0x70F620,), (4252,), '位置'),
    10: ((0x70F66A,), (4436,), 'Fame'),
    7: ((0x70F6DE, 0x70F6FE), (4240, 4236), '等級徽章直接／查表'),
    8: ((0x70F78B,), (4244,), '稱號圖示參數'),
}


def lobby_input(code, i):
    pc, op, arg = code[i]
    m = re.fullmatch(r'e.x, dword ptr \[(e.x) \+ (0x\w+)\]', arg)
    if op == 'add':
        require(arg == 'ecx, 1', f'{pc:X}: name')
        reg, d = 'ecx', 1
    else:
        require(op == 'mov' and m, f'{pc:X}: Lobby load')
        reg, d = m[1], int(m[2], 16)
    return info_base(code, i - 1, reg)[1] + d


def lobby(c, root):
    code = c.asm(LOBBY)
    pos = {pc: i for i, (pc, _, _) in enumerate(code)}
    output = {}
    for i, (pc, o, s) in enumerate(code):
        if o == 'call' and s in ('0xc440e0', '0xc407f0'):
            m = re.fullmatch(r'ecx, dword ptr \[e.x \+ (0x\w+)\]', code[i - 1][2])
            require(m and code[i - 1][1] == 'mov', f'{pc:X}: tag output')
            output.setdefault(int(m[1], 16), []).append(pc)
    rows = []
    for j, (child, (uses, offsets, title)) in enumerate(INPUTS.items()):
        actual = tuple(lobby_input(code, pos[v]) for v in uses)
        require(actual == offsets, f'{title} profile offset')
        off = 196 + 4 * j
        dest = output.get(off, [])
        if child == 8:
            dest = [0x70F7A1]  # helper takes the image description, not the control
        require(len(dest) == (2 if child in (5, 7) else 1), f'{title} outputs')
        rows.append(
            row(
                child,
                root[child].findtext('id'),
                off,
                title,
                ' / '.join(map(str, dict.fromkeys(actual))),
                ' / '.join(f'{p:X}' for p in uses),
                ' / '.join(f'{p:X}' for p in dest),
            )
        )
    return rows


def binding_points(c, pc, root, record):
    fn = c.fn_at(pc)
    require(panel_at(c, fn, pc, GROUP) == PANEL, 'tag path')
    code = c.asm(fn)
    base = 192 if fn == 0x6ED600 else None
    lines = [i for i in range(c.line[fn], c.stops[fn]) if 'sub_C4A190(' in c.lines[i]]
    uses = [i for i, x in enumerate(code) if x[1:] == ('call', hex(FIND_GROUP))]
    for j, (i, line, child) in enumerate(zip(uses, lines, INPUTS, strict=True)):
        key = root[child].findtext('id')
        (name,) = arguments(c, code, i, 1)
        require(name == key and f'"{name}"' in c.lines[line], f'tag {pc:X}: {child}')
        v = code[i][0]
        r = re.fullmatch(r'ecx, dword ptr \[e.x \+ (0x\w+)\]', code[i - 1][2])
        require(r and code[i - 1][1] == 'mov', f'{v:X}: panel pointer')
        if base is None:
            base = int(r[1], 16)
        require(int(r[1], 16) == base, f'{v:X}: tag group')
        off = base + 4 * (j + 1)
        store, op, arg = code[i + 2]
        require(op == 'mov' and arg == f'dword ptr [ecx + {off:#x}], eax', f'{store:X}: tag binding')
        record(
            'tag-bindings',
            LOADS[pc],
            f'{fn:X}',
            f'{pc:X}',
            base,
            child,
            key,
            line,
            f'{v:X}',
            f'{store:X}',
            off,
            root[child].findtext('target/rect'),
        )
    idx = next(i for i, x in enumerate(code) if x[0] == pc)
    require(code[idx + 2][1:] == ('mov', f'dword ptr [edx + {base:#x}], eax'), f'{pc:X}: tag panel')
    return base


def tags(c, sc, record):
    root = sc.interfaces[PANEL]
    groups = []
    for pc, number in LOADS.items():
        base = binding_points(c, pc, root, record)
        label = f'{number}.{factory(c)[number].split("_", 1)[1]}' if number else '未接'
        groups.append(row(label, f'{pc:X}', base, *(base + d for d in (8, 12, 16, 20))))
    instructions(
        c,
        {
            0x70F401: 'push eax',
            0x70F40B: 'push ecx',
            0x70F42C: 'call 0x9b9890',
            0x70F465: 'cmp dword ptr [0x11b68f4], 0',
            0x70F46C: 'je 0x70f519',
            0x70F49D: 'mov dl, byte ptr [ecx + 0x1199]',
            0x70F4B2: 'je 0x70f4f4',
            0x70F4F4: 'push 0',
            0x70F595: 'cmp dword ptr [0x11b69d8], 0',
            0x70F59C: 'je 0x70f5dc',
            0x70F638: 'cmp dword ptr [0x11b6a90], 0',
            0x70F6A5: 'cmp dword ptr [0x11b6868], 0',
            0x70F6CF: 'cmp dword ptr [0x11b6810], 0',
            0x70F70B: 'call 0x5f7cd0',
            0x70F745: 'cmp dword ptr [0x11b6aa0], 0',
            0x70F76C: 'mov eax, dword ptr [edx + 0xe4]',
            0x70F7A1: 'call 0x5fde70',
            0x86CDF3: 'mov eax, dword ptr [edx + 0x5c]',
            0x86CE04: 'add ecx, 0x588',
            0x86CE16: 'mov eax, dword ptr [edx + 0x9c0]',
            0x86CE1C: 'push eax',
            0x86CE23: 'mov edx, dword ptr [ecx + 0x9c4]',
            0x86CE29: 'push edx',
            0x86CE78: 'call 0xc440e0',
            0x86CE8C: 'mov ecx, dword ptr [eax + 0x9c8]',
            0x86CEE1: 'call 0xc440e0',
            0x86CF3D: 'add ecx, 0x588',
            0x86CF4F: 'mov eax, dword ptr [edx + 0x9c0]',
            0x86CF5C: 'mov edx, dword ptr [ecx + 0x9c4]',
            0x86CFB1: 'call 0xc440e0',
            0x7A9093: 'add ecx, 0x588',
            0x7A90A5: 'mov eax, dword ptr [edx + 0x9c0]',
            0x7A90B2: 'mov edx, dword ptr [ecx + 0x9c4]',
        },
    )
    sp = message(c, sc, 0x86CE35, 618417)
    require(sp == message(c, sc, 0x86CF6E, 618443) == message(c, sc, 0x7A90C4, 532937), 'SP/BP label')
    trophy = message(c, sc, 0x86CE9E, 618425)
    title = message(c, sc, 0x70F417, 467141)
    return [
        '## 大廳同一塊標籤，三種點數',
        '',
        '以下 info 是系統 v23（虛表 +92）的回傳基址；**畫面位移和 info 位移不是同一基址**。`6ED600` L451594–451608 取 `ui_lobby/ui_userinfo_tag.bml`，`70F350` L467132–467224 依條件填資料。數字是十進位 byte；指令是十六進位。最後一列標的是圖示幫手，不是文字寫入。',
        *table('#', 'id', 'Lobby+', '用途', 'info+', '輸入', '呼叫'),
        *lobby(c, root),
        '',
        f'- `70F417` 用 `{title[0]}` L{title[1]} `{title[2]}`，先推級再推名字。#5 的兩個讀點來自不同分支；`11B68F4 = 0` 或 info+4505 非零時寫 SP，另一臂要求隱藏。#6 在分支合流後填，#11 另查 `11B69D8`，#12 沒有沿用 SP 那個門檻。',
        f'- **欄義旁證**：32.UserInfo L618404–618454，`86CE16 / 86CE23` 先推 `1416+2496`、再推 `1416+2500`，以 `{sp[0]}` L{sp[1]} `{sp[2]}` 反向取參，故 +3916 在前、+3912 在後。另臂 `86CF6E` 和 69.PopupItemSetup `7A90C4` 同鍵。**點數 SP 不是技能點**，後者是 +4440。',
        f'- `86CE8C` 查 `1416+2504`（+3920），用 `{trophy[0]}` L{trophy[1]} `{trophy[2]}`，和大廳 #11 的 `4056+216`（+4272）不同。#10 僅在 `11B6A90` 非零時顯示。#7 另看下方 `8322`；#8 的幫手取 +4244 及固定參數 1。',
        '',
        '`tag-bindings.tsv`：七個 `5E71C0` 點各有九個群組查找及存指標位置，對照 [UI 載入](ui-calls.md)。表列直達固定載入點，未接表示原 UI v41 近距索引未歸屬。下列位移都是**各自畫面**的，不能直接套用 Lobby 的 +200。',
        *table('工廠', '載入', '群組', 'SP', 'BP', '獎盃', '技能點'),
        *groups,
    ]


def skill_store(code, field, offset):
    ((i, pc),) = (
        (i, pc) for i, (pc, o, s) in enumerate(code) if (o, s) == ('mov', f'dword ptr [ecx + {offset:#x}], edx')
    )
    require(
        pc > field.pc and code[i - 1][1:] == ('mov', 'edx, dword ptr ' + frame(field.offset)),
        f'{pc:X}: skill temp',
    )
    origin, base = info_base(code, i - 2, 'ecx')
    require(base == 0, 'skill base')
    return origin, pc


def routing(c, r):
    code = c.asm(r.fn)
    reads = fields(c, r)
    expected = {6077: 3, 6084: 2, 6220: 1}[r.op]
    require(len(reads) == expected and all(v.width == 4 and not v.loop for v in reads), f'{r.op} width')
    flags = [pc for pc, o, s in code if o == 'mov' and s.endswith(' + 0x1199], 1')]
    flag = flags[0] if flags else None
    if r.op == 6077:
        require(
            not reads[0].origin
            and reads[2].offset == 3912
            and (not reads[1].origin if r.scope == 'VSLogic' else reads[1].offset == 3916),
            f'6077 shape {r.scope}',
        )
        if flags:
            require(
                len(flags) == 1
                and any(pc < flag and (o, s) == ('cmp', 'dword ptr [0x11b68f4], 0') for pc, o, s in code),
                'SP flag branch',
            )
    elif r.op == 6220:
        require(
            reads[0].offset == (3920 if r.scope in ('Shared', 'GameLogic') else 4272), f'6220 shape {r.scope}'
        )
    for j, v in enumerate(reads):
        origin = v.origin
        target, store = (v.offset, v.pc) if origin else (None, None)
        mirror = via = None
        if r.op == 6084:
            require(not origin, 'initial skill local')
            target = 4440 + 4 * j
            origin, store = skill_store(code, v, target)
        if target == 3920:
            mirror = 4272
            via = {0x5ECC80: 0x5ECD1C, 0xA3D3C0: 0xA3D45C}[r.fn]
            idx = next(i for i, x in enumerate(code) if x[0] == via)
            require(
                info_base(code, idx - 3, 'eax')[1] == 4056
                and info_base(code, idx - 2, 'ecx')[1] == 0
                and code[idx - 1][1:] == ('mov', 'edx, dword ptr [ecx + 0xf50]')
                and code[idx][1:] == ('mov', 'dword ptr [eax + 0xd8], edx'),
                'trophy mirror',
            )
        yield v, origin, target, store, mirror, via, flag


def balances(c, routes, record):
    counts = Counter()
    copies = 0
    flags = set()
    rows = []
    for r in routes:
        if r.op not in (6077, 6084, 6220) or not r.arg:
            continue
        counts[r.op] += 1
        cells = []
        for j, (v, origin, target, store, mirror, via, flag) in enumerate(routing(c, r)):
            copies += 1
            record(
                'balance-copies',
                r.op,
                r.scope,
                f'{r.pc:X}',
                f'{r.fn:X}',
                r.arg,
                r.note,
                4 * j,
                f'{v.pc:X}',
                v.base,
                v.offset,
                f'{origin:X}' if origin else '',
                target,
                f'{store:X}' if store else '',
                mirror,
                f'{via:X}' if via else '',
                f'{flag:X}' if flag else '',
            )
            if flag:
                flags.add((r.scope, flag))
            cells.append(f'{v.pc:X} → {target or "暫存"}' + (f' → {mirror}' if mirror else ''))
        if r.scope in ('Lobby', 'GameLogic', 'Shared', 'ItemShop', 'MySkillShop', 'VSLogic') or (
            r.scope == 'Common' and r.fn in (0x5F5110, 0x5EC880)
        ):
            rows.append(row(r.op, r.scope, f'{r.pc:X}', f'{r.fn:X}', r.arg, '；'.join(cells)))
    require(counts == {6077: 17, 6084: 10, 6220: 9} and len(flags) == 4, 'short updates')
    instructions(
        c,
        {
            0x71A16E: 'cmp dword ptr [0x11b68f4], 0',
            0x71A1A0: 'mov dl, byte ptr [ecx + 0x1199]',
            0x71A1DE: 'call 0xc440e0',
            0x71A237: 'call 0xc440e0',
            0x71A269: 'call 0xc440e0',
            0x6F6778: 'call 0x70f350',
            0x6F75AF: 'call 0x70f350',
            0x85A548: 'call 0x851bd0',
            0x763BC7: 'mov edx, dword ptr [ecx + 0x1158]',
            0x763BE8: 'idiv ecx',
            0x763BEE: 'call 0xc407f0',
            0x763C0B: 'idiv ecx',
            0x763C11: 'call 0xc407f0',
        },
    )
    return [
        '',
        '## 6077、6084、6220 的覆寫',
        '',
        f'`balance-copies.tsv` 按 [receive](primary-receive.md) 的分派候選列出 17、10、9 條直接讀路徑（{copies} 個欄位列，非唯一指令數）。每筆 4 B。下表是選列，箭頭左為複製點，右為最終追到的 info 位移。arg 從 1 起。',
        *table('ID', '層', '分派點', '處理函式', 'arg', '依序複製 → 去向'),
        *rows,
        '',
        '- 6077 是暫存、SP、BP，不是 [6011](#6011-的九支讀法) 的 BP、SP。第一欄在部分反編譯結果中消失，例如 L343172–343174；PE `5F5151` 確實複製至 EBP−8。VSLogic 第二個也先入暫存，L853102–853103 僅見 BP 到共用。',
        '- `11B68F4 ≠ 0` 下另有把 info+4505 寫 1 的分支：'
        + '、'.join(f'{n} `{v:X}`' for n, v in sorted(flags))
        + '。Lobby `71A1A0` 只檢查，並非同樣的寫入。',
        '- 6084 先進兩個暫存，再逐一覆寫 +4440、+4444。Common v49 五個候選，與個別層可重複；VSLogic 的 UI62 轉交不是本表樣本。Lobby 再呼叫 `70F350`，SkillShop 叫 `851BD0`，MySkillShop 在兩控制項都找到時取 +4440 的商、餘數。見[技能背包](skill-bag.md)。',
        '- 6220 七支直接進 +4272；Shared、GameLogic 則先進 +3920，再從該位置搬到 +4272。這兩筆指令要分開查。大廳還有 `6F75AF` 重畫，不能因為兩處都顯示獎盃便假定兩個值永遠一致。',
    ]


def emblem(level, entries):
    for icon, lo, hi in entries:
        if lo <= level <= hi:
            return max(icon - 1, 0)
    return 0


def emblems(c, routes):
    (r,) = (r for r in routes if r.op == 8322)
    require(
        r.fn == 0x5EECB0
        and wire.reads(c, r.fn, r.arg)
        == [(0x5EECDA, '4'), (0x5EED47, '↻4'), (0x5EED62, '↻4'), (0x5EED7D, '↻4')],
        '8322',
    )
    instructions(
        c,
        {
            0x5EECEB: 'cmp dword ptr [ebp - 8], 0',
            0x5EECEF: 'jle 0x5eeddf',
            0x5EED14: 'add ecx, 0x17b0',
            0x5EED1A: 'call 0x5c14a0',
            0x5C14DB: 'mov dword ptr [ecx + 4], 0',
            0x5EED43: 'lea ecx, [ebp - 0x10]',
            0x5EED5E: 'lea ecx, [ebp - 0x18]',
            0x5EED79: 'lea ecx, [ebp - 0x14]',
            0x5EEDAD: 'add ecx, 0x17b0',
            0x5EEDCA: 'lea eax, [ebp - 0x18]',
            0x5EEDD5: 'call 0x603a70',
            0x603A91: 'call 0x604010',
            0x60406D: 'add edx, 8',
            0x604078: 'call 0x604500',
            0x604520: 'mov dword ptr [eax], ecx',
            0x604525: 'mov dword ptr [eax + 4], ecx',
            0x60452B: 'mov dword ptr [eax + 8], edx',
            0x5F7D08: 'add ecx, 0x17b0',
            0x5F7D77: 'mov edx, dword ptr [ecx + 8]',
            0x5F7D7D: 'jg 0x5f7da4',
            0x5F7D82: 'mov ecx, dword ptr [eax + 0xc]',
            0x5F7D88: 'jl 0x5f7da4',
            0x5F7D91: 'jle 0x5f7da0',
            0x5F7D96: 'mov eax, dword ptr [eax + 0x10]',
            0x5F7D99: 'sub eax, 1',
            0x5F7DA0: 'xor eax, eax',
            0x5F7DA6: 'xor eax, eax',
        },
    )
    a, b = (4, 8, 12), (2, 12, 15)
    return [
        '',
        '## 8322 是徽章區間，不是 Exp 表',
        '',
        'Lobby `11B6868` 非零時，`11B6810` 非零直接用 +4240；否則 `70F70B` 把 +4236 的級交 `5F7CD0`。兩臂都把結果交 #7，未證實表外索引能顯示。',
        '',
        'Common `5EECB0` L339993–340011 **筆數大於 0 才先清** info+6064。每輪三個 DWORD 依次進 EBP−10h、−18h、−14h。`603A70 → 604010 → 604500` 把後兩個、第一個依次放進節點 +8、+12、+16。L344431–344443 按串列順序取第一個包含級數的閉區間，圖號正則減一，否則 0；未中也 0。',
        '',
        f'例如 `(圖號,下,上)` 為 `{a}`、`{b}`，級 12 回 {emblem(12, [a, b])}，倒序回 {emblem(12, [b, a])}。這兩筆是代入，不是從遊戲讀出的等級段。',
    ]


def report(c, sc, routes, record, check):
    publish(
        'balances.md',
        [
            '# 角色標籤、兩種貨幣、獎盃與技能點',
            '',
            '[判讀](../economy.md) · [結算與升級](advancement.md) · [購買](purchases.md) · [背包與裝備](inventory.md) · [UI 標籤](ui-assets.md)',
            '',
            *tags(c, sc, record),
            *char_feature.summary(c, routes, record),
            *balances(c, routes, record),
            *emblems(c, routes),
        ],
        check,
    )
