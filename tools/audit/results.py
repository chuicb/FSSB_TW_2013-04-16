"""Join the two Result command paths to their own cursor walks and local display calculations."""

import re
from fractions import Fraction

import dispatch
import result_cursor as cursor
import wire
from client import BASE, instructions, publish, require, row, table
from clocks import number
from result_cursor import LOCAL, PRIMARY, Case

TABLES = {
    **cursor.TABLES,
    'result-local': 'index offset width writer sourceEBP writeLine reader readLine destination displacement stride',
}
HOST = 0xA48EB0
BUILT = Case(9, 1, 1, 0)


def adapters(c, reads):
    mask = 1 << 7052
    calls, _ = dispatch.walk(c, 0xA28430, mask)
    require(calls.get((0xA28EFB, 'v68', 2)) == mask, '7052 selector')
    factory = dispatch.factory(c)
    for n, handler in ((5, 0x685F30), (52, 0x937D00), (13, LOCAL), (55, 0x950710)):
        require(c.u32(c.vt[factory[n]] + 160) == handler, f'Result UI {n}')
    routes = {}
    for layer, n in [('Game', 5), ('GamePlayGround', 5), ('GamePractice', 52)]:
        fn = c.u32(c.vt['CLogicLayer_' + layer] + 68 * 4)
        require(fn == (0x9A0800 if n == 52 else 0xA2E090), f'{layer} Result v68')
        prefix = '52.GamePractice:8→937D00' if n == 52 else '5.Game:8→685F30'
        traced = dict(dispatch.forwards(c, fn, 2))
        for cmd in (1, 2):
            label = f'{prefix}→69F1C0→13.Result:{cmd}→7FE1C0→7FF510'
            # Trace is a union, not a path. Only the *second* arm omits the two 33-byte slots.
            expected = [v.pc for i, v in enumerate(reads) if cmd == 2 or i not in (26, 36)]
            require([v for v, _ in traced[label]] == expected, f'7052 adapter {label}')
            routes[fn, cmd] = label
    require(len(routes) == 4, '7052 route groups')
    for cmd, pc, fn in ((8, 0x938008, 0x69F1C0), (8, 0x938142, 0x69F1C0), (36, 0x937E93, 0x942450)):
        calls, _ = dispatch.walk(c, 0x937D00, 1 << cmd)
        require(calls.get((pc, fn, 1)) == 1 << cmd, f'Practice UI command {cmd}')
    instructions(
        c,
        {
            0xA2E0D4: 'and eax, 0x10',
            0xA2E0D7: 'je 0xa2e0de',
            0xA2E0D9: 'jmp 0xa2e1e6',
            0xA2E19D: 'push 5',
            0xA2E1B8: 'push 8',
            0x9A08DB: 'push 0x34',
            0x9A08F6: 'push 8',
            0x937D0C: 'cmp dword ptr [eax + 0x66c], 0',
            0x937D13: 'je 0x93804b',
            0x937D1C: 'cmp dword ptr [ecx + 0x66c], 0x80',
            0x937D26: 'je 0x93804b',
            0x937F90: 'and eax, 0x24',
            0x937F93: 'je 0x938046',
            0x69F215: 'push 0xd',
            0x69F290: 'mov edx, dword ptr [ecx + 0x1298]',
            0x69F299: 'cmp dword ptr [ebp - 0x10], 2',
            0x69F29D: 'jne 0x69f355',
            0x69F2FE: 'push 2',
            0x69F30E: 'call eax',
            0x69F313: 'mov dx, word ptr [ecx + 0x4ea]',
            0x69F324: 'jne 0x69f353',
            0x69F35E: 'push 1',
            0x9424A5: 'push 0xd',
            0x9424B7: 'cmp dword ptr [0x11b6890], 0',
            0x9424C9: 'push 9',
            0x9424D3: 'mov eax, dword ptr [edx + 0xa0]',
            0x9424E6: 'push 9',
            0x9424F0: 'mov eax, dword ptr [edx + 0xa0]',
            0x7FE1F7: 'mov dword ptr [eax + 0x630], 0',
            0x7FE201: 'cmp dword ptr [ebp + 8], 9',
            0x7FE205: 'je 0x7fe21d',
            0x7FE207: 'cmp dword ptr [ebp + 8], 0xa',
            0x7FE20B: 'je 0x7fe21d',
            0x7FE213: 'mov dword ptr [ecx + 0x630], 1',
            0x7FE223: 'cmp dword ptr [edx + 0x630], 1',
            0x7FE22A: 'jne 0x7fe24b',
            0x7FE231: 'mov ecx, dword ptr [ebp + 0xc]',
            0x7FE23F: 'call 0x7ff510',
            0x7FE251: 'mov dword ptr [ebp + 8], 1',
            0x7FE260: 'mov dword ptr [ebp + 8], 2',
            0x7FE351: 'jne 0x7ff17a',
            0x7FF6D1: 'jne 0x8017e1',
        },
    )
    return routes


def local_writes(c):
    """One local buffer only. No network constructor; match each PE copy, C width and advance."""
    code = c.asm(HOST)
    events = [i for i, (_, op, src) in enumerate(code) if (op, src) == ('call', wire.COPY)]
    require(len(events) == 52, 'Host local physical copies')
    for i, (line, step) in zip(events, cursor.c_steps(c, 840171, 840293, True), strict=True):
        pc = code[i][0]
        dest, src, size = wire.push_args(code, i, 3)
        m = re.fullmatch(rf'{src}, \[ebp - (0x\w+)\]', code[i - 4][2])
        slot = 'dword ptr [ebp - 0x20c4]'
        reg = code[i + 2][2].split(', ')[0]
        require(
            m
            and wire.integer(size) == step
            and code[i - 4][1] == 'lea'
            and code[i - 2][1:] == ('mov', f'{dest}, {slot}')
            and code[i + 2][1:] == ('mov', f'{reg}, {slot}')
            and code[i + 3][1:] == ('add', f'{reg}, {size}')
            and code[i + 4][1:] == ('mov', f'{slot}, {reg}'),
            f'local copy {pc:X}',
        )
        yield pc, line, step, -int(m[1], 0)


def local_pair(c, layout, record):
    instructions(
        c,
        {
            0xA4925F: 'and eax, 4',
            0xA49262: 'je 0xa49e31',
            0xA49268: 'mov ecx, 1',
            0xA4926D: 'mov word ptr [ebp - 0x38], cx',
            0xA49277: 'mov ax, word ptr [edx + 0xd0]',
            0xA4927E: 'mov word ptr [ebp - 0x48], ax',
            0xA49288: 'mov dx, word ptr [ecx + 0xd4]',
            0xA4928F: 'mov word ptr [ebp - 0x68], dx',
            0xA49293: 'mov eax, 1',
            0xA49298: 'mov word ptr [ebp - 0x2078], ax',
            0xA4929F: 'xor ecx, ecx',
            0xA492A1: 'mov word ptr [ebp - 0x40], cx',
            0xA49332: 'mov dword ptr [ebp - 0x20ec], 0x64',
            0xA49394: 'mov dx, word ptr [ecx + 0x284c]',
            0xA493B3: 'mov dx, word ptr [ecx + 0x284e]',
            0xA493CF: 'mov dx, word ptr [ecx + 0x2850]',
            0xA493EE: 'mov dx, word ptr [ecx + 0x2852]',
            0xA4940D: 'mov dx, word ptr [ecx + 0x2854]',
            0xA494AE: 'lea edx, [ebp - 0x206c]',
            0xA494E2: 'cmp eax, 1',
            0xA494E5: 'jne 0xa49518',
            0xA49A5B: 'mov byte ptr [ebp - 0x20d1], 0',
            0xA49C03: 'mov dword ptr [ebp - 0x20f4], 0',
            0xA49C1E: 'cmp dword ptr [ebp - 0x20f4], 4',
            0xA49C25: 'jge 0xa49ce7',
            0xA49CE2: 'jmp 0xa49c0f',
            0xA49D06: 'push 0x34',
            0xA49D1E: 'mov ecx, dword ptr [ebp - 0x20c4]',
            0xA49D24: 'lea edx, [ebp - 0x206c]',
            0xA49D2A: 'sub ecx, edx',
            0xA49D34: 'push 0x24',
            0xA49D3E: 'mov eax, dword ptr [edx + 0xa0]',
        },
    )
    physical = list(local_writes(c))
    require(
        [e[3] for e in physical[:13]]
        == [
            -0x38,
            -0x20F0,
            -0x48,
            -0x68,
            -0x2078,
            -0x20A8,
            -0x2094,
            -0x2C,
            -0x2090,
            -0x20E8,
            -0x2074,
            -0x20AC,
            -0x40,
        ]
        and physical[38][3] == -0x20D1
        and physical[47][0] == 0xA49C38,
        'local selector values',
    )
    writes = physical[:47] + physical[47:] * 4
    out = 0
    for j, ((pc, line, step, src), dest) in enumerate(zip(writes, cursor.path(BUILT, *layout), strict=True)):
        require(step == dest.width, f'local cursor {out}')
        record(
            'result-local',
            j,
            out,
            step,
            f'{pc:X}',
            src,
            line,
            f'{dest.pc:X}',
            dest.line,
            dest.base,
            dest.offset,
            dest.stride,
        )
        out += step
    require(out == sum(cursor.sizes(BUILT)) == 186, 'local byte count')


def display_group(base, rates, direct):
    """Exact small-number examples only; don't approximate the entire x87/SSE environment."""
    require(len(rates) == 8, 'Result rate count')
    slots = [base] + [int(Fraction(base * rate, 100)) for rate in rates[:7]]
    slots[5] = int(slots[5] + Fraction(base * rates[7], 100))
    slots.append(direct)
    return (*slots, max(0, sum(slots)))


def totals(c):
    instructions(
        c,
        {
            0x8008C7: 'call 0x801bf0',
            0x8008E9: 'cmp dword ptr [ebp - 0xfc], 3',
            0x800902: 'imul eax, eax, 0x28',
            0x80090B: 'lea edx, [ecx + eax + 0xe0]',
            0x80096B: 'fimul dword ptr [ebp + ecx - 0xe0]',
            0x800C74: 'fimul dword ptr [ebp - 0x100]',
            0x800C86: 'fiadd dword ptr [ecx + eax + 0xf4]',
            0x800C96: 'call 0xfe0cf0',
            0x800CA1: 'mov dword ptr [edx + esi + 0xf4], eax',
            0x800CEC: 'call 0x801c60',
            0x801C6F: 'mov dword ptr [eax + 0x24], edx',
            0x801D05: 'cmp dword ptr [edx + 0x24], 0',
            0x801D09: 'jge 0x801d15',
            0x801D0E: 'mov dword ptr [eax + 0x24], 0',
            0x800D02: 'mov eax, dword ptr [edx + 0x104]',
            0x800D08: 'mov dword ptr [ecx + 0x704], eax',
            0x800D1A: 'mov eax, dword ptr [edx + 0x12c]',
            0x800D20: 'mov dword ptr [ecx + 0x6c0], eax',
            0x800D26: 'cmp dword ptr [0x11b6890], 0',
            0x800EDB: 'jge 0x800ef5',
            0x800EEF: 'mov dword ptr [eax + 0x6bc], edx',
            0x800F1C: 'push 0x109ed5c',
            0x800F8B: 'mov eax, dword ptr [edx + 0x6c8]',
            0x800F91: 'mov dword ptr [ecx + 0x6d0], eax',
            0x801007: 'cmp dword ptr [0x11b69fc], 0',
            0x801016: 'mov edx, dword ptr [ecx + 0x654]',
            0x80101C: 'cmp edx, dword ptr [ebp - 0x10c]',
            0x801022: 'jle 0x801031',
            0x80102A: 'mov byte ptr [eax + 0x6d8], 1',
            0x7FEE27: 'mov edx, dword ptr [ecx + 0x6c8]',
            0x7FEE2D: 'mov dword ptr [eax + 0x6d0], edx',
            0x7FEE9D: 'cmp dword ptr [0x11b69fc], 0',
            0x7FEEAC: 'mov ecx, dword ptr [eax + 0x654]',
            0x7FEEB2: 'cmp ecx, dword ptr [ebp - 0x4c]',
            0x7FEEB5: 'jle 0x7feec4',
            0x7FEEBD: 'mov byte ptr [edx + 0x6d8], 1',
            0x8011CB: 'mov dword ptr [eax + 0x6dc], edx',
            0x8011FC: 'mov dword ptr [ecx + 0x6f4], eax',
            0x801221: 'mov edx, dword ptr [ecx + 0x6e8]',
            0x801227: 'mov dword ptr [eax + 0x6f0], edx',
            0x8012A0: 'add ecx, 0xfd8',
            0x8012AC: 'je 0x8012c6',
            0x8012BA: 'mov ecx, dword ptr [eax + 0x6f8]',
            0x8012C0: 'mov dword ptr [edx + 0x17c], ecx',
            0x7FF6B4: 'cmp dword ptr [ecx + 0x1284], 0x80',
            0x80140D: 'call 0x801bf0',
            0x801533: 'call 0x801bf0',
            0xFE0CF7: 'je 0xfe0d26',
            0xFE0D02: 'fstp qword ptr [esp]',
            0xFE0D05: 'cvttsd2si eax, qword ptr [esp]',
        },
    )
    code = [op[1:] for op in c.asm(PRIMARY) if 0x80093B < op[0] < 0x800CC5]
    require(
        number(c, 0x107DDB0) == 100
        and code.count(('fdiv', 'qword ptr [0x107ddb0]')) == 8
        and code.count(('call', '0xfe0cf0')) == 8
        and sum(op == 'fimul' for op, _ in code) == 8,
        'eight conversions',
    )
    stores = [
        int(m[1], 0)
        for op, s in code
        if op == 'mov' and (m := re.fullmatch(r'dword ptr \[\w+ \+ \w+ \+ (0x\w+)\], eax', s))
    ]
    require(stores == list(range(228, 256, 4)) + [244], 'percentage output slots')
    adds = [
        int(m[1], 0) for _, op, s in c.asm(0x801C60) if op == 'add' and (m := re.search(r' \+ (\w+)\]$', s))
    ]
    require(
        adds == list(range(4, 36, 4)) and sum(s.endswith(', 0xffffffff') for _, _, s in c.asm(0x801BF0)) == 10,
        'total operands',
    )
    literal = b'Command : m_iExpCur = %d, m_iExpMin = %d, m_iExpMax = %d\n\0'
    require(
        c.pe[0x109ED5C - BASE :].startswith(literal)
        and all('m_iExpCur' in c.lines[i] for i in (570828, 571460)),
        'exp labels',
    )
    lines = table('基值', '百分數 1–8', '直入', '槽 0–8', '槽 9')
    for base, rates, extra in (
        (75, (10, 0, 0, 0, 10, 0, 0, 10), 3),
        (50, (0,) * 4 + (20, 0, 0, -3), 0),
        (4, (0,) * 8, -5),
    ):
        d = display_group(base, rates, extra)
        lines.append(row(base, ','.join(map(str, rates)), extra, ','.join(map(str, d[:-1])), d[-1]))
    return lines


def lengths(rows):
    lines = table('命令', 'T', '主+客', 'A / n', '全域 / B', '名單末', '非零段', '共同尾', '讀取 B')
    for case in (
        Case(1, 0, 3, 3),
        Case(2, 0, 3, 3),
        Case(1, 1, 3, 3),
        Case(2, 1, 3, 3),
        Case(1, 2, 3, 3),
        Case(2, 2, 3, 3),
        Case(2, 1, 3, 3, 1, 2),
        Case(2, 1, 3, 3, 1, 0, 1, 1),
        Case(2, 1, 3, 3, 1, 2, 1),
        Case(2, 1, 3, 3, 1, 2, 1, 1),
        BUILT,
        Case(10, 1, 1, 0),
        Case(9, 1, 3, 3),
        Case(10, 0, 3, 3),
    ):
        r, a, t = rows[case].parts
        lines.append(
            row(
                case.cmd,
                case.tag,
                f'{case.home}+{case.away}',
                f'{case.gate} / {case.count}' if case.gate else ('0 / —' if case.tag else '—'),
                (f'1 / {case.second}' if case.feature else '0 / —') if case.tag and case.fn == PRIMARY else '—',
                r,
                a,
                t,
                r + a + t,
            )
        )
    return lines


def equal_lengths(rows):
    """Show the two readings from the same 260 cases exported to result-sizes."""
    lines = table('n', 'B 值', 'A 位置', 'n 位置', 'B 位置', '首名位置', '共同尾起點', '讀取 B', '複製次數')
    for n, b in ((0, 1), (2, 0)):
        reading = rows[Case(2, 1, 3, 3, 1, n, 1, b)]
        total = sum(reading.parts)
        require(None not in reading.offsets and total == 532, 'Result cursor milestones')
        lines.append(row(n, b, *reading.offsets, total, reading.copies))
    return lines


def report(c, record, check):
    layouts, rows = cursor.verify(c, record)
    routes = adapters(c, layouts[PRIMARY][0])
    local_pair(c, layouts[LOCAL], record)
    publish(
        'result-layouts.md',
        [
            '# Result 的兩支讀取器：7052 與本機資料',
            '',
            '[讀秒到結果頁](../match.md) · [主線分派](../flows.md) · [Host 結束](periods.md) · [Result 顯示](result-ui.md)',
            '',
            '## 哪一支會讀',
            '',
            '主線 7052 在 GameLogic `A28430 → A28EFB` 取 v68，第二實參轉交。下列為 [主線接收](primary-receive.md) 的四組靜態轉派（Game 與 PlayGround 在這裡共用一支）。`群組:數字` 是畫面與本機命令，不是主線 ID。',
            *table('v68', '層', '主線轉派候選'),
            *(
                row(f'{fn:X}', 'Practice' if fn == 0x9A0800 else 'Game / PlayGround', path)
                for (fn, _), path in routes.items()
            ),
            '',
            '- Game 入口 L828339–828355 若 F & 0x10 非零跳過；Practice 的 52 命令 8 在 `+1644` 為 0 或 128 那臂到 938142，另一臂還要 F & 0x24 非零才到 938008。F 是共用物件 +4740。',
            '- `69F1C0` L417716–417742：共用物件 +4760=2 交 Result 命令 2，否則 1。`7FE1C0` 先寫 Result+1584=0，**命令不是 9 或 10** 就改 1，7FE23F 保留命令、資料指標及長度進 7FF510。',
            '- 另有本機 `A48EB0 → 52:36 → 937E93 → 942450 → 13:9`。52 的 +1644 須非 0、128 才進這臂；9424B7 測 `11B6890` 兩邊都推 9。Result 命令 9/10 於 7FE251/260 改作 1/2，留在 7FE1C0 內讀，不進 7FF510。不是 UI55 ResultPractice。只確認這個建構點用 9，不以此推定 10 的上游。',
            '',
            '## 長度是讀取進度，不是封包常數',
            '',
            '`T` 為讀入 Result+1258 的首個 2 B；`N` 為兩個人數之和。兩支都有**獨立**的 `T=1` 和 `T≠0` 判斷。下表欄寬以 B 表示，不含外層標頭。只算此命令完成的複製，不假設剩餘長度為 0。',
            *table('區段', '主線 7FF510，命令 1/2', '本機 7FE1C0，原命令 9/10'),
            row('前段', '2；T=1 才加 4；兩個 2 分別符號延伸到 +1572、+1576', '同左'),
            row(
                '主、客依序各一段',
                'T=1 或命令 2 才有 33；再 2 人數。每人 15,2×6,4（31）',
                '命令 10 才有 33；再 2 人數。每人 15,2×6（27）',
            ),
            row('T≠0 才讀：兩判斷值', '2,2 → 與 +1568、+1580、+1592 有關', '同左'),
            row(
                'T≠0：群組',
                '3 輪 × 每輪 10 個 4（120）',
                '2 組 × (4 + 9 個 2)（44）；首個 4 直接入 +1796 / +1728',
            ),
            row('T≠0：Exp 與 A', '4,4,4 給 +1724、+1732、+1736，再讀 byte A 到 +1748', '同左'),
            row('A 非零才有', '4,4,4,4；末值 n，再 n 對 2,2 經 7FCEA0。11B69FC 的檢查不是另一寬度開關', '同左'),
            row(
                'T≠0 且 11B6A90 非零',
                '4×4 到 +1760、+1756、+1764、+1768，再 byte B 到 +1780；B 非零多 4,4',
                '無此段',
            ),
            row(
                'T≠0：兩名與後值',
                '15,15,4,4；兩名在 +1688、+1703，後兩個分別入 +1792、共用物件 +3912',
                '15,15,4；至 +1792',
            ),
            row(
                '共同尾，含 T=0',
                '5 個 2 到 +1822/1824/1826/1832/1834；再 4 輪各 5 個 2，起點 +994、步長 60。共 50',
                '同左',
            ),
            '',
            '人數由 `movsx` 取有號 word，n 為 DWORD，迴圈是 `jge` 有號結束。以下算式限定非負、小計數。`[條件]` 成立算 1，否則 0；沒有被讀的門及項目直接略去。',
            '',
            '```text',
            '名單末 = 10 + 4[T=1] + 66[有兩個 33] + (31 或 27) × N',
            '附加 A = [A≠0] × (16 + 4n)',
            '附加 B = [11B6A90≠0] × (17 + 8[B≠0])    僅 7FF510；11B6A90 不是讀進來的 byte',
            '主線讀到 = 名單末 + [T≠0] × (175 + 附加 A + 附加 B) + 50',
            '本機讀到 = 名單末 + [T≠0] × ( 95 + 附加 A)          + 50',
            '```',
            *lengths(rows),
            '',
            f'`result-copies.tsv` 是 89 + 67 個實體複製點，依 C 型別／複製量、C 游標前進、PE 呼叫和 PE 前進四者核對。`result-sizes.tsv` {len(rows)} 組輸入覆蓋上述所有實體點；依已核定的 23 處跳轉取 PE 讀取路徑，非讀取分支須在下一個讀點／判斷前匯合。以此核對**各段**算式，而非加總整個函式。忽略不返回或未走完的情況；不斷言每種組合可達。',
            '',
            '### 同樣讀過 532 B',
            '',
            '`result-sizes.tsv` 的末五欄記錄**複製前**的位移，以 T 的首 byte 為 0。空欄表示該次沒讀，不是讀到值 0。下表是對應 `result-copies.tsv` 的實體讀點，`namesOffset` 指非零段末兩個 15 B 的第一個。',
            *table('讀取器', *cursor.OFFSET_COLUMNS.split()),
            *(
                row(f'{fn:X}', *(f'{pc:X}' if pc is not None else '—' for pc in pcs))
                for fn, pcs in cursor.MARKS.items()
            ),
            '',
            '例如命令 2、T=1、3+3、A=1、全域非零。兩次都讀到 n 和 B，但 n=0、B=1 的路徑更早讀到 B。',
            *equal_lengths(rows),
            '',
            '第二例多兩對 word，第一例則多兩個 DWORD。**連名單末、非零段長和共同尾起點都一樣**，仍不能靠總長識別 B 在哪一個位置。',
            '',
            '## 本機 186 B 的交叉驗證',
            '',
            'Host 在收尾 `F & 4` 的一臂 L840134–840301。A494AE 起在本機陣列寫 52 個實體點，末五點跑四輪，展開 67 次。A49D1E–44 以末指標減首指標傳給 UI52。首值 1、兩隊人數 1 與 0、A=0，下面每筆都和命令 9 路徑**逐次**對齊，見 `result-local.tsv`。這不是把 186 套到主線。',
            *table('本機相對位移（含首尾）', '內容', '讀端'),
            row('0–9', 'T=1、再 4 B 的 0、H+208/212 的低 word', '7FE389–405'),
            row(
                '10–40',
                '人數 1、姓名區 15、六個 word、另一人數 0。六值取自一物件 +10316/10318/10320/10324/10322、再 0',
                '7FE459 起，7FE74C 取第二人數',
            ),
            row('41–88', '2,2 和兩組 22；不為只見讀用的局部量 v79 指派固定常數', '7FE998–7FECB9'),
            row('89–135', 'Exp 三值 0、0、100，A=0；兩個 15、4', '7FED0E–7FEFBD'),
            row('136–185', '5 個 word，再 4 × 5 個 word', '7FEFE0–7FF15F'),
            '',
            '## 7FF510 的三組總值',
            '',
            'L571393–571429 的 `801BF0` 先把每組 10 個槽設 −1。`800913…800CC5` 每輪讀 40 B，寫入 Result+224 起步長 40 的暫存。**不是把十欄原樣存入十個槽**。',
            '',
            '1. 讀入基值放槽 0；再讀七個有號百分數。各自以 `fild / fimul / fdiv 100 / FE0CF0` 轉整數，放槽 1…7。',
            '2. 第八個百分數用同一基值，除 100 後**加已轉過的槽 5** 再轉整數，寫回槽 5（800C86、800CA1）；最後一個 4 直接放槽 8。',
            '3. `801C60` 累加槽 0…8，負值改 0，寫槽 9。前兩個總值 `+260、+300` 另抄到 `+1796、+1728`。沒有把第三組逕稱為另一種固定獎勵。',
            '',
            '下面只示範小數值，按 `FE0D05 cvttsd2si` 臂向零截斷，用分數避免例子引入額外浮點誤差；不模擬所有 x87 精度、轉型路徑和溢位。',
            *totals(c),
            '',
            '## 兩組新舊界值：區分讀入與抄寫',
            '',
            '兩支都用 `m_iExpCur / Min / Max` 字串對應三個欄位；若 Cur < Min 則提高到 Min，這裡沒有上限截斷。`11B6A90` 那組也有獨立的下限檢查。以下位移相對 Result。',
            '',
            '- A 非零時先把 +1736 抄到 +1744，再讀 +1740、+1620、比較值和 n。只有 `11B69FC≠0` 且 +1620 大於比較值才設 byte +1752 為 1。這一步沒有少讀比較值；也不同於畫面後來查 A 等於 1。',
            '- 主線 B 非零時 `801221–227` 先把 +1768 抄到 +1776，再從資料讀 +1772、+1784，**不是讀 +1776**。後一值在 `8012A0–2C0` 有另存共用物件 +4436（4056+380）的路徑，也可用來[選取牌名](result-ui.md#牌名與提示)。',
            '',
            '主線 L571253–571288、571532–571575：F=128 的分支可依本機查到的資料清掉一側名單或重置群組、名字；**已讀過與仍保留不同**。`11B6890` 還會影響後續顯示。本文沒有驗證派獎、升級或帳戶寫回規則。工具：[result_cursor.py](../../tools/audit/result_cursor.py) · [results.py](../../tools/audit/results.py)。',
        ],
        check,
    )
    return layouts
