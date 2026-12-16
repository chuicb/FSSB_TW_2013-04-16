"""7018/7019 scene pairs: seed, normalise, price the wait and independently follow the next-slot writes."""

from itertools import product

from client import instructions, require, row, table
from creation_ui import csv, witnesses
from opening_probe import census, document, slot, string
from room_probe import dispatch

TABLES = {
    'opening-selectors': 'op scope dispatchVA fn firstVA secondVA condition',
    'opening-seeds': 'fn setVA line source firstType firstIndex nextType nextIndex',
    'opening-7018': 'scope layout4760 home away setVA raw stored estimateKeys estimateSeconds extraKeys playKeys playSeconds requiresXML',
    'opening-ai': 'team0 team1 residue raw stored estimateSeconds playKeys playSeconds',
    'opening-7019': 'layout4760 playerTeam result1568 a b field920 setVA raw estimateKeys estimateSeconds playKeys playSeconds requiresXML',
    'opening-next': 'layout4760 type index prior980 nextType nextIndex after980',
}
EMPTY = (-1, -1)
SET = 0x5D75F0
# The decompiler combines equal branches. These are individual PE sites, including the two defaults.
SEEDS = {
    0x5D8C6A: (327651, 'Room_AI', '0 x 1 y'),
    0x5D8DBB: (327712, 'Practice/PlayGround', 't x u y'),
    0x817504: (580630, 'Room K≠1', '0 a 1 b'),
    0x8175B5: (580648, 'Room K1 a=1', '0 6 0 7'),
    0x8175EF: (580661, 'Room K1 a=3', '0 8 -1 -1'),
    0x817634: (580654, 'Room K1 a=2', '0 9 0 10'),
    0x817676: (580663, 'Room K1 其餘', '0 9 0 10'),
    0xA2DDE5: (828274, 'Game K≠1', 't x u y'),
    0xA2DF24: (828318, 'Game K1 x=0', '2 8 3-r 9+3r'),
    0xA2DF8A: (828303, 'Game K1 x=1', '2 9 3-r 10+3r'),
    0xA2E005: (828311, 'Game K1 x=2', '3-r 8+2r 2+r 10-2r'),
    0xA2E068: (828318, 'Game K1 其餘', '2 8 3-r 9+3r'),
    0xA411A8: (836490, 'Game 13', '13 0 -1 -1'),
    0xAB2B4F: (888140, 'VSLobby', '0 a 1 b'),
}


def opening(scope, layout, a, b):
    require(scope in ('Room', 'VSLobby'), '7018 reader')
    if scope == 'VSLobby' or layout != 1:
        return (0xAB2B4F if scope == 'VSLobby' else 0x817504), ((0, a), (1, b))
    if a == 1:
        return 0x8175B5, ((0, 6), (0, 7))
    if a == 3:
        return 0x8175EF, ((0, 8), EMPTY)
    return (0x817634 if a == 2 else 0x817676), ((0, 9), (0, 10))


def ai(home, away, residue):
    require(residue in range(3) and min(home, away) >= 0, '5D8BE0 counts / residue')
    if min(home, away) >= 5:
        first = 0
    else:
        first = 1 + residue if home == away == 3 else 1
    return (0, first), (1, -1 if first == 3 else first)


def ending(layout, team, win, a, b):
    """7019 with the object present and mode & 0x10 clear. r is the UI13 byte, not computed here."""
    r = int(bool(win))
    x, y = (b, a) if team else (a, b)
    field = team if r else int(not team)
    if layout != 1:
        return field, 0xA2DDE5, ((3 - r, x), (2 + r, y))
    if x == 2:
        return field, 0xA2E005, ((3 - r, 8 + 2 * r), (2 + r, 10 - 2 * r))
    return (
        field,
        {0: 0xA2DF24, 1: 0xA2DF8A}.get(x, 0xA2E068),
        ((2, 8 + int(x == 1)), (3 - r, 9 + int(x == 1) + 3 * r)),
    )


def normalize(first, second):
    """5D75F0. The -1 tests are on indexes, not the result of 5D74D0."""
    if first[1] == -1:
        first, second = second, EMPTY
        if first[1] == -1:
            first = EMPTY
    if second[1] == -1:
        second = (4, 0) if first[0] in (2, 3) else EMPTY
    return first, second


def again(layout, key, flag):
    """5D7700 starts key before computing its successor. Restricted to the surveyed types."""
    kind, index = key
    require(0 <= kind <= 4 and index != -1, 'queued scene outside model')
    if layout != 1:
        return ((4, 0) if kind in (2, 3) else EMPTY), flag
    if kind in (0, 1):
        return ((1, 6) if index == 7 else EMPTY), flag
    if kind == 4:
        return EMPTY, flag
    if flag:
        return (4, 1), flag
    follow = {
        (2, 12): (3, 9),
        (2, 13): (3, 10),
        (2, 10): (2, 14),
        (3, 9): (2, 12),
        (3, 10): (2, 13),
        (3, 8): (2, 14),
    }
    return (follow[key], 1) if key in follow else (EMPTY, 0)


def estimate(layout, pair):
    """5D8AE0, assuming all valid-type lookups have corresponding indexed durations."""
    items = tuple(key for key in pair if key != EMPTY)
    if pair[1][0] in (2, 3):
        items += ((4, int(layout == 1)),)
    return items


def chain(layout, pair):
    first, pending = pair
    if first == EMPTY:
        return ()
    order = [first]
    flag = 0
    while -1 not in pending:
        order.append(pending)
        pending, flag = again(layout, pending, flag)
    return tuple(order)


def label(keys):
    return csv(f'{k}:{i}' for k, i in keys)


def seconds(scenes, keys):
    """Use declared time of the local comparison candidates, not an observed wall-clock duration."""
    if any(key not in scenes for key in keys):
        return None
    return sum(scenes[key].seconds for key in keys)


def compare(scenes, layout, raw):
    pair = normalize(*raw)
    a = estimate(layout, pair)
    b = chain(layout, pair)
    needed = tuple(dict.fromkeys(key for key in a + b if not scenes[key].exact))
    return label(pair), label(a), seconds(scenes, a), label(b), seconds(scenes, b), label(needed)


def verify(c, routes, record):
    census(c, {SET: SEEDS.keys(), 0x5D8BE0: [0x95E641], 0x5D8C80: [0x9810D5, 0x9A248B]})
    slot(c, 'Game', 10, 0xA0D0C0)
    require(
        string(c, 0x8174BD) == string(c, 0xAB2B1B) and 'Home' in string(c, 0x8174BD), 'OpeningScene literals'
    )
    for op, scope, fn, when in (
        (7018, 'Room', 0x817470, '—'),
        (7018, 'VSLobby', 0xAB2AC0, '—'),
        (7019, 'GameLogic', 0xA2DBC0, '!(I+4740 & 0x10)'),
    ):
        pc, sites = dispatch(c, routes, op, fn, (4, 4), scope=scope)
        record('opening-selectors', op, scope, f'{pc:X}', f'{fn:X}', *(f'{p:X}' for p in sites), when)
    instructions(
        c,
        {
            0x8174D1: 'call 0x817510',
            0x8174DB: 'jne 0x817509',
            0x8174DD: 'mov edx, dword ptr [ebp - 8]',
            0x8174E1: 'push 1',
            0x8174E3: 'mov eax, dword ptr [ebp - 0xc]',
            0x8174E7: 'push 0',
            0x81754A: 'mov edx, dword ptr [ecx + 0x1298]',
            0x817553: 'cmp dword ptr [ebp - 0x14], 1',
            0x817557: 'jne 0x81767f',
            0x817563: 'cmp dword ptr [ebp - 0x1c], 1',
            0x817567: 'je 0x81757e',
            0x817569: 'cmp dword ptr [ebp - 0x1c], 2',
            0x81756D: 'je 0x8175fd',
            0x817573: 'cmp dword ptr [ebp - 0x1c], 3',
            0x817577: 'je 0x8175c3',
            0x817579: 'jmp 0x81763f',
            0x81757E: 'mov dword ptr [ebp - 0xc], 6',
            0x817585: 'mov dword ptr [ebp - 4], 7',
            0x817590: 'push 0',
            0x817596: 'push 0',
            0x8175C3: 'mov dword ptr [ebp - 0xc], 8',
            0x8175CA: 'push -1',
            0x8175CC: 'push -1',
            0x8175D2: 'push 0',
            0x8175FD: 'mov dword ptr [ebp - 0xc], 9',
            0x817604: 'mov dword ptr [ebp - 4], 0xa',
            0x81763F: 'mov dword ptr [ebp - 0xc], 9',
            0x817646: 'mov dword ptr [ebp - 4], 0xa',
            0xAB2B28: 'mov eax, dword ptr [ebp - 8]',
            0xAB2B2C: 'push 1',
            0xAB2B2E: 'mov ecx, dword ptr [ebp - 0xc]',
            0xAB2B32: 'push 0',
            0x5D8BF0: 'cmp dword ptr [ebp + 8], 5',
            0x5D8BF6: 'cmp dword ptr [ebp + 0xc], 5',
            0x5D8C05: 'cmp dword ptr [ebp + 8], 3',
            0x5D8C0B: 'cmp dword ptr [ebp + 0xc], 3',
            0x5D8C11: 'call 0xaeaa00',
            0x5D8C17: 'mov ecx, 3',
            0x5D8C1C: 'idiv ecx',
            0x5D8C1E: 'add edx, 1',
            0x5D8C39: 'cmp dword ptr [ebp - 0xc], 3',
            0x5D8C3F: 'mov dword ptr [ebp - 8], 0xffffffff',
            0x5D8C5F: 'push 1',
            0x5D8C65: 'push 0',
        },
    )
    instructions(
        c,
        {
            0xA2DBF7: 'and eax, 0x10',
            0xA2DBFA: 'je 0xa2dc01',
            0xA2DBFC: 'jmp 0xa2de3f',
            0xA2DC0D: 'lea eax, [ebp - 0x30]',
            0xA2DC28: 'lea eax, [ebp - 0x10]',
            0xA2DC79: 'cmp dword ptr [0x11b687c], 0',
            0xA2DCA1: 'mov dl, byte ptr [ecx + 0x1a58]',
            0xA2DCC0: 'cmp dword ptr [ecx + 0x20], 0',
            0xA2DCC6: 'mov edx, dword ptr [ebp - 0x30]',
            0xA2DCC9: 'mov dword ptr [ebp - 0x2c], edx',
            0xA2DCCF: 'mov dword ptr [ebp - 0x18], eax',
            0xA2DCD7: 'mov dword ptr [ebp - 0x2c], ecx',
            0xA2DCDD: 'mov dword ptr [ebp - 0x18], edx',
            0xA2DD41: 'mov dl, byte ptr [ecx + 0x620]',
            0xA2DD52: 'mov dword ptr [ebp - 0x1c], 2',
            0xA2DD59: 'mov dword ptr [ebp - 0x14], 3',
            0xA2DD69: 'mov dword ptr [ecx + 0x398], eax',
            0xA2DD71: 'mov dword ptr [ebp - 0x1c], 3',
            0xA2DD78: 'mov dword ptr [ebp - 0x14], 2',
            0xA2DD8E: 'mov dword ptr [eax + 0x398], edx',
            0xA2DDAE: 'call 0xa2de50',
            0xA2DDBA: 'mov ecx, dword ptr [ebp - 0x18]',
            0xA2DDBE: 'mov edx, dword ptr [ebp - 0x14]',
            0xA2DDC2: 'mov eax, dword ptr [ebp - 0x2c]',
            0xA2DDC6: 'mov ecx, dword ptr [ebp - 0x1c]',
            0xA2DDDE: 'mov eax, dword ptr [edx + 0x50]',
            0xA2DDE1: 'call eax',
            0xA2DE98: 'mov edx, dword ptr [ecx + 0x1298]',
            0xA2DEA1: 'cmp dword ptr [ebp - 0x1c], 1',
            0xA2DEB1: 'cmp dword ptr [ebp - 0x24], 0',
            0xA2DEB7: 'cmp dword ptr [ebp - 0x24], 1',
            0xA2DEBD: 'cmp dword ptr [ebp - 0x24], 2',
            0xA2DECC: 'mov dword ptr [ebp - 0xc], 2',
            0xA2DED3: 'mov dword ptr [ebp - 0x10], 8',
            0xA2DEE0: 'sbb ecx, ecx',
            0xA2DEE2: 'add ecx, 3',
            0xA2DEF0: 'and edx, 3',
            0xA2DEF3: 'add edx, 9',
            0xA2DF32: 'mov dword ptr [ebp - 0xc], 2',
            0xA2DF39: 'mov dword ptr [ebp - 0x10], 9',
            0xA2DF48: 'add ecx, 3',
            0xA2DF56: 'and edx, 3',
            0xA2DF59: 'add edx, 0xa',
            0xA2DFA0: 'add ecx, 3',
            0xA2DFAE: 'and edx, 2',
            0xA2DFB1: 'add edx, 8',
            0xA2DFC1: 'add eax, 2',
            0xA2DFCF: 'and ecx, 0xfffffffe',
            0xA2DFD2: 'add ecx, 0xa',
            0xA2E010: 'mov dword ptr [ebp - 0xc], 2',
            0xA2E017: 'mov dword ptr [ebp - 0x10], 8',
            0xA2E026: 'add ecx, 3',
            0xA2E034: 'and edx, 3',
            0xA2E037: 'add edx, 9',
            0xA2E081: 'mov eax, dword ptr [edx + 0x28]',
            0xA2E084: 'call eax',
        },
    )
    instructions(
        c,
        {
            0x5D7604: 'call 0x5d74d0',
            0x5D7617: 'call 0x5d74d0',
            0x5D761F: 'cmp dword ptr [ebp + 0xc], -1',
            0x5D7625: 'cmp dword ptr [ebp + 0x14], -1',
            0x5D762E: 'mov dword ptr [ebp + 8], ecx',
            0x5D7634: 'mov dword ptr [ebp + 0xc], edx',
            0x5D7637: 'mov dword ptr [ebp + 0x10], 0xffffffff',
            0x5D763E: 'mov dword ptr [ebp + 0x14], 0xffffffff',
            0x5D7647: 'mov dword ptr [ebp + 8], 0xffffffff',
            0x5D764E: 'cmp dword ptr [ebp + 0x14], -1',
            0x5D765B: 'cmp dword ptr [ebp + 8], 2',
            0x5D7661: 'cmp dword ptr [ebp + 8], 3',
            0x5D7667: 'mov dword ptr [ebp + 0x10], 4',
            0x5D766E: 'mov dword ptr [ebp + 0x14], 0',
            0x5D7678: 'mov byte ptr [eax + 0x3d4], 0',
            0x5D7685: 'mov dword ptr [ecx + 0x3c4], edx',
            0x5D7691: 'mov dword ptr [eax + 0x3c8], ecx',
            0x5D769D: 'mov dword ptr [edx + 0x3cc], eax',
            0x5D76A9: 'mov dword ptr [ecx + 0x3d0], edx',
            0x5D76B2: 'mov dword ptr [eax + 0x88], 0',
            0x5D772D: 'cmp dword ptr [ecx + 0x3cc], -1',
            0x5D773D: 'cmp dword ptr [edx + 0x3d0], -1',
            0x5D7761: 'call 0x5d7a60',
            0x5D7788: 'cmp dword ptr [ebp - 8], 1',
            0x5D77A4: 'call 0x5d7850',
            0x5D77AE: 'cmp dword ptr [edx + 0x3cc], 2',
            0x5D77BA: 'cmp dword ptr [eax + 0x3cc], 3',
            0x5D77D3: 'mov dword ptr [ecx + 0x3cc], 4',
            0x5D77E0: 'mov dword ptr [edx + 0x3d0], 0',
            0x5D77EF: 'mov dword ptr [eax + 0x3cc], 0xffffffff',
            0x5D77FC: 'mov dword ptr [ecx + 0x3d0], 0xffffffff',
            0x5D7861: 'cmp dword ptr [ebp - 8], 4',
            0x5D786E: 'jmp dword ptr [edx*4 + 0x5d7a4c]',
            0x5D7897: 'movzx eax, byte ptr [edx + 0x3d4]',
            0x5D78A5: 'mov dword ptr [ecx + 0x3cc], 4',
            0x5D78B2: 'mov dword ptr [edx + 0x3d0], 1',
            0x5D78C4: 'cmp dword ptr [eax], 0xc',
            0x5D78CC: 'mov dword ptr [ecx], 3',
            0x5D78D5: 'mov dword ptr [edx], 9',
            0x5D78DE: 'mov byte ptr [eax + 0x3d4], 1',
            0x5D78EA: 'cmp dword ptr [ecx], 0xd',
            0x5D78F2: 'mov dword ptr [edx], 3',
            0x5D78FB: 'mov dword ptr [eax], 0xa',
            0x5D7904: 'mov byte ptr [ecx + 0x3d4], 1',
            0x5D7910: 'cmp dword ptr [edx], 0xa',
            0x5D7918: 'mov dword ptr [eax], 2',
            0x5D7921: 'mov dword ptr [ecx], 0xe',
            0x5D792A: 'mov byte ptr [edx + 0x3d4], 1',
            0x5D7955: 'movzx eax, byte ptr [edx + 0x3d4]',
            0x5D7963: 'mov dword ptr [ecx + 0x3cc], 4',
            0x5D7970: 'mov dword ptr [edx + 0x3d0], 1',
            0x5D7982: 'cmp dword ptr [eax], 9',
            0x5D798A: 'mov dword ptr [ecx], 2',
            0x5D7993: 'mov dword ptr [edx], 0xc',
            0x5D799C: 'mov byte ptr [eax + 0x3d4], 1',
            0x5D79A8: 'cmp dword ptr [ecx], 0xa',
            0x5D79B0: 'mov dword ptr [edx], 2',
            0x5D79B9: 'mov dword ptr [eax], 0xd',
            0x5D79C2: 'mov byte ptr [ecx + 0x3d4], 1',
            0x5D79CE: 'cmp dword ptr [edx], 8',
            0x5D79D6: 'mov dword ptr [eax], 2',
            0x5D79DF: 'mov dword ptr [ecx], 0xe',
            0x5D79E8: 'mov byte ptr [edx + 0x3d4], 1',
            0x5D7A10: 'cmp dword ptr [edx], 7',
            0x5D7A18: 'mov dword ptr [eax], 1',
            0x5D7A21: 'mov dword ptr [ecx], 6',
            0x5D8B00: 'call 0x5d74d0',
            0x5D8B1F: 'call 0x5d74d0',
            0x5D8B35: 'call 0x5d1d50',
            0x5D8B4D: 'call 0x5d1d50',
            0x5D8B5B: 'cmp dword ptr [edx + 0x3cc], 2',
            0x5D8B67: 'cmp dword ptr [eax + 0x3cc], 3',
            0x5D8B72: 'push 4',
            0x5D8B77: 'call 0x5d74d0',
            0x5D8B98: 'mov edx, dword ptr [ecx + 0x1298]',
            0x5D8BA1: 'cmp dword ptr [ebp - 0x18], 1',
            0x5D8BA7: 'push 1',
            0x5D8BA9: 'push 4',
            0x5D8BAE: 'call 0x5d74d0',
            0x5D8BBF: 'call 0x5d1d50',
        },
    )
    require(
        [c.u32(0x5D7A4C + 4 * i) for i in range(5)] == [0x5D7A0D, 0x5D7A0D, 0x5D7894, 0x5D7952, 0x5D7875],
        '5D7850 switch',
    )
    witnesses(
        c,
        {
            580627: 'sub_817510',
            580643: '4760',
            732055: '& 4',
            732064: 'i[4] == 1',
            732075: 'sub_5D8BE0',
            828230: '4740',
            828256: '+ 44',
            828257: '1568',
            828271: 'sub_A2DE50',
            828274: 'v16, v15',
            326865: 'a3 == -1',
            326882: 'a2 == 2',
            326921: 'sub_5D7850',
            326947: '== 7',
            326969: 'switch',
            327002: 'switch',
            327618: '972',
            327622: '4, 1',
            814339: 'sub_5D8AE0',
            814375: 'sub_5D8AE0',
        },
    )
    lines = [
        '## 誰提兩個候選',
        '',
        '`5D75F0` 全部 14 個直接呼叫點。a/b 是兩個輸入，K=I+4760，t/x、u/y 依分支。Game 的 r 是 UI13+1568 非零；不要用比分代填。',
        *table('來源', '函式', '提案點', 'C', '(型,序) ×2'),
    ]
    for pc, (line, where, values) in SEEDS.items():
        fn = c.fn_at(pc)
        require(fn == c.fn(line) and 'sub_5D75F0' in c.lines[line], 'scene seed')
        record('opening-seeds', f'{fn:X}', f'{pc:X}', line, where, *values.split())
        lines.append(row(where, f'{fn:X}', f'{pc:X}', line, values))
    return lines


def report(c, scenes, routes, record, check):
    seeds = verify(c, routes, record)
    notes = [
        'Room `817470`、VSLobby `AB2AC0` 都從主線 **7018** 取兩個 4 B。只有前者先問 `817510`，K=1 時甚至不看第二數選鏡頭。',
        '先分清三步：① `5D75F0` 查兩鍵，按序號 −1 合併，清 +980、寫 +964/968、+972/976、清 +136；② `5D8AE0` 各加一次根時間，第二型 2/3 另加 4:0（K=1 用 4:1）；③ `5D7700` 開第二段後才改下一格。',
        '**秒數是拿包內對照項代算。** 「需 XML」有值時，該鍵只有同 stem XML，不表示實際讀到。列舉的是排程、不是實播長度；不把空鍵代為有效時間。',
        *table('7018', 'K', 'a,b', '寫入兩格', '估計用鍵', '秒', '若每次續播', '秒', '需 XML'),
    ]
    for scope, k, (a, b) in product(
        ('Room', 'VSLobby'),
        (0, 1, 2),
        ((0, 0), (1, 1), (1, 2), (2, 0), (3, -1), (3, 3), (4, 5), (-1, 2), (-1, -1)),
    ):
        pc, raw = opening(scope, k, a, b)
        pair, ask, n, order, m, xml = compare(scenes, k, raw)
        record(
            'opening-7018',
            scope,
            k,
            a,
            b,
            f'{pc:X}',
            label(raw),
            pair,
            ask,
            n,
            csv(order.split(',')[len(ask.split(',')) :]),
            order,
            m,
            xml,
        )
        if (k == 1 and (scope == 'Room' or (a, b) in ((1, 1), (3, 3)))) or (
            scope == 'Room' and k == 0 and b in (-1, 3)
        ):
            notes.append(row(scope, k, f'{a},{b}', pair, ask, f'{n:g}', order, f'{m:g}', xml))
    notes.extend(
        [
            '',
            'Room_AI `95E260` 的 &4 路徑按名單 R+16=0/1 計數，兩邊各 ≥5 用 0,0；恰 3:3 以餘數 0/1/2 得 1,1 或 2,2 或 3,−1；其餘 1,1。這些候選套 K≠1 續播例均合計 4 秒。',
        ]
    )
    for a, b, res in product(range(1, 6), range(1, 6), range(3)):
        raw = ai(a, b, res)
        pair, _, n, order, m, xml = compare(scenes, 0, raw)
        require(n == m == 4 and not xml, 'AI scene sums')
        record('opening-ai', a, b, res, label(raw), pair, n, order, m)
    for layout, (t, i), flag in product((0, 1), (key for key in scenes if key[0] <= 4), (0, 1)):
        record(
            'opening-next', layout, t, i, flag, *again(layout, (t, i), flag)[0], again(layout, (t, i), flag)[1]
        )
    contrast = [
        '## 對照：7019 不可照搬 7018',
        '',
        'GameLogic `A2DBC0`，I+4740 與 0x10 不相交才進兩個讀點。`5807F0`，旗開且 +6744 非零可換 `580850`，P+32 非零時 x,y=b,a，否則 a,b。r=1 用 2,3，否則 3,2。K=1 再由 `A2DE50` 改寫兩組。',
        '一般臂反編譯的 L828273–828274 引數有錯位疑慮。本表以 `A2DDBA..A2DDC9` 的四個 push 為候選，跨取介面的 v20，不當成實測。',
        *table('K', '隊', 'r', 'a,b', 'L+920', '估計用鍵', '秒', '若每次續播', '秒', '需 XML'),
    ]
    for k, team, r, a, b in product((0, 1, 2), (0, 1), (0, 1), range(4), range(4)):
        field, pc, raw = ending(k, team, r, a, b)
        _, ask, n, order, m, xml = compare(scenes, k, raw)
        record('opening-7019', k, team, r, a, b, field, f'{pc:X}', label(raw), ask, n, order, m, xml)
        if (k == 1 and team == 0 and b == 1) or (team == 1 and a == 0 and b == 1 and r):
            contrast.append(row(k, team, r, f'{a},{b}', field, ask, f'{n:g}', order, f'{m:g}', xml))
    contrast.extend(
        [
            '',
            '例如 2:8,2:12 原本只加 4:1，若續播：先 2:12，`5D7850` 插入 3:9 並設 +980；再碰 2/3 才改成 4:1。`5D8AE0` 不是遍歷整條鏈。',
            '查 `opening-selectors`、`opening-seeds`、`opening-7018`、`opening-ai`、`opening-7019`、`opening-next`。延伸：[場景表](opening-scenes.md) · [Game 的場景更新](opening-player.md)。',
        ]
    )
    document('selection', '開場選哪兩段？排程與續播的差別', [notes, seeds, contrast], check)
