"""11:6, normal frontal branch. Calculate the two vectors, then compare the effect of replacing 19:10 by 19:17."""

from itertools import product
from typing import NamedTuple

from block_apply import receive
from block_clips import times
from block_drive import decide, lane, rate, window
from block_host import Host, accept
from block_notices import effect, event, initial, stats
from block_probe import DUNK, document
from block_range import CENTER
from block_relay import quantize, shift
from block_second import attempt, edge, entrance
from block_start import TOKEN
from block_vector import Power, Shot
from board_origin import keyframe
from board_relay import NEGATIVE
from client import instructions, require, row, single, table
from creation_ui import csv, witnesses
from jumper_origin import UNIT, world
from opening_probe import string
from passing_probe import CHAR, hx, slots
from passing_timing import LISTS
from pick_award import drain
from pick_sample import ratio
from steal_probe import flat, number
from step_probe import reals
from step_spatial import diff, fmt, scale, unit

TABLES = {
    'block-stretch': 'list C1224 d clip shootKey originZ ballZ width scale BlockORIGIN BlockBALL C1612',
    'block-contact': 'list code flavor remainder short origin ball speed y C1212 C1612 C1624 Q12 Q36 Q48',
    'block-s': 'list initial code S installed gap firstVA oldIn oldNo oldEffect Svalue Stail Ssite reply shift H120 H124 H232 H101 H188 flag65C0 N296 N4 B1360 C2196',
    'block-save': 'list initial code S installed gap step mark cause clearVA queueVA hits retry C1744 C2write1744 plays roles key prev B1272 B1276',
}


def contact(drive, tag, scale=UNIT):
    root = drive[tag, 'Block']
    return tuple(world(CENTER, 16384, scale, key.xyz) for key in (root.origin, root.ball))


def stretch(out, d, height):
    """Only aux=1. Compute v20 inputs at playback, not the later Block key or the .1s transition."""
    width, z = ratio(d, out.origin.xyz[2], out.ball.xyz[2])
    require(z is not None and single(height) > 0, 'nonzero ShootOut width and C+1224')
    return width, (1.0, single(180 / single(height)), z)


def power(passed, index=0):
    if not passed:
        return Power(1.5, 1.5)
    require(0 <= index < 9, 'AEAA00 remainder')
    return (Power(5.5, 1.0), Power(7.0, -1.5), Power(3.0, -10.0))[index // 3]


def shot(code, origin, ball, passed, index=0):
    """Face-on, no +818 retry. Horizontal base is ORIGIN even though Y is from BALL."""
    require(code in (10, 13), 'ordinary frontal branch')
    p = power(passed, index)
    delta = diff(origin, NEGATIVE) if passed else diff(NEGATIVE, origin)
    x, _, z = scale(unit(flat(delta)), p.speed)
    return Shot(code, 2, False, flat(origin), (origin[0], ball[1], origin[2]), (x, p.y, z))


class Touch(NamedTuple):
    at: int
    old: int
    switched: bool
    cause: str
    marker: str
    old_hits: int
    effect: tuple
    after: int


def resolve(clips20, tag, first, value, tail, *, installed=None, second=None):
    """Installation steps, not transport delays. A sent S sets 19:17 even before installation."""
    inside, out, *_ = times(clips20.logic[first, tag])
    arm = inside + 2
    if second is None:
        require(installed is None and value in (2, 7), 'first value')
        e = event((19, first), 'BlockIn', value, tail=tail)
        return Touch(arm, arm, False, '排掉' if value == 2 else '改投', 'BlockIn', 0, e, e.mine)
    require(installed is not None and 4 <= installed <= 7 and second.me in (0, 8), 'S window')
    hits = 0
    for push, mark in ((inside, 'BlockIn'), (out, 'BlockOut')):
        if push is not None and push + 2 < installed:
            old = event((19, 17), mark, value, tail=tail)
            require(not old.clear and old.queue is None and not old.retry, 'old notice, new number')
            hits += int(stats(mark, value, True, 1, 0)[1])
    # The v89 count below includes the end of the CatchIn step, not any later pushes.
    _, _, catch, ok, _ = times(clips20.logic[17, tag])
    require(catch is not None and ok == catch, '17: CatchIn and BlockOk on the deciding push')
    j = installed + catch - 1
    e = event((19, 17), 'CatchIn', second.me, tail=second.reaction)
    return Touch(j, arm, True, '截球' if e.queue else '原投', 'CatchIn', hits, e, second.me)


def trial(route, drive, clips20, tag, will, boost, s=0, installed=None, high=False):
    """D at step 2. First Game application at 3. Inspect through the decisive In, before old 11:6 could fire."""
    w = window(drive[tag].event_time('Block'))
    d = decide(lane(w, 0.25), rate(), power=boost, index=int(boost), will=will, first=32767 if high else 0)
    a = accept(Host(), 7, d.value, code=d.code)
    c = receive(d.code, a.value, b1360=TOKEN, reaction=d.tail)
    h = a.after
    follow = None
    other = None
    side = False
    if s:
        require(edge('S', 1, 0.125)[0][-1] == 25 and entrance(25)[0] == DUNK, 'D then S')
        follow = attempt(
            route,
            25,
            d.code,
            c.me,
            0,
            (11, 6),
            draw=(32767 if s == 5 else 0, False),
            extra=(32767 if s == 1 else 0, False),
        )
        require(follow.code == 17 and follow.value == (5 if s == 5 else 8), 'alternate')
        b = accept(h, 7, follow.value, code=follow.code)
        side = shift(7, b.value)[1]
        other = receive(follow.code, b.value, b1360=c.b1360, backup=c.backup, reaction=follow.tail)
        h = b.after
    t = resolve(clips20, tag, d.code, c.me, d.tail, installed=installed, second=other)
    require(t.at < 10, 'strictly before the original release')
    return d, follow, h, c, other, side, t


def state(e):
    s = effect(initial(1), e)
    for _, after in drain(s.ball):
        s = s._replace(ball=after)
    return s


def verify(c):
    slots(c, CHAR, {11: 0xB40680, 20: 0x47D770})
    require(
        string(c, 0x537CF9) == string(c, 0x537DBF) == 'ShootOut'
        and string(c, 0x537D53) == 'ORIGIN'
        and string(c, 0x537E19) == 'BALL',
        'aux 1 pair',
    )
    instructions(
        c,
        {
            0x537DAE: 'call 0xb3b080',
            0x537E74: 'call 0xb3b080',
            0x537E8B: 'call 0x53b480',
            0x537E90: 'fstp dword ptr [ebp - 0x2f0]',
            0x537E96: 'fld dword ptr [ebp - 0x30c]',
            0x537EAE: 'call 0xfe0e92',
            0x537EC8: 'fld dword ptr [ebp - 0x2f4]',
            0x537EE0: 'call 0xfe0e92',
            0x537F00: 'fld dword ptr [edx + 0x4c8]',
            0x537F06: 'fdivr qword ptr [0x107ec60]',
            0x537F12: 'fld1',
            0x537F14: 'fstp dword ptr [ebp - 0x308]',
            0x537F20: 'fstp dword ptr [ebp - 0x304]',
            0x537F2C: 'fadd dword ptr [ebp - 0x92c]',
            0x537F32: 'fdivr dword ptr [ebp - 0x2f0]',
            0x537F38: 'fstp dword ptr [ebp - 0x300]',
            0x537F53: 'mov eax, dword ptr [edx + 0x50]',
            0x537F56: 'call eax',
            0x53B492: 'add ecx, 0x164',
            0x53B4A0: 'add ecx, 0x4bc',
            0x53B4A6: 'call 0x477f30',
            0x53B4AB: 'fldz',
            0x53B4AD: 'fstp dword ptr [ebp - 8]',
            0x53B4B3: 'call 0x487d10',
            0x47D785: 'add eax, 0xc',
            0x47D797: 'add edx, 0x18',
            0x47D79C: 'mov dword ptr [edx], eax',
            0x47D7A1: 'mov dword ptr [edx + 4], eax',
            0x47D7A7: 'mov dword ptr [edx + 8], ecx',
            0x501A53: 'fstp dword ptr [ebp - 0x2c]',
            0x501C34: 'mov eax, dword ptr [ebp - 0x2c]',
            0x501C37: 'mov dword ptr [ecx + 4], eax',
            0x501C40: 'fldz',
            0x501C42: 'fstp dword ptr [ebp - 0x130]',
        },
    )
    witnesses(
        c,
        {
            243592: 'v99 = sub_B323E0(&v271, "ShootOut");',
            243596: 'v97 = sub_B323E0(&v269, "ORIGIN");',
            243598: 'sub_B3B080(this, v399, *(this + 384), *v97, *v98, *v99);',
            243600: 'v96 = sub_B323E0(&v268, "ShootOut");',
            243604: 'v94 = sub_B323E0(&v266, "BALL");',
            243606: 'sub_B3B080(this, v401, *(this + 384), *v94, *v95, *v96);',
            243608: 'sub_53B480((int)this);',
            243609: 'v402 = 1.0;',
            243612: 'v202 = 180.0 / *((float *)this + 306);',
            243614: 'v400[1] = v202;',
            243615: 'v400[2] = v402 / ((double)v92 + v93);',
            243616: '(*(void (__thiscall **)(_DWORD *, float *))(*this + 80))(this, v400);',
        },
    )
    reals(c, {0x537F06: 180})
    for pc, atom in (
        (0x5012D6, 'Block'),
        (0x5012FF, 'ORIGIN'),
        (0x50136E, 'Block'),
        (0x501397, 'BALL'),
        (0x50141B, 'Block'),
        (0x501444, 'ORIGIN'),
        (0x5014C0, 'BlockStart'),
        (0x50190C, 'Block'),
        (0x501935, 'ORIGIN'),
        (0x5019A4, 'Block'),
        (0x5019CD, 'BALL'),
    ):
        require(string(c, pc) == atom, f'contact atom {pc:X}')
    instructions(
        c,
        {
            0x501277: 'call 0xaeaa00',
            0x50127D: 'mov ecx, 9',
            0x501282: 'idiv ecx',
            0x501284: 'mov dword ptr [ebp - 0x104], edx',
            0x50128A: 'cmp dword ptr [ebp - 0x104], 3',
            0x501291: 'jge 0x5012a9',
            0x50129F: 'fld1',
            0x5012A9: 'cmp dword ptr [ebp - 0x104], 6',
            0x5012B0: 'jge 0x5012cc',
            0x50134A: 'mov ecx, dword ptr [edx + 0x28]',
            0x50134D: 'call 0x534dc0',
            0x5013E2: 'mov ecx, dword ptr [ecx + 0x28]',
            0x5013E5: 'call 0x534dc0',
            0x5013F5: 'fld dword ptr [ebp - 0x11c]',
            0x5013FB: 'fstp dword ptr [ebp - 0x2c]',
            0x501404: 'add edx, 0x64c',
            0x50140F: 'mov ecx, dword ptr [ebp - 0x2c]',
            0x50148F: 'mov ecx, dword ptr [ecx + 0x28]',
            0x501492: 'call 0x534dc0',
            0x5014BA: 'je 0x5015ec',
            0x501537: 'call 0x534dc0',
            0x5015F8: 'add eax, 0x164',
            0x501609: 'fld dword ptr [ecx]',
            0x50160B: 'fsubr dword ptr [ebp - 0x30]',
            0x50162F: 'fsubr dword ptr [ebp - 0x28]',
            0x501680: 'fldz',
            0x50168E: 'call 0x487d60',
            0x501699: 'add ecx, 0x4bc',
            0x5016B8: 'fstp dword ptr [eax + 0x4c0]',
            0x5016BE: 'fld dword ptr [ebp - 0x100]',
            0x5016C4: 'fmul dword ptr [ebp - 0x110]',
            0x5016E8: 'fmul dword ptr [ebp - 0x108]',
            0x50173C: 'fld dword ptr [ebp - 0x124]',
            0x501748: 'fldz',
            0x50174A: 'fstp dword ptr [ebp - 0x114]',
            0x50175F: 'fsub dword ptr [ebp - 0x114]',
            0x50177C: 'fsub dword ptr [ebp - 0x114]',
            0x501799: 'fsub dword ptr [ebp - 0x114]',
            0x5017AB: 'add ecx, 0x658',
            0x5017F1: 'call 0x52d300',
            0x50181D: 'call 0x52d330',
            0x501983: 'call 0x534dc0',
            0x501A1B: 'call 0x534dc0',
            0x501A2B: 'fld dword ptr [ebp - 0x13c]',
            0x501A31: 'fstp dword ptr [ebp - 0x2c]',
            0x501A3A: 'add ecx, 0x64c',
            0x501A51: 'fldz',
            0x501A5D: 'je 0x501b8f',
            0x501ADA: 'call 0x534dc0',
            0x501B9B: 'add eax, 0x164',
            0x501BA6: 'fld dword ptr [ebp - 0x30]',
            0x501BAF: 'fsubr dword ptr [ecx]',
            0x501BD2: 'fsubr dword ptr [eax + 8]',
            0x501C29: 'add ecx, 0x4bc',
            0x501C4E: 'call 0x487d60',
            0x501C53: 'fld dword ptr [ebp - 0x128]',
            0x501C59: 'fmul dword ptr [ebp - 0x134]',
            0x501C7D: 'fmul dword ptr [ebp - 0x12c]',
            0x501CD1: 'fld dword ptr [ebp - 0x144]',
            0x501CE3: 'add eax, 0x658',
            0x501D29: 'call 0x52d300',
            0x501D55: 'call 0x52d330',
            0x501D6A: 'mov edx, dword ptr [ebp - 0xa0]',
        },
    )
    reals(
        c,
        {0x50125F: 3, 0x50126B: -10, 0x501293: 5.5, 0x5012B2: 7, 0x5012BE: -1.5, 0x5018F4: 1.5, 0x501900: 1.5},
    )
    witnesses(
        c,
        {
            219820: 'v177 = 3.0;',
            219821: 'v170 = -10.0;',
            219822: 'v176 = sub_AEAA00() % 9;',
            219831: 'v177 = 7.0;',
            219832: 'v170 = -1.5;',
            219837: 'v177 = 5.5;',
            219838: 'v170 = 1.0;',
            219844: 'v15 = sub_534DC0(*(int **)(a2 + 40), v134, v212, v228, *v68, *v69);',
            219853: 'sub_534DC0(*(int **)(a2 + 40), (float *)v171, v212, v228, *v66, *v67);',
            219855: 'v221 = *(float *)&v171[1];',
            219856: '*(float *)(this + 1612) = v220;',
            219857: '*(float *)(this + 1616) = v221;',
            219858: '*(float *)(this + 1620) = v222;',
            219863: 'v16 = sub_534DC0(*(int **)(a2 + 40), v129, v212, v228, *v64, *v65);',
            219892: 'v98 = v220 - v18[89];',
            219894: 'v100 = v222 - v18[91];',
            219902: 'v174 = 0.0;',
            219903: 'sub_487D60(&v173);',
            219907: '*(float *)(this + 1216) = 0.0;',
            219916: 'v174 = v170;',
            219917: 'v172 = 0.0;',
            219936: ' + 1612), *(_DWORD *)(this + 1616), *(_DWORD *)(this + 1620));',
            219937: ' + 1624), *(_DWORD *)(this + 1628), *(_DWORD *)(this + 1632));',
            219960: 'v169 = 1.5;',
            219961: 'v164 = 1.5;',
            219975: 'sub_534DC0(*(int **)(a2 + 40), (float *)v165, v212, v228, *v58, *v59);',
            219977: 'v221 = *(float *)&v165[1];',
            220006: 'v89 = v21[89] - v220;',
            220008: 'v91 = v21[91] - v222;',
            220020: 'sub_487D60(&v166);',
            220029: 'v167 = v164;',
            220033: ' + 1612), *(_DWORD *)(this + 1616), *(_DWORD *)(this + 1620));',
            220034: ' + 1624), *(_DWORD *)(this + 1628), *(_DWORD *)(this + 1632));',
            214625: 'sub_53A3D0(*(_DWORD *)(v18 + 40));',
            214626: ' 1488) + 1276) = *(_DWORD *)(*(_DWORD *)(this + 1488) + 1272);',
            214627: 'sub_480650(*(int **)(this + 1488), 2);',
            214661: '*(_DWORD *)(this + 1744) = 6;',
            214684: 'if ( *(_DWORD *)(this + 1744) == 7 )',
            214727: 'if ( v1 == 17 )',
            214731: 'if ( *(_DWORD *)(this + 1744) == 8 && v12 != 0 )',
            214748: 'sub_53A3D0(*(_DWORD *)(v12 + 40));',
            214749: '*(_DWORD *)(*(_DWORD *)(v12 + 40) + 1744) = 6;',
            214752: 'sub_4D6650(this, *(_DWORD **)(this + 1256));',
            209991: 'sub_52CF00(this, 19, 17);',
            209992: 'if ( *(_DWORD *)(this + 1744) == 2 || *(_DWORD *)(this + 1744) == 7 )',
        },
    )


def scaled(drive, sc, record):
    for tag in LISTS:
        clip = drive[tag]
        out = keyframe(clip, sc.origins, sc.track_gaps)[-1]
        for h in (180, 200):
            width, factors = stretch(out, 3.75, h)
            a, b = contact(drive, tag, factors)
            q = shot(10, a, b, True)
            record(
                'block-stretch',
                tag,
                h,
                3.75,
                clip.key,
                out.key,
                number(out.origin.xyz[2]),
                number(out.ball.xyz[2]),
                number(width),
                fmt(factors),
                fmt(a),
                fmt(b),
                fmt(q.position),
            )
            yield row(tag, h, out.key, number(width), fmt(factors), fmt(q.position))


def report(c, route, drive, clips20, sc, record, check):
    verify(c)
    points = []
    for tag, code, short in product(LISTS, (10, 13), range(2)):
        a, b = contact(drive, tag)
        for r in (*range(9), None):
            v = power(r is not None, r)
            q = shot(code, a, b, r is not None, r)
            z = quantize(q, short)
            record(
                'block-contact',
                tag,
                code,
                int(r is not None),
                r,
                short,
                fmt(a),
                fmt(b),
                number(v.speed),
                number(v.y),
                *map(fmt, q[3:]),
                *map(fmt, z[3:]),
            )
            if tag == 'M' and code == 10 and not short and r in (0, 3, 6, None):
                points.append(
                    row(
                        '敗' if r is None else f'過，{r}…{r + 2}',
                        fmt(q.start),
                        fmt(q.position),
                        fmt(q.velocity),
                    )
                )
    rows = []
    for tag, will, power_on in product(LISTS, range(2), range(2)):
        for label, s in (('不按', 0), ('過零', 2), ('過一', 1), ('敗', 5)):
            for install in range(4, 8) if s else (None,):
                d, y, h, u, v, turn, t = trial(route, drive, clips20, tag, will, power_on, s, install)
                old_no = 17 if s and t.old < install else d.code if not s else None
                a = v or u
                e = t.effect
                out = state(e)
                key = (tag, d.value, d.code, label, install, install - 3 if s else None)
                record(
                    'block-s',
                    *key,
                    hx(d.site),
                    t.old,
                    old_no,
                    '只記' if t.old_hits else '未推到' if s else t.cause,
                    y and y.value,
                    y and y.tail,
                    hx(y.site if y else None),
                    v and y.value,
                    int(turn),
                    h.h120,
                    h.h124,
                    h.h232,
                    h.h101,
                    h.key,
                    h.flag,
                    h.node(7).mark,
                    h.node(7).credit,
                    a.b1360,
                    u.backup,
                )
                calls = (
                    t.old_hits
                    + int(stats(t.marker, a.me, True, 1, 0)[1])
                    + int(stats('BlockOk', t.after, True, 1, 0)[1] and t.after == 8)
                )
                changes = csv(f'{g}:{n}' for g, n in e.plays)
                record(
                    'block-save',
                    *key,
                    t.at,
                    t.marker,
                    t.cause,
                    hx(e.clear),
                    hx(e.issue),
                    calls,
                    int(e.retry),
                    t.after,
                    e.other,
                    changes,
                    csv(out.roles),
                    out.ball.key,
                    out.ball.prev,
                    out.ball.state,
                    out.ball.backup,
                )
                if tag == 'M' and not power_on and (not s or label != '過一' and install in (4, 7)):
                    rows.append(
                        row(
                            d.value,
                            label,
                            install or '—',
                            f'{t.marker} {t.at}',
                            t.cause,
                            changes or '—',
                            calls,
                            out.ball.key,
                            f'{out.ball.state}/{out.ball.backup}',
                        )
                    )
    document(
        'contact',
        '值 2 與值 7，按 S 後都可能變 8',
        [
            [
                '接[11:6](block-drive.md)。給 2/7 的位置 X=−6.75/−7.75、Y=Z=0，L+356 在負側，2 的 +12 也在 X=−6.75，+28 為 16384，單位縮放。這是指定取點時的輸入，不用 11:1 的曲線，亦不外推球員會站在那裡。',
                '',
                '## 不是照抄 BALL 的三個分量',
                '',
                '* `50134D/5013E5` 或 `501983/501A1B` 在 C2 取 `11:6` 的 `Block`。兩清單第 28 鍵；以 [Y 軸旋轉及平移](jumper-origin.md)計。C7+1612 的 X/Z 是 ORIGIN，**Y 換成 BALL**，不是兩個 Y 相加。正面時 C7+1212 取 ORIGIN，Y 為 0。背後不可照搬：另取 `BlockStart`，弱向量 `501C37` 先抄當時的 Y，`501C42` 清的只是方向的 Y。',
                '* 這裡限主抽過，沒走重投，號 10 或 13，背後旗 0。`50124F` 抽 75：過才 `501277` 取餘，從 L 指向 ORIGIN；三處 Z 修正扣的都是 0。敗不抽餘數，改從 ORIGIN 朝 L。`52D300/330` 也先抄兩向量給對方。下列為 M，第六、七欄均零。',
                *table('抽 75，餘數', 'C7+1212', 'C7+1612', 'C7+1624'),
                *points,
            ],
            [
                '`block-contact` 列 M/F 各 10 個分支和[兩種精度](block-relay.md)，不推背後、`546DD0` 和 `545D00`。若只回 2，要等 C7 的 `BlockIn`，這時才由 B.v56、v55 得到後兩向量。[BlockOut 不再排球](block-notices.md)。',
                '',
                '## 若保留起段時的縮放',
                '',
                '另算一次，不套到單位縮放例。`537CEC` 的 aux=1 臂先取 `ShootOut` 的兩條**局部** Z，`53B480` 量當時 C2+1212 到 L+356 的水平距離 d，給 3.75。`537F56` 交 C.v20 的三軸為 `(1,180/C2[+1224],d/(abs(Z根)+abs(Z球)))`。C 的 L243609 寫成 1.0，PE `537E90` 存的是距離，`537F32` 以它為分子。`47D770` 將三軸寫到 +36/40/44。',
                '',
                '如果到了問 `Block` 時仍讀這三軸，其餘輸入如前，這次再取第 28 鍵，`B3B810` 的乘數就不同。`block-stretch` 同列兩個通知的輸入，不能把 `ShootOut` 的 BALL 當作 +1612。',
                *table('清單', '+1224', 'ShootOut 鍵', 'Z 分母', '縮放', 'C7+1612'),
                *scaled(drive, sc, record),
            ],
            [
                '## 第 3 步改號的效果',
                '',
                'D 在第 2 步、Host 第一筆保留，第 3 步先套用，接著決定要不要按 S。2 仍是 11:6、角色 1，球 1，B+1360 初值 10000。K=2、F=0，7 本機；S13 關、S51 開。尾欄首抽取 0。「過零」為 `4E90F0` 抽 50 過、尾 0；敗回 5。下表 M、號 10。次筆步是**第二筆套用**，不改按鍵步。',
                *table('首值', '按 S', '次筆步', '決定通知與步', '分支', '改 2', 'v89 次', '球鍵', '主/備'),
                *rows,
            ],
            [
                '* 尚未收到第一筆時，暫號 6 就在 25 名單上。此表則在 [50CEC0](block-apply.md) 已套用、+1844=0 後才按。只要 S 走到 `4E90F0` 的匹配分支，先寫 `19:17`，**原本正在播的仍是 10/13**。7 的首次 2/7 已清 B+1360、備在 +2196；第二筆若 5 就抄回，當前值歸零。',
                '* 10 的 `BlockIn` 是第 5 推（步 7），13 是第 4 推（步 6）。另給 13 且步 7 才換段，步 6 仍可因 2/7 呼 v89，卻因當前號 17 **不排 2、不改投**。17 的 `CatchIn` 和 `BlockOk` 同在第 3 推；若值 8，當步排 1、授球給 7，並寫**對方** +1744=6，還可再呼 v89。`hits` 只數到決定通知那一步結束。',
                '* 每列在原 `ShootOut` 第 10 推前截止，無其他人動作。截球是從 **1 切到 1**，看主/備不能知道鍵已換；也不是把 `A2613A` 的換側當成授球。沒按 S、回 7 的改投只列進入點，+1360 後續見 [1242](block-retry.md)。`block-s` 中 B+1360 截在最後一次 1008 套用。',
            ],
        ],
        check,
    )
