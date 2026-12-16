"""Two local perspectives. The v14 ordering in one Game is not the order of visits to the local Host."""

from typing import NamedTuple

from alley_score import judgment
from assist_extra import walk
from assist_probe import display
from assist_records import Shot, game, release
from assist_sides import by_key, person
from block_host import Host, Node, accept
from block_prior import text
from block_race import snapshot
from board_follow import process
from client import instructions, require, row, table
from court_queue import reset_exceptions
from creation_ui import csv
from deny_game import when
from deny_probe import document
from jumper_score import award, request
from passing_probe import hx
from releases import query_time

TABLES = {
    'deny-judge': 'case me K group no latch switch fire atOut1360 v86 outT points6703 due current B1272 B1344 held B1284 prev atDue1360 tag6 arg7030 dueT call6702 b2 body7070 request',
    'deny-host': 'case op kind input reply oldFlag newFlag H100 H101 H116 H120 H124 H232 credit2 mark7 H184 waiting',
    'deny-score': 'case ops dReply out due b2 B1360 flag H100 H101 H116 H124 node296 H184 waiting gate read ok home away',
    'deny-reset-order': 'operation old124 action n value reply flag H100 H116 H124 H232 credit2 mark7',
}


class View(NamedTuple):
    latch: int | None
    start: int
    out: int | None
    value: int | None
    due: int | None
    token: int | None


def perspective(s, r, me, samples):
    """Equal numerical pop and C ordering *by assignment*. C2 local takes 11 during 7:Alleyoop."""
    g, n = s.goal
    fire = when(r.fire)
    due = when(r.due)
    if me == 7 or g == 18:
        return View(
            None, s.start, fire, r.fire.fields.token if fire else None, due, r.due.fields.token if due else None
        )
    require(me == 2 and g == 11, 'second perspective')
    spec = {55: '末一步', 56: '末一步', 64: '長二', 142: '三分'}[n]
    p, ticks = samples[spec]
    (latch,) = (x.i for x in ticks if x.used)
    start = p.alley
    require(ticks[-1].begin and ticks[-1].ready and start + 1 == s.start, '2 requested the local handoff')
    if r.cut and r.cut.i <= start:
        # Only the earliest 10/2 marker, when C2 already took the slot before 7. No second installation on 2.
        require(
            r.cut.i == start and r.case.first == 2 and r.cut.cut.plays,
            'handoff and interruption in the same tick',
        )
        return View(latch, start, None, None, None, None)

    # On 2, +1360 is written by the successful v97 during the handoff. A v14 on that step precedes it.
    def read(i):
        if i is None:
            return None
        return 0 if r.reply and start < r.case.pop <= i else s.token

    return View(latch, start, fire, read(fire), due, read(due))


class Decision(NamedTuple):
    view: View
    waiting: bool
    points: int | None


def judge(c, name, s, r, me, samples, record):
    # No alternate solution is selected. Departure can read a different token from expiry.
    v = perspective(s, r, me, samples)
    g, n = s.goal
    mode = game(s.k)
    local = person(me, 2)
    points = 3 if n == 142 else 2
    saved = 22 if g == 18 else 40
    out = d = tag = pair = b = None
    if v.out:
        out = release(mode, Shot(v.value, 10000, points, saved), local, 0, group=g)
        require(out.launch and bool(out.peer) == (g == 11 and local), 'release and separate 6703')
    if v.due:
        y = r.due.steps[r.case.actors.index(2)]
        b, pair = y.ball, y.pair
        require(out and b.keys.key == 2 and b.keys.pending == (2,), '2 just queued at strict expiry')
        shot = Shot(v.token, 10000, points, saved)
        if g == 18:
            z = walk(c, s.k, shot, local, by_key(me, b.keys.prev), b, out.mark, group=pair[0])
            d, tag = z.result, z.sub
        else:
            d, tag, _ = judgment(c, pair, shot, b, False, me)
        require(bool(d.peer) == local and d.queue == 2, 'only local 2 reports, both queue')
    record(
        'deny-judge',
        name,
        me,
        s.k,
        g,
        n,
        v.latch,
        v.start,
        v.out,
        v.value,
        hx(out.v86) if out else '',
        csv(out.stores) if out else '',
        out.peer if out else None,
        v.due,
        text(pair) if pair else '',
        b.keys.state if b else None,
        int(b.flag) if b else None,
        b.held if b else None,
        b.keys.key if b else None,
        b.keys.prev if b else None,
        v.token,
        tag,
        d.arg if d else None,
        csv(d.stores) if d else '',
        hx(d.peer) if d else '',
        d.points if d else None,
        csv(d.body) if d and d.body else '',
        d.queue if d else None,
    )
    return Decision(v, bool(out and out.peer), d.points if d else None)


def install(h, g, n):
    """Only accepted 1016 / non-exception 1007, from player 2. Track the subset in block_host.Host."""
    require((g == 11 and n in (55, 56, 64, 142)) or (g == 18 and 22 <= n <= 31), 'shot fixture')
    nodes = tuple(p._replace(credit=0) if p.key == 2 else p for p in h.nodes)
    if g == 18:
        require(h.node(2).credit, 'accepted 1016 needs the prior mark')
        return h._replace(nodes=nodes, flag=3)
    return h._replace(nodes=nodes, h100=0, h101=0, h120=0, h124=0, h128=0, h232=0, flag=3)


def initial():
    # Shared subset only; for 18 the previous 1011 gave 2 a nonzero +4. For 11 it is a test value.
    return Host(nodes=(Node(2, 1), Node(7)), flag=1)


def chain(s, r, d):
    """One supplied permutation at H. No timer, phase, expiry or other updates between these visits."""
    q = r.case
    op = 1007 if s.k == 2 else 1016
    items = [op]
    if d.waiting:
        items.append(6703)
    if q.pop <= d.view.start:
        require(op == 1007, 'no early 1016 block here')
        items.insert(0, 1008)
    elif d.waiting and q.pop <= d.view.out:
        items.insert(1, 1008)
    else:
        items.append(1008)
    return items


def visits(s, r, d):
    h = initial()
    for op in chain(s, r, d):
        value = reply = None
        if op == 1008:
            if r.case.held:
                h = h._replace(h124=1)
            value = r.sent.value
            a = accept(h, 7, value, code=r.sent.code, k=s.k)
            after, reply = a.after, a.value
            require(reply == r.reply, 'same Host reply as at Game')
        elif op == 6703:
            x = request(snapshot(h), h.h100)
            after = h._replace(hold=x.hold, pending=x.pending)
        else:
            after = install(h, *s.goal)
        yield op, value, reply, h, after
        h = after


def scoring(h, d):
    # None is no 6702. A numerical zero still reaches the Host gate in this experiment.
    if d.points is None:
        return None
    return award(snapshot(h), d.points, d.view.token, h101=h.h101)


def score(name, s, r, d, clips, returns, record):
    ops = []
    for i, (op, value, reply, old, h) in enumerate(visits(s, r, d), 1):
        ops.append(op)
        if op == 1016:
            n = s.goal[1]
            a = returns['等五灌' if n < 28 else '等五補']
            t = query_time(clips[18, n, 'M'].event_time('ShootOut'))
            u = process(a.reply.after, 2, a.action.value, t, s.limit)
            require((u.reply, u.after.node(2), u.after.flag) == (1, h.node(2).credit, h.flag), 'same 1016 at H')
        record(
            'deny-host',
            name,
            i,
            op,
            value,
            reply,
            old.flag,
            h.flag,
            h.h100,
            h.h101,
            h.h116,
            h.h120,
            h.h124,
            h.h232,
            h.node(2).credit,
            h.node(7).mark,
            h.hold,
            h.pending,
        )
    x = scoring(h, d)
    v = d.view
    gate = x.gate if x else '無交'
    totals = x.after.totals if x else snapshot(h).totals
    record(
        'deny-score',
        name,
        csv(ops),
        r.reply,
        v.out,
        v.due,
        d.points,
        v.token,
        h.flag,
        h.h100,
        h.h101,
        h.h116,
        h.h124,
        h.node(7).mark,
        h.hold,
        h.pending,
        gate,
        int(x.read) if x else None,
        int(x.ok) if x else None,
        *totals,
    )
    return row(
        name,
        csv(ops),
        r.reply,
        h.flag,
        h.h124,
        h.node(7).mark,
        f'{h.pending}/{h.hold}',
        display(d.points),
        gate,
        text(totals),
    )


def barrier(record):
    for name, seq in {'防先': (1008, 1007), '投先': (1007, 1008), '授先': (1016, 1008)}.items():
        for old in (0, 1):
            h = initial()._replace(h124=old)
            for j, op in enumerate(seq, 1):
                v = reply = None
                if op == 1008:
                    v = 2
                    r = accept(h, 7, v, code=10)
                    h, reply = r.after, r.value
                else:
                    h = install(h, 11, 55) if op == 1007 else install(h, 18, 22)
                record(
                    'deny-reset-order',
                    name,
                    old,
                    j,
                    op,
                    v,
                    reply,
                    h.flag,
                    h.h100,
                    h.h116,
                    h.h124,
                    h.h232,
                    h.node(2).credit,
                    h.node(7).mark,
                )


def verify(c):
    require(not {55, 56, 64, 142}.intersection(reset_exceptions(c)), 'all four shots reset H')
    for fn in (0xA4F950, 0xA55C20):
        require(
            not any(' + 0x128]' in arg or ' + 0x74],' in arg for _, op, arg in c.asm(fn)),
            'not a node296/H116 reset',
        )
    instructions(
        c,
        {
            0x4B5BA5: 'cmp dword ptr [eax + 0x6ec], 0',
            0x4B5BB8: 'mov dword ptr [ecx + 0x6ec], 0',
            0x4B6B0F: 'call 0x4c8f20',
            0x4B6BA0: 'call 0x4e2e80',
            0x4B7139: 'call 0x4c8f20',
            0x4B71C9: 'call 0x4e2e80',
            0x4CBEF1: 'mov edx, dword ptr [edx + 0x560]',
            0x4CBEF7: 'mov dword ptr [ecx + 0x550], edx',
            0x4CBF08: 'mov dword ptr [ecx + 0x550], 0',
            0x4E2F1D: 'call 0x5813c0',
            0x4E2F27: 'jne 0x4e2f7d',
            0x4E2F38: 'mov dword ptr [edx + 0x550], eax',
            0x4E2FEE: 'mov byte ptr [eax + 0x53d], 0',
            0x4E36F7: 'call 0x53a3d0',
            0x4E372A: 'call 0x49bdc0',
            0x49D6B3: 'call 0x5813c0',
            0x49D7A8: 'call eax',
            0x4E3735: 'mov byte ptr [eax + 0x6c9], 1',
            0xA4FD7C: 'mov byte ptr [eax + 0x6c], 0',
            0xA50098: 'mov dword ptr [ecx + 4], 0',
            0xA500E0: 'mov dword ptr [eax + 0x80], 0',
            0xA500F0: 'mov dword ptr [ecx + 0x7c], 0',
            0xA500FD: 'mov dword ptr [edx + 0x78], 0',
            0xA5010A: 'mov byte ptr [eax + 0xe8], 0',
            0xA50117: 'mov byte ptr [ecx + 0x64], 0',
            0xA50121: 'mov byte ptr [edx + 0x65], 0',
            0xA50135: 'mov dword ptr [0x11b65c0], 3',
            0xA5014E: 'call 0xa57890',
            0xA55EE8: 'mov dword ptr [ecx + 0x88], 1',
            0xA55F01: 'mov dword ptr [edx + 4], 0',
            0xA55F6A: 'mov dword ptr [0x11b65c0], 3',
            0xA55F7A: 'mov dword ptr [edx + 0x8c], 0',
            0xA5053D: 'cmp dword ptr [edx + 0x7c], 0',
            0xA50549: 'cmp dword ptr [eax + 0x78], 0',
            0xA5055C: 'mov dword ptr [ecx + 0x128], 0',
            0xA50664: 'cmp dword ptr [0x11b65c0], 3',
            0xA50673: 'mov byte ptr [edx + 0x64], 1',
            0xA50677: 'mov dword ptr [0x11b65c0], 2',
            0xA50697: 'mov dword ptr [ecx + 0x7c], 1',
            0xA506BA: 'mov dword ptr [ecx + 0x128], 1',
            0xA50723: 'mov byte ptr [ecx + 0x74], 1',
            0x4E4392: 'movzx edx, byte ptr [ecx + 0x7e8]',
            0x4E439B: 'je 0x4e43c7',
            0x4E43DF: 'mov eax, dword ptr [eax + 0x550]',
            0x4E44E3: 'call eax',
            0x4E4FF7: 'call eax',
            0x4E58BF: 'call eax',
            0x4E6B5B: 'call eax',
            0x51363D: 'call eax',
            0x4E43E5: 'cmp eax, dword ptr [edx + 0x560]',
            0x4E4DEB: 'mov edx, dword ptr [ecx + 0x550]',
            0x4E4E20: 'call 0xa37650',
            0x4E5798: 'mov ecx, dword ptr [eax + 0x550]',
            0x4E57BC: 'call 0xa37650',
            0x4E59C6: 'call 0x480650',
            0x4E6CBA: 'call 0xa37780',
            0xA48008: 'movzx eax, byte ptr [edx + 0x64]',
            0xA48010: 'mov byte ptr [0x11b6081], 1',
            0xA4803A: 'mov byte ptr [0x11b6081], 0',
            0xA4808B: 'movzx eax, byte ptr [edx + 0x64]',
            0xA48096: 'mov dword ptr [ecx + 0xb8], 1',
            0xA48213: 'cmp dword ptr [0x11b65c0], 2',
            0xA4821F: 'movzx eax, byte ptr [edx + 0x65]',
            0xA48225: 'jne 0xa4824d',
            0xA48248: 'jmp 0xa485c3',
            0xA4829F: 'mov dword ptr [0x11b65c0], 2',
            0xA48330: 'jle 0xa48503',
            0xA4833C: 'cmp eax, dword ptr [edx + 0x68]',
            0xA48345: 'cmp dword ptr [0x11b6084], 1',
            0xA48352: 'movzx ecx, byte ptr [0x11b6081]',
        },
    )


def report(c, scenes, runs, samples, clips, returns, record, check):
    verify(c)
    barrier(record)
    rows = []
    scores = []
    for name, r in runs.items():
        s = scenes[r.case.route]
        seven = judge(c, name, s, r, 7, samples, record)
        two = judge(c, name, s, r, 2, samples, record)
        a, b = seven.view, two.view
        require(not seven.waiting and seven.points is None, '7 perspective')
        entry = score(name, s, r, two, clips, returns, record)
        if name in (
            '清再套',
            '套再清',
            '同框先出',
            '同框先封',
            '回先',
            '回後',
            '三早封',
            '三分回零',
            '三分期先',
            '清後出',
            '出後清',
            '對照零',
            '灌極早',
            '短灌',
            '補期先',
        ):
            rows.append(
                row(
                    name,
                    f'{a.start}/{b.start}',
                    display(a.out),
                    display(a.value),
                    display(a.due),
                    display(b.out),
                    display(b.value),
                    display(b.due),
                    display(b.token),
                    display(two.points),
                )
            )
            scores.append(entry)
    document(
        'score',
        '封了，為何還能加分？同一個步號不保證同一個動作',
        [
            [
                '## 2 不等自己的 1007',
                '',
                '左取[單按例](deny-game.md)的 7 本機。右另算 2 本機，**特給**相同的 1008 套用步、角色更新順序、出手解和成功原數。兩台階段 1，F=0，+1395=1、+2024=0、沒有額外加分。2 的按鍵取[末一步、長二或三分](alley-window.md)。142 開 6A44，B+1372=3，其餘給 2。',
                '出、期列實際執行的步；出值、期值為當時 B+1360，**不是解長，也不是 1016 第四值**。`deny-judge` 逐台重問[到期處](assist-extra.md)；+1480 另給 40／22（11／18），不把本機助攻或紀錄值當成已加分。',
                *table('例', '套 7/2', '7 出', '出值', '7 期', '2 出', '出值', '2 期', '期值', '2 交分'),
                *rows,
                '',
                '* 清再套：步 18，2 先。2 那台已用 +1772，`4B5B90 → 4E2E80` 套 11、交 1007，本步稍後被 In 換成 20。[同鍵讀回略過](assist-aim.md)，不靠自己的回送重播。7 那台當時清的是 7:19，**步 19 才另收 1007**。所以 7 有離手與到期，2 卻沒有。7 非投者，不交這筆 6702。',
                '* 回先／回後只換 7 的同一趟 v14 次序。1008 若先，`50D36F` 備舊 0，後來的 1007 又填 10000 並清 B+1341；反過來備 10000、清到 0。2 本機都是步 18 的 v97 先寫、步 19 的 1008 後清。兩台都給原解，**1008 清值不重選 B+1304**。',
                '* 組 18 兩台都由 1016 開。清後出：步 51 仍到期，球 2、現 1:19；兩值不等，2 交 **0**。同一步先出後清，根本沒有這次到期。只看通知先後，不能把「未交」填零。',
                '* 另給 6AEC 開、E 依 K、計次表在。對照零（補 28）2 端離手加 T+594，兩次授球後前鍵已是 2，到期向 7030 交 2，依序加 T+605、609。清後出仍加 594，卻沒後兩筆。同框先出是 K2，會交前鍵 1，沒有這些 T 寫入。`deny-judge` 的 outT／dueT 只記這兩處增量，不含封阻的表。',
            ],
            [
                '## 再看獨立的本機 Host',
                '',
                '不是伺服器規格。初 8:7、H+104=10000、H+264=0、H+192=40、6084=1。給 65C0 初 1、節點皆有、2 的 +4 初 1。表中順序是**指定的 H 呼叫順序**，不是從 Game 倒推的抵達時間；各呼叫之間不跑別的計時。列 6702 以前的步驟，僅有 2 本機已交分時才再給這筆到。',
                *table('例', 'H 先後', '回', '65C0', '124', '7 節點296', '6081/184', '交分', '處理', '比分'),
                *scores,
                '',
                '* 通常正回 `A50677` 寫 65C0=2，H+124、H+116、7 節點 +296 置 1。`deny-reset-order` 獨立把 +124 初值改 1：**1007** 這四個號不在 42 個例外中，清 +120/124/128、+100/101/232，清 2 節點 **+4**、置 65C0=3，不清 7 的 +296 也不清 +116。**1016** 的保留臂也置 3，但不做這批清除。',
                '* 11 離手的 6703 到時 H+100 已立就不置 6081，反過來已置的 6081 不因非零 1008 就一定清掉。18 沒這次 6703。`deny-host` 在兩個回零對照中只在 1008 前另給 H+124=1、其餘不改，未追這個舊值的來源。',
                '* 同框先出：1008 先，後到的 1007 重開，步 24 先到期交 2 才封，這組 H 可加到 **10:7**。改 7 先，兩台都沒離手。三分回零：有到期、交 3，能到 **11:7**。三分期先：到期交 0，但 65C0=2、+101=0，`A48213…48` 已退，**連這個 0 都沒讀**。',
            ],
        ],
        check,
    )
