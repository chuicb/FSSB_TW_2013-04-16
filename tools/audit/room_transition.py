"""Between Room and the court: the optional Host and the three overrides that can reach 6024."""

from itertools import product

from client import instructions, require, row, table
from creation_ui import csv, witnesses
from lobby_ui import screen, sends
from room_layers import plan
from room_probe import address, at, copied, dispatch, document, immediate
from room_settings import header_type, redraw_type

TABLES = {
    'room-32112': 'dispatchVA reader index start bytes readVA line destination whenEqual',
    'room-host': 'same276 second prior1644 write1644 path id resulting1644 ifZeroLogic',
    'room-start-selectors': 'caller callVA writeVA reader readVA value',
    'room-start-modes': 'flag11B69A8 field4830 field4760 field6744 mode count4752 write268 callA02D90 callA02DD0 loopA023C0',
    'room-6024': 'logic class vtable v1 v13Call v13 callVA line writer sendVA bytes condition',
    'room-transition': 'mode tag4828 first4740 redraw4740 logic interface flag11B6C74 read268 atV13 ids stages32117',
}


def host_branch(same, second):
    """Return just the write to S+1644 and the observed branch. No implied reset."""
    if not same:
        return None, '32113'
    if second:
        return None, 'AEECC0'
    return 1, 'A57800→AEEA20'


def select(flag, field4830, layout, field6744, mode):
    """Only the setter argument in 818590. None means it is not called here."""
    if not flag:
        return None
    return int(bool(field4830) and layout == 0 and not field6744 and mode != 5)


def steps(logic, flag, state, room_type):
    """IDs of the selected direct edges in logic v13. Do not infer other sends in callees."""
    require(logic in (1, 2, 3), 'game logic key')
    if logic == 3:
        return (6024,), ()
    if logic == 2:
        return ((6024,) if room_type == 128 else ()), ()
    if flag:
        return (32117, 32117), (1, 2)
    if state == 2:
        return (32117, 32117), (1, 3)
    return (32117, 32117, 6024), (1, 4)


def host(c, routes, record):
    widths = (4, 4, 2, 16, 2, 4, 4, 4, 4)
    branch, sites = dispatch(c, routes, 32112, 0x83E120, widths)
    fields = list(copied(c, sites, widths, range(597531, 597549, 2), {}))
    require([p.offset for p in fields] == [-48, -60, -52, -36, -44, -104, -88, -84, -80], '32112 locals')
    witnesses(
        c,
        {
            574597: 'FSGameStartProcessMgr::',
            574600: 'return byte_11B1930',
            591235: '+ 1644) = 0',
            597552: 'HIBYTE(v40) = 0',
            597554: '+ 69)',
            597555: 'v19 == v37',
            597557: 'v15[480]',
            597558: 'v15[494]',
            597560: '+ 124)',
            597562: '+ 125)',
            597564: '+ 126)',
            597565: 'v34 != 0',
            597575: 'sub_AEECC0(',
            597596: '+ 1644) = 1',
            597598: '+ 40))(v12, 0)',
            597599: 'sub_A57800(',
            597605: 'sub_AEEA20(',
            597618: 'sub_C6E600(32113,',
        },
    )
    instructions(
        c,
        {
            0x808D72: 'mov ecx, 0x11b1930',
            0x808D77: 'call 0xaeb180',
            0x808D90: 'mov eax, 0x11b1930',
            0x82F8F4: 'mov byte ptr [ecx + 0x66c], 0',
            0x83E404: 'mov byte ptr [ebp - 0x15], 0',
            0x83E408: 'call 0x808d30',
            0x83E419: 'mov edx, dword ptr [ecx + 0x114]',
            0x83E42B: 'cmp eax, dword ptr [ebp - 0x30]',
            0x83E42E: 'jne 0x83e591',
            0x83E43D: 'mov dword ptr [ecx + 0x780], edx',
            0x83E44C: 'mov dword ptr [eax + 0x7b8], ecx',
            0x83E466: 'mov dword ptr [edx + 0x1f0], eax',
            0x83E480: 'mov dword ptr [ecx + 0x1f4], edx',
            0x83E49A: 'mov dword ptr [eax + 0x1f8], ecx',
            0x83E4A0: 'cmp dword ptr [ebp - 0x3c], 0',
            0x83E4A4: 'je 0x83e4ff',
            0x83E4F5: 'call 0xaeecc0',
            0x83E4FA: 'jmp 0x83e58c',
            0x83E505: 'mov byte ptr [edx + 0x66c], 1',
            0x83E533: 'push 0',
            0x83E543: 'mov eax, dword ptr [edx + 0x28]',
            0x83E546: 'call eax',
            0x83E556: 'call 0xa57800',
            0x83E587: 'call 0xaeea20',
            0x83E58C: 'jmp 0x83e694',
            0x83E591: 'mov dword ptr [ebp - 0x2088], 0',
            0x83E59B: 'mov dword ptr [ebp - 0x2084], 0xffffffff',
            0x83E5A7: 'mov word ptr [ebp - 0x74], dx',
            0x83E5DF: 'call 0xfe0cc4',
            0x83E606: 'call 0xfe0cc4',
            0x83E62A: 'call 0xfe0cc4',
            0x83E660: 'call 0xc6e600',
            0x818952: 'movzx eax, byte ptr [edx + 0x66c]',
            0x81895B: 'je 0x81896b',
            0x818966: 'call 0x5960d0',
        },
    )
    sends(c, {0x83E660: (32113, 10)})
    require(not c.xrefs({0x82F8E0})[0x82F8E0], 'reset direct refs')
    lines = table('起點', 'B', 'PE 複製', 'C 行', '暫存', '首值相符時的部分用途')
    start = 0
    for i, (p, effect) in enumerate(
        zip(
            fields,
            (
                '與 P+276 比較',
                '比零',
                '僅列讀點',
                '末 byte 清零',
                '見 AEECC0 分支',
                'S+1920',
                'S+1976、P+496',
                'P+500',
                'P+504',
            ),
            strict=True,
        )
    ):
        args = start, p.width, f'{p.pc:X}', p.line, address(p), effect
        record('room-32112', f'{branch:X}', '83E120', i, *args)
        lines.append(row(*args))
        start += p.width
    matrix = table('首值相符', '次值', '原 1644', '這裡寫', '去向', '若下一次首值 0，Logic 鍵')
    for same, second, old in product((0, 1), repeat=3):
        write, path = host_branch(same, second)
        after = old if write is None else write
        batch, _ = plan(0, after)
        keys = csv(r.key for r in batch if r.layer == 'Logic')
        record('room-host', same, second, old, write, path, 32113 if not same else None, after, keys)
        matrix.append(row(same, second, old, write or '–', path, keys))
    return [
        '## 可選的 Logic 0 從哪裡來',
        '',
        f'Room 收 32112，`{branch:X} → 83E120`。P 是 `808D30()` 回傳的 FSGameStartProcessMgr（`11B1930`）。**九次直讀共 {start} B 才比首欄**，不能在讀完 4 B 時就截短。另有 VSLobby 路徑，這裡不合併。',
        *lines,
        '',
        '相符才在 `83E4A0` 查次值。零時 `83E505` 寫 S+1644=1，查 Logic 0，呼 `A57800`，並有 `AEEA20`。不符則見 32113 的 10 B 送點。另兩條不是寫 0。',
        *matrix,
        '',
        '末欄是**兩條獨立路徑的條件串接**：若此後值不變，另到 [6025／8070 的零分支](room-layers.md)，I+4740 假設為 0。鍵 0 是 [Host](../peer.md)，1 是 Game。`82F8E0` 有清 1644 的指令，但未見 .text 直呼，所以不把它當成每次切換的重設。',
        '',
        '房長圖或 `R+736` 不參與 `818952` 的這次讀取。不能據此判定房長必定是比賽 Host，也沒有從收件先後推導配對協定。',
    ]


def selectors(c, record):
    screen(c, 1, 'Channel', {41: 0x6125F0})
    screen(c, 80, 'ReplayRoom', {41: 0x7EC390})
    witnesses(
        c,
        {
            357194: 'sub_A00C90(dword_11B5ED8, 0)',
            562863: 'sub_A00C90(dword_11B5ED8, 2)',
            581343: '+ 4830) == 0',
            581344: '+ 4760)',
            581345: '+ 6744)',
            581346: '[307] == (_DWORD *)5',
            581352: 'sub_A00C90(dword_11B5ED8, 1)',
            581354: 'sub_A01000(dword_11B5ED8)',
            581365: '+ 4756)',
            581370: 'v93[1188] == 6',
            581373: '+ 6772)',
            581375: '+ 6768)',
            581379: 'sub_A02DD0(',
            581387: 'sub_5A8BC0(',
            807698: '+ 67) = a2',
            807803: 'return *(this + 67)',
        },
    )
    instructions(
        c,
        {
            0xA00C9A: 'mov ecx, dword ptr [ebp + 8]',
            0xA00C9D: 'mov dword ptr [eax + 0x10c], ecx',
            0xA0100A: 'mov eax, dword ptr [eax + 0x10c]',
            0x818A7D: 'cmp dword ptr [0x11b69a8], 0',
            0x818A84: 'je 0x818d68',
            0x818AB5: 'movzx edx, byte ptr [ecx + 0x12de]',
            0x818ABE: 'je 0x818b7f',
            0x818AEF: 'mov edx, dword ptr [ecx + 0x1298]',
            0x818AFB: 'cmp dword ptr [ebp - 0x20e8], 0',
            0x818B02: 'jne 0x818b71',
            0x818B2F: 'mov dl, byte ptr [ecx + 0x1a58]',
            0x818B44: 'jne 0x818b71',
            0x818B4C: 'cmp dword ptr [ecx + 0x4cc], 5',
            0x818B53: 'jne 0x818b63',
            0x818B55: 'push 0',
            0x818B63: 'push 1',
            0x818B71: 'push 0',
            0x818B7F: 'push 0',
            0x818B8B: 'mov ecx, 0x11b5ed8',
            0x818B90: 'call 0xa01000',
            0x818B95: 'cmp eax, 1',
            0x818B98: 'jne 0x818d68',
            0x818BC9: 'mov cl, byte ptr [eax + 0x1a58]',
            0x818BDE: 'jne 0x818d68',
            0x818C32: 'mov edx, dword ptr [ecx + 0x1294]',
            0x818C45: 'call 0xa02d90',
            0x818C75: 'mov edx, dword ptr [ecx + 0x1298]',
            0x818C81: 'cmp dword ptr [ebp - 0x2104], 0',
            0x818C88: 'jne 0x818d2b',
            0x818C91: 'cmp dword ptr [eax + 0x1290], 6',
            0x818C98: 'jne 0x818d2b',
            0x818CC9: 'mov edx, dword ptr [ecx + 0x1a74]',
            0x818D00: 'mov edx, dword ptr [ecx + 0x1a70]',
            0x818D26: 'call 0xa02dd0',
            0x818D32: 'call 0x5a8b70',
            0x818D43: 'call 0x5a8bc0',
            0x818D4B: 'cmp dword ptr [ebp - 0x54], 0',
            0x818D4F: 'je 0x818d68',
            0x818D61: 'call 0xa023c0',
        },
    )
    refs = c.xrefs({0xA00C90})[0xA00C90]
    twos = []
    for pc in refs:
        code, i = at(c, pc)
        require(code[i - 1][1:] == ('mov', 'ecx, 0x11b5ed8'), f'{pc:X}: same receiver')
        val = immediate(c, pc, 0xA00C90)
        if val == 2:
            twos.append(pc)
        record('room-start-selectors', f'{c.fn_at(pc):X}', f'{pc:X}', 'A00C9D', 'A01000', 'A0100A', val)
    require(len(refs) == 12 and twos == [0x7EC419], 'direct selector writes')
    lines = table('11B69A8', '4830', '4760', '6744', 'M', '4752', '寫 Q', 'A02D90', 'A02DD0', '走名單')
    for args in product((0, 1), (0, 1), (0, 1), (0, 1), (0, 5), (4, 6)):
        flag, a, k, b, m, n = args
        val = select(flag, a, k, b, m)
        take = int(val == 1)
        calls = take, int(take and n == 6), take
        record('room-start-modes', *args, val, *calls)
        if n == 6 and sum([not flag, not a, k, b, m == 5]) <= 1 or args == (1, 1, 0, 0, 0, 4):
            lines.append(row(*args, '–' if val is None else val, *calls))
    return [
        '## 提完切層命令，還有一個狀態',
        '',
        'Q 表 `11B5ED8` 物件 **+268**，`A00C90` 寫、`A01000` 讀。Room `818590` 的零分支在 `818A7D` 才查另一開關，接在提交之後，不是要進 [I+4740 分流](room-layers.md) 的前提。以下假設後續讀值穩定、呼叫正常返回。',
        *lines,
        '',
        '- 11B69A8=0 跳過，**不表示 Q=0**。開時，I+4830 非零、4760=0、6744=0 且 M≠5 才寫 1，其餘寫 0。',
        '- 再查 Q=1、I+6744=0 才見 `A02D90`（I+4756）；I+4760=0 且 I+4752=6 才加 `A02DD0`（6768、6772）。之後 `5A8B70 / 5A8BC0` 逐筆交 `A023C0`，表中 1 指走到迴圈，不要求有資料。',
        '- `room-start-selectors.tsv` 列 12 次直接呼叫，Channel.v41 傳 0；唯一傳 **2** 是工廠 80 ReplayRoom.v41 的 `7EC419`。這不是所有可能寫記憶體方式的證明。',
    ]


def logic(c, record):
    witnesses(
        c,
        {
            743999: '+ 4728',
            744055: 'sub_A2AF90()',
            744056: 'sub_97C3D0(',
            744057: '+ 12) == 16',
            748865: '+ 4728',
            748942: '+ 12) == 128',
            748944: 'sub_A2AF90()',
            749308: '+ 52))(v24)',
            813680: 'sub_A2B040(1000, 1,',
            813681: 'dword_11B6C74 != 0',
            813683: 'sub_A2B040(1000, 2,',
            813789: 'goto LABEL_50',
            813867: 'sub_A01000(dword_11B5ED8) == 2',
            813870: 'sub_A2B040(1000, 3,',
            813875: 'sub_A2B040(1000, 4,',
            813876: 'sub_A2AF90()',
            814123: '+ 52))(this)',
            827109: 'sub_C6E600(6024, 0',
            827128: 'v4[0] = Src',
            827129: 'v4[1] = a2',
            827130: 'v4[2] = a3',
            827131: 'sub_C6E600(32117,',
        },
    )
    instructions(
        c,
        {
            0xA0CD52: 'mov eax, dword ptr [edx + 0x34]',
            0xA0CD55: 'call eax',
            0x98649E: 'mov eax, dword ptr [edx + 0x34]',
            0x9864A1: 'call eax',
            0xA0B9BC: 'mov ecx, dword ptr [0x11b6c74]',
            0xA0B9C3: 'push 1',
            0xA0B9C5: 'push 0x3e8',
            0xA0B9D0: 'call 0xa2b040',
            0xA0B9D5: 'cmp dword ptr [0x11b6c74], 0',
            0xA0B9DC: 'je 0xa0be52',
            0xA0B9E9: 'push 2',
            0xA0B9EB: 'push 0x3e8',
            0xA0B9F6: 'call 0xa2b040',
            0xA0BE4D: 'jmp 0xa0c638',
            0xA0C1AB: 'mov ecx, 0x11b5ed8',
            0xA0C1B0: 'call 0xa01000',
            0xA0C1B5: 'cmp eax, 2',
            0xA0C1B8: 'je 0xa0c1e4',
            0xA0C1BF: 'call 0xa01000',
            0xA0C1C5: 'push 4',
            0xA0C1C7: 'push 0x3e8',
            0xA0C1D2: 'call 0xa2b040',
            0xA0C1DD: 'call 0xa2af90',
            0xA0C1E2: 'jmp 0xa0c201',
            0xA0C1E9: 'call 0xa01000',
            0xA0C1EF: 'push 3',
            0xA0C1F1: 'push 0x3e8',
            0xA0C1FC: 'call 0xa2b040',
            0x985327: 'add ecx, 0x1278',
            0x98566E: 'mov ecx, dword ptr [ebp - 0x30]',
            0x985671: 'cmp dword ptr [ecx + 0xc], 0x80',
            0x985678: 'jne 0x9856ad',
            0x985680: 'call 0xa2af90',
            0x978D66: 'add ecx, 0x1278',
            0x979046: 'call 0xa2af90',
            0x979053: 'call 0x97c3d0',
            0x97905B: 'cmp dword ptr [ecx + 0xc], 0x10',
            0xA2AFE8: 'sub eax, ecx',
            0xA2AFEB: 'push 0x1788',
            0xA2AFF0: 'call 0xc6e600',
            0xA2B083: 'lea ecx, [ebp + 8]',
            0xA2B08E: 'call 0xfe0cc4',
            0xA2B0A7: 'lea ecx, [ebp + 0xc]',
            0xA2B0B2: 'call 0xfe0cc4',
            0xA2B0CB: 'lea ecx, [ebp + 0x10]',
            0xA2B0D6: 'call 0xfe0cc4',
            0xA2B10C: 'call 0xc6e600',
        },
    )
    sends(c, {0xA2AFF0: (6024, 0), 0xA2B10C: (32117, 12)})
    refs = c.xrefs({0xA2AF90, 0xA2B040})
    require(
        refs[0xA2AF90] == [0x979046, 0x985680, 0xA0C1DD]
        and refs[0xA2B040] == [0xA0B9D0, 0xA0B9F6, 0xA0C1D2, 0xA0C1FC],
        'direct callers',
    )
    lines = table('Logic', '類型', 'v1', 'v13 呼叫點', 'v13', '呼 A2AF90', 'C 行', '局部條件')
    for key, name, init, virtual, fn, pc, line, label in (
        (1, 'Game', 0xA0C6D0, 0xA0CD55, 0xA0B870, 0xA0C1DD, 813876, '11B6C74=0，Q≠2'),
        (2, 'GamePractice', 0x985E80, 0x9864A1, 0x985160, 0x985680, 748944, '這次 I+4740=128'),
        (3, 'GamePlayGround', 0xA0C6D0, 0xA0CD55, 0x978BD0, 0x979046, 744055, '在比 16 之前'),
    ):
        vt = c.vt['CLogicLayer_' + name]
        require(
            c.u32(vt + 4) == c.fn_at(virtual) == init and c.u32(vt + 52) == c.fn_at(pc) == c.fn(line) == fn,
            name,
        )
        cells = tuple(f'{p:X}' for p in (init, virtual, fn, pc))
        record('room-6024', key, name, f'{vt:X}', *cells, line, 'A2AF90', 'A2AFF0', 0, label)
        lines.append(row(key, name, *cells, line, label))
    return [
        '## 6024 的三個呼叫點',
        '',
        '在 [Logic 命令 1](room-layers.md) 到 v1 的前提下，沿物件自己的 v13 往下看。`A2AF90 → A2AFF0` 是主線 [6024 的 0 B 送點](primary-send.md)。不是 [Room 開始鍵](room-actions.md) 的直接送點。',
        *lines,
        '',
        '- Game 和 GamePlayGround **共用 v1**。不能只看 `A0CD55` 所在函式的類別就固定 v13。GamePractice 在 `985671` 又查 4728+12；GamePlayGround 在 `979046` 先呼，`97905B` 才比 16。',
        '- Game.v13 的 `A2B040` 可另構成 32117（12 B）。第一個引數為 1000；第二個引數先 1，`11B6C74` 非零再 2 並另外走到 `LABEL_50`。為零則到 Q 的分流，Q=2 走 3，其餘走 4 並呼 `A2AF90`。PE 有兩次讀 Q，條件說的是第一次比較。',
    ]


def examples(record):
    lines = table(
        'M', '4828', '4010→重畫', 'Logic / UI', '11B6C74', 'Q', 'v13 查到的房型', '選列 ID', '32117 第二值'
    )
    for mode, tag, flag, state, reread in (
        (0, 0, 0, 0, None),
        (0, 0, 0, 1, None),
        (0, 0, 0, 2, None),
        (0, 0, 1, 0, None),
        (5, 0, 0, 0, None),
        (5, 4, 0, 0, None),
        (5, 4, 0, 0, 16),
        (1, 4, 0, 0, None),
        (5, 6, 0, 0, None),
    ):
        first, _ = header_type(mode, tag)
        final, _ = redraw_type(mode, tag, first)
        batch, _ = plan(final, 0)
        logic, ui = batch[-2].key, batch[-1].key
        later = final if reread is None else reread
        ids, stages = steps(logic, flag, state, later)
        record('room-transition', mode, tag, first, final, logic, ui, flag, state, later, csv(ids), csv(stages))
        lines.append(
            row(
                mode,
                tag,
                f'{first}→{final}',
                f'{logic} / {ui}',
                flag,
                state,
                later,
                csv(ids) or '–',
                csv(stages) or '–',
            )
        )
    return [
        '## 把兩個時點接起來的條件算例',
        '',
        '左邊代入 [4010 與 82BA60](room-settings.md)，假定 I+4740 保持到切層。右邊獨立指定 v13 時的值、Q 與全域開關，只列本頁兩個送者，**不是封包時序**，也沒有假定上述取值都能實際組合。',
        *lines,
        '',
        'M=5、標籤 4 從 16 改 128，選 Logic 2 而非 3。故意把 v13 時的 128 換回 16，原本排入的仍是 Logic 2，但不走該 6024。這和 [Loading 的本機命令](room-loading.md) 是不同入口。',
    ]


def report(c, sc, routes, record, check):
    document(
        'transition',
        '開局前後｜額外的 Host 與 6024 的三個呼叫者',
        [host(c, routes, record), selectors(c, record), logic(c, record), examples(record)],
        check,
    )
