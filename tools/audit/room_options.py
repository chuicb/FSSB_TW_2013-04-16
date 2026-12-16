"""Room.v10 option names, paired arrows and distinct field writers for this build."""

from typing import NamedTuple

from client import instructions, require, row, table
from creation_ui import comparisons, csv, witnesses
from lobby_ui import panel, sends
from room_probe import BUTTON, FREE, MAIN, dispatch, document, immediate, translated

TABLES = {
    'room-arrows': 'button compareVA Cline twnChild freeChild twnRect freeRect target callVA field direction',
    'room-players': 'sample mode chief flag5708 flag6701 type4740 count4752 tag4828 flag6B1C state1641 team direction callVA id sendVA bytes values',
    'room-option3': 'direction current4768 caseVA new4768',
    'room-option-reads': 'id dispatchVA reader readVA width target',
    'room-8711': 'tag4828 branchVA write4740 write4748 storeVA keyVA key textLine text layout4760',
}

# Each entry lists both v10 branches. The two calls of 83B7C0 in v11 are outside this group.
CALLS = (
    ('map', 0x82DAF0, (0x81C9C2, 0x81C9E9), None),
    ('players', 0x83B7C0, (0x81CA8B, 0x81CBD5), None),
    ('players', 0x82D530, (0x81CA9C, 0x81CBE6), 0),
    ('players', 0x8120C0, (0x81CB22, 0x81CC6B), None),
    ('players', 0x82D530, (0x81CB33, 0x81CC7C), 0),
    ('observer', 0x811BF0, (0x81CDEF, 0x81CE2A), None),
    ('option3', 0x82D530, (0x81CE53, 0x81CE7C), 2),
)
SEND = {6020: (0x812144, 4), 6032: (0x8128DE, 16), 6089: (0x83B853, 4), 8710: (0x82D735, 1)}


class Players(NamedTuple):
    mode: int = 0
    chief: int = 1
    club: int = 0
    unlocked: int = 0
    kind: int = 0
    count: int = 4
    tag: int = 0
    b1c: int = 1
    uniform: int = 0
    team: int = 0


def players(p, right):
    """Only the players buttons (field 0); valid local lookup and stable information reads assumed."""
    require(right in (0, 1), 'arrow direction')
    if p.mode == 5:
        return CALLS[3][2][right], 6020, (1 - p.team,)
    if p.mode == 1:
        if p.club == 1 and p.chief:
            return CALLS[1][2][right], 6089, (int(not p.uniform),)
        site = CALLS[2][2][right]
        if p.unlocked:
            return site, 8710, (0 if p.tag else 6 if p.b1c == 1 else 4,)
        return site, None, ()
    site = CALLS[4][2][right]
    if p.kind != 0:
        return site, None, ()
    return site, 6032, (1, 0, 0, {2: 4, 4: 6}.get(p.count, 2))


def from8711(tag):
    """Partial stores to I+4740, I+4748, I+4760. None means preserve, not store zero."""
    return {0: 0, 3: 0, 4: 128}.get(tag), 0 if tag == 6 else None, int(tag == 6)


def arrows(c, sc, record):
    ids = {r.name: r for r in comparisons(c, 3, BUTTON) if not r.prefix}
    panels = [panel(sc, src) for src in (MAIN, FREE)]
    actual = c.xrefs({fn for _, fn, _, _ in CALLS} | {0x8126A0, 0x8127A0})
    for _, fn, _, _ in CALLS:
        inside = sorted(pc for _, target, sites, _ in CALLS if fn == target for pc in sites)
        require([v for v in actual[fn] if c.fn_at(v) == BUTTON] == inside, f'{fn:X}: v10 callers')
    require(not actual[0x8126A0] and actual[0x8127A0] == [0x82DAB8], '6032 helper callers')
    lines = table('ID 中段', '左比較', '右比較', 'TWN', 'Free', '左呼叫', '右呼叫', '目標', '選值')
    for part, fn, pair, field in CALLS:
        compare = []
        items = [[], []]
        args = []
        for right, pc in enumerate(pair):
            name = 'button_' + part + ('_right' if right else '_left')
            match = ids[name]
            compare.append(f'{match.call:X}')
            definitions = [p.get(name) for p in panels]
            require(all(w is None for w in definitions) == (part == 'option3'), name)
            rect = []
            for j, w in enumerate(definitions):
                if w:
                    require(
                        (w.tag, w.kind) == ('button', 'normal') and w.targets[0][0] == 'target/normal/rect',
                        name,
                    )
                    items[j].append(w.index)
                rect.append(w.targets[0][1] if w else '')
            instructions(c, {pc: f'call {fn:#x}'})
            direction = None
            if field is not None:
                require(immediate(c, pc, fn) == field, 'option index')
                direction = immediate(c, pc, fn, 2)
                require(direction == right, 'option direction')
            if part == 'map':
                direction = immediate(c, pc, fn)
                require(direction == 2 * right - 1, 'map delta')
            if direction is not None:
                args.append(direction)
            record(
                'room-arrows',
                name,
                compare[-1],
                match.line,
                *(w.index if w else None for w in definitions),
                *rect,
                f'{fn:X}',
                f'{pc:X}',
                field,
                direction,
            )
        lines.append(
            row(
                part,
                *compare,
                *(csv(pair) or '–' for pair in items),
                *(f'{v:X}' for v in pair),
                f'{fn:X}',
                (f'{field}；' if field is not None else '') + (csv(args) or '非方向'),
            )
        )
    instructions(
        c,
        {
            0x82DB33: 'lea ecx, [ebp + 8]',
            0x82DB3E: 'call 0xfe0cc4',
            0x81CDD9: 'movzx ecx, byte ptr [eax + 0xe0]',
            0x81CE14: 'movzx eax, byte ptr [edx + 0xe0]',
            0x811C37: 'movzx edx, byte ptr [ecx + 0xe0]',
            0x811C40: 'jne 0x811c6c',
            0x811C42: 'mov byte ptr [ebp - 1], 1',
            0x811C53: 'call 0xfe0cc4',
            0x811C6A: 'jmp 0x811c94',
            0x811C6C: 'mov byte ptr [ebp - 1], 0',
            0x811C7D: 'call 0xfe0cc4',
            0x83B7E3: 'mov ecx, dword ptr [ebp + 8]',
            0x83B7E6: 'mov dword ptr [eax + 0x664], ecx',
            0x83B812: 'lea eax, [ebp + 8]',
            0x83B81D: 'call 0xfe0cc4',
            0x825A4F: 'movzx edx, byte ptr [ecx + 0x669]',
            0x825AEF: 'call 0x83b7c0',
            0x825B18: 'movzx edx, byte ptr [ecx + 0x669]',
            0x825BB8: 'call 0x83b7c0',
        },
    )
    witnesses(
        c,
        {
            590543: 'Src',
            590544: '6040',
            583024: '224',
            578408: '224',
            578410: '8750',
            596172: '409',
            596176: '6089',
            586820: '83B7C0',
            586841: '83B7C0',
        },
    )
    sends(
        c,
        {
            0x82DB74: (6040, 4),
            0x811CB3: (8750, 1),
            0x812755: (6032, 8),
            **{pc: (op, n) for op, (pc, n) in SEND.items()},
        },
    )
    return [
        '## 先分是哪一排箭頭',
        '',
        '`button_`＋中段＋`_left / _right`。TWN、Free 是兩份主面板子號。選值若有分號，前為欄號，後為兩個方向引數。各列是分支，不是按一次就呼四次。',
        *lines,
        '',
        '- `map` 的 −1、+1 給 6040（4 B），不是地圖號。6041 首值非零才到 I+4756 寫點，見[同一個 9 為何查出不同場地](../ui.md)。',
        '- `observer` 兩處都看 S+224。`811BF0` **又讀這個 byte**，為零走 `811C53` 複製 1，否則走 `811C7D` 複製 0。兩個複製點最後到同一個 8750（1 B）。',
        '- `players` 看下節；其餘四個 time_score 鍵見[制式](clock-hud.md)，另四個 practice 鍵見[練習](room-practice.md)。',
    ]


def choices(c, record):
    instructions(
        c,
        {
            0x81CA12: 'cmp dword ptr [edx + 0x4cc], 1',
            0x81CA19: 'jne 0x81caa6',
            0x81CA4A: 'mov edx, dword ptr [ecx + 0x164c]',
            0x81CA56: 'cmp dword ptr [ebp - 0x122e8], 1',
            0x81CA5D: 'jne 0x81ca92',
            0x81CA67: 'call 0x834880',
            0x81CA6E: 'je 0x81ca92',
            0x81CA76: 'movzx ecx, byte ptr [eax + 0x669]',
            0x81CA7D: 'neg ecx',
            0x81CA7F: 'sbb ecx, ecx',
            0x81CA81: 'add ecx, 1',
            0x81CAAC: 'cmp dword ptr [edx + 0x4cc], 5',
            0x81CAB3: 'jne 0x81cb29',
            0x81CB5C: 'cmp dword ptr [ecx + 0x4cc], 1',
            0x81CB63: 'jne 0x81cbf0',
            0x81CB94: 'mov ecx, dword ptr [eax + 0x164c]',
            0x81CBA0: 'cmp dword ptr [ebp - 0x122f4], 1',
            0x81CBA7: 'jne 0x81cbdc',
            0x81CBB1: 'call 0x834880',
            0x81CBB8: 'je 0x81cbdc',
            0x81CBC0: 'movzx eax, byte ptr [edx + 0x669]',
            0x81CBC7: 'neg eax',
            0x81CBC9: 'sbb eax, eax',
            0x81CBCB: 'add eax, 1',
            0x81CBF6: 'cmp dword ptr [ecx + 0x4cc], 5',
            0x81CBFD: 'jne 0x81cc72',
        },
    )
    instructions(
        c,
        {
            0x82D578: 'add ecx, 0x1278',
            0x82D587: 'cmp dword ptr [edx + 0x4cc], 1',
            0x82D58E: 'jne 0x82d76e',
            0x82D5BF: 'mov dl, byte ptr [ecx + 0x1a2d]',
            0x82D5D4: 'je 0x82d769',
            0x82D5DA: 'cmp dword ptr [ebp + 8], 0',
            0x82D5DE: 'jne 0x82d6ce',
            0x82D5EE: 'movzx ecx, byte ptr [ebp + 0xc]',
            0x82D5F4: 'je 0x82d663',
            0x82D5F6: 'cmp dword ptr [0x11b6b1c], 1',
            0x82D5FD: 'jne 0x82d631',
            0x82D602: 'mov al, byte ptr [edx + 0x64]',
            0x82D60B: 'cmp byte ptr [ebp - 0x2068], 0',
            0x82D61F: 'mov byte ptr [ebp - 5], 6',
            0x82D625: 'mov byte ptr [ebp - 5], 0',
            0x82D62B: 'mov byte ptr [ebp - 5], 0',
            0x82D634: 'mov dl, byte ptr [ecx + 0x64]',
            0x82D63D: 'cmp byte ptr [ebp - 0x206c], 0',
            0x82D651: 'mov byte ptr [ebp - 5], 4',
            0x82D657: 'mov byte ptr [ebp - 5], 0',
            0x82D65D: 'mov byte ptr [ebp - 5], 0',
            0x82D663: 'cmp dword ptr [0x11b6b1c], 1',
            0x82D66A: 'jne 0x82d69e',
            0x82D66F: 'mov cl, byte ptr [eax + 0x64]',
            0x82D678: 'cmp byte ptr [ebp - 0x2070], 0',
            0x82D68C: 'mov byte ptr [ebp - 5], 6',
            0x82D692: 'mov byte ptr [ebp - 5], 0',
            0x82D698: 'mov byte ptr [ebp - 5], 0',
            0x82D6A1: 'mov al, byte ptr [edx + 0x64]',
            0x82D6AA: 'cmp byte ptr [ebp - 0x2074], 0',
            0x82D6BE: 'mov byte ptr [ebp - 5], 4',
            0x82D6C4: 'mov byte ptr [ebp - 5], 0',
            0x82D6CA: 'mov byte ptr [ebp - 5], 0',
            0x82D6F2: 'push 1',
            0x82D6F4: 'lea edx, [ebp - 5]',
            0x82D6FF: 'call 0xfe0cc4',
            0x82D769: 'jmp 0x82dabd',
        },
    )
    instructions(
        c,
        {
            0x82D771: 'cmp dword ptr [edx + 0xc], 0',
            0x82D775: 'jne 0x82dabd',
            0x82D77B: 'cmp dword ptr [ebp + 8], 0',
            0x82D77F: 'jne 0x82d82a',
            0x82D785: 'movzx eax, byte ptr [ebp + 0xc]',
            0x82D78B: 'je 0x82d7da',
            0x82D790: 'mov edx, dword ptr [ecx + 0x18]',
            0x82D799: 'cmp dword ptr [ebp - 0x2078], 2',
            0x82D7A2: 'cmp dword ptr [ebp - 0x2078], 4',
            0x82D7AB: 'cmp dword ptr [ebp - 0x2078], 6',
            0x82D7B6: 'mov dword ptr [ebp - 0xc], 4',
            0x82D7BF: 'mov dword ptr [ebp - 0xc], 6',
            0x82D7C8: 'mov dword ptr [ebp - 0xc], 2',
            0x82D7D1: 'mov dword ptr [ebp - 0xc], 2',
            0x82D7DD: 'mov ecx, dword ptr [eax + 0x18]',
            0x82D7E6: 'cmp dword ptr [ebp - 0x207c], 2',
            0x82D7EF: 'cmp dword ptr [ebp - 0x207c], 4',
            0x82D7F8: 'cmp dword ptr [ebp - 0x207c], 6',
            0x82D803: 'mov dword ptr [ebp - 0xc], 4',
            0x82D80C: 'mov dword ptr [ebp - 0xc], 6',
            0x82D815: 'mov dword ptr [ebp - 0xc], 2',
            0x82D81E: 'mov dword ptr [ebp - 0xc], 2',
            0x82DAAA: 'mov edx, dword ptr [ebp - 0xc]',
            0x82DAAE: 'mov eax, dword ptr [ebp + 8]',
            0x82DAB8: 'call 0x8127a0',
            0x8127BD: 'mov dword ptr [ebp - 0x2014], 1',
            0x8127F2: 'mov edx, dword ptr [ecx + 0x1284]',
            0x8127FB: 'cmp dword ptr [ebp - 8], 0x10',
            0x8127FF: 'jne 0x812808',
            0x812801: 'mov dword ptr [ebp - 8], 0',
            0x81282E: 'lea ecx, [ebp - 0x2014]',
            0x81283C: 'call 0xfe0cc4',
            0x812855: 'lea ecx, [ebp - 8]',
            0x812860: 'call 0xfe0cc4',
            0x812879: 'lea ecx, [ebp + 8]',
            0x812884: 'call 0xfe0cc4',
            0x81289D: 'lea ecx, [ebp + 0xc]',
            0x8128A8: 'call 0xfe0cc4',
            0x8126BD: 'mov dword ptr [ebp - 0x2014], 0',
            0x8126ED: 'lea ecx, [ebp - 0x2014]',
            0x8126FB: 'call 0xfe0cc4',
            0x812714: 'lea ecx, [ebp + 8]',
            0x81271F: 'call 0xfe0cc4',
        },
    )
    witnesses(
        c,
        {
            582969: '834880',
            582972: '1641',
            582985: '0, 0)',
            583473: '834880',
            583485: '0, 1)',
            590359: '4728',
            590362: '6701',
            590370: '11B6B1C',
            590375: '= 6',
            590399: '= 4',
            590405: '8710',
            590411: '+ 12',
            590496: '== 2',
            590511: '+ 24',
            590522: '= 2',
            590525: '8127A0',
            578680: '4740',
            578681: '== 16',
            578685: '= 1',
            578688: 'a3',
            578689: '6032',
            578660: '= 0',
            578661: 'a1',
            578662: '6032',
        },
    )
    lines = table('例', 'M', 'I+4752', 'I+4828', '左、右', 'ID', 'B', '依序取值')
    examples = (
        ('two', Players(count=2)),
        ('four', Players()),
        ('six', Players(count=6)),
        ('ten', Players(count=10)),
        ('noType', Players(kind=128)),
        ('club', Players(mode=1, club=1)),
        ('clubOn', Players(mode=1, club=1, uniform=1)),
        ('noChief', Players(mode=1, club=1, chief=0)),
        ('second', Players(mode=1, club=1, chief=2)),
        ('off', Players(mode=1)),
        ('to6', Players(mode=1, unlocked=1)),
        ('to4', Players(mode=1, unlocked=1, b1c=0)),
        ('back', Players(mode=1, unlocked=1, tag=6)),
        ('other', Players(mode=1, unlocked=1, tag=3)),
        ('free0', Players(mode=5, kind=16)),
        ('free1', Players(mode=5, kind=16, team=1)),
    )
    for name, p in examples:
        calls = [players(p, right) for right in range(2)]
        require(calls[0][1:] == calls[1][1:], 'players arrow pair')
        for direction, (pc, op, vals) in enumerate(calls):
            addr, n = SEND.get(op, (None, None))
            record(
                'room-players', name, *p, direction, f'{pc:X}', op, f'{addr:X}' if addr else '', n, csv(vals)
            )
        _, op, vals = calls[0]
        lines.append(
            row(
                name,
                p.mode,
                p.count,
                p.tag,
                csv(f'{pc:X}' for pc, _, _ in calls),
                op or '–',
                SEND[op][1] if op else '–',
                csv(vals) or '–',
            )
        )
    return [
        '## 人數左右鍵方向不同，送值相同',
        '',
        '假定呼叫間欄位不變，已比中名稱，本機可查。`room-players.tsv` 含左右各一筆。TWN 的兩鍵[矩形為零](room-buttons.md)，所以先比較程式，不能當成畫面上已能點選。',
        *lines,
        '',
        '1. M=5（FreeCourt）改交 1−本機隊號給 [6020](room-actions.md)。',
        '2. M=1，I+5708=1 且 chief **非零**：交 S+1641 是否為零給 `83B7C0`，先存 **S+1636**，送 6089。另兩處 v11 比服裝名稱，並非人數鍵。',
        '3. M=1 其他情況走 `82D530(0,方向)`，I+6701 非零才到 8710。I+4828=0 才依 `11B6B1C==1` 取 6，否則取 4。原標籤非零一律取 0。',
        '4. 其餘 M，這條路還要 I+4740=0。兩支都依 I+4752 做 **2→4、4→6、其他→2**，連左箭頭也不是逆序。`noType` 取 I+4740=128，沒有到送點。',
        '',
        '`8127A0` 的 6032 本文四個 DWORD 是 1、I+4740（16 改 0）、欄號、提案值。上表通過第一層時類型已是 0。`8126A0` 也能構成 6032，卻只有 0、引數，8 B，.text 未見直呼；不能拿它補欄。收端 [6033](room-settings.md) 另有條件。',
    ]


def option3(c, record):
    instructions(
        c,
        {
            0x82D82A: 'cmp dword ptr [ebp + 8], 1',
            0x82D82E: 'jne 0x82d9f0',
            0x82D873: 'mov cl, byte ptr [eax + 0x1651]',
            0x82D888: 'je 0x82d8a0',
            0x82D88A: 'mov dword ptr [ebp - 0x202c], 2',
            0x82D894: 'mov dword ptr [ebp - 0x2028], 2',
            0x82D8A0: 'mov dword ptr [ebp - 0x202c], 0',
            0x82D8AA: 'mov dword ptr [ebp - 0x2028], 1',
            0x82D9F0: 'cmp dword ptr [ebp + 8], 2',
            0x82D9F4: 'jne 0x82daaa',
            0x82D9FA: 'movzx edx, byte ptr [ebp + 0xc]',
            0x82DA00: 'je 0x82da57',
            0x82DA05: 'mov ecx, dword ptr [eax + 0x28]',
            0x82DA14: 'sub edx, 1',
            0x82DA1D: 'cmp dword ptr [ebp - 0x2080], 3',
            0x82DA24: 'ja 0x82da55',
            0x82DA2C: 'jmp dword ptr [eax*4 + 0x82dad0]',
            0x82DA5A: 'mov edx, dword ptr [ecx + 0x28]',
            0x82DA69: 'sub eax, 1',
            0x82DA72: 'cmp dword ptr [ebp - 0x2084], 3',
            0x82DA79: 'ja 0x82daaa',
            0x82DA81: 'jmp dword ptr [ecx*4 + 0x82dae0]',
        },
    )
    witnesses(c, {590415: 'a2 == 1', 590417: '5713', 590449: 'a2 == 2', 590453: '+ 40', 590473: '+ 40'})
    choices = []
    for right, base in enumerate((0x82DAE0, 0x82DAD0)):
        seq = []
        for original in range(1, 5):
            pc = c.u32(base + 4 * (original - 1))
            value = 1 + (original - 1 + (1 if right else -1)) % 4
            instructions(c, {pc: f'mov dword ptr [ebp - 0xc], {value}'})
            record('room-option3', right, original, f'{pc:X}', value)
            seq.append(value)
        choices.append(csv(seq))
    return [
        '## 不是所有箭頭都同向',
        '',
        f'`option3` 兩個比較都有，TWN、Free 主版卻都沒有這兩個名稱。若到 M≠1、I+4740=0、欄號 2 這支，I+4768 原值依序取 1…4，左表 `82DAE0` 給 **{choices[0]}**，右表 `82DAD0` 給 **{choices[1]}**。只列四個有明確寫值的跳表入口。',
        '',
        '另一支欄號 1 會查 I+5713 和 I+4760，但本版 `82D530` 的六個直接呼叫只見欄號 0 或 2。不能靠被呼叫者的分支補一對按鈕。',
    ]


def responses(c, sc, routes, record):
    for op, fn, width, target in (
        (6041, 0x81BAC0, 4, 'I+4756 if nonzero'),
        (8751, 0x811D00, 1, 'S+224'),
        (6090, 0x823C00, 4, 'S+1641 bool'),
        (8711, 0x80F040, 1, 'I+4828'),
    ):
        via, (pc,) = dispatch(c, routes, op, fn, (width,))
        record('room-option-reads', op, f'{via:X}', f'{fn:X}', f'{pc:X}', width, target)
    instructions(
        c,
        {
            0x81BB01: 'call 0xfe0cc4',
            0x81BB34: 'je 0x81bce9',
            0x81BD17: 'mov dword ptr [eax + 0x1294], ecx',
            0x811D18: 'add edx, 0xe0',
            0x811D33: 'call 0x831840',
            0x811D3B: 'call 0x829260',
            0x823C2A: 'cmp dword ptr [ebp - 8], 0',
            0x823C2E: 'je 0x823c3c',
            0x823C33: 'mov byte ptr [ecx + 0x669], 1',
            0x823C3F: 'mov byte ptr [edx + 0x669], 0',
            0x823C49: 'call 0x82ba60',
            0x80F0A8: 'add ecx, 0x1278',
            0x80F0B7: 'mov byte ptr [edx + 0x64], al',
            0x80F0BD: 'movzx edx, byte ptr [ecx + 0x64]',
            0x80F0C7: 'cmp dword ptr [ebp - 0xdc], 6',
            0x80F0CE: 'ja 0x80f1f1',
            0x80F0DA: 'jmp dword ptr [eax*4 + 0x80f324]',
            0x80F0E4: 'mov dword ptr [ecx + 0xc], 0',
            0x80F12A: 'mov dword ptr [eax + 0xc], 0',
            0x80F170: 'mov dword ptr [edx + 0xc], 0x80',
            0x80F1B3: 'mov dword ptr [ecx + 0x14], 0',
            0x80F237: 'cmp edx, 6',
            0x80F23C: 'push 6',
            0x80F244: 'call 0x5f7f40',
            0x80F273: 'push 2',
            0x80F27B: 'call 0x5f7f40',
            0x80F2AD: 'cmp edx, 6',
            0x80F2B0: 'jne 0x80f2de',
            0x80F2B2: 'push 1',
            0x80F2D7: 'call 0x5a79d0',
            0x80F2DE: 'push 0',
            0x80F301: 'call 0x5a79d0',
            0x80F30C: 'call 0x829260',
            0x80F317: 'call 0x830890',
        },
    )
    witnesses(
        c,
        {
            578421: '224',
            578422: '831840',
            578423: '829260',
            586104: '1641',
            586105: '82BA60',
            577306: '4828',
            577311: '+ 12',
            577318: '+ 12',
            577325: '128',
            577332: '+ 20',
            577355: '== 6',
            577357: '5A79D0',
            577358: '829260',
            577359: '830890',
        },
    )
    sites = {0: (0x80F0E4, 0x80F0F3), 3: (0x80F12A, 0x80F139), 4: (0x80F170, 0x80F17F), 6: (0x80F1B3, 0x80F1C2)}
    lines = table('輸入 byte', '分支', '寫 4740', '寫 4748', 'text_players', '寫 4760')
    for tag in range(7):
        addr = c.u32(0x80F324 + 4 * tag)
        write, key = sites.get(tag, (None, None))
        require(addr == (write - 3 if write else 0x80F1F1), '8711 switch')
        label, line, value = translated(c, sc, key) if key else ('', None, '')
        kind, other, layout = from8711(tag)
        record(
            'room-8711',
            tag,
            f'{addr:X}',
            kind,
            other,
            f'{write:X}' if write else '',
            f'{key:X}' if key else '',
            label,
            line,
            value,
            layout,
        )
        lines.append(
            row(
                tag,
                f'{addr:X}',
                kind if kind is not None else '–',
                other if other is not None else '–',
                value or '–',
                layout,
            )
        )
    return [
        '## 收件另找寫入位置',
        '',
        '8751 取一個 byte 到 S+224，再 `831840 → 829260`。6090 取四個 byte 比零後寫 **S+1641**，再到 `82BA60`。這是兩個獨立入口，沒有從 8750、6089 推定回送。',
        '',
        '8711 `80F040` 先存一個 byte 到 I+4828。– 指這次分支沒寫，不是設定 0。',
        *lines,
        '',
        '**6 寫的是 I+4748**（4728+20），不是 I+4740（4728+12）。接著 6 走 `5A79D0(1)`，其他走 `(0)`，再 `829260 → 830890`。不能把輸入 6 當成這裡把容量改為 6。參見[同址的其他來源](room-settings.md)。',
    ]


def report(c, sc, routes, record, check):
    document(
        'options',
        '人數、地圖與觀戰箭頭',
        (arrows(c, sc, record), choices(c, record), option3(c, record), responses(c, sc, routes, record)),
        check,
    )
