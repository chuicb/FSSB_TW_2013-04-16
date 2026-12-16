"""Deliver 1011, then wait for the *actual* 16 clip. Stop at TipIn; no implicit rebound on arrival."""

from itertools import product
from typing import NamedTuple

from board_apply import Change, receive
from board_relay import NEGATIVE, shift, vectors
from board_shape import shape
from board_touch import MISSED, Touch, event, stages, timing
from client import instructions, require, row, single, table
from creation_ui import csv, witnesses
from jumper_ball import DT, Clocks, advance
from jumper_curve import show
from origins import checked_sample
from passing_probe import CHAR, hx, slots
from retry_claim import MATCHES, winner
from retry_probe import document, text
from steal_event import State
from steal_probe import distance, number
from step_probe import reals
from step_spatial import fmt

TABLES = {
    'retry-return': 'round key local list shiftVA write356 L356 firstPush old current Q12 Q36 write1612 resetNext clear1340 J20 gapOnReply ask41 clip keyframe C1432 scale tip awardVA',
    'retry-award': 'round step firstPush tip winner C2atTip B1212 roles midKey midPrev mid1272 mid1276 pending B1284 B1288 B1272 B1276 B1280 B1312 B1320',
    'retry-stages': 'round step key C1748 siteVA stage roles B1284 B1288 B1272 B1276 pending B1280 B1312 B1320',
    'retry-delay': 'round key list no lag previous short press firstPush tip end2 beforeTail Q36 scale atTip diffY contactsBefore awardVA B1284 B1288 B1272 B1276',
}


class Delivery(NamedTuple):
    key: int
    start: int
    tip: int
    shift: int | None
    write: bool
    goal: tuple
    q36: tuple | None
    change: Change
    action: Touch


def deliver(y, b, clip, *, local=True, active=False, lag=0, short=False, previous=True, goal=NEGATIVE):
    """b: read before the first push, not before D. One side's view of one reply."""
    t = y.attempt
    require(lag >= 0 and b.state == 2 and t.result.wrote16, 'uninterrupted loose-ball attempt')
    start = t.at.step + 1 + lag
    site, write, goal = shift(y.key, y.reply.value, before=goal)
    p = t.message
    a, z = vectors(t.actor.point, p.target, short)
    old = (16, t.at.pair[1]) if local else t.at.pair
    change = receive(old, p.no, y.reply.value, a, z, b, active=active, local=local, flag1340=1)
    require(change.new == (16, p.no), 'ordinary receipt')
    tip, _ = timing(clip, previous, DT)
    touch = event(change.new[0], 'TipIn', change.value)
    return Delivery(y.key, start, start + tip - 1, site, write, goal, z, change, touch)


class Award(NamedTuple):
    view: Delivery
    point: tuple
    before: Clocks
    steps: tuple[tuple[str, State], ...]
    after: Clocks

    @property
    def mid(self):
        return self.steps[-2][1]

    @property
    def final(self):
        return self.steps[-1][1].ball


def award(v, group):
    """One potentially successful 16. If none, the other TipIn is also inert."""
    require(v.tip in group and v.tip >= v.start, 'TipIn in trace')
    pre = group[v.tip - 1]
    b = pre.ball
    require((b.state, b.backup) == (2, 3) and b.clock == pre.after.loose, 'pre-tip flight')
    seq = tuple(stages(MISSED, v.key, v.action))
    clock = advance(pre.after, DT, v.action.queue)
    r = Award(v, b.point, pre.after, seq, clock)
    require(clock.state == r.final.state and (v.action.award or clock == group[v.tip].after), 'ball at grant')
    return r


def pair_at(x, views, j):
    return next((v.change.new for v in views if v.key == 2 and v.start <= j), x.time.actor(j))


def verify(c):
    slots(c, CHAR, {11: 0xB40680, 20: 0x47D770, 78: 0x534ED0})
    instructions(
        c,
        {
            0x4F4987: 'mov byte ptr [edx + 0x53c], 1',
            0x50E545: 'mov dword ptr [ecx + 0x5dc], 0x10',
            0x50EE8B: 'mov byte ptr [ecx + 0x53c], 0',
            0x50F452: 'call eax',
            0x485512: 'mov ecx, dword ptr [eax + 0x5dc]',
            0x48568D: 'call 0x50f930',
            0x50F982: 'call 0xb3ae20',
            0x50F991: 'add ecx, 0x4bc',
            0x50F9CC: 'fstp dword ptr [eax + 0x738]',
            0xA25D0C: 'call 0xa1e4e0',
            0xA25D17: 'cmp dword ptr [edx + 0x458], 0',
            0xA25D38: 'call 0xa17310',
            0xA25D53: 'call 0x549600',
            0xA17CE6: 'cmp dword ptr [eax + 0x2c], 0',
            0xA17D08: 'call 0x5494f0',
            0xA17D31: 'call 0x57b2b0',
            0xA17D3C: 'cmp dword ptr [ebp - 0x2050], 0',
            0xA18A50: 'call 0x50f470',
            0xA19CDA: 'call 0x549550',
            0xA19CE6: 'jmp 0xa17cde',
            0xA16869: 'call eax',
            0xA16A70: 'call eax',
            0x485273: 'call 0xb40ec0',
            0x50F4BA: 'cmp dword ptr [edx + 0x4fc], 1',
            0x50F4CF: 'cmp dword ptr [ecx + 0x4f8], 2',
            0x50F4FB: 'movzx ecx, byte ptr [eax + 0x542]',
            0x50F512: 'movzx ecx, byte ptr [eax + 0x544]',
            0x50F540: 'mov byte ptr [eax + 0x53c], 0',
            0x50F5C3: 'cmp dword ptr [eax + 0x5dc], 0x12',
            0x50F5D0: 'cmp dword ptr [ebp + 0x10], 0',
            0x50F6AF: 'mov dword ptr [edx + 0x6d4], eax',
            0x50F6EE: 'mov dword ptr [ecx + 0x5dc], edx',
            0x50F709: 'add edx, 0x64c',
            0x50F72A: 'call 0x52d1a0',
            0x50F7AE: 'mov dword ptr [ecx + 0x6d4], 0',
            0x50F7F1: 'mov dword ptr [edx + 0x5dc], eax',
            0x50F80C: 'add eax, 0x4bc',
            0x50F853: 'call 0x5813c0',
            0x50F86F: 'movzx edx, byte ptr [ecx + 0x53c]',
            0x50F8D8: 'call 0x53a560',
            0x50F8DD: 'fstp dword ptr [ebp - 0x201c]',
            0x50F8E9: 'fcomp qword ptr [0x111e350]',
            0x50F8F6: 'push 0x29',
            0x50F8FF: 'call 0x438e30',
            0x50F90C: 'call 0x49dbc0',
        },
    )
    instructions(
        c,
        {
            0x49DC4D: 'mov ecx, dword ptr [eax + 0x6d4]',
            0x49DC53: 'mov dword ptr [ebp - 0x38], ecx',
            0x49DC59: 'fld dword ptr [0x1079ee4]',
            0x49DC8B: 'call eax',
            0x49DC9A: 'call 0x5493e0',
            0x538E31: 'cmp dword ptr [edx + 0x6d4], 0',
            0x538F1A: 'call 0xb3b080',
            0x538FE0: 'call 0xb3b080',
            0x53907F: 'call 0x53a560',
            0x539084: 'fstp dword ptr [ebp - 0x3f0]',
            0x5391A2: 'call eax',
            0x53921F: 'call edx',
            0x539277: 'cmp dword ptr [eax + 0x6d4], 0',
            0x539361: 'call 0xb3b080',
            0x539427: 'call 0xb3b080',
            0x5394C5: 'call 0x53a560',
            0x5394CA: 'fstp dword ptr [ebp - 0x428]',
            0x5395E8: 'call edx',
            0x539665: 'call eax',
            0x52FB62: 'cmp dword ptr [edx + 0x5dc], 0x10',
            0x52FB75: 'cmp dword ptr [eax + 0x6d4], 0',
            0x52FB7C: 'je 0x52fdd6',
            0x52FB8E: 'mov byte ptr [edx + 0x53a], 0',
            0x52FBA1: 'mov byte ptr [ecx + 0x53b], 0',
            0x52FBB4: 'mov byte ptr [eax + 0x53d], 0',
            0x52FBC7: 'mov byte ptr [edx + 0x541], 0',
            0x52FBDA: 'mov byte ptr [ecx + 0x542], 0',
            0x52FBED: 'mov byte ptr [eax + 0x543], 0',
            0x52FDD1: 'call 0x4d6650',
            0x4D68FC: 'call 0x53a4a0',
            0x4D6934: 'movzx edx, byte ptr [ecx + 0x543]',
            0x4D69C6: 'call 0x53a4a0',
            0x4D69D8: 'call 0x52d1a0',
            0x4D69EA: 'call 0x53a4a0',
            0x4D69FC: 'call 0x52d1a0',
            0x52D1AD: 'mov dword ptr [eax + 0x5f4], ecx',
            0x52D1B9: 'mov byte ptr [edx + 0x5f8], al',
            0x4D6A21: 'push 1',
            0x4D6A2F: 'call 0x480650',
            0x4D6A40: 'cmp dword ptr [ecx + 0x80], 9',
            0x4D6A67: 'mov dword ptr [edx + 0x508], eax',
            0x4D6A7E: 'mov dword ptr [edx + 0x504], ecx',
            0x4D6A90: 'mov byte ptr [eax + 0x53f], 0',
            0xA16EEA: 'call eax',
            0x480BC5: 'call 0x4806a0',
            0x4806AC: 'fstp qword ptr [eax + 0x520]',
            0x4806C9: 'mov dword ptr [edx + 0x4fc], ecx',
            0x4806D2: 'mov dword ptr [edx + 0x4f8], 1',
            0x480C7F: 'fadd qword ptr [eax + 0x528]',
            0x480C8B: 'fstp qword ptr [ecx + 0x528]',
            0x480C91: 'jmp 0x480fdc',
        },
    )
    reals(c, {0x50F8E9: 2, 0x49DC59: 0.1})
    witnesses(
        c,
        {
            214701: '*(_BYTE *)(*(_DWORD *)(*(_DWORD *)(v18 + 40) + 1488) + 1340) = 1;',
            225189: '*(_BYTE *)(*((_DWORD *)this + 372) + 1340) = 0;',
            225380: '&& *(_BYTE *)(*(_DWORD *)(a1 + 1488) + 1338) == 0',
            225384: '*(_BYTE *)(*(_DWORD *)(a1 + 1488) + 1340) = 0;',
            225396: 'if ( *(_DWORD *)(a1 + 1500) != 18 )',
            225398: 'if ( a5 != 0 )',
            225414: '*(_DWORD *)(a1 + 1748) = a5;',
            225419: '*(_DWORD *)(a1 + 1612) = a9;',
            225422: 'sub_52D1A0(a1, 0, 0);',
            225431: '*(_DWORD *)(a1 + 1748) = 0;',
            225434: '*(_DWORD *)(a1 + 1500) = a3;',
            225441: '&& *(_BYTE *)(*(_DWORD *)(a1 + 1488) + 1340) != 0 )',
            225446: 'if ( v19 < 2.0 )',
            225449: 'sub_438E30(v15, 41);',
            225453: 'return sub_49DBC0((_DWORD **)a1, 0);',
            225472: '*(this + 303) = v6[0];',
            225476: '*(this + 462) = *(this + 462) + a2;',
            239948: 'else if ( *(_DWORD *)(a1 + 1500) == 16 && *(_DWORD *)(a1 + 1748) != 0 )',
            239955: '*(_BYTE *)(*(_DWORD *)(a1 + 1488) + 1347) = 0;',
            239982: 'sub_4D6650(a1, *(_DWORD **)(a1 + 1256));',
            202012: 'sub_53A4A0((_DWORD *)Src[10], 1);',
            202016: 'if ( *(_BYTE *)(*(_DWORD *)(this + 1488) + 1347) == 0 )',
            202026: 'sub_53A4A0((_DWORD *)i[10], 2);',
            202028: 'sub_53A4A0((_DWORD *)i[10], 3);',
            202029: 'sub_52D1A0(i[10], 0, 0);',
            202035: 'sub_480650(*(int **)(this + 1488), 1);',
            202038: ' 1488) + 1288) = *(_DWORD *)(*(_DWORD *)(this + 1488) + 1284);',
            202039: '*(_DWORD *)(*(_DWORD *)(this + 1488) + 1284) = *Src;',
            202042: '*(_BYTE *)(result + 1343) = 0;',
            163672: '*(double *)(this + 1312) = 0.0;',
            163674: '*(_DWORD *)(this + 1276) = *(_DWORD *)(this + 1272);',
            163675: '*(_DWORD *)(this + 1272) = 1;',
            163679: '*(_BYTE *)(this + 1345) = 0;',
            163823: 'sub_4806A0(this);',
            163851: '*(double *)(this + 1320) = a2 + *(double *)(this + 1320);',
        },
    )


def delayed(m, y, x, group, clip, sample, record, heights):
    """Same retained reply. Change delivery and playback only; no later switch to 17/18."""
    tag = m.tag(y.key)
    for lag, prev, short in product(range(7), range(2), range(2)):
        step = m.step + lag
        if step >= max(group):
            continue
        v = deliver(y, group[step].ball, clip, lag=lag, short=short, previous=prev)
        if v.tip > max(group):
            continue
        a = award(v, group)
        z = v.change
        s = shape(z.new[1], z.value, z.point, z.target, sample)
        n = sum(len(g.contacts) for j, g in group.items() if j < v.tip)
        dy = single(z.target[1] - a.point[1])
        record(
            'retry-delay',
            m.label,
            y.key,
            tag,
            z.new[1],
            lag,
            prev,
            short,
            m.step,
            v.start,
            v.tip,
            x.time.end,
            int(v.tip < x.time.end),
            show(z.target),
            fmt(s.scale),
            fmt(a.point),
            number(dy),
            n,
            hx(v.action.award),
            *a.final[:4],
        )
        if m.label == '七獨取' and not short and (prev and lag in (0, 1, 2, 5, 6) or not prev and lag == 0):
            heights.append(
                row(
                    lag,
                    prev,
                    v.start,
                    v.tip,
                    int(v.tip < x.time.end),
                    number(z.target[1]),
                    number(a.point[1]),
                    n,
                    hx(v.action.award),
                )
            )


def report(c, data, flights, claims, clips, tracks, record, check):
    verify(c)
    end = table('試驗', '按', '首推', 'TipIn', '2 的當前', '授予', '逐員內鍵', '待排', '球後主／備', '1312')
    returns = table('試驗', '人', '回', '本機前組', '新組', 'Q 第二點', '縮放 X,Y,Z', '另給提示物件時的參數')
    heights = table('晚', '過渡', '首推', 'TipIn', '早於 2 尾', '目標 Y', '當時 Y', '已接地', '授球')
    for m in MATCHES:
        group = flights[m.case]
        x = data[m.case]
        lines = claims[m.label]
        goal = NEGATIVE
        views = []
        for y in lines:
            k = y.key
            tag = m.tag(k)
            p = y.attempt.message
            q = clips[16, p.no, tag]
            clip = q[-1]
            sample = checked_sample(q[0], tracks[q[0].source, q[0].index], 'TipIn')
            b = group[m.step].ball
            for local in (0, 1):
                v = deliver(y, b, clip, local=local, goal=goal)
                z = v.change
                s = shape(p.no, z.value, z.point, z.target, sample)
                # Main receipt has no extra object. Test the optional call separately.
                extra = deliver(y, b, clip, local=local, goal=goal, active=True).change.ask41
                require(not (z.clear or z.ask41 or p.test), 'ordinary B1340=1, no retest')
                record(
                    'retry-return',
                    m.label,
                    k,
                    local,
                    tag,
                    hx(v.shift),
                    int(v.write),
                    fmt(v.goal),
                    v.start,
                    text(z.old),
                    text(z.new),
                    fmt(z.point),
                    show(v.q36),
                    show(z.target),
                    int(z.reset),
                    int(z.clear),
                    z.value,
                    number(distance(z.point, b.point)),
                    int(extra),
                    clip.key,
                    sample.key if z.value else None,
                    show(s.point),
                    fmt(s.scale),
                    v.tip,
                    hx(v.action.award),
                )
            goal = v.goal
            views.append(v)
            if m.label in ('七先', '七獨取', '八訪', '先太高'):
                returns.append(
                    row(
                        m.label,
                        k,
                        z.value,
                        text(z.old),
                        text(z.new),
                        show(v.q36) or '未知',
                        fmt(s.scale),
                        '41' if extra else '—',
                    )
                )
            if v.action.award:
                delayed(m, y, x, group, clip, sample, record, heights)
        require(len({v.tip for v in views}) == 1, 'simultaneous TipIn on these clips')
        kept = winner(lines)
        v = next((a for a in views if a.action.award), views[0])
        a = award(v, group)
        require((v.key if v.action.award else None) == kept, 'grant from current 1748')
        for label, s in a.steps:
            clk = a.after if label == '球後' else a.before
            record(
                'retry-stages',
                m.label,
                v.tip,
                v.key,
                v.change.value,
                hx(v.action.award),
                label,
                csv(s.roles),
                *s.ball[:4],
                csv(s.ball.pending),
                *clk[1:],
            )
        mid = a.mid.ball
        after = a.final
        pair = text(pair_at(x, views, v.tip))
        record(
            'retry-award',
            m.label,
            m.step,
            v.start,
            v.tip,
            kept,
            pair,
            fmt(a.point),
            csv(a.mid.roles),
            *mid[:4],
            csv(mid.pending),
            *after[:4],
            *a.after[1:],
        )
        if m.label in (
            '二先',
            '七先',
            '八訪',
            '跨訪',
            '未報到',
            '先太高',
            '七獨取',
            '七未清',
            '同尾二',
            '同尾七',
            '角退',
            '十三七先',
        ):
            end.append(
                row(
                    m.label,
                    m.step,
                    v.start,
                    v.tip,
                    pair,
                    kept or '—',
                    f'{mid.key}/{mid.prev}',
                    csv(mid.pending) or '—',
                    f'{after.state}/{after.backup}',
                    number(a.after.loose),
                )
            )
    document(
        'award',
        '7 號可以在 2 號的改投播完前拿到球嗎？',
        [
            [
                '## 先交回覆，再推各自的槽',
                '',
                '沿用 [H 排序](retry-claim.md)，假設雙方都收到該試驗的全部回覆、順序一致、在按鍵後**下一步** `A16869` 前入列。`A25D38` 看非零先換框，取 L+840 零、隊 0 正、隊 1 負。v14 都找得到人。沒有新的 D、其他排程或改組。這是給定交付窗。',
                *returns,
                '',
                '* `50E545` 只預寫本機組 16，號仍是 19；`48568D` 當步就可取 ORIGIN。`A18A50 → 50F470` 回到角色才備組號、寫 +1748。`retry-return` 的 local=0 是另一端看到同一人，沒有預寫，前組是 **1:19**。假設各端清單與角色一致。',
                '* 回 0 仍播 16。提 1 被改 0 時 Q 第二點可以有值，**這次不抄**到 +1612。原提 0 且起值未給，空白不是三個零。回 1 的 [縮放](board-shape.md) 由實際號的 TipIn 鍵算，不是量球時固定問的 16:1。',
                '* `4F4987` 留下 **B+1340=1**，不是 +1337。給到這裡未被其他路清除；球 2 備 3，沒有[發送或接收重判](board-apply.md)。ask41 單獨改 `549CA0()+4` 有效，還要回 0、本機、到當時球的水平距離 <2，才見 `50F8FF → 438E30(41)`，不推提示內容。',
            ],
            [
                '## 第 16 步先拿，不必等第 17 步',
                '',
                '下表有過渡，實際各段都在首推的下一步交 `TipIn`。現／前鍵初 2/7，角色按 1,2,3,6,7,8 初 222333。主／備 2/3。`retry-stages` 列保留者，若全零列第一人的空通知。',
                *end,
                '',
                '* 「七獨取」：步 14 只有 7 試，15 套 `16:1`，16 進 `52FDD1 → 4D6650`。此時 2 的 `11:143` 尚未到尾。授予 7，角色改 333212；其他人的**預定**由 `52D1A0(0,0)` 清掉，這裡沒替 2 另寫現組。到這一步便停；不能把[獨立步 17](retry-reach.md)再接上搶一次。',
                '* 16 組非零旗才清 +1338/39/41/45/46/47。[授球](board-touch.md)時先改角色、排 1，階段非 9 才換鍵，主／備還是 2/3。`480BC5 → 4806A0` 清 +1312、備 2 寫 1，+1280 沒清，+1320 加 .125。回 0 的 `TipIn` 不授，原球照走。',
            ],
            [
                '## 只晚交回覆，按鍵和目標不變',
                '',
                '「七獨取」。晚指相對上表多過幾次完整 C 更新；過渡 0 代表舊槽不參與。當時 Y 和已接地次數都讀到 TipIn 當步 **B 更新前**，不是再判一次觸球。',
                *heights,
                '',
                '`retry-delay` 只對各試驗內 H 保留的那一人重算，短值列只換本次 1011 精度。要求到通知前仍是該段、旗未改、沒有其他人拿球。差值另取 f(Q 第二點的 Y−當時球高)。能否延到這麼晚仍不被打斷、站位與實際抵達順序，須另有紀錄。',
            ],
        ],
        check,
    )
