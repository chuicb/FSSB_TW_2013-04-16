"""The two ordinary creation pages: distinguish cursor, local write, request and display."""

import re
from itertools import product
from typing import NamedTuple

from client import instructions, publish, require, row, table
from creation_ui import NORMAL, TOP, buttons, controls, csv, text, witnesses
from ui_calls import literal, panel_at
from wardrobe import select

FIRST = 'ui_createchar/ui_createchar_1.bml'
SKINS = (0, 1, 2, 3, 4, 6, 8, 7)
TYPE_KEYS = ('062', '063', '064', '139', '140')
SKIN_KEYS = ('526', '191', '192', '193', '313', '314', '315', '516', '515')
TABLES = {
    'normal-buttons': 'layer source child id Cline compareVA field calls arms',
    'normal-labels': 'field offset id value tableIndex dispatchTarget pushVA Cline key textRow text types',
    'normal-skins': 'mode flagA flagB low high index startFace delta earlyIndex earlyOffset earlyValue nextIndex requestedFace',
    'normal-types': 'type face delta nextType requestedFace remap selection',
    'normal-arrows': 'field group count min max initial delta proposal request',
}


def defaults(mode):
    """+212/216/220/224/228/232/240. The position and the 4-argument tail are distinct."""
    return (1, 8, 180, 70, 170, 180, 0) if mode in (5, 6) else (2, 2, 180, 70, 170, 190, 0)


def change_type(kind, face, delta):
    require(1 <= kind <= 5 and delta in (-1, 1), 'ordinary type arrow')
    target = (kind - 1 + delta) % 5 + 1
    return target, 1 if face == 5 and target in (2, 3) else face


def bounds(mode, a, b):
    return (0 if b > 0 else 1, 7 if a == 1 else 6 if mode in (5, 6) else 5)


class Skin(NamedTuple):
    early_index: int
    offset: int
    local: int | None
    cursor: int
    request: int


def change_skin(index, delta, mode, a, b, prev408=None):
    """One click only. Neither Python negative indexing nor wrapping before the first read is correct."""
    require(0 <= index < 8 and delta in (-1, 1), 'ordinary skin arrow')
    lo, hi = bounds(mode, a, b)
    before = index + delta
    value = prev408 if before < 0 else before if before == 8 else SKINS[before]
    # A cursor can initially be outside the nominal interval. Only the boundary for this direction is tested.
    target = hi if delta < 0 and before < lo else lo if delta > 0 and before > hi else before
    return Skin(before, 412 + 4 * before, value, target, SKINS[target])


def height(value, delta, lo, hi):
    require(delta in (-1, 1) and lo <= hi, 'height arrow')
    proposal = max(lo, value - 1) if delta < 0 else min(hi, value + 1)
    return proposal if proposal != value else None


def roll(value, delta, count):
    """0-based choices. Use the actual comparison, not modulo. Zero is a conditional test, not a listed size."""
    require(delta in (-1, 1) and count >= 0, 'choice arrow')
    candidate = value + delta
    if delta < 0:
        return count - 1 if candidate < 0 else candidate
    return 0 if candidate > count - 1 else candidate


def verify(c):
    instructions(
        c,
        {
            0x65F0AF: 'mov byte ptr [ecx + 0xfc], 1',
            0x65F17E: 'mov byte ptr [ecx + 0x40], 1',
            0x65F4DC: 'cmp dword ptr [eax + 0xf8], 5',
            0x65F4E8: 'cmp dword ptr [ecx + 0xf8], 6',
            0x65F8E8: 'add edx, 0x114',
            0x6603F8: 'add edx, 0xf8',
            0x662208: 'add edx, 0x11c',
            0x65FED2: 'mov dword ptr [edx + 0xd0], 0',
            0x65FF37: 'mov dword ptr [eax + 0xd0], 1',
            0x65FF9A: 'mov dword ptr [eax + 0xd0], 2',
            0x65FEFA: 'push 9',
            0x65FF5D: 'push 9',
            0x65FFC0: 'push 9',
            0x65F9B8: 'push 0x48',
            0x65F9C0: 'add edx, 0xbc',
            0x65F9CE: 'call 0xfe0cc4',
            0x65FA11: 'call edx',
            0x65FA4D: 'call 0x666d80',
            0x660489: 'mov dword ptr [eax + 0x198], 0',
            0x665358: 'cmp dword ptr [eax + 0x198], 1',
            0x66535F: 'jne 0x66537e',
            0x665374: 'mov dword ptr [ecx + 0x198], 0',
            0x660A00: 'mov eax, dword ptr [edx + 0x20]',
            0x660A21: 'mov eax, dword ptr [edx + 0x24]',
            0x661046: 'cmp dword ptr [0x11b69c8], 0',
            0x6612A9: 'mov edx, dword ptr [eax + 0xa0]',
            0x661309: 'mov edx, dword ptr [eax + edx*4 + 0x19c]',
            0x661310: 'cmp edx, dword ptr [ecx + 0xd8]',
            0x661324: 'mov dword ptr [eax + 0x1bc], ecx',
            0x66223F: 'push 0x48',
            0x662248: 'add edx, 0xbc',
            0x66236F: 'call 0x664590',
            0x6623AD: 'call 0x664dc0',
            0x6623CD: 'call 0x664fe0',
            0x662977: 'sub edx, 1',
            0x662993: 'jmp dword ptr [eax*4 + 0x66315c]',
            0x662B14: 'jmp dword ptr [edx*4 + 0x663170]',
            0x662E93: 'jmp dword ptr [eax*4 + 0x663194]',
            0x6632DC: 'cmp dword ptr [0x11b6a0c], 1',
            0x6632E5: 'mov dword ptr [ebp - 0x14], 7',
            0x6632EE: 'mov dword ptr [ebp - 0x14], 5',
            0x663313: 'mov dword ptr [ebp - 0x14], 6',
            0x663327: 'movsx eax, word ptr [edx + 0x11c]',
            0x66332E: 'cmp eax, 6',
            0x663339: 'mov edx, dword ptr [ecx + 0x120]',
            0x663347: 'mov dword ptr [ebp - 0x1c], 2',
            0x663392: 'mov dword ptr [ebp - 0x2c], 5',
            0x6633B1: 'cmp dword ptr [edx + 0xd8], 5',
            0x6634DE: 'mov dword ptr [ebp - 0x38], 1',
            0x6634FD: 'cmp dword ptr [ecx + 0xd8], 5',
            0x663627: 'mov dword ptr [ecx + 0x1bc], eax',
            0x663645: 'mov eax, dword ptr [edx + eax*4 + 0x19c]',
            0x66364C: 'mov dword ptr [ecx + 0xd8], eax',
            0x663652: 'cmp dword ptr [0x11b6a10], 0',
            0x663659: 'jle 0x66367b',
            0x663661: 'cmp dword ptr [ecx + 0x1bc], 0',
            0x663681: 'cmp dword ptr [ecx + 0x1bc], 1',
            0x6636B8: 'mov eax, dword ptr [edx + ecx*4 + 0x19c]',
            0x6637A3: 'mov dword ptr [ecx + 0x1bc], eax',
            0x6637C1: 'mov eax, dword ptr [edx + eax*4 + 0x19c]',
            0x6637C8: 'mov dword ptr [ecx + 0xd8], eax',
            0x6637CE: 'cmp dword ptr [0x11b6a10], 0',
            0x6637D5: 'jle 0x6637fa',
            0x6637EE: 'mov dword ptr [eax + 0x1bc], 0',
            0x663811: 'mov dword ptr [eax + 0x1bc], 1',
            0x66383A: 'mov eax, dword ptr [edx + ecx*4 + 0x19c]',
            0x66392B: 'cmp edx, dword ptr [ecx + 0xe4]',
            0x6639C9: 'cmp eax, dword ptr [edx + 0xe8]',
            0x663A5E: 'jns 0x663a66',
            0x663B1E: 'jle 0x663b27',
            0x665024: 'jne 0x665155',
            0x66666A: 'cmp dword ptr [ebp - 0x14], 5',
            0x66668C: 'add edx, 0x120',
            0x666693: 'call 0xfe0cc4',
        },
    )
    witnesses(
        c,
        {
            391680: '+ 188)',
            391682: 'sub_666D80(',
            391968: ' + 65)',
            391971: ' + 68)',
            392123: '+ 268)',
            392126: '+ 280)',
            392195: 'position_left',
            392202: ', 0);',
            392234: ', 0, v41, 0);',
            392237: 'j < 8',
            392241: '+ 444)',
            392541: '0x48u',
            392542: '+ 208)',
            392547: '260), 1)',
            392552: '260), 0)',
            392558: '260), 2)',
            392842: '[53] - 1',
            392879: '[54]',
            392952: '[60]',
            393164: 'v74 == 4',
            393189: 'v72 == 4',
            393303: 'v68 = v78',
            393318: 'v67 > v78',
            393440: 'sub_6603A0',
            393855: 'v58[54]',
            394145: 'v58[54]',
            394164: 'v58[102]',
            394167: 'v58[102] = nullptr',
            394396: ' + 112)',
            394399: ' + 115)',
        },
    )
    # 8037: the model branch reads the existing +216; it does not receive a new face.
    reply = c.asm(0x665170)
    for start, end, fields in (
        (0x6651DC, 0x6652BB, [208, 212, 216, 228, 232, 220, 224]),
        (0x6653CC, 0x66545D, [212, 236, 240, 244]),
    ):
        dest = [
            int(z[5:], 0)
            for pc, op, z in reply
            if start <= pc <= end and op == 'add' and z.startswith('edx, 0x')
        ]
        require(dest == fields, f'{start:X}: 8037 destinations')
    for i, face in enumerate(SKINS):
        pc = 0x660496 + 13 * i
        reg = ('ecx', 'edx', 'eax')[i % 3]
        instructions(c, {pc: f'mov dword ptr [{reg} + {412 + 4 * i:#x}], {face}'})
        witnesses(c, {391992 + i: f'+ {103 + i}) = {face};'})
    init = [
        (int(m[1], 0), int(m[2], 0))
        for _, op, arg in c.asm(0x65F220)
        if op == 'mov'
        and (m := re.fullmatch(r'dword ptr \[e.x \+ (0x\w+)\], (\w+)', arg))
        and 212 <= int(m[1], 0) <= 240
    ]
    require(
        init
        == [
            (off, val)
            for mode in (5, 2)
            for off, val in zip((212, 216, 220, 224, 228, 232, 240), defaults(mode), strict=True)
        ],
        'normal page seed',
    )


def labels(c, sc):
    code = c.asm(0x662930)
    style = [f'T_INFO_DATA_{i}' for i in range(106, 110)] + [f'T_INFO_STYLE_{i:02}' for i in range(5, 9)]
    for field, offset, base, line, first, keys in [
        ('charactertype', 212, 0x66315C, 392847, 1, ['T_INFO_DATA_' + k for k in TYPE_KEYS]),
        ('skincolor', 216, 0x663170, 392884, 0, ['T_INFO_DATA_' + k for k in SKIN_KEYS]),
        ('upper', 240, 0x663194, 392957, 0, style),
    ]:
        for i, key in enumerate(keys):
            target = c.u32(base + 4 * i)
            # Physical order differs from logical case order, e.g. skin 0 follows 8.
            ((pc, name),) = [
                (pc, literal(c, arg)) for pc, op, arg in code if target <= pc < target + 24 and op == 'push'
            ]
            n = line + i * 6
            require(key == name and f'"{key}"' in c.lines[n], f'{target:X}: label {key}')
            value = i + first
            types = ()
            if field == 'skincolor':
                types = tuple(t for t in range(1, 6) if select(sc, f'item/c{value}.bml', t, 2).indices)
                require(types == ((5,) if value == 5 else (1, 2, 3, 4, 5)), f'c{value} types')
            yield (
                field,
                offset,
                'text_' + field,
                value,
                i,
                f'{target:X}',
                f'{pc:X}',
                n,
                key,
                *text(sc, key),
                csv(types),
            )


def panel_rows(c, sc, record):
    lines = []
    for layer, fn, load, src in ((8, 0x65F220, 0x65F38B, FIRST), (9, 0x6605A0, 0x660795, NORMAL)):
        require(panel_at(c, fn, load) == src, src)
        ids = controls(sc, src)
        cmp = buttons(c, layer)
        require(
            len(ids) == (3 if layer == 8 else 11)
            and ids.keys() - cmp.keys()
            == (set() if layer == 8 else {TOP + 'position_left', TOP + 'position_right'})
            and not cmp.keys() - ids.keys(),
            f'ordinary buttons {layer}',
        )
        for key, i in sorted(ids.items(), key=lambda p: p[1]):
            site = cmp.get(key)
            name = key.removeprefix(TOP)
            field = name.split('_')[0]
            calls = []
            if layer == 9 and site and field != 'create':
                limit = min(x.push for x in cmp.values() if x.push > site.push)
                calls = [
                    (pc, int(arg, 0))
                    for pc, op, arg in c.asm(0x663280)
                    if site.call < pc < limit and op == 'call' and arg in ('0x664590', '0x664dc0')
                ]
            types = {0x664590: 0, 0x664DC0: 1}
            arms = csv(types[v] for _, v in calls)
            require(
                arms
                == {'charactertype': '0,0,1', 'skincolor': '0,1', 'height': '0', 'upper': '1'}.get(field, ''),
                key,
            )
            addresses = csv(f'{pc:X}' for pc, _ in calls)
            line = site.line if site else None
            call = f'{site.call:X}' if site else ''
            record('normal-buttons', layer, src, i, key, line, call, field, addresses, arms)
            lines.append(row(layer, i, name, line or '–', call or '–', addresses or '–', arms or '–'))
    return lines


def examples(sc, record):
    lines = []
    for mode, a, b in product((2, 5, 6), (0, 1), (0, 1)):
        lo, hi = bounds(mode, a, b)
        for ix, delta in product(range(lo, hi + 1), (-1, 1)):
            step = change_skin(ix, delta, mode, a, b)
            record('normal-skins', mode, a, b, lo, hi, ix, SKINS[ix], delta, *step)
        first = change_skin(lo, -1, mode, a, b)
        last = change_skin(hi, 1, mode, a, b)
        lines.append(
            row(
                mode,
                a,
                b,
                csv(SKINS[lo : hi + 1]),
                f'{first.local if first.local is not None else "取 +408"} → {first.request}',
                f'{last.local} → {last.request}',
            )
        )
    for kind, face, d in product(range(1, 6), range(9), (-1, 1)):
        target, proposal = change_type(kind, face, d)
        choice = select(sc, f'item/c{proposal}.bml', target, 2)
        record('normal-types', kind, face, d, target, proposal, int(face != proposal), choice.state)
    for hi, d in product((180, 190), (-1, 1)):
        for v in range(170, hi + 1):
            proposed = height(v, d, 170, hi)
            record(
                'normal-arrows',
                'height',
                None,
                None,
                170,
                hi,
                v,
                d,
                proposed,
                '0' if proposed is not None else '',
            )
    for group, count in ((0, 3), (6, 0), (6, 1), (6, 3), (6, 8), (6, 9)):
        for v, d in product(range(max(1, count)), (-1, 1)):
            record('normal-arrows', 'upper', group, count, 0, count - 1, v, d, roll(v, d, count), 1)
    return lines


def report(c, sc, record, check):
    verify(c)
    lines = [
        '# 一般創角｜游標、暫寫值、送出的提案與回填',
        '',
        '[創角指南](../creation.md) · [群組與兩頁](creation-menu.md) · [模型預覽](creation-preview.md) · [臉部與髮型](creation-hair.md) · [名稱與確認](creation-forms.md)',
        '',
        '## 從位置頁進到第二頁',
        '',
        '8.v41 `65F220` L391529–391547 先看 +248，設下表七欄。`65FE70` 比對 center / forward / guard，各寫 +208＝0 / 1 / 2，轉 9。9.v41 在 L392231–392234 反問 8.v40(0)。',
    ] + table('+248', '型 +212', '膚色碼 +216', '身高 +220', '體重 +224', '下限 +228', '上限 +232', '風格 +240')
    lines += (
        [
            row('5 / 6', *defaults(5)),
            row('其餘', *defaults(2)),
            '',
            '8 的 `65F910` 複製 +188 起 72 B → 9.v40(0) → `662230` 原位移。兩個位置圖的索引依 +208 取 2 / 1 / 0。`66236F/3AD/3CD` 順呼 `664590/664DC0/664FE0`，第三個只有 9.+284 是 6 才真的送。返回後另呼 `666D80` 把 8.+260 起四值交到 9.+448 起，並非 72 B 的一部分；返回按鈕在 L393440 反向轉回。',
            '8.v40(2) 寫 +248，(3) 寫 +276；9.v40(3) 寫 +284（16 位組）。+248 是 4 B 頁值，+252 才是 1 B 的分流值。',
            '',
            '## 按鈕對讀',
            '',
            'ID 省略 `button_character_top_`，# 為 BML 直接子節點 0 起。只列本頁的比較；箭頭實體 call 按 PE 排，列 `8036` 的首值。兩次 0 為互斥分支，身高在界上可一次也不發。',
        ]
        + table('工廠', '#', '鍵尾', 'C 行', '比較 VA', '箭頭 call', '首值')
        + panel_rows(c, sc, record)
    )
    lines += [
        '',
        '位置鍵、text_position 與 Idol 背景四個 ID 都在。`6605A0` L392119–392134 四個查找皆非空時對兩鍵呼 +32(0)、+36(0)，L392193–392204 另有重做；9.v10 沒有位置比較。兩頁直接按鈕也未見獨立髮型、臉部部件或體重比較。',
        '',
        '## 文字不是索引',
        '',
        '`662930` 的三張跳表 66315C / 663170 / 663194，按實際跳轉目標找字面 push，再對 C 和 text_data/text.txt（含表頭，1 起）。型先減 1。身高與體重另配 226/227（cm/kg）。最後一欄是把每個膚色值代入 `item/c值.bml` 得到的 type，不代表可選。',
    ] + table('欄位', '值', '跳到', 'C 行', '鍵', '文字行', '台版', 'c 分支')
    for data in labels(c, sc):
        record('normal-labels', *data)
        field, off, _, v, _, target, _, n, key, r, title, types = data
        lines.append(row(f'{field} +{off}', v, target, n, key, r, title, types or '–'))
    lines += (
        [
            '',
            '## 左右一步重算',
            '',
            '建構 `660420` 在 +412 連寫八個整數 `'
            + csv(SKINS)
            + '`。9.v41 L392237–392242 以 +216 找首個相符索引放 +444，未命中不替它造索引。`663280` L393143–393267：A=`11B6A0C` 恰等 1 則最高 7，否則 +248 為 5 或 6 取 6，其餘 5；B=`11B6A10` 大於 0 才把下限降到 0。列 A/B 兩個代表值，未固定啟動狀態。',
            '先改游標，讀 +412+4×新游標暫寫 +216，再按方向繞回、**再讀一次**給 `664590`。表尾顯示「暫寫 → 提案」。索引 8 在 +444，就是剛寫的 8。索引 −1 在 +408，`660489` 建構設 0；`665358/374` 另見等於 1 才歸零。這兩處都不是按下當時的快照，故 −1 的暫寫值留空。',
        ]
        + table('+248', 'A', 'B', '可循環的值（索引升序）', '最低再左', '最高再右')
        + examples(sc, record)
    )
    lines += [
        '',
        '- 換型：1…5 循環；若新型不在 1/4/5 且原膚色碼為 5，這次給 `664590` 的膚色改 1。`c5` 只有 type 5，游標表也沒 5。90 個型×碼×方向測項特意包含不在游標列的 5；不是 90 個有效組合。',
        '- 身高按方向每次 ±1，左只限下、右只限上；不變不送，變更只問首值 0。風格 `upper` 只問 1，組非 6 上界 2，組 6 用 +288−1；後者在 `8037` 首值 5 回填。0 筆從 0 左移的算術結果 −1，不代表存在負號風格。',
        '- 提案不等於已回填。8037 首值 0 依序寫 +208/212/216/228/232/220/224 和能力排；1 只寫 +212/236/240/244，另讀件數與物品碼。L393855 建模仍用當下的 +216。兩支均可改文字，不能假定接收次序。',
        '',
        '`normal-buttons.tsv`、`normal-labels.tsv`、`normal-skins.tsv`、`normal-types.tsv`、`normal-arrows.tsv`。後三份均為離線單步條件例。',
    ]
    publish('creation-normal.md', lines, check)
