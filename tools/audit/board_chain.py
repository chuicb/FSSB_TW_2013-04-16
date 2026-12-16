"""Replace the first 16 before its TipIn. Bind the three lookaheads to three different B clocks."""

from itertools import product
from typing import NamedTuple

import board_finish as finish
import board_return as reply
import board_second as second
import jumper_score as score
from board_apply import receive
from board_follow import process
from board_input import cycle
from board_live import PEOPLE
from board_origin import aim, pick
from board_predict import forecast, query
from board_probe import document
from board_relay import NEGATIVE
from board_release import replay, times
from board_shape import shape
from board_touch import event
from client import instructions, require, row, table
from creation_ui import csv, witnesses
from jumper_ball import DT
from jumper_curve import show
from jumper_draw import compare, limits
from jumper_expiry import decide
from jumper_origin import turn, world
from jumper_pool import lookup
from passing_probe import hx
from passing_skills import draw, test_limit
from pick_notices import sweep
from releases import query_time
from solutions import SET, manifest
from steal_example import code
from steal_probe import distance, number
from step_spatial import fmt

TABLES = {
    'board-again': 'case key S10 S11 testRaw step deliver v14 pair C1748 C1848 role B1272 center L356 gap route afterGroup after1848 ret callVA dunk fourth lateSkip',
    'board-chain': 'case prior testRaw shotRaw step no fourth send356 C28 scale origin source point sector index Q value why reply H88 after140 after136 after65C0 apply356 B1372 T capture release after1272 after1276 expires b2 Hscore',
    'board-looks': 'case step atVA oldSolution B1312 Q t prediction writeVA destination stored',
    'board-continuation': 'case step localStep notices grant direct3 C1738 probe C1828 role before1272 mid1272 pending B1272 B1276 B1280 B1312 B1284 B1288 expired site6702 b2',
}
TOKEN = 10000


class Gate(NamedTuple):
    deliver: tuple
    ready: bool
    pair: tuple
    value: int
    point: tuple
    goal: tuple
    gap: float
    reason: str
    choice: second.Second | None = None
    skipped: bool | None = None


def again(r, k, b, s10, s11, raw):
    """Next U after the first poll; before the next C push. Local, C1848 zero before the first D."""
    p = r.players[k]
    a = p.press.actor
    batch = cycle(p.press.after, DT, '-+')
    require(batch.deliver[-1] == 21 and not batch.keys.first, 'no second 20')
    ready = not r.case.lag
    goal = r.goal if ready else NEGATIVE
    point = p.change.point if ready else a.point  # same ORIGIN XZ given if no 1011 yet
    d = distance(point, goal)
    pair = p.change.new if ready else p.change.old
    value = p.change.value if ready else 0
    use = second.allowed(DT, d, a.stats.jump, group=pair[0], role=a.role, ball=b.state)
    if not use:
        return Gate(batch.deliver, ready, pair, value, point, goal, d, '角色' if a.role != 2 else '距離')
    passed = value and test_limit(second.limit(), False, draw(raw))[1]
    q = second.decide(value, passed, s10, s11)
    late = None
    if not ready:
        # If 1011 is now the next reply, do not use receive's PRE-21 pair.
        late = receive((q.group, pair[1]), p.change.new[1], p.answer.value, point, p.point, b).new is None
    return Gate(batch.deliver, ready, pair, value, point, goal, d, '呼叫' if q.site else '不呼', q, late)


def gates(cases, live, record):
    rows = table('先前例', '人', '取完 1011', '收到 21 時組:號', '角色', '+1748', '距框', '結果')
    for r in cases.values():
        step = r.case.press + 1
        for k, s10, s11, raw in product(PEOPLE, range(2), range(2), (0, 32767)):
            g = again(r, k, live[step].before, s10, s11, raw)
            q = g.choice
            if raw and not (q and g.value):
                continue  # no 4CBF20 here
            record(
                'board-again',
                r.case.label,
                k,
                s10,
                s11,
                raw if q and g.value else None,
                step,
                csv(g.deliver),
                int(g.ready),
                code(g.pair),
                g.value,
                DT,
                r.players[k].press.actor.role,
                live[step].before.state,
                fmt(g.point),
                fmt(g.goal),
                number(g.gap),
                g.reason,
                q.group if q else g.pair[0],
                0 if q else DT,
                q.ret if q else None,
                hx(q.site if q else None),
                q.dunk if q else None,
                q.value if q else None,
                int(g.skipped) if g.skipped is not None else None,
            )
            if (s10, s11, raw) == (1, 1, 0) and r.case.label in ('2先', '7先', '不換側', '未退', '晚一步'):
                result = g.reason if not q else f'交灌 {q.dunk}、值 {q.value}'
                rows.append(
                    row(
                        r.case.label,
                        k,
                        '是' if g.ready else '否',
                        code(g.pair),
                        r.players[k].press.actor.role,
                        g.value,
                        number(g.gap),
                        result,
                    )
                )
    return rows


def verify(c):
    instructions(
        c,
        {
            0xA16869: 'call eax',
            0xA1689F: 'call eax',
            0xA19FA7: 'call eax',
            0x4D723C: 'call 0x4d1da0',
            0x4D1E2D: 'cmp dword ptr [eax + 0x5dc], 0x10',
            0x4D1E70: 'je 0x4d1e76',
            0x4D1E7C: 'call 0x4c7230',
            0x4C7289: 'fld dword ptr [edx + 0x738]',
            0x4C732F: 'call 0x511a80',
            0x4C7339: 'fstp dword ptr [ecx + 0x738]',
            0x511AAB: 'mov dword ptr [eax + 0x5dc], 0x12',
            0x511ABF: 'cmp dword ptr [ecx + 0x6d4], 0',
            0x511AF6: 'call 0x534cf0',
            0x511B64: 'call 0x5de030',
            0x511D74: 'call 0x512960',
            0x511E17: 'call 0x512960',
            0x511E5D: 'call 0x512960',
            0x50F5C3: 'cmp dword ptr [eax + 0x5dc], 0x12',
            0x485273: 'call 0xb40ec0',
            0x4856BB: 'call 0x513380',
            0x512EE5: 'call 0x4c8f20',
            0x51307C: 'call 0x4c8f20',
            0x513186: 'call 0x553d10',
            0x5131FE: 'call 0x553d10',
            0x51329E: 'call eax',
            0xA18C42: 'call 0x512230',
            0xA18C47: 'jmp 0xa19cd1',
            0x5127BE: 'call 0x5de030',
            0x512947: 'call 0x49ddc0',
            0x49DED7: 'call 0x5542e0',
            0x49DF20: 'call eax',
            0x49DF2F: 'call 0x5493e0',
        },
    )
    instructions(
        c,
        {
            0x50EBCC: 'add edx, 0x64c',
            0x50EBD5: 'mov dword ptr [edx], eax',
            0x511BFB: 'add edx, 0x598',
            0x511C04: 'mov dword ptr [edx], eax',
            0x511C09: 'mov dword ptr [edx + 4], ecx',
            0x511C0F: 'mov dword ptr [edx + 8], eax',
            0x51277E: 'add eax, 0x598',
        },
    )
    witnesses(
        c,
        {
            195240: '&& *(float *)(this + 1848) < 0.20000000298023224',
            195253: 'sub_511A80(this, v2, v2);',
            195254: '*(float *)(this + 1848) = 0.0;',
            225396: 'if ( *(_DWORD *)(a1 + 1500) != 18 )',
            226460: '*(_DWORD *)(a1 + 1500) = 18;',
            226467: 'sub_512960(a1, result, 0, v18, 0);',
            226481: 'v6 = v17 + *(double *)(*(_DWORD *)(a1 + 1488) + 1312) + v15;',
            226498: '*(_DWORD *)(a1 + 1432) = v11;',
            226517: 'sub_511E80(v4, *(float *)(a1 + 1228), *(float *)(*(_DWORD *)(a1 + 1256) + 332));',
            226522: 'if ( sub_4CBF20(v16, 1) == 0 )',
            226535: 'sub_512960(a1, result, 0, v18, 1);',
            226555: 'sub_512960(a1, result, 1, v18, 1);',
            227108: '*(_DWORD *)(*(_DWORD *)(a1 + 1488) + 1360),',
            227109: '*(_DWORD *)(*(_DWORD *)(a1 + 1488) + 1364),',
            227110: '*(_DWORD *)(*(_DWORD *)(a1 + 1488) + 1368));',
            242920: '(*(void (__thiscall **)(_DWORD *, float *))(*this + 80))(this, v355);',
            242921: '(*(void (__thiscall **)(_DWORD *))(*this + 128))(this);',
        },
    )


def lookaheads(record, label, r, live, old, q16, scale, gate, change):
    """512230 still sees the original B1304. 49DDC0 has not yet replaced it."""
    p = r.players[2]
    for i, (pc, store, field, xyz) in enumerate(
        (
            (0x50E260, 0x50EBD5, 'C1612', p.press.proposal.target),
            (0x511A80, 0x511C04 if gate.value else None, 'C1432', None),
            (0x512230, 0x5127BE if change.value else None, 'C1432', change.target),
        )
    ):
        step = r.case.press + i
        b = live[step].before
        a = forecast(old, b.clock, q16, True) if store else None
        if i == 1 and a:
            xyz = a.result.point
        if not i:
            require(
                a == p.press.decision.probe and (not gate.value or scale.point == (xyz[0], 0, xyz[2])),
                '16 input',
            )
        require((a.result.point if a else None) == xyz, 'C target from old solution')
        record(
            'board-looks',
            label,
            step,
            hx(pc),
            '13:fail:0',
            number(b.clock),
            number(q16 if a else None),
            number(a.time if a else None),
            show(a.result.point if a else None),
            hx(store),
            field if store else None,
            show(xyz),
        )


def continue_play(record, label, start, ticks, change, item, b, host):
    timing = times(ticks)
    frames = tuple(replay(ticks, DT, item.duration, fourth=change.value, elapsed=b.clock))
    received = score.Host(state=host.flag)  # phase 1, score 8:7, G>0, pending clear
    result = None
    for f in frames:
        mid, after = f.mid.ball, f.end.ball
        if f.expired:
            result = decide(
                change.triple[0],
                TOKEN,
                points=change.wrote,
                owner=mid.key == 2,
                in18=mid.state if f.group == 18 else None,
            )
            require(result.site and mid.pending == (2,), 'local verdict')
            received = score.award(received, result.points, TOKEN).after
        record(
            'board-continuation',
            label,
            start + f.step - 1,
            f.step,
            csv(f.atoms),
            hx(f.award),
            int(f.shot),
            int(f.clock.active),
            number(f.probe),
            number(f.clock.elapsed),
            f.end.roles[1],
            f.entry,
            mid.state,
            csv(mid.pending),
            after.state,
            after.backup,
            number(f.ball.total),
            number(f.ball.loose),
            after.key,
            after.prev,
            int(f.expired),
            hx(result.site if result else None),
            result.points if result else None,
        )
    require(bool(result) == bool(change.value), 'only a retained 18 launches')
    capture = release = expiry = pts = None
    shot = frames[timing.shoot - 1].end.ball
    if result:
        capture = start + timing.capture - 1
        release = start + timing.shoot - 1
        expiry = start + frames[-1].step - 1
        pts = result.points
    return capture, release, shot.state, shot.backup, expiry, pts, ':'.join(map(str, received.totals))


def chains(cases, live, grid, pool, tracks, shots, board_clips, record):
    old = lookup(pool, 13, 0, 0)
    q16 = query(board_clips, 'M')
    rows = table(
        '例',
        '1011 取列',
        '灌抽／投抽',
        '號',
        '提→回',
        '三欄',
        'BallIn 授',
        '離手',
        '離手步末',
        '到期',
        'b2',
        'H 比分',
    )
    for label, name, raw, shot in (
        ('補中', '不換側', 32767, 0),
        ('補失', '不換側', 32767, 32767),
        ('灌中', '不換側', 0, 0),
        ('灌失', '不換側', 0, 32767),
        ('節點零', '未退', None, 0),
        ('搶先改組', '晚一步', None, 0),
    ):
        r = cases[name]
        p = r.players[2]
        step = r.case.press + 1
        before = live[step].before
        g = again(r, 2, before, True, True, raw)
        u = g.choice
        require(g.goal == NEGATIVE and u and u.site and not r.case.short, 'call on negative end')
        require(
            (g.skipped if not g.ready else not r.players[7].change.value) and r.winner != 7, 'no award for 7'
        )
        n = finish.choose(u.dunk, 1, height=before.point[1], distance=g.gap, s11=True, value=u.value).no
        c16 = board_clips[16, p.press.proposal.no, p.tag][0]
        scale = shape(
            p.press.proposal.no, g.value, g.point, p.change.target, tracks[c16.source, c16.index].sample
        )
        yaw = turn(g.point, g.goal)[1]
        first, last = board_clips[18, n, p.tag][0], board_clips[18, n, p.tag][-1]
        origin = world(g.point, yaw, scale.scale, shots[first.source, first.index].origin.xyz)
        point, cell = aim(grid, n, g.goal, origin)
        inp = finish.attempt(n)
        value = TOKEN if compare(limits(inp.score).effective, False, shot) else 0
        item = pick(pool, cell.index, value, 0)
        triple = value, cell.index, item.index
        q = query_time(first.event_time('ShootOut'))
        host = process(r.host, 2, u.value, q, item.duration)
        b = live[step + 1].before
        require(not event(u.group, 'TipIn', g.value).award, 'no delayed 16 award once in 18')
        change = reply.apply(
            triple, triple, host.reply, distance(r.goal, g.point), old, b.clock, q16, mirror=r.goal[0] < 0
        )
        require(
            reply.find(pool, change.triple) == item and not change.award and not item.air, 'new 18 solution'
        )
        lookaheads(record, label, r, live, old, q16, scale, g, change)
        ticks = sweep(last, True, DT)[1]
        result = continue_play(record, label, step + 1, ticks, change, item, b, host.after)
        record(
            'board-chain',
            label,
            name,
            raw,
            shot,
            step,
            n,
            u.value,
            fmt(g.goal),
            yaw,
            fmt(scale.scale),
            fmt(origin),
            inp.source,
            fmt(point),
            cell.index,
            item.index,
            number(q),
            value,
            host.cause,
            host.reply,
            number(host.write),
            host.after.h140,
            host.after.h136,
            host.after.flag,
            fmt(r.goal),
            change.wrote,
            number(item.duration),
            *result,
        )
        capture, out, state, backup, end, pts, total = result
        rows.append(
            row(
                label,
                r.case.begin,
                f'{raw if raw is not None else "—"}／{shot}',
                n,
                f'{u.value}→{host.reply}',
                csv(triple),
                capture or '—',
                out or '—',
                f'{state}/{backup}' if out else '—',
                end or '—',
                pts if pts is not None else '—',
                total,
            )
        )
    return rows


def report(c, sc, example, live, pool, tracks, shots, board_clips, record, check):
    verify(c)
    grid, _ = manifest(sc.game_config[SET])
    rows = gates(example, live, record)
    results = chains(example, live, grid, pool, tracks, shots, board_clips, record)
    document(
        'chain',
        '再按一次：第 19 步先處理 21，來得及趕在 TipIn 前嗎？',
        [
            [
                '## 提案已寫組 16，不用等到播 16',
                '',
                '跟[兩人都提的例子](board-example.md)分岔。第 18 步兩人各自按 D，這裡改成**其中一人**第 19 步放開再按，另一人只放開。每列各算。當次第一批沒有 21；下一步 −20、−13、−20、**21**。`A16869` 先取已入列的動作，再處理 21，最後才到本次 `485273`。',
                '* 第 18 步本機量距前預寫 16，`48568D` 當步就加了 .125。原 +1848=0，沒有中途清秒。第 19 步判斷時仍為 **.125**，不是 0 或 .25。更新 C.v62 前沒有 16 的 TipIn 可授球。+1748 初值給 0，取列則讀新值。',
                '* 以下 P+682／683 開，h=180，J=R=50，若有抽灌則給偶、r=0。距離是兩點的幾何量，不代表一定有呼叫量距；角色 3 在前就退出。`board-again` 逐例、逐人、另開關兩技能，未抽者不列抽值。',
                *rows,
            ],
            [
                '## 只接 2 本機的六個分支',
                '',
                '前四例取「不換側」：**另給**收到 1011 時 L+840 非零，所以 `A17310` 退出，L+356 與管理器留負側。仍是 2 先、7 回 0。別套到一般換側的 2 身上。後兩例一個 H+116 未退、一個兩筆回覆至第 20 步前才有。',
                '* S10、S11 開，P+332、364、731、767、6A9C、6AA8、69A0、6AF4 都清。兩次比較給偶，查解餘數零。C 的平移 X=−9.25、Y=Z=0，+28 給 16384；向量與 [16 的縮放](board-shape.md) 已備妥，未播給單位，**不是**先套 18 的回播縮放。',
                '* 第 19 步先改 18，`485273` 仍推先前的段（已取 1011 就推 16），給這次沒有 TipIn 或其他改組。第 20 步前 1016 已交，若 1011 也在這一步取，排在它前面。給 v78 新段單槽、有過渡。第 20 步首推 [18](board-release.md)，不再推 16；即便獨立拿舊 TipIn 問現組 18，結果也不授球。',
                '* `board-chain` 的 after1272／76 是 **ShootOut 通知步**的球後兩欄；下表只有真的離手才寫。到期例本機 2、C+2024 清、+1395=1，B+1376 與 H+104 同為 10000。假定 [6702](jumper-score.md) 交達、Host 階段 1、時間仍正、無加項，從 8:7 起。',
                *results,
            ],
            [
                '## 第一次預測過，後來兩個點已經太低',
                '',
                '`board-looks`：前四例 18、19、20 步各問 **16:1 TipIn**，B+1312 分別 .625、.75、.875，Y 分別 1.8137469、1.0601835、.15349674。只有第一個點拿去過 1.8 的門。第 20 步 `5127BE` 還是舊解 `13:fail:0`，`49DED7` 才拿到新的。',
                '* 兩個值 0 都沒有後兩次寫點。**節點零**：1011 被擋，+1748=0，1016 也遇到節點零。**搶先改組**：還沒取 1011 就以 +1748=0 走 511E5D；Host 先前保留了 2 的 1011，1016 走原零。收 1011 時先改正側（`apply356`），但取列時已是 18，`50F5C3` 跳過。回 1016 的第四值為零，不用改側後的遠距寫三分。',
                '* `board-continuation` 從第 20 步追到到期或只播片尾。給第四值 1 的 9 號，兩鍵同一步，球後沒有一次留下 3；13 號在離手這一步就到期。這是欄位與計時例，不是量到的延遲，不推算換解後的世界位置。',
            ],
        ],
        check,
    )
