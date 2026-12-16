"""Physical defaults → configurable pairs → Win32 input object, not an input driver."""

import re
from itertools import product

from client import BASE, instructions, require, row, single, table
from creation_ui import witnesses
from opening_probe import compact, sites, string
from passing_probe import document, hx, indexed, ins, literal, slots
from room_probe import at

TABLES = {
    'passing-bindings': 'rank first second matchVA matchLine',
    'passing-keys': 'letter slot offset default setVA labelVA path pathVA loadVA okVA',
    'passing-down': 'letter slot compareVA writeVA inputOffset downVA upVA down up normal alt',
    'passing-window': 'inner128 inner129 elapsed124 held44 step action result124 result129',
}
# Slot in I+4860, raw code, write to U+32+normal (high bit), press/release and two U.v5 arguments.
KEYS = {
    'Q': (16, 16, 0xB2BF23, 0xB2CF10, 0xB2D0A0, 16, 26),
    'E': (18, 18, 0xB2BF7E, 0xB2CEC0, 0xB2D000, 15, 27),
    'Z': (20, 44, 0xB2BFD9, 0xB2CF60, 0xB2D0C0, 17, 28),
    'C': (22, 46, 0xB2C033, 0xB2CFB0, 0xB2D0E0, 18, 29),
}
ORDER = (32, 34, 36, 38, 40, 42, 44, 46, 48, 24, 8, 10, 12, 16, 18, 20, 22, 14, 26, 28, 30, 0, 2, 4, 6)


def match(code, mapping):
    if code != 255:
        for first in ORDER:
            if code in mapping[first : first + 2]:
                return first
    return None


def press_s(inner128, inner129, elapsed):
    """B2CD40 alone, F != 64. Return U.v5 arg (or None), U+124 and U+129."""
    if inner128:
        return 25, elapsed, inner129
    if elapsed <= 0:
        return 30, elapsed, 1
    if elapsed <= single(0.2):
        return 31, 0.0, 0
    return None, elapsed, inner129


def tick_s(armed, elapsed, held, dt):
    if armed:
        elapsed = single(elapsed + dt)
        if elapsed > single(0.2):
            return 12 if held else None, 0.0, 0
    return None, elapsed, armed


def readers(c, record):
    calls = sites(c, 0xB2B430, 0xB2CB60)
    lines = [n for n in range(c.line[0xB2B430], c.stops[0xB2B430]) if 'sub_B2CB60(' in c.lines[n]]
    for rank, (pc, n, key) in enumerate(zip(calls, lines, ORDER, strict=True), 1):
        code, i = at(c, pc)
        pushes = [z for _, op, z in code[i - 9 : i] if op == 'push']
        require(len(pushes) == 3 and [int(x, 0) for x in pushes[:2]] == [key + 1, key], hx(pc))
        witnesses(c, {n: f', {key}, {key + 1})'})
        record('passing-bindings', rank, key, key + 1, hx(pc), n)
    return dict(zip(ORDER, calls, strict=True))


def binding(c, slot, stem):
    """One option slot, shared by the pass and movement key reports."""
    dest = 4860 + 4 * slot

    # Identify by destination, not by XML order: the camera pairs come before the skills in 5AA590.
    def stores(fn, dest):
        return [
            v
            for v, op, z in c.asm(fn)
            if op == 'mov' and re.fullmatch(rf'dword ptr \[e.. \+ {dest:#x}\], eax', z)
        ]

    (a,) = stores(0x5AA590, dest)
    (b,) = stores(0x77B7F0, dest)
    seq, i = at(c, a)
    pathva = next(pc for pc, op, z in reversed(seq[:i]) if op == 'push' and z.startswith('0x108'))
    path = string(c, pathva, True)
    require(path == f'root/key/{stem}_{slot % 2 + 1}', path)
    require(ins(c, b, -1)[2].endswith(f'+ {4 * (slot + 5):#x}]'), hx(b))
    return dest, path, pathva, a, b


def labels(c, queries, record):
    rows = []
    for letter, (first, raw) in {
        'S': (10, 31),
        'D': (12, 32),
        'F': (24, 33),
        **{k: v[:2] for k, v in KEYS.items()},
    }.items():
        code = indexed(c, 0x550534, raw - 2, 0x55067C)
        _, op, arg = ins(c, code)
        require(op == 'mov' and arg.startswith('dword ptr [ebp - 4], '), hx(code))
        pos = int(arg.split(', ')[1], 0) - BASE
        require(c.pe[pos : pos + 2] == letter.encode() + b'\0', '550060 key label')
        set_va = 0x5AA7E3 + 8 * first
        require(ins(c, set_va)[2].endswith(f'+ {4860 + 4 * first:#x}], {raw:#x}'), letter)
        for slot in (first, first + 1):
            dest, path, pathva, a, b = binding(c, slot, f'skill_{letter.lower()}')
            record(
                'passing-keys',
                letter,
                slot,
                dest,
                raw if slot == first else 255,
                hx(set_va if slot == first else 0x5AA7D0),
                hx(code) if slot == first else '',
                path,
                hx(pathva),
                hx(a),
                hx(b),
            )
            rows.append(
                row(
                    letter,
                    slot,
                    dest,
                    raw if slot == first else 255,
                    f'`{path[9:]}`',
                    hx(a),
                    hx(b),
                    hx(queries[first]),
                )
            )
    return rows


def verify(c):
    slots(c, 0x10B9FCC, {15: 0xB25020})
    slots(c, 0x10BA114, {18: 0xB26920})
    slots(c, 0x10BA3D8, {3: 0xB2B0C0, 4: 0xB2B2E0, 5: 0xB2B330, 6: 0xB2B380, 9: 0xB2B430})
    instructions(
        c,
        {
            0x5AA7D0: 'mov dword ptr [eax + edx*4 + 0x12fc], 0xff',
            0x55007E: 'sub ecx, 2',
            0x550087: 'cmp dword ptr [ebp - 0x12c], 0xfd',
            0x55009D: 'movzx eax, byte ptr [edx + 0x55067c]',
            0x5500A4: 'jmp dword ptr [eax*4 + 0x550534]',
            0x77B07D: 'cmp dword ptr [ebp - 4], 0x38',
            0x77B0A3: 'mov edx, dword ptr [esi + edx*4 + 0x12fc]',
            0x77B141: 'call 0x550060',
            0xB2557E: 'mov eax, dword ptr [edx + 0x48]',
            0xB2558C: 'mov dword ptr [ecx + 0x30], edx',
            0xB2502A: 'mov eax, dword ptr [eax + 0x30]',
            0xB26968: 'call 0xb2ada0',
            0xB2ADDB: 'mov dword ptr [ecx], 0x10ba3d8',
            0xB2CB69: 'cmp dword ptr [ebp + 8], 0xff',
            0xB2CB8F: 'add ecx, 0x1278',
            0xB2CBA1: 'cmp ecx, dword ptr [eax + edx*4 + 0x84]',
            0xB2CBB3: 'cmp ecx, dword ptr [eax + edx*4 + 0x84]',
            0xB2B2E9: 'cmp dword ptr [ebp + 8], 0x3c',
            0xB2B2FD: 'mov byte ptr [eax + 0x20], 0',
            0xB2B339: 'cmp dword ptr [ebp + 8], 0x3c',
            0xB2B34D: 'mov byte ptr [eax + 0x20], 1',
            0xB2B387: 'cmp dword ptr [ebp + 8], 0x3c',
            0xB2B39D: 'movzx eax, byte ptr [eax + 0x20]',
            0x4D4494: 'call 0x581170',
            0x4D44B8: 'mov eax, dword ptr [edx + 0x3c]',
            0x4D44CC: 'mov edx, dword ptr [eax + 0x18]',
            0x541B89: 'mov eax, dword ptr [edx + 0x3c]',
            0x541BE2: 'mov edx, dword ptr [eax + 0x10]',
            0xB2BC01: 'cmp dword ptr [ecx + 0x1284], 0x40',
            0xB2BC08: 'jne 0xb2bd1e',
            0xB2BD34: 'mov byte ptr [eax + 0x2c], dl',
            0xB2BD45: 'call 0xb2cd40',
            0xB2BD4F: 'call 0xb2cde0',
            0xB2BEDA: 'call 0xb2ce20',
            0xB2CE3D: 'mov byte ptr [ecx + 0x80], 1',
            0xB2CD4A: 'movzx ecx, byte ptr [eax + 0x80]',
            0xB2CD55: 'push 0x19',
            0xB2CD6F: 'mov byte ptr [ecx + 0x80], 0',
            0xB2CD7B: 'fld dword ptr [edx + 0x7c]',
            0xB2CD8E: 'mov byte ptr [eax + 0x81], 1',
            0xB2CD95: 'push 0x1e',
            0xB2CDAC: 'fcomp qword ptr [0x107ddb8]',
            0xB2CDB9: 'push 0x1f',
            0xB2CDD3: 'mov byte ptr [ecx + 0x81], 0',
            0xB2CDE7: 'push 0xc',
            0xB2CDF6: 'push 0x1e',
            0xB2CE05: 'push 0x19',
            0xB2B0DB: 'cmp dword ptr [ebp - 4], 2',
            0xB2B0EB: 'movzx edx, byte ptr [ecx + 0x80]',
            0xB2B100: 'fld dword ptr [ecx + eax*4 + 0x78]',
            0xB2B10D: 'fstp dword ptr [eax + edx*4 + 0x78]',
            0xB2B11B: 'fcomp qword ptr [0x107ddb8]',
            0xB2B126: 'jne 0xb2b183',
            0xB2B130: 'fstp dword ptr [ecx + eax*4 + 0x78]',
            0xB2B13A: 'mov byte ptr [edx + 0x80], 0',
            0xB2B16C: 'movzx ecx, byte ptr [eax + 0x2c]',
            0xB2B174: 'push 0xc',
            0xB2B17E: 'mov edx, dword ptr [eax + 0x14]',
        },
    )
    witnesses(
        c,
        {
            304131: '< 56',
            304132: 'i + 4860] = 255',
            304141: '+ 1231) = 16',
            255076: '"Q"',
            513626: '4 * Value + 4860',
            513889: '"button_ok"',
            513912: '+ 4924)',
            942316: '12',
            942520: '12',
            945935: '32',
            946243: 'this + 48',
            946648: '4 * a3 + 132',
            946735: '30)',
            945847: '12)',
        },
    )
    require(
        literal(c, 0xB2B11B) == literal(c, 0xB2CDAC) == ('fcomp', 0x107DDB8, 'd', single(0.2)), 'two windows'
    )


def downs(c, queries, record):
    for letter, (key, raw, store, down, up, normal, alt) in KEYS.items():
        begin = queries[key]
        press, release = [
            (pc, t)
            for pc, o, z in c.asm(0xB2B430)
            if begin < pc < begin + 82 and o == 'call' and z.startswith('0x')
            for t in [int(z, 0)]
        ]
        require((press[1], release[1]) == (down, up), letter)
        require(re.search(rf'\+ {32 + normal:#x}\], [acd]l$', ins(c, store)[2]), hx(store))
        instructions(
            c,
            {
                down + 10: 'movzx ecx, byte ptr [eax + 0x80]',
                down + 19: f'je {down + 56:#x}',
                down + 21: f'push {alt:#x}',
                down + 31: 'mov edx, dword ptr [eax + 0x14]',
                down + 47: 'mov byte ptr [ecx + 0x80], 0',
                down + 56: f'push {normal:#x}',
                down + 66: 'mov edx, dword ptr [eax + 0x14]',
                up + 7: f'push {normal:#x}',
                up + 17: 'mov eax, dword ptr [edx + 0x10]',
            },
        )
        record(
            'passing-down',
            letter,
            key,
            hx(begin),
            hx(store),
            32 + normal,
            hx(press[0]),
            hx(release[0]),
            hx(down),
            hx(up),
            normal,
            alt,
        )
        yield row(letter, raw, 32 + normal, hx(down), normal, alt, hx(up))


def report(c, record, check):
    verify(c)
    queries = readers(c, record)
    pairs = [
        '## 先找可改的兩格',
        '',
        '`5AA590` L304131–304160 先將 I+4860 起 56 個 dword 設為 255，再填第一格。名稱來自 `550060` 兩級跳表，設定路徑取 PE 的 UTF-16LE 字串。I 是系統 v23 所得物件。`77AFE0` 複製 56 格到選項物件，`77B7F0` 的 button_ok 另有寫回。**以下是初值，不是某一台機器的現值。**',
        *table('鍵名', '格 i', 'I+', '初值', 'root/key/ 下', '設定寫點', '確定寫點', '成對測試'),
        *labels(c, queries, record),
        '',
        '`B2CB60` 先排除輸入 255，比對 `I+4728+132+4i`。`B2B430` L946021–946480 這串 if / else if 有 25 對，依 `passing-bindings.tsv` 的 rank 測，並非數字順序。若先前一對已匹配，後面同值不再查。',
    ]
    events = [
        '## 設定位、狀態 byte 與動作參數',
        '',
        'U 是系統 v15 取到的輸入物件（`B25020`，+48）。以工廠 v18 `B26920` 建立、`10BA3D8` 這張 Win32 表為準。v9 讀 20 B 步進的資料，先存 `+4 & 0x80`，再分呼下列兩個函式。按下呼 v5，放開對通常號呼 v4。',
        *table('初值名', '初值', 'U+', '按下函式', 'U+128=0', 'U+128≠0', '放開函式'),
        *downs(c, queries, record),
        '',
        '- 在這些小於 60 的編號，v5 `B2B330` 寫 1、v4 `B2B2E0` 寫 0 到 U+32+號，並各排一筆。v6 `B2B380` 直接取 byte。**原高位與通常號共用同一格**；U+128 非零時，改呼 26…29 並清 +120、+128，不見順手清掉原高位。不能只憑改呼號就說通常測試一定為假。',
        '- C.v85 `4D4460` 過 `581170` 才測 v6 非零。`541B60` 在 C+1384=1 時用 v4 清，另臂是 C+2420 起的欄。見[同一輪測哪些號](passing-inputs.md)。',
        '',
        '[F 鍵](passing-signal.md)另外看 19、32。',
        '',
        '## S 不必然立刻呼 12',
        '',
        'F≠64 時，D 的 `B2CE20` 可設 +128。S 先存 U+44；按下走 `B2CD40`：+128 非零走 25 且清 +120、+128；否則 +124≤0 設 +129 走 30，0<+124≤0.2 走 31 清 +124、+129。放開 `B2CDE0` 清 12、30、25。F=64 的另臂見 L946141–946181。',
        '',
        '`B2B0C0` 另輪詢兩格。第二格 +129 非零才累加 +124，**嚴格大於**存成 float 的 0.2 才清兩值，且 U+44 仍非零才呼 v5(12)。這是一次更新的條件，並不否認按下時原本就可能有非零 U+44。`passing-window.tsv` 將按下和更新分開，空 action 表示這一步沒有 v5。',
    ]
    for a, b, t in product((0, 1), (0, 1), map(single, (0, 0.1, 0.2, 0.21))):
        examples = [(1, '按下', press_s(a, b, t))]
        examples.extend((held, '更新+0.1', tick_s(b, t, held, single(0.1))) for held in (0, 1))
        for held, step, (op, end, armed) in examples:
            record('passing-window', a, b, compact(t), held, step, op, compact(end), armed)
    document('keys', '預設 Q 是第 16 格，E 卻不是第 15 格', [pairs, events], check)
