"""Join the Host projections for 1008(7), 1243, 6612, 6703 and 6702 without merging their gates."""

from itertools import product
from typing import NamedTuple

import block_host as block
import jumper_score as score
from block_retry import exceptions, reset
from block_start import TOKEN
from client import instructions, require, row, table
from clocks import Tick, clocks, stores
from creation_ui import csv, witnesses
from jumper_ball import DT
from passing_probe import hx
from retry_notices import side
from retry_probe import PAIR, document
from steal_probe import number

TABLES = {
    'retry-h': 'case n event b2 i read gate H104 H116 H120 H124 H232 H100 H101 H188 N2credit N7mark flag65C0 active6083 acc6094 calls6090 pending6081 H184 phase6084 H208 H212 set204 tx6603',
    'retry-order': 'case placement has6703 n event gate H124 H232 H100 flag65C0 pending6081 H184 phase6084 H208 H212 set204',
    'retry-pending': 'fn pc value lines condition',
    'retry-projection': 'case me tx1243 tx6612 tx6703 tx6702 deliverReport gate events H116 H124 H232 flag65C0 pending6081 H184 H208 H212',
    'retry-zero': 'case after6049 visits H184 pending6081 ball gameAcc shotAcc G S elapsed calls endCheck',
}


class State(NamedTuple):
    h: block.Host = block.Host()
    token: int = TOKEN  # H104. h.key is H188.
    totals: tuple = (8, 7)
    active: int = 1  # hypothetical 6083 before the extra branch
    acc: float = 0.5  # 6094
    requests: int = 0  # 6090, counted from zero

    def scoring(self):
        h = self.h
        return score.Host(h.mode, h.game, h.pending, h.hold, h.flag, h.phase, self.token, self.totals)

    def update(self, s):
        h = self.h._replace(pending=s.pending, hold=s.hold, flag=s.state, phase=s.phase)
        return self._replace(h=h, totals=s.totals)


class Visit(NamedTuple):
    event: str
    state: State
    b2: int | None = None
    value: int | None = None
    gate: str = ''
    read: bool = False
    set204: bool = False
    tx: bool = False


def token(first):
    require(0 <= first < 32768, '15-bit first draw')
    return first or 10000


def stage(state, op, no=10, *, b2=None, value=None, b3=0, team=0):
    h = state.h
    if op == '1008':
        r = block.accept(h, 7, 7, code=no)
        require(r.value == 7, 'successful seven required')
        return Visit(op, state._replace(h=r.after), gate=r.arm)
    if op == '1243':
        # Only 143 here; not one of the exceptions. No H116, N7.mark or H184 change.
        return Visit(op, state._replace(h=reset(h, 2, PAIR, ())))
    if op == '6612':
        return Visit(op, state._replace(active=0, acc=0.0))
    if op == '6703':
        s = score.request(state.scoring(), h.h100)
        return Visit(op, state.update(s)._replace(requests=state.requests + 1), 2)
    require(op == '6702' and b2 is not None and value is not None, 'actual report required')
    a = score.award(state.scoring(), b2, value, b3, team, h.h101)
    after = state.update(a.after)
    if a.read:
        after = after._replace(h=after.h._replace(h128=0))
    return Visit(op, after, b2 & 255, value, a.gate, a.read, a.set204, a.ok)


def receipt(x, *, placement='先清', notified=True, extra=True, start=None, b3=0, team=0, me=2, delivered=True):
    """Arrival experiment. No ticks or interleaved events. 1242 is a relay, not a reset."""
    require(placement in ('先清', '後清', '末清', '未清'), '1243 timing')
    h = State() if start is None else start
    yield Visit('起', h)
    require(me in (2, 7), 'one local viewpoint at a time')
    a = side(me, flag=extra, value=x.copied.token)
    events = ['1008']
    if a.reset and placement == '先清':
        events.append('1243')
    if a.extra:
        events.append('6612')
    if notified and a.shoot:
        events.append('6703')
    if a.reset and placement == '後清':
        events.append('1243')
    d = x.expiry.decision
    if a.actor and delivered and d.site:
        events.append('6702')
    if a.reset and placement == '末清':
        events.append('1243')
    for op in events:
        v = stage(h, op, x.no, b2=d.points, value=x.copied.token, b3=b3, team=team)
        yield v
        h = v.state


def zero(start, ball, visits):
    """A separate closing-time experiment. The two accumulators and G are supplied, not inferred."""
    h = start.h
    require(h.mode == 0 and h.phase == 1 and ball in (2, 3), 'normal clock boundary')
    args = Tick(
        ball=ball,
        owner=h.key,
        hold=h.hold,
        pending=h.pending,
        game=1,
        game_acc=0.875,
        shot=24,
        shot_acc=0.875,
        elapsed=2,
        dt=DT,
    )
    for i in range(1, visits + 1):
        a, b, g, s, e, calls, end = clocks(args)
        yield i, a, b, g, s, e, calls, end
        if end:
            break
        args = args._replace(game_acc=a, shot_acc=b, game=g, shot=s, elapsed=e)


def verify(c, record):
    require(PAIR[1] not in exceptions(c), '1243 nonexception')
    names = {
        0xA48010: '6703 可等',
        0xA4803A: '6703 不等',
        0xA48538: '6702 已讀',
        0xA50745: '1008 非零且 264 零、G≤0',
    }
    sites = list(stores(c, 0x11B6081))
    require({pc: int(v) for _, pc, v, _ in sites} == {k: int(k == 0xA48010) for k in names}, '6081 stores')
    for fn, p, v, lines in sites:
        record('retry-pending', hx(fn), hx(p), v, csv(lines), names[p])
    instructions(
        c,
        {
            0xA47255: 'call 0xaeaa00',
            0xA47260: 'cmp dword ptr [ebp - 0x4028], 0',
            0xA47267: 'jne 0xa47273',
            0xA47269: 'mov dword ptr [ebp - 0x4028], 0x2710',
            0xA4727F: 'mov dword ptr [eax + 0x68], ecx',
            0xA47282: 'call 0xaeaa00',
            0xA472F1: 'call 0xc6f780',
            0xA3531A: 'mov ecx, dword ptr [ebp - 0x24]',
            0xA3531D: 'mov dword ptr [eax + 0x560], ecx',
            0xA50572: 'cmp edx, 7',
            0xA5057D: 'mov dword ptr [eax + 0xb8], 0',
            0xA5058D: 'mov byte ptr [ecx + 0xe8], 1',
            0xA5059A: 'mov dword ptr [edx + 0x80], 0',
            0xA505AA: 'mov dword ptr [eax + 0x7c], 1',
            0xA505CD: 'mov dword ptr [eax + 0x128], 1',
            0xA50723: 'mov byte ptr [ecx + 0x74], 1',
            0xA5072D: 'cmp dword ptr [edx + 0x108], 0',
            0xA5073C: 'cmp dword ptr [eax + 0xc0], 0',
            0xA50745: 'mov byte ptr [0x11b6081], 0',
            0xA4D480: 'mov byte ptr [eax + 0x6c], 0',
            0xA4D6E5: 'mov dword ptr [ecx + 4], 0',
            0xA4D6F7: 'mov dword ptr [eax + 0x84], 0',
            0xA4D704: 'mov dword ptr [ecx + 0x88], 0',
            0xA4D711: 'mov dword ptr [edx + 0x8c], 0',
            0xA4D71E: 'mov dword ptr [eax + 0x80], 0',
            0xA4D72B: 'mov dword ptr [ecx + 0x7c], 0',
            0xA4D735: 'mov dword ptr [edx + 0x78], 0',
            0xA4D73F: 'mov byte ptr [eax + 0xe8], 0',
            0xA4D749: 'mov byte ptr [ecx + 0x64], 0',
            0xA4D750: 'mov byte ptr [edx + 0x65], 0',
            0xA4D754: 'mov dword ptr [0x11b65c0], 3',
            0xA47FCF: 'call 0xc6f0e0',
            0xA47FDB: 'call 0xc6f0e0',
            0xA47FEA: 'jne 0xa47fff',
            0xA47FEF: 'cmp dword ptr [ecx + 0xc0], 0',
            0xA47FF6: 'jg 0xa47fff',
            0xA48003: 'je 0xa4803a',
            0xA48008: 'movzx eax, byte ptr [edx + 0x64]',
            0xA4800E: 'jne 0xa4803a',
            0xA48010: 'mov byte ptr [0x11b6081], 1',
            0xA4803A: 'mov byte ptr [0x11b6081], 0',
            0xA48082: 'mov dword ptr [0x11b6090], ecx',
            0xA48091: 'jne 0xa480a0',
            0xA48096: 'mov dword ptr [ecx + 0xb8], 1',
        },
    )
    instructions(
        c,
        {
            0xA481FC: 'mov dword ptr [eax + 0x88], 0',
            0xA48209: 'mov dword ptr [ecx + 0x84], 0',
            0xA48213: 'cmp dword ptr [0x11b65c0], 2',
            0xA4821F: 'movzx eax, byte ptr [edx + 0x65]',
            0xA48248: 'jmp 0xa485c3',
            0xA4829F: 'mov dword ptr [0x11b65c0], 2',
            0xA482AC: 'mov dword ptr [eax + 0x80], 0',
            0xA4832A: 'movzx ecx, byte ptr [ebp - 0xd]',
            0xA4832E: 'test ecx, ecx',
            0xA48330: 'jle 0xa48503',
            0xA4833C: 'cmp eax, dword ptr [edx + 0x68]',
            0xA4833F: 'jne 0xa48503',
            0xA48345: 'cmp dword ptr [0x11b6084], 1',
            0xA48352: 'movzx ecx, byte ptr [0x11b6081]',
            0xA48360: 'cmp dword ptr [edx + 0x108], 1',
            0xA4836C: 'cmp dword ptr [eax + 0x108], 0',
            0xA4837C: 'cmp dword ptr [ecx + 0xc0], 0',
            0xA483B8: 'mov dword ptr [edx + 0xd0], ecx',
            0xA483DF: 'mov dword ptr [edx + 0xd4], ecx',
            0xA484AC: 'mov dword ptr [0x11b6084], 5',
            0xA484BF: 'je 0xa484d0',
            0xA484CA: 'fstp dword ptr [edx + 0xcc]',
            0xA484E7: 'call 0xa47360',
            0xA484FE: 'call 0xa489a0',
            0xA48538: 'mov byte ptr [0x11b6081], 0',
            0xA48542: 'mov dword ptr [ecx + 0xb8], 0',
            0xA48574: 'mov dword ptr [0x1188620], 0x18',
            0xA4ACF7: 'cmp dword ptr [eax + 0x610], 2',
            0xA4AD0A: 'cmp dword ptr [ecx + 0x61c], 0',
            0xA4AD47: 'cmp dword ptr [edx + 0xb8], 0',
            0xA4AD58: 'mov dword ptr [0x1188620], eax',
            0xA4B125: 'mov dword ptr [eax + 0xc0], edx',
            0xA4B19E: 'cmp dword ptr [eax + 0xc0], 0',
            0xA4B1AD: 'mov dword ptr [ecx + 0xc0], 0',
            0xA4B1B7: 'movzx edx, byte ptr [0x11b6081]',
            0xA4B1C0: 'jne 0xa4b1cd',
            0xA4B1C8: 'call 0xa59150',
        },
    )
    witnesses(
        c,
        {
            839255: 'v3 = sub_AEAA00();',
            839257: 'v3 = 10000;',
            839552: 'if ( *(_DWORD *)(this + 264) == 0 && *(int *)(this + 192) <= 0 )',
            839554: 'if ( v6 == 0 || *(_BYTE *)(this + 100) != 0 )',
            839567: 'byte_11B6081 = 1;',
            839573: '++dword_11B6090;',
            839575: 'if ( *(_BYTE *)(this + 100) == 0 )',
            839576: '*(_DWORD *)(this + 184) = 1;',
            839635: '*(_DWORD *)(this + 136) = 0;',
            839636: '*(_DWORD *)(this + 132) = 0;',
            839637: 'if ( dword_11B65C0 != 2 || *(_BYTE *)(this + 101) != 0 )',
            839645: 'dword_11B65C0 = 2;',
            839646: '*(_DWORD *)(this + 128) = 0;',
            839664: '&& v7 == *(_DWORD *)(this + 104)',
            839665: '&& dword_11B6084 == 1',
            839666: '|| *(_DWORD *)(this + 264) == 0 && *(int *)(this + 192) > 0) )',
            839694: 'dword_11B6084 = 5;',
            839695: 'if ( byte_11B6081 != 0 )',
            839696: '*(float *)(this + 204) = 3.0;',
            839697: 'sub_A47360(this, v5, v6, v9, v10);',
            839698: 'sub_A489A0((_DWORD **)this, v5, v6, v9);',
            839706: 'byte_11B6081 = 0;',
            839707: '*(_DWORD *)(this + 184) = 0;',
            841704: '*(_DWORD *)(this + 140) = 0;',
            841708: '*(_BYTE *)(this + 232) = 0;',
            841711: 'dword_11B65C0 = 3;',
            842774: '*(_DWORD *)(this + 184) = 0;',
            842775: '*(_BYTE *)(this + 232) = 1;',
            842780: '*(_DWORD *)(v27 + 296) = 1;',
            842817: '*(_BYTE *)(this + 116) = 1;',
            842819: 'byte_11B6081 = 0;',
        },
    )


def report(c, data, record, check):
    verify(c, record)
    start = State(token=token(0))
    require(start.token == TOKEN == token(10000), 'common reference')
    book = {}
    rows = table('例', 'H 事件', '116', '124', '232', 'N7+296', '65C0', '6081', '184', '比分')
    for name, x in data.items():
        a = book[name] = tuple(receipt(x, start=start))
        for j, v in enumerate(a):
            s = v.state
            h = s.h
            record(
                'retry-h',
                name,
                j,
                v.event,
                v.b2,
                v.value,
                int(v.read) if v.event == '6702' else None,
                v.gate,
                s.token,
                h.h116,
                h.h120,
                h.h124,
                h.h232,
                h.h100,
                h.h101,
                h.key,
                h.node(2).credit,
                h.node(7).mark,
                h.flag,
                s.active,
                number(s.acc),
                s.requests,
                h.pending,
                h.hold,
                h.phase,
                *s.totals,
                int(v.set204),
                int(v.tx),
            )
            if name == '先備中' or name in ('先備失', '換段後', '離手後', '殘中退') and j == len(a) - 1:
                rows.append(
                    row(
                        name,
                        v.event,
                        h.h116,
                        h.h124,
                        h.h232,
                        h.node(7).mark,
                        h.flag,
                        h.pending,
                        h.hold,
                        ':'.join(map(str, s.totals)),
                    )
                )
        require(
            a[-1].state.h.pending == a[-1].state.h.hold == int(x.expiry.decision.site is None),
            'pending only without a report',
        )
        for me, delivered in product((2, 7), range(2)):
            q = side(me, flag=True, value=x.copied.token)
            tx = q.actor and x.expiry.decision.site is not None
            steps = tuple(receipt(x, me=me, delivered=delivered))
            last = steps[-1]
            z = last.state.h
            record(
                'retry-projection',
                name,
                me,
                int(q.reset),
                int(q.extra),
                int(q.shoot),
                int(tx),
                delivered,
                last.gate if last.event == '6702' else '',
                csv(t.event for t in steps[1:]),
                z.h116,
                z.h124,
                z.h232,
                z.flag,
                z.pending,
                z.hold,
                *last.state.totals,
            )
        for placement, notified in product(('先清', '後清', '末清', '未清'), range(2)):
            for j, v in enumerate(receipt(x, placement=placement, notified=notified, extra=False)):
                s = v.state
                h = s.h
                record(
                    'retry-order',
                    name,
                    placement,
                    notified,
                    j,
                    v.event,
                    v.gate,
                    h.h124,
                    h.h232,
                    h.h100,
                    h.flag,
                    h.pending,
                    h.hold,
                    h.phase,
                    *s.totals,
                    int(v.set204),
                )
    edge = table('例', 'H184', '6081', '內嵌球', '次', 'G 累加', 'G', 'S', '查結束')
    for name, extra, ball in product(('先備失', '換段後', '離手後', '殘中退'), range(2), (2, 3)):
        s = tuple(receipt(data[name], extra=extra))[-1].state
        for i, a, b, g, shot, e, calls, end in zero(s, ball, 4):
            record(
                'retry-zero',
                name,
                extra,
                i,
                s.h.hold,
                s.h.pending,
                ball,
                number(a),
                number(b),
                g,
                shot,
                e,
                csv(calls),
                int(end),
            )
            if extra and name in ('換段後', '離手後') and ball == 2:
                edge.append(row(name, s.h.hold, s.h.pending, ball, i, number(a), g, shot, int(end)))
    document(
        'host',
        'H 收到的是 0，還是沒收到？',
        [
            [
                '## 一筆一筆交給本機 Host',
                '',
                '沿用前一筆一般 1007 後的形狀，兩人都有節點，65C0=3、階段 1、H+188=2、G=40、H+264=0、8:7。H+104 的來路是[6602 第二欄](opening-start.md)，`A47255` 回 0 改 10000，`A4727F` 存 H，`A3531D` 抄 B+1376。**不是** H+188 的球員鍵，`4E6C90` 也不寫這兩欄。',
                '主表給 6049 開、按列次序到達，不夾計時。H+112 初 0，未走訪，故 +116 沒退。`retry-h` 的 n 是本表事件序，`calls6090` 從零計。下表第一例列全，其餘只列末筆。',
                *rows,
                '',
                '* `A50572` 比 7。回值 7 留 65C0，不寫 H+100，清 H+184、128，置 +232、124、N7+296，再置 +116。`1243` 清 +124 和 +232，**沒有**清 +116、N7+296 或 +184。`6612` 清的是另兩個全域。',
                '* `6703` 即使離手用的是 fail 也可來。在此置 6081 和 +184；`6702` 有讀到 **0** 也會清。若[先退](retry-due.md)沒有 6702，主例兩位都還是 1。`retry-pending` 從 PE 核回[四個直接寫點](clocks.md)，不排除其他間接寫入或程序重置。',
                '* `retry-projection` 固定 H 已收 1008 回 7，其後**只給一端**的呼叫。2 端若報了 0 卻未交到 H，這兩位也可同為 1，不能反推 C 一定早退。7 端這四個呼叫都沒有，+232 還是 1；不能據此排除另一端有送。`deliverReport` 是另給的交付開關，不會補出未送的訊息。',
                '* `retry-order` 另關 6049，先清、後清、末清、未清分別讓 H 處理 1243 在離手通知之前、報分之前但在離手通知之後、末筆或不在觀察內；分別讓通知有／無到達。末清可把剛寫的 65C0=2 改回 3，不倒扣比分。未清不等於不能得分；差別還會在 [1011](retry-claim.md) 出現。',
            ],
            [
                '## 另給臨界比賽鐘',
                '',
                '接上表**欄位**，另給 G=1，兩累加器各 .875、S=24、已過 2、Δ=.125。取一般 `A4A9B0` 的有限切片，不進 3/8 秒與外部回呼。下表刻意給 H 內嵌球=2、人碼 2（不是從 Game 的 B 推得），表內每列計時一次，和 H+112 的訪次另計。',
                *edge,
                '',
                '過 1 才扣；+184 使進攻鐘累加器歸零時不扣 S。G 仍會扣，歸 0 後 `A4B1B7` 若待判不為零，這次不呼 `A59150`。內嵌球 3 則不走 S 計時。只查至四次或首次進結束判斷，不推論比賽永遠不結束。',
            ],
        ],
        check,
    )
    return book
