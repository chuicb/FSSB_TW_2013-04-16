"""831840: project the selected, verified v8/v9 calls in branch order, including the common tail."""

import re
from typing import NamedTuple

from client import instructions, require, row, table
from creation_gates import initial
from creation_ui import csv, witnesses
from room_buttons import FIELDS
from room_probe import ENTER, document, setter
from ui_calls import bound_lookup, literal_lookups

RESET = 0x831840
CASES = (0x83221D, 0x832514, 0x833043, 0x833104, 0x833141, 0x8333AC)
TABLES = {
    'room-flags': 'global width stores last uses note',
    'room-reset-sites': 'caller callVA Cline',
    'room-setters': 'block Cline lookupVA storage id slot arg callVA',
    'room-gates': 'sample mode chief wait1853 ready690C unmarked0 unmarked1 layout4760 tag4828 flag5708 flag6701 flag1640 flag6604 flag69F8 flag1632 flag188 flag189 value6852 blocks start8 start9 pause8 pause9 team8 players8 players9 map8 cancel8 cancel9 combo8',
}
# Each pair: reviewed C line (minus 592249) and executable call, not sorted by C.
BLOCKS = {
    'TWN': ((27, 0x831F96), (34, 0x831FFF), (35, 0x83200E)),
    'base': (
        (71, 0x832130),
        (72, 0x83213F),
        (73, 0x83214E),
        (74, 0x83215D),
        (77, 0x83218A),
        (78, 0x832199),
        (79, 0x8321A8),
        (80, 0x8321B7),
    ),
    'team': ((88, 0x83222A),),
    'host': ((91, 0x832243),),
    'ready': ((94, 0x83225B),),
    'go': ((108, 0x83227D),),
    'wait': ((98, 0x83228E),),
    'unequal': ((120, 0x832391),),
    'arrows': ((134, 0x83244F), (135, 0x832471), (136, 0x832493), (137, 0x8324B5)),
    'guestReady': ((141, 0x8324CF), (142, 0x8324DE)),
    'guest': ((146, 0x8324EF), (147, 0x8324FE), (148, 0x83250D)),
    'M1show': ((177, 0x832824), (178, 0x832833)),
    'M1enable': ((294, 0x832D19), (295, 0x832D28)),
    'M1toggle': ((302, 0x832D8B), (303, 0x832D9A)),
    'M4pause': ((518, 0x833198),),
    'M4hide': ((520, 0x8331B0),),
    'M4show': ((522, 0x8331C1),),
    'M4second': ((524, 0x8331D0), (525, 0x8331DF), (526, 0x8331EE), (527, 0x8331FD)),
    'M4go': ((532, 0x833227),),
    'M4host': ((533, 0x833236), (536, 0x83328B), (537, 0x83329A)),
    'M4fixed': ((540, 0x8332E9), (541, 0x8332F8)),
    'M4map': ((546, 0x83334B), (547, 0x83335A)),
    'M5side': ((555, 0x8333CC), (556, 0x8333EE)),
    'M5host': ((559, 0x833407),),
    'M5go': ((563, 0x833427),),
    'M5wait': ((561, 0x833438),),
    'M5map': ((564, 0x83345A), (565, 0x83347C)),
    'M5fixed': ((568, 0x8334C2), (569, 0x8334D1)),
    'M5lock': ((587, 0x8335C1), (588, 0x8335D0)),
    'M5guest': ((592, 0x8335E1),),
    '6604': (
        (382, 0x833643),
        (383, 0x833664),
        (384, 0x833685),
        (385, 0x8336A6),
        (386, 0x8336C7),
        (387, 0x8336E8),
    ),
    'lock': (
        (411, 0x833852),
        (413, 0x83387D),
        (415, 0x8338A8),
        (417, 0x8338D3),
        (421, 0x833929),
        (423, 0x833954),
        (425, 0x83397F),
        (427, 0x8339AA),
        (429, 0x8339D5),
    ),
    'combo': ((451, 0x833B81), (453, 0x833BAC), (455, 0x833BD7), (457, 0x833C02), (459, 0x833C2D)),
    '6852': ((476, 0x833D4D), (478, 0x833D62)),
}


class Gate(NamedTuple):
    mode: int
    chief: int
    wait: int = 0
    ready: int = 0
    left: int = 2
    right: int = 2
    layout: int = 0
    tag: int = 0
    f5708: int = 0
    f6701: int = 0
    f1640: int = 0
    f6604: int = 0
    f69f8: int = 0
    f1632: int = 0
    f188: int = 0
    f189: int = 0
    f6852: int = -1


def active(g):
    """Assume valid controls, aliases from v41, stable flag reads and no intervening writes."""
    if g.mode != 5:
        yield 'TWN'
    yield 'base'
    if g.mode == 0:
        yield 'team'
        if g.chief == 1:
            yield 'host'
            yield 'ready' if g.ready else 'wait' if g.wait else 'go'
            if g.left != g.right:
                yield 'unequal'
            yield 'arrows'
        else:
            yield 'guestReady' if g.ready else 'guest'
    elif g.mode == 1:
        if g.f6701:
            if g.layout in (0, 1) and not g.f6604 and g.f5708 != 1:
                yield 'M1show'
                if g.chief:
                    yield 'M1enable'
        elif g.chief and g.f5708 == 1 and g.f1640 == 1:
            yield 'M1toggle'
    elif g.mode == 4:
        if g.chief == 2:
            if g.f5708 != 1:
                yield 'M4pause'
                yield 'M4hide' if g.ready else 'M4show'
            yield 'M4second'
        elif g.chief == 1:
            if not g.wait:
                yield 'M4go'
            yield 'M4host'
            if g.layout == 1:
                yield 'M4fixed'
            elif not g.f6604:
                yield 'M4map'
    elif g.mode == 5:
        yield 'M5side'
        if g.chief:
            yield 'M5host'
            yield 'M5wait' if g.wait else 'M5go'
            yield 'M5map'
            if g.tag == 6:
                yield 'M5fixed'
            yield 'M5lock'
        else:
            yield 'M5guest'
    if g.f6604 == 1:
        yield '6604'
    if g.f69f8 and g.mode != 5:
        if g.f1632 and (g.f188 or g.f189):
            yield 'lock'
        elif not g.f188 or not g.f189:
            yield 'combo'
    if g.f6852 != -1:
        yield '6852'


class Controls(NamedTuple):
    start8: int
    start9: int
    pause8: int
    pause9: int
    team8: int | None
    players8: int
    players9: int | None
    map8: int
    cancel8: int | None
    cancel9: int | None
    combo8: int | None


def project(bank, g):
    values = {}
    for block in active(g):
        for name, slot, arg in bank[block]:
            values[name, slot] = arg if arg is not None else int(not g.wait)

    def pair(part):
        return [values.get((part, v)) for v in (8, 9)]

    require(
        pair('players_left') == pair('players_right') and pair('map_left') == pair('map_right'), 'paired arrows'
    )
    combo = {values.get((f'combo_position_{i}', 8)) for i in range(5)}
    require(len(combo) == 1, 'common position tail')
    return Controls(
        *pair('gamestart'),
        *pair('gamepause'),
        pair('teamchange')[0],
        *pair('players_left'),
        pair('map_left')[0],
        *pair('cancelteamgame'),
        combo.pop(),
    )


def read_bank(c, record):
    code = c.asm(RESET)
    binding = {}
    for i, pc, name in literal_lookups(c, RESET):
        if re.fullmatch(
            r'button_(?:game(?:start|pause)|teamchange|cancelteamgame|(?:map|players)_(?:left|right)|combo_position_[0-4])',
            name,
        ):
            m = re.fullmatch(r'dword ptr \[ebp - (0x\w+|\d+)\], eax', code[i + 1][2])
            require(code[i + 1][1] == 'mov' and m and -int(m[1], 0) not in binding, name)
            binding[-int(m[1], 0)] = pc, name
    for name, field in FIELDS.items():
        if field <= 1792:
            binding[field] = bound_lookup(c, ENTER, 'button_' + name, field), 'button_' + name
    bank = {}
    for block, group in BLOCKS.items():
        bank[block] = []
        for number, pc in group:
            line = 592249 + number
            ref, slot, arg = setter(c, pc)
            lookup, key = binding[ref]
            stmt = c.lines[line]
            require(c.fn(line) == c.fn_at(pc) == RESET and f'+ {4 * slot}))' in stmt, f'{pc:X}: branch call')
            if ref > 0:
                require(f'this + {ref})' in stmt, 'stored control')
            else:
                m = re.search(r'\)\)\((v\d+), ', stmt)
                require(
                    m and any(re.search(rf'\b{m[1]} = .*"{key}"', s) for s in c.lines[592159:line]),
                    f'{pc:X}: {key}',
                )
            suffix = ', *(_BYTE *)(this + 1853) == 0);' if arg is None else f', {arg});'
            require(stmt.endswith(suffix), f'L{line}: requested value')
            record(
                'room-setters',
                block,
                line,
                f'{lookup:X}',
                ('S' if ref > 0 else 'EBP') + f'{ref:+}',
                key,
                slot,
                '!1853' if arg is None else arg,
                f'{pc:X}',
            )
            bank[block].append((key[7:], slot, arg))
    return bank


def calls(c, record):
    callers = c.xrefs({RESET})[RESET]
    require(len(callers) == 24, '831840 direct call count')
    # Site ordinal is not a reliable C line in repeated branches. Export the function header.
    for v in callers:
        f = c.fn_at(v)
        record('room-reset-sites', f'{f:X}', f'{v:X}', c.line[f])
    require(tuple(c.u32(0x833DAC + 4 * k) for k in range(6)) == CASES, 'M jump table')
    instructions(
        c,
        {
            0x831851: 'push 0',
            0x831859: 'call 0x834880',
            0x83185E: 'mov dword ptr [ebp - 0x10], eax',
            0x831A16: 'cmp dword ptr [ecx + 0x4cc], 5',
            0x831A1D: 'je 0x8320e7',
            0x8321F7: 'mov edx, dword ptr [ecx + 0x4cc]',
            0x832203: 'cmp dword ptr [ebp - 0x1ec], 5',
            0x83220A: 'ja 0x8335e3',
            0x832216: 'jmp dword ptr [eax*4 + 0x833dac]',
            0x83222C: 'cmp dword ptr [ebp - 0x10], 1',
            0x832230: 'jne 0x8324b9',
            0x832245: 'cmp dword ptr [0x11b690c], 0',
            0x832265: 'movzx edx, byte ptr [ecx + 0x73d]',
            0x83226E: 'jne 0x832281',
            0x83236C: 'call 0x834a00',
            0x83237B: 'call 0x834a00',
            0x832380: 'cmp esi, eax',
            0x832382: 'je 0x832393',
            0x8324B9: 'cmp dword ptr [0x11b690c], 0',
            0x8324C0: 'je 0x8324e2',
            0x8326FA: 'mov dl, byte ptr [ecx + 0x1a2d]',
            0x83270F: 'je 0x832835',
            0x832740: 'mov dl, byte ptr [ecx + 0x19cc]',
            0x832777: 'mov edx, dword ptr [ecx + 0x1298]',
            0x832783: 'cmp dword ptr [ebp - 0x158], 0',
            0x8327C3: 'cmp dword ptr [ebp - 0x160], 1',
            0x8327D5: 'jne 0x832835',
            0x832802: 'mov edx, dword ptr [ecx + 0x164c]',
            0x83280E: 'cmp dword ptr [ebp - 0x168], 1',
            0x832835: 'cmp dword ptr [ebp - 0x10], 0',
            0x832839: 'je 0x832eeb',
            0x832BEF: 'mov dl, byte ptr [ecx + 0x1a2d]',
            0x832C04: 'je 0x832d2c',
            0x832C35: 'mov dl, byte ptr [ecx + 0x19cc]',
            0x832C78: 'cmp dword ptr [ebp - 0x190], 0',
            0x832CB8: 'cmp dword ptr [ebp - 0x198], 1',
            0x832CCA: 'jne 0x832d2a',
            0x832D03: 'cmp dword ptr [ebp - 0x1a0], 1',
            0x832D57: 'mov edx, dword ptr [ecx + 0x164c]',
            0x832D63: 'cmp dword ptr [ebp - 0x1a8], 1',
            0x832D72: 'movzx ecx, byte ptr [eax + 0x668]',
            0x832D79: 'cmp ecx, 1',
            0x833141: 'cmp dword ptr [ebp - 0x10], 2',
            0x833176: 'mov edx, dword ptr [ecx + 0x164c]',
            0x833182: 'cmp dword ptr [ebp - 0x1b8], 1',
            0x83319A: 'cmp dword ptr [0x11b690c], 0',
            0x8331FF: 'cmp dword ptr [ebp - 0x10], 1',
            0x83320F: 'movzx edx, byte ptr [ecx + 0x73d]',
            0x833218: 'jne 0x833229',
            0x8332C7: 'mov edx, dword ptr [ecx + 0x1298]',
            0x8332D3: 'cmp dword ptr [ebp - 0x1c0], 1',
            0x833327: 'mov dl, byte ptr [ecx + 0x19cc]',
            0x83333C: 'jne 0x83335c',
            0x8333F0: 'cmp dword ptr [ebp - 0x10], 0',
            0x8333F4: 'je 0x8335d4',
            0x83340F: 'movzx edx, byte ptr [ecx + 0x73d]',
            0x833418: 'jne 0x83342b',
            0x8334A9: 'movzx edx, byte ptr [ecx + 0x12dc]',
            0x8334B0: 'cmp edx, 6',
            0x8335D2: 'jmp 0x8335e3',
            0x83360E: 'mov dl, byte ptr [ecx + 0x19cc]',
            0x83361B: 'cmp eax, 1',
            0x83361E: 'jne 0x833732',
            0x833732: 'cmp dword ptr [0x11b69f8], 0',
            0x833739: 'je 0x833d06',
            0x833745: 'cmp dword ptr [ecx + 0x4cc], 5',
            0x83374C: 'je 0x833d06',
            0x833794: 'movzx edx, byte ptr [ecx + 0x660]',
            0x83379D: 'je 0x833b32',
            0x8337A9: 'movzx ecx, byte ptr [eax + 0xbc]',
            0x8337B2: 'jne 0x8337c9',
            0x8337BA: 'movzx eax, byte ptr [edx + 0xbd]',
            0x8337C3: 'je 0x833b32',
            0x8337CD: 'je 0x833829',
            0x833B38: 'movzx edx, byte ptr [ecx + 0xbc]',
            0x833B41: 'je 0x833b58',
            0x833B49: 'movzx ecx, byte ptr [eax + 0xbd]',
            0x833B52: 'jne 0x833d06',
            0x833D31: 'cmp dword ptr [ecx + 0x1ac4], -1',
            0x833D38: 'je 0x833d88',
            0x833D3A: 'cmp dword ptr [ebp - 0x50], 0',
            0x833D4F: 'cmp dword ptr [ebp - 0x24], 0',
            0x82B48A: 'call 0x831840',
        },
    )
    witnesses(
        c,
        {
            592143: '834880',
            592334: '1228',
            592338: 'v88 == 1',
            592368: '834A00',
            592430: 'v88 != 0',
            592549: '1640',
            592628: '6604',
            592642: '11B69F8',
            592648: '1632',
            592697: '188',
            592722: '6852',
            592763: 'v88 == 2',
            592765: '5708',
            592787: '4760',
            592793: '6604',
            592806: 'v88 != 0',
            592815: '4828',
        },
    )
    return [
        '## 一次設定分三段讀',
        '',
        '1. `831859` 呼 `834880(0)` 取本機 chief。M≠5 先處理換隊、取消隊伍賽等，接著對開始、暫停各呼 v8(0) 和 v9(0)，兩組箭頭先呼 v8(0)。',
        '2. `832216` 依 M 查 `833DAC`，M=0…5 各到 `'
        + csv(f'{v:X}' for v in CASES)
        + '`。保留 M=3 的程式分支，不等於找到寫 3 的直接入口。',
        '3. 共用尾段自 `8335E3` 起。表只追開始、暫停、取消隊伍賽、換隊、兩對箭頭、五個位置鍵的指定欄。**到此函式返回為止**。例如 `829260 → 82B48A` 返回後還有 [Ready](room-ready.md) 的新寫入。',
        '',
        f'`room-reset-sites.tsv` 列 {len(callers)} 個直呼，Cline 為呼叫者起始行。`room-setters.tsv` 分 {len(BLOCKS)} 段、{sum(map(len, BLOCKS.values()))} 個實體呼叫點。以 PE 的接收指標和虛表位移核對 [v8 啟用 / v9 顯示](room-buttons.md)，再按 C 分支選擇及順序套用。`!1853` 指 S+1853 為零傳 1，否則傳 0。',
    ]


def flags(c, record):
    checks = {
        0x11B690C: (
            (0x805C1F, 0x806B45, 0x8156C4, 0x815EB3, 0x823F05, 0x823F54, 0x82B4A2, 0x832245),
            'Ready 定義、按鍵、名單',
        ),
        0x11B6970: ((0x816549,), 'S+1632 人數條件'),
        0x11B69A8: ((0x818A7D,), '切層後的另一條路'),
        0x11B69F8: ((0x8167A3, 0x831ACE, 0x833732), '7096、按鈕與共用尾段'),
        0x11B6A14: ((0x817874,), '6076 值 4 或 5'),
        0x11B6A18: ((0x81770E,), '6076 優先值 10'),
        0x11B6AC4: ((0x8178AF,), '6076 次條件'),
        0x11B6B1C: ((0x82D5F6, 0x82D663), '8710 的值'),
        0x11B6B20: ((0x816659, 0x809777, 0x824D38), '人數、更新與取消隊伍賽'),
        0x11B6B24: ((0x8098D4,), 'M=4 的另一個開始點'),
    }
    lines = table('DWORD', 'AE8E10 的寫入', '末值', '比較點節選', '用途')
    for addr, path, pcs in initial(c, {a: t[0] for a, t in checks.items()}, starts_on=(0x11B6B20,)):
        fields = (csv(f'{v:X}:{b}' for v, b in path), path[-1][1], csv(f'{v:X}' for v in pcs), checks[addr][1])
        record('room-flags', f'{addr:X}', 4, *fields)
        lines.append(row(f'{addr:X}', *fields))
    return [
        '## Ready 旗的初始寫入',
        '',
        '同[創角的初始化檢查](creation-gates.md)。`11B690C` 在這段直線程式只見 0。因此以下旗開的情境都是**條件例**，不是宣稱這版預設開啟，更不是啟動後的實際值。',
        *lines,
    ]


def samples():
    for mode in (0, 1, 2, 3, 4, 5):
        for role in (0, 1, 2):
            yield f'M{mode}c{role}', Gate(mode, role)
    yield from (
        ('ready', Gate(0, 1, ready=1)),
        ('unequal', Gate(0, 1, right=1)),
        ('wait', Gate(0, 1, wait=1)),
        ('guestReady', Gate(0, 0, ready=1)),
        ('show', Gate(1, 0, f6701=1)),
        ('enable', Gate(1, 2, f6701=1)),
        ('toggle', Gate(1, 1, f5708=1, f1640=1)),
        ('blocked', Gate(4, 1, f6604=1)),
        ('M4wait', Gate(4, 1, wait=1)),
        ('fixed', Gate(4, 1, layout=1)),
        ('hidden', Gate(4, 2, ready=1)),
        ('special', Gate(4, 2, f5708=1)),
        ('M5wait', Gate(5, 1, wait=1)),
        ('fixed6', Gate(5, 1, tag=6)),
        ('M5guest', Gate(5, 0, wait=1)),
        ('lock', Gate(0, 1, f69f8=1, f1632=1, f188=1)),
        ('combo', Gate(0, 1, f69f8=1, f188=1)),
        ('neither', Gate(0, 1, f69f8=1, f188=1, f189=1)),
        ('6852', Gate(0, 1, f6852=0)),
        ('all', Gate(0, 1, f6604=1, f69f8=1, f1632=1, f189=1, f6852=0)),
    )


def examples(c, record):
    bank = read_bank(c, record)
    seen = set()
    lines = table('例', 'M', 'chief', '開始', '暫停', '換隊', '人數', '場地', '取消隊伍賽', '位置尾段')
    for sample, g in samples():
        result = project(bank, g)
        seen.update(active(g))
        record('room-gates', sample, *g, csv(active(g)), *result)
        if sample in ('M1c1', 'M2c2', 'M2c0', 'M3c0', 'M3c2', 'M4c0', 'M5c2', 'neither', 'M5guest', 'special'):
            continue
        a, b, d, e, t, p, q, m, k, l, h = (str(v) if v is not None else '–' for v in result)
        lines.append(row(sample, g.mode, g.chief, a + '/' + b, d + '/' + e, t, p + '/' + q, m, k + '/' + l, h))
    require(seen == set(BLOCKS), 'setter block coverage')
    return [
        '## 各模式最後要求的值',
        '',
        '雙值是 **v8 / v9**。單值僅看 v8；– 代表這次所選範圍沒寫。左右鍵分開驗，結果相同才合列。假定物件齊、v41 暫存與同名查找一致、讀值穩定。`M…c…` 的例子取兩隊各 2、I+6852=−1，其餘條件取零。每例完整輸入和段名見 `room-gates.tsv`。',
        *lines,
        '',
        '- M=0：chief=1 要求顯示開始。Ready 旗開、S+1853 非零或未標記人數不等都使 v8 為 0。兩對箭頭在此分支只看 S+1853。其他人旗關則要求顯示暫停，但不在這裡啟用。',
        '- M=1：`show / enable` 取 I+6701 非零、版型 0 或 1、I+6604=0、I+5708≠1；後者還要 chief 非零才啟用。`toggle` 是 I+6701=0、chief 非零且 I+5708 與 S+1640 皆為 1 的另一支。M=2、3 另有配對按鈕，不把它們算成開始鍵。',
        '- M=4：chief=1 無等待才啟用開始。選場不依同一條件，版型 1 擋選場；其餘還看 I+6604。chief=2 是另一支，I+5708≠1 且 Ready 旗關才有暫停 v9(1)。',
        '- M=5：人數箭頭先看 S+1853，chief 非零者最後又清 v8。場地箭頭反而在 chief 非零且不等待才開，I+4828=6 又關。',
        '',
        '## 三個尾段覆寫點',
        '',
        '1. I+6604 **等於 1**：用 S+1784 / 1788 / 1792 的指標清開始、暫停、取消隊伍賽兩個開關。`blocked` 取 M=4。',
        '2. `11B69F8` 非零，M≠5：`lock` 取 S+1632 非零且 S+188、189 任一非零，兩對箭頭和五個位置鍵 v8 都清。**不是 lock 就一定開**也不對：要不走 lock 且 188、189 至少一個為零才有 `combo`，只對位置鍵呼 v8(1)，不是 v9(1)。兩者都非零但 1632=0，兩支都不走。',
        '3. I+6852≠−1：有人數鍵就再關人數鍵。表中 `6852` 用 0，場地鍵不隨之清掉。',
        '',
        '例 `M0c1 → ready` 只改一旗，開始從 1/1 到 0/1；`829260` 還可能再變成 1/1。`all` 疊三段後只在這幾欄留下換隊 v8=1，仍不得推論一定換隊成功。',
    ]


def report(c, sc, record, check):
    document(
        'gates',
        '831840｜同一顆按鈕可能寫好幾次',
        (calls(c, record), flags(c, record), examples(c, record)),
        check,
    )
