"""Static field paths for the Game 1011/1016 readers. Changing ends is not a ball-state transition."""

from itertools import product

import court_queue as cq
import peer
from board_probe import APPLY, HOST, document
from client import instructions, require, row, table
from creation_ui import witnesses
from jumper_origin import GOAL, reflect
from opening_probe import direct, slot
from passing_precision import value, word
from passing_probe import hx
from passing_relay import calls, host_fields
from pick_host import TEAMS
from pick_pop import presence
from pick_relay import coordinates
from step_relay import first
from step_spatial import fmt, vec

TABLES = {
    'board-who': 'op M136 kind P0 M104 first',
    'board-links': 'target caller callVA',
    'board-field': 'op short field type source argument gameVA hostReadVA localIn localOut hostWriteVA readerVA storeLine Q stack loadVA',
    'board-shift': 'op key value phase L840 foundAtPop shiftVA write L356 mirror appendVA visit applyVA remove',
    'board-vectors': 'short C1212 C1612 Hfirst Hsecond Q12 Q36',
}
NEGATIVE = reflect(GOAL, True)
ROUTES = {
    1011: (0xA1E200, HOST, 0xA1E4E0, 0xA25D0C, 0xA25D53, 0xA18A50),
    1016: (0xA1ECE0, 0xA55C20, 0xA1F000, 0xA25E98, 0xA25EB3, 0xA18C42),
}
DATA = {1011: ('bbbbfffff', (36, 40, 44)), 1016: ('bbbbfffibb', (128, 96, 92, 100))}
SOURCES = {
    0: '首鍵',
    80: '組',
    84: '號',
    88: '值',
    12: 'X',
    20: 'Z',
    16: '補零Y',
    36: 'C1612',
    40: 'C1616',
    44: 'C1620',
    128: '查詢秒',
    96: 'B1360',
    92: 'B1364',
    100: 'B1368',
}


def fields(c, op, short):
    tx, h, rx, read, put, call = ROUTES[op]
    layout, via, site = cq.layout(c, 0xA25300, rx)
    pc, stack = cq.consume(c, 0xA179A0, cq.ACTIONS[op])
    require((via, site, pc) == (read, put, call), 'Game path')
    kinds, extra = DATA[op]
    if short:
        kinds = kinds.replace('f', 'w')
    sites = []
    for fn, tags in ((tx, peer.WRITE), (h, peer.READ), (h, peer.WRITE), (rx, peer.READ)):
        pairs = calls(c, fn, short, tags)
        require(''.join(tags[t] for _, t in pairs) == kinds, 'Game types')
        sites.append([hx(p) for p, _ in pairs])
    send = cq.writes(cq.mode_lines(c, tx, short))
    start, end = host_fields(cq.mode_lines(c, h, short))
    receive = list(cq.outputs(cq.mode_lines(c, rx, short)))
    slots = (0, 80, 84, 88, 12, 20, *extra)
    require(set(stack) == (set(slots) | {16}) - {0, 128}, 'applied Q subset')
    for i, (offset, kind, t, before, after, r) in enumerate(
        zip(slots, kinds, send, start, end, receive[:-1], strict=True), 1
    ):
        arg = f'a{i + 1 + int(i >= 6)}'
        require(
            t[:2] == (kind, arg) and before.kind == kind == r[0] and layout[r[1]] + r[2] * 4 == offset,
            'source and Q',
        )
        a, b, d, e = (s[i - 1] for s in sites)
        n, _, p = stack.get(offset, (None, None, None))
        yield i, kind, SOURCES[offset], arg, a, b, before.name, after.name, d, e, r[4], offset, n, hx(p)
    k, arg, j, _, line = receive[-1]
    require(k == 'zero' and layout[arg] + 4 * j == 16, 'Y restored')
    yield None, k, SOURCES[16], *('',) * 7, line, 16, stack[16][0], hx(stack[16][2])


def vectors(current, target, short):
    first = coordinates(current, short)
    second = None if target is None else tuple(value(word(x)) for x in target) if short else vec(target)
    return first, second


def shift(key, reply, *, op=1011, held=False, before=NEGATIVE):
    """K=2; players found during the read. The *later* lookup for v14 is independent."""
    require(key in TEAMS and op in ROUTES, 'known team and op')
    site = 0xA25D38 if op == 1011 and reply else None
    write = site is not None and not held
    return site, write, reflect(GOAL, TEAMS[key]) if write else before


def verify(c, record):
    direct(
        c,
        'board-links',
        {APPLY: (0x52E29C, 0x98E653, 0xA18A50, 0xA5FBCB), 0x512230: (0x52E45E, 0x98E845, 0xA18C42, 0xA5FDBD)},
        record,
    )
    slot(c, 'Game', 34, 0xA1E200)
    slot(c, 'Game', 36, 0xA1ECE0)
    instructions(
        c,
        {
            0xA1E27D: 'call 0x57b2b0',
            0xA1E28E: 'movzx eax, byte ptr [edx + 0x88]',
            0xA1E297: 'je 0xa1e2ab',
            0xA1E29F: 'mov edx, dword ptr [ecx + 0x28]',
            0xA1E2A2: 'cmp dword ptr [edx + 0x568], 0',
            0xA1E2A9: 'je 0xa1e2d6',
            0xA1E2CE: 'call 0x5807d0',
            0xA1E2D3: 'mov dword ptr [ebp + 8], eax',
            0xA1E49E: 'push 1',
            0xA1E4AD: 'call 0xa1a8d0',
            0xA1ED5D: 'call 0x57b2b0',
            0xA1ED6E: 'movzx eax, byte ptr [edx + 0x88]',
            0xA1ED77: 'je 0xa1ed8b',
            0xA1ED7F: 'mov edx, dword ptr [ecx + 0x28]',
            0xA1ED82: 'cmp dword ptr [edx + 0x568], 0',
            0xA1ED89: 'je 0xa1edb6',
            0xA1EDAE: 'call 0x5807d0',
            0xA1EDB3: 'mov dword ptr [ebp + 8], eax',
            0x5807DA: 'mov eax, dword ptr [eax + 0x68]',
            0xA1EDBC: 'mov dword ptr [ecx + 0x364], 0',
            0xA1EDE7: 'je 0xa1ee12',
            0xA1EDE9: 'push 2',
            0xA1EDF2: 'call 0x439260',
            0xA1EE03: 'sub ecx, 2',
            0xA1EE0C: 'mov dword ptr [edx + 0x364], ecx',
            0xA1EFBC: 'push 1',
            0xA1EFCB: 'call 0xa1a8d0',
        },
    )
    witnesses(
        c,
        {
            821819: ' 136) == 0 || *(_DWORD *)(*(_DWORD *)(v19 + 40) + 1384) != 0 )',
            821822: ':details::UMSFreeVirtualProcessorRoot::GetExecutingProxy(v11);',
            822120: ' 136) == 0 || *(_DWORD *)(*(_DWORD *)(v19 + 40) + 1384) != 0 )',
            822124: ':details::UMSFreeVirtualProcessorRoot::GetExecutingProxy(v12);',
            822126: '*(_DWORD *)(this + 868) = 0;',
            822130: '*(_DWORD *)(this + 868) = sub_439260(v13, 2) - 2;',
        },
    )
    instructions(
        c,
        {
            0xA25D0C: 'call 0xa1e4e0',
            0xA25D17: 'cmp dword ptr [edx + 0x458], 0',
            0xA25D1E: 'je 0xa25d3d',
            0xA25D20: 'push 0x3f3',
            0xA25D2B: 'mov ecx, dword ptr [eax + 0x400]',
            0xA25D38: 'call 0xa17310',
            0xA25D43: 'add edx, 0x400',
            0xA25D50: 'add ecx, 0x1c',
            0xA25D53: 'call 0x549600',
            0xA25E98: 'call 0xa1f000',
            0xA25E9D: 'mov edx, dword ptr [ebp - 0x64b0]',
            0xA25EA3: 'add edx, 0x400',
            0xA25EA9: 'push edx',
            0xA25EAA: 'mov ecx, dword ptr [ebp - 0x64b0]',
            0xA25EB0: 'add ecx, 0x1c',
            0xA25EB3: 'call 0x549600',
            0xA17344: 'movzx eax, byte ptr [edx + 0x348]',
            0xA17373: 'mov edx, dword ptr [ecx + 0x1298]',
            0xA173E9: 'call 0x57b2b0',
            0xA1741D: 'add ecx, 0x710',
            0xA1743D: 'mov ecx, dword ptr [eax + 0x504]',
            0xA17447: 'call 0x57b2b0',
            0xA1746E: 'fcomp qword ptr [0x111e340]',
            0xA17479: 'jne 0xa17487',
            0xA17480: 'call 0x554450',
            0xA1748C: 'call 0x554450',
            0xA17494: 'add ecx, 0x164',
            0xA174AF: 'cmp dword ptr [ebp - 0x10], 0',
            0xA1E690: 'fldz',
            0xA1E692: 'fstp dword ptr [eax + 4]',
            0xA18A50: 'call 0x50f470',
            0xA18C42: 'call 0x512230',
        },
    )
    witnesses(
        c,
        {
            821907: '*a2 = v15;',
            821908: '*a5 = v17;',
            821911: 'a6[1] = 0.0;',
            822221: 'a6[1] = 0.0;',
            822223: '*a5 = v20;',
            818714: 'if ( *(_BYTE *)(this + 840) == 0 )',
            818716: '**)(this + 884) + 92))(*(_DWORD *)(this + 884)) + 4760) != 0 )',
            818720: 'v11 = sub_57B2B0(v14, a2);',
            818727: 'v16 = *(float *)(v9 + 1808);',
            818730: 'v15 = sub_57B2B0(v14, *(_DWORD *)(*(_DWORD *)(this + 136) + 1284));',
            818732: 'if ( v16 <= 0.0 )',
            818735: 'sub_554450(v12, 1);',
            818736: '*(float *)(this + 356) = v16;',
            818740: 'if ( v15 != 0 )',
            818745: 'v13 = *(_DWORD *)(v15 + 32) != *(_DWORD *)(v11 + 32);',
            818754: '*(_DWORD *)(this + 948) = a3;',
        },
    )


def report(c, record, check):
    verify(c, record)
    rows = table('動作', '序', '型', '來源', 'H 讀／寫處', 'Q+', '交參／讀處')
    for op, m, kind, key, local in product(ROUTES, range(2), range(2), (2, 7), (2, 7)):
        record('board-who', op, m, kind, key, local, first(False, m, kind, key, local))
    for op, short in product(ROUTES, range(2)):
        for q in fields(c, op, short):
            record('board-field', op, short, *q)
            if not short:
                rows.append(
                    row(
                        op,
                        q[0] or '—',
                        q[1],
                        q[2],
                        f'{q[5]}／{q[8]}' if q[5] else '—',
                        q[11],
                        f'{q[12]}／{q[13]}' if q[12] else '—',
                    )
                )
    for op, k, v, phase, held, present in product(ROUTES, (2, 7), (0, 1, 2), (1, 2, 4), range(2), range(2)):
        site, w, r = shift(k, v, op=op, held=held)
        visit, remove = presence('Game', phase, 0, present)
        record(
            'board-shift',
            op,
            k,
            v,
            phase,
            held,
            present,
            hx(site),
            int(w),
            fmt(r),
            int(r[0] <= 0),
            hx(ROUTES[op][4]),
            int(visit),
            hx(ROUTES[op][5] if visit and present else None),
            int(remove),
        )
    nums = table('6A68', '原位置', '原第二點', 'Q+12', 'Q+36')
    for mode, pt in product(range(2), ((-9.25, 0.5, 0), (-9.253, 0.5, 0.001))):
        target = vec((-10.135635, 3.296749, 0.23507215))
        host = vectors(pt, target, mode)
        q = vectors(*host, mode)
        require(q == host, 'sample short idempotence')
        record('board-vectors', mode, *map(fmt, (pt, target, *host, *q)))
        nums.append(row(mode, fmt(pt), fmt(target), *map(fmt, q)))
    document(
        'relay',
        '回 1 可先換框；1016 有時間卻不交給角色',
        [
            [
                '## 只看 Game 的讀取分支，K=2',
                '',
                '1. 已到 `A25300` 的 1011 分支：`A25D0C` 讀列，`A25D17` 問 **Q+88 非零**，真則 `A25D38 → A17310(Q鍵,1011)`，之後 `A25D53` 才排入。這和 [1009 的第五值恰 1](jumper-side.md) 不同。1016 在 `A25E98 → A25EB3` 之間沒有這個呼叫。',
                '2. 沿用隊 0 的 C+1808 為正側、隊 1 負側。假設當下找到人、L+840 零、原來負側。**2 回非零**改正側，7 回非零仍寫負側。取該鍵的 C+1808，早於比較現持球鍵的隊別；即使 B+1284=2，本次也能把 L+356 從負改正。沒有在這裡改 B+1284 或授球。',
                '3. `board-shift` 另問[取出當時](pick-pop.md)找不找得到、階段 2／4 留不留列。階段 1 找不到時 Game 取走而不交。`board-links` 列兩支的全部 E8 呼點，不把其他消化函式當 Game.v14 的又一次更新。',
            ],
            [
                '## 兩種第四值都到 Q+88',
                '',
                '以下 6A68 關。序指場上動作欄次，交參從 **1** 數，不計 this 或反編譯的 st0。列的是[Host](board-host.md)兩次存取的位置，不表示內容一定不變。',
                *rows,
                '',
                '* `board-who`：Game 查得到人時，管理物件 M+136 非零、C+1384 零才保留 P 首值；其餘 `A1E2CE / A1EDAE → 5807D0` 拉回 M+104，第一欄取低 byte。兩台各給自己本機鍵，並非同機替兩人發。1016 還會先清 L+868，有物件才取 `439260(2)−2`。',
                '* 1011 `A1E200 / A512D0 / A1E4E0`，兩向 b×4、f 或 w×5。第一點只有自己 XZ，Y 在 Host 和讀端補 0；第二點 XYZ 都保留。`board-vectors` 固定第二點為第 14 步 M 例，按[兩遍精度](passing-precision.md)重算。',
                *nums,
                '',
                '* 1016 `A1ECE0 / A55C20 / A1F000`，兩向 b×4、f 或 w×3、i、b、b。第三實數給 Q+128，不在 `A18C42` 的九個參數，但 [H+88](board-follow.md) 會用。`board-field` 核對兩種精度、讀寫位置、區域變數及 [Q 位移](court-queue.md)。',
            ],
        ],
        check,
    )
