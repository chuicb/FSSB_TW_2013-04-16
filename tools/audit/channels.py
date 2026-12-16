"""Three uses of the same 32-bit value: slot numbers, indicator masks and texture order."""

import re
from collections import Counter
from typing import NamedTuple

from client import instructions, publish, require, row, table
from ui_assets import widgets
from ui_calls import literal, literal_lookups, panel_at
from wire import integer

PANEL = 'ui_lobby/ui_userinfo_item.bml'
ID = 'sprite_lobby_userinfo_'
MASKS = (131072, 1, 4, 8, 16, 64, 128, 256, 512, 1024, 2048, 4096, 8192, 16384, 32768, 65536, 262144, 524288)
# Read in order from 908530; -1 has rank -1. Verify both sides of every initialization below.
KEYS = (
    -1,
    2,
    0,
    256,
    262144,
    524288,
    64,
    128,
    65536,
    1,
    4096,
    16,
    8,
    4,
    32768,
    16384,
    8192,
    2048,
    1024,
    512,
    32,
    131072,
    1048576,
    2097152,
)
RANK = {key: i - 1 for i, key in enumerate(KEYS)}
TABLES = {
    'channel-ranks': 'key rank compared aloneKey aloneRank slot keyVA rankVA insertVA Cline',
    'channel-slots': 'slot mask bit rank gate iconTestVA addVA Cline itemChild blankChild tryChild applyChild iconRect overlayRect',
    'channel-writes': 'function Cline slot mask testVA local id lookupVA methodVA argument child',
    'channel-tests': 'values tryValues sum trySum applyOn tryOn applyOff remaining extra iconSlots',
}


def winner(value):
    """90DBA0 probes 0,1,2,...,2^19. A nonzero value never gets the zero key."""
    require(0 <= value < 2**32, 'channel DWORD')
    if value == 0:
        return 0
    return max((1 << i for i in range(20) if value & (1 << i)), key=RANK.get, default=-1)


def priority(value):
    return RANK[winner(value)]


def slots(value, extra=True):
    require(0 <= value < 2**32, 'slot DWORD')
    return tuple(i for i, mask in enumerate(MASKS, 1) if value & mask and (i <= 16 or extra))


class Indicators(NamedTuple):
    applied: int
    trying: int
    on: tuple[int, ...]
    trial: tuple[int, ...]
    off: tuple[int, ...]
    remaining: tuple[int, ...]


def indicators(values, trial):
    """The two ItemShop accumulators, assuming all the contributing tests already passed."""
    a, b = (sum(items) & 0xFFFFFFFF for items in (values, trial))
    apply, attempt = slots(a), slots(b)
    return Indicators(a, b, apply, attempt, attempt, tuple(i for i in apply if i not in attempt))


def rank_table(c):
    # First two pairs are copied inline; 19 use 910F50 and the last three use 90F1B0.
    code = c.asm(0x908530)
    entries = []
    pending = []
    for pc, op, z in code:
        m = re.fullmatch(r'dword ptr \[ebp - (0x\w+)\], (0x\w+|\d+)', z)
        if op == 'mov' and m and pc >= 0x90857E:
            raw = int(m[2], 0)
            pending.append((pc, int(m[1], 0), -1 if raw == 0xFFFFFFFF else raw))
        if op != 'call' or z not in ('0x90f940', '0x90f1e0'):
            continue
        (rp, disp, rank), (kp, kdisp, key) = pending
        pending = []
        require(
            disp == 24 * len(entries) + 24 and kdisp == disp + 4 and RANK.get(key) == rank == len(entries) - 1,
            f'{pc:X}: rank initializer',
        )
        line = {-1: 689387, 0: 689393}.get(rank, 689399 + (rank - 1) * 5 - max(0, rank - 20))
        for j, x in enumerate((rank, key)):
            require(int(c.lines[line + j].strip().split(' = ')[1].rstrip(';'), 0) == x, f'L{line + j}: pair')
        entries.append((key, rank, kp, rp, pc, line))
    require(not pending and tuple(e[0] for e in entries) == KEYS, '908530 key order')
    instructions(
        c,
        {
            0x90F1F2: 'call 0x910f80',
            0x90F1FF: 'call 0x90f940',
            0x90DBB0: 'mov dword ptr [ebp - 4], 0xffffffff',
            0x90DBB7: 'mov dword ptr [ebp - 0xc], 0xffffffff',
            0x90DBBE: 'mov dword ptr [ebp - 8], 0',
            0x90DBD7: 'cmp dword ptr [ebp - 0x10], 0x15',
            0x90DBDB: 'jge 0x90dcb9',
            0x90DBE4: 'mov edx, dword ptr [ecx + 0x10]',
            0x90DBE7: 'and edx, dword ptr [ebp - 8]',
            0x90DBF2: 'cmp dword ptr [eax + 0x10], 0',
            0x90DBF8: 'cmp dword ptr [ebp - 8], 0',
            0x90DC19: 'mov eax, dword ptr [edx + 0x10]',
            0x90DC27: 'cmp dword ptr [ecx + 0x10], 0',
            0x90DC2D: 'cmp dword ptr [ebp - 8], 0',
            0x90DC55: 'call 0x90de20',
            0x90DC66: 'call 0x90de20',
            0x90DC6F: 'jl 0x90dc77',
            0x90DC9B: 'jl 0x90dca3',
            0x90DCA6: 'shl eax, 1',
            0x90DCAD: 'mov dword ptr [ebp - 8], 1',
            0x90DCC3: 'call 0x90de20',
            0x90DCD4: 'call 0x90de20',
            0x90DCDF: 'setl dl',
        },
    )
    return entries


def panel(root):
    controls = {}
    for i, w in widgets(PANEL, root):
        name = w.findtext('id')
        if not re.fullmatch(ID + r'(item(_blank|_try)?|accitem_apply)_\d+', name):
            continue
        require(w.tag == 'sprite' and name not in controls, f'{PANEL}: {name}')
        controls[name] = i, w.findtext('target/rect')
    require(len(controls) == 72, '18 × 4 controls')
    return controls


def icon_sites(c):
    code = c.asm(0x6D57C0)
    instructions(
        c,
        {
            0x6D5A4B: 'mov dword ptr [ebp - 0x24], 0',
            0x6D5CB3: 'cmp edx, dword ptr [ebp - 0xa0]',
            0x6D5CC2: 'movzx eax, byte ptr [ebp - 0x155]',
            0x6D5CC9: 'cmp eax, 3',
            0x6D5D20: 'call 0x557630',
            0x6D5D2C: 'add edx, dword ptr [ebp - 0x2bc]',
            0x6D5D32: 'mov dword ptr [ebp - 0x24], edx',
            0x6D6297: 'movzx ecx, byte ptr [0x11b6b18]',
            0x6D62A0: 'je 0x6d665d',
            0x6D665D: 'mov dword ptr [ebp - 0x60], 0',
            0x6D6671: 'mov ecx, dword ptr [eax + 0x140c]',
            0x6D676D: 'call 0x557630',
            0x6D6779: 'add edx, dword ptr [ebp - 0x40c]',
            0x6D677F: 'mov dword ptr [ebp - 0x60], edx',
            0x6D6BFD: 'movzx eax, byte ptr [0x11b6b18]',
            0x6D6C06: 'je 0x6d6fc3',
            0x6D70C7: 'lea edx, [ebp - 0x714]',
            0x6D70DB: 'call 0x557630',
            0x6D70E2: 'je 0x6d70f5',
            0x6D70E4: 'mov ecx, dword ptr [ebp - 0x704]',
            0x6D70EA: 'mov dword ptr [ebp - 0x62c], ecx',
            0x6D7181: 'jmp 0x6d7c86',
            0x6D71A8: 'push 1',
            0x6D71B1: 'call 0x9a9850',
            0x6D78AF: 'cmp dword ptr [0x11b6ae0], 1',
            0x6D78B6: 'jne 0x6d797f',
            0x6D7A2B: 'add edx, 1',
            0x6D7A4C: 'add edx, 1',
            0x6D7A71: 'call 0xc3b7f0',
            0x6D7A9E: 'call 0xc3b7f0',
            0x6D7B28: 'call 0xb895f0',
            0x6D7B6D: 'mov eax, dword ptr [edx + 0x34]',
            0x6D7B8D: 'call 0xc46080',
            0x6D7BA7: 'mov dword ptr [edx + ecx*4 + 0x1434], eax',
            0x74A04A: 'movzx edx, byte ptr [0x11b6b18]',
            0x74A08E: 'cmp dword ptr [ebp - 0xb8], 0x12',
            0x74A25D: 'mov dword ptr [ebp - 0x17c], 0',
            0x74A26E: 'cmp eax, 3',
            0x74A2C5: 'call 0x557630',
            0x74A2D4: 'add edx, dword ptr [ebp - 0x21c]',
        },
    )
    require(
        [literal(c, z) for pc, o, z in code if pc in (0x6D718D, 0x6D7A2F, 0x6D7A50) and o == 'push']
        == ['u%d.png', ID + 'item_blank_%d', ID + 'item_%d'],
        'ItemShop icon templates',
    )
    found = []
    for i, (pc, op, z) in enumerate(code):
        if op != 'and' or not 0x6D72A1 <= pc < 0x6D797F:
            continue
        reg, s = z.split(', ')
        mask = integer(s)
        n = len(found)
        line = 441866 + 8 * n + 2 * (n >= 16)
        dst = f'[ebp - {0xA2C + 4 * n:#x}]'
        require(
            mask == MASKS[n]
            and (pc > 0x6D78B6) == (n >= 16)
            and code[i - 1][1:] == ('mov', f'{reg}, dword ptr [ebp - 0x62c]')
            and code[i + 1][1:] == ('je', hex(code[i + 19][0]))
            and code[i + 2][1:] == ('mov', f'dword ptr {dst}, {n if n < 10 else hex(n)}')
            and code[i + 13][1] == 'lea'
            and code[i + 13][2].endswith(', ' + dst)
            and code[i + 18][1:] == ('call', '0x45de00')
            and f' & {s})' in c.lines[line]
            and c.lines[line + 2].endswith(f'= {n};')
            and 'sub_45DE00' in c.lines[line + 6],
            f'{pc:X}: icon mask and index',
        )
        found.append((pc, code[i + 18][0], line))
    return found


def writes(c, controls, record):
    """Literal bit tests only. Follow the immediate lookup's virtual +36 with a constant or a3."""
    pattern = ID + r'(item_try|accitem_apply)_(\d+)'
    groups = Counter()
    for fn in (0x454110, 0x4675E0, 0x6D57C0, 0x741900, 0x749D20):
        code = c.asm(fn)
        lines = [(n, m[0]) for n in range(c.line[fn], c.stops[fn]) if (m := re.search(pattern, c.lines[n]))]
        pe = [(i, v, key) for i, v, key in literal_lookups(c, fn) if re.fullmatch(pattern, key)]
        for (line, key), (i, v, name) in zip(lines, pe, strict=True):
            n = int(key.rsplit('_', 1)[1])
            mask = MASKS[n - 1]
            reg, src = code[i - 5][2].split(', ')
            at, op, z = code[i - 4]
            j = i + 7 + (fn == 0x741900)
            arg = code[i + 2][2]
            if fn == 0x741900:
                r = code[i + 3][2]
                require(
                    code[i + 2][1:] == ('movzx', r + ', byte ptr [ebp + 0xc]') and code[i + 3][1] == 'push',
                    'variable marker',
                )
                arg = 'a3'
            else:
                require(arg in ('0', '1') and code[i + 2][1] == 'push', f'{v:X}: flag')
            require(
                key == name
                and code[i - 5][1] == 'mov'
                and op == 'and'
                and z.startswith(reg + ', ')
                and integer(z.split(', ')[1]) == mask
                and code[i - 3][1:] == ('je', hex(code[j + 1][0]))
                and code[j - 1][1] == 'mov'
                and code[j - 1][2].endswith(' + 0x24]')
                and code[j][1:] == ('call', code[j - 1][2].split(',')[0])
                and f' & {z.split(", ")[1]})' in c.lines[line - 2]
                and c.lines[line + 1].endswith(f', {arg});'),
                f'{v:X}: literal indicator vs L{line}',
            )
            groups[fn, src, key.rsplit('_', 1)[0], arg] += 1
            record(
                'channel-writes',
                f'{fn:X}',
                line,
                n,
                mask,
                f'{at:X}',
                src,
                name,
                f'{v:X}',
                f'{code[j][0]:X}',
                arg,
                controls[name][0],
            )
    require(len(groups) == 8 and set(groups.values()) == {18}, 'eight groups of indicators')
    return groups


def csv(values):
    return ','.join(map(str, values))


def examples(record):
    rows = []
    for a, b in [
        ((4, 4), ()),
        ((4, 8), (4,)),
        ((12,), (12,)),
        ((1, 1), (1, 1)),
        ((32,), ()),
        ((3612,), (512,)),
        ((262144, 524288), (262144,)),
        ((0,), ()),
        ((2,), ()),
        ((1, 4, 8), (1,)),
        ((16, 16), (16,)),
    ]:
        x = indicators(a, b)
        for extra in (0, 1):
            record(
                'channel-tests',
                csv(a),
                csv(b),
                x.applied,
                x.trying,
                csv(x.on),
                csv(x.trial),
                csv(x.off),
                csv(x.remaining),
                extra,
                ';'.join(csv(slots(v, extra)) or '-' for v in a),
            )
        rows.append(
            row(
                csv(a),
                csv(b) or '—',
                f'{x.applied} / {x.trying}',
                csv(x.on) or '—',
                csv(x.trial) or '—',
                csv(x.remaining) or '—',
            )
        )
    return rows


def report(c, sc, record, check):
    require(
        all(
            panel_at(c, fn, pc) == PANEL
            for fn, pc in (
                (0x450760, 0x4509D5),
                (0x45F6D0, 0x45F8A6),
                (0x6C7E90, 0x6C806E),
                (0x73DAB0, 0x73DC82),
            )
        ),
        'shared item panel',
    )
    controls = panel(sc.interfaces[PANEL])
    groups = writes(c, controls, record)
    icon = []
    for n, (mask, (test, add, line)) in enumerate(zip(MASKS, icon_sites(c), strict=True), 1):
        entries = [controls[f'{ID}{tag}_{n}'] for tag in ('item', 'item_blank', 'item_try', 'accitem_apply')]
        children = [i for i, _ in entries]
        rect = entries[0][1]
        overlay = entries[1][1]
        require(
            all(r == overlay for _, r in entries[1:]) and rect.split()[:2] == overlay.split()[:2],
            f'{PANEL} {n}: position',
        )
        record(
            'channel-slots',
            n,
            mask,
            mask.bit_length() - 1,
            RANK[mask],
            int(n > 16),
            f'{test:X}',
            f'{add:X}',
            line,
            *children,
            rect,
            overlay,
        )
        icon.append(row(n, mask, RANK[mask], f'{test:X}', f'{add:X}', csv(children), rect, overlay))
    ranks = []
    for key, rank, kp, rp, insert, line in rank_table(c):
        direct = winner(key) if key >= 0 else None
        slot = MASKS.index(key) + 1 if key in MASKS else ''
        record(
            'channel-ranks',
            key,
            rank,
            int(0 <= key < 2**20),
            direct,
            RANK.get(direct),
            slot,
            f'{kp:X}',
            f'{rp:X}',
            f'{insert:X}',
            line,
        )
        ranks.append(row(key, rank, f'{kp:X}', f'{rp:X}', line, slot or '—', RANK.get(direct, '—')))
    out = [
        '# 同一個值：圖示格、套用標記、貼圖優先序',
        '',
        '[判讀](../appearance.md) · [五碼查表](wear-lists.md) · [模型分支](wardrobe.md) · [排序和合成](layers.md) · [持有格](inventory.md)',
        '',
        '## ItemShop 的十八格，不是持有物品的十五格',
        '',
        '`6D57C0` 同一支 6011，先在 `6D609B` 請求刷新角色，**後面**又循 U+28，`6D70DB` 以節點 +8 的 code 再查 `557630`。此處若失敗有訊息和離開分支，不以 BML 的 channel 補圖示。成功取臨時列 +16 到 EBP−62Ch；`6D718D/71B1` 格式化 `u%d.png`、以 kind 1 和原 code 查圖示包。',
        '',
        'L441866–442010：每個命中的 bit 都把 0 起索引加入清單。**17、18 格**的這兩個插入點另需 `11B6AE0 == 1`。`6D7A2B/4C` 把索引加 1 查 `sprite_lobby_userinfo_item_blank_%d` 及 `…item_%d`，虛表 +36 傳 0、1；`6D7B28` 查圖，後面還有 +52 和 `C46080`，`6D7BA7` 把 code 寫到畫面 `+5172+4×索引`。有後一筆同槽寫入，不能據命中數計算可見張數。',
        '',
        f'`{PANEL}` 在 `4509D5/45F8A6/6C806E/73DC82` 均有固定名載入。child 是 BML 根下 0 起號（含兩個標頭），依序是 item、blank、try、apply。後三者同 rect，item 與它們左上角相同，尺寸不同。rank 是同一個 bit **若作模型 channel** 的排序值，並非格號。',
        *table('格', 'mask', 'rank', 'AND', '插入', 'child', '圖示 rect', '其餘 rect'),
        *icon,
        '',
        '## 兩種標記與整數加法',
        '',
        '`channel-writes.tsv` 對照以下 8 組字面鍵，均逐格核對 PE 的 AND、跳過位置、查鍵及 +36 呼叫，另比 C 的遮罩、ID 和實參。這個子集不含模板迴圈。',
        *table('函式', '被測值', 'ID 前段', '+36 實參', '點數'),
        *(row(f'{fn:X}', src, key, arg, n) for (fn, src, key, arg), n in groups.items()),
        '',
        '- ItemShop L441310–441358：外觀對已先插入。另查成功、在畫面 +232 的串列找到同碼、B=3 且再查成功才以 `6D5D2C` **加**查得的 +16 到 EBP−24h。清各標記後，`11B6B18` 非零才按總值向 apply 傳 1。',
        '- L441577–441803：對畫面 +5132 的當下串列另查累加，`6D6779` 到 EBP−60h，查不到有提前離開；依此和向 try 傳 1，同一開關非零時還向 apply 傳 0。不要用兩組和重建 U+28。',
        '- MyItemShop L492596–492730 先按開關清 18 格，**迴圈內** `74A25D` 每筆歸零，B=3 且查到才加，當筆測到的各格傳 1。沒有把上筆值加到下筆。17、18 的標記測試沒有套用上表的圖示插入條件。',
        '',
        '算例只代入已通過篩選的兩串值，假定開關開、標記初始清空且無中途離開。最後一欄指先傳 1 且未再傳 0 的格，不代表畫面實況。`channel-tests.tsv` 的 iconSlots 另按**單筆**給出圖示候選；分號分筆、短線無格。',
        *table('apply 輸入', 'try 輸入', '兩個和', 'apply 傳 1', 'try 傳 1、apply 傳 0', '剩餘'),
        *examples(record),
        '',
        '## 908530 初始化了幾個鍵，90DBA0 又比較哪些？',
        '',
        '每對以 PE 兩個棧常數及 C 的連續兩行交叉讀取；rank 先寫，key 後寫。`90DBA0` L692045–692083 由 −1 鍵開始，兩側各掃 21 次：0 之後是 1、2、4…524288。零鍵只給值為零的列；其他鍵要 `(key & value) == key`。按對應 rank 的**最大值**選鍵，最後是有號小於。複合值不是把 rank 相加，也不是比數值大小。',
        *table('鍵', 'rank', '鍵 VA', 'rank VA', 'C 起行', 'UI 格', '單獨作 channel 得 rank'),
        *ranks,
        '',
        '−1 是初值／不合的鍵，不是把所有位元都打開的輸入。1048576、2097152 雖進表，這個比較器並未掃到；若只有這些 bit，結果仍是 −1。2 的 rank 是 0，數值 0 的 rank 反而是 1。12 同時含 4、8，圖示可列第 3、4 格，排序只看 rank 12。這是兩段程式的對照，不表明本機表和 BML 一定給同一個值。',
    ]
    publish('channels.md', out, check)
