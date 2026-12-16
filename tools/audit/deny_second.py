"""U before the C pass. Receiving the first 1008 and enabling a second *edge* are independent."""

from collections import Counter
from typing import NamedTuple

from assist_probe import display
from block_apply import receive
from block_host import Host, accept
from block_prior import text
from block_probe import CATCH, DUNK, SHORT
from block_second import Follow, attempt, edge, entrance
from client import instructions, require, row, table
from creation_ui import csv
from deny_draw import temporary
from deny_probe import DT, document
from passing_probe import hx

TABLES = {
    'deny-second': 'case order D key gap pop old124 firstVA firstNo sent reply atU actions U52 U53 C7pair C1744 C1844 C2pair C1737 C1738 enter reason clear nextNo nextValue callVA',
    'deny-second-count': 'case order D key probes noEdge before19 own other zero three beforePop afterOut',
}
ROUTES = ('續55', '補22', '補28', '續142')


class Reading(NamedTuple):
    pair: tuple
    value: int
    timer: float


class Try(NamedTuple):
    reply: int | None
    at: Reading
    actions: tuple
    first: int
    second: int
    target: int | None
    result: Follow


def prior(fn, sent, gap, delay, reply):
    """C7 +1844 starts at zero. No markers or unscheduled changes before U in these short intervals."""
    require(
        0 <= delay <= gap <= 4 and gap >= 1 and bool(delay) == (reply is not None), '0 delay means no pop yet'
    )
    if delay:
        value = receive(sent.code, reply, reaction=sent.tail).me
        return Reading((19, sent.code), value, (gap - delay) * DT)
    pair = temporary(fn)
    return Reading(pair, sent.value, gap * DT if pair[0] == 19 else 0.0)


def follow(book, enemy, key, gap, a):
    actions, u = edge(key, gap, DT)
    action = actions[-1]
    fn, why = entrance(action, a.pair[0])
    if fn:
        require(fn in (CATCH, DUNK), 'S13 off')
        result = attempt(book, action, a.pair[1], a.value, a.timer, enemy)
    else:
        result = Follow(why)
    return actions, u, fn, result


def ask(book, fn, w, snapshot, key, gap, delay, old, k):
    """Only a selected first proposal; a zero *reply* is a distinct test."""
    require(w.value in (1, 2) and (delay or not old), 'first positive proposal')
    reply = accept(Host(h124=old), 7, w.value, code=w.code, k=k).value if delay else None
    a = prior(fn, w, gap, delay, reply)
    actions, u, target, result = follow(book, snapshot.pair, key, gap, a)
    return Try(reply, a, actions, u.first, u.second, target, result)


def verify(c, book):
    require(book.four[142] == 0x43DCBB and 142 not in book.seventeen, '142 on 21, not 25')
    for fn in (CATCH, DUNK):
        require(not any(' + 0x6c9]' in a or ' + 0x6ca]' in a for _, _, a in c.asm(fn)), 'no direct armed test')
    instructions(
        c,
        {
            0x4D7106: 'cmp dword ptr [ebp - 8], 2',
            0x4D710A: 'jne 0x4d711a',
            0x4D711D: 'cmp dword ptr [eax + 0x5f4], 0x2a',
            0x4D7129: 'cmp dword ptr [ecx + 0x5f4], 0x2b',
            0x4D723C: 'call 0x4d1da0',
            0x4D7258: 'je 0x4d7264',
            0x4D726D: 'movzx edx, byte ptr [ecx + 0x2d3]',
            0x4D727B: 'call 0x4ccda0',
            0x4D1DD1: 'cmp dword ptr [eax + 0x5dc], 0x13',
            0x4D1E0C: 'movzx edx, byte ptr [ecx + 0x2a7]',
            0x4D1E1D: 'call 0x4e8b50',
            0x4CCDD2: 'call 0x4e90f0',
            0x485636: 'call 0x50da60',
            0x50DAC1: 'fld dword ptr [ecx + 0x734]',
            0x50DACD: 'fstp dword ptr [edx + 0x734]',
            0x5028FC: 'mov dword ptr [edx + 0x590], ecx',
            0x5033BD: 'mov dword ptr [ecx + 0x6d0], 2',
            0x4FFE0C: 'mov dword ptr [edx + 0x590], ecx',
            0x501094: 'mov dword ptr [ecx + 0x6d0], 2',
            0x50272F: 'call 0x52cf00',
            0x506189: 'mov dword ptr [eax + 0x5dc], 0x13',
            0x5061C6: 'mov dword ptr [edx + 0x590], ecx',
            0x506E15: 'mov dword ptr [edx + 0x6d0], 1',
            0x4F81B6: 'mov dword ptr [eax + 0x5dc], 0x13',
            0x4F81F3: 'mov dword ptr [edx + 0x590], ecx',
            0x4F9785: 'mov dword ptr [ecx + 0x6d0], 1',
            0x50D30B: 'fstp dword ptr [edx + 0x734]',
            0x50D3F0: 'fstp dword ptr [ecx + 0x734]',
            0x50D8E0: 'mov dword ptr [edx + 0x590], eax',
            0x50D8EE: 'fstp dword ptr [ecx + 0x734]',
            0x50DA17: 'mov dword ptr [eax + 0x6d0], 0',
            0x4E8B5C: 'cmp dword ptr [eax + 0x6d0], 6',
            0x4E8B68: 'fld dword ptr [ecx + 0x734]',
            0x4E8B6E: 'fcomp qword ptr [0x107ddb8]',
            0x4E8B79: 'jne 0x4e8b80',
            0x4E8C02: 'cmp ecx, 0x13',
            0x4E8C05: 'jne 0x4e90d6',
            0x4E8C2A: 'mov edx, dword ptr [ecx + 0x590]',
            0x4E8C34: 'call 0x57b2b0',
            0x4E8C53: 'mov edx, dword ptr [ecx + 0x5dc]',
            0x4E8C62: 'mov dl, byte ptr [ecx + 0x5e5]',
            0x4E8C6B: 'cmp dword ptr [ebp - 0xc], 0xb',
            0x4E8C6F: 'jne 0x4e901b',
            0x4E8C7A: 'call 0x43dae0',
            0x4E8C87: 'je 0x4e901b',
            0x43DCBB: 'cmp dword ptr [ebp + 8], 0x8e',
            0x43DCC2: 'je 0x43de53',
            0x4E8C94: 'call 0x52cf00',
            0x4E8D0F: 'cmp dword ptr [ecx + 0x6d0], 1',
            0x4E8D65: 'fld dword ptr [ebp - 0x14]',
            0x4E8D6E: 'call 0x4cbf20',
            0x4E8DDD: 'push 3',
            0x4E8E19: 'call eax',
            0x4E901E: 'cmp dword ptr [ecx + 0x6d0], 0',
            0x4E90DB: 'fstp dword ptr [ecx + 0x734]',
            0x4E90FC: 'cmp dword ptr [eax + 0x6d0], 6',
            0x4E9108: 'fld dword ptr [ecx + 0x734]',
            0x4E91CA: 'mov edx, dword ptr [ecx + 0x590]',
            0x4E91D4: 'call 0x57b2b0',
            0x4E91F3: 'mov edx, dword ptr [ecx + 0x5dc]',
            0x4E9202: 'mov dl, byte ptr [ecx + 0x5e5]',
            0x4E920B: 'cmp dword ptr [ebp - 0xc], 0xb',
            0x4E920F: 'jne 0x4e94c3',
            0x4E921A: 'call 0x43de60',
            0x4E9227: 'je 0x4e94c3',
            0x4E9245: 'cmp dword ptr [edx + 0x6d0], 2',
            0x4E94C6: 'cmp dword ptr [ecx + 0x6d0], 0',
            0x4E9583: 'fstp dword ptr [ecx + 0x734]',
        },
    )


def variants():
    for gap in range(1, 5):
        yield gap, 0, 0
        for delay in range(1, gap + 1):
            for old in (0, 1):
                yield gap, delay, old


def measure(book, name, order, s, i, d, key, record, examples):
    counts = Counter()
    hits = {}
    for gap, delay, old in variants():
        j = i + gap
        x = s.at(j).before
        t = ask(book, d.fn, d.sent, x, key, gap, delay, old, s.k)
        a, r = t.at, t.result
        counts[r.cause] += 1
        if r.value == 3:
            require(d.fn == SHORT and key == 'D' and not old and r.site == 0x4E8E19, '142 intercept')
            hits[order, i, gap, delay] = t
            counts['未回'] += not delay
            counts['離手後'] += x.clock.active
        pop = i + delay if delay else None
        record(
            'deny-second',
            name,
            order,
            i,
            key,
            gap,
            pop,
            old,
            hx(d.fn),
            d.sent.code,
            d.value,
            t.reply,
            j,
            csv(t.actions),
            t.first,
            t.second,
            text(a.pair),
            a.value,
            a.timer,
            text(x.pair),
            int(x.clock.armed),
            int(x.clock.active),
            hx(t.target),
            r.cause,
            int(r.clear),
            r.code,
            r.value,
            hx(r.site),
        )
        if (name, order, i, gap, delay, old) in (
            ('續55', 2, 9, 1, 0, 0),
            ('續55', 2, 9, 1, 1, 0),
            ('補22', 2, 16, 1, 0, 0),
            ('補28', 2, 18, 1, 1, 0),
            ('續142', 2, 16, 1, 0, 0),
            ('續142', 2, 16, 1, 1, 0),
            ('續142', 2, 16, 1, 1, 1),
            ('續142', 7, 19, 3, 1, 0),
            ('續142', 7, 19, 4, 4, 0),
        ):
            examples.append(
                row(
                    name,
                    order,
                    i,
                    f'{key} {j}',
                    display(pop),
                    display(t.reply),
                    t.actions[-1],
                    text(a.pair),
                    a.timer,
                    a.value,
                    text(x.pair),
                    int(x.clock.armed),
                    r.cause,
                    display(r.value),
                )
            )
    by = tuple(counts[x] for x in ('輸入', '組或角色', '本號', '對手', '原值', '補零', '過'))
    require(sum(by) == 24 and by[-1] == len(hits), 'one U outcome per probe')
    record(
        'deny-second-count',
        name,
        order,
        i,
        key,
        sum(by),
        *by[:4],
        sum(by[4:6]),
        by[-1],
        counts['未回'],
        counts['離手後'],
    )
    return hits


def report(c, book, scenes, trials, record, check):
    verify(c, book)
    rows = []
    hits = {}
    for name in ROUTES:
        for order in (2, 7):
            for i, d in trials[name, order].items():
                if not d.value:
                    continue
                for key in ('D', 'S'):
                    group = measure(book, name, order, scenes[name], i, d, key, record, rows)
                    require(not hits.keys() & group.keys(), 'one positive branch')
                    hits.update(group)
    require(len(hits) == 6 * 9, 'three gaps, no pop or one per possible step')
    document(
        'second',
        '兩次 D：對方已經離手，為什麼還能送 3？',
        [
            [
                '從[單按表](deny-steps.md)取四路共 30 個正提案步，7 本機、同一角度和能力，另開 S7（P+679）與 S51（+723），關 S13（+685），+1844 初零。第一下已消耗 20。第二下 **D 放開再按，S 不放 D**，只跟到這一次 U，沒有別的改組。',
                '每按鍵步、每種鍵各 24 例：相隔 1…4 步各先試未取；再試之前每個可取的步（含同一步 U 之前），另把 H+124 從 0 改為 1。回欄空白是還沒套，0 是已套 0。只列幾例，`deny-second-count` 的 beforePop 和 afterOut 是提 3 之中的兩個可重疊子集。',
                *table(
                    '路',
                    '先',
                    '首 D',
                    '再按',
                    '取',
                    '回',
                    '動作',
                    '7 當下',
                    '1844',
                    '1744',
                    '2 當下',
                    '1737',
                    '結果',
                    '送',
                ),
                *rows,
                '',
                '* U 的[兩個 .2 秒](block-second.md)：dt=1/16 時，1…3 步內再按才走 21／25。第 4 步改 20／30，**即使 v14 剛清 +1844 也沒用**。20 是另一次輪詢的候選；本表不接那條路。組 19 才在 `485636` 加鐘，要進 `4E8B50/4E90F0` 內層另需 +1844<.2 且值非 6。',
                '* 續 55：在接球段送 10/2 **沒**先換成組 19；取回才見 19:10，但 2 還在組 7。補 22：未取時暫為 19:6，25 接受 6、21 不接受。補 28：8 兩者都接受。可是 `4E8C6B / 4E920B` 要對手 **組 11**，這兩路都在 18。正值不續送；改回 0，有些反而另送 0。',
                '* 續 142：U 在兩個 C 之前。`43DCBB` 的 142 在 21 的表，不在 25 的表。取前的 19 和取後的 8 都在 21 的**本人**名單；讀 7 的 +1744=1，再抽 100+0，給偶 0，`4E8E19` 提 4/3。沒重走首按的時間門，也不查 2 的 +1737。步 19 已離手，步 22 仍可問到 **11:142**，不是說那時才按第一下也行。',
                '* 3 還不是授球。見[兩筆的次序和 CatchIn](deny-catch.md)。',
            ]
        ],
        check,
    )
    return hits
