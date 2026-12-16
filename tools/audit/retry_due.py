"""Strict expiry on 143 or after it. The return path has neither a 6702(0) nor a 480650(2)."""

from itertools import product

from block_start import TOKEN
from client import instructions, require, row, table
from creation_ui import csv, witnesses
from jumper_expiry import HIT, MISS, decide, labels, walk
from jumper_probe import TICK
from jumper_release import Clock, tick
from jumper_route import follow
from opening_probe import string
from passing_probe import hx
from passing_ranges import neighbor
from retry_probe import PAIR, STAND, document, text
from retry_select import limit
from steal_probe import number

TABLES = {
    'retry-equality': 'sector result index T C1724 direction elapsed dt probe expired after1738 after1828',
    'retry-due': 'C2024 B1360 B1376 local owner enabled list comparison tag6 tag3 site b2 i stats seconds request',
    'retry-exit': 'case pair step order pc op operand next',
    'retry-after': 'case pair compare reset1738 clear3609 write24 site b2 queue v56 v55 askOrigin calls',
}


def branch(c, pair, reason, local=True, owner=True, enabled=True):
    """Armed has cleared. F=0, K=2, 6AA8 off. 11:143 is neither class 4/5 nor a special end."""
    require(pair in (PAIR, STAND) and reason in ('2024', '相等', '不等'), 'retired or still 143')
    code = c.asm(TICK)
    start = tuple(follow(code, 0x4E42CF, 0x4E4392, set()))
    if reason == '2024':
        return start + tuple(follow(code, 0x4E4392, 0x4E64B4, set()))
    # +1344=0 and comparisons inside 53EE00 etc. verified separately for 11:143.
    mid = walk(c, reason == '相等', local, owner, enabled)
    take = {0x4E5A57, 0x4E5C91, 0x4E5E9C, 0x4E62A8, 0x4E63D8}
    if pair == PAIR:
        take.update((0x4E611A, 0x4E619F))
    else:
        take.add(0x4E5EFC)
    return start + mid + tuple(follow(code, 0x4E59CB, 0x4E64B4, take))


def edges(t):
    """Probe the strict comparator with a single positive dt from zero; not an actual tick sequence."""
    end = limit(t)
    for direction, probe in ((-1, neighbor(end, -1)), (0, end), (1, neighbor(end, 1))):
        clock = Clock(armed=False, active=True, limit=end)
        new, p, due = tick(clock, probe)
        require(due == (direction > 0), 'strict boundary')
        yield (
            number(end),
            direction,
            0,
            number(probe),
            number(p),
            int(due),
            int(new.active),
            number(new.elapsed),
        )


def verify(c, route):
    require(route.classes[143] == 2 and string(c, 0x4E622B) == 'ORIGIN', '143 suffix')
    # The 80 test is a pending byte, not current no. Neither set matches here.
    comparisons = []
    for p, op, arg in c.asm(TICK):
        if 0x4E5F08 <= p <= 0x4E611A:
            if op == 'movzx':
                source = arg.split(' + ')[1].rstrip(']')
            elif op == 'cmp':
                comparisons.append((source, int(arg.split(', ')[1], 0)))
    require(
        [n for k, n in comparisons if k == '0x5f8'] == [80]
        and [n for k, n in comparisons if k == '0x5e5']
        == [
            57,
            75,
            77,
            79,
            81,
            83,
            84,
            85,
            86,
            87,
            89,
            91,
            93,
            95,
            96,
            115,
            116,
            92,
            145,
            146,
            152,
            153,
            154,
            155,
        ],
        '143 and pending 6',
    )
    instructions(
        c,
        {
            0x4E43DF: 'mov eax, dword ptr [eax + 0x550]',
            0x4E43E5: 'cmp eax, dword ptr [edx + 0x560]',
            0x4E43EB: 'jne 0x4e568c',
            0x4E4408: 'movzx eax, byte ptr [edx + 0x540]',
            0x4E4411: 'je 0x4e464b',
            0x4E4651: 'call 0x53ee00',
            0x53EE0C: 'cmp dword ptr [eax + 0x5dc], 0xb',
            0x53EE18: 'movzx edx, byte ptr [ecx + 0x5e5]',
            0x53EE20: 'call 0x43e000',
            0x53EE2B: 'cmp dword ptr [ebp - 4], 4',
            0x53EE2F: 'je 0x53ee37',
            0x53EE31: 'cmp dword ptr [ebp - 4], 5',
            0x53EE35: 'jne 0x53ee3b',
            0x4E46B5: 'je 0x4e4788',
            0x4E478E: 'call 0x53ece0',
            0x4E47A0: 'call 0x53eca0',
            0x4E47AA: 'je 0x4e47c2',
            0x53ECBD: 'cmp edx, 0x36',
            0x53ECCC: 'cmp ecx, 0x38',
            0x53ECFD: 'cmp edx, 0x35',
            0x53ED0C: 'cmp ecx, 0x37',
            0x53ED1B: 'cmp eax, 0x40',
            0x4E487B: 'push 0xe',
            0x4E4885: 'call 0x49b2a0',
            0x4E497D: 'call 0x5813c0',
            0x4E4987: 'je 0x4e510f',
            0x4E49A5: 'mov eax, dword ptr [eax + 0x504]',
            0x4E49AB: 'cmp eax, dword ptr [edx]',
            0x4E49AD: 'jne 0x4e510f',
            0x4E4B16: 'jne 0x4e4dca',
            0x4E4DD0: 'movzx edx, byte ptr [ecx + 0x573]',
            0x4E4DD7: 'test edx, edx',
            0x4E4DD9: 'je 0x4e510f',
            0x4E4DEB: 'mov edx, dword ptr [ecx + 0x550]',
            0x4E4DFE: 'mov edx, dword ptr [ecx + 0x55c]',
            0x4E4E20: 'call 0xa37650',
            0x4E5613: 'cmp dword ptr [eax + 0x5dc], 0x12',
            0x4E561A: 'jne 0x4e5631',
            0x4E5671: 'mov dword ptr [0x1188620], 0x18',
            0x4E56B7: 'call 0x5ded00',
            0x4E56C9: 'push 0x11',
            0x4E56D3: 'call 0x49b2a0',
            0x4E577C: 'call 0x5813c0',
            0x4E5786: 'je 0x4e58c1',
            0x4E5798: 'mov ecx, dword ptr [eax + 0x550]',
            0x4E579E: 'push ecx',
            0x4E579F: 'push 0',
            0x4E57BC: 'call 0xa37650',
            0x4E5944: 'cmp dword ptr [ecx + 0x5dc], 0x12',
            0x4E594B: 'jne 0x4e5962',
            0x4E59A2: 'mov dword ptr [0x1188620], 0x18',
            0x4E59B8: 'push 2',
            0x4E59C6: 'call 0x480650',
            0x4E59DE: 'je 0x4e5c8a',
            0x4E59FF: 'call 0x5de720',
            0x4E5A33: 'mov eax, dword ptr [edx + 0xe0]',
            0x4E5A39: 'call eax',
            0x4E5A4D: 'call 0x5ded00',
            0x4E5A57: 'je 0x4e5c35',
            0x4E5C4E: 'call 0x5de6a0',
            0x4E5C82: 'mov eax, dword ptr [edx + 0xdc]',
            0x4E5C88: 'call eax',
            0x4E5EFC: 'jne 0x4e629b',
            0x4E619F: 'je 0x4e622b',
            0x4E62A8: 'jne 0x4e63c9',
            0x4E63D8: 'je 0x4e64b4',
        },
    )
    witnesses(
        c,
        {
            208054: 'if ( *(_DWORD *)(*((_DWORD *)v61 + 372) + 1304) != 0',
            208057: 'sub_49B2A0(v61, 6, 17, 0);',
            208069: '**)v61 + 314), 0, *(_DWORD *)(*((_DWORD *)v61 + 372) + 1360));',
            208465: 'if ( *((_BYTE *)v61 + 1395) != 0 )',
            208467: 'sub_A37650(',
            208469: '**((_DWORD **)v61 + 314),',
            208470: '*(_DWORD *)(*((_DWORD *)v61 + 372) + 1372),',
            208471: '*(_DWORD *)(*((_DWORD *)v61 + 372) + 1360));',
            246683: '&& *(_DWORD *)(*(_DWORD *)(this + 1488) + 1372) == 3;',
            246689: 'return *(this + 375) == 24;',
            246695: 'return *(_DWORD *)(this + 1500) == 12',
            246762: '_BYTE *)(this + 1509) == 54 || *(_BYTE *)(this + 1509) == 56);',
            246769: '_BYTE *)(this + 1509) == 55 || *(_BYTE *)(this + 1509) == 64);',
            246810: 'v2 = sub_43E000(*(unsigned __int8 *)(this + 1509));',
            246811: 'if ( v2 == 4 || v2 == 5 )',
            246902: 'return *(_DWORD *)(this + 1500) == 12 && *(_BYTE *)(this + 1509) == 1;',
            246924: 'return *(_DWORD *)(this + 1500) == 12 && *(_BYTE *)(this + 1509) == 2;',
            832020: 'v8 = *(_BYTE *)(this + 868);',
            832022: 'v9 = *(_DWORD *)(v6 + 84) ^ *(_BYTE *)(v6 + 60);',
            832023: 'CPacketComposer::possible_ctor_or_dtor_0(v7, 6702);',
            832029: 'sub_C6F780((int)v7, a4);',
        },
    )


def report(c, route, data, book, record, check):
    verify(c, route)
    for n, items in ((3, book[3]), (0, (data['離手後'].item,))):
        for a in items:
            for z in edges(a.duration):
                record('retry-equality', n, a.tag, a.index, a.duration, *z)
    rows = table('+2024', '值', '比', '本機', '球鍵合', '+1395', '6702 的 b2', '排')
    for (value, reference), marked, local, owner, enabled in product(
        ((TOKEN, TOKEN), (0, TOKEN), (TOKEN, TOKEN + 1), (0, 0)), range(2), range(2), range(2), range(2)
    ):
        equal = value == reference
        d = decide(value, reference, blocked=marked, local=local, owner=owner, enabled=enabled)
        code = branch(c, PAIR, d.reason, local, owner, enabled)
        calls = {pc for pc, op, _, _ in code if op == 'call'}
        require(
            ({HIT, MISS} & calls) == ({d.site} if d.site else set()) and (0x4E59C6 in calls) == bool(d.request),
            'four decisions',
        )
        tag6, tag3, _ = labels(equal, 0, False, False, 0, local, owner) if not marked else (None, None, False)
        record(
            'retry-due',
            marked,
            value,
            reference,
            local,
            owner,
            enabled,
            'success' if value > 0 else 'fail',
            d.reason,
            tag6,
            tag3,
            hx(d.site),
            d.points,
            value if d.site else None,
            int(d.stats),
            d.clock,
            d.request,
        )
        if (not marked or value == reference == TOKEN and local == owner == enabled) and (
            local == owner == enabled
            or value == reference == TOKEN
            and sum((local, owner, enabled)) == 2
            or not value
            and reference
            and local
            and not (owner or enabled)
        ):
            rows.append(
                row(
                    marked,
                    value,
                    reference,
                    local,
                    owner,
                    enabled,
                    d.points if d.site else '—',
                    d.request or '—',
                )
            )
    names = ('先備中', '先備失', '中序3', '換段後', '離手後', '殘中退')
    paths = table('例', '到期', '比較時', '查兩值', '提前退', '報', '排', '查 ORIGIN')
    for name, x in data.items():
        d = x.expiry
        z = d.decision
        pair = x.time.actor(d.step)
        path = branch(c, pair, z.reason)
        pcs = [p for p, *_ in path]
        calls = csv(hx(p) for p, op, *_ in path if op == 'call')

        def site(*test, pcs=pcs):
            return next((hx(p) for p in test if p in pcs), '')

        require(
            (0x4E43C2 in pcs) == d.marked and (0x4E626A in pcs) == (pair == PAIR and not d.marked),
            'after request',
        )
        record(
            'retry-after',
            name,
            text(pair),
            site(0x4E43E5),
            site(0x4E4324),
            site(0x4E43BB),
            site(0x4E5671, 0x4E59A2),
            site(HIT, MISS),
            z.points,
            site(0x4E59C6),
            site(0x4E5A39),
            site(0x4E5C88),
            site(0x4E626A),
            calls,
        )
        if name in names:
            for i, (pc, op, arg, nxt) in enumerate(path, 1):
                record('retry-exit', name, text(pair), d.step, i, hx(pc), op, arg, hx(nxt))
            paths.append(
                row(
                    name,
                    d.step,
                    text(pair),
                    site(0x4E43E5) or '—',
                    site(0x4E43C2) or '—',
                    site(HIT, MISS) or '—',
                    site(0x4E59C6) or '—',
                    site(0x4E626A) or '—',
                )
            )
    document(
        'due',
        '到期：空白、報 0、報 2',
        [
            [
                '## `4E42CF` 到 `4E64B4`',
                '',
                '已過[嚴格比較](retry-clock.md)，+1736 關、非 air、B+1344=0，隊 0、K=2、F=0、6AA8/6AEC 關、`549CA0()+4=0`。下表是 `retry-exit` 的六條控制流。`retry-after` 列所有主例。走訪跳轉及呼叫點，不執行子函式。',
                *paths,
                '',
                '* `4E43C2` 直接到尾，連兩值都不比。其餘 `4E43DF → 4E43E5` 比 B+1360 和 **B+1376**，不是 1242 的到達與否，不是看 +1304 的解名。',
                '* 有的在尾前，仍是 11:143。`53EE00` 問的是現號 `43E000` 類，2 不在 4/5。`53E870` 還要分值 3；`53ECE0/53ECA0` 也不含它。K=2 跳過組 36。與已在 1:19 的[一般路](jumper-expiry.md)可共用本表比較。',
                '* 兩支都給 24（1188620），`4E59C6` 排 2 後取 fin 和末速。**不是**先退才掉球。若仍組 11，另走後段：`4E5F60` 比預定號 80，其餘現號都不含 143，`4E626A` 仍問 ORIGIN；不等於再掛 +1737。',
            ],
            [
                '## 把本機與球鍵分開',
                '',
                '值、比分別指球的 +1360、+1376。`retry-due` 用同一份程式測兩組非主例：另給正值但參考換號，以及兩者皆 0；只比較欄位，不主張能從本篇開場送到。',
                *rows,
                '',
                '* 相等：還要 `4E497D` 本機、`4E49AB` 球鍵符合、`4E4DD0` 讀 C+1395 非零，`4E4E20` 報鍵、分值 2。不同：只看本機，`4E57BC` 報鍵、0。兩支最後的 i 都是 +1360。`stats` 只到紀錄呼叫，不是加分。',
                '* `retry-equality` 另從 0 各加一次，取 11 條解限值的前後相鄰 float 和本身。相等未過；超過才清。不是把片尾當作時限。是否加分要再看 [H](retry-score.md)。',
            ],
        ],
        check,
    )
