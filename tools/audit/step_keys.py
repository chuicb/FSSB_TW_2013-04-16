"""One physical event can restore multiple axes. Keep queued edges and the held-byte poll separate."""

from itertools import product

from client import BASE, instructions, require, row, single, table
from creation_ui import csv, text, witnesses
from opening_probe import compact, sites, string
from opening_toss import PRIORITY
from passing_finish import select
from passing_keys import ORDER, binding
from passing_probe import hx, indexed, ins, slots
from step_probe import document, reals

TABLES = {
    'step-keys': 'action slot I path loadVA okVA raw setVA labelVA key textLine label matchVA maskVA writeVA U',
    'step-edges': 'action rank edge pushVA callVA inputSlot event argument',
    'step-chords': 'mask held action down clear events after poll83',
    'step-sequence': 'example index key down before events after poll83',
}
# Input number: configurable pair, build default, path stem, high bit test and first store.
KEYS = {
    3: (0, 200, 'move_up', 0xB2C33F, 0xB2C348),
    4: (2, 208, 'move_down', 0xB2C476, 0xB2C47E),
    5: (4, 203, 'move_left', 0xB2C5AC, 0xB2C5B4),
    6: (6, 205, 'move_right', 0xB2C6E2, 0xB2C6EA),
    43: (30, 57, 'skill_space', 0xB2C2CE, 0xB2C2D7),
}
# On key-down test the orthogonal axes in this order; on key-up also try the opposite axis.
PAIR = {3: ((5, 7), (6, 8)), 4: ((5, 9), (6, 10)), 5: ((3, 7), (4, 9)), 6: ((3, 8), (4, 10))}
OPPOSITE = {3: 4, 4: 3, 5: 6, 6: 5}


def transition(held, key, down):
    """B2B430, successful match, no concurrent processing of the U+8 queue. Only zero/nonzero matters."""
    require(key in KEYS, 'direction or Space')
    keys = set(held)
    if down:
        keys.add(key)
        event = next((diag for other, diag in PAIR.get(key, ()) if other in keys), key)
        keys.add(event)
        return (), (event,), keys
    keys.discard(key)
    clear = tuple(diag for _, diag in PAIR.get(key, ()) if diag in keys)
    keys.difference_update(clear)
    restored = tuple(
        i for i in (*[axis for axis, _ in PAIR.get(key, ())], OPPOSITE.get(key)) if i is not None and i in keys
    )
    return clear, restored or (-key,), keys


def held_183(elapsed, latched, dt):
    """U.v3 while U+87 is set, using the constructor limit. Negative ids denote v4 calls."""
    elapsed = single(single(elapsed) + single(dt))
    fire = not latched and elapsed > single(0.3)
    return elapsed, latched or fire, tuple(-key for key in range(3, 11)) if fire else ()


def edges(c, code, key, lo, hi, record):
    pushes = []
    for i, (v, op, arg) in enumerate(code):
        if lo <= v < hi and op == 'call':
            pc, kind, value = code[i - 5]
            fn, load, z = code[i - 1]
            slot = int(z.split(' + ')[1][:-1], 0) // 4
            require(
                kind == 'push' and load == 'mov' and z.startswith(f'{arg}, dword ptr [') and slot in (4, 5),
                hx(fn),
            )
            pushes.append(int(value, 0) if slot == 5 else -int(value, 0))
            rank = len(pushes)
            record(
                'step-edges',
                key,
                rank,
                '按' if rank <= (3 if key != 43 else 1) else '放',
                hx(pc),
                hx(v),
                slot,
                1 if slot == 5 else 2,
                int(value, 0),
            )
    expected = [key, -key]
    if key != 43:
        expected = [*(v for _, v in PAIR[key]), key, *(i for i, _ in PAIR[key]), OPPOSITE[key], -key]
        zeros = [
            z
            for pc, o, z in code
            if lo <= pc < hi
            and o == 'mov'
            and z.startswith('byte ptr [e')
            and not z.startswith('byte ptr [ebp')
            and z.endswith('], 0')
        ]
        require(
            [int(z.split(' + ')[1].split(']')[0], 0) - 32 for z in zeros] == [d for _, d in PAIR[key]],
            'direct diagonal clears',
        )
    require(expected == pushes, 'direction events')


def verify(c):
    slots(c, 0x10BA3D8, {3: 0xB2B0C0, 4: 0xB2B2E0, 5: 0xB2B330, 6: 0xB2B380, 9: 0xB2B430})
    reals(c, {0xB2AE01: 0.3})
    instructions(
        c,
        {
            0xB2AE07: 'fstp dword ptr [ecx + 0x84]',
            0xB2AE12: 'fstp dword ptr [edx + 0x88]',
            0xB2AE1B: 'mov byte ptr [eax + 0x8c], 0',
            0xB2B192: 'call 0xb2b1a0',
            0xB2B1AA: 'movzx ecx, byte ptr [eax + 0x57]',
            0xB2B1B0: 'je 0xb2b27e',
            0xB2B1BF: 'fadd dword ptr [ebp + 8]',
            0xB2B1C5: 'fstp dword ptr [eax + 0x88]',
            0xB2B1CE: 'fld dword ptr [ecx + 0x84]',
            0xB2B1D7: 'fld dword ptr [edx + 0x88]',
            0xB2B1E1: 'test ah, 0x41',
            0xB2B1E4: 'jne 0xb2b27e',
            0xB2B1ED: 'movzx ecx, byte ptr [eax + 0x8c]',
            0xB2B1F6: 'jne 0xb2b27e',
            0xB2B277: 'mov byte ptr [ecx + 0x8c], 1',
            0xB2B5FE: 'cmp dword ptr [eax + edx], 0xb7',
            0xB2B605: 'jne 0xb2b657',
            0xB2B614: 'and eax, 0x80',
            0xB2B61C: 'mov byte ptr [ecx + 0x57], al',
            0xB2B628: 'jne 0xb2b652',
            0xB2B62F: 'fstp dword ptr [ecx + 0x88]',
            0xB2B638: 'movzx eax, byte ptr [edx + 0x8c]',
            0xB2B641: 'je 0xb2b652',
            0xB2B646: 'mov byte ptr [ecx + 0x8c], 0',
            0xB2B64D: 'jmp 0xb2caf8',
            0xB2B65A: 'movzx eax, byte ptr [edx + 0x57]',
            0xB2B660: 'je 0xb2b67a',
            0xB2B665: 'movzx edx, byte ptr [ecx + 0x8c]',
            0xB2B66E: 'je 0xb2b67a',
            0xB2B670: 'jmp 0xb2b58c',
        },
    )
    code = c.asm(0xB2B1A0)
    calls = [i for i, (_, op, _) in enumerate(code) if op == 'call']
    for key, i in zip(range(3, 11), calls, strict=True):
        _, load, arg = code[i - 1]
        require(
            code[i - 5][1:] == ('push', hex(key) if key == 10 else str(key))
            and load == 'mov'
            and arg.startswith(code[i][2] + ', ')
            and arg.endswith('+ 0x10]'),
            'B2B1A0 release all axes',
        )
    instructions(
        c,
        {
            0xB2B2FD: 'mov byte ptr [eax + 0x20], 0',
            0xB2B301: 'mov dword ptr [ebp - 8], 2',
            0xB2B315: 'add ecx, 8',
            0xB2B318: 'call 0x9680f0',
            0xB2B34D: 'mov byte ptr [eax + 0x20], 1',
            0xB2B351: 'mov dword ptr [ebp - 8], 1',
            0xB2B365: 'add ecx, 8',
            0xB2B368: 'call 0x9680f0',
            0xB2B39D: 'movzx eax, byte ptr [eax + 0x20]',
            0xB2CAF3: 'jmp 0xb2b58c',
            0xB2CAFF: 'call 0xb2cb10',
            0xB2CB22: 'cmp dword ptr [eax + 0x18], 0',
            0xB2CB36: 'call 0x968060',
            0xB2CB43: 'mov dword ptr [eax], ecx',
            0xB2CB45: 'mov dword ptr [eax + 4], edx',
            0xB2CB4E: 'call 0x583f30',
            0xB2C35F: 'je 0xb2c372',
            0xB2C37B: 'je 0xb2c38e',
            0xB2C495: 'je 0xb2c4a8',
            0xB2C4B1: 'je 0xb2c4c4',
            0xB2C5CB: 'je 0xb2c5de',
            0xB2C5E7: 'je 0xb2c5fa',
            0xB2C701: 'je 0xb2c714',
            0xB2C71D: 'je 0xb2c730',
            0xB2B1DD: 'fcompp',
            0xB2B209: 'call edx',
            0xB2B272: 'call eax',
            0x4D4524: 'call 0x581170',
            0x4D4569: 'mov dword ptr [ecx], 7',
            0x4D466F: 'mov dword ptr [eax], 6',
            0x4D467C: 'mov dword ptr [ecx], 0',
        },
    )
    witnesses(
        c,
        {
            304133: '= 200',
            304148: '= 57',
            945734: '0.3f',
            945856: 'B2B1A0',
            945865: '140',
            945874: ', 10)',
            946006: '183',
            946011: '136',
            946015: 'B2CB10',
            946019: '140',
            945906: '32',
            945907: '= 2',
            945924: '= 1',
            946349: '43',
            946355: '0x80',
            946372: '= 0',
            946387: ', 4)',
            946443: ', 7)',
            946477: ', 5)',
            946514: ', 6)',
            946632: '*a2 =',
            201078: ', 7)',
            201115: '= 6',
        },
    )
    require(
        tuple(int(v, 0) for _, o, v in c.asm(0x4D44F0) if o == 'push' and v[0].isdigit()) == PRIORITY,
        'poll order',
    )


def report(c, sc, record, check):
    verify(c)
    code = c.asm(0xB2B430)
    pairs = dict(zip(ORDER, sites(c, 0xB2B430, 0xB2CB60), strict=True))
    labels = {}
    rows = []
    for key, (first, raw, stem, mask, store) in KEYS.items():
        set_va = 0x5AA7E3 + 8 * first
        require(ins(c, set_va)[2].endswith(f'+ {4860 + 4 * first:#x}], {raw:#x}'), stem)
        require(
            ins(c, mask)[1] == 'and'
            and ins(c, mask)[2].endswith(', 0x80')
            and f'+ {key + 32:#x}]' in ins(c, store)[2],
            stem,
        )
        end = {43: 0xB2C30A, 3: 0xB2C441, 4: 0xB2C577, 5: 0xB2C6AD, 6: 0xB2C7E3}[key]
        edges(c, code, key, store, end, record)
        label_pc = indexed(c, 0x550534, raw - 2, 0x55067C)
        if key != 43:
            label_pc += 8
            name = string(c, label_pc)
            require(name == 'T_KEY_CODE_' + stem[5:].upper(), stem)
            line, label = text(sc, name)
        else:
            name = line = ''
            address = int(ins(c, label_pc)[2].split(', ')[1], 0) - BASE
            label = c.pe[address : address + 10].split(b'\0')[0].decode('ascii')
            require(label == 'Space bar', 'Space label')
        labels[key] = label
        for n in (first, first + 1):
            off, path, _, a, b = binding(c, n, stem)
            record(
                'step-keys',
                key,
                n,
                off,
                path,
                hx(a),
                hx(b),
                raw if n == first else 255,
                hx(set_va if n == first else 0x5AA7D0),
                hx(label_pc),
                name,
                line,
                label,
                hx(pairs[first]),
                hx(mask),
                hx(store),
                32 + key,
            )
        rows.append(row(label, f'{first}、{first + 1}', raw, hx(pairs[first]), hx(store), key + 32, key))
    for mask, key, down in product(range(16), PAIR, (False, True)):
        if bool(mask & 1 << (key - 3)) == down:
            continue
        # Consistent cardinal subsets only. The sequences below carry earlier diagonal bytes too.
        held = [i for i in PAIR if mask & 1 << (i - 3)]
        clear, events, after = transition(held, key, down)
        record(
            'step-chords',
            mask,
            csv(held),
            key,
            int(down),
            csv(clear),
            csv(events),
            csv(sorted(after)),
            select(True, after),
        )
    sequences = []
    for example, actions in [
        ('斜向', (3, 5, -3, -5)),
        ('相反', (4, 3, -4, -3)),
        ('三鍵', (4, 3, 5, -5, -4, -3)),
        ('加速', (3, 43, -3, -43)),
    ]:
        held = set()
        for index, edge in enumerate(actions, 1):
            key = abs(edge)
            _, events, after = transition(held, key, edge > 0)
            poll = select(True, after)
            record(
                'step-sequence',
                example,
                index,
                key,
                int(edge > 0),
                csv(sorted(held)),
                csv(events),
                csv(sorted(after)),
                poll,
            )
            if example != '加速':
                sequences.append(
                    row(
                        example,
                        index,
                        labels[key] + ('按下' if edge > 0 else '放開'),
                        csv(events),
                        csv(sorted(after)) or '—',
                        poll or '—',
                    )
                )
            held = after
    expiry = []
    elapsed, latched = 0, False
    for i in range(1, 6):
        elapsed, latched, events = held_183(elapsed, latched, 0.1)
        expiry.append(row(i, compact(elapsed), int(latched), csv(events) or '—'))
    document(
        'keys',
        '方向鍵：放開 ↑，為什麼排入的卻是按下 ←？',
        [
            [
                '## 先有設定格，才有動作號',
                '',
                '沿用[輸入物件 U](passing-keys.md)。`5AA590` 的預設值不等於目前按鍵配置；另一格初值皆 255。按 `I+4860+4×格` 找讀入及選項寫回點。`550060` 的四個方向鍵查 `text.txt` 第 2880…2883 行，空白鍵是直接字串。',
                *table('鍵名', '兩格', '初值', '測成對', '先寫 VA', 'U+', '號'),
                *rows,
            ],
            [
                '## 通知和輪詢是不同的觀察',
                '',
                '`B2B430` 正常分支先把事件高位 0x80 或 0 寫進單向格。U.v5 會置 **1**，排 `(1,號)`；U.v4 清 0，排 `(2,號)`。兩處皆交 U+8。下表用正負表示兩類，**不是傳了負的號碼**。U.v6 讀的是當前 byte；`B2CB10` 另從 U+8 取一對，並非重讀這個 byte。',
                *table('例', '步', '輸入', '排入', '非零號', '角色 v83'),
                *sequences,
                '',
                '只列本次事件到下一次按放之前、沒有其他人消耗或清格的例子。斜向 7…10 依序是 ↑←、↑→、↓←、↓→。按下時只取第一個垂直軸命中項；放開時直接清兩個相關斜格，**不排它們的放開**，逐項重排其餘方向，全無才排自己的放開。',
                '',
                '因此三鍵例第 4 步會排 3、4，角色 [v83](passing-finish.md) 此刻若有本機資格仍讀到 3。它按 7、8、9、10、3、4、5、6 試，不以佇列末項決定。`step-chords` 列初始只有四單向格的 64 種單步；`step-sequence` 才延續上一列的斜格。',
            ],
            [
                '## 另一路會連沒按的方向也排放開',
                '',
                '`B2B5FE` 先比原始值 **183**，不是查出動作號 183。按下置 U+87；往後 [U.v3](step-dispatch.md) 內的 `B2B192 → B2B1A0` 累 U+136。以下沿用 U+132 建構值 .3，每次加 float(.1)，期間不放開。',
                *table('更新', 'U+136', 'U+140', '排入'),
                *expiry,
                '',
                '嚴格超過且 U+140 還是 0 才連呼八次 v4，清 3…10 並各排一次，然後設 1，未清 43。兩旗同時非零時，`B2B670` 跳過其他原始事件的配對。放開 183 清 U+87、+136；若 +140 已設，清掉後直接轉 `B2CB10` 取一筆。',
            ],
        ],
        check,
    )
