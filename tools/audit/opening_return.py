"""6601 Game: the +957 skip, local roster made after positioning, turn calls and UI5."""

from itertools import pairwise, product
from math import pi

from client import instructions, require, row, single, table
from creation_ui import csv, witnesses
from opening_probe import document, sites, slot
from opening_vectors import value
from room_probe import dispatch

TABLES = {
    'opening-return-gates': 'layer slot handler test957 skipVA set128 headerVA rowVA early',
    'opening-return-copy': 'branch field start line va source',
    'opening-return-angle': 'layout4760 selectedTeam P32 branch firstVA firstAngle savedAngle secondVA secondAngle same',
    'opening-return-size': 'code headerCount localCount resolved firstBytes secondRows madeBytes notice2Bytes noticeVA',
    'opening-return': 'code layout4760 selectedTeam localTeam clear908 notice2VA may1245 v9VA turnVA call578400 value5785D0 ui5',
}
GAME = 0xA32A90
LAYERS = (
    ('Game', GAME, 0xA32AB3, 0xA32ABE, 0xA32AC9, None),
    ('GamePractice', 0x9A0FE0, 0x9A1003, 0x9A100E, 0x9A1019, None),
    ('GamePlayGround', 0x97FB00, 0x97FB23, 0x97FB2E, 0x97FB39, '97FCE8'),
)
# Ranges cover one complete physical sequence each. A duplicated C else arm has two machine-code copies.
BRANCHES = (0xA33E80, 0xA33F7A, 0xA34074, 0xA34232, 0xA34352, 0xA34472, 0xA3458D)
LINES = (
    (830649, 830652, 830654, 830656, 830658),
    (830644, 830652, 830654, 830656, 830658),
    (830664, 830666, 830668, 830670, 830672),
    (830684, 830686, 830688, 830690, 830692),
    *((830699, 830701, 830703, 830705, 830707),) * 2,
)
CODES = (2, 5, 6, 7, 13)
PERSON = ('key', 'angle', 'x', 'y', 'z', 'same')
NOTICE = {6: 'A3469A', 13: 'A3469A', 7: 'A3488F'}


def branch(k, same, team):
    return (0 if same else 3) + (int(bool(team)) if k in (1, 2) else 2)


def angle(k, same, team):
    if k in (1, 2) and same:
        x = 1 if team else 3
        return x, x, None
    use_three = not team if k in (1, 2) else same
    saved = 3 if use_three else 1
    return 1, saved, saved


def lengths(code, count, local, resolved):
    require(min(count, local) >= 0, 'roster length example')
    n = local if resolved else 0
    b = 4 + 24 * n
    pc = NOTICE.get(code)
    return 12 + 20 * count, n, b, b if pc else None, pc


def commands(code, layout, selected, own):
    side = code in (6, 7) and layout == 1 and selected is not None and own is not None and selected != own
    notice = NOTICE.get(code)
    return (
        int(bool(notice or code == 5)),
        notice,
        int(code in (6, 13)),
        'A34973' if code == 5 else None,
        'A34984',
        int(side),
        int(own == 0) if side else None,
        ('7,' if code == 5 else '') + '3,4,2',
    )


def verify(c, routes):
    require(
        dispatch(c, routes, 7063, 0xA2D2A0, (4, 15), scope='GameLogic') == (0xA28F45, (0xA2D2F2, 0xA2D30D)),
        '7063',
    )
    require(c.u32(0x1082624 + 4 * 35) == 0x47C800, 'character v35')
    instructions(
        c,
        {
            0xA0B90A: 'mov byte ptr [edx + 0x3bd], 0',
            0xA2D2D1: 'movzx eax, byte ptr [0x11b13cc]',
            0xA2D2D8: 'cmp eax, 1',
            0xA2D2DB: 'jne 0xa2d2e2',
            0xA2D2DD: 'jmp 0xa2d51c',
            0xA2D34E: 'cmp dword ptr [ecx + 0xc], 0x10',
            0xA2D352: 'jne 0xa2d359',
            0xA2D354: 'jmp 0xa2d4f3',
            0xA2D4F9: 'mov byte ptr [edx + 0x3bd], 1',
            0xA32AB3: 'movzx ecx, byte ptr [eax + 0x3bd]',
            0xA32ABC: 'je 0xa32ac3',
            0xA32ABE: 'jmp 0xa34aa8',
            0xA32AC9: 'mov dword ptr [edx + 0x80], 2',
            0x97FB23: 'movzx ecx, byte ptr [eax + 0x3bd]',
            0x97FB2C: 'je 0x97fb33',
            0x97FB2E: 'jmp 0x981238',
            0x97FB39: 'mov dword ptr [edx + 0x80], 2',
            0x97FCD4: 'call 0x57b2b0',
            0x97FCDF: 'cmp dword ptr [ebp - 0x207c], 0',
            0x97FCE6: 'jne 0x97fced',
            0x97FCE8: 'jmp 0x981238',
            0x9A1003: 'movzx ecx, byte ptr [eax + 0x3bd]',
            0x9A100C: 'je 0x9a1013',
            0x9A100E: 'jmp 0x9a25e8',
            0x9A1019: 'mov dword ptr [edx + 0x80], 2',
            0xA32BE9: 'cmp dword ptr [ebp - 8], 1',
            0xA32BF5: 'mov dword ptr [ebp - 0x202c], eax',
            0xA33B5C: 'mov dword ptr [ebp - 0x202c], 0',
            0xA33C8E: 'mov ecx, dword ptr [ebp - 0x202c]',
            0xA33C9B: 'call 0x57b2b0',
            0xA33CCB: 'push 1',
            0xA33CDE: 'call eax',
            0xA33CE6: 'lea ecx, [ebp - 0x2018]',
            0xA33CEC: 'mov dword ptr [ebp - 0x2044], ecx',
            0xA33CF2: 'push 4',
            0xA33CF4: 'lea edx, [ebp - 0x201c]',
            0xA33D02: 'call 0xfe0cc4',
            0xA33D10: 'add ecx, 4',
            0xA33D34: 'cmp dword ptr [ebp - 0x203c], 0',
            0xA33D3B: 'je 0xa34592',
            0xA33D4E: 'call 0x57b3c0',
            0xA33D68: 'call 0x57b3e0',
            0xA33D7A: 'je 0xa34592',
            0xA33D80: 'lea ecx, [ebp - 0x20c0]',
            0xA33D9B: 'mov eax, dword ptr [edx + 0x8c]',
            0xA33DA1: 'call eax',
            0x47C80A: 'add eax, 0x4bc',
            0xA33DA3: 'push 4',
            0xA33DA5: 'mov ecx, dword ptr [ebp - 0x20b4]',
            0xA33DB3: 'call 0xfe0cc4',
            0xA33DC1: 'add eax, 4',
            0xA33DD6: 'mov eax, dword ptr [ecx + 0x20]',
            0xA33DD9: 'cmp eax, dword ptr [edx + 0x20]',
            0xA33DDC: 'jne 0xa34194',
            0xA33DE2: 'mov dword ptr [ebp - 0x20c4], 1',
            0xA33E17: 'mov edx, dword ptr [ecx + 0x1298]',
            0xA33E23: 'cmp dword ptr [ebp - 0x22f8], 1',
            0xA33E2A: 'je 0xa33e70',
            0xA33E57: 'mov edx, dword ptr [ecx + 0x1298]',
            0xA33E63: 'cmp dword ptr [ebp - 0x2300], 2',
            0xA33E6A: 'jne 0xa34074',
            0xA33E76: 'cmp dword ptr [eax + 0x20], 0',
            0xA33E7A: 'jne 0xa33f7a',
            0xA34194: 'mov dword ptr [ebp - 0x20d4], 0',
            0xA341C9: 'mov edx, dword ptr [ecx + 0x1298]',
            0xA341D5: 'cmp dword ptr [ebp - 0x2308], 1',
            0xA341DC: 'je 0xa34222',
            0xA34209: 'mov edx, dword ptr [ecx + 0x1298]',
            0xA34215: 'cmp dword ptr [ebp - 0x2310], 2',
            0xA3421C: 'jne 0xa34472',
            0xA34228: 'cmp dword ptr [eax + 0x20], 0',
            0xA3422C: 'jne 0xa34352',
            0xA3458D: 'jmp 0xa33d5b',
        },
    )
    instructions(
        c,
        {
            0xA34611: 'call 0xa0e5c0',
            0xA3461C: 'call 0xa3af50',
            0xA34626: 'call 0x4562c0',
            0xA3463C: 'mov eax, dword ptr [edx + 0x54]',
            0xA34655: 'mov dword ptr [ecx + 0x390], edx',
            0xA3465B: 'cmp dword ptr [ebp - 0x2030], 6',
            0xA34662: 'je 0xa34671',
            0xA34664: 'cmp dword ptr [ebp - 0x2030], 0xd',
            0xA3466B: 'jne 0xa34859',
            0xA34671: 'mov eax, dword ptr [ebp - 0x2044]',
            0xA34677: 'lea ecx, [ebp - 0x2018]',
            0xA3467D: 'sub eax, ecx',
            0xA34687: 'push 2',
            0xA34697: 'mov eax, dword ptr [edx + 4]',
            0xA3469A: 'call eax',
            0xA346A4: 'fstp dword ptr [ecx + 0x38c]',
            0xA346AA: 'cmp dword ptr [0x11b6a6c], 0',
            0xA346B1: 'je 0xa347aa',
            0xA346E2: 'mov cl, byte ptr [eax + 0x19cc]',
            0xA346F5: 'cmp edx, 1',
            0xA346F8: 'jne 0xa347aa',
            0xA34704: 'movzx ecx, byte ptr [eax + 0x3b3]',
            0xA3470D: 'je 0xa347aa',
            0xA3473E: 'mov cl, byte ptr [eax + 0x1a58]',
            0xA34753: 'jne 0xa347aa',
            0xA34761: 'mov edx, dword ptr [eax + 0x2f0]',
            0xA34767: 'sub edx, dword ptr [ecx + 0x2f4]',
            0xA3476E: 'call 0xfe1118',
            0xA3477C: 'cmp dword ptr [ebp - 0x20f0], 0',
            0xA34783: 'je 0xa347aa',
            0xA3478B: 'call 0xa38a50',
            0xA34796: 'cmp dword ptr [ebp - 0x20f4], 1',
            0xA3479D: 'jne 0xa347aa',
            0xA347A5: 'call 0xa154c0',
            0xA347D5: 'mov edx, dword ptr [ecx + 0x1298]',
            0xA347E1: 'cmp dword ptr [ebp - 0x2328], 1',
            0xA347E8: 'jne 0xa34854',
            0xA347EA: 'cmp dword ptr [ebp - 0x2030], 6',
            0xA347F1: 'jne 0xa34854',
            0xA3481B: 'call 0x57b2b0',
            0xA34826: 'cmp dword ptr [ebp - 0x20f8], 0',
            0xA3482F: 'cmp dword ptr [ebp - 0x2040], 0',
            0xA34847: 'cmp eax, dword ptr [edx + 0x20]',
            0xA3484A: 'je 0xa34854',
            0xA3484C: 'fld1',
            0xA34859: 'cmp dword ptr [ebp - 0x2030], 7',
            0xA34860: 'jne 0xa34944',
            0xA34866: 'mov ecx, dword ptr [ebp - 0x2044]',
            0xA3486C: 'lea edx, [ebp - 0x2018]',
            0xA34872: 'sub ecx, edx',
            0xA3487C: 'push 2',
            0xA3488C: 'mov eax, dword ptr [edx + 4]',
            0xA3488F: 'call eax',
            0xA34899: 'fstp dword ptr [ecx + 0x38c]',
            0xA348CA: 'mov ecx, dword ptr [eax + 0x1298]',
            0xA348D6: 'cmp dword ptr [ebp - 0x2330], 1',
            0xA348DD: 'jne 0xa34942',
            0xA34909: 'call 0x57b2b0',
            0xA34914: 'cmp dword ptr [ebp - 0x20fc], 0',
            0xA3491D: 'cmp dword ptr [ebp - 0x2040], 0',
            0xA34935: 'cmp eax, dword ptr [edx + 0x20]',
            0xA34938: 'je 0xa34942',
            0xA3493A: 'fld1',
            0xA34944: 'cmp dword ptr [ebp - 0x2030], 2',
            0xA34955: 'cmp dword ptr [ecx + 0x390], 5',
            0xA3495E: 'push 0',
            0xA34960: 'push 5',
            0xA34970: 'mov edx, dword ptr [eax + 0x24]',
            0xA34973: 'call edx',
            0xA34975: 'push -1',
            0xA34977: 'mov eax, dword ptr [ebp - 0x202c]',
            0xA34984: 'call 0xa17310',
            0xA34989: 'fld dword ptr [ebp - 0x2034]',
            0xA3499A: 'cmp dword ptr [ebp - 0x2040], 0',
            0xA349A1: 'je 0xa34a03',
            0xA349C6: 'call 0x578400',
            0xA349D3: 'cmp dword ptr [ecx + 0x20], 0',
            0xA349FE: 'call 0x5785d0',
            0xA34A03: 'mov dword ptr [ebp - 0x2024], 0xffffffff',
            0xA34A32: 'push 5',
            0xA34A53: 'push 3',
            0xA34A63: 'call edx',
            0xA34A6E: 'push 4',
            0xA34A7E: 'call eax',
            0xA34A86: 'push 2',
            0xA34A96: 'call edx',
            0xA34AA0: 'mov eax, dword ptr [edx + 0x120]',
            0xA34AA6: 'call eax',
        },
    )
    witnesses(
        c,
        {
            813665: '957',
            826342: '7063',
            827939: '11B13CC',
            827947: '4740',
            827983: '957',
            746765: '957',
            746792: 'if ( result == nullptr )',
            759346: '957',
            830354: '957',
            830619: 'v48 = sub_57B2B0(v55, v52);',
            830622: 'Src',
            830623: 'v46 = &v58;',
            830629: '57B3C0',
            830631: '140',
            830632: '*(_DWORD *)v46 = *(_DWORD *)j;',
            830634: '32',
            830643: '1.5707964f',
            830648: '4.712389f',
            830663: '1.5707964f',
            830674: '4.712389f',
            830683: '1.5707964f',
            830694: '4.712389f',
            830698: '1.5707964f',
            830709: '1.5707964f',
            830718: 'A0E5C0',
            830720: 'A3AF50',
            830722: '+ 84)',
            830724: '912',
            830727: '(*(_DWORD *)v53 + 4))(v53, 2, &v57, (_BYTE *)v46 - (_BYTE *)&v57);',
            830729: '11B6A6C',
            830730: '6604',
            830731: '947',
            830732: '6744',
            830733: '752',
            830734: 'A38A50',
            830736: 'A154C0',
            830744: '32',
            830750: '(*(_DWORD *)v53 + 4))(v53, 2, &v57, (_BYTE *)v46 - (_BYTE *)&v57);',
            830757: '32',
            830763: '+ 36)',
            830765: 'A17310',
            830769: '578400',
            830772: '5785D0',
            830777: '(*(void (__thiscall **)(int, int, int *, int))(*(_DWORD *)v60 + 160))(v60, 3, &v54, 4);',
            830778: '(*(void (__thiscall **)(int, int, int *, int))(*(_DWORD *)v60 + 160))(v60, 4, &v54, 4);',
            830779: '(*(_DWORD *)v60 + 160))(v60, 2, v59, 4);',
            830780: '288',
            161481: '303',
            161483: '305',
        },
    )


def checks(c, record):
    lines = [
        '## 進入 v93 之後還能直接返回',
        '',
        '這裡的 +957 是各層自身的 byte，非隊別。非零會跳過下表八個讀點，甚至尚未寫 L+128=2。後兩欄分別是首筆前、每筆內的**實體**讀點。',
        *table('層', 'v93', '查 957', '跳過', '128=2', '前三欄', '每人'),
    ]
    for layer, fn, test, bypass, write, early in LAYERS:
        slot(c, layer, 93, fn)
        pcs = sorted((*sites(c, fn, 0xC6F260), *sites(c, fn, 0xC6F1A0)))
        require(
            len(pcs) == 8 and bypass < write < pcs[0] and sites(c, fn, 0xC6F260) == (pcs[3],), 'v93 read gates'
        )
        data = (
            layer,
            *(f'{pc:X}' for pc in (fn, test, bypass, write)),
            csv(f'{pc:X}' for pc in pcs[:3]),
            csv(f'{pc:X}' for pc in pcs[3:]),
        )
        lines.append(row(*data))
        record('opening-return-gates', layer, 93, *data[1:], early)
    lines += [
        '',
        'Game.v13 `A0B90A` 清這個旗。[主線](primary-receive.md) `7063` 在 `A28F45 → A2D2A0`；`11B13CC` 不等於 1 才走到兩處抄 4、15 B，F=16 可略過中段，`A2D4F9` 仍置 +957=1。另兩層只核讀前測試，不假設一定同源。',
        '`97FCD4` 的 `57B2B0` 失敗時，PlayGround 又可以走 `97FCE8` 提早返回。以下只追 Game，假設 957=0、各項操作成功，不把讀點數當作每次都會消耗的長度。',
    ]
    return lines


def copies(c, record):
    """Header/key are shared by all branches. Then 5 actual copies per branch. Follow EBP sources."""
    code = c.asm(GAME)
    paths = {}
    for name, line, pc, source in (('count', 830622, 0xA33D02, 'Src'), ('key', 830632, 0xA33DB3, 'P+0')):
        record('opening-return-copy', None, name, 0, line, f'{pc:X}', source)
    for k, (start, stop) in enumerate(pairwise(BRANCHES)):
        if k == 2:
            stop = 0xA34194  # the opposite-team dispatch follows this arm
        region = [ins for ins in code if start <= ins[0] < stop]
        floats = [value(c, x)[0] for x in region if x[1] == 'fld']
        turns = [pc for pc, op, z in region if op == 'call' and z == 'eax']
        require(len(turns) == 1 + (k >= 2) and len(floats) == len(turns) + 1, 'v50 order')
        saved, *args = [round(2 * x / pi) for x in floats]
        require(
            all(v in (1, 3) and single(v * pi / 2) == x for v, x in zip((saved, *args), floats, strict=True)),
            'v50 angles',
        )
        paths[k] = (turns, args, saved)
        names = PERSON[1:]
        sources = (0x20C8 + 4 * (k + int(k >= 3)), 0x20C0, 0x20BC, 0x20B8, 0x20C4 if k < 3 else 0x20D4)
        require(region[1][1:] == ('fstp', f'dword ptr [ebp - {sources[0]:#x}]'), 'angle temp')
        copies = []
        for i, (pc, op, z) in enumerate(region):
            if (op, z) == ('call', 'eax'):
                require(region[i - 1][2].endswith(' + 0xc8]'), 'v50')
            if (op, z) == ('call', '0xfe0cc4'):
                require(
                    region[i - 5][1:] == ('push', '4')
                    and region[i - 2][2].endswith('dword ptr [ebp - 0x2044]')
                    and region[i + 3][1:] == ('add', 'eax, 4'),
                    'local record stride',
                )
                copies.append((pc, region[i - 4][1:]))
        for ix, (name, src, line, (pc, read)) in enumerate(
            zip(names, sources, LINES[k], copies, strict=True), 1
        ):
            require(read == ('lea', f'ecx, [ebp - {src:#x}]'), 'local source')
            witnesses(c, {line: '*(float *)v46 =' if ix == 1 else '*(_DWORD *)v46 ='})
            record('opening-return-copy', k, name, 4 * ix, line, f'{pc:X}', f'EBP-{src:X}')
    return paths


def angles(c, record):
    paths = copies(c, record)
    lines = [
        '## 傳入的是選中旗，傳出去的卻是同隊旗',
        '',
        '在 [第一次列舉](opening-spots.md) 之後，`A33C9B` 用暫存鍵查人。`selected=1` 才在 `A32BF5` 存鍵，重複會覆寫；`A33B5C` 的清零另計。若查到人，改用**本機迭代器**，不再按收來的鍵逐筆查。',
        'C.v35（`1082624` 的 `47C800`）取 C+1212 三值。每列 6×4 B，依序是 **P 首鍵、角度、x、y、z、是否同隊**。角度呼叫 C.v50，以下單位為 π/2；支為 PE 切片編號。',
        *table('K', '選中隊', 'P+32', '支', '先呼', '值', '存入', '再呼', '值', '同隊'),
    ]
    for k, leader, team in product(range(3), range(2), range(2)):
        same = leader == team
        arm = branch(k, same, team)
        pcs, args, saved = paths[arm]
        require((args[0], saved, args[1] if len(args) > 1 else None) == angle(k, same, team), 'v50 vs angle')
        rec = (
            k,
            leader,
            team,
            arm,
            f'{pcs[0]:X}',
            args[0],
            saved,
            f'{pcs[1]:X}' if len(args) > 1 else None,
            args[1] if len(args) > 1 else None,
            int(same),
        )
        record('opening-return-angle', *rec)
        if k != 2:
            lines.append(row(*(v if v is not None else '—' for v in rec)))
    lines += [
        '',
        'K=2 同 K=1。K=0 時跳過兩個專用條件，同隊先給 π/2、存 3π/2、再給 3π/2。例 [六人](opening-half.md) 選鍵 2，鍵 1 雖然 `selected=0`，這裡卻和鍵 2 一樣寫 **1**。',
        'C 將異隊的兩段相同行為併在 L830698–830709。PE 的支 4、5 實際各有五個抄點。連同前兩處共 32 個 4 B 抄點，不是每人 32 欄。',
    ]
    return lines


def sizes(record):
    lines = [
        '## 六人，132 B 還是 148 B',
        '',
        '前者從 [Host 三欄前綴](opening-reset.md) 開始，假設列數正確、隊取 0/1。後者從 **Game 自己組的** 4 B 開始，內容是原 `count`，接著每位 24 B。只算游標差，不含其它標頭。',
        *table('碼', 'count', '本機人數', '鍵查到', '原段 B', '重列', '拼好 B', '交命令 2 的 B', '位置'),
    ]
    for code, count, local, found in product(CODES, (4, 6, 10), (4, 6, 10), range(2)):
        data = (code, count, local, found, *lengths(code, count, local, found))
        record('opening-return-size', *data)
        if count == 6 and (local == 6 and (found or code == 6) or local == 4 and code == 6 and found):
            lines.append(row(*(v if v is not None else '—' for v in data)))
    lines += [
        '',
        '`A3469A / A3488F` 的對象來自 `A33CDE`，是 [Render 1 的命令 2](opening-render.md)，不是後面 UI5 的命令 2。查無人則整段重列被略過，游標仍過了開頭 4 B。**不是 Host 另外發了一份 148 B**。',
    ]
    return lines


def tail(record):
    lines = [
        '## 畫面何時再變',
        '',
        '重列完才有條件呼 `A0E5C0`，再 `A3AF50`、`4562C0`、Game.v21、寫 L+912。`A17310(鍵,−1)` 在 `A34984`。列出 K=1 的例子，「可查」只列進第二道條件的入口。',
        *table(
            '碼',
            'K',
            '選中隊',
            '本機隊',
            '清 908',
            '命令 2',
            '可查 1245',
            'v9',
            'A17310',
            '再呼 578400',
            '5785D0 參數',
            'UI5',
        ),
    ]
    for args in product(CODES, range(3), (None, 0, 1), (None, 0, 1)):
        data = (*args, *commands(*args))
        record('opening-return', *data)
        if args[1:] == (1, 1, 0) or args in ((6, 1, 0, 0), (7, 1, 0, 1)):
            lines.append(row(*(v if v is not None else '—' for v in data)))
    lines += [
        '',
        '- 6 和 13 都能到 [1245 的條件](periods.md)：6A6C 開、I+6604=1、L+947 開、I+6744=0、L+752/756 不相等、`A38A50` 回 1。才見 `A347A5 → A154C0`。',
        '- K=1，6 或 7 有另查選中鍵與本機人的分支，雙方皆找到且異隊才置局部浮點 1，之後 `578400(1)`、`5785D0(本機隊=0)`。不是 13。',
        '- 5 呼 v9(5,0)，包括命令 7 和清 L+908。即使首欄為 2，這次也走共用尾。`A34A63 / A34A7E / A34A96` 給 UI5 的 3、4、2，參數 −1、−1、[第二欄](opening-start.md)，末 `A34AA6` 呼 v72。與 [6600](opening-full.md) 不同。',
        '表：`opening-return-gates`、`opening-return-copy`、`opening-return-angle`、`opening-return-size`、`opening-return`。抄點表 `start` 在 count 是表頭位移，其餘從每人開頭算。',
    ]
    return lines


def report(c, routes, record, check):
    verify(c, routes)
    document(
        'return',
        '6601 的第二次列舉與兩個命令 2',
        [checks(c, record), angles(c, record), sizes(record), tail(record)],
        check,
    )
