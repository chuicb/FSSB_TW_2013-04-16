"""First role 1, not a closest-player search. Cross the 51B390 predicates with the two PE code lists."""

import re
from collections import Counter

from client import instructions, require, row, table
from creation_ui import csv, witnesses
from opening_pairs import SIX
from passing_probe import hx
from releases import mapping
from steal_clock import late
from steal_probe import document

TABLES = {
    'steal-holder': 'sample order roles firstKey steps B1284 C1424',
    'steal-mask': 'no cmpVA branchVA in544A30 mapped11 result11 early11 late11 early25 late25',
    'steal-targets': 'group no names normal normalVA over3 overVA',
    'steal-paths': 'group mapped normal timed back fake slip excluded lateExcluded',
}
BACK = (2, 1, 3, 4, 8, 9, 10, 11, 5, 7)
ROUTES = {
    '無人': 0x51E64A,
    '未開': 0x51E4B5,
    '一般': 0x51D5F8,
    '背框': 0x51BA02,
    '假動作': 0x51C678,
    '滑停': 0x51D1D1,
    '過三': 0x51B524,
    '未列': 0x51E320,
    '過三未列': 0x51B81A,
}


def first(players):
    """Sequence of (key, C+1444) in the iterator's actual order. None denotes no match."""
    return next((k for k, role in players if role == 1), None)


def eligible(group, no):
    return group in (1, 2, 33) or group == 25 and (114 <= no <= 167 or no in (169, 172))


def route(pair, opened, age, pairs):
    if pair is None:
        return '無人'
    if not opened:
        return '未開'
    g, n = pair
    if late(age):
        ok = pair == (31, 6) or eligible(g, n) or g == 11 and n in pairs
        return '過三' if ok else '過三未列'
    if g == 31 and n in BACK:
        return '背框'
    if g == 11 and n in (73, 74):
        return '假動作'
    if g == 4 and n in (18, 19):
        return '滑停'
    return '一般' if eligible(g, n) else '未列'


def checks25(c):
    asm = c.asm(0x544A30)
    expected = [int(m[1]) for line in c.body(0x544A30) if (m := re.search(r'a1 == (\d+)', line))]
    found = {}
    for i, (va, op, arg) in enumerate(asm):
        if op != 'cmp':
            continue
        reg, x = arg.split(', ')
        no = int(x, 0)
        require(asm[i - 1][1:] == ('movzx', f'{reg}, byte ptr [ebp + 8]'), '544A30 operand')
        require(asm[i + 1][1:] == (('jne', '0x544d38') if no == 167 else ('je', '0x544d34')), f'{va:X} control')
        require(no not in found, 'byte compared twice')
        found[no] = (va, asm[i + 1][0])
    require(list(found) == expected == list(range(114, 168)), '25 comparisons')
    return found


def verify(c):
    instructions(
        c,
        {
            0x51B432: 'mov dword ptr [eax + 0x5dc], 0x15',
            0x51B442: 'call 0x53a960',
            0x51B44A: 'cmp dword ptr [ebp - 0x10], 0',
            0x51B44E: 'je 0x51e64a',
            0x51B460: 'movzx eax, byte ptr [edx + 0x53f]',
            0x51B469: 'je 0x51e4b5',
            0x51B475: 'mov eax, dword ptr [edx + 0x5dc]',
            0x51B484: 'mov al, byte ptr [edx + 0x5e5]',
            0x51B499: 'fld dword ptr [edx + 0x534]',
            0x51B49F: 'fcomp qword ptr [0x111e348]',
            0x51B4AA: 'jne 0x51b99a',
            0x51B4B0: 'cmp dword ptr [ebp - 0x1c], 0x1f',
            0x51B4B4: 'jne 0x51b4bf',
            0x51B4BA: 'cmp eax, 6',
            0x51B4BD: 'je 0x51b524',
            0x51B4BF: 'cmp dword ptr [ebp - 0x1c], 2',
            0x51B4C3: 'je 0x51b524',
            0x51B4C5: 'cmp dword ptr [ebp - 0x1c], 1',
            0x51B4C9: 'je 0x51b524',
            0x51B4CB: 'cmp dword ptr [ebp - 0x1c], 0x21',
            0x51B4CF: 'je 0x51b524',
            0x51B4D1: 'cmp dword ptr [ebp - 0x1c], 0x19',
            0x51B4D5: 'jne 0x51b505',
            0x51B4E2: 'call 0x544a30',
            0x51B4EC: 'jne 0x51b524',
            0x51B4F2: 'cmp eax, 0xa9',
            0x51B4F7: 'je 0x51b524',
            0x51B4FD: 'cmp ecx, 0xac',
            0x51B503: 'je 0x51b524',
            0x51B514: 'call 0x53ec20',
            0x51B51E: 'je 0x51b81a',
            0x51B99A: 'cmp dword ptr [ebp - 0x1c], 0x1f',
            0x51B99E: 'jne 0x51c658',
            0x51B9A8: 'cmp ecx, 2',
            0x51B9AB: 'je 0x51ba02',
            0x51B9B1: 'cmp edx, 1',
            0x51B9B4: 'je 0x51ba02',
            0x51B9BA: 'cmp eax, 3',
            0x51B9BD: 'je 0x51ba02',
            0x51B9C3: 'cmp ecx, 4',
            0x51B9C6: 'je 0x51ba02',
            0x51B9CC: 'cmp edx, 8',
            0x51B9CF: 'je 0x51ba02',
            0x51B9D5: 'cmp eax, 9',
            0x51B9D8: 'je 0x51ba02',
            0x51B9DE: 'cmp ecx, 0xa',
            0x51B9E1: 'je 0x51ba02',
            0x51B9E7: 'cmp edx, 0xb',
            0x51B9EA: 'je 0x51ba02',
            0x51B9F0: 'cmp eax, 5',
            0x51B9F3: 'je 0x51ba02',
            0x51B9F9: 'cmp ecx, 7',
            0x51B9FC: 'jne 0x51c658',
            0x51C658: 'cmp dword ptr [ebp - 0x1c], 0xb',
            0x51C65C: 'jne 0x51d1b1',
            0x51C666: 'cmp ecx, 0x49',
            0x51C669: 'je 0x51c678',
            0x51C66F: 'cmp edx, 0x4a',
            0x51C672: 'jne 0x51d1b1',
            0x51D1B1: 'cmp dword ptr [ebp - 0x1c], 4',
            0x51D1B5: 'jne 0x51d5aa',
            0x51D1BF: 'cmp ecx, 0x12',
            0x51D1C2: 'je 0x51d1d1',
            0x51D1C8: 'cmp edx, 0x13',
            0x51D1CB: 'jne 0x51d5aa',
            0x51D5AA: 'cmp dword ptr [ebp - 0x1c], 2',
            0x51D5AE: 'je 0x51d5f8',
            0x51D5B0: 'cmp dword ptr [ebp - 0x1c], 1',
            0x51D5B4: 'je 0x51d5f8',
            0x51D5B6: 'cmp dword ptr [ebp - 0x1c], 0x21',
            0x51D5BA: 'je 0x51d5f8',
            0x51D5BC: 'cmp dword ptr [ebp - 0x1c], 0x19',
            0x51D5C0: 'jne 0x51e320',
            0x51D5D1: 'call 0x544a30',
            0x51D5DB: 'jne 0x51d5f8',
            0x51D5E1: 'cmp eax, 0xa9',
            0x51D5E6: 'je 0x51d5f8',
            0x51D5EC: 'cmp ecx, 0xac',
            0x51D5F2: 'jne 0x51e320',
            0x53A982: 'call eax',
            0x53A987: 'mov byte ptr [ebp - 0x14], 0',
            0x53A98B: 'mov dword ptr [ebp - 0x10], 1',
            0x53A9A0: 'call 0x57b3c0',
            0x53A9B1: 'call 0x57b3e0',
            0x53A9B9: 'cmp dword ptr [ebp - 8], 0',
            0x53A9BD: 'je 0x53a9db',
            0x53A9C2: 'mov ecx, dword ptr [eax + 0x28]',
            0x53A9C5: 'mov edx, dword ptr [ecx + 0x5a4]',
            0x53A9CE: 'cmp dword ptr [ebp - 0x18], 1',
            0x53A9D2: 'jne 0x53a9d9',
            0x53A9D4: 'mov eax, dword ptr [ebp - 8]',
            0x53A9D7: 'jmp 0x53a9dd',
            0x53A9D9: 'jmp 0x53a9aa',
            0x53A9DB: 'xor eax, eax',
            0x53EC29: 'cmp dword ptr [ebp + 8], 0xb',
            0x53EC2D: 'jne 0x53ec49',
            0x53EC33: 'movzx ecx, byte ptr [ebp + 0xc]',
            0x53EC38: 'call 0x43e160',
            0x53EC40: 'cmp eax, -1',
            0x53EC43: 'je 0x53ec49',
            0x53EC45: 'mov al, 1',
            0x53EC47: 'jmp 0x53ec4b',
            0x53EC49: 'xor al, al',
            0x544D34: 'mov al, 1',
            0x544D36: 'jmp 0x544d3a',
            0x544D38: 'xor al, al',
        },
    )
    witnesses(
        c,
        {
            230969: 'v128 = (float *)sub_53A960((_DWORD **)a1);',
            230970: 'if ( v128 != nullptr )',
            230972: 'if ( *(_BYTE *)(*(_DWORD *)(a1 + 1488) + 1343) != 0 )',
            230974: 'v125 = *(_DWORD *)(*((_DWORD *)v128 + 10) + 1500);',
            230975: 'v126 = *(_BYTE *)(*((_DWORD *)v128 + 10) + 1509);',
            230979: 'if ( v125 == 31',
            230989: '|| v126 == 7) )',
            231244: 'else if ( v125 == 11 && (v126 == 73 || v126 == 74) )',
            231470: 'else if ( v125 == 4 && (v126 == 18 || v126 == 19) )',
            231552: 'else if ( v125 == 2',
            231555: '|| v125 == 25 && (sub_544A30(v126) || v126 == 169 || v126 == 172) )',
            231873: 'else if ( v125 == 31 && v126 == 6',
            231878: '|| sub_53EC20(v125, v126) )',
            244801: 'for ( i = sub_57B3C0(v4, (int)v2); i != 0; i = sub_57B3E0(v4, (int)v2) )',
            244803: 'if ( *(_DWORD *)(*(_DWORD *)(i + 40) + 1444) == 1 )',
            244804: 'return i;',
            244806: 'return 0;',
            246748: 'return a1 == 11 && sub_43E160(a2, &v3) != -1;',
            249863: 'return a1 == 114',
            249916: '|| a1 == 167;',
        },
    )
    return mapping(c), checks25(c)


def report(c, motions, record, check):
    pairs, cmps = verify(c)
    for sample, order, owners in (
        ('取得', SIX, (2,)),
        ('掉球', SIX, ()),
        ('重疊', SIX, (2, 7)),
        ('倒序', SIX[::-1], (2, 7)),
    ):
        roles = [1 if k in owners else 2 if k < 6 else 3 for k in order]
        owner = first(zip(order, roles, strict=True))
        record(
            'steal-holder',
            sample,
            csv(order),
            csv(roles),
            owner,
            len(order) if owner is None else order.index(owner) + 1,
            2,
            6,
        )
    for n in range(256):
        record(
            'steal-mask',
            n,
            *map(hx, cmps.get(n, (None, None))),
            int(n in cmps),
            *pairs.get(n, (None, -1)),
            *(route((g, n), True, t, pairs) for g in (11, 25) for t in (3, 4)),
        )
    rows = table('組', '有名稱的碼對', '一般', '背框', '假動作', '滑停', '未列', '>3 改表後入選')
    counts = Counter()
    for (g, n), options in sorted(motions.items()):
        if g not in (1, 2, 4, 11, 23, 25, 31, 33):
            continue
        x, y = (route((g, n), True, t, pairs) for t in (3, 4))
        counts[g, x] += 1
        counts[g, y] += 1
        record('steal-targets', g, n, csv(s.name for s in options), x, hx(ROUTES[x]), y, hx(ROUTES[y]))
    for g in sorted({g for g, _ in counts}):
        timed, exclude, ordinary, back, fake, slip, other = (
            counts[g, s] for s in ('過三', '過三未列', '一般', '背框', '假動作', '滑停', '未列')
        )
        total = timed + exclude
        require(total == ordinary + back + fake + slip + other, 'two partitions')
        rows.append(row(g, total, ordinary, back, fake, slip, other, timed))
        record('steal-paths', g, total, ordinary, timed, back, fake, slip, other, exclude)
    document(
        'targets',
        '抄誰？先找角色欄 1，再分兩張表',
        [
            [
                '## 不是按距離排名',
                '',
                '`51B442 → 53A960` 用 `57B3C0 / 57B3E0` 巡，取第一個 P+40 指向的角色 +1444=1 的 **P**。這一步不比距離、不對 B+1284，也不沿用[有方向時](steal-keys.md)拿 +1424 查的那筆。`steal-holder` 給定走訪順序和假設的重疊欄作反例，不主張曾同時有兩人拿球。',
                '',
                '查空 `51E64A`、B+1343 零 `51E4B5`，都不查下表。其餘讀的是對方當時的組和 byte 號，非待播號。',
            ],
            [
                '## B+1332 等於 3 還用左表',
                '',
                '| +1332 ≤ 3 | +1332 > 3 |',
                '| --- | --- |',
                '| 1、2、33 全部；25 的 114…167、169、172 → 一般 | 同碼 → 過三 |',
                '| 31 的 1…5、7…11 → 背框 | 31 只收 **6** |',
                '| 11 只收 **73、74** → 假動作 | 11 只收 `53EC20` 真，即 `43E160` 回 0 或 1 的 '
                + str(len(pairs))
                + ' 號 |',
                '| 4 的 18、19 → 滑停 | 不收 |',
                '| 其餘 → 未列，`51E320` | 其餘 → 過三未列，`51B81A` |',
                '',
                '25 的前 54 個比對逐一核 `544A30` 的 C、byte 操作和跳點。11 重用[投籃配對](court-events.md)，**回 0 也算**，如 58→57；73、74 反而回 −1。`steal-mask` 對照所有 256 個 byte。',
                *rows,
                '',
                '此表只數[有名稱](motions.md)的碼對，重名或同碼多選不增加碼對數。不推論狀態可達性。組 23 兩邊都未列，因此即使已等過[+1343](steal-clock.md)，對手還在撿球動作仍不能套一般式。未列也可[交值 0](steal-calls.md)。',
            ],
        ],
        check,
    )
    return pairs
