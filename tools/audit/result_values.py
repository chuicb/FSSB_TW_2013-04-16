"""Display evidence for the grouped values, progress bars and four comparison rows on Result."""

import re

from client import BASE, instructions, require, row, table
from clocks import number
from result_cursor import LOCAL, PRIMARY
from results import display_group
from ui_calls import literal

TABLES = {
    'result-mypage': 'target group column tailOffset mainRead localRead resultOffset loadPC titleKey textLine title titleRect targetRect',
}
FAME = 'ui_result/ui_resultex_fame.bml'
ACQUISITION = (0, 7, 1, 2, 3, 4, 5, 6)


def gain_digits(value):
    """Indices requested by 7FBDD0, restricted to nonnegative examples."""
    require(value >= 0, 'negative gain example')
    result = [0] * 6
    started = False
    for i in range(5):
        digit = value // 10 ** (4 - i) % 10
        if digit and not started:
            result[i] = 11
            started = True
        if started:
            result[i + 1] = digit + 1
    return tuple(result)


def acquisition(values):
    """DWORDs in memory, but 7F58D0 consumes a signed short and special-cases −1."""
    require(len(values) == 10, 'acquisition group')

    def cell(x):
        short = (x + 32768) % 65536 - 32768
        return str(short) if short != -1 else ''

    return tuple(cell(values[i]) for i in (*ACQUISITION, 9))


def verify_groups(c):
    code = c.asm(0x7F5910)

    def displacements(first, last, op, pattern):
        return [
            int(m[1], 0)
            for pc, name, s in code
            if first <= pc <= last and name == op and (m := re.fullmatch(pattern, s))
        ]

    offsets = [224 + 4 * i for i in ACQUISITION]
    require(
        displacements(0x7F5E94, 0x7F606C, 'cmp', r'dword ptr \[\w+ \+ \w+ \+ (0x\w+)\], 0') == offsets,
        'acquisition tests',
    )
    require(
        displacements(0x7F6101, 0x7F6353, 'movzx', r'\w+, word ptr \[\w+ \+ \w+ \+ (0x\w+)\]')
        == offsets + [260],
        'acquisition text',
    )
    calls = [(op, s) for pc, op, s in code if 0x7F60F8 <= pc <= 0x7F6373]
    require(
        [s for op, s in calls if op == 'call']
        == ['0x7f58d0', '0xc41f80'] * 8 + ['0xc422e0', 'eax', '0x7f58d0', '0xc41f80']
        and sum(op == 'imul' and s.endswith(', 0x28') for op, s in calls) == 9,
        'acquisition stride',
    )
    instructions(
        c,
        {
            0x7F5E13: 'cmp dword ptr [ebp - 0x58], 3',
            0x7F5E17: 'jge 0x7f637d',
            0x7F58D9: 'movsx eax, word ptr [ebp + 0xc]',
            0x7F58EB: 'movsx ecx, word ptr [ebp + 0xc]',
            0x7F6353: 'movzx ecx, word ptr [eax + edx + 0x104]',
            0x7F6366: 'call 0x7f58d0',
            0x803437: 'call 0x8f4dc0',
            0x803578: 'cmp dword ptr [ebp - 0x38], 0xa',
            0x803582: 'cmp dword ptr [ebp - 0x38], 5',
            0x803591: 'cmp dword ptr [eax + edx + 0x198], 0',
            0x8035CF: 'sub eax, 1',
            0x8035E7: 'call 0xc407f0',
            0x8035FA: 'cmp dword ptr [ecx + eax + 0x2c4], 0',
            0x80363B: 'sub eax, 1',
            0x803653: 'call 0xc407f0',
            0x80367B: 'movsx ecx, word ptr [eax + 0x728]',
            0x8036A1: 'call 0xc440e0',
            0x8036A9: 'movsx eax, word ptr [edx + 0x72a]',
            0x8036CF: 'call 0xc440e0',
        },
    )


def verify_bars(c, sc):
    key = 'T_INFO_DATA_009'
    require(sc.strings.get(key) == [(251, '%d 分')], key)
    for fn in (0x7FBDD0, 0x7FC770, 0x7FCA60, 0x7FCC50):
        require(sum(op == 'push' and literal(c, s) == key for _, op, s in c.asm(fn)) == 1, f'Exp text {fn:X}')
    instructions(
        c,
        {
            0x7F2721: 'call 0x7fbdd0',
            0x7F33D5: 'call 0x7fbdd0',
            0x7F42C5: 'cmp dword ptr [eax + 0x6d4], 1',
            0x7F42FF: 'mov eax, dword ptr [edx + 0x654]',
            0x7F4305: 'mov dword ptr [ecx + 0x108c], eax',
            0x7F9AD9: 'mov edx, dword ptr [ecx + 0x108c]',
            0x7F9AE2: 'cmp dword ptr [ebp - 8], 0x2d',
            0x7F9FB9: 'fsub qword ptr [0x107e860]',
            0x7F9FBF: 'fdiv qword ptr [0x109eba0]',
            0x7FA000: 'fld1',
            0x7FA00B: 'fild dword ptr [ecx + 0x6c0]',
            0x7FA014: 'call 0xfe0cf0',
            0x7FA022: 'fild dword ptr [edx + 0x704]',
            0x7FA02B: 'call 0xfe0cf0',
            0x7FA039: 'mov ecx, dword ptr [eax + 0x6bc]',
            0x7FA048: 'cmp ecx, dword ptr [edx + 0x6c8]',
            0x7FA069: 'cmp ecx, dword ptr [edx + 0x6d0]',
            0x7FA193: 'call 0x7fbdd0',
            0x7FA1D2: 'call 0x7fbdd0',
            0x7FA50C: 'fsub qword ptr [0x107a898]',
            0x7FA512: 'fdiv qword ptr [0x109eba0]',
            0x7FA628: 'call 0x7fbdd0',
            0x7FBDEF: 'cmp dword ptr [eax + 0x630], 1',
            0x7FBDF8: 'cmp dword ptr [0x11b6890], 1',
            0x7FBE01: 'cmp dword ptr [0x11b6a90], 0',
            0x7FBE24: 'call 0x7fca60',
            0x7FBE4A: 'call 0x7fc770',
            0x7FBE86: 'cmp dword ptr [ebp - 0x64], 6',
            0x7FBEB2: 'cmp dword ptr [ebp - 0x68], 5',
            0x7FBF8C: 'mov eax, dword ptr [ebp + 0x10]',
            0x7FBF98: 'idiv ecx',
            0x7FBFAB: 'push 0xb',
            0x7FBFC8: 'add edx, 1',
            0x7FC005: 'cmp dword ptr [ebp - 0x78], 6',
            0x7FC031: 'cmp dword ptr [ebp - 0x7c], 5',
            0x7FC111: 'mov eax, dword ptr [ebp + 8]',
            0x7FC136: 'push 0xb',
            0x7FC156: 'add edx, 1',
            0x7FC181: 'mov ecx, dword ptr [ebp + 0xc]',
            0x7FC1CA: 'call 0xc440e0',
            0x7FC1F4: 'sub eax, dword ptr [ebp + 0x14]',
            0x7FC206: 'sub ecx, dword ptr [ebp + 0x14]',
            0x7FC20F: 'fidiv dword ptr [ebp - 0x17c]',
            0x7FC245: 'fstp dword ptr [ebp - 0x1c]',
            0x7FC264: 'fmul qword ptr [0x107ddb0]',
            0x7FC27D: 'call 0xc4e880',
            0x7FC29E: 'call 0xc4e920',
            0x7FA9C3: 'fild dword ptr [ecx + 0x6c0]',
            0x7FA9DA: 'fild dword ptr [edx + 0x704]',
            0x7FAC9D: 'cmp dword ptr [0x11b6a90], 0',
            0x7FACDE: 'call 0x7fca60',
            0x7FAD1D: 'call 0x7fc770',
            0x7FADC9: 'fild dword ptr [edx + 0x6e0]',
            0x7FAF65: 'mov edx, dword ptr [ecx + 0x6dc]',
            0x7FAF75: 'call 0x7fcc50',
            0x7FBA4F: 'mov eax, dword ptr [edx + 0x6ec]',
            0x7FBA5C: 'mov edx, dword ptr [ecx + 0x6f0]',
            0x7FBA83: 'call 0x7fcc50',
            0x7FC8C2: 'fdiv dword ptr [0x118410c]',
            0x7FC8CE: 'fsub dword ptr [0x118410c]',
            0x7FC8D4: 'fdiv dword ptr [0x1184108]',
            0x7FC9BA: 'call 0xc4e920',
            0x7FCA41: 'call 0xc4e920',
            0x7FCC26: 'call 0xc4e920',
            0x7FCE16: 'call 0xc4e920',
        },
    )
    require(number(c, 0x109EBA0) == 0.9500000476837158 and number(c, 0x107A898) == 2.5, 'Exp interpolation')
    return tuple(number(c, a, 'f') for a in (0x118410C, 0x1184108))


def text_field(sc, key):
    """Keep the physical line from the label index but do not lose spaces in the tabular value."""
    indexed = sc.strings.get(key, ())
    rows = [r for r in sc.txt['text.txt'] if r[0] == key]
    require(len(indexed) == len(rows) == 1 and len(rows[0]) == 2, f'unique two-column text: {key}')
    line, normalized = indexed[0]
    value = rows[0][1]
    require(value.strip() == normalized, f'text index disagreement: {key}')
    return line, value


def verify_text(c):
    # The second tab-separated field is copied from offset zero. In particular, 0x20
    # takes the ordinary single-byte append arm, not the delimiter arm.
    instructions(
        c,
        {
            0x9B9557: 'call 0x9bbda0',
            0x9B9577: 'mov edx, 1',
            0x9B957C: 'imul edx, edx, 0x1c',
            0x9B958B: 'mov eax, dword ptr [0x111ded4]',
            0x9B9591: 'push 0',
            0x9B95A0: 'call 0x424830',
            0x9BBE3C: 'cmp ecx, 0xa',
            0x9BBE4A: 'cmp eax, 9',
            0x9BBE4D: 'jne 0x9bbe7e',
            0x9BBE87: 'cmp ecx, 0xd',
            0x9BBE8A: 'je 0x9bbea6',
            0x9BBE9C: 'push 1',
            0x9BBEA1: 'call 0x62a000',
            0x62A062: 'cmp dword ptr [ebp + 8], 1',
            0x62A08A: 'mov byte ptr [ecx], dl',
            0x9B98FF: 'add ecx, 0x30f0',
            0x9B9930: 'call 0x424830',
            0x9B9978: 'add eax, 0x2ef0',
            0x9B997E: 'call 0xfe0da8',
        },
    )
    require(c.u32(0x111DED4) == 0xFFFFFFFF and 'a1[i] != 13' in c.lines[770877], 'text column copy')


def text_targets(node):
    """Check adjacent pairs in the selected Result textgroups, including zero-sized entries."""
    children = node.findall('target/child')
    require(node.tag == 'textgroup' and len(children) == 1, 'textgroup child')
    child = children[0]
    require(len(child) and [t.tag for t in child] == ['content', 'rect'] * (len(child) // 2), 'textgroup pairs')
    rects = [t.text or '' for t in child[1::2]]
    require(all(re.fullmatch(r'-?\d+( -?\d+){3}', r) for r in rects), 'textgroup rectangle')
    return rects


def verify_text_groups(c):
    require(literal(c, '0x10bf088') == 'textgroup' and literal(c, '0x1082ff0') == '%d %d %d %d', 'textgroup')
    require(
        c.pe.startswith('./target/child\0'.encode('utf-16le'), 0x10C0274 - BASE)
        and './target/child' in c.lines[1069677]
        and 'v192 / 2' in c.lines[1069702]
        and 'sub_C41C20(' in c.lines[1069778],
        'textgroup DOM path',
    )
    instructions(
        c,
        {
            0xC1DEE2: 'push 0x10bf088',
            0xC1DF48: 'call 0xc312f0',
            0xC1E9B5: 'push 0x10bf088',
            0xC1EA26: 'call 0xc312f0',
            0xC3236E: 'push 0x10c0274',
            0xC324AB: 'sar eax, 1',
            0xC32506: 'cmp eax, dword ptr [ebp - 0x354]',
            0xC3250C: 'jge 0xc32881',
            0xC32518: 'shl ecx, 1',
            0xC325E4: 'add eax, 1',
            0xC327F0: 'call 0xc3c460',
            0xC3C477: 'push 0x1082ff0',
            0xC3C488: 'cmp dword ptr [0x11fa7f4], 0',
            0xC3C496: 'add eax, dword ptr [0x11fa7f8]',
            0xC32877: 'call 0xc41c20',
            0xC3287C: 'jmp 0xc324f1',
            0xC41B88: 'mov dword ptr [eax + 0x284], 0',
            0xC41E67: 'call 0xc63d70',
            0xC41E72: 'cmp dword ptr [ebp - 0x1cc], 1',
            0xC41E79: 'jne 0xc41ea8',
            0xC41E93: 'mov eax, dword ptr [edx + 0x284]',
            0xC41E99: 'add eax, 1',
            0xC41EA2: 'mov dword ptr [ecx + 0x284], eax',
            0xC41F93: 'cmp dword ptr [ebp + 8], 0',
            0xC41F97: 'jl 0xc41fa7',
            0xC41F9C: 'mov ecx, dword ptr [eax + 0x284]',
            0xC41FA2: 'cmp ecx, dword ptr [ebp + 8]',
            0xC41FA5: 'jg 0xc41fab',
            0xC41FA7: 'xor eax, eax',
            0xC41FA9: 'jmp 0xc42004',
            0xC41FD8: 'call 0xc63f20',
            0xC41FED: 'call 0xc440e0',
        },
    )


def fame_labels(c, sc, layouts):
    """Follow the eight PE switch destinations and the default, not the order of string addresses."""
    require(
        [(r.pc, r.width, r.offset) for r in layouts[PRIMARY][0] if r.base == 'Result' and r.offset == 1784]
        == [(0x801264, 4, 1784)],
        'Fame title source',
    )
    instructions(
        c,
        {
            0x802227: 'mov dword ptr [eax + 0x734], 0',
            0x7FA90C: 'fcomp qword ptr [0x107a898]',
            0x7FA917: 'jp 0x7fafba',
            0x7FAFC6: 'fcomp qword ptr [0x107a3b8]',
            0x7FAFD1: 'jp 0x7fba88',
            0x7FB4FC: 'cmp dword ptr [0x11b6a90], 0',
            0x7FB503: 'je 0x7fba88',
            0x7FB50F: 'cmp dword ptr [ecx + 0x6f4], 0',
            0x7FB516: 'je 0x7fba88',
            0x7FB5F3: 'cmp dword ptr [edx + 0x734], 0',
            0x7FB5FA: 'jne 0x7fb95b',
            0x7FB606: 'mov dword ptr [eax + 0x734], 1',
            0x7FB637: 'mov edx, dword ptr [ecx + 0x6f8]',
            0x7FB649: 'sub eax, 1',
            0x7FB652: 'cmp dword ptr [ebp - 0x22f8], 7',
            0x7FB659: 'ja 0x7fb876',
            0x7FB665: 'jmp dword ptr [ecx*4 + 0x7fbaa4]',
            0x7FB8B3: 'mov edx, dword ptr [ebp - 0x2088]',
            0x7FB8B9: 'push edx',
            0x7FB8C5: 'push 0x109eba8',
            0x7FB8CA: 'call 0x42ff80',
            0x7FB8DA: 'call 0x9b9890',
            0x7FB8F3: 'call 0xb333c0',
            0x7FB910: 'call 0x5e9920',
        },
    )
    require(number(c, 0x107A3B8) == 5 and literal(c, '0x109eba8') == 'T_MSG_FAMEUP', 'Fame notice')
    line, text = text_field(sc, 'T_MSG_FAMEUP')
    require(line == 3261 and text.count('%s') == 1, 'Fame format')
    code = c.asm(0x7FA6B0)
    pos = {pc: i for i, (pc, _, _) in enumerate(code)}
    labels = table('Q+1784', '分支 VA', '取鍵呼叫', 'C 行', '鍵', 'Text.txt 行', '值（␠ 表空格）')
    for i in range(9):
        default = i == 8
        addr = 0x7FB876 if default else c.u32(0x7FBAA4 + 4 * i)
        block = code[pos[addr] : pos[0x7FB8B3]]
        if not default:
            end = next(j for j, (_, op, _) in enumerate(block) if op.startswith('j'))
            require(block[end][1:] == ('jmp', '0x7fb8b3'), 'Fame merge')
            block = block[:end]
        calls = [j for j, (_, op, _) in enumerate(block) if op == 'call']
        require([block[j][2] for j in calls] == ['0x42ff80', '0x9b9890', '0x4459c0'], 'Fame lookup')
        require(block[calls[-1] - 1][1:] == ('lea', 'ecx, [ebp - 0x2088]'), 'Fame string destination')
        _, op, arg = block[calls[0] - 1]
        key = literal(c, arg)
        source = 569379 + 6 * i
        require(
            op == 'push' and key == f'T_INFO_DATA_{529 + i % 8}' and f'"{key}"' in c.lines[source], 'Fame ID'
        )
        n, label = text_field(sc, key)
        require(n == 743 + i % 8 and label == label.strip() + ' ', 'Fame trailing space')
        labels.append(
            row(
                '其他' if default else i + 1,
                f'{addr:X}',
                f'{block[calls[0]][0]:X}',
                source,
                key,
                n,
                label.replace(' ', '␠'),
            )
        )
    return [
        '',
        '### 牌名與提示',
        '',
        '主線 B 非零才有的第二個 DWORD（`801264 → Q+1784`）另有文字用途。Ex 更新 L569345–569437 在累加量 2.5 至未滿 5 的分支查 `11B6A90` 和 Q+1780 都非零；Q+1844 為 0 才設 1、選字。它不是離開旗 Q+1820。',
        '',
        '先減 1，再做無號比較。`7FB665` 取八項跳表；例如 1 選第一項，0 則落在表外，兩者同名。八個值末尾各有一個 ASCII 空格。下表和比較表以 `␠` 標出 0x20，不是檔案裡的符號。',
        *labels,
        '',
        f'`7FB8CA` 取 `T_MSG_FAMEUP`（Text.txt L{line}「{text}」），7FB8F3 格式化，再 7FB910 交 5E9920。這是客戶端提示，不是增加技能點數的交易紀錄。',
    ]


def comparison(row_index, value, formats):
    require(0 <= row_index < 4 and -32768 <= value < 32768, 'comparison example')
    basic, positive, zero = formats
    if row_index == 0 or value < 0:
        return basic % value
    return positive % value if value else zero


def mypage(c, sc, layouts, record):
    """Cross the common tail's stride with the display's separate index/5 and index%5."""
    instructions(
        c,
        {
            0x802989: 'call 0x803ca0',
            0x803E69: 'push 0',
            0x803E71: 'call 0x804570',
            0x8046D9: 'mov dword ptr [ebp - 0x54], 0xffffc117',
            0x804709: 'mov dword ptr [ebp - 0x50], 0x14',
            0x804732: 'mov ecx, 5',
            0x804737: 'idiv ecx',
            0x804740: 'mov ecx, 5',
            0x804745: 'idiv ecx',
            0x804786: 'jmp dword ptr [eax*4 + 0x80499c]',
            0x804808: 'cmp dword ptr [ebp - 0x58], 5',
            0x80480C: 'jge 0x804859',
            0x80480E: 'mov dword ptr [ebp - 0x28], 0xff3a2304',
            0x80484C: 'call 0xfe0cb2',
            0x804859: 'cmp dword ptr [ebp - 0x60], 0',
            0x80485D: 'jge 0x8048aa',
            0x80485F: 'mov dword ptr [ebp - 0x28], 0xff003acc',
            0x80489D: 'call 0xfe0cb2',
            0x8048AA: 'cmp dword ptr [ebp - 0x60], 0',
            0x8048AE: 'jle 0x8048f8',
            0x8048B0: 'mov dword ptr [ebp - 0x28], 0xffe10b0b',
            0x8048EE: 'call 0xfe0cb2',
            0x8048F8: 'mov dword ptr [ebp - 0x28], 0xff3a2304',
            0x804932: 'call 0xfe0cb2',
            0x80493D: 'cmp eax, dword ptr [ebp - 0x5c]',
            0x804940: 'jne 0x804948',
            0x804942: 'mov ecx, dword ptr [ebp - 0x54]',
            0x804945: 'mov dword ptr [ebp - 0x28], ecx',
            0x804953: 'call 0xc41f80',
            0x804963: 'call 0xc422e0',
            0x80496A: 'call 0xc44310',
            0xC4431D: 'mov dword ptr [eax + 0x23c], ecx',
        },
    )
    title, grid = sc.interfaces[FAME][12:14]
    require(
        title.findtext('id') == 'textgroup_mypage_title' and grid.findtext('id') == 'textgroup_mypage_record',
        'Fame comparison DOM',
    )
    labels, cells = text_targets(title), text_targets(grid)
    require(len(labels) == 4 and len(cells) == 20, 'Fame comparison targets')
    keys = [f'T_MSG_RESULTEX_DATA_{i:03d}' for i in range(1, 8)]
    texts = []
    for j, key in enumerate(keys):
        line, value = text_field(sc, key)
        require(line == 3505 + j, key)
        texts.append(value)
    formats = texts[4:]
    require(formats == ['%d', ' +%d', ' -'], 'comparison formats')
    for fn, want in ((0x803CA0, keys[:4]), (0x804570, [keys[4], *keys[4:]])):
        hits = [literal(c, s) for _, op, s in c.asm(fn) if op == 'push' and literal(c, s) in keys]
        require(hits == want, f'Result comparison labels {fn:X}')
    lines = table(
        '組', '台版文案及 Text.txt 行', '共用尾 B', 'Q+，5 個 word', '定義的 Y', '−3、0、3（␠ 表空格）'
    )
    for j in range(20):
        group, col = divmod(j, 5)
        offset = 994 + 60 * group + 2 * col
        addr = c.u32(0x80499C + 4 * col)
        instructions(
            c,
            {
                addr + 3: 'imul ecx, ecx, 0x3c',
                addr + 12: f'movsx eax, word ptr [edx + ecx + {994 + 2 * col:#x}]',
            },
        )
        pcs = []
        for fn in (PRIMARY, LOCAL):
            w = layouts[fn][0][-5 + col]
            require(
                w.width == 2 and w.base == 'Result' and w.offset + w.stride * group == offset,
                'tail vs comparison',
            )
            pcs.append(f'{w.pc:X}')
        y = 270 + 34 * group
        require(
            labels[group] == f'115 {y} 127 12' and cells[j] == f'{242 + col * 44} {y} 44 12',
            'comparison columns and rows',
        )
        start = 10 + 2 * j
        record(
            'result-mypage',
            j,
            group,
            col,
            start,
            *pcs,
            offset,
            f'{addr + 12:X}',
            keys[group],
            3505 + group,
            texts[group],
            labels[group],
            cells[j],
        )
        if col == 0:
            example = '、'.join(comparison(group, v, formats) for v in (-3, 0, 3))
            lines.append(
                row(
                    group,
                    f'{texts[group]} / {3505 + group}',
                    f'{start}–{start + 9}',
                    f'{offset}…{offset + 8}',
                    y,
                    example.replace(' ', '␠'),
                )
            )
    return lines


def summary(c, sc, layouts, record):
    verify_text(c)
    verify_text_groups(c)
    x, y = verify_bars(c, sc)
    verify_groups(c)
    example = display_group(75, (10, 0, 0, 0, 10, 0, 0, 10), 3)
    return [
        '',
        '## 數字、條和總值是不同輸出',
        '',
        '以下引用 [Result 讀取與三組總值](result-layouts.md)。用 `Q+` 表 byte 位移。v50 取用的值還可能受其他命令改寫。',
        '',
        '- 一般 `7FBDD0` 依序接點數、顯示中的 Exp、Exp 增量、下界、上界。L565502 / 565867 初始化為 `0, Cur, 0, Min, Max`。`7F9A60` 的一支在約 1.05 後以 `(Q+1816 − 1.05) / 0.95`（上限 1）分別乘 Q+1728、+1796 再轉整數。**第二組總值**給 Exp 增量、**第一組**給點數；Exp 顯示值是 Cur 加當下增量。',
        '- 不要把它當唯一線性算式。L568915–569067 還分 2.5／5.0、共用 +4236 與 45、Q+1736／1740／1744 等。另有跨界時切圖、改上下界和重新取比例的路徑。讀取時 A 非零才有附加欄；一般顯示的 L566252–566255 卻是 A **等於 1** 才將 Q+1620 抄到共用物件 +4236。',
        f'- `vartexgroup_exp` 取增量，`vartexgroup_point` 取點數。兩者先清六格，再看五個數位，第一個非零前放索引 11，數位以值 + 1 選圖。例增量 99 的六個索引是 `{",".join(map(str, gain_digits(99)))}`，不是 `text_exp` 印出的累計值。',
        '- `text_exp` 取 `T_INFO_DATA_009`（Text.txt L251 `%d 分`），顯示值負的先當 0。`progressbar_exp` 的一般臂 L569873–569888 計算 `(顯示值 − 下界)/(上界 − 下界)`，負比率按 0，乘 100 交 C4E880 / C4E920。只解釋上下界遞增的正常例，不推定元件最後如何裁切。',
        f'- Ex 非 Fame `7FC770` 是 **兩條 Exp**，不是第二條就代表 Fame。比率 r 先按 0 托底，用 PE 資料的 x≈{x:.6f}、y≈{y:.6f}；第一條取 r/x，正才顯示、最高 1；第二條取 (r−x)/y，正才顯示。這是記憶體初值，不假定永遠不改。',
        '- Ex Fame 則用 `7FCA60` 與 `7FCC50` 分別更新 Exp 和 Fame，文字都用同一個鍵。`7FA6B0` L569447–569459、569553–569569 的 Fame 以 Q+1756 為起點，加上從 +1760 依比例取的量，界值可用 +1764／1768 或附加段的 +1776／1772。各條正比率才顯示、送入前上限為 1 再乘 100。',
        '',
        '### Fame 另有明細、總值和圖示',
        '',
        'L567258–567361 `7F5910` 有三組，每組 8 格。`textgroup_acquisition_value` 取暫存槽 **0、7、1、2、3、4、5、6**，`textgroup_totalrecord` 取槽 9。**槽 8 算進總值，卻不是這八個獨立顯示值之一。** `7F6101–6373` 只取低 word，7F58D0 再按有號短值格式化，−1 特判為空。',
        '',
        f'例取前篇的基值 75、直入 3：八格是 `{"、".join(acquisition(example)[:8])}`，總值是 **{acquisition(example)[8]}**。這是上游暫存沒再清除時的算例，跟帳戶實得無關。',
        '',
        '`8021A0` 的 Fame 臂另存 Q+208、212、216 三個控制項指標。`8033D0` L572315–572375 有隱藏清空臂。另一臂把每人主線多出的最後 4 B（列內 +56）對到 `vartexgroup_groupbattle_buff_icon`：前五個位置看主方、後五個看客方，正數才取值減 1。`text_groupbattle_point`、`text_groupbattle_resultbonus` 取的卻是**共用尾前五個 word 的第 4、5 個**，即 Q+1832、1834。',
        *fame_labels(c, sc, layouts),
        '',
        '### 共用尾最後 40 B：四列，不是四個玩家的姓名',
        '',
        '兩支讀取器都有這段，只有在有相應控制項時才能按下表解讀。Fame 載入呼叫 `803CA0`，L572606–572632 依序把 `T_MSG_RESULTEX_DATA_001…004` 放入 `textgroup_mypage_title`，再 `803E71 → 804570(0)`。L572914–573002 取 `textgroup_mypage_record`。以共用 50 B 的起點當位移 0。',
        *mypage(c, sc, layouts, record),
        '',
        '格 j 的來源是 Q+994 + 60×⌊j/5⌋ + 2×(j%5)，輸入每格卻只前進 2 B。`result-mypage.tsv` 把兩支的實體讀點接到 #12、13 中逐一核對的 `titleRect / targetRect`。列內各格 X 從 242 起、步長 44。這是定義座標，不是實測像素。',
        '',
        '- **字串。** 第 0 列用 `%d`，其餘負值用 `%d`、正值用 `␠+%d`、零用 `␠-`（Text.txt L3509–3511）。共用索引去掉首尾空白，所以這裡按鍵回查未裁切的第二欄。`9B9557 → 9BBDA0` L770869–770884 以 Tab 分欄，0x20 走 `9BBEA1 → 62A000` 逐 byte 加入，查值 `9B9890` 有整串複製。這些是格式化輸入與算例，不保證最後字距。',
        '- **色值。** `80480E…80496A` 第 0 列和比較列的零值用 `FF3A2304`，比較列負、正值分別用 `FF003ACC`、`FFE10B0B`。列號等於選取值時，另以 `FFFFC117` 覆寫色值交 `C44310`（文字物件 +572），不改上述格式。',
    ]
