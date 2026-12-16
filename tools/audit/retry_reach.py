"""A fresh D at each snapshot. Compare the admissible path to geometry with the same inputs."""

from itertools import product
from typing import NamedTuple

from board_predict import Actor, Attempt, attempt, query
from board_reach import Stats, Tests, measure, reach
from board_relay import NEGATIVE
from board_style import Proposal, propose
from client import instructions, require, row, single, table
from creation_ui import csv, witnesses
from jumper_curve import show
from opening_probe import string
from passing_probe import hx
from pick_host import TEAMS
from retry_gate import PEOPLE, Context, Press, press
from retry_probe import STAND, document, text
from steal_probe import number
from step_probe import reals
from step_spatial import fmt

TABLES = {
    'retry-trial': 'case step key list pair state backup value clock center read currentY op path call pre16 Q t u forecast Y chosen gap angle tests direction no value1011 saved',
    'retry-current': 'case step key list center read angleNow gapNow testsNow valueNow forecast angleThen gapThen testsThen valueThen',
    'retry-poses': 'case step key list pose center gap angle yaw cross direction no value reason',
    'retry-first': 'case key list pose release tail due firstLoose first1011 firstForecast firstPass lastPass passes withOne',
    'retry-repeat': 'case step key list actualPair hypotheticalValue heldFrom atStep op no value reason',
    'retry-height': 'case step key list jump rebound maxGap maxY y tests value',
    'retry-override': 'case step key B1339 B1346 backup status forecast source chosen direction flag retest no value target',
}

# Read values only, not a movement claim. Separate the players and avoid collinear acos inputs.
POSES = {
    '近框': {2: (-9.25, 0, 0.125), 7: (-9.75, 0, -0.125)},
    '拉遠': {2: (-6.75, 0, 0.125), 7: (-7.75, 0, -0.125)},
    '兩側': {2: (-9.75, 0, 0.75), 7: (-9.75, 0, -0.75)},
}
NORMAL = Stats(40, 50)
FOCUS = (
    '先備失',
    '失序1',
    '失序2',
    '失序3',
    '失序4',
    '換段後',
    '離手後',
    '殘失退',
    '七先失',
    '十三失',
    '十三七先',
)


def reason(t: Tests):
    return csv(k for k, ok in zip(('角', '遠', '低', '高'), t, strict=True) if not ok) or '過'


class Try(NamedTuple):
    at: Context
    actor: Actor
    key: Press
    result: Attempt | None = None
    message: Proposal | None = None

    @property
    def why(self):
        if self.message is None:
            return '未問' if self.key.op is None else '火鍋'
        return reason(self.result.tests) if self.result.tests else self.result.path

    @property
    def ok(self):
        return bool(self.message and self.message.value)

    @property
    def label(self):
        return f'{self.message.no}/{self.message.value}' if self.message else self.why


def trial(a, item, q, *, pose='近框', stats=NORMAL, boost=False):
    actor = Actor(POSES[pose][a.key], TEAMS[a.key], a.role, stats=stats)
    z = press(a)
    if z.op != 1011:
        return Try(a, actor, z)
    r = attempt(actor, a.ball, NEGATIVE, item, q)
    p = propose(actor, a.ball, NEGATIVE, r.direction, r.flag, first=r.saved, p781=boost, raw=1)
    return Try(a, actor, z, r, p)


def first(attempts):
    """Firsts are independent trials, not a sequence of requests within a single game."""
    items = tuple(attempts)

    def find(match):
        return next((t.at.step for t in items if match(t)), None)

    sends = tuple(t.at.step for t in items if t.ok)
    return (
        find(lambda t: t.at.ball.state == 2),
        find(lambda t: t.message),
        find(lambda t: t.result and t.result.probe),
        sends,
    )


def verify(c):
    require(string(c, 0x50E71A) == 'TipIn', '16:1')
    instructions(
        c,
        {
            0x50E33D: 'call 0x50ecb0',
            0x50E384: 'call 0x50ece0',
            0x50E3BA: 'call 0x5ded00',
            0x50E3D6: 'movzx ecx, byte ptr [eax + 0x53b]',
            0x50E421: 'call 0x50ed10',
            0x50E468: 'call 0x50ed40',
            0x50E473: 'mov byte ptr [ebp - 0x29], 0',
            0x50E483: 'cmp dword ptr [eax + 0x518], 0',
            0x50E498: 'cmp dword ptr [edx + 0x550], 0',
            0x50E4AD: 'cmp dword ptr [ecx + 0x4f8], 3',
            0x50E4C2: 'cmp dword ptr [eax + 0x4f8], 1',
            0x50E4D7: 'movzx eax, byte ptr [edx + 0x543]',
            0x50E4FB: 'push 0',
            0x50E4FD: 'push 1',
            0x50E505: 'call 0x50ed70',
            0x50E545: 'mov dword ptr [ecx + 0x5dc], 0x10',
            0x50E55B: 'movzx ecx, byte ptr [eax + 0x53a]',
            0x50E749: 'push 1',
            0x50E74B: 'push 0x10',
            0x50E753: 'call 0x534cf0',
            0x50E758: 'fstp dword ptr [ebp - 0x28]',
            0x50E78D: 'call 0x5de810',
            0x50E792: 'fstp dword ptr [ebp - 0x20]',
            0x50E799: 'fld dword ptr [ebp - 0x20]',
            0x50E7A8: 'fadd qword ptr [ecx + 0x520]',
            0x50E7B1: 'fstp dword ptr [ebp - 0x9c]',
            0x50E7D3: 'call 0x5de030',
            0x50E7D8: 'mov byte ptr [ebp - 0x41], al',
            0x50E800: 'movzx edx, byte ptr [ecx + 0x53b]',
            0x50E81D: 'call 0x5ded00',
            0x50E835: 'cmp dword ptr [ecx + 0x4fc], 1',
            0x50E84A: 'cmp dword ptr [eax + 0x4f8], 2',
            0x50E85F: 'movzx eax, byte ptr [edx + 0x542]',
            0x50E8DE: 'call 0x53ba50',
            0x50E958: 'call 0x50ed70',
            0x50E975: 'call 0x53a8c0',
            0x50E981: 'je 0x50ead5',
            0x50EB12: 'call 0x53a560',
            0x50EB17: 'fstp dword ptr [ebp - 0x48]',
            0x50EB1B: 'fld dword ptr [0x107e90c]',
            0x50EB88: 'call 0x53df30',
            0x50EB98: 'fld dword ptr [ebp - 0x48]',
            0x50EB9B: 'fld dword ptr [ebp - 0x30]',
            0x50EB9E: 'fcompp',
            0x50EBA0: 'fnstsw ax',
            0x50EBA2: 'test ah, 0x41',
            0x50EBA5: 'jne 0x50ebef',
            0x50EBA7: 'fld dword ptr [ebp - 0x38]',
            0x50EBAA: 'fld dword ptr [ebp - 0x24]',
            0x50EBAD: 'fcompp',
            0x50EBAF: 'fnstsw ax',
            0x50EBB1: 'test ah, 0x41',
            0x50EBB4: 'jne 0x50ebef',
            0x50EBB6: 'fld dword ptr [ebp - 0x38]',
            0x50EBB9: 'fcomp qword ptr [0x107ebb0]',
            0x50EBBF: 'fnstsw ax',
            0x50EBC1: 'test ah, 0x41',
            0x50EBC4: 'jne 0x50ebef',
            0x50EBCC: 'add edx, 0x64c',
            0x50EC98: 'call 0x50ed70',
            0x50EC9D: 'mov al, 1',
        },
    )
    instructions(
        c,
        {
            0x50ED7F: 'call 0xaeaa00',
            0x50EDCB: 'movzx ecx, byte ptr [eax + 0x30d]',
            0x50EE01: 'cmp dword ptr [eax + 0x4fc], 1',
            0x50EE16: 'cmp dword ptr [edx + 0x4f8], 2',
            0x50EE42: 'movzx edx, byte ptr [ecx + 0x542]',
            0x50EE70: 'movzx edx, byte ptr [ecx + 0x544]',
            0x50EE8B: 'mov byte ptr [ecx + 0x53c], 0',
            0x50F2C1: 'movzx ecx, byte ptr [eax + 0x30d]',
            0x50F2F0: 'movzx ecx, byte ptr [eax + 0x30d]',
            0x50F31F: 'movzx ecx, byte ptr [eax + 0x30d]',
            0x50F3DD: 'add eax, 0x64c',
            0x50F3FD: 'add ecx, 0x4bc',
            0x50F421: 'push 0x10',
            0x50F44C: 'mov eax, dword ptr [edx + 0x88]',
            0x50F452: 'call eax',
        },
    )
    reals(c, {0x50EB1B: 45, 0x50EBB9: single(1.8)})
    witnesses(
        c,
        {
            224888: 'if ( !sub_5813C0(v41, this) )',
            224908: 'v37 = 0;',
            224909: 'if ( (*(_DWORD *)(*(_DWORD *)(this + 1488) + 1304) == 0',
            224910: '|| *(_DWORD *)(*(_DWORD *)(this + 1488) + 1360) != 0',
            224911: '|| *(_DWORD *)(*(_DWORD *)(this + 1488) + 1272) == 3',
            224913: '&& *(_BYTE *)(*(_DWORD *)(this + 1488) + 1347) == 0 )',
            224915: 'sub_50ED70((void *)this, 1, 0);',
            224924: '*(_DWORD *)(this + 1500) = 16;',
            224975: 'v19 = sub_B323E0(&v23, "TipIn");',
            224977: 'v4 = sub_534CF0((int *)this, 16, 1u, *v19);',
            224983: 'v40 = sub_5DE810((float *)*(_DWORD *)(*(_DWORD *)(this + 1488) + 1304));',
            224984: 'v18 = v40 + *(double *)(*(_DWORD *)(this + 1488) + 1312) + v38;',
            224986: 'WORD *)(*(_DWORD *)(this + 1488) + 1304), v18, (float *)&v32);',
            224989: '&& (*(_BYTE *)(*(_DWORD *)(this + 1488) + 1339) != 0',
            224991: '276) == 1 && *(_DWORD *)(*(_DWORD *)(this + 1488) + 1272) == 2',
            224992: '|| *(_BYTE *)(*(_DWORD *)(this + 1488) + 1346) != 0) )',
            225001: 'v44 = sub_53BA50(',
            225015: 'if ( v30 != 0 )',
            225068: 'v27 = sub_53DF30(',
            225079: '(double)v29 && v39 > (double)v33 && v33 > 1.7999999523162842 )',
            225081: '*(_DWORD *)(this + 1612) = v32;',
            225084: 'v43 = 1;',
            225306: 'if ( *(_BYTE *)(*((_DWORD *)this + 314) + 781) != 0 )',
            225315: 'v34 = 7;',
            225331: 'D, _DWORD, _DWORD, _DWORD))(**((_DWORD **)this + 371) + 136))(',
            225334: '16,',
            225336: 'a3,',
            225337: '*((_DWORD *)this + 303),',
            225340: '*((_DWORD *)this + 403),',
        },
    )


def emit(t, name, tag, record):
    a, v = t.at, t.actor
    b = a.ball
    r, p = t.result, t.message
    z = r.probe if r else None
    common = name, a.step, a.key, tag
    record(
        'retry-trial',
        *common,
        text(a.pair),
        b.state,
        b.backup,
        b.value,
        number(b.clock),
        fmt(v.point),
        fmt(b.point),
        number(b.point[1]),
        t.key.op,
        r.path if r else t.why,
        hx(r.site) if r else '',
        int(r.wrote16) if r else None,
        number(z.q) if z else '',
        number(z.time) if z else '',
        number(z.result.u) if z else '',
        show(z.result.point) if z else '',
        number(z.result.point[1]) if z else '',
        r.source if r else '',
        number(r.gap) if r else '',
        number(r.angle) if r else '',
        t.why,
        r.direction if r else None,
        p.no if p else None,
        p.value if p else None,
        show(p.target) if p else '',
    )
    if z:
        require(
            not z.result.ok and r.source == '外推' and p.test is None and r.tests is not None,
            'ordinary re-entry',
        )
        angle, gap, m = measure(v.point, NEGATIVE, b.point, reach(v.stats))
        record(
            'retry-current',
            *common,
            fmt(v.point),
            fmt(b.point),
            number(angle),
            number(gap),
            reason(m),
            int(all(m)),
            fmt(r.point),
            number(r.angle),
            number(r.gap),
            reason(r.tests),
            p.value,
        )


def extras(name, x, group, clips, record):
    for j, a in group.items():
        if a.ball.state != 2:
            continue
        k = a.key
        for tag in 'MF':
            q = query(clips, tag)
            if name == '換段後' and k == 2 and j <= x.time.end:
                r = trial(a._replace(pair=STAND), x.item, q)
                w = group[x.time.end]
                real = trial(w, x.item, q)
                record(
                    'retry-repeat',
                    name,
                    j,
                    k,
                    tag,
                    text(a.pair),
                    r.message.value,
                    j,
                    w.step,
                    real.key.op,
                    real.message.no,
                    real.message.value,
                    real.why,
                )
            if j == x.expiry.step + 1 and k == 7:
                for stats in [NORMAL, Stats(40, 52), Stats(40, 53), Stats(40, 54), Stats(50, 50)]:
                    t = trial(a, x.item, q, stats=stats)
                    lim = reach(stats)
                    record(
                        'retry-height',
                        name,
                        j,
                        k,
                        tag,
                        stats.jump,
                        stats.rebound,
                        number(lim.radius),
                        number(lim.height),
                        number(t.result.point[1]),
                        t.why,
                        t.message.value,
                    )
        if j in (13, 14, 17, 18, 20, 21) and press(a).op == 1011:
            for marked, later, backup in product(range(2), range(2), (1, 3)):
                b = a.ball._replace(f1339=marked, f1346=later, backup=backup)
                t = trial(a._replace(ball=b), x.item, query(clips, 'M'))
                r, p = t.result, t.message
                record(
                    'retry-override',
                    name,
                    j,
                    k,
                    marked,
                    later,
                    backup,
                    int(r.probe.result.ok),
                    fmt(r.probe.result.point),
                    r.source,
                    fmt(r.point),
                    r.direction,
                    r.flag,
                    int(p.test is not None),
                    p.no,
                    p.value,
                    show(p.target),
                )


def report(c, data, entries, clips, record, check):
    verify(c)
    book = {}
    short = table('例', '按 D', '球', '1312', '眼前 Y', '外推 Y', '2 號/值', '7 號/值', '7 檢查')
    accepted = table('例', 'C 到期', '首讀球 2', '2 首問 1011', '2 過', '7 首問 1011', '7 過')
    levels = table('清單', 'J', 'R', '上限', '外推 Y', '判斷', '送')
    for name, x in data.items():
        full = name in FOCUS
        both = {}
        for k in PEOPLE:
            group = entries[name, k]
            if name in ('先備失', '換段後', '失序1'):
                extras(name, x, group, clips, record)
            for tag, pose in product('MF' if full else (x.tag,), POSES if full else ('近框',)):
                central = pose == '近框'
                q = query(clips, tag)
                seq = book[name, k, tag, pose] = {}
                for j, a in group.items():
                    t = seq[j] = trial(a, x.item, q, pose=pose)
                    if central:
                        emit(t, name, tag, record)
                    if full and t.result and t.result.probe:
                        r = t.result
                        record(
                            'retry-poses',
                            name,
                            j,
                            k,
                            tag,
                            pose,
                            fmt(t.actor.point),
                            number(r.gap),
                            number(r.angle),
                            number(r.facing.angle),
                            number(r.facing.cross),
                            r.direction,
                            t.message.no,
                            t.message.value,
                            t.why,
                        )
                loose, asked, probe, ok = first(seq.values())
                record(
                    'retry-first',
                    name,
                    k,
                    tag,
                    pose,
                    x.time.release,
                    x.time.end if k == 2 else x.time.guard.end,
                    x.expiry.step,
                    loose,
                    asked,
                    probe,
                    min(ok, default=None),
                    max(ok, default=None),
                    len(ok),
                    csv(ok),
                )
                if central and tag == x.tag:
                    both[k] = asked, csv(ok) or '—'
        if name in (
            '先備中',
            '先備失',
            '換段後',
            '離手後',
            '失序1',
            '失序2',
            '失序3',
            '失序4',
            '七先失',
            '十三失',
            '十三七先',
            '殘中退',
        ):
            accepted.append(
                row(
                    name,
                    x.expiry.step,
                    loose or '—',
                    both[2][0] or '—',
                    both[2][1],
                    both[7][0] or '—',
                    both[7][1],
                )
            )
        if name in ('先備失', '換段後', '離手後', '失序1'):
            for j, a in book[name, 2, 'M', '近框'].items():
                b = book[name, 7, 'M', '近框'][j]
                if (
                    name == '先備失'
                    and 17 <= j <= 21
                    or name == '換段後'
                    and 12 <= j <= 18
                    or name == '失序1'
                    and j in (16, 17)
                    or name == '離手後'
                    and j == 17
                ):
                    r = b.result
                    v = b.at.ball
                    short.append(
                        row(
                            name,
                            j,
                            v.state,
                            number(v.clock),
                            number(v.point[1]),
                            number(r.point[1]) if r and r.probe else '—',
                            a.label,
                            b.label,
                            b.why,
                        )
                    )
    for tag, r in product('MF', (50, 52, 53, 54)):
        stats = Stats(40, r)
        a = trial(entries['換段後', 7][13], data['換段後'].item, query(clips, tag), stats=stats)
        levels.append(row(tag, 40, r, number(reach(stats).height), number(a.result.point[1]), a.why, a.label))
    limit = reach(NORMAL)
    document(
        'reach',
        '第 13 步球已掉，第 14 步為何只有 7 能提 1？',
        [
            [
                '## 第一次問和第一次過',
                '',
                '各次另給 2、7 的 v35 分別為 (−9.25,0,.125)、(−9.75,0,−.125)，同朝 −X，角色 2、3。參考點 (−10.5,2.9f,0)，解反 X。J=40、R=50、加值 0、沒有組 30、前組非 30、沒有強力。**不是**由位移算出人已到那裡。沿[上表](retry-gate.md)各人各按一次，**不先套**前一列。下表用 M，號/值是 1011 的第三／四欄。',
                *short,
                '',
                '* +1347=0，`50E505` 的先退仍交方向 1、旗 0，不預寫 16。球 3 或 +1360 非零都會來。火鍋則走另一支，`未問` 表示連這次 v85 都未到。',
                f'* 通過才 `50E545` 先寫組 16，仍是舊號；`50E749` 固定查 **16:1**（不是稍後的選號）。[Q](board-predict.md) 為 M {number(query(clips, "M"))}、F {number(query(clips, "F"))}，`t=f(T+B+1312+Q)`。到 `50E7D3` 時超過 T、回 0，用解末點加速度項與重力。',
                f'* 本表 +1338/39/46/47/48 零、非 air，球 2 備 3，取**外推**，不是眼前球。框角 <45°、XZ 距 <{number(limit.radius)}、1.8f < Y < {number(limit.height)}。朝向才[另算方向](board-direction.md)。`retry-current` 比若改看眼前球這四項是否仍過，不改實際提案。',
                '* `50ED7F` 另抽，本表 P+781 關。方向 1…4 對 1/3/5/7。`retry-override` 另改 1339、1346 或備份 1：可先改採當下，回值仍 0；方向 1 再看[重判條件](board-style.md)，用的是重判後的值。',
            ],
            [
                '## 可送 1 的步，不是球權',
                '',
                '從各次離手**下一步**列到步 26，`過` 是這些步送 1011 第四值 1，未套任何對手提案或他端計分回覆。`retry-first` 的首讀球 2 只是步首狀態；首問、首預測與首過另列。',
                *accepted,
                '',
                '* 「換段後」2 就算步 14 單看幾何過，仍在組 11。`retry-repeat` 把原本不能問的步先假設站姿；實際若一路按到自己的尾，以步 17 的球測。對應的 heldFrom 到 atStep 只看首次消耗。',
                '* `retry-poses` 另給「拉遠」X=−6.75／−7.75（Z 同近框）和「兩側」XZ=(−9.75,±.75)。其餘不變。`retry-trial` 的 list 是搶板清單，可不同於出手。已中或先退即使另給可按，也不是搶到。',
                f'* `retry-first` 對 {len(FOCUS)} 例（{"、".join(FOCUS)}）試兩份清單與三種站位；餘例只試原清單、近框。`retry-poses` 只列前者確實外推的步，不能由缺列推定判斷失敗。',
            ],
            [
                '## 換段後的步 13，只改 R 或清單',
                '',
                '這一步 7 已回 1:19。`retry-height` 限第一次讀球 2。若這步兩個人都有 1011，仍要過 [Host 兩個欄](retry-claim.md)。',
                *levels,
            ],
        ],
        check,
    )
    return book
