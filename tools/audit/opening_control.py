"""Separate 1017's pre-queue turn, the animation ending and the three sources of 1244."""

from itertools import product

from client import instructions, require, row, table
from creation_ui import witnesses
from lobby_ui import sends
from opening_probe import direct, document, slot, string

TABLES = {
    'opening-control-calls': 'target caller callVA',
    'opening-control': 'opcode layout4760 armed840 prev948 prev952 currentTeam nextTeam value356 compareWith changed new948 new952',
    'opening-1244': 'state entry path line testFlag testBall ownerCheck kindCheck callPrimary call1244 clear1347',
    'opening-award': 'mode4740 flag6A6C ball1347 involves5813C0 kind1384 clear1347 callPair primary7029 peer1244',
}
# Representative paths that reach the common test. The three functions have different earlier gates.
PATHS = (
    (
        23,
        0x4E1AF0,
        'v14，子碼非 9，a4 非 0、−1',
        207004,
        0x4E2325,
        0x4E233E,
        0x4E2353,
        0x4E2365,
        0x4E237A,
        0x4E23AA,
        0x4E23BB,
    ),
    (
        16,
        0x50F9F0,
        'AnimEnd，+1748≠0，球 +1304=0',
        225502,
        0x50FCA9,
        0x50FCC2,
        0x50FCD7,
        0x50FCE9,
        0x50FCFE,
        0x50FD2E,
        0x50FD3F,
    ),
    (
        18,
        0x512230,
        'v14，a4≠0，球 +1347≠0',
        226722,
        0x512567,
        0x512580,
        0x512595,
        0x5125A7,
        0x5125BC,
        0x5125EC,
        0x5125FD,
    ),
)
CALLS = {
    0xA2C280: tuple(p[8] for p in PATHS),
    0xA15380: tuple(p[9] for p in PATHS),
    0x50F9F0: (0x52F5D4,),
    0x5119D0: (0x52F629,),
}


def change(op, layout, armed, prev, remembered, holder, team):
    """Assume the new player resolves. None means no comparison / no write in the inspected block."""
    if armed or not layout:
        return None, None, None, None, None
    basis = None
    changed = False
    new = remembered
    if holder is not None:
        basis = 'L+952' if prev == 1017 else 'B+1284'
        changed = (remembered if prev == 1017 else holder) != team
        if op != 1017:
            new = team
    elif remembered == -1 and op != 1017:
        new = team
        changed = True
    return 'C+1808', basis, int(changed), op, new


def award(mode, enabled, ball, allowed, kind):
    clear = int(bool(enabled and ball))
    pair = int(bool(clear and allowed and kind == 1))
    return clear, pair, int(bool(pair and mode in (0, 16, 128))), pair


def verify(c, rx, tx):
    slot(c, 'Game', 14, 0xA179A0)
    require(
        [(k, f, s) for n, k, f, s in rx if n == 1244] == [('Host', 0xA4C900, 'b,b')]
        and {(f, d, s) for n, f, _, d, s in tx if n == 1244}
        == {(0xA15380, '→H', 'b,b'), (0xA4C900, '僅建構', '—')},
        '1244 shapes',
    )
    sends(c, {0xA2C334: (7029, 0)})
    require(string(c, 0x52F391) == 'AnimEnd', 'event')
    for mask, tab, arms in (
        (0x534774, 0x5346F4, {16: 0x52F5CE, 17: 0x52F623}),
        (0xA19D94, 0xA19D04, {17: 0xA18A5A, 18: 0xA18B67, 23: 0xA18541}),
    ):
        for i, target in arms.items():
            require(c.u32(tab + 4 * (c.u32(mask + i - 1) & 255)) == target, f'character state {i}')
    require(c.u32(0x1082624 + 4 * 108) == 0x4DB330, 'v108')
    instructions(
        c,
        {
            0xA25DCC: 'call 0xa1ea60',
            0xA25DD7: 'cmp dword ptr [eax + 0x458], 0',
            0xA25DDE: 'je 0xa25dfd',
            0xA25DE0: 'push 0x3f9',
            0xA25DEB: 'mov edx, dword ptr [ecx + 0x400]',
            0xA25DF8: 'call 0xa17310',
            0xA25E03: 'add eax, 0x400',
            0xA25E12: 'call 0x549600',
            0xA17344: 'movzx eax, byte ptr [edx + 0x348]',
            0xA1734D: 'je 0xa17354',
            0xA1734F: 'jmp 0xa178b2',
            0xA17373: 'mov edx, dword ptr [ecx + 0x1298]',
            0xA1737C: 'cmp dword ptr [ebp - 0x38], 0',
            0xA17380: 'jne 0xa173bb',
            0xA17382: 'cmp dword ptr [ebp + 0xc], -1',
            0xA17392: 'je 0xa173b6',
            0xA173B1: 'call 0x578400',
            0xA173E9: 'call 0x57b2b0',
            0xA173F1: 'cmp dword ptr [ebp - 0x24], 0',
            0xA173FA: 'call 0x5807f0',
            0xA1741D: 'add ecx, 0x710',
            0xA1743D: 'mov ecx, dword ptr [eax + 0x504]',
            0xA17447: 'call 0x57b2b0',
            0xA17494: 'add ecx, 0x164',
            0xA1749D: 'mov dword ptr [ecx], edx',
            0xA174A2: 'mov dword ptr [ecx + 4], eax',
            0xA174A8: 'mov dword ptr [ecx + 8], edx',
            0xA174AF: 'cmp dword ptr [ebp - 0x10], 0',
            0xA174B3: 'je 0xa174ef',
            0xA174B8: 'cmp dword ptr [eax + 0x3b4], 0x3f9',
            0xA174C2: 'jne 0xa174db',
            0xA174CA: 'mov eax, dword ptr [ecx + 0x3b8]',
            0xA174D0: 'cmp eax, dword ptr [edx + 0x20]',
            0xA174E4: 'cmp eax, dword ptr [edx + 0x20]',
            0xA174F2: 'cmp dword ptr [ecx + 0x3b8], -1',
            0xA174F9: 'jne 0xa17517',
            0xA174FB: 'cmp dword ptr [ebp + 0xc], 0x3f9',
            0xA17502: 'je 0xa17517',
            0xA1750D: 'mov dword ptr [edx + 0x3b8], ecx',
            0xA17517: 'cmp dword ptr [ebp + 0xc], 0x3f9',
            0xA1751E: 'je 0xa17535',
            0xA17520: 'cmp dword ptr [ebp - 0x10], 0',
            0xA17524: 'je 0xa17535',
            0xA1752F: 'mov dword ptr [edx + 0x3b8], ecx',
            0xA1753B: 'mov dword ptr [edx + 0x3b4], eax',
            0x52F391: 'push 0x107f5d4',
            0x52F3D1: 'cmp eax, dword ptr [edx]',
            0x52F3DB: 'je 0x52f425',
            0x52F513: 'mov eax, dword ptr [edx + 0x5dc]',
            0x52F525: 'sub ecx, 1',
            0x52F52E: 'cmp dword ptr [ebp - 0x6578], 0x36',
            0x52F541: 'movzx eax, byte ptr [edx + 0x534774]',
            0x52F548: 'jmp dword ptr [eax*4 + 0x5346f4]',
            0x52F5D4: 'call 0x50f9f0',
            0x52F629: 'call 0x5119d0',
            0x5119EC: 'mov eax, dword ptr [edx + 0x14c]',
            0x5119F2: 'call eax',
            0x5119F9: 'je 0x511a56',
            0x511A0F: 'mov edx, dword ptr [eax + 0x13c]',
            0x511A15: 'call edx',
            0x511A17: 'push 0x19',
            0x511A19: 'push 2',
            0x511A29: 'add ecx, 0x4bc',
            0x511A4C: 'mov edx, dword ptr [eax + 0x1b0]',
            0x511A52: 'call edx',
            0x511A56: 'push 0x13',
            0x511A58: 'push 1',
            0x511A5D: 'call 0x52cf00',
            0x511A6C: 'mov eax, dword ptr [edx + 0x18c]',
            0x511A72: 'call eax',
        },
    )
    instructions(
        c,
        {
            0xA17DC4: 'mov edx, dword ptr [eax + 0x50]',
            0xA17DD3: 'sub eax, 1',
            0xA17DEF: 'movzx edx, byte ptr [ecx + 0xa19d94]',
            0xA17DF6: 'jmp dword ptr [edx*4 + 0xa19d04]',
            0xA18558: 'mov dl, byte ptr [ecx + 0x54]',
            0xA18561: 'cmp byte ptr [ebp - 0x2598], 9',
            0xA185BD: 'push -1',
            0xA185DD: 'call 0x4e1af0',
            0xA1864F: 'mov edx, dword ptr [ecx + 0x58]',
            0xA18671: 'call 0x4e1af0',
            0xA18C42: 'call 0x512230',
            0x4E1B14: 'cmp dword ptr [ebp + 0x10], -1',
            0x4E1B27: 'mov ecx, dword ptr [eax + 0x6e4]',
            0x4E1B2D: 'mov dword ptr [ebp + 0x10], ecx',
            0x4E1B8F: 'mov dword ptr [edx + 0x6e4], eax',
            0x4E1BB6: 'cmp edx, 9',
            0x4E1BB9: 'jne 0x4e1ca6',
            0x4E1CA1: 'jmp 0x4e26fc',
            0x4E1CA6: 'cmp dword ptr [ebp + 0x10], 0',
            0x4E1CAA: 'je 0x4e265e',
            0x4E2325: 'cmp dword ptr [0x11b6a6c], 0',
            0x4E232C: 'je 0x4e23c2',
            0x4E233E: 'movzx edx, byte ptr [ecx + 0x543]',
            0x4E2347: 'je 0x4e23c2',
            0x4E2353: 'call 0x5813c0',
            0x4E235D: 'je 0x4e23af',
            0x4E2365: 'cmp dword ptr [edx + 0x568], 1',
            0x4E236C: 'jne 0x4e23af',
            0x4E237A: 'call 0xa2c280',
            0x4E2385: 'mov edx, dword ptr [ecx + 0x4e8]',
            0x4E238B: 'mov eax, dword ptr [edx + 0x20]',
            0x4E2395: 'mov edx, dword ptr [ecx + 0x4e8]',
            0x4E23AA: 'call 0xa15380',
            0x4E23BB: 'mov byte ptr [eax + 0x543], 0',
            0x50FA43: 'cmp dword ptr [ecx + 0x6d4], 0',
            0x50FA4A: 'je 0x50fd48',
            0x50FA5C: 'cmp dword ptr [eax + 0x518], 0',
            0x50FA63: 'je 0x50fca9',
            0x50FCA9: 'cmp dword ptr [0x11b6a6c], 0',
            0x50FCB0: 'je 0x50fd46',
            0x50FCC2: 'movzx edx, byte ptr [ecx + 0x543]',
            0x50FCCB: 'je 0x50fd46',
            0x50FCD7: 'call 0x5813c0',
            0x50FCE1: 'je 0x50fd33',
            0x50FCE9: 'cmp dword ptr [edx + 0x568], 1',
            0x50FCF0: 'jne 0x50fd33',
            0x50FCFE: 'call 0xa2c280',
            0x50FD09: 'mov edx, dword ptr [ecx + 0x4e8]',
            0x50FD0F: 'mov eax, dword ptr [edx + 0x20]',
            0x50FD19: 'mov edx, dword ptr [ecx + 0x4e8]',
            0x50FD2E: 'call 0xa15380',
            0x50FD3F: 'mov byte ptr [eax + 0x543], 0',
            0x51233B: 'cmp dword ptr [ebp + 0x10], 0',
            0x51233F: 'je 0x5127f7',
            0x512418: 'movzx eax, byte ptr [edx + 0x543]',
            0x512421: 'jne 0x512567',
            0x512567: 'cmp dword ptr [0x11b6a6c], 0',
            0x51256E: 'je 0x512604',
            0x512580: 'movzx edx, byte ptr [ecx + 0x543]',
            0x512589: 'je 0x512604',
            0x512595: 'call 0x5813c0',
            0x51259F: 'je 0x5125f1',
            0x5125A7: 'cmp dword ptr [edx + 0x568], 1',
            0x5125AE: 'jne 0x5125f1',
            0x5125BC: 'call 0xa2c280',
            0x5125C7: 'mov edx, dword ptr [ecx + 0x4e8]',
            0x5125CD: 'mov eax, dword ptr [edx + 0x20]',
            0x5125D7: 'mov edx, dword ptr [ecx + 0x4e8]',
            0x5125EC: 'call 0xa15380',
            0x5125FD: 'mov byte ptr [eax + 0x543], 0',
            0xA2C2D4: 'cmp dword ptr [edx + 0xc], 0',
            0xA2C2D8: 'je 0xa2c2f1',
            0xA2C2DD: 'cmp dword ptr [eax + 0xc], 0x10',
            0xA2C2E1: 'je 0xa2c2f1',
            0xA2C2E6: 'cmp dword ptr [ecx + 0xc], 0x80',
            0xA2C2ED: 'je 0xa2c2f1',
            0xA2C2EF: 'jmp 0xa2c368',
            0xA2C32F: 'push 0x1b75',
            0xA2C334: 'call 0xc6e600',
            0xA2C360: 'call 0xc6e650',
            0xA153B5: 'push 0x4dc',
            0xA153CC: 'movzx eax, byte ptr [ebp + 8]',
            0xA153D7: 'call 0xc6f680',
            0xA153DC: 'movzx ecx, byte ptr [ebp + 0xc]',
            0xA153E7: 'call 0xc6f680',
            0xA153FB: 'call 0xa1a8d0',
            0xA4C956: 'call 0xc6f0e0',
            0xA4C965: 'call 0xc6f0e0',
            0xA4C96A: 'movzx edx, byte ptr [ebp - 0x401e]',
            0xA4C977: 'mov dword ptr [eax + 0x100], edx',
            0xA45BBB: 'mov dword ptr [eax + 0x100], 0',
        },
    )
    witnesses(
        c,
        {
            825369: 'A1EA60',
            825379: 'v33[278]',
            825380: '1017',
            818714: '840',
            818716: '4760',
            818720: 'a2',
            818723: '5807F0',
            818727: '1808',
            818730: '1284',
            818736: '356',
            818742: '948',
            818743: '952',
            818745: '32',
            818747: 'a3 != 1017',
            818749: '952',
            818752: 'a3 != 1017',
            818753: '952',
            818754: '948',
            239695: 'AnimEnd',
            239698: 'if ( v349 == *v151 )',
            239744: '1500',
            239763: '50F9F0',
            239766: '5119D0',
            226420: '332',
            226422: '316',
            226423: '432',
            226431: '25',
            226435: '52CF00',
            226436: '396',
            819499: '0x17',
            819500: '== 9',
            819505: '4E1AF0',
            819520: '4E1AF0',
            206888: '1764',
            206914: 'a4 != 0',
            225497: '1748',
            225499: '1304',
            819427: '0x12',
            819435: '512230',
            226706: 'a4 != 0',
            226718: '1347',
            827558: '4740',
            827562: '7029',
            818014: '1244',
            818016: 'a2',
            818017: 'a3',
            841367: '&v5',
            841368: '&v4',
            841369: '64',
            838692: '256',
        },
    )
    for _, _, _, n, *_ in PATHS:
        witnesses(c, {n: '1347', n + 2: '1384) == 1', n + 4: 'A2C280', n + 5: '1256) + 32', n + 7: '1347) = 0'})


def turns(record):
    lines = [
        '## 1017 還沒入列，先改目標',
        '',
        'Game 的 `A25DCC` 讀 [1017](opening-touch.md)，`A25DD7` 查層 +1112（W+88，第 4 欄）。非零才拿首鍵與 1017 在 `A25DF8` 呼 `A17310`。跳過此步仍有 `A25E12` 入列。',
        '`A17310(L,鍵,碼)` 先問 **L+840**，非零就跳過。K=0 也不走下表的改向量段。K 非零時用首鍵找人；查無人還有 `A173FA → 5807F0`。以下假定取得新人，其隊別為 T，舊持球人的隊別由 B+1284 查，空代表沒找到。',
        *table('碼', '前 948', '前 952', '舊隊', 'T', '比較依據', '局部旗', '新 948', '新 952'),
    ]
    for args in product((1017, -1, 1008), (0, 1), range(2), (-1, 1017), (-1, 0, 1), (None, 0, 1), range(2)):
        op, k, armed, prev, remembered, holder, team = args
        src, basis, bit, a, b = change(*args)
        record('opening-control', *args, src, basis, bit, a, b)
        if (
            k
            and not armed
            and op != 1008
            and team == 1
            and remembered in (-1, 0)
            and holder in (None, 1)
            and prev != op
        ):
            lines.append(
                row(op, prev, remembered, holder if holder is not None else '—', team, basis or '—', bit, a, b)
            )
    lines += [
        '',
        '新人 C+1808 三值會抄到 L+356（[側別測試](opening-reach.md) 的輸入）。如有舊持球人，**前碼**是 1017 就用 L+952 比，不是 1017 才用舊持球人的隊。',
        '例：前 948=−1，952=0，舊隊=1，T=1。現在來 1017，局部旗為 0，留下 **1017、0**。若下次以同樣的舊隊和 T 來 −1，卻會因 0≠1 得 1，改存 **−1、1**。表到 `A1753B` 為止，局部旗不是畫面必轉的結論。',
        '[6600](opening-full.md)、[6601](opening-return.md) 有交 −1 的點；[開場配人](opening-pairs.md) 的 A0E5C0 另會先寫 L+840=1、+948/+952=−1。',
    ]
    return lines


def routes(record):
    lines = [
        '## 17 的 AnimEnd 不是 1244',
        '',
        '`52EF50` 對上 `AnimEnd` 後的狀態跳表，17 是 `52F629 → 5119D0`。C.v83 回非零再查 [v79](opening-angle.md)，連同當前位置、方向、角度及 2、25 交 v108（第一張表是 `4DB330`）。否則 `52CF00(1,19)` 再 v99(1)。',
        '狀態 **16** 的 `52F5D4` 才是下表中間一列；另外兩列取自 Game.v14。每列只舉能走向該判斷區的一支，並不是列出所有前置條件。',
        *table(
            '狀態', '函式', '路徑例', 'C 行', '6A6C', 'B+1347', '5813C0', 'C+1384', 'A2C280', 'A15380', '清球旗'
        ),
    ]
    for state, fn, label, line, *pcs in PATHS:
        data = (state, f'{fn:X}', label, line, *(f'{pc:X}' for pc in pcs))
        record('opening-1244', *data)
        lines.append(row(*data))
    lines += [
        '',
        '23:9 另有差別：`A185BD` 給 −1，`4E1B27` 讀 C+1764 代入；不能直接當非零走表內的分支。18 是 [1016](court-queue.md) 的入口。',
        '以下從三列共通的 `11B6A6C` 測試**開始**，不把條件套到其它狀態。',
        *table('F', '6A6C', '1347', '5813C0', '1384', '清 1347', '兩呼叫', '7029', '1244'),
    ]
    for args in product((0, 1, 16, 17, 128), range(2), range(2), range(2), (0, 1, 2)):
        data = (*args, *award(*args))
        record('opening-award', *data)
        if args[1:] == (1, 1, 1, 1) or (
            args[0] == 0 and args[1:] in ((1, 1, 0, 1), (1, 1, 1, 2), (0, 1, 1, 1), (1, 0, 1, 1))
        ):
            lines.append(row(*data))
    lines += [
        '',
        '- 兩個外旗都開，即使人選不過或者 C+1384 不等於 1，仍有清 B+1347 的寫點。通過才先呼 `A2C280`、再呼 `A15380`。',
        '- 主線 `7029` 在 `A2C334`，本處長度候選 0，F 要**恰為** 0、16 或 128。另一支場上 `1244` 不在這個 F 判斷內，兩個 byte 取 P 首鍵及 P+32 的低位。',
        '- Host `A4C900` 收 1244 的兩個 byte；另見同號建構，未見同號回送。在 `A4C977` 把第 2 個 byte 零擴展後寫 **H+256**，`A45BBB` 另有清零點。這解釋[6601 的平手分支](opening-reset.md)為何可能把 0 改寫成 2，不是 1017 的回送欄。',
        '表：`opening-control-calls`、`opening-control`、`opening-1244`、`opening-award`。未走向量段的欄位留空，不是把狀態清零。',
    ]
    return lines


def report(c, rx, tx, record, check):
    verify(c, rx, tx)
    direct(c, 'opening-control-calls', CALLS, record)
    document('control', '撥球後的兩個記錄：L+952 和 H+256', [turns(record), routes(record)], check)
