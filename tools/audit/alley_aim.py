"""The ORIGIN used for selection precedes 11's v20. In one arm it is read and then ignored."""

from itertools import product
from typing import NamedTuple

from alley_clock import run
from alley_finish import finish, scales
from alley_link import notices, step
from alley_probe import SHOTS, document
from alley_rate import rate
from board_origin import keyframe, pick
from client import instructions, require, row, single, table
from creation_ui import csv, witnesses
from jumper_draw import resolve
from jumper_origin import GOAL, UNIT, sector, turn, world
from jumper_pool import choose, lookup, prefer
from jumper_probe import APPLY, CHOOSE
from jumper_route import choices, follow
from opening_probe import string
from passing_probe import CHAR, hx, indexed, slots
from pick_sample import ratio
from releases import query_time
from solutions import SET, manifest, pool
from steal_probe import distance, flat, number
from step_probe import reals
from step_spatial import diff, fmt, plus, scale, unit

TABLES = {
    'alley-prior': 'jump list no X carried Z7 beforeZ center shotWorld source sector mode T newZ out due',
    'alley-hand': 'no local class queryOrigin queryTime testVA recheck preferVA chooseVA lookup play notify1007 arm',
    'alley-aim': 'no list priorZ clip key origin ball center radius Q world selected source sector measure width newScale',
    'alley-pool': 'no list priorZ area near raw20 B1360 sector residue mode indices air slot T',
    'alley-redraw': 'no raw C2412 C2413 redoRaw first1360 action B1360 sector mode list index T',
}
GOAL_ARM = (53, 55, 64)


def hand(c, no, local):
    """Same conditions as choices(): K=2, C1384=1, no 2244 match. No special 11:3 visit."""
    require(no in SHOTS, 'group 11 number')
    a, b = choices(local, True)
    a.add(0x4E368B)
    straight = no in GOAL_ARM
    if local and straight:
        b.remove(0x49CEB4)
    outer = tuple(follow(c.asm(APPLY), APPLY, 0x4E373C, a))
    inner = tuple(follow(c.asm(CHOOSE), CHOOSE, 0x49D7D7, b))
    seen = {pc for pc, *_ in outer + inner}
    require(
        {
            0x4E3632,
            0x4E36F7,
            0x4E371D,
            0x4E372A,
            0x4E3735,
            0x49C166,
            0x49C1E3,
            0x49D5B1,
            0x49D5C2,
            0x49D6A7,
            0x49D7BD,
        }
        <= seen
        and not {0x4E36A1, 0x4E36EC} & seen,
        'switch/clear/query/play/arm',
    )
    want = [0x49CE98, 0x49CEAA] + (
        [0x49CEC0, 0x49CF45, 0x49CF49] if straight else [0x49CF59, 0x49CF71, 0x49CFED, 0x49CFF1]
    )
    require(
        [pc for pc, o, _, _ in inner if o == 'call' and 0x49C333 < pc < 0x49D557] == (want if local else []),
        'choice calls',
    )
    require((0x49D7A8 in seen) == bool(local) and (0x4E2F38 in seen) != bool(local), 'source and writes')
    return [
        hx(next((pc for pc in pcs if pc in seen), None))
        for pcs in (
            (0x49C166,),
            (0x49C1E3,),
            (0x49CEAA,),
            (0x49CEC0, 0x49CF59),
            (0x49CF71,),
            (0x49CF49, 0x49CFF1),
            (0x49D5B1,),
            (0x49D6A7,),
            (0x49D7A8,),
            (0x4E3735,),
        )
    ]


def measure(no, center, goal=GOAL):
    """4D53D0: the 54/56 branch uses a point half a unit from the goal, toward the player."""
    require(no in SHOTS, 'known scale branch')
    if no in (54, 56):
        goal = plus(goal, scale(unit(flat(diff(center, goal))), 0.5))
    return distance(center, goal)


class Aim(NamedTuple):
    no: int
    radius: float
    projected: tuple
    source: tuple
    index: int
    d: float
    width: float
    xyz: tuple


def aim(grid, no, center, prior, sample, height=180):
    # Given an old scale for v32/v40. The later local Z is NOT an input to that transform.
    require(height > 0, 'positive height')
    _, yaw = turn(center, GOAL)
    o = sample.origin.xyz
    xyz = world(center, yaw, prior, o)
    point = GOAL if no in GOAL_ARM else xyz
    d = measure(no, center)
    w, z = ratio(d, o[2], sample.ball.xyz[2])
    require(z is not None, 'nonzero scale denominator')
    return Aim(
        no,
        distance(center, GOAL),
        xyz,
        point,
        sector(grid, point).index,
        d,
        w,
        (1.0, single(180 / single(height)), z),
    )


def choose_one(a, book, value, raw, *, area=8, near=False, raw20=None):
    if a.no in GOAL_ARM:
        require(raw20 is None, 'no preference draw in goal arm')
        rem, mode = None, 2
        s = pick(book, a.index, value, raw)
    else:
        rem, mode = prefer(area, near, a.radius, raw20)
        s = choose(book, a.index, value, mode, raw)
    require(s is not None and s is lookup(book, a.index, value, s.index), 'same selected solution')
    return rem, mode, s


def verify(c, book):
    slots(c, CHAR, {11: 0xB40680, 20: 0x47D770, 78: 0x534ED0})
    require(
        not book.mapping.keys() & set(SHOTS) and [book.classes[n] for n in SHOTS] == [0] * 5 + [1],
        'unpaired and not class 4/5',
    )
    require(indexed(c, 0x539E94, 10, 0x539EDC) == 0x5362DA, '11 start')
    for n in SHOTS:
        require(indexed(c, 0x539F60, n - 2, 0x539F8C) == 0x5363E0, 'same 11 v78 body')
        arm = 0x4D574D if n in GOAL_ARM else 0x4D5D51 if n == 142 else 0x4D59C2
        require(indexed(c, 0x4D600C, n - 5, 0x4D601C) == arm, '11 adjust')
    for caller in [
        (0x49C0DD, 0x49C106, 0x49C190),
        (0x4D574D, 0x4D57A4, 0x4D5821, 0x4D5878),
        (0x4D59C2, 0x4D5A19, 0x4D5A96, 0x4D5AED),
        (0x4D5D51, 0x4D5DA8, 0x4D5E25, 0x4D5E7C),
    ]:
        require(
            [string(c, p) for p in caller] == ['ShootOut', 'ORIGIN', 'ShootOut', 'BALL'][: len(caller)],
            'query names',
        )
    instructions(
        c,
        {
            0x4E2F27: 'jne 0x4e2f7d',
            0x4E2F38: 'mov dword ptr [edx + 0x550], eax',
            0x4E2F77: 'mov dword ptr [edx + 0x55c], eax',
            0x4E302A: 'mov dword ptr [eax + 0x548], ecx',
            0x4E362C: 'mov edx, dword ptr [eax + 0xa0]',
            0x4E3688: 'cmp ecx, 3',
            0x4E368B: 'jne 0x4e36f1',
            0x4E36F7: 'call 0x53a3d0',
            0x4E371D: 'call 0x52cf00',
            0x4E3722: 'push 0',
            0x4E372A: 'call 0x49bdc0',
            0x4E3735: 'mov byte ptr [eax + 0x6c9], 1',
            0x49C0CD: 'call 0x53ec60',
            0x49C166: 'call 0x534dc0',
            0x49C1E3: 'call 0x534cf0',
            0x49C1E8: 'fstp dword ptr [ebp - 0x5c]',
            0x49C329: 'call 0x5813c0',
            0x49C333: 'je 0x49cff6',
            0x49CE98: 'call 0x53ee00',
            0x49CEA2: 'jne 0x49ceba',
            0x49CEAA: 'call 0x53ece0',
            0x49CEB4: 'je 0x49cf53',
            0x53ECEA: 'cmp dword ptr [eax + 0x5dc], 0xb',
            0x53ECFD: 'cmp edx, 0x35',
            0x53ED0C: 'cmp ecx, 0x37',
            0x53ED1B: 'cmp eax, 0x40',
            0x53ED20: 'mov al, 1',
            0x49CEC0: 'call 0x53f300',
            0x49CEC5: 'push 2',
            0x49CED3: 'mov edx, dword ptr [ecx + 0x550]',
            0x49CEE6: 'add ecx, 0x164',
            0x49CF49: 'call 0x553d10',
            0x49CF59: 'call 0x53f300',
            0x49CF64: 'mov edx, dword ptr [ecx + 0x62c]',
            0x49CF71: 'call 0x540830',
            0x49CF76: 'push eax',
            0x49CF83: 'mov edx, dword ptr [ecx + 0x550]',
            0x49CF8F: 'mov ecx, dword ptr [ebp - 0xac]',
            0x49CF97: 'mov edx, dword ptr [ebp - 0xa8]',
            0x49CFA0: 'mov ecx, dword ptr [ebp - 0xa4]',
            0x49CFF1: 'call 0x553d10',
            0x49CFFC: 'cmp dword ptr [ecx + 0x568], 0',
            0x49D003: 'jne 0x49d557',
            0x49D5B1: 'call 0x5542e0',
            0x49D5C2: 'mov dword ptr [edx + 0x518], eax',
            0x49D669: 'fld dword ptr [0x1079ee4]',
            0x49D673: 'fld1',
            0x49D6A1: 'mov eax, dword ptr [edx + 0x138]',
            0x49D6A7: 'call eax',
            0x49D7A8: 'call eax',
            0x5362EA: 'sub ecx, 2',
            0x536310: 'jmp dword ptr [eax*4 + 0x539f60]',
            0x5363F2: 'call 0x43e550',
            0x536413: 'call 0x4d53d0',
            0x536427: 'mov edx, dword ptr [eax + 0x50]',
            0x53642A: 'call edx',
            0x536461: 'fldz',
            0x536467: 'fldz',
            0x53646C: 'push 0',
            0x53646F: 'fldz',
            0x536475: 'fld1',
            0x536490: 'push 0',
            0x5364A0: 'mov eax, dword ptr [edx + 0x2c]',
            0x5364A3: 'call eax',
            0x5364CF: 'jmp 0x538498',
            0x4D540B: 'call 0x43e550',
            0x4D542A: 'sub eax, 5',
            0x4D5449: 'movzx edx, byte ptr [ecx + 0x4d601c]',
            0x4D5450: 'jmp dword ptr [edx*4 + 0x4d600c]',
            0x4D57FF: 'call 0xb3b080',
            0x4D58D3: 'call 0xb3b080',
            0x4D58FB: 'call 0x53b480',
            0x4D5900: 'fstp dword ptr [ebp - 0x1c]',
            0x4D5967: 'fld dword ptr [ecx + 0x4c8]',
            0x4D596D: 'fdivr qword ptr [0x107ec60]',
            0x4D5993: 'fadd dword ptr [ebp - 0x1b8]',
            0x4D5999: 'fdivr dword ptr [ebp - 0x1c]',
            0x4D5A74: 'call 0xb3b080',
            0x4D5B48: 'call 0xb3b080',
            0x4D5B6E: 'cmp ecx, 0x50',
            0x4D5B77: 'cmp edx, 0x5c',
            0x4D5B7A: 'jne 0x4d5b8e',
            0x4D5B9A: 'add ecx, 0x164',
            0x4D5BAB: 'add ecx, 0x4bc',
            0x4D5BB1: 'call 0x477f30',
            0x4D5BB8: 'fstp dword ptr [ebp - 0x60]',
            0x4D5BBE: 'call 0x487d60',
            0x4D5BC9: 'fmul dword ptr [ebp - 0x64]',
            0x4D5BE7: 'fmul dword ptr [ebp - 0x5c]',
            0x4D5C43: 'add ecx, 0x164',
            0x4D5C49: 'call 0x487cb0',
            0x4D5C8A: 'call 0x53a560',
            0x4D5C8F: 'fstp dword ptr [ebp - 0x1c]',
            0x4D5CF6: 'fld dword ptr [eax + 0x4c8]',
            0x4D5CFC: 'fdivr qword ptr [0x107ec60]',
            0x4D5D22: 'fadd dword ptr [ebp - 0x200]',
            0x4D5D28: 'fdivr dword ptr [ebp - 0x1c]',
            0x4D5E03: 'call 0xb3b080',
            0x4D5ED7: 'call 0xb3b080',
            0x4D5EFF: 'call 0x53b480',
            0x4D5F04: 'fstp dword ptr [ebp - 0x1c]',
            0x4D5F6B: 'fld dword ptr [ecx + 0x4c8]',
            0x4D5F71: 'fdivr qword ptr [0x107ec60]',
            0x4D5F97: 'fadd dword ptr [ebp - 0x21c]',
            0x4D5F9D: 'fdivr dword ptr [ebp - 0x1c]',
            0x53A574: 'call 0x477f30',
            0x53A57B: 'fstp dword ptr [ebp - 8]',
            0x53A581: 'call 0x487d10',
        },
    )
    reals(
        c,
        {
            0x49D669: 0.1,
            0x4D596D: 180,
            0x4D5BC3: 0.5,
            0x4D5BD2: 0.5,
            0x4D5BE1: 0.5,
            0x4D5CFC: 180,
            0x4D5F71: 180,
        },
    )
    witnesses(
        c,
        {
            174846: '534DC0',
            174853: '534CF0',
            174970: '540830',
            174978: '553D10',
            175026: '53ECE0',
            175028: '53F300',
            175030: '356',
            175036: ', 2);',
            207376: '1360',
            207515: '52CF00',
            207517: '1737',
            243213: '0x8Eu',
            243216: '4D53D0',
            201649: '53B480',
            201709: '477F30',
            201721: '487CB0',
            201722: '53A560',
            201763: '53B480',
        },
    )


def prior_scale(sc, clips, grid, book, record):
    """Two independent center assumptions, with and without carrying the previous scale across 7→11."""
    for j, tag, _, _, _, z, *_ in scales(clips, sc.alley_tracks):
        if j == 42:
            continue  # no 4D4917
        for pos, x in product((0,) if j == 20 else (0, 2), (7.5, 9)):
            no = finish(j, pos, 10.5 - x).no
            q = clips[11, no, tag]
            sample = sc.origins[q.source, q.index]
            ticks = notices(q, 1 / 16, transition=0)
            shoot = step(ticks, 'ShootOut')
            given = (x, 0, 0)
            baseline = aim(grid, no, given, UNIT, sample)
            for keep in (0, 1):
                prior = (1, 1, z if keep else 1)
                a = aim(grid, no, given, prior, sample)
                _, mode, solution = choose_one(a, book, 10000, 0, raw20=None if no in GOAL_ARM else 0)
                due = tuple(run(no, ticks, 1 / 16, solution.duration))[-1].step
                require(
                    a.xyz == baseline.xyz and (no not in GOAL_ARM or a.index == 0),
                    'new scale and rim are independent of prior scale',
                )
                record(
                    'alley-prior',
                    j,
                    tag,
                    no,
                    x,
                    keep,
                    number(z),
                    number(prior[2]),
                    fmt(given),
                    fmt(a.projected),
                    fmt(a.source),
                    a.index,
                    mode,
                    solution.duration,
                    number(a.xyz[2]),
                    shoot,
                    due,
                )
                if tag == 'M' and j == 19:
                    yield row(
                        no,
                        x,
                        number(prior[2]),
                        number(a.projected[0]),
                        a.index,
                        solution.duration,
                        number(a.xyz[2]),
                        shoot,
                        due,
                    )


def report(c, sc, clips, block, book, record, check):
    verify(c, block)
    instructions(
        c,
        {
            0x51AE78: 'push 0x107e5bc',
            0x51AEB1: 'call 0xb3ae20',
            0x51AEC3: 'add edx, 0x4bc',
            0x51AECC: 'mov dword ptr [edx], eax',
            0x51AED1: 'mov dword ptr [edx + 4], ecx',
            0x51AED7: 'mov dword ptr [edx + 8], eax',
            0xB3AE51: 'mov edx, dword ptr [ecx + 0x80]',
            0xB3AE6F: 'imul ecx, ecx, 0x34',
            0xB3AE78: 'add ecx, dword ptr [edx + 0x7c]',
            0xB3AE9F: 'shl ecx, 6',
            0xB3AEA8: 'add ecx, dword ptr [edx + 0xfc]',
            0xB3AEB4: 'push 0x40',
            0xB3AEC1: 'call 0xfe0cc4',
            0xB3AECF: 'add edx, 0x24',
            0xB3AEE9: 'add eax, 0xc',
            0xB3AF0C: 'add ecx, 0x18',
            0xB3AF2C: 'fmul dword ptr [ebp - 0x38]',
            0xB3AF38: 'fmul dword ptr [ebp - 0x34]',
            0xB3AF44: 'fmul dword ptr [ebp - 0x30]',
            0xB3AF92: 'call 0xb1a320',
            0xB3AFA6: 'call 0xb1a31a',
            0xB3AFF0: 'fadd dword ptr [ebp - 0xd4]',
            0xB3B002: 'fadd dword ptr [ebp - 0xd0]',
            0xB3B014: 'fadd dword ptr [ebp - 0xcc]',
            0x4E3603: 'add ecx, 0x164',
            0x4E362C: 'mov edx, dword ptr [eax + 0xa0]',
            0x4E3632: 'call edx',
            0x49C05E: 'mov edx, dword ptr [eax + 0x80]',
            0x49C064: 'call edx',
            0x534E57: 'call 0xb3b080',
            0x534E8E: 'call 0xb3b810',
        },
    )
    grid, _ = manifest(sc.game_config[SET])
    rows = []
    picks = []
    views = {}
    for n, local in product(SHOTS, (0, 1)):
        record('alley-hand', n, local, block.classes[n], *hand(c, n, local))
    for (g, n, t), clip in clips.items():
        if g != 11:
            continue
        off, _, key, _, _, s = keyframe(clip, sc.origins, {})
        require(s.event_offset == off and s.origin.first == s.ball.first == s.fraction, 'actual sample')
        center = (4, 0, 0) if n == 142 else (9, 0, 0)
        q = query_time(clip.event_time('ShootOut'))
        for z in (1, 0.5):
            a = aim(grid, n, center, (*UNIT[:2], z), s)
            src = 'L356' if n in GOAL_ARM else 'ORIGIN'
            record(
                'alley-aim',
                n,
                t,
                z,
                clip.key,
                key,
                fmt(s.origin.xyz),
                fmt(s.ball.xyz),
                fmt(center),
                a.radius,
                number(q),
                fmt(a.projected),
                fmt(a.source),
                src,
                a.index,
                number(a.d),
                format(a.width, '.12g'),
                fmt(a.xyz),
            )
            if z == 1:
                views[n, t] = a
                rows.append(
                    row(
                        f'{n} {t}',
                        key,
                        number(q),
                        fmt(a.projected),
                        src,
                        a.index,
                        number(a.d),
                        number(a.xyz[2]),
                    )
                )
            for area, near, raw20, v in product((8, 6), (False, True), (0, 3), (0, 10000)):
                if (near or n in GOAL_ARM) and raw20:
                    continue
                r = None if near or n in GOAL_ARM else raw20
                m, mode, item = choose_one(a, book, v, 0, area=area, near=near, raw20=r)
                keys = pool(book[a.index], v, mode)
                record(
                    'alley-pool',
                    n,
                    t,
                    z,
                    area,
                    int(near),
                    r,
                    v,
                    a.index,
                    m,
                    mode,
                    csv(keys),
                    int(item.air),
                    item.index,
                    item.duration,
                )
                if z == 1 and t == 'M' and area == 8 and not near and n in (55, 56, 142) and (not r or not v):
                    picks.append(
                        row(
                            n,
                            a.index,
                            v,
                            r if r is not None else '—',
                            mode,
                            csv(keys),
                            item.index,
                            item.duration,
                            int(item.air),
                        )
                    )
    for n, raw, (redo, clear, again) in product(
        SHOTS, (0, 32767), ((0, 0, None), (0, 1, None), (1, 0, 0), (1, 1, 32767))
    ):
        a = views[n, 'M']
        h = rate(n, r=a.radius)
        tests = [(False, raw)] + ([(False, again)] if redo else [])
        v = resolve(10000, h.result, iter(tests), again=redo, clear=clear)
        _, mode, s = choose_one(a, book, v.final, 0, near=True)
        record(
            'alley-redraw',
            n,
            raw,
            redo,
            clear,
            again,
            v.first,
            v.recheck,
            v.final,
            a.index,
            mode,
            s.tag,
            s.index,
            s.duration,
        )
    document(
        'aim',
        '都查 ShootOut，只有一半用該點選解',
        [
            [
                '## 先套組，再選，最後才立旗',
                '',
                '接[最後一次 v97](alley-rate.md)。K=2、C+1384=1、+2244 非己，`alley-hand` 的 12 列分本機與非本機，循 [4E2E80、49BDC0](jumper-route.md) 到 `4E3735`。非本機支只核讀參數與控制流，不把本機六個零代進去當同步資料。',
                '',
                '1. 六個號在[配對表](jumper-route.md)都無配對。`4E3632` 轉向，不進 11:3 的查人。`4E36F7` 清鐘（含 7 段用過的 +1828），`52CF00` 套 11。`49C166` 查 ORIGIN、`49C1E3` 查時間，都是 ShootOut。非本機 `49C333` 略過選解。',
                '2. 本機 `53EE00` 看類 4/5，前五號是 0，142 是 1，都不過。`53ECE0` 看**號**。53/55/64：`49CEC0` 重測，**改交 L+356**，模式 2，`49CF49` 選。54/56/142：`49CF59` 重測，`49CF71` 取[偏好](jumper-pool.md)，`49CFF1` 用剛查的 ORIGIN 選。兩處重測都是 `53F300`：+2412 非零另測 80；否則 +2413 非零清 B+1360。',
                '3. `49D003` 跳 `49D557`，`49D5B1` 依區、值、序取解存 B+1304，才在 `49D6A7` 呼 v78。回到 `4E3735` 才掛 +1737。',
            ],
            [
                '## 換尺度要等 v78',
                '',
                '另給接者中心 (9,0,0)，142 給 (4,0,0)，向 (10.5,2.9,0)。初尺度一、+1224=180。用[同一名義轉換](jumper-origin.md)與[最近鍵](board-origin.md)。表的 Q 加了 .1f，既不是實播過渡，也不是飛行時間。',
                *table('11', '鍵', 'Q', '先讀世界 ORIGIN', '交', '區', '後量', '新 Z'),
                *rows,
                '',
                '這六個號的 v78 同走 `5363E0`。`4D53D0` 用 **ShootOut** 的 ORIGIN/BALL，Y=180/C1224，Z=後量 / (|Oz|+|Bz|)。53/55/64 和 142 兩支存的都是 `53B480` 回距。54/56 的 `4D5C8F` 存 `53A560` 回距：框沿 XZ 朝接者移 .5 再量，不是 C L201729 看似的 v50。v20 套新值後 `5364A3` 用 **1、0** 起播。',
            ],
            [
                '## 如果沿用 7 的 Z',
                '',
                '用[上段的 AniEnd 尺度](alley-finish.md)與單位尺度比較。7 起點 X=7.5，起播 R=3。另給接力時 X=7.5 或 9、其餘座標 0，兩次都朝框。M，`success[0]`，C+1580=8，偏好輸入 0（需要時），步長 1/16，從[換段](alley-clock.md)數到期。',
                *table('11 號', 'X', '舊 Z', 'ORIGIN 世界 X', '解區', 'T', '新 Z', '出', '到期'),
                *prior_scale(sc, clips, grid, book, record),
                '',
                'X=7.5，56 選區從 3 變 8，晚兩步到期，**新** Z 卻相同。X=9 兩次都落區 3。55 的 ORIGIN 也動了，選區不動。這不是用 `Alleyoop` 的檔內鍵冒充當下位置：`51AEB1` 取 `B3AE20` 從 +252 矩陣讀出的位移，並非 `534DC0` 的查鍵。兩個 X 只用來隔離舊尺度的影響。',
            ],
            [
                '## 候選序不是進球判斷',
                '',
                '表取 M、區碼 C1580=8、2.8 內無人、選序 raw=0。%20 欄是另給的偏好輸入，不用就留空。`alley-pool` 另比區碼 6、近人與前段 Z=.5。`alley-redraw` 則改比較 +2412/13，偶側、6AF4 關、B+1376=10000。',
                *table('號', '解區', '值', '%20', '模式', '候選序', '取序', 'T', 'air'),
                *picks,
                '',
                '框點完全相等才是區 0；其四筆 success 都是 0 秒，五筆 fail 都大於 0。**都要等 [ShootOut](alley-clock.md)** 才從 +1737 換到 +1738。',
            ],
        ],
        check,
    )
    return views
