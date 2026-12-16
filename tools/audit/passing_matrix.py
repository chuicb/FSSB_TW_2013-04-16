"""Read sites for the 560-byte block in 6835, and two of its uses in the six-player example."""

from itertools import product

from client import instructions, require, row, single, table
from creation_ui import csv, witnesses
from opening_probe import compact, sites, slot, string
from passing_example import SAMPLES, test_value, witness
from passing_flight import FRAMES, seconds, speed
from passing_probe import document, hx, ins
from passing_ranges import SHORT
from passing_timing import LISTS, adjusted
from room_probe import at, destination
from wire import reads

TABLES = {
    'passing-6835': 'layer flag6744 dispatchVA Cline fn findVA clearVA storeVA testFlag',
    'passing-cells': 'fn field width destination callVA Cline loop',
    'passing-groups': 'sample n hits groups triples bytes',
    'passing-matrix': 'row col slot R P role loads',
    'passing-modifiers': 'P role caller loadVA row col',
    'passing-coach': 'row code name category text',
    'passing-effect': 'raw original sender288 candidate448 weight final launch outNo inNo D denom seconds M F',
}
ROUTES = {
    0x6F514C: ('Lobby', 0xB0D500, 454571, 1),
    0x6F515F: ('Lobby', 0x70FA50, 454575, 0),
    0x80D680: ('Room', 0x8168C0, 576548, None),
    0x8C8A35: ('TOTournamentWholeList', 0xB0D500, 660402, None),
    0x8B7D04: ('TournamentMatchList', 0xB0D500, 652427, None),
    0xA87F61: ('VSLobby', 0xA8BD00, 869150, None),
}
LINES = {
    0x70FA50: (467278, 467283, 467291, 467298, 467302, 467304, 467306),
    0x8168C0: (580332, 580337, 580350, 580357, 580361, 580363, 580365),
    0xA8BD00: (870907, 870912, 870920, 870927, 870931, 870933, 870935),
    0xB0D500: (931018, 931023, 931031, 931038, 931042, 931044, 931046),
}
FIELDS = ('人數', '名字', '組數', '項數', '列', '欄', '增量')


def size(groups):
    """Cursor advance for symbolic rows. None = lookup miss (no assertion about the next record)."""
    hits = [row for row in groups if row is not None]
    require(all(isinstance(n, int) and n >= 0 for row in hits for n in row), '6835 example counts')
    m = sum(len(row) for row in hits)
    k = sum(sum(row) for row in hits)
    return len(hits), m, k, 4 + 15 * len(groups) + 4 * len(hits) + 4 * m + 12 * k


def offset(i, j):
    """Canonical coordinates within the reviewed memset. Not a claim about input validation."""
    require(0 <= i < 20 and 0 <= j < 7, 'matrix example')
    return 108 + 28 * i + 4 * j


def accumulate(groups, extra=0):
    values = {}
    for group in groups:
        for i, j, value in group:
            pos = offset(i, j)
            values[pos] = single(values.get(pos, 0) + single(single(value) + single(extra)))
    return values


def verify(c):
    instructions(
        c,
        {
            0x6F5116: 'mov eax, dword ptr [edx + 0x5c]',
            0x6F5119: 'call eax',
            0x6F5121: 'mov dl, byte ptr [ecx + 0x1a58]',
            0x6F5130: 'je 0x6f5153',
            0x6F5145: 'call 0x68e9f0',
            0x6F5151: 'jmp 0x6f5164',
            0x5A89F7: 'add edx, 8',
            0x5A8A04: 'add ecx, 1',
            0x5A8A08: 'call 0xfe0dc6',
            0x5A8A12: 'jne 0x5a8a1c',
            0x5A8A17: 'add eax, 8',
            0x8168D9: 'push 4',
            0x81690C: 'jge 0x816ae8',
            0x81694C: 'call 0x5a8980',
            0x816958: 'je 0x816ae3',
            0x81697F: 'push 0x230',
            0x816989: 'add ecx, 0x6c',
            0x81698D: 'call 0xfe0cb8',
            0x8169C5: 'cmp eax, dword ptr [ebp - 0x38]',
            0x8169C8: 'jge 0x816ae3',
            0x8169FE: 'cmp edx, dword ptr [ebp - 0x34]',
            0x816A01: 'jge 0x816ade',
            0x816A58: 'cmp dword ptr [0x11b6ac0], 0',
            0x816A5F: 'je 0x816ab0',
            0x816A6B: 'push 0xa',
            0x816A80: 'call dword ptr [0x106d11c]',
            0x816A88: 'je 0x816a99',
            0x816A8E: 'call 0xfe0ebc',
            0x816A96: 'fstp dword ptr [ebp - 0x44]',
            0x816AAA: 'fadd dword ptr [ebp - 0x44]',
            0x816AAD: 'fstp dword ptr [ebp - 0x28]',
            0x816AB0: 'mov edx, dword ptr [ebp - 0x30]',
            0x816AB3: 'imul edx, edx, 0x1c',
            0x816AB9: 'lea ecx, [eax + edx + 0x6c]',
            0x816ABD: 'mov edx, dword ptr [ebp - 0x2c]',
            0x816AC0: 'fld dword ptr [ecx + edx*4]',
            0x816AC3: 'fadd dword ptr [ebp - 0x28]',
            0x816AC6: 'mov eax, dword ptr [ebp - 0x30]',
            0x816AC9: 'imul eax, eax, 0x1c',
            0x816ACF: 'lea edx, [ecx + eax + 0x6c]',
            0x816AD3: 'mov eax, dword ptr [ebp - 0x2c]',
            0x816AD6: 'fstp dword ptr [edx + eax*4]',
            0x816AD9: 'jmp 0x8169f2',
            0x816ADE: 'jmp 0x8169b9',
            0x816AE3: 'jmp 0x8168fd',
            0x584CEA: 'push 0x230',
            0x584CF4: 'add eax, 0x6c',
            0x584CF8: 'call 0xfe0cb8',
            0x64D46C: 'push 0x230',
            0x64D476: 'add eax, 0x6c',
            0x64D47A: 'call 0xfe0cb8',
            0x97D982: 'push 0x230',
            0x97D98A: 'add ecx, 0x6c',
            0x97D994: 'add edx, 0x6c',
            0x97D998: 'call 0xfe0cc4',
            0x988FA9: 'push 0x230',
            0x988FB1: 'add eax, 0x6c',
            0x988FBB: 'add ecx, 0x6c',
            0x988FBF: 'call 0xfe0cc4',
            0xA12C15: 'push 0x230',
            0xA12C1D: 'add ecx, 0x6c',
            0xA12C27: 'add edx, 0x6c',
            0xA12C2B: 'call 0xfe0cc4',
            0x53C897: 'call 0x57b3c0',
            0x53C89C: 'mov dword ptr [ebp - 0x1c], eax',
            0x53C8A8: 'call 0x57b3e0',
            0x53C8AD: 'mov dword ptr [ebp - 0x1c], eax',
        },
    )
    require(
        [string(c, p) for p in (0x816A66, 0x816A76, 0x816A7B)] == [r'.\CardTest.ini', 'VALUE', 'CARD'],
        'Room test strings',
    )
    for layer, fn in (('Game', 0xA11CB0), ('GamePlayGround', 0x97CEB0), ('GamePractice', 0x9883B0)):
        slot(c, layer, 6, fn)
    witnesses(
        c,
        {
            301694: 'strcmp',
            301695: '8',
            454567: '6744',
            467308: '*(float *)&v13[28 * LODWORD(v10) + 108 + 4 * LODWORD(v11)] =',
            580335: 'v17',
            580340: '5A8980',
            580349: '0x230u',
            580355: 'SLODWORD',
            580359: 'SLODWORD',
            580370: 'CARD',
            580371: 'atof',
            580373: 'v14 + v7',
            580375: '7 * LODWORD',
            870937: '*(float *)&v13[28 * LODWORD(v10) + 108 + 4 * LODWORD(v11)] =',
            931048: '*(float *)&v12[28 * LODWORD(v9) + 108 + 4 * LODWORD(v10)] =',
            383263: '0x230u',
            283581: '0x230u',
            745851: '0x230u',
            750484: '0x230u',
            816859: '0x230u',
            245868: 'i[112]',
            245874: 'i[112]',
            245881: 'i[112]',
            245887: 'i[112]',
            245895: 'i[112]',
            245897: 'i[112]',
            179357: '288',
            181083: '288',
            182188: '288',
            183097: '288',
        },
    )


def handler(c, route, record):
    fn = route.fn
    fields = list(reads(c, fn, route.arg))
    require([w for _, w in fields] == ['4', '↻15', *(['↻4'] * 5)], '6835 sites')
    dests = (28, 24, 56, 52, 48, 44, 40)
    for i, ((pc, w), line) in enumerate(zip(fields, LINES[fn], strict=True)):
        code, k = at(c, pc)
        require(destination(code, k, {}) == ('EBP', -dests[i], 0), hx(pc))
        require(c.fn(line) == fn and ('Src' if i else '*(_DWORD *)a') in c.lines[line], str(line))
        record(
            'passing-cells', hx(fn), FIELDS[i], w.strip('↻'), -dests[i], hx(pc), line, (0, 1, 1, 2, 3, 3, 3)[i]
        )
    (find,) = sites(c, fn, 0x5A8980)
    (clear,) = sites(c, fn, 0xFE0CB8)
    code = c.asm(fn)
    lookup = ins(c, find, 3)
    loops = [(pc, arg) for pc, op, arg in code if op == 'jge']
    require(len(loops) == 3 and lookup[1:] == ('je', loops[1][1]), 'name miss skips the groups')
    require(ins(c, clear, -5)[1:] == ('push', '0x230') and ins(c, clear, -2)[2].endswith(', 0x6c'), '560 bytes')
    (store,) = [pc for pc, op, arg in code if op == 'fstp' and '*4]' in arg]
    for start in (-11, -4):
        require(ins(c, store, start)[1] == 'imul' and ins(c, store, start)[2].endswith(', 0x1c'), 'row')
        require(ins(c, store, start + 2)[2].endswith('+ 0x6c]'), 'base')
    require(ins(c, store, -6)[1:] == ('fadd', 'dword ptr [ebp - 0x28]'), 'increment')
    return find, clear, store


def layers(c, routes, record):
    active = [r for r in routes if r.op == 6835]
    require(len(active) == 6 and {r.pc for r in active} == set(ROUTES), '6835 routes')
    info = {}
    for r in active:
        scope, fn, line, mode = ROUTES[r.pc]
        require((r.scope, r.fn) == (scope, fn) and r.arg == 1, scope)
        instructions(c, {r.pc: f'call {fn:#x}'})
        require(hx(fn) in c.lines[line], scope)
        if fn not in info:
            info[fn] = handler(c, r, record)
        find, clear, store = info[fn]
        record(
            'passing-6835',
            scope,
            mode,
            hx(r.pc),
            line,
            hx(fn),
            hx(find),
            hx(clear),
            hx(store),
            int(fn == 0x8168C0),
        )
        yield row(
            scope if mode is None else f'{scope}（+6744 {"非零" if mode else "為零"}）',
            hx(r.pc),
            hx(fn),
            hx(find),
            hx(clear),
            hx(store),
        )


def loads(c, record):
    result = {}
    for pos, role, targets, n in ((288, '傳者', FRAMES, 2), (448, '候選', (0x53C7A0,), 6)):
        spots = []
        for fn in targets:
            pc_list = [pc for pc, op, arg in c.asm(fn) if op == 'fld' and arg.endswith(f'+ {pos:#x}]')]
            require(len(pc_list) == n, 'modifier reads')
            for pc in pc_list:
                _, op, arg = ins(c, pc, -2)
                reg = arg.split(',')[0]
                require(
                    op == 'mov'
                    and arg.endswith('+ 0x4e8]' if pos == 288 else '[ebp - 0x1c]')
                    and ins(c, pc)[2] == f'dword ptr [{reg} + {pos:#x}]',
                    'source P',
                )
                record('passing-modifiers', pos, role, hx(fn), hx(pc), *divmod((pos - 108) // 4, 7))
                spots.append(hx(pc))
        result[pos] = (role, spots)
    for i, j in product(range(20), range(7)):
        pos = offset(i, j)
        role, spots = result.get(pos, ('', []))
        record('passing-matrix', i, j, i * 7 + j, pos, pos, role, csv(spots))
    return result


def examples(pairs, times, record):
    for raw, b, a in product((5000, 3277), (0, 1.5), (0, 3)):
        sender = accumulate([[(6, 3, b / 3)], [(6, 3, 2 * b / 3)]])
        defender = accumulate([[(12, 1, a)]])
        x, z, _ = SAMPLES['通過']
        key, d, ch = witness('矩陣', x, z, raw, pairs, lambda *_: None, extra=defender[448])
        limit = compact(test_value(50, defender[448]))
        params = speed(SHORT, 2, 50, sender[288], key != 2)
        t = seconds(d, params)
        values = []
        for g in LISTS:
            (out,), (take,) = times[9, ch.out, g], times[7, ch.take, g]
            values.append(adjusted(t, 0, out.returned, take.returned))
        record(
            'passing-effect',
            raw,
            2,
            b,
            a,
            limit,
            key,
            hx(ch.pc),
            ch.out,
            ch.take,
            compact(d),
            compact(params[0]),
            compact(t),
            *map(compact, values),
        )
        if raw == 5000:
            yield row(b, a, limit, key, compact(params[0]), compact(t), *(f'{v:.6f}' for v in values))


def report(c, sc, routes, pairs, times, record, check):
    verify(c)
    dispatch = list(layers(c, routes, record))
    for label, groups in [
        ('無人', []),
        ('只查名', [None]),
        ('零組', [[]]),
        ('空組', [[0]]),
        ('兩人三項', [[1, 1], [1]]),
        ('重名', [[2], []]),
    ]:
        record('passing-groups', label, len(groups), *size(groups))
    matrix = loads(c, record)
    cases = list(examples(pairs, times, record))
    for line in (*range(32, 37), *range(52, 57)):
        code, name, category, text = sc.txt['coachcardshop.txt'][line - 2]
        require(('傳球' if line < 37 else '阻斷') in text, 'catalog text')
        record('passing-coach', line, code, name, category, text)
    document(
        'matrix',
        '6835：從房內的名字追到兩個不同球員的加值',
        [
            [
                '## 四個讀者，六個分派點',
                '',
                '主線 6835（0x1AB3）。`Lobby` 按 I+6744 二選一，不要把兩個讀者加起來。四支都以 `5A8980` 按名查[名單列 R](room-members.md)，命中才清 R+108 起 560 B。',
                *table('層', '分派', '讀者', '查名', '清零', '寫 float'),
                *dispatch,
                '',
                '`8168C0` L580331–580376 先讀人數 n，每輪讀 15 B 名字。命中才讀組數，每組再讀項數，每項讀列 i、欄 j、增量 v。前三層圈數用有號整數比較（`81690C / 8169C8 / 816A01`），不要把 C 暫存的 float 宣告當作圈數型別。',
                '',
                '若人名都命中，共 g 組、k 項，本路徑讀 `4+19n+4g+12k` B。如兩人各寫兩組和一組，每組一項，讀 90 B。未命中在 `816958` 直接回外圈，只能說這次游標不再前進，不能藉此訂缺名列格式。重複命中同一名字會重清，不保留上一輪增量。',
            ],
            [
                '## 從 +108 開始，不是 14 欄的一部分',
                '',
                '以 `816AB3…D6` 為例，讀舊 float、加 v、回存 `R+108+28i+4j`。**同一人這一輪跨組累加**。另有 `11B6AC0` 的本機測試分支，若取到非零量，每一項先加該量再存一次 float；不把它計為多讀一欄。',
                '',
                '由清零長度與步長整理成 20×7（i、j 從 0 起），僅為這塊資料的索引方法。`A12C2B` 把 [R+108…667 複製到 P 同位移](opening-roster.md)，另兩個 v6 也有 `97D998 / 988FBF`。這不證明某一局有收到 6835、一定先於複製，或複製完還會同步。',
                *table('i', 'j', 'R 與 P', '誰的 P', '取值 VA（限傳球兩式）'),
                *(
                    row(*divmod((pos - 108) // 4, 7), f'+{pos}', role, '、'.join(spots))
                    for pos, (role, spots) in matrix.items()
                ),
                '',
                '`CoachCardShop.txt` 第 32…36 行寫「傳球 速度增加」，52…56 行提到阻斷機率。這裡看到的是數值，**尚未證明哪張卡、哪一級產生哪個三元組**。不能用列號或商店說明填常數。',
            ],
            [
                '## 延用按 Q 的六人例',
                '',
                '沿用[只改測試](passing-example.md)：傳者 1、候選 7，raw=5000，x≈15.26。設複製前 1 的 (6,3) 兩組各加 0.5 與 1；7 的 (12,1) 加 3。分開打開這兩個假設：',
                *table('1 的 b', '7 的 a', '測試值', '最後鍵', '分母', 'T', 'M 合成', 'F 合成'),
                *cases,
                '',
                '四例按鍵都取到 2。a 進[候選權重](passing-weights.md)，能讓換鍵測試跨過門檻。b 進[原鍵分母](passing-flight.md)，一旦換鍵這條路就用 0 代 b。表中是代入值，不是卡片實測。',
            ],
        ],
        check,
    )
