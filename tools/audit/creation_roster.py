"""Channel's three display positions, keyed rows and fallback actor. Not a creation reply parser."""

import re
from typing import NamedTuple

import costumes
import wardrobe
from client import instructions, publish, require, row, table
from creation_gates import CHANNEL
from creation_hair import lookup
from creation_preview import options
from creation_ui import controls, csv, received, witnesses
from timelines import refs
from wire import SEND, describe_write

TABLES = {
    'select-reads': 'callVA field offset width condition local row rowOffset U Uwidth role',
    'select-window': 'count start fillKeys probes direction checkKey need6099 value6099 center left right',
    'select-cases': 'result fourth count bytes actorVA flag1832 field1836',
    'select-dummy': 'insertVA code value lookup name type source charIndex channel roles meshes textures',
    'select-motions': 'face compareVA row motion center sides exact M F',
}
# Status and detail are separate maps. D+40 and D+48 become *shorts* in U, not in D.
WIDTHS = ['4'] * 4 + ['15'] + ['4'] * 11 + ['↻4', '4', '4']
FIXED = ('SHOWDUMMY_2', 'SHOWROOM_3')


def size(result, fourth, count):
    """6100 cursor distance for well-formed examples, not the capacity of either map."""
    if result:
        return 4
    if fourth not in (0, 1):
        return 16
    require(count >= 0, 'negative example count')
    return 16 + 15 + 4 * (10 + 1 + count + 2)


def actor(fourth, detailed):
    """615380 with a status row present. No detail does not imply a dummy."""
    if fourth in (0, 1):
        return ('6159E9', 0, fourth) if detailed else ('', None, None)
    return '615C0A', 1, 3 if fourth == 3 else 2


def neighbor(count, current, direction):
    require(1 <= current <= count and direction in (1, 2), 'valid Channel key and direction')
    if count == 1:
        return -1
    return (current - 1 + (-1 if direction == 1 else 1)) % count + 1


def window(count, center):
    """615380: for exactly two keys the side display indices do *not* wrap."""
    require(1 <= center <= count, 'Channel example center')
    if count == 2:
        return center, center - 1, center + 1
    return center, neighbor(count, center, 1), neighbor(count, center, 2)


def fill(count, start):
    """61E880 on distinct successful replies starting with empty maps; not a timing simulation."""
    require(1 <= start <= count, 'initial Channel key')
    keys = [start]
    while len(keys) < min(count, 3):
        left = neighbor(count, start, 1)
        keys.append(left if left not in keys else neighbor(count, start, 2))
    return tuple(keys)


class Turn(NamedTuple):
    check: int
    request: int | None
    center: int  # after the refresh, conditional on any missing row arriving


def turn(count, current, known, direction, busy=False):
    if busy or len(known) < 2:
        return None
    if direction:
        center = neighbor(count, current, direction)
        check = neighbor(count, center, direction)
    else:  # 8039 invokes 61E2E0(0); do not advance the center
        center = current
        check = neighbor(count, current, 1)
        if check in known:
            check = neighbor(count, current, 2)
    return Turn(check, None if check in known else check - 1, center)


def verify(c):
    instructions(
        c,
        {
            0x61E5CE: 'cmp dword ptr [ecx + 0xfc], 0',
            0x61E5D5: 'jle 0x61e605',
            0x61E5DA: 'mov dword ptr [edx + 0xf8], 0xffffffff',
            0x61E5FE: 'call 0x61e7a0',
            0x61E630: 'call 0x905640',
            0x61E648: 'call 0x905660',
            0x61E788: 'call 0x616910',
            0x616D0A: 'cmp dword ptr [eax + 0xfc], 1',
            0x616D11: 'jle 0x616e23',
            0x61C6DD: 'push 2',
            0x61C6E5: 'call 0x61e2e0',
            0x61C704: 'push 1',
            0x61C70C: 'call 0x61e2e0',
            0x61E2F3: 'cmp dword ptr [eax + 0x1e38], 0',
            0x61E2FA: 'jne 0x61e30e',
            0x61E308: 'cmp dword ptr [ebp - 0x14], 2',
            0x61E30C: 'jae 0x61e316',
            0x61E33B: 'call 0x61f0f0',
            0x61E34E: 'call 0x61f0f0',
            0x61E35D: 'call 0x61f180',
            0x61E3BF: 'mov dword ptr [eax + 0x1e3c], ecx',
            0x61E3D2: 'call 0x61e400',
            0x61E3DC: 'sub eax, 1',
            0x61E3E3: 'call 0x61e7a0',
            0x61E475: 'call 0x615380',
            0x61E7C3: 'mov dword ptr [eax + 0x1e38], 1',
            0x61E935: 'je 0x61e93c',
            0x61E937: 'jmp 0x61ed57',
            0x61E990: 'add edx, 1',
            0x61E996: 'cmp dword ptr [ebp - 0x7c], 0',
            0x61E99A: 'je 0x61e9a6',
            0x61E99C: 'cmp dword ptr [ebp - 0x7c], 1',
            0x61E9A0: 'jne 0x61ec32',
            0x61EAFF: 'cmp ecx, dword ptr [ebp - 0x14]',
            0x61EB02: 'jge 0x61ebdc',
            0x61EB12: 'mov dword ptr [ebp - 0x8c], 0',
            0x61EB52: 'je 0x61ebac',
            0x61EB9B: 'call 0x557630',
            0x61EBA0: 'mov edx, dword ptr [ebp - 0x134]',
            0x61EBA6: 'mov dword ptr [ebp - 0x8c], edx',
            0x61EBD2: 'call 0x45c800',
            0x61EBD7: 'jmp 0x61eaf3',
            0x61EC20: 'add ecx, 0x1e28',
            0x61EC26: 'call 0x6279d0',
            0x61EC2D: 'call 0x61ef70',
            0x61EC3C: 'add ecx, 0x1e18',
            0x61EC42: 'call 0x627740',
            0x61EC4F: 'mov dword ptr [eax + 4], edx',
            0x61EC58: 'cmp dword ptr [eax + 0xf8], -1',
            0x61EC6A: 'mov dword ptr [ecx + 0xf8], edx',
            0x61EC86: 'mov edx, dword ptr [ecx + 0x1e20]',
            0x61ECA4: 'jae 0x61ed3d',
            0x61ECBC: 'cmp dword ptr [ebp - 0x28c], 3',
            0x61ECC3: 'jae 0x61ed3d',
            0x61ECC5: 'push 1',
            0x61ECDA: 'call 0x61f0f0',
            0x61ECF2: 'call 0x61f180',
            0x61ED06: 'push 2',
            0x61ED1B: 'call 0x61f0f0',
            0x61ED2C: 'sub eax, 1',
            0x61ED36: 'call 0x61e7a0',
            0x61ED50: 'call 0x61e400',
            0x61ED7E: 'mov dword ptr [ecx + 0x1e3c], 0',
            0x61ED8E: 'mov dword ptr [edx + 0x1e38], 0',
            0x61F194: 'add ecx, 0x1e18',
            0x61F1F4: 'add ecx, 0x1e28',
            0x61F2D1: 'add eax, 0xfd8',
            0x61F2F4: 'mov dword ptr [ebp - 0xe0], edx',
            0x61F311: 'call 0xfe0cc4',
            0x61F432: 'call 0x630210',
            0x61F45C: 'call 0x61f4d0',
            0x61F5D8: 'call 0x5c8120',
            0x61F6E7: 'mov dword ptr [edx + 0xcc], ecx',
            0x61F70C: 'mov word ptr [edx + 0xd2], cx',
            0x61F720: 'mov word ptr [edx + 0xd4], cx',
            0x61F806: 'mov dword ptr [edx + 4], eax',
            0x6154DC: 'cmp dword ptr [edx + 0xfc], 1',
            0x615511: 'cmp dword ptr [eax + 0xfc], 2',
            0x615560: 'cmp dword ptr [edx + 0xfc], 2',
            0x61559F: 'imul eax, eax, 0x788',
            0x6155DE: 'call 0x61f240',
            0x61560D: 'call 0x61f180',
            0x615623: 'call 0x61f1e0',
            0x615964: 'je 0x615973',
            0x61596D: 'jne 0x615a28',
            0x615977: 'je 0x615a23',
            0x6159A5: 'call 0x57b400',
            0x6159B7: 'call 0x90db40',
            0x6159D0: 'add eax, 0x38',
            0x6159D7: 'mov edx, dword ptr [ecx + 0x24]',
            0x6159E2: 'mov edx, dword ptr [ecx + 0x20]',
            0x6159E9: 'call 0x90cc30',
            0x615A01: 'mov byte ptr [eax + 0x728], 0',
            0x615A28: 'mov dword ptr [ebp - 0xa0], 2',
            0x615A35: 'cmp dword ptr [edx + 4], 3',
            0x615B96: 'mov dword ptr [ebp - 0x94], 2',
            0x615BA0: 'mov dword ptr [ebp - 0xa4], 1',
            0x615BD2: 'call 0x57b400',
            0x615C0A: 'call 0x90cc30',
            0x615C22: 'mov byte ptr [eax + 0x728], 1',
            0x615C32: 'mov dword ptr [ecx + 0x72c], edx',
            0x615C6F: 'mov eax, dword ptr [edx + 0x718]',
            0x615D3D: 'mov dword ptr [ebp - 0x2100], 1',
            0x615D7E: 'call 0xb13960',
            0x615D85: 'je 0x615e22',
            0x615EBC: 'mov dword ptr [ebp - 0x210c], 1',
            0x615EFD: 'call 0xb13960',
            0x615F04: 'je 0x615fa1',
            0x62236A: 'jne 0x62267b',
            0x622373: 'add ecx, 1',
            0x622389: 'call 0x61f180',
            0x6223E7: 'cmp dword ptr [ebp - 0x10], 1',
            0x62240B: 'call 0x62dcf0',
            0x62242A: 'call 0x62df40',
            0x622497: 'cmp dword ptr [eax + 4], 1',
            0x6224A3: 'mov dword ptr [ecx + 4], 3',
            0x6224BC: 'mov dword ptr [edx + 4], 2',
            0x6224E0: 'call 0x627c70',
            0x622533: 'call 0x61e2e0',
        },
    )
    for key, pcs in [
        ('left', (0x61C6EF, 0x616D17, 0x616D6D, 0x616E23, 0x616E79)),
        ('right', (0x61C6C8, 0x616D42, 0x616D98, 0x616E4E, 0x616EA4)),
    ]:
        wardrobe.pushes(c, dict.fromkeys(pcs, 'button_character_' + key))
    wardrobe.pushes(c, {0x615FD7: FIXED[0], 0x616097: FIXED[1], 0x61ED66: 'T_MSG_ERROR_001'})
    witnesses(
        c,
        {
            358419: 'v43[63] == 1',
            358426: 'v43[63] <= 2',
            358430: 'v43[63] <= 2',
            358446: '482 * j',
            358604: '90DB40',
            358610: 'Src + 14',
            359119: 'v23[63] <= 1',
            361056: 'v264 + 204',
            361976: '61F0F0',
            361977: '61F0F0',
            362060: '7740',
            362101: '6099',
            362198: '45C800',
            362212: 'v19',
            362215: '7712',
            362283: '0xF',
            362293: 'a2[12]',
            362302: '5C8120',
            362387: 'v10[44]',
            362390: '&v6[1]',
            362402: '630210',
            362459: 'a2 + 51',
            362473: 'a2 + 95',
            363821: 'v27 != 0',
            363823: '62DCF0',
            363825: '--v25[83]',
            363827: '--v25[63]',
            363843: '++v25[60]',
            363847: '61E2E0',
        },
    )
    for pc, op, width in [(0x61E4E0, 6134, 0), (0x61E834, 6099, 4)]:
        info = describe_write(c, pc, SEND)
        require((info.op, info.length) == (op, width), f'{pc:X}: Channel send')


def detail_projection(c):
    # Follow paired reads from the detail pointer and stores relative to the U temporary.
    copy = c.asm(0x61F240)
    into = {0: (1, 15), 56: (28, None)}
    for i, (at, op, arg) in enumerate(copy):
        if not (0x61F31C <= at <= 0x61F38C or 0x61F43A <= at <= 0x61F449):
            continue
        m = re.fullmatch(r'(\w+), (d?word) ptr \[e.x \+ (0x\w+)\]', arg)
        if op == 'mov' and m:
            kind = m[2]
            store = re.fullmatch(kind + r' ptr \[ebp - (0x\w+)\], ' + m[1], copy[i + 1][2])
            require(store and copy[i + 1][1] == 'mov', f'{at:X}: U copy')
            into[int(m[3], 0)] = (0x1AC - int(store[1], 0), 4 if kind == 'dword' else 2)
    require(
        (len(into), into[32], into[36], into[40], into[48]) == (14, (16, 4), (20, 4), (210, 2), (212, 2)),
        'U fields',
    )
    return into


def fields(c, routes, record):
    received(c, routes, 'Channel', 8039, 0x622260, ['4'] * 3)
    pc, sites = received(c, routes, 'Channel', 6100, 0x61E880, WIDTHS)
    code = c.asm(0x61E880)
    locals_ = [
        int(re.fullmatch(r'e.x, \[ebp - (0x\w+)\]', code[i - 2][2])[1], 0)
        for i, (at, _, _) in enumerate(code)
        if at in sites
    ]
    into = detail_projection(c)
    roles = (
        '首值',
        '鍵減一',
        'S 首欄',
        '分流',
        '15 B',
        *[''] * 4,
        '型',
        '臉',
        '低 2 B',
        '',
        '低 2 B',
        '',
        'n',
        '物品碼',
        '尾一',
        '尾二',
    )
    lines = [
        f'Channel `{pc:X} → 61E880`。表內位移從這次輸入起算，S、D 為兩張表找到的值，U=G+4056。U 欄只列 `61F240` 選中、該來源存在時的對應，不是每次收件都寫。',
        *table('讀 VA', '位移', '寬', '用途', '表內位移', 'U+（寬）'),
    ]
    cursor = 0
    for i, (va, width, local, role) in enumerate(zip(sites, WIDTHS, locals_, roles, strict=True)):
        name, offset = '', None
        target, length = None, None
        if i in (2, 3):
            name, offset = 'S', (i - 2) * 4
            if i == 3:
                target, length = 204, 4
        elif i >= 4 and i != 15:
            name, offset = 'D', 56 if i == 16 else locals_[4] - local
            target, length = into[offset]
        pos = str(cursor) + ('+4i' if i == 16 else '+4n' if i > 16 else '')
        condition = '首值' if i == 0 else '首零' if i < 4 else '有明細'
        record(
            'select-reads', f'{va:X}', i + 1, pos, width, condition, -local, name, offset, target, length, role
        )
        dest = f'{target} ({length or "清單"})' if target is not None else '–'
        lines.append(row(f'{va:X}', pos, width, role, f'{name}+{offset}' if name else '–', dest))
        if i != 16:
            cursor += int(width)
    require(cursor == size(0, 1, 0), '6100 layout')
    return lines


def turns(record):
    lines = table('總數', '最初', '依次取得的鍵', '初排 中,左,右', '按', '查鍵', '另問值', '刷新後 中,左,右')
    for count in range(1, 7):
        for start in range(1, count + 1):
            keys = fill(count, start)
            for d in (1, 2):
                step = turn(count, start, keys, d)
                if step is None:
                    continue
                final = window(count, step.center)
                record(
                    'select-window',
                    count,
                    start,
                    csv(keys),
                    csv(window(count, start)),
                    d,
                    step.check,
                    int(step.request is not None),
                    step.request,
                    *final,
                )
                if (count, start, d) in ((2, 1, 2), (3, 2, 2), (4, 1, 1), (4, 1, 2), (5, 5, 2)):
                    lines.append(
                        row(
                            count,
                            start,
                            csv(keys),
                            csv(window(count, start)),
                            ('左', '右')[d - 1],
                            step.check,
                            step.request if step.request is not None else '–',
                            csv(final),
                        )
                    )
    return lines


def dummy(c, sc, items, raw, record):
    code = c.asm(0x615380)
    pairs = []
    sites = []
    for va, op, arg in code:
        if not 0x615A82 <= va <= 0x615B91:
            continue
        if op == 'mov' and arg.startswith('dword ptr [ebp - 0x9c], '):
            key = int(arg.split(', ')[1], 0)
        if op == 'mov' and arg.startswith('dword ptr [ebp - 0x98], '):
            pairs.append((key, int(arg.split(', ')[1], 0)))
        if (op, arg) == ('call', '0x45c800'):
            sites.append(f'{va:X}')
    require(pairs == [(100401, 1), (320001, 4), (400002, 8), (520601, 16)], 'dummy pairs')
    rows = costumes.requests('c1', pairs)
    lines = table('插入 VA', '檔', '傳值', '查名', '型 2 槽', '首模型', '首圖')
    for site, part in zip(['', *sites], rows, strict=True):
        source = wardrobe.locate(items, part).source
        label = lookup(items, str(part.code)) if part.code else None
        choice = wardrobe.select(sc, source, 2, part.override)
        (index,) = choice.indices
        files = list(wardrobe.paths(sc, raw, choice))
        require(choice.file_value == part.override and all(f.header for f in files), source)
        roles = csv(o.role for o in choice.objects)
        meshes = [o.mesh for o in choice.objects if o.mesh]
        textures = [o.texture for o in choice.objects if o.texture]
        title = label.value if label else ''
        record(
            'select-dummy',
            site,
            part.code,
            part.override,
            label.how if label else '',
            title,
            2,
            source,
            index,
            choice.file_value,
            roles,
            csv(meshes),
            csv(textures),
        )
        lines.append(
            row(site or '基底', source, part.override, title or '–', roles, files[0].path, files[1].path)
        )
    return lines


def motions(c, sc, idx, record):
    tests = {}
    for va, op, z in c.asm(0x615380):
        if 0x615C78 <= va <= 0x615CE7 and op == 'cmp':
            require(z.startswith('dword ptr [ebp - 0x60], '), f'{va:X}: actor face')
            tests.setdefault(int(z.split(', ')[1], 0), []).append(va)
    opts = {f: v for (f, t), v in options(sc).items() if t == 1}
    require(len(tests) == 14 and tests.keys() == opts.keys(), 'Type 1 map')
    require(
        {key: v for key, v in tests.items() if len(v) > 1} == {137: [0x615CCC, 0x615CD5]}, 'repeated face test'
    )
    for j, name in enumerate(FIXED):
        hits = [refs(idx.get(k, name)) for k in ('all', 'M', 'F')]
        require(all(hits), name)
        record('select-motions', None, '', None, name, int(j == 0), j, *hits)
    counts = {}
    for f, sites in tests.items():
        (entry,) = opts[f]
        hits = [refs(idx.get(k, entry.name)) for k in ('all', 'M', 'F')]
        require(not any(hits), entry.name)
        record('select-motions', f, csv(f'{va:X}' for va in sites), entry.number, entry.name, 1, 1, *hits)
        counts[entry.name] = counts.get(entry.name, 0) + 1
    return '、'.join(f'{k} × {v}' for k, v in counts.items())


def report(c, sc, routes, idx, items, raw, record, check):
    verify(c)
    panel = controls(sc, CHANNEL)
    require([panel['button_character_' + k] for k in ('left', 'right')] == [21, 22], 'Channel arrows')
    lines = [
        '# 選角的三個人｜先查兩格，只移一格',
        '',
        '[創角指南](../creation.md) · [建立與購槽](creation-gates.md) · [外觀更新](costumes.md) · [預覽動作](creation-preview.md)',
        '',
        'C 是 Channel，G 是共用物件，A 是畫面上各自的角色。這裡的「鍵」是程式的表索引。以下分別讀 `6135`、`6100`、`8039`，不由號碼或長度推斷配對。',
        '',
        '## 從 6135 到三個位置',
        '',
        '- `61E530` 收第一個整數為 C+252。≤0 對 C+336 起、間距 1928 的三個 A 各呼 `905640 / 905660`；>0 則 C+248 設 −1、+7740 設 0，`61E5FE` 以 −1 呼 `61E7A0`（6099，4 B）。**不是**第二個整數 C+240 決定畫幾格。另見 `61E480` 的 6134 為 0 B。',
        '- `61E788 → 616910`：C+252 ≤1，#21 左、#22 右都呼 +32(0)、+36(0)；>1 兩者傳 1。`61C70C / 61C6E5` 點左／右給 `61E2E0` 的方向是 1／2。',
        '- `6100` 首零：第二值 +1 為鍵，依鍵寫狀態 S（C+7704）；若 C+248 還是 −1，才採為中心。C+7712 達 C+252 **或** 3 就以 C+7740 呼 `61E400 → 615380`，否則先問中心左鄰，有 S 才改右鄰，再給 `61E7A0` 鍵減 1。左、右鍵在 `61F0F0` 會首尾回繞。',
        '- `61E2E0` 在 C+7736 非零或 C+7712 <2 時返回 0。方向 1、2 各連走兩次查 S，有就刷新；缺才另問，方向留在 +7740。**只有刷新時移中心，且只一步**。`61E7A0` 置 +7736=1；`61E880` 收尾 `61ED7E/8E` 又清 +7740 和 +7736，連本次內另問的路徑也匯入，不把它當可靠的待回覆鎖。',
        '',
        '例子從空表、首筆已知鍵起，依次得到不同的首零列；缺鍵例假定所問列也到達並刷新。列的是查表鍵，不保證有三人。`615380` 總數 1 兩側查 −1；只有 2 時側鍵**不回繞**，會問 0 或 3。',
        *turns(record),
        '',
        '## 同一個 6100 有三種讀取進度',
        '',
        *fields(c, routes, record),
        '',
        '首非零只讀 4 B，中心仍 −1 才取 `T_MSG_ERROR_001`；首零、第四值非 0/1 讀 16 B。只有首零且第四值 0 或 1（`61E996…61E9A0` 兩次判等）讀明細 D，合計 `83+4n` B（n 非負）。15 B 後面沒補齊，但 D 的下一欄從 +16 起。D 在 C+7720，寫在 S 之前。',
        '每個物品碼只讀 4 B。另一值先清零，C+144 非空才以 `557630` 輸出 +16 覆寫，`61EBD2` 插入 D+56 的清單。S、D 分由 `61F180 / 61F1E0` 取。`6155DE` 只以中心問 `61F240`，後者有 S 才經 `61F4D0` 複製到 U。',
        '**不要接錯 +204。** U+204 來自 S+4，但 [建立按鈕](creation-gates.md) L361047–361056 讀的是 C+6124 指向的 396 B 向量中某列的 +204。即使列大小和 2／3 值都吻合，這幾段仍未證明該向量由 S、D 或 U 填入。',
        '',
        '## 兩條外觀路徑',
        '',
        '`615380` 先對三個 A 清列再處理各鍵。S 缺就不走以下兩支。有 S 時：',
        '1. S+4 為 0 或 1 且有 D，`6159E9` 以 D+32 型、+36 臉、+56 清單呼 `90CC30`，A+1832=0、+1836 取 S+4。**缺 D 不改走占位支。**',
        '2. S+4 其他值，`615C0A` 固定型 2、臉 1、以下四對，A+1832=1；+1836 預設 2，只有 S+4 為 3 才是 3。下表從實參、[檔案預測](wardrobe.md)和[品名](creation-hair.md)交叉查詢，不是初始物品發放表。',
        *dummy(c, sc, items, raw, record),
        '',
        f'`615C6F` 再看 A+1816。`615CCC`、`615CD5` 連續兩次比 137，故 15 處比較只涵蓋 96…100、131…139 共 14 個臉，正好對到本包有 Type 1 的 14 筆：{motions(c, sc, idx, record)}。中間與兩側都查 `B13960(face,1)`，這兩名在 310 份 SAP 均未見；失敗跳 `615E22 / 615FA1`，沒有接到固定名分支。',
        '其餘臉中間用 `SHOWDUMMY_2`，兩側 `SHOWROOM_3`，兩者在 M/F 都有同名段。占位臉 1 和其他未列的臉共用這條判斷；**不能從 SHOWDUMMY 字樣倒推占位**。這也不同於創角的 Type 0。',
        '',
        '## 8039 可改這兩張表',
        '',
        '`617478 → 622260` 讀三個 4 B。首零、第三值 +1 找得到 S 才進 L363819–363848。G+6699 非零且第二值等於 1，對 D、S 各呼 `62DCF0 / 62DF40`，再遞減 C+332、+248、+252。否則 S 首欄設 1，S+4 原 1 改 3、其餘改 2，對 D 呼 `627C70`，C+240 加一並給建立鍵 +32(1)。',
        '之後方向 0：`61E2E0` 先查左鄰，有才查右鄰，不做兩步查找。若函式返回 0，`622544` 直接以方向 0 刷新。這是本機畫面變更，不推斷持有權或伺服器如何更新。',
        '',
        '`select-reads.tsv`、`select-window.tsv`、`select-cases.tsv`、`select-dummy.tsv`、`select-motions.tsv`。',
    ]
    for status, k, n in (
        [(1, None, None)]
        + [(0, k, n) for k in range(2) for n in (0, 1, 4, 8, 18)]
        + [(0, k, None) for k in (2, 3, 4)]
    ):
        record(
            'select-cases',
            status,
            k,
            n,
            size(status, k, n),
            *(('', None, None) if status else actor(k, k in (0, 1))),
        )
    publish('creation-roster.md', lines, check)
