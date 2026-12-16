"""Three similar four-row channel displays, different readers and destinations."""

from itertools import accumulate

from client import instructions, publish, require, row, single, table
from clocks import number
from creation_ui import csv, witnesses
from lobby_ui import POP, VS, calls, copies, panel, screen
from ui_calls import GROUP, panel_at
from wire import reads

VISUAL = 'ui_vslobby/ui_pop_vslobby_channellist.bml'
# Header (tag and n, or just n), then the physical loop body. No implicit padding on the input side.
GENERAL = (4, 41, 4, 4, 4, 4, 2, 1, 1, 1, 4, 4, 4)
VIS = (4, 4, 4, 41, 4, 4)
SHAPE = {51: (2, GENERAL), 62: (2, GENERAL), 63: (1, VIS)}
PANELS = {51: POP, 62: VS, 63: VISUAL}
LOADS = {51: 0x631158, 62: 0xA7FC30, 63: 0xA7B631}
READERS = {51: 0x6321D0, 62: 0xA996D0, 63: 0xA7C1A0}
RENDER = {51: 0x6324E0, 62: 0xA99DD0, 63: 0xA7BB40}
# Offset in the local row, not in the input. Only witnessed uses get labels.
USES = {
    0: '選取值',
    4: '名稱',
    48: '條分子',
    52: '條分母',
    56: '下值',
    60: '上值',
    64: '',
    66: '選鍵／closed',
    72: 'mentor (51)',
    73: '移動箭頭 (51)',
    76: '徽章',
    68: 'G+5714 條件 (51)',
    80: '81 分支 (51)',
}
VIS_USES = {0: '選取值一', 4: '選取值二／比 G+1412', 8: '條分母', 12: '名稱', 56: '條分子', 60: '排序比較'}
TABLES = {
    'channel-paths': 'id scope callVA function testVA condition forwardVA reader factory',
    'channel-reads': 'factory reader index pc Cline width region start stride local rowOffset usedAs',
    'channel-rows': 'factory source drawVA row pointer button selectChild selectRect nameChild levelChild usernumChild bar barChild barRect arrowChild closedChildren',
    'channel-bars': 'factory top bottom ratio percent target factor extent dt oneStep',
    'channel-order': 'source slotKey sortKey shown current mode hide closed',
}


def size(layer, n):
    require(n >= 0, 'channel count')
    header, widths = SHAPE[layer]
    return header * 4 + n * sum(widths)


def progress(top, bottom):
    """Stored quotient, percentage argument and normalized target. Finite examples only."""
    require(bottom > 0, 'positive denominator for bar example')
    ratio = single(top / bottom)
    percent = single(ratio * 100)
    return ratio, percent, single(max(0, min(percent, 100)) / 100)


def one_step(target, extent, factor, dt):
    """Positive horizontal step after C4E880(0), assuming the supplied extent."""
    require(0 <= target <= 1 and min(extent, factor, dt) >= 0, 'bar step domain')
    return min(single(extent * target), single(single(dt) * 10 * factor))


def visual(mode, current, second):
    hidden = mode == 64 and second == current
    # closed1/2 have been reset. -2 hides the key but does not request image 1.
    return hidden, int(hidden and current != -2)


def routes_for(c, routes, record):
    screen(c, 51, 'ChannelList', {10: 0x632C50, 13: 0x632B60, 41: 0x631060, 42: 0x6313D0, 50: 0x631500})
    screen(c, 62, 'VSLobby', {10: 0xA95C90, 13: 0xA95140, 43: 0xA879E0})
    screen(c, 63, 'VisualLobbyList', {10: 0xA7C3D0, 41: 0xA7B560, 42: 0xA7B8A0})
    require(
        panel_at(c, 0x631060, LOADS[51]) == POP
        and panel_at(c, 0xA7B560, LOADS[63]) == VISUAL
        and panel_at(c, 0xA7E9B0, LOADS[62], GROUP) == VS,
        'channel load sites',
    )
    calls(
        c,
        {
            0x633310: (0x61822A, 0xA6C97E),
            0xA7C920: (0x617B0A, 0x5FC39A),
            0x6332F0: (0x63132D, 0x6313E4),
            0xA7C900: (0xA7B6DA, 0xA7B8B4),
            0xA7C1A0: (0xA8E242,),
            0xA80430: (0xA800EA,),
        },
    )
    instructions(
        c,
        {
            0x618215: 'push 0x33',
            0x618234: 'je 0x618247',
            0xA6C969: 'push 0x33',
            0xA6C988: 'je 0xa6c99d',
            0xA6C9B3: 'push 0x3e',
            0x631325: 'push 1',
            0x6313DF: 'push 0',
            0x6332FD: 'mov byte ptr [eax + 0x115], cl',
            0x63331A: 'mov al, byte ptr [eax + 0x115]',
            0x63220E: 'mov byte ptr [eax + 0x114], 1',
            0xA7FC3B: 'mov dword ptr [ecx + 0x2fc], eax',
            0x617AF5: 'push 0x3f',
            0x617B14: 'je 0x617b27',
            0x5FC385: 'push 0x3f',
            0xA7B6D5: 'push 1',
            0xA7B8AF: 'push 0',
            0xA7C90D: 'mov byte ptr [eax + 0xf5], cl',
            0xA7C92A: 'mov al, byte ptr [eax + 0xf5]',
        },
    )
    paths = [
        (6007, 'Channel', 0x6181C0, 0x61822A, '51+277 ≠ 0', 0x618242, 51),
        (6007, 'VSLogic', 0xA6C920, 0xA6C97E, '51+277 ≠ 0', 0xA6C996, 51),
        (6007, 'VSLogic', 0xA6C920, 0xA6C97E, '51+277 = 0', 0xA6C9D1, 62),
        (9195, 'VSLobby', 0xA996D0, None, '直接', 0xA87E43, 62),
        (9181, 'Channel', 0x617AA0, 0x617B0A, '63+245 ≠ 0', 0x617B22, 63),
        (9181, 'Shared', 0x5FC330, 0x5FC39A, '63+245 ≠ 0', 0x5FC3B2, 63),
    ]
    lines = table('ID', '分派層', '分派呼叫', '條件', '到讀取器的呼叫', '讀取器', '工廠')
    for op, scope, fn, test, condition, via, k in paths:
        (r,) = [r for r in routes if r.op == op and r.scope == scope]
        require(r.fn == fn and r.arg == 1 and (c.fn_at(via) == fn if test else r.pc == via), f'{scope} {op}')
        calls(c, {READERS[k]: (via,)})
        if test:
            require(not reads(c, fn, 1), f'{fn:X}: forwarding')
        record(
            'channel-paths',
            op,
            scope,
            f'{r.pc:X}',
            f'{fn:X}',
            f'{test:X}' if test else None,
            condition,
            f'{via:X}',
            f'{READERS[k]:X}',
            k,
        )
        lines.append(row(op, scope, f'{r.pc:X}', condition, f'{via:X}', f'{READERS[k]:X}', k))
    return [
        '## 先找處理者，不按名稱合併',
        *lines,
        '',
        '`631060 / 6313D0` 透過 `6332F0` 設 51+277 為 1 / 0。`6321D0` 自己寫 1 的位置是 **+276**。Channel 的 6007 在前者為 0 時不繼續；VSLogic 卻還有工廠 62 的支線。62.v43 的 9195 也有同一讀取器。',
        '',
        '63 是另一個彈窗，`A7B560 / A7B8A0` 設 +245 為 1 / 0。表限 `receive.tsv` 能接到讀點的路徑。VSLogic 的 9181、9195 另列 UI62，不能多算一次讀取。`A8E242 → A7C1A0` 另有直呼，不替它補上未證明的分派。',
    ]


def layouts(c, record):
    calls(
        c,
        {
            0x633420: (0x632264,),
            0x6334B0: (0x632445,),
            0x633330: (0x63248F,),
            0x6324E0: (0x6324A1,),
            0xAB5210: (0xA99757,),
            0xAB56F0: (0xA99937,),
            0xAB30D0: (0xA99989,),
            0xA99DD0: (0xA9999B,),
            0xA7C9A0: (0xA7C1FE,),
            0xA7CA30: (0xA7C329,),
            0xA7CBB0: (0xA7C350,),
            0xA7BB40: (0xA7C38A,),
            0xA7C820: (0xA7C397,),
        },
    )
    instructions(
        c,
        {
            0x63225E: 'add ecx, 0xe4',
            0x632281: 'jge 0x632456',
            0x632434: 'lea eax, [ebp - 0x7c]',
            0x63366D: 'mov ecx, 0x15',
            0xA99751: 'add ecx, 0x484',
            0xA99926: 'lea edx, [ebp - 0x7c]',
            0xAB5DDD: 'mov ecx, 0x15',
            0xA7C1F8: 'add ecx, 0xc4',
            0xA7C31B: 'lea edx, [ebp - 0x64]',
            0xA7D02D: 'mov ecx, 0x10',
        },
    )
    witnesses(
        c,
        {
            371673: '633420',
            371705: 'Src + 4',
            371706: '6334B0',
            371715: '633330',
            371717: '6324E0',
            372292: 'a3, 84',
            876862: 'AB5210',
            876895: 'AB56F0',
            876902: 'AB30D0',
            876904: 'A99DD0',
            889763: 'a3, 84',
            863895: 'A7C9A0',
            863914: 'A7CA30',
            863917: 'A7CBB0',
            863924: 'A7BB40',
            863925: 'A7C820',
            864341: 'a3, 64',
        },
    )
    lines = table('工廠', '讀 VA', '起點', '寬', '本機列+', '使用')
    for layer, fn in READERS.items():
        head, body = SHAPE[layer]
        uses = VIS_USES if layer == 63 else USES
        sites = copies(c, fn, (4,) * head + body, range(head, head + len(body)))
        base = sites[head].offset
        offsets = [p.offset - base for p in sites[head:]]
        require(
            offsets == list(uses) and offsets[-1] + body[-1] == (64 if layer == 63 else 84),
            f'{layer} channel record',
        )
        starts = accumulate([p.width for p in sites], initial=0)
        for j, p in enumerate(sites):
            start = next(starts)
            d = p.offset - base if j >= head else None
            note = uses[d] if d is not None else '筆數 n' if j == head - 1 else '比頁籤'
            delta = sum(body) if d is not None else 0
            record(
                'channel-reads',
                layer,
                f'{fn:X}',
                j,
                f'{p.pc:X}',
                p.line,
                p.width,
                'i' if delta else 'head',
                start,
                delta,
                p.offset,
                d,
                note,
            )
            if layer != 62:
                lines.append(
                    row(
                        layer,
                        f'{p.pc:X}',
                        str(start) + (f'+{delta}i' if delta else ''),
                        p.width,
                        d if delta else '–',
                        note or '未定',
                    )
                )
        require(next(starts) == size(layer, 1), 'channel cursor')
    return [
        '## 78 B 放進 84 B；61 B 放進 64 B',
        '',
        '`channel-reads.tsv` 的 start、stride 從本次輸入起算。i 從 0 起。51 與 62 的 15 個複製點逐項同寬、EBP 暫存位置也相同，下面只展開 51、63。用途僅列能接到的讀點。',
        *lines,
        '',
        f'- 51、62：`8+78n` B，四筆 {size(51, 4)} B。**名稱後不跳 3 B**，下一欄從每列起點 +45 讀。表尾三個 DWORD 依序存列 +76、+68、+80。`633650 / AB5DC0` 各複製 21 個 DWORD 到節點資料。',
        '- 51+228、62+1156 都是**先清、逐筆插入**，有捲軸才更新筆數、呼 `C3F730`，再用 `633330 / AB30D0` 比首值。不同時只說這次沒經該支重畫，不能寫成忽略整份清單。',
        f'- 63：`4+61n` B，四筆 {size(63, 4)} B。列在 +196 串列，`A7D010` 複製 16 個 DWORD；另有排序。找到捲軸才接 `A7BB40`、`A7C820(1)`，沒有上述頁籤檢查。',
    ]


def order(c, record):
    calls(c, {0xA7D6E0: (0xA7CD7C, 0xA7CDC1, 0xA7CE55), 0xA7C180: (0xA7D796,), 0xA7D4D0: (0xA7D7D7,)})
    instructions(
        c,
        {
            0xA7C18D: 'mov edx, dword ptr [eax + 0x3c]',
            0xA7C192: 'cmp edx, dword ptr [ecx + 0x3c]',
            0xA7C195: 'setl al',
            0xA7BF2A: 'mov edx, dword ptr [ecx + 0x584]',
            0xA7BF61: 'cmp dword ptr [ecx + 0x1284], 0x40',
            0xA7BF7E: 'mov edx, dword ptr [ecx + 4]',
            0xA7BF89: 'cmp dword ptr [ebp - 0x2b0], -2',
        },
    )
    # Distinct keys: the predicate alone does not imply a tie rule across all sources.
    data = [(20, 3), (11, -2), (-2, 1), (30, 0)]
    lines = table('G+4740', 'G+1412', '顯示順序（列+4）', '呼 +36(0) 的列', '其中要求兩圖 1')
    for mode, current in ((64, 20), (64, -2), (0, 20)):
        order, hide, closed = [], [], []
        for pos, (source, (value, key)) in enumerate(sorted(enumerate(data), key=lambda r: r[1][1])):
            h, k = visual(mode, current, value)
            order.append(value)
            if h:
                hide.append(value)
            if k:
                closed.append(value)
            record('channel-order', source, value, key, pos, current, mode, int(h), k)
        lines.append(row(mode, current, csv(order), csv(hide) or '–', csv(closed) or '–'))
    return [
        '## 工廠 63 會重排',
        '',
        '`A7CBB0` 兩筆以上才做合併；`A7D6E0` L864519–864534 以 `A7C180` 比資料 +60，PE `A7C195 setl` 是有號小於。下表取互異鍵，輸入（列+4，列+60）為 (20,3)、(11,−2)、(−2,1)、(30,0)。',
        *lines,
        '',
        'L863819–863859：G+4740 等於 64 且列+4 等於 G+1412 才隱藏選鍵；其中 −2 不另要求 `closed1/2` 的索引 1。仍填名稱和條。`channel-order.tsv` 的 source 為來源列序，shown 為排序後序，皆 0 起。',
    ]


def panels(c, sc, record):
    instructions(
        c,
        {
            0x631509: 'cmp dword ptr [0x11b6874], 0',
            0x632A81: 'cmp dword ptr [0x11b6868], 0',
            0x632AC5: 'jl 0x632b1d',
            0x63257E: 'cmp ecx, dword ptr [eax + 0x110]',
            0x6325CA: 'mov dword ptr [edx + ecx*4 + 0xf0], 0',
            0x6327DC: 'cmp dword ptr [ebp - 8], 4',
            0x6327F3: 'mov dword ptr [edx + ecx*4 + 0xf0], eax',
            0x63287E: 'movzx ecx, byte ptr [eax + 0x42]',
            0x632884: 'je 0x6328b2',
            0x6328FF: 'add ecx, 4',
            0x632938: 'mov eax, dword ptr [edx + 0x3c]',
            0x63294C: 'mov ecx, dword ptr [eax + 0x38]',
            0x632A67: 'movzx eax, byte ptr [edx + 0x48]',
            0x632A6B: 'cmp eax, 1',
            0x632AC1: 'cmp dword ptr [ecx + 0x4c], 0',
            0x632B16: 'call 0xc407f0',
            0x631562: 'movzx eax, byte ptr [edx + 0x49]',
            0x631566: 'cmp eax, 1',
            0xA99E8D: 'call 0xa8c8f0',
            0xA99F0C: 'mov dword ptr [edx + ecx*4 + 0x490], eax',
            0xA99F97: 'movzx ecx, byte ptr [eax + 0x42]',
            0xA9A00E: 'add edx, 4',
            0xA9A04B: 'mov eax, dword ptr [edx + 0x38]',
            0xA9A037: 'mov edx, dword ptr [ecx + 0x3c]',
            0xA9A1BD: 'cmp dword ptr [eax + 0x4c], -1',
            0xA7BE7A: 'mov dword ptr [ecx + eax*4 + 0xd0], edx',
            0xA7C089: 'add eax, 0xc',
        },
    )
    lines = table('工廠', '載入 / 畫列', '頂層數', '指標起點', '選鍵 #', 'bar #', '名／級／人數 #')
    for k, path in PANELS.items():
        w = panel(sc, path)
        ptr = {51: 240, 62: 1168, 63: 208}[k]
        text = [w.get('textgroup_channel_' + x) for x in ('name', 'level', 'usernum')]
        require(
            all(len(t.targets) == 4 for t in text if t) and 'vartexgroup_mentor_channel' not in w,
            'channel texts',
        )
        labels = [t.index if t else None for t in text]
        closed = csv(v.index for name, v in w.items() if name.startswith('vartexgroup_channel_closed'))
        selects, bars = [], []
        for i in range(4):
            button = f'button_channel_list_select_{i + 1}'
            bar = f'bar_channel{i}'
            key = w[button]
            b = w[bar]
            arrow = w.get(f'button_arrow_right_{i + 1}')
            selects.append(key.index)
            bars.append(b.index)
            rect = dict(b.targets)['target/bar/rect']
            require(b.kind == 'horizontal' and rect.split()[2:] == ['120', '17'], 'channel bar')
            record(
                'channel-rows',
                k,
                path,
                f'{RENDER[k]:X}',
                i,
                ptr + 4 * i,
                button,
                key.index,
                dict(key.targets)['target/normal/rect'],
                *labels,
                bar,
                b.index,
                rect,
                arrow.index if arrow else None,
                closed,
            )
        lines.append(
            row(
                k,
                f'{LOADS[k]:X} / {RENDER[k]:X}',
                len(w),
                ptr,
                csv(selects),
                csv(bars),
                csv(x or '–' for x in labels),
            )
        )
    return [
        '## 每頁四格',
        '',
        '選鍵尾號從 1 起，bar 尾號從 0 起。`channel-rows.tsv` 以 source、子號回查 `ui-widgets.tsv`。座標來自 BML，不保證畫面最後可見。',
        *lines,
        '',
        '- 51 畫列前按 +272 略過節點，四格先清指標、文字、選鍵和條。列+66 非零才對選鍵給 +36、+32 各 1，否則 `closed` 用索引 1。兩邊仍可填名稱、`%d - %d` 和條。列+72 等於 1 的 `mentor` 圖組在本檔未見；`11B6874` 非零且列+73 等於 1 另有 `631500` 右箭頭支。徽章需 `11B6868` 非零及元件存在，負值隱藏，其他交 `C407F0`。',
        '- 62 的 `A99DD0` 也看 +66、填名、級、條及 closed。`A8C8F0(1)` 清四格另看 +1096 是否為 0；關閉列分支呼 +32(0)，不把它當成無條件重設 +36。63 則用列 +12 的名稱；`textgroup_channel_level` 有清空，不見同樣的等級回填。三個畫列函式未見以 `textgroup_channel_usernum` 填數字。',
    ]


def bars(c, record):
    instructions(
        c,
        {
            0x6329BA: 'fild dword ptr [ecx + 0x30]',
            0x6329CD: 'fidiv dword ptr [ecx + 0x34]',
            0x6329FD: 'fld dword ptr [0x1082d54]',
            0xA9A0DD: 'fild dword ptr [eax + 0x30]',
            0xA9A0F0: 'fidiv dword ptr [eax + 0x34]',
            0xA9A120: 'fld dword ptr [0x107cf10]',
            0xA7C0DC: 'fild dword ptr [ecx + 0x38]',
            0xA7C0EF: 'fidiv dword ptr [ecx + 8]',
            0xA7C11F: 'fld dword ptr [0x1082d54]',
            0xC4E7BD: 'fstp dword ptr [eax + 0xa4]',
            0xC4E92A: 'fcomp qword ptr [0x107ddb0]',
            0xC4E945: 'fcomp qword ptr [0x111e340]',
            0xC4E95A: 'fdiv qword ptr [0x107ddb0]',
            0xC4E963: 'fstp dword ptr [eax + 0xac]',
            0xC4E4E4: 'fmul dword ptr [eax + 0xac]',
            0xC4E500: 'fmul qword ptr [0x111e370]',
            0xC4E509: 'fmul dword ptr [ecx + 0xa4]',
        },
    )
    calls(
        c,
        {
            0xC4E490: (0xC4ED81,),
            0xC4E880: (0x6329F7, 0xA9A11A, 0xA7C119),
            0xC4E7B0: (0x632A0C, 0xA9A12F, 0xA7C12E),
            0xC4E920: (0x632A33, 0xA9A156, 0xA7C155),
        },
    )
    instructions(c, {pc: 'fmul qword ptr [0x107ddb0]' for pc in (0x632A17, 0xA9A13A, 0xA7C139)})
    require(
        [number(c, v) for v in (0x107DDB0, 0x111E340, 0x111E370)] == [100, 0, 10]
        and c.u32(0x10C13F4 + 48) == 0xC4ED70,
        'progress constants',
    )
    lines = table('工廠', '比值來源', '比例', '乘數 +164', '目標 +172', '代入寬 120，更新一次')
    for k in SHAPE:
        factor = number(c, 0x107CF10 if k == 62 else 0x1082D54, 'f')
        require(factor == (100 if k == 62 else 1000), 'bar factor')
        for a, b in [(0, 4), (1, 4), (1, 3), (3, 4), (4, 4), (5, 4)]:
            values = progress(a, b)
            step = one_step(values[-1], 120, factor, 1 / 64)
            record('channel-bars', k, a, b, *values, factor, 120, 1 / 64, step)
            if a == 3:
                lines.append(
                    row(k, '+56 ÷ +8' if k == 63 else '+48 ÷ +52', '3/4', int(factor), values[-1], step)
                )
    return [
        '## 1000 不是滿格人數',
        '',
        '三支都是有號整數載入、浮點相除，存一次 float，再乘 100。`C4E880(0)` 先設起點；`C4E7B0` 存乘數。`C4E920` 把百分比限制在 0…100 再除 100，存目標比例。只代入正分母。',
        *lines,
        '',
        '`C4ED70 → C4E490` L1085498–1085548 用「輸入步長 × 10 × 乘數」逼近目標，不走過頭。表假設水平分支、起點 0、長度取 bar/rect 的寬、步長取 1/64，並非實測動畫時間。`channel-bars.tsv` 另列 1/3、5/4 等例；不能由比例反推實際在線人數或可加入資格。',
    ]


def report(c, sc, routes, record, check):
    lines = [
        '# 頻道清單｜三種四格畫面',
        '',
        '[頻道與大廳](../lobby.md) · [兩個入口](lobby-entry.md) · [頁籤和捲軸](lobby-tabs.md) · [選鍵和回覆](lobby-choice.md)',
        '',
        '51 ChannelList、62 VSLobby 的配對區、63 VisualLobbyList 是三個不同的物件。以下 `51+277` 等寫法指該工廠物件上的 byte 位移，G 是共用物件。',
        '',
    ]
    for section in (
        routes_for(c, routes, record),
        layouts(c, record),
        panels(c, sc, record),
        order(c, record),
        bars(c, record),
    ):
        lines.extend([*section, ''])
    publish('lobby-channels.md', lines, check)
