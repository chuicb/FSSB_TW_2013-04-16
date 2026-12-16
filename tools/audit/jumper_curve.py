"""Finite 5DE030 probes. No client execution, transforms beyond the specified X flip or physics engine."""

from collections import Counter
from itertools import product
from math import isfinite
from typing import NamedTuple

from client import instructions, require, row, single, table
from creation_ui import witnesses
from jumper_origin import CENTER, GOAL, UNIT, reflect, world
from jumper_pool import lookup
from jumper_probe import document
from passing_ranges import neighbor
from steal_probe import flat, number
from step_probe import reals
from step_spatial import ZERO, diff, fmt, length, plus, scale, vec

TABLES = {
    'jumper-sample': 'sector list index time point t kind segment u dt apex xzWeight yWeight status raw world cache76',
    'jumper-correction': 'pose sector list index mirror input stored88 t kind raw world cache64 cache76',
    'jumper-seams': 'sector list index segments time cumulative below above atTime afterTime',
}


class Sample(NamedTuple):
    kind: str
    ok: bool | None
    point: tuple | None
    raw: tuple | None = None
    segment: int | None = None
    u: float | None = None
    apex: float | None = None
    xz: float | None = None
    y: float | None = None
    cache64: tuple | None = None
    cache76: tuple | None = None


def axes(segment):
    values = tuple(map(single, segment.coefficients))
    return zip(values[::3], values[1::3], values[2::3], strict=True)


def evaluate(segment, u):
    return vec(a * u * u + b * u + d for a, b, d in axes(segment))


def after(item, u):
    g = scale((0, single(-9.8), 0), single(u * 0.5 * u))
    return plus(plus(g, scale(vec(item.exit_velocity), u)), vec(item.finish))


def air(item, anchor, goal, raw, ratio):
    """Canonical XYZ. 5DE3FA and 5DE406 give the two vectors the same Y before subtraction."""
    start, finish = vec(item.start), vec(item.finish)
    target = flat(goal)
    fin = diff(flat(finish), target)
    radius = length(diff(flat(start), target))
    require(radius > 0, 'air: zero starting radius')
    x, _, z = scale(diff(flat(anchor), target), single(length(fin) / radius))
    adjust = (x, finish[1], z)
    delta = diff(adjust, (fin[0], finish[1], fin[2]))
    offset = diff(anchor, start)
    return plus(raw, diff(offset, scale(diff(offset, delta), ratio))), adjust


def sample(item, t, origin=ZERO, mirror=False, *, goal=GOAL, previous=None, allow_negative=False):
    """Supply the world release (before 5DDE50) and a canonical goal. Mirrors stay fixed in one probe."""
    t = single(t)
    # 4F9AF2 can ask before zero: 5DE030 checks the upper bound only. Other probes keep their guard.
    require(isfinite(t) and (allow_negative or t >= 0), 'unsupported sample time')
    limit = single(item.duration)
    if t > limit:
        u = single(t - limit)
        p = after(item, u)
        return Sample('外推', False, reflect(p, mirror), p, u=u)
    prior = 0.0
    for i, q in enumerate(item.segments):
        if t > q.total32:
            prior = q.total32
            continue
        u = single(t - prior)
        p = evaluate(q, u)
        if i and not item.air:
            return Sample('後段', True, reflect(p, mirror), p, i, u)
        dt = single(q.dt)
        if not dt:
            return Sample('零長', None, None, p, i, u)
        ratio = single(u / dt)
        anchor = reflect(vec(origin), mirror)
        if item.air:
            v, adjust = air(item, anchor, goal, p, ratio)
            return Sample('air', True, reflect(v, mirror), p, i, u, cache64=adjust, cache76=v)
        _, (a, b, _), _ = axes(q)
        require(a and b, 'nonzero vertical coefficients for first segment')
        apex = single(-b / 2 / a)
        g = single(u / apex)
        xz = single(1 - ratio)
        weight = 1 - g if g <= 1 else 0.0
        origin0 = vec(item.start)
        x, _, z = plus(p, scale(diff(anchor, origin0), xz))
        y = single((anchor[1] - origin0[1]) * weight + p[1])
        return Sample('首段', True, reflect((x, y, z), mirror), p, i, u, apex, xz, weight)
    # No segment: do not fabricate a position; X alone may be negated in the destination.
    old = reflect(vec(previous), mirror) if previous is not None else None
    return Sample('空白', False, old)


def marker(origin):
    return world(CENTER, 0, UNIT, origin[1].ball.xyz)


def show(v):
    return fmt(v) if v is not None else ''


def verify(c):
    instructions(
        c,
        {
            0x552F0A: 'call 0x5dbcd0',
            0x552F53: 'call 0x5dbdd0',
            0x5530E8: 'call 0x5dbcd0',
            0x55314C: 'call 0x5dbdd0',
            0x5DBD0E: 'add eax, 0x40',
            0x5DBD22: 'fldz',
            0x5DBD24: 'fstp dword ptr [ebp - 0x18]',
            0x5DBD27: 'fldz',
            0x5DBD29: 'fstp dword ptr [ebp - 0x14]',
            0x5DBD2C: 'fldz',
            0x5DBD2E: 'fstp dword ptr [ebp - 0x10]',
            0x5DBD31: 'mov edx, dword ptr [ebp - 0x38]',
            0x5DBD34: 'add edx, 0x58',
            0x5DBD37: 'mov eax, dword ptr [ebp - 0x18]',
            0x5DBD3A: 'mov dword ptr [edx], eax',
            0x5DBD3C: 'mov ecx, dword ptr [ebp - 0x14]',
            0x5DBD3F: 'mov dword ptr [edx + 4], ecx',
            0x5DBD42: 'mov eax, dword ptr [ebp - 0x10]',
            0x5DBD45: 'mov dword ptr [edx + 8], eax',
            0x5DBE0E: 'call 0x5ddff0',
            0x5DBE41: 'mov dword ptr [eax + 0x64], ecx',
            0x5DBF79: 'add eax, 0x10',
            0x5DC10A: 'add eax, 0x1c',
            0x5DC710: 'add eax, 0x28',
            0x5DC8DE: 'add eax, 0x34',
            0x5DDFFF: 'call 0x555fe0',
            0x5DE009: 'fstp dword ptr [eax + 4]',
            0x5DDE5A: 'add eax, 0x58',
            0x5DDE60: 'mov dword ptr [eax], ecx',
            0x5DDE65: 'mov dword ptr [eax + 4], edx',
            0x5DDE6B: 'mov dword ptr [eax + 8], ecx',
            0x5DDE74: 'call 0x5544c0',
            0x5DDE7E: 'jne 0x5dde8e',
            0x5DDE86: 'fchs',
            0x5DDE8B: 'fstp dword ptr [edx + 0x58]',
            0x551569: 'mov byte ptr [ecx + 0x28], 1',
            0x55156D: 'fld dword ptr [0x1079e74]',
            0x551576: 'fld dword ptr [0x1079e70]',
            0x55445F: 'mov byte ptr [eax + 0x28], cl',
            0x554475: 'call 0x447ef0',
            0x55447D: 'add ecx, 0x2c',
            0x55449D: 'call 0x447f20',
            0x5544A5: 'add edx, 0x2c',
            0x5544CA: 'mov al, byte ptr [eax + 0x28]',
            0x5544EA: 'add eax, 0x2c',
        },
    )
    instructions(
        c,
        {
            0x5DE03F: 'fld dword ptr [ebp + 8]',
            0x5DE048: 'fld dword ptr [eax + 4]',
            0x5DE04B: 'fcompp',
            0x5DE04F: 'test ah, 5',
            0x5DE052: 'jp 0x5de127',
            0x5DE061: 'fsub dword ptr [ecx + 4]',
            0x5DE064: 'fstp dword ptr [ebp - 0x20]',
            0x5DE06C: 'fld dword ptr [0x1079e80]',
            0x5DE09F: 'add ecx, 0x34',
            0x5DE0A2: 'call 0x487c60',
            0x5DE0B6: 'fmul qword ptr [0x107ab40]',
            0x5DE0BC: 'fmul dword ptr [ebp - 0x20]',
            0x5DE0BF: 'fstp dword ptr [ebp - 0x230]',
            0x5DE0D6: 'call 0x4e0eb0',
            0x5DE0E0: 'call 0x487cb0',
            0x5DE0E7: 'call 0x487cb0',
            0x5DE108: 'call 0x5544c0',
            0x5DE119: 'fchs',
            0x5DE120: 'xor al, al',
            0x5DE130: 'fstp dword ptr [ebp - 0xc]',
            0x5DE135: 'fstp dword ptr [ebp - 0x10]',
            0x5DE1C1: 'je 0x5de60a',
            0x5DE1CA: 'add ecx, 8',
            0x5DE1D6: 'fadd dword ptr [edx]',
            0x5DE1D8: 'fstp dword ptr [ebp - 0xc]',
            0x5DE1DB: 'fld dword ptr [ebp - 0xc]',
            0x5DE1DE: 'fld dword ptr [ebp + 8]',
            0x5DE1E1: 'fcompp',
            0x5DE1E3: 'fnstsw ax',
            0x5DE1E5: 'test ah, 0x41',
            0x5DE1E8: 'jp 0x5de5ff',
            0x5DE1EE: 'fld dword ptr [ebp + 8]',
            0x5DE1F1: 'fsub dword ptr [ebp - 0x10]',
            0x5DE1F4: 'fstp dword ptr [ebp - 0x24]',
            0x5DE1FA: 'fld dword ptr [eax + 4]',
            0x5DE1FD: 'fmul dword ptr [ebp - 0x24]',
            0x5DE200: 'fmul dword ptr [ebp - 0x24]',
            0x5DE206: 'fld dword ptr [ecx + 8]',
            0x5DE209: 'fmul dword ptr [ebp - 0x24]',
            0x5DE20C: 'faddp st(1)',
            0x5DE211: 'fadd dword ptr [edx + 0xc]',
            0x5DE217: 'fstp dword ptr [eax]',
            0x5DE21C: 'fld dword ptr [ecx + 0x10]',
            0x5DE228: 'fld dword ptr [edx + 0x14]',
            0x5DE233: 'fadd dword ptr [eax + 0x18]',
            0x5DE239: 'fstp dword ptr [ecx + 4]',
            0x5DE23F: 'fld dword ptr [edx + 0x1c]',
            0x5DE24B: 'fld dword ptr [eax + 0x20]',
            0x5DE256: 'fadd dword ptr [ecx + 0x24]',
            0x5DE25C: 'fstp dword ptr [edx + 8]',
            0x5DE265: 'call 0x5ded00',
            0x5DE26F: 'je 0x5de4b3',
        },
    )
    instructions(
        c,
        {
            0x5DE27E: 'call 0x5544e0',
            0x5DE29D: 'call 0x5544c0',
            0x5DE2AC: 'fchs',
            0x5DE2BC: 'fld dword ptr [edx + 0x10]',
            0x5DE2CB: 'fld dword ptr [eax + 0x18]',
            0x5DE2F1: 'fld dword ptr [ecx + 0x58]',
            0x5DE300: 'fld dword ptr [edx + 0x60]',
            0x5DE326: 'fld dword ptr [eax + 0x28]',
            0x5DE335: 'fld dword ptr [ecx + 0x30]',
            0x5DE36C: 'call 0x477f30',
            0x5DE37C: 'call 0x477f30',
            0x5DE38F: 'call 0x477f30',
            0x5DE397: 'call 0x487d10',
            0x5DE39F: 'fstp qword ptr [ebp - 0x238]',
            0x5DE3A5: 'call 0x487d10',
            0x5DE3AA: 'fdivr qword ptr [ebp - 0x238]',
            0x5DE3B0: 'fstp dword ptr [ebp - 0x23c]',
            0x5DE3CD: 'call 0x487c60',
            0x5DE3D8: 'add ecx, 0x40',
            0x5DE3FA: 'fstp dword ptr [ecx + 0x44]',
            0x5DE406: 'fstp dword ptr [ebp - 0x78]',
            0x5DE41D: 'call 0x477f30',
            0x5DE428: 'fdiv dword ptr [eax]',
            0x5DE42A: 'fstp dword ptr [ebp - 0x4c]',
            0x5DE433: 'add ecx, 0x10',
            0x5DE441: 'add ecx, 0x58',
            0x5DE444: 'call 0x477f30',
            0x5DE457: 'call 0x477f30',
            0x5DE46D: 'call 0x487c60',
            0x5DE47D: 'call 0x477f30',
            0x5DE48D: 'call 0x478250',
            0x5DE49B: 'add eax, 0x4c',
            0x5DE4A0: 'mov dword ptr [eax], ecx',
            0x5DE4A5: 'mov dword ptr [eax + 4], ecx',
            0x5DE4AB: 'mov dword ptr [eax + 8], edx',
            0x5DE4AE: 'jmp 0x5de5da',
            0x487D45: 'call 0xb33bf0',
            0x487D4D: 'fstp dword ptr [ebp - 8]',
            0x478264: 'fstp dword ptr [edx]',
            0x478275: 'fstp dword ptr [edx + 4]',
            0x478287: 'fstp dword ptr [edx + 8]',
        },
    )
    instructions(
        c,
        {
            0x5DE4E1: 'cmp edx, dword ptr [ebp - 0x120]',
            0x5DE4EF: 'je 0x5de5da',
            0x5DE4FB: 'fstp dword ptr [ebp - 0xa4]',
            0x5DE501: 'fld dword ptr [ebp - 0x24]',
            0x5DE507: 'fdiv dword ptr [eax]',
            0x5DE509: 'fstp dword ptr [ebp - 0xa0]',
            0x5DE515: 'fld1',
            0x5DE517: 'fsubrp st(1)',
            0x5DE519: 'fstp dword ptr [ebp - 0x240]',
            0x5DE536: 'add edx, 0x10',
            0x5DE547: 'add ecx, 0x58',
            0x5DE54A: 'call 0x477f30',
            0x5DE551: 'call 0x487c60',
            0x5DE561: 'call 0x478250',
            0x5DE569: 'fld dword ptr [edx + 0x14]',
            0x5DE56C: 'fchs',
            0x5DE56E: 'fdiv qword ptr [0x111e350]',
            0x5DE577: 'fdiv dword ptr [eax + 0x10]',
            0x5DE57A: 'fstp dword ptr [ebp - 0x9c]',
            0x5DE583: 'fdiv dword ptr [ebp - 0x9c]',
            0x5DE589: 'fstp dword ptr [ebp - 0x98]',
            0x5DE595: 'fcomp qword ptr [0x111e330]',
            0x5DE59D: 'test ah, 0x41',
            0x5DE5A0: 'jne 0x5de5b0',
            0x5DE5AB: 'fstp dword ptr [ecx + 4]',
            0x5DE5B6: 'fld dword ptr [edx + 0x5c]',
            0x5DE5BF: 'fsub dword ptr [eax + 0x14]',
            0x5DE5CA: 'fsubrp st(1)',
            0x5DE5CC: 'fmulp st(1)',
            0x5DE5CE: 'fadd dword ptr [ebp - 0xa4]',
            0x5DE5D7: 'fstp dword ptr [ecx + 4]',
            0x5DE5E3: 'call 0x5544c0',
            0x5DE5F4: 'fchs',
            0x5DE5FB: 'mov al, 1',
            0x5DE602: 'fstp dword ptr [ebp - 0x10]',
            0x5DE613: 'call 0x5544c0',
            0x5DE61D: 'jne 0x5de62b',
            0x5DE624: 'fchs',
            0x5DE629: 'fstp dword ptr [eax]',
            0x5DE62B: 'xor al, al',
        },
    )
    reals(c, {0x55156D: 10.5, 0x551576: 2.9, 0x5DE06C: -9.8, 0x5DE0B6: 0.5, 0x5DE56E: 2, 0x5DE595: 1})
    witnesses(
        c,
        {
            329279: '*((float *)this + 22) = 0.0;',
            329281: '*((float *)this + 24) = 0.0;',
            330411: '*(_DWORD *)(this + 88) = a2;',
            330416: '*(float *)(this + 88) = -*(float *)(this + 88);',
            330574: 'v59 = v59 + *((float *)v60 + 2);',
            330578: '*a3 = (double)v61[1] * v55 * v55 + (double)v61[2] * v55 + v61[3];',
            330580: 'a3[2] = (double)v61[7] * v55 * v55 + (double)v61[8] * v55 + v61[9];',
            330606: 'v15 = v16 / sub_487D10(v47);',
            330611: '*(float *)(this + 68) = *(float *)(this + 44);',
            330619: 'sub_478250(a3, v27, v10);',
            330621: '*(float *)(this + 80) = a3[1];',
            330635: 'v41 = -v61[5] / 2.0 / v61[4];',
            330638: 'at *)(this + 92) - *(float *)(this + 20)) * (1.0 - v42) + v39;',
            330653: '*a3 = -*a3;',
            330658: 'v56 = a2 - *(float *)(this + 4);',
            330666: 'v5 = sub_487CB0(v4, v35, (float *)(this + 40));',
            159294: '*this = *this + *a3;',
            159188: 'v4 = *this - *a3;',
            166780: 'v4 = a3 * *this;',
            166796: 'v4 = *a3 + *this;',
            166808: '(this + 1) * *(this + 1) + (double)*(this + 2) * *(this + 2));',
        },
    )


def report(c, pool, origin, record, check):
    verify(c)
    counts = Counter()
    for sector, items in pool.items():
        for q in items:
            limit = single(q.duration)
            key = sector, q.tag, q.index
            total = q.segments[-1].total32 if q.segments else 0
            end = sample(q, limit)
            late = sample(q, single(limit + 0.125))
            prev = sample(q, neighbor(limit, -1)) if limit else None
            nxt = sample(q, neighbor(limit, 1)) if limit else None
            record(
                'jumper-seams',
                *key,
                len(q.segments),
                number(limit),
                number(total),
                prev.kind if prev else '',
                nxt.kind if nxt else '',
                end.kind,
                late.kind,
            )
            counts[end.kind] += 1
            # For the library-wide time probes, origin is the template's init position, not a guessed actor.
            for label, t in (('零', 0), ('到', limit), ('後', single(limit + 0.125))):
                x = sample(q, t, q.start)
                dt = q.segments[x.segment].dt if x.segment is not None else None
                record(
                    'jumper-sample',
                    *key,
                    number(limit),
                    label,
                    number(t),
                    x.kind,
                    x.segment,
                    number(x.u),
                    dt,
                    number(x.apex),
                    number(x.xz),
                    number(x.y),
                    None if x.ok is None else int(x.ok),
                    show(x.raw),
                    show(x.point),
                    show(x.cache76),
                )
    require(counts == {'首段': 133, '後段': 209, 'air': 15, '空白': 50, '零長': 4}, 'library states at time')
    rows = table('起點例', 't', '走法', '原三軸', '採樣結果')
    for (sector, v, j), mirror in product(((28, 1, 0), (28, 0, 0), (20, 0, 10)), range(2)):
        q = lookup(pool, sector, v, j)
        t = single(q.duration)
        for name, anchor in (
            ('初置', ZERO),
            ('模板', vec(q.start)),
            ('鍵15', marker(origin)),
            ('另給', (0, 1, 5.75)),
        ):
            actual = reflect(anchor, mirror)
            for s in (0, 0.125, 0.625, 1, 1.625, t, single(t + 0.125)):
                y = sample(q, s, actual, mirror)
                record(
                    'jumper-correction',
                    name,
                    sector,
                    q.tag,
                    j,
                    mirror,
                    fmt(actual),
                    fmt(anchor),
                    number(s),
                    y.kind,
                    show(y.raw),
                    show(y.point),
                    show(y.cache64),
                    show(y.cache76),
                )
                if sector == 28 and v and not mirror and (name == '鍵15' or s == 0.125):
                    rows.append(row(name, number(s), y.kind, fmt(y.raw), fmt(y.point)))
    document(
        'curve',
        '曲線怎麼接上球？起點不是 init，也未必是自己的 BALL',
        [
            [
                '## `5DE030` 的三個出口',
                '',
                '用[原包九個係數和 fin](solutions.md)，不作位移；以 Python 實數計算、按 PE 可見的單精度輸入和存點捨入。不模擬 x87 控制字、非有限值或即時骨架。設 T=解 +4，S=逐次存 float 的段尾累加。',
                '1. `t>T`，u=f(t−T)，算 fin 位置加上 `u×fin 速度 + .5u²×(0,−9.8f,0)`，必要時反 X。**寫座標仍回 0**。',
                '2. 否則從頭取第一段 S≥t；u=f(t−前 S)，各軸 `f(a·u²+b·u+c)`，再作下段修正。成功回 1。**恰在接縫仍用前段**。',
                '3. 找不到段：沒有三軸新值，但方向相反會就地翻輸出 X，回 0。`jumper-sample` 不補原位置。所有 411 筆對照以模板 init 作起點。剛好 T 時 **48** 筆累加不足、另兩筆無段；四筆首段長 0 遇除零，標「零長」不估位置或回值。`jumper-seams` 在 T>0 另查相鄰的兩個 float。',
                '',
                f'其餘 {counts["首段"] + counts["後段"] + counts["air"]} 筆在 T 取到位置：首段 {counts["首段"]}、後段 {counts["後段"]}、air {counts["air"]}。B 的 [480CF7](jumper-ball.md) 不據回值捨棄，V 的 `915605` 卻要回 1 才交座標。',
            ],
            [
                '## 首段修正和 air 的例外',
                '',
                '`552DA0` 兩串都見 `5DBCD0` 初置解 +88 三值為 0。**不是 +16 的 init**。`5DDFF0` 清串列及 time，不能當每次選中都清 +88。`5DDE50` 寫世界起點，管理器 +40 零時反 X；以下都用已轉到模板側的 R。輸出時才翻回。',
                '* 非 air 首段：XZ 加 `(R−init)×(1−u/dt)`；Y 看 `aY,bY`，頂點秒 `p=−bY/2/aY`，只在 `u/p≤1` 加 `(Ry−initY)×(1−u/p)`。後段不用 R。',
                '* air：此庫 15 筆都是一段。以管理器 +44 提供的目標為原點，算水平向量 F、I、A（fin、init、R）。解 +64 存 `A×(|F|/|I|)` 的 XZ 和 fin 的 Y。令 D 為其 XZ 減 F、Y=0，E=R−init。加 `E−(E−D)×u/dt`；**反 X 前**另存結果到 +76。[切球 2](jumper-ball.md) 會讀它，不保證曾取過 t=T。',
                '以下 28 success 0。`鍵15` 用[靜態鍵](jumper-origin.md)只作數值對照，`另給` 是自訂位置，沒有把它們當成 `B3AE20` 實測。`jumper-correction` 另算反側、28 fail 0 及 20 fail 10。',
                *rows,
            ],
        ],
        check,
    )
