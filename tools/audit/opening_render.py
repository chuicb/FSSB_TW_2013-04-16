"""Pair the local 6601 projection with Render 1's command 2, then verify how P+44 uses it."""

from math import pi

from client import instructions, require, row, single, table
from clocks import number
from creation_ui import witnesses
from opening_pairs import SIX
from opening_probe import document, sites, string
from opening_return import NOTICE, PERSON, angle
from room_entry import resource
from room_probe import destination
from timelines import decimal

TABLES = {
    'opening-render-dispatch': 'id code lookupVA local sendVA line command vtable v1 arm callVA handler',
    'opening-render-fields': 'field start step width readVA line local firstUse',
    'opening-render-people': 'case layout4760 leader step start key P32 selected same piOver2 turn branch attach1812 last1812',
    'opening-render-hold': 'literalVA name callVA group no choiceVA list source index rate frames events',
}
READ = 0x5E26A0
MOCK = (('six', 2, SIX), ('sixB', 7, SIX), ('localOrder', 2, (3, 1, 8, 7, 6, 2)))


def turn(quarter):
    """Use only the two positive stored angles; do not substitute 90 and 270 degree floats."""
    require(quarter in (1, 3), 'render angle')
    return int(single(quarter * pi / 2) / pi / 2 * 65536)


def example(layout, leader, people):
    """One complete iterator with separate, stable P lookups and a common render object."""
    teams = dict(people)
    require(leader in teams and len(teams) == len(people), 'render people')
    last = None
    for i, (key, team) in enumerate(people):
        same = teams[leader] == team
        saved = angle(layout, same, team)[1]
        if same:
            last = key
        yield (
            i + 1,
            4 + 24 * i,
            key,
            team,
            int(key == leader),
            int(same),
            saved,
            turn(saved),
            '926CA0' if same else '925250',
            key if same else None,
            last,
        )


def verify(c):
    for vt, index, fn in (
        (0x10B9FCC, 11, 0xB24F80),
        (0x10B9FCC, 12, 0xB24FA0),
        (0x10BA2D0, 7, 0xB1FF30),
        (0x10BA2D0, 10, 0xB1FFB0),
        (0x1086FF8, 1, 0x5E2520),
        (0x10A99E4, 18, 0xB47E40),
        (0x10A99E4, 37, 0xB46560),
    ):
        require(c.u32(vt + 4 * index) == fn, f'{vt:X} v{index}')
    require(c.u32(0x5E2668 + 4 * 2) == 0x5E2559 and sites(c, 0x5E2520, READ) == (0x5E2565,), 'Render 1 v1(2)')
    require([number(c, va) for va in (0x111E380, 0x111E350, 0x107DD48)] == [pi, 2, 65536], 'turn literals')
    instructions(
        c,
        {
            0xA32841: 'call 0x580b80',
            0xA32846: 'mov dword ptr [ebp - 0x2020], eax',
            0xA3288C: 'lea ecx, [ebp - 0x2018]',
            0xA32892: 'mov dword ptr [ebp - 0x203c], ecx',
            0xA32898: 'push 4',
            0xA3289A: 'lea edx, [ebp - 0x2020]',
            0xA328A8: 'call 0xfe0cc4',
            0xA328B6: 'add ecx, 4',
            0xA328E4: 'cmp dword ptr [ebp - 0x2034], 6',
            0xA328EB: 'jne 0xa3292b',
            0xA328ED: 'mov edx, dword ptr [ebp - 0x203c]',
            0xA328F3: 'lea eax, [ebp - 0x2018]',
            0xA328F9: 'sub edx, eax',
            0xA32903: 'push 2',
            0xA32905: 'mov edx, dword ptr [ebp - 0x202c]',
            0xA3290D: 'mov ecx, dword ptr [ebp - 0x202c]',
            0xA32913: 'mov edx, dword ptr [eax + 4]',
            0xA32916: 'call edx',
            0xA34689: 'mov eax, dword ptr [ebp - 0x2028]',
            0xA34691: 'mov ecx, dword ptr [ebp - 0x2028]',
            0xA34697: 'mov eax, dword ptr [edx + 4]',
            0xA3469A: 'call eax',
            0xA3487E: 'mov ecx, dword ptr [ebp - 0x2028]',
            0xA34886: 'mov ecx, dword ptr [ebp - 0x2028]',
            0xA3488C: 'mov eax, dword ptr [edx + 4]',
            0xA3488F: 'call eax',
            0x5E12D5: 'mov dword ptr [ecx], 0x1086ff8',
            0x5E2529: 'mov eax, dword ptr [ebp + 8]',
            0x5E252F: 'cmp dword ptr [ebp - 0x20], 6',
            0x5E2533: 'ja 0x5e265f',
            0x5E253C: 'jmp dword ptr [ecx*4 + 0x5e2668]',
            0x5E2559: 'movzx ecx, word ptr [ebp + 0x10]',
            0x5E255D: 'push ecx',
            0x5E255E: 'mov edx, dword ptr [ebp + 0xc]',
            0x5E2561: 'push edx',
            0x5E2565: 'call 0x5e26a0',
            0x5E26A9: 'push 0xf',
            0x5E26C2: 'call 0xb7e8c0',
            0x5E26C7: 'mov ecx, dword ptr [ebp + 8]',
            0x5E26CA: 'mov dword ptr [ebp - 4], ecx',
            0x5E26E8: 'mov dword ptr [ebp - 0x24], 0',
            0x5E26F4: 'add edx, 1',
            0x5E26FA: 'mov eax, dword ptr [ebp - 0x24]',
            0x5E26FD: 'cmp eax, dword ptr [ebp - 0x1c]',
            0x5E2700: 'jge 0x5e280f',
            0x5E27A8: 'mov ecx, dword ptr [ebp - 0x20]',
            0x5E27AB: 'push ecx',
            0x5E27BA: 'mov eax, dword ptr [edx + 0x30]',
            0x5E27BD: 'call eax',
            0x5E27BF: 'mov ecx, eax',
            0x5E27C1: 'call 0x57b2b0',
            0xB24FAA: 'mov eax, dword ptr [eax + 0x14]',
            0xB24FB0: 'ret',
            0x57B2B9: 'mov eax, dword ptr [ebp + 8]',
            0x5E27CC: 'mov edx, dword ptr [ecx + 0x2c]',
            0x5E27CF: 'mov dword ptr [ebp - 0x28], edx',
            0x5E27D2: 'lea eax, [ebp - 0x18]',
            0x5E27D5: 'push eax',
            0x5E27DE: 'mov eax, dword ptr [edx + 0x48]',
            0x5E27E1: 'call eax',
            0x5E27E4: 'fld dword ptr [ebp - 0xc]',
            0x5E27E7: 'fstp dword ptr [esp]',
            0x5E27ED: 'call 0x925270',
            0x5E27F2: 'cmp dword ptr [ebp - 8], 0',
            0x5E27F6: 'je 0x5e2802',
            0x5E27FB: 'call 0x926ca0',
            0x5E2800: 'jmp 0x5e280a',
            0x5E2805: 'call 0x925250',
            0x5E280A: 'jmp 0x5e26f1',
        },
    )
    instructions(
        c,
        {
            0x579745: 'call 0x916ef0',
            0x579772: 'mov dword ptr [ecx + 0x2c], edx',
            0x916F2A: 'mov dword ptr [eax], 0x10a99e4',
            0x916F33: 'mov dword ptr [ecx + 0x5e0], 0x10a9994',
            0x916FCB: 'mov dword ptr [ecx + 0x1ad8], 0',
            0xB47F86: 'add edx, 0xc',
            0xB47F9A: 'fstp dword ptr [eax + 0x54]',
            0xB47FA9: 'fstp dword ptr [edx + 0x58]',
            0xB47FB8: 'fstp dword ptr [ecx + 0x5c]',
            0xB47FC6: 'mov dword ptr [ecx], edx',
            0xB47FCB: 'mov dword ptr [ecx + 4], edx',
            0xB47FD1: 'mov dword ptr [ecx + 8], eax',
            0xB483EE: 'add ecx, 0xc',
            0xB48402: 'fstp dword ptr [edx + 0x54]',
            0xB48411: 'fstp dword ptr [ecx + 0x58]',
            0xB48420: 'fstp dword ptr [eax + 0x5c]',
            0xB4842E: 'mov dword ptr [eax], ecx',
            0xB48433: 'mov dword ptr [eax + 4], ecx',
            0xB48439: 'mov dword ptr [eax + 8], edx',
            0x925280: 'fld dword ptr [ebp + 8]',
            0x925283: 'fdiv qword ptr [0x111e380]',
            0x925289: 'fdiv qword ptr [0x111e350]',
            0x92528F: 'fmul qword ptr [0x107dd48]',
            0x925295: 'call 0xfe0cf0',
            0x9252AE: 'mov edx, dword ptr [ebp - 8]',
            0x9252B1: 'mov dword ptr [eax + 4], edx',
            0x9252C2: 'mov edx, dword ptr [eax + 0x94]',
            0x9252C8: 'call edx',
            0xB46595: 'cmp dword ptr [eax + 0x5dc], 0',
            0xB4659C: 'jl 0xb467d1',
            0xB467D7: 'add edx, 0x598',
            0xB467E2: 'mov ecx, dword ptr [ebp + 0xc]',
            0xB467E5: 'mov dword ptr [edx + 4], ecx',
            0xB4684D: 'call 0xb48450',
            0x92525A: 'mov dword ptr [eax + 0x1ad8], 0',
            0x926CCB: 'call 0x9251f0',
            0x92520D: 'mov eax, dword ptr [edx + 0x30]',
            0x925210: 'call eax',
            0x925214: 'call 0x57f3b0',
            0x57F3BA: 'mov eax, dword ptr [eax + 0xb0]',
            0x92521C: 'mov dword ptr [ecx + 0x1ad8], eax',
            0x925225: 'cmp dword ptr [edx + 0x1ad8], 0',
            0x92522C: 'je 0x925240',
            0x925231: 'push eax',
            0x92523B: 'call 0x915bb0',
            0x915BBA: 'mov ecx, dword ptr [ebp + 8]',
            0x915BBD: 'mov dword ptr [eax + 0x714], ecx',
            0x926CD0: 'push 0',
            0x926CD5: 'mov ecx, dword ptr [eax + 0x1ad8]',
            0x926CDB: 'call 0x9163b0',
            0x9163B7: 'cmp dword ptr [ebp + 8], 1',
            0x9163BB: 'jne 0x9163de',
            0x9163E1: 'mov dword ptr [eax + 0x770], 0',
            0x926CE0: 'push 0x1078e3c',
            0x926CE8: 'call 0xb323e0',
            0x926CFE: 'fld1',
            0x926D0C: 'call 0x926a40',
            0x926ACC: 'call 0x927330',
            0x926B06: 'call 0xb40680',
        },
    )
    witnesses(
        c,
        {
            830240: '580B80',
            830242: 'v7 + 28',
            830243: 'v45 = Src;',
            830250: '(*(_DWORD *)v40 + 4))(v40, 2, &v45, (_BYTE *)v36 - (_BYTE *)&v45);',
            830621: 'v16 + 28',
            830727: '(*(_DWORD *)v53 + 4))(v53, 2, &v57, (_BYTE *)v46 - (_BYTE *)&v57);',
            830750: '(*(_DWORD *)v53 + 4))(v53, 2, &v57, (_BYTE *)v46 - (_BYTE *)&v57);',
            333071: 'CRenderLayer_Game::',
            333081: 'case 2',
            333082: '5E26A0',
            333135: 'Src = a2',
            333141: 'i >= v10',
            333155: 'v9',
            333156: '57B2B0',
            333158: '+ 72',
            333159: '925270',
            333160: 'v13 == 0.0',
            333161: '925250',
            333163: '926CA0',
            942288: 'this + 5',
            696700: 'CRenderCharacter',
            696702: '376',
            959941: 'this + 96',
            959943: '104',
            959944: 'this + 12',
            959946: 'this + 20',
            959999: 'this + 96',
            960001: '104',
            960002: 'this + 12',
            960004: 'this + 20',
            703842: '+ 148',
            703845: '65536.0',
            959276: '1500',
            959279: '1436',
            703835: '1718',
            703826: '6872',
            703828: '915BB0',
            704618: '9251F0',
            704619: '9163B0',
            704620: 'B_STAND_HOLD_1',
            704622: '926A40',
            704542: 'B40680',
            695970: '453',
            696240: 'a2 == 1',
            696248: '476',
        },
    )


def dispatch(c, record):
    lines = [
        '## 先分物件再分命令',
        '',
        '同一個系統 v11 取到資源系統後，查 [v7 的 Render 表](room-layers.md) 用 1，不是查 v11 的 Interface 表用 5。下表只列 Game 在 [6600](opening-full.md) 和 [6601](opening-return.md) 中交給前者的四個條件。',
        *table('來源', '首碼', '查鍵 1', '存到', '呼 v1(2)', 'C 行', '在這裡拼的內容'),
    ]
    for op, n, pc, source in (
        (6600, 6, 0xA32871, 830250),
        (6601, 6, 0xA33CCB, 830727),
        (6601, 13, 0xA33CCB, 830727),
        (6601, 7, 0xA33CCB, 830750),
    ):
        local = resource(c, pc, 1, 7)
        expected = '202C' if op == 6600 else '2028'
        require(local == f'dword ptr [ebp - 0x{expected.lower()}]', 'render pointer')
        call = 'A32916' if op == 6600 else NOTICE[n]
        args = op, n, f'{pc:X}', f'EBP-{expected}', call, source
        record('opening-render-dispatch', *args, 2, '1086FF8', '5E2520', '5E2559', '5E2565', '5E26A0')
        lines.append(row(*args, '4 B 計數' if op == 6600 else '4 B 計數、逐人各 24 B'))
    lines += [
        '',
        '`5E12D5` 寫的虛表 `1086FF8`，v1 是 `5E2520`。命令 2 查 `5E2668` 的第 2 格（從 0 起），落在 `5E2559`，不是實體順序的第三段。`5E2565` 轉 `5E26A0`。',
        '第一列只核對提交處。前面九個 [Host 選路點](opening-reset.md) 未見 6600(6)，不把它當作通常開球。以下只代入 **6601 且兩次列舉人數相符、均可查回** 的情形。',
    ]
    return lines


def fields(c, record):
    lines = [
        '## 先取位置，再用角度，最後看同隊旗',
        '',
        '以下七個欄名和起點對 `opening-return-copy`。表頭起點自整段算，其餘自每個人的起點算；第 i 人起點是 `4+24i`。`5E26D7` 取的是 Game 保留的原計數。',
        *table('欄', '起點', '列距', '複製點', 'C 行', '暫存', '用途'),
    ]
    code = c.asm(READ)
    copies = [i for i, (_, op, z) in enumerate(code) if (op, z) == ('call', '0xfe0cc4')]
    dest = (0x1C, 0x20, 0xC, 0x18, 0x14, 0x10, 8)
    for j, (i, name, off, line, src, use, label) in enumerate(
        zip(
            copies,
            ('count', *PERSON),
            dest,
            (333136, 333143, 333145, 333147, 333149, 333151, 333153),
            ('v10 = *a2', 'v9 =', 'v12 =', 'v11[0]', 'v11[1]', 'v11[2]', 'v13 ='),
            ('5E26FD', '5E27A8', '5E27E4', '5E27D2', '5E27D2', '5E27D2', '5E27F2'),
            ('列舉上限', '查 P', '給 925270', '三值地址交 v18', '同一組', '同一組', 'DWORD 比 0'),
            strict=True,
        )
    ):
        witnesses(c, {line: src})
        pc = code[i][0]
        reg = 'ecx' if j == 0 else 'eax'
        require(
            destination(code, i, {}) == ('EBP', -off, 0)
            and code[i - 5][1:] == ('push', '4')
            and code[i - 4][1:] == ('mov', f'{code[i - 3][2]}, dword ptr [ebp - 4]')
            and code[i - 3][1] == 'push'
            and code[i + 2][1:] == ('mov', f'{reg}, dword ptr [ebp - 4]')
            and code[i + 3][1:] == ('add', f'{reg}, 4')
            and code[i + 4][1:] == ('mov', f'dword ptr [ebp - 4], {reg}'),
            f'{pc:X} render copy',
        )
        start, step = max(j - 1, 0) * 4, 24 if j else 0
        local = f'EBP-{off:X}'
        record('opening-render-fields', name, start, step, 4, f'{pc:X}', line, local, use)
        lines.append(row(name, start, step, f'{pc:X}', line, local, label))
    lines += [
        '',
        '- L333143、333153 都顯示 float。PE 中首鍵是 `5E27AB` 的 DWORD push，中間的系統 v12（`B24FA0`，`ret`）只取管理物件，鍵仍留給 `5E27C1 → 57B2B0`。末欄也用整數 `cmp`。不是拿浮點數當球員鍵。',
        '- 用 P+44 所指物件 D。[建構呼叫](opening-roster.md) 雖印 `DGrpActor`，`916F2A` 在偏移 0 寫 `CRenderCharacter` 虛表 `10A99E4`，+1504 是另一張。`5E27E1` 呼 D.v18 `B47E40`，兩臂都寫 D+96 和 D+12 起的三值。',
        '- `5E27ED → 925270` 用單精度角度除 π、除 2、乘 65536，轉整數後交 D.v37 `B46560` 的中間參數。D+1500 為負時直寫 D+1436，另一臂還做變換。以下為傳入值，不報畫面角度。',
    ]
    return lines


def render_ball(c):
    # As in 5E27BD, System.v12 has no stack argument. The earlier push survives across it.
    require(resource(c, 0x5E31DF, 0, 10) == 'dword ptr [ebp - 0x9c]', 'Render loading Host')
    require(string(c, 0x581CC4) == 'ball.bml', 'stage ball file')
    instructions(
        c,
        {
            0x6EA20D: 'call 0x5e3020',
            0x5E3188: 'mov edx, dword ptr [eax + 0x5c]',
            0x5E3199: 'cmp dword ptr [eax + 0x1284], 0x40',
            0x5E31A0: 'jne 0x5e31cc',
            0x5E31C7: 'jmp 0x5e32a4',
            0x5E3226: 'mov ecx, dword ptr [ebp - 0x9c]',
            0x5E322C: 'add ecx, 0x118',
            0x5E3232: 'mov dword ptr [ebp - 0x98], ecx',
            0x5E3264: 'mov edx, dword ptr [ebp - 0x98]',
            0x5E326A: 'push edx',
            0x5E3273: 'mov eax, dword ptr [edx + 0x30]',
            0x5E3276: 'call eax',
            0x5E3278: 'mov ecx, eax',
            0x5E327A: 'call 0x5816c0',
            0xA44FCF: 'add ecx, 0x118',
            0xA44FD5: 'call 0x47f9d0',
            0x5816E8: 'mov dword ptr [ebp - 0x1ac], ecx',
            0x581CC4: 'push 0x1082da4',
            0x581D1B: 'call 0x58e1d0',
            0x581D29: 'cmp dword ptr [ebp - 0x28], 0',
            0x581D35: 'je 0x581dd1',
            0x581D3B: 'push 0x850',
            0x581D61: 'call 0x913b50',
            0x581D66: 'mov dword ptr [ebp - 0x208], eax',
            0x581D78: 'mov edx, dword ptr [ebp - 0x208]',
            0x581D7E: 'mov dword ptr [ebp - 0x98], edx',
            0x581D88: 'mov eax, dword ptr [ebp - 0x1ac]',
            0x581D8E: 'mov ecx, dword ptr [ebp - 0x98]',
            0x581D94: 'mov dword ptr [eax + 0xb0], ecx',
            0x913B8A: 'mov dword ptr [eax], 0x10a975c',
            0x913B93: 'mov dword ptr [ecx + 0x5e0], 0x10a970c',
            0x581DB2: 'mov eax, dword ptr [ebp + 8]',
            0x581DB5: 'push eax',
            0x581DBC: 'mov edx, dword ptr [ecx + 4]',
            0x581DBF: 'push edx',
            0x581DC6: 'mov ecx, dword ptr [eax + 0xb0]',
            0x581DCC: 'call 0x913e60',
            0x913ED8: 'mov ecx, dword ptr [ebp + 0xc]',
            0x913EDB: 'mov dword ptr [eax + 0x71c], ecx',
        },
    )
    witnesses(
        c,
        {
            450435: 'sub_5E3020',
            333489: '+ 4740) == 64',
            333497: 'pHostLayer',
            333499: 'v12 + 280',
            333502: 'v13',
            333503: 'v4, 0',
            282151: 'ball.bml',
            282155: '58E1D0',
            282159: '0x850u',
            282162: 'CRenderBall',
            282168: 'v45[44]',
            282172: '913E60',
            694965: 'CRenderBall',
            695142: 'v49[455] = a3',
        },
    )
    return [
        '## V 從哪裡來',
        '',
        '[Loading 的 6EA20D](room-complete.md) 呼 `5E3020`。F=64 略過以下分支；其餘經資源表 v10(0) 取得 Host。`5E322C` 加 280。這是 [H 內嵌的邏輯球](clocks.md)。',
        'L333502–333503 似乎把 H+280 交給系統 v12，下一個參數卻寫 0。仍以 `B24FA0` 的 `ret` 對讀：`5E326A` 壓入的指標留給 `5E327A → 5816C0`。',
        '在 [場地 ball.bml](../asset-loading.md#不要把球籃框環境的缺口混入-nsf) 讀到物件且配置成功的分支，`581D61 → 913B50` 寫 `CRenderBall` 主虛表 `10A975C`，`581D94` 將它存到球員管理物件 +176，這才是下表的 V。`581DB2 → 581DCC → 913EDB` 還把前述引數存入 **V+1820**。切勿直接把 V 當成那顆邏輯球。',
    ]


def actors(record):
    lines = [
        '## 一人被選，三人都走到同一個動作名',
        '',
        '以 [六人鍵例](opening-half.md) 為準，選中鍵 2 或 7。假設 Game 重列時和 Render 查到的 P 相同，管理物件 +176 指向同一個非空物件 V。表取 K=1，次序改動的例子只改本機列舉序。',
        *table(
            '例',
            '序',
            '起點',
            '鍵',
            '隊',
            '選中',
            '同隊',
            '角度 / (π/2)',
            'v37 中值',
            '末臂',
            'V+1812 最後指向哪位的 D',
        ),
    ]
    for case, key, keys in MOCK:
        for k in (0, 1):
            for data in example(k, key, [(p, int(p >= 6)) for p in keys]):
                record('opening-render-people', case, k, key, *data)
                if k and (case == 'six' or data[0] == 6):
                    lines.append(row(case, *data[:-2], data[-1] or '—'))
    lines += [
        '',
        '1. 末欄為 0，`5E2805 → 925250` 清 **這位 D+6872**，沒有在此清 V+1812。',
        '2. 末欄非零，`5E27FB → 926CA0 → 9251F0` 經 `57F3B0` 取 V，存到 D+6872；V 非空才 `915BB0` 寫 V+1812 指回 D。又 `9163B0(V,0)` 寫 V+1904=0。',
        '3. 因此只計這幾個寫點，six 最後一位同隊的是鍵 **3**；localOrder 改成鍵 **2**。不是找最後一個 `selected=1`。這不是在改 [B+1284 的持球鍵](opening-touch.md)。',
    ]
    return lines


def hold(c, idx, motions, record):
    label = string(c, 0x926CE0)
    (chosen,) = motions[1, 1]
    require(label == chosen.name == 'B_STAND_HOLD_1' and chosen.condition == 'direct', 'same literal as 1:1')
    lines = [
        '## 兩處同名，不是同一個呼叫',
        '',
        f'`926CA0` 還會在 `926CE0` 直接拿 `{label}`，`926D0C → 926A40`，給 1.0，再在 `926B06` 呼 `B40680`。用 [1:1 的選名](motions.md) 及場上兩份清單對照：',
        *table('表', '1:1 選名點', '同名段', '幀數', '幀率', '事件數'),
    ]
    for g in 'MF':
        (clip,) = idx.get(g, label)
        record(
            'opening-render-hold',
            '926CE0',
            label,
            '926D0C',
            1,
            1,
            f'{chosen.va:X}',
            g,
            clip.source,
            clip.index,
            decimal(clip.rate),
            clip.frames,
            len(clip.events),
        )
        lines.append(row(g, f'{chosen.va:X}', clip.key, clip.frames, decimal(clip.rate), len(clip.events)))
    lines += [
        '',
        '不是說 `5E26A0` 呼叫了 1:1 選名器。[站位的 v78](opening-formation.md) 也不能由同名推定已播放。即使有三次取用動作名，最終可見狀態、呼叫成敗與球權仍是不同問題。',
        '表：`opening-render-dispatch`、`opening-render-fields`、`opening-render-people`、`opening-render-hold`。',
    ]
    return lines


def report(c, idx, motions, record, check):
    verify(c)
    document(
        'render',
        'Render 1 的命令 2：誰真的用到這 148 B',
        [dispatch(c, record), fields(c, record), render_ball(c), actors(record), hold(c, idx, motions, record)],
        check,
    )
