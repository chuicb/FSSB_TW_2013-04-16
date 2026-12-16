"""Partner-key reads, not the notification stream. Conditional geometry on explicit v35/v32 inputs."""

from itertools import product
from typing import NamedTuple

from alley_finish import scales
from alley_lob import RIM
from block_clips import times
from block_contact import power
from block_drive import DRIVE
from block_predict import QUERIES, delay, position, read
from block_probe import SHORT
from block_relay import quantize
from block_vector import Shot
from board_origin import pick, stretch
from client import instructions, require, row, table
from creation_ui import csv
from deny_draw import dunk, inside
from deny_gate import ask, fan
from deny_probe import DT, RECEIVE, TIP, document
from jumper_curve import sample
from jumper_origin import GOAL, UNIT
from jumper_pool import lookup
from opening_probe import string
from passing_probe import CHAR, hx, slots
from passing_timing import LISTS
from steal_probe import distance, flat, number
from step_probe import reals
from step_spatial import diff, fmt, plus, scale, unit, vec

TABLES = {
    'deny-place': 'no list scaled case back short C2 C7 oldScale origin ball start sendVA value readVA C1212 C1612 C1624 copy2 Q12 Q36 Q48',
    'deny-dunk': 'no list source speedKey scale ORIGIN BALL speed Y C1212 C1612 C1624',
    'deny-delay': 'group no own query t QIn QS u negative late pushesIn pushesOut',
    'deny-point': 'group no list own query t back C2 L356 scale C7 rawORIGIN rawBALL sector slot T anchor88 u segment prediction C1212 C1432',
}
CENTER = (7.5, 0, 0)
BASE = (7.0, 0, 0)


class Placement(NamedTuple):
    calls: tuple
    target: Shot
    copy: bool


def hybrid(root, ball):
    return root[0], ball[1], root[2]


def place(call, attacker, defender, root, ball, start, *, back=False, keep=None):
    """Only 502840, holding the supplied C2/C7 inputs fixed across the lookups. Do not zero old vectors."""
    site = call.site
    p, v = (None, None) if keep is None else keep
    if site == 0x503887:
        calls = (0x503461, 0x5034F7)
        if back:
            calls += (0x503700,)
        q = flat(start if back else root)
        p = hybrid(root, ball)
        x, _, z = scale(unit(flat(diff(attacker, defender))), 3)
        v = x, -10.0, z
    elif site == 0x504150:
        calls = (0x503F81,)
        q = plus(defender, unit(diff(root, defender)))
    else:
        require(site in (0x503360, 0x503EEF), 'not a receiver proposal')
        calls = ((0x50319E if back else 0x503244) if site == 0x503360 else (0x503D2D if back else 0x503DD3),)
        q = start if back else root
    require(call.back is False and (call.value == 2) == (site == 0x503887), 'back field and vector writes')
    return Placement(calls, Shot(call.code, call.value, call.back, q, p, v), bool(call.value))


def toward(g, center, goal, x, point, start=None):
    """On-time main branch. In 18 use a three-dimensional half step even for a horizontal test."""
    if g == 11:
        a = position(x, point, center=center, goal=goal, no=142, back=start is not None)
        return a.point, a.saved
    require(g == 18, 'predict arm')
    saved = plus(goal, scale(unit(diff(center, goal)), 0.5))
    return flat(saved if start is None else start), saved


def verify(c):
    slots(c, CHAR, {32: 0x47C750, 35: 0x47C800})
    names = {
        'Block': (0x5031C3, 0x5033EC, 0x503482, 0x503D52, 0x503F0C, 0x5012D6, 0x50136E, 0x50141B),
        'BlockStart': (0x50311D, 0x50368B, 0x503CAC, 0x5072A6),
        'ORIGIN': (
            0x503146,
            0x5031EC,
            0x503415,
            0x5036B4,
            0x503CD5,
            0x503D7B,
            0x503F35,
            0x5012FF,
            0x501444,
            0x5072CF,
        ),
        'BALL': (0x5034AB, 0x501397, 0x506FB1),
    }
    for name, pcs in names.items():
        for pc in pcs:
            require(string(c, pc) == name, hx(pc))
    instructions(
        c,
        {
            0x477F41: 'fsubr dword ptr [ecx]',
            0x47C75E: 'fstp dword ptr [eax + 0x4c0]',
            0x47C80A: 'add eax, 0x4bc',
            0x5028C9: 'lea ecx, [ebp - 0x6c]',
            0x5028DB: 'mov eax, dword ptr [edx + 0x8c]',
            0x5028E1: 'call eax',
            0x503108: 'mov eax, dword ptr [edx + 0x80]',
            0x50310E: 'call eax',
            0x503117: 'je 0x5031c3',
            0x50318F: 'push 7',
            0x50319B: 'mov ecx, dword ptr [eax + 0x28]',
            0x50319E: 'call 0x534dc0',
            0x503235: 'push 7',
            0x503241: 'mov ecx, dword ptr [eax + 0x28]',
            0x503244: 'call 0x534dc0',
            0x50344D: 'movzx ecx, byte ptr [ebp - 0xd]',
            0x503452: 'push 7',
            0x50345E: 'mov ecx, dword ptr [eax + 0x28]',
            0x503461: 'call 0x534dc0',
            0x5034E8: 'push 7',
            0x5034F4: 'mov ecx, dword ptr [eax + 0x28]',
            0x5034F7: 'call 0x534dc0',
            0x503507: 'fld dword ptr [ebp - 0xbc]',
            0x50350D: 'fstp dword ptr [ebp - 0x2c]',
            0x503516: 'add ecx, 0x64c',
            0x503533: 'add eax, 0x4bc',
            0x503546: 'fsubr dword ptr [ebp - 0x6c]',
            0x50356A: 'fsubr dword ptr [ebp - 0x64]',
            0x5035BD: 'fstp dword ptr [ebp - 0xb0]',
            0x5035C9: 'call 0x487d60',
            0x5035CE: 'fld dword ptr [0x107e41c]',
            0x50364C: 'fld dword ptr [0x107ef40]',
            0x50365E: 'add ecx, 0x658',
            0x50367E: 'cmp dword ptr [ebp - 0x84], 0',
            0x503685: 'je 0x503721',
            0x5036F1: 'push 7',
            0x5036FD: 'mov ecx, dword ptr [edx + 0x28]',
            0x503700: 'call 0x534dc0',
            0x503727: 'add ecx, 0x4bc',
            0x503744: 'fldz',
            0x503746: 'fstp dword ptr [eax + 0x4c0]',
            0x503773: 'call 0x52d300',
            0x50379E: 'call 0x52d330',
            0x5037BF: 'call 0x546c20',
            0x52D30A: 'add eax, 0x64c',
            0x52D33A: 'add eax, 0x658',
            0x503C9D: 'call eax',
            0x503CA6: 'je 0x503d52',
            0x503D2D: 'call 0x534dc0',
            0x503DD3: 'call 0x534dc0',
            0x503F04: 'mov eax, dword ptr [edx + 0x80]',
            0x503F81: 'call 0x534dc0',
            0x503F97: 'add ecx, 0x4bc',
            0x503FAB: 'call 0x477f30',
            0x503FB6: 'call 0x487d60',
            0x503FD8: 'fadd dword ptr [ecx]',
            0x503FEF: 'fstp dword ptr [ebp - 0x2b8]',
            0x504001: 'fadd dword ptr [eax + 8]',
            0x504034: 'add ecx, 0x4bc',
            0x50134A: 'mov ecx, dword ptr [edx + 0x28]',
            0x50134D: 'call 0x534dc0',
            0x5013E2: 'mov ecx, dword ptr [ecx + 0x28]',
            0x5013E5: 'call 0x534dc0',
            0x501404: 'add edx, 0x64c',
            0x501492: 'call 0x534dc0',
            0x5014B3: 'cmp dword ptr [ebp - 0x84], 0',
            0x5014BA: 'je 0x5015ec',
            0x5015F8: 'add eax, 0x164',
            0x50160B: 'fsubr dword ptr [ebp - 0x30]',
            0x50168E: 'call 0x487d60',
            0x5016B8: 'fstp dword ptr [eax + 0x4c0]',
            0x5017AB: 'add ecx, 0x658',
            0x4F990B: 'fsub dword ptr [ebp - 0x24]',
            0x4F990E: 'fsubr dword ptr [ebp - 0x14c]',
            0x4F992A: 'jne 0x4f9e81',
            0x4F99DB: 'call 0x534dc0',
            0x4F9A62: 'call 0x534dc0',
            0x4F9A78: 'fadd dword ptr [ebp - 0x198]',
            0x4F9ACA: 'call 0x5dde50',
            0x4F9AF2: 'call 0x5de030',
            0x4F9AFD: 'add ecx, 0x598',
            0x4F9B1F: 'fstp dword ptr [ebp - 0x18c]',
            0x4F9B25: 'cmp dword ptr [ebp - 0x44], 0xb',
            0x4F9B33: 'cmp eax, 0x8e',
            0x4F9B38: 'jne 0x4f9d0d',
            0x4F9B7C: 'call 0x477f30',
            0x4F9B87: 'call 0x487d60',
            0x4F9C05: 'add ecx, 0x4bc',
            0x4F9C72: 'fstp dword ptr [ebp - 0x1bc]',
            0x4F9C7A: 'fstp dword ptr [ebp - 0x1b4]',
            0x4F9C82: 'fstp dword ptr [ebp - 0x1ac]',
            0x4F9CE8: 'add edx, 0x598',
            0x4F9D05: 'mov dword ptr [edx + 8], eax',
            0x4F9D08: 'jmp 0x4f9e3e',
            0x506F26: 'fsub dword ptr [ebp - 0x24]',
            0x506F29: 'fsubr dword ptr [ebp - 0x148]',
            0x506F45: 'jne 0x507579',
            0x506FFF: 'call 0x534dc0',
            0x507086: 'call 0x534dc0',
            0x5070A2: 'cmp dword ptr [edx + 0x518], 0',
            0x5070B8: 'mov edx, dword ptr [ebp - 0x180]',
            0x5070DC: 'call 0x5dde50',
            0x507104: 'call 0x5de030',
            0x507139: 'add edx, 0x164',
            0x50714A: 'call 0x477f30',
            0x507155: 'call 0x487d60',
            0x50715A: 'fld dword ptr [0x107a8e8]',
            0x5071C0: 'add edx, 0x164',
            0x507258: 'add eax, 0x598',
            0x507279: 'fstp dword ptr [ebp - 0x168]',
            0x507283: 'je 0x507510',
            0x507298: 'call 0x548e30',
            0x5072A0: 'jne 0x507366',
            0x50731D: 'call 0x534dc0',
            0x507333: 'add edx, 0x4bc',
            0x50735B: 'fstp dword ptr [ecx + 0x4c0]',
            0x507516: 'add edx, 0x4bc',
            0x548E82: 'cmp dword ptr [ebp + 8], 0x12',
            0x548E88: 'mov dword ptr [ebp - 4], 1',
        },
    )
    reals(c, {0x5035CE: 3, 0x50364C: -10, 0x50715A: 0.5})


def moves(sc, clips, keys, record):
    rows = []
    for n, tag, _, _, _, z, *_ in scales(clips, sc.alley_tracks):
        if n == 42:
            continue
        w = ask(clips, RECEIVE, 7, n, tag)
        for old, case, back, short in product((0, 1), ('過', '主敗', '掉', '門外'), (0, 1), (0, 1)):
            shape = (1.0, 1.0, z) if old else UNIT
            q = read(keys[7, n, tag, 'Block'], CENTER, GOAL, shape)
            start = read(keys[7, n, tag, 'BlockStart'], CENTER, GOAL, shape).origin
            x = vec((6.7, 0, 0.6) if back else (8.5, 0, 0))
            test = fan(
                RECEIVE, w, 0 if case == '門外' else 0.75, k=1 if back else 2, cosine=-0.8 if back else 1
            )
            require(test.back == bool(back) and test.core == (case != '門外'), 'finite fan inputs')
            d = inside(test, 5 if case == '掉' else 1, main=32767 if case == '主敗' else 0)
            # Two nonzero sentinel values make retention observable also after 1008 quantization.
            keep = ((2.0, 3.0, 4.0), (5.0, 6.0, 7.0))
            p = place(d, CENTER, x, q.origin, q.ball, start, back=back, keep=keep)
            a = p.target
            b = quantize(a, short)
            require(p.copy or a[4:] == keep, 'retain old components')
            record(
                'deny-place',
                n,
                tag,
                old,
                case,
                back,
                short,
                *map(fmt, (CENTER, x, shape, q.origin, q.ball, start)),
                hx(d.site),
                d.value,
                csv(map(hx, p.calls)),
                *map(fmt, a[3:]),
                int(p.copy),
                *map(fmt, b[3:]),
            )
            if (n, tag, old, short) == (19, 'M', 1, 0) and (not back or case == '過'):
                rows.append(
                    row(
                        case,
                        '背' if back else '正',
                        hx(d.site),
                        fmt(a.start),
                        fmt(b.start),
                        fmt(a.position) if p.copy else '保留',
                        fmt(a.velocity) if p.copy else '保留',
                    )
                )
    return rows


def dunks(clips, keys, record):
    view = []
    for n, tag in product(range(22, 28), LISTS):
        target = keys.get((18, n, tag, 'Block'))
        if not target:
            require((n, tag) == (24, 'M'), 'missing drive')
            continue
        a = stretch(n, distance(RIM, BASE), 180, keys[18, n, tag, 'ShootOut'])[1]
        q = read(target, BASE, RIM, a)
        pos = hybrid(q.origin, q.ball)
        w = ask(clips, DRIVE, 18, n, tag)
        test = fan(DRIVE, w, DT, k=1)
        d = dunk(test, k=1)
        require(d.site == 0x5018ED, '18 regular arm')
        for i in (0, 3, 6):
            p = power(True, i)
            x, _, z = scale(unit(flat(diff(q.origin, RIM))), p.speed)
            v = x, p.y, z
            record(
                'deny-dunk',
                n,
                tag,
                clips[18, n, tag].key,
                i,
                fmt(a),
                fmt(q.origin),
                fmt(q.ball),
                p.speed,
                p.y,
                fmt(flat(q.origin)),
                fmt(pos),
                fmt(v),
            )
            if i == 0 and tag == 'M':
                view.append(row(n, fmt(a), fmt(q.origin), fmt(q.ball), fmt(pos), fmt(v)))
    return view


def probe(clips, defense, g, n, own, code, t):
    block = defense.logic[code, own]
    q = clips[g, n, own]
    return delay(block.event_time('BlockIn'), q.event_time('ShootOut'), t)


def aim(book, clips, defense, keys, views, record):
    rows = []
    for g, n in [(11, 142), *((18, n) for n in range(28, 32))]:
        fn = SHORT if g == 11 else TIP
        for own, code in product(LISTS, QUERIES):
            w = ask(clips, fn, g, n, own)
            i, o, *_ = times(defense.logic[code, own], dt=DT)
            for t in (w.low, 0.125, 0.25, w.high, w.q):
                d = probe(clips, defense, g, n, own, code, t)
                require(d.out == w.q and d.late == (t == w.q), 'Q vs timing and equality')
                record(
                    'deny-delay',
                    g,
                    n,
                    own,
                    code,
                    t,
                    d.inside,
                    d.out,
                    d.time,
                    int(d.time < 0),
                    int(d.late),
                    i,
                    o,
                )
        if n not in (142, 28):
            continue
        goal, center, index = (GOAL, (4.0, 0, 0), 23) if g == 11 else (RIM, BASE, 26)
        item = lookup(book, index, 1, 0) if g == 11 else pick(book, index, 10000, 0)
        require(not item.air and not item.index, 'success 0')
        for tag, own, code, t in product(LISTS, LISTS, (8, 9, 19), (0.125, 0.25)):
            out = keys[g, n, tag, 'ShootOut']
            a = views[n, tag].xyz if g == 11 else stretch(n, distance(center, goal), 180, out)[1]
            hit = read(out, center, goal, a)
            anchor = hit.anchor if g == 11 else hit.ball
            d = probe(clips, defense, g, n, own, code, t)
            q = sample(item, d.time, anchor, goal=goal, allow_negative=True)
            require(q.ok and not d.late, 'predict inside')
            back = code == 19
            x = plus(center, (-0.8, 0, 0.6) if back else (1, 0, 0))
            start = read(keys[g, n, tag, 'BlockStart'], center, goal, a).origin if back else None
            z, saved = toward(g, center, goal, x, q.point, start)
            record(
                'deny-point',
                g,
                n,
                tag,
                own,
                code,
                t,
                int(back),
                *map(fmt, (center, goal, a, x, hit.origin, hit.ball)),
                index,
                item.index,
                item.duration,
                fmt(anchor),
                d.time,
                q.kind,
                *map(fmt, (q.point, z, saved)),
            )
            if tag == own == 'M' and (code == 8 or code == 19 and g == 18 and t == 0.125):
                rows.append(row(n, code, t, number(d.time), fmt(q.point), fmt(z), fmt(saved)))
    return rows


def report(c, sc, clips, keys, defense, views, book, record, check):
    verify(c)
    first = moves(sc, clips, keys, record)
    drive = dunks(clips, keys, record)
    points = aim(book, clips, defense, keys, views, record)
    document(
        'vector',
        '為什麼手上那顆 BALL 的 X 沒有送出去？',
        [
            [
                '## `502840` 的三個點',
                '',
                '固定 C2 中心 (7.5,0,0)、朝 +X 框，按[7 的 AniEnd](alley-finish.md)算 Z，C7 正面 (8.5,0,0) 或 K1 背後 (6.7,0,.6)。M，7:19，t=.75（門外改 0），選 10，無其他覆寫。下表用浮點模式，`deny-place` 另算[短值](block-relay.md)和單位尺度。',
                *table('例', '向', 'v29', 'C7+1212', '讀回 Q12', 'C7+1612', 'C7+1624'),
                *first,
                '',
                '* 過：`503461/4F7` 都拿 C2 查 Block，ORIGIN 的 XZ 配 BALL 的 Y，先寫 C7+1612。C2.v35 初讀減 C7 原位，清 Y、正規化、乘 3，再令 Y=−10。兩組也由 `503773/79E` 抄給 C2。這些寫入在 `503887` 前，不必先有回覆。',
                '* 背後 `503700` 再取 BlockStart 的 ORIGIN **只改落腳**；兩種都在 `503746` 清落腳 Y。主敗及 N=5 按相同旗選 ORIGIN，不在這裡清 Y；門外則向 Block 的 ORIGIN 走一單位，含 Y。1008 只帶落腳 XZ，Q+16 補 0。兩向量「保留」指本支沒換新，表給舊 (2,3,4) 和 (5,6,7) 當辨別值。',
            ],
            [
                '## `4FFD50` 的方向另算',
                '',
                '沿[等五灌](alley-follow.md)的中心 X=7、L+356=(8.3,2.9,0)，身高欄 180。給正面、t=1/16、過 75、餘 0；同一中心另試各灌。`50134D/3E5` 拿 C2 的實組號，取 Block；這次速度水平分量從**框**指向 ORIGIN。[方向餘數](block-contact.md)三類各留一個代表。M 24 只查到秒。',
                *table('18', '尺度', 'ORIGIN', 'BALL', 'C7+1612', 'C7+1624'),
                *drive,
            ],
            [
                '## `4F80F0` 與 `5060C0` 的第二次問秒',
                '',
                '門內 Q入、Q出 都問 C7：`u=f(Q入−(Q出−t))`，Q出≤t 會清值。`deny-delay` 獨立給下界、.125、.25、上界及恰 Q出，含未過時間門的代入；這五個號的主窗都不會碰上這個遲到分支。**負 u 不是遲到**。末兩欄是 C7 查號若真起播的推數，不用 Q 反算。',
                '另給 142 的中心 X=4、框 X=10.5，28 同上節，M、沿用各自的後設尺度。B+1304 指到區 23／26 的首個成功解，只算已進問秒支的取樣。背後 19 給 K1，其餘正面。',
                *table('號', '查 19', 't', 'u', '解回點', 'C7+1212', 'C7+1432'),
                *points,
                '',
                '* 142：`4F9A78` 將 ShootOut 的 ORIGIN.Y 加在 BALL.Y 再寫解。`4F9B33` 特例從原位朝預測點的地面投影走一單位，回蓋 +1432 的 XZ，Y 留預測值。',
                '* 28：`5070DC` 用 BALL，不加 ORIGIN.Y。`507104` 也查解，卻在 `507234` 起換掉該點。從框往 C2 三維走 .5 給 +1432，正面才取其地面投影；背後 `548E82` 遇組 18 回 1，`50731D` 另取 BlockStart 的 ORIGIN，再清 Y。這兩欄都不是直接讀出一個得分或掉球。',
            ],
        ],
        check,
    )
