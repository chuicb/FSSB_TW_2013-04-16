"""Group 21 pushes: 43 C expressions represent 64 physical L.v32 calls. Keep late 3/9 as one site."""

import re
from typing import NamedTuple

from client import instructions, require, row, table
from creation_ui import witnesses
from opening_probe import sites
from passing_launch import Flow
from passing_probe import hx
from steal_probe import APPLY, TRY, document

TABLES = {
    'steal-sites': 'route result callVA Cline F39 remainder group no other home value addressVA loadVA targetVA numberVA',
    'steal-defs': 'route result callVA field home storeVA source',
    'steal-skill': 'array slot mode bit P testVA setVA row name fn readVA drawVA no0 no1',
    'steal-increments': 'field readVA incrementVA writeVA',
}


class Arm(NamedTuple):
    variable: int  # IDA vN for the fifth argument, not an offset
    target: bool
    value: str
    calls: tuple  # F39 present/0, present/1, absent. A single entry for the late 3/9 call.


ARMS = {
    ('過三', '近'): Arm(118, True, '1或5…7', (0x51B693,)),
    ('過三', '遠'): Arm(117, False, '0', (0x51B74D, 0x51B7B3, 0x51B813)),
    ('過三未列', '略過'): Arm(115, False, '0', (0x51B8CD, 0x51B933, 0x51B993)),
    ('背框', '雙過'): Arm(102, True, '1', (0x51BF4C, 0x51BFBA, 0x51C01F)),
    ('背框', '次未過'): Arm(100, True, '2…4', (0x51C0DA, 0x51C148, 0x51C1AD)),
    ('背框', '首未過'): Arm(98, False, '0', (0x51C258, 0x51C2C4, 0x51C327)),
    ('背框', '遠'): Arm(96, False, '0', (0x51C3ED, 0x51C459, 0x51C4BC)),
    ('背框', '方位外'): Arm(94, False, '0', (0x51C582, 0x51C5EE, 0x51C651)),
    ('假動作', '雙過'): Arm(83, True, '1', (0x51CAA5, 0x51CB13, 0x51CB78)),
    ('假動作', '次未過'): Arm(81, True, '2…4', (0x51CC33, 0x51CCA1, 0x51CD06)),
    ('假動作', '首未過'): Arm(79, False, '0', (0x51CDB1, 0x51CE1D, 0x51CE80)),
    ('假動作', '遠'): Arm(77, False, '0', (0x51CF46, 0x51CFB2, 0x51D015)),
    ('假動作', '方位外'): Arm(75, False, '0', (0x51D0DB, 0x51D147, 0x51D1AA)),
    ('滑停', '近'): Arm(71, True, '1', (0x51D335, 0x51D3A3, 0x51D408)),
    ('滑停', '遠'): Arm(69, True, '0', (0x51D4D0, 0x51D53E, 0x51D5A3)),
    ('一般', '雙過'): Arm(55, True, '1', (0x51DD9D, 0x51DE0B, 0x51DE70)),
    ('一般', '次未過'): Arm(53, True, '2…4', (0x51DF2B, 0x51DF99, 0x51DFFE)),
    ('一般', '首未過'): Arm(51, True, '0', (0x51E0AB, 0x51E119, 0x51E17E)),
    ('一般', '遠'): Arm(49, True, '0', (0x51E246, 0x51E2B4, 0x51E319)),
    ('未列', '略過'): Arm(47, False, '0', (0x51E3DF, 0x51E44B, 0x51E4AE)),
    ('未開', '略過'): Arm(45, False, '0', (0x51E574, 0x51E5E0, 0x51E643)),
    ('無人', '略過'): Arm(43, False, '0', (0x51E709, 0x51E775, 0x51E7D8)),
}


def select(route, result, remainder=None):
    k = route, '近' if route == '過三' and result in ('取', '撥') else result
    arm = ARMS[k]
    if len(arm.calls) == 1:
        require(result in ('取', '撥') and remainder is None, '3/9 no F39')
        return (3 if result == '取' else 9), arm.calls[0]
    require(remainder in (None, 0, 1), 'F39 remainder')
    return (6 if remainder == 1 else 1), arm.calls[2 if remainder is None else remainder]


def c_calls(c):
    out = {}
    for i in range(c.line[TRY], c.stops[TRY]):
        if '+ 1484) + 128))(' not in c.lines[i]:
            continue
        a = [c.lines[i + j].strip().rstrip(',') for j in range(1, 10)]
        require(
            a[:3] == ['*(_DWORD *)(a1 + 1484)', '**(_DWORD **)(a1 + 1256)', '21']
            and a[6:] == ['*(_DWORD *)(a1 + 1212)', '*(_DWORD *)(a1 + 1216)', '*(_DWORD *)(a1 + 1220));'],
            f'L{i} call arguments',
        )
        require(a[4] in ('0', '*(_DWORD *)v128'), f'L{i} other')
        key = int(a[5][1:]), a[3], a[4] != '0'
        require(key not in out, f'L{i} duplicate')
        out[key] = i
    return out


def stack(code, start, end):
    """Only the straight-line argument block. Symbols are roots followed by dereference offsets."""
    regs = {'ebp': ('bp',), 'esp': ('sp',)}
    vector = {}
    pushes = []

    def read(s):
        if s in regs:
            return regs[s]
        if s[0].isdigit():
            return int(s, 0)
        m = re.fullmatch(r'(dword|byte) ptr \[(e..)\s*(?:([+-]) (\w+))?\]', s)
        require(m and m[2] in regs, f'unexpected load {s}')
        off = int(m[4], 0) * (-1 if m[3] == '-' else 1) if m[4] else 0
        if m[1] == 'byte':
            require(m[2] == 'ebp' and off == -0x45, 'number byte')
        return (*regs[m[2]], off)

    for pc, op, arg in code[start:end]:
        if op == 'push':
            pushes.append((pc, read(arg)))
        elif op == 'add':
            reg, imm = arg.split(', ')
            require(imm == '0x4bc' and regs[reg] == ('bp', -0x2A0), hx(pc))
            regs[reg] = ('position',)
        elif op == 'sub':
            require(arg == 'esp, 0xc', hx(pc))
        else:
            require(op in ('mov', 'movzx'), hx(pc))
            dest, s = arg.split(', ')
            if ' ptr ' in dest:
                k = read(dest)
                require(k not in vector, 'vector overwritten')
                vector[k] = read(s)
            else:
                regs[dest] = read(s)
    require(vector == {('sp', d): ('position', d) for d in (0, 4, 8)}, 'three position components')
    require(regs['ecx'] == ('bp', -0x2A0, 1484) and regs['eax'] == (*regs['ecx'], 0, 128), 'L.v32')
    require(
        len(pushes) == 5 and pushes[-1][1] == ('bp', -0x2A0, 1256, 0) and pushes[-2][1] == 21, 'key and group'
    )
    require(pushes[0][1][0] == 'bp' and len(pushes[0][1]) == 2, 'local result')
    return pushes


def definitions(f, i, slot, byte=False):
    name = ('byte' if byte else 'dword') + f' ptr [ebp - {-slot:#x}]'
    defs = f.last(i, lambda _pc, op, arg: op == 'mov' and arg.startswith(name + ', '))
    require(defs and -1 not in defs, 'uninitialized input')
    for j in defs:
        pc, _, z = f.code[j]
        v = z.split(', ')[1]
        if v == 'edx':
            prev = [x[1:] for x in f.code[j - 5 : j]]
            require(
                prev[:4] == [('call', '0xaeaa00'), ('cdq', ''), ('mov', 'ecx, 3'), ('idiv', 'ecx')], 'thirds'
            )
            require(prev[-1] in (('add', 'edx, 2'), ('add', 'edx, 5')), 'remainder offset')
            v = '2…4' if prev[-1][1] == 'edx, 2' else '5…7'
        yield pc, v


def split(f, starts):
    """Recover each triplet's F39 load and prove which entry comes from the zero test and which from %2."""
    code = f.code
    i, j, k = starts
    i += 1
    j += 1
    pc, op, arg = code[i - 13]
    r = arg.split(',')[0]
    require(op == 'movzx' and arg.endswith(' + 0x307]'), 'P+775')
    require(code[i - 12][1:] == ('test', f'{r}, {r}') and code[i - 11][1:] == ('je', hex(code[k][0])), 'no F39')
    require(
        code[i - 10][1:] == ('call', '0xaeaa00') and code[i - 9][1:] == ('and', 'eax, 0x80000001'), 'F39 draw'
    )
    require(code[i - 8][1:] == ('jns', hex(code[i - 4][0])), 'positive parity')
    slot = code[i - 4][2].split(',')[0]
    require(code[i - 4][1:] == ('mov', slot + ', eax') and slot.startswith('dword ptr [ebp - '), 'remainder')
    require(
        code[i - 3][1:] == ('cmp', slot + ', 0') and code[i - 2][1:] == ('jne', hex(code[j - 3][0])), 'even arm'
    )
    require(code[j - 3][1:] == ('cmp', slot + ', 1') and code[j - 2][1] == 'jne', 'odd arm')
    return pc, code[i - 10][0]


def recover(c, record):
    f = Flow(c, TRY, record, frames={TRY: None}, expected={TRY: (0,)})
    code = f.code
    pcs = [
        pc
        for i, (pc, op, z) in enumerate(code)
        if (op, z) == ('call', 'eax') and code[i - 1][2].endswith('+ 0x80]')
    ]
    require(pcs == [p for arm in ARMS.values() for p in arm.calls], '64 calls in PE order')
    listing = c_calls(c)
    seen = set()
    for key, arm in ARMS.items():
        starts = []
        homes = set()
        special = len(arm.calls) == 1
        for variant, pc in enumerate(arm.calls):
            i = f.by_pc[pc]
            j = next(j for j in reversed(range(i)) if code[j][1:] == ('sub', 'esp, 0xc')) - 2
            starts.append(j)
            args = stack(code, j, i)
            addr, home, other, no = code[j + 1][0], args[0][1][1], args[1][1], args[2][1]
            homes.add(home)
            require(other == (('bp', -0x10, 0) if arm.target else 0), hx(pc))
            require(no == (('bp', -0x45) if special else (1, 6, 1)[variant]), hx(pc))
            item = arm.variable, 'v119' if special else str(no), arm.target
            seen.add(item)
            found = tuple(definitions(f, i, home))
            require([x[1] for x in found] == (['1', '5…7'] if special else [arm.value]), hx(pc))
            for va, value in found:
                record('steal-defs', *key, hx(pc), 5, home, hx(va), value)
            if special:
                nn = tuple(definitions(f, i, -0x45, True))
                require([v for _, v in nn] == ['3', '9'], 'late codes')
                for va, value in nn:
                    record('steal-defs', *key, hx(pc), 3, -0x45, hx(va), value)
            record(
                'steal-sites',
                *key,
                hx(pc),
                listing[item],
                None if special else int(variant != 2),
                variant if not special and variant != 2 else None,
                21,
                '3或9' if special else no,
                '對方' if arm.target else 0,
                home,
                arm.value,
                hx(addr),
                hx(args[0][0]),
                hx(args[1][0]),
                hx(args[2][0]),
            )
        require(len(homes) == 1, 'shared result')
        if not special:
            yield split(f, starts)
    require(len(seen) == 43 and seen == listing.keys(), 'C expressions')


def verify(c, shop, decoded, record):
    instructions(
        c,
        {
            0x51B3D9: 'cmp dword ptr [0x11b6aec], 0',
            0x51B3E0: 'je 0x51b41f',
            0x51B3E2: 'call 0x549960',
            0x51B3F3: 'mov edx, dword ptr [ecx + 0xe20]',
            0x51B406: 'je 0x51b41f',
            0x51B408: 'call 0x549960',
            0x51B419: 'mov ecx, dword ptr [eax + 4]',
            0x51B41C: 'mov dword ptr [ebp - 0x14], ecx',
            0x51B425: 'mov byte ptr [edx + 0x572], 0',
            0x51B432: 'mov dword ptr [eax + 0x5dc], 0x15',
            0x51B442: 'call 0x53a960',
            0x51B447: 'mov dword ptr [ebp - 0x10], eax',
            0x51B60C: 'je 0x51b61b',
            0x51B60E: 'mov dword ptr [ebp - 0x4c], 1',
            0x51B615: 'mov byte ptr [ebp - 0x45], 3',
            0x51B619: 'jmp 0x51b632',
            0x51B61B: 'call 0xaeaa00',
            0x51B620: 'cdq',
            0x51B621: 'mov ecx, 3',
            0x51B626: 'idiv ecx',
            0x51B628: 'add edx, 5',
            0x51B62B: 'mov dword ptr [ebp - 0x4c], edx',
            0x51B62E: 'mov byte ptr [ebp - 0x45], 9',
            0x51BC1B: 'mov byte ptr [ecx + 0x572], 1',
            0x51C849: 'mov byte ptr [ecx + 0x572], 1',
            0x51D26C: 'mov byte ptr [ecx + 0x572], 1',
            0x51D770: 'mov byte ptr [edx + 0x572], 1',
            0x51E7E3: 'mov dl, byte ptr [ecx + 0x24c]',
            0x51E7EF: 'mov byte ptr [eax + 0x24c], dl',
            0x51F4BC: 'mov eax, dword ptr [edx + 0x4e8]',
            0x51F4C2: 'movzx ecx, byte ptr [eax + 0x307]',
            0x51F4CB: 'je 0x51f514',
            0x51F4CD: 'call 0xaeaa00',
            0x51F4D2: 'and eax, 0x80000001',
            0x51F4D7: 'jns 0x51f4de',
            0x51F4DE: 'mov dword ptr [ebp - 0x2090], eax',
            0x51F4E4: 'cmp dword ptr [ebp - 0x2090], 0',
            0x51F4EB: 'jne 0x51f4fc',
            0x51F4F3: 'mov byte ptr [edx + 0x5e5], 2',
            0x51F4FC: 'cmp dword ptr [ebp - 0x2090], 1',
            0x51F503: 'jne 0x51f512',
            0x51F50B: 'mov byte ptr [eax + 0x5e5], 6',
            0x51F51A: 'mov byte ptr [ecx + 0x5e5], 2',
        },
    )
    witnesses(
        c,
        {
            230965: 'if ( dword_11B6AEC != 0 && *(_DWORD *)(sub_549960() + 3616) != 0 )',
            230966: 'v127 = *(_BYTE **)(sub_549960() + 4);',
            230967: '*(_BYTE *)(a1 + 1394) = 0;',
            230969: 'v128 = (float *)sub_53A960((_DWORD **)a1);',
            231030: 'if ( *(_BYTE *)(*(_DWORD *)(a1 + 1256) + 775) != 0',
            231031: '&& (result = sub_AEAA00() % 2, v95 = result, result != 0) )',
            231061: '*(_BYTE *)(a1 + 1394) = 1;',
            231144: 'v100 = sub_AEAA00() % 3 + 2;',
            231308: '*(_BYTE *)(a1 + 1394) = 1;',
            231372: '&& (result = sub_AEAA00() % 2, v80 = result, result != 0) )',
            231518: '*(_BYTE *)(a1 + 1394) = 1;',
            231620: '*(_BYTE *)(a1 + 1394) = 1;',
            231774: 'v53 = sub_AEAA00() % 3 + 2;',
            231929: 'if ( sub_4CBF20(v7, 1) != 0 )',
            231931: 'v118 = 1;',
            231932: 'v119 = 3;',
            231936: 'v118 = sub_AEAA00() % 3 + 5;',
            231937: 'v119 = 9;',
            232055: '++v127[588];',
            232369: 'if ( *(_BYTE *)(*(_DWORD *)(this + 1256) + 775) != 0 )',
            232371: 'v34 = sub_AEAA00() % 2;',
            232375: '*(_BYTE *)(this + 1509) = 6;',
            232379: '*(_BYTE *)(this + 1509) = 2;',
            232384: '*(_BYTE *)(this + 1509) = 2;',
        },
    )
    flag = decoded[1][39]
    line, name = shop[3, 39]
    require((flag.bit, flag.op, line, name) == (7, 0x5B9821, 101, '閃電抄截'), 'skill F39')
    for fn, reads in ((TRY, list(recover(c, record))), (APPLY, [(0x51F4C2, 0x51F4CD)])):
        require(
            [x[0] for x in reads] == [p for p, m, z in c.asm(fn) if m == 'movzx' and z.endswith(' + 0x307]')],
            'all F39',
        )
        mods = [0x51B61B, 0x51C026, 0x51CB7F, 0x51DE77] if fn == TRY else []
        require(sorted([x[1] for x in reads] + mods) == list(sites(c, fn, 0xAEAA00)), 'all direct draws')
        for pc, draw in reads:
            record(
                'steal-skill',
                'F',
                39,
                1,
                7,
                775,
                hx(flag.test),
                hx(flag.op),
                line,
                name,
                hx(fn),
                hx(pc),
                hx(draw),
                1 if fn == TRY else 2,
                6,
            )
    code = c.asm(TRY)
    for field, total in ((588, 1), (589, 5), (590, 11)):
        indices = [i for i, (_, op, z) in enumerate(code) if op == 'mov' and z.endswith(f'+ {field:#x}]')]
        require(len(indices) == total, 'optional counter loads')
        for i in indices:
            pc, _, z = code[i]
            reg = z.split(',')[0]
            require(
                code[i + 1][1:] == ('add', reg + ', 1') and code[i + 3][2].endswith(f'+ {field:#x}], {reg}'),
                hx(pc),
            )
            record('steal-increments', field, hx(pc), hx(code[i + 1][0]), hx(code[i + 3][0]))


def report(c, shop, decoded, record, check):
    verify(c, shop, decoded, record)
    rows = table('支', '結果', '第四項', '第五項', 'F39 餘0', '餘1', '未開')
    for (path, label), arm in ARMS.items():
        if len(arm.calls) == 1:
            continue
        rows.append(row(path, label, '對方' if arm.target else 0, arm.value, *map(hx, arm.calls)))
    document(
        'calls',
        '21 組看似 43 呼，為何 PE 有 64 處？',
        [
            [
                '## 先選路，後選 1 或 6',
                '',
                '`51B390` 21 個分支各有三個 `L.v32` 呼叫。P+775（[F39 閃電抄截](skill-flags.md)，1:7）開再取 `AEAA00 % 2`，0 交 1、1 交 6；沒開直接交 1。C 把兩處的 1 合成一支。下面的數字是 **呼址**，不是同一次連叫三遍。',
                *rows,
                '',
                '第 64 處 `51B693`，過三且近的兩個結果共用：過交 **3、對方、1**，不過交 **9、對方、5…7**，不查 F39。背框等支「次未過」另取 `%3 + 2`，先於 F39。`steal-defs` 自每個呼叫回查第五項在所有前驅路徑的最後寫入，另列共用點第三項。`steal-sites` 以 EBP 負位移記 home、以四個 VA 標出取 C+1212 和推入末值、對象、號的位置。',
            ],
            [
                '## 兩個誤判',
                '',
                '* 一般支即使首未過，第四項仍送對方鍵；背框和假動作的首未過卻送零。只看目標鍵會誤認成功。值 0 在[回來後](steal-apply.md)還可再抽一次 F39，不能把第一次選號當成最後播的號。',
                '* `11B6AEC`、`549960()+3616` 通過且 +4 有指標，末尾 byte +588 加 1。近的五支可加 +589；其餘十一處加 +590。近不等於兩關過，且過三的近沒有再寫 C+1394=1。這些不是已確認的正式記錄。',
            ],
        ],
        check,
    )
