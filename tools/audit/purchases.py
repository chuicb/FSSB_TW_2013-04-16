"""Trace ItemPopup's local data, amount columns and terms. Not a price list or a transaction model."""

from itertools import product
from typing import NamedTuple

import receipts
import shop_fields
import wire
from client import BASE, instructions, publish, require, row, table
from dispatch import factory
from ui_calls import literal_lookups, panel_at

TABLES = {
    **shop_fields.TABLES,
    **receipts.TABLES,
    'offer-reads': 'factory command function index pc Cline bytes loop region',
    'price-tests': 'item baseType base extraType first second totalCash totalPoint totalTrophy formattedAmount formattedKey',
}
POPUP, INIT, SUM = 0x6B5DB0, 0x6B6AC0, 0x6C0EE0
EXEMPT = (3001301, 3001401, 3001411)
# Physical order in 17:0. p base records, m groups. An extra group has
# rows, each row has choices, each choice has zero or more leaf records.
REGIONS = {
    'head': (4, 4),
    'item': (4, 1, 4, 4, 4, 4, 4, 4),
    'base': (4,) * 5,
    'option': (4,),
    'groups': (1,),
    'pair': (1, 4, 4),
    'group': (1, 4),
    'row': (4, 4, 2),
    'choice': (2, 4),
    'leaf': (4, 2, 2, 2, 4),
}


def length(kind, p, option, groups=()):
    """Small, nonnegative count examples only. groups[g][row][choice] = leaf count."""
    if kind not in (2, 3, 8):
        return 8
    require(p >= 0, 'offer count')
    total = 41 + 20 * p
    if option in (-1, 3) or 4100 <= option <= 4200:
        return total
    require(len(groups) <= 255, 'group byte')
    total += 1 + 9 * p * len(groups)
    for group in groups:
        total += 5
        for choices in group:
            require(len(choices) <= 32767, 'signed choice count')
            total += 10
            for q in choices:
                require(q >= 0, 'leaf count')
                total += 6 + 14 * q
    return total


def local_offer(c, record):
    name = factory(c)[17]
    require(
        name == 'CInterfaceLayer_ItemPopup'
        and c.u32(c.vt[name] + 160) == 0x6B52A0
        and c.u32(c.vt[name] + 164) == INIT,
        'UI 17',
    )
    require(c.u32(0x6B5354 + 4 * c.pe[0x6B5374 - BASE]) == 0x6B52CA, 'ItemPopup command 0')
    instructions(
        c,
        {
            0x6B52BC: 'movzx edx, byte ptr [ecx + 0x6b5374]',
            0x6B52C3: 'jmp dword ptr [edx*4 + 0x6b5354]',
            0x6B52D6: 'call 0x6b5db0',
            0x6B5E09: 'add ecx, 0x6a8',
            0x6B5E2D: 'add ecx, 0x6a0',
            0x6B5E45: 'mov dword ptr [ebp - 0x38], 4',
            0x6B5E4C: 'push 0',
            0x6B5E58: 'call 0x6bca00',
            0x6BCA0D: 'mov dword ptr [eax + 0xbc], ecx',
            0x6BCA19: 'mov byte ptr [edx + 0x6a5], al',
            0x6B5E63: 'cmp dword ptr [ecx + 0x6a8], 2',
            0x6B5E72: 'cmp dword ptr [edx + 0x6a8], 3',
            0x6B5E81: 'cmp dword ptr [eax + 0x6a8], 8',
            0x6B5E88: 'jne 0x6b65f8',
            0x6B5E9A: 'add edx, 0x220',
            0x6B5FD7: 'call 0x5e9bf0',
            0x6B5FF6: 'call 0x5e9f10',
            0x6B6034: 'add edx, 0x250',
            0x6B6073: 'cmp eax, dword ptr [edx + 0x250]',
            0x6B6079: 'jge 0x6b6133',
            0x6B6085: 'lea edx, [ebp - 0x160]',
            0x6B60C1: 'lea edx, [ebp - 0x158]',
            0x6B6115: 'lea ecx, [ebp - 0x160]',
            0x6B6129: 'call 0x6c0130',
            0x6C014E: 'add ecx, 0x264',
            0x6C0154: 'call 0x6c3f00',
            0x6C015B: 'mov dword ptr [eax], edx',
            0x6C0166: 'mov dword ptr [eax + 8], edx',
            0x6C0172: 'mov dword ptr [eax + 0x10], edx',
            0x6B613F: 'add ecx, 0x260',
            0x6B615D: 'cmp dword ptr [eax + 0x260], -1',
            0x6B6164: 'je 0x6b6199',
            0x6B616C: 'cmp dword ptr [ecx + 0x260], 3',
            0x6B6173: 'je 0x6b6199',
            0x6B617B: 'cmp dword ptr [edx + 0x260], 0x1004',
            0x6B6185: 'jl 0x6b619e',
            0x6B618D: 'cmp dword ptr [eax + 0x260], 0x1068',
            0x6B6197: 'jg 0x6b619e',
            0x6B6199: 'jmp 0x6b65f8',
            0x6B61EA: 'cmp eax, dword ptr [edx + 0x250]',
            0x6B6211: 'movzx edx, byte ptr [ebp - 0x161]',
            0x6B62A1: 'imul edx, edx, 0x14c',
            0x6B62AD: 'lea ecx, [eax + edx + 0x274]',
            0x6B62B4: 'call 0x6c3b20',
            0x6B62C8: 'add ecx, 0x274',
            0x6B62CE: 'call 0x6c3b20',
            0x6C3BA4: 'add eax, 8',
            0x6C3BE7: 'add ecx, 8',
            0x6B62F8: 'movzx eax, byte ptr [ebp - 0x161]',
            0x6B633B: 'mov byte ptr [ebp - 0x181], 1',
            0x6B6352: 'mov byte ptr [eax + 0x6a4], dl',
            0x6B63C4: 'cmp eax, dword ptr [edx + ecx + 0x284]',
            0x6B64B5: 'movsx edx, word ptr [eax + ecx*2 + 0x14]',
            0x6B64C0: 'jge 0x6b65ee',
            0x6B64CC: 'lea ecx, [ebp - 0x192]',
            0x6B6520: 'cmp ecx, dword ptr [ebp - 0x40]',
            0x6B652F: 'lea eax, [ebp - 0x19c]',
            0x6B65C4: 'lea eax, [ebp - 0x19c]',
            0x6B65DF: 'call 0x6c0180',
            0x6C019F: 'sub edx, 1',
            0x6C01A2: 'imul edx, edx, 0x14c',
            0x6C01AB: 'lea ecx, [eax + edx + 0x274]',
            0x6C01B5: 'shl edx, 4',
            0x6C01B8: 'lea ecx, [ecx + edx + 0x8c]',
            0x6C01BF: 'call 0x6c3c30',
            0x6C01CE: 'mov ecx, dword ptr [esi + 8]',
            0x6C01D1: 'mov dword ptr [eax + 8], ecx',
        },
    )
    reads = wire.reads(c, POPUP, 1)
    plan = [(k, w) for k, widths in REGIONS.items() for w in widths]
    for i, ((k, width), (line, w), (pc, hint)) in enumerate(
        zip(plan, shop_fields.source_steps(c, POPUP), reads, strict=True)
    ):
        loop = k not in ('head', 'item', 'option', 'groups')
        require(w == width and hint == ('↻' if loop else '') + str(w), f'17:0 L{line}')
        record('offer-reads', 17, 0, f'{POPUP:X}', i, f'{pc:X}', line, w, int(loop), k)

    # An independent expansion of the worked example in the report. Check
    # physical order as well as total width, including the second empty row.
    edges = shop_fields.copy_edges(c.asm(POPUP), [pc for pc, _ in reads])
    regions = 'head item base base option groups pair pair group row choice leaf choice leaf leaf row'
    path = [i for group in regions.split() for i, (k, _) in enumerate(plan) if k == group]
    shop_fields.check_order(edges, path)
    size = sum(plan[i][1] for i in path)
    require(set(path) == set(range(len(plan))) and size == length(2, 2, 5, (((1, 2), ()),)), 'offer example')
    return size


class Amounts(NamedTuple):
    cash: int
    point: int
    trophy: int
    formatted: int | None
    key: str | None


def quote(code, base_type, base, extra_type, pair):
    """One invocation from zeroed accumulators; None denotes an absent selection."""
    totals = [0, 0, 0]
    if base_type in (0, 1, 2):
        totals[base_type] += base
    if code in EXEMPT or extra_type not in (0, 1):
        return Amounts(*totals, None, None)
    value = pair[extra_type]
    if value != -1:
        totals[extra_type] += value
    return Amounts(*totals, value, ('T_INFO_DATA_010', 'T_INFO_DATA_011')[extra_type])


def verify_totals(c):
    instructions(
        c,
        {
            0x6BA7E1: 'cmp dword ptr [edx + 0x250], 1',
            0x6BA7F0: 'mov dword ptr [eax + 0x254], 0',
            0x6BA802: 'call 0xc5c150',
            0x6BA80D: 'mov dword ptr [ecx + 0x254], eax',
            0x6BA837: 'mov dword ptr [edx + ecx + 0x2a0], eax',
            0x6BA862: 'mov dword ptr [ecx + edx + 0x2a4], eax',
            0x6BA86F: 'mov dword ptr [edx + 0x218], 0',
            0x6BA87F: 'mov dword ptr [eax + 0x214], 0',
            0x6BA88F: 'mov dword ptr [ecx + 0x21c], 0',
            0x6BA8A3: 'call 0x6c0ee0',
            0x6C0EFF: 'cmp dword ptr [eax + 0xbc], 0xa',
            0x6C0F06: 'jne 0x6c0f0d',
            0x6C0F08: 'jmp 0x6c14e2',
            0x6C0FE2: 'add edx, 0x254',
            0x6C0FF6: 'add ecx, 0x264',
            0x6C0FFC: 'call 0x6c4110',
            0x6C1029: 'je 0x6c10dc',
            0x6C1047: 'call 0x6c3f00',
            0x6C1058: 'mov edx, dword ptr [ecx]',
            0x6C1066: 'mov ecx, dword ptr [eax + 8]',
            0x6C106C: 'cmp dword ptr [ebp - 0x1bc], 0',
            0x6C1081: 'add eax, dword ptr [ebp - 4]',
            0x6C108A: 'mov dword ptr [ecx + 0x218], eax',
            0x6C1092: 'cmp dword ptr [ebp - 0x1bc], 1',
            0x6C10A7: 'add eax, dword ptr [ebp - 4]',
            0x6C10B0: 'mov dword ptr [ecx + 0x214], eax',
            0x6C10B8: 'cmp dword ptr [ebp - 0x1bc], 2',
            0x6C10CD: 'add eax, dword ptr [ebp - 4]',
            0x6C10D6: 'mov dword ptr [ecx + 0x21c], eax',
            0x6C1192: 'je 0x6c13ce',
            0x6C11B1: 'lea ecx, [eax + edx + 0x2a0]',
            0x6C11D2: 'lea ecx, [ecx + eax + 0x300]',
            0x6C11D9: 'call 0x6c3c30',
            0x6C1206: 'je 0x6c122c',
            0x6C1218: 'je 0x6c122c',
            0x6C122A: 'jne 0x6c1245',
            0x6C1240: 'jmp 0x6c13ce',
            0x6C124B: 'movsx eax, word ptr [edx + 0xa]',
            0x6C1251: 'jne 0x6c1300',
            0x6C1264: 'imul edx, edx, 0x14c',
            0x6C1270: 'mov ecx, dword ptr [eax + 0x254]',
            0x6C127C: 'mov edx, dword ptr [eax + edx + 0x274]',
            0x6C1283: 'mov eax, dword ptr [edx + ecx*8]',
            0x6C128C: 'cmp dword ptr [ebp - 0x14c], -1',
            0x6C1293: 'je 0x6c12b3',
            0x6C12AD: 'mov dword ptr [eax + 0x218], edx',
            0x6C12B9: 'push ecx',
            0x6C1306: 'movsx edx, word ptr [ecx + 0xa]',
            0x6C130A: 'cmp edx, 1',
            0x6C130D: 'jne 0x6c13ba',
            0x6C1338: 'mov ecx, dword ptr [edx + ecx + 0x274]',
            0x6C133F: 'mov edx, dword ptr [ecx + eax*8 + 4]',
            0x6C1349: 'cmp dword ptr [ebp - 0x14c], -1',
            0x6C1350: 'je 0x6c1370',
            0x6C136A: 'mov dword ptr [edx + 0x214], ecx',
            0x6C1376: 'push eax',
            0x6C13E7: 'call 0xc440e0',
            0x6C1428: 'mov eax, dword ptr [edx + 0x218]',
            0x6C1440: 'lea edx, [ebp - 0x70]',
            0x6C148E: 'lea eax, [ebp - 0x70]',
            0x6C1452: 'mov ecx, dword ptr [eax + 0x214]',
            0x6C145E: 'lea edx, [ebp - 0xd8]',
            0x6C14A9: 'lea ecx, [ebp - 0xd8]',
            0x6C1473: 'mov ecx, dword ptr [eax + 0x21c]',
            0x6C147F: 'lea edx, [ebp - 0x148]',
            0x6C14D0: 'lea edx, [ebp - 0x148]',
        },
    )
    for pc, reg, item in zip((0x6C11FC, 0x6C120E, 0x6C1220), ('ecx', 'edx', 'eax'), EXEMPT, strict=True):
        require(shop_fields.at(c, pc, 'cmp') == f'dword ptr [{reg} + 0x220], {item:#x}', f'special item {item}')


def amount_panel(c, sc):
    instructions(
        c,
        {
            0x6B6B98: 'mov eax, dword ptr [edx + 0xbc]',
            0x6B6BAA: 'sub ecx, 1',
            0x6B6BB3: 'cmp dword ptr [ebp - 0x106c], 0xd',
            0x6B6BC6: 'jmp dword ptr [edx*4 + 0x6bc738]',
            0x6B890A: 'cmp dword ptr [edx + 0xbc], 1',
            0x6B8919: 'cmp dword ptr [eax + 0xbc], 4',
            0x6B8928: 'cmp dword ptr [ecx + 0xbc], 6',
            0x6B892F: 'jne 0x6baa80',
            0x6BA8C2: 'mov eax, dword ptr [edx + 0x5c]',
            0x6BA8D3: 'call 0x61e0f0',
            0x61E0FA: 'add eax, 0x588',
            0x6BA8F8: 'mov eax, dword ptr [edx + 0x5c]',
            0x6BA8FF: 'call 0x654b40',
            0x654B4A: 'add eax, 0xfd8',
            0x6BA92F: 'mov eax, dword ptr [edx + 0x9c0]',
            0x6BA96F: 'mov eax, dword ptr [edx + 0x9c4]',
            0x6BA9A7: 'je 0x6ba9d3',
            0x6BA9B8: 'mov eax, dword ptr [edx + 0xd8]',
        },
    )
    require(
        [i + 1 for i in range(14) if c.u32(0x6BC738 + 4 * i) == 0x6B6BCD] == [1, 2, 4, 6], 'single item switch'
    )
    panel = panel_at(c, INIT, 0x6B6C6F)
    require(panel == 'ui_pop_itembuy/ui_pop_itembuy_single.bml', 'single item')
    root = sc.interfaces[panel]
    names = {pc: key for fn in (INIT, SUM) for _, pc, key in literal_lookups(c, fn)}
    rows = []
    for i, (field, source, lookup, setter, total, other, output) in enumerate(
        (
            ('SP', 3916, 0x6BA955, 0x6BA985, 536, 0x6C149D, 0x6C14A4),
            ('BP', 3912, 0x6BA915, 0x6BA945, 532, 0x6C14BB, 0x6C14C2),
            ('獎盃', 4272, 0x6BA995, 0x6BA9CE, 540, 0x6C0F89, 0x6C14DD),
        )
    ):
        a, b = root[7 + i], root[10 + i]
        x, y, w, h = map(int, a.findtext('target/rect').split())
        u, v, _, _ = map(int, b.findtext('target/rect').split())
        require(
            x == u
            and v - y == 30
            and w > 0
            and h > 0
            and names[lookup] == a.findtext('id')
            and names[other] == b.findtext('id'),
            f'{field} align',
        )
        instructions(c, {setter: 'call 0xc440e0', output: 'call 0xc440e0'})
        rows.append(
            row(
                x,
                field,
                source,
                f'#{7 + i} {names[lookup]}',
                f'{setter:X}',
                total,
                f'#{10 + i} {names[other]}',
                f'{output:X}',
            )
        )
    require(names[0x6C13E0] == root[16].findtext('id') == 'text_item_statprice', 'extra label')
    return rows


def projections(c, sc, record):
    verify_totals(c)
    keys = shop_fields.labels(c, sc, record, [('17 額外 0', 0x6C12C5, 432331), ('17 額外 1', 0x6C1382, 432351)])
    text = {key: value for _, _, key, _, value in keys}
    # The full catalog is not unique by ItemCode. Require one source row
    # for each example instead of letting the last spelling silently win.
    items = {}
    for i, r in enumerate(sc.txt['itemshop.txt'], 2):
        code = int(r[0])
        if code in (*EXEMPT, 2112991):
            require(code not in items, f'ItemShop duplicate {code}')
            items[code] = i, r[2]
    require(items.keys() == {*EXEMPT, 2112991}, 'ItemShop examples')
    names = '、'.join(f'{code}「{items[code][1]}」L{items[code][0]}' for code in EXEMPT)
    examples = []
    for code, base, extra in product((2112991, *EXEMPT), (0, 1, 2), (None, 0, 1)):
        for pair in ((7, 12), (-1, -1)):
            out = quote(code, base, 100, extra, pair)
            record('price-tests', code, base, 100, extra, *pair, *out)
            if (code, base, extra, pair[0]) in {
                (2112991, 0, 0, 7),
                (2112991, 0, 1, 7),
                (2112991, 2, 0, -1),
                (3001401, 0, 1, 7),
            }:
                examples.append(
                    row(
                        code,
                        base,
                        extra,
                        pair,
                        *out[:3],
                        (text[out.key] % out.formatted).strip() if out.key else '—',
                    )
                )
    return names, examples


def report(c, sc, routes, record, check):
    length_example = local_offer(c, record)
    panel = amount_panel(c, sc)
    names, examples = projections(c, sc, record)
    publish(
        'purchases.md',
        [
            '# 物品單買：三欄金額、選項和結果提示',
            '',
            '[判讀](../economy.md) · [大廳帳面](balances.md) · [目錄與持有](inventory.md) · [技能店](skill-bag.md) · [主線收點](primary-receive.md)',
            '',
            '## 不要按英文 id 認貨幣',
            '',
            '17.ItemPopup v41 `6B6AC0` 以畫面 +188 減一查 `6BC738`。值 1、2、4、6 同到 `6B6C6F` 載 `ui_pop_itembuy/ui_pop_itembuy_single.bml`，但 L429377 的這支只留 1、4、6。對照 L430012–430030：上排 y=421 取現值，下排 y=451 填總額，同一欄的兩個控制項 x 一樣。`info` 是系統 v23 回傳，`P` 是彈窗本身。',
            *table('x', '對照', 'info+', '上排', '寫字', 'P+', '下排', '寫字'),
            *panel,
            '',
            '左欄叫 **mycoin / total_cash**，對到大廳 SP（點數）；中欄叫 **mypoint / total_point**，反而對到 BP（遊戲貨幣）。不只看座標，另可用下方兩個選項文案核對。不同版型不套這張表。',
            '',
            '## 17:0 是本機命令，不是 6070',
            '',
            '`6B52D6 → 6B5DB0` L428144–428267：`offer-reads.tsv` 為 32 個實體複製點。前兩個 DWORD 到 P+1704、1696；`6BCA00(4,0)` 寫 P+188、1701。**第一欄**為 2、3、8 才續讀，與畫面值 4 不同。以下數目均為小的非負代入值。',
            '',
            '1. 物品碼到 P+544，另有 1 B、五個 DWORD、p 到 +592。接著 p 次各 5 個 DWORD，`6C0130` 以序號查 P+612，存 20 B。再取一個 DWORD 到 +608，至此 `41+20p` B。+608 為 −1、3 或 4100…4200（含）時停在這裡。',
            '2. 其餘再取一個 byte m。先按 p 再按 m，各讀一個 byte g 和一對 DWORD：`9pm` B。`6C3B20` 對 `P+628+332s` 的容器加一對；g=0 時 s=0，否則 s=g−1。',
            '3. 再按 m 組各取 `1+4`，這次 g 為 0 先改為 1，s=g−1 寫 P+1700。每列 `4,4,2`，末欄作有號選項數；每選項 `2,4(q)`，再 q 次 `4,2,2,2,4`。L428243 的 word 在 EBP−192h，與稍後 `6C0180` 取得的 EBP−19Ch 相差 10 B；幫手把 12 B 存入以 `P+768+332s+16×列` 查到的位置，**不是**把末筆 14 B 整段當價格。',
            f'   例 p=2、m=1、有兩列，第一列兩選項 q=1、2，第二列沒有選項：`81+1+18+5+20+12+42 = {length_example}` B。這是本機資料展開，不是一次網路傳輸。',
            '',
            '## 從清零到選項顯示',
            '',
            '- P+592 為 1 時索引 P+596 設 0，否則有取 `C5C150` 的路徑。`6BA86F…6BA8A3` 清三欄再叫 `6C0EE0`；清零在呼叫前，不是加法函式保證。L432270–432308 在 P+188 **不等於 10** 時才取 P+612 的選中記錄。命中時以 +0 的型別 0、1、2，分別把 +8 加到 P+536、532、540。',
            '- L432309–432361：另取 `P+768+332s` 及 `P+672+332s` 的選項。命中且物品碼未排除時，看回傳記錄 +10 的有號 word。0 取索引對的前值加到 +536，`T_INFO_DATA_010` L252；1 取後值加到 +532，`T_INFO_DATA_011` L253。若選中的金額為 **−1**，只跳過加法，仍有用 −1 格式化到 #16 `text_item_statprice` 的路徑。',
            f'- 比較 P+544 的三個排除碼，按 `ItemShop.txt` 原列為 {names}。只跳過這段選項金額，不是免付基本金額。',
            '',
            '`price-tests.tsv` 的數字是**算例**，不是商品售價或能選到的組合。假設基本金額 100、指標與索引有效，從清零開始。#16 的文字示例略去末尾空格，`shop-labels.tsv` 仍保留原值。',
            *table('代入碼', '基本型', '額外型', '代入對', '左', '中', '右', '#16 文字'),
            *examples,
            *receipts.summary(c, sc, routes, record),
        ],
        check,
    )
