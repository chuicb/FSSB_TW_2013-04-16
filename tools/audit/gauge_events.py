"""Resolve both player roles before looking up weights. Check three finite decision slices against PE edges."""

from itertools import product

from assist_probe import display
from client import instructions, require, row, single, table
from creation_ui import csv, witnesses
from gauge_probe import document
from passing_probe import hx
from passing_ranges import neighbor
from steal_apply import KNOWN, action
from steal_effects import assists
from steal_probe import number
from step_probe import reals

TABLES = {
    'gauge-pass': 'N sender target index base calls',
    'gauge-contact': 'own other C1500 C1509 otherGroup C1444 a3 a4 indexes bases askZero sites',
    'gauge-block': 'a5 own target C1393 tier index base askZero sites',
    'gauge-steal': 'a3 a5 own target action index base',
    'gauge-pick': 'a3 own otherPrev reboundPath loose kind1 nonAir indexes bases',
    'gauge-board': 'C1500 a5 own B1348 otherPrev B1340 distance index base',
}


def passing(n, sender, target):
    if sender:
        if n == 0:
            return 5
        if n < 0:
            return 6
        return 10 if n > 5 else None
    if target and n <= 0:
        return 26 if n == 0 else 27
    return None


def contact(own, other, group, no, against, state, a3, a4):
    indexes = []
    low = a4 in (1, 2, 9)
    high = a4 in (7, 10, 34)
    if a3 == 4:
        if own:
            if group == 25 and (low or high):
                indexes.append(14 if low else 15)
            if against == 30 and a4 == 37:
                indexes.append(44)
        elif other:
            if against == 29 and state == 1 and (low or high):
                indexes.append(22 if low else 21)
            if against == 30 and a4 == 37:
                indexes.append(43)
    if against == 53 and state == 1:
        if own:
            if a4 in (1, 9):
                indexes.append(18)
            if a4 in (7, 34):
                indexes.append(19)
        elif other:
            if a4 in (7, 9):
                indexes.append(31 if a4 == 7 else 30)
            if a4 in (3, 1, 39, 34):
                indexes.append(32)
    return tuple(indexes), bool(own and group == 11 and no in (117, 118))


def block(value, own, target, marked, tier):
    if value > 0:
        if target:
            return 3, tier in (1, 2)
        return (28 if own else None), False
    return (29 if marked and own else None), False


def pickup(no, own, opposite, rebound, loose, kind, nonair):
    """4E1AF0: after a4 resolution, on the nonzero ordinary arm. Supplied results at each test."""
    indexes = []
    if opposite:
        indexes.append(9)
    if own:
        if (rebound or loose) and nonair and kind:
            indexes.append(40)
        indexes.append(39 if no in (4, 5, 6) else 38)
    return tuple(indexes)


def board(group, take, own, b1348, opposite, b1340, d):
    if group == 18:
        return None
    if take:
        return 9 if b1348 and opposite else None
    return 41 if own and b1340 and single(d) < 2 else None


# Map reviewed comparisons to the field or predicate *read*, not to a destination.
# No register inference. The immediately preceding cmp/test supplies the literal, the PE supplies both edges.
PASS = {
    'on': (0x513AF2,),
    'own': (0x513B0C,),
    'target': (0x513B7C,),
    'n': (0x513B1B, 0x513B3A, 0x513B59, 0x513B8B, 0x513BAA),
}
BLOCK = {
    'on': (0x50CF96,),
    'value': (0x50CFA0,),
    'target': (0x50CFC6,),
    'tier': (0x50D028, 0x50D02E),
    'own': (0x50D070, 0x50D0F8),
    'marked': (0x50D0E2,),
    'a17': (0x50D0B0,),
}
CONTACT = {
    'on': (0x4DCE58,),
    'own': (0x4DCE72, 0x4DD050),
    'other': (0x4DCF88, 0x4DD0C5),
    'group': (0x4DCE85, 0x4DCEF6),
    'no': (0x4DCF08, 0x4DCF1A),
    'against': (0x4DCF53, 0x4DCF92, 0x4DD013, 0x4DD036),
    'state': (0x4DCFAD, 0x4DD06B, 0x4DD0E0),
    'a3': (0x4DCE8B, 0x4DCEBC, 0x4DCF59, 0x4DCFB3, 0x4DCFE4, 0x4DD019),
    'a4': (
        0x4DCE94,
        0x4DCE9D,
        0x4DCEA6,
        0x4DCEC5,
        0x4DCECE,
        0x4DCED7,
        0x4DCF62,
        0x4DCFBC,
        0x4DCFC5,
        0x4DCFCE,
        0x4DCFED,
        0x4DCFF6,
        0x4DCFFF,
        0x4DD022,
        0x4DD074,
        0x4DD07D,
        0x4DD096,
        0x4DD09F,
        0x4DD0E9,
        0x4DD102,
        0x4DD11B,
        0x4DD124,
        0x4DD12D,
        0x4DD136,
    ),
}


def slice_for(c, fn, start, stop, keys):
    code = [x for x in c.asm(fn) if start <= x[0] <= stop]
    positions = {p: i for i, (p, *_) in enumerate(code)}
    fields = {pc: name for name, pcs in keys.items() for pc in pcs}
    require(
        {p for p, op, _ in code if op.startswith('j') and op != 'jmp'} == fields.keys(), 'all guards annotated'
    )
    reads = {}
    for pc, name in fields.items():
        i = positions[pc]
        _, op, pair = code[i - 1]
        lhs, rhs = pair.split(', ')
        require(op == 'cmp' or op == 'test' and lhs == rhs, 'branch after predicate')
        reads[pc] = (name, int(rhs, 0) if op == 'cmp' else 0)

    def check(want, clear=False, **inputs):
        args = dict(on=1, **inputs)
        pc = start
        visits = []
        pulls = []
        while pc != stop:
            i = positions[pc]
            _, op, operand = code[i]
            nxt = code[i + 1][0]
            if op == 'jmp':
                nxt = int(operand, 0)
            elif pc in reads:
                name, cut = reads[pc]
                x = args[name]
                if {'je': x == cut, 'jne': x != cut, 'jge': x >= cut, 'jle': x <= cut}[op]:
                    nxt = int(operand, 0)
            elif op == 'call' and operand == '0x438e30':
                require(code[i - 3][1] == 'push', 'index literal')
                pulls.append(int(code[i - 3][2], 0))
                visits.append(pc)
            elif pc in (0x4DCF4D, 0x50D058):
                visits.append(pc)
            require(pc < nxt <= stop, f'forward slice {pc:X}')
            pc = nxt
        require(want == tuple(pulls) and len(visits) == len(pulls) + int(clear), f'{fn:X} indexed pulls {args}')
        return csv(map(hx, visits))

    return check


def verify(c):
    instructions(
        c,
        {
            0x51384C: 'mov ecx, dword ptr [ebp + 0x14]',
            0x51384F: 'mov dword ptr [eax + 0x690], ecx',
            0x513AAD: 'call 0x57b2b0',
            0x513AD1: 'call 0x549ca0',
            0x513B02: 'call 0x5813c0',
            0x513B14: 'cmp dword ptr [edx + 0x690], 0',
            0x513B33: 'cmp dword ptr [eax + 0x690], 0',
            0x513B52: 'cmp dword ptr [ecx + 0x690], 5',
            0x513B72: 'call 0x581290',
            0x513B84: 'cmp dword ptr [ecx + 0x690], 0',
            0x513BA3: 'cmp dword ptr [edx + 0x690], 0',
            0x4DCE37: 'call 0x549ca0',
            0x4DCE48: 'mov eax, dword ptr [edx + 4]',
            0x4DCE68: 'call 0x5813c0',
            0x4DCE7E: 'cmp dword ptr [eax + 0x5dc], 0x19',
            0x4DCE87: 'cmp dword ptr [ebp + 0xc], 4',
            0x4DCEEF: 'cmp dword ptr [ecx + 0x5dc], 0xb',
            0x4DCEFE: 'movzx eax, byte ptr [edx + 0x5e5]',
            0x4DCF47: 'mov eax, dword ptr [edx + 0xe8]',
            0x4DCF4D: 'call eax',
            0x4DCF4F: 'cmp dword ptr [ebp - 0x18], 0x1e',
            0x4DCF7E: 'call 0x581290',
            0x4DCF8E: 'cmp dword ptr [ebp - 0x18], 0x1d',
            0x4DD00F: 'cmp dword ptr [ebp - 0x18], 0x1e',
            0x4DD032: 'cmp dword ptr [ebp - 0x18], 0x35',
            0x4DD046: 'call 0x5813c0',
            0x4DD058: 'mov ecx, dword ptr [eax + 0x5a4]',
            0x4DD06D: 'movzx edx, byte ptr [ebp + 0x10]',
            0x4DD0BB: 'call 0x581290',
            0x50CF9C: 'cmp dword ptr [ebp + 0x14], 0',
            0x50CFAD: 'call 0x57b2b0',
            0x50CFBC: 'call 0x581170',
            0x50D01B: 'xor eax, dword ptr [ebp - 0x4b0]',
            0x50D052: 'mov eax, dword ptr [edx + 0xe8]',
            0x50D058: 'call eax',
            0x50D066: 'call 0x5813c0',
            0x50D0D9: 'movzx ecx, byte ptr [eax + 0x571]',
            0x50D0EE: 'call 0x5813c0',
            0x51E8F0: 'call 0x57b2b0',
            0x51E983: 'cmp eax, 3',
            0x51EAB8: 'cmp edx, 4',
            0x51EB1B: 'cmp dword ptr [ebp + 0x14], 1',
            0x51EDA1: 'call 0x581170',
            0x51EDC7: 'call 0x5813c0',
            0x51EEEE: 'cmp dword ptr [ebp + 0x14], 2',
            0x51EF0C: 'cmp dword ptr [ebp + 0x14], 7',
            0x51F10F: 'call 0x581170',
            0x51F135: 'call 0x5813c0',
            0x4E1D88: 'movzx ecx, byte ptr [eax + 0x546]',
            0x4E1DD0: 'call 0x581290',
            0x4E1E14: 'call 0x438e30',
            0x4E1E5E: 'mov byte ptr [ecx + 0x546], 0',
            0x4E2071: 'movzx ecx, byte ptr [eax + 0x541]',
            0x4E2088: 'movzx ecx, byte ptr [eax + 0x53d]',
            0x4E20AB: 'mov eax, dword ptr [eax + 0x550]',
            0x4E20B1: 'cmp eax, dword ptr [edx + 0x560]',
            0x4E20C5: 'movzx eax, byte ptr [edx + 0x53a]',
            0x4E20E0: 'movzx eax, byte ptr [edx + 0x543]',
            0x4E20F7: 'cmp dword ptr [edx + 0x518], 0',
            0x4E2112: 'call 0x5ded00',
            0x4E2128: 'call 0x5813c0',
            0x4E213A: 'cmp dword ptr [edx + 0x568], 1',
            0x4E214C: 'call 0x438e30',
            0x4E24B4: 'call 0x5813c0',
            0x4E24BE: 'je 0x4e261a',
            0x4E25E5: 'cmp ecx, 4',
            0x4E25EE: 'cmp edx, 5',
            0x4E25F7: 'cmp eax, 6',
            0x4E2605: 'call 0x438e30',
            0x4E2615: 'call 0x438e30',
            0x50F5C3: 'cmp dword ptr [eax + 0x5dc], 0x12',
            0x50F5CA: 'je 0x50f911',
            0x50F5D0: 'cmp dword ptr [ebp + 0x10], 0',
            0x50F5D4: 'je 0x50f7a8',
            0x50F5E6: 'movzx eax, byte ptr [edx + 0x544]',
            0x50F62E: 'call 0x581290',
            0x50F672: 'call 0x438e30',
            0x50F853: 'call 0x5813c0',
            0x50F8D8: 'call 0x53a560',
            0x50F8DD: 'fstp dword ptr [ebp - 0x201c]',
            0x50F8E9: 'fcomp qword ptr [0x111e350]',
            0x50F8F4: 'jp 0x50f904',
            0x50F8FF: 'call 0x438e30',
        },
    )
    reals(c, {0x50F8E9: 2})
    witnesses(
        c,
        {
            204900: '== 117',
            204933: 'v76 == 53',
            204948: '1444) == 1',
            206914: 'a4 != 0',
            206934: '+ 32) !=',
            206973: '+ 1360) !=',
            206974: '+ 1347) == 0',
            207042: 'a3 == 6',
            224374: 'a5 <= 0',
            225384: '+ 1340) = 0',
            225404: '+ 32) !=',
            225441: '+ 1340) !=',
            227331: '+ 1680) = a5',
            232140: 'v58, a4',
            232177: 'a5 == 1',
            232250: 'a5 == 2',
        },
    )


def examples(c, book, record):
    throws = slice_for(c, 0x5137E0, 0x513AD1, 0x513BBA, PASS)
    blocks = slice_for(c, 0x50CEC0, 0x50CF8F, 0x50D108, BLOCK)
    bumps = slice_for(c, 0x4DCCC0, 0x4DCE37, 0x4DD146, CONTACT)

    def val(i):
        return book[i] if i is not None else None

    def bases(seq):
        return tuple(book[i] for i in seq)

    def one(i):
        return () if i is None else (i,)

    for n, own, target in product((-10, -5, -4, -3, -2, -1, *range(10)), range(2), range(2)):
        i = passing(n, own, target)
        sites = throws(one(i), n=n, own=own, target=target)
        record('gauge-pass', n, own, target, i, val(i), sites)
    rows = table('本組:號', 'a2 組', 'a3:a4', '本人索引', '基值列', '對方本機索引', '基值列')
    for (group, no), against, state, a3, a4 in product(
        ((25, 2), (1, 1), (11, 116), (11, 117), (11, 118)),
        (29, 30, 53),
        (1, 3),
        (4, 2),
        (1, 2, 3, 7, 9, 10, 34, 37, 39),
    ):
        sample = []
        for own, other in ((1, 0), (0, 1), (0, 0)):
            args = {
                'own': own,
                'other': other,
                'group': group,
                'no': no,
                'against': against,
                'state': state,
                'a3': a3,
                'a4': a4,
            }
            indexes, clear = contact(**args)
            sites = bumps(indexes, clear, **args)
            record('gauge-contact', *args.values(), csv(indexes), csv(bases(indexes)), int(clear), sites)
            if own or other:
                sample.extend([display(indexes), display(bases(indexes))])
        if (
            state == 1
            and a3 == 4
            and (
                (group == 25 and a4 in (9, 34) and against in (29, 53))
                or (group == 1 and (against, a4) in ((30, 37), (53, 39)))
            )
        ):
            rows.append(row(f'{group}:{no}', against, f'{a3}:{a4}', *sample))
    for value, own, target, marked, tier in product((0, 1, 2, 7, 8), range(2), range(2), range(2), range(4)):
        i, clear = block(value, own, target, marked, tier)
        sites = blocks(one(i), clear, value=value, own=own, target=target, marked=marked, tier=tier, a17=0)
        record('gauge-block', value, own, target, marked, tier, i, val(i), int(clear), sites)
    for no, values in KNOWN.items():
        for value, own, target in product(values, range(2), range(2)):
            a = action(no, value)
            i = assists(a, own, target, False, True)[3]
            expected = None
            if no not in (3, 4) and value and (own or target):
                expected = (16 if target else 24) + int(value != 1)
            require(i == expected, 'steal role')
            record('gauge-steal', no, value, own, target, a.name, i, val(i))
    for args in product((1, 4, 5, 6, 10), *([range(2)] * 6)):
        seq = pickup(*args)
        record('gauge-pick', *args, csv(seq), csv(bases(seq)))
    for group, take, own, toss, other, flag in product((1, 18), *([range(2)] * 5)):
        for step in (-1, 0, 1):
            d = neighbor(2, step)
            i = board(group, take, own, toss, other, flag, d)
            record('gauge-board', group, take, own, toss, other, flag, number(d), i, val(i))
    return rows


def report(c, book, record, check):
    verify(c)
    rows = examples(c, book, record)
    document(
        'events',
        '給哪一台加？同一次碰撞能不能連查兩格？',
        [
            [
                '## 先找分支，再查基值',
                '',
                '全篇給 A+4 開、到達所述小段、名單有效。**不是每個輸入組合都有上游動作**。`own` 為 this 本機；另一欄給查鍵或查列結果。兩者都真只測優先順序。`gauge-pass / contact / block` 從 PE 條件跳與前一條比較的常數重走三段，把全部讀取的索引和 v58 呼點與另寫的分人規則逐列相核。',
                '',
                '`51384F` 先抄 a5 到 C+1680。`513AD1…513BBA`：傳者本人時 N=0、負、>5 分別查 5、6、10（各 22）。否則 a4 鍵本機時，0、負分別查 26、27（各 8）。**N=1 兩邊都不加**。這是[上一球](assist-pass.md)的 9:51，不適用 [4A9EF0 長傳](passing-long.md)另一路的 11。',
            ],
            [
                '## 4DCCC0 可能加兩次',
                *rows,
                '',
                '`4DCE37…4DD146`。給 C+1444=1，表按兩台分別列。起初本人可看自己原組 25，另一支才看 a2 本機及對方組 29。雙方看組 30、4:37。**之後** `4DD032` 獨立問組 53、+1444 和 a4，這一小段不重問 a3 是否 4。故同一次 4:9，本人能各加一次 14 的基值，不能合成 28 才乘，也不能只加一次分差項。',
                '',
                '本人原 11:117/118 的 `4DCF4D` 是[問清](gauge-clock.md)，不問目前作用碼。`sites` 也列它，不把它當索引。[碰撞寫入](step-result.md)另有其他條件。',
            ],
            [
                '## 封阻和抄截，對方先問',
                '',
                '* `50CF8F…50D108`，`gauge-block` 設 a17=0。[Block](block-apply.md) 套用 a5>0，a2 列過 `581170` 查 **3=22**，作用 1/2 再問清；反之本人查 **28=8**。a5≤0 則 C+1393 非零且本人查 **29=8**。不是到了 `BlockIn` 才決定。',
                '* `51E890` L232140–232295，沿 [a3=3/4 優先](steal-apply.md)。其餘 a5=1、2…7，a4 列本機取 **16=22、17=18**；非該端而本人取 **24=8、25=8**。逐列和[不開計次](steal-effects.md)的同一對角色交叉核對。',
            ],
            [
                '## 不是所有撿回球都取同一格',
                '',
                '* `4E1AF0` L206914 的 a4 已處理、給非零的一般支。`otherPrev` 要 B1350、B1288 鍵本機且前人與角色不同隊，先加 9。`reboundPath` 是 B1345 有、B1341 無、B1360≠1376；`loose` 是 B1338 有、B1347 無。二者至少一、B1304 有且非 air、本人且 C1384=1 再加 40。最後本人還可依 a3 查 **39**（4、5、6）或 **38**（其他）。[球狀態和 T587](pick-apply.md)另算。',
                '* `50F470` 不在組 18，a5 非零、B1348 及前人異隊本機可取 9。**a5=0** 這邊另看本人、B1340 和球距。`50F8D8 → fstp` 解掉 L225457 的未定暫存；嚴格 <2 才取 41，與[改投後搶板](retry-award.md)相同。表的 B1340 是 L225384 可能清零**之後**的值。',
                '',
                '其他讀點與未展開的條件從[逐索引清單](gauge-source.md)回查；實加要套[當時比例](gauge-meter.md)。',
            ],
        ],
        check,
    )
