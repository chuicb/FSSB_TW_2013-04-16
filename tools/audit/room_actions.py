"""Selected Room actions. Distinguish a direct call, a popup proposal and a later v40 branch."""

from itertools import product

from client import instructions, require, row, table
from creation_ui import comparisons, csv, witnesses
from lobby_ui import panel, sends
from room_probe import (
    ACTION,
    BUTTON,
    FREE,
    MAIN,
    command_case,
    document,
    immediate,
    translated,
)

TABLES = {
    'room-actions': 'path function callVA Cline target argument id bodyBytes value sendVA sendLine',
    'room-change': 'flag690C self1852 chief wait1853 team unmarkedOpposite passLocal lookup flipped change6020 freeArrow6020',
    'room-action-popups': 'path id compareVA layerCommandVA keyVA key textLine text typeVA command setupVA Cline finishVA',
    'room-cancel': 'sample flag5708 type4740 tag4828 flag6B20 mode armed2252 layout4760 proposal immediate ifNonzero',
    'room-back': 'button compareVA flag690C special5708 mode special2252 proposal then4001 then8007 after22',
}

# PC, C line, branch label, callee and selector. None = no *literal* selector, not necessarily no args.
MOVE, READY, START, ONE = 0x8120C0, 0x812190, 0x812240, 0x836BF0
DIRECT = (
    (0x81CB22, 582982, 'players_left', MOVE, None),
    (0x81CC6B, 583482, 'players_right', MOVE, None),
    (0x823D40, 586305, 'teamchange F', MOVE, None),
    (0x823DD0, 586315, 'teamchange !F', MOVE, None),
    (0x823F35, 586340, 'Ready', READY, None),
    (0x823F84, 586349, 'ReadyCancel', READY, None),
    (0x823EE6, 586331, 'gamestart', START, 1),
    (0x809AB1, 574988, 'v50', START, 1),
    (0x82480F, 586496, 'gamepause', START, 0),
    (0x82E981, 591007, 'v40:32', START, 0),
    (0x82E938, 591000, 'v40:21', ONE, 8011),
    (0x82EA61, 591021, 'v40:22 M=0', ONE, 4001),
    (0x82EA75, 591019, 'v40:22 M≠0', ONE, 8007),
    (0x82E955, 591003, 'v40:23', ONE, 6121),
    (0x825A26, 586801, 'skillbag', ONE, 6145),
)
# Logical branch of the helper -> physical send. 812240 always copies a DWORD zero, not its selector.
SENDERS = {
    (MOVE, None): (0x812144, 578518, 6020, 4, '1−R+16'),
    (READY, None): (0x8121F0, 578536, 15301, 0, ''),
    (START, 1): (0x8122D7, 578566, 6022, 4, '0'),
    (START, 0): (0x812380, 578576, 6046, 4, '0'),
    (ONE, None): (0x836C74, 594216, 'arg', 4, '0'),
    (0x8123D0, None): (0x8124AB, 578601, 4001, 8, 'M==5,0'),
    (0x8124F0, None): (0x812581, 578621, 8007, 4, '0'),
}


def permitted(flag, local, role, wait):
    return not flag or not local or (role == 1 and not wait)


def special(flag, mode, club, layout):
    """11B6B20==1, M4 and the two I checks. Only some call sites also test S+2252."""
    return flag == 1 and mode == 4 and club != 1 and layout in (0, 1)


def cancel(club, kind, tag, flag, mode, armed, layout):
    # (proposed command, direct ID); no implicit execution of the proposal
    if club == 1:
        return 21, None
    if kind == 128 or tag == 4:
        return None, 8702
    if special(flag, mode, club, layout) and armed == 1:
        return 32, None
    return None, 8011


def after_confirm(command, mode, first):
    require(command in (21, 22, 23, 32), 'v40 branch')
    if not first:
        return ()
    return {21: (8011,), 22: (8007 if mode else 4001,), 23: (6121,), 32: (6046, 8011)}[command]


def dispatchers(c, record):
    instructions(
        c,
        {
            0x812103: 'lea ecx, [ebp + 8]',
            0x81210E: 'call 0xfe0cc4',
            0x8121C5: 'lea eax, [ebp - 0x2010]',
            0x8121CB: 'mov dword ptr [ebp - 0x2018], eax',
            0x8121DC: 'mov eax, dword ptr [ebp - 0x2018]',
            0x8121E2: 'lea ecx, [ebp - 0x2010]',
            0x8121E8: 'sub eax, ecx',
            0x81225D: 'mov dword ptr [ebp - 4], 0',
            0x812264: 'movzx eax, byte ptr [ebp + 8]',
            0x81226A: 'je 0x812310',
            0x812296: 'lea edx, [ebp - 4]',
            0x8122A1: 'call 0xfe0cc4',
            0x81233C: 'lea eax, [ebp - 4]',
            0x812347: 'call 0xfe0cc4',
            0x836C33: 'lea ecx, [ebp + 0xc]',
            0x836C3E: 'call 0xfe0cc4',
            0x836C6F: 'movzx edx, word ptr [ebp + 8]',
            0x8123ED: 'mov dword ptr [ebp - 0x2014], 0',
            0x8123F7: 'mov dword ptr [ebp - 0x201c], 0',
            0x812407: 'cmp dword ptr [eax + 0x4cc], 5',
            0x81240E: 'jne 0x81241a',
            0x812410: 'mov dword ptr [ebp - 0x201c], 1',
            0x812440: 'lea edx, [ebp - 0x201c]',
            0x81244E: 'call 0xfe0cc4',
            0x812467: 'lea edx, [ebp - 0x2014]',
            0x812475: 'call 0xfe0cc4',
            0x81250D: 'mov dword ptr [ebp - 0x2014], 0',
            0x81253D: 'lea ecx, [ebp - 0x2014]',
            0x81254B: 'call 0xfe0cc4',
        },
    )
    witnesses(
        c,
        {
            578517: 'Src',
            578536: '15301, 0',
            578559: 'Src = 0',
            578560: 'a1 != 0',
            578565: 'Src',
            578575: 'Src',
            578596: '== 5',
            578600: '= 0',
            578620: '= 0',
            594215: 'Src',
        },
    )
    sends(c, {pc: (op, n) for pc, _, op, n, _ in SENDERS.values()})
    census = c.xrefs({MOVE, READY, START, ONE})
    for fn in (MOVE, READY, START, ONE):
        require(sorted(pc for pc, _, _, f, _ in DIRECT if f == fn) == census[fn], f'{fn:X}: action callers')
    lines = table('入口', '呼叫', '函式', '立即引數', '送點', 'ID', '本文 B', '本文值')
    for pc, line, label, fn, key in DIRECT:
        instructions(c, {pc: f'call {fn:#x}'})
        require(c.fn_at(pc) == c.fn(line) and f'{fn:X}(' in c.lines[line], f'{pc:X}: C caller')
        if key is not None:
            require(immediate(c, pc, fn) == key and f'{fn:X}({key}' in c.lines[line], f'{pc:X}: selector')
        if fn == ONE:
            require(immediate(c, pc, fn, 2) == 0 and f'{key}, 0)' in c.lines[line], 'one DWORD')
        send, n, op, size, value = SENDERS[fn, None if fn == ONE else key]
        require(c.fn_at(send) == c.fn(n) == fn and 'C6E600(' in c.lines[n], f'{send:X}: send')
        if fn == ONE:
            op = key
        record(
            'room-actions',
            label,
            f'{c.fn(line):X}',
            f'{pc:X}',
            line,
            f'{fn:X}',
            key,
            op,
            size,
            value,
            f'{send:X}',
            n,
        )
        lines.append(
            row(
                label,
                f'{pc:X}',
                f'{fn:X}',
                key if key is not None else '–',
                f'{send:X}',
                op,
                size,
                value or '空',
            )
        )
    return [
        '## 按鍵和送點不是一對一',
        '',
        '四個函式的 **全部直接呼叫**，先按分支配回 C，再比 .text。– 表示這裡不列常數引數；`836BF0` 第一個引數才是 ID。`1−R+16` 指 1 減去 R 位移 16 的值。',
        *lines,
        '',
        '- [v11](room-buttons.md) 比 `button_Ready` 和 `button_ReadyCancel`，F 非零才分別要求自己 v8(0)。之後均呼 `812190`；`8121E8` 相減的兩址相同。**這次送件分不出按的是哪顆，也沒複製 S+1852**。名單如何寫回見[準備重畫](room-ready.md)。',
        '- 開始：M=4、0、5 才走 `823E24`，先要求開始 0/1、暫停 0/0（v8/v9），再 `833DD0(0)`，M=5 加 `833E60(0)`，寫 S+1853=1 才呼 `812240(1)`。這裡沒重做名單計數。另一路 v50 見[倒數與更新](room-counter.md)。',
        '- 暫停：`82479C` 把 S+1880 加一（v41 有 `806C84` 寫 0），M=4 還對 quickinventory、skillbag 呼 v8(1)。其後呼 `812240(0)` 不限 M=4。兩個選值只換送件分支，本文都只有 **4 B 零**。',
    ]


def move(c, record):
    instructions(
        c,
        {
            0x823CA4: 'cmp dword ptr [0x11b690c], 0',
            0x823CAB: 'je 0x823d4a',
            0x823CB7: 'movzx eax, byte ptr [edx + 0x73c]',
            0x823CC0: 'je 0x823ce5',
            0x823CCA: 'call 0x834880',
            0x823CCF: 'cmp eax, 1',
            0x823CD2: 'jne 0x823d45',
            0x823CDA: 'movzx edx, byte ptr [ecx + 0x73d]',
            0x823CE3: 'jne 0x823d45',
            0x823CE5: 'push 0x11b1920',
            0x823D0D: 'call 0x5a8980',
            0x823D12: 'mov ecx, dword ptr [eax + 0x10]',
            0x823D18: 'mov edx, 1',
            0x823D1D: 'sub edx, dword ptr [ebp - 4]',
            0x823D27: 'call 0x834a00',
            0x823D2C: 'cmp eax, 3',
            0x823D2F: 'jge 0x823d45',
            0x823D31: 'mov eax, 1',
            0x823D36: 'sub eax, dword ptr [ebp - 4]',
            0x823D75: 'add ecx, 0xfd9',
            0x823D9D: 'call 0x5a8980',
            0x823DA2: 'mov ecx, dword ptr [eax + 0x10]',
            0x823DA8: 'mov edx, 1',
            0x823DAD: 'sub edx, dword ptr [ebp - 8]',
            0x823DB7: 'call 0x834a00',
            0x823DBC: 'cmp eax, 3',
            0x823DBF: 'jge 0x823dd5',
            0x823DC1: 'mov eax, 1',
            0x823DC6: 'sub eax, dword ptr [ebp - 8]',
            0x81CAAC: 'cmp dword ptr [edx + 0x4cc], 5',
            0x81CAB3: 'jne 0x81cb29',
            0x81CAE0: 'add ecx, 0xfd9',
            0x81CB08: 'call 0x5a8980',
            0x81CB0D: 'mov ecx, dword ptr [eax + 0x10]',
            0x81CB13: 'mov edx, 1',
            0x81CB18: 'sub edx, dword ptr [ebp - 0x4c]',
            0x81CBF6: 'cmp dword ptr [ecx + 0x4cc], 5',
            0x81CBFD: 'jne 0x81cc72',
            0x81CC2A: 'add eax, 0xfd9',
            0x81CC51: 'call 0x5a8980',
            0x81CC56: 'mov ecx, dword ptr [eax + 0x10]',
            0x81CC5C: 'mov edx, 1',
            0x81CC61: 'sub edx, dword ptr [ebp - 0x50]',
        },
    )
    instructions(
        c,
        {
            0x823DF9: 'cmp dword ptr [edx + 0x4cc], 4',
            0x823E00: 'je 0x823e24',
            0x823E08: 'cmp dword ptr [eax + 0x4cc], 0',
            0x823E0F: 'je 0x823e24',
            0x823E17: 'cmp dword ptr [ecx + 0x4cc], 5',
            0x823E1E: 'jne 0x823eeb',
            0x823EA8: 'push 0',
            0x823EB0: 'call 0x833dd0',
            0x823EBB: 'cmp dword ptr [ecx + 0x4cc], 5',
            0x823EC2: 'jne 0x823ed1',
            0x823EC4: 'push 0',
            0x823ECC: 'call 0x833e60',
            0x823ED7: 'mov byte ptr [edx + 0x73d], 1',
            0x823F05: 'cmp dword ptr [0x11b690c], 0',
            0x823F0C: 'je 0x823f3a',
            0x823F54: 'cmp dword ptr [0x11b690c], 0',
            0x823F5B: 'je 0x823f89',
            0x806C84: 'mov dword ptr [eax + 0x758], 0',
            0x82478D: 'mov ecx, dword ptr [eax + 0x758]',
            0x824793: 'add ecx, 1',
            0x82479C: 'mov dword ptr [edx + 0x758], ecx',
            0x8247A8: 'cmp dword ptr [eax + 0x4cc], 4',
            0x8247AF: 'jne 0x824807',
            0x8247C7: 'push 1',
            0x8247DA: 'call eax',
            0x8247F2: 'push 1',
            0x824805: 'call eax',
        },
    )
    witnesses(
        c,
        {
            582982: 'LOBYTE(v3) = sub_8120C0(1 - *((_DWORD *)v7 + 4));',
            583482: 'LOBYTE(v3) = sub_8120C0(1 - *((_DWORD *)v9 + 4));',
            586299: '1853',
            586303: '11B1920',
            586304: '< 3',
            586313: '4057',
            586314: '< 3',
            586321: '== 5',
            586330: '1853',
            586337: '11B690C',
            586346: '11B690C',
            586488: '++v62[470]',
            586491: 'quickinventory',
            586493: 'skillbag',
        },
    )
    lines = table('F', 'S+1852', 'chief', 'S+1853', '對面未標', '先查本機', '換隊鍵', 'M5 人數鍵')
    for f, local, chief, wait, team, n in product(range(2), range(2), range(3), range(2), range(2), (2, 3)):
        ok = permitted(f, local, chief, wait)
        name = ('11B1920' if f else 'I+4057') if ok else ''
        send = ok and n < 3
        record('room-change', f, local, chief, wait, team, n, int(ok), name, 1 - team, int(send), 1)
        if team == 0 and (f, local, chief, wait, n) in (
            (1, 0, 0, 1, 2),
            (1, 1, 0, 0, 2),
            (1, 1, 2, 0, 2),
            (1, 1, 1, 0, 2),
            (1, 1, 1, 1, 2),
            (0, 1, 0, 1, 2),
            (0, 1, 0, 1, 3),
        ):
            lines.append(row(f, local, chief, wait, n, name or '未到', '1' if send else '–', 1))
    return [
        '## 換隊的三和人數箭頭',
        '',
        '假設本機能查到且原隊為 0；表末兩欄各自假定已到該分支，列交給 `8120C0` 的值。不能據此說兩顆鍵在同一版面都能按。',
        *lines,
        '',
        'F 開時先查 **S+1852=0 或（chief=1 且 S+1853=0）**。換隊鍵兩支都算 1−原隊，`834A00` 查的是對面[未標人數](room-members.md)，須小於 3。M=5 的[兩個人數箭頭](room-options.md)也取 I+4057 查 R、算 1−原隊，但在這兩個呼叫前未見這次人數比較。',
    ]


# The same text key can be used with different v40 command numbers.
POPUPS = (
    ('club', 'cancelteamgame', 0x824BB6, 0x824BCC, 0x824C08, 0x824C20, 586574, 0x824C2B, 21),
    ('special', 'cancelteamgame', 0x824EC2, 0x824ED8, 0x824F14, 0x824F2C, 586615, 0x824F37, 32),
    ('club F', 'icon_goback', 0x81BF3A, 0x81BF50, 0x81BF86, 0x81BF9B, 583591, 0x81BFA3, 22),
    ('special', 'icon_goback', 0x81C163, 0x81C179, 0x81C1AF, 0x81C1C4, 583515, 0x81C1CC, 22),
    ('club !F', 'icon_goback', 0x81C303, 0x81C319, 0x81C34F, 0x81C364, 583548, 0x81C36C, 22),
    ('club F', 'back', 0x82521F, 0x825235, 0x825271, 0x825289, 586670, 0x825294, 22),
    ('special', 'back', 0x8254E1, 0x8254F7, 0x825533, 0x82554B, 586716, 0x825556, 22),
    ('club !F', 'back', 0x825694, 0x8256AA, 0x8256E6, 0x8256FE, 586748, 0x825709, 22),
)


def popups(c, sc, record):
    compare = {v.name: v.call for fn in (ACTION, BUTTON) for v in comparisons(c, 3, fn) if not v.prefix}
    require(all('button_back' not in panel(sc, src) for src in (MAIN, FREE)), 'v11 back in the two main panels')
    require(
        [k for k in range(42) if command_case(c, k) == 0x82E8DF] == [21, 22, 23, 32], 'Room v40 shared branch'
    )
    instructions(
        c,
        {
            0x82E8EF: 'push 1',
            0x82E8FF: 'call 0xfe0cc4',
            0x82E916: 'movzx edx, byte ptr [ebp - 0x20cd]',
            0x82E91F: 'je 0x82ea7a',
            0x82E925: 'cmp dword ptr [ebp + 8], 0x15',
            0x82E929: 'jne 0x82e942',
            0x82E942: 'cmp dword ptr [ebp + 8], 0x17',
            0x82E946: 'jne 0x82e95f',
            0x82E95F: 'cmp dword ptr [ebp + 8], 0x20',
            0x82E963: 'jne 0x82ea45',
            0x82E96F: 'mov dword ptr [eax + 0x84c], 0',
            0x82E986: 'mov dword ptr [ebp - 0x40e0], 0',
            0x82E9BC: 'lea edx, [ebp - 0x40e0]',
            0x82E9CA: 'call 0xfe0cc4',
            0x82EA4B: 'cmp dword ptr [edx + 0x4cc], 0',
            0x82EA52: 'jne 0x82ea68',
        },
    )
    witnesses(
        c,
        {
            590993: '*a3',
            590995: '!= 0',
            591006: '[531]',
            591007: '812240(0)',
            591011: '= 0',
            591013: '8011',
            591018: '[307] != nullptr',
        },
    )
    texts = {}
    for path, button, activate, keypc, kind, setup, n, finish, cmd in POPUPS:
        name = 'button_' + button
        key, line, value = translated(c, sc, keypc)
        require(key == ('T_MSG_MATCH_076' if path == 'special' else 'T_MSG_CLUB_040'), 'room text key')
        instructions(c, {activate: 'call 0x596190', finish: 'call 0x788350'})
        require(
            immediate(c, kind, 0x784EB0) == 4 and immediate(c, setup, 0x7855F0, 2) == cmd, 'type and proposal'
        )
        require(c.fn_at(compare[name]) == c.fn_at(setup) == c.fn(n) and f', {cmd}, 0, 0)' in c.lines[n], name)
        record(
            'room-action-popups',
            path,
            name,
            f'{compare[name]:X}',
            f'{activate:X}',
            f'{keypc:X}',
            key,
            line,
            value,
            f'{kind:X}',
            cmd,
            f'{setup:X}',
            n,
            f'{finish:X}',
        )
        texts.setdefault((key, line, value), set()).add(cmd)
    return [
        '## 同一個提示，回到不同命令',
        '',
        '`room-action-popups.tsv` 核八處設定呼叫。都交類型 4，`7855F0` 的命令值看來源，不能用文案代替。工廠 19 本身還有[回傳條件](room-chief.md)。',
        *table('鍵', '台版行', '字串', '相關 v40 命令'),
        *(row(k, n, t, csv(sorted(ids))) for (k, n, t), ids in texts.items()),
        '',
        '`82E8DF` 共用分支只讀回傳的 **1 B**；零跳過以下各支。非零時 21 呼 8011、23 呼 6121。22 按 **當時 M** 取非零 8007、零 4001，都走 `836BF0`。32 清 S+2124，先呼 `812240(0)`，再由 `82EA03` 送 8011（4 B 零）。不要把主線 ID、畫面命令和回傳首 byte 混用。',
    ]


def cancellation(c, record):
    instructions(
        c,
        {
            0x824B0E: 'mov ecx, dword ptr [eax + 0x164c]',
            0x824B1A: 'cmp dword ptr [ebp - 0x141b8], 1',
            0x824B21: 'jne 0x824c35',
            0x824B8C: 'push 0x13',
            0x824C30: 'jmp 0x824ffe',
            0x824C60: 'cmp dword ptr [ecx + 0x1284], 0x80',
            0x824C6A: 'je 0x824ca7',
            0x824C97: 'movzx ecx, byte ptr [eax + 0x12dc]',
            0x824C9E: 'cmp ecx, 4',
            0x824CA1: 'jne 0x824d38',
            0x824D33: 'jmp 0x824ffe',
            0x824D38: 'cmp dword ptr [0x11b6b20], 1',
            0x824D3F: 'jne 0x824f41',
            0x824D70: 'mov edx, dword ptr [ecx + 0x164c]',
            0x824D7C: 'cmp dword ptr [ebp - 0x141ec], 1',
            0x824D83: 'je 0x824f41',
            0x824D8F: 'cmp dword ptr [eax + 0x4cc], 4',
            0x824D96: 'jne 0x824f41',
            0x824DA2: 'cmp dword ptr [ecx + 0x8cc], 1',
            0x824DA9: 'jne 0x824f41',
            0x824DDA: 'mov ecx, dword ptr [eax + 0x1298]',
            0x824DE6: 'cmp dword ptr [ebp - 0x141f4], 0',
            0x824DED: 'je 0x824e33',
            0x824E1A: 'mov ecx, dword ptr [eax + 0x1298]',
            0x824E26: 'cmp dword ptr [ebp - 0x141fc], 1',
            0x824E2D: 'jne 0x824f41',
            0x824E98: 'push 0x13',
            0x824F3C: 'jmp 0x825e2f',
            0x824F41: 'mov dword ptr [ebp - 0x120dc], 0',
            0x824F77: 'lea edx, [ebp - 0x120dc]',
            0x824F85: 'call 0xfe0cc4',
        },
    )
    sends(c, {0x824CF3: (8702, 0), 0x824FBE: (8011, 4), 0x82EA03: (8011, 4)})
    witnesses(
        c,
        {
            586559: '== 1',
            586580: '4740',
            586581: '4828',
            586588: '8702, 0',
            586592: '11B6B20',
            586596: '[563] == 1',
            586600: '== 1',
            586623: '= 0',
            586625: '8011',
        },
    )
    lines = table(
        '例', 'I+5708', 'I+4740', 'I+4828', 'B20', 'M', 'S+2252', 'I+4760', '提命令', '立即送', '若命令首非零'
    )
    for name, *args in (
        ('club', 1, 128, 4, 1, 4, 1, 0),
        ('kind', 0, 128, 0, 1, 4, 1, 0),
        ('tag', 0, 0, 4, 1, 4, 1, 0),
        ('special', 0, 0, 0, 1, 4, 1, 0),
        ('layout1', 0, 0, 0, 1, 4, 1, 1),
        ('layout2', 0, 0, 0, 1, 4, 1, 2),
        ('unarmed', 0, 0, 0, 1, 4, 0, 0),
        ('otherMode', 0, 0, 0, 1, 1, 1, 0),
        ('off', 0, 0, 0, 0, 4, 1, 0),
    ):
        proposal, send = cancel(*args)
        ids = csv(after_confirm(proposal, args[4], 1)) if proposal else ''
        record('room-cancel', name, *args, proposal, send, ids)
        lines.append(row(name, *args, proposal or '–', send or '–', ids or '–'))
    return [
        '## 取消隊伍賽的先後順序',
        '',
        'v11 `button_cancelteamgame`。先比 I+5708=1，否則特殊類型或標籤可直走 `824CF3`（空）。再查 `11B6B20` 等條件，不走提示時到 `824FBE`（4 B 零）。末欄另假定有回傳，不保證一定會來。',
        *lines,
    ]


def back(c, record):
    instructions(
        c,
        {
            0x81BDB2: 'call 0xfe0dc6',
            0x81BDBC: 'jne 0x81c3ce',
            0x81BDC2: 'cmp dword ptr [0x11b690c], 0',
            0x81BDC9: 'je 0x81bfe5',
            0x81BDD5: 'movzx edx, byte ptr [ecx + 0x73c]',
            0x81BDDE: 'je 0x81be0b',
            0x81BDE8: 'call 0x834880',
            0x81BDED: 'cmp eax, 1',
            0x81BDF0: 'jne 0x81bfe0',
            0x81BDFC: 'movzx ecx, byte ptr [eax + 0x73d]',
            0x81BE05: 'jne 0x81bfe0',
            0x81BFE5: 'cmp dword ptr [0x11b6b20], 1',
            0x81C029: 'cmp dword ptr [ebp - 0x12214], 1',
            0x81C03C: 'cmp dword ptr [eax + 0x4cc], 4',
            0x81C04F: 'cmp dword ptr [ecx + 0x8cc], 1',
            0x81C093: 'cmp dword ptr [ebp - 0x1221c], 0',
            0x81C0D3: 'cmp dword ptr [ebp - 0x12224], 1',
            0x81C1D1: 'jmp 0x81e624',
            0x81C25E: 'cmp dword ptr [ebp - 0x12250], 1',
            0x81C271: 'cmp dword ptr [edx + 0x4cc], 4',
            0x81C379: 'cmp dword ptr [ecx + 0x4cc], 0',
            0x81C388: 'cmp dword ptr [edx + 0x4cc], 5',
            0x81C3A4: 'mov dword ptr [eax + 0x8cc], 0',
            0x81C3B4: 'mov dword ptr [ecx + 0x850], 0',
            0x82500C: 'call 0xfe0dc6',
            0x82501C: 'cmp dword ptr [0x11b690c], 0',
            0x825023: 'je 0x8252d6',
            0x82502F: 'movzx ecx, byte ptr [eax + 0x73c]',
            0x825038: 'je 0x825065',
            0x825042: 'call 0x834880',
            0x825047: 'cmp eax, 1',
            0x82504A: 'jne 0x8252d1',
            0x825056: 'movzx eax, byte ptr [edx + 0x73d]',
            0x82505F: 'jne 0x8252d1',
            0x825357: 'cmp dword ptr [0x11b6b20], 1',
            0x82539B: 'cmp dword ptr [ebp - 0x14270], 1',
            0x8253AE: 'cmp dword ptr [eax + 0x4cc], 4',
            0x8253C1: 'cmp dword ptr [ecx + 0x8cc], 1',
            0x825405: 'cmp dword ptr [ebp - 0x14278], 0',
            0x825445: 'cmp dword ptr [ebp - 0x14280], 1',
            0x82544C: 'jne 0x82555b',
            0x82555B: 'mov ecx, dword ptr [ebp - 0x144b8]',
            0x825561: 'cmp dword ptr [ecx + 0x85c], 1',
            0x8255D7: 'mov ecx, dword ptr [eax + 0x164c]',
            0x8255E3: 'cmp dword ptr [ebp - 0x142c0], 1',
            0x8255EA: 'jne 0x825710',
            0x8255F6: 'cmp dword ptr [edx + 0x4cc], 4',
            0x825716: 'cmp dword ptr [ecx + 0x4cc], 0',
            0x825725: 'cmp dword ptr [edx + 0x4cc], 5',
            0x82572C: 'jne 0x82573b',
        },
    )
    witnesses(
        c,
        {
            582852: 'button_icon_goback',
            583494: '[563]',
            583517: 'return',
            583556: '8124F0',
            583601: '8123D0',
            586631: 'button_back',
            586695: '[563]',
            586721: '[535]',
            586733: '== 4',
            586753: '8124F0',
        },
    )
    lines = table('入口', 'F', 'I+5708', 'M', 'S+2252', '命令', '再到 4001', '再到 8007', '若 22 非零')
    for key, compare, sites in (
        ('icon_goback', 0x81BDB2, ((0x81C397, 0x81C3C4), (0x81BFCE, 0x81BFDB))),
        ('back', 0x82500C, ((0x825734, 0x825741), (0x8252BF, 0x8252CC))),
    ):
        for flag, (leave, team) in enumerate(sites):
            instructions(c, {leave: 'call 0x8123d0', team: 'call 0x8124f0'})
            for club, mode, armed in ((0, 4, 1), (0, 4, 0), (1, 4, 1), (0, 0, 1), (0, 5, 1)):
                warn = not flag and armed and special(1, mode, club, 0)
                ask = club == 1 and mode == 4
                proceed = not ask and (not warn or key == 'back')
                ordinary = f'{leave:X}' if proceed and mode in (0, 5) else ''
                grouped = f'{team:X}' if proceed and not ordinary else ''
                cmd = 22 if warn or ask else None
                after = csv(after_confirm(22, mode, 1)) if cmd else ''
                record(
                    'room-back',
                    'button_' + key,
                    f'{compare:X}',
                    flag,
                    club,
                    mode,
                    armed,
                    cmd,
                    ordinary,
                    grouped,
                    after,
                )
                if not flag and (armed or mode == 0):
                    lines.append(
                        row(
                            key,
                            flag,
                            club,
                            mode,
                            armed,
                            cmd or '–',
                            ordinary or '–',
                            grouped or '–',
                            after or '–',
                        )
                    )
    return [
        '## 兩個返回分支也用命令 22',
        '',
        '只比名稱命中後的路，假設 S+1852=0、B20=1、I+4760=0，欄位穩定。v10 比 `button_icon_goback`；v11 比 `button_back`，**兩份主面板均未見後一個 ID**。不補成台版上有兩顆按鈕。',
        *lines,
        '',
        '- 第一個條件例，兩者都設定命令 22。v10 `81C1CC` 呼完便 `81C1D1` 跳離；v11 `825556` 後卻接 `82555B`，在此例還能到 `825741`。這是控制流差別，不是實測重送。',
        '- 直呼 `8123D0` 的 4001 有兩個 DWORD：M 等於 5 才首值 1，第二值 0。`8124F0` 的 8007 只有一個 DWORD 零。**22 內的 4001 卻只有 4 B**，且條件是 M=0；表中沒把 M=0 直接返回當成命令 22 的來源。',
    ]


def report(c, sc, record, check):
    document(
        'actions',
        '換隊、開始、暫停與三種取消',
        (
            dispatchers(c, record),
            move(c, record),
            popups(c, sc, record),
            cancellation(c, record),
            back(c, record),
        ),
        check,
    )
