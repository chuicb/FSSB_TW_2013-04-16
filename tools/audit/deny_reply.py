"""From a 1008 to C.v25. Distinguish the motion actually loaded, the current pair, and the 18 release gate."""

from itertools import product
from typing import NamedTuple

from assist_probe import display
from assist_records import Shot, game, release
from block_apply import receive
from block_clips import MARKS, times
from block_draw import pool
from block_host import Host, accept
from block_notices import event, finish, stats
from block_prior import text
from block_probe import EMPTY, INSIDE, OUT, SHORT
from client import instructions, require, row, table
from creation_ui import csv, witnesses
from deny_draw import shot, temporary
from deny_keys import pushes
from deny_probe import DT, RECEIVE, TIP, document
from jumper_route import follow
from passing_probe import hx

TABLES = {
    'deny-return': 'case order step K fn choice initial value beforePlay my1744 preMark H124 reply stage100 stage116 stage124 node296 me now1744 other1744 B1360 C2196 B1341 C1908 newPlay firstVA',
    'deny-notice': 'no list fifth push mark valueBefore callVA v89 clearVA B1276 jobVA arm change new1744 target',
    'deny-notice-path': 'no mark value Cline start stop taken calls clearVA jobVA switchVA',
    'deny-fire': 'group C1737 C1748 currentVA enterVA testVA launchVA active storeVA',
}


class Start(NamedTuple):
    code: int
    inside: int | None
    out: int | None
    catch: int | None
    ok: int | None
    end: int

    def at(self, first, mark):
        i = self[1 + (*MARKS, 'AnimEnd').index(mark)]
        return None if i is None else first + i - 1


def motion(defense, n, tag='M'):
    q = defense.logic[n, tag]
    t = Start(n, *times(q, dt=DT))
    # Two drivers: the block sweeper and the relay's notification walk. Never scale the .125 table.
    ticks = pushes(q, 19)
    require(
        tuple(next((j for j, e in enumerate(ticks, 1) if k in e.notices), None) for k in (*MARKS, 'AnimEnd'))
        == t[1:],
        '19 progression',
    )
    return t, tuple((j, a) for j, e in enumerate(ticks, 1) for a in e.notices if a in MARKS)


def choose(d, index=0):
    """All comparisons pass. Only vary the remainder feeding the normal front candidate list."""
    if not index:
        return d.sent
    require(d.fn in (SHORT, TIP) and d.value == 1 and not d.test.back, 'front shot that survived')
    n = pool()[index]
    a = shot(d.fn, d.test, code=n)
    require((a.code, a.value) == (n, 1), 'unchanged candidate')
    return a


def launch(group, armed, fourth):
    """Called only if the name is delivered; does NOT resurrect a replaced clip."""
    if group in (11, 12):
        return 0x4E6A8C if armed else None
    if group == 18:
        return 0x51357C if fourth else None
    return None


def calls(c, fn, a, b, take):
    return tuple(p for p, op, _, _ in follow(c.asm(fn), a, b, take) if op == 'call')


def fire(c, g, a, v):
    """After matching ShootOut. For 18 trace the prefix only to the first call or the early return."""
    skip = {0x52F950} if g < 11 else {0x52F959} if g < 13 else {0x52F962} if g == 18 else set()
    target = calls(c, 0x52EF50, 0x52F949, 0x52F97E, skip)
    site = launch(g, a, v)
    reader = None
    if g in (11, 12):
        require(target == (0x52F96C,), '11 dispatch')
        reader = 0x4E6A7E
        call = calls(c, 0x4E6960, reader, 0x4E6AAE, set() if a else {0x4E6A87})
    elif g == 18:
        require(target == (0x52F979,), '18 dispatch')
        reader = 0x51356C
        call = calls(c, 0x513560, reader, 0x513581 if v else 0x51370F, set() if v else {0x513573})
    else:
        require(not target and not site, 'no shot arm')
        call = ()
    require(call == ((site,) if site else ()), 'launch prefix')
    if reader:
        x = release(game(1 if g == 18 else 2), Shot(value=0), False, 0, group=g, armed=a, fourth=v)
        require(bool(site) == x.launch and x.peer is None, 'other machine')
    return (
        hx(0x52F93D),
        csv(map(hx, target)),
        hx(reader),
        hx(site),
        hx(0x53A29A if site else None),
        hx(0x53A35B if site else None),
    )


def check_notice(c, n, mark, v):
    """Addresses from the shared gameplay part, excluding the local and counter prefixes. Tail 0, +2228=0."""
    e = event((19, n), mark, v, tail=0)
    if mark == 'BlockIn':
        fn, start, stop, line = INSIDE, 0x4F45BE, 0x4F4D17, 214625
        branch = {10: 0x4F45E1, 13: 0x4F45F3, 18: 0x4F4605}.get(n)
        if not branch:
            require(n in (1, 8, 9, 19), 'other numbers')
            take = {0x4F4617, 0x4F4B0E}
        elif v == 2:
            take = {branch, 0x4F4634, 0x4F4738, 0x4F47B9, 0x4F4802}
        else:
            take = {branch, 0x4F462A, 0x4F4889}
        switch = (0x4F4751, 0x4F481B) if e.plays else ()
    else:
        require(mark == 'BlockOut', 'marker')
        fn, start, stop, line = OUT, 0x50DC45, 0x50E067, 224706
        if v == 1:
            take = {0x50DC93}  # isolate the common path with 6AEC off
            branch = {10: 0x50DDB7, 9: 0x50DDC9, 13: 0x50DDDB, 18: 0x50DDED}.get(n)
            if branch:
                take.add(branch)
            elif n != 19:
                take.add(0x50DDFF)
        else:
            take = {0x50DC4C, 0x50DF03}
        switch = (0x50DE0B,) if e.plays else ()
    sites = calls(c, fn, start, stop, take)
    require(
        tuple(p for p in sites if p in (0x4F465B, 0x4F4692, 0x50DE2E, 0x50DE4E))
        == tuple(x for x in (e.clear, e.issue) if x),
        'clock and B',
    )
    require(
        tuple(p for p in sites if p in (0x4F4751, 0x4F481B, 0x50DE0B)) == switch
        and len(switch) == len(e.plays),
        'distinct switches',
    )
    return (
        line,
        hx(start),
        hx(stop),
        csv(map(hx, sorted(take))),
        csv(map(hx, sites)),
        hx(e.clear),
        hx(e.issue),
        csv(map(hx, switch)),
    )


def verify(c):
    # Enumerate ALL stores in the clock clear, rather than just testing the two that we expect to change.
    writes = [
        (p, int(a.split(' + ')[1].split(']')[0], 0))
        for p, o, a in c.asm(0x53A3D0)
        if o in ('mov', 'fstp') and 'ptr [ebp' not in a and a.startswith(('dword ptr [', 'byte ptr ['))
    ]
    require(
        [off for _, off in writes] == [1724, 1728, 1732, 1736, 1737, 1738, 2096, 2097, 1828, 1720],
        'no fourth-value store',
    )
    for fn in (INSIDE, OUT, 0x52D2E0, 0x53A4A0, 0x513380):
        require(not any(' + 0x6d4]' in a for p, op, a in c.asm(fn)), 'separate +1748')
    for fn in (SHORT, TIP, EMPTY, RECEIVE):
        code = c.asm(fn)
        require(
            not any(
                (o, a) == ('call', '0x52cf00') or a.startswith('byte ptr [') and ' + 0x5e5],' in a
                for p, o, a in code
            ),
            'not setting number here',
        )
    instructions(
        c,
        {
            0x4C6F20: 'jmp 0x4c6f38',
            0x4C6F2E: 'jmp 0x4c6f38',
            0x4C6F38: 'jmp 0x4c6f46',
            0x4C6F46: 'jmp 0x4c7117',
            0x4C701C: 'jmp 0x4c7086',
            0x4C7086: 'jmp 0x4c7090',
            0x4C7090: 'jmp 0x4c7117',
            0x4C7117: 'jmp 0x4c7136',
            0x4C714C: 'ret',
            0x4E89D2: 'mov dword ptr [ecx + 0x5dc], 0x13',
            0x4E89DF: 'mov dword ptr [edx + 0x590], 0',
            0x4F81B6: 'mov dword ptr [eax + 0x5dc], 0x13',
            0x4F81F3: 'mov dword ptr [edx + 0x590], ecx',
            0x4FC516: 'mov byte ptr [eax + 0x53d], 1',
            0x506189: 'mov dword ptr [eax + 0x5dc], 0x13',
            0x5061C6: 'mov dword ptr [edx + 0x590], ecx',
            0x5028FC: 'mov dword ptr [edx + 0x590], ecx',
            0x4FFE0C: 'mov dword ptr [edx + 0x590], ecx',
            0x500661: 'jmp 0x502725',
            0x5018EF: 'jmp 0x501e25',
            0x501E25: 'jmp 0x502451',
            0x5021CA: 'jmp 0x502451',
            0x502451: 'jmp 0x502725',
            0x502725: 'push 6',
            0x502727: 'push 0x13',
            0x50272F: 'call 0x52cf00',
            0x485636: 'call 0x50da60',
            0x50DACD: 'fstp dword ptr [edx + 0x734]',
            0xA18914: 'call 0x50cec0',
            0x50CF03: 'mov byte ptr [edx + 0x53d], 1',
            0x50D151: 'mov dword ptr [edx + 0x550], 0',
            0x50D161: 'mov dword ptr [eax + 0x6d0], 1',
            0x50D21C: 'call 0x52d2e0',
            0x52D2ED: 'mov dword ptr [eax + 0x6d0], ecx',
            0x50D319: 'call 0x49da90',
            0x50D36F: 'mov dword ptr [eax + 0x894], ecx',
            0x50D381: 'mov dword ptr [eax + 0x550], 0',
            0x50D4D8: 'mov dword ptr [eax + 0x6d0], ecx',
            0x50D582: 'mov dword ptr [ecx + 0x774], edx',
            0x50D5CE: 'call 0x52cf00',
            0x50D5DB: 'call 0x49da90',
            0x50DA17: 'mov dword ptr [eax + 0x6d0], 0',
            0x50DA46: 'call 0x49da90',
            0x52F93D: 'mov ecx, dword ptr [eax + 0x5dc]',
            0x52F949: 'cmp dword ptr [ebp - 0x657c], 0xb',
            0x52F950: 'jl 0x52f97e',
            0x52F952: 'cmp dword ptr [ebp - 0x657c], 0xc',
            0x52F959: 'jle 0x52f966',
            0x52F95B: 'cmp dword ptr [ebp - 0x657c], 0x12',
            0x52F962: 'je 0x52f973',
            0x52F964: 'jmp 0x52f97e',
            0x52F96C: 'call 0x4e6960',
            0x52F979: 'call 0x513560',
            0x52FA38: 'call 0x4f4300',
            0x52FA7F: 'call 0x50dc30',
            0x4E6A7E: 'movzx edx, byte ptr [ecx + 0x6c9]',
            0x4E6A87: 'je 0x4e6aae',
            0x4E6A8C: 'call 0x53a290',
            0x5126A9: 'mov dword ptr [edx + 0x6d4], eax',
            0x51288F: 'mov dword ptr [ecx + 0x6d4], 0',
            0x51356C: 'cmp dword ptr [eax + 0x6d4], 0',
            0x513573: 'je 0x51370f',
            0x51357C: 'call 0x53a290',
            0x513591: 'mov byte ptr [edx + 0x6c9], 0',
            0x51359D: 'fstp dword ptr [eax + 0x724]',
            0x53A29A: 'mov byte ptr [eax + 0x6ca], 1',
            0x53A2C4: 'cmp dword ptr [edx + 0x518], 0',
            0x53A35B: 'mov dword ptr [edx + 0x4f8], 3',
            0x4F45C4: 'cmp dword ptr [edx + 0x5dc], 0x13',
            0x4F45DE: 'cmp ecx, 0xa',
            0x4F45F0: 'cmp eax, 0xd',
            0x4F4602: 'cmp edx, 0x12',
            0x4F4614: 'cmp ecx, 0x14',
            0x4F4623: 'cmp dword ptr [edx + 0x6d0], 2',
            0x4F465B: 'call 0x53a3d0',
            0x4F467E: 'mov dword ptr [eax + 0x4fc], ecx',
            0x4F4692: 'call 0x480650',
            0x4F4751: 'call 0x52cf00',
            0x4F4763: 'jmp 0x4f47ac',
            0x4F47B2: 'cmp dword ptr [edx + 0x774], 2',
            0x4F481B: 'call 0x52cf00',
            0x4F4835: 'call 0x53a4a0',
            0x4F484D: 'mov dword ptr [ecx + 0x6d0], 6',
            0x4F485D: 'mov dword ptr [edx + 0x590], 0',
            0x4F486D: 'mov dword ptr [eax + 0x774], 0xffffffff',
            0x50DC45: 'cmp dword ptr [eax + 0x6d0], 1',
            0x50DDB4: 'cmp ecx, 0xa',
            0x50DDC6: 'cmp eax, 9',
            0x50DDD8: 'cmp edx, 0xd',
            0x50DDEA: 'cmp ecx, 0x12',
            0x50DDFC: 'cmp eax, 0x13',
            0x50DE0B: 'call 0x52cf00',
            0x50DE26: 'call eax',
            0x50DE2E: 'call 0x53a3d0',
            0x50DE3B: 'call 0x53a4a0',
            0x50DE4E: 'call 0x480650',
            0x50DEEC: 'call 0x52d4a0',
        },
    )
    witnesses(
        c,
        {
            208927: '1737) != 0',
            208929: 'sub_53A290',
            227210: '1748) != 0',
            227212: 'sub_53A290',
            244575: '1738) = 0',
            214625: 'sub_53A3D0',
            224706: 'sub_53A3D0',
        },
    )


def proposals(scenes, trials, record):
    rows = []
    for name, i in (
        ('框旁', 9),
        ('掉球', 9),
        ('三分', 8),
        ('續55', 20),
        ('續142', 16),
        ('補22', 16),
        ('補28', 18),
    ):
        s = scenes[name]
        for order in (2, 7):
            d = trials[name, order][i]
            for pick, old, me in product(
                range(3) if d.fn in (SHORT, TIP) and d.value else (0,), range(2), (2, 7)
            ):
                w = choose(d, pick)
                h = accept(Host(h124=old), 7, w.value, code=w.code, k=s.k)
                x = h.after
                r = receive(w.code, h.value, found=d.fn != EMPTY, local=me == 7, b1360=10000, reaction=w.tail)
                pre = d.fn == SHORT and w.value == 1 and me == 7
                tag = text(temporary(d.fn))
                flag = int(pre or r.set1341)
                record(
                    'deny-return',
                    name,
                    order,
                    i,
                    s.k,
                    hx(d.fn),
                    pick,
                    w.code,
                    w.value,
                    tag,
                    None if d.fn == EMPTY else w.value,
                    int(pre),
                    old,
                    h.value,
                    x.h100,
                    x.h116,
                    x.h124,
                    x.node(7).mark,
                    me,
                    r.me,
                    r.other,
                    r.b1360,
                    r.backup,
                    flag,
                    r.reaction,
                    text((19, w.code)),
                    hx(r.start),
                )
                if order == 2 and me == 7 and pick == 0 and (not old or name in ('續142', '補28')):
                    rows.append(
                        row(
                            name,
                            i,
                            tag,
                            f'{w.code}/{w.value}',
                            old,
                            h.value,
                            display(r.other),
                            f'{int(pre)}→{flag}',
                            f'{r.b1360}/{r.backup}',
                        )
                    )
    return rows


def report(c, defense, scenes, trials, record, check):
    verify(c)
    starts = {}
    rows = []
    for n in (1, 8, 9, 10, 13, 18, 19, 4):
        for tag in 'MF':
            t, labels = motion(defense, n, tag)
            starts[n, tag] = t
            if n == 4:
                continue
            for v in (0, 1, 2) if n in (10, 13, 18) else (0, 1) if n != 1 else (0,):
                a = receive(n, v, reaction=0).me
                clears = []
                for i, name in labels:
                    e = event((19, n), name, a, tail=0)
                    pc = stats(name, a, True, 1, 0)[0]
                    b = a if e.mine is None else e.mine
                    record(
                        'deny-notice',
                        n,
                        tag,
                        v,
                        i,
                        name,
                        a,
                        hx(e.site),
                        hx(pc),
                        hx(e.clear),
                        int(e.backup),
                        hx(e.issue),
                        e.queue,
                        csv(map(text, e.plays)),
                        b,
                        int(e.reset),
                    )
                    if e.clear:
                        clears.append((i, name, e))
                    a = b
                require(len(clears) == int(bool(v)) and finish(n, a)[0:2] == (1, 19), 'one effect or none')
                if tag == 'M':
                    for name in ('BlockIn', 'BlockOut'):
                        record('deny-notice-path', n, name, v, *check_notice(c, n, name, v))
                    if v:
                        ((i, name, e),) = clears
                        rows.append(
                            row(
                                n,
                                v,
                                t.inside,
                                t.out,
                                f'{i} {name}',
                                hx(e.clear),
                                csv(map(text, e.plays)) or '不換',
                                a,
                            )
                        )
    for g, a, v in product((7, 11, 12, 18, 20, 35), range(2), range(2)):
        record('deny-fire', g, a, v, *fire(c, g, a, v))
    document(
        'reply',
        '提案改組、回覆改段、通知才清鐘',
        [
            [
                '## 先問現號，再看真正開播的號',
                '',
                '取[獨立試按](deny-steps.md)中 2 先的幾例。此表只比單次寫入，不是逐步球況。暫組號指 7 的本機，初 1:19；[本機 Host](block-host.md)另外給 65C0=3、階段 1、+120 零、首鍵 7 節點存在。回到 7，B+1360 **特給 10000 作辨別值**，C7+2196、B+1341 初零，無插隊。+1341 列交前→取後，+1744 列的是對手的**寫入**，橫線不是寫零。',
                *table('路', 'D', '暫組號', '號/提', '舊124', '回', '2 +1744', '1341', '1360/2196'),
                *proposals(scenes, trials, record),
                '',
                '* `502840` 留 1:19，`4FFD50` 在提案之**後**才 `50272F` 暫改 19:6；`4F81B6/506189` 只改組，留原號 19。`4E89D2` 空判也只改組，且次鍵清零。暫改不是已推組 19 那一段。',
                '* 1008 正值到 `A18914 → 50CEC0` 置 B+1341，值 1、2 清 B+1360，只有 2 備舊值到 C7+2196。1 另 `50D21C → 52D2E0` 寫對手 **+1744**。`4FC516` 提 1 已先立 +1341，回 0 沒幫它還原；`5060C0` 沒這筆。`deny-return` 的 me=2 不會有這次本機預寫。',
            ],
            [
                '## 同為 1，8 和 9 不同',
                '',
                '限完整 M、過渡 .1、dt=1/16，**取回覆當步算第 1 推**。`deny-notice` 另列 F、零回覆及 BlockOk。假設不插手換段，尾 0、背欄 0，穩定查到人；末欄是 7 在通知後、片尾前的 +1744。`deny-notice-path` 把 In、Out 各自給初值，沿 PE 走共用臂，不含計次（Out 關 6AEC）。',
                *table('號', '回', 'In', 'Out', '排 2 的推', '清 2 的鐘', '2 改段依序', '7 值'),
                *rows,
                '',
                '* 1：In 不清鐘，等 `50DC45` 驗 1。`50DDB4…50DDFF` 比的是 **10、9、13、18、19**。9 有 `35:1`，8 沒有。兩者都呼 `50DE2E`，改角色 2、排球 2；都沒有直接把持球鍵給 7。',
                '* 2：這三號 `4F465B` 在 In 就清鐘、備主狀態、排 2，尾 0 前後各叫一次 `20:30`。7 的值改 6、次鍵清零，後來的 Out 不再排。`7034` 在另一些呼點，見[計次](deny-meter.md)。',
            ],
            [
                '## 清 +1737 不是清 +1748',
                '',
                '`53A3D0` 直接清 C+1724/28/32、1736/37/38、2096/97、1828、1720，沒有 +1748，也沒換掉 B+1304。`deny-fire` 將組與兩欄分開給，限已交名、通過前置分流。',
                '* `52F96C → 4E6A7E` 看 **+1737**（L208927）。組 11 被清後，不會因為同名就再啟動。',
                '* `52F979 → 51356C` 看 **+1748**（L227210）。這是 `5126A9/51288F` 留的 1016 第四值，不是 +1744。若仍在 18 且真收到 `ShootOut`，非零能再 `51357C → 53A290` 直寫球 3、置 +1738。**換走原段和只清鐘，不能當成一樣。**',
            ],
        ],
        check,
    )
    return starts
