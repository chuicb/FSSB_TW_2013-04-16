"""Drawing 11:143 reconnects on both the J and the notice. Test the copied flag, not the current C7."""

from itertools import product
from typing import NamedTuple

from block_apply import receive
from block_clips import picture
from block_render import notice
from client import instructions, require, row, table
from creation_ui import witnesses
from jumper_ball import DT
from jumper_origin import UNIT, reflect, world
from jumper_shared import alias
from jumper_view import release, stand_delay
from opening_probe import string
from passing_probe import hx, indexed
from pick_notices import at, sweep
from retry_play import marks, trace
from retry_probe import document
from step_probe import reals
from step_spatial import fmt

TABLES = {
    'retry-guard': 'list no previous lag C1744atJ J20 Dread DIn DOut DOk Dend C1744afterIn D6896 callIn lookup connect',
    'retry-relink': 'no oldLink oldMode old1812 lock2124 block2072 found Dlink V1812 resetMode gate clearD mode resetTime solve reads write88',
    'retry-look': 'case previous lag Vfirst oldShoot readJ Cshoot Dshoot Dlanding Dend readStand stand Vstart due',
    'retry-alias': 'case sameManager J32 J36 J40 B V shared givenCenter givenBall write88 Dstep firstB',
}


class Drawing(NamedTuple):
    read: int
    shoot: int
    landing: int
    end: int
    queued: int
    stand: int
    first: int


def drawing(piece, s, previous=True, lag=0, vfirst=False):
    """J lag is the same for the change and the later stand J. V order does not move the +88 write."""
    require(lag >= 0, 'nonnegative lag')
    read = s.guard.inside + lag
    out, landing, end = (read + i for i in marks(trace(piece.clip, 'D', previous, blend=piece.blend)[1]))
    queued = s.end + lag
    stand = queued + stand_delay(DT)
    # The last push precedes the timer and read in D.v23.
    require(out <= queued and landing <= queued and end <= stand, 'no intervening J before drawing release')
    return Drawing(read, out, landing, end, queued, stand, out + int(vfirst))


def relink(no, link, mode, actor, lock, blocked, found):
    """D2.v25, live V throughout. `lock` sampled AFTER the earlier J, just before ShootOut."""
    require(no in (1, 143), 'two drawing paths')
    if no == 143:
        link, mode, actor = 1, 0, 2
    return link, mode, actor, release(link, mode, lock, blocked, found, actor)


def defender(no, clip, previous=True, lag=0):
    q = receive(no, 7)
    start = 3 + lag
    a, b, c, d, e = picture(no, clip, previous)
    require(c is None and a and b and d, 'ordinary defense')
    return q, start, tuple(start + i for i in (a, b, d, e)), notice('BlockIn', q.history)


def point(x, piece):
    return world(x.copied.position, 49152, UNIT, piece.ball)


def verify(c):
    require(indexed(c, 0x91E804, 18, 0x91E810) == 0x91E7C5, '1:19 drops D link')
    require(
        [string(c, i) for i in (0x91B94F, 0x91BADD, 0x91C678, 0x915CD4, 0x915D1C)]
        == ['ShootOut', 'BlockIn', 'SnLanding', 'BALL', 'BALL'],
        'D notices',
    )
    instructions(
        c,
        {
            0x50D4D8: 'mov dword ptr [eax + 0x6d0], ecx',
            0x50D5DB: 'call 0x49da90',
            0x49DB1D: 'cmp dword ptr [eax + 0x6d0], 1',
            0x49DB29: 'cmp dword ptr [ecx + 0x6d0], 2',
            0x49DB35: 'cmp dword ptr [edx + 0x6d0], 3',
            0x49DB41: 'cmp dword ptr [eax + 0x6d0], 8',
            0x49DB48: 'jne 0x49db53',
            0x49DB4A: 'mov dword ptr [ebp - 0x38], 1',
            0x49DB51: 'jmp 0x49db5a',
            0x49DB53: 'mov dword ptr [ebp - 0x38], 0',
            0x49DB8F: 'call edx',
            0x49DB9E: 'call 0x5493e0',
            0x4F4ABC: 'mov dword ptr [ecx + 0x6d0], 6',
            0x9198AE: 'call 0xb8ff30',
            0x9198EF: 'fstp dword ptr [eax + 0x1b98]',
            0x919918: 'call 0x91e670',
            0x9199BA: 'call 0x927190',
            0x9199DE: 'call 0x927450',
            0x919A7B: 'fld dword ptr [0x10a9bf8]',
            0x919A81: 'fstp dword ptr [eax + 0x1b98]',
            0x919A8D: 'mov dword ptr [ecx + 0x1b94], 0xfffffffe',
            0x919B42: 'call 0x920080',
            0x91E7C8: 'call 0x925250',
            0x91B818: 'movzx ecx, byte ptr [eax + 0x1b60]',
            0x91B82D: 'cmp edx, dword ptr [0x11ed7b0]',
            0x91B98C: 'cmp dword ptr [edx + 0x1ae0], 0x12',
            0x91B993: 'jne 0x91b9b1',
            0x91B9B7: 'call 0x925330',
            0x91BB1A: 'call 0x9257f0',
            0x9257FC: 'cmp dword ptr [eax + 0x1af0], 0',
            0x925803: 'je 0x925892',
            0x92580C: 'call 0x9251f0',
            0x92588D: 'call 0x915e80',
            0x91C6AF: 'push 0',
            0x91C6B1: 'push 0xc',
            0x91C6D4: 'call 0x55f230',
        },
    )
    instructions(
        c,
        {
            0x9200BB: 'cmp ecx, 0x8f',
            0x9200C9: 'call 0x9251f0',
            0x9200CE: 'push 0',
            0x9200DC: 'call 0x9163b0',
            0x920934: 'cmp dword ptr [eax + 0x1ad8], 0',
            0x920942: 'push 0',
            0x920950: 'call 0x915b70',
            0x925214: 'call 0x57f3b0',
            0x92521C: 'mov dword ptr [ecx + 0x1ad8], eax',
            0x92523B: 'call 0x915bb0',
            0x915BBD: 'mov dword ptr [eax + 0x714], ecx',
            0x915B7D: 'mov byte ptr [eax + 0x84c], cl',
            0x9163B7: 'cmp dword ptr [ebp + 8], 1',
            0x9163BB: 'jne 0x9163de',
            0x9163E1: 'mov dword ptr [eax + 0x770], 0',
            0x92533C: 'cmp dword ptr [eax + 0x1ae0], 0xb',
            0x92534F: 'cmp edx, 0x8f',
            0x925355: 'jne 0x92536f',
            0x92535A: 'call 0x9251f0',
            0x92535F: 'push 0',
            0x92536A: 'call 0x9163b0',
            0x925372: 'cmp dword ptr [ecx + 0x1ad8], 0',
            0x925388: 'call 0x916390',
            0x925392: 'je 0x9254bb',
            0x9253A1: 'call 0x915b90',
            0x9253AB: 'jne 0x9254bb',
            0x92548A: 'mov ecx, dword ptr [eax + 0x1b04]',
            0x925494: 'mov eax, dword ptr [edx + 0x1b00]',
            0x92549E: 'mov edx, dword ptr [ecx + 0x1afc]',
            0x9254AE: 'call 0x915c30',
            0x9254B6: 'call 0x925250',
            0x92525A: 'mov dword ptr [eax + 0x1ad8], 0',
            0x915C5B: 'movzx ecx, byte ptr [eax + 0x818]',
            0x915C64: 'jne 0x915d86',
            0x915C6D: 'cmp dword ptr [edx + 0x770], 0',
            0x915C74: 'jne 0x915d86',
            0x915C7D: 'mov dword ptr [eax + 0x770], 2',
            0x915C8C: 'fstp dword ptr [ecx + 0x80c]',
            0x915C97: 'fstp dword ptr [edx + 0x810]',
            0x915CC6: 'call 0x5542e0',
            0x915CCE: 'mov dword ptr [ecx + 0x77c], eax',
            0x915CFE: 'mov ecx, dword ptr [eax + 0x714]',
            0x915D04: 'call 0xb3ae20',
            0x915D13: 'cmp dword ptr [ecx + 0x77c], 0',
            0x915D46: 'mov ecx, dword ptr [eax + 0x714]',
            0x915D4C: 'call 0xb3ae20',
            0x915D6F: 'call 0x5dde50',
        },
    )
    reals(c, {0x919A7B: 0.13})
    witnesses(
        c,
        {
            224482: '*(_DWORD *)(this + 1744) = a5;',
            224503: 'sub_52CF00(this, 19, a4);',
            224504: 'return sub_49DA90((unsigned __int8 *)this, 0);',
            175284: 'v7 = *((_DWORD *)this + 436) == 1',
            175285: '|| *((_DWORD *)this + 436) == 2',
            175286: '|| *((_DWORD *)this + 436) == 3',
            175287: '|| *((_DWORD *)this + 436) == 8;',
            214718: '*(_DWORD *)(this + 1744) = 6;',
            698130: 'sub_91E670(this);',
            698147: 'qmemcpy((void *)(this + 6876), v37, 64);',
            698182: 'sub_920080(this);',
            699247: 'if ( *((_BYTE *)this + 7008) == 0 && a2 == dword_11ED7B0 )',
            699273: 'v228 = sub_B323E0(&v354, "ShootOut");',
            699276: 'if ( *((_DWORD *)v172 + 1720) == 18 )',
            699283: 'sub_925330(v172);',
            699316: 'v223 = sub_B323E0(&v344, "BlockIn");',
            699319: 'sub_9257F0(v172);',
            699641: 'v208 = sub_B323E0(&v306, "SnLanding");',
            699647: 'sub_55F230(v38, 12, 0);',
            701968: 'if ( *(unsigned __int8 *)(this + 6889) == 143 )',
            701970: 'sub_9251F0(this);',
            701971: 'sub_9163B0(*(_DWORD **)(this + 6872), 0);',
            702134: 'sub_915B70(*(_BYTE **)(this + 6872), 0);',
            703826: '*(_DWORD *)(this + 6872) = result;',
            703828: 'heduleGroupBase *)sub_915BB0(*(_DWORD **)(this + 6872), this);',
            703835: '*(this + 1718) = 0;',
            695957: '*(this + 2124) = a2;',
            695970: '*(this + 453) = a2;',
            696248: '*(this + 476) = 0;',
            703886: 'if ( *(this + 1720) == 11 && *((unsigned __int8 *)v11 + 6889) == 143 )',
            703888: 'sub_9251F0((int)v11);',
            703889: 'result = (unsigned __int8)sub_9163B0((_DWORD *)v11[1718], 0);',
            703893: 'result = sub_916390((_DWORD *)v11[1718]);',
            703896: 'result = sub_915B90((_BYTE *)v11[1718]);',
            703930: 'sub_915C30(v11[1718], v11[1727], v11[1728], v11[1729]);',
            703931: 'return (unsigned __int8)sub_925250(v11);',
            696001: 'if ( *(_BYTE *)(this + 2072) == 0 && *(_DWORD *)(this + 1904) == 0 )',
            696003: '*(_DWORD *)(this + 1904) = 2;',
            696007: '*(_DWORD *)(this + 1916) = sub_5542E0(v5, a3, a2, a4);',
            696010: 'result = sub_B3AE20(*(_DWORD *)(this + 1812), v13, *v8);',
            696017: 'result = (float *)sub_5DDE50(*(_DWORD *)(this + 1916), *v6, v6[1], v6[2]);',
            700976: 'result = sub_925250((_DWORD *)this);',
        },
    )


def report(c, data, pieces, book, defense, drive, record, check):
    verify(c)
    for tag, no, prev, lag in product('MF', (10, 13), range(2), range(2)):
        q, read, pushes, r = defender(no, defense.drawing[no, tag], prev, lag)
        require(q.me == 7 and not q.history and not r.lookup, '7 cannot relink there')
        record(
            'retry-guard',
            tag,
            no,
            prev,
            lag,
            q.me,
            q.history,
            read,
            *pushes,
            6,
            q.history,
            hx(r.pc),
            int(r.lookup),
            int(r.connect),
        )
    paths = table(
        '號', '先連', '舊模式', '+2124', '+2072', '有解', '結果', '清 D', '查 BALL 次數', '給解的點來自'
    )
    for args in product((1, 143), range(2), (0, 3), (2, 7), range(2), range(2), range(2)):
        no, link, mode, actor, lock, block, found = args
        connected, initial, who, r = relink(*args)
        record(
            'retry-relink',
            *args,
            connected,
            who,
            initial,
            r.gate,
            int(r.drop),
            r.mode,
            int(r.start),
            r.solve,
            r.reads,
            r.actor,
        )
        if (
            actor == 7
            and (link, mode, lock, block, found) in ((0, 3, 0, 0, 1), (1, 0, 0, 0, 1))
            or (no, link, mode, actor) == (143, 1, 3, 7)
            and (lock, block, found) in ((1, 0, 1), (0, 1, 1), (0, 0, 0))
        ):
            paths.append(row(no, link, mode, lock, block, found, r.gate, int(r.drop), r.reads, r.actor or '—'))
    short = table(
        '例', 'D 讀 J', 'C 離手', 'D 離手', 'D 落地聲', 'D 尾', '站姿 J', '站姿生效', 'V 首窗', 'C 到期'
    )
    drawings = {}
    for name, x in data.items():
        p = pieces[x.tag]
        for prev, lag, first in product(range(2), repeat=3):
            d = drawing(p, x.time, prev, lag, first)
            # 11:6 also has a ShootOut. Its first push is step 1; use the earlier of the two schedules.
            old = min(at(sweep(drive[x.tag], before, DT)[1], 'ShootOut') for before in (False, True))
            require(d.read < old, 'original D release preempted')
            record('retry-look', name, prev, lag, first, old, d.read, x.time.release, *d[1:], x.expiry.step)
            if prev and not first and not lag:
                drawings[name] = d
                if name in ('先備中', '先備失', '七先失', '十三失', '十三七先', '換段後', '離手後'):
                    short.append(row(name, d.read, x.time.release, *d[1:], x.expiry.step))
        w = point(x, p)
        for same in range(2):
            a, b, share = alias(book, same, x.copied.key, x.copied.key)
            require(a and b and share == bool(same), 'both lookups')
            t = drawings[name].shoot
            record(
                'retry-alias',
                name,
                same,
                *x.copied.key,
                int(a),
                int(b),
                int(share),
                fmt(x.copied.position),
                fmt(w),
                fmt(reflect(w, True)),
                t,
                t + 1 if share else None,
            )
    document(
        'view',
        '為什麼這次 2 又拿回自己的 BALL？',
        [
            [
                '## 7 的旗在改成 6 以前就裝好了',
                '',
                '步 3 `50D4D8` 先把 **7** 寫入 C7+1744。`50D5DB → 49DA90` 備 J；`49DB1D…53` 要 1/2/3/8，這筆 J+20 是 **0**。`4F4ABC` 是後來的邏輯通知才改成 6，沒有回頭改這筆 J。`retry-guard` 用兩份 D 段，`C1744afterIn` 是邏輯 In 後的欄位，不是作為 D 的輸入。',
                'D+7008=0、通知類型合。即使 D7 碰到 `BlockIn`，`91BB1A → 9257FC` 見 D7+6896 零，**不到** `92580C`。`BlockOut` 另為空臂。不可套用[值 1](block-render.md)的清解或重連。',
            ],
            [
                '## 2 有兩次機會指回自己',
                '',
                '給 V 存在，且無中途換指標。D2 套 `11:143` 時，`9200C9 → 9251F0` 寫 D2+6872 指 V，`915BB0` 寫 V+1812 指 D2。`9200DC` 清模式，`920950` 清 +2124。第二次是 `91B9B7 → 925330`，組 11 不看 J+20。`92535A/6A` **再連、再清模式**，不再清 +2124。',
                '下表是**第二次之前**故意改成 V+1812 指 7 的對照。`retry-relink` 的 V1812、resetMode 是外門前，mode 是離開後；found 是若查能否取到。',
                *paths,
                '',
                '* `9253A1` 看 +2124，外退不清 D。若到 `9254AE → 915C30` 內退，`9254B6` 仍清 D2+6872。過內門才寫 V+1904=2、清 +2060/2064、+1916 換解。`915D04` 先查一次，非空才 `915D4C` 再查，拿**第二次**的值寫解 +88。',
                '* `retry-alias` 取 J+32/36/40，不重讀新到的 +2048。只在相同未重建的管理器和串列才主張[同一物件](jumper-shared.md)。以抄到的位置、49152、單位縮放和[靜態第 15 鍵](retry-play.md)另給世界點，反 X 寫入；不是讀到實際 D 的骨架。firstB 是最早可讀新值，**未必用到**。',
            ],
            [
                '## D 的第 5 推',
                '',
                '給 `11:6` 的 D 第 1 步首推，兩種過渡取較早的原離手步。新段的 J 即使 lag=1 也趕在它之前。下表過渡 .1、lag=0、[D 先於 V](jumper-order.md)。lag 只推遲 D2 讀兩次 J，Vfirst 只改第一個窗。`SnLanding` 在 `91C6D4` 試鍵 12，不是球碰地。',
                *short,
                '',
                'D 先推、再扣站姿延時、才讀 J。`1:19` 讀入後還要扣 .13 至負，這裡等兩步，屆時 `91E7C8` 清的是 D+6872；D 片尾與這次清除不必同一步。[球位](retry-ball.md)及[段界](retry-sounds.md)各自再看球的狀態。',
            ],
        ],
        check,
    )
    return drawings
