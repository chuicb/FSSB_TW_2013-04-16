"""Put the two C callbacks on either side of expiry. Project a separate local-shooter read onto H."""

from collections import Counter
from itertools import product
from typing import NamedTuple

import jumper_score as score
from block_clips import times
from block_example import Case, play
from block_host import Host, accept
from block_prior import text
from block_probe import document
from block_start import TOKEN
from client import instructions, require, row, table
from creation_ui import csv, witnesses
from jumper_curve import show
from jumper_expiry import decide
from jumper_pool import lookup
from jumper_release import actions
from passing_probe import hx

TABLES = {
    'block-race': 'order tag no first gap second in8or9 out8or9 outPair catch4 v89 clears expiry b2 request causes steps lastState backup key',
    'block-jobs': 'case step i cause entry site read1072 writer B1272 B1276 B1280 B1312 B1320 final1272 final1276 lastWrite',
    'block-goal': 'case prior old6081 old184 h100At6703 after6081 after184 h100 h101 phase65C0 pending hold expiry B1360 site6702 b2 judgment read awarded new6081 new184 new65C0 newPhase home away',
}


class Limit(NamedTuple):
    inside: int | None
    out: int | None
    catch: int | None
    scores: tuple
    expiry: int | None


def limit(case, old, new, expiry=11):
    """Independent arithmetic reference for the finite positive-reply sweep. No looping over updates."""

    # old,new are times() results from the clip files. Steps count inclusively at the first advance.
    def kept(j):
        step = case.first + j - 1
        if case.second is None or step < case.second:
            return step
        return None

    b, e, c = kept(old[0]), kept(old[1]), None
    marks = []
    if kept(old[3]):
        marks.append(kept(old[3]))
    if case.second:
        c = case.second + new[2] - 1
        marks.append(case.second + new[3] - 1)
    at = min(t for t in (e, c) if t is not None)
    expired = expiry if at > expiry or (at == expiry and not case.seven) else None
    return Limit(b, e, c, tuple(marks), expired)


def schedules(data):
    """3..10 for 2 then 7, 4..10 otherwise. First reply always 1, next one 3 if present."""
    clips = data.clips.logic
    offsets = {k: times(v) for k, v in clips.items() if k[0] in (4, 8, 9)}
    for seven, tag, drop in product((False, True), 'MF', (False, True)):
        for first, gap in product(range(3 + int(seven), 11), range(7)):
            q = Case('換段', first, first + gap if gap else None, tag, height=32767 if drop else 0, seven=seven)
            r = play(data, q, 26)
            n = r.trial.shot.code
            expected = limit(q, offsets[n, tag], offsets[4, tag])
            actual = Limit(
                r.when('BlockIn'),
                r.when('BlockOut'),
                r.when('CatchIn'),
                tuple(f.step for f in r.turns if f.sent),
                r.expired.step if r.expired else None,
            )
            require(
                actual == expected and r.last.pair[0] == 1 and r.last.enemy[0] == 1, 'two clips versus clock'
            )
            writes = tuple(w for f in r.jobs for w in f.writes)
            require(
                writes
                == tuple(
                    kind
                    for kind, t in zip(
                        ('到期', '封阻', '截球'), (actual.expiry, actual.out, actual.catch), strict=True
                    )
                    if t
                ),
                'ordered jobs',
            )
            yield q, n, r, actual, writes


def jobs(r):
    """What each application reads before the one flight pass. Not the vectors at enqueue time."""
    for f in r.jobs:
        p = f.after
        before = f.mid.ball.state
        for i, (reason, z) in enumerate(zip(f.writes, p.stages, strict=True), 1):
            require(z.ball.backup == before, 'rolling backup')
            yield f, i, reason, before, z
            before = z.ball.state


class Goal(NamedTuple):
    before: Host
    pending: int
    hold: int
    host: Host
    value: int | None
    result: score.Outcome | None


def snapshot(h):
    return score.Host(h.mode, h.game, h.pending, h.hold, h.flag, h.phase, TOKEN)


def scoring(r, prior):
    """Alternate perspective. Assume 2 sees the indicated fields, H processes all 1008s before any 6702."""
    require(0 <= prior <= len(r.messages), '6703 insertion point')
    h = Host()
    for i in range(len(r.messages) + 1):
        if i == prior:
            before = h
            req = score.request(snapshot(h), h.h100)
            h = h._replace(pending=req.pending, hold=req.hold)
        if i < len(r.messages):
            m = r.messages[i]
            response = accept(h, 7, m.value, code=m.no)
            require(response.value == m.answer.value, '6703 does not change the recorded 1008')
            h = response.after
    b = x = None
    if r.expired:
        b = r.expired.b1360
        test = decide(b, TOKEN, local=True)
        require(r.expired.expired == test and decide(b, TOKEN, local=False).site is None, 'report perspective')
        x = score.award(snapshot(h), test.points, b, h101=h.h101)
    return Goal(before, req.pending, req.hold, h, b, x)


def verify(c):
    instructions(
        c,
        {
            0xA16869: 'call eax',
            0xA1689F: 'call eax',
            0xA16A70: 'call eax',
            0xA16EEA: 'call eax',
            0x485273: 'call 0xb40ec0',
            0x4859C3: 'call 0x4e4270',
            0x4E8C94: 'call 0x52cf00',
            0x4E8E19: 'call eax',
            0x50D319: 'call 0x49da90',
            0x50D694: 'call 0x49da90',
            0x52FA38: 'call 0x4f4300',
            0x52FA7F: 'call 0x50dc30',
            0x530206: 'call 0x4f4300',
            0x50DE2E: 'call 0x53a3d0',
            0x50DE4E: 'call 0x480650',
            0x53026A: 'call 0x53a3d0',
            0x530282: 'call 0x4d6650',
            0x53A3DC: 'fstp dword ptr [eax + 0x6bc]',
            0x53A405: 'mov byte ptr [ecx + 0x6c9], 0',
            0x53A40F: 'mov byte ptr [edx + 0x6ca], 0',
            0x53A42F: 'fstp dword ptr [edx + 0x724]',
            0x4E42D8: 'je 0x4e5e8d',
            0x4E42F3: 'fstp dword ptr [ecx + 0x724]',
            0x4E4311: 'fcompp',
            0x4E4313: 'fnstsw ax',
            0x4E4315: 'test ah, 5',
            0x4E4318: 'jp 0x4e5c8a',
            0x4E4324: 'mov byte ptr [ecx + 0x6ca], 0',
            0x4E4369: 'mov byte ptr [ecx + 0x539], 1',
            0x4E4392: 'movzx edx, byte ptr [ecx + 0x7e8]',
            0x4E43E5: 'cmp eax, dword ptr [edx + 0x560]',
            0x4E43EB: 'jne 0x4e568c',
            0x4E4DD0: 'movzx edx, byte ptr [ecx + 0x573]',
            0x4E4DFE: 'mov edx, dword ptr [ecx + 0x55c]',
            0x4E4E20: 'call 0xa37650',
            0x4E5786: 'je 0x4e58c1',
            0x4E579F: 'push 0',
            0x4E57BC: 'call 0xa37650',
            0x4E59C6: 'call 0x480650',
        },
    )
    instructions(
        c,
        {
            0x4E6A8C: 'call 0x53a290',
            0x4E6AED: 'call 0x5813c0',
            0x4E6AF7: 'je 0x4e6cbf',
            0x4E6C9E: 'mov eax, dword ptr [edx + 0x55c]',
            0x4E6CBA: 'call 0xa37780',
            0xA4C02E: 'call 0xa47fa0',
            0xA4C042: 'call 0xa481f0',
            0xA4C182: 'call 0xa50180',
            0xA50379: 'mov byte ptr [edx + 0x64], 1',
            0xA5037D: 'mov dword ptr [0x11b65c0], 1',
            0xA5052E: 'mov byte ptr [ecx + 0x65], 1',
            0xA50664: 'cmp dword ptr [0x11b65c0], 3',
            0xA50673: 'mov byte ptr [edx + 0x64], 1',
            0xA50677: 'mov dword ptr [0x11b65c0], 2',
            0xA506CA: 'mov byte ptr [edx + 0x65], 0',
            0xA50745: 'mov byte ptr [0x11b6081], 0',
            0xA48008: 'movzx eax, byte ptr [edx + 0x64]',
            0xA48010: 'mov byte ptr [0x11b6081], 1',
            0xA4803A: 'mov byte ptr [0x11b6081], 0',
            0xA4808B: 'movzx eax, byte ptr [edx + 0x64]',
            0xA48096: 'mov dword ptr [ecx + 0xb8], 1',
            0xA481FC: 'mov dword ptr [eax + 0x88], 0',
            0xA48209: 'mov dword ptr [ecx + 0x84], 0',
            0xA48213: 'cmp dword ptr [0x11b65c0], 2',
            0xA4821A: 'jne 0xa4824d',
            0xA4821F: 'movzx eax, byte ptr [edx + 0x65]',
            0xA48225: 'jne 0xa4824d',
            0xA48248: 'jmp 0xa485c3',
            0xA4826A: 'call 0xc6f0e0',
            0xA4829A: 'call 0xc6f1a0',
            0xA4829F: 'mov dword ptr [0x11b65c0], 2',
            0xA482AC: 'mov dword ptr [eax + 0x80], 0',
            0xA4832A: 'movzx ecx, byte ptr [ebp - 0xd]',
            0xA48330: 'jle 0xa48503',
            0xA4833C: 'cmp eax, dword ptr [edx + 0x68]',
            0xA4833F: 'jne 0xa48503',
            0xA48345: 'cmp dword ptr [0x11b6084], 1',
            0xA48352: 'movzx ecx, byte ptr [0x11b6081]',
            0xA484AC: 'mov dword ptr [0x11b6084], 5',
            0xA484E7: 'call 0xa47360',
            0xA48538: 'mov byte ptr [0x11b6081], 0',
            0xA48542: 'mov dword ptr [ecx + 0xb8], 0',
            0xA48574: 'mov dword ptr [0x1188620], 0x18',
        },
    )
    witnesses(
        c,
        {
            207991: 'v61[457] = v61[457] + a2;',
            207992: 'if ( v61[431] >= (double)v61[457] )',
            208043: '*(_BYTE *)(*((_DWORD *)v61 + 372) + 1337) = 1;',
            208069: '**)v61 + 314), 0, *(_DWORD *)(*((_DWORD *)v61 + 372) + 1360));',
            208937: 'if ( sub_5813C0(v1, this) )',
            208976: ')(this + 1256), *(_DWORD *)(*(_DWORD *)(this + 1488) + 1372));',
            224706: 'sub_53A3D0(*(_DWORD *)(v20 + 40));',
            224708: 'sub_480650(*(int **)(this + 1488), 2);',
            244575: '*(_BYTE *)(this + 1738) = 0;',
            244578: '*(float *)(this + 1828) = 0.0;',
            839554: 'if ( v6 == 0 || *(_BYTE *)(this + 100) != 0 )',
            839567: 'byte_11B6081 = 1;',
            839575: 'if ( *(_BYTE *)(this + 100) == 0 )',
            839637: 'if ( dword_11B65C0 != 2 || *(_BYTE *)(this + 101) != 0 )',
            839646: '*(_DWORD *)(this + 128) = 0;',
            839663: 'if ( v6 != 0',
            839664: '&& v7 == *(_DWORD *)(this + 104)',
            839694: 'dword_11B6084 = 5;',
            839697: 'sub_A47360(this, v5, v6, v9, v10);',
            839706: 'byte_11B6081 = 0;',
            842764: '*(_BYTE *)(this + 101) = 1;',
            842796: '*(_BYTE *)(this + 100) = 1;',
            842797: 'dword_11B65C0 = 2;',
            842803: '*(_BYTE *)(this + 101) = 0;',
        },
    )
    require(
        actions(True, True, 0, 1, 0)[-1] and not actions(True, False, 0, 1, TOKEN)[-1], '6703 only for local'
    )


def report(c, example20, record, check):
    verify(c)
    data, cases = example20
    counts = Counter()
    double = 0
    for q, n, r, a, seq in schedules(data):
        counts[seq] += 1
        double += int(len(a.scores) == 2)
        b = r.last.after.ball
        record(
            'block-race',
            csv(q.order),
            q.tag,
            n,
            q.first,
            (q.second - q.first if q.second else 0),
            q.second,
            a.inside,
            a.out,
            text(r.frame(a.out).pair) if a.out else '',
            a.catch,
            csv(a.scores),
            csv(f.step for f in r.turns if f.clear),
            a.expiry,
            r.expired.expired.points if r.expired else None,
            csv(i for f in r.jobs for i in f.mid.ball.pending),
            csv(seq),
            csv(f.step for f in r.jobs for _ in f.writes),
            b.state,
            b.backup,
            b.key,
        )
    require(sum(counts.values()) == 420, 'latency grid')
    steps = table('例', '兩筆套用步', 'Out', '接', '到期', '步：排入', '球主／備', '鍵', '這次 B 寫球位')
    selected = ('換段前', '換段後', '到期封', '先封', '隔步封', '到期接', '先接', '隔步接')
    goals = table(
        '例', '6703 前幾筆 1008', 'H100', '6081／H184', '65C0／H101', '6702 的 b2', 'H 的處理', '總分'
    )
    for key, r in cases.items():
        for f, i, why, before, z in jobs(r):
            w = f.after
            end = w.ball
            record(
                'block-jobs',
                key,
                f.step,
                i,
                why,
                before,
                hx(z.site),
                show(z.write),
                w.origin.writer if z.write else '',
                z.ball.state,
                z.ball.backup,
                *z.time[1:],
                end.state,
                end.backup,
                show(w.wrote),
            )
        if key in selected:
            for f in r.jobs:
                w = f.after
                b = w.ball
                steps.append(
                    row(
                        key,
                        csv(m.due for m in r.messages),
                        r.when('BlockOut') or '—',
                        r.when('CatchIn') or '—',
                        r.expired.step if r.expired else '—',
                        f'{f.step}：{csv(f.mid.ball.pending)}',
                        f'{b.state}/{b.backup}',
                        b.key,
                        w.method,
                    )
                )
        for prior in range(1 + len(r.messages)):
            pre, p, hld, h, b, x = scoring(r, prior)
            end = x.after if x else snapshot(h)
            decision = r.expired.expired if r.expired else None
            gate = x.gate if x else '無到期'
            record(
                'block-goal',
                key,
                prior,
                pre.pending,
                pre.hold,
                pre.h100,
                p,
                hld,
                h.h100,
                h.h101,
                h.flag,
                h.pending,
                h.hold,
                r.expired.step if decision else None,
                b,
                hx(decision.site) if decision else '',
                decision.points if decision else None,
                gate,
                int(x.read) if x else None,
                int(x.ok) if x else None,
                end.pending,
                end.hold,
                end.state,
                end.phase,
                *end.totals,
            )
            if key in ('封八', '初敗', '另給負一', '到期封', '到期接', '先接') and prior in (
                0,
                len(r.messages),
            ):
                goals.append(
                    row(
                        key,
                        prior,
                        pre.h100,
                        f'{h.pending}/{h.hold}',
                        f'{h.flag}/{h.h101}',
                        decision.points if decision else '—',
                        gate,
                        ':'.join(map(str, end.totals)),
                    )
                )
    t = lookup(data.pool, 13, True, 0)
    document(
        'race',
        '晚一步：舊段、投籃到期和球的兩次切換',
        [
            [
                '## 套用步也算第一推',
                '',
                '[同一 11:1](block-example.md)，C2 先，第 3 步開始播 8。若 U 隨即送第二筆，`4E8C94` 已改為 19:4，但沒有開播；C+1744 仍然是 1。',
                '* 第 6 步 v14 先改播 4 → **8 的第 4 推不存在**，第 8 步接。第 7 步才換，則第 6 步仍交 `BlockIn` 和 `BlockOut`。現號雖是 4，`50DC30` 仍進值 1 排球 2，只是不換投者段。第 9 步 [4 的 CatchIn](block-notices.md) 又排 1。這時已是球 2，`530282` 沒有重比距離。',
                '* 若推完 8 的第 5 推才換，兩段甚至都能到 `BlockOk` 各呼一次 v89，別用 v89 次數計球權。第一筆若晚於第二次按鍵，還會先把號從 4 蓋回 8。',
                f'* `block-race`：第 1 筆步 3…10（7 先則 4…10），候選 8，身高過／敗，M／F，第二筆不送（gap=0）或指定隔 1…6 步到。共 **{sum(counts.values())}** 組跑到第 26 步，{double} 組有兩次呼址。另依檔案各自推數 j 檢 `抵達+j−1`，舊段只保留嚴格早於換段者。b2 是另問 2 本機的結果。數量不是遊戲機率。',
                '',
                *table('排入原因（依序）', '組數'),
                *(row(' → '.join(k), n) for k, n in sorted(counts.items())),
            ],
            [
                '## 第 11 步兩個人，B 只更新一次',
                '',
                f'M 投者 `13:success:0` T={t.duration}。第 4 步已比 .125，第 10 步 .875；沒被 `53A3D0` 清掉的話第 11 步到 1，**嚴格大於**才置 B+1337、走到 `4E59C6`。以下除了「先封」「先接」改成 7 先，其餘皆 2 先。表中只列有排球的步，**同一步**合在一列。',
                *steps,
                '',
                '* 到期封：2 的 `4859C3` 先排 2，7 的 `BlockOut` 再排 2。`block-jobs` 兩次 2 讀到的是**同一對封阻向量**；第二次把 2 備為 2。改成隔步封，前一步確實以解末向量飛了 .125，這一步 +1280 又由零推 .125，+1312 卻已是 .25。',
                '* 到期接：先排 2、再授 7 排 1。B 依次切 2、1，`+1212` 有前一次切換寫入的解末位置，但沒做一次掉球飛行。先接：清鐘在前，只排 1。見[球的三個時鐘](block-ball.md)。',
            ],
            [
                '## 另問 2 本機，才有 6702',
                '',
                '7 本機看 2，`5813C0` 不過，`4E6AF7` 跳過 6703，兩條到期臂也不發 6702。未清鐘時一樣能排球 2。下表**改問 2 是本機**且同一步讀到同一組旗、鐘和鍵時，+1395=1、+2024=0、B+1376=H+104=10000、B+1372=2，無加成。只投影這些讀值，不假設兩台同時收到。',
                '',
                '給 H 的 G=40、H+264=0、階段 1、8:7、6081=H+184=0，無其他變動。只在[既定次序](block-host.md)的 1008 之間插一次 6703，若有 6702 都最後處理。H100 是**處理 6703 時**；後面兩組是所有 1008、6703 後，尚未處理 6702。',
                *goals,
                '',
                '* `4E6CBA` 本機照樣能叫；`A47FA0` 若已見 H+100，會清 6081。反過來先到則可置 6081，後到的 1 清 +184，不必然清 6081。',
                '* 初敗仍有 In／Out 名字，+1744=0 沒清鐘，兩欄相等。兩分到 [A481F0](jumper-score.md) 才有 8:7 → 10:7。封八沒到期；到期封會比出不等，但 65C0=2、H+101=0，`A48248` 甚至沒讀。到期接在 H 已過 3，65C0=1，雖有讀卻 b2=0。',
                '* 另給負一：1 沒備份，5 在 H 置 +101，在 C 只還原出 0。也能讀 6702，b2 還是 0。`block-goal` 的 awarded 是通過位，不是比分。未再把 H 的階段、時計或結果送回這條 C 時序。',
            ],
        ],
        check,
    )
