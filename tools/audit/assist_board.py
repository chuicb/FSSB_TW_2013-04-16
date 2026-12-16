"""Two 18:BallIn schedules with a distinct previous player. Track 1344, 1348 and 1350 separately."""

from itertools import product
from typing import NamedTuple

from assist_ball import Ball
from assist_extra import walk
from assist_probe import display, document
from assist_records import Shot, game, release
from assist_sides import PEOPLE, by_key, person
from board_finish import choose
from board_origin import aim, pick
from board_records import Readings, account
from board_release import Frame, replay, times
from board_return import points
from client import instructions, require, row, single, table
from creation_ui import csv, witnesses
from jumper_origin import GOAL, UNIT, turn, world
from passing_probe import hx
from pick_award import Possession
from pick_notices import sweep
from solutions import SET, manifest
from steal_probe import number

TABLES = {
    'assist-1350': 'function pc line use',
    'assist-board': 'case seed no list clip previous dt oldAir gate6A24 B1344 B1348 B1350 sign sector duration BallIn shoot end awards releaseState due group B1272 B1284 B1288 held',
    'assist-award': 'case step atoms oldKey oldPrev old1348 awardVA newKey newPrev shoot held mid1272 pending after1272 after1276 after1320 after1344 after1348 expired',
    'assist-board-sides': 'case K me local former v87 T1016 main7014 at3609 Tstart sub6 arg7030 Tfinish peer6702 main7070 extra clear1350 remaining1350 clock',
}
SITES = {
    0x4803AC: 163551,
    0x4805BB: 163616,
    0x4E1D88: 206931,
    0x4E1E5E: 206942,
    0x4E554B: 208298,
    0x4E5592: 208305,
    0x4E5876: 208083,
    0x50FCA2: 225518,
    0x511489: 226271,
    0x5201C1: 232757,
}


class Seed(NamedTuple):
    up: bool = False
    air: bool = False
    gate: bool = False

    @property
    def no(self):
        return choose(False, 1, up=self.up).no

    def initial(self, dt):
        """One 480730, with old key 1. 24:PassOut vs. a prior shot in 3, no intervening writer."""
        b = Ball(Possession(1, 7, 1 if self.up else 3, 2), 2.875, True, self.up)
        return b.queue(2).advance(dt, gate=self.gate, air=self.air)


SEEDS = {
    '普通': Seed(),
    '只舊air': Seed(air=True),
    '舊air開門': Seed(air=True, gate=True),
    '組24': Seed(up=True),
}


class Step(NamedTuple):
    f: Frame
    before: Ball
    mid: Ball  # before the possible queue of 2
    after: Ball


def step(before, f, dt):
    b = before
    first = bool(f.step == 1 and b.lob)
    second = bool('BallIn' in f.atoms and not b.lob)
    require(not (first and second), 'one award per B tick here')
    pc = 0x5127ED if first else (0x530078 if second else None)
    require(pc == f.award, 'independent 1016 / BallIn order')
    if pc:
        b = b.give(2)
    if f.shot:
        b = b.shoot()
    mid = b.queue(2) if f.expired else b
    after = mid.advance(dt)  # all selected new solutions are nonair, and lob already cleared at expiry
    # The reference replay starts at key 2, backup 3. Compare only fields invariant under this substitution.
    require(
        (mid.keys.state, mid.keys.pending, after.keys.state, after.lob)
        == (f.mid.ball.state, f.mid.ball.pending, f.end.ball.state, f.up),
        'board replay agrees',
    )
    return Step(f, before, b, after)


def trace(seed, ticks, dt, duration):
    b = seed.initial(dt)
    for f in replay(ticks, dt, duration, up=seed.up):
        x = step(b, f, dt)
        yield x
        b = x.after


def view(c, k, me, seed, shot, last):
    """The old solution is still present at the 1016 record test. No committed transaction is assumed."""
    mode = game(k)
    b = last.mid
    local = person(me, 2)
    former = by_key(me, b.keys.prev)
    old = Readings(air=int(seed.air), f1348=int(seed.up), role=2, flag6a24=int(seed.gate))
    rec = account(18, 1, old, local=local, count=mode.count)
    out = release(mode, shot, local, 3, group=18)
    t = walk(c, k, shot, local, former, b, out.mark, group=last.f.group, aux=True, toss=seed.up)
    require(not out.peer and out.launch and t.result.queue == 2, '18 out and due')
    return rec, out, t


def verify(c, record):
    instructions(
        c,
        {
            0x52FECC: 'cmp dword ptr [eax + 0x5dc], 0x18',
            0x52FED3: 'jne 0x52ff04',
            0x52FEDB: 'call 0x520110',
            0x52FEFF: 'jmp 0x5346d6',
            0x520117: 'push 2',
            0x520122: 'call 0x480650',
            0x52019E: 'mov dword ptr [ecx + 0x5a4], 2',
            0x5201B1: 'mov byte ptr [eax + 0x544], 1',
            0x5201C1: 'mov byte ptr [edx + 0x546], 1',
            0x480763: 'fstp qword ptr [ecx + 0x528]',
            0x48077D: 'mov byte ptr [eax + 0x540], 0',
            0x4807BA: 'mov byte ptr [ecx + 0x540], 1',
            0x4807C7: 'movzx eax, byte ptr [edx + 0x544]',
            0x4807D0: 'je 0x4807df',
            0x4807D8: 'mov byte ptr [ecx + 0x540], 1',
            0x4807FD: 'mov dword ptr [edx + 0x4f8], 2',
            0x51233F: 'je 0x5127f7',
            0x512433: 'movzx eax, byte ptr [edx + 0x544]',
            0x5124C2: 'mov byte ptr [eax + 0x249], dl',
            0x5124E8: 'call eax',
            0x51266B: 'mov dword ptr [eax + 0x55c], 2',
            0x5126A9: 'mov dword ptr [edx + 0x6d4], eax',
            0x5127CF: 'movzx ecx, byte ptr [eax + 0x544]',
            0x5127D8: 'je 0x5127f2',
            0x5127ED: 'call 0x4d6650',
            0x530036: 'cmp dword ptr [edx + 0x5dc], 0x12',
            0x53003D: 'jne 0x53007d',
            0x530045: 'cmp dword ptr [eax + 0x6d4], 0',
            0x53004C: 'je 0x53007d',
            0x53005A: 'movzx eax, byte ptr [edx + 0x544]',
            0x530063: 'jne 0x53007d',
            0x530078: 'call 0x4d6650',
            0x4D6A2F: 'call 0x480650',
            0x4D6A40: 'cmp dword ptr [ecx + 0x80], 9',
            0x4D6A47: 'je 0x4d6a84',
            0x4D6A61: 'mov eax, dword ptr [eax + 0x504]',
            0x4D6A67: 'mov dword ptr [edx + 0x508], eax',
            0x4D6A7C: 'mov ecx, dword ptr [eax]',
            0x4D6A7E: 'mov dword ptr [edx + 0x504], ecx',
            0x480717: 'mov byte ptr [edx + 0x544], 0',
            0x52F95B: 'cmp dword ptr [ebp - 0x657c], 0x12',
            0x52F962: 'je 0x52f973',
            0x52F979: 'call 0x513560',
            0x51356C: 'cmp dword ptr [eax + 0x6d4], 0',
            0x513573: 'je 0x51370f',
            0x51357C: 'call 0x53a290',
            0x51363D: 'call eax',
            0x51366D: 'mov byte ptr [eax + 0xe19], 0',
            0x51369A: 'mov byte ptr [edx + 0x252], cl',
            0x53A35B: 'mov dword ptr [edx + 0x4f8], 3',
            0x4E1DD0: 'call 0x581290',
            0x4E1E14: 'call 0x438e30',
            0x4803AC: 'mov byte ptr [eax + 0x546], 0',
            0x4805BB: 'mov byte ptr [edx + 0x546], 0',
            0x4E1D88: 'movzx ecx, byte ptr [eax + 0x546]',
            0x4E1E5E: 'mov byte ptr [ecx + 0x546], 0',
            0x4E554B: 'movzx ecx, byte ptr [eax + 0x546]',
            0x4E5592: 'mov byte ptr [ecx + 0x546], 0',
            0x4E5876: 'mov byte ptr [edx + 0x546], 0',
            0x50FCA2: 'mov byte ptr [edx + 0x546], 0',
            0x511489: 'mov byte ptr [eax + 0x546], 0',
        },
    )
    witnesses(
        c,
        {
            240014: '== 24',
            240016: '520110',
            232744: '480650',
            232756: '1348',
            232757: '1350',
            163707: '1348',
            163708: '1344',
            226744: '1748',
            226759: '1348',
            226760: '4D6650',
            240046: '== 18',
            240047: '1748',
            240048: '1348',
            240050: '4D6650',
            202035: '480650',
            202036: '!= 9',
            202038: '1288',
            202039: '1284',
            163681: '1348',
            227239: '3609',
            227242: '594',
        },
    )
    # Only explicit direct byte accesses; this does not address wider stores or aliasing.
    found = {
        p: (fn, op, arg)
        for fn in sorted(
            {c.fn_at(p) for p in SITES} | {0x4806A0, 0x480730, 0x4D6650, 0x512230, 0x513560, 0x53A290, 0x52EF50}
        )
        for p, op, arg in c.asm(fn)
        if 'byte ptr' in arg and '+ 0x546]' in arg
    }
    require(found.keys() == SITES.keys(), 'reviewed 1350 sites')
    for pc, line in SITES.items():
        fn, op, arg = found[pc]
        require(c.line[fn] <= line < c.stops[fn] and '+ 1350)' in c.lines[line], '1350 location')
        access = '讀' if op == 'movzx' else '寫' + arg[-1]
        require(
            ('!= 0' in c.lines[line] if access == '讀' else c.lines[line].endswith(f'= {arg[-1]};')),
            '1350 operand',
        )
        record('assist-1350', hx(fn), hx(pc), line, access)


def detail(record, name, item):
    f, old, b, after = item
    record(
        'assist-award',
        name,
        f.step,
        csv(f.atoms),
        old.keys.key,
        old.keys.prev,
        int(old.lob),
        hx(f.award),
        b.keys.key,
        b.keys.prev,
        int(f.shot),
        b.held,
        b.keys.state,
        csv(f.mid.ball.pending),
        after.keys.state,
        after.keys.backup,
        after.held,
        int(after.flag),
        int(after.lob),
        int(f.expired),
    )


def views(c, name, seed, shot, seq, record):
    current = {}
    for k, me in product((1, 2), PEOPLE):
        rec, out, t = view(c, k, me, seed, shot, seq[-1])
        r = t.result
        b = seq[-1].mid
        record(
            'assist-board-sides',
            name,
            k,
            me,
            int(me == 2),
            int(me == b.keys.prev),
            hx(rec.pc),
            rec.counter,
            out.main,
            out.mark,
            csv(out.stores),
            t.sub,
            r.arg,
            csv(r.stores),
            r.points,
            csv(r.body or ()),
            csv(t.ops),
            hx(t.clear),
            int(seed.up and not t.clear),
            t.seconds,
        )
        if k == 1:
            current[me] = t
    arg = current[2].result.arg
    got = [i for i in PEOPLE if 605 in current[i].result.stores]
    require(got == ([] if arg is None else [arg]), 'same schedule on all three machines')
    return arg, tuple(got), current[2].result.stores, current[2].ops


def report(c, sc, clips, book, record, check):
    verify(c, record)
    grid = manifest(sc.game_config[SET])[0]
    pos = (9.25, 0, 0)
    yaw = turn(pos, GOAL)[1]
    rows = table(
        '起點',
        '號',
        'dt',
        '過渡',
        '旗',
        '授',
        '離',
        '到',
        '球',
        '秒',
        '前鍵',
        '7030 值',
        '605 在',
        '2 到期 T',
        '2 到期查 R',
    )
    for (label, seed), tag, prev, dt, sign in product(SEEDS.items(), 'MF', range(2), (0.125, 0.05), range(2)):
        n = seed.no
        name = f'{label}/{tag}/{prev}/{dt}/{sign}'
        first = clips[18, n, tag][0]
        clip = clips[18, n, tag][-1]
        sample = sc.origins[first.source, first.index]
        index = aim(grid, n, GOAL, world(pos, yaw, UNIT, sample.origin.xyz))[1].index
        shot = Shot(10000 * sign, points=points(1.25))
        sol = pick(book, index, shot.value, 0)
        duration = single(sol.duration)
        require(not sol.air and (n, index) == ((28, 5) if seed.up else (9, 3)), 'nonair board examples')
        _, ticks = sweep(clip, prev, dt)
        m = times(ticks)
        seq = tuple(trace(seed, ticks, dt, duration))
        for item in seq:
            detail(record, name, item)
        a = seq[0].before
        last = seq[-1]
        b = last.mid
        awards = tuple(x.f.step for x in seq if x.f.award)
        require(
            last.f.expired and b.keys.prev == 1 + int(len(awards) == 2) and b.keys.key == 2,
            'all previously held by 1',
        )
        require(
            not b.lob and b.flag == a.flag == bool(seed.up or seed.gate and seed.air), 'same flag, not same key'
        )
        require(not last.after.held and not last.after.flag, 'cleared at later drain only')
        record(
            'assist-board',
            name,
            label,
            n,
            tag,
            clip.key,
            prev,
            dt,
            int(seed.air),
            int(seed.gate),
            int(a.flag),
            int(a.lob),
            int(seed.up),
            sign,
            index,
            number(duration),
            *m,
            csv(awards),
            seq[m.shoot - 1].after.keys.state,
            last.f.step,
            last.f.group,
            b.keys.state,
            b.keys.key,
            b.keys.prev,
            b.held,
        )
        arg, got, end, ops = views(c, name, seed, shot, seq, record)
        if tag == 'M' and sign and (seed.up or not prev and dt == 0.125):
            rows.append(
                row(
                    label,
                    n,
                    dt,
                    prev,
                    int(a.flag),
                    csv(awards),
                    m.shoot,
                    last.f.step,
                    b.keys.state,
                    f'{b.held:.3f}',
                    b.keys.prev,
                    display(arg),
                    display(got),
                    display(end),
                    display(ops),
                )
            )
    document(
        'board',
        '前鍵怎會是自己？兩次授給 2，第二次仍抄現鍵',
        [
            [
                '## 先讓球消化 2',
                '',
                '以下不是一般 Q 傳球。固定起鍵 1、前鍵 7，觀察三個 byte。排 2 之前給 B+1320=2.875、+1344=1。',
                '',
                '* **普通**：先前投失排 2，+1348/+1350 皆零、舊解非 air。`480730` 清秒和 +1344。另試舊解是 air、6A24 關／開；開才會重新置 +1344。',
                '* **組 24**：`52FEDB → 520110` 從球 1 排 2，還置 +1348、+1350。球處理時 `4807D8` 因 +1348 將 +1344 置 1，與舊解是否 air、6A24 無關。`assist-1350` 列另十個讀寫位置；不能說 +1350 就是 +1344。',
                '',
                '然後**另給** [1016](board-return.md) 已套組 18，第四值 1，沒有其他改鍵、改旗或插入列。不是從 `PassOut` 推出一定輪到 2。給 9 號（組 24 例改 28）、正側、位置 X=9.25、舊縮放 1、兩分、+1376=10000，取[首解](board-origin.md)。',
            ],
            [
                '## 回覆授一次，BallIn 還要再問一次',
                '',
                '步 1 是組 18 首推，之前 `5127ED` 可授。`4D6A2F` 排 1；階段 1，`4D6A67` 先把當時的 B+1284 抄到 +1288，`4D6A7E` 才寫新鍵。**沒有排除同鍵**。球消化 1 清 +1348，不清 +1344、+1350。',
                '',
                '表取 M、相等、K=1、三台套同一時序。旗為排 2 後的 +1344，球、秒、前鍵為到期排下一個 2 **之前**；授是呼點所在步，605 在哪一台是對各端分別計算，R 只列投者到期這段。',
                *rows,
                '',
                '1. 28、dt=.125、無過渡，`BallIn` 在第 1 步，+1348 仍開。只有 `5127ED` 一次，現鍵／前鍵為 **2／1**。有過渡則第 2 步才見，+1348 已清，`530078` 又呼 `4D6650`，抄成 **2／2**。改 .05 兩例都會重抄。',
                '2. `ShootOut` 到 `513560`，不走[組 12 的清點](assist-ball.md)。以 9、.125 為例，授球和離手同一步，排 1 後直寫 3，球消化 1 又回持球，故 +1320 到期讀到 **.625**；不是所有出手都能把這格凍住。',
                '3. 此處 +1347=0。`512230` 讀舊解，普通例投者本機可問 v87、加 585；舊 air 或 +1348 非零都跳過。**這不擋後來 v86、v88**。K=1、6AEC 開、有 T；離手前另給 S+3609=3，投者先清 3609、加 594，不加 600，亦無這處的 6703。',
            ],
            [
                '## 這不是判定「自己助攻」',
                '',
                'F=0、+1395=1、種類 1、+2024 零、C+1480 另給 22。到期與[兩臂](assist-extra.md)同樣給 R+4 有、+60=+84、查鍵回零。組 24 若到這裡 +1350 仍在，前鍵那台另問 8；同鍵時投者還會先問 4。`assist-board-sides` 也列 K=2、投失。',
                '',
                '這證明的是兩次賦值和幾個呼叫在所給條件下能相容，不是實局收序、主線採計或遊戲允許的得分規則。`assist-award` 只對照 [原先逐步表](board-release.md) 的通知、排程和球狀態，**刻意改過初始鍵與備份**。普通例和舊 air 例也不是由上一球的 11:1 推得。',
            ],
        ],
        check,
    )
