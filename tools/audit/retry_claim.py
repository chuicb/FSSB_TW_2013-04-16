"""Hand the same 1008/1243/6703/6702 projection to 1011; do not equate a visit to a C step."""

from typing import NamedTuple

import board_host as board
from client import instructions, require, row, table
from creation_ui import csv, witnesses
from jumper_ball import DT
from passing_probe import hx
from retry_gate import PEOPLE
from retry_host import State, receipt, stage
from retry_probe import document
from retry_reach import Try
from steal_probe import number
from step_probe import reals
from step_relay import first

TABLES = {
    'retry-contest': 'round case step pose lists visits omit between Horder asks replies why H140 H188 N2credit N7credit N7mark flag65C0 pending6081 H184 winner',
    'retry-claim': 'round n key op no value H112 H116 H124 H232 H140 H188 flag65C0 pending6081 H184 N7mark cause reply after140 after188 after65C0 after6081 after184 N2credit N7credit afterMark',
    'retry-join': 'case list inside release due sentAt b2 queue score firstLoose first2 first7 firstPass order requests replies winner2First winner7First',
}


class Match(NamedTuple):
    label: str
    case: str = '先備失'
    step: int = 18
    order: tuple = PEOPLE
    visits: int = 9
    omit: str = ''  # from receipt only; may still arrive between two 1011s
    between: str = ''
    pose: str = '近框'
    tags: str = 'MM'  # fixed key order, not receipt order

    def tag(self, key):
        return self.tags[PEOPLE.index(key)]


MATCHES = (
    Match('二先'),
    Match('七先', order=(7, 2)),
    Match('八訪', visits=8),
    Match('跨訪', visits=8, between='訪'),
    Match('未清', omit='1243'),
    Match('夾清', omit='1243', between='1243'),
    Match('未報到', omit='6702'),
    Match('夾報', omit='6702', between='6702'),
    Match('都遠', pose='拉遠'),
    Match('七角退', order=(7, 2), pose='兩側'),
    Match('混單', order=(7, 2), tags='MF'),
    Match('先太高', '換段後', 13, (7,)),
    Match('七獨取', '換段後', 14, (7,)),
    Match('七未清', '換段後', 14, (7,), omit='1243'),
    Match('七八訪', '換段後', 14, (7,), 8),
    Match('七未報到', '換段後', 14, (7,), omit='6702'),
    Match('同尾二', '換段後', 17),
    Match('同尾七', '換段後', 17, (7, 2)),
    Match('已過窗', '換段後', 18),
    Match('不等尾', '失序1', 17),
    Match('角退', '失序3', 20),
    Match('女失', '女失', 18, tags='FF'),
    Match('十三七先', '十三七先', 16, (7, 2)),
)


class Ledger(NamedTuple):
    state: State
    h112: float = 0.0
    h140: int = 0

    @property
    def board(self):
        """108,132,136,148 stay zero on this path. Do not supply the defaults from a steal."""
        h = self.state.h
        return board.Host(
            h116=h.h116,
            h140=self.h140,
            h232=h.h232,
            h112=self.h112,
            key=h.key,
            nodes=tuple((n.key, n.credit) for n in h.nodes),
            flag=h.flag,
            h100=h.h100,
            h184=h.hold,
        )

    def update(self, a):
        h = self.state.h
        nodes = tuple(n._replace(credit=a.node(n.key)) for n in h.nodes)
        h = h._replace(nodes=nodes, h116=a.h116, key=a.key, flag=a.flag, hold=a.h184)
        q = Ledger(self.state._replace(h=h), a.h112, a.h140)
        require(q.board == a, '1011 projection round trip')
        return q

    def wait(self, count):
        require(count >= 0, 'H visits')
        a = self.board
        for _ in range(count):
            a = board.tick(a, DT)
        return self.update(a)

    def insert(self, event, x):
        if not event:
            return self
        if event == '訪':
            return self.wait(1)
        d = x.expiry.decision
        require(event in ('1243', '6702') and d.site and d.points == 0, 'only a reset or a delayed zero')
        v = stage(self.state, event, x.no, b2=d.points, value=x.copied.token)
        return Ledger(v.state, self.h112, 0 if event == '1243' else self.h140)


class Line(NamedTuple):
    attempt: Try
    before: Ledger
    reply: board.Reply
    after: Ledger

    @property
    def key(self):
        return self.attempt.at.key


def decide(x, m, attempts):
    """Independent local attempts, no claim by a new key and no invented nonzero proposal."""
    order = m.order
    require(order and len(set(order)) == len(order) and set(order) <= set(PEOPLE), 'one press per player')
    require(m.omit in ('', '1243', '6702') and m.between in ('', '訪', m.omit), 'one delayed event')
    require(not m.between or len(order) == 2, 'between two 1011s')
    require(x.expiry.decision.points == 0 and x.expiry.decision.request == 2, 'ordinary miss with report')
    events = tuple(receipt(x, placement='未清' if m.omit == '1243' else '先清', delivered=m.omit != '6702'))
    ledger = Ledger(events[-1].state).wait(m.visits)
    for i, key in enumerate(order):
        t = attempts[key]
        require(
            (t.at.step, t.at.key, t.at.ball.state, t.key.op) == (m.step, key, 2, 1011), 'loose and submitted'
        )
        if i:
            ledger = ledger.insert(m.between, x)
        k = first(False, 0, t.actor.kind, key, key)
        r = board.accept(ledger.board, k, t.message.value)
        after = ledger.update(r.after)
        yield Line(t, ledger, r, after)
        ledger = after


def winner(lines):
    keys = [y.key for y in lines if y.reply.value]
    require(len(keys) <= 1, 'at most one retained')
    return keys[0] if keys else None


def verify(c):
    instructions(
        c,
        {
            0xA50572: 'cmp edx, 7',
            0xA5058D: 'mov byte ptr [ecx + 0xe8], 1',
            0xA505CD: 'mov dword ptr [eax + 0x128], 1',
            0xA50723: 'mov byte ptr [ecx + 0x74], 1',
            0xA4D480: 'mov byte ptr [eax + 0x6c], 0',
            0xA4D6E5: 'mov dword ptr [ecx + 4], 0',
            0xA4D711: 'mov dword ptr [edx + 0x8c], 0',
            0xA4D72B: 'mov dword ptr [ecx + 0x7c], 0',
            0xA4D73F: 'mov byte ptr [eax + 0xe8], 0',
            0xA4D754: 'mov dword ptr [0x11b65c0], 3',
            0xA481FC: 'mov dword ptr [eax + 0x88], 0',
            0xA48209: 'mov dword ptr [ecx + 0x84], 0',
            0xA4829F: 'mov dword ptr [0x11b65c0], 2',
            0xA48538: 'mov byte ptr [0x11b6081], 0',
            0xA48542: 'mov dword ptr [ecx + 0xb8], 0',
            0xA4A741: 'movzx edx, byte ptr [ecx + 0x74]',
            0xA4A752: 'fadd dword ptr [ebp + 8]',
            0xA4A75B: 'fstp dword ptr [ecx + 0x70]',
            0xA4A767: 'fcomp qword ptr [0x111e330]',
            0xA4A76D: 'fnstsw ax',
            0xA4A76F: 'test ah, 0x41',
            0xA4A772: 'jne 0xa4a789',
            0xA4A774: 'mov eax, dword ptr [ebp - 0x81fc]',
            0xA4A77A: 'fldz',
            0xA4A77C: 'fstp dword ptr [eax + 0x70]',
            0xA4A77F: 'mov ecx, dword ptr [ebp - 0x81fc]',
            0xA4A785: 'mov byte ptr [ecx + 0x74], 0',
        },
    )
    instructions(
        c,
        {
            0xA51493: 'call 0xc6f0e0',
            0xA514BA: 'call 0xc6f0e0',
            0xA51523: 'call 0xa5b4a0',
            0xA51581: 'movzx ecx, byte ptr [eax + 0x74]',
            0xA51598: 'mov dword ptr [edx + 4], 0',
            0xA5159F: 'mov byte ptr [ebp - 0x11], 0',
            0xA515AE: 'cmp dword ptr [eax + 0x8c], 0',
            0xA515BD: 'cmp dword ptr [ecx + 0x88], 0',
            0xA515CC: 'cmp dword ptr [edx + 0x84], 0',
            0xA515DB: 'movzx ecx, byte ptr [eax + 0xe8]',
            0xA515EC: 'movzx eax, byte ptr [edx + 0x6c]',
            0xA51603: 'mov dword ptr [ecx + 4], 0',
            0xA5160A: 'mov byte ptr [ebp - 0x11], 0',
            0xA51613: 'movzx edx, byte ptr [ebp - 0x11]',
            0xA51625: 'mov dword ptr [eax + 0x8c], 1',
            0xA5163E: 'mov dword ptr [ecx + 4], 1',
            0xA5164F: 'cmp eax, 1',
            0xA5165A: 'cmp dword ptr [ecx + 0x94], 1',
            0xA517B7: 'mov dword ptr [ecx + 0xbc], eax',
            0xA517BD: 'mov dword ptr [0x11b65c0], 1',
            0xA517CD: 'mov dword ptr [edx + 0xb8], 0',
            0xA517DD: 'mov dword ptr [eax + 0x94], 0',
            0xA517F8: 'mov dword ptr [ecx + 4], 0',
            0xA519D2: 'call 0xc6f680',
            0xA51A05: 'call 0xc6f680',
            0xA51A82: 'call 0xa57890',
        },
    )
    reals(c, {0xA4A767: 1})
    witnesses(
        c,
        {
            842775: '*(_BYTE *)(this + 232) = 1;',
            842777: '*(_DWORD *)(this + 124) = 1;',
            842780: '*(_DWORD *)(v27 + 296) = 1;',
            842817: '*(_BYTE *)(this + 116) = 1;',
            841700: '*(_DWORD *)(v5 + 4) = 0;',
            841704: '*(_DWORD *)(this + 140) = 0;',
            841708: '*(_BYTE *)(this + 232) = 0;',
            841711: 'dword_11B65C0 = 3;',
            839635: '*(_DWORD *)(this + 136) = 0;',
            839636: '*(_DWORD *)(this + 132) = 0;',
            839645: 'dword_11B65C0 = 2;',
            839706: 'byte_11B6081 = 0;',
            839707: '*(_DWORD *)(this + 184) = 0;',
            840506: 'if ( *(_BYTE *)(this + 116) != 0 )',
            840508: '*(float *)(this + 112) = *(float *)(this + 112) + *(float *)&a2;',
            840509: 'if ( *(float *)(this + 112) > 1.0 )',
            840511: '*(float *)(this + 112) = 0.0;',
            840512: '*(_BYTE *)(this + 116) = 0;',
            843134: 'if ( *(_BYTE *)(this + 116) != 0 )',
            843138: 'v25 = 0;',
            843140: 'else if ( *(_DWORD *)(this + 140) != 0',
            843141: '|| *(_DWORD *)(this + 136) != 0',
            843142: '|| *(_DWORD *)(this + 132) != 0',
            843143: '|| *(_BYTE *)(this + 232) != 0',
            843144: '|| *(_BYTE *)(this + 108) != 0 )',
            843147: '*(_DWORD *)(v22 + 4) = 0;',
            843150: 'else if ( v25 != 0 )',
            843152: '*(_DWORD *)(this + 140) = 1;',
            843154: '*(_DWORD *)(v22 + 4) = 1;',
            843155: 'if ( *(_BYTE *)(this + 100) == 1 || *(_DWORD *)(this + 148) == 1 )',
            843180: '*(_DWORD *)(this + 188) = v20;',
            843182: 'dword_11B65C0 = 1;',
            843183: '*(_DWORD *)(this + 184) = 0;',
            843184: '*(_DWORD *)(this + 148) = 0;',
            843188: '*(_DWORD *)(v22 + 4) = 0;',
            843212: 'sub_C6F680((int)v23, v25);',
            843219: 'sub_A57890((_DWORD **)this, v23, 1);',
        },
    )


def joined(name, x, visits, trials, record):
    tag = x.tag
    pair = {k: trials[name, k, tag, '近框'] for k in PEOPLE}

    def find(k, probe):
        return next((j for j, t in pair[k].items() if probe(t)), None)

    loose = find(2, lambda t: t.at.ball.state == 2)
    one = [find(k, lambda t: t.ok) for k in PEOPLE]
    j = min((p for p in one if p), default=None)
    keys = asks = answers = ()
    win = back = None
    if j:
        a = {k: g[j] for k, g in pair.items() if g[j].message}
        keys = tuple(a)
        m = Match(name, name, j, keys, tags=tag * 2)
        lines = tuple(decide(x, m, a))
        require(lines[0].before == Ledger(visits[-1].state).wait(9), 'same projection as retry-h')
        asks = tuple(a[k].message.value for k in keys)
        answers = tuple(t.reply.value for t in lines)
        win = winner(lines)
        back = winner(decide(x, m._replace(order=keys[::-1]), a))
    end = x.expiry
    d = end.decision
    record(
        'retry-join',
        name,
        tag,
        x.time.guard.inside,
        x.time.release,
        end.step,
        hx(d.site),
        d.points,
        d.request,
        csv(visits[-1].state.totals),
        loose,
        *one,
        j,
        csv(keys),
        csv(asks),
        csv(answers),
        win,
        back,
    )
    return win, back


def report(c, data, hosts, trials, record, check):
    verify(c)
    out = {}
    summary = table('試驗', '步', '先缺', '訪', '中間', '人', '提', '第一關或保留', '回', '保留鍵')
    compare = table(
        '試驗', '人', '112', '116', '124', '232', '140 前→後', '65C0 前→後', '6081 前→後', '184 前→後', 'N7+296'
    )
    pairs = [joined(name, x, hosts[name], trials, record) for name, x in data.items()]
    none = pairs.count((None, None))
    swapped = sum(a != b for a, b in pairs)
    require(all((a is None) == (b is None) for a, b in pairs), 'same eligible set for both arrival orders')
    for m in MATCHES:
        choices = {k: trials[m.case, k, m.tag(k), m.pose][m.step] for k in m.order}
        lines = out[m.label] = tuple(decide(data[m.case], m, choices))
        for i, y in enumerate(lines):
            t = y.attempt
            h = y.before.state.h
            a = y.after.state.h
            record(
                'retry-claim',
                m.label,
                i,
                y.key,
                t.key.op,
                t.message.no,
                t.message.value,
                number(y.before.h112),
                h.h116,
                h.h124,
                h.h232,
                y.before.h140,
                h.key,
                h.flag,
                h.pending,
                h.hold,
                h.node(7).mark,
                y.reply.cause,
                y.reply.value,
                y.after.h140,
                a.key,
                a.flag,
                a.pending,
                a.hold,
                a.node(2).credit,
                a.node(7).credit,
                a.node(7).mark,
            )
            if m.label in ('跨訪', '夾清', '夾報', '未報到'):
                changes = [
                    f'{old}→{new}'
                    for old, new in (
                        (y.before.h140, y.after.h140),
                        (h.flag, a.flag),
                        (h.pending, a.pending),
                        (h.hold, a.hold),
                    )
                ]
                compare.append(
                    row(m.label, y.key, number(y.before.h112), h.h116, h.h124, h.h232, *changes, a.node(7).mark)
                )
        h = lines[-1].after
        a = h.state.h
        order = csv(m.order)
        asks = csv(y.attempt.message.value for y in lines)
        replies = csv(y.reply.value for y in lines)
        why = csv(y.reply.cause for y in lines)
        kept = winner(lines)
        record(
            'retry-contest',
            m.label,
            m.case,
            m.step,
            m.pose,
            m.tags,
            m.visits,
            m.omit,
            m.between,
            order,
            asks,
            replies,
            why,
            h.h140,
            a.key,
            a.node(2).credit,
            a.node(7).credit,
            a.node(7).mark,
            a.flag,
            a.pending,
            a.hold,
            kept,
        )
        if m.label in (
            '二先',
            '七先',
            '八訪',
            '跨訪',
            '未清',
            '夾清',
            '未報到',
            '夾報',
            '七角退',
            '先太高',
            '七獨取',
            '七未清',
            '同尾七',
        ):
            summary.append(
                row(
                    m.label,
                    m.step,
                    m.omit or '—',
                    m.visits,
                    m.between or '—',
                    order,
                    asks,
                    why,
                    replies,
                    kept or '—',
                )
            )
    document(
        'claim',
        '不是第一個按 D 的人一定拿到',
        [
            [
                '## 接同一個 H，不借上次的抄截欄',
                '',
                '沿[改投的 H](retry-host.md)和[個別按鍵](retry-reach.md)。假設每人的 1011 各由自己那端提出，鍵仍是本人。兩人都在同一步獨立按，或只讓 7 按。表中的次序是 **H 處理**，不是 C 更新順序。先缺的事件從原串抽出，若列在中間才於兩個 1011 之間補回。',
                '從 1008 回 7 後 H+112=0，另給走訪 `A4A741` 的次數，每訪 .125。第 8 次等於 1 仍擋，第 9 次才清 +116。「跨訪」多的那一次放兩筆之間。上半是先備失，「七角退」改兩側站位。步 13、14、17 是換段後。',
                *summary,
                '',
                '* `A51581` 先看 +116，再比 +140/136/132/232/108。`零` 表示前面都沒擋、原值就是 0。非零過才設 +140，寫 +188 和該節點 +4；沒過只清該節點 +4，也到 `A51A82`。+100/148 給零，沒有[另寫進攻秒數](board-host.md)。',
                '* `retry-contest` 中 lists 按鍵 2、7 排，但 asks、replies **按 Horder 排**。winner 是保留非零那筆的鍵，不是抄 H+188。H+188 初 2，兩值都 0 也可留 2。`retry-join` 按 24 例取首次有任一人提 1 的那步，納入同一步能送 1011 的人，正反序各試九訪。若沒有該步就不補人。',
                f'* 這 {len(pairs)} 例都選近框、搶板與投者同清單。{none} 例都沒人提 1，{swapped} 例反序會換保留者，其餘 {len(pairs) - none - swapped} 例不論先後都保留同一人。這和另設的 {len(MATCHES)} 組試驗不是一一對應。',
            ],
            [
                '## 清 116 不等於清 232；清 184 也不等於清 6081',
                '',
                '這裡一列一筆。前四欄數值都取處理前。兩次 1011 之間，欄位可再被中間事件改寫。',
                *compare,
                '',
                '* `夾清`：1243 還沒到，即使已讀 6702(0)，+232 仍擋。中間真的到了，+124、232、140 和 N2+4 清，65C0 回 3。這次 7 才過。**不把 +124 或 N7+296 當成 1011 的判準**。',
                '* `未報到`：2 已報 0、球已排 2，但不給 H 這筆。+184、6081 不是 1011 的阻擋項。`A517CD` 把 +184 清掉，這裡沒有清 6081。`夾報` 才在兩筆之間讀到 6702(0)，清 6081、65C0 改 2，**不清 +140**。這兩例都不是「離手後」先退；後者連鬆球都沒排，不從它捏一筆 1。',
                '* `retry-claim` 假設其餘四個阻擋欄由零開始，沒有其他事件。前後兩次到達不設秒距，不宣稱本機 H 與正式伺服器相同。還要[交回角色、等 TipIn](retry-award.md)。',
            ],
        ],
        check,
    )
    return out
