"""Which of the constant triples actually feeds the two character slots? Check both call orders."""

from itertools import product
from math import pi
from typing import NamedTuple

from client import instructions, require, row, single, table
from creation_ui import witnesses
from opening_pairs import SIX, assign
from opening_player import arrange
from opening_probe import census, compact, document, sites, slot
from opening_vectors import constants, value

TABLES = {
    'opening-formation': 'fn source role cmpVA layout4760 branchVA offset addVA line xyz angle v50VA first v68VA order afterVA',
    'opening-placement': 'layout4760 toss11B6A6C fn key team flag937 role960 object offset xyz angle first v50VA v68VA',
    'opening-character': 'first layout4760 giveVA storeXYZ groupVA numberVA group number actorVA v78VA',
}
NORMAL = 0xA0DD10
JUMP = 0xA0E5C0


class Placement(NamedTuple):
    add: int
    angle: float
    turn: int
    first: int
    move: int
    after: int | None


def offset(jump, layout, role):
    """P[0] for normal, P[240] for jump. Short arms collapse the gap between 3 and 6."""
    if not 1 <= role <= 10:
        return None
    long_table = layout != 0 if jump else layout == 1
    if long_table:
        return (632 if jump else 440) + 12 * (role - 1)
    if role in SIX:
        return (560 if jump else 368) + 12 * SIX.index(role)
    return None


def personal(team, flag):
    return (888 if team else 840), single(pi / 2 if team else 3 * pi / 2), int(bool(flag and not team))


def face(jump, role):
    if jump:
        return single(pi if role in (3, 4, 6, 7, 10) else 0)
    return single(3 * pi / 2 if role <= 5 else pi / 2)


def call(code, i):
    pc, op, reg = code[i + 1]
    require((op, reg) == ('call', code[i][2].split(', ')[0]), 'character virtual call')
    return pc


def uses(c, fn, jump):
    code = c.asm(fn)
    key = []
    test = []
    turn = []
    move = []
    for i, (pc, op, arg) in enumerate(code):
        if pc >= 0xA0EFE3:
            break
        if op == 'cmp' and 'ebp' not in arg:
            require(
                (' + 0x3c0]' if jump else '[ecx]') in arg and int(arg.split(', ')[1], 0) == len(key) + 1,
                'role key',
            )
            key.append(pc)
        if op != 'mov':
            continue
        if arg.endswith(' + 0x1298]'):
            branch, kind, target = code[i + 3]
            require(
                code[i + 2][1] == 'cmp'
                and code[i + 2][2].endswith(', 0' if jump else ', 1')
                and kind in ('jne', 'je'),
                'layout test',
            )
            test.append((branch, kind, int(target, 0)))
        elif arg.endswith(' + 0xc8]'):
            fld = code[i - 7] if code[i - 7][1].startswith('fld') else code[i - 8]
            turn.append((call(code, i), value(c, fld)[0]))
        elif arg.endswith(' + 0x110]'):
            push = i - 6 if code[i - 6][1] == 'push' else i - 7
            add, op, src = code[push - 9]
            require(
                op == 'add' and code[push - 8][1:] == ('sub', 'esp, 0xc') and code[push][1] == 'push',
                'triple passed by value',
            )
            move.append((call(code, i), add, int(src.split(', ')[1], 0), int(code[push][2])))
    require(len(key) == len(test) == 10 and len(turn) == len(move) == 16, 'two placement slots per vector')
    calls = sites(c, fn, 0x4D6AC0)
    require(len(calls) == (16 if jump else 0), 'placement post-call')
    by_offset = {}
    for n, ((read, angle), (apply, add, off, first)) in enumerate(zip(turn, move, strict=True)):
        role = sum(pc < add for pc in key)
        branch, kind, target = test[role - 1]
        # At a JE, fall-through is the non-matching side; at a JNE, the reverse.
        equal = (add < target) == (kind == 'jne')
        layout = int(not equal) if jump else int(equal)
        require(
            branch < add and off == offset(jump, layout, role) and off not in by_offset,
            f'{add:X} layout offset',
        )
        require((first, angle) == (int(not jump and role == 1), face(jump, role)), 'first and angle')
        require((apply < read) == (layout == 1 and role >= 7), 'slot order')
        after = calls[n] if jump else None
        if after:
            require(max(read, apply) < after < (move[n + 1][1] if n < 15 else 0xA0EFE3), '4D6AC0 order')
        p = Placement(add, angle, read, first, apply, after)
        by_offset[off] = role, key[role - 1], layout, branch, p
    return by_offset


def source(c, jump):
    result = {}
    for line in range(*((814717, 814901) if jump else (814503, 814681))):
        if '(i + 40) + 272)' not in c.lines[line]:
            continue
        part = c.lines[line + 3 : line + 6]
        off = int(part[0].split('this + ')[1].split(')')[0])
        first = int(c.lines[line + 2].strip().strip(','))
        require(all(f'(this + {off + 4 * j})' in line for j, line in enumerate(part)), 'C triple')
        result[off] = line, first
    return result


def verify(c):
    slot(c, 'Game', 7, NORMAL)
    census(c, {0x4D6AC0: sites(c, JUMP, 0x4D6AC0)})
    for index, fn in ((50, 0x47CAD0), (68, 0x52C940), (78, 0x534ED0), (82, 0x4D4240)):
        require(c.u32(0x1082624 + 4 * index) == fn, f'C slot {index}')
    instructions(
        c,
        {
            0xA0DDA1: 'call 0x57b3c0',
            0xA0DDB2: 'call 0x57b3e0',
            0xA0E5AE: 'push -1',
            0xA0E5B0: 'push 1',
            0xA0E5B5: 'call 0xa17310',
            0xA0F036: 'mov ecx, dword ptr [eax + 0x1298]',
            0xA0F03F: 'cmp dword ptr [ebp - 0x80], 1',
            0xA0F06A: 'call 0x5807f0',
            0xA0F07B: 'cmp dword ptr [ecx + 0x20], 0',
            0xA0F081: 'push 1',
            0xA0F0A4: 'call 0x577ef0',
            0xA0F0AB: 'push 0',
            0xA0F0CE: 'call 0x577ef0',
            0xA0DBC6: 'call 0x57b3c0',
            0xA0DBD7: 'call 0x57b3e0',
            0xA0DBEC: 'cmp dword ptr [eax + 0x20], 0',
            0xA0DBF0: 'jne 0xa0dc0e',
            0xA0DBF5: 'add ecx, 0x348',
            0xA0DC11: 'add edx, 0x378',
            0xA0DC2B: 'cmp dword ptr [eax + 0x20], 0',
            0xA0DC32: 'fld dword ptr [0x107ed00]',
            0xA0DC4F: 'call eax',
            0xA0DC54: 'fld dword ptr [0x107ab10]',
            0xA0DC71: 'call eax',
            0xA0DC76: 'movzx edx, byte ptr [ecx + 0x3a9]',
            0xA0DC7F: 'je 0xa0dcbc',
            0xA0DC84: 'cmp dword ptr [eax + 0x20], 0',
            0xA0DC88: 'jne 0xa0dcbc',
            0xA0DCA0: 'push 1',
            0xA0DCB8: 'call eax',
            0xA0DCD2: 'push 0',
            0xA0DCEA: 'call eax',
            0xA0DCF1: 'mov dword ptr [0x11b604c], 3',
            0xA0DCFB: 'push -1',
            0xA0DCFD: 'push 1',
            0xA0DD02: 'call 0xa17310',
        },
    )
    instructions(
        c,
        {
            0x579856: 'mov dword ptr [eax], 0x1082624',
            0x47CAEC: 'fld dword ptr [ebp + 8]',
            0x47CAEF: 'fstp dword ptr [edx + 0x428]',
            0x52C988: 'mov eax, dword ptr [edx + 0x5c]',
            0x52C993: 'add ecx, 0x1278',
            0x52C9E0: 'cmp dword ptr [ebp + 8], 0',
            0x52CA18: 'cmp dword ptr [ebp - 0x60], 0',
            0x52CA24: 'add eax, 0x4bc',
            0x52CA40: 'mov dword ptr [edx + 0x5dc], 1',
            0x52CA50: 'mov byte ptr [eax + 0x5e5], 0x13',
            0x52CA5F: 'add ecx, 0x4bc',
            0x52CA7C: 'mov dword ptr [eax + 0x5dc], 1',
            0x52CA8C: 'mov byte ptr [ecx + 0x5e5], 0x13',
            0x52CA93: 'cmp dword ptr [ebp + 8], 1',
            0x52CACB: 'cmp dword ptr [ebp - 0x68], 0',
            0x52CAD7: 'mov eax, dword ptr [edx + 0x4e8]',
            0x52CAE4: 'call 0x4d6650',
            0x52CAEF: 'add ecx, 0x4bc',
            0x52CB0C: 'mov dword ptr [eax + 0x5dc], 1',
            0x52CB1C: 'mov byte ptr [ecx + 0x5e5], 1',
            0x52CB39: 'mov eax, dword ptr [edx + 0x4e8]',
            0x52CB46: 'call 0x4d6650',
            0x52CB51: 'add ecx, 0x4bc',
            0x52CB6E: 'mov dword ptr [eax + 0x5dc], 1',
            0x52CB7E: 'mov byte ptr [ecx + 0x5e5], 1',
            0x52CB8B: 'add edx, 0x4bc',
            0x52CB98: 'mov ecx, dword ptr [eax + 0x4e8]',
            0x52CB9E: 'mov edx, dword ptr [ecx + 0x2c]',
            0x52CBB2: 'mov eax, dword ptr [edx + 0x48]',
            0x52CBB5: 'call eax',
            0x52CC1F: 'movzx ecx, byte ptr [eax + 0x5e5]',
            0x52CC2D: 'mov eax, dword ptr [edx + 0x5dc]',
            0x52CC42: 'mov eax, dword ptr [edx + 0x138]',
            0x52CC48: 'call eax',
            0x52CC5A: 'call 0x5493e0',
            0x52CC64: 'cmp dword ptr [edx + 0xc], 0',
            0x52CC6E: 'je 0x52cc86',
            0x52CC76: 'mov edx, dword ptr [ecx + 0x5d0]',
            0x52CC7C: 'mov dword ptr [edx + 0x4f8], 1',
            0x52CCBD: 'cmp dword ptr [ebp - 0x90], 1',
            0x52CCD4: 'mov eax, dword ptr [edx + 0x148]',
            0x52CCDA: 'call eax',
            0x534F7B: 'jmp dword ptr [ecx*4 + 0x539e94]',
            0x535670: 'sub ecx, 2',
            0x535679: 'cmp dword ptr [ebp - 0xb1c], 0x1b',
            0x535680: 'ja 0x535762',
            0x53568C: 'movzx eax, byte ptr [edx + 0x539f1c]',
            0x535693: 'jmp dword ptr [eax*4 + 0x539f14]',
            0x535762: 'jmp 0x539e73',
        },
    )
    instructions(
        c,
        {
            0x4D68F4: 'push 1',
            0x4D68FC: 'call 0x53a4a0',
            0x4D6934: 'movzx edx, byte ptr [ecx + 0x543]',
            0x4D693D: 'jne 0x4d6a06',
            0x4D69BB: 'push 2',
            0x4D69C6: 'call 0x53a4a0',
            0x4D69DF: 'push 3',
            0x4D69EA: 'call 0x53a4a0',
            0x4D6A21: 'push 1',
            0x4D6A2F: 'call 0x480650',
            0x4D6A40: 'cmp dword ptr [ecx + 0x80], 9',
            0x4D6A47: 'je 0x4d6a84',
            0x4D6A67: 'mov dword ptr [edx + 0x508], eax',
            0x4D6A7E: 'mov dword ptr [edx + 0x504], ecx',
            0x53A4C3: 'mov dword ptr [ecx + 0x5a4], edx',
            0x4D6B08: 'mov dword ptr [ecx + 0x5a4], 2',
            0x4D6B32: 'mov dword ptr [edx + 0x4f8], 2',
            0x4D6B3C: 'fld dword ptr [0x107ece4]',
            0x4D6B45: 'fld dword ptr [0x107e0d8]',
            0x4D6B7D: 'mov eax, dword ptr [edx + 0xc0]',
            0x4D6B85: 'fld dword ptr [0x107ece4]',
            0x4D6B8E: 'fld dword ptr [0x107e0d8]',
            0x4D6BC8: 'mov eax, dword ptr [edx + 0xe0]',
            0x4D6BEF: 'mov edx, dword ptr [ecx + 0x1298]',
            0x4D6BFC: 'jne 0x4d6c30',
            0x4D6BFE: 'fld dword ptr [0x107ece4]',
            0x4D6C07: 'fld dword ptr [0x107e4a0]',
            0x4D6C18: 'add eax, 0x860',
            0x4D6C30: 'fldz',
            0x4D6C35: 'fld dword ptr [0x107e4a0]',
            0x4D6C46: 'add edx, 0x860',
            0x4D6CA1: 'mov dword ptr [edx + 0x504], 0',
            0x4D6CB4: 'mov byte ptr [ecx + 0x53f], 0',
        },
    )
    require(
        (c.u32(0x539EDC) & 255) == 0
        and c.u32(0x539E94) == 0x535660
        and c.u32(0x539F1C + 19 - 2) & 255 == 1
        and c.u32(0x539F18) == 0x535762,
        'v78 skips 1:1 and 1:19 selector arm',
    )
    witnesses(
        c,
        {
            814445: '32',
            814447: '888',
            814453: '840',
            814461: '937',
            814476: '11B604C',
            814477: 'sub_A17310',
            814500: 'switch ( *(_DWORD *)i',
            814685: 'sub_A17310',
            814714: '960',
            814907: '== 1',
            814910: '5807F0',
            814916: '577EF0',
            814921: '577EF0',
            161619: '266',
            238125: '1509',
            238131: '4D6650',
            238152: '1212',
            238168: '+ 12',
            238169: '1272',
            242922: 'switch',
            244602: '361',
            202035: '480650',
            202038: '1288',
            202039: '1284',
            202053: '1444',
            202056: '1272',
            202060: '0.12f',
            202071: '1.2f',
            202076: '1284',
        },
    )
    require(
        [value(c, next(z for z in c.asm(0xA0DB50) if z[0] == pc))[0] for pc in (0xA0DC32, 0xA0DC54)]
        == [face(False, i) for i in (1, 6)],
        'A0DB50 angles',
    )


def formations(c, logic, record):
    lines = [
        '## 兩套長短表，兩種判斷',
        '',
        '`A0A4D0` 的 32 個 [初值](opening-vectors.md) 每個都能對回一次位移加法及 C 的三個連續參數。**K=I+4760**；角度欄是給 C.v50 的浮點數，表內略寫為 π 的倍數。橫線表示這一臂沒有該次呼叫。',
        *table('序', '一般 K≠1', '一般 K=1', '角', '跳球 K=0', '跳球 K≠0', '角'),
    ]
    by_offset = {}
    for fn, jump in ((NORMAL, False), (JUMP, True)):
        parsed = uses(c, fn, jump)
        lines_c = source(c, jump)
        require(parsed.keys() == lines_c.keys(), 'C and PE standing positions')
        for off, (role, cmp, layout, branch, p) in parsed.items():
            line, first = lines_c[off]
            require(first == p.first, 'C and PE first parameter')
            condition = ('=0', '!=0')[layout] if jump else ('!=1', '=1')[layout]
            record(
                'opening-formation',
                f'{fn:X}',
                960 if jump else 0,
                role,
                f'{cmp:X}',
                condition,
                f'{branch:X}',
                off,
                f'{p.add:X}',
                line,
                logic[off].coords,
                compact(p.angle),
                f'{p.turn:X}',
                first,
                f'{p.move:X}',
                '50,68' if p.turn < p.move else '68,50',
                f'{p.after:X}' if p.after else None,
            )
            by_offset[off] = p
    require(by_offset.keys() == logic.keys(), 'one use per constant')
    for role in range(1, 11):
        fields = [role]
        for jump in (False, True):
            for k in (0, 1):
                off = offset(jump, k, role)
                fields.append(f'{off}：{logic[off].coords}' if off else '—')
            fields.append(
                {0: '0', single(pi): 'π', single(3 * pi / 2): '3π/2', single(pi / 2): 'π/2'}[face(jump, role)]
            )
        lines.append(row(*fields))
    lines.extend(
        [
            '',
            '- Game.v7 `A0DD10` 以 P 首鍵作序。只有序 1 給 C.v68 的首參數 1。尾段呼 `A17310(1,−1)`。',
            '- `A0E5C0` 用 [P+960](opening-pairs.md)，C.v68 首參數全 0。K=1 尾段若 `5807F0` 取到 P，隊 0／非零還分別呼 `577EF0(1/0)`。L+560…740 的上述建構賦值有 `11B6A6C` 門檻。',
            '- 雙方通常先 v50 後 v68，但各自**長表的序 7…10** 剛好反過來。跳球每個分支在兩者後才呼 `4D6AC0`；是 16 處候選，不是每人呼 16 次。',
        ]
    )
    return lines, by_offset


def example(logic, players, by_offset, record):
    lines = [
        '## 同一個人會去哪裡',
        '',
        '取 [開場一般路](opening-player.md) 的 N=6，鍵依次 1,2,3,6,7,8；2 與 8 被選、起初 +960=0。顯示 P 鍵 2 的六種結果。向量是初值，假定沒有 6707 更新。',
        *table('K', '6A6C', '函式', '依據', '座標欄', 'x,y,z', '首參數', 'v68 呼叫點'),
    ]
    roles = assign({k: int(k >= 6) for k in SIX}, (2, 8))
    for layout, jump in product(range(3), range(2)):
        place = arrange(layout, 6, 0, jump)
        for key in SIX:
            team = int(key >= 6)
            pair = key - 5 * team
            flag = int(pair == 1) if layout == 2 else 0
            role = roles[key] if jump else key
            if place == 'A0DB50':
                off, angle, first = personal(team, flag)
                v = players[pair, 0, off]
                turn = 0xA0DC71 if team else 0xA0DC4F
                move = 0xA0DCB8 if first else 0xA0DCEA
                obj = 'P'
                label = f'隊 {team}'
            else:
                off = offset(jump, layout, role)
                v = logic[off]
                _, angle, turn, first, move, _ = by_offset[off]
                obj = 'L'
                label = f'+960={role}' if jump else f'鍵 {role}'
            record(
                'opening-placement',
                layout,
                jump,
                place,
                key,
                team,
                flag,
                role if jump else 0,
                obj,
                off,
                v.coords,
                compact(angle),
                first,
                f'{turn:X}',
                f'{move:X}',
            )
            if key == 2:
                lines.append(row(layout, jump, place, label, f'{obj}+{off}', v.coords, first, f'{move:X}'))
    lines.extend(
        [
            '',
            'K=2、`11B6A6C` 關才走例中的 `A0DB50`：依隊 0／非零取 P+840／888，對應 3π/2、π/2；隊 0 且 P+937 非零才傳 1。末寫 `11B604C=3` 並呼 `A17310(1,−1)`。開旗但人數不足則回 v7 的短表，不改走這條。',
        ]
    )
    return lines


def character(record):
    lines = [
        '## 首參數改變了什麼',
        '',
        '以 [P+40](opening-roster.md) 的 CLogicCharacter 為準。`579856` 寫虛表 `1082624`，C.v50 `47CAD0` 寫 +1064，C.v68 `52C940` 的三分量進 +1212…1220，再把地址給 P+44 物件的 v18。',
        *table('首參數', 'K', '先呼 4D6650', '向量點', 'C+1500', 'C+1509', 'v78 的前兩值'),
    ]
    for f, k, give, xyz, group, number in [
        (0, '=0', None, '52CA5F', '52CA7C', '52CA8C'),
        (0, '!=0', None, '52CA24', '52CA40', '52CA50'),
        (1, '=0', '52CB46', '52CB51', '52CB6E', '52CB7E'),
        (1, '!=0', '52CAE4', '52CAEF', '52CB0C', '52CB1C'),
    ]:
        num = 1 if f else 19
        record('opening-character', f, k, give, xyz, group, number, 1, num, '52CBB5', '52CC48')
        lines.append(row(f, k, give or '—', xyz, group, number, f'1:{num}'))
    lines.extend(
        [
            '',
            '1. 首參數 1 才在其中先呼 `4D6650`。它經 `53A4A0` 寫本人 C+1444=1；B+1347=0 時再按不同鍵的同隊／異隊寫 2／3。B 是 C+1488 指向的球。另有 `480650(1)`，L+128≠9 才把原 B+1284 移到 +1288、+1284 改為此人的鍵。',
            '2. 兩路都有 C.v78 `534ED0`、`5493E0`。雖然 [選名表](motions.md) 有 1:1、1:19，這次 v78 的組 1 內表對 1（下界外）與 19 都走 `535762`，**不能說這個呼叫已經選名播放**。I+4740=0 時還直接寫 B+1272=1。',
            '3. 若為跳球，接著的 `4D6AC0` 又寫 C+1444=2、B+1272=2、B+1284=0。球 v48、v56 都給 `(6.5,0.12,0)`，C+2144 的三分量才是 `(K=0 ? 6.5 : 0,1.2,0)`。不要把這兩個高度或 [6602 的後續](opening-start.md) 當成同一次寫。',
            '表：`opening-formation`、`opening-placement`、`opening-character`。球的直接寫與排入差別見 [球狀態](ball-states.md)。',
        ]
    )
    return lines


def report(c, record, check):
    verify(c)
    logic, players = constants(c)
    first, by_offset = formations(c, logic, record)
    document(
        'formation',
        '開場站位：怎麼挑向量，何時改球狀態',
        [first, example(logic, players, by_offset, record), character(record)],
        check,
    )
