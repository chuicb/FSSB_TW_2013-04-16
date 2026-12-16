"""The starts in 6085/6602, compared with natural scene completion and both launch vector writes."""

from itertools import product

from client import instructions, require, row, table
from clock_hud import mmss
from clocks import number
from creation_ui import csv, witnesses
from lobby_ui import sends
from opening_player import finish
from opening_probe import census, document, sites, slot, string

TABLES = {
    'opening-6602': 'layer handler position width type source writeVA readVA line use useVA',
    'opening-clock': 'rule264 game192 elapsed260 ui5308 first fieldVA mmss',
    'opening-cutover': 'layout4760 type pointer136 flag6A6C armed840 stopVA v12temp128 call481570zero commands write128 write840',
    'opening-effects': 'layer event gate literalVA key callVA requestVA request listIndex path bml texture',
    'opening-launch': 'layout4760 variable6AA8 residue last applied X posVA velocityVA posY',
    'opening-starter': 'flag6A6C armed840 flag6744 read104 read140 chosen callVA earlyClear',
}
READERS = {'Game': (0xA35060, 831015), 'GamePractice': (0x9A2600, 759738), 'GamePlayGround': (0x981250, 747168)}
USES = {
    'Game': (('UI5.2', 'A35376'), ('B+1376', 'A3531D'), ('11885B0', 'A35308'), ('4D6CC0*', 'A35616')),
    'GamePractice': (('UI52.2', '9A272B'), ('B+1376', '9A26DF'), ('11885B0', '9A26CD'), ('', '')),
    'GamePlayGround': (('', ''), ('B+1376', '981326'), ('', ''), ('', '')),
}


def clock(rule, seconds, elapsed):
    if rule == 0:
        return seconds, 'A5901D'
    if rule == 1:
        return elapsed, 'A5902B'
    return 0, 'A59036'


def cutover(k, kind, active, toss, armed):
    """Conditional v12 call inside Game.v94; UI5 commands, not the later A1A820 arguments."""
    if kind == -1 or not active:
        return None, None, 0, '2'
    temp, clear, *_, cmd = finish(k, kind, toss, armed)
    return 'A3517A', temp, clear, cmd + ',2'


def starter(toss, armed, special):
    if not (toss and armed):
        return 0, 0, None, None, 0
    return 1, int(bool(special)), 140 if special else 104, 'A35616', int(bool(special))


def launch(layout, variable, remainder):
    require(remainder in range(5), 'AEAA00 residue')
    last = (12 + remainder) / 2
    x, p, v = (0, '4D6E23', '4D6E67') if layout else (6.5, '4D6D64', '4D6DA8')
    return last, last if variable else 7, x, p, v


def verify(c, rx, tx):
    sends(c, {0xA488A2: (6085, 4)})
    census(c, {0xA58FF0: (0xA4616B, 0xA468DB, 0xA472B0), 0x4D6CC0: (0xA35616,)})
    slot(c, 'Game', 12, 0xA34D10)
    require(
        {(k, f, s) for n, k, f, s in rx if n == 6602} == {(k, fn, 'i×3,f') for k, (fn, _) in READERS.items()}
        and [(f, s) for n, f, _, _, s in tx if n == 6602] == [(0xA47220, 'i×3,f')],
        '6602 routes',
    )
    for layer, (fn, _) in READERS.items():
        slot(c, layer, 94, fn)
        require(
            not sites(c, fn, 0x5D7700) and bool(sites(c, fn, 0x5D8280)) == (layer == 'Game'), 'v94 scene calls'
        )
    require(c.u32(0x6868F0 + 2 * 4) == 0x68626D and number(c, 0x111E350) == 2, 'clock and divisor')
    require(
        [c.u32(0x107E0E4 + i * 4) for i in (55, 56)] == [0x47CC10, 0x47CC40]
        and [number(c, a, 'f') for a in (0x107ECE4, 0x107ECE8, 0x107E4A0)] == [6.5, 7, 1.2000000476837158],
        'ball slots and launch',
    )
    instructions(
        c,
        {
            0xA4881D: 'call 0xaeaa00',
            0xA48823: 'call 0xfe0e02',
            0xA4882B: 'call 0xaeaa00',
            0xA48830: 'mov dword ptr [ebp - 8], eax',
            0xA48836: 'mov dword ptr [0x11b6078], eax',
            0xA4885F: 'push 4',
            0xA48861: 'lea edx, [ebp - 8]',
            0xA4886C: 'call 0xfe0cc4',
            0xA4889D: 'push 0x17c5',
            0xA488A2: 'call 0xc6e600',
            0xA488AD: 'cmp dword ptr [ebp - 0xc], 0',
            0xA488B1: 'jne 0xa488bc',
            0xA488B3: 'cmp dword ptr [ebp - 0x2014], 0',
            0xA488BA: 'je 0xa488d6',
            0xA488C4: 'push 0x17c5',
            0xA488C9: 'push 0x7d76',
            0xA488CE: 'call 0xc6e650',
            0xA59003: 'mov ecx, dword ptr [eax + 0x108]',
            0xA5900C: 'cmp dword ptr [ebp - 0xc], 0',
            0xA59012: 'cmp dword ptr [ebp - 0xc], 1',
            0xA5901D: 'mov eax, dword ptr [edx + 0xc0]',
            0xA5902B: 'mov edx, dword ptr [ecx + 0x104]',
            0xA59036: 'mov dword ptr [ebp - 4], 0',
            0xA47255: 'call 0xaeaa00',
            0xA47260: 'cmp dword ptr [ebp - 0x4028], 0',
            0xA47267: 'jne 0xa47273',
            0xA47269: 'mov dword ptr [ebp - 0x4028], 0x2710',
            0xA4727F: 'mov dword ptr [eax + 0x68], ecx',
            0xA47282: 'call 0xaeaa00',
            0xAEAA2A: 'and edx, 0x7fff',
            0xA47288: 'mov ecx, 5',
            0xA4728D: 'idiv ecx',
            0xA4728F: 'add edx, 0xc',
            0xA47298: 'fild dword ptr [ebp - 0x4030]',
            0xA4729E: 'fdiv qword ptr [0x111e350]',
            0xA472A4: 'fstp dword ptr [ebp - 0x4020]',
            0xA472B0: 'call 0xa58ff0',
            0xA472B5: 'mov dword ptr [ebp - 0x4024], eax',
            0xA472BB: 'push 0x19ca',
            0xA472C6: 'call 0xc6f3e0',
            0xA472D2: 'mov edx, dword ptr [ebp - 0x4024]',
            0xA472DF: 'call 0xc6f780',
            0xA472E4: 'mov eax, dword ptr [ebp - 0x4028]',
            0xA472F1: 'call 0xc6f780',
            0xA472F6: 'mov ecx, dword ptr [0x11b6078]',
            0xA47303: 'call 0xc6f780',
            0xA47309: 'fld dword ptr [ebp - 0x4020]',
            0xA47318: 'call 0xc6f880',
            0xA4731D: 'push 1',
            0xA4732C: 'call 0xa57890',
        },
    )
    instructions(
        c,
        {
            0xA350CD: 'mov edx, dword ptr [ecx + 0x3c4]',
            0xA350D3: 'mov dword ptr [ebp - 0x18], edx',
            0xA35119: 'cmp dword ptr [ebp - 0x18], -1',
            0xA3511D: 'je 0xa35196',
            0xA35140: 'call 0x5d8ac0',
            0xA3514A: 'je 0xa35196',
            0xA3517A: 'call 0x5d8280',
            0xA3517F: 'mov ecx, dword ptr [ebp - 0x18]',
            0xA35191: 'mov edx, dword ptr [eax + 0x30]',
            0xA35194: 'call edx',
            0xA351BB: 'call 0x578400',
            0xA351C6: 'mov byte ptr [ecx + 0x3dd], 1',
            0xA351D3: 'mov byte ptr [edx + 0x3cc], 0',
            0xA351E2: 'fstp dword ptr [eax + 0x3c8]',
            0xA351EE: 'mov byte ptr [ecx + 0x368], 0',
            0xA351FB: 'mov byte ptr [edx + 0x3e5], 0',
            0xA3520A: 'fstp dword ptr [eax + 0x3e8]',
            0xA35216: 'movzx edx, byte ptr [ecx + 0x348]',
            0xA3521F: 'jne 0xa35233',
            0xA35227: 'call 0xa3dd80',
            0xA35231: 'jne 0xa35240',
            0xA35239: 'mov byte ptr [ecx + 0x3e5], 1',
            0xA35246: 'mov dword ptr [edx + 0x80], 1',
            0xA3525C: 'mov byte ptr [ecx + 0x53e], 1',
            0xA3526F: 'mov byte ptr [eax + 0x53a], 0',
            0xA35276: 'mov dword ptr [ebp - 0x28], 0',
            0xA35296: 'mov edx, dword ptr [ebp - 0x28]',
            0xA35299: 'mov dword ptr [ecx + 0x308], edx',
            0xA352A5: 'movzx ecx, byte ptr [eax + 0x360]',
            0xA352BC: 'mov ecx, dword ptr [eax + 0x308]',
            0xA352C2: 'mov dword ptr [edx + 0x358], ecx',
            0xA352CE: 'mov byte ptr [edx + 0x360], 0',
            0xA352D5: 'lea eax, [ebp - 0x28]',
            0xA352E1: 'lea ecx, [ebp - 0x24]',
            0xA352ED: 'lea edx, [ebp - 0x1c]',
            0xA352F9: 'lea eax, [ebp - 0x14]',
            0xA35305: 'mov ecx, dword ptr [ebp - 0x1c]',
            0xA35308: 'mov dword ptr [0x11885b0], ecx',
            0xA35314: 'mov eax, dword ptr [edx + 0x88]',
            0xA3531A: 'mov ecx, dword ptr [ebp - 0x24]',
            0xA3531D: 'mov dword ptr [eax + 0x560], ecx',
            0xA35348: 'push 5',
            0xA35360: 'push 4',
            0xA35362: 'lea ecx, [ebp - 0x28]',
            0xA35366: 'push 2',
            0xA35370: 'mov edx, dword ptr [eax + 0xa0]',
            0xA35376: 'call edx',
            0x686279: 'call 0x69d060',
            0xA3537E: 'mov ecx, dword ptr [eax + 0x3e0]',
            0xA3538A: 'cmp dword ptr [ebp - 0x40a4], 1',
            0xA35432: 'push 0x65',
            0xA35434: 'push 5',
            0xA35447: 'mov dword ptr [ecx + 0x3e0], 0xffffffff',
            0xA354F0: 'push 4',
            0xA354F2: 'push 5',
            0xA3553A: 'call 0x57b3c0',
            0xA3554B: 'call 0x57b3e0',
            0xA3555C: 'mov byte ptr [eax + 0x344], 0',
            0xA35565: 'push 2',
            0xA3556E: 'call 0x5def40',
            0xA35573: 'push 1',
            0xA35581: 'call 0x481570',
            0xA35586: 'cmp dword ptr [0x11b6a6c], 0',
            0xA3558D: 'je 0xa3561b',
            0xA35599: 'movzx eax, byte ptr [edx + 0x348]',
            0xA355A2: 'je 0xa3561b',
            0xA355A7: 'call 0x5807f0',
            0xA355DA: 'mov dl, byte ptr [ecx + 0x1a58]',
            0xA355EF: 'je 0xa35609',
            0xA355F4: 'call 0x580850',
            0xA35602: 'mov byte ptr [ecx + 0x348], 0',
            0xA3560A: 'fld dword ptr [ebp - 0x14]',
            0xA35613: 'mov ecx, dword ptr [edx + 0x28]',
            0xA35616: 'call 0x4d6cc0',
            0xA3561B: 'cmp dword ptr [0x11b69dc], 0',
            0xA3563F: 'mov byte ptr [edx + 0x4ac], 1',
            0xA3564C: 'call 0xa3af50',
            0xA35657: 'call 0xa3ad00',
            0xA356F4: 'push 0x41',
            0xA357B3: 'push 0x41',
            0xA357D1: 'mov byte ptr [ecx + 0x348], 0',
        },
    )
    instructions(
        c,
        {
            0x98129A: 'mov dword ptr [eax + 0x80], 1',
            0x981326: 'mov dword ptr [eax + 0x560], ecx',
            0x9813B4: 'push 4',
            0x9813B6: 'push 5',
            0x981417: 'mov byte ptr [eax + 0x344], 0',
            0x9A264A: 'mov dword ptr [eax + 0x80], 1',
            0x9A26CD: 'mov dword ptr [0x11885b0], edx',
            0x9A26DF: 'mov dword ptr [ecx + 0x560], edx',
            0x9A2703: 'push 0x34',
            0x9A2715: 'push 4',
            0x9A271B: 'push 2',
            0x9A272B: 'call edx',
            0x9A27B6: 'push 4',
            0x9A27B8: 'push 5',
            0x9A281B: 'mov byte ptr [eax + 0x344], 0',
            0x5807FC: 'mov ecx, dword ptr [eax + 0x68]',
            0x580806: 'call 0x5852e0',
            0x58085C: 'mov ecx, dword ptr [eax + 0x8c]',
            0x580869: 'call 0x5852e0',
            0x4D6CC9: 'cmp dword ptr [0x11b6aa8], 0',
            0x4D6CD0: 'jne 0x4d6cdb',
            0x4D6CD2: 'fld dword ptr [0x107ece8]',
            0x4D6CD8: 'fstp dword ptr [ebp + 8]',
            0x4D6CDB: 'push 2',
            0x4D6CE0: 'mov ecx, dword ptr [eax + 0x5d0]',
            0x4D6CE6: 'call 0x480650',
            0x4D6D0A: 'mov edx, dword ptr [ecx + 0x1298]',
            0x4D6D17: 'jne 0x4d6de0',
            0x4D6D1D: 'fld dword ptr [0x107ece4]',
            0x4D6D26: 'fld dword ptr [0x107e4a0]',
            0x4D6D2F: 'fldz',
            0x4D6D5E: 'mov eax, dword ptr [edx + 0xe0]',
            0x4D6D64: 'call eax',
            0x4D6D66: 'fldz',
            0x4D6D6B: 'fld dword ptr [ebp + 8]',
            0x4D6D71: 'fldz',
            0x4D6DA2: 'mov eax, dword ptr [edx + 0xdc]',
            0x4D6DA8: 'call eax',
            0x4D6DAA: 'fld dword ptr [0x107ece4]',
            0x4D6DB3: 'fld dword ptr [0x107e4a0]',
            0x4D6DC4: 'add ecx, 0x860',
            0x4D6DE0: 'fldz',
            0x4D6DE5: 'fld dword ptr [0x107e4a0]',
            0x4D6DEE: 'fldz',
            0x4D6E1D: 'mov eax, dword ptr [edx + 0xe0]',
            0x4D6E23: 'call eax',
            0x4D6E25: 'fldz',
            0x4D6E2A: 'fld dword ptr [ebp + 8]',
            0x4D6E30: 'fldz',
            0x4D6E61: 'mov eax, dword ptr [edx + 0xdc]',
            0x4D6E67: 'call eax',
            0x4D6E7F: 'add ecx, 0x860',
            0x4D6E9F: 'mov byte ptr [ecx + 0x543], 1',
            0x4D6EAF: 'mov dword ptr [eax + 0x550], 0',
            0x47CC1A: 'add eax, 0x478',
            0x47CC22: 'mov dword ptr [eax], ecx',
            0x47CC27: 'mov dword ptr [eax + 4], edx',
            0x47CC2D: 'mov dword ptr [eax + 8], ecx',
            0x47CC4A: 'add eax, 0x430',
            0x47CC52: 'mov dword ptr [eax], ecx',
            0x47CC57: 'mov dword ptr [eax + 4], edx',
            0x47CC5D: 'mov dword ptr [eax + 8], ecx',
        },
    )
    witnesses(
        c,
        {
            839813: 'AEAA00',
            839814: '11B6078',
            839818: '6085',
            839821: '32118',
            846017: '66',
            846019: '48',
            846021: '65',
            839257: '10000',
            839259: '% 5 + 12',
            839261: '6602',
            839265: '11B6078',
            830979: '!= -1',
            830982: '5D8AC0',
            830987: '5D8280',
            830988: '(*(void (__thiscall **)(_DWORD *, int))(*v25 + 48))(v25, v49);',
            830997: '872',
            831000: 'A3DD80',
            831002: '[32] = 1',
            831003: '1342',
            831004: '1338',
            831009: '194',
            831012: '214',
            831019: '11885B0',
            831020: '1376',
            831023: '(*(void (__thiscall **)(int, int, int *, int))(*(_DWORD *)v51 + 160))(v51, 2, &v45, 4);',
            831034: 'call_event_xmas',
            831040: '5, 101',
            831046: 'call_start',
            831052: '5, 4',
            831059: '836',
            831064: '11B6A6C',
            831067: '840',
            831071: '6744',
            831074: '580850',
            831077: '4D6CC0',
            831114: '840',
            759742: '11885B0',
            759746: '(*(void (__thiscall **)(int, int, int *, int))(*(_DWORD *)v23 + 160))(v23, 2, &v18, 4);',
            747172: '1376',
            202086: '11B6AA8',
            202088: ', 2)',
            202089: '4760',
            202099: 'a2',
            202101: '2144',
            202115: '6.5',
            202119: '1347',
            202121: '1360',
        },
    )


def fields(c, record):
    lines = [
        '## 6085 和 6602 共用一個值',
        '',
        '沿 [Host 到期](opening-host.md) 的兩個連續呼叫。`A48800` 第二次 `AEAA00` 的回值先存 `11B6078`，同一局部值在 `A4886C` 複製 4 B，`A488A2` 建主線 6085。是否走到 `A488CE` 還有兩處測試。',
        '`A47220` 自己另有兩個 `AEAA00` 呼叫。無其他寫入時，**第 3 欄**和上述 4 B 同源，不是第 2 欄。以下只列 [場上](peer.md) helper 處，不計標頭。',
        *table('起點', '型', '來源', '寫點', 'Game 讀', '去向', 'Practice', 'PlayGround'),
    ]
    dests = {}
    for layer, (fn, line) in READERS.items():
        a = sites(c, fn, 0xC6F1A0)
        b = sites(c, fn, 0xC6F2C0)
        require(len(a) == 3 and len(b) == 1 and a[-1] < b[0], layer)
        dests[layer] = a + b
    writers = sites(c, 0xA47220, 0xC6F780) + sites(c, 0xA47220, 0xC6F880)
    for j, (typ, src, pc) in enumerate(
        zip('iiif', ('A58FF0', 'H+104', '11B6078', '(餘5+12)/2'), writers, strict=True)
    ):
        view = []
        for layer, (fn, line) in READERS.items():
            read = dests[layer][j]
            role, use = USES[layer][j]
            witnesses(c, {line + j: 'C6F1A0' if j < 3 else 'C6F2C0'})
            require(
                c.fn_at(read) == c.fn(line + j) == fn and (not use or c.fn_at(int(use, 16)) == fn),
                '6602 evidence',
            )
            record(
                'opening-6602',
                layer,
                f'{fn:X}',
                4 * j,
                4,
                typ,
                src,
                f'{pc:X}',
                f'{read:X}',
                line + j,
                role,
                use,
            )
            view.append(role or '—')
        lines.append(row(4 * j, typ, src, f'{pc:X}', f'{dests["Game"][j]:X}', *view))
    lines.extend(
        [
            '',
            '第 2 欄取 `A47255` 的回值，為零改 10000，先存 H+104。第 4 欄取 `A47282` 的回值求餘。`*` 表另有條件；橫線是本函式未見後用。',
            '三者在不同 v94 讀：Game `A35060`、Practice `9A2600`、PlayGround `981250`。都寫 L+128=1、B+1342=1、+1338=0，也會列舉 P 清 P+836。首欄只有前兩者在這裡交給畫面。',
            '## 同一個值，畫面可能不改',
            '',
            '`A58FF0` 按 [Host 制式](clocks.md) 取值，[6600](opening-full.md)、[6601](opening-half.md) 放在第 2 欄。以下假定 Game 的 UI5 命令 2 走到 `69D060`，I+5308=I+4728+580。橫線表示不改四個數字，不代表設零。',
            *table('H+264', 'H+192', 'H+260', 'I+5308', '首欄', '讀／寫點', '圖號'),
        ]
    )
    for rule, sec, used, ui in product((0, 1, 2), (125, -1), (37,), (0, 1)):
        first, pc = clock(rule, sec, used)
        rec = (rule, sec, used, ui, first, pc, csv(mmss(first)) if ui == 0 else '')
        record('opening-clock', *rec)
        if sec >= 0 or (rule, ui) == (0, 0):
            lines.append(row(*rec[:-1], rec[-1] or '—'))
    lines.extend(
        ['', 'H+264 不等於 K=I+4760，也不要求與 I+5308 永遠相同。−1 僅是 [負值歸零的分解例](clock-hud.md)。']
    )
    return lines


def stop(record):
    lines = [
        '## 播完跟收到開始不是同一件事',
        '',
        'Game 保存 S+964 的型，`A35119` 判斷不是 −1、`A35140` 這一次查到 S+136 非空，才有 `5D8280`、`A35194` 呼 v12。**這裡沒接 5D7700**。表設 6A6C、L+840 都開，命令序只數 [v12](opening-player.md) 和 v94 兩段直接提的 UI5 命令 2、7。',
        *table('K', '型', '+136 有值', '停點', 'v12 寫 128', '呼 481570(0)', '命令序', 'v94 寫 128', '末 840'),
    ]
    for k, kind, active, toss, armed in product((0, 1, 2), (-1, 0, 1, 5, 13), range(2), range(2), range(2)):
        out = (*cutover(k, kind, active, toss, armed), 1, 0)
        record('opening-cutover', k, kind, active, toss, armed, *out)
        if toss and armed and (k == 1 and (active or kind == 0) or (k, kind, active) == (0, 0, 1)):
            lines.append(row(k, kind, active, *[x if x is not None else '—' for x in out]))
    lines.extend(
        [
            '',
            '舊型 0/1 時，前一個 2 取 **L+776**，後一個 2 取剛讀的**第 1 欄**。`A35299` 在兩者之間以還沒讀入的局部 0 清 L+776，+864 非零還會複製到 +856 再清 +864。不能把兩次 2 畫成同一個值。',
            '`A35246` 寫 1 不靠這次停片是否發生。`A35581` 也會另呼 `481570(1)`。L+872 也會清。+997 是否立刻為 1 另見 [場上更新](opening-after.md)。表的非空與型是獨立測試，不預設實際能同時出現。',
            '',
            '## 哪個人把球送上去',
            '',
            '假定 `A35586` 的 `11B6A6C` 和 L+840 在下列條件。查人用 [球員管理物件](opening-roster.md) 的兩個鍵。以最後一次取得 P 的 +40 為 C，不是逐一對兩個跳球人呼叫。',
            *table('6A6C', '840', 'I+6744', '查 +104', '查 +140', '取哪個', '呼叫', '呼前清 840'),
        ]
    )
    for flags in product(range(2), repeat=3):
        values = starter(*flags)
        record('opening-starter', *flags, *values)
        if not flags[2] or flags[:2] == (1, 1):
            lines.append(row(*flags, *[v if v is not None else '—' for v in values]))
    lines.extend(
        [
            '',
            '兩旗都非零，先 `5807F0`。I+6744 非零再 `580850`，到 `A35602` 已先清 L+840。`A357D1` 是共用清除點。**人選不等於 P+960 的序 1**；也沒有在這個判斷讀 H+252。',
            '`4D6CC0` 經 C+1488 對 B 呼 `480650(2)` 排入球狀態。K=0 的 x=6.5，其他 0。`11B6AA8` 關把末參數換成 7。下面的餘數是手給的 0…4，不反推當時的值。',
            *table('K', '6AA8', '餘', '末欄', '採用 y', 'x', 'v56', 'v55'),
        ]
    )
    for k, var, r in product((0, 1, 2), range(2), range(5)):
        rec = (k, var, r, *launch(k, var, r))
        record('opening-launch', *rec, 1.2)
        if k == 0 and var or k in (1, 2) and r in (0, 4) and not var:
            lines.append(row(*rec))
    lines.extend(
        [
            '',
            '球 v56 `47CC40` 把 `(x,1.2,0)` 寫 B+1072，v55 `47CC10` 把 `(0,y,0)` 寫 B+1144。C+2144 取前一組，B+1347=1、B+1360=0。這和 [站位時](opening-formation.md) 的 `4D6AC0` 不同；[何時可進跳球動作](opening-toss.md) 還要另查。',
        ]
    )
    return lines


def effects(c, sc, record):
    items = (
        ('Game', 6602, 'L+992=1', 0xA353E0, 0xA3542B, 0xA3543C, 101),
        ('Game', 6602, '其他', 0xA3549E, 0xA354E9, 0xA354FA, 4),
        ('GamePractice', 6602, '', 0x9A2773, 0x9A27AF, 0x9A27BD, 4),
        ('GamePlayGround', 6602, '', 0x981371, 0x9813AD, 0x9813BB, 4),
        ('Game', 5011, '', 0xA3868E, 0xA386CA, 0xA386D8, 9),
    )
    lines = [
        '## 特效鍵不是命令',
        '',
        '同 [6086 的查檔方式](media.md)。各列先在 `58BC10` 用鍵，再 `A1A820(5, n, 0)`。只有第一列在這裡把 L+992 寫成 −1。',
        *table('層', 'ID', '條件', '取鍵', '鍵', '清單序', '貼圖', 'n'),
    ]
    for layer, op, gate, pc, target, q, n in items:
        instructions(c, {target: 'call 0x58bc10', q: 'call 0xa1a820'})
        key = string(c, pc)
        ((index, path),) = [(i, p) for i, (name, p) in enumerate(sc.effects) if key == name]
        require(
            path.endswith('.xml') and sc.refs['effect/effectlist.bml', 'effect.file', path] == 1, 'effect path'
        )
        src = path[:-3] + 'bml'
        (tex,) = [d for a, b, d in sc.refs if (a, b) == (src, 'effect.texture')]
        require(
            {src, tex} <= sc.entries and pc < target < q and c.fn_at(pc) == c.fn_at(q),
            'effect texture or caller',
        )
        record(
            'opening-effects',
            layer,
            op,
            gate,
            f'{pc:X}',
            key,
            f'{target:X}',
            f'{q:X}',
            n,
            index,
            path,
            src,
            tex,
        )
        lines.append(row(layer, op, gate, f'{pc:X}', key, index, tex, n))
    lines.extend(
        [
            '',
            '清單序從 0 起，XML 名換 BML 後對讀。`call_event_xmas` 指向 `merrychristmas.png`，不能一律把鍵加 `.png`。上表不是聲音播放或特效實際顯示的證據。',
            '表：`opening-6602`、`opening-clock`、`opening-cutover`、`opening-starter`、`opening-launch`、`opening-effects`。',
        ]
    )
    return lines


def report(c, sc, rx, tx, record, check):
    verify(c, rx, tx)
    document(
        'start',
        '6602：一個開始，兩次畫面讀秒？',
        [fields(c, record), stop(record), effects(c, sc, record)],
        check,
    )
