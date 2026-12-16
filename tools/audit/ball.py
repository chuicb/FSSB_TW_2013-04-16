"""Compare the ball's state field with the separate integer queue and the Lua accessors."""

import re
from collections import Counter
from typing import NamedTuple

from client import BASE, ROOT, instructions, publish, require, row, table
from court_events import states

TABLES = {
    'ball-states': 'kind state lua luaLine fn site base baseVA pushVA consumer Clines',
}
TICK = 0x480B30
ENQUEUE = 0x480650
HANDLERS = (0x4806A0, 0x480730, 0x480AB0, 0x480AC0)
BASES = {1488: 'C+1488', 136: 'L+136'}


class Change(NamedTuple):
    fn: int
    pc: int
    value: int
    base: str
    load: int = 0
    push: int = 0


def source(b, dst):
    """An immediate move via the character or layer pointer in the preceding instruction."""
    if b[1] == 'mov':
        m = re.fullmatch(rf'{dst}, dword ptr \[e[acd]x \+ (0x5d0|0x88)\]', b[2])
        if m:
            return BASES[int(m[1], 16)]
    return None


def queue_call(code, i):
    require(3 <= i < len(code) and code[i][1:] == ('call', hex(ENQUEUE)), 'queue site')
    push, saved, load = code[i - 3 : i]
    base = source(load, 'ecx')
    reg = saved[2].partition(',')[0]
    require(
        base
        and saved[1] == 'mov'
        and saved[2].startswith(f'{reg}, dword ptr [ebp - ')
        and f'[{reg} + ' in load[2]
        and push[1] == 'push'
        and push[2] in '1234'
        and len(push[2]) == 1,
        f'enqueue argument {code[i][0]:X}',
    )
    return int(push[2]), base, load[0], push[0]


def changes(c):
    for pc in c.xrefs({ENQUEUE})[ENQUEUE]:
        fn = c.fn_at(pc)
        code = c.asm(fn)
        i = code.index((pc, 'call', hex(ENQUEUE)))
        yield Change(fn, pc, *queue_call(code, i))
    # C7 /0 with disp32=0x4f8, no SIB. Many unrelated records also have that offset.
    raw = re.compile(rb'\xc7[\x80-\x83\x85-\x87]\xf8\x04\0\0[\0-\x04]\0\0\0')
    for hit in raw.finditer(c.pe, *c.text):
        pc = BASE + hit.start()
        fn = c.fn_at(pc)
        code = c.asm(fn)
        n = hit[0][6]
        for i, (va, op, s) in enumerate(code):
            if va != pc:
                continue
            m = re.fullmatch(r'dword ptr \[(e\w\w) \+ 0x4f8\], ' + str(n), s)
            require(m and op == 'mov', f'state store {pc:X}')
            if 0x480240 <= fn <= 0x4812D0:
                yield Change(fn, pc, n, 'B')
            elif i and (base := source(code[i - 1], m[1])):
                yield Change(fn, pc, n, base, code[i - 1][0])
            break


def clines(c, item):
    if item.push:
        pattern = rf'sub_480650\(.*?, {item.value}\);'
    else:
        pattern = rf'(?:\+ (?:1272|318)\)|\[318\]) = {item.value};'
    return [n for n in range(c.line[item.fn] + 2, c.stops[item.fn]) if re.search(pattern, c.lines[n])]


def verify(c):
    for slot, fn in [
        (23, TICK),
        (48, 0x47CA70),
        (53, 0x47CBB0),
        (55, 0x47CC10),
        (56, 0x47CC40),
    ]:
        require(c.u32(0x107E0E4 + 4 * slot) == fn, f'ball v{slot}')
    for i, target in enumerate(HANDLERS):
        entry = c.u32(0x480FF0 + 4 * i)
        instructions(
            c,
            {entry: 'mov ecx, dword ptr [ebp - 0xac]', entry + 6: f'call {target:#x}'},
        )
    require(
        [op for _, op, _ in c.asm(HANDLERS[2]) if op != 'int3']
        == ['push', 'mov', 'push', 'mov', 'mov', 'pop', 'ret'],
        '480AB0 empty',
    )
    for name, addr in [
        ('GetBallState', 0x10AF57C),
        ('IsNoGoal', 0x10AF570),
        ('GetShootProb', 0x10AF620),
        ('GetBlockProb', 0x10AF630),
    ]:
        require(c.pe.startswith((name + '\0').encode(), addr - BASE), name)
    instructions(
        c,
        {
            0x47FA16: 'mov dword ptr [eax], 0x107e0e4',
            0x480273: 'mov dword ptr [eax + 0x4f8], 0',
            0x480280: 'mov dword ptr [ecx + 0x4f8], 2',
            0x480327: 'mov byte ptr [eax + 0x53f], 1',
            0x480353: 'mov dword ptr [ecx + 0x560], 0',
            0x48052C: 'fstp dword ptr [eax + 0x500]',
            0x480569: 'fstp qword ptr [eax + 0x520]',
            0x480572: 'mov dword ptr [ecx + 0x550], 0',
            0x4805E6: 'call 0x480680',
            0x480660: 'add ecx, 0x57c',
            0x480666: 'call 0x481c60',
            0x4806AC: 'fstp qword ptr [eax + 0x520]',
            0x4806C9: 'mov dword ptr [edx + 0x4fc], ecx',
            0x4806D2: 'mov dword ptr [edx + 0x4f8], 1',
            0x480771: 'fstp dword ptr [edx + 0x500]',
            0x4807F1: 'mov dword ptr [edx + 0x4fc], ecx',
            0x4807FD: 'mov dword ptr [edx + 0x4f8], 2',
            0x480AE9: 'mov dword ptr [edx + 0x4fc], ecx',
            0x480AF2: 'mov dword ptr [edx + 0x4f8], 4',
            0x480B66: 'cmp dword ptr [eax + 0x58c], 0',
            0x480B81: 'add ecx, 0x57c',
            0x480B87: 'call 0x481bd0',
            0x480BA0: 'sub edx, 1',
            0x480BA9: 'cmp dword ptr [ebp - 0xb0], 3',
            0x480BB8: 'jmp dword ptr [eax*4 + 0x480ff0]',
            0x480BFD: 'call 0x481d90',
            0x480C02: 'jmp 0x480b5e',
            0x480C0D: 'movzx edx, byte ptr [ecx + 0x53f]',
            0x480C3F: 'fcomp qword ptr [0x111e350]',
            0x480C52: 'mov byte ptr [eax + 0x53f], 1',
            0x480C6D: 'cmp dword ptr [edx + 0x4f8], 1',
            0x480C8B: 'fstp qword ptr [ecx + 0x528]',
            0x480C9C: 'cmp dword ptr [edx + 0x4f8], 3',
            0x480CBA: 'fstp dword ptr [ecx + 0x500]',
            0x480CC6: 'cmp dword ptr [edx + 0x518], 0',
            0x480CD5: 'add eax, 0x4bc',
            0x480CE2: 'fld dword ptr [ecx + 0x500]',
            0x480CF1: 'mov ecx, dword ptr [edx + 0x518]',
            0x480CF7: 'call 0x5de030',
            0x480D07: 'cmp dword ptr [eax + 0x4f8], 2',
            0x480D29: 'fstp dword ptr [edx + 0x500]',
            0x480D44: 'fstp qword ptr [ecx + 0x520]',
            0x480DC5: 'call 0x5ce950',
            0x9C4ED8: 'push 0x9ed9d0',
            0x9C4EDD: 'push 0x10af57c',
            0x9C4EE2: 'push 0x9ed970',
            0x9C4EE7: 'push 0x10af570',
            0x9ED9DD: 'mov eax, dword ptr [ecx + 0x4f8]',
            0x9ED97D: 'cmp dword ptr [ecx + 0x4f8], 3',
            0x9ED98C: 'cmp dword ptr [eax + 0x518], 0',
            0x9ED9A1: 'call 0x5ddfb0',
            0x9ED9B3: 'movzx eax, byte ptr [edx + 0x53f]',
            0x4D6B32: 'mov dword ptr [edx + 0x4f8], 2',
            0x4D6CA1: 'mov dword ptr [edx + 0x504], 0',
            0x4D6CB4: 'mov byte ptr [ecx + 0x53f], 0',
            0x4D6A40: 'cmp dword ptr [ecx + 0x80], 9',
            0x9C4E74: 'push 0x9ee5a0',
            0x9C4E79: 'push 0x10af630',
            0x9C4E7E: 'push 0x9ee530',
            0x9C4E83: 'push 0x10af620',
            0x9EE552: 'mov eax, dword ptr [edx + 0x208]',
            0x9EE5C0: 'mov eax, dword ptr [edx + 0x214]',
            0x57A877: 'fldz',
            0x57A8A7: 'fldz',
        },
    )


def character_paths(c):
    rows = []
    for vt in (0x1082624, 0x108288C, 0x10ACCD4):
        handlers = [c.u32(vt + 4 * k) for k in (25, 95, 97, 130, 133)]
        require(
            handlers[:2] == [0x52EF50, 0x4B73C0]
            and handlers[2:]
            == ([0x972DD0, 0x96B410, 0x9729E0] if vt == 0x10ACCD4 else [0x4CBED0, 0x57A870, 0x57A8A0]),
            f'character vtable {vt:X}',
        )
        rows.append(row(f'{vt:X}', *(f'{fn:X}' for fn in handlers)))
    instructions(
        c,
        {
            0x4CBEDD: 'je 0x4cbeff',
            0x4CBEF1: 'mov edx, dword ptr [edx + 0x560]',
            0x4CBEF7: 'mov dword ptr [ecx + 0x550], edx',
            0x4CBF08: 'mov dword ptr [ecx + 0x550], 0',
            0x97303B: 'mov dword ptr [edx + 0x550], eax',
            0x9731E0: 'mov dword ptr [edx + 0x550], 0',
            0x4E2EFE: 'mov dword ptr [ecx + 0x5f4], edx',
            0x4E2F0D: 'mov byte ptr [eax + 0x5f8], cl',
            0x4E36F7: 'call 0x53a3d0',
            0x4E371D: 'call 0x52cf00',
            0x4E3722: 'push 0',
            0x4E372A: 'call 0x49bdc0',
            0x4E3735: 'mov byte ptr [eax + 0x6c9], 1',
            0x4E42D8: 'je 0x4e5e8d',
            0x4E5E93: 'movzx eax, byte ptr [edx + 0x6c9]',
            0x4E5E9C: 'je 0x4e5eef',
            0x4E5EB3: 'fstp dword ptr [edx + 0x6b8]',
            0x4E5EBF: 'fld dword ptr [eax + 0x724]',
            0x4E5EC5: 'fadd dword ptr [ebp + 8]',
            0x4E5ECE: 'fstp dword ptr [ecx + 0x724]',
            0x4E5EE9: 'fstp dword ptr [eax + 0x6c4]',
            0x4E63CF: 'movzx ecx, byte ptr [eax + 0x6c8]',
            0x4E641A: 'fld dword ptr [eax + 0x724]',
            0x4E6426: 'fld dword ptr [ecx + 0x6c0]',
            0x4E6433: 'jp 0x4e64b4',
            0x4E643B: 'mov byte ptr [edx + 0x6c9], 1',
            0x4E6448: 'mov byte ptr [eax + 0x6c8], 0',
            0x4E6461: 'fsub dword ptr [edx + 0x6c0]',
            0x4E64A2: 'call 0x52cf00',
            0x4E64A7: 'push 1',
            0x4E64AF: 'call 0x49bdc0',
            0x52CF6E: 'mov dword ptr [eax + 0x5dc], ecx',
            0x52CF7A: 'mov byte ptr [edx + 0x5e5], al',
            0x53A405: 'mov byte ptr [ecx + 0x6c9], 0',
            0x53A40F: 'mov byte ptr [edx + 0x6ca], 0',
            0x53A42F: 'fstp dword ptr [edx + 0x724]',
            0x49BF46: 'call 0x5542e0',
            0x49BF57: 'mov dword ptr [edx + 0x518], eax',
            0x49C329: 'call 0x5813c0',
            0x49C744: 'mov eax, dword ptr [edx + 0x184]',
            0x49C752: 'call 0x53f300',
            0x49C7EA: 'call 0x553d10',
            0x53F30A: 'movzx ecx, byte ptr [eax + 0x96c]',
            0x53F322: 'call 0x4c8f20',
            0x53F333: 'mov eax, dword ptr [edx + 0x184]',
            0x53F340: 'movzx edx, byte ptr [ecx + 0x96d]',
            0x53F354: 'mov dword ptr [ecx + 0x550], 0',
            0x49D5B1: 'call 0x5542e0',
            0x49D5C2: 'mov dword ptr [edx + 0x518], eax',
            0x49D6B3: 'call 0x5813c0',
            0x49D6E9: 'mov eax, dword ptr [edx + 0x55c]',
            0x49D6FC: 'mov eax, dword ptr [edx + 0x558]',
            0x49D70F: 'mov eax, dword ptr [edx + 0x554]',
            0x49D722: 'mov eax, dword ptr [edx + 0x550]',
            0x49D72A: 'fld dword ptr [ebp - 0x5c]',
            0x49D737: 'fld dword ptr [ecx + 0x6c0]',
            0x4E6A7E: 'movzx edx, byte ptr [ecx + 0x6c9]',
            0x4E6A87: 'je 0x4e6aae',
            0x4E6A8C: 'call 0x53a290',
            0x4E6A9A: 'mov byte ptr [ecx + 0x53e], 1',
            0x4E6AA4: 'mov dword ptr [edx + 0x5a4], 2',
            0x4E6AB1: 'mov byte ptr [eax + 0x6c9], 0',
            0x4E6AC8: 'fstp dword ptr [edx + 0x6c4]',
            0x4E6ABD: 'fstp dword ptr [ecx + 0x724]',
            0x51356C: 'cmp dword ptr [eax + 0x6d4], 0',
            0x51357C: 'call 0x53a290',
            0x51359D: 'fstp dword ptr [eax + 0x724]',
            0x53A29A: 'mov byte ptr [eax + 0x6ca], 1',
            0x53A2B4: 'mov byte ptr [eax + 0x541], 1',
            0x53A2C4: 'cmp dword ptr [edx + 0x518], 0',
            0x53A2CB: 'je 0x53a352',
            0x53A2E0: 'call 0x5de810',
            0x53A2E8: 'fstp dword ptr [edx + 0x6bc]',
            0x53A304: 'cmp edx, 0x8e',
            0x53A316: 'cmp ecx, 0x8f',
            0x53A329: 'push 0xb',
            0x53A32E: 'call 0x5450c0',
            0x53A343: 'fadd qword ptr [0x107dda8]',
            0x53A35B: 'mov dword ptr [edx + 0x4f8], 3',
        },
    )
    return rows


def report(c, record, check):
    def hx(pc):
        return f'{pc:X}' if pc else ''

    verify(c)
    vtables = character_paths(c)
    lua = states((ROOT / 'work_dreamAI/Script/system_const.lua').read_bytes(), b'BALLSTATE')
    require(
        [lua[i][1] for i in range(5)] == ['NONE', 'USER', 'LOSE', 'SHOOT', 'PASS'],
        'ball enum',
    )
    sites = sorted(changes(c))
    counts = Counter((bool(item.push), item.value) for item in sites)
    grouped = Counter((item.fn, bool(item.push), item.value) for item in sites)
    require(counts[True, 3] == 0 and counts[False, 3] == 1, 'ball SHOOT sources')
    rows = []
    for item in sites:
        lines = clines(c, item)
        require(
            len(lines) == grouped[item.fn, bool(item.push), item.value],
            f'ball sites {item.fn:X}',
        )
        line, tag = lua[item.value]
        kind = 'queue' if item.push else 'store'
        consumer = f'{HANDLERS[item.value - 1]:X}' if item.push else ''
        source_lines = ','.join(map(str, lines))
        record(
            'ball-states',
            kind,
            item.value,
            tag,
            line,
            hx(item.fn),
            hx(item.pc),
            item.base,
            hx(item.load),
            hx(item.push),
            consumer,
            source_lines,
        )
        rows.append(
            row(
                hx(item.fn),
                hx(item.pc),
                item.base,
                kind,
                item.value,
                tag,
                consumer or '–',
                source_lines,
            )
        )
    out = [
        '# 球的兩種狀態寫法與三個計時位置',
        '',
        '[判讀](../court.md) · [角色通知](court-events.md) · [角色動作佇列](court-queue.md) · [工具](../../tools/audit/ball.py)',
        '',
        '## 球的佇列與角色的佇列不同',
        '',
        '`B` 指球，`C` 指角色，`L` 指邏輯層。`47FA16` 寫 `CLogicBall` 表 `107E0E4`，v23 是 `480B30`。`9C4ED8` 連 `GetBallState → 9ED9D0`，讀 B+1272（L775717、798319）。名稱另外對讀 `system_const.lua` 的 `BALLSTATE_`。',
        '',
        '`480650` L163658 把整數交給 B+1404；`480B30` L163817–163837 先看 +1420，從 `481BD0` 取值，減 1 查 `480FF0`，`481D90` 移出後再查。不是即刻執行，亦非層 +28 的 168 B 紀錄。三個有改值的處理函式都先備份到 B+1276。',
    ] + table(
        '值',
        'Lua / 行',
        '直接寫點',
        '入列點',
        '佇列分支',
        '處理函式',
        '其後依 B+1272 更新',
    )
    notes = (
        '沒有專用臂',
        '累加 +1320 (double)',
        '累加 +1280 和 +1312，5CE950',
        '累加 +1280，有解才取樣',
        '此 switch 沒有專用臂',
    )
    for n, note in enumerate(notes):
        line, tag = lua[n]
        out.append(
            row(
                n,
                f'{tag} / {line}',
                counts[False, n],
                counts[True, n],
                f'{c.u32(0x480FF0 + 4 * (n - 1)):X}' if n else '–',
                f'{HANDLERS[n - 1]:X}' if n else '–',
                note,
            )
        )
    out += (
        [
            '',
            '- L163523–163525、`480273 / 480280` 連寫 0 再 2，不是從這裡推出球常駐 0。`480AB0`（C 的 unknown_libname_64）只有函式進出，狀態 3 在 `53A35B` 直接寫。',
            '- L163853–163872：`480CF7` 以 B+1304 的解和 B+1280 的 float 時間查 `5DE030`，目的 B+1212。切到 2 的 `480730` 會清 B+1280，之後 `480D44` 還累加 double B+1312。`4806A0` 會清 B+1312。不能把兩個量合併成角色 +1828。',
            '- L775716、798309–798313 的 `IsNoGoal` 查狀態 3、有解、解 +9=0、B+1343 非零，並非只讀 airball。`4D6CB4` 可清 B+1343；L163839–163845 為零時累加 +1328，超過 2 又設 1。',
            '',
            '## 角色：準備、出手、持球',
            '',
            '表中槽號從 0 起。`GetShootProb` / `GetBlockProb` 走 `9EE530 / 9EE5A0`（L775726–775727、798708–798734），對下面最後兩欄的回傳值限在 0…100；前兩張表這兩欄都是回 0 的短函式。這兩個腳本名稱不能當作 v95 的實測機率。',
        ]
        + table('角色虛表', 'v25', 'v95', 'v97', 'v130', 'v133')
        + vtables
    )
    out += (
        [
            '',
            '1. `4E2E80` L207372–207391、207514–207517 將動作碼寫 C+1524/+1528，`53A3D0` 清 +1737/+1738 和計時，`52CF00` 寫 C+1500/+1509，再 `49BDC0(0)`，置 +1737。狀態和子碼的寬度不同。',
            '2. `4CBED0` L197231–197234 依真假寫 B+1360：取 B+1376 或 0。Practice `972DD0` 在兩處同形寫入前有其他條件（L741385–741492）。`49BDC0(0)` 在 `5813C0` 通過後可另判；如 `49C744…49C7EA` 的 v97 → `53F300` → `553D10`。L246969–246977 的 +2412 可觸發再判，否則 +2413 可清 B+1360。L175038–175137 特定模式也可改解序號或重選。',
            '3. `49BF46`（參數 1）或 `49D5B1`（0 臂）從 B+1364、1360、1368 查 `5542E0`，寫 B+1304。`49D6B3` 後還要過條件才送 1007。選軌跡用 **正值**，到期比較用 **相等**，不自動等價。',
            '4. `ShootOut` 的 11/12 進 `4E6960`，+1737 非零才呼叫 `53A290`；18 進 `513560`，門檻是 +1748。`53A290` L244530–244546 設 +1738；有解才寫 +1724 為解的 time。若為 11:142/143，或 `5450C0(11, 子碼)` 為真（L250100–250101），再加約 0.1。這與 `534CF0` 的查詢加值是兩處。直接設球狀態 3 的指令在有解判斷之外。',
            '5. `4D6650` L202035–202039 排入 1。層 +128 不為 9 才把 B+1284 備份到 +1288，再把傳入紀錄第一值存 +1284。`TipIn` 狀態 17 的 `52FB35` 還在呼叫前直接寫 1，不能推廣成每次持球都要等下一次更新。',
            '',
            '### 同一個角色計時欄，在出手前後各用一次',
            '',
            '- `4E4270` 裡 `v61` 是 float 指標，L208609–208614 的 `[430] / [457] / [433]` 是 C+1720、1828、1732。+1737 非零時三者都累加。這是[勾射火鍋分支](court-events.md)取對方 +1828 的一個來源。',
            '- `4E6960` L208927–208935 在 +1737 非零臂置 B+1342=1 及 C+1444=2，兩臂會合後清 C+1737、1828、1732。`4E4270` L207989–207992 另在 +1738 非零時用 +1828 累加，改與 +1724 比較；見[到期與比分](scoring.md)。不是接著把出手前的值累加到解的 time。',
            '- `4E63CF…4E64AF` L208693–208704 還有 +1736 非零的分支。+1828 達 +1728 才換旗標，扣掉這段時間、清 +1728，`52CF00` 後用 `49BDC0(1)`。不能將所有 +1828 讀寫都算進同一個階段。',
            '',
            '## 按寫入點回查',
            '',
            '`store` 只找 PE 以位移 +1272 寫立即數 0…4 的 DWORD，限 `480240…4812D0` 內的函式或緊鄰 `C+1488` / `L+136` 的取指標指令。`queue` 只收 E8 直呼 `480650`，檢查其前的 push 與 ECX 來源。另有直接呼叫處理函式、經暫存器寫入等可能；這不是執行次數或完整狀態圖。',
            '',
            '同一函式、同種類及數值的 C 行是候選集；不按順序強配，`ball-states.tsv` 另留取指標及 push 的 VA。',
        ]
        + table('所在函式', '寫或 call', '取得 B', '方式', '值', 'Lua', '若入列', 'C 行')
        + rows
    )
    publish('ball-states.md', out, check)
