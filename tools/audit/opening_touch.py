"""Trace the jump-ball results into court_queue's actual 1017 field map, the tick and two notifications."""

from itertools import product

import court_queue
from client import instructions, require, row, single, table
from clocks import number
from creation_ui import witnesses
from opening_probe import compact, direct, document, string
from releases import query_time

TABLES = {
    'opening-touch-calls': 'target caller callVA',
    'opening-1017': 'field kind offset stack gameLoad txArg source line zeroDest nonzeroDest',
    'opening-touch': 'input H116 H132 H136 H140 H108 firstStop output write132 next132',
    'opening-touch-time': 'flag65C0 field132 elapsed92 dt next92 next132',
    'opening-touch-move': 'no field1748 list qSeconds dx dt branch stepX',
    'opening-touch-notices': 'no field1748 L128 ORIGIN direct1272 queue1 replace1284 queue2 call481570 position1072 velocity1144',
}
CALLS = {
    0x511220: (0x52E391, 0x98E760, 0xA18B5D, 0xA5FCD8),
    0x511620: (0x4856A4, 0x962757, 0x969393),
    0x5118D0: (0x52FAC6,),
}
# W is the earlier court-queue report's Q (not a time). Source at this particular v35 call.
FIELDS = {
    0: (1, None, 'P+0*', 225845, 'lookup', 'lookup'),
    8: (13, 13, '0', 225858, 'a14', 'a14'),
    80: (2, 1, '17', 225846, 'C+1500', 'C+1500'),
    84: (3, 2, 'n', 225847, 'C+1509', 'C+1509'),
    88: (4, 3, '510240.a3*', 225848, 'C+1748', 'C+1748'),
}
for i in range(3):
    FIELDS[12 + 4 * i] = (
        (5, None, 6)[i],
        4 + i,
        f'C+{1212 + 4 * i}' if i != 1 else '0',
        225849 + i,
        f'C+{1212 + 4 * i}',
        f'C+{1212 + 4 * i}',
    )
    FIELDS[48 + 4 * i] = (7 + i, 7 + i, ('vx', 'vy', 'vz')[i], 225852 + i, '—', f'C+{1624 + 4 * i}')
    FIELDS[36 + 4 * i] = (
        10 + i,
        10 + i,
        f'C+{1612 + 4 * i}',
        225855 + i,
        f'C+{2144 + 4 * i}',
        f'C+{2144 + 4 * i},C+{1612 + 4 * i}',
    )


def relay(flag, h116, h132, h136, h140, h108):
    key = next((n for n, v in ((116, h116), (132, h132), (136, h136), (140, h140), (108, h108)) if v), None)
    output = flag if key is None else 0
    return key, output, int(bool(output)), 1 if output else h132


def clear(mode, flag, t, dt):
    if mode != 2 or not flag:
        return t, flag
    updated = single(single(t) + single(dt))
    return (0.0, 0) if updated > 1 else (updated, flag)


def movement(no, flag, dx, q, dt):
    """One axis only (z difference zero), unit sign exact; example is not an animation player."""
    if no not in (6, 7) or not flag:
        return 'ORIGIN', None
    if abs(single(dx)) <= single(0.001):
        return 'stay', 0.0
    return 'move', single(single(dt) * single(single(dx) / single(q)))


def notifications(no, flag, phase):
    """State 17, successful event match at both sites; phase sampled at the first one only."""
    yes = int(bool(flag))
    jump = int(no in (6, 7) and yes)
    return 1 - jump, yes, yes, int(yes and phase != 9), yes, jump, 1612 if yes else None, 1624 if yes else None


def verify(c):
    require(
        number(c, 0x111E330) == 1 and number(c, 0x107ED20) == single(0.001) and number(c, 0x107E460) == 1e-8,
        'movement thresholds',
    )
    require([string(c, x) for x in (0x51164E, 0x51174C)] == ['ORIGIN', 'TipIn'], '511620 lookups')
    k = c.u32(0x4863C4 + 16) & 255
    require(c.u32(0x486334 + 4 * k) == 0x485697, '484EC0 case 17')
    instructions(
        c,
        {
            0x510604: 'push 0',
            0x51060C: 'add edx, 0x64c',
            0x51062C: 'mov ecx, dword ptr [ebp - 0x1c]',
            0x510631: 'mov edx, dword ptr [ebp - 0x18]',
            0x510637: 'mov ecx, dword ptr [ebp - 0x14]',
            0x510643: 'add edx, 0x4bc',
            0x51065E: 'mov eax, dword ptr [ebp + 0xc]',
            0x510661: 'push eax',
            0x510662: 'movzx ecx, byte ptr [ebp - 0xd]',
            0x510666: 'push ecx',
            0x510667: 'push 0x11',
            0x51066F: 'mov eax, dword ptr [edx + 0x4e8]',
            0x510675: 'mov ecx, dword ptr [eax]',
            0x510677: 'push ecx',
            0x51068A: 'mov ecx, dword ptr [ecx + 0x5cc]',
            0x510692: 'mov eax, dword ptr [edx + 0x8c]',
            0x510698: 'call eax',
            0xA1E6D5: 'push 0x3f9',
            0xA1E71D: 'call 0x57b2b0',
            0xA1E72E: 'movzx eax, byte ptr [edx + 0x88]',
            0xA1E737: 'je 0xa1e74b',
            0xA1E742: 'cmp dword ptr [edx + 0x568], 0',
            0xA1E749: 'je 0xa1e776',
            0xA1E76E: 'call 0x5807d0',
            0x5807DA: 'mov eax, dword ptr [eax + 0x68]',
            0xA1E773: 'mov dword ptr [ebp + 8], eax',
            0xA1E776: 'cmp dword ptr [0x11b6a68], 0',
            0xA1E87B: 'movzx ecx, byte ptr [ebp + 0x14]',
            0xA1E886: 'call 0xc6f680',
            0xA1E968: 'movzx edx, byte ptr [ebp + 0x14]',
            0xA1E973: 'call 0xc6f680',
            0xA1EA27: 'call 0xa1a8d0',
            0xA56533: 'movzx ecx, byte ptr [eax + 0x74]',
            0xA56539: 'je 0xa56541',
            0xA5653B: 'mov byte ptr [ebp - 0x11], 0',
            0xA56547: 'cmp dword ptr [edx + 0x84], 0',
            0xA5654E: 'jne 0xa5657c',
            0xA56556: 'cmp dword ptr [eax + 0x88], 0',
            0xA5655D: 'jne 0xa5657c',
            0xA56565: 'cmp dword ptr [ecx + 0x8c], 0',
            0xA5656C: 'jne 0xa5657c',
            0xA56574: 'movzx eax, byte ptr [edx + 0x6c]',
            0xA5657A: 'je 0xa56582',
            0xA5657C: 'mov byte ptr [ebp - 0x11], 0',
            0xA56582: 'movzx ecx, byte ptr [ebp - 0x11]',
            0xA56588: 'je 0xa5659a',
            0xA56590: 'mov dword ptr [edx + 0x84], 1',
            0xA565DD: 'movzx eax, byte ptr [ebp - 0x11]',
            0xA565E8: 'call 0xc6f680',
            0xA5687A: 'movzx eax, byte ptr [ebp - 0x11]',
            0xA56885: 'call 0xc6f680',
            0xA5694B: 'call 0xa57890',
            0xA1ECD2: 'fldz',
            0xA1ECD4: 'fstp dword ptr [ecx + 4]',
            0xA4A83F: 'cmp dword ptr [0x11b65c0], 2',
            0xA4A846: 'jne 0xa4a89d',
            0xA4A84E: 'cmp dword ptr [edx + 0x84], 0',
            0xA4A855: 'je 0xa4a89d',
            0xA4A85D: 'fld dword ptr [eax + 0x5c]',
            0xA4A860: 'fadd dword ptr [ebp + 8]',
            0xA4A869: 'fstp dword ptr [ecx + 0x5c]',
            0xA4A872: 'fld dword ptr [edx + 0x5c]',
            0xA4A875: 'fcomp qword ptr [0x111e330]',
            0xA4A87D: 'test ah, 0x41',
            0xA4A880: 'jne 0xa4a89d',
            0xA4A88A: 'fstp dword ptr [eax + 0x5c]',
            0xA4A893: 'mov dword ptr [ecx + 0x84], 0',
            0xA48209: 'mov dword ptr [ecx + 0x84], 0',
            0xA5875D: 'mov dword ptr [eax + 0x84], 0',
        },
    )
    instructions(
        c,
        {
            0x511253: 'mov ecx, dword ptr [ebp + 0x38]',
            0x51125A: 'call 0x57b2b0',
            0x511262: 'cmp dword ptr [ebp - 8], 0',
            0x5112DA: 'call 0x53b4c0',
            0x5112F0: 'movzx eax, byte ptr [edx + 0x543]',
            0x5112F9: 'jne 0x511332',
            0x511307: 'add edx, 0x164',
            0x511328: 'call 0x53b4c0',
            0x511336: 'cmp eax, 6',
            0x511339: 'jne 0x51134f',
            0x51133B: 'mov ecx, dword ptr [ebp + 0x20]',
            0x511352: 'fchs',
            0x51135D: 'fchs',
            0x511368: 'fchs',
            0x51139A: 'call 0x487d60',
            0x5113FA: 'call eax',
            0x511422: 'call 0xb3bac0',
            0x511443: 'cmp dword ptr [ebp + 0x10], 0',
            0x511447: 'je 0x51156f',
            0x511453: 'add ecx, 0x4bc',
            0x511459: 'mov edx, dword ptr [ebp + 0x14]',
            0x511476: 'mov byte ptr [ecx + 0x53a], 1',
            0x511489: 'mov byte ptr [eax + 0x546], 0',
            0x511496: 'mov edx, dword ptr [ebp + 0x10]',
            0x511499: 'mov dword ptr [ecx + 0x6d4], edx',
            0x5114D8: 'mov dword ptr [eax + 0x5dc], ecx',
            0x5114E7: 'mov byte ptr [edx + 0x5e5], al',
            0x5114F3: 'add ecx, 0x658',
            0x5114F9: 'mov edx, dword ptr [ebp + 0x20]',
            0x511510: 'add eax, 0x64c',
            0x511515: 'mov ecx, dword ptr [ebp + 0x2c]',
            0x511575: 'add eax, 0x4bc',
            0x51157A: 'mov ecx, dword ptr [ebp + 0x14]',
            0x511591: 'mov dword ptr [edx + 0x6d4], 0',
            0x5115D4: 'mov dword ptr [eax + 0x5dc], ecx',
            0x5115E3: 'mov byte ptr [edx + 0x5e5], al',
            0x5115EF: 'add ecx, 0x860',
            0x5115F5: 'mov edx, dword ptr [ebp + 0x2c]',
            0x51160E: 'call 0x49dcc0',
            0x485512: 'mov ecx, dword ptr [eax + 0x5dc]',
            0x485524: 'sub edx, 1',
            0x48552D: 'cmp dword ptr [ebp - 0xdc], 0x36',
            0x485540: 'movzx ecx, byte ptr [eax + 0x4863c4]',
            0x485547: 'jmp dword ptr [ecx*4 + 0x486334]',
            0x485698: 'fld dword ptr [ebp + 8]',
            0x4856A4: 'call 0x511620',
            0x51164E: 'push 0x107e5bc',
            0x511687: 'call 0xb3ae20',
            0x511699: 'cmp dword ptr [ecx + 0x5dc], 0x11',
            0x5116A0: 'jne 0x51189d',
            0x5116B3: 'cmp eax, 6',
            0x5116B6: 'je 0x5116ce',
            0x5116C5: 'cmp edx, 7',
            0x5116C8: 'jne 0x51189d',
            0x5116D4: 'cmp dword ptr [eax + 0x6d4], 0',
            0x5116DB: 'je 0x51187e',
            0x5116E7: 'add ecx, 0x860',
            0x5116FE: 'fldz',
            0x51170D: 'add eax, 0x4bc',
            0x511747: 'call 0x53a510',
            0x51174C: 'push 0x107f3a8',
            0x511781: 'movzx edx, byte ptr [ecx + 0x5e5]',
            0x511791: 'call 0x534cf0',
            0x5117A3: 'fcomp qword ptr [0x107ed20]',
            0x5117AB: 'test ah, 0x41',
            0x5117AE: 'jne 0x51187c',
            0x5117B4: 'fld dword ptr [ebp - 0x20]',
            0x5117B7: 'fdivr dword ptr [ebp - 0x1c]',
            0x5117BA: 'fstp dword ptr [ebp - 0x74]',
            0x5117C0: 'fmul dword ptr [ebp - 0x2c]',
            0x5117D2: 'fmul dword ptr [ebp - 0x24]',
            0x5117ED: 'fmul dword ptr [ebp - 0x4c]',
            0x5117FF: 'fmul dword ptr [ebp - 0x44]',
            0x51181D: 'add eax, 0x4bc',
            0x511830: 'fadd dword ptr [ebp - 0x58]',
            0x511844: 'fadd dword ptr [ebp - 0x54]',
            0x511859: 'fadd dword ptr [ebp - 0x50]',
            0x51187C: 'jmp 0x51189b',
            0x511884: 'add edx, 0x4bc',
            0x5118A3: 'add ecx, 0x4bc',
            0x53A524: 'call 0x477f30',
            0x53A529: 'fldz',
            0x53A531: 'call 0x487d10',
            0x53A539: 'fstp dword ptr [edx]',
            0x53A53E: 'call 0x487d60',
            0x477F41: 'fsubr dword ptr [ecx]',
            0x477F4F: 'fsubr dword ptr [eax + 4]',
            0x477F5E: 'fsubr dword ptr [edx + 8]',
            0x487D95: 'fcomp qword ptr [0x107e460]',
            0x487DA0: 'jne 0x487deb',
        },
    )
    instructions(
        c,
        {
            0x52FA94: 'call 0xb323e0',
            0x52FABE: 'je 0x52fad0',
            0x52FAC6: 'call 0x5118d0',
            0x52FADB: 'call 0xb323e0',
            0x52FB05: 'je 0x52fddb',
            0x52FB11: 'cmp dword ptr [edx + 0x5dc], 0x11',
            0x52FB18: 'jne 0x52fb5c',
            0x52FB20: 'cmp dword ptr [eax + 0x6d4], 0',
            0x52FB27: 'je 0x52fb57',
            0x52FB35: 'mov dword ptr [edx + 0x4f8], 1',
            0x52FB45: 'mov ecx, dword ptr [eax + 0x4e8]',
            0x52FB52: 'call 0x4d6650',
            0x4D6A21: 'push 1',
            0x4D6A2F: 'call 0x480650',
            0x4D6A40: 'cmp dword ptr [ecx + 0x80], 9',
            0x4D6A47: 'je 0x4d6a84',
            0x4D6A61: 'mov eax, dword ptr [eax + 0x504]',
            0x4D6A67: 'mov dword ptr [edx + 0x508], eax',
            0x4D6A7E: 'mov dword ptr [edx + 0x504], ecx',
            0x4D6A90: 'mov byte ptr [eax + 0x53f], 0',
            0x5118DA: 'cmp dword ptr [eax + 0x6d4], 0',
            0x5118E1: 'je 0x5119bf',
            0x5118EA: 'mov dword ptr [ecx + 0x5a4], 2',
            0x5118FD: 'call 0x49b2a0',
            0x511905: 'cmp dword ptr [edx + 0x5dc], 0x11',
            0x51190C: 'jne 0x51193c',
            0x511918: 'cmp ecx, 6',
            0x51191B: 'je 0x51192c',
            0x511927: 'cmp eax, 7',
            0x51192A: 'jne 0x51193c',
            0x51192C: 'push 1',
            0x511937: 'call 0x481570',
            0x51193C: 'push 2',
            0x511947: 'call 0x480650',
            0x51194F: 'add eax, 0x64c',
            0x51197D: 'mov eax, dword ptr [edx + 0xe0]',
            0x511983: 'call eax',
            0x511988: 'add ecx, 0x658',
            0x5119B7: 'mov eax, dword ptr [edx + 0xdc]',
            0x5119BD: 'call eax',
            0x48157C: 'mov ecx, dword ptr [eax + 0x574]',
            0x48158F: 'mov eax, dword ptr [edx + 0x30]',
            0x481596: 'call 0x57f3b0',
            0x57F3BA: 'mov eax, dword ptr [eax + 0xb0]',
            0x4815A1: 'mov dl, byte ptr [ebp + 8]',
            0x4815A4: 'mov byte ptr [ecx + 0x84e], dl',
        },
    )
    witnesses(
        c,
        {
            225843: '+ 140)',
            225845: '314',
            225846: '17,',
            225847: 'v24,',
            225848: 'a3,',
            225849: '303',
            225850: '304',
            225851: '305',
            225852: 'v21',
            225853: 'v22',
            225854: 'v23',
            225855: '403',
            225856: '404',
            225857: '405',
            225858: '0);',
            821949: '1017',
            821953: '1384',
            821956: 'LOBYTE(a2)',
            821971: 'v28, a5',
            821986: 'v28, a5',
            822080: 'v23',
            822085: '0.0',
            844930: '116',
            844932: 'v27 = 0',
            844934: '132',
            844935: '136',
            844936: '140',
            844937: '108',
            844939: 'v27 = 0',
            844943: '132',
            844950: 'v27',
            844973: 'v27',
            840533: '11B65C0',
            840536: '> 1.0',
            840539: '132',
            226215: 'a14',
            226224: '1347',
            226226: '== 6',
            226234: '*(float *)&v18 = -*(float *)&a8;',
            226265: 'a4',
            226270: '1338',
            226271: '1350',
            226272: '1748',
            226277: '1624',
            226280: '1612',
            226294: '1748',
            226300: '2144',
            226303: '49DCC0',
            226331: 'ORIGIN',
            226335: '1500',
            226337: '1748',
            226339: '2144',
            226352: 'TipIn',
            226354: '534CF0',
            226356: '0.001',
            226358: 'v19 / v18',
            226372: '1212',
            226379: '1212',
            239930: 'TipOut',
            239933: '5118D0',
            239937: 'TipIn',
            239940: '== 17',
            239942: '1748',
            239944: '1272',
            239945: '4D6650',
            202035: '480650',
            202036: '!= 9',
            202038: '1288',
            202039: '1284',
            226391: '1748',
            226393: '1444',
            226395: '1509',
            226396: '481570',
            226397: '480650',
            226400: '1612',
            226405: '1624',
        },
    )


def join(c, rx, tx, record):
    a = court_queue.ACTIONS[1017]
    w, alt, r, h, _, layout = court_queue.endpoints(c, 1017, a, rx, tx)
    require((w, alt, r, h) == (0xA1E6A0, 0x992130, 0xA1EA60, 0xA56210), '1017 endpoints')
    cases = [court_queue.consume(c, fn, a) for fn in court_queue.SWITCH]
    lines = [
        '## 從 510698 到 511220',
        '',
        'W 是 [動作佇列報告](court-queue.md) 的 Q（層+1024），不是秒。這裡重取 1017 的兩種形狀、三個分派點及兩支 v14 的讀點，沿 **Game** 列出。欄號從 1 起。',
        '來源看 [510240](opening-tip.md) 在 `510698` 交 L.v35；經 `A1E6A0 → A56210 → A1EA60`。若成功找人、入列，狀態為 17 走 `A18B5D → 511220`，按第 4 欄的**回送值**分支。末兩欄只列主要寫入，— 不代表整支函式不讀。',
        *table('欄', '型', 'v35 參數', '來源', 'W+', 'Game 取', 'a4=0', 'a4≠0'),
    ]
    seen = set()

    def add(_, op, state, field, kind, txarg, *rest):
        offset, _, stack, pc, _ = rest[-5:]
        expected, slot, src, line, zero, yes = FIELDS[offset]
        require(
            op == 1017 and state == '17' and (int(field) if field else None) == expected and stack == slot,
            '1017 stack',
        )
        require(txarg == ('a' + str(expected + 1 + (expected >= 6)) if expected else None), 'v35 stack')
        seen.add(offset)
        record('opening-1017', expected, kind, offset, stack, pc, txarg, src, line, zero, yes)
        lines.append(row(field or '—', kind, txarg or '—', src, offset, pc or '—', zero, yes))

    list(court_queue.field_rows(c, 1017, w, r, layout[0][0], a, cases, add))
    require(seen == set(FIELDS), 'all 1017 fields')
    lines += [
        '',
        '- **第一欄**。管理物件 +136 為零，或找到的球員之 C+1384 非零，`A1E76E → 5807D0` 改取管理 +104，再取低 byte。**漏掉的 y** 是 v35 的 a7；接收 W+16 補零。',
        '- **第四欄**。送出才是 [距離等判定](opening-reach.md) 的結果。接收值非零才見 B+1338=1、+1350=0；先讀到的向量寫 C+1624，後一組寫 C+1612。**即使零**仍寫 17:n、C+1212、+2144，並呼 `49DCC0`。',
        '- **末欄**。此呼叫給 0，但 `51125A` 仍拿它查人。找到人有獨立轉向；未找到且 B+1347 非零時，n=6 用第一個三連值，其他取反，再正規化算朝向。這段在 a4 判斷**之前**。',
    ]
    return lines


def host(record):
    lines = [
        '## 兩人各自通過檢查，回來可不同',
        '',
        '`A56210` L844930–844943 依序看 H 的五個欄位，只要有一個不為零就清第 4 欄。以 0/1 枚舉，先停點寫欄位位移。',
        *table('進', '116', '132', '136', '140', '108', '先停', '出', '寫 132', '末 132'),
    ]
    for inputs in product(range(2), repeat=6):
        result = relay(*inputs)
        record('opening-touch', *inputs, *result)
        if sum(inputs[1:]) <= 1 and (inputs[0] or not any(inputs[1:])):
            lines.append(row(*inputs, result[0] or '—', *result[1:]))
    lines += [
        '',
        '例：五欄全零，甲送 1 後 `A56590` 置 H+132=1；中間未重設，乙也送 1，卻在第二個判斷改成 0。**不重設的前提很重要**。',
        '`A48EB0` 尾端 `A4A83F…A4A893` 若走到，另看 `11B65C0=2` 且 H+132 開，才把 Δ 加進 H+92，嚴格大於 1 清兩者。這不是唯一清除點，另見 `A48209`、`A5875D`。',
        *table('65C0', '132', '92', 'Δ', '新 92', '新 132'),
    ]
    for inputs in product((1, 2), range(2), (0.0, 0.875, 1.0), (0.125, 0.25)):
        result = clear(*inputs)
        record('opening-touch-time', *inputs, *result)
        if inputs[1:3] == (1, 0.875):
            lines.append(row(*inputs, *result))
    return lines


def motion(idx, motions, record):
    lines = [
        '## 同樣是 17，更新位置也看 +1748',
        '',
        '`484EC0` 的 17 號分支取 `485697 → 4856A4`；`511620` 先問 `ORIGIN`。只有 17:6/7 且 C+1748 非零才不直接抄 ORIGIN 到 C+1212。',
        '`53A510` 算 C+2144 減 C+1212，y 歸零，取距離 d 和單位向量。`511791` 問 `TipIn` 的 Q 秒，**沒有** [510408 那個減法](opening-tip.md)。d 嚴格大於 0.001f 時，位移是 `Δ × (d/Q × 單位向量)`，分段存單精度。',
        '給定 z 差零，表中 dx 是 x 差；格內是加到原 x 的量，不是終點。',
        *table('n', '1748', '表', 'Q 秒', 'dx', 'Δ', '分支', '加 x'),
    ]
    for n, flag, g, dx, dt in product((1, 5, 6, 7), range(2), 'MF', (-1.0, 0.001, 1.0), (0.03125, 0.125)):
        (choice,) = motions[17, n]
        (clip,) = idx.get(g, choice.name)
        q = query_time(clip.event_time('TipIn'))
        act, x = movement(n, flag, dx, q, dt)
        data = (
            n,
            flag,
            g,
            compact(q) if n in (6, 7) and flag else None,
            dx,
            dt,
            act,
            compact(x) if x is not None else None,
        )
        record('opening-touch-move', *data)
        if g == 'M' and dt == 0.125 and (dx == 1 or (flag and n == 6)):
            lines.append(row(*(z if z is not None else '—' for z in data)))
    return lines


def notices(record):
    lines = [
        '## 事件派到時',
        '',
        '假設 `52EF50` 收到兩個相符鍵，角色都還在同一個 17:n 和給定的 +1748。**不是**依照查詢時間自動執行。表列各處是否寫入或呼叫，不用 0 表示把目標欄位清零。',
        *table(
            'n',
            '1748',
            'L+128',
            '抄 ORIGIN',
            '直寫 1',
            '排 1',
            '改 1284',
            '排 2',
            '481570(1)',
            '位置來自',
            '速度來自',
        ),
    ]
    for n, flag, phase in product((1, 5, 6, 7), range(2), (1, 9)):
        rec = (n, flag, phase, *notifications(n, flag, phase))
        record('opening-touch-notices', *rec)
        if phase == 1 or flag and n == 6:
            lines.append(row(*(v if v is not None else '—' for v in rec)))
    lines += [
        '',
        '1. `TipIn`：C+1748 非零才 `52FB35` **直接寫 B+1272=1**，再 `52FB52 → 4D6650`，內有 `4D6A2F` **排入 1**。L+128 不等於 9 也把 B+1284 移到 +1288，將 P 首鍵寫到 +1284。',
        '2. `TipOut`：`52FAC6 → 5118D0` 還要 +1748 非零才寫 C+1444=2。17:6/7 多 `481570(1)`（經 `57F3B0`、寫所取物件 +2126）。`511947` **排入 2**，球 v56、55 分別從 C+1612、+1624 取三值，參見 [6602 的相同兩槽](opening-start.md)。',
        '所以幾何通過、得到回送 1、播放期間派到事件、球實際換狀態是不同條件。另看 [球狀態](ball-states.md) 的佇列消費。表：`opening-1017`、`opening-touch`、`opening-touch-time`、`opening-touch-move`、`opening-touch-notices`、`opening-touch-calls`。',
    ]
    return lines


def report(c, idx, motions, rx, tx, record, check):
    verify(c)
    direct(c, 'opening-touch-calls', CALLS, record)
    document(
        'touch',
        '從 1017 到 TipIn、TipOut：誰能讓球離手',
        [join(c, rx, tx, record), host(record), motion(idx, motions, record), notices(record)],
        check,
    )
