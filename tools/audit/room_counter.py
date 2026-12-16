"""Room 7025 and two independent update tests. Do not infer a network schedule from any of them."""

import struct
from itertools import product

from client import BASE, instructions, require, row, single, table
from creation_ui import csv, witnesses
from lobby_ui import screen
from room_actions import special
from room_gates import Gate
from room_probe import COMMAND, dispatch, document, immediate, setter, translated
from room_ready import requested
from ui_calls import literal

TABLES = {
    'room-counter': 'type counter branchVA chatKey call55F230arg command3Candidates blocks',
    'room-counter-close': 'counter factory pushVA checkVA callVA command',
    'room-counter5': 'sample mode chief flag690C flag5708 layout4760 flag6B20 flag6604 blocks start8 start9 pause8 pause9 cancel8 cancel9 readyCancel8 readyCancel9',
    'room-auto': 'sample mode chief flag5708 layout4760 flag6B24 armed2252 armed2124 before2108 delta after2108 after2124 write1853 start6022',
    'room-resume': 'mode chief nodes4496 pending1884 before1888 delta after1888 after1884 writeStart8',
}
CASES = (0x81838E, 0x818368, 0x818476, 0x81807F, 0x818476, 0x817A3C)
CLOSE = (
    (0, 19, 0x8183F0, 0x81840B, 0x81841D),
    (3, 68, 0x8180E1, 0x81822D, 0x818242),
    (3, 70, 0x81811E, 0x81824A, 0x81825F),
    (3, 17, 0x81815B, 0x818267, 0x81827C),
    (3, 94, 0x818198, 0x818284, 0x818296),
    (3, 36, 0x8181D5, 0x81829E, 0x8182B0),
    (3, 30, 0x818212, 0x8182B8, 0x8182CA),
)


def counter(kind, value):
    if kind != 2:
        return None, False, None, ()
    branch = CASES[value] if 0 <= value <= 5 else 0x818476
    chat = 1 <= value <= 5
    return (
        branch,
        chat,
        47 if chat else (48 if value == 0 else None),
        tuple(k for n, k, *_ in CLOSE if n == value),
    )


def blocks(g, flag):
    """7025, type 2, case 5. Stable chief() across re-reads; independent of 831840."""
    club = g.f5708 == 1
    swap = special(flag, g.mode, g.f5708, g.layout)
    if g.chief == 1:
        if club:
            yield 'host5708'
        else:
            yield 'hostNormal'
            yield 'hostPause'
        if g.mode == 4:
            yield 'hostCancel' if swap else 'hostNoCancel'
    else:
        if club:
            yield 'otherF5708' if g.ready else 'other5708'
        elif g.ready:
            yield 'otherF'
        if g.mode == 4 and g.chief == 2:
            yield 'secondCancel' if swap else 'secondPause'
    if g.f6604 == 1:
        yield 'counter6604'


def auto(g, flag, armed, pending, elapsed, dt):
    # Only the S+2108 block of v50. Return new stored float, latch, whether 812240(1) is called.
    total = single(elapsed)
    if pending == 1:
        total = single(total + single(dt))
    done = pending == 1 and armed == 1 and total > 5 and special(flag, g.mode, g.f5708, g.layout)
    return total, 0 if done else pending, done and g.chief == 1


def resume(mode, chief, nodes, pending, elapsed, dt):
    # Includes all nodes, NOT the two unmarked counts used for the Ready test.
    total = single(elapsed)
    if pending:
        total = single(total + single(dt))
    done = bool(pending) and total >= 3
    return total, 0 if done else pending, done and chief == 1 and (mode == 5 or nodes % 2 == 0)


def message(c, sc, routes, record):
    via, (first, second) = dispatch(c, routes, 7025, 0x817990, (4, 4))
    instructions(
        c,
        {
            0x8179FA: 'cmp dword ptr [ebp - 0x18], 2',
            0x8179FE: 'jne 0x81855d',
            0x817A0C: 'push 0x109ff1c',
            0x817A11: 'call 0xb358e0',
            0x817A22: 'cmp dword ptr [ebp - 0x108], 5',
            0x817A29: 'ja 0x818476',
            0x817A35: 'jmp dword ptr [ecx*4 + 0x818570]',
            0x8182D5: 'cmp dword ptr [ecx + 0x4cc], 4',
            0x8182DC: 'jne 0x818363',
            0x818363: 'jmp 0x818476',
            0x818389: 'jmp 0x818476',
            0x818435: 'cmp dword ptr [ebp - 0x24], 0',
            0x818439: 'je 0x81844a',
            0x81843B: 'push 0',
            0x818445: 'mov edx, dword ptr [eax + 0x20]',
            0x818448: 'call edx',
            0x81844C: 'push 0x30',
            0x818471: 'call 0x55f230',
            0x818476: 'cmp dword ptr [ebp - 0x14], 1',
            0x81847A: 'jl 0x81855d',
            0x818480: 'cmp dword ptr [ebp - 0x14], 5',
            0x818484: 'jg 0x81855d',
            0x81850C: 'call 0xc538e0',
            0x818513: 'push 0x2f',
            0x818538: 'call 0x55f230',
        },
    )
    witnesses(
        c,
        {
            580799: 'a2',
            580801: 'a2[1]',
            580804: '!= 2',
            580808: 'DisplayCounter Type %d Counter %d',
            580825: '48',
            580830: '[447]',
            580860: '[307]',
            580949: '<= 5',
            580964: 'C538E0',
            580966: '47',
        },
    )
    require(tuple(c.u32(0x818570 + 4 * n) for n in range(6)) == CASES, 'counter jump table')
    key, line, value = translated(c, sc, 0x8184A5)
    for n, k, push, test, pc in CLOSE:
        instructions(
            c,
            {
                push: f'push {k:#x}',
                test: 'call ' + hex({68: 0x7A1C80, 70: 0x7C63E0, 17: 0x6BC7F0, 94: 0x8F1B80}.get(k, 0x5F7F20)),
            },
        )
        require(immediate(c, pc, COMMAND) == 3, 'counter command')
        record('room-counter-close', n, k, f'{push:X}', f'{test:X}', f'{pc:X}', 3)
    code = c.asm(0x817990)
    for pc, name in ((0x81830B, 'mailbox'), (0x818336, 'quickinventory'), (0x818361, 'skillbag')):
        i = next(i for i, ins in enumerate(code) if ins[0] == pc)
        require(literal(c, code[i - 9][2]) == 'button_' + name and setter(c, pc)[1:] == (8, 0), name)
    notes = ('查 19；另查 icon_swear', '暫停 v8(0)', '共用尾', '查六層；M4 關三鍵', '共用尾', '依身分換鍵')
    lines = table('首值', '次值', '分支', '特別動作', '交聊天欄', '55F230 引數')
    for kind, x in ((1, 5), *((2, j) for j in (-1, *range(7)))):
        addr, chat, sound, layers = counter(kind, x)
        branch = f'{addr:X}' if addr else ''
        note = notes[x] if kind == 2 and 0 <= x <= 5 else '–'
        record(
            'room-counter',
            kind,
            x,
            branch,
            key if chat else '',
            sound,
            csv(layers),
            'case5' if kind == 2 and x == 5 else 'counter1' if kind == 2 and x == 1 else '',
        )
        lines.append(row(kind, x, branch or '–', note, '是' if chat else '否', sound or '–'))
    return [
        '## 倒數不是本機累加出來的數字',
        '',
        f'Room 收 7025，`{via:X} → 817990`。`{first:X}`、`{second:X}` 各讀 4 B，**讀完才比首值 2**。`DisplayCounter Type %d Counter %d`，次值查 `818570`。只看這個讀者，不把 VSLobby 算進來。',
        *lines,
        '',
        f'- 共用尾 1…5 用 {key}（台版 L{line}「{value}」），帶入的是第二欄，`81850C` 呼 `C538E0`。0 不出這行，`55F230` 第一引數也換了。未推定收到 5 之後必收到 4。',
        '- 3 依次查 68、70、17、94、36、30，0 查 19。各自檢查通過才向[畫面佇列](room-entry.md)提命令 3。M=4 的三鍵是 mailbox、quickinventory、skillbag，這次只有 v8(0)。',
    ]


def switches(c, record):
    instructions(
        c,
        {
            0x817A44: 'call 0x834880',
            0x817A49: 'cmp eax, 1',
            0x817A4C: 'jne 0x817caf',
            0x817A77: 'mov ecx, dword ptr [eax + 0x164c]',
            0x817A80: 'cmp dword ptr [ebp - 0x64], 1',
            0x817A84: 'jne 0x817aac',
            0x817AA7: 'jmp 0x817b30',
            0x817B30: 'cmp dword ptr [0x11b6b20], 1',
            0x817B37: 'jne 0x817c7a',
            0x817B62: 'mov edx, dword ptr [ecx + 0x164c]',
            0x817B6B: 'cmp dword ptr [ebp - 0x6c], 1',
            0x817B6F: 'je 0x817c7a',
            0x817B9A: 'mov edx, dword ptr [ecx + 0x1298]',
            0x817BA3: 'cmp dword ptr [ebp - 0x74], 0',
            0x817BA7: 'je 0x817be1',
            0x817BCE: 'mov edx, dword ptr [ecx + 0x1298]',
            0x817BD7: 'cmp dword ptr [ebp - 0x7c], 1',
            0x817BDB: 'jne 0x817c7a',
            0x817BE7: 'cmp dword ptr [eax + 0x4cc], 4',
            0x817BEE: 'jne 0x817c7a',
            0x817C78: 'jmp 0x817caa',
            0x817C80: 'cmp dword ptr [ecx + 0x4cc], 4',
            0x817C87: 'jne 0x817caa',
            0x817CAA: 'jmp 0x817ffb',
            0x817CD4: 'mov edx, dword ptr [ecx + 0x164c]',
            0x817CE0: 'cmp dword ptr [ebp - 0x84], 1',
            0x817CE7: 'jne 0x817d3a',
            0x817CE9: 'cmp dword ptr [0x11b690c], 0',
            0x817CF0: 'je 0x817d17',
            0x817D15: 'jmp 0x817d38',
            0x817D38: 'jmp 0x817d64',
            0x817D3A: 'cmp dword ptr [0x11b690c], 0',
            0x817D41: 'je 0x817d64',
            0x817D64: 'cmp dword ptr [0x11b6b20], 1',
            0x817D6B: 'jne 0x817f2d',
            0x817D9C: 'mov edx, dword ptr [ecx + 0x164c]',
            0x817DA8: 'cmp dword ptr [ebp - 0x8c], 1',
            0x817DAF: 'je 0x817f2d',
            0x817DE0: 'mov edx, dword ptr [ecx + 0x1298]',
            0x817DEC: 'cmp dword ptr [ebp - 0x94], 0',
            0x817DF3: 'je 0x817e39',
            0x817E20: 'mov edx, dword ptr [ecx + 0x1298]',
            0x817E2C: 'cmp dword ptr [ebp - 0x9c], 1',
            0x817E33: 'jne 0x817f2d',
            0x817E3F: 'cmp dword ptr [eax + 0x4cc], 4',
            0x817E46: 'jne 0x817f2d',
            0x817E54: 'call 0x834880',
            0x817E59: 'cmp eax, 2',
            0x817E5C: 'jne 0x817f2d',
            0x817F28: 'jmp 0x817ffb',
            0x817F33: 'cmp dword ptr [ecx + 0x4cc], 4',
            0x817F3A: 'jne 0x817ffb',
            0x817F48: 'call 0x834880',
            0x817F4D: 'cmp eax, 2',
            0x817F50: 'jne 0x817ffb',
            0x818026: 'mov dl, byte ptr [ecx + 0x19cc]',
            0x818033: 'cmp eax, 1',
            0x818036: 'jne 0x81807a',
            0x81807A: 'jmp 0x818476',
        },
    )
    witnesses(
        c,
        {
            580871: '834880',
            580882: '11B6B20',
            580901: '== 1',
            580912: '11B690C',
            580924: '11B6B20',
            580929: '== 2',
            580938: '== 2',
        },
    )
    lines = table(
        '例', 'M', 'chief', 'F', '5708', '4760', 'B20', '6604', '開始', '暫停', '取消隊伍賽', '取消準備'
    )
    for name, g, flag in (
        ('normal', Gate(0, 1), 1),
        ('club', Gate(0, 1, f5708=1), 1),
        ('locked', Gate(0, 1, f6604=1), 1),
        ('host', Gate(4, 1), 1),
        ('old', Gate(4, 1), 0),
        ('wide', Gate(4, 1, layout=2), 1),
        ('guest', Gate(4, 0, ready=1), 1),
        ('guestClub', Gate(4, 0, f5708=1), 1),
        ('both', Gate(4, 0, f5708=1, ready=1), 1),
        ('second', Gate(4, 2, layout=1), 1),
        ('secondOff', Gate(4, 2), 0),
        ('secondLock', Gate(4, 2, f6604=1, ready=1), 0),
        ('hostLock', Gate(4, 1, f6604=1), 1),
        ('free', Gate(5, 1), 1),
    ):
        keys = tuple(blocks(g, flag))
        values = requested(c, keys, ('gamestart', 'gamepause', 'cancelteamgame', 'ReadyCancel'))
        header = (name, g.mode, g.chief, g.ready, g.f5708, g.layout, flag, g.f6604)
        record('room-counter5', *header, csv(keys), *values)
        pairs = ['/'.join('–' if v is None else str(v) for v in values[i : i + 2]) for i in range(0, 8, 2)]
        lines.append(row(*header, *pairs))
    return [
        '## 次值 5：剛開的暫停可以又被關掉',
        '',
        '從 `room-button-writes.tsv` 的呼叫分組取最後寫入，欄為 **v8/v9**。– 是這一段沒改，並非 0。F 是 11B690C，B20 是 11B6B20。只看指定的四個指標。',
        *lines,
        '',
        '- `host`：chief=1 且 I+5708≠1，先開暫停。B20=1、I+4760 為 0 或 1 且 M=4 時又改成關暫停、開取消隊伍賽；**這裡不查 S+2252**。換成 chief=2 在 M4 也有兩條路。',
        '- chief≠1 且 F 開會關取消準備的 v8。這支末尾 I+6604=1 只再關暫停，不能套用 [831840](room-gates.md) 一次關三鍵的結果。',
    ]


def clocks(c, record):
    screen(c, 3, 'Room', {42: 0x808AD0, 50: 0x808DB0})
    for addr, t in ((0x107A3B8, 5), (0x111E348, 3)):
        require(struct.unpack_from('<d', c.pe, addr - BASE)[0] == t, 'v50 exact threshold')
    instructions(
        c,
        {
            0x806087: 'mov dword ptr [eax + 0x8cc], 0',
            0x8061AA: 'fstp dword ptr [ecx + 0x83c]',
            0x8061B6: 'mov dword ptr [edx + 0x84c], 0',
            0x806C77: 'mov byte ptr [edx + 0x75c], 0',
            0x808ADC: 'mov dword ptr [eax + 0x8cc], 0',
            0x835122: 'cmp dword ptr [eax + 0x4cc], 1',
            0x835129: 'jne 0x83513b',
            0x835131: 'mov dword ptr [ecx + 0x8cc], 1',
            0x83514B: 'call 0xfe0cc4',
            0x835166: 'call 0xfe0cc4',
            0x835180: 'cmp dword ptr [ebp - 0xbc], 0',
            0x835231: 'push 4',
            0x835239: 'call 0x805f10',
            0x8131A1: 'cmp dword ptr [0x11b6b20], 1',
            0x8131A8: 'jne 0x81328c',
            0x8131D3: 'mov ecx, dword ptr [ebp - 0x150]',
            0x8131E5: 'cmp dword ptr [ebp - 0x154], 0',
            0x8131EC: 'je 0x81322e',
            0x813219: 'mov edx, dword ptr [ecx + 0x1298]',
            0x813225: 'cmp dword ptr [ebp - 0x15c], 1',
            0x81322C: 'jne 0x81328c',
            0x813259: 'mov edx, dword ptr [ecx + 0x164c]',
            0x813265: 'cmp dword ptr [ebp - 0x164], 1',
            0x81326C: 'je 0x81328c',
            0x813274: 'fldz',
            0x813276: 'fstp dword ptr [eax + 0x83c]',
            0x813282: 'mov dword ptr [ecx + 0x84c], 1',
            0x808E86: 'cmp dword ptr [eax + 0x84c], 1',
            0x808E8D: 'jne 0x808eaa',
            0x808E95: 'fld dword ptr [ecx + 0x83c]',
            0x808E9B: 'fadd dword ptr [ebp + 8]',
            0x808EA4: 'fstp dword ptr [edx + 0x83c]',
            0x8092CD: 'call 0x834880',
            0x8092D2: 'mov dword ptr [ebp - 0x10], eax',
            0x8098D4: 'cmp dword ptr [0x11b6b24], 1',
            0x8098DB: 'jne 0x809ac6',
            0x80990C: 'mov ecx, dword ptr [eax + 0x164c]',
            0x809918: 'cmp dword ptr [ebp - 0x216c], 1',
            0x80991F: 'je 0x809ac6',
            0x80992B: 'cmp dword ptr [edx + 0x8cc], 1',
            0x809932: 'jne 0x809ac6',
            0x809963: 'mov edx, dword ptr [ecx + 0x1298]',
            0x80996F: 'cmp dword ptr [ebp - 0x2174], 0',
            0x809976: 'je 0x8099bc',
            0x8099A3: 'mov edx, dword ptr [ecx + 0x1298]',
            0x8099AF: 'cmp dword ptr [ebp - 0x217c], 1',
            0x8099B6: 'jne 0x809ac6',
            0x8099C2: 'cmp dword ptr [eax + 0x4cc], 4',
            0x8099C9: 'jne 0x809ac6',
            0x8099D5: 'cmp dword ptr [ecx + 0x84c], 1',
            0x8099DC: 'jne 0x809ac6',
            0x8099E8: 'fld dword ptr [edx + 0x83c]',
            0x8099EE: 'fcomp qword ptr [0x107a3b8]',
            0x8099F6: 'test ah, 0x41',
            0x8099F9: 'jne 0x809ac6',
            0x8099FF: 'cmp dword ptr [ebp - 0x10], 1',
            0x809A03: 'jne 0x809ab6',
            0x809A97: 'call 0x833dd0',
            0x809AA2: 'mov byte ptr [ecx + 0x73d], 1',
            0x809AB1: 'call 0x812240',
            0x809ABC: 'mov dword ptr [edx + 0x84c], 0',
        },
    )
    instructions(
        c,
        {
            0x81941E: 'mov byte ptr [eax + 0x75c], 1',
            0x81942B: 'mov byte ptr [ecx + 0x73d], 0',
            0x81943A: 'fstp dword ptr [edx + 0x760]',
            0x8198B4: 'mov byte ptr [ecx + 0x75c], 1',
            0x8198C1: 'mov byte ptr [edx + 0x73d], 0',
            0x8198D0: 'fstp dword ptr [eax + 0x760]',
            0x809E61: 'movzx edx, byte ptr [ecx + 0x75c]',
            0x809E6A: 'je 0x80a001',
            0x809E76: 'fld dword ptr [eax + 0x760]',
            0x809E7C: 'fadd dword ptr [ebp + 8]',
            0x809E85: 'fstp dword ptr [ecx + 0x760]',
            0x809E91: 'fld dword ptr [edx + 0x760]',
            0x809E97: 'fcomp qword ptr [0x111e348]',
            0x809E9F: 'test ah, 1',
            0x809EA2: 'jne 0x80a001',
            0x809EFB: 'call 0x5a8980',
            0x809F06: 'cmp dword ptr [ebp - 0x209c], 0',
            0x809F0D: 'je 0x809ff4',
            0x809F19: 'cmp dword ptr [ecx + 0x2e0], 1',
            0x809F20: 'jne 0x809ff4',
            0x809F2C: 'cmp dword ptr [edx + 0x4cc], 5',
            0x809F33: 'jne 0x809f9d',
            0x809F50: 'cmp dword ptr [ebp - 0x20a0], 6',
            0x809F57: 'jge 0x809f78',
            0x809F71: 'call 0xc407f0',
            0x809F99: 'call eax',
            0x809FBE: 'call 0x5a8c50',
            0x809FC3: 'and eax, 0x80000001',
            0x809FCF: 'test eax, eax',
            0x809FD1: 'jne 0x809ff4',
            0x809FF2: 'call eax',
            0x809FFA: 'mov byte ptr [ecx + 0x75c], 0',
        },
    )
    witnesses(
        c,
        {
            573803: '563',
            573822: '531',
            574003: '1884',
            574536: '2252',
            593409: '563',
            593436: '805F10',
            578826: '11B6B20',
            578835: '2108',
            578836: '2124',
            574799: '531',
            574800: '[527] + a2',
            574875: '834880',
            574966: '11B6B24',
            574978: '> 5.0',
            574980: '== 1',
            574988: '812240(1)',
            574990: '[531]',
            581279: '1884',
            581523: '1884',
            575097: '>= 3.0',
            575103: 'if ( v149 == nullptr || *((_DWORD *)v149 + 184) != 1 )',
            575113: '% 2',
            575116: '1884',
        },
    )
    lines = table('例', 'chief', 'B24', 'S+2252', 'S+2124', '起點', '步長', '累加後', '新 2124', '呼開始')
    for name, g, flag, armed, pending, elapsed, dt in (
        ('edge', Gate(4, 1), 1, 1, 1, 4.75, 0.25),
        ('pass', Gate(4, 1), 1, 1, 1, 5, 0.25),
        ('guest', Gate(4, 0), 1, 1, 1, 5, 0.25),
        ('second', Gate(4, 2), 1, 1, 1, 5, 0.25),
        ('off', Gate(4, 1), 0, 1, 1, 5, 0.25),
        ('unarmed', Gate(4, 1), 1, 0, 1, 5, 0.25),
        ('stopped', Gate(4, 1), 1, 1, 0, 6, 0.25),
        ('wide', Gate(4, 1, layout=2), 1, 1, 1, 5, 0.25),
        ('club', Gate(4, 1, f5708=1), 1, 1, 1, 5, 0.25),
        ('other', Gate(1, 1), 1, 1, 1, 5, 0.25),
    ):
        total, new, call = auto(g, flag, armed, pending, elapsed, dt)
        args = (g.chief, flag, armed, pending, elapsed, dt, total, new)
        record('room-auto', name, g.mode, g.chief, g.f5708, g.layout, *args[1:], 1 if call else None, int(call))
        if g.mode == 4 and not g.f5708 and not g.layout:
            lines.append(row(name, *args, int(call)))
    for mode, role, n, pending, dt in product((0, 4, 5), range(3), (3, 4), range(2), (0.125, 0.25)):
        total, new, enable = resume(mode, role, n, pending, 2.75, dt)
        record('room-resume', mode, role, n, pending, 2.75, dt, total, new, 1 if enable else None)
    return [
        '## 另一個開始入口：大於五，不是等於五',
        '',
        '以上是收 7025。以下是 **Room.v50** 兩個獨立片段。輸入步長為 a2，累加存回單精度才比較。例用二進位可精確表示的小數，不主張實際更新頻率。',
        '',
        '1. v41 清 S+2252、+2108、+2124。`8350E0`（8010）若進入時 M=1，在讀首值前已設 S+2252=1；首值 0 還可設 M=4。v42 `808ADC` 清 S+2252。',
        '2. [4010](room-settings.md) 尾端要求 **B20=1**、I+4760 為 0 或 1、I+5708≠1，才設 S+2108=0、S+2124=1。',
        '3. S+2124=1 便累加 +2108。更新檢查改看 **11B6B24**（B24），另需 M=4、I+5708≠1、I+4760 為 0 或 1、S+2252=1、S+2124=1、S+2108 **>5.0**。此時只有 chief=1 會置 S+1853=1，呼 `812240(1)`；**不管 chief 都會清 +2124**。',
        '',
        '表內固定 M=4、I+5708=0、I+4760=0。兩個全域開關的初始化見[旗標](room-gates.md)，非零只當條件。',
        *lines,
        '',
        '## 三的比較不會送開始',
        '',
        '[6047 與 6025／8070 的非零結果分支](room-replies.md)各有房長設 S+1884=1、+1888=0 的位置。這一路是 `809E61` 看 +1884 非零才累加 +1888，**≥3.0** 便重新查本機。',
        '',
        '若仍為 chief=1，M=5 時經六次 `C407F0` 到 `809F99`；否則 `5A8C50()` 的**節點數**為偶數才到 `809FF2`。兩處都是對開始呼 **v8(1)**，沒有 v9，也不是 `812240`。達標但沒找到本機、身分不合或人數不合仍到 `809FFA` 清 +1884。見 `room-resume.tsv`。',
    ]


def report(c, sc, routes, record, check):
    document(
        'counter',
        '倒數、開始與再啟用的三個來源',
        (message(c, sc, routes, record), switches(c, record), clocks(c, record)),
        check,
    )
