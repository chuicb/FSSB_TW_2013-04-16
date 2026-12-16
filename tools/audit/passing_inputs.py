"""The four S24 wrappers share a body. Decode the allow-list including calls returning a byte."""

from itertools import product

from client import instructions, require, row, table
from creation_ui import csv, witnesses
from opening_probe import census
from opening_toss import TABLE
from passing_probe import CHAR, document, hx, slots
from room_probe import immediate

TABLES = {
    'passing-order': 'vt tick K2 rank site handler test',
    'passing-wrappers': 'test fn skillVA pushVA callVA retVA line testVA consumeVA',
    'passing-allowed': 'state sub source arg C cmpVA branchVA',
    'passing-extras': 'C1428 flag6AA8 b2076 b2077 b2078 b2079 b2080 b2081 allow1 allow2',
    'passing-gates': 'scenario consumed stop',
}
WRAPPERS = {16: (0x4CE150, 198303), 15: (0x4D1810, 199777), 17: (0x4CE1E0, 198328), 18: (0x4CE270, 198353)}
FIXED = {
    33: (),
    31: (7,),
    1: tuple(range(1, 8)),
    2: tuple(range(2, 8)),
    4: (1, 2, 3, 4, 8, 9, 11, 12, 13, 14, 15, 16, 17),
}


def window(active, gate, stage, ui, locked):
    return bool(active and (gate or stage == 1) and not ui and not locked)


def wrapper(ball, role, state, skill, pending):
    return ball == 1 and state not in (9, 10) and role == 1 and skill != 0 and pending not in (42, 43)


def extras(kind, flag):
    if not flag:
        return (4, 5, 4, 5, 11, 10) if kind else (4, 5, 7, 6, 9, 8)
    if kind == 0:
        return 15, 16, 17, 18, 24, 23
    if kind in (2, 5, 6):
        return 11, 12, 13, 14, 20, 19
    return 13, 14, 15, 16, 22, 21


def allowed(state, sub, fields):
    return (
        state == 33
        or sub in FIXED.get(state, ())
        or (state == 1 and sub in fields[:2])
        or (state == 2 and sub in fields[2:])
    )


def attempt(
    *,
    ready=True,
    excluded=False,
    access=True,
    pressed=True,
    key=2,
    legal=True,
    found=True,
    block=False,
    value=40,
    flag=False,
    special=False,
):
    """Start inside 4CD8B0 with a known key number. Return whether 541B60 is called, not input state."""
    for test, stop in [(ready, '1912'), (not excluded, '25 / 544960'), (access, '5813C0'), (pressed, 'v85')]:
        if not test:
            return False, stop
    for test, stop in [
        (key != 0, '空格'),
        (legal, '1500 / 1509'),
        (found, '57B2B0'),
        (not block, '53EC60'),
        (value == 40, '1480'),
        (not (flag and special), '改走 24'),
    ]:
        if not test:
            return True, stop
    return True, '量距離'


def loops(c, record):
    reverse = {f: key for key, (f, _) in WRAPPERS.items()}
    both = (0x4CCEE0, 0x4CD420, 0x4D18A0, 0x4CE150, 0x4D1810, 0x4CE300)
    expected = (*both, 0x4CE1E0, 0x4CE270, *both)
    for vt, fn, *_ in TABLE:
        slots(c, vt, {62: fn})
        calls = [
            (p, int(z, 0))
            for p, o, z in c.asm(fn)
            if o == 'call' and z.startswith('0x') and int(z, 0) in expected
        ]
        require(tuple(f for _, f in calls) == expected, hx(fn))
        for i, (pc, f) in enumerate(calls):
            record('passing-order', hx(vt), hx(fn), int(i < 8), 1 + i % 8, hx(pc), hx(f), reverse.get(f))
    census(c, {0x4CD8B0: tuple(sorted(fn + 0x78 for fn, _ in WRAPPERS.values()))})
    template = []
    for i, (num, (fn, n)) in enumerate(WRAPPERS.items()):
        branch = []
        for pc, op, z in c.asm(fn):
            if op.startswith('j'):
                z = str(int(z, 0) - fn)
            if pc == fn + 0x73:
                require((op, z) == ('push', hex(num)), hx(pc))
                z = 'key'
            branch.append((pc - fn, op, z))
            if op == 'ret':
                break
        require(not template or template == branch, hx(fn))
        template = branch
        test, consume = 0x4CD948 + i * 30, 0x4CD953 + i * 30
        instructions(c, {test: f'cmp dword ptr [ebp + 8], {num:#x}'})
        require(immediate(c, consume, 0x541B60) == num, 'consume input')
        witnesses(c, {n: f', {num});'})
        record(
            'passing-wrappers',
            num,
            hx(fn),
            hx(fn + 0x50),
            hx(fn + 0x73),
            hx(fn + 0x78),
            hx(fn + 0x80),
            n,
            hx(test),
            hx(consume),
        )
        yield row(num, hx(fn), hx(fn + 0x50), hx(fn + 0x78), hx(consume))


def comparisons(c, record):
    code = c.asm(0x4CD8B0)
    fields = {0x541D90: (0, 1), 0x541DC0: (2, 3), 0x541DF0: (4, 5)}
    actual = {}
    for i, (pc, o, z) in enumerate(code):
        if not 0x4CD9CB <= pc < 0x4CDCAF or o != 'cmp':
            continue
        branch, j, target = code[i + 1]
        if '0x5dc]' in z:
            state = int(z.split(', ')[1], 0)
            actual[state] = []
            if state != 33:
                continue
            sub, src, arg, offset = '*', '整組', None, None
        elif 'esi,' in z:
            site, op, name = code[i - 2]
            callee = int(name, 0)
            arg = immediate(c, site, callee)
            require(op == 'call' and arg in fields[callee], hx(site))
            offset = 2076 + arg
            sub, src = None, hx(callee)
        else:
            sub, src, arg, offset = int(z.split(', ')[1], 0), '常值', None, None
            actual[state].append(sub)
        require((j, target) == (('jne', '0x4ce13f') if pc == 0x4CDCA6 else ('je', '0x4cdcaf')), hx(pc))
        record('passing-allowed', state, sub, src, arg, offset, hx(pc), hx(branch))
    require({k: tuple(v) for k, v in actual.items()} == FIXED, '4CD8B0: accepted states')
    pattern = tuple(
        int(z.split(', ')[1], 0)
        for _, op, z in c.asm(0x541C10)
        if op == 'mov' and z.startswith('byte ptr [') and '0x8' in z
    )
    require(
        pattern == (*extras(0, 1), *extras(2, 1), *extras(1, 1), *extras(0, 0), *extras(1, 0)[2:]), '541C10'
    )
    for kind, flag in product(range(7), (0, 1)):
        f = extras(kind, flag)
        accepted = [csv(v for v in range(256) if allowed(state, v, f)) for state in (1, 2)]
        record('passing-extras', kind, flag, *f, *accepted)
        if kind < 3:
            yield row(kind, flag, csv(f), *accepted)


def verify(c):
    slots(c, CHAR, {62: 0x484EC0, 85: 0x4D4460})
    instructions(
        c,
        {
            0x485258: 'cmp dword ptr [ecx + 0x604], 0',
            0x48525F: 'jne 0x485266',
            0x485320: 'cmp dword ptr [0x11b6c74], 0',
            0x485327: 'jne 0x485342',
            0x485335: 'cmp dword ptr [eax + 0x80], 1',
            0x48533C: 'jne 0x48550c',
            0x485354: 'mov cl, byte ptr [eax + 0x144]',
            0x485369: 'jne 0x48550c',
            0x48537B: 'movzx edx, byte ptr [ecx + 0x344]',
            0x485384: 'jne 0x48550c',
            0x4853E4: 'mov edx, dword ptr [ecx + 0x1298]',
            0x4853F0: 'cmp dword ptr [ebp - 0xc8], 2',
            0x4853F7: 'jne 0x4854a0',
            0x485409: 'call 0x486f40',
            0x4D194A: 'call 0x4b14c0',
            0x4D1A59: 'call 0x4b14c0',
            0x4CE389: 'movzx ecx, byte ptr [eax + 0x2bc]',
            0x4CE397: 'call 0x4ba640',
            0x4CE3A7: 'movzx ecx, byte ptr [eax + 0x2ae]',
            0x4CE3BB: 'movzx ecx, byte ptr [eax + 0x2d2]',
            0x4CE3C9: 'call 0x4b3310',
            0x4CE3D9: 'movzx ecx, byte ptr [eax + 0x2c6]',
            0x4CE3F0: 'call 0x4a1420',
            0x4CE40E: 'call 0x5458d0',
            0x4CE162: 'cmp dword ptr [ecx + 0x4f8], 1',
            0x4CE169: 'jne 0x4ce1cd',
            0x4CE16E: 'cmp dword ptr [edx + 0x5dc], 9',
            0x4CE175: 'je 0x4ce1cd',
            0x4CE17A: 'cmp dword ptr [eax + 0x5dc], 0xa',
            0x4CE181: 'je 0x4ce1cd',
            0x4CE186: 'mov edx, dword ptr [ecx + 0x5a4]',
            0x4CE18F: 'cmp dword ptr [ebp - 8], 1',
            0x4CE195: 'jmp 0x4ce1cd',
            0x4CE1A0: 'movzx edx, byte ptr [ecx + 0x2b8]',
            0x4CE1A9: 'je 0x4ce1cd',
            0x4CE1AE: 'cmp dword ptr [eax + 0x5f4], 0x2a',
            0x4CE1B5: 'je 0x4ce1cd',
            0x4CE1BA: 'cmp dword ptr [ecx + 0x5f4], 0x2b',
            0x4CE1C1: 'je 0x4ce1cd',
            0x4CE1D0: 'ret 4',
            0x4CE143: 'ret 4',
            0x4CD8BD: 'movzx ecx, byte ptr [eax + 0x778]',
            0x4CD8E7: 'call 0x544960',
            0x4CD918: 'call 0x5813c0',
            0x4CD935: 'mov eax, dword ptr [edx + 0x154]',
            0x4CD93B: 'call eax',
            0x4CD942: 'je 0x4ce13f',
            0x4CD9BE: 'cmp dword ptr [ebp - 8], 0',
            0x4CD9C2: 'je 0x4ce13f',
            0x4CDCC4: 'call 0x57b2b0',
            0x4CDCD5: 'call 0x53ec60',
            0x4CDCE4: 'cmp dword ptr [edx + 0x5c8], 0x28',
            0x4CDCF5: 'movzx ecx, byte ptr [eax + 0x8cc]',
            0x4CDD07: 'call 0x5488b0',
            0x4CDD15: 'jmp 0x4ce13f',
            0x541D02: 'cmp dword ptr [0x11b6aa8], 0',
            0x541DA0: 'mov al, byte ptr [eax + 0x81c]',
            0x541DAD: 'mov al, byte ptr [ecx + 0x81d]',
            0x541DD0: 'mov al, byte ptr [eax + 0x81e]',
            0x541DDD: 'mov al, byte ptr [ecx + 0x81f]',
            0x541E00: 'mov al, byte ptr [eax + 0x820]',
            0x541E0D: 'mov al, byte ptr [ecx + 0x821]',
            0x579F49: 'mov dword ptr [edx + 0x5c8], 0x28',
            0x57A112: 'mov byte ptr [edx + 0x778], 1',
            0x5137F5: 'mov byte ptr [eax + 0x778], 0',
            0x5164CC: 'mov byte ptr [eax + 0x778], 1',
            0x5201EC: 'mov byte ptr [eax + 0x778], 1',
        },
    )
    witnesses(
        c,
        {
            165747: '11B6C74',
            165750: '+ 324',
            165762: 'sub_4D1810',
            198079: '544960',
            198114: '== 33',
            198172: '== 40',
            198174: 'sub_5488B0',
            198378: '4B3310',
            227326: '1912',
            228562: '1912',
            246756: '43E160',
            248207: '1428',
            248240: '2076',
            251945: '24,',
            277987: '1480',
            278018: '1912',
        },
    )


def report(c, record, check):
    verify(c)
    calls = [
        '## 四個入口和一次更新',
        '',
        '以下限 `1082624` 的 C.v62 `484EC0`。C+1540 非零時，先經[播放更新](passing-notices.md)再到 v63 [收集鍵](passing-marks.md)。再看 `11B6C74` 非零或 L+128=1，並且 G+324、P+836 都為 0。這個門擋的是一串輸入處理，**不擋前面的建表，跳到 `48550C` 也不是退出整輪**。',
        '',
        '兩路先有[跳球的兩個入口](opening-toss.md)，然後 `4D18A0`（含 `4B14C0`）→16→15→`4CE300`。K=2 在前面多 `486F40`、尾端多 17→18。三張角色表的 v62 共有相同的 8+6 個選定直呼，見 `passing-order.tsv`；虛呼的實作另核。',
        *table('參數', '入口', '讀 S24', '呼 4CD8B0', '呼 541B60'),
        *loops(c, record),
        '',
        '`4CE300` 自己還有角色與狀態檢查。在角色 1，P+700→`4BA640` 優先，再是 +686 或 +722→`4B3310`（內有 v85(19)，L185149）；否則 +710 且 `11B6994=0`→`4A1420`，另一臂 +734→[5458D0 快速運球](passing-dribble.md)。這些不是第五個 S24 入口，前面任何動作都可能改後面的條件。',
        '',
        '四個入口的指令到 ret 相同（正規化分支位置及按鍵參數），都要求 B+1272=1、C+1500 非 9、10、C+1444=1、P+696 非零、C+1524 非 42、43。`4CE143` ret 4，只把一個參數算進堆疊。',
    ]
    states = [
        '## 哪些狀態允許取到目標？',
        '',
        '`4CD8B0` 先看 C+1912、25 搭配 `544960` 的排除、`5813C0` 和 v85。進到四個分支時，**先 `541B60` 才讀格子**。鍵=0 或接著的狀態檢查未過，都可能已經消耗輸入。',
        '',
        'C+1500 整組 33；31 只取 7；4 只取 '
        + csv(FIXED[4])
        + '。1、2 分別有 1…7 和 2…7，另加 `541D90/DC0/DF0` 從 C+2076…2081 回傳的 byte。`passing-allowed.tsv` 從比較指令列到分支（末筆反向），下表以 `541C10` 初始化且不再改寫為例。',
        *table('C+1428', '11B6AA8', '2076…2081', '狀態 1 子號', '狀態 2 子號'),
        *comparisons(c, record),
        '',
        '剩下還要 `57B2B0` 找到、`53EC60` 為假（+1524=11 且 `43E160(+1528)` 非 −1 才擋）、C+1480=40。+2252 非零會先試 `5488B0`，它本身清 +2252；回非零改走[第 24 組](passing-special.md)，否則進[四個距離分支](passing-ranges.md)。',
        '',
        '`579A00` L277987、278018 寫 +1480=40、+1912=1；`5137E0` 起手就清 +1912，`AnimEnd` 的 9 和 24 各由 `5164C0`、`5201E0` 再置 1。這不是所有寫點的清單，也不是按一次保證傳成。',
    ]
    for sample, opts in [
        ('暢通', {}),
        ('另一條件', {'special': True}),
        ('改道', {'flag': True, 'special': True}),
        ('2252未改道', {'flag': True}),
        ('空鍵', {'key': 0}),
        ('非40', {'value': 39}),
        *((k, {k: False}) for k in ('ready', 'access', 'pressed', 'legal', 'found')),
        *((k, {k: True}) for k in ('excluded', 'block')),
    ]:
        consumed, stop = attempt(**opts)
        record('passing-gates', sample, int(consumed), stop)
    document('inputs', '一次更新會依序試 16、15，何時才試 17、18？', [calls, states], check)
