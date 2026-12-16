"""Lobby decisions, deferred interface commands and the first Room queries."""

import re
from collections import Counter

from client import instructions, require, row, table
from creation_ui import csv, witnesses
from lobby_ui import calls, screen, sends
from room_probe import (
    ACTION,
    BUTTON,
    COMMAND,
    ENTER,
    FREE,
    MAIN,
    MODE,
    READY,
    at,
    dispatch,
    document,
    immediate,
)
from ui_calls import panel_at

TABLES = {
    'room-entry': 'id dispatchVA reader readVAs condition backgroundPush roomPush command5 command1 modeCall mode order clearVA info4824 info4828',
    'room-mode-sites': 'caller callVA Cline mode routes',
    'room-queue': 'command target caseVA testVA storeVA existingVA virtual callVA',
    'room-bootstrap': 'mode tag4828 flag5713 panel writeVAs value4760 side1968 count4752 callVAs ids',
    'room-queries': 'caller callVA context writer zeroVA copyVA sendVA id bytes',
    'room-refresh': 'id dispatchVA reader readVAs condition setter mode callVAs ids',
}
# In physical order. One handler can set the same value at two distinct sites.
SETTERS = {
    0x64985F: 381549,
    0x6499D7: 381646,
    0x649DAD: 381752,
    0x64A95C: 382142,
    0x707F8F: 463775,
    0x708092: 463758,
    0x7082B1: 463890,
    0x708552: 464092,
    0x708564: 464082,
    0x708C80: 464420,
    0x80F3B4: 577377,
    0x81EA8B: 583749,
    0x835239: 593436,
    0x8429FB: 599696,
    0x842AD6: 599657,
    0x842C59: 599713,
    0x842C8E: 599726,
    0x8AD017: 647479,
    0x8BD4BB: 655104,
    0x8BD868: 655168,
    0x8CD5D5: 662827,
    0x8CD978: 662891,
    0xA2D0B3: 827819,
    0xA2D6CA: 828081,
    0xA2DA0B: 828185,
}
QUERIES = {
    0x811900: (6018, (0x80663B, 0x80F3D4, 0x811639, 0x81EAAB, 0x8352B9, 0x842A1B, 0x842BA8, 0x842D56)),
    0x811E20: (6034, (0x806665, 0x80668F, 0x8066E0, 0x8352CF)),
    0x811F00: (8023, (0x8066B9, 0x80F3CC, 0x81EAA3, 0x842A13, 0x842BA0, 0x842D5E)),
    0x811FE0: (7302, (0x8066D5, 0x8352C4)),
}
SITES = {site: op for op, sites in QUERIES.values() for site in sites}


def bootstrap(mode, tag, flag):
    """806050 through 8066E0, not the final state after more callbacks."""
    require(mode in (0, 1, 2, 4, 5), 'mode seen at direct writes')
    if mode in (0, 5):
        stores = [0x806329]
        value = 0
        if mode == 5 and tag == 6:
            stores.append(0x806357)
            value = 1
    elif flag:
        stores, value = [0x8062EA], 2
    elif tag == 6:
        stores, value = [0x80630B], 1
    else:
        stores, value = [0x80631A], 0
    count = {0: 4, 1: 0, 5: 6}.get(mode)
    calls = {0: [0x806665], 5: [0x80668F], 1: [0x8066B9], 4: [0x8066D5, 0x8066E0]}
    return stores, value, 5 if value == 2 and mode else 3, count, [0x80663B, *calls.get(mode, [])]


def modes(c, routes, record):
    screen(
        c,
        3,
        'Room',
        {
            10: BUTTON,
            11: ACTION,
            17: 0x825E40,
            40: 0x82DBC0,
            41: ENTER,
            42: 0x808AD0,
            43: 0x80D250,
            50: 0x808DB0,
            53: 0x8102F0,
        },
    )
    screen(c, 14, 'BackGround', {})
    instructions(
        c,
        {
            0x805F1C: 'mov ecx, dword ptr [ebp + 8]',
            0x805F1F: 'mov dword ptr [eax + 0x4cc], ecx',
            0x805F50: 'mov edx, dword ptr [ecx + 0x164c]',
            0x805F59: 'cmp dword ptr [ebp - 0xc], 1',
            0x805F62: 'cmp dword ptr [eax + 0x4cc], 4',
            0x805F75: 'call 0x835ec0',
            0x805F84: 'call 0x835ec0',
            0x805FC3: 'cmp dword ptr [ebp - 0x14], 0',
            0x805FC7: 'jle 0x80602d',
            0x805FC9: 'cmp dword ptr [ebp - 0x14], 2',
            0x805FCD: 'jle 0x805fd1',
            0x805FD4: 'mov byte ptr [ecx + 0x73d], 0',
            0x805FFB: 'cmp dword ptr [ebp - 4], 0xa',
            0x806014: 'call 0xc41690',
        },
    )
    witnesses(
        c,
        {
            573579: '1228',
            573584: 'button_change_pass',
            573585: 'textinput_roompass',
            573597: '1853',
            573603: 'vartexgroup_ping',
        },
    )
    sites = c.xrefs({MODE})[MODE]
    require(sites == list(SETTERS), 'mode setter census')
    counts = Counter()
    for pc, line in SETTERS.items():
        fn = c.fn_at(pc)
        value = immediate(c, pc, MODE)
        require(c.fn(line) == fn and re.search(rf'sub_805F10\(.*, {value}\);', c.lines[line]), f'L{line}: mode')
        counts[value] += 1
        matches = csv(sorted(f'{r.scope}:{r.op}' for r in routes if r.fn == fn))
        record('room-mode-sites', f'{fn:X}', f'{pc:X}', line, value, matches)
    return [
        '## S+1228 不是大廳頁籤',
        '',
        '`805F10` 的引數存 S+1228（M）。`room-mode-sites.tsv` 將 .text 直呼按**分支**配回 C，列出同函式可見的分派候選；不是每條都能從所有候選走到。',
        *table('M', '直接呼叫點數', '呼叫 VA'),
        *(
            row(m, counts[m], csv(f'{p:X}' for p in sites if immediate(c, p, MODE) == m))
            for m in sorted(counts)
        ),
        '',
        'M=1、2 在 `805FD4` 清 S+1853；若 S+148 非零，循環十次對 `vartexgroup_ping` 的子項呼 v9(0)。不能為其他 M 補上同樣重設。M=4 且系統存在、I+5708=1 時另對兩個房間設定元件呼 `835EC0(…,0)`。',
    ]


def queue(c, record):
    instructions(
        c,
        {
            0x5961BB: 'mov dword ptr [ecx + 4], edx',
            0x5961C4: 'mov dword ptr [eax + 8], ecx',
            0x5961E5: 'cmp dword ptr [edx + 0xbc], 8',
            0x5961EC: 'jge 0x596219',
            0x5961FD: 'mov dword ptr [edx + ecx*4 + 0x9c], eax',
            0x596213: 'mov dword ptr [eax + 0xbc], edx',
            0x5957F2: 'call 0x596580',
            0x5957FD: 'call 0x596250',
            0x595808: 'call 0x5969a0',
            0x5969C2: 'cmp edx, dword ptr [ecx + 0xbc]',
            0x5969ED: 'mov edx, dword ptr [ecx + 4]',
            0x5969F6: 'sub eax, 1',
            0x5969FC: 'cmp dword ptr [ebp - 0x4c], 4',
            0x596A09: 'jmp dword ptr [ecx*4 + 0x596f88]',
            0x596A13: 'cmp dword ptr [edx + 0xe0], 8',
            0x596A9E: 'mov dword ptr [edx + eax*4 + 0xc0], ecx',
            0x596B16: 'mov dword ptr [eax + ecx*4 + 0xbc], edx',
            0x596B20: 'cmp dword ptr [eax + 0x3c], 0',
            0x596B4F: 'mov eax, dword ptr [edx + 0xa4]',
            0x596B55: 'call eax',
            0x596E5C: 'mov edx, dword ptr [eax + 0xa8]',
            0x596E62: 'call edx',
            0x596E7A: 'mov dword ptr [edx + 0xe0], 0',
            0x596EC3: 'cmp eax, dword ptr [edx + 8]',
            0x596EC6: 'je 0x596eec',
            0x596EE4: 'mov edx, dword ptr [eax + 0xa8]',
            0x596EEA: 'call edx',
            0x596F02: 'mov dword ptr [edx + 0xe0], 1',
            0x596F1F: 'mov dword ptr [eax + 0xc0], ecx',
            0x596F74: 'mov dword ptr [eax + 0xbc], 0',
        },
    )
    cases = [c.u32(0x596F88 + 4 * i) for i in range(5)]
    require(cases == [0x596A10, 0x596B6D, 0x596CE5, 0x596E20, 0x596E89], 'interface commands')
    lines = table('命令值', '入口', '操作', '對象', '虛呼')
    for command, target, test, store, exists, v, call, note in (
        (5, '其餘舊層', '596EC3', '596F1F', None, 42, '596EEA', '只留指定者，數量置 1'),
        (1, '指定層', '596A13', '596A9E', '596B16', 41, '596B55', '追加或把既有者移到最後；另看 +60'),
        (4, '舊層', '596E38', '596E7A', None, 42, '596E62', '逐一處理，數量歸零'),
    ):
        case = f'{cases[command - 1]:X}'
        record('room-queue', command, target, case, test, store, exists, v, call)
        lines.append(row(command, case, note, target, f'{call} → v{v}'))
    return [
        '## 送進命令列和呼叫畫面分開',
        '',
        '`596190` 建 12 B 命令，+4 是值、+8 是對象。命令列 +188 小於 8 才放進 +156 起的指標列。`5955F0` 在 `5957F2 / 5957FD / 595808` 依序處理 Logic、Render、Interface。以下只列 Interface `5969A0` 相關三臂（L292790–292912）。',
        *lines,
        '',
        '命令 1 還要看畫面數 +224 小於 8，且 +60 非零才有 v41。故「命令 5 指向 14、1 指向 3」不是呼叫兩次初始化，更不是在 `596190` 內同步進房。',
    ]


def resource(c, push, key, slot):
    """System.v11 → resource map by slot → literal key. Return the result's EBP local."""
    code, i = at(c, push)
    require(3 <= i < len(code) - 6, f'{push:X}: truncated resource lookup')
    maps = code[i - 1][2].partition(', ')[0]
    dest, _, value = code[i + 6][2].partition(', ')
    require(
        code[i - 3][1:] == ('mov', 'eax, dword ptr [edx + 0x2c]')
        and code[i - 2][1:] == ('call', 'eax')
        and maps.startswith('dword ptr [ebp - ')
        and code[i - 1][1:] == ('mov', f'{maps}, eax')
        and code[i][1:] == ('push', str(key) if key < 10 else hex(key))
        and code[i + 1][1:] == ('mov', f'ecx, {maps}')
        and code[i + 2][1:] == ('mov', 'edx, dword ptr [ecx]')
        and code[i + 3][1:] == ('mov', f'ecx, {maps}')
        and code[i + 4][1:] == ('mov', f'eax, dword ptr [edx + {slot * 4:#x}]')
        and code[i + 5][1:] == ('call', 'eax')
        and code[i + 6][1] == 'mov'
        and value == 'eax'
        and dest.startswith('dword ptr [ebp - '),
        f'{push:X}: resource lookup v{slot}',
    )
    return dest


def lookup(c, push, key, call, command, *, slot=11, queue=COMMAND):
    """Match the stored pointer to the second argument of the command constructor."""
    dest = resource(c, push, key, slot)
    code, j = at(c, call)
    require(
        push < call
        and c.fn_at(push) == c.fn_at(call)
        and j >= 4
        and code[j - 4][1:] == ('mov', f'{code[j - 3][2]}, {dest}')
        and code[j - 3][1] == 'push'
        and code[j - 2][1:] == ('push', str(command))
        and code[j][1:] == ('call', hex(queue)),
        f'{call:X}: queued resource',
    )
    return dest


def entries(c, routes, record):
    instructions(
        c,
        {
            0x707E74: 'cmp dword ptr [ebp - 0x10], 0',
            0x707E7E: 'cmp dword ptr [ebp - 0xc], 0',
            0x707EAD: 'mov dword ptr [ecx + 0x12d8], 1',
            0x707FA6: 'cmp dword ptr [ebp - 0x10], 1',
            0x707FB0: 'cmp dword ptr [ebp - 0xc], 0',
            0x7081A0: 'cmp dword ptr [ebp - 8], 0',
            0x7081CF: 'mov dword ptr [ecx + 0x12d8], 0',
            0x708468: 'cmp dword ptr [ebp - 0xc], 0',
            0x70846C: 'jne 0x70860a',
            0x708497: 'mov dword ptr [ecx + 0x12d8], 1',
            0x7084C6: 'mov byte ptr [eax + 0x12dc], 0',
            0x708547: 'cmp dword ptr [ebp - 0x14], 0',
            0x708559: 'cmp dword ptr [ebp - 0x14], 1',
            0x70855D: 'jne 0x70859d',
            0x708569: 'cmp dword ptr [ebp - 0x10], -1',
            0x708594: 'mov dl, byte ptr [ebp - 0x10]',
            0x708597: 'mov byte ptr [ecx + 0x12dc], dl',
            0x708B8E: 'cmp dword ptr [ebp - 0x20], 0',
            0x708BC3: 'mov dl, byte ptr [ebp - 0x11]',
            0x708BC6: 'mov byte ptr [ecx + 0x12dc], dl',
            0x708BF7: 'mov dword ptr [ecx + 0x12d8], 0',
        },
    )
    readers = {
        3006: (0x707E00, [4, 4, 4]),
        8020: (0x708170, [4]),
        3008: (0x7083E0, [4, 4, 4, 4]),
        8006: (0x708AE0, [4, 4, 4, 1]),
    }
    lines = table('Lobby 收', '讀取寬度', '條件', 'I+4824', 'I+4828', 'M 呼叫 → 值', '命令 5、1', 'M 在命令')
    for op, condition, room, bg, cmd5, cmd1, setter, clear, flag, tag in (
        (3006, 'a=0,c=0', 0x707F19, 0x707F56, 0x707F77, 0x707F85, 0x707F8F, 0x707F9A, 1, None),
        (3006, 'a=1,c=0', 0x70801C, 0x708059, 0x70807A, 0x708088, 0x708092, 0x70809D, None, None),
        (8020, 'a=0', 0x70823B, 0x708278, 0x708299, 0x7082A7, 0x7082B1, 0x7082BC, 0, None),
        (3008, 'd=0,a=0', 0x70852F, 0x7085C4, 0x7085E5, 0x7085F3, 0x708552, 0x7085FE, 1, '0'),
        (3008, 'd=0,a=1', 0x70852F, 0x7085C4, 0x7085E5, 0x7085F3, 0x708564, 0x7085FE, 1, '0，b≠−1 再寫低 byte'),
        (3008, 'd=0,a 非 0/1', 0x70852F, 0x7085C4, 0x7085E5, 0x7085F3, None, 0x7085FE, 1, '0'),
        (8006, 'b=0', 0x708C63, 0x708CAA, 0x708CCB, 0x708CD9, 0x708C80, 0x708CE4, 0, 'd'),
    ):
        fn, widths = readers[op]
        pc, sites = dispatch(c, routes, op, fn, widths, scope='Lobby')
        lookup(c, bg, 14, cmd5, 5)
        local = lookup(c, room, 3, cmd1, 1)
        mode = order = None
        if setter:
            code, i = at(c, setter)
            require(
                code[i - 1][1:] == ('mov', f'ecx, {local}') and c.fn_at(setter) == fn, f'{setter:X}: same Room'
            )
            order = '前' if setter < cmd5 else '後'
            mode = immediate(c, setter, MODE)
        instructions(c, {clear: 'mov byte ptr [eax + 0x94], 0'})
        record(
            'room-entry',
            op,
            f'{pc:X}',
            f'{fn:X}',
            csv(f'{x:X}' for x in sites),
            condition,
            f'{bg:X}',
            f'{room:X}',
            f'{cmd5:X}',
            f'{cmd1:X}',
            f'{setter:X}' if setter else None,
            mode,
            order,
            f'{clear:X}',
            flag,
            tag,
        )
        lines.append(
            row(
                op,
                csv(widths),
                condition,
                flag if flag is not None else '–',
                tag or '–',
                f'{setter:X} → {mode}' if setter else '–',
                f'{cmd5:X}, {cmd1:X}',
                order or '–',
            )
        )
    return [
        '## 大廳四個讀取器的進房分支',
        '',
        'a、b、c、d 依該臂讀序；– 表示**這裡未寫**，不補零。`room-entry.tsv` 核對工廠 14 BackGround 和 3 Room 的指標暫存、命令與清 L+148 的位置。只比較此處，不套到 ClubLobby 或 GameLogic。',
        *lines,
        '',
        '特別是 `70855D`：a 不是 0 或 1 也會接到兩個命令，卻沒經這兩個設定點。未證實這種輸入實際出現。`3008` 的名稱視窗與回查另見[參加](lobby-selection.md)和[快速加入](lobby-quick.md)。',
    ]


def first(c, record):
    instructions(
        c,
        {
            0x8060AA: 'call 0x8056b0',
            0x805703: 'cmp dword ptr [edx + 0x4cc], 5',
            0x80570A: 'jne 0x8057a8',
            0x8057A8: 'mov ecx, 1',
            0x8057AD: 'test ecx, ecx',
            0x8057AF: 'je 0x805853',
            0x805C1F: 'cmp dword ptr [0x11b690c], 0',
            0x805C26: 'je 0x805ccb',
            0x80627D: 'cmp dword ptr [eax + 0x4cc], 0',
            0x806290: 'cmp dword ptr [ecx + 0x4cc], 5',
            0x8062CB: 'mov cl, byte ptr [eax + 0x1651]',
            0x8062E0: 'je 0x8062f1',
            0x8062F7: 'movzx ecx, byte ptr [eax + 0x12dc]',
            0x8062FE: 'cmp ecx, 6',
            0x806334: 'cmp dword ptr [edx + 0x4cc], 5',
            0x806343: 'movzx ecx, byte ptr [eax + 0x12dc]',
            0x80634A: 'cmp ecx, 6',
            0x5A79DD: 'mov dword ptr [eax + 0x1298], ecx',
            0x8063DB: 'mov edx, dword ptr [ecx + 0x1298]',
            0x8063E7: 'cmp dword ptr [ebp - 0x1fc], 2',
            0x8063F6: 'cmp dword ptr [eax + 0x4cc], 0',
            0x806405: 'mov dword ptr [ecx + 0x7b0], 5',
            0x806417: 'mov dword ptr [edx + 0x7b0], 3',
            0x8065D8: 'add ecx, 0xfd9',
            0x8065DF: 'push 0x11b1920',
            0x8065E4: 'call 0xfe0da8',
            0x806646: 'cmp dword ptr [edx + 0x4cc], 0',
            0x806655: 'mov dword ptr [eax + 0x1290], 4',
            0x806670: 'cmp dword ptr [ecx + 0x4cc], 5',
            0x80667F: 'mov dword ptr [edx + 0x1290], 6',
            0x80669A: 'cmp dword ptr [eax + 0x4cc], 1',
            0x8066A9: 'mov dword ptr [ecx + 0x1290], 0',
            0x8066C6: 'cmp dword ptr [edx + 0x4cc], 4',
        },
    )
    witnesses(c, {573900: 'byte_11B1920', 573905: '811900', 573924: '811E20'})
    for pc, panel in ((0x805797, FREE), (0x805842, MAIN), (0x805CBF, READY)):
        require(panel_at(c, 0x8056B0, pc) == panel, f'{pc:X}: room layer')
    lines = table('M', 'I+4828', 'I+5713', 'I+4760 寫序', 'S+1968', 'I+4752 寫值', '依序送 ID')
    for m in (0, 5, 1, 2, 4):
        for tag in (0, 6):
            for flag in (0, 1):
                stores, value, side, count, queries = bootstrap(m, tag, flag)
                values = [immediate(c, p, 0x5A79D0) for p in stores]
                require(values[-1] == value, 'initial layout')
                ids = csv(SITES[p] for p in queries)
                record(
                    'room-bootstrap',
                    m,
                    tag,
                    flag,
                    FREE if m == 5 else MAIN,
                    csv(f'{p:X}' for p in stores),
                    value,
                    side,
                    count,
                    csv(f'{p:X}' for p in queries),
                    ids,
                )
                if not flag or tag == 6 and m not in (0, 5):
                    lines.append(row(m, tag, flag, csv(values), side, '–' if count is None else count, ids))
    return [
        '## 工廠 3 v41 到 8066E0',
        '',
        '先載入主版（M=5 用 FreeCourt，其他用 TWN；`8058E6` 是常數分支），另見 `11B690C` 非零才載 `ui_room_ready.bml`。`8065E4` 將 I+4057 複製到 `11B1920`。這裡只推演**到這段查詢為止**；兩個 byte 各取兩例，表內節選。',
        *lines,
        '',
        'M=5 且 I+4828=6 先寫 0 再寫 1。– 指未經本段的 I+4752 寫點。M=2 是帶入的條件例，不主張一定從 Lobby 直接以它初始化。稍後 `[807E4E,807E59,807E6F]` 還有 `830890 / 831840 / 829260` 呼叫點。',
    ]


def refresh(c, routes, record):
    calls(
        c,
        {
            0x8429B0: (0x834AE0, 0x808A75),
            0x842C80: (0x8089B9,),
            0x830890: (0x807E4E,),
            0x831840: (0x807E59,),
            0x829260: (0x807E6F,),
        },
    )
    instructions(
        c,
        {
            0x80F39A: 'movsx ecx, word ptr [ebp - 8]',
            0x80F3A0: 'jne 0x80f3d9',
            0x81EA1B: 'je 0x81ea6a',
            0x81EA6A: 'movsx edx, word ptr [ebp - 0xc]',
            0x81EA70: 'jne 0x81eab0',
            0x835180: 'cmp dword ptr [ebp - 0xbc], 0',
            0x835187: 'je 0x83518e',
            0x8429D5: 'cmp dword ptr [ebp + 8], 0',
            0x8429DF: 'cmp dword ptr [ebp + 0xc], 0',
            0x842AA3: 'cmp dword ptr [ebp + 8], 1',
            0x842AAD: 'cmp dword ptr [ebp + 0xc], 0',
            0x842C3B: 'cmp dword ptr [ebp + 8], 2',
            0x842C41: 'cmp dword ptr [ebp + 0xc], 0',
            0x811627: 'movzx edx, byte ptr [0x11b1b7c]',
            0x81163E: 'mov byte ptr [0x11b1b7c], 0',
        },
    )
    lines = table('另一入口', '讀寬', '條件', 'M', '本組查詢')
    contexts = {p: 'v41 前段' for p in SITES if c.fn_at(p) == ENTER}
    contexts[0x811639] = 'v53 case 20，11B1B7C=1'
    for op, fn, widths, gate, setter, qs in (
        (8703, 0x80F370, [2], 'a=0', 0x80F3B4, (0x80F3CC, 0x80F3D4)),
        (7094, 0x81E9D0, [2, 2], 'a=b=0', 0x81EA8B, (0x81EAA3, 0x81EAAB)),
        (8010, 0x8350E0, [4, 4], 'a=0', 0x835239, (0x8352B9, 0x8352C4, 0x8352CF)),
        (8014, 0x834A90, [4, 4], 'a=b=0', 0x8429FB, (0x842A13, 0x842A1B)),
        (8014, 0x834A90, [4, 4], 'a=1,b=0', 0x842AD6, (0x842BA0, 0x842BA8)),
        (8014, 0x834A90, [4, 4], 'a=2,b=0', 0x842C59, ()),
        (None, 0x842C80, [], '進此函式', 0x842C8E, (0x842D56, 0x842D5E)),
    ):
        pc, sites = dispatch(c, routes, op, fn, widths) if op else (None, ())
        m = immediate(c, setter, MODE)
        ids = csv(SITES[x] for x in qs)
        key = op or f'{fn:X}'
        for x in qs:
            require(c.fn_at(x) == c.fn_at(setter) and setter < x and x not in contexts, 'mode then queries')
            contexts[x] = f'{key} {gate}'
        record(
            'room-refresh',
            op,
            f'{pc:X}' if pc else None,
            f'{fn:X}',
            csv(f'{p:X}' for p in sites),
            gate,
            f'{setter:X}',
            m,
            csv(f'{x:X}' for x in qs),
            ids,
        )
        lines.append(row(key, csv(widths) or '–', gate, m, ids or '未見'))
    require(contexts.keys() == SITES.keys(), 'all direct query contexts')
    refs = c.xrefs(set(QUERIES))
    for writer, (op, sites) in QUERIES.items():
        require(tuple(refs[writer]) == sites, f'{writer:X}: query census')
        calls(c, {writer: sites})
        instructions(
            c,
            {
                writer + 0x1D: 'mov dword ptr [ebp - 0x2014], 0',
                writer + 0x4D: 'lea ecx, [ebp - 0x2014]',
                writer + 0x53: 'push ecx',
                writer + 0x5B: 'call 0xfe0cc4',
            },
        )
        sends(c, {writer + 0x91: (op, 4)})
        for pc in sites:
            record(
                'room-queries',
                f'{c.fn_at(pc):X}',
                f'{pc:X}',
                contexts[pc],
                f'{writer:X}',
                f'{writer + 0x1D:X}',
                f'{writer + 0x5B:X}',
                f'{writer + 0x91:X}',
                op,
                4,
            )
    return [
        '## 再查不一定重新進房',
        '',
        f'四個送件函式各複製 **4 B 零**，合計 {len(SITES)} 個直接呼叫點（`room-queries.tsv`）。不能說 6018 是只送一次的空本文。',
        *lines,
        '',
        '`8014` 交 `8429B0`，v41 後段也可呼它。a=1 與 2 同樣寫 M=2，這四個查詢的呼叫卻不同。`842C80` 另有 6018 先於 8023 的順序。v53 case 20 可單呼 6018，再清 `11B1B7C`。不從送出順序推回覆 ID 或時序。',
    ]


def report(c, sc, routes, record, check):
    document(
        'entry',
        '進房｜命令佇列、五種 M 與查詢順序',
        (
            entries(c, routes, record),
            queue(c, record),
            modes(c, routes, record),
            first(c, record),
            refresh(c, routes, record),
        ),
        check,
    )
