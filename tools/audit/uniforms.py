"""Separate the normal-object logo/number path from the three whole-texture skin passes."""

import re
from collections import defaultdict
from typing import NamedTuple

from channels import csv
from client import instructions, publish, require, row, table
from layers import size
from wardrobe import pushes
from wire import push_args

TABLES = {
    'uniform-calls': 'function call ClineCandidates logoLoad sideLoad style numberLoad',
    'uniform-digits': 'digit xArm yArm x y w h',
    'uniform-tests': 'channel role side style number logoStage second request inPack selected size digits srcXY destXY',
}
LOGO = 'ui_club/clublogo.png'
BLANK = 'ui_totalicon/null.png'


class Digit(NamedTuple):
    value: int
    x: int
    y: int
    target: int


def digit(n, target):
    # Outside 0..9 each switch has an explicit zero arm, not integer wrapping.
    code = n if 0 <= n <= 9 else 0
    return Digit(n, 60 * (code % 4), 84 * (code // 4), target)


def positions(number):
    require(0 <= number < 2**31, 'back number example')
    tens, units = divmod(number, 10)
    if not tens:
        return (digit(number, 283),)
    return digit(tens, 255), digit(units, 311)


class Overlay(NamedTuple):
    logo: bool
    branch: str
    request: str = ''
    selected: str = ''
    tiles: tuple[Digit, ...] = ()


def overlay(channel, role, side, style, number, images):
    """906AE0 with the caller's first texture already supplied. Membership substitutes for a successful lookup."""
    require(role in (0, 2, 3, 4), 'object role')
    if role or not (channel & 4):
        return Overlay(False, '合成型' if role else '略過')
    if style <= 0:
        return Overlay(True, '只加首圖')
    if number < 0:
        return Overlay(True, '再取隊徽', LOGO, LOGO)
    if side not in (0, 1):
        return Overlay(True, '字母未定')
    key = f'res/unf_bknum_{"ba"[side]}{style:02d}.png'
    if key not in images:
        return Overlay(True, '空圖', key, BLANK)
    return Overlay(True, '取格', key, key, positions(number))


def verify(c):
    require(c.xrefs({0x906620})[0x906620] == [0x90768D], 'back number helper')
    require(
        c.xrefs({0x906AE0})[0x906AE0] == [0x90CAF0, 0x90D31E, 0x97DF32, 0x9895F7, 0xA13286],
        'uniform entry points',
    )
    pushes(
        c,
        {
            0x814D48: 'iUniformNum : %d\n',
            0x814DDA: 'iClubLogo : %d\n',
            0x5B7E20: 'ui_club',
            0x5B7E44: 'clublogo.png',
            0x90668E: 'ui_club',
            0x9066B2: 'clublogo.png',
            0x906782: 'b',
            0x90679E: 'a',
            0x9067BD: 'unf_bknum_%s%02d.png',
            0x9067FE: 'res',
            0x9068CB: 'ui_totalicon',
            0x9068EF: 'null.png',
        },
    )
    instructions(
        c,
        {
            0x814D41: 'mov ecx, dword ptr [eax + 0x394]',
            0x814DD6: 'mov eax, dword ptr [edx + 0x30]',
            0x8148CB: 'cmp dword ptr [edx + 0x30], 0',
            0x8148CF: 'jle 0x814efd',
            0x8148DC: 'push 2',
            0x8148FF: 'call 0x5b7cd0',
            0x81490A: 'cmp dword ptr [ebp - 0x600], 0',
            0x814911: 'jne 0x81495d',
            0x814916: 'mov dword ptr [ecx + 0x30], 0xffffffff',
            0x814953: 'call 0x90cc30',
            0x814960: 'cmp dword ptr [eax + 0x394], 0',
            0x814967: 'jl 0x814a0f',
            0x5B7DE9: 'cmp dword ptr [ebp + 8], 2',
            0x5B7EA4: 'call 0xb895f0',
            0x5B819E: 'call 0xb895f0',
            0x90CAD4: 'cmp dword ptr [ebp + 0xc], 0',
            0x90CAD8: 'je 0x90cb0c',
            0x90CB12: 'call 0x905660',
            0x90D308: 'mov edx, dword ptr [ebp + 0x24]',
            0x90D30C: 'mov eax, dword ptr [ebp + 0x20]',
            0x90D310: 'mov ecx, dword ptr [ebp + 0x1c]',
            0x90D314: 'mov edx, dword ptr [ebp + 0x18]',
            0x97DECC: 'mov dword ptr [edx + 0x30], 0',
            0x97DED6: 'cmp dword ptr [eax + 0x30], 0',
            0x97DEDA: 'jg 0x97deec',
            0x989582: 'cmp dword ptr [eax + 0x1284], 0x80',
            0x98958C: 'je 0x989598',
            0x989591: 'mov dword ptr [ecx + 0x30], 0',
            0x98959B: 'cmp dword ptr [edx + 0x30], 0',
            0xA1322A: 'cmp dword ptr [edx + 0x30], 0',
            0xA13266: 'mov edx, dword ptr [ecx + 0x394]',
            0xA1326D: 'push 1',
            0xA13272: 'mov ecx, dword ptr [eax + 0x10]',
            0x907150: 'mov eax, dword ptr [edx + eax + 0x10]',
            0x907154: 'and eax, 4',
            0x907157: 'je 0x907a0d',
            0x907302: 'push 0x4a',
            0x907304: 'push 0x2c',
            0x907306: 'mov eax, dword ptr [ebp + 8]',
            0x907317: 'call 0xb70e10',
            0x9074C7: 'cmp dword ptr [ebp + 0x10], 0',
            0x9074CB: 'jle 0x90784f',
            0x90766D: 'mov edx, dword ptr [ebp + 0x14]',
            0x907671: 'mov eax, dword ptr [ebp + 0x10]',
            0x907675: 'mov ecx, dword ptr [ebp + 0xc]',
            0x90768D: 'call 0x906620',
            0x906651: 'cmp dword ptr [ebp + 0x14], 0',
            0x906655: 'jle 0x906661',
            0x906657: 'cmp dword ptr [ebp + 0x18], 0',
            0x90665B: 'jge 0x906753',
            0x906713: 'call 0xb895f0',
            0x906737: 'call 0xb70e10',
            0x90677C: 'cmp dword ptr [ebp + 0x10], 0',
            0x906780: 'jne 0x906798',
            0x906798: 'cmp dword ptr [ebp + 0x10], 1',
            0x90679C: 'jne 0x9067b2',
            0x906885: 'call 0xb895f0',
            0x906898: 'jne 0x906990',
            0x906950: 'call 0xb895f0',
            0x906974: 'call 0xb70e10',
            0x906994: 'mov ecx, 0xa',
            0x906999: 'idiv ecx',
            0x90699D: 'jle 0x906a72',
            0x9069CF: 'idiv ecx',
            0x9069D1: 'push eax',
            0x9069E7: 'idiv ecx',
            0x9069E9: 'push eax',
            0x906A1D: 'idiv ecx',
            0x906A1F: 'push edx',
            0x906A35: 'idiv ecx',
            0x906A37: 'push edx',
            0x90650F: 'cmp dword ptr [ebp - 8], 9',
            0x906513: 'ja 0x90655c',
            0x906518: 'jmp dword ptr [ecx*4 + 0x906564]',
            0x90655C: 'xor eax, eax',
            0x90659F: 'cmp dword ptr [ebp - 8], 9',
            0x9065A3: 'ja 0x9065e9',
            0x9065A8: 'jmp dword ptr [ecx*4 + 0x9065f4]',
            0x9065E9: 'xor eax, eax',
            0xB718B3: 'cmp ecx, dword ptr [ebp + 0x24]',
            0xB718D1: 'cmp eax, dword ptr [ebp + 0x20]',
            0xB718DA: 'mov ecx, dword ptr [ebp + 0x10]',
            0xB718E0: 'mov edx, dword ptr [ebp + 0x14]',
            0xB718F5: 'mov ecx, dword ptr [ebp + 0x18]',
            0xB718FB: 'mov edx, dword ptr [ebp + 0x1c]',
            0xB71913: 'and edx, 0xff000000',
            0xB71315: 'cmp dword ptr [ebp - 4], 2',
            0xB713BF: 'movzx edx, word ptr [ecx + eax*2]',
            0xB713C3: 'and edx, 0xff000000',
            0xB713C9: 'je 0xb715b4',
            0xB715C0: 'mov dx, word ptr [esi + edx*2]',
            0xB715C4: 'mov word ptr [ecx + eax*2], dx',
            0xB71B45: 'cmp dword ptr [ebp - 4], 2',
            0xB71BE5: 'movzx edx, word ptr [ecx + eax*2]',
            0xB71BE9: 'and edx, 0xff000000',
            0xB71BEF: 'je 0xb71dda',
            0xB71DE6: 'mov dx, word ptr [esi + edx*2]',
            0xB71DEA: 'mov word ptr [ecx + eax*2], dx',
        },
    )
    for start, y, x, end, to in [
        (0x9069C2, 0x9069D8, 0x9069F0, 0x906A0B, 255),
        (0x906A10, 0x906A26, 0x906A3E, 0x906A59, 311),
        (0x906A72, 0x906A80, 0x906A90, 0x906AA8, 283),
    ]:
        instructions(
            c,
            {
                start: 'push 0x54',
                start + 2: 'push 0x3c',
                y: 'call 0x906590',
                x: 'call 0x906500',
                x + 6: 'push 0x53',
                x + 8: f'push {to:#x}',
                end: 'call 0xb71640',
            },
        )


def operand(code, i):
    _, op, arg = code[i]
    require(op == 'push', 'uniform push')
    if arg in ('0', '1'):
        return arg
    name, src = code[i - 1][2].split(', ')
    require(
        code[i - 1][1] == 'mov' and name == arg and src.startswith('dword ptr ['),
        'uniform argument',
    )
    return src[11:-1]


def call_rows(c, record):
    calls = defaultdict(list)
    points = defaultdict(list)
    for pc in c.xrefs({0x90D0A0})[0x90D0A0]:
        f = c.fn_at(pc)
        code = c.asm(f)
        i = code.index((pc, 'call', '0x90d0a0'))
        args = push_args(code, i, 8)
        first = [j for j in range(i - 1, i - 40, -1) if code[j][1] == 'push'][:8]
        require(
            len(args) == 8
            and args[6] in ('0', '1')
            and not any(z[1].startswith('j') for z in code[first[-1] : i]),
            'uniform call shape',
        )
        style = int(args[6])
        fields = tuple(operand(code, j) for j in first[4:])
        _, side, _, number = fields
        if not style:
            require((side, number) == ('0', '0'), f'{pc:X}: no number')
        elif f == 0x7ED240:
            require((side, number) == ('ebp - 0x424', 'ebp - 0xa0'), 'replay locals')
        else:
            require(side.endswith('+ 0x10') and number.endswith('+ 0x394'), f'{pc:X}: member offsets')
        calls[f, style].append((pc, fields))
    for f in sorted({fn for fn, _ in calls}):
        for i in range(c.line[f], c.stops[f]):
            if 'sub_90D0A0(' not in c.lines[i]:
                continue
            statement = ' '.join(s.strip() for s in c.lines[i : i + 10]).split('sub_90D0A0(')[1].split(');')[0]
            fields = statement.split(', ')
            require(len(fields) == 9 and fields[7] in ('0', '1'), f'L{i}: uniform call')
            points[f, int(fields[7])].append(i)
    require(sum(map(len, calls.values())) == 20 and calls.keys() == points.keys(), '90D0A0 call sets')
    for (fn, style), lst in sorted(calls.items()):
        candidates = points[fn, style]
        require(len(candidates) == len(lst), 'uniform call counts')
        for pc, values in lst:
            record('uniform-calls', f'{fn:X}', f'{pc:X}', csv(candidates), *values)
        yield row(f'{fn:X}', style, csv(f'{pc:X}' for pc, _ in lst), csv(candidates))


def digits(c, record):
    result = []
    for n in range(10):
        a, b = (c.u32(t + n * 4) for t in (0x906564, 0x9065F4))
        d = digit(n, 283)
        instructions(c, {pc: f'mov eax, {v:#x}' if v else 'xor eax, eax' for pc, v in ((a, d.x), (b, d.y))})
        record('uniform-digits', n, f'{a:X}', f'{b:X}', d.x, d.y, 60, 84)
        result.append(row(n, f'{a:X}', f'{b:X}', d.x, d.y))
    return result


def examples(sc, record):
    rows = []
    samples = [(4, 0, side, 1, k) for side in (0, 1) for k in range(100)]
    samples.extend(
        [
            (4, 0, 1, 1, 100),
            (12, 0, 0, 1, 123),
            (4, 0, 0, 2, 5),
            (5, 0, 1, 1, -1),
            (4, 0, 0, 0, 7),
            (4, 0, 2, 1, 7),
            (4, 3, 1, 1, 7),
            (8, 0, 1, 1, 7),
        ]
    )
    for ch, role, side, style, n in samples:
        a = overlay(ch, role, side, style, n, sc.images)
        sizes = size(sc.images.get(a.selected))
        nums = csv(d.value for d in a.tiles)
        src = ';'.join(f'{d.x},{d.y}' for d in a.tiles)
        dst = ';'.join(f'{d.target},83' for d in a.tiles)
        hit = int(a.request in sc.images) if a.request else None
        if a.tiles:
            w, h = sc.images[a.selected]
            require(all(d.x + 60 <= w and d.y + 84 <= h for d in a.tiles), 'tile vs nominal PNG size')
        record(
            'uniform-tests',
            ch,
            role,
            side,
            style,
            n,
            int(a.logo),
            a.branch,
            a.request,
            hit,
            a.selected,
            sizes if a.selected else '',
            nums,
            src,
            dst,
        )
        if n in (0, 7, 10, 23, 99) or (ch, role, style) != (4, 0, 1) or n not in range(100):
            rows.append(
                row(f'{ch}/{role}', f'{side}/{style}', n, a.branch, a.selected or '—', src or '—', dst or '—')
            )
    return rows


def report(c, sc, record, check):
    verify(c)
    atlases = sorted(x for x in sc.images if re.fullmatch(r'res/unf_bknum_[ab]\d+\.png', x))
    require(
        atlases == ['res/unf_bknum_a01.png', 'res/unf_bknum_b01.png'] and {LOGO, BLANK} <= sc.images.keys(),
        'uniform sheets',
    )
    out = [
        '# 圖案與背號：另一個更新入口',
        '',
        '[判讀](../appearance.md) · [外觀清單](wear-lists.md) · [重建](costumes.md) · [模型與合成](layers.md)',
        '',
        '## Room 何時走另一支？',
        '',
        'L579547–579686／`8148CB` 起。這是 m[180] 已有角色的分支。以一筆 Room 名單列 m 為基底，`814D41/48`、`814DD6/DA` 的格式字串分別稱 **+916 為 iUniformNum，+48 為 iClubLogo**。不是 `+904` 的 iClubNum，也不是上次角色物件的偏移。',
        '',
        '1. +48 不大於 0 走 `90CC30`。大於 0 以 kind 2 問 `5B7CD0`，回空會把 +48 寫 −1、改走 `814953 → 90CC30`。`5B7CD0` L310979–311079 的 kind 2 有散檔查找和 `ui_club/clublogo.png` 分支，不知道執行時取到哪張。',
        '2. 非空才看 +916。負值：`814E98` 末三參數給 `0,0,0`；非負：`8149AC` 給 `+16,1,+916`，不是把背號 0 當沒號。兩支都用 `90D0A0`，分別還有條件式的第二個接收者。`90D308–31E` 將末四參數（首圖、分支值、款、號）傳給 `906AE0`。',
        '',
        '以款（a8）分組核對 `90D0A0` 的直接呼叫，C 的 else 排法不同，同組行是候選集，不依序配對。`uniform-calls.tsv` 中的 Load 是 push 前一條 mov 的取值式或立即數，沒有宣稱這些都會執行；例 L861968–861999 尚有重試。',
        *table('函式', '款', '呼叫 VA', 'C 起行候選'),
        *call_rows(c, record),
        '',
        '**直接到 `906AE0` 的五點**：`90CAF0` 在 `90C710` 的 a3 非零臂，`90D31E` 如上。另三點均有 +48 正值測試，但 `97DECC` 先清零才有 `97DF32` 那段；`989582` 測另一物件 +4740 是否等於 128，不等先清 +48 才測（`9895F7`）。`A1322A` 這段測完可到 `A13286`，依序傳 `5B7CD0` 的回值、+16、1、+916，見 L816983–816990。單看 E8 點數不能推測每次都加背號。',
        '',
        '## 只看 normal 路徑的呼叫參數',
        '',
        '先假設本槽 mesh 和自用貼圖已取得且各步成功。`907154` 測的是**有效 channel & 4**，不是只接受值 4。非零在 `907317` 先以 `B70E10` 加第一張圖，目的起點 (44,74)。`9074C7` 再看款是否大於 0，否則不加數字。只有 `90768D` 呼叫 `906620`。',
        '',
        '- 到了 `906620`，款為正且號非負才查 `res/unf_bknum_%s%02d.png`。0 取 b、1 取 a；其他值不猜字母。查圖回空的分支另取 `ui_totalicon/null.png`。號為負另取 `ui_club/clublogo.png`。這兩個分支又交 `B70E10` 用 (44,74)，與 Room **在上游傳零**不同。',
        '- 模板末兩位是**款**。圖集內才按**號**選格。`90699D` 看除 10 的商；一位數只取一次，兩位以上先商再餘，不是任意位數迴圈。`906500/906590` 兩份十項跳表逐格重算，超過 9 的引數兩軸各回 0。下列 100、123 只測預設臂，不是合法背號範圍。',
        '- `906A0B/6A59/6AA8 → B71640`：60×84，目的 y=83，x 依次 255、311（兩次）或 283（一次）。前兩個起點差 56，名義區域橫向重疊 4。`B718DA–901` 分開算目的、來源偏移。下表只核對來源是否落在 PNG 尺寸，沒有模擬貼圖轉換、透明邊或最後成像。',
        '',
        '包內對照：' + '、'.join(f'`{p}` {size(sc.images[p])}' for p in (*atlases, LOGO, BLANK)) + '。',
        *table('引數', 'X 臂', 'Y 臂', '圖內 x', '圖內 y'),
        *digits(c, record),
        '',
        '測試假定有檔即能取到。0、1 各試款 1 的 0…99 號，另 8 例，`uniform-tests.tsv` 共 208 列。選圖一欄是**第二步**，不含第一張圖；「合成型」指槽類型非零，本來就不會到 `907154`。',
        *table('channel/型', '分支值/款', '號', '分支', '選圖', '來源 x,y', '目的 x,y'),
        *examples(sc, record),
        '',
        '**為何只記請求？** 兩個定位貼圖函式的 2 B 迴圈不能套用 [B70710](layers.md) 的 4 bit 算例。`B713BF/C3` 與 `B71BE5/E9` 都把 16 位值零擴展後用 `FF000000h` 測，結果為 0，跳到 `B715B4/B71DDA` 的底值拷貝。哪支格式路徑實際被採用尚未觀測。',
    ]
    publish('uniforms.md', out, check)
