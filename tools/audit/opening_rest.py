"""Timeout-item evidence: separate two main-line handlers, four court events and the local UI commands."""

from itertools import product

from client import instructions, require, row, table
from creation_ui import witnesses
from lobby_ui import panel, screen, sends
from opening_host import State, step
from opening_probe import census, document, sites, string
from room_probe import dispatch, translated

TABLES = {
    'opening-timeout': 'op trigger makeVA handoffVA scope dispatchVA handler readVA bytes',
    'opening-relax': 'cmd branchVA callVA fn input armVA literalVA key line text mark write1076 make5015',
    'opening-rest': 'sample turn event ready248 live244 rest245 sent246 wait204 aux240 phase calls',
    'opening-f8': 'mode4740 layout4760 flag11B6900 call4129',
}
ROUTES = {
    4129: ('UI5.v53 119', 0x69475A, 0x694792, None, None, None, None, 0),
    4130: ('', None, None, 'GameLogic', 0xA28E8F, 0xA382A0, 0xA38319, 4),
    5014: ('4130 首值 0', 0xA38810, 0xA3882B, 'Host', 0xA4BFDE, 0xA58DE0, None, 0),
    5013: ('Host 收 5014', 0xA58D90, 0xA58DAB, 'Game', 0xA2560E, 0xA38700, None, 0),
    5011: ('階段 2 到期且選休息', 0xA58D00, 0xA58D1B, 'Game', 0xA25622, 0xA38620, None, 0),
    4131: ('階段 4 另一等待', 0xA4A06E, 0xA4A0A6, None, None, None, None, 0),
    4132: ('', None, None, 'GameLogic', 0xA28EB0, 0xA383B0, 0xA383E4, 4),
    5015: ('UI5 命令 47/48', 0xA388A0, 0xA388BB, 'Host', 0xA4BFF2, 0xA58E00, None, 0),
}
MARK = 'ui_game/ui_relaxmark.bml'


def f8(mode, layout, flag):
    return int(mode == 0 and layout != 2 and bool(flag))


def answer(result):
    """4132 direct tasks in order, not the order in which a task manager dispatches them."""
    return ('5:48',) if result else ('72:0', 'task1', '5:46(1)')


def resume(count, n):
    return (0, 1, 0) if count + 1 == n else (count + 1, 0, 1)


def verify(c):
    screen(c, 5, 'Game', {40: 0x685F30, 41: 0x6894B0, 53: 0x693B40, 69: 0x6974D0})
    sends(c, {0x69475A: (4129, 0), 0xA4A06E: (4131, 0)})
    census(
        c, {0xA387D0: (0xA38394,), 0xA58D50: (0xA58DF4,), 0xA58CC0: (0xA49E95,), 0xA38860: (0x6A69BC, 0x6A6AD2)}
    )
    instructions(
        c,
        {
            0x693B7E: 'cmp dword ptr [ebp - 0x1c570], 0x100',
            0x693B8A: 'cmp dword ptr [ebp - 0x1c570], 0x100',
            0x69467B: 'cmp dword ptr [ebp + 0x10], 0x77',
            0x69467F: 'jne 0x69479f',
            0x6946B0: 'cmp dword ptr [eax + 0x1284], 0',
            0x6946B7: 'jne 0x69479f',
            0x6946E8: 'mov edx, dword ptr [ecx + 0x1298]',
            0x6946F4: 'cmp dword ptr [ebp - 0x1c2a8], 2',
            0x6946FB: 'je 0x69479f',
            0x694701: 'cmp dword ptr [0x11b6900], 0',
            0x694708: 'je 0x69479a',
            0x694755: 'push 0x1021',
            0x69475A: 'call 0xc6e600',
            0x694792: 'call 0xc6e650',
            0xA382E4: 'push 5',
            0xA38319: 'call 0xfe0cc4',
            0xA38346: 'call 0xfe0cc4',
            0xA38373: 'push 0x2d',
            0xA38383: 'call eax',
            0xA38385: 'cmp dword ptr [ebp - 0x2014], 0',
            0xA3838C: 'jne 0xa38399',
            0xA38810: 'call 0xc6f3e0',
            0xA3882B: 'call 0xa1a8d0',
            0xA58DEA: 'mov byte ptr [eax + 0xf5], 1',
            0xA58D90: 'call 0xc6f3e0',
            0xA58DAB: 'call 0xa57890',
            0xA38744: 'push 5',
            0xA3875C: 'mov dword ptr [ebp - 4], 0',
            0xA3876F: 'push 4',
            0xA3877C: 'call 0xfe0cc4',
            0xA387A9: 'push 0x2e',
            0xA387B9: 'call edx',
            0xA58D00: 'call 0xc6f3e0',
            0xA58D1B: 'call 0xa57890',
            0xA386CA: 'call 0x58bc10',
            0xA386D1: 'push 9',
            0xA386D3: 'push 5',
            0xA386D8: 'call 0xa1a820',
            0xA386E0: 'mov byte ptr [eax + 0x368], 1',
            0xA4A069: 'push 0x1023',
            0xA4A06E: 'call 0xc6e600',
            0xA4A0A6: 'call 0xc6e650',
            0xA4A0B4: 'mov byte ptr [edx + 0xf6], 1',
        },
    )
    instructions(
        c,
        {
            0xA383D4: 'mov eax, dword ptr [ebp + 0xc]',
            0xA383E4: 'call 0xfe0cc4',
            0xA383F5: 'cmp dword ptr [ebp - 8], 0',
            0xA383F9: 'jne 0xa3854f',
            0xA38461: 'push 0x48',
            0xA3847C: 'movzx ecx, word ptr [ebp + 0x10]',
            0xA38480: 'push ecx',
            0xA38481: 'mov edx, dword ptr [ebp + 0xc]',
            0xA38484: 'push edx',
            0xA38485: 'push 0',
            0xA3849B: 'call eax',
            0xA384A4: 'push 1',
            0xA384A9: 'call 0x596190',
            0xA384D3: 'push 5',
            0xA384EB: 'mov dword ptr [ebp - 0x10], 1',
            0xA384FE: 'push 4',
            0xA3850B: 'call 0xfe0cc4',
            0xA38538: 'push 0x2e',
            0xA38548: 'call edx',
            0xA385B6: 'push 5',
            0xA385F3: 'push 0x30',
            0xA38609: 'call edx',
            0xA388A0: 'call 0xc6f3e0',
            0xA388BB: 'call 0xa1a8d0',
            0xA58E0C: 'mov ecx, dword ptr [eax + 0xf8]',
            0xA58E12: 'add ecx, 1',
            0xA58E18: 'mov dword ptr [edx + 0xf8], ecx',
            0xA58E40: 'cmp eax, dword ptr [edx + 0x1290]',
            0xA58E46: 'jne 0xa58e69',
            0xA58E4B: 'mov dword ptr [ecx + 0xf8], 0',
            0xA58E58: 'mov byte ptr [edx + 0xf4], 1',
            0xA58E62: 'mov byte ptr [eax + 0xf5], 0',
            0x6861E1: 'movzx edx, byte ptr [ecx + 0x434]',
            0x6861EA: 'je 0x686239',
            0x68620A: 'push 0x48',
            0x686225: 'push 1',
            0x686235: 'call eax',
            0x68624A: 'mov eax, dword ptr [edx + 0x114]',
            0x686250: 'call eax',
            0x68BEEB: 'call 0x5e73c0',
            0x68BF28: 'mov byte ptr [ecx + 0x434], 0',
            0x6A66E7: 'call 0xfe0cc4',
            0x6A6701: 'cmp dword ptr [ebp - 0xbc], 4',
            0x6A6708: 'ja 0x6a687b',
            0x6A6714: 'jmp dword ptr [edx*4 + 0x6a68d8]',
            0x6A676C: 'push 1',
            0x6A677F: 'call edx',
            0x6A68A2: 'call 0xc3ce70',
            0x6A6910: 'call 0xfe0cc4',
            0x6A6921: 'cmp dword ptr [ebp - 8], 0',
            0x6A6937: 'push 1',
            0x6A6944: 'call eax',
            0x6A6948: 'cmp dword ptr [ebp - 8], 1',
            0x6A695E: 'push 0',
            0x6A696B: 'call eax',
            0x6A6970: 'mov byte ptr [ecx + 0x434], 1',
            0x6A69C4: 'mov byte ptr [ecx + 0x434], 0',
            0x6A6A69: 'push 0',
            0x6A6A73: 'mov edx, dword ptr [eax + 0x24]',
            0x6A6A9C: 'call 0xc3ce70',
            0x6A6ADA: 'mov byte ptr [ecx + 0x434], 0',
        },
    )
    witnesses(
        c,
        {
            412393: '256',
            412557: '119',
            412559: '4740',
            412562: '4760',
            412565: '11B6900',
            412572: '4129',
            832358: '45',
            832361: '== 0',
            832362: 'A387D0',
            832390: '!= 0',
            832396: '48',
            832404: 'a3, a4',
            832405: 'v19, 1',
            832412: '46',
            832450: 'call_relax',
            832467: '5, 9',
            832469: '872',
            832491: '46',
            845937: '245',
            845950: '4752',
            845953: '244',
            845954: '245',
            406481: '1076',
            406484: '72',
            406485: '1, Src',
            421024: 'RELAX_002',
            421063: 'C3CE70',
            421085: '1076',
            421106: '1076',
            421152: '1076',
        },
    )
    require(string(c, 0xA3868E) == 'call_relax' and c.u32(0x6868F0 + 4 * 9) == 0x686838, 'queued 5/9')


def routes_table(c, routes, rx, tx, record):
    lines = [
        '## 暫停道具走兩條線',
        '',
        '從 UI5.v53 `693B40` 的訊息 0x100 走到按鍵 119（F8）分支，F=I+4740=0、K=I+4760≠2，還要 `11B6900` 非零才有 [4129](primary-send.md)。表只定位呼叫，**不把相鄰列當成服務端回應順序**。',
        '主線只有單邊時，B 是建構或直接讀量；場上 501x 的 0 是 [直接 helper](peer.md) 未見正文，不含標頭。',
        *table('ID', '當地起點', '建構', '交付點', '收層', '分派', '讀者', '讀點', 'B'),
    ]
    for mode, layout, flag in product((0, 16, 128), range(3), range(2)):
        record('opening-f8', mode, layout, flag, f8(mode, layout, flag))
    for op, (trigger, make, handoff, scope, pc, fn, read, size) in ROUTES.items():
        if scope == 'GameLogic':
            require(dispatch(c, routes, op, fn, [4], scope=scope) == (pc, (read,)), 'pause main reader')
        elif scope:
            require(
                [(k, f, s) for n, k, f, s in rx if n == op] == [(scope, fn, '—')]
                and [(f, s) for n, f, _, _, s in tx if n == op] == [(c.fn_at(make), '—')],
                f'rest {op}',
            )
            instructions(c, {pc: f'call {fn:#x}'})
        values = (
            op,
            trigger,
            *[f'{v:X}' if v else None for v in (make, handoff)],
            scope,
            *[f'{v:X}' if v else None for v in (pc, fn, read)],
            size,
        )
        record('opening-timeout', *values)
        lines.append(row(*[v if v is not None else '—' for v in values]))
    lines.extend(
        [
            '',
            '- `4130` 先交四位元組給 UI5 命令 45，首值 0 才建 5014。Host 收 5014 設 H+245=1 並建 5013；Game 收 5013 交 UI5 命令 46（值 0）。',
            '- [階段 2](opening-host.md) 非收尾且到期才查 H+245。走到 5011 時，Game `A38620` 使用 `call_relax`、排 `(5,9)` 並寫 L+872=1。UI5.v40 的 +257=0 表上命令 9 直接到尾端，不能把它當成彈窗命令。',
            '- `4132` 非零只走 UI5 命令 48 這支；零則先以**原指標、原長度**交 UI72 命令 0，排命令 1，再給 UI5 命令 46（值 1）。`A383E4` 在本地讀的 4 B 不是 [彈窗](opening-popup.md) 之外另加 4 B。',
        ]
    )
    return lines


def messages(c, sc, record):
    symbol = panel(sc, MARK)['sprite_relaxmark']
    require(
        string(c, 0x68BE9A) == MARK.split('/')[1]
        and all(
            string(c, pc) == 'sprite_relaxmark' for pc in (0x68BEF7, 0x6A6756, 0x6A6927, 0x6A694E, 0x6A6A59)
        ),
        'mark',
    )
    lines = [
        '## 標記、轉發和結束是三件事',
        '',
        f'取 [UI5 的 G+257=0](opening-hud.md)。G+1076 載入時寫 0。`{MARK}` 的圖是 `{symbol.sources[0][1]}`，目標 `{symbol.targets[0][1]}`。圖欄列對 `sprite_relaxmark` 的 v9 要求，空白不改。',
        *table('命令', '值', '讀者', '鍵', '台版文字', '圖', '寫 1076', '5015 呼叫'),
    ]
    for cmd, fn, items in [
        (
            45,
            0x6A6680,
            [
                (i, p, 1 if not i else None, None, None)
                for i, p in enumerate((0x6A6723, 0x6A678E, 0x6A67CE, 0x6A680B, 0x6A6848))
            ],
        ),
        (46, 0x6A68F0, [(0, None, 1, None, None), (1, None, 0, 1, None)]),
        (47, 0x6A6980, [(None, None, None, 0, '6A69BC')]),
        (48, 0x6A69E0, [(None, 0x6A6A2F, 0, 0, '6A6AD2')]),
    ]:
        arm = c.u32(0x6868F0 + 4 * cmd)
        (pc,) = sites(c, 0x685F30, fn)
        require(
            arm + 12 == pc and c.u32(0x686840 + 4 * (c.u32(0x68689C + cmd) & 255)) == 0x686197,
            'UI5 command arm',
        )
        for n, lit, mark, field, ack in items:
            key, line, text = translated(c, sc, lit) if lit else ('', None, '')
            branch = c.u32(0x6A68D8 + 4 * n) if cmd == 45 else None
            if branch:
                require(lit == branch + 8, '45 text branch')
            record(
                'opening-relax',
                cmd,
                f'{arm:X}',
                f'{pc:X}',
                f'{fn:X}',
                n,
                f'{branch:X}' if branch else None,
                f'{lit:X}' if lit else None,
                key,
                line,
                text,
                mark,
                field,
                ack,
            )
            lines.append(
                row(cmd, *[v if v is not None else '' for v in (n, f'{fn:X}', key, text, mark, field, ack)])
            )
    lines.extend(
        [
            '',
            '命令 45 值 4 的文字雖提到使用，並不走首值 0 的 5014。`004` 的「暫定」照文字表。`007` 有半場提示文字，但不是這五個選項之一。',
            '命令 46 的 0 只開圖；1 關圖、置 G+1076。這會讓 UI5 命令 0 改將內容交 UI72 命令 1（`686235`），而不是本身 v69。**命令 47、48 都呼 `A38860`** 並清 +1076。前者在 [倒數到期](opening-popup.md)；後者不需要先開彈窗。',
        ]
    )
    return lines


def example(record):
    lines = [
        '## Host 的 2、3 與畫面上的 25',
        '',
        '例：H+245=1、+248=0、階段 2 已到期、非收尾，Δ=1。假設先後有兩次 5015、N=2。下一列是給定的下一件事，不推算 UI 何時到期。',
        *table('輪', '事件', '248', '244', '245', '246', '204', '240', '階段', '建構'),
    ]
    for n in (1, 2, 6):
        count = 0
        rest = 1
        s = State(2, 0)
        events = ['v3'] * 5 + ['5015'] * n + ['v3'] * 3
        for i, event in enumerate(events, 1):
            if event == '5015':
                count, live, rest = resume(count, n)
                s = s._replace(live=live)
                calls = ()
            else:
                s, calls = step(s, 1, 0, rest=rest)
            rec = (i, event, count, s.live, rest, s.sent, s.wait, s.aux, s.phase, ','.join(calls))
            record('opening-rest', n, *rec)
            if n == 2:
                lines.append(row(*rec))
    lines.extend(
        [
            '',
            'H+240 由 2 減到 0 的那一輪還不送 4131。下輪才建、設 +246，+204 仍為 3。+248 是另一個計數器，`A58E40` 比的是 **I+4752** 而不是 [11B608C](opening-wait.md)。恰相等清 +248、開 +244、清 +245，才又能扣 +204。',
            '表：`opening-f8`、`opening-timeout`、`opening-relax`、`opening-rest`。這些是本機呼叫與資料，沒有伺服器道具扣除或暫停核准規則。',
        ]
    )
    return lines


def report(c, sc, routes, rx, tx, record, check):
    verify(c)
    document(
        'rest',
        '暫停道具：F8、4130 與 4132、兩端的等待',
        [routes_table(c, routes, rx, tx, record), messages(c, sc, record), example(record)],
        check,
    )
