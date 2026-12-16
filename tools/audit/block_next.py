"""After 1008: B+1339 selects a point on Game; H+232 is a separate 1011 test on Host."""

from itertools import product
from typing import NamedTuple

import block_host
import board_host
from block_prior import text
from block_probe import document
from board_apply import receive
from board_gate import Path, entrance, poll
from board_input import Keys, cycle
from board_predict import Actor, Attempt, Read, attempt, query
from board_probe import TRY
from board_reach import Stats, reach
from board_relay import NEGATIVE, shift, vectors
from board_style import Proposal, propose
from board_touch import event, stages, timing
from client import instructions, require, row, table
from creation_ui import csv, witnesses
from jumper_ball import DT, advance
from jumper_curve import show
from jumper_pool import lookup
from opening_probe import census
from passing_probe import hx
from steal_event import State
from steal_probe import number

TABLES = {
    'block-next': 'case step pair end19 state backup B1280 B1312 B1360 B1339 B1212 pollVA tryVA Q t forecast status use chosen angle gap R Y no proposal why',
    'block-other': 'case step B1339 prior B1212 forecast use chosen angle gap no proposal why',
    'block-h232': 'fn pc line op what direct',
    'block-claim': 'case step flag682C visits H112 H116 H232 H100 H124 H188 N4 N296 no input reason reply new140 new188 new4 clock',
    'block-return': 'case step flag682C visits start turnVA write356 atApply pair C1748 C1612 clip tipStep ballAtTip grantVA roles B1284 B1288 B1339 B1272 B1276 B1280 B1312',
}

# Scope of the byte-operand survey is intentionally bounded. This is not an object alias analysis.
SITES = {
    0xA44F60: ('建構', (0x59B602,), ((0xA45124, 838363),)),
    0xA452F0: ('Host.v1', (), ((0xA45320, 838452),)),
    0xA4D450: ('1243', (0xA4C48E,), ((0xA4D73F, 841708),)),
    0xA4F950: ('1007', (0xA4C16E,), ((0xA5010A, 842627),)),
    0xA50180: (
        '1008',
        (0xA4C182,),
        (
            (0xA50354, 842706),
            (0xA50363, 842710),
            (0xA5048A, 842740),
            (0xA50499, 842744),
            (0xA5058D, 842775),
            (0xA50637, 842789),
            (0xA5065D, 842793),
        ),
    ),
    0xA512D0: ('1011', (0xA4C1FA,), ((0xA515DB, 843143),)),
    0xA51AC0: ('1018', (0xA4C236,), ((0xA51E9E, 843323),)),
    0xA52290: ('動態', (), ((0xA525BF, 843452),)),
    0xA58700: ('另備', (0x99EFE1,), ((0xA58727, 845768),)),
}


class Trial(NamedTuple):
    at: int
    b: Read
    actor: Actor
    pair: tuple
    gate: Path
    result: Attempt | None = None
    send: Proposal | None = None

    @property
    def why(self):
        if not self.result:
            return '未問'
        if not self.result.tests:
            return self.result.path
        return (
            csv(k for k, ok in zip(('角', '遠', '低', '高'), self.result.tests, strict=True) if not ok) or '過'
        )


def test(actor, b, pair, item, q):
    """Fresh D edge. Standing 1:19 or the current 19 after a push, no other interactions."""
    keys = cycle(Keys(), DT, '+').keys
    g = poll(entrance(b.state, actor.role, pair), pair, keys.first)
    if g.target is None:
        return g, None, None
    require(g.target == TRY and b.state == 2, '1011 input')
    d = attempt(actor, b, NEGATIVE, item, q)
    p = propose(actor, b, NEGATIVE, d.direction, d.flag, first=d.saved)
    return g, d, p


def trial(r, j, item, q, *, force=None):
    """Without force, 7 at 48541B following the current push. With force, a different standing player."""
    f = r.frame(j)
    prev = r.frame(j - 1)
    w = prev.after
    require(w.ball.state == 2 and w.wrote is not None, 'loose state on entry')
    b = Read(
        w.wrote, w.time.loose, backup=w.ball.backup, value=f.b1360, f1339=f.b1339 if force is None else force
    )
    a = Actor((-9.25, 0, 0), team=1, role=3, stats=Stats(40, 50))
    pair = f.pair if force is None else (1, 19)
    return Trial(j, b, a, pair, *test(a, b, pair, item, q))


def join(reply, visits):
    """Translate only the corresponding fields. H+112,108,132,136,140,148 start at zero here."""
    nodes = tuple((n.key, n.credit) for n in reply.nodes)
    h = board_host.Host(
        h116=reply.h116,
        h232=reply.h232,
        key=reply.key,
        nodes=nodes,
        flag=reply.flag,
        h100=reply.h100,
        h184=reply.hold,
    )
    for _ in range(visits):
        h = board_host.tick(h, DT)
    return h


def host(r, t, flag, visits):
    (m,) = r.messages
    answer = block_host.accept(block_host.Host(), 7, m.value, code=m.no, flag=flag)
    require(answer.value == m.answer.value and m.value == 1, 'same successful first reply')
    h = join(answer.after, visits)
    return answer.after, h, board_host.accept(h, 7, t.send.value)


def returned(r, t, reply, clips):
    """v14 on the step after D. Compare TipIn against the position *before* B.v23 on its step."""
    n = t.send.no
    site, write, goal = shift(7, reply.value)
    require(goal == NEGATIVE, 'same side')
    a, b = vectors(t.actor.point, t.send.target, r.case.short)
    current = r.frame(t.at).after
    read = t.b._replace(point=current.wrote, clock=current.time.loose)
    old = (16, t.pair[1]) if t.result.wrote16 else t.pair
    new = receive(old, n, reply.value, a, b, read)
    clip = clips[16, n, r.case.tag][-1]
    tip = t.at + timing(clip)[0]
    f = r.frame(tip - 1)
    require(f.after.ball.state == 2 and not f.writes, 'no intervening grant')
    v = event(new.new[0], 'TipIn', new.value)
    pre = State(f.after.ball, f.mid.roles, 0)
    *_, (_, s) = stages(pre, 7, v)
    time = advance(f.after.time, DT, v.queue)
    require(s.ball.state == time.state, '1011 ball')
    return (
        t.at + 1,
        hx(site),
        int(write),
        text(old),
        text(new.new),
        new.value,
        show(new.target),
        clip.key,
        tip,
        show(f.after.wrote),
        hx(v.award),
        csv(s.roles),
        s.ball.key,
        s.ball.prev,
        int(f.b1339 and 1339 not in v.clears),
        s.ball.state,
        s.ball.backup,
        time.total,
        time.loose,
    )


def verify(c, record):
    census(c, {fn: refs for fn, (_, refs, _) in SITES.items()})
    sites = [
        (fn, pc)
        for fn in sorted(c.line)
        if 0xA44F60 <= fn <= 0xA58700
        for pc, _, arg in c.asm(fn)
        if 'byte ptr' in arg and ' + 0xe8]' in arg
    ]
    require(
        sites == [(fn, pc) for fn, (_, _, pairs) in SITES.items() for pc, _ in pairs], 'bounded e8 operand scan'
    )
    for fn, (label, calls, pcs) in SITES.items():
        for pc, line in pcs:
            what = '讀' if fn == 0xA512D0 else '置' if fn == 0xA50180 else '清'
            record('block-h232', hx(fn), hx(pc), line, label, what, csv(map(hx, calls)))
    instructions(
        c,
        {
            0xA45124: 'mov byte ptr [ecx + 0xe8], 0',
            0xA45320: 'mov byte ptr [edx + 0xe8], 0',
            0xA4D73F: 'mov byte ptr [eax + 0xe8], 0',
            0xA5010A: 'mov byte ptr [eax + 0xe8], 0',
            0xA50354: 'mov byte ptr [eax + 0xe8], 1',
            0xA50363: 'mov byte ptr [ecx + 0xe8], 1',
            0xA5048A: 'mov byte ptr [edx + 0xe8], 1',
            0xA50499: 'mov byte ptr [eax + 0xe8], 1',
            0xA5058D: 'mov byte ptr [ecx + 0xe8], 1',
            0xA50605: 'cmp dword ptr [0x11b682c], 0',
            0xA50615: 'cmp ecx, 8',
            0xA50618: 'je 0xa5063e',
            0xA50621: 'cmp edx, 0x12',
            0xA50626: 'movzx eax, byte ptr [ebp - 0x4035]',
            0xA50637: 'mov byte ptr [ecx + 0xe8], 1',
            0xA50647: 'cmp edx, 0x12',
            0xA5064C: 'movzx eax, byte ptr [ebp - 0x4035]',
            0xA5065D: 'mov byte ptr [ecx + 0xe8], 1',
            0xA50673: 'mov byte ptr [edx + 0x64], 1',
            0xA50697: 'mov dword ptr [ecx + 0x7c], 1',
            0xA506BA: 'mov dword ptr [ecx + 0x128], 1',
            0xA50723: 'mov byte ptr [ecx + 0x74], 1',
            0xA51E9E: 'mov byte ptr [ecx + 0xe8], 0',
            0xA525BF: 'mov byte ptr [edx + 0xe8], 0',
            0xA58727: 'mov byte ptr [eax + 0xe8], 0',
        },
    )
    instructions(
        c,
        {
            0xA4A741: 'movzx edx, byte ptr [ecx + 0x74]',
            0xA4A767: 'fcomp qword ptr [0x111e330]',
            0xA4A772: 'jne 0xa4a789',
            0xA4A785: 'mov byte ptr [ecx + 0x74], 0',
            0xA51581: 'movzx ecx, byte ptr [eax + 0x74]',
            0xA51598: 'mov dword ptr [edx + 4], 0',
            0xA5159F: 'mov byte ptr [ebp - 0x11], 0',
            0xA515AE: 'cmp dword ptr [eax + 0x8c], 0',
            0xA515BD: 'cmp dword ptr [ecx + 0x88], 0',
            0xA515CC: 'cmp dword ptr [edx + 0x84], 0',
            0xA515DB: 'movzx ecx, byte ptr [eax + 0xe8]',
            0xA515E4: 'jne 0xa515f4',
            0xA515EC: 'movzx eax, byte ptr [edx + 0x6c]',
            0xA51603: 'mov dword ptr [ecx + 4], 0',
            0xA5160A: 'mov byte ptr [ebp - 0x11], 0',
            0xA51625: 'mov dword ptr [eax + 0x8c], 1',
            0xA5163E: 'mov dword ptr [ecx + 4], 1',
            0xA5164B: 'movzx eax, byte ptr [edx + 0x64]',
            0xA516B2: 'mov dword ptr [ecx + 0xbc], eax',
            0xA51756: 'je 0xa517a8',
            0xA51792: 'mov dword ptr [0x1188620], 0x18',
            0xA517BD: 'mov dword ptr [0x11b65c0], 1',
            0xA25D38: 'call 0xa17310',
            0xA18A50: 'call 0x50f470',
        },
    )
    instructions(
        c,
        {
            0x4E2FDB: 'mov byte ptr [ecx + 0x53b], 0',
            0x4FA135: 'je 0x4fbbfd',
            0x4FA13B: 'cmp dword ptr [0x11b68a8], 0',
            0x4FA15E: 'movzx ecx, byte ptr [ebp - 0x2d]',
            0x4FA162: 'cmp ecx, 8',
            0x4FA183: 'cmp dword ptr [0x11b68a8], 0',
            0x4FA198: 'mov byte ptr [eax + 0x53b], 1',
            0x50CF25: 'mov byte ptr [edx + 0x53b], 1',
            0x50CF3E: 'mov byte ptr [ecx + 0x53b], 1',
            0x50D1EF: 'mov byte ptr [ecx + 0x53b], 1',
            0x4CD3B0: 'call 0x4c71d0',
            0x4C71F5: 'call edx',
            0x4C721F: 'call 0x541b60',
            0x4C7227: 'call 0x50e260',
            0x50E3D6: 'movzx ecx, byte ptr [eax + 0x53b]',
            0x50E3DF: 'je 0x50e473',
            0x50E421: 'call 0x50ed10',
            0x50E468: 'call 0x50ed40',
            0x50E498: 'cmp dword ptr [edx + 0x550], 0',
            0x50E49F: 'jne 0x50e4cb',
            0x50E505: 'call 0x50ed70',
            0x50E545: 'mov dword ptr [ecx + 0x5dc], 0x10',
            0x50E753: 'call 0x534cf0',
            0x50E78D: 'call 0x5de810',
            0x50E7A8: 'fadd qword ptr [ecx + 0x520]',
            0x50E7AE: 'fadd dword ptr [ebp - 0x28]',
            0x50E7D3: 'call 0x5de030',
            0x50E7D8: 'mov byte ptr [ebp - 0x41], al',
            0x50E800: 'movzx edx, byte ptr [ecx + 0x53b]',
            0x50E809: 'jne 0x50e86a',
            0x50E81D: 'call 0x5ded00',
            0x50E835: 'cmp dword ptr [ecx + 0x4fc], 1',
            0x50E84A: 'cmp dword ptr [eax + 0x4f8], 2',
            0x50E85F: 'movzx eax, byte ptr [edx + 0x542]',
            0x50E88E: 'call eax',
            0x50E892: 'mov dword ptr [ebp - 0x3c], ecx',
            0x50E898: 'mov dword ptr [ebp - 0x38], edx',
            0x50E89E: 'mov dword ptr [ebp - 0x34], eax',
            0x50E8DE: 'call 0x53ba50',
            0x50E920: 'movzx edx, byte ptr [ebp - 0x41]',
            0x50E926: 'je 0x50e962',
            0x50EB12: 'call 0x53a560',
            0x50EB88: 'call 0x53df30',
            0x50EBCC: 'add edx, 0x64c',
            0x50EBE3: 'mov dword ptr [ebp - 0x14], 1',
            0x50EC98: 'call 0x50ed70',
            0x50EDEC: 'cmp dword ptr [0x11b698c], 1',
            0x50EE01: 'cmp dword ptr [eax + 0x4fc], 1',
            0x50F5C3: 'cmp dword ptr [eax + 0x5dc], 0x12',
            0x50F6AF: 'mov dword ptr [edx + 0x6d4], eax',
            0x50F7AE: 'mov dword ptr [ecx + 0x6d4], 0',
            0x50F90C: 'call 0x49dbc0',
            0x52FB75: 'cmp dword ptr [eax + 0x6d4], 0',
            0x52FBA1: 'mov byte ptr [ecx + 0x53b], 0',
            0x52FBB4: 'mov byte ptr [eax + 0x53d], 0',
            0x52FBC7: 'mov byte ptr [edx + 0x541], 0',
            0x52FDD1: 'call 0x4d6650',
        },
    )
    witnesses(
        c,
        {
            838363: '*((_BYTE *)this + 232) = 0;',
            838452: '*(_BYTE *)(this + 232) = 0;',
            841708: '*(_BYTE *)(this + 232) = 0;',
            842627: '*(_BYTE *)(this + 232) = 0;',
            842706: '*(_BYTE *)(this + 232) = 1;',
            842710: '*(_BYTE *)(this + 232) = 1;',
            842740: '*(_BYTE *)(this + 232) = 1;',
            842744: '*(_BYTE *)(this + 232) = 1;',
            842775: '*(_BYTE *)(this + 232) = 1;',
            842789: '*(_BYTE *)(this + 232) = 1;',
            842793: '*(_BYTE *)(this + 232) = 1;',
            843143: '|| *(_BYTE *)(this + 232) != 0',
            843323: '*(_BYTE *)(this + 232) = 0;',
            843452: '*(_BYTE *)(this + 232) = 0;',
            845768: '*(_BYTE *)(this + 232) = 0;',
            840509: 'if ( *(float *)(this + 112) > 1.0 )',
            840512: '*(_BYTE *)(this + 116) = 0;',
            843152: '*(_DWORD *)(this + 140) = 1;',
            843173: 'dword_1188620 = 24;',
            217185: '*(_BYTE *)(*(_DWORD *)(this + 1488) + 1339) = 1;',
            224426: '*(_BYTE *)(*(_DWORD *)(this + 1488) + 1339) = 1;',
            224899: 'if ( v36 != 0 || *(_BYTE *)(*(_DWORD *)(this + 1488) + 1339) != 0 )',
            224910: '|| *(_DWORD *)(*(_DWORD *)(this + 1488) + 1360) != 0',
            224977: 'v4 = sub_534CF0((int *)this, 16, 1u, *v19);',
            224984: 'v18 = v40 + *(double *)(*(_DWORD *)(this + 1488) + 1312) + v38;',
            224986: 'WORD *)(*(_DWORD *)(this + 1488) + 1304), v18, (float *)&v32);',
            224989: '&& (*(_BYTE *)(*(_DWORD *)(this + 1488) + 1339) != 0',
            224997: 'v32 = *v5;',
            225015: 'if ( v30 != 0 )',
            239948: 'else if ( *(_DWORD *)(a1 + 1500) == 16 && *(_DWORD *)(a1 + 1748) != 0 )',
            239951: '*(_BYTE *)(*(_DWORD *)(a1 + 1488) + 1339) = 0;',
            239952: '*(_BYTE *)(*(_DWORD *)(a1 + 1488) + 1341) = 0;',
            239953: '*(_BYTE *)(*(_DWORD *)(a1 + 1488) + 1345) = 0;',
        },
    )


def emit(t):
    d = t.result
    p = t.send
    return (
        d.source if d else '',
        show(d.point) if d else '',
        number(d.angle if d else None),
        number(d.gap if d else None),
        p.no if p else None,
        p.value if p else None,
        t.why,
    )


def report(c, example20, board_clips, record, check):
    verify(c, record)
    data, cases = example20
    item = lookup(data.pool, 13, True, 0)
    table1 = table(
        '例',
        '7 再按',
        'B+1339',
        'B+1312',
        '當下 Y',
        '預測 Y',
        '採用',
        '水平距離',
        '框角',
        '原因',
        '1011 號／值',
    )
    table2 = table('例', '步', '682C', '訪', 'H116／232', '提值', '回值／原因', 'TipIn 步', '鍵', '主／備')
    examples = ('封八', '封八關', '封八短', '封八F', '改九', '原九', '到期封', '先封', '隔步封', '初敗')
    for name in examples:
        r = cases[name]
        q = query(board_clips, r.case.tag)
        for j in range(r.jobs[0].step + 1, min(r.jobs[0].step + 13, len(r.turns) + 1)):
            t = trial(r, j, item, q)
            b = t.b
            d = t.result
            a = r.frame(j - 1).after
            k = d.probe if d else None
            e = emit(t)
            p = t.send
            lim = reach(t.actor.stats, b.f1339)
            record(
                'block-next',
                name,
                j,
                text(t.pair),
                int('AnimEnd' in r.frame(j).notices),
                b.state,
                b.backup,
                a.time.total,
                b.clock,
                b.value,
                int(b.f1339),
                show(b.point),
                hx(t.gate.poll),
                hx(t.gate.target),
                number(k.q if k else None),
                number(k.time if k else None),
                show(k.result.point) if k else '',
                int(k.result.ok) if k else None,
                *e[:4],
                number(lim.radius) if d else None,
                number(lim.height) if d else None,
                *e[4:],
            )
            for forced in (0, 1):
                x = trial(r, j, item, q, force=forced)
                z = x.result.probe
                record(
                    'block-other',
                    name,
                    j,
                    forced,
                    int(b.f1339),
                    show(b.point),
                    show(z.result.point) if z else '',
                    *emit(x),
                )
            if (
                (name == '封八' and j in range(10, 15))
                or (name in ('封八關', '改九', '初敗') and j == 13)
                or (name == '封八F' and j == 14)
            ):
                table1.append(
                    row(
                        name,
                        j,
                        int(b.f1339),
                        b.clock,
                        number(b.point[1]),
                        number(k.result.point[1]) if k else '—',
                        e[0] or '—',
                        e[3] or '—',
                        e[2] or '—',
                        t.why,
                        f'{p.no}/{p.value}' if p else '—',
                    )
                )
            if d and name in ('封八', '封八關', '封八短', '封八F', '改九', '原九') and j <= 16:
                for flag, visits in product((0, 1), (0, 8, 9)):
                    old, h, answer = host(r, t, flag, visits)
                    final = answer.after
                    record(
                        'block-claim',
                        name,
                        j,
                        flag,
                        visits,
                        h.h112,
                        h.h116,
                        h.h232,
                        h.h100,
                        old.h124,
                        h.key,
                        h.node(7),
                        old.node(7).mark,
                        p.no,
                        p.value,
                        answer.cause,
                        answer.value,
                        final.h140,
                        final.key,
                        final.node(7),
                        answer.clock,
                    )
                    vals = returned(r, t, answer, board_clips)
                    record('block-return', name, j, flag, visits, *vals)
                    if (name == '封八' and j == 13 and visits) or (
                        name in ('封八關', '改九', '封八F')
                        and j == (14 if name == '封八F' else 13)
                        and flag
                        and visits == 9
                    ):
                        table2.append(
                            row(
                                name,
                                j,
                                flag,
                                visits,
                                f'{h.h116}/{h.h232}',
                                p.value,
                                f'{answer.value}／{answer.cause}',
                                vals[8],
                                vals[12],
                                f'{vals[15]}/{vals[16]}',
                            )
                        )
    document(
        'next',
        '封完再搶：第 13 步，這次是 16:1',
        [
            [
                '## 7 還在 19 的時候問不到 20',
                '',
                '接[23 例](block-example.md)中的單按，7 曾放 D。每列另試一次新 D，不累計。仍以 **11:1 的第 1 推**起算，和[上一球的第 13 步](block-prior.md)無關。7 由 19 片尾回 1:19，給 7 此時 X=−9.25、Y=Z=0、朝 −X，沿用 P+56=40、另給 +72=50、+488/492=0，無卡位、強力或按鍵遮罩。不是算出 7 必然落在這裡。',
                *table1,
                '',
                '* 先問[動作名單](board-gate.md)。封八：第 6 步排球 2，第 7 步起球 2/3，但角色 3、組 19 不能走 `4CD3B0`。第 11 步片尾才進。第 12、13、14 步讀 **上一步 B 後**的位置。第 14 步雖降到可搶高度，框角已超過 45°。',
                '* `50E3D6` 首讀 +1339，非零距離／高度上限由 1.5766666／3.5125 改為 1.7766666／3.6625001。仍有 B+1304、B+1360=0。`50E753` 先問自己的 `16:1` TipIn；`50E7D3` 用 **原來的 success 解**外推 T+1312+Q，回 0 才續判。`50E800` 再讀 +1339，非零改用 B.v35 現點，**不換回值**。`50EBCC` 成功才存 +1612。',
                '* `4FA198` 提案、`50D1EF` 套用，68A8 開的 8 在這兩處置 +1339。關掉仍能封，但這例改用外推。改九也沒置。`block-other` 另給站姿者相同條件、硬給 +1339 0 或 1，即使 7 還沒收招也試；不說改九真的能由此置 1。初敗 +1360 非零，`50E505` 先退。',
            ],
            [
                '## 1011 要過另外兩個欄位',
                '',
                '本機 Host 另從同一筆 1008 重算，初 H+112、116、232=0。這幾筆都回 1，**H+116 置 1**。計 `A4A741` 的訪次，每次 .125，不與 Game 步綁定。`block-claim` 假設其他 `1011` 門都開，中間無其他改動；回覆給下一步套用、無第二下。',
                *table2,
                '',
                '* [六道門](board-host.md)：第八訪 H+112 恰 1 仍擋；第九訪才清 +116。未清的 **H+232 還是擋**。1008 的第六欄 0、普通 1，682C 關對 8/9 都置 +232；開則 8 不置，9 仍置。68A8 與 682C、B+1339 與 H+232 是不同東西。',
                '* `block-h232` 以 `A44F60…A58700` 間各函式（含頭尾函式）顯示 `byte ptr [暫存器 + 0xe8]` 的指令回對 C。清零包含 1007、1243 的特定分支、1018、初始化和未見直呼的 A52290。**不保證只有這些寫入**，也不假定已發生下一次重置。',
                '* 第 13 步提 1，若第九訪後、682C 開，H+100=1、2→7 跨隊另寫 24。第 14 步套 [1011](board-apply.md)；7 寫負側仍負，回零也有 16:1。第 15 步 `TipIn` 前只剩 [2.177171](block-ball.md) 高。僅回 1 才清 +1339 等六欄、`52FDD1` 授球、鍵 7/2。`block-return` 列 B 更新後主／備與兩鐘，未再按 D。',
            ],
        ],
        check,
    )
