"""The class-1 branch reads two horizontal distances but, for most long shots, a 3-D angle."""

from itertools import product
from typing import NamedTuple

from block_probe import document
from board_relay import NEGATIVE
from client import instructions, require, row, table
from client import single as f
from creation_ui import witnesses
from opening_probe import string
from passing_probe import CHAR, hx, slots
from passing_ranges import neighbor
from passing_timing import LISTS
from releases import query_time
from steal_probe import flat, number
from step_probe import reals
from step_spatial import ZERO, degrees, diff, dot, fmt, length, unit, vec

TABLES = {
    'block-window': 'no list name copies mapped gateVA clip SnJump QJump ShootOut QOut lower upper open closed',
    'block-band': 'far P56 P76 P320 mode258 formulaVA minGap maxGap minTime maxTime',
    'block-boundary': 'metric center delta far gap dot t angle C2480 gate rollVA reason',
    'block-facing': 'pose K shooter defender reference C1096 R gap dot back allowed angle gate draw reason',
}
SPIN = (115, 116, 117, 118)
CENTER = (-6.75, 0, 0)
FRONT = (-7.75, 0, 0)
BEHIND = (-5.75, 0, 0)


class Band(NamedTuple):
    lo: float
    hi: float
    start: float
    end: float


class Place(NamedTuple):
    radius: float
    gap: float
    cosine: float
    back: bool
    allowed: bool
    angle: float | None

    @property
    def far(self):
        return self.radius >= 6.25


class Gate(NamedTuple):
    debug: int
    core: bool
    draw: int | None
    reason: str


def ceiling(far, jump, block, extra):
    a, b, x = map(f, (jump, block, extra))
    if far:
        return f((b * f(1.4) + a * f(1.2)) / 6.5 * f(0.016) + f(1.04) + x)
    return f((b * 2.5 + a * f(1.35)) / 6.5 * f(0.0075) + f(1.2) + x)


def band(no, far=False, jump=40, block=40, extra=0, *, sn=None, boost=False):
    """Role 3. 549020 sees group 19. `sn` is BEFORE 534CF0 adds .1f."""
    low, high = f(0.6), ceiling(far, jump, block, extra)
    start, end = f(0.1), f(0.3)
    if no == 151 or no in SPIN:
        q = query_time(sn)
        if no in SPIN:
            low = f(1.5 if no < 117 else 1.65)
            high = f(high + f(0.7 if no < 117 else 1.05))
            q = f(q - f(0.1))
        start, end = f(start + q), f(end + q)
    if 169 <= no <= 186:
        start, end = f(start + f(0.15)), f(end + f(0.3))
    if boost:
        high, start, end = f(high + 1), f(start - f(0.1)), f(end + f(0.2))
    return Band(low, high, start, end)


def place(center=CENTER, defender=FRONT, goal=NEGATIVE, *, k=2, face=(-1, 0, 0), no=1):
    center, defender, goal = map(vec, (center, defender, goal))
    toward = flat(diff(goal, center))
    delta = diff(defender, center)
    xz = flat(delta)
    r, d = length(toward), length(xz)
    cos = f(dot(unit(toward), unit(xz)))
    back = k == 1 and cos < 0
    angle = None
    if r >= 6.25:
        angle = degrees(xz, toward) if no == 142 else degrees(vec(face), unit(delta))
    return Place(r, d, cos, back, k == 1 or cos >= 0, angle)


def gate(p, b, t):
    """C+2480 is a conditional diagnostic (69DC on). It is *not* the value passed to Game."""
    t = f(t)
    if not b.lo <= p.gap <= b.hi:
        return Gate(1, False, None, '距離')
    if not p.allowed:
        return Gate(0, False, None, '方位')
    if t <= b.start:
        return Gate(2, False, None, '早')
    if t > b.end:
        return Gate(3, False, None, '晚')
    if p.far and not p.back and p.angle >= 22.5:
        return Gate(8, True, None, '角度')
    return Gate(8, True, 0x4F9773 if p.far else 0x4F9296, '抽值')


def verify(c):
    slots(c, CHAR, {35: 0x47C800, 36: 0x47C830})
    require(string(c, 0x4F8939) == string(c, 0x4F8A3B) == 'SnJump', 'special shot marker')
    require(
        [int(arg.split(', ')[1], 0) for _, op, arg in c.asm(0x544300) if op == 'cmp'] == list(range(169, 187)),
        'driving',
    )
    instructions(
        c,
        {
            0x4F8180: 'cmp dword ptr [eax + 0x568], 1',
            0x4F818C: 'call 0x5807f0',
            0x4F819C: 'mov edx, dword ptr [ecx + 0x4e8]',
            0x4F81A5: 'cmp dword ptr [ebp - 0x64], 0',
            0x4F81B6: 'mov dword ptr [eax + 0x5dc], 0x13',
            0x4F81D8: 'call eax',
            0x4F81E0: 'call 0x4cc180',
            0x4CC18A: 'fld dword ptr [eax + 0x724]',
            0x4F81F3: 'mov dword ptr [edx + 0x590], ecx',
            0x4F8217: 'lea edx, [ebp - 0x1c]',
            0x4F8264: 'call 0x53a510',
            0x4F829A: 'add eax, 0x4bc',
            0x4F82C1: 'call 0x53a510',
            0x4F82ED: 'fstp dword ptr [ebp - 0x14]',
            0x53A524: 'call 0x477f30',
            0x53A529: 'fldz',
            0x53A52B: 'fstp dword ptr [ebp - 8]',
            0x53A531: 'call 0x487d10',
            0x53A53E: 'call 0x487d60',
            0x4F8340: 'mov edx, dword ptr [ecx + 0x1298]',
            0x4F834C: 'cmp dword ptr [ebp - 0x5cc], 1',
            0x4F8355: 'mov dword ptr [ebp - 0x18], 1',
            0x4F835F: 'fcomp qword ptr [0x111e340]',
            0x4F836A: 'jp 0x4f8373',
            0x4F836C: 'mov dword ptr [ebp - 0x78], 1',
            0x4F8378: 'fcomp qword ptr [0x111e340]',
            0x4F8383: 'jne 0x4f838c',
            0x4F8385: 'mov dword ptr [ebp - 0x18], 1',
            0x4F838C: 'push 0',
            0x4F839C: 'call 0x546c20',
            0x4F8414: 'mov byte ptr [ecx + 0x70b], 1',
            0x4F842A: 'call 0x53ec20',
            0x4F8434: 'je 0x4f87ed',
            0x53EC38: 'call 0x43e160',
            0x53EC40: 'cmp eax, -1',
            0x4F8502: 'mov dword ptr [edx + 0x6d0], 0',
            0x4F87E6: 'call eax',
        },
    )
    instructions(
        c,
        {
            0x4F87ED: 'fldz',
            0x4F87F5: 'fld dword ptr [0x107ef3c]',
            0x4F8804: 'fcomp qword ptr [0x107e430]',
            0x4F880F: 'jp 0x4f882b',
            0x4F8811: 'fld dword ptr [0x1079ee4]',
            0x4F881D: 'fld dword ptr [0x107e4c0]',
            0x4F8829: 'jmp 0x4f8843',
            0x4F882B: 'fld dword ptr [0x1079ee4]',
            0x4F8837: 'fld dword ptr [0x107e4c0]',
            0x4F8843: 'fld dword ptr [0x107a8b8]',
            0x4F8852: 'fcomp qword ptr [0x107e430]',
            0x4F885D: 'jp 0x4f88c2',
            0x4F886C: 'fld dword ptr [edx + 0x140]',
            0x4F8881: 'fild dword ptr [ecx + 0x4c]',
            0x4F8894: 'fild dword ptr [eax + 0x38]',
            0x4F889B: 'call 0x4fc600',
            0x4F88AF: 'call 0x549020',
            0x4F88BA: 'fstp dword ptr [ebp - 0x120]',
            0x4F88CE: 'push ecx',
            0x4F88E4: 'fild dword ptr [ecx + 0x4c]',
            0x4F88F7: 'fild dword ptr [eax + 0x38]',
            0x4F88FE: 'call 0x4fc640',
            0x4F8912: 'call 0x549020',
            0x4F891D: 'fstp dword ptr [ebp - 0x120]',
            0x4FC607: 'fmul qword ptr [0x107a898]',
            0x4FC610: 'fmul qword ptr [0x107f210]',
            0x4FC618: 'fdiv qword ptr [0x107e520]',
            0x4FC61E: 'fmul qword ptr [0x107f208]',
            0x4FC624: 'fadd qword ptr [0x107ea70]',
            0x4FC62A: 'fadd dword ptr [ebp + 0x10]',
            0x4FC62D: 'fstp dword ptr [ebp - 4]',
            0x4FC647: 'fmul qword ptr [0x107e8b0]',
            0x4FC650: 'fmul qword ptr [0x107ea70]',
            0x4FC658: 'fdiv qword ptr [0x107e520]',
            0x4FC65E: 'fmul qword ptr [0x107f220]',
            0x4FC664: 'fadd qword ptr [0x107f218]',
            0x4FC66A: 'fadd dword ptr [ebp + 0x10]',
            0x4FC66D: 'fstp dword ptr [ebp - 4]',
            0x54902A: 'fldz',
            0x549032: 'cmp dword ptr [eax + 0x5a4], 1',
            0x5490EB: 'cmp dword ptr [eax + 0x5dc], 2',
            0x549146: 'fld dword ptr [ebp - 4]',
        },
    )
    instructions(
        c,
        {
            0x4F8931: 'cmp ecx, 0x97',
            0x4F897A: 'call 0x534cf0',
            0x4F8992: 'fadd dword ptr [ebp - 0x124]',
            0x4F89A4: 'fadd dword ptr [ebp - 0x124]',
            0x4F89C1: 'call 0x544300',
            0x54430B: 'cmp eax, 0xa9',
            0x5443ED: 'cmp edx, 0xba',
            0x5443F3: 'jne 0x5443f9',
            0x5443F5: 'mov al, 1',
            0x4F89EB: 'fadd dword ptr [ebp - 0x128]',
            0x4F89FD: 'fadd dword ptr [ebp - 0x12c]',
            0x4F8A17: 'cmp eax, 0x73',
            0x4F8A20: 'cmp ecx, 0x74',
            0x4F8A29: 'cmp edx, 0x75',
            0x4F8A32: 'cmp eax, 0x76',
            0x4F8A7C: 'call 0x534cf0',
            0x4F8AA0: 'fld dword ptr [0x107a90c]',
            0x4F8AB2: 'fadd qword ptr [0x107e5d8]',
            0x4F8AC4: 'fsub qword ptr [0x107dda8]',
            0x4F8AD2: 'fld dword ptr [0x107f1ec]',
            0x4F8AE4: 'fadd qword ptr [0x107e860]',
            0x4F8AF6: 'fsub qword ptr [0x107dda8]',
            0x4F8B08: 'fadd dword ptr [ebp - 0x130]',
            0x4F8B1A: 'fadd dword ptr [ebp - 0x130]',
            0x4F8CB1: 'cmp dword ptr [eax + 0x568], 1',
            0x4F8CBA: 'cmp dword ptr [ebp - 0x2c], 0x102',
            0x4F8CC9: 'fadd qword ptr [0x111e330]',
            0x4F8CDB: 'fsub qword ptr [0x107dda8]',
            0x4F8CED: 'fadd qword ptr [0x107ddb8]',
            0x4F8CF9: 'cmp dword ptr [0x11b69dc], 0',
            0x4F8D30: 'mov dword ptr [ecx + 0x9b0], 1',
            0x4F8D48: 'mov dword ptr [edx + 0x9b0], 0',
            0x4F8D6C: 'mov dword ptr [eax + 0x9b0], 2',
            0x4F8D90: 'mov dword ptr [ecx + 0x9b0], 3',
            0x4F8DA2: 'mov dword ptr [edx + 0x9b0], 8',
        },
    )
    instructions(
        c,
        {
            0x4F8EE3: 'cmp dword ptr [ebp - 0x18], 0',
            0x4F8EE7: 'je 0x4fc049',
            0x4F8EED: 'fld dword ptr [ebp - 0x94]',
            0x4F8EF3: 'fld dword ptr [ebp - 0x28]',
            0x4F8EFA: 'test ah, 1',
            0x4F8EFD: 'jne 0x4fc049',
            0x4F8F03: 'fld dword ptr [ebp - 0x28]',
            0x4F8F06: 'fld dword ptr [ebp - 0x120]',
            0x4F8F10: 'test ah, 1',
            0x4F8F13: 'jne 0x4fc049',
            0x4F8F19: 'fld dword ptr [ebp - 0x98]',
            0x4F8F1F: 'fld dword ptr [ebp - 0x24]',
            0x4F8F26: 'test ah, 0x41',
            0x4F8F29: 'jne 0x4fc049',
            0x4F8F2F: 'fld dword ptr [ebp - 0x24]',
            0x4F8F32: 'fld dword ptr [ebp - 0x90]',
            0x4F8F3C: 'test ah, 1',
            0x4F8F3F: 'jne 0x4fc049',
            0x4F8F48: 'fcomp qword ptr [0x107e430]',
            0x4F8F53: 'jp 0x4f9314',
            0x4F9388: 'call 0x53de10',
            0x4F942D: 'call 0x487d60',
            0x4F9466: 'mov eax, dword ptr [edx + 0x90]',
            0x4F946C: 'call eax',
            0x4F9489: 'call 0x53b6d0',
            0x4F949E: 'cmp dword ptr [ebp - 0x78], 0',
            0x4F94B6: 'fcomp qword ptr [0x107e7c8]',
            0x4F94C1: 'jp 0x4f94cd',
            0x4F94C3: 'mov dword ptr [ebp - 0x174], 1',
            0x4F97F4: 'mov byte ptr [ecx + 0x70b], 0',
            0x4F9801: 'mov dword ptr [edx + 0x6d0], 0',
            0x4FC091: 'call 0x53a510',
            0x4FC117: 'call 0x53e650',
            0x4FC121: 'je 0x4fc4c6',
            0x4FC4CC: 'mov dword ptr [ecx + 0x6d0], 0',
        },
    )
    reals(
        c,
        {
            0x4F835F: 0,
            0x4F8378: 0,
            0x4F8804: 6.25,
            0x4F8811: 0.1,
            0x4F881D: 0.3,
            0x4F882B: 0.1,
            0x4F8837: 0.3,
            0x4F8843: 0.6,
            0x4F8852: 6.25,
            0x4FC607: 2.5,
            0x4FC610: f(1.35),
            0x4FC618: 6.5,
            0x4FC61E: f(0.0075),
            0x4FC624: f(1.2),
            0x4FC647: f(1.4),
            0x4FC650: f(1.2),
            0x4FC658: 6.5,
            0x4FC65E: f(0.016),
            0x4FC664: f(1.04),
            0x4F89CD: 0.15,
            0x4F89D9: 0.3,
            0x4F8AA0: 1.5,
            0x4F8AB2: f(0.7),
            0x4F8AC4: f(0.1),
            0x4F8AD2: 1.65,
            0x4F8AE4: f(1.05),
            0x4F8AF6: f(0.1),
            0x4F8CC9: 1,
            0x4F8CDB: f(0.1),
            0x4F8CED: f(0.2),
            0x4F8F48: 6.25,
            0x4F94B6: 22.5,
        },
    )
    witnesses(
        c,
        {
            216485: 'result = sub_5807F0(v320);',
            216490: 'v312 = *(_DWORD *)(this + 1256);',
            216494: '*(_DWORD *)(this + 1500) = 19;',
            216496: '*(float *)&v327 = sub_4CC180((float *)*(_DWORD *)(a2 + 40));',
            216497: '*(_DWORD *)(this + 1424) = *(_DWORD *)a2;',
            216538: 'v324 = sub_546C20(v312, v311, 0);',
            216550: 'if ( sub_53EC20(v319, v332) )',
            216652: 'if ( v329 >= 6.25 )',
            216659: 'v64 = sub_4FC600(v24, v26, *(float *)(*(_DWORD *)(this + 1256) + 320));',
            216662: 'if ( v319 == 11 && v332 == 151 )',
            216688: 'v299 = v299 - 0.10000000149011612;',
            216723: 'if ( *(_DWORD *)(this + 1384) == 1 && v325 == 258 )',
            216780: 'if ( v330 != 0',
            216783: '&& *(float *)&v327 > (double)v305',
            216784: '&& v307 >= (double)*(float *)&v327 )',
            216820: 'v282 = v311 != 0 || v286 < 22.5;',
            217774: '*(_DWORD *)(this + 1744) = 0;',
            244629: 'v11 = 0.0;',
            245239: 'v7 = acos(v8);',
            246382: 'v10 = acos(v13);',
            252058: 'BYTE *)(this + 1509) == 38 || *(_BYTE *)(this + 1509) == 39) )',
        },
    )


def report(c, route, idx, motions, record, check):
    verify(c)
    available = {}
    counts = [0, 0, 0]
    windows = table('11 號', '表', 'SnJump 秒', 'Q(ShootOut)', '距離 [小,大]', '時間 (早,晚]')
    for n, k in route.classes.items():
        if k != 1:
            continue
        (m,) = motions[11, n]
        for tag in LISTS:
            clips = idx.get(tag, m.name)
            clip = clips[0] if clips else None
            name = clip.key if clip else ''
            skipped = n in route.mapping
            sn = clip.event_time('SnJump') if clip else None
            out = clip.event_time('ShootOut') if clip else None
            query = query_time(sn) if clip and (n == 151 or n in SPIN) else None
            ask = query_time(out) if clip and not skipped else None
            counts[0 if skipped else 1 if clip else 2] += 1
            b = None if skipped else band(n, sn=sn)
            record(
                'block-window',
                n,
                tag,
                m.name,
                len(clips),
                int(skipped),
                '4F87E6' if skipped else '4F8EE3',
                name,
                number(f(sn) if sn is not None else None),
                number(query),
                number(f(out) if out is not None else None),
                number(ask),
                *(map(number, b) if b else ('',) * 4),
            )
            if not skipped and clip:
                require(len(clips) == 1 and out is not None, 'one explicit ShootOut')
                available[n, tag] = clip
            if b and n in (1, 115, 117, 148, 151, 169, 171):
                lo, hi, a, z = map(number, b)
                windows.append(
                    row(
                        n,
                        tag,
                        number(f(sn) if sn is not None else None) or '—',
                        number(ask) or '—',
                        f'{lo}, {hi}',
                        f'{a}, {z}',
                    )
                )
    require(counts == [20, 88, 20], 'class-1 selections')
    for long, jump, block, extra, boost in product(range(2), (0, 40, 90), (0, 40, 90), (0, 0.125), range(2)):
        b = band(1, long, jump, block, extra, boost=boost)
        record('block-band', long, jump, block, extra, boost, '4FC640' if long else '4FC600', *map(number, b))
    for far in (0, 1):
        p = place(center=(-4.25, 0, 0), defender=(-5.25, 0, 0)) if far else place()
        b = band(1, far)
        for metric, x in zip(('lo', 'hi', 'start', 'end', 'angle'), (*b, 22.5), strict=True):
            for delta in (-1, 0, 1):
                u = neighbor(x, delta)
                point = (
                    p._replace(gap=u)
                    if metric in ('lo', 'hi')
                    else p._replace(angle=u)
                    if metric == 'angle'
                    else p
                )
                t = u if metric in ('start', 'end') else 0.25
                a = gate(point, b, t)
                record(
                    'block-boundary',
                    metric,
                    number(x),
                    delta,
                    far,
                    number(point.gap),
                    number(point.cosine),
                    number(t),
                    number(point.angle),
                    a.debug,
                    int(a.core),
                    hx(a.draw),
                    a.reason,
                )
    poses = table('放置', 'K', '框距', '人距', '內積', '背後旗', '遠角', '到哪裡')
    for label, r, delta, face in [
        ('框間', 3.75, (-1, 0, 0), 1),
        ('原位', 3.75, (1, 0, 0), 1),
        ('同線側', 3.75, (0, 0, 1), 1),
        ('同點', 3.75, ZERO, 1),
        ('遠正', 6.25, (-1, 0, 0), -1),
        ('遠反', 6.25, (-1, 0, 0), 1),
        ('遠背', 6.25, (1, 0, 0), -1),
        ('遠高', 6.25, (-1, 1, 0), -1),
    ]:
        center = (r - 10.5, 0, 0)
        u = vec(a + b for a, b in zip(center, delta, strict=True))
        v = (face, 0, 0)
        for k in (1, 2):
            p = place(center, u, k=k, face=v)
            g = gate(p, band(1, p.far), 0.25)
            record(
                'block-facing',
                label,
                k,
                *map(fmt, (center, u, NEGATIVE, v)),
                *map(number, p[:3]),
                int(p.back),
                int(p.allowed),
                number(p.angle),
                int(g.core),
                hx(g.draw),
                g.reason,
            )
            if k == 2 or p.back:
                poses.append(row(label, k, *map(number, p[:3]), int(p.back), number(p.angle) or '—', g.reason))
    document(
        'range',
        '11:1：在身後一樣近，為什麼沒抽值？',
        [
            [
                '## 不是 12:21 的時間窗',
                '',
                '`4F80F0`：C+1384=1 先查 `5807F0(M+104)`，餘取自己的 P；未取到就沒這次提案。成功才改 C+1500=19、+1424=對手鍵。對手座標經 v35，`t` 從 `4CC180` 讀對手 C+1828，不問目前球高。`53A510` 各自相減後清 Y，量長度再正規化。',
                '',
                'R 是投者到 L+356，d 是兩人。以投者為起點，往框和往防守者的單位向量內積為 h。K≠1 要 h≥0；K=1 總過，h<0 另置背後旗。下表 L+356=(-10.5,2.9,0)，P+56=P+76=40、+320=0，t=.25，方向由投者 +1096 另給。',
                *poses,
            ],
            [
                '* `4F8EE3–4F8F3F` 真正主門：方位、**小≤d≤大**、**早<t≤晚**。69DC 開才有 +2480：距離、方位、早、晚、過分別 1、0、2、3、8。不是 1008 的第五值。',
                '* `R≥6.25` 且沒有背後旗，還要角 **<22.5°**。一般是投者 v36 的 +1096 向量和投者到防守者的差（未清 Y，差先正規化再交 `53B6D0`）。11:142 例外：`53DE10` 用兩條 XZ 方向。遠角沒過仍在主門內，後面還查時間。',
                '',
                '## 距離與時間常數',
                '',
                '* J=P+56、B=P+76、X=P+320，這三欄從 C+1256 讀。`4FC600` 近上限 `f((2.5B+1.35f J)/6.5×.0075f+1.2f+X)`；`4FC640` 遠上限 `f((1.4f B+1.2f J)/6.5×.016f+1.04f+X)`。`549020` 已見組 19、角色 3，前一步在跑也沒加成。',
                '* `4F87ED` 的 0/.2f 隨即被兩臂同樣改成 .1f/.3f。基本下限 .6f。151 兩端加 Q(SnJump)；115…118 加 `f(Q−.1f)`，另改下限 1.5/1.65f、上限再加 .7f/1.05f。169…186 加 .15f/.3f。C+1384=1 且 F=258 才另把上限加 1，早減 .1f、晚加 .2f。',
                '* 類 1 的 64 號×兩表：10 號在 `43E160` 有映射，`53EC20` 成立，先走 `4F87E6` 送 0。餘 54 號中 44 號兩表都命中且各有 ShootOut，另 10 號兩表都缺。缺段保留數值門，不造 Q。下表近例不加模式。',
                *windows,
            ],
            ['[下一步：抽值](block-draw.md) · [兩段查時與落點](block-predict.md)'],
        ],
        check,
    )
    return available
