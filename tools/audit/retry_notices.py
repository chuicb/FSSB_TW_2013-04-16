"""Edges after BlockIn. Check the pending pair against 53EC60 and walk the actual local/remote arms."""

from itertools import product
from typing import NamedTuple

from block_notices import finish as guard_end
from block_notices import stats
from client import instructions, require, row, table
from creation_ui import csv, witnesses
from jumper_notices import ending, finish
from jumper_probe import RELEASE
from jumper_release import actions, confirm
from jumper_route import follow
from opening_probe import census, slot, string
from opening_toss import permitted
from passing_filter import test as local_key
from passing_probe import CHAR, hx, indexed, slots
from retry_probe import OLD, PAIR, STAND, document, text
from step_probe import reals

TABLES = {
    'retry-local': 'M104 replay flag6049 K F found2 M136 P944 C1384 in89 try7034 testKey2 tx1243 testC2 tx6612 v86 try7014 tx6703',
    'retry-armed': 'armed local foundSolution C1580 same B1341 C2024 B1272 C1444 B1342 C1738 setLimit v86 try7014 tx6703 lookup A31600',
    'retry-out': 'armed local order pc op arg next',
    'retry-tail': 'key no local moving current pending class map53 clearPending siteVA next via clear1744 directCalls',
    'retry-links': 'target pc context',
}


class Local(NamedTuple):
    in89: int | None
    record: bool
    key: bool
    reset: bool
    actor: bool
    extra: bool
    attempt: int
    detail: int
    shoot: int


def side(me, *, replay=False, flag=False, k=2, f=0, found=True, manager=0, p944=0, kind=1, value=0):
    """Steady reciprocal P/C. Test 581290 separately. `found` affects that search only."""
    q = 2 if replay else 0
    mine = permitted(f, replay, q, manager, 1, 0, me == 7)
    hit, record = stats('BlockIn', 7, mine, 1, f)
    tested = local_key(f, replay, q, found, manager, kind, p944, me == 2)
    actor = permitted(f, replay, q, manager, kind, p944, me == 2)
    _, v86, detail, shoot = actions(True, actor, f, kind, value)
    return Local(hit, record, tested, tested, actor, bool(flag and k == 2 and actor), v86, detail, shoot)


def on_release(c, armed, local):
    # F=0, +1320<3, 6A24=6AEC=0, B1372=2, area other than 12, second lookup matches.
    take = {0x4E69D8, 0x4E6A14, 0x4E6CCF}
    if not armed:
        take.add(0x4E6A87)
    take.update((0x4E6B64, 0x4E6DB5, 0x4E6E74) if local else (0x4E6AF7, 0x4E6D0C))
    a = tuple(follow(c.asm(RELEASE), RELEASE, 0x4E6EA0, take))
    calls = [pc for pc, op, _, _ in a if op == 'call']
    expect = [0x4E6A8C] if armed else []
    expect.extend((0x4E6AE9, 0x4E6AED))
    if local:
        expect.extend((0x4E6B14, 0x4E6B5B, 0x4E6C8B, 0x4E6CBA))
    expect.extend((0x4E6CFE, 0x4E6D02))
    if local:
        expect.extend((0x4E6D29, 0x4E6D8C, 0x4E6D90, 0x4E6D9B))
    require(calls == expect and 0x4E6A74 in {p for p, *_ in a}, '11:143 release')
    return a


def tails(c, route, record):
    # Test all comparisons on the path shared with 11:3; not the 11:75 or 73/74 arms.
    tests = []
    for p, op, arg in c.asm(0x4E6EB0):
        if not (0x4E6F7A <= p <= 0x4E708A or 0x4E7CF8 <= p <= 0x4E7D14 or 0x4E8502 <= p <= 0x4E854A):
            continue
        if op == 'cmp':
            tests.append(int(arg.split(', ')[1], 0))
    require(
        tests == [75, 77, 81, 83, 84, 85, 86, 87, 89, 91, 93, 95, 96, 79, 73, 74, 1, 164, 166, 168]
        and PAIR[1] not in tests,
        'C2 tail tests',
    )
    require(OLD[1] not in route.mapping and route.classes[PAIR[1]] == 2, 'skip mapped path')
    for local, moving in product(range(2), repeat=2):
        calls = ending(c, local, moving)
        _, change, g, n, via108, via99 = finish(moving)
        clear = 0x4E8742 if moving else 0x4E8962
        require(
            clear in calls and change in calls and not ({0x4E7CD5, 0x4E80E0} & set(calls)),
            'tail without 53A3D0',
        )
        record(
            'retry-tail',
            2,
            143,
            local,
            moving,
            text(PAIR),
            text(OLD),
            2,
            -1,
            hx(clear),
            hx(change),
            text((g, n)),
            hx(via108 or via99),
            '4E8994',
            csv(map(hx, calls)),
        )
    for n, moving in product((10, 13), range(2)):
        g, no, via, _, cleared = guard_end(n, 6, moving)
        require(cleared and (moving or (g, no) == STAND), 'guard exit')
        record(
            'retry-tail',
            7,
            n,
            None,
            moving,
            text((19, n)),
            None,
            None,
            None,
            None,
            '50E18B' if moving else '50E20E',
            text((g, no)),
            hx(via),
            '50E233',
            None,
        )


def verify(c, record):
    refs = {
        0xA37CD0: (0x487022, 0x487052, 0x49BE7F, 0x519838, 0xA3299A),
        0xA48700: (0xA46364, 0xA46481, 0xA4C0BA),
        0xA37780: (0x4E6CBA,),
        0xA37650: (0x4E4E20, 0x4E57BC),
        0x50E070: (0x52F5C4,),
        0x4E6EB0: (0x52F5B4,),
        RELEASE: (0x52F96C,),
    }
    census(c, refs)
    for fn, pcs in refs.items():
        for p in pcs:
            record('retry-links', hx(fn), hx(p), hx(c.fn_at(p)))
    slots(c, CHAR, {25: 0x52EF50, 62: 0x484EC0, 83: 0x4D44F0, 99: 0x49B900})
    slot(c, 'Game', 86, 0xA2BED0)
    require(string(c, 0x52F8DF) == 'ShootOut' and indexed(c, 0x5346F4, 10, 0x534774) == 0x52F5AE, 'out and end')
    instructions(
        c,
        {
            0x4F43AE: 'cmp dword ptr [edx + 0x6d0], 7',
            0x4F43C5: 'call 0x5813c0',
            0x4F4431: 'call eax',
            0x4F48DC: 'call 0x581290',
            0x4F4908: 'call 0xa1f4e0',
            0x49BE12: 'movzx ecx, byte ptr [0x11b6049]',
            0x49BE1B: 'je 0x49be84',
            0x49BE54: 'cmp dword ptr [ebp - 0x134], 2',
            0x49BE5B: 'jne 0x49be84',
            0x49BE67: 'call 0x5813c0',
            0x49BE71: 'je 0x49be84',
            0x49BE7F: 'call 0xa37cd0',
            0x49BEAC: 'cmp dword ptr [0x11b6814], 0',
            0x49BEBB: 'cmp dword ptr [eax + 0x5f4], 0xb',
            0x49BED1: 'cmp edx, 0xc',
            0x49BEE3: 'cmp ecx, 0xd',
            0x49BEE6: 'jne 0x49beec',
            0xA37D05: 'push 0x19d4',
            0xA37D2B: 'call 0xa1a8d0',
            0xA4C0BA: 'call 0xa48700',
            0xA48735: 'mov byte ptr [0x11b6083], 0',
            0xA4873E: 'fstp dword ptr [0x11b6094]',
            0xA48744: 'push 0x19d4',
            0xA4876A: 'call 0xa57890',
        },
    )
    instructions(
        c,
        {
            0x52F91C: 'cmp dword ptr [eax + 0x5dc], 0x11',
            0x52F923: 'jne 0x52f937',
            0x52F949: 'cmp dword ptr [ebp - 0x657c], 0xb',
            0x52F952: 'cmp dword ptr [ebp - 0x657c], 0xc',
            0x52F959: 'jle 0x52f966',
            0x52F96C: 'call 0x4e6960',
            0x4E6969: 'mov eax, 1',
            0x4E696E: 'test eax, eax',
            0x4E6970: 'je 0x4e6ea0',
            0x4E6979: 'mov byte ptr [ecx + 0x70e], 0',
            0x4E698B: 'fstp dword ptr [eax + 0x534]',
            0x4E699A: 'mov byte ptr [edx + 0x538], 0',
            0x4E6A56: 'cmp dword ptr [eax + 0x5dc], 0xb',
            0x4E6A69: 'cmp edx, 0x8f',
            0x4E6A6F: 'jne 0x4e6a7b',
            0x4E6A74: 'mov byte ptr [eax + 0x7e8], 0',
            0x4E6A87: 'je 0x4e6aae',
            0x4E6A8C: 'call 0x53a290',
            0x4E6A9A: 'mov byte ptr [ecx + 0x53e], 1',
            0x4E6AA4: 'mov dword ptr [edx + 0x5a4], 2',
            0x4E6AB1: 'mov byte ptr [eax + 0x6c9], 0',
            0x4E6ABD: 'fstp dword ptr [ecx + 0x724]',
            0x4E6AC8: 'fstp dword ptr [edx + 0x6c4]',
            0x53A29A: 'mov byte ptr [eax + 0x6ca], 1',
            0x53A2A4: 'mov byte ptr [ecx + 0x830], 1',
            0x53A2B4: 'mov byte ptr [eax + 0x541], 1',
            0x53A2CB: 'je 0x53a352',
            0x53A2E0: 'call 0x5de810',
            0x53A2E8: 'fstp dword ptr [edx + 0x6bc]',
            0x53A2F1: 'cmp dword ptr [eax + 0x5dc], 0xb',
            0x53A316: 'cmp ecx, 0x8f',
            0x53A31C: 'je 0x53a33a',
            0x53A343: 'fadd qword ptr [0x107dda8]',
            0x53A34C: 'fstp dword ptr [eax + 0x6bc]',
            0x53A35B: 'mov dword ptr [edx + 0x4f8], 3',
            0x4E6AED: 'call 0x5813c0',
            0x4E6AF7: 'je 0x4e6cbf',
            0x4E6B1C: 'add eax, 0x1278',
            0x4E6B27: 'cmp dword ptr [ecx + 0xc], 0',
            0x4E6B2B: 'jne 0x4e6c27',
            0x4E6B3A: 'mov ecx, dword ptr [eax + 0x55c]',
            0x4E6B55: 'mov eax, dword ptr [edx + 0x158]',
            0x4E6B5B: 'call eax',
            0x4E6C8B: 'call 0xaeaa00',
            0x4E6C90: 'mov dword ptr [0x11885b0], eax',
            0x4E6C9E: 'mov eax, dword ptr [edx + 0x55c]',
            0x4E6CAE: 'mov eax, dword ptr [edx]',
            0x4E6CBA: 'call 0xa37780',
            0x4E6CC8: 'cmp dword ptr [eax + 0x55c], 3',
            0x4E6CCF: 'jne 0x4e6ce3',
            0xA377B5: 'push 0x1a2f',
            0xA377D7: 'call 0xc6f680',
            0xA377E7: 'call 0xc6f680',
            0xA377FB: 'call 0xa1a8d0',
            0xA4C02E: 'call 0xa47fa0',
            0x4E6D02: 'call 0x5813c0',
            0x4E6D0C: 'je 0x4e6ea0',
            0x4E6D33: 'cmp dword ptr [ecx + 0x62c], 0xc',
            0x4E6D3A: 'sete dl',
            0x4E6D3D: 'add edx, 2',
            0x4E6D40: 'mov dword ptr [ebp - 0x10], edx',
            0x4E6D4C: 'mov edx, dword ptr [ecx + 0x558]',
            0x4E6D5C: 'mov edx, dword ptr [ecx + 0x550]',
            0x4E6D6C: 'mov edx, dword ptr [ecx + 0x554]',
            0x4E6D90: 'call 0x5542e0',
            0x4E6DB5: 'je 0x4e6e62',
            0x4E6DD1: 'cmp eax, 0x8e',
            0x4E6E41: 'cmp dword ptr [edx + 0x55c], 3',
            0x4E6E48: 'jl 0x4e6e60',
            0x4E6E5B: 'call 0xa31600',
            0x4E6E71: 'cmp edx, dword ptr [ebp - 0xc]',
            0x4E6E74: 'je 0x4e6ea0',
            0x4E6E7F: 'movzx edx, byte ptr [ecx + 0x53d]',
            0x4E6E88: 'jne 0x4e6ea0',
            0x4E6E9B: 'call 0xa31600',
        },
    )
    instructions(
        c,
        {
            0x52F5B4: 'call 0x4e6eb0',
            0x52F5C4: 'call 0x50e070',
            0x4E708A: 'jne 0x4e7aef',
            0x4E7B08: 'call 0x53ec60',
            0x4E7B12: 'je 0x4e7cdf',
            0x53EC6C: 'cmp dword ptr [eax + 0x5f4], 0xb',
            0x53EC7C: 'movzx eax, byte ptr [edx + 0x5f8]',
            0x53EC84: 'call 0x43e160',
            0x53EC8C: 'cmp eax, -1',
            0x53EC8F: 'je 0x53ec95',
            0x4E7CD5: 'call 0x53a3d0',
            0x4E7D14: 'jne 0x4e80e5',
            0x4E80E0: 'call 0x53a3d0',
            0x4E8111: 'call 0x5813c0',
            0x4E81CC: 'cmp dword ptr [ebp - 0xf4], 1',
            0x4E81D3: 'jne 0x4e84ed',
            0x4E854A: 'jne 0x4e8551',
            0x4E8557: 'cmp dword ptr [edx + 0x5f4], 0xc',
            0x4E855E: 'jne 0x4e8713',
            0x4E872B: 'call edx',
            0x4E8732: 'je 0x4e87cc',
            0x4E87D9: 'jne 0x4e8958',
            0x4E8958: 'push 0',
            0x4E895A: 'push 0',
            0x4E8962: 'call 0x52d1a0',
            0x4E8967: 'push 0x13',
            0x4E8969: 'push 1',
            0x4E8971: 'call 0x52cf00',
            0x4E898C: 'call eax',
            0x4E8994: 'mov dword ptr [ecx + 0x6d0], 0',
            0x52D1AD: 'mov dword ptr [eax + 0x5f4], ecx',
            0x52D1B9: 'mov byte ptr [edx + 0x5f8], al',
            0x50E07C: 'movzx ecx, byte ptr [eax + 0x5e5]',
            0x50E083: 'cmp ecx, 6',
            0x50E086: 'jne 0x50e0ab',
            0x50E0CB: 'je 0x50e1cf',
            0x50E1D2: 'cmp dword ptr [ecx + 0x6d0], 3',
            0x50E1D9: 'je 0x50e1e7',
            0x50E1DB: 'mov edx, dword ptr [ebp - 0x28]',
            0x50E1DE: 'cmp dword ptr [edx + 0x6d0], 8',
            0x50E1E5: 'jne 0x50e207',
            0x50E207: 'push 0x13',
            0x50E20E: 'call 0x52cf00',
            0x50E223: 'call eax',
            0x50E233: 'mov dword ptr [edx + 0x6d0], 0',
        },
    )
    reals(c, {0x4E6E2B: 5})
    witnesses(
        c,
        {
            174770: 'if ( byte_11B6049 != 0 )',
            174777: 'result = (int)sub_A37CD0((_DWORD **)*(this + 371));',
            208925: 'is + 1500) == 11 && *(unsigned __int8 *)(this + 1509) == 143 )',
            208926: '*(_BYTE *)(this + 2024) = 0;',
            208929: 'sub_53A290(this);',
            208937: 'if ( sub_5813C0(v1, this) )',
            208975: 'dword_11885B0 = sub_AEAA00();',
            208976: ')(this + 1256), *(_DWORD *)(*(_DWORD *)(this + 1488) + 1372));',
            208984: 'v11 = (*(_DWORD *)(this + 1580) == 12) + 2;',
            208989: 'v12 = sub_5542E0(v3, v4, v5, v6);',
            208993: ') != v12 && *(_BYTE *)(*(_DWORD *)(this + 1488) + 1341) == 0 )',
            209608: 'sub_52D1A0((int)this, 0, 0);',
            209609: 'sub_52CF00((int)this, 1, 19);',
            224829: 'sub_52CF00(this, 1, 19);',
            224833: '*(_DWORD *)(this + 1744) = 0;',
            238414: '*(_DWORD *)(this + 1524) = a2;',
            238415: '*(_BYTE *)(this + 1528) = a3;',
            244538: 'is + 1509) == 142 || *(unsigned __int8 *)(this + 1509) == 143)',
            244542: '*(float *)(this + 1724) = *(float *)(this + 1724) + 0.10000000149011612;',
            244545: '*(_DWORD *)(*(_DWORD *)(this + 1488) + 1272) = 3;',
            246756: '1 && sub_43E160(*(unsigned __int8 *)(this + 1528), &v2) != -1;',
            281809: 'if ( dword_11B69A8 != 0 && sub_A01000(dword_11B5ED8) == 2 )',
            281827: 'return *(_DWORD *)(this + 104) == **(_DWORD **)(a2 + 1256);',
            827474: ', *(_DWORD *)(v7 + 12) == 16) || *(_DWORD *)(v7 + 12) == 128 )',
            827479: 'result = sub_C6E600(7014, (char *)&v5 - (char *)&v4, &v4);',
            832041: 'CPacketComposer::possible_ctor_or_dtor_0(v5, 6703);',
            832158: 'CPacketComposer::possible_ctor_or_dtor_0(v3, 6612);',
            839772: 'byte_11B6083 = 0;',
            839773: 'flt_11B6094 = 0.0;',
            839776: 'sub_A57890(this, v4, 1);',
        },
    )


def report(c, route, record, check):
    verify(c, record)
    tails(c, route, record)
    rows = table('M+104', '回放', '6049', '7034', '1243', '6612', '7014', '6703')
    for me, replay, flag, k, f, found, manager, p944, kind in product(
        (2, 7), range(2), range(2), (1, 2), (0, 16), range(2), range(2), range(2), range(2)
    ):
        a = side(
            me, replay=replay, flag=flag, k=k, f=f, found=found, manager=manager, p944=p944, kind=kind, value=0
        )
        record('retry-local', me, replay, flag, k, f, found, manager, p944, kind, hx(a.in89), *map(int, a[1:]))
        if (
            k == 2
            and not f
            and found
            and not manager
            and not p944
            and kind == 1
            and (not replay or me == 2 and flag)
        ):
            rows.append(row(me, replay, flag, *map(int, (a.record, a.reset, a.extra, a.detail, a.shoot))))
    for armed, local in product(range(2), repeat=2):
        for i, (pc, op, arg, nxt) in enumerate(on_release(c, armed, local), 1):
            record('retry-out', armed, local, i, hx(pc), op, arg, hx(nxt))
        for found, area, same, flag in product(range(2), (1, 12), range(2), range(2)):
            trial = confirm(local, area, 2, same, flag, 1)
            record(
                'retry-armed',
                armed,
                local,
                found,
                area,
                same,
                flag,
                0,
                3 if armed else None,
                2 if armed else None,
                armed or None,
                armed,
                int(armed and found),
                *actions(armed, local, 0, 1, 0)[1:],
                local,
                trial,
            )
    document(
        'notices',
        '本機鍵、離手和兩個片尾',
        [
            [
                '## 一個換段，兩個發送者',
                '',
                'F=0、K=2、對稱 P/C、kind=1。只列各端會到的呼叫點，不保證寫出或到達。回放列另給 69A8 開且 `A01000` 回 2。',
                *rows,
                '',
                '* `4F43C5` 問 7 本人，+1744=7，`4F4431` 到 v89。接下來 `4F48DC` 以 **2 的鍵**查 `581290`，才決定是否呼 `4F4908`。`4F490D` 之後的改段無需通過。`retry-local` 將此查找的 found 單獨變動，並非讓先前必需的對手消失。',
                '* `49BE12…7F` 在查解**之前**。6049 開、K=2、`5813C0(C2)` 真，額外 `A37CD0`。H 的 `A4C0BA → A48700` 清 6083、6094、回 6612。**不是**清 6081、不是 `1243`。`retry-links` 列直接呼叫，並非只有這個入口。',
                '* `4E6AED` 和 `4E6D02` 都問 `5813C0(C2)`；`retry-local` 另列 F=16，B+1360 給 0。不把換段、離手、到期三次的本機判斷合併成單一來源。',
            ],
            [
                '## ShootOut',
                '',
                '1. `52F96C → 4E6960`。`4E6969` 的常數為 1。清 C2+1806、B+1332/1336，`4E6A74` 還清 C2+2024，不清新寫的 +2048 三值。',
                '2. 若 +1737 非零，`53A290` 開 +1738、2096 和 B+1345。有解才問 T，先存 float，143 由 `53A31C` 直達加秒處；`53A343` 是 double 操作數，**值等於單精度 .1**。直寫 B+1272=3，再寫 B+1342=1、C2+1444=2。這些不查本機。之後即使未掛也清 +1737、1828、1732，沒有在這裡清 +1720。',
                '3. 本機 F=0 才在這支呼 `4E6B5B` v86（[7014](jumper-release.md)），`4E6C8B` 再取整數到 11885B0，`4E6CBA → A37780` 以鍵 2、分值 2 送 6703。**不是**值 10000，這次取數也不再選解。',
                '4. 本機再查**球上的**三值。面積碼 C2+1580 非 12，2 符合預期，若和 B+1304 同一解就跳走。即使給 12，143 不是 142，距離小仍須分值至少 3，這裡也不呼 `A31600`。`retry-armed` 另列相異的讀值；空是未寫／未呼。`retry-out` 是 6A24/6AEC 關、B+1320<3、區碼非 12、同解的逐指令分支。',
            ],
            [
                '## 兩人都可回 1:19',
                '',
                '* 2：`52F5B4 → 4E6EB0`。現號 143 略過首串、73/74 和 1/164/166/168。`4E7B08 → 53EC60` 問**預定** 11:6，`43E160` 回 −1。不是查現段的類 2。`4E7B12` 跳過 `4E7CD5` 清鐘，另一路 `4E80E0` 也沒走。K=2、無移動時，`4E8962` 先清預定，`4E8971` 設 1:19，`4E898C` 呼 v99，`4E8994` 清 +1744。沒有清 +1738。',
                '* 7：`52F5C4 → 50E070` 首比的是**現號** 6，非 +1744 的 6。號 10/13，無移動，值非 3/8，`50E20E` 設 1:19，`50E223` 呼 v99，再清 +1744。`retry-tail` 另給移動，不把傳給 v108 的組號當最終動作。',
                '* `AnimEnd` 在槽更新內。角色回站姿後才輪詢、進[到期比較](retry-clock.md)。D 上的站姿要等另一份 J，不在這裡同步切。',
            ],
        ],
        check,
    )
