"""Index the two local flag arrays. Do not assume their read and write operations are inverses."""

import re
from collections import Counter
from typing import NamedTuple

from client import ROOT, instructions, publish, require, row, table

UNPACK, PACK, FIRST = 0x5B9560, 0x5BA950, 0x5B9F40
# PE switch-table VA, number of entries, common exit/default
BOUNDS = {UNPACK: (0x5B9F24, 5, 0x5B9F1D), PACK: (0x5BB910, 5, 0x5BB908), FIRST: (0x5BA940, 4, 0x5BA935)}
TABLES = {
    'skill-flags': 'array slot roomOff playerOff mode bit testVA writeVA readVA orVA readCline reportCline shopRow title preview reads',
    'ai-flags': 'luaLine label bit mask lubNames queryVA index playerOff',
}


class Flag(NamedTuple):
    slot: int
    bit: int | None
    test: int
    op: int


def slot_of(expr, reg):
    m = re.fullmatch(rf'byte ptr \[{reg}(?: \+ (\w+))?\]', expr)
    require(m, f'not a flag byte: {expr}')
    return int(m[1] or '0', 0)


def bit_of(ins, reg):
    lhs, raw = ins.split(', ')
    mask = int(raw, 0)
    require(lhs == reg and 0 < mask < 2**32 and mask.bit_count() == 1, f'not a single bit: {ins}')
    return mask.bit_length() - 1


def load(ins, src):
    dst, operand = ins[2].split(', ')
    require(ins[1] == 'mov' and operand == f'dword ptr [{src}]', f'load at {ins[0]:X}')
    return dst


def test_bit(code, i, first):
    """AND mask; skip a byte write (5B9560), or return the slot number (5B9F40)."""
    pc, op, arg = code[i + 1]
    reg = load(code[i], 'ebp + 8' if first else 'ebp + 0xc')
    require(op == 'and' and code[i + 2][1:] == ('je', hex(code[i + 5][0])), f'bit guard {pc:X}')
    bit = bit_of(arg, reg)
    if first:
        val = code[i + 3]
        require(code[i + 4][1:] == ('jmp', '0x5ba938'), 'mask query exit')
        slot = 0 if val[1:] == ('xor', 'eax, eax') else int(val[2].removeprefix('eax, '), 0)
        return Flag(slot, bit, pc, val[0])
    dst = load(code[i + 3], 'ebp + 8')
    write = code[i + 4]
    require(write[1] == 'mov' and write[2].endswith(', 1'), f'flag write {pc:X}')
    return Flag(slot_of(write[2][:-3], dst), bit, pc, write[0])


def test_byte(code, i):
    """CMP byte,1; either OR one bit into the word or copy it to itself (three slots)."""
    ptr = load(code[i], 'ebp + 8')
    pc, op, arg = code[i + 1]
    name, src = arg.split(', ')
    slot = slot_of(src, ptr)
    require(
        op == 'movzx' and code[i + 2][1:] == ('cmp', name + ', 1') and code[i + 3][1] == 'jne',
        f'byte guard {pc:X}',
    )
    out = load(code[i + 4], 'ebp + 0xc')
    if code[i + 6][1] == 'or':
        val = load(code[i + 5], out)
        bit = bit_of(code[i + 6][2], val)
        dest = load(code[i + 7], 'ebp + 0xc')
        j = i + 8
    else:
        dest = out
        val = load(code[i + 6], load(code[i + 5], 'ebp + 0xc'))
        bit = None
        j = i + 7
    require(
        code[j][1:] == ('mov', f'dword ptr [{dest}], {val}') and code[i + 3][2] == hex(code[j + 1][0]),
        f'word update {pc:X}',
    )
    return Flag(slot, bit, pc, code[i + 6][0] if bit is not None else code[j][0]), j + 1


def pe_modes(c, fn):
    table_va, count, end = BOUNDS[fn]
    code = c.asm(fn)
    pos = {va: i for i, (va, _, _) in enumerate(code)}
    starts = [pos[c.u32(table_va + 4 * i)] for i in range(count)] + [pos[end]]
    require(starts == sorted(set(starts)), f'switch order {fn:X}')
    modes = []
    for mode in range(count):
        i, stop = starts[mode : mode + 2]
        flags = {}
        while i < stop:
            if code[i][1:] == ('jmp', hex(end)):
                i += 1
                break
            if fn == PACK:
                f, i = test_byte(code, i)
            else:
                f = test_bit(code, i, fn == FIRST)
                i += 5
            require(f.slot not in flags and 0 <= f.slot < 84, f'slot {fn:X}/{mode}: {f.slot}')
            if f.bit is not None:
                bank = mode % 2 if fn == FIRST else mode % 3
                require(f.slot == 32 * bank + f.bit, f'{fn:X}/{mode}: {f}')
            flags[f.slot] = f
        require(i == stop and flags, f'incomplete mode {fn:X}/{mode}')
        if fn == FIRST:
            require(list(flags) == sorted(flags), 'mask test order')
        modes.append(flags)
    return modes


def listing(c, fn):
    """Independent C slot census. Hex-Rays merges cases 0 and 3, unlike the PE."""
    out = {}
    noops = set()
    mode = None
    for n in range(c.line[fn], c.stops[fn]):
        s = c.lines[n].strip()
        if case := re.fullmatch(r'case (\d+)u?:', s):
            mode = int(case[1])
            out[mode] = {}
        if mode is None:
            continue
        if fn == UNPACK:
            match = re.fullmatch(r'(?:\*a1|a1\[(\d+)\]) = 1;', s)
        else:
            match = re.fullmatch(
                r'(?:if \( (?:\*a1|a1\[(\d+)\]) == 1 \)|result = \(unsigned __int8\)a1\[(\d+)\];)', s
            )
        if match:
            slot = next((int(x) for x in match.groups() if x), 0)
            require(slot not in out[mode], f'duplicate flag L{n}')
            out[mode][slot] = n
            if c.lines[n + 1].strip() == '*a2 = *a2;':
                noops.add(slot)
    require(set(out) == set(range(5)) and not out[0], 'expected shared C case 0/3')
    out[0] = out[3]
    return out, noops


def verify(c):
    instructions(
        c,
        {
            0x5B956F: 'cmp dword ptr [ebp - 8], 4',
            0x5B957C: 'jmp dword ptr [ecx*4 + 0x5b9f24]',
            0x5BA95C: 'mov dword ptr [eax], 0',
            0x5BA968: 'cmp dword ptr [ebp - 8], 4',
            0x5BA975: 'jmp dword ptr [edx*4 + 0x5bb910]',
            0x5B9F4F: 'cmp dword ptr [ebp - 8], 3',
            0x5B9F5C: 'jmp dword ptr [ecx*4 + 0x5ba940]',
            0x5BA935: 'or eax, 0xffffffff',
            0x9EF60B: 'mov esi, dword ptr [eax + 0x64]',
            0x9EF60E: 'push 3',
            0x9EF629: 'call 0x5b9f40',
            0x9EF62E: 'mov al, byte ptr [esi + eax + 0x2a0]',
            0xA12BB9: 'push 0x40',
            0xA12BBE: 'add ecx, 0x2e8',
            0xA12BCB: 'add edx, 0x2a0',
            0xA12BE1: 'call 0x5b9410',
            0xA12BE8: 'push 0x54',
            0xA12BED: 'add ecx, 0x328',
            0xA12BFA: 'add edx, 0x2e0',
            0xA12C10: 'call 0x5b9410',
            0xA2AC76: 'call 0xc6e600',
        },
    )
    for mode, (p, base, call) in enumerate(
        [
            (0x816FE3, 0x816FF2, 0x81701C),
            (0x817021, 0x817030, 0x81705A),
            (0x81705F, 0x81706E, 0x817098),
            (0x81709D, 0x8170AC, 0x8170D6),
            (0x8170DB, 0x8170EA, 0x817114),
        ]
    ):
        instructions(
            c, {p: f'push {mode}', base: 'add edx, ' + hex(808 if mode < 3 else 744), call: 'call 0x5b9560'}
        )
    for mode, p, base, call in [
        (3, 0xA2AA64, 0xA2AA73, 0xA2AA9D),
        (4, 0xA2AAA2, 0xA2AAB1, 0xA2AADB),
        (0, 0xA2AAE0, 0xA2AAEC, 0xA2AB16),
        (1, 0xA2AB1B, 0xA2AB2A, 0xA2AB54),
        (2, 0xA2AB59, 0xA2AB68, 0xA2AB92),
    ]:
        instructions(
            c, {p: f'push {mode}', base: 'add edx, ' + hex(736 if mode < 3 else 672), call: 'call 0x5ba950'}
        )
    require(
        c.xrefs({FIRST})[FIRST] == [0x9EF629] and '"CheckSkill", (int)sub_9EF600' in c.lines[775748], 'AI entry'
    )


def checked_modes(c, fn):
    modes = pe_modes(c, fn)
    lines, noops = listing(c, fn)
    for m, fields in enumerate(modes):
        require(fields.keys() == lines[m].keys(), f'C / PE flags {fn:X}/{m}')
    require(
        {f.slot for fields in modes for f in fields.values() if f.bit is None} == noops,
        'C / PE copied-through slots',
    )
    return modes, lines


def constants(source):
    # Only uncommented global decimal assignments. Do not run Lua or client bytecode.
    for n, line in enumerate(source.splitlines(), 1):
        if m := re.fullmatch(rb'\s*(SKILL_\w+)\s*=\s*(\d+)\s*', line.partition(b'--')[0]):
            value = int(m[2])
            require(0 < value < 2**32 and value.bit_count() == 1, f'Lua flag L{n}')
            yield n, m[1], value.bit_length() - 1


def ai_report(c, record):
    modes = pe_modes(c, FIRST)
    require([len(m) for m in modes] == [32, 32, 32, 30], '5B9F40 modes')
    fields = {f.bit: f for f in modes[3].values()}
    code = (ROOT / 'work_dreamAI/Script/system_const.lua').read_bytes()
    binary = (ROOT / 'dreamAI/script/init.lub').read_bytes()
    rows = []
    for n, raw, bit in constants(code):
        name = raw.decode('ascii')
        hits = binary.count(raw + b'\0')
        f = fields.get(bit)
        slot = f.slot if f else -1
        va = f'{f.test:X}' if f else ''
        rows.append(row(n, name, bit, 1 << bit, hits, va or '–', slot if f else '無', 672 + slot if f else '–'))
        record('ai-flags', n, name, bit, 1 << bit, hits, va, slot, 672 + slot if f else None)
    return (
        [
            '',
            '## 另一套選值：DreamAI `CheckSkill`',
            '',
            '`9EF600` 使用 `5B9F40(mask,3)`，不是 `5B9560(...,3)`。下表只把 `work_dreamAI/Script/system_const.lua` 中未註解的單位元十進常數代入，並查 `dreamAI/script/init.lub` 的原鍵加 NUL 出現次數，不解析執行分支，不保證兩版本等價。',
            'mode 3 由低位往高位，回傳首個被測中位置加 32；跳過 bit 10、14，未命中回 -1。`9EF62E` 直接以索引讀 byte，**不**把 -1 當合法技能槽或預設 false。以下只在有回傳槽時列偏移。',
        ]
        + table('Lua 行', '名稱', 'bit', '數值', 'LUB 字串', '測試 VA', '索引', '+位移')
        + rows
    )


def report(c, shop, previews, reads, record, check):
    verify(c)
    incoming, unpack_lines = checked_modes(c, UNPACK)
    outgoing, pack_lines = checked_modes(c, PACK)
    details = []
    summary = []
    for kind, group, room, player, modes, size in [
        (2, 'S', 744, 672, (3, 4), 64),
        (3, 'F', 808, 736, (0, 1, 2), 84),
    ]:
        require(all(n < size for k, n in shop if k == kind), f'shop outside {group}')
        stats = Counter()
        rows = []
        for slot in range(size):
            m = modes[slot // 32]
            read = incoming[m].get(slot)
            write = outgoing[m].get(slot)
            sets_bit = write and write.bit is not None
            line1 = unpack_lines[m].get(slot)
            line2 = pack_lines[m].get(slot)
            shop_row, name = shop.get((kind, slot), (None, ''))
            preview = previews.get(('D' + str(kind), slot))
            count = len(reads[player + slot])
            stats['in'] += bool(read)
            stats['out'] += bool(sets_bit)
            stats['copy'] += bool(write and not sets_bit)
            stats['shop'] += bool(shop_row)
            stats['preview'] += bool(preview)
            field = f'{write.op:X}' if sets_bit else ('原值' if write else '–')
            record(
                'skill-flags',
                group,
                slot,
                room + slot,
                player + slot,
                m,
                slot % 32,
                f'{read.test:X}' if read else '',
                f'{read.op:X}' if read else '',
                f'{write.test:X}' if write else '',
                f'{write.op:X}' if sets_bit else '',
                line1,
                line2,
                shop_row,
                name,
                preview[0].name if preview else '',
                count,
            )
            rows.append(
                row(
                    slot,
                    room + slot,
                    player + slot,
                    f'{m}:{slot % 32}',
                    f'{read.op:X}' if read else '–',
                    field,
                    count,
                    shop_row or '–',
                    name or ('空' if shop_row else '–'),
                    '✓' if preview else '–',
                )
            )
        summary.append(
            row(group, size, stats['in'], stats['out'], stats['copy'], stats['shop'], stats['preview'])
        )
        details += (
            ['', f'## {group} · {size} bytes，旁列 Kind {kind} 同號', '']
            + table('槽', 'R+', 'P+', 'mode:bit', '寫 1', 'OR', '讀點', '表列', '同號名稱', '選名')
            + rows
        )
    out = (
        [
            '# 房間與場上的技能旗標',
            '',
            '[判讀與位移](../gameplay.md) · [能力值](abilities.md) · [技能預覽](previews.md) · [主線流程](../flows.md)',
            '',
            'R 是 `816B00` 找到的名單列，P 是 `A11CB0` 的場上紀錄。`5B9560` 按 AND 測試寫入 1；`5BA950` 在旗標 byte 為 1 時才 OR 至輸出。表內列操作 VA，非執行次數。兩方向獨立走 PE 表並核對 C 涉及的槽集合，讀寫**不完全對稱**。',
            '– 是未見操作，「原值」是測完又把同一字寫回去，沒有 OR。讀點是限定範圍內從 ECX 儲存槽取 `+1256` 再取 P+ 的相鄰指令數，非所有用途。',
            'S／F 是這份分析的簡記，分別由 NPC 的 skill／freestyle 路徑旁證。後三欄只按同號連接 `SkillShop.txt` 與 `445B00`，**不是**所有模式的技能編號轉換規格。',
        ]
        + table('陣列', '槽', '寫入 1', 'OR', '原值', '有表列', '有選名')
        + summary
        + details
        + ai_report(c, record)
    )
    publish('skill-flags.md', out, check)
    return incoming
