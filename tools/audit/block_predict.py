"""Q time is from the defender's list. Sample the shooter's keys and write that result to the shared solution."""

from collections import Counter
from itertools import product
from math import acos, sin
from typing import NamedTuple

from block_probe import document
from block_range import BEHIND, CENTER, FRONT, band
from board_origin import keyframe
from board_relay import NEGATIVE
from client import instructions, require, row, table
from client import single as f
from creation_ui import witnesses
from jumper_curve import sample, show
from jumper_origin import UNIT, reflect, sector, turn, world
from jumper_pool import lookup
from opening_probe import string
from passing_probe import CHAR, hx, slots
from passing_ranges import neighbor
from passing_timing import LISTS
from releases import query_time
from solutions import SET, manifest
from steal_probe import flat, number
from step_probe import reals
from step_spatial import degrees, diff, dot, fmt, length, plus, scale, unit, vec

TABLES = {
    'block-key': 'no list clip offset frames ratio position key rootOffset rootFirst origin ballOffset ballFirst ball rootWorld ballWorld input88',
    'block-query': 'no list block edge t QIn QOut u negative tooLate',
    'block-predict': 'no actor list block t sector tag QIn QOut u write88 kind segment status raw C1432 C1212',
    'block-correct': 'case C1212 d angleR angleS side canAdjust route askVA t u write1432 after1212 value',
}
QUERIES = (8, 9, 10, 13, 15, 16, 18, 19)


class Delay(NamedTuple):
    inside: float
    out: float
    time: float
    late: bool


class Target(NamedTuple):
    origin: tuple
    ball: tuple
    anchor: tuple


class Fix(NamedTuple):
    gap: float
    rim: float
    shooter: float
    side: float
    fit: bool


class Aim(NamedTuple):
    point: tuple
    saved: tuple | None
    yaw: int | None


def delay(inside, out, t):
    qi, qo = query_time(inside), query_time(out)
    return Delay(qi, qo, f(qi - (qo - f(t))), qo <= f(t))


def ask(shooters, clips20, no, tag, block, t):
    return delay(clips20.logic[block, tag].event_time('BlockIn'), shooters[no, tag].event_time('ShootOut'), t)


def read(s, center=CENTER, goal=NEGATIVE, scale=UNIT):
    yaw = turn(center, goal)[1]
    origin, ball = (world(center, yaw, scale, k.xyz) for k in (s.origin, s.ball))
    return Target(origin, ball, (ball[0], f(ball[1] + origin[1]), ball[2]))


def correction(x, center=CENTER, goal=NEGATIVE):
    """53E650. Only the angle pair drops the defender's Y unconditionally."""
    s, g = flat(center), flat(goal)
    a, z = diff(g, s), diff(vec(x), s)
    r = degrees(flat(diff(vec(x), g)), diff(s, g))
    q = degrees(a, flat(z))
    h = f(dot(unit(z), unit(a)))
    require(-1 <= h <= 1, '53DFD0: finite acos')
    side = f(f(sin(f(acos(h)))) * length(z))
    d = length(flat(z))
    return Fix(d, r, q, side, d < 3 and r < 90 and q < 90 and side < 3)


def position(x, prediction, *, path='主門', center=CENTER, goal=NEGATIVE, back=False, no=1):
    """Only known writes. None for +1432 or yaw means no new value from this path."""
    x = vec(x)
    center = vec(center)

    def facing(p):
        return turn(p, center)[1]

    if path in ('映射', '門外') and not correction(x, center, goal).fit:
        return Aim(x, None, facing(x) if path == '映射' else None)
    if path in ('映射', '太晚'):
        u = plus(center, unit(flat(diff(vec(goal), center))))
        return Aim(u, None, facing(x) if path == '映射' or not back else None)
    require(path in ('主門', '門外') and prediction is not None, 'need a written prediction')
    saved = vec(prediction)
    q = flat(saved)
    if path == '門外' or no == 142:
        q = plus(x, unit(diff(q, x)))
        if path == '主門':
            saved = q[0], saved[1], q[2]
    elif back:
        q = plus(q, scale(unit(diff(x, q)), 0.5))
    return Aim(q, saved, None if back else facing(q))


def verify(c):
    slots(c, CHAR, {32: 0x47C750, 40: 0x47CCC0})
    for base, p, q, r, s, w, z in (
        (0x4F9830, 0x4F9881, 0x4F9964, 0x4F998D, 0x4F99EB, 0x4F9A14, 0x4F9ACA),
        (0x4FC127, 0x4FC178, 0x4FC1E0, 0x4FC209, 0x4FC267, 0x4FC290, 0x4FC346),
    ):
        require(
            [string(c, pc) for pc in (base, p, q, r, s, w)]
            == ['BlockIn', 'ShootOut', 'ShootOut', 'BALL', 'ShootOut', 'ORIGIN'],
            'Q and position arguments',
        )
        instructions(c, {z: 'call 0x5dde50'})
    instructions(
        c,
        {
            0x534D65: 'call 0xb3b450',
            0x534D70: 'fadd qword ptr [0x107dda8]',
            0x534E0D: 'call 0x43e550',
            0x534E49: 'mov edx, dword ptr [ecx + 0x600]',
            0x534E57: 'call 0xb3b080',
            0x534E8E: 'call 0xb3b810',
            0x4F986F: 'call 0x534cf0',
            0x4F98C2: 'call 0x534cf0',
            0x4F9905: 'fld dword ptr [ebp - 0x144]',
            0x4F990B: 'fsub dword ptr [ebp - 0x24]',
            0x4F990E: 'fsubr dword ptr [ebp - 0x14c]',
            0x4F9914: 'fstp dword ptr [ebp - 0x134]',
            0x4F991A: 'fld dword ptr [ebp - 0x24]',
            0x4F991D: 'fld dword ptr [ebp - 0x144]',
            0x4F9923: 'fcompp',
            0x4F9927: 'test ah, 0x41',
            0x4F992A: 'jne 0x4f9e81',
            0x4F99DB: 'call 0x534dc0',
            0x4F9A62: 'call 0x534dc0',
            0x4F9A78: 'fadd dword ptr [ebp - 0x198]',
            0x4F9A90: 'cmp dword ptr [edx + 0x518], 0',
            0x4F9A97: 'je 0x4f9af7',
            0x4F9AD7: 'fld dword ptr [ebp - 0x134]',
            0x4F9AF2: 'call 0x5de030',
            0x4F9AFD: 'add ecx, 0x598',
            0x4F9B09: 'mov dword ptr [ecx], edx',
            0x4F9B11: 'mov dword ptr [ecx + 4], eax',
            0x4F9B1A: 'mov dword ptr [ecx + 8], edx',
            0x4F9B1D: 'fldz',
            0x4F9B1F: 'fstp dword ptr [ebp - 0x18c]',
            0x4F9B33: 'cmp eax, 0x8e',
            0x4F9B7C: 'call 0x477f30',
            0x4F9B87: 'call 0x487d60',
            0x4F9C2B: 'add eax, 0x598',
            0x4F9CE8: 'add edx, 0x598',
            0x4F9D0D: 'cmp dword ptr [ebp - 0x78], 0',
            0x4F9D31: 'call 0x477f30',
            0x4F9D3C: 'call 0x487d60',
            0x4F9D41: 'fld dword ptr [0x107a8e8]',
            0x4F9E1F: 'add eax, 0x4bc',
            0x4F9E42: 'jne 0x4f9e7c',
            0x4F9E6E: 'call eax',
            0x4F9E76: 'fstp dword ptr [ecx + 0x428]',
            0x4F9ECE: 'call 0x53a510',
            0x4F9F40: 'call 0x487cb0',
            0x4F9F49: 'jne 0x4f9f83',
            0x4F9F75: 'call eax',
            0x4F9F89: 'add edx, 0x4bc',
            0x4F9FAF: 'mov dword ptr [ecx + 0x6d0], 0',
        },
    )
    instructions(
        c,
        {
            0x5DDE5A: 'add eax, 0x58',
            0x5DDE74: 'call 0x5544c0',
            0x5DDE7E: 'jne 0x5dde8e',
            0x5DDE86: 'fchs',
            0x5DDE8B: 'fstp dword ptr [edx + 0x58]',
            0x5DE048: 'fld dword ptr [eax + 4]',
            0x5DE04B: 'fcompp',
            0x5DE052: 'jp 0x5de127',
            0x5DE130: 'fstp dword ptr [ebp - 0xc]',
            0x5DE135: 'fstp dword ptr [ebp - 0x10]',
            0x5DE1D6: 'fadd dword ptr [edx]',
            0x5DE1DE: 'fld dword ptr [ebp + 8]',
            0x5DE1E5: 'test ah, 0x41',
            0x5DE1E8: 'jp 0x5de5ff',
            0x5DE1EE: 'fld dword ptr [ebp + 8]',
            0x5DE1F1: 'fsub dword ptr [ebp - 0x10]',
            0x5DE1F4: 'fstp dword ptr [ebp - 0x24]',
            0x5DE1FD: 'fmul dword ptr [ebp - 0x24]',
            0x5DE200: 'fmul dword ptr [ebp - 0x24]',
            0x5DE56E: 'fdiv qword ptr [0x111e350]',
            0x5DE583: 'fdiv dword ptr [ebp - 0x9c]',
            0x5DE595: 'fcomp qword ptr [0x111e330]',
            0x5DE5B6: 'fld dword ptr [edx + 0x5c]',
            0x5DE5F4: 'fchs',
        },
    )
    instructions(
        c,
        {
            0x4F851E: 'mov byte ptr [ebp - 0x2d], 0xf',
            0x4F852D: 'mov byte ptr [ebp - 0x2d], 0x10',
            0x4F8579: 'call 0x53a510',
            0x4F8581: 'fcomp qword ptr [0x111e348]',
            0x4F858C: 'jp 0x4f86f9',
            0x4F8593: 'fld dword ptr [0x107e41c]',
            0x4F85FF: 'call 0x53e650',
            0x4F8609: 'je 0x4f86f9',
            0x4F865D: 'call 0x53a510',
            0x4F86CF: 'call 0x487cb0',
            0x4F86DA: 'add eax, 0x4bc',
            0x4F8723: 'call eax',
            0x4FC091: 'call 0x53a510',
            0x4FC099: 'fcomp qword ptr [0x111e348]',
            0x4FC0A4: 'jp 0x4fc4c6',
            0x4FC0AB: 'fld dword ptr [0x107e41c]',
            0x4FC117: 'call 0x53e650',
            0x4FC121: 'je 0x4fc4c6',
            0x4FC166: 'call 0x534cf0',
            0x4FC1B9: 'call 0x534cf0',
            0x4FC1D1: 'fsub dword ptr [ebp - 0x24]',
            0x4FC1D4: 'fsubr dword ptr [ebp - 0x280]',
            0x4FC257: 'call 0x534dc0',
            0x4FC2DE: 'call 0x534dc0',
            0x4FC2F4: 'fadd dword ptr [ebp - 0x268]',
            0x4FC30C: 'cmp dword ptr [eax + 0x518], 0',
            0x4FC313: 'je 0x4fc373',
            0x4FC36E: 'call 0x5de030',
            0x4FC379: 'add edx, 0x598',
            0x4FC3DF: 'call 0x477f30',
            0x4FC3EA: 'call 0x487d60',
            0x4FC468: 'add ecx, 0x4bc',
            0x4FC4C0: 'fstp dword ptr [eax + 0x428]',
            0x4FC4CC: 'mov dword ptr [ecx + 0x6d0], 0',
            0x53E6A8: 'call 0x53dfd0',
            0x53E6FF: 'call 0x53df30',
            0x53E756: 'call 0x53df30',
            0x53E764: 'je 0x53e786',
            0x53E76C: 'je 0x53e786',
            0x53E77B: 'jne 0x53e786',
            0x53DF60: 'fstp dword ptr [ebp - 0x1c]',
            0x53DF65: 'fstp dword ptr [ebp - 0x10]',
            0x53DF90: 'call 0xfe0eb6',
            0x53DFBD: 'test ah, 0x41',
        },
    )
    reals(c, {0x534D70: f(0.1), 0x4F9D41: 0.5, 0x4F8581: 3, 0x4F8593: 3, 0x4FC099: 3, 0x4FC0AB: 3})
    witnesses(
        c,
        {
            216587: 'if ( v329 < 3.0',
            216620: ', _DWORD, _DWORD, _DWORD))*(_DWORD *)(*(_DWORD *)this + 160))(',
            217016: 'v298 = v292 - ((double)*(float *)&v294 - *(float *)&v327);',
            217017: 'if ( *(float *)&v294 <= (double)*(float *)&v327 )',
            217065: 'sub_534DC0(*(int **)(a2 + 40), (float *)&v271, v319, v332, *v57, *v58);',
            217071: 'sub_534DC0(*(int **)(a2 + 40), (float *)v274, v319, v332, *v55, *v56);',
            217073: '*(float *)&v272 = *(float *)&v272 + *(float *)&v274[1];',
            217077: 'RD *)(*(_DWORD *)(this + 1488) + 1304), v298, (float *)&v275);',
            217082: 'v276 = 0.0;',
            217122: 'sub_477F30((float *)(this + 1212), v262, (float *)&v275);',
            217144: 'if ( v311 == 0 )',
            217712: 'if ( v329 < 3.0',
            217733: 'v243 = v233 - ((double)v237 - *(float *)&v327);',
            217750: 'RD *)(*(_DWORD *)(this + 1488) + 1304), v243, (float *)&v240);',
            217774: '*(_DWORD *)(this + 1744) = 0;',
            246424: 'return a10 > (double)v15;',
            246450: 'return (float)((double)v10 * v15);',
            246638: 'return v14 && v12 && a10 > (double)v13;',
            330561: 'if ( *(float *)(this + 4) >= (double)a2 )',
            330575: 'if ( a2 <= (double)v59 )',
            330577: 'v55 = a2 - v58;',
            330578: '*a3 = (double)v61[1] * v55 * v55 + (double)v61[2] * v55 + v61[3];',
        },
    )


def report(c, route, sc, shooters, clips20, out_shots, out_gaps, pool, record, check):
    verify(c)
    grid, _ = manifest(sc.game_config[SET])
    targets = {}
    mismatch = []
    counts = Counter()
    for (n, tag), clip in shooters.items():
        require(route.classes[n] == 1 and n not in route.mapping, 'outside mapping')
        s = keyframe(clip, out_shots, out_gaps)[-1]
        target = read(s)
        targets[n, tag] = target
        if s.fraction != s.origin.first or s.fraction != s.ball.first:
            mismatch.append((n, tag))
        record(
            'block-key',
            n,
            tag,
            clip.key,
            s.event_offset,
            s.frames,
            number(s.fraction),
            number(s.position),
            s.key,
            s.origin.offset,
            number(s.origin.first),
            fmt(s.origin.xyz),
            s.ball.offset,
            number(s.ball.first),
            fmt(s.ball.xyz),
            *map(fmt, target),
        )
        b = band(n, sn=clip.event_time('SnJump'))
        for code, (label, t) in product(QUERIES, (('早後', neighbor(b.start, 1)), ('晚界', b.end))):
            d = ask(shooters, clips20, n, tag, code, t)
            counts[label, '負'] += d.time < 0
            counts[label, '晚'] += d.late
            record(
                'block-query', n, tag, code, label, number(t), *map(number, d[:3]), int(d.time < 0), int(d.late)
            )
    require(mismatch == [(15, 'F')], 'key first floats')
    rows = table('投者', '查詢者', '號', 't', 'Q入', 'Q出', 'u', '寫入 C+1432')
    for n, actor, tag, code, t, success in product(
        (1, 14, 15, 148, 142), LISTS, LISTS, (8, 9, 10, 13, 18, 19), (0.125, 0.25, f(0.3)), (0, 1)
    ):
        target = targets[n, actor]
        sec = sector(grid, target.origin, True).index
        v = lookup(pool, sec, success, 0)
        require(v is not None, 'example solution')
        d = ask(shooters, clips20, n, tag, code, t)
        q = None if d.late else sample(v, d.time, target.anchor, True, allow_negative=True)
        require(not q or q.ok, 'explicit finite position')
        aim = position(FRONT, q.point if q else None, path='太晚' if d.late else '主門', no=n)
        record(
            'block-predict',
            n,
            actor,
            tag,
            code,
            number(t),
            sec,
            v.tag,
            *map(number, d[:3]),
            show(reflect(target.anchor, True) if q else None),
            q.kind if q else '',
            q.segment if q else None,
            int(q.ok) if q else None,
            show(q.raw if q else None),
            show(aim.saved),
            fmt(aim.point),
        )
        if (
            actor == 'M'
            and success
            and code in (8, 9)
            and (
                n == 1
                and t == 0.25
                or tag == 'M'
                and code == 8
                and ((n in (14, 142) and t == 0.25) or (n == 148 and t == f(0.3)))
            )
        ):
            rows.append(
                row(f'11:{n} {actor}', tag, code, number(t), *map(number, d[:3]), show(aim.saved) or '沒刷新')
            )
    fix = table('位置', 'd', '框角', '投者角', '兩角及側距', '主門外 C+1212')
    for label, x in [
        ('近', FRONT),
        ('背', BEHIND),
        ('側', (-6.75, 0, 1)),
        ('過近', (-7, 0, 0)),
        ('恰三', (-9.75, 0, 0)),
        ('斜上', (-8, 3, 1)),
    ]:
        a = correction(x)
        for path in ('映射', '門外'):
            t = 0.5
            d = ask(shooters, clips20, 1, 'M', 8, t) if path == '門外' and a.fit else None
            v = sample(lookup(pool, 13, 1, 0), d.time, targets[1, 'M'].anchor, True).point if d else None
            aim = position(x, v, path=path)
            record(
                'block-correct',
                label,
                fmt(x),
                *map(number, a[:4]),
                int(a.fit),
                path,
                hx(0x4FC36E if d else None),
                number(t),
                number(d.time if d else None),
                show(aim.saved),
                fmt(aim.point),
                0,
            )
            if path == '門外':
                fix.append(row(label, *map(number, a[:3]), '過' if a.fit else '退', fmt(aim.point)))
    document(
        'predict',
        '拿哪一段的時間，查誰的 BALL？',
        [
            [
                '## 一人查秒，另一人取骨軌',
                '',
                '主門內：`4F986F` 問防守者的 `19:候選` BlockIn，`4F98C2` **也拿防守者的清單**問投者組號的 ShootOut。`u=f(Q入−(Q出−t))`，Q=`f(f(段秒)+.1f)`。這裡沒有問 BlockOut，更沒有等到 BlockIn 通知。',
                '',
                '下表另給 2 的世界矩陣：中心 (−6.75,0,0)、旋轉碼 16384、單位縮放，B+1304 指向[對應 sector](jumper-origin.md)第一條 success，負側。僅比較**進到這些指令**時的值，不推測所有輸入都能在該時刻仍然 +1737 非零。',
                *rows,
            ],
            [
                f'* `block-query`：88 個實段選擇×8 候選，每端 704 列。取時間早界後一格／晚界，u<0 分別 {counts["早後", "負"]}／{counts["晚界", "負"]}，t≥Q出 分別 {counts["早後", "晚"]}／{counts["晚界", "晚"]}。前者仍可進 `5DE030`，`5DE1EE` 直接算有號局部秒，沒夾 0；**後者** `4F9E81` 改站投者往框一單位、清值，不刷新 +1432。',
                '* 其餘由 `4F99DB/4F9A62` 在**投者**查 ShootOut 的 BALL 和 ORIGIN。兩者經 `B3B810`；BALL 只加 ORIGIN 的 Y。`4F9ACA` 寫解 +88，負側反 X，`4F9AF2` 以 u 讀回世界點；沒檢回值就複到 C+1432。未給解會跳過兩個呼叫，不填造座標。',
                '* 一般把點壓地給 C+1212，背後旗再朝原來位置移 .5；142 從原位朝壓地點走一單位，並以新 XZ 蓋 +1432 的 XZ。沒背後旗時 v40 朝投者。另 76/78/80/82/88/90/92/94 在算完向量後還有轉向。',
                '* `block-key` 由檔內事件比例×幀數四捨五入，核對 61 軌與位移。11:15 F 的兩軌第 23 鍵首 float 為 .4893617，事件為 .48979592，乘 47 仍選第 23 鍵。**不以兩個 float 相等找鍵**。',
            ],
            [
                '## 主門外也可能改位置',
                '',
                '`4FC049` 先要 d<3；`53E650` 看投者與框兩端的 XZ 角各 <90°、`53DFD0` 側距 <3。側距的防守者高度未強清。若過，雖然值 0，仍問兩個 Q、取骨軌、寫解，再朝壓地點走一單位。此路**沒有** t≥Q出 時的分流。下表 t=.5、11:1、19:8、M、success 0；只試門外分支。映射早退（如 11:2）若同樣過這個範圍，則直接站投者往框一單位，不查這兩個 Q。',
                *fix,
            ],
        ],
        check,
    )
    return targets
