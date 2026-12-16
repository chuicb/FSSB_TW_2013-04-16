"""Relate the 1007 sender's ShootOut query to two *different* lists of state-11 exceptions."""

import re
import struct
from collections import Counter

from client import BASE, instructions, require, row, single, table
from timelines import decimal

MAP = 0x43E160
TIME_CALL = {11: 0x49C1E3, 12: 0x49C310}
COLUMNS = 'mappedNo mapResult skipReset timeCall a9Candidate'


def c_mapping(lines):
    """Grouped case labels share one assignment and return. A return of 0 is NOT the default."""
    pairs = {}
    pending = []
    target = None
    for text in lines:
        s = text.strip()
        if m := re.fullmatch(r'case (\d+):', s):
            require(target is None, 'unfinished shot mapping')
            pending.append(int(m[1]))
        elif s == 'default:':
            require(not pending, 'missing shot mapping')
            pending.append(None)
        elif m := re.fullmatch(r'\*a2 = (\d+);', s):
            require(pending and target is None, 'shot mapping output')
            target = int(m[1])
        elif m := re.fullmatch(r'result = (-?\d+);', s):
            require(target is not None, 'shot mapping result')
            for n in pending:
                require(n not in pairs, f'duplicate shot case {n}')
                pairs[n] = target, int(m[1])
            target = None
            pending.clear()
    require(not pending and pairs.pop(None, None) == (0, -1), 'shot mapping default')
    return pairs


def mapping(c):
    pairs = c_mapping(c.body(MAP))
    instructions(
        c,
        {
            0x43E16D: 'sub ecx, 2',
            0x43E173: 'cmp dword ptr [ebp - 4], 0xa5',
            0x43E17A: 'ja 0x43e3e1',
            0x43E183: 'movzx eax, byte ptr [edx + 0x43e480]',
            0x43E18A: 'jmp dword ptr [eax*4 + 0x43e3f4]',
            0x43E3E4: 'mov dword ptr [edx], 0',
            0x43E3EA: 'or eax, 0xffffffff',
            0x53EC6C: 'cmp dword ptr [eax + 0x5f4], 0xb',
            0x53EC7C: 'movzx eax, byte ptr [edx + 0x5f8]',
            0x53EC84: 'call 0x43e160',
            0x53EC8C: 'cmp eax, -1',
            0x53EC8F: 'je 0x53ec95',
            0x53EC91: 'mov al, 1',
            0x53EC95: 'xor al, al',
            0x4E6544: 'call 0x43e160',
            0x4E654C: 'cmp eax, 1',
            0x4E6583: 'call 0x53b400',
            0x4E65B4: 'call 0x4e2e80',
            0x4E65CA: 'call 0x43e160',
            0x4E65D2: 'test eax, eax',
            0x4E65E3: 'fldz',
            0x4E660F: 'call 0x4e2e80',
        },
    )
    code = c.asm(MAP)
    index = {va: j for j, (va, _, _) in enumerate(code)}
    actual = {}
    for i in range(0xA5 + 1):
        pc = c.u32(0x43E3F4 + 4 * c.pe[0x43E480 - BASE + i])
        if pc == 0x43E3E1:
            continue
        j = index[pc]
        load, store, value, jump = code[j : j + 4]
        reg = load[2].split(',')[0]
        result = {('mov', 'eax, 1'): 1, ('xor', 'eax, eax'): 0}.get(value[1:])
        require(
            load[1:] == ('mov', f'{reg}, dword ptr [ebp + 0xc]')
            and store[1] == 'mov'
            and store[2].startswith(f'dword ptr [{reg}], ')
            and result is not None
            and jump[1:] == ('jmp', '0x43e3ed'),
            f'43E160 branch {pc:X}',
        )
        actual[i + 2] = int(store[2].split(', ')[1], 0), result
    require(actual == pairs, '43E160 C and PE mappings')
    return pairs


def verify_time(c, queries):
    """Only the first two of four ShootOut calls in 49BDC0 populate the slot used as a9."""
    code = c.asm(0x49BDC0)
    found = {q.va: q.event for q in queries if q.fn == 0x49BDC0}
    require(found == dict.fromkeys((*TIME_CALL.values(), 0x49C60A, 0x49CCE1), 'ShootOut'), '49BDC0 keys')
    require(
        [(va, op) for va, op, arg in code if arg == 'dword ptr [ebp - 0x5c]']
        == [(0x49C080, 'fstp'), (0x49C1E8, 'fstp'), (0x49C315, 'fstp'), (0x49D72A, 'fld')],
        '1007 a9 slot',
    )
    instructions(
        c,
        {
            0x49C07E: 'fldz',
            0x49C0BA: 'cmp dword ptr [eax + 0x5f4], 0xb',
            0x49C0C1: 'jne 0x49c1f7',
            0x49C0CD: 'call 0x53ec60',
            0x49C0D7: 'jne 0x49c1f7',
            0x49C166: 'call 0x534dc0',
            0x49C1C8: 'movzx edx, byte ptr [ecx + 0x5f8]',
            0x49C1D6: 'mov ecx, dword ptr [eax + 0x5f4]',
            0x49C1E3: 'call 0x534cf0',
            0x49C1F2: 'jmp 0x49c31f',
            0x49C1FD: 'cmp dword ptr [edx + 0x5f4], 0xc',
            0x49C204: 'jne 0x49c31f',
            0x49C293: 'call 0x534dc0',
            0x49C2F5: 'movzx ecx, byte ptr [eax + 0x5f8]',
            0x49C303: 'mov eax, dword ptr [edx + 0x5f4]',
            0x49C310: 'call 0x534cf0',
            0x49C60F: 'fstp dword ptr [ebp - 0xb0]',
            0x49CCE6: 'fstp dword ptr [ebp - 0xc8]',
            0x49D6B3: 'call 0x5813c0',
            0x49D6BD: 'je 0x49d7aa',
            0x49D722: 'mov eax, dword ptr [edx + 0x550]',
            0x49D72D: 'fstp dword ptr [esp]',
            0x49D737: 'fld dword ptr [ecx + 0x6c0]',
            0x49D746: 'add edx, 0x4bc',
            0x49D74C: 'sub esp, 0xc',
            0x49D767: 'movzx ecx, byte ptr [eax + 0x5f8]',
            0x49D775: 'mov eax, dword ptr [edx + 0x5f4]',
            0x49D788: 'mov eax, dword ptr [edx]',
            0x49D7A5: 'mov eax, dword ptr [edx + 0x70]',
            0x49D7A8: 'call eax',
        },
    )


def query_time(seconds):
    # L954259 returns zero on a miss, L242406 adds the constant anyway.
    return single(single(seconds if seconds is not None else 0) + single(0.1))


def fields(group, no, clip, pairs, exceptions):
    """Conditional on this code and this candidate clip, before conversion by a writer."""
    if group not in TIME_CALL:
        return (None,) * len(COLUMNS.split())
    mapped, result = pairs.get(no, (0, -1)) if group == 11 else (None, None)
    keep = int(group == 11 and no in exceptions)
    if group == 11 and result != -1:
        return mapped, result, keep, '', '0'
    candidate = decimal(query_time(clip.event_time('ShootOut'))) if clip else None
    return mapped, result, keep, f'{TIME_CALL[group]:X}', candidate


def comparison(by_code, pairs, exceptions):
    cases = {n for g, n in by_code if g == 11}
    require(pairs.keys() < exceptions <= cases and exceptions - pairs.keys() == {73, 74}, 'shot lists')
    require(all(n in cases for n, _ in pairs.values()), 'paired shot code')
    counts = Counter(r for _, r in pairs.values())
    out = [
        '',
        '## 同是 1007 的子碼，兩個判斷不同',
        '',
        '只看 `49BDC0(0)` 的 `49D7A8` 路徑。`49C080` 將 `[ebp−5C]` 清為 0；`49C1E3 / 49C310` 的 `534CF0` 才把 `ShootOut` 查詢結果寫回此槽。另兩次同鍵呼叫 `49C60A / 49CCE1` 寫別處。`49D72A` 取這格當 v28 的 a9，**不是** a8 的角色 +1728。Game 寫端的第 6 欄取 a9（L820807–820813、820822），[讀端往後卻不是同一格](court-queue.md)。',
        '',
        f'- 狀態 11：`53EC60` L246756 看 `43E160` L133293–133442 有沒有配對。核對 PE 兩層表及帶共用分支的 C：{counts[1]} 碼回 1，{counts[0]} 碼回 0，**兩者**都跳過這次查詢。`4E64D0` L208732–208771 則區分兩者，以配對子碼進 `4E2E80`，一支帶 `53B400` 回傳值，另一支帶 0。',
        f'- Host `A4F950` 略過一組重設的有 {len(exceptions)} 碼，比前者多 73、74。兩者在 `43E160` 都走預設，回 −1，因此仍有時間查詢。狀態 12 不套用這兩張子碼表。',
        '',
        '「有鍵／無鍵」數的是兩份清單展開的有段列。「未見」另計；不以檔名帶 FAKE 代替判斷。`court-events.tsv` 的 `mappedNo / mapResult` 只列 11；`skipReset / timeCall / a9Candidate` 只列 11 和 12。',
    ] + table('狀態與子碼', '碼數', '略過重設', '查詢 call', '有鍵', '無鍵', '未見')
    for g, label, ids in [
        (11, '有配對', pairs.keys()),
        (11, '73、74', exceptions - pairs.keys()),
        (11, '其他', cases - exceptions),
        (12, '全部', {n for k, n in by_code if k == 12}),
    ]:
        totals = Counter()
        for n in ids:
            totals.update(by_code[g, n])
        ((keep, call),) = {fields(g, n, None, pairs, exceptions)[2:4] for n in ids}
        out.append(
            row(
                f'{g} {label}',
                len(ids),
                '是' if keep else '否',
                call or '–',
                totals['hit'],
                totals['absent'],
                totals['missing'],
            )
        )
    out += [
        '',
        '若走到該查詢且只看這個同名段，無鍵時以 `B3B450` 回 0 推算；未見段則不臆測。故 `11:73 / 74` 有段無鍵，候選約 **0.1**；`11:72` 沒走查詢，槽值仍是 **0**。這是寫端轉換前的推論，不是實際傳輸、接收者計時或命中判定。',
    ]
    return out


def c_classes(lines):
    """43E000 is a different grouped switch from the pair lookup in 43E160."""
    result, pending = {}, []
    for line in lines:
        s = line.strip()
        if match := re.fullmatch(r'case (\d+):', s):
            pending.append(int(match[1]))
        elif s == 'default:':
            require(not pending, 'shot class fallthrough')
            pending.append(None)
        elif match := re.fullmatch(r'result = (\d+);', s):
            require(pending, 'shot class label')
            for no in pending:
                require(no not in result, f'repeated shot class {no}')
                result[no] = int(match[1])
            pending.clear()
    require(not pending and result.pop(None, None) == 0, 'shot class default')
    return result


def classes(c, motions):
    instructions(
        c,
        {
            0x43E00D: 'sub ecx, 1',
            0x43E013: 'cmp dword ptr [ebp - 4], 0xc1',
            0x43E01A: 'ja 0x43e065',
            0x43E01F: 'movzx eax, byte ptr [edx + 0x43e090]',
            0x43E026: 'jmp dword ptr [eax*4 + 0x43e06c]',
            0x43E065: 'xor eax, eax',
            0x53F20C: 'cmp dword ptr [eax + 0x5f4], 0xb',
            0x53F220: 'call 0x43e000',
            0x53F22B: 'cmp dword ptr [ebp - 4], 1',
            0x53F231: 'cmp dword ptr [ebp - 4], 3',
            0x53F237: 'xor al, al',
            0x53EDC9: 'cmp dword ptr [ebp + 8], 0xb',
            0x53EDD4: 'call 0x43e000',
            0x53EDDF: 'cmp dword ptr [ebp - 4], 4',
            0x53EDE5: 'cmp dword ptr [ebp - 4], 5',
            0x53EDEB: 'mov al, 1',
        },
    )
    expected = c_classes(c.body(0x43E000))
    results = {}
    for pc, op, arg in c.asm(0x43E000):
        if pc >= 0x43E065:
            break
        if op == 'mov' and re.fullmatch(r'eax, [1-8]', arg):
            results[pc] = int(arg[-1])
    require(set(results.values()) == set(range(1, 9)), 'shot class returns')
    results[0x43E065] = 0
    actual = {}
    for n in range(1, 195):
        index = c.pe[0x43E090 - BASE + n - 1]
        pc = c.u32(0x43E06C + 4 * index)
        require(pc in results, f'shot class branch {pc:X}')
        actual[n] = results[pc]
    require(expected == {n: v for n, v in actual.items() if v}, '43E000 PE / C')
    return {n: actual[n] for g, n in motions if g == 11}


def moves(c, motions, groups):
    """Six adjacent state/subcode pushes from three different guards in 4D1DA0."""
    for vt, key in [(0x1082624, 0x4D44F0), (0x108288C, 0x967550), (0x10ACCD4, 0x96B0A0)]:
        require(c.u32(vt + 83 * 4) == key and c.u32(vt + 79 * 4) == 0x4D8360, f'direction vtable {vt:X}')
    order = [int(s, 0) for _, op, s in c.asm(0x4D44F0) if op == 'push' and s[0].isdigit()]
    written = [int(m[1]) for s in c.body(0x4D44F0) if (m := re.search(r'\*a2 = (\d+);', s))]
    require(order == [7, 8, 9, 10, 3, 4, 5, 6] and written == order + [0], '4D44F0 direction order')
    instructions(
        c,
        {
            0x4D4524: 'call 0x581170',
            0x4D1DBB: 'movzx edx, byte ptr [ecx + 0x344]',
            0x4D1DC6: 'jmp 0x4d37a5',
            0x4D1FC7: 'mov edx, dword ptr [eax + 0x14c]',
            **dict.fromkeys((0x4D21D1, 0x4D247C, 0x4D276D), 'mov eax, dword ptr [edx + 0x13c]'),
            0x4D1FE0: 'fld dword ptr [ecx + 0x6b8]',
            0x4D2003: 'fcomp qword ptr [0x107ddb8]',
            0x4D2020: 'movzx edx, byte ptr [ecx + 0x53e]',
            0x4D204B: 'cmp edx, 3',
            0x4D2061: 'cmp ecx, 0x73',
            0x4D2077: 'cmp eax, 0x74',
            0x4D208D: 'cmp edx, 0x75',
            0x4D20A3: 'cmp ecx, 0x76',
            **dict.fromkeys((0x4D204E, 0x4D2064, 0x4D207A, 0x4D2090, 0x4D20A6), 'je 0x4d293b'),
            0x4D20B8: 'cmp dword ptr [eax + 0x4f8], 1',
            0x4D20CB: 'cmp dword ptr [ecx + 0x5a4], 1',
            0x4D2126: 'call 0x53a560',
            0x4D212B: 'fstp dword ptr [ebp - 0x10]',
            0x4D2134: 'cmp dword ptr [edx + 0x5f4], 0xb',
            0x4D215F: 'fcomp qword ptr [0x107e6f8]',
            0x4D2176: 'call 0x53f200',
            0x4D21A7: 'call 0x53edc0',
            0x4D226D: 'call 0x53e190',
            0x4D23D1: 'cmp dword ptr [edx + 0x5f4], 0xb',
            0x4D23E1: 'fcomp qword ptr [0x107e6f8]',
            0x4D23F5: 'fcomp qword ptr [0x107e430]',
            0x4D240C: 'movzx ecx, byte ptr [eax + 0x70d]',
            0x4D243C: 'call 0x53e090',
            0x4D2452: 'call 0x53e130',
            0x4D2655: 'cmp dword ptr [edx + 0x5f4], 0xb',
            0x4D2665: 'fcomp qword ptr [0x107e6f8]',
            0x4D2679: 'fcomp qword ptr [0x107e430]',
            0x4D2690: 'movzx ecx, byte ptr [eax + 0x70d]',
            0x4D26C0: 'call 0x53e090',
            0x4D26D6: 'call 0x53e130',
            0x4D2707: 'call 0x53edc0',
            0x4D2717: 'cmp dword ptr [0x11b68d8], 0',
            0x4D2730: 'mov eax, dword ptr [edx + 0x154]',
            0x4D2745: 'cmp dword ptr [edx + 0x5d8], 1',
            0x4D274E: 'jmp 0x4d37a5',
            0x4D21B1: 'jne 0x4d23cb',
            0x4D2277: 'je 0x4d23c6',
            0x4D24F9: 'jne 0x4d264a',
            0x4D264A: 'jmp 0x4d293b',
            0x4D40A1: 'call 0x487d60',
            0x4D40AE: 'call 0x487d60',
            0x487D95: 'fcomp qword ptr [0x107e460]',
            0x4D40BE: 'call 0x4d3ee0',
            0x4D40CA: 'call 0x4cc790',
            0x4D4111: 'fcomp qword ptr [0x107e910]',
            0x4D413A: 'fcomp qword ptr [0x107ecb0]',
            0x4D414A: 'fcomp qword ptr [0x111e340]',
            0x4D4155: 'jp 0x4d4160',
            0x4D4157: 'mov eax, 0x11',
            0x4D4160: 'mov eax, 0x10',
            0x53E28E: 'push 0x15',
            0x53E290: 'push 0xc',
            0x53E29F: 'call 0x534dc0',
            0x53E326: 'push 0x16',
            0x53E328: 'push 0xc',
            0x53E337: 'call 0x534dc0',
            0x53E21F: 'call 0x53e580',
            0x53E35E: 'call 0x53b550',
            0x53E379: 'call 0x53e580',
            0x53E3D4: 'call 0xb3bb90',
            0x53E466: 'fadd qword ptr [0x107e420]',
            0x53E4AD: 'fadd qword ptr [0x107f628]',
            0x53E538: 'call 0x53e7a0',
            0x53E542: 'jne 0x53e55f',
            0x53E54A: 'cmp dword ptr [eax + 0x62c], 6',
            0x53E551: 'jne 0x53e55f',
            0x53E553: 'mov dword ptr [ebp - 0x120], 1',
        },
    )
    for va, n in [
        (0x107DDB8, single(0.2)),
        (0x107E6F8, 3.5),
        (0x107E430, 6.25),
        (0x107E460, 1e-8),
        (0x107E420, single(0.3)),
        (0x107F628, single(-0.3)),
        (0x107E910, 45),
        (0x107ECB0, 135),
    ]:
        require(struct.unpack_from('<d', c.pe, va - BASE)[0] == n, f'4D1DA0 threshold {va:X}')
    code = c.asm(0x4D1DA0)
    entries = {pc: i for i, (pc, _, _) in enumerate(code)}
    out = [
        '',
        '### 三個技能讀點接到六個動作碼',
        '',
        '`4D1DA0` L200043–200296 的三個條件分支。按 [S 陣列](skill-flags.md) 取 `P+672+槽`；列出 `4D4080` 回 16 / 17，並通過各自其他條件的情況。由 `4E2E80` 前的兩個 push 回查 `43E550`，不是由商店預覽猜動作碼。',
    ] + table('旗標', '讀點', '水平距離', '4D4080', '回傳', '寫球 +1372=2', '到 4E2E80', '碼', '場上選名')
    for slot, read, choose, store in [
        (34, 0x4D214D, 0x4D223C, 0x4D22D2),
        (35, 0x4D2427, 0x4D24E7, 0x4D2556),
        (36, 0x4D26AB, 0x4D27D8, 0x4D2847),
    ]:
        base, flag = code[entries[read] - 1 : entries[read] + 1]
        reg = base[2].split(',')[0]
        require(
            base[1] == 'mov'
            and base[2].endswith(' + 0x4e8]')
            and flag[1] == 'movzx'
            and flag[2].endswith(f', byte ptr [{reg} + {672 + slot:#x}]'),
            f'S{slot}',
        )
        _, save = code[entries[choose] : entries[choose] + 2]
        local = save[2].split(',')[0]
        require(
            save[1:] == ('mov', f'{local}, eax') and re.fullmatch(r'dword ptr \[ebp - \w+\]', local),
            f'direction S{slot}',
        )
        # The 16 test for S34 also occurs in a preceding boolean assignment.
        comparisons = [
            arg
            for _, op, arg in code[entries[choose] : entries[store]]
            if op == 'cmp' and arg.startswith(local + ', ')
        ]
        require(comparisons[-2:] == [f'{local}, 0x10', f'{local}, 0x11'], f'choices S{slot}')
        instructions(
            c,
            {
                choose: 'call 0x4d4080',
                store: 'mov dword ptr [ecx + 0x55c], 2',
                store + 10: f'cmp {local}, 0x10',
                store + 14: f'jne {store + 0x83:#x}',
            },
        )
        for value, pc in [(16, store + 0x7C), (17, store + 0xEF)]:
            no, group, actor, call = code[entries[pc] - 3 : entries[pc] + 1]
            require(
                no[1] == group[1] == 'push'
                and actor[1:] == ('mov', 'ecx, dword ptr [ebp - 0xa0]')
                and call[1:] == ('call', '0x4e2e80'),
                f'state push {pc:X}',
            )
            key = int(group[2], 0), int(no[2], 0)
            (choice,) = motions[key]
            out.append(
                row(
                    f'S{slot}',
                    f'{read:X}',
                    '< 3.5' if slot == 34 else '3.5…6.25',
                    f'{choose:X}',
                    value,
                    f'{store:X}',
                    f'{pc:X}',
                    f'{key[0]}:{key[1]}',
                    choice.name,
                )
            )
    hist = Counter(groups.values())
    out += [
        '',
        f'動作條件讀 v83，`1082624` 的 `4D44F0` L201074–201121 在 `581170` 通過後依序試 {"、".join(map(str, order))}。另兩張表 `108288C / 10ACCD4` 的 v83 是 `967550 / 96B0A0`。三表 v79 都指 `4D8360`。',
        '',
        '`4D4080` L200953–200977 對兩水平向量正規化後取角度。只看有限角：45° 不入，135° 仍在；此區間的叉積 y 正才回 16，否則 17。方向碼、狀態碼、技能槽三者別混用。',
        '',
        f'`court-events.tsv` 的 `shotClass` 是 `43E000` L133099–133285 的回傳值，僅列狀態 11。按 PE 兩層表和 C 分組逐碼核對，以 {len(groups)} 個有選名的子碼計，類 0…8 依次有 '
        + ' / '.join(str(hist[k]) for k in range(9))
        + ' 碼。0 是預設分支，並非沒查過。',
        '',
        '- S34：進入前的請求子碼要通過 `53F200` 且不通過 `53EDC0`，故排除類 1、3、4、5。**距離 < 3.5 還不夠**：`53E190` L246530–246596 取 12:21 或 22 的 `ORIGIN` 位置，另看側向條件、`53E7A0` 矩形外及角色 +1580=6。',
        '- S35、S36：另要角色 +1805 非零且 `53E090 / 53E130` 皆假。兩支有先後；S35 外層成立後，內層方向不合也不試 S36。S36 還排除類 4、5，且 `11B68D8` 非零有另一條提前離開路徑。',
    ]
    return out
