"""Follow the reviewed PE branches two ways: selected PC paths vs. the independent event functions."""

import re
from itertools import product

from assist_probe import display, document
from assist_records import V88, Shot, due, game, release
from client import instructions, require, row, table
from creation_ui import csv, witnesses
from jumper_route import follow
from passing_probe import hx
from play_modes import FS
from play_totals import fields

TABLES = {
    'assist-stores': 'fn store Cline offset tag i j local load add',
    'assist-routes': 'case phase fn start stop length branches calls offsets v86 v88 v110',
    'assist-trace': 'case phase order pc op arg next',
    'assist-side': 'byte11 mod4 mod2 both5 mod3 reads second third writes984',
}
FUNCTIONS = (0x518D60, 0x4E6960, 0x513560, 0x4E4270)
CELLS = {
    0x519EC9: 607,
    0x519EF2: 608,
    0x519F43: 604,
    0x4E6BB1: 594,
    0x4E6BF3: 598,
    0x4E6C09: 596,
    0x4E6C1F: 600,
    0x51369A: 594,
    0x4E4640: 605,
    0x4E50B1: 599,
    0x4E50CD: 597,
    0x4E50E9: 601,
    0x4E5109: 609,
}


def stores(c):
    """Only direct fixed displacements inside these four functions. Pair with ++ lines by cell."""
    found = {}
    for fn in FUNCTIONS:
        code = c.asm(fn)
        lines = {}
        for j, s in enumerate(c.body(fn), c.line[fn]):
            m = re.search(r'\+\+.*(?:\[|\+ )(\d+)[\]\)];', s)
            if m and 594 <= int(m[1]) <= 609:
                require(int(m[1]) not in lines, 'one line per T increment here')
                lines[int(m[1])] = j
        for i, (pc, op, args) in enumerate(code):
            m = re.fullmatch(r'byte ptr \[(\w+) \+ (0x\w+)\], (\w+)', args)
            if not m or op != 'mov' or not 594 <= int(m[2], 0) <= 609:
                continue
            base, disp, byte = m.groups()
            p = int(disp, 0)
            before, load, add, again = code[i - 4 : i]
            r, tmp = before[2].split(', ')
            require(
                before[1] == 'mov'
                and tmp.startswith('dword ptr [ebp - ')
                and load[1:] == ('mov', f'{byte}, byte ptr [{r} + {disp}]')
                and add[1:] == ('add', f'{byte}, 1')
                and again[1:] == ('mov', f'{base}, {tmp}'),
                f'{pc:X}: same byte and T',
            )
            found[pc] = p
            yield fn, pc, lines.pop(p), p, tmp, load[0], add[0]
        require(not lines, 'all C fixed increments identified')
    require(found == CELLS, 'assist store census')


def side(byte, four, two, both, three):
    """At 5D8DD0, nonnegative remainder examples only. Return read count, slots 1/2, local copy flag."""
    require(four in range(4) and two in range(2) and three in range(3), 'supplied residues')
    if four:
        return 1, 0, 0, False
    if byte and not two:
        return 2, 0, 0, True
    return 2 + int(byte), 36, 2 if both else 16, True


def choose_out(group, m, armed, local, person, value, flag, mark):
    """Take only these conditional jumps. Inputs other than those indicated have no effect on the segment."""
    take = set()
    if group == 18:
        if not armed:
            take.add(0x513573)  # +1748 here
        elif m.f:
            take.add(0x5135DC)
            if m.f & 0x24:
                take.add(0x5136AB)
            elif m.f != 128:
                take.add(0x5136B7)
                return take
            if flag:
                take.add(0x5136C5)
            elif not value:
                take.add(0x5136D7)
        elif not local:
            take.add(0x51360D)
        elif not m.master:
            take.add(0x513646)
        elif not m.active:
            take.add(0x513660)
        elif not m.present:
            take.add(0x513689)
    else:
        if not armed:
            take.add(0x4E6A87)
        if not local:
            take.add(0x4E6AF7)
        elif m.f:
            take.update((0x4E6B2B, 0x4E6C33))
            if person != 1:
                take.add(0x4E6C4B)
            elif not value:
                take.add(0x4E6C5D)
        elif not m.master:
            take.add(0x4E6B64)
        elif not m.active:
            take.add(0x4E6B82)
        elif not m.present:
            take.add(0x4E6B9D)
        elif mark in (1, 2, 3):
            take.add((0x4E6BD5, 0x4E6BDB, 0x4E6BE1)[mark - 1])
    return take


def window(m, local, owner, former, person, aux):
    """4E4446..4E4646 only. Requires flag and held < 3."""
    take = set()
    if not local:
        take.add(0x4E447D)
    elif not owner:
        take.add(0x4E449F)
    elif person != 1:
        take.add(0x4E44AE)
    if not aux:
        take.add(0x4E4511)
    elif not local:
        take.add(0x4E4549)
    elif not owner:
        take.add(0x4E456B)
    elif not former:
        take.add(0x4E458D)
    if not m.master:
        take.add(0x4E45A4)
    elif not m.active:
        take.add(0x4E45CE)
    elif not owner:
        take.add(0x4E45F0)
    elif not former:
        take.add(0x4E4612)
    elif not m.present:
        take.add(0x4E462F)
    return take


def choose_due(
    m, k, local, owner, former, person, enabled, mark, aux, *, group=1, points=2, held=0.875, flag=True
):
    """F=0, K=1/2, equal, not blocked, 1:19 or 18, team 0. Aux keyed lookup returns zero.

    For K=1 give rand() even, and sub_AEAA00()%4 nonzero inside 5D8DD0. Stable reads, calls return.
    """
    require(m.f == 0 and group in (1, 18) and points in (2, 3) and k in (1, 2), 'reviewed equality route')
    take = {0x4E439B, 0x4E4932, 0x4E493E}
    if flag and held < 3:
        take.update(window(m, local, owner, former, person, aux))
    else:
        take.update((0x4E4434 if flag else 0x4E4411, 0x4E46B5, 0x4E47AA))
        if not aux:
            take.add(0x4E47E3)
    if not local:
        take.add(0x4E4987)
    elif not owner:
        take.add(0x4E49AD)
    else:
        if not enabled:
            take.add(0x4E4A00)
        else:
            take.add(0x4E4A44 if k == 2 else 0x4E4A86)
        if k == 2:
            take.add(0x4E4B16)
        elif group == 18:
            take.add(0x4E4B56)
        else:
            take.update((0x4E4B38, 0x4E4BE0))
        if not enabled:
            take.add(0x4E4DD9)
        else:
            if k == 2:
                take.add(0x4E4E78)
            if not aux:
                take.update((0x4E4EF1, 0x4E4F5C))
            elif points == 3:
                take.add(0x4E4F06)
            if not m.master:
                take.add(0x4E5000)
            elif not m.active:
                take.add(0x4E502A)
            elif not m.present:
                take.add(0x4E5051)
            else:
                if mark in (1, 2, 3):
                    take.add((0x4E5087, 0x4E5090, 0x4E5099)[mark - 1])
                if not (flag and held < 3 and person == 1):
                    take.add(0x4E50F3)
    return take


def path(c, fn, start, stop, choices, record, label, phase, detail=False):
    route = list(follow(c.asm(fn), start, stop, choices))
    jumps = []
    calls = []
    changes = []
    for i, (p, op, args, nxt) in enumerate(route, 1):
        if op.startswith('j'):
            jumps.append((p, nxt))
        elif op == 'call':
            calls.append(p)
        if p in CELLS:
            changes.append(CELLS[p])
        if detail and (
            op == 'call' or op.startswith('j') or p in CELLS or p in (0x4E44E5, 0x4E44EC, 0x4E50EF, 0x4E4B84)
        ):
            record('assist-trace', label, phase, i, hx(p), op, args, hx(nxt))
    v86 = tuple(p for p in calls if p in (0x4E6B5B, 0x4E6C89, 0x51363D, 0x513703))
    require(len(v86) <= 1, 'at most one 86 here')
    record(
        'assist-routes',
        label,
        phase,
        hx(fn),
        hx(start),
        hx(stop),
        len(route),
        csv(f'{p:X}>{t:X}' for p, t in jumps),
        csv(map(hx, calls)),
        csv(changes),
        csv(map(hx, v86)),
        int(V88 in calls),
        int(0x4E4FF7 in calls),
    )
    return {p for p, *_ in route}, tuple(changes), next(iter(v86), None)


def verify(c):
    instructions(
        c,
        {
            0x4E4A31: 'mov edx, dword ptr [ecx + 0x1298]',
            0x4E4A44: 'jne 0x4e4a98',
            0x4E4A68: 'call 0x5df7f0',
            0x4E4A76: 'mov byte ptr [ebp - 0x2041], cl',
            0x4E4A7C: 'call 0xfe0dfc',
            0x4E4A81: 'and eax, 0x80000001',
            0x4E4A86: 'jns 0x4e4a8d',
            0x4E4A8F: 'jne 0x4e4a98',
            0x4E4A91: 'mov byte ptr [ebp - 0x2041], 0',
            0x4E4AC3: 'mov ecx, dword ptr [eax + 0x1298]',
            0x4E4AD6: 'je 0x4e4b2b',
            0x4E4B03: 'mov ecx, dword ptr [eax + 0x1298]',
            0x4E4B16: 'jne 0x4e4dca',
            0x4E4B1C: 'movzx edx, byte ptr [ebp - 0x2041]',
            0x4E4B25: 'jne 0x4e4dca',
            0x4E4B31: 'cmp dword ptr [eax + 0x5dc], 1',
            0x4E4B38: 'je 0x4e4b5c',
            0x4E4B40: 'cmp dword ptr [ecx + 0x5dc], 2',
            0x4E4B47: 'je 0x4e4b5c',
            0x4E4B4F: 'cmp dword ptr [edx + 0x5dc], 0x23',
            0x4E4B56: 'jne 0x4e4dca',
            0x4E4B84: 'movzx eax, byte ptr [ebp - 0x11]',
            0x4E4B88: 'push eax',
            0x4E4BAA: 'mov eax, dword ptr [edx + 0x50]',
            0x4E4BB1: 'call 0x5d8dd0',
            0x4E4BD9: 'cmp dword ptr [ebp - 0x2050], 0x24',
            0x4E4BE0: 'jne 0x4e4dca',
            0x4E4E65: 'mov edx, dword ptr [ecx + 0x1298]',
            0x4E4E78: 'jne 0x4e4ed0',
            0x4E4EA5: 'cmp dword ptr [ecx + 0x1284], 0x10',
            0x4E4EAC: 'je 0x4e4ed0',
            0x4E4ECB: 'call 0x549150',
            0x5D8DD9: 'mov dword ptr [ebp - 0x18], 0xffffffff',
            0x5D8DE0: 'mov dword ptr [ebp - 0x14], 0',
            0x5D8DE7: 'mov dword ptr [ebp - 0x10], 0',
            0x5D8DEE: 'mov dword ptr [ebp - 0xc], 0',
            0x5D8DF5: 'call 0xaeaa00',
            0x5D8DFA: 'and eax, 0x80000003',
            0x5D8E08: 'jne 0x5d8ec2',
            0x5D8E12: 'movzx eax, byte ptr [ebp + 0xc]',
            0x5D8E18: 'je 0x5d8e33',
            0x5D8E1A: 'call 0xaeaa00',
            0x5D8E1F: 'and eax, 0x80000001',
            0x5D8E2D: 'jne 0x5d8e33',
            0x5D8E2F: 'mov byte ptr [ebp - 0x19], 0',
            0x5D8E39: 'je 0x5d8ec0',
            0x5D8E5A: 'call 0x581080',
            0x5D8E67: 'call 0x581080',
            0x5D8E6F: 'cmp dword ptr [ebp - 0x28], 5',
            0x5D8E73: 'jne 0x5d8ea2',
            0x5D8E75: 'cmp dword ptr [ebp - 0x20], 5',
            0x5D8E79: 'jne 0x5d8ea2',
            0x5D8E82: 'mov dword ptr [ebp - 0x14], 0x24',
            0x5D8E8F: 'mov ecx, 3',
            0x5D8E99: 'mov dword ptr [ebp - 0x10], 2',
            0x5D8EA2: 'mov dword ptr [ebp - 0x14], 0x24',
            0x5D8EAF: 'mov ecx, 3',
            0x5D8EB9: 'mov dword ptr [ebp - 0x10], 0x10',
            0x5D8EE6: 'jmp 0x5d8f45',
            0x5D8F01: 'call 0x4562c0',
        },
    )
    witnesses(
        c,
        {
            208385: 'rand() % 2 == 0',
            208396: '== 35',
            208405: 'v40',
            327731: '% 4',
            327743: '% 2',
            327749: '== 5',
            327753: '% 3',
            327759: '% 3',
            327764: '+ 984',
            327767: '+ 996',
        },
    )


def report(c, record, check):
    verify(c)
    rows = table('函式', 'T+', '彙總 tag:i:j', '讀', '加', '寫', 'C 行')
    cells = {p: (tag, i, j) for p, tag, i, j in fields()}
    for fn, pc, line, off, local, load, add in stores(c):
        record('assist-stores', hx(fn), hx(pc), line, off, *cells[off], local, hx(load), hx(add))
        rows.append(row(hx(fn), off, ':'.join(map(str, cells[off])), hx(load), hx(add), hx(pc), line))
    outs = hits = 0
    for g, m, here, person, v, ready, flag in product(
        (11, 18),
        (*[game(1, f=f) for f in FS], game(2), game(1, master=False), game(1, present=False)),
        *([range(2)] * 5),
    ):
        mark = 3
        s = Shot(10000 * v)
        r = release(m, s, here, mark, group=g, person=person, armed=ready, fourth=ready, flag1392=flag)
        take = choose_out(g, m, ready, here, person, s.value, flag, mark)
        where = (0x513560, 0x513560, 0x51370F) if g == 18 else (0x4E6960, 0x4E6A7B, 0x4E6CBF)
        name = f'{g}/{m.f}/{int(m.master)}{int(m.active)}{int(m.present)}/{here}{person}{v}{ready}{flag}'
        items, writes, v86 = path(
            c, *where, take, record, name, '離手', name in ('11/0/111/11110', '18/0/111/11110')
        )
        require(
            (v86, writes, 0x4E6CBA in items, bool(items & {0x4E6A8C, 0x51357C}))
            == (r.v86, r.stores, r.peer is not None, r.launch),
            'release calls and T',
        )
        require((0x51366D in items) == (r.mark == 0), '18 reset')
        outs += 1
    sample = table('組合', 'v88', 'byte11', '438E30(4)', 'T+', '6702', 'v110')
    examples = {
        '1/111/10111/0/3',
        '1/111/11011/0/3',
        '1/111/11111/1/3',
        '1/111/11101/1/3',
        '1/111/11110/1/3',
        '2/101/11111/1/3',
    }
    for k, master, present in ((1, True, True), (1, False, True), (1, True, False), (2, True, True)):
        m = game(k, master=master, present=present)
        for here, owner, former, person, on, aux, mark in product(*([range(2)] * 6), (0, 1, 2, 3, 255)):
            result = due(
                m, Shot(), here, owner, 1, former, 0.875, True, mark, person=person, enabled=on, aux=aux
            )
            take = choose_due(m, k, here, owner, former, person, on, mark, aux)
            name = f'{k}/{int(m.master)}{int(m.active)}{int(m.present)}/{here}{owner}{former}{person}{on}/{aux}/{mark}'
            items, writes, _ = path(
                c, 0x4E4270, 0x4E4392, 0x4E510F, take, record, name, '相等', name in examples
            )
            require(
                (
                    writes,
                    0x4E44EC in items,
                    V88 in items,
                    0x4E4598 in items,
                    0x4E4E20 in items,
                    0x4E4FF7 in items,
                )
                == (
                    result.stores,
                    result.byte11,
                    result.v88,
                    result.other,
                    result.peer is not None,
                    result.v110 is not None,
                ),
                'expiry writes, two flags, auxiliary and reports',
            )
            if name in examples:
                sample.append(
                    row(
                        name,
                        int(result.v88),
                        int(result.byte11),
                        int(result.other),
                        display(writes),
                        hx(result.peer) or '—',
                        hx(result.v110) or '—',
                    )
                )
            hits += 1
    require(len(sample) == 3 + len(examples), 'sample keys')
    for a, b, d, e, f in product(range(2), range(4), range(2), range(2), range(3)):
        n, second, third, copy = side(a, b, d, e, f)
        record('assist-side', a, b, d, e, f, n, second, third, int(copy))
    document(
        'paths',
        '沿 PE 的兩段覆核：先算路徑，再比呼叫和寫入',
        [
            [
                '## 十三個 byte 寫點',
                '',
                '指定四個函式，取 T+594…609 的直接固定位移寫點。要求先後以同一堆疊欄取 T，前讀後寫同一位移，同一低 byte 加一，對上 C 的 `++`。三個觀察端各有各的 T。[彙總](play-totals.md)照位移分區，不按這裡的呼叫順序。',
                *rows,
                '',
                '不把未命中的欄一概解作無用。另如 T+602 在其他函式有寫點，並非這四個函式的固定加一。',
            ],
            [
                '## 兩個區間的分支試算',
                '',
                f'`assist-routes` 有 **{outs}** 列離手、**{hits:,}** 列到期。由函式首解碼，依明示假設取跳轉，直接跳照走、呼叫假設會返回。`stop` 不含該指令；`branches` 是十六進位「位置>後繼」。`assist-trace` 選兩條離手及下表六路，只錄跳轉、呼叫、關鍵寫讀，order 保留路徑內指令序。',
                '',
                '* 離手鍵 `組/F/三旗/五旗`。三旗依次 6AEC、S+3616、T 在；五旗本機、種類 1、B+1360 非零、已備（18 為 +1748 非零）、+1392。mark=3。11 從 +1737 測試起（12 同段）；18 從函式首。',
                '* 相等鍵 `K/三旗/五旗/輔助/mark`。五旗是本機、球主相符、前鍵本機、種類 1、+1395；輔助是 `549CA0()+4` 有。F=0、組 1、隊 0、2 分、1344 開、秒 .875、2024 零。K=1 給 rand 偶、`5D8DD0` 內第一次餘 4 非零。',
                *sample,
                '',
                '先算 `4E4392…4E510F` 內哪些 call 和加一會被走到，再同[獨立條件式](assist-records.md)比較。例中各讀值分開給，並非每個五旗組合都能在普通局出現。後段排球另見[兩臂](jumper-expiry.md)。',
            ],
            [
                '## EBP−11h 不是 EBP−20h',
                '',
                '`4E4B84` 傳給 `5D8DD0` 的是前者。若 `AEAA00` 的第一次回值餘 4 非零，第二、三格回 0，未到 +984…996 複製。否則只有 byte 非零才再問一次餘 2，若恰零也回兩個零，**這次卻可到複製**。',
                '',
                '其餘讀 `581080(0/1)`，兩個都 5 給第二、三格 36、2，否則 36、16，第四格才問餘 3。`assist-side` 的餘數是備選值，reads 是走到的 AEAA00 次數，沒把三次當作必問，也不換算機率。這不是 7030 內容。',
            ],
        ],
        check,
    )
