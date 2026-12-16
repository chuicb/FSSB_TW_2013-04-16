"""From the second D on the actual 1011 reply to 1016, BallIn and a possible second award."""

from typing import NamedTuple

from alley_link import notices
from alley_lob import RIM
from alley_probe import document
from assist_board import Seed, Step, step
from assist_extra import walk
from assist_probe import display
from assist_records import Shot, game, release
from assist_sides import by_key, person
from board_finish import attempt, choose
from board_follow import process, real
from board_origin import pick, stretch
from board_records import Readings, account
from board_release import replay, times
from board_return import apply, find
from client import instructions, require, row, single, table
from creation_ui import csv, witnesses
from jumper_draw import compare, limits
from jumper_origin import UNIT, sector, turn, world
from jumper_score import Host, award
from passing_probe import CHAR, hx, slots
from releases import query_time
from solutions import SET, manifest
from steal_probe import distance, number
from step_probe import reals
from step_spatial import fmt

TABLES = {
    'alley-choice': 'case extra step fourth near no clip input site Q C1212 C28 C1612 prior ORIGIN source point sector ifUnit scaleAfter',
    'alley-follow': 'case extra raw block no eighth sector slot time fourth Qhost reason reply H140 node2 H136 flag65C0 H88 new1372 first18 BallIn ShootOut end awarded launch due group B1344 held prev label6 arg7030 b2 b3 Hscore',
    'alley-replay': 'case extra raw block step push notices award old1348 old1349 pending role B1284 B1288 launch beforeB B1344 held C1828 probe expired after1272 after1276 after1344 after1348 after1349',
    'alley-sides': 'case extra raw block me v87 countAt1016 v86 atOut v88 arg atDue label6 ops clear1350 b2 body7070 sec',
}
TOKEN = 10000


class Target(NamedTuple):
    origin: tuple | None
    point: tuple
    sector: int
    unit: int


def aim(grid, no, center, yaw, prior, key, goal=RIM):
    """Given +12 and +28 at 512960. Never substitute the later 4D4860 result for the old scale."""
    origin = None if key is None else world(center, yaw, prior, key)
    plain = None if key is None else world(center, yaw, UNIT, key)
    if attempt(no).source == 'L356':
        point = plain = goal
    else:
        require(origin is not None, 'ORIGIN arm needs a known track')
        point = origin
    return Target(origin, point, sector(grid, point, goal=goal).index, sector(grid, plain, goal=goal).index)


def choose_path(name, extra, z, clips, boards, grid, shots, record):
    s = z.action
    v = choose(s.dunk, 1, up=True, value=s.value, extra=extra)
    n = v.no
    (first,) = boards[18, n, 'M']
    if n != 9:
        require(clips[18, n, 'M'] == first, 'same 18 selection')
    sample = shots.get((first.source, first.index))
    require((sample is None) == (n == 24), '18:24 M gap')
    center = z.change.point
    prior = z.pose.scale
    yaw = turn(center, RIM)[1]
    view = aim(grid, n, center, yaw, prior, sample.origin.xyz if sample else None)
    _, new = stretch(n, distance(center, RIM), 180, sample)
    inp = attempt(n)
    q = query_time(first.event_time('ShootOut'))
    record(
        'alley-choice',
        name,
        extra,
        z.next_step,
        s.value,
        v.near,
        n,
        first.key,
        number(inp.score),
        hx(inp.site),
        number(q),
        fmt(center),
        yaw,
        fmt(z.change.target) if z.change.target else '',
        fmt(prior),
        fmt(view.origin) if view.origin else '',
        inp.source,
        fmt(view.point),
        view.sector,
        view.unit,
        fmt(new) if new else '',
    )
    return n, first, q, view


def replay_case(z, ticks, change, duration):
    """B at the start of the first 18 push after 1016. Use key 1, previous key 7 as in the 24 seed."""
    dt = z.spec.dt
    b = Seed(up=True).initial(dt)
    for f in replay(ticks, dt, duration, up=True, fourth=change.value, elapsed=z.trial.ball.clock + 2 * dt):
        if change.value:
            x = step(b, f, dt)
        else:
            require(not (f.shot or f.award or f.expired or f.mid.ball.pending), 'no fourth, no release')
            x = Step(f, b, b, b.advance(dt))
        require((x.after.keys.state, x.after.lob) == (f.ball.state, f.up), 'B states agree')
        yield x
        b = x.after


def record_frames(record, index, z, series):
    other = z.change.set1349
    for x in series:
        f = x.f
        y = x.after
        if f.award:
            require(x.mid.keys.prev == x.before.keys.key, 'grant copies current into previous')
        record(
            'alley-replay',
            *index,
            z.next_step + f.step,
            f.step,
            csv(f.atoms),
            hx(f.award),
            int(x.before.lob),
            int(other),
            csv(f.mid.ball.pending),
            f.mid.roles[1],
            x.mid.keys.key,
            x.mid.keys.prev,
            int(f.shot),
            x.mid.keys.state,
            int(x.mid.flag),
            x.mid.held,
            number(f.clock.elapsed),
            number(f.probe),
            int(f.expired),
            y.keys.state,
            y.keys.backup,
            int(y.flag),
            int(y.lob),
            int(other and y.lob),
        )
        other = other and y.lob


def sides(c, index, shot, fourth, last, record):
    main = None
    for me in (1, 2, 7):
        local = person(me, 2)
        former = by_key(me, last.mid.keys.prev)
        rec = account(18, fourth, Readings(air=None, f1340=0, f1348=1, role=2), local=local)
        require(rec.slot is None and rec.counter is None, 'not a rebound count here')
        out = release(game(1), shot, local, 3, group=18, fourth=fourth)
        require(out.launch == bool(fourth) and out.peer is None, '513560')
        t = None
        if last.f.expired:
            t = walk(c, 1, shot, local, former, last.mid, out.mark, group=last.f.group, aux=True, toss=True)
            if me == 2:
                main = t
        record(
            'alley-sides',
            *index,
            me,
            hx(rec.pc),
            rec.counter,
            hx(out.v86),
            csv(out.stores),
            int(t.result.v88) if t else None,
            t.result.arg if t else None,
            csv(t.result.stores) if t else '',
            t.sub if t else None,
            csv(t.ops) if t else '',
            hx(t.clear if t else None),
            t.result.points if t else None,
            csv(t.result.body or ()) if t else '',
            t.seconds if t else None,
        )
    return main


class Replay(NamedTuple):
    no: int
    reply: int
    token: int
    steps: tuple
    duration: float


def finish(c, record, book, z, index, played):
    name, extra, raw, block = index
    n, clip, q, view = played
    value = TOKEN if compare(limits(attempt(n).score).effective, False, raw) else 0
    item = pick(book, view.sector, value, 0)
    require(not item.air, 'nonair first choice')
    triple = value, view.sector, item.index
    h = z.reply.after
    t = real(q, z.spec.short)
    result = process(h._replace(h108=block), 2, z.action.value, t, item.duration)
    # 512960 wrote the three fields locally. No intervening changes; +1304 is still empty before 49DDC0.
    applied = apply(triple, triple, result.reply, distance(z.change.point, RIM), None, 0, None, up=True)
    require(
        find(book, applied.triple) == item and applied.award == bool(result.reply), '1016 preselected triple'
    )
    dt = z.spec.dt
    ticks = notices(clip, dt)
    timing = times(ticks)
    series = tuple(replay_case(z, ticks, applied, item.duration))
    record_frames(record, index, z, series)
    awards = [z.next_step + x.f.step for x in series if x.f.award]
    out = series[timing.shoot - 1]
    last = series[-1]
    b = last.mid
    launched = bool(out.f.shot)
    require(launched == bool(result.reply) == last.f.expired and out.f.step == timing.shoot, '18 release')
    hit = Shot(value, TOKEN, applied.wrote or 2, 22)  # The unused points field on an inert 18 is not a B write.
    trail = sides(c, index, hit, result.reply, last, record)
    due = tag = arg = points = more = None
    score = ''
    if trail:
        require(
            len(awards) == 2 and b.keys.prev == 2 and applied.wrote == 2 and b.held == (timing.shoot - 1) * dt,
            'repeated give and hold',
        )
        due = z.next_step + last.f.step
        tag = trail.sub
        arg = trail.result.arg
        points = trail.result.points
        more = 0
        end = award(Host(state=result.after.flag), points, value, more)
        score = ':'.join(map(str, end.after.totals))
        require(end.ok == bool(value) and last.after.keys.state == 2, 'Host and queue')
    else:
        require(not awards and not result.reply and b.keys.key == 1, 'inert 18')
    capture = z.next_step + timing.capture
    notify = z.next_step + timing.shoot
    record(
        'alley-follow',
        *index,
        n,
        value,
        view.sector,
        item.index,
        item.duration,
        z.action.value,
        number(t),
        result.cause,
        result.reply,
        result.after.h140,
        result.after.node(2),
        result.after.h136,
        result.after.flag,
        number(result.write),
        applied.wrote,
        z.next_step + 1,
        capture,
        notify,
        z.next_step + timing.end,
        csv(awards),
        int(launched),
        due,
        last.f.group,
        int(b.flag),
        b.held,
        b.keys.prev,
        tag,
        arg,
        points,
        more,
        score,
    )
    view_row = None
    if not extra and (name in ('等五灌', '等五補') or name in ('早有補', '八分', '短補') and not raw):
        view_row = row(
            name + ('再擋' if block else '失' if raw else ''),
            n,
            f'{z.action.value}→{result.reply}',
            value,
            view.sector,
            item.duration,
            csv(awards) or '—',
            notify if launched else '—',
            display(due),
            display(tag),
            display(arg),
            score or '—',
        )
    return view_row, Replay(n, result.reply, value, series, single(item.duration))


def verify(c):
    slots(c, CHAR, {97: 0x4CBED0})
    instructions(
        c,
        {
            0x538E44: 'add eax, 0x64c',
            0x538E4F: 'add ecx, 0x598',
            0x538F1A: 'call 0xb3b080',
            0x538FE0: 'call 0xb3b080',
            0x53907F: 'call 0x53a560',
            0x5391A2: 'call eax',
            0x53921F: 'call edx',
            0x512C32: 'movzx eax, byte ptr [edx + 0x544]',
            0x512C3B: 'je 0x512cf9',
            0x512C41: 'cmp dword ptr [ebp + 0x10], 0',
            0x512C45: 'je 0x512cf9',
            0x512C4B: 'cmp dword ptr [ebp + 8], 0',
            0x512C4F: 'jne 0x512ca2',
            0x512C51: 'call 0xaeaa00',
            0x512C84: 'mov byte ptr [ebp - 0xd], 0x1c',
            0x512C96: 'mov byte ptr [ebp - 0xd], 0x1f',
            0x512CA2: 'call 0xaeaa00',
            0x512CD1: 'mov byte ptr [ebp - 0xd], 0x16',
            0x512CEF: 'mov byte ptr [ebp - 0xd], 0x1b',
            0x512DCC: 'call 0x534dc0',
            0x512E29: 'call 0x534cf0',
            0x512E7B: 'fld dword ptr [edx + 0x16c]',
            0x512E90: 'fild dword ptr [ecx + 0x5c]',
            0x512E97: 'call 0x513340',
            0x512EE5: 'call 0x4c8f20',
            0x512EFC: 'mov eax, dword ptr [edx + 0x184]',
            0x512F02: 'call eax',
            0x512F75: 'call 0x534dc0',
            0x512FD2: 'call 0x534cf0',
            0x51302E: 'call 0x513360',
            0x51307C: 'call 0x4c8f20',
            0x513093: 'mov eax, dword ptr [edx + 0x184]',
            0x513099: 'call eax',
            0x513186: 'call 0x553d10',
            0x5131FE: 'call 0x553d10',
            0x513235: 'mov eax, dword ptr [edx + 0x550]',
            0x513267: 'push edx',
            0x51326D: 'push 0x12',
            0x513298: 'mov eax, dword ptr [edx + 0x90]',
            0x51329E: 'call eax',
            0xA4C222: 'call 0xa55c20',
            0xA55E9B: 'cmp dword ptr [ecx + 0x88], 0',
            0xA55EAA: 'cmp dword ptr [edx + 0x84], 0',
            0xA55EB9: 'cmp dword ptr [eax + 4], 0',
            0xA55ECD: 'mov byte ptr [ebp - 0x11], 0',
            0xA55EE8: 'mov dword ptr [ecx + 0x88], 1',
            0xA55F01: 'mov dword ptr [edx + 4], 0',
            0xA55F39: 'call 0x5542e0',
            0xA55F4A: 'call 0x5de810',
            0xA55F5B: 'fadd dword ptr [ebp - 0x4060]',
            0xA55F67: 'fstp dword ptr [ecx + 0x58]',
            0xA55F6A: 'mov dword ptr [0x11b65c0], 3',
            0xA55F7A: 'mov dword ptr [edx + 0x8c], 0',
            0xA18C20: 'mov edx, dword ptr [ecx + 0x58]',
            0xA18C42: 'call 0x512230',
            0x51233F: 'je 0x5127f7',
            0x512356: 'mov byte ptr [eax + 0x6c9], 1',
            0x512387: 'mov dword ptr [ecx + 0x550], edx',
            0x51239C: 'mov dword ptr [ecx + 0x554], edx',
            0x5123B1: 'mov dword ptr [ecx + 0x558], edx',
            0x5123C3: 'cmp dword ptr [ecx + 0x518], 0',
            0x5123CA: 'je 0x512567',
            0x512433: 'movzx eax, byte ptr [edx + 0x544]',
            0x51243C: 'jne 0x512567',
            0x51266B: 'mov dword ptr [eax + 0x55c], 2',
            0x5126A9: 'mov dword ptr [edx + 0x6d4], eax',
            0x512709: 'cmp dword ptr [eax + 0x518], 0',
            0x512710: 'je 0x5127c3',
            0x5127CF: 'movzx ecx, byte ptr [eax + 0x544]',
            0x5127D8: 'je 0x5127f2',
            0x5127ED: 'call 0x4d6650',
            0x51288F: 'mov dword ptr [ecx + 0x6d4], 0',
            0x512947: 'call 0x49ddc0',
            0x49DED7: 'call 0x5542e0',
            0x49DEE5: 'mov dword ptr [edx + 0x518], eax',
            0x49DF20: 'call eax',
            0x539CBC: 'call 0x4d4860',
            0x539CD3: 'call eax',
            0x539D18: 'fld dword ptr [0x1079ee4]',
            0x539D22: 'fld1',
            0x539D50: 'call edx',
            0x530036: 'cmp dword ptr [edx + 0x5dc], 0x12',
            0x530045: 'cmp dword ptr [eax + 0x6d4], 0',
            0x53005A: 'movzx eax, byte ptr [edx + 0x544]',
            0x530063: 'jne 0x53007d',
            0x530078: 'call 0x4d6650',
            0x4D6A2F: 'call 0x480650',
            0x4D6A67: 'mov dword ptr [edx + 0x508], eax',
            0x4D6A7E: 'mov dword ptr [edx + 0x504], ecx',
            0x480717: 'mov byte ptr [edx + 0x544], 0',
            0x480721: 'mov byte ptr [eax + 0x545], 0',
            0x52F979: 'call 0x513560',
            0x51356C: 'cmp dword ptr [eax + 0x6d4], 0',
            0x513573: 'je 0x51370f',
            0x51357C: 'call 0x53a290',
            0x53A35B: 'mov dword ptr [edx + 0x4f8], 3',
            0x513584: 'mov dword ptr [ecx + 0x5a4], 2',
            0x513591: 'mov byte ptr [edx + 0x6c9], 0',
            0x51363D: 'call eax',
            0x51366D: 'mov byte ptr [eax + 0xe19], 0',
            0x51369A: 'mov byte ptr [edx + 0x252], cl',
            0x4859C3: 'call 0x4e4270',
            0x4E4446: 'call 0x49b2a0',
            0x4E44E3: 'call eax',
            0x4E554B: 'movzx ecx, byte ptr [eax + 0x546]',
            0x4E5581: 'call 0x438e30',
            0x4E5592: 'mov byte ptr [ecx + 0x546], 0',
            0x4E567D: 'mov dword ptr [0x1188620], 0x14',
            0x4E59AE: 'mov dword ptr [0x1188620], 0x14',
            0x4E59C6: 'call 0x480650',
        },
    )
    reals(c, {0x539D18: 0.1})
    witnesses(
        c,
        {
            226947: '1348',
            226951: '% 6',
            226979: '% 4',
            227016: '534DC0',
            227028: '513340',
            227044: '534DC0',
            227056: '513360',
            227085: '553D10',
            227096: '553D10',
            227103: 'a5',
            227108: '1360',
            226709: '1737',
            226715: '1304',
            226719: '1348',
            226760: '4D6650',
            226808: '49DDC0',
            227210: '1748',
            227212: '53A290',
            227213: '1444',
            227214: '1737',
        },
    )


def report(c, sc, clips, boards, book, rounds, record, check):
    verify(c)
    grid, _ = manifest(sc.game_config[SET])
    rows = []
    replays = {}
    for name, z in rounds.items():
        s = z.action
        if not s or not s.site:
            continue
        for extra in range((6 if s.dunk else 4) if s.value else 1):
            x = choose_path(name, extra, z, clips, boards, grid, sc.origins, record)
            for raw, block in [(0, 0), (32767, 0)] + ([(0, 1)] if name == '等五灌' and not extra else []):
                index = name, extra, raw, block
                r, replays[index] = finish(c, record, book, z, index, x)
                if r:
                    rows.append(r)
            if name == '等五補' and not extra:
                v = x[3]
                require(v.sector == 26 and v.unit == 5, 'actual 16 scale vs unit')
                center = z.change.point
                loc = fmt(center)
                old = fmt(z.pose.scale)
                world_point = fmt(v.origin)
    document(
        'follow',
        '收到 1016 就授球，怎麼又在 BallIn 授一次？',
        [
            [
                '## 先選號，才查另一個動作的 ORIGIN',
                '',
                '取[第二下 D](alley-board.md)中交 `512960` 的幾例。6AA8、69A0、6AF4 關，+1348 非零。末參非零，灌先 13、補先 9，再[分兩種餘數](board-finish.md)覆號。`alley-choice` 用新的原數 0…5 取 22…27，0…3 取 28…31。P+92=50、+364=0。`513340 / 513360` 分別交 **80 / 約 72.6** 到 `4C8F20`，偶，v97 寫 10000 或 0。早有補末參 0 不覆號，18:9 用 P+72=50。',
                '',
                f'給 2 在 {loc}、朝正側，C+28=49152。等五補第 15 步，`50F470` 已給 16:1，`5391A2` 的[縮放](board-shape.md)為 `{old}`，**還沒推第一步**。這時查 18:28 的 ShootOut，轉後 ORIGIN 是 `{world_point}`，交 `5131FE` 落 **{v.sector} 區**。這是分區輸入，不是人在場外。若硬套單位縮放才是 {v.unit} 區。',
                '',
                '灌的 22…27 雖然也查鍵，`513186` 改交 L+356，正側三軸全同為 0 區。兩臂末參都為 2，取同區同組解序 0，限非 air。只用區號與解 T，不外推 K1 位移後的端點。`scaleAfter` 另給回播時仍在原點位、C+1224=180；[M 24 軌數例外](board-origin.md)不填。',
            ],
            [
                '## 1016 第四值與第八值分開',
                '',
                '給隔一步才取 1016，中間原槽首推沒跨 TipIn，無其他操作。`A55C20` 依 H+136、132、2 的節點 +4、H+108 查；保留 1 才寫 H+88 為[第七值加 T](board-follow.md)、置 65C0=3。另給「再擋」在兩筆之間 H+108 變 1。第八值仍可為 10000。',
                '',
                'M、有過渡，表取覆號餘數 0、投抽 0 或失投 32767。授球、離手、到期沿用 24 的步數。`alley-follow` 的 `ShootOut` 和 `end` 是若完整播放的通知時點；`launch` 才是有無離手。',
                *table('例', '號', '第四', '第八', '區', 'T', '授球', '離手', '到期', '6', 'v88 交鍵', 'Host'),
                *rows,
                '',
                '* `A18C42 → 512230` 非零置 +1737、寫 B 三欄，距框 ≤6.25 寫 2。**還沒換掉空的 B+1304**，跳過 v87 和舊解修正，但 `5127ED` 能先授球。零不授。兩臂都經 `49DED7` 換解、v78 開播；本機三欄已在 `512960` 寫好，回 0 也能拿到解。',
                '* 首授時現鍵／前鍵 **2／1**。第一推後，球已消化排的 1，+1348/+1349 清，+1344/+1350 仍在。`BallIn` 再看 +1748 非零、+1348 零，`530078` 又抄成 **2／2**。這些過渡例都再授；[取消過渡的對照](assist-board.md)未必。',
                '* `ShootOut` 看 +1748，不是第八值。非零才 `513560 → 53A290`，直寫球 3、角色 2、起鐘；`alley-replay` 逐次推到期或無效片尾。第八值 0 仍能離手，部分例子當步就到期。',
            ],
            [
                '## 前鍵在誰那台',
                '',
                'F=0，K=1，+1395 非零，+2024 零，+1480 另給 22，計次開、有 T，S+3609 在離手前另給 3，有輔助物件、比較如[助攻兩臂](assist-extra.md)。`alley-sides` 以三台相同步序對照，取到回 0 的也列，不把空欄補 0。',
                '',
                '等五灌相等時先問 19，2 這台 v88 交 2、到期加 605 和 609，另問 4、0、另加、8。**6:20 早在 1 的 PassOut 就問過**。不同台到達次序不由此決定，更不把兩次寫鍵當成實局助攻認證。',
                '',
                '18 這處沒有 6703；仍給 6702 到、8:7、階段 1、H+264=0、H+192=40、H+104=10000、額外分 0。相等交 2，不等交 0，另經[Host 確認](jumper-score.md)。沒有離手則沒有這次結算。',
            ],
        ],
        check,
    )
    return replays
