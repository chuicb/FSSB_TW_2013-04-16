"""6026 and the two alternative sources for the position keys, including the non-clearing re-entry."""

from itertools import product

from client import instructions, require, row, table
from creation_ui import csv, witnesses
from opening_probe import census, document
from room_probe import dispatch

TABLES = {
    'opening-6026': 'scope dispatchVA fn start readVA line storeVA Ioffset',
    'opening-keys': 'key info readVA alternateVA savedFromVA savedStoreVA savedOffset savedReadVA snapshotVA write6708VA read6708VA logicOffset specialVA',
    'opening-sequence': 'replay11B69A8 Q flag6744 I saved L firstSource firstPair useSource requested assigned',
    'opening-swaps': 'sample pair people special key team prior960 after960',
    'opening-jump-sites': 'caller callVA line condition',
}
CASES = {
    0xA02D28: (808697, 'A02760 case 0，11B6A6C 開，N≥6'),
    0xA0C411: (813927, 'Game.v13 一般，11B6A6C 開，N≥門檻'),
    0xA32664: (830188, '6600 的 5/8 臂，11B6A6C 開，在列舉內'),
    0xA34611: (830718, '6601 的 5 臂，11B6A6C 開，N≥門檻'),
}
SIX = (1, 2, 3, 6, 7, 8)


def valid(a, b):
    """Unsigned interval checks in the ordinary arm and in the 6708 producer."""
    return a if 1 <= a <= 5 else 1, b if 6 <= b <= 10 else 6


def source(replay, q, special, info, stored, snapshot):
    use = 'saved' if replay and q == 2 else 'I'
    raw = stored if use == 'saved' else info
    return use, raw, 'L' if special else use, snapshot if special else raw


def assign(people, pair, special=False, prior=None):
    """A0F0E0 on a supplied key→team map. Stop the example rather than manufacture missing P objects."""
    result = {key: 0 if special or prior is None else prior[key] for key in people}
    a, b = pair
    if special:
        home = a if a in result else 1
        away = b if b in result else 6
    else:
        home, away = valid(a, b)
    require(home in result and away in result, 'A0F0E0 example requires both target keys')
    result[home] = 1
    result[away] = 6
    for key, team in people.items():
        if not result[key]:
            if not team and key == 1:
                result[key] = a
            elif team and key == 6:
                result[key] = b
            else:
                result[key] = key
    return result


def verify(c, rx, tx):
    census(
        c,
        {
            0xA0E5C0: CASES.keys(),
            0xA0F0E0: (0xA0E602,),
            0xA02DD0: (0x818D26,),
            0xA02E00: (0xA0F13D,),
            0xA02E20: (0xA0F151,),
        },
    )
    require(
        [fn for op, fn, _, sink, shape in tx if op == 6708 and sink == '觀戰' and shape.endswith('d,d')]
        == [0xA15760]
        and [fn for op, layer, fn, shape in rx if op == 6708 and layer == 'Game' and shape.endswith('d,d')]
        == [0xA3A220],
        '6708 shape',
    )
    instructions(
        c,
        {
            0x80EF05: 'lea edx, [ebp - 0xc]',
            0x80EF20: 'lea edx, [ebp - 8]',
            0x80EF35: 'mov ecx, dword ptr [ebp - 8]',
            0x80EF3B: 'mov edx, dword ptr [ebp - 0xc]',
            0x80EF55: 'mov eax, dword ptr [edx + 0x5c]',
            0x80EF60: 'mov edx, dword ptr [ebp - 0x14]',
            0x80EF63: 'mov dword ptr [ecx + 0x1a70], edx',
            0x80EF6C: 'mov ecx, dword ptr [ebp - 0x18]',
            0x80EF6F: 'mov dword ptr [eax + 0x1a74], ecx',
            0xA88DB5: 'lea edx, [ebp - 0xc]',
            0xA88DD0: 'lea edx, [ebp - 8]',
            0xA88DE5: 'mov ecx, dword ptr [ebp - 8]',
            0xA88DEB: 'mov edx, dword ptr [ebp - 0xc]',
            0xA88E05: 'mov eax, dword ptr [edx + 0x5c]',
            0xA88E10: 'mov edx, dword ptr [ebp - 0x14]',
            0xA88E13: 'mov dword ptr [ecx + 0x1a70], edx',
            0xA88E1C: 'mov ecx, dword ptr [ebp - 0x18]',
            0xA88E1F: 'mov dword ptr [eax + 0x1a74], ecx',
            0x818C75: 'mov edx, dword ptr [ecx + 0x1298]',
            0x818C91: 'cmp dword ptr [eax + 0x1290], 6',
            0x818CC9: 'mov edx, dword ptr [ecx + 0x1a74]',
            0x818D00: 'mov edx, dword ptr [ecx + 0x1a70]',
            0xA02DDD: 'mov dword ptr [eax + 0x238], ecx',
            0xA02DE9: 'mov dword ptr [edx + 0x23c], eax',
            0xA02E0A: 'mov eax, dword ptr [eax + 0x238]',
            0xA02E2A: 'mov eax, dword ptr [eax + 0x23c]',
            0xA0B374: 'mov byte ptr [ecx + 0x348], 0',
            0xA0B381: 'mov dword ptr [edx + 0x34c], 0',
            0xA0B391: 'mov dword ptr [eax + 0x350], 0',
            0xA3A10B: 'cmp dword ptr [0x11b6a6c], 0',
            0xA3A157: 'mov ecx, dword ptr [eax + 0x1a70]',
            0xA3A19A: 'mov edx, dword ptr [ecx + 0x1a74]',
            0xA3A1B2: 'cmp dword ptr [ebp - 0xb0], 0',
            0xA3A1B9: 'jbe 0xa3a1c4',
            0xA3A1BB: 'cmp dword ptr [ebp - 0xb0], 6',
            0xA3A1C2: 'jb 0xa3a1ce',
            0xA3A1C4: 'mov dword ptr [ebp - 0xb0], 1',
            0xA3A1CE: 'cmp dword ptr [ebp - 0xb4], 5',
            0xA3A1D5: 'jbe 0xa3a1e0',
            0xA3A1D7: 'cmp dword ptr [ebp - 0xb4], 0xb',
            0xA3A1DE: 'jb 0xa3a1ea',
            0xA3A1E0: 'mov dword ptr [ebp - 0xb4], 6',
            0xA3A1F4: 'call 0xc6f800',
            0xA3A203: 'call 0xc6f800',
            0xA3A246: 'movzx ecx, byte ptr [eax + 0x3cd]',
            0xA3A24D: 'cmp ecx, 1',
            0xA3A250: 'jne 0xa3a257',
            0xA3A25D: 'mov byte ptr [edx + 0x3cd], 1',
            0xA3A692: 'cmp dword ptr [0x11b6a6c], 0',
            0xA3A699: 'je 0xa3a6c5',
            0xA3A6A1: 'add ecx, 0x34c',
            0xA3A6AB: 'call 0xc6f260',
            0xA3A6B6: 'add edx, 0x350',
            0xA3A6C0: 'call 0xc6f260',
        },
    )
    instructions(
        c,
        {
            0xA02CEB: 'cmp dword ptr [0x11b6a6c], 0',
            0xA02D1F: 'cmp dword ptr [edx + 0x18], 6',
            0xA02D23: 'jl 0xa02d2f',
            0xA0C409: 'jl 0xa0c418',
            0xA32655: 'cmp dword ptr [0x11b6a6c], 0',
            0xA34592: 'cmp dword ptr [0x11b6a6c], 0',
            0xA345DB: 'cmp dword ptr [0x11b6970], 0',
            0xA0E5D5: 'mov byte ptr [eax + 0x348], 1',
            0xA0E5E2: 'mov dword ptr [ecx + 0x3b4], 0xffffffff',
            0xA0E5F2: 'mov dword ptr [edx + 0x3b8], 0xffffffff',
            0xA0F115: 'cmp dword ptr [0x11b69a8], 0',
            0xA0F11C: 'je 0xa0f1b9',
            0xA0F12C: 'cmp eax, 2',
            0xA0F12F: 'jne 0xa0f15b',
            0xA0F17A: 'mov edx, dword ptr [ecx + 0x1a70]',
            0xA0F1A8: 'mov edx, dword ptr [ecx + 0x1a74]',
            0xA0F1D8: 'mov edx, dword ptr [ecx + 0x1a70]',
            0xA0F206: 'mov edx, dword ptr [ecx + 0x1a74]',
            0xA0F234: 'mov dl, byte ptr [ecx + 0x1a58]',
            0xA0F243: 'je 0xa0f329',
            0xA0F262: 'call 0x57b3c0',
            0xA0F273: 'call 0x57b3e0',
            0xA0F284: 'mov dword ptr [eax + 0x3c0], 0',
            0xA0F293: 'mov edx, dword ptr [ecx + 0x34c]',
            0xA0F29F: 'mov ecx, dword ptr [eax + 0x350]',
            0xA0F2AF: 'call 0x57b2b0',
            0xA0F2B7: 'cmp dword ptr [ebp - 0xc], 0',
            0xA0F2BD: 'push 1',
            0xA0F2C2: 'call 0x57b2b0',
            0xA0F2CD: 'mov dword ptr [eax + 0x3c0], 1',
            0xA0F2DC: 'mov dword ptr [ecx + 0x3c0], 1',
            0xA0F2ED: 'call 0x57b2b0',
            0xA0F2F5: 'cmp dword ptr [ebp - 0xc], 0',
            0xA0F2FB: 'push 6',
            0xA0F300: 'call 0x57b2b0',
            0xA0F30B: 'mov dword ptr [eax + 0x3c0], 6',
            0xA0F31A: 'mov dword ptr [ecx + 0x3c0], 6',
            0xA0F329: 'cmp dword ptr [ebp - 4], 0',
            0xA0F32D: 'jbe 0xa0f353',
            0xA0F32F: 'cmp dword ptr [ebp - 4], 6',
            0xA0F333: 'jae 0xa0f353',
            0xA0F33C: 'call 0x57b2b0',
            0xA0F347: 'mov dword ptr [eax + 0x3c0], 1',
            0xA0F353: 'push 1',
            0xA0F358: 'call 0x57b2b0',
            0xA0F363: 'mov dword ptr [ecx + 0x3c0], 1',
            0xA0F36D: 'cmp dword ptr [ebp - 0x10], 5',
            0xA0F371: 'jbe 0xa0f397',
            0xA0F373: 'cmp dword ptr [ebp - 0x10], 0xb',
            0xA0F377: 'jae 0xa0f397',
            0xA0F380: 'call 0x57b2b0',
            0xA0F38B: 'mov dword ptr [eax + 0x3c0], 6',
            0xA0F397: 'push 6',
            0xA0F39C: 'call 0x57b2b0',
            0xA0F3A7: 'mov dword ptr [ecx + 0x3c0], 6',
            0xA0F3CA: 'call 0x57b3c0',
            0xA0F3DB: 'call 0x57b3e0',
            0xA0F3EC: 'cmp dword ptr [ecx + 0x20], 0',
            0xA0F3F5: 'cmp dword ptr [edx + 0x3c0], 0',
            0xA0F3FC: 'jne 0xa0f422',
            0xA0F401: 'cmp dword ptr [eax], 1',
            0xA0F409: 'mov edx, dword ptr [ebp - 4]',
            0xA0F40C: 'mov dword ptr [ecx + 0x3c0], edx',
            0xA0F41C: 'mov dword ptr [eax + 0x3c0], edx',
            0xA0F427: 'cmp dword ptr [eax + 0x3c0], 0',
            0xA0F42E: 'jne 0xa0f454',
            0xA0F433: 'cmp dword ptr [ecx], 6',
            0xA0F43B: 'mov eax, dword ptr [ebp - 0x10]',
            0xA0F43E: 'mov dword ptr [edx + 0x3c0], eax',
            0xA0F44E: 'mov dword ptr [ecx + 0x3c0], eax',
        },
    )
    witnesses(
        c,
        {
            577243: '6768',
            577244: '6772',
            869450: '6768',
            869451: '6772',
            581370: '== 6',
            581373: '6772',
            581375: '6768',
            581379: 'sub_A02DD0',
            808730: '142',
            808731: '143',
            808738: '142',
            808744: '143',
            818269: 'sub_A39B30',
            833183: '11B6A6C',
            833187: '6768',
            833188: '6772',
            833193: 'sub_C6F800',
            833194: 'sub_C6F800',
            833262: '973',
            833331: '11B6A6C',
            833333: '844',
            833334: '848',
            814701: '840',
            814704: 'sub_A0F0E0',
            814945: '== 2',
            814948: 'sub_A02E00',
            814950: 'sub_A02E20',
            814957: '6744',
            814963: '960',
            814964: '844',
            814965: '848',
            814977: 'if ( v11 != 0 && v11 < 6 )',
            814981: '0xB',
            815000: 'j[240] == 0',
            815003: 'j[240] = v8;',
            815011: 'j[240] = v11;',
            808696: '>= 6',
            830186: '11B6A6C',
            830713: 'if ( dword_11B6A6C != 0 && v51 == 5 )',
            830716: '? 2 : 6',
        },
    )


def sources(c, routes, record):
    lines = [
        '## 兩個人選有三個出處',
        '',
        '主線 6026 的 Room、VSLobby 讀者，各讀兩個 4 B。這裡是輸入起點，不含外層。VSLogic [轉 UI62](primary-receive.md) 不另算一個讀者。',
        *table('畫面', '分派', '函式', '起點', '讀點', 'C 行', '寫點', 'I+'),
    ]
    for layer, fn, start, store in [
        ('Room', 0x80EEF0, 577243, 0x80EF63),
        ('VSLobby', 0xA88DA0, 869450, 0xA88E13),
    ]:
        site, copies = dispatch(c, routes, 6026, fn, (4, 4), scope=layer)
        for j, pc in enumerate(copies):
            rec = (
                layer,
                f'{site:X}',
                f'{fn:X}',
                4 * j,
                f'{pc:X}',
                start + j,
                f'{store + 12 * j:X}',
                6768 + 4 * j,
            )
            record('opening-6026', *rec)
            lines.append(row(*rec))
    for i, values in enumerate(
        (
            (0xA0F17A, 0xA0F1D8, 0x818D00, 0xA02DDD, 0xA02E0A, 0xA3A157, 0xA3A1F4, 0xA3A6AB, 0xA0F293),
            (0xA0F1A8, 0xA0F206, 0x818CC9, 0xA02DE9, 0xA02E2A, 0xA3A19A, 0xA3A203, 0xA3A6C0, 0xA0F29F),
        )
    ):
        sites = [f'{v:X}' for v in values]
        record('opening-keys', i, 6768 + 4 * i, *sites[:4], 568 + 4 * i, *sites[4:8], 844 + 4 * i, sites[-1])
    lines.extend(
        [
            '',
            '1. `A0F0E0` 通常取 I+6768/6772。`11B69A8` 開且 Q=2 改問 `A02E00/20`，取另一物件 +568/572。先前 [818590 的記錄臂](room-transition.md) 在 4760=0、4752=6 才呼 `A02DD0`，不能假設 Q=2 時剛記過。',
            '2. 若 I+6744 非零，又用 L+844/848 覆蓋。`A3A220` 有寫這一對的路：L+973 不等於 1，且 [觀戰 6708 尾段](../peer.md#6708副線關聯的狀態快照候選) 的 `11B6A6C` 開。',
            '3. 寫端 `A39B30` 有相同旗標，從 I 另取。首值只留 1…5，次值只留 6…10，否則各改 1、6。這不是傳遞 P+960 的表。',
            '下表手給 I=(2,8)、記錄=(3,6)、L=(1,7)，並列出若 6744 同時成立會怎樣。不同時點的資料，沒有假定三者都在同一場可得。',
            *table('69A8', 'Q', '6744', '先問', '值', '後用', '值', '鍵 1,2,3,6,7,8 的新序'),
        ]
    )
    for replay, q, special in product(range(2), (1, 2), range(2)):
        inputs = ((2, 8), (3, 6), (1, 7))
        src, raw, use, pair = source(replay, q, special, *inputs)
        out = assign({k: int(k >= 6) for k in SIX}, pair, special)
        tail = src, csv(raw), use, csv(pair), csv(out.values())
        record('opening-sequence', replay, q, special, *map(csv, inputs), *tail)
        lines.append(row(replay, q, special, *tail))
    return lines


def permutations(c, record):
    lines = [
        '## 第一次像交換，下一次呢？',
        '',
        'P 是 [球員記錄](opening-roster.md)，鍵在首 DWORD。`A0E5C0` 先寫 **L+840=1**、+948/+952=−1，再呼 `A0F0E0` 寫 **P+960**。兩個偏移不是同一個物件。',
        '- 6744=0：按上述兩段範圍挑鍵，分寫 1、6。6744 非零：先清整批 +960，改查 L 的兩鍵，找不到才各改查 1、6。只算有實際落點的情形。',
        '- 再只補 +960 **仍為 0** 的 P。P+32=0 且鍵 1 用第一個原選值；P+32 非零且鍵 6 用第二個；其餘用自己的鍵。',
        *table('例', '選值', '6744', 'P 鍵序', '原 +960', '新 +960'),
    ]
    prior = None
    for name, pair, special, keys, carry in [
        ('新建', (2, 8), 0, SIX, False),
        ('再入', (3, 7), 0, SIX, True),
        ('改看 L', (3, 7), 1, SIX, True),
        ('兩側界外', (0, 11), 0, SIX, False),
        ('L 缺兩鍵', (4, 10), 1, SIX, False),
        ('各五人', (5, 10), 0, tuple(range(1, 11)), False),
    ]:
        people = {k: int(k >= 6) for k in keys}
        before = prior if carry else dict.fromkeys(keys, 0)
        prior = assign(people, pair, special, before)
        for key, team in people.items():
            record('opening-swaps', name, csv(pair), csv(keys), special, key, team, before[key], prior[key])
        lines.append(row(name, csv(pair), special, csv(keys), csv(before.values()), csv(prior.values())))
    lines.extend(
        [
            '',
            '「再入」與「改看 L」兩列刻意承接前值。再入例鍵 2、3 都會是 1；只演示局部邏輯，不說真實比賽必定重複。L 缺兩鍵那列的 4、10 雖在一般範圍內，但只有非零臂在這裡依查值是否落空再選。',
            '以下是 `A0E5C0` 的四處直呼；N=I+4752，門檻為 `11B6970` 開 2、關 6。只有第一列固定 6。',
            *table('函式', '呼叫', 'C 行', '所在分支'),
        ]
    )
    for pc, (line, note) in CASES.items():
        require('sub_A0E5C0' in c.lines[line] and c.fn_at(pc) == c.fn(line), 'jump call')
        rec = (f'{c.fn(line):X}', f'{pc:X}', line, note)
        record('opening-jump-sites', *rec)
        lines.append(row(*rec))
    lines.extend(
        [
            '',
            '[站位讀哪一組座標](opening-formation.md) · [6600](opening-full.md) · [6601](opening-half.md)。表：`opening-6026`、`opening-keys`、`opening-sequence`、`opening-swaps`、`opening-jump-sites`。',
        ]
    )
    return lines


def report(c, routes, rx, tx, record, check):
    verify(c, rx, tx)
    document(
        'pairs',
        '跳球先選哪兩個人？6026、記錄與觀戰尾段',
        [sources(c, routes, record), permutations(c, record)],
        check,
    )
