"""Host wait evidence. The number of calls, the records inspected and the local threshold are different counts."""

from itertools import product

from client import instructions, require, row, table
from creation_gates import initial
from creation_ui import csv, witnesses
from opening_probe import direct, document, slot

TABLES = {
    'opening-flags': 'global stores last uses note',
    'opening-handoff': 'allow11B687C replay11B69A8 flag6744 Q callA1A6B0 reachHandoffBranch',
    'opening-wait-calls': 'target caller callVA',
    'opening-6704': 'fn field source width loadVA writeVA line condition readVA',
    'opening-announcements': 'mode4740 chief736 R710 R740 C1384zero have104 test878 normalBytes extraRows extraBytes',
    'opening-thresholds': 'mode4740 n4752 toss11B6A6C low11B6970 v1limit restoreLimit on6704',
    'opening-counter': 'event limit before228 before233 after228 equal write224 write233 write252 phase6084',
}
CALLS = {
    0xA37830: (),
    0xA378D0: (0x985E12, 0x987C9C, 0xA1A6E9, 0xA37ECA),
    0xA37AD0: (0xA1A7FB,),
    0xA480B0: (0xA4C01A,),
    0xA48180: (0xA4C006,),
    0xA58360: (0xA4C3EE,),
    0xA4E2A0: (0xA4C07E,),
    0xA57800: (0x7013E9, 0x72AB68, 0x7EFE69, 0x83E556, 0x931472, 0x95E530, 0xAA652C),
    0xA58700: (0x99EFE1,),
    0xA58F70: (0xA48127, 0xA4A691, 0xA4B3B9),
}


def allowed(allow, replay, special, q):
    """A0C6D0's route to A1A6B0, then A1A8D0, assuming a P and stable predicates."""
    call = not (allow or replay) or (not special and q != 2)
    return call, call and q != 2 and (not allow or not special)


def announces(mode, chief, rows, unmarked, found):
    """A1A6B0. The iteration count comes from C+1384, NOT from the list checked by A389A0."""
    flag = not any((mode != 128 or not value710) and value740 for value710, value740 in rows)
    base = (22 if flag else 3) if found else 0
    extra = unmarked if mode == 128 and chief and flag else 0
    return int(flag), base, extra, 22 * extra


def threshold(mode, n, restore=False):
    if mode in (0, 16):
        return n
    return 3 if mode == 128 and not restore else 1


def armed(mode, n, toss, low):
    return int(bool(toss) and mode == 0 and n >= (2 if low else 6))


def receive(event, limit, before, prior233, jump):
    """Only the indicated fields. None means no write, not zero. Assume counts far from overflow."""
    if event == 6705:
        return before, None, None, None, None, 4 if not prior233 else None
    require(event in (6632, 6704), 'counter increment')
    matched = before + 1 == limit
    start = matched and event == 6704
    return (
        (0 if matched else before + 1),
        int(matched),
        1 if start else None,
        1 if start else None,
        jump if start else None,
        None,
    )


def verify(c, rx, tx, record):
    direct(c, 'opening-wait-calls', CALLS, record)
    slot(c, 'Host', 1, 0xA452F0)
    require((0xA37830).to_bytes(4, 'little') not in c.pe, '6705 address literal')
    require(
        [(op, fn, shape) for op, layer, fn, shape in rx if layer == 'Host' and op in (1102, 6632, 6704, 6705)]
        == [(1102, 0xA4E2A0, 'd'), (6632, 0xA58360, 'd'), (6704, 0xA480B0, 'b×3'), (6705, 0xA48180, 'b')],
        'Host inputs',
    )
    require(
        [(op, fn, shape) for op, fn, _, sink, shape in tx if op in (6704, 6705) and sink == '→H']
        == [(6704, 0xA378D0, 'b×3,i,raw15'), (6704, 0xA37AD0, 'b×3,i,raw15'), (6705, 0xA37830, 'b')],
        '6704/5 sites',
    )
    instructions(
        c,
        {
            0xA0CCA7: 'cmp dword ptr [0x11b687c], 0',
            0xA0CCB0: 'cmp dword ptr [0x11b69a8], 0',
            0xA0CCB7: 'je 0xa0cd19',
            0xA0CCE4: 'mov dl, byte ptr [ecx + 0x1a58]',
            0xA0CCF9: 'jne 0xa0cd17',
            0xA0CD00: 'call 0xa01000',
            0xA0CD05: 'cmp eax, 2',
            0xA0CD08: 'je 0xa0cd17',
            0xA0CD12: 'call 0xa1a6b0',
            0xA0CD21: 'call 0xa1a6b0',
            0xA0CD55: 'call eax',
            0xA1A718: 'cmp dword ptr [ecx + 0xc], 0x80',
            0xA1A728: 'call 0xa38a50',
            0xA1A737: 'call 0xa389a0',
            0xA1A745: 'je 0xa1a802',
            0xA1A74B: 'cmp dword ptr [ebp - 0xc], 0',
            0xA1A74F: 'je 0xa1a802',
            0xA1A7A8: 'call 0x57b3c0',
            0xA1A7B9: 'call 0x57b3e0',
            0xA1A7CA: 'mov ecx, dword ptr [eax + 0x28]',
            0xA1A7CD: 'cmp dword ptr [ecx + 0x568], 0',
            0xA1A7D4: 'jne 0xa1a800',
            0xA1A7DF: 'call 0x5a8a30',
            0xA1A7E4: 'add eax, 1',
            0xA1A7F4: 'lea edx, [ebp - 0x24]',
            0xA1A7F7: 'push edx',
            0xA1A8DE: 'call 0xa01000',
            0xA1A8E3: 'cmp eax, 2',
            0xA1A8ED: 'cmp dword ptr [0x11b687c], 0',
            0xA1A915: 'mov dl, byte ptr [ecx + 0x1a58]',
            0xA1A959: 'and eax, 0x2f',
            0xA1A95E: 'cmp dword ptr [0x11b69b0], 1',
            0xA1A999: 'call 0xa4bda0',
            0xA4BE24: 'call 0xa4be60',
            0xA389FA: 'call 0x5a8b70',
            0xA38A0B: 'call 0x5a8bc0',
            0xA38A1C: 'cmp dword ptr [ecx + 0xc], 0x80',
            0xA38A28: 'movsx eax, word ptr [edx + 0x2c6]',
            0xA38A38: 'cmp dword ptr [ecx + 0x2e4], 0',
            0xA38A99: 'add ecx, 0xfd8',
            0xA38ABB: 'add edx, 1',
            0xA38AC2: 'call 0x5a8980',
            0xA38AD3: 'mov ecx, dword ptr [eax + 0x2e0]',
        },
    )
    instructions(
        c,
        {
            0xA37870: 'call 0xc6f3e0',
            0xA37887: 'call 0xc6f680',
            0xA3789B: 'call 0xa1a8d0',
            0xA3790B: 'call 0xa389a0',
            0xA37916: 'mov byte ptr [ecx + 0x36e], al',
            0xA37947: 'add eax, 0xfd8',
            0xA3797D: 'call 0x5a8980',
            0xA379B3: 'call 0x5807f0',
            0xA379BE: 'cmp dword ptr [ebp - 0x402c], 0',
            0xA379D7: 'call 0xc6f3e0',
            0xA379E9: 'movzx edx, byte ptr [ecx]',
            0xA379F3: 'call 0xc6f680',
            0xA379FE: 'movzx ecx, byte ptr [eax + 0x14]',
            0xA37A09: 'call 0xc6f680',
            0xA37A14: 'movzx eax, byte ptr [edx + 0x10]',
            0xA37A1F: 'call 0xc6f680',
            0xA37A2A: 'movzx edx, byte ptr [ecx + 0x36e]',
            0xA37A33: 'je 0xa37a64',
            0xA37A3B: 'mov ecx, dword ptr [eax + 0x2b0]',
            0xA37A48: 'call 0xc6f780',
            0xA37A4D: 'push 0xf',
            0xA37A55: 'add edx, 1',
            0xA37A5F: 'call 0xc6f530',
            0xA37A73: 'call 0xa1a8d0',
            0xA37B05: 'mov eax, dword ptr [ebp + 8]',
            0xA37B08: 'push eax',
            0xA37B23: 'mov eax, dword ptr [edx + 0x5c]',
            0xA37B26: 'call eax',
            0xA37B2A: 'call 0x5a8980',
            0xA37B60: 'mov edx, dword ptr [ecx + 0x14]',
            0xA37B6A: 'call 0x57b2b0',
            0xA37B6F: 'mov eax, dword ptr [eax]',
            0xA37B82: 'call 0xc6f3e0',
            0xA37B8E: 'movzx ecx, byte ptr [ebp - 0x4028]',
            0xA37B9C: 'call 0xc6f680',
            0xA37BA7: 'movzx eax, byte ptr [edx + 0x14]',
            0xA37BB2: 'call 0xc6f680',
            0xA37BBD: 'movzx edx, byte ptr [ecx + 0x10]',
            0xA37BC8: 'call 0xc6f680',
            0xA37BD3: 'mov ecx, dword ptr [eax + 0x2b0]',
            0xA37BE0: 'call 0xc6f780',
            0xA37BE5: 'push 0xf',
            0xA37BED: 'add edx, 1',
            0xA37BF7: 'call 0xc6f530',
            0xA37C0B: 'call 0xa1a8d0',
        },
    )
    instructions(
        c,
        {
            0xA450EE: 'mov byte ptr [ecx + 0xe0], 0',
            0xA450F8: 'mov byte ptr [edx + 0xe9], 0',
            0xA45102: 'mov dword ptr [eax + 0xe4], 0',
            0xA45178: 'mov byte ptr [eax + 0xfc], 0',
            0xA45305: 'mov byte ptr [edx + 0xe9], 0',
            0xA45536: 'cmp dword ptr [0x11b6c74], 0',
            0xA4553D: 'jne 0xa45a8b',
            0xA45716: 'cmp dword ptr [edx + 0xc], 0',
            0xA4571F: 'cmp dword ptr [eax + 0xc], 0x10',
            0xA45728: 'cmp dword ptr [ecx + 0xc], 0x80',
            0xA45734: 'mov eax, dword ptr [edx + 0x18]',
            0xA45737: 'mov dword ptr [0x11b608c], eax',
            0xA4573F: 'cmp dword ptr [ecx + 0xc], 0x80',
            0xA45748: 'mov dword ptr [0x11b608c], 3',
            0xA45774: 'mov dword ptr [0x11b608c], 1',
            0xA45A8B: 'cmp dword ptr [0x11b69b0], 1',
            0xA45A92: 'jne 0xa45ab5',
            0xA45A97: 'mov byte ptr [edx + 0xe0], 1',
            0xA45AA1: 'mov dword ptr [eax + 0xe4], 0',
            0xA45AAE: 'mov byte ptr [ecx + 0xe9], 1',
            0xA45B91: 'mov byte ptr [eax + 0xe0], 0',
            0xA45B9E: 'mov byte ptr [ecx + 0xfc], 0',
            0xA5783E: 'mov ecx, dword ptr [ebp + 8]',
            0xA57841: 'mov dword ptr [0x11b608c], ecx',
            0xA5784A: 'mov dword ptr [edx + 0xe4], 0',
            0xA57856: 'fstp dword ptr [0x11b6088]',
            0xA5870C: 'mov byte ptr [eax + 0xe9], 0',
            0xA58874: 'cmp dword ptr [0x11b6c74], 0',
            0xA589FA: 'cmp dword ptr [edx + 0xc], 0',
            0xA58A03: 'cmp dword ptr [eax + 0xc], 0x10',
            0xA58A09: 'mov dword ptr [0x11b608c], 1',
            0xA58A31: 'mov eax, dword ptr [edx + 0x18]',
            0xA58A34: 'mov dword ptr [0x11b608c], eax',
            0xA4E39B: 'cmp dword ptr [ebp - 0x4020], 0',
            0xA4E3AA: 'movsx ecx, word ptr [eax + 0x154]',
            0xA4E3B3: 'jne 0xa4e3cd',
            0xA4E3B5: 'cmp dword ptr [0x11b608c], 0',
            0xA4E3BC: 'jle 0xa4e3cd',
            0xA4E3C4: 'sub edx, 1',
            0xA4E3C7: 'mov dword ptr [0x11b608c], edx',
            0xA4E3DD: 'call 0xa5b230',
        },
    )
    instructions(
        c,
        {
            0xA480C0: 'call 0xc6f0e0',
            0xA480CC: 'call 0xc6f0e0',
            0xA480D8: 'call 0xc6f0e0',
            0xA480E6: 'add ecx, 1',
            0xA480EC: 'mov dword ptr [edx + 0xe4], ecx',
            0xA480F5: 'mov ecx, dword ptr [eax + 0xe4]',
            0xA480FB: 'cmp ecx, dword ptr [0x11b608c]',
            0xA48101: 'jne 0xa48147',
            0xA48106: 'mov byte ptr [edx + 0xe0], 1',
            0xA48110: 'mov dword ptr [eax + 0xe4], 0',
            0xA4811D: 'mov byte ptr [ecx + 0xe9], 1',
            0xA4812F: 'mov byte ptr [edx + 0xfc], al',
            0xA48190: 'call 0xc6f0e0',
            0xA48198: 'movzx edx, byte ptr [ecx + 0xe9]',
            0xA481A1: 'jne 0xa481e7',
            0xA481C9: 'fld dword ptr [0x107e41c]',
            0xA481CF: 'fstp dword ptr [ecx + 0xcc]',
            0xA481D5: 'fldz',
            0xA481D7: 'fstp dword ptr [0x11b6088]',
            0xA481DD: 'mov dword ptr [0x11b6084], 4',
            0xA583C4: 'call 0xc6f260',
            0xA583D5: 'add ecx, 1',
            0xA583DE: 'mov dword ptr [edx + 0xe4], ecx',
            0xA583EA: 'mov ecx, dword ptr [eax + 0xe4]',
            0xA583F0: 'cmp ecx, dword ptr [0x11b608c]',
            0xA583F6: 'jne 0xa5842e',
            0xA583FE: 'mov dword ptr [edx + 0xe4], 0',
            0xA58415: 'call 0xc6f800',
            0xA58429: 'call 0xa57890',
            0xA58F79: 'cmp dword ptr [0x11b6a6c], 0',
            0xA58FA4: 'cmp dword ptr [0x11b6970], 0',
            0xA58FAD: 'mov dword ptr [ebp - 4], 2',
            0xA58FB6: 'mov dword ptr [ebp - 4], 6',
            0xA58FC0: 'cmp dword ptr [edx + 0xc], 0',
            0xA58FC4: 'jne 0xa58fd5',
            0xA58FC9: 'mov ecx, dword ptr [eax + 0x18]',
            0xA58FCC: 'cmp ecx, dword ptr [ebp - 4]',
            0xA58FCF: 'jl 0xa58fd5',
            0xA58FD1: 'mov al, 1',
            0xA58FD5: 'xor al, al',
        },
    )
    witnesses(
        c,
        {
            814114: 'A1A6B0',
            814119: 'A1A6B0',
            814123: '+ 52',
            820142: 'A378D0',
            820144: '128',
            820148: 'if ( v11 != 0 && v12 != 0 )',
            820157: '1384',
            820161: 'A37AD0',
            820196: '!= 2',
            820200: '0x2F',
            820201: '69B0',
            820205: 'A4BDA0',
            832079: '5A8980',
            832090: '878',
            832115: '5A8980',
            832549: 'i[185]',
            832573: 'v7 = *((_DWORD *)v5 + 184);',
            838496: '11B6C74',
            838541: '128',
            838543: 'v19[6]',
            838545: '= 3',
            838550: '= 1',
            838636: '11B69B0',
            838639: '228',
            839592: '11B608C',
            839594: '224',
            839597: 'A58F70',
            839609: '233',
            839617: '= 4',
            841984: '340',
            841985: '--dword_11B608C',
            845351: '11B608C',
            845673: '11B608C',
            845823: '+ 24',
            845828: '= 1',
            846008: '>= v3',
        },
    )


def flags(c, record):
    checks = {
        0x11B687C: ((0xA0CCA7, 0xA1A8ED), '開局通知、觀戰'),
        0x11B6900: ((0x694701,), '暫停道具'),
        0x11B6970: ((0xA0C3D5, 0xA58FA4), '跳球門檻'),
        0x11B69A8: ((0xA0CCB0, 0xA0F115), '開局通知、讀記錄'),
        0x11B69B0: ((0xA45A8B, 0xA1A95E), '另設 H+224、本機路'),
        0x11B6A58: ((0xA0CDDD, 0xA15014, 0xA15140), '600 次更新的動作'),
        0x11B6A6C: ((0xA0A950, 0xA0C3EE, 0xA58F79), '跳球站位與 H+252'),
        0x11B6AA8: ((0x4D6CC9,), '跳球的浮點參數'),
        0x11B6AF4: ((0x4C8F29,), '4C8F20 的倍率'),
    }
    lines = [
        '## 這些旗有開嗎？',
        '',
        '同 [Ready 旗的核對方法](room-gates.md)。只看 `AE8E10` 的直線初始化，末值為 1 不表示每次走到比較都為 1。所有算例按指定條件獨立計算。',
        *table('全域', '初始化點:值', '末值', '比較點', '用途'),
    ]
    for addr, path, pcs in initial(c, {key: v[0] for key, v in checks.items()}):
        fields = (
            f'{addr:X}',
            csv(f'{pc:X}:{v}' for pc, v in path),
            path[-1][1],
            csv(f'{pc:X}' for pc in pcs),
            checks[addr][1],
        )
        record('opening-flags', *fields)
        lines.append(row(*fields))
    lines.extend(
        [
            '',
            '`opening-flags` 保留初始化與比較點，`opening-handoff` 分列 v1 的呼叫及第二次檢查，假設 P 已找到。兩旗都關、Q=2 是第一處可呼、第二處不交付的條件例。',
        ]
    )
    return lines


def messages(record):
    for case in product(range(2), range(2), range(2), (1, 2)):
        record('opening-handoff', *case, *map(int, allowed(*case)))
    lines = [
        '## 先有建構點，才看有沒有交付',
        '',
        'Game.v1 走到 `A0CCA7` 時，`11B687C`、`11B69A8` 都關會呼 `A1A6B0`；否則還要 I+6744=0 且 Q≠2。兩條呼叫點 `A0CD12/21` 都在 `A0CD55` 呼 [v13](opening-player.md) **以前**。',
        '`A1A6B0` 先呼 `A378D0`。`5807F0` 查到 [P](opening-roster.md) 才有建構點；另以 I+4057 查 [R](room-roster.md)。下表前 3 列的取值都只用低 byte。',
        *table('起點', '來源', '寬', 'A378D0', 'A37AD0', 'Host 讀點'),
    ]
    for n, (off, field, width, load, write, extra, write2, read) in enumerate(
        [
            (0, 'P+0', 1, 'A379E9', 'A379F3', 'A37B8E', 'A37B9C', 'A480C0'),
            (1, 'R+20', 1, 'A379FE', 'A37A09', 'A37BA7', 'A37BB2', 'A480CC'),
            (2, 'R+16', 1, 'A37A14', 'A37A1F', 'A37BBD', 'A37BC8', 'A480D8'),
            (3, 'R+688', 4, 'A37A3B', 'A37A48', 'A37BD3', 'A37BE0', None),
            (7, 'R+1', 15, 'A37A55', 'A37A5F', 'A37BED', 'A37BF7', None),
        ]
    ):
        record(
            'opening-6704',
            'A378D0',
            off,
            field,
            width,
            load,
            write,
            832087 + n + 2 * int(n >= 3),
            '878!=0' if n >= 3 else 'P',
            read,
        )
        record('opening-6704', 'A37AD0', off, field, width, extra, write2, 832120 + n, 'extra', read)
        lines.append(row(off, field, width, write, write2, read or '—'))
    lines.extend(
        [
            '',
            '- `A389A0` 一開始為 1。逐列 R 若 +740 非零且（F=I+4740 不是 128 或 R+710 的 short 為 0），改 0。這次結果存 L+878，為 0 時 `A37A33` 略過最後 19 B。',
            '- 額外的一路在 F=128，重查 `A389A0` 非零，`A38A50` 按名取得 R+736 **非零**。這時依 **C+1384=0 的 P** 逐一查名再呼 `A37AD0`，不是再找 R+740=0 的人數。這一支的第一欄先按該 R+20 查 P。',
            '- `A37AD0` 有反編譯堆疊警告。PE 顯示 `A1A7F7` 傳入字串地址、`A37B08` 壓入引數，經系統 v23，`A37B2A` 查名。僅在這些查詢都命中時列例。表的通常欄與額外欄獨立，+710/+740 只列一筆，其餘 R+740=0。',
            *table('F', '736', '710', '740', '1384=0 筆', '取到 P', '878', '通常 B', '額外筆', '額外 B'),
        ]
    )
    for inputs in product((0, 128), (0, 1, 2), (-1, 0, 1), range(2), (0, 2), range(2)):
        mode, chief, r710, r740, zero, found = inputs
        outputs = announces(mode, chief, [(r710, r740)], zero, found)
        record('opening-announcements', *inputs, *outputs)
        if found and zero and r740 and ((chief == 1 and r710 in (0, 1)) or (mode == 128 and r710 == -1)):
            lines.append(row(*inputs, *outputs))
    lines.extend(
        [
            '',
            '這是到建構點的例子，不是 Host 收到的份數。交給 `A1A8D0` 後還檢查 Q≠2、`11B687C` 關或 I+6744=0。`F & 0x2F` 非零或 `11B69B0=1` 有 `A4BDA0 → A4BE60` 本機路，見 [交付差異](../peer.md)。',
        ]
    )
    return lines


def thresholds(record):
    lines = [
        '## 等到幾個？先查 11B608C 是誰寫的',
        '',
        'N=I+4752。下表在 `11B6C74` 關、`11B6A6C` 開時比較兩個函式；N 取 6。v1 和另一支都會先清 H+233。表右是 `6704` 計數恰相等時寫 H+252 的值。',
        *table('F', 'Host.v1', 'A58700', 'H+252（6970 關）'),
    ]
    for mode, n, toss, low in product((0, 1, 4, 16, 17, 32, 64, 128), (1, 2, 5, 6), range(2), range(2)):
        out = threshold(mode, n), threshold(mode, n, True), armed(mode, n, toss, low)
        record('opening-thresholds', mode, n, toss, low, *out)
        if n == 6 and toss and not low:
            lines.append(row(mode, *out))
    lines.extend(
        [
            '',
            '- `A57800` 有七處直呼，按參數設 `11B608C` 並清 H+228、`11B6088`。其中有 Room [32112](room-transition.md) 的 `83E556`。建構段 `A44F60` 也見 H+228=0。',
            '- `A452F0` L838541–838550：F **恰等於** 0、16、128 取 N，128 再改為 3；其餘 1。`A58700` L845823–845828 只取 0、16，128 走 1。`11B6C74` 開時跳過這兩段，不能把 N 當預設。',
            '- Host.v1 尾段另有 `11B69B0=1` 直接設 H+224、+233，清 +228；**沒看到同時求 +252**。`A58F70` 在 6704、階段 12 和節間各一處。它要 `11B6A6C` 開、F=0、N ≥ (`11B6970` 開 ? 2 : 6)，才傳回 1。',
            '- 另見 [1102](peer.md) `A4E2A0`：找到的 H+8 容器列 +340 的 word 是 0 且 `11B608C>0` 才減一。這裡沒有重做 +228 的相等比較。',
        ]
    )
    return lines


def counts(record):
    lines = [
        '## 同一個計數欄，不同的到點行為',
        '',
        '下表分別從給定的 H+228、+233 開始，假設 A58F70=1。破折號表示這一段沒有寫；`6705` 不加一。用 2 或 3 只舉例，沒有假定三種 ID 在同一場依序出現。',
        *table('讀者', '門檻', '前 228', '前 233', '後 228', '相等', '寫 224', '寫 233', '寫 252', '寫階段'),
    ]
    for event, limit, before, prior in product((6704, 6632, 6705), (2, 3), range(4), range(2)):
        out = receive(event, limit, before, prior, 1)
        record('opening-counter', event, limit, before, prior, *out)
        if limit == 3 and (
            (event == 6704 and before >= 1 and not prior)
            or (event == 6632 and before == 2 and not prior)
            or (event == 6705 and not before)
        ):
            lines.append(row(event, limit, before, prior, *['—' if x is None else x for x in out]))
    lines.extend(
        [
            '',
            '1. Host `A480B0` 只讀前三個 byte。**先加一、再比相等**。符合才寫 H+224=1、+228=0、+233=1、+252=`A58F70()`。這裡沒有利用三欄逐人統計，不能把目標數解讀成確認過的不同人數。',
            '2. `6632 → A58360` 也累加 +228、同樣比 `11B608C`。相等清 +228 並建同號交付，未見寫 +224、+233、+252。',
            '3. `6705 → A48180` 只讀 1 B；H+233=0 才寫 +204=3、`11B6088=0`、`11B6084=4`。可找到建構者 `A37830`，但未找到它的直呼或 PE 中 4 B 位址字面；**不能認定這是一般開場的下一步**。',
            '下一步看 [Host 的 v3](opening-host.md)，不是 Game 的 [v12](opening-player.md)。表：`opening-wait-calls`、`opening-6704`、`opening-announcements`、`opening-thresholds`、`opening-counter`。',
        ]
    )
    return lines


def report(c, rx, tx, record, check):
    verify(c, rx, tx, record)
    document(
        'wait',
        '開場等待：6704、6705、門檻與球員數',
        [messages(record), thresholds(record), counts(record), flags(c, record)],
        check,
    )
