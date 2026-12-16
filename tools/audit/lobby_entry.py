"""Follow the selected channel slot to its profile, numerals and two multiplayer buttons."""

import re
from itertools import accumulate

import balances
import char_feature
import creation_roster as roster
from client import BASE, instructions, publish, require, row, table
from creation_gates import CHANNEL
from creation_ui import clicks, csv, received, witnesses
from lobby_ui import POP, panel, screen, sends
from shop_fields import fields, message, source_steps
from ui_calls import literal

TABLES = {
    'channel-vector': 'region pc offset op operand evidence',
    'channel-profile': 'field6100 read6100 rowD U info bytes index6011 read6011 useVA id child meaning',
    'channel-buttons': 'id child compareVA balloon stateVA guardVA popupVA extraVA layerVA openVA factory',
    'channel-digits': 'current total calls slot0 slot1 slot2 slot3 slot4 slot5 slot6',
    'channel-titles': 'file size arg2 arg3 exact sha256',
}
# Audited G = v23, U = G+4056 reads. The 6100 and 6011 columns are derived independently.
USES = {
    0: (0x616AFA, 'text_userinfo_gameid', '名字'),
    16: (0x616AF0, 'text_userinfo_gameid', '等級'),
    20: (0x616C2F, 'vartexture_fame_small', 'Fame'),
    24: (0x631256, 'button_channel_list_tab', '51 初始頁'),
    28: (0x616B80, 'vartexture_position', '位置'),
    36: (0x61B7C5, None, 'B14160 查鍵'),
    68: (0x616BCC, 'vartexture_levelemblem', '徽章直接支'),
    72: (0x616C7C, 'sprite_title_icon', '稱號圖號'),
}


def entry(status, target, found, position):
    """Branch of 61B360 after the exact comparison. None = lookup miss, not S+0 equal to 0."""
    require(target in (51, 63), 'channel entry')
    if status != 0:
        return 19, False
    return target, bool(found and position in (1, 2))


def digit_calls(current, total):
    """6165F0: keep repeated writes; e.g. an interior zero is not a leading zero."""
    require(1 <= current <= total <= 999, 'positive three-digit example')
    h, t, u = current // 100, current // 10 % 10, current % 10
    if h:
        yield from enumerate((h + 1, t + 1, u + 1))
    if t:
        yield from enumerate((t + 1, u + 1), 1)
    yield 2, u + 1
    yield 3, 0
    yield from enumerate((int(d) + 1 for d in str(total)), 4)


def title_path(mode, value):
    prefix = {0: 1, 1: 2, 2: 3, 3: 3}.get(mode)
    if prefix:
        return f'title/s{prefix}{value:d}.png'


def vector_refs(c):
    """Candidate .text regions by little-endian constant, then check instruction operands.

    Region labels come from the decompilation, not a claim that exception thunks
    at the end of .text belong to the preceding function.
    """
    start, end = c.text
    regions = set()
    for off in (6124, 6128, 6132):
        needle = off.to_bytes(4, 'little')
        for m in re.compile(re.escape(needle)).finditer(c.pe, start, end):
            va = BASE + m.start()
            if va >= c.fns[0]:
                regions.add(c.fn_at(va))
    for fn in sorted(regions):
        for pc, op, arg in c.asm(fn):
            match = re.search(r'\b(0x17ec|0x17f0|0x17f4)\b', arg)
            if match and 'ebp - ' not in arg:
                yield fn, pc, int(match[1], 16), op, arg


def vectors(c, routes, ui, record):
    labels = {
        0x61211E: '三指標清零',
        0x612561: '62A9D0 釋放',
        0x6145AF: '62A8E0 清段',
        0x61A45B: '命令 28 名稱',
        0x61A4B1: '命令 28 終點',
        0x61B40C: '建立鍵',
        0x61B43D: '建立鍵終點',
        0x624363: '6212 比名',
        0x624394: '6212 終點',
        0x6243FB: '6212 設短值',
        0x100E286: '跳 6273C0',
        0x100E30F: '跳 6273C0',
    }
    refs = list(vector_refs(c))
    require([v[1] for v in refs] == list(labels), 'Channel explicit vector references')
    for fn, pc, d, op, arg in refs:
        record('channel-vector', f'{fn:X}', f'{pc:X}', d, op, arg, labels[pc])
    calls = {0x61F4D0: [0x61F45C, 0x62A965], 0x62A8E0: [0x6145EF], 0x62A9D0: [0x612577, 0x6273F2]}
    require(c.xrefs(set(calls)) == calls, 'copy and erase sites')
    instructions(c, {pc: f'call {target:#x}' for target, pcs in calls.items() for pc in pcs})
    instructions(
        c,
        {
            0x612130: 'mov dword ptr [ecx], 0',
            0x612139: 'mov dword ptr [edx + 4], 0',
            0x612143: 'mov dword ptr [eax + 8], 0',
            0x6145BA: 'mov edx, dword ptr [ecx + 4]',
            0x6145CF: 'mov eax, dword ptr [edx]',
            0x6145FD: 'call 0x627d10',
            0x61460B: 'call 0x6278a0',
            0x62A941: 'add ecx, 0x18c',
            0x62A94D: 'add edx, 0x18c',
            0x62A95C: 'je 0x62a96c',
            0x100E28C: 'jmp 0x6273c0',
            0x100E315: 'jmp 0x6273c0',
            0x61A3C1: 'cmp dword ptr [ebp + 8], 0x1c',
            0x61A3CB: 'cmp dword ptr [0x11b68bc], 0',
            0x61A44B: 'mov dword ptr [ebp - 0x101d0], 1',
            0x61A493: 'add edx, 0x18c',
            0x61A521: 'add eax, 1',
            0x61B42C: 'add eax, 0x18c',
            0x61B4A7: 'mov edx, dword ptr [ecx + 0xcc]',
            0x6242EC: 'call 0xfe0da8',
            0x624383: 'add eax, 0x18c',
            0x6243D4: 'call 0xfe0dc6',
            0x6243F2: 'imul edx, edx, 0x18c',
            0x624406: 'mov word ptr [ecx + edx + 0xd2], ax',
        },
    )
    witnesses(
        c,
        {
            360463: 'v98 != 0',
            360485: 'v97 + 1',
            364599: 'v10 == 0',
            364601: 'button_charlock',
            364612: '396 * v7 + 210',
            367731: 'i = a4; i != v8',
            367739: '= v9;',
        },
    )
    received(c, routes, 'Channel', 6212, 0x6242B0, ['4'])
    sends(c, {0x61A58B: (6211, None)})
    require('button_charlock' not in ui and ui['button_delete_character'].index == 17, 'channel lock controls')
    return [
        '## +6124：形狀相符，未找到填入者',
        '',
        '`channel-vector.tsv` 在 PE `.text` 找十進位 6124、6128、6132 的四位元組值，按 C 函式邊界重解，保留非 EBP 負位移、明列這三個常數的操作數。共 12 個指令位置。region 只是最近的 C 邊界。',
        *table('指令', '用途', '依據'),
        row(
            '61211E / 612561',
            '建構與清理',
            '依次清基址、+4、+8；另支呼 62A9D0。100E286、100E30F 兩片段也以此位移跳 6273C0 → 62A9D0',
        ),
        row(
            '6145AF',
            '離開畫面',
            '先以 begin、end 為兩端交 62A8E0，再清 D 與 S。當 end 就是原終點，L367731 的搬移迴圈不走',
        ),
        row(
            '61A45B / 61A4B1',
            '本機命令 28',
            '11B68BC、命令首 byte 皆非零，依 C+248（一基）找列；名稱取 +1。61A58B 送 6211 的長度用 strlen+1',
        ),
        row('61B40C / 61B43D', '建立鍵', '步長 396；命中序號讀列 +204。2 或 3 才分別改 C+324 為 1 或 5'),
        row(
            '624363 / 624394 / 6243FB',
            '6212',
            '首值後另取 NUL 字串，首零支有按名比對；以相符列為例，設 +210 的 word 為 1。不能從 4 B 複製點推定總長',
        ),
        '',
        'L364601–364604 還查 `button_charlock` 及 `button_delete_character`，但此 Channel 實檔只見後者 #17，不承諾此臂能跑完。',
        '`61F4D0` 的兩個直呼是 `61F45C`（目的 U）和 `62A965`（清段幫手內）；`62A8E0` 只見 `6145EF` 直呼。**沒有因此把 S+4 → U+204 延伸成向量 +204**。計算出的地址、別名、間接呼叫仍可能不在這個篩選內。',
    ]


def profile(c, sc, routes, ui, record):
    (_, pcs) = received(c, routes, 'Channel', 6100, 0x61E880, roster.WIDTHS)
    (r,) = [r for r in routes if r.op == 6011 and r.scope == 'Lobby']
    lobby = {field.offset: (i, field) for i, field in enumerate(fields(c, r)) if field.origin is not None}
    direct = roster.detail_projection(c)
    origin = tuple(source_steps(c, 0x61E880))
    require(len(origin) == len(pcs), '6100 C positions')
    positions = list(accumulate([w for _, w in origin], initial=0))
    base = fields(c, next(r for r in routes if r.op == 6100 and r.scope == 'Channel'))
    by_offset = {base[i].offset - base[4].offset: i for i in (*range(4, 15), 17, 18)}
    lines = table('6100 欄／位置', 'D+', 'U+', 'G+', '6011 序／位置', '使用指令', '畫面用途')
    for d, (use, key, meaning) in USES.items():
        i = by_offset[d]
        u, width = direct[d]
        g = 4056 + u
        index, other = lobby[g]
        w, region, pos, step = list(char_feature.offsets('Lobby'))[index]
        require(w == other.width == width == base[i].width == origin[i][1], f'D+{d}: width')
        code = c.asm(c.fn_at(use))
        k = next(j for j, v in enumerate(code) if v[0] == use)
        if d == 24:
            require(code[k][1:] == ('mov', f'edx, dword ptr [ecx + {g:#x}]'), '51 G+4248')
        else:
            require(balances.lobby_input(code, k) == g, f'{use:X}: profile base')
        child = (panel(sc, POP) if d == 24 else ui)[key].index if key else None
        record(
            'channel-profile',
            i + 1,
            f'{pcs[i]:X}',
            d,
            u,
            g,
            width,
            index,
            f'{other.pc:X}',
            f'{use:X}',
            key,
            child,
            meaning,
        )
        p6100 = positions[i] if i < 16 else f'{positions[i] - 4}+4n'
        p6011 = str(pos) + (f'+{step}m' if region == 'n' else '')
        lines.append(
            row(
                f'{i + 1} / {p6100}',
                d,
                u,
                g,
                f'{index} / {p6011}',
                f'{use:X}',
                meaning + (f' #{child}' if child else ''),
            )
        )
    empty = message(c, sc, 0x61697F, 359013)
    title = message(c, sc, 0x616B09, 359050)
    require(empty[2] == '' and title[2] == '%s (lv. %d)', 'Channel labels')
    instructions(
        c,
        {
            0x6155DE: 'call 0x61f240',
            0x61F2D1: 'add eax, 0xfd8',
            0x61F2F4: 'mov dword ptr [ebp - 0xe0], edx',
            0x61F2FE: 'je 0x61f44f',
            0x61F311: 'call 0xfe0cc4',
            0x61F4F6: 'cmp dword ptr [ebp - 4], 0xf',
            0x61F50B: 'mov byte ptr [ecx + 1], al',
            0x61F525: 'mov dword ptr [ecx + 0x14], eax',
            0x61F67B: 'mov dword ptr [edx + 0xb4], ecx',
            0x61F68D: 'mov dword ptr [edx + 0xb8], ecx',
            0x61F69F: 'mov dword ptr [edx + 0xbc], ecx',
            0x61F6B1: 'mov dword ptr [edx + 0xc0], ecx',
            0x61F6C3: 'mov dword ptr [edx + 0xc4], ecx',
            0x61F6E7: 'mov dword ptr [edx + 0xcc], ecx',
            0x61F7F9: 'add edx, 0x178',
            0x61F806: 'mov dword ptr [edx + 4], eax',
            0x616946: 'mov cl, byte ptr [eax + 0x878]',
            0x616B56: 'call 0xc440e0',
            0x616B8A: 'call 0xc407f0',
            0x616BC0: 'cmp dword ptr [0x11b6810], 0',
            0x616BED: 'call 0x5f7cd0',
            0x616C83: 'push 1',
            0x616C8F: 'call 0x5fde70',
        },
    )
    return [
        '## 兩個讀取器，八個相同的共用位置',
        '',
        '`6100` 取[選角明細](creation-roster.md)的欄號（從 1）及 n 件物品；`6011` 取 [Lobby 首值 1](balances.md) 的讀序（從 0）及 m 件。n、m 各自計。位置為各自輸入內的 byte 位移，兩支**不是**同一筆資料的先後步驟。',
        *lines,
        '',
        f'- `615380 → 61F240` 有 S、D 時，以中心鍵把這幾欄放進暫存，再經 `61F4D0` 給 U。`616910` 在 C+2168 非零時用 `{empty[0]}` L{empty[1]}（此表為空字串）；另一臂用 `{title[0]}` L{title[1]} `{title[2]}`。轉動時另有 `615130 → 616910`，不是只有 `6100` 才改標籤。',
        '- 徽章先看 `11B6868` 和元件，`11B6810` 非零才用 G+4240，否則 `5F7CD0(G+4236)` 查 G+6064 區間。Fame、稱號另看 `11B6A90`、`11B6AA0`。G+4248 的 #12 是 **51 的頁籤**，不是 #36 的位置圖。',
        '- `channel-profile.tsv` 用 read6100 對 `select-reads.callVA`，用 read6011 對 `char-copies.pc`。只有有明細、對應分支和同一共用基址都成立才可如此連讀；沒有明細不能補出這些數值。',
    ]


def buttons(c, sc, ui, record):
    screen(c, 1, 'Channel', {10: 0x61B360, 40: 0x618C30, 42: 0x614430, 50: 0x614670})
    screen(c, 19, 'Popup', {})
    screen(c, 63, 'VisualLobbyList', {})
    instructions(
        c,
        {
            0x61F839: 'mov dword ptr [ebp - 8], 1',
            0x61F84A: 'mov ecx, dword ptr [eax + 0xf8]',
            0x61F854: 'call 0x61f180',
            0x61F194: 'add ecx, 0x1e18',
            0x61F1D0: 'add eax, 0x10',
            0x61F860: 'je 0x61f871',
            0x61F865: 'cmp dword ptr [edx], 0',
            0x61F868: 'jne 0x61f871',
            0x61F86A: 'mov dword ptr [ebp - 8], 0',
            0x61F8D5: 'push 0x13',
            0x614B8E: 'cmp eax, 2',
            0x614C00: 'cmp eax, 2',
            0x61B7D0: 'call 0xb14160',
            0x61B7DF: 'cmp dword ptr [ecx + 0xc4], 2',
            0x61B7EE: 'cmp dword ptr [edx + 0xc4], 1',
            0x61B923: 'call 0xb14160',
            0x61B932: 'cmp dword ptr [ecx + 0xc4], 2',
            0x61B941: 'cmp dword ptr [edx + 0xc4], 1',
        },
    )
    sends(c, {0x623370: (8740, 0)})
    key, line, text = message(c, sc, 0x61F903, 362520)
    sites = clicks(c, 1)
    lines = table('子號', '按鈕', '比較', '氣泡', '查 S', '提案開啟', '工廠')
    for name, which, state, guard, extra, push, command in (
        ('multiplay', 51, 0x614B89, 0x61B769, 0x61B7FD, 0x61B869, 0x61B893),
        ('vslobby', 63, 0x614BFB, 0x61B8BC, 0x61B950, 0x61B9BC, 0x61B9E6),
    ):
        (cmp,) = [z for z in sites if z.name == 'button_' + name and not z.prefix]
        i = ui[cmp.name].index
        balloon = ui['sprite_balloon_' + name].index
        instructions(
            c,
            {
                state: 'call 0xc45290',
                guard: 'call 0x61f830',
                guard + 16: 'call 0x61f880',
                extra: 'call 0x623310',
                push: f'push {which:#x}',
                command: 'call 0x596190',
            },
        )
        record(
            'channel-buttons',
            cmp.name,
            i,
            f'{cmp.call:X}',
            balloon,
            f'{state:X}',
            f'{guard:X}',
            f'{guard + 16:X}',
            f'{extra:X}',
            f'{push:X}',
            f'{command:X}',
            which,
        )
        lines.append(row(i, cmp.name, f'{cmp.call:X}', f'#{balloon}', f'{guard:X}', f'{command:X}', which))
    require(
        entry(None, 51, True, 2) == (19, False) and entry(0, 63, False, 2) == (63, False), 'button examples'
    )
    return [
        '## 進頻道查的是 S 第一欄',
        *lines,
        '',
        f'工廠 1 的 v10 `61B360` L361103–361133：兩鍵都先問 `61F830 → 61F180(C+248)`。S 不存在，或 **S+0 非零**（6100 第三欄），均轉 `61F880` 開 19，取 `{key}` L{line}「{text}」。這不是用第四欄判斷是否有明細。',
        '',
        'S+0 為 0 時，`B14160` 以 U+20 查表，命中且 U+196 為 1 或 2 時另呼 `623310`（8740，0 B）。這不是開畫面的必要條件。51 是 ChannelList，**63 是 VisualLobbyList，不是 62 VSLobby**。',
        '',
        '`614670` L358056–358070 先對兩個氣泡各呼 +36(0)，只在各自 `C45290` 等於 2 時給 +36(1)。這個狀態比較不是 S 的比較，氣泡也不是點擊證據。',
    ]


def digits(c, ui, record):
    w = ui['vartexgroup_character_number']
    require((w.index, len(w.targets), len(w.sources)) == (23, 7, 11), 'counter sprites')
    instructions(
        c,
        {
            0x61660C: 'mov eax, dword ptr [eax + 0xf8]',
            0x616652: 'mov eax, dword ptr [edx + 0xfc]',
            0x6167DC: 'call 0xc415f0',
            0x616E19: 'call 0x6165f0',
            0x616F30: 'call 0x6165f0',
        },
    )
    witnesses(
        c,
        {
            358897: 'v18 > 0',
            358909: 'v22 > 0',
            358918: 'v20 >= 0',
            358926: 'v17, 3, 0',
            358933: 'v21 + 1',
            358955: 'v21 + 1',
        },
    )
    lines = table('C+248 / +252', '設圖呼叫數', '第 0…6 位置最後一次要求')
    for k, n in [(1, 1), (2, 4), (9, 12), (10, 24), (21, 99), (100, 105), (108, 120), (123, 456), (999, 999)]:
        calls = list(digit_calls(k, n))
        final = dict(calls)
        record('channel-digits', k, n, csv(f'{i}:{v}' for i, v in calls), *(final.get(i) for i in range(7)))
        if k in (1, 9, 108, 123):
            lines.append(row(f'{k} / {n}', len(calls), csv(final.get(i, '–') for i in range(7))))
    return [
        '## 七格容納兩個數',
        '',
        'Channel #23 有七個 target、十一張來源。`6165F0` 的正整數例：當前靠右用 0…2，總數靠左從 4 起，數字 d 用索引 d+1，第 3 格固定索引 0。– 是沒設，不是數字零。`616910` 兩支都呼此函式，即使總數 1 會另外關方向鍵。',
        *lines,
        '',
        '第一個數的百、十、個位是**三段可連續成立**的判斷；`channel-digits.tsv` 保留同一格重設的順序，不把呼叫數當顯示字數。',
    ]


def titles(c, sc, record):
    witnesses(
        c, {347502: 'case 0:', 347505: 'case 1:', 347508: 'case 2:', 347509: 'case 3:', 347520: 'sub_B895F0'}
    )
    code = {p: literal(c, a) for p, o, a in c.asm(0x5FDE70) if o == 'push'}
    require(
        [code[p] for p in (0x5FDE98, 0x5FDED2, 0x5FDEE9, 0x5FDF00)]
        == ['title', 's1%d.png', 's2%d.png', 's3%d.png'],
        'title formats',
    )
    bins = [set() for _ in range(3)]
    total = 0
    for path, (w, h) in sorted(sc.images.items()):
        if not path.startswith('title/'):
            continue
        total += 1
        m = re.fullmatch(r'title/s([123])(\d+)\.png', path)
        value = int(m[2]) if m else None
        modes = [i for i in range(4) if m and title_path(i, value) == path]
        if modes:
            bins[modes[0]].add(value)
        record('channel-titles', path, f'{w}x{h}', csv(modes), value, int(bool(modes)), sc.digests[path])
    require(
        total == sc.packs['title'][2]
        and bins[0] - bins[1] == {10017}
        and bins[1] == bins[2]
        and len(bins[1]) == 65,
        'title file sets',
    )
    require(sc.digests[title_path(0, 10017)] == sc.digests[title_path(0, 110017)], 's1 duplicate image')
    return [
        '## 稱號圖號不是檔名末段的固定六位',
        '',
        f'`5FDE70` L347496–347520 用 `title` 和十進位 `%d`。本包 {total} 檔：模式 0（s1）可按原名組出 {len(bins[0])} 碼；模式 1（s2）、模式 2 或 3（共用 s3）恰為相同的 {len(bins[1])} 碼。`616C83` 傳模式 1，畫面讀的是 G+4244。',
        '',
        '例：`10017` 能組出 `s110017.png`，與 `s1110017.png` 同 SHA；但 `s210017.png` 不在包內，`s2110017.png` 才在。`s1000000.png` 不是 0 的 `%d` 結果；另三個 `bs3` 檔也不合這三式。`channel-titles.tsv` 空模式表示原名無法由此幫手直接組出，不表示遊戲沒有其他載入者。',
    ]


def report(c, sc, routes, record, check):
    ui = panel(sc, CHANNEL)
    lines = [
        '# 從選角到多人入口｜同一格有三種讀法',
        '',
        '[頻道與大廳](../lobby.md) · [選角](creation-roster.md) · [建立鍵](creation-gates.md) · [頻道清單](lobby-channels.md)',
        '',
        'C 是工廠 1 Channel，G 是系統 v23 的回傳基址，U=G+4056。S、D 分別是 C+7704、+7720 查得的值。三者都不是下方的向量。',
        '',
    ]
    for section in (
        buttons(c, sc, ui, record),
        profile(c, sc, routes, ui, record),
        digits(c, ui, record),
        titles(c, sc, record),
        vectors(c, routes, ui, record),
    ):
        lines.extend([*section, ''])
    publish('lobby-entry.md', lines, check)
