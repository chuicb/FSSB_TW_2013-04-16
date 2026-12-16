"""PCBang is a third workflow. A loaded page isn't evidence for an accessible entry button."""

import re

from client import instructions, publish, require, row, table
from creation_forms import EMPTY, SHORT
from creation_ui import PC, buttons, clicks, controls, csv, received, text, witnesses
from ui_calls import bound_lookup, panel_at
from wardrobe import pushes
from wire import SEND, describe_write

ENTRY = 'button_pcbang_character'
SIDE = 'ui_pcbang/ui_pcbang_channel.bml'
RADIOS = ('button_select_lv', 'button_select_pos')
POSITIONS = ('c', 'g', 'f', 'sg', 'pg', 'sf', 'pf')
TABLES = {
    'pcbang-radio': 'id child lookupVA offset index rect peer proposed emblem',
    'pcbang-show': 'branch callVA offset id child value',
    'pcbang-flow': 'direction id role function callVA bytes operation',
    'pcbang-labels': 'id value pushVA key textRow text',
}


def choose(rows, radio):
    """Hypothetical valid inputs. The first row value is itself used to index a row."""
    require(1 <= radio <= len(rows), 'level radio')
    key, level, _ = rows[radio - 1]
    require(1 <= key <= len(rows), 'nested row')
    return level, tuple(p + 1 for p in rows[key - 1][2])


def size(items, counts):
    require(items >= 0 and all(n >= 0 for n in counts), '8503 counts')
    return 4 * (6 + items + 3 * len(counts) + sum(counts))


def name_guard(n):
    require(n >= 0, 'strlen')
    return EMPTY if n == 0 else SHORT if n < 4 else ''


def flow(c, routes):
    for op, at, scope, n, action in (
        (8504, 0x623F40, 'Channel', 0, '入口比較、C+332 < 1'),
        (8502, 0x899260, '12', 0, 'v41 建立預覽物件後'),
        (8506, 0x8991B4, '12', 4, '位置 radio−1'),
        (8508, 0x8990E2, '12', 27, '姓名 15 B，+256、+260、+264'),
    ):
        info = describe_write(c, at, SEND)
        require((info.op, info.length) == (op, n), f'{op}: local size')
        yield '送', op, scope, f'{info.fn:X}', f'{at:X}', n, action
    for op, fn, widths, action in (
        (8505, 0x623140, ['2'], '0 排程 1→12；1/2/3 取提示'),
        (8503, 0x8996E0, ['4'] * 5 + ['↻4', '4'] + ['↻4'] * 4, '預覽、碼列及多層選項'),
        (8507, 0x8995E0, ['4'] * 3, '身高、下界、上界'),
        (8509, 0x8992B0, ['2'], '0 排程 12→1；−1/−2 取提示'),
    ):
        channel = op == 8505
        pc, _ = received(c, routes, 'Channel' if channel else 'CreateChar_PCBang', op, fn, widths)
        yield (
            '收',
            op,
            'Channel' if channel else '12',
            f'{fn:X}',
            f'{pc:X}',
            sum(map(int, widths)) if op != 8503 else '變長',
            action,
        )


def show(c):
    """Extract each +36 call. Two reads of the same member, not two show requests."""
    for fn in (0x899BD0, 0x899EF0, 0x89A2B0):
        code = c.asm(fn)
        for i, (pc, op, z) in enumerate(code):
            if op != 'mov' or not z.endswith(' + 0x24]'):
                continue
            first = max(j for j in range(i - 8, i) if code[j][1] == 'push')
            bit = int(code[first][2])
            reads = [
                int(m[1], 0)
                for _, o, a in code[first + 1 : i]
                if o == 'mov' and (m := re.search(r'\[e.x \+ (0x\w+)\]', a))
            ]
            call, inst, reg = code[i + 1]
            require(
                inst == 'call' and z.startswith(reg + ', ') and len(reads) == 2 and reads[0] == reads[1],
                f'{pc:X}: visibility',
            )
            require(bit == int(fn != 0x899BD0), f'{pc:X}: +36 arg')
            phase = (
                '初始' if fn == 0x899BD0 else '位置後' if fn == 0x89A2B0 else '<16' if pc < 0x89A0B4 else '≥16'
            )
            yield phase, call, reads[0], bit


def verify(c, sc):
    require(c.u32(0x10A42F4 + 13 * 4) == 0x898E00, 'PC radio handler')
    for fn, pc, path in ((0x6125F0, 0x612ED6, SIDE), (0x8979B0, 0x897A66, PC)):
        require(panel_at(c, fn, pc) == path and path in sc.interfaces, path)
    require(
        [w.findtext('id') for w in sc.interfaces[SIDE][2:]] == ['vartexgroup_pcbangchar'], 'Channel overlay'
    )
    require(
        not any(w.findtext('id') == ENTRY for root in sc.interfaces.values() for w in root[2:]),
        'no matching entry',
    )
    require(bound_lookup(c, 0x6125F0, ENTRY, 188) == 0x612EED, 'entry pointer')
    require([h.call for h in clicks(c, 1) if h.name == ENTRY] == [0x61C2BF], 'entry compare')
    require(
        set(buttons(c, 12))
        == set(controls(sc, PC)) - set(RADIOS)
        == {'button_height_up', 'button_height_down', 'button_create'},
        'v10 vs v13',
    )
    require(sc.interfaces[PC][35].findtext('target/maxchar') == '14', 'PC name box')
    instructions(
        c,
        {
            0x612E19: 'mov dl, byte ptr [ecx + 0x1a2b]',
            0x612E2E: 'je 0x612f8f',
            0x612F04: 'cmp dword ptr [eax + 0xbc], 0',
            0x612F1A: 'call 0x5e9630',
            0x61C2D1: 'cmp dword ptr [ecx + 0x14c], 1',
            0x61C325: 'cmp dword ptr [eax + 0x14c], 1',
            0x61C334: 'call 0x623ee0',
            0x623170: 'movsx ecx, word ptr [ebp - 8]',
            0x6231DE: 'push 0xc',
            0x623210: 'call 0x596190',
            0x8975EB: 'mov dword ptr [edx + 0x108], 0',
            0x897810: 'call 0x899200',
            0x897818: 'call 0x899bd0',
            0x8997F3: 'call 0x904140',
            0x899826: 'call 0x57b400',
            0x899848: 'call 0x904100',
            0x899864: 'mov ecx, dword ptr [eax + 0xf0]',
            0x899896: 'call 0x9041e0',
            0x899962: 'call 0x557630',
            0x899988: 'call 0x9041e0',
            0x89999E: 'call 0x905660',
            0x8999D8: 'mov ecx, dword ptr [eax + 0x71c]',
            0x899A2A: 'mov edx, dword ptr [eax + 0x2c]',
            0x899A67: 'call 0x89a530',
            0x899AA5: 'imul ecx, ecx, 0x18',
            0x899B35: 'call 0x439370',
            0x899B93: 'lea ecx, [edx + eax*4]',
            0x898E25: 'call 0xc47e10',
            0xC47E1A: 'mov eax, dword ptr [eax + 0xa8]',
            0x898E38: 'call 0xc47e90',
            0x898E40: 'call 0x899bd0',
            0x898E4B: 'imul edx, edx, 0x18',
            0x898E72: 'mov eax, dword ptr [edx + eax + 4]',
            0x898E7A: 'call 0x899ef0',
            0x898E98: 'mov dword ptr [edx + 0x100], eax',
            0x899EF9: 'cmp dword ptr [ebp + 8], 0x10',
            0x899EFD: 'jge 0x89a0b4',
            0x899FC7: 'cmp dword ptr [ebp - 4], 7',
            0x89A1B8: 'cmp dword ptr [ebp - 0xc], 7',
            0xC485CF: 'mov eax, dword ptr [edx + 0x24]',
            0xC484CF: 'mov eax, dword ptr [edx + 0x20]',
            0xC48510: 'call 0xc47e90',
            0x898F01: 'call 0xc47e10',
            0x898F0C: 'call 0x89a2b0',
            0x89A41D: 'call 0xc47e10',
            0x89A439: 'mov dword ptr [ebp - 4], 1',
            0x89A442: 'mov dword ptr [ebp - 4], 3',
            0x89A44B: 'mov dword ptr [ebp - 4], 5',
            0x898F14: 'sub ecx, 1',
            0x898F1B: 'call 0x899130',
            0x898F23: 'sub edx, 1',
            0x898F29: 'mov dword ptr [eax + 0x104], edx',
            0x898F51: 'call 0x904140',
            0x89965E: 'mov dword ptr [ecx + 0x108], eax',
            0x898967: 'cmp eax, dword ptr [edx + 0xfc]',
            0x898A26: 'mov dword ptr [eax + 0x108], edx',
            0x898A8F: 'cmp edx, dword ptr [ecx + 0xf8]',
            0x898B4E: 'mov dword ptr [eax + 0x108], edx',
            0x898BB7: 'call 0xfe0cac',
            0x898CC4: 'call 0xfe0cac',
            0x898CCC: 'cmp eax, 4',
            0x898CCF: 'jae 0x898d15',
            0x898D1B: 'call 0x898fa0',
            0x899015: 'push 0xf',
            0x899044: 'add ecx, 0x100',
            0x899071: 'add ecx, 0x104',
            0x89909E: 'add ecx, 0x108',
            0x8992E0: 'movsx ecx, word ptr [ebp - 8]',
            0x89938E: 'cmp eax, -1',
            0x899489: 'cmp eax, -2',
            0x8995D1: 'call 0xc3bfc0',
        },
    )
    witnesses(
        c,
        {
            357349: ENTRY,
            361341: '< 1',
            364208: '12)',
            638170: 'v33[66]',
            638183: 'v33[66]',
            638263: '899EF0',
            638267: '256',
            638280: 'v6 - 1',
            638451: '1)',
            638457: '&Comp',
            638467: '264',
            638496: '232',
            638498: '240',
            638507: '57B400',
            638521: '557630',
            638545: '24 * j',
            638557: '4 * k',
            638627: '24 * (a3 - 1)',
            638634: '4 * j',
            638657: '24 * (a3 - 1)',
            638664: '4 * m',
        },
    )
    pushes(
        c,
        {
            0x898E09: RADIOS[0],
            0x898EE9: RADIOS[1],
            0x89986B: r'customize\item\c%d.xml',
            0x8998ED: r'customize\item\i%4d.xml',
            0x8999A3: 'SHOWROOM_1',
        },
    )
    sub = [(pc, z) for pc, o, z in c.asm(0x899EF0) if o == 'call' and z in ('0xc48470', '0xc48570')]
    require([v for _, v in sub] == ['0xc48570', '0xc48470'] * 4, 'two clear/add loops per threshold')
    require(not any(op == 'call' and z == '0x904140' for _, op, z in c.asm(0x8995E0)), '8507 digits only')


def report(c, sc, routes, record, check):
    verify(c, sc)
    lines = [
        '# 網咖創角｜有工廠 12 和第二張畫面，不等於有入口',
        '',
        '[創角指南](../creation.md) · [選角條件](creation-gates.md) · [一般與特殊姓名檢查](creation-forms.md) · [角色預覽](creation-preview.md)',
        '',
        f'**先核入口。** G+6699 非零時 `6125F0` 載入 `{SIDE}`。這檔只有 `vartexgroup_pcbangchar` 一個元件（三個目的矩形），不是三個按鈕。`612EED` 查 `{ENTRY}`，非空才呼 `5E9630(0)`。在這批 {len(sc.interfaces)} 個 interface 的直接子元件中未找到同名 ID。',
        'C.v10 `61C2BF` 仍有點擊比較。C+332 是 [6135 第四值](creation-gates.md)，也見 8039 L363819–363827 的條件遞減。`61C2D1` 若 ≥1 取 ERROR_04；`61C325` 再讀，小於 1 才呼 `623EE0`。這只是比較分支，不假設按得到。',
        '',
        '## 分派與資料用途',
        '',
        'VA 為主送點或分派呼叫。兩方向分列，不用奇偶編號推斷時間順序。',
        *table('向', 'ID', '層', '函式', '呼叫 VA', 'B', '所見用途'),
    ]
    for fields in flow(c, routes):
        record('pcbang-flow', *fields)
        lines.append(row(*fields))
    root = sc.interfaces[PC]
    names = {w.findtext('id'): i for i, w in enumerate(root[2:], 2)}
    pos = {268 + i * 4: 'sprite_pos_' + key for i, key in enumerate(POSITIONS)}
    bound = {
        **pos,
        328: 'button_height_up',
        332: 'button_height_down',
        336: 'button_create',
        340: RADIOS[0],
        344: RADIOS[1],
        364: 'vartexture_levelemblem',
        368: 'textinput_userinfo_gameid',
    }
    for key in names:
        if key not in bound.values():
            # These are looked up at 8979B0 and stored as DWORD pointers (not widget ordinals).
            for n in range(637786, 637817):
                if f'"{key}"' in c.lines[n]:
                    off = re.search(r'this \+ (\d+)\)', c.lines[n])
                    require(off and 4 * int(off[1]) not in bound, key)
                    bound[int(off[1]) * 4] = key
    looked = {key: bound_lookup(c, 0x8979B0, key, at) for at, key in bound.items()}
    phases = {}
    for phase, at, offset, value in show(c):
        key = bound[offset]
        phases.setdefault(phase, []).append(offset)
        record('pcbang-show', phase, f'{at:X}', offset, key, names[key], value)
    require(336 in phases['初始'] and 336 in phases['位置後'] and 344 in phases['初始'], 'stages')
    lines += [
        '',
        '8503 的前四值在本頁 +232/236/240/244。型取 +232，`c%d` 用 **+240**，高度用 +244/100。+236 也讀，但不把它填成這個檔名。再讀 n 與 n 個碼；`8999A3` 取 SHOWROOM_1，v11 的組鍵用 actor+1820。',
        f'然後讀列數 m，各列兩個值 a、b，再讀個數 k 與 k 個子值。共 `4×(6+n+3m+Σk)` B；例如 n=2、兩列 k=1,3 是 {size(2, [1, 3])} B。+192 的列間距 24 是記憶體，不是每列固定讀 24 B。',
        '',
        '## 兩組 radio 如何接到位置',
        '',
        f'`897A66` 載 `{PC}`。v10 比身高和建立，另有 **v13 `898E00`**。`C47E10` 的反編譯名稱像排程器，實際只取 radio 物件 +168。兩組索引 0 的 normal 區皆為零寬高，以下不把它們算成選項。',
        *table('ID', '子號', '索引', 'normal 目的矩形', '同矩形另一索引', '用途'),
    ]
    for j, key in enumerate(RADIOS):
        w = root[names[key]]
        rects = [child.findtext('normal/rect') for child in w.findall('target/child')]
        require(len(w.findall('source/child')) == len(rects) == (4, 8)[j] and rects[0].endswith(' 0 0'), key)
        for i, rect in enumerate(rects):
            peer = csv(n for n, r in enumerate(rects) if i != n and r == rect)
            proposed = i - 1 if i else None
            emblem = 2 * i - 1 if i and not j else None
            record(
                'pcbang-radio',
                key,
                names[key],
                f'{looked[key]:X}',
                340 + j * 4,
                i,
                rect,
                peer,
                proposed,
                emblem,
            )
            label = '零尺寸' if not i else f'+260={proposed}' if j else f'列 {proposed}；徽章 {emblem}'
            lines.append(row(key, names[key], i, rect, peer or '–', label))
    lines += [
        '',
        f'1. `899BD0` 有 {len(phases["初始"])} 次 +36(0)，含重複，位置組、建立、姓名框都在內。選等級先交位置組給 `C47E90(0)`，重走隱藏，取所點索引減 1 對應的列，把 b 存 +256。',
        '2. `899EF0` 用 b 與 16 比，分別對下列位置圖呼 +36(1)。**兩臂**都對位置組子名 1…7 呼 `C48570 / C48470` 傳 0，然後用 **a−1 再找一列**，對該列每個子值加 1 傳 1。前者落 +36，後者 +32，後者亦可能調整目前索引。圖層清單不等於可選的子值。',
    ]
    for phase in ('<16', '≥16'):
        labels = [pos[o].removeprefix('sprite_pos_') for o in phases[phase] if o in pos]
        lines.append(f'   - b {phase}：`{csv(labels)}`。')
    lines += [
        '3. `89A2B0` 顯示身高、建立與姓名等，另用等級組索引 1/2/3 選徽章值 1/3/5。位置組索引減 1 交 `899130`、寫 +260，隨後用當下 +244/100 呼 `904140`。',
        '4. 8507 寫 +244/248/252、把 +244 給 +264 並分三位顯示；這個函式本身沒直呼 `904140`。上下鍵只有未達該端界線才 ±1 並更新 +264、三位與比例。建立取 +264，不能與 8503 的 +244 無條件合併。',
        '',
        '## 姓名與結果',
        '',
        '第 35 號元件 `textinput_userinfo_gameid` 的 `maxchar` 是 14。`898520` L638188–638225 在這個分支只見 `strlen` 非空、再比 ≥4，未見一般頁的 >14 比較；這不表示控制項接受更長的名字。8505、8509 兩者都先讀有號 2 B。8509 最後見清文字及 `C3BFC0`。',
        *table('來源', '條件', '取字 VA', '鍵', '台版值'),
    ]
    for op, value, pc, key in [
        *[(8505, i, p, f'T_PCBANG_ERROR_0{i}') for i, p in enumerate((0x623231, 0x623281, 0x6232CE), 1)],
        ('入口', '≥1', 0x61C2EB, 'T_PCBANG_ERROR_04'),
        ('姓名', '0', 0x898C4F, EMPTY),
        ('姓名', '1…3', 0x898CDF, SHORT),
        (8509, -1, 0x89941F, 'T_MSG_CHAR_012'),
        (8509, -2, 0x89951A, 'T_MSG_CHAR_013'),
    ]:
        pushes(c, {pc: key})
        n, msg = text(sc, key)
        record('pcbang-labels', op, value, f'{pc:X}', key, n, msg)
        lines.append(row(op, value, f'{pc:X}', key, msg))
    lines += [
        '',
        '這四個網咖代稱不能翻成地點、會員、費率或帳號限制。`pcbang-flow.tsv`、`pcbang-radio.tsv`、`pcbang-show.tsv`、`pcbang-labels.tsv`。',
    ]
    publish('creation-pc.md', lines, check)
