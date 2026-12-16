"""ShootOut on D2 may sample D7's BALL. A V with a solution can ask for events even off mode 2."""

from itertools import product
from typing import NamedTuple

from client import instructions, require, row, single, table
from creation_ui import csv, witnesses
from jumper_ball import DT, path
from jumper_curve import marker, sample, show
from jumper_edges import GOAL, advance, edge
from jumper_notices import timing
from jumper_pool import lookup
from jumper_probe import document
from jumper_sounds import key
from opening_probe import census, string
from passing_probe import hx, indexed, slots
from pick_view import RENDER_BALL, Choice, source
from step_render import D, Visual, ball_link, update
from step_spatial import ZERO

TABLES = {
    'jumper-render': 'D6872 V1904 V2124 V2072 found actor gate to915C30 clearD after1904 reset2064 V1916 callsBALL write88',
    'jumper-lifetime': 'siteVA functionVA trigger field setVia value',
    'jumper-links': 'oldEvent step D2link D7link V1812 V1904 V1916 mode2Using change',
    'jumper-view': 'state mode found previous V2064 segments atoms keys tryCurve result V18 callVA afterMode',
    'jumper-offset': 'Dprevious lag Vfirst Dshoot firstV expire goal BAtGoal before1904 position after1904',
    'jumper-drawing': 'Dprevious lag Vfirst step B1272 old1904 V2064 atoms keys source callVA curve after1904',
}


class Release(NamedTuple):
    gate: str
    drop: bool = False  # 925250 on D, even if 915C30's inner test fails
    mode: int = 0
    start: bool = False
    solve: str = '保留'
    reads: int = 0
    actor: int | None = None


def release(link, mode, lock, blocked, found, actor):
    """After 91B9B7, non-null actor when read, no reentrant change between the two mode checks."""
    if not link:
        return Release('D空', mode=mode)
    if mode != 0:
        return Release('1904', mode=mode)
    if lock:
        return Release('2124')
    if blocked:
        return Release('2072', True)
    require(actor is not None, 'BALL lookup requires V+1812')
    return Release(
        '啟動', True, 2, True, '查得' if found else '空', 2 if found else 1, actor if found else None
    )


class View(NamedTuple):
    now: float
    segments: tuple
    names: tuple
    keys: tuple
    ok: bool | None
    point: tuple | None
    choice: Choice
    cache76: tuple | None


def view(item, sector, state, mode, previous, dt=DT, anchor=ZERO, *, mirror=False):
    """V.v23 ordinary path only, link retained, V+2116 and V+2088 zero. No changes from sound calls."""
    if item is not None:
        _, now, w = advance(item, previous, dt)
        edges = [edge(sector, item, i, mirror) for i in w]
    else:
        now, w, edges = single(single(previous) + single(dt)), (), []
    names = tuple(e.name for e in edges)
    keys = tuple(k for e in edges if (k := key(e.name, e.norm)) is not None)
    ok, point, cache = None, None, None
    if state != 2 and mode == 2 and item is not None:
        result = sample(item, now, anchor, mirror)
        ok, cache = result.ok, result.cache76
        if ok:
            point = result.point
    choice = source(state, mode, True, curve=item is not None, ok=ok)
    return View(now, tuple(w), names, keys, ok, point, choice, cache)


def drawing(item, sector, start, states, anchor=ZERO):
    """One call per step from the first V after release. Stop on caller's last sample."""
    mode, previous = 2, 0.0
    for step, state in enumerate(states):
        if step < start:
            continue
        v = view(item, sector, state, mode, previous, anchor=anchor)
        yield step, state, mode, v
        previous, mode = v.now, v.choice.mode


def stand_delay(dt):
    actor, issued = update(Visual(), dt, ((1, 19),))
    require(not issued and ball_link(1, 19) == '清', 'queued stand')
    for t in range(1, 128):
        actor, issued = update(actor, dt, ())
        if issued:
            return t
    raise ValueError('stand delay beyond probe')


def links(old, shoot, end7, end2):
    """D1:19 records injected on the supplied steps. No further attach or mode writes; before B reaches 2."""
    delay = stand_delay(DT)
    owner = 7 if old else 2
    held2, held7, mode, active = True, bool(old), 0, False
    for i in range(max(end2, end7) + delay + 1):
        changes = []
        if not i:
            changes.append('舊StealIn' if old else '不重連')
        if i == shoot:
            answer = release(held2, mode, False, False, True, owner)
            held2, active, mode = not answer.drop, answer.start, answer.mode
            changes.append('ShootOut')
        if i in (end7, end2):
            changes.append('J1:19')
        if i == end7 + delay:
            held7 = False
            changes.append('清D7')
        if i == end2 + delay:
            held2 = False
            changes.append('清D2')
        yield i, int(held2), int(held7), owner, mode, int(active), owner if active else None, csv(changes)


def verify(c):
    slots(c, D, {23: 0x919710, 25: 0x91B7D0})
    slots(c, RENDER_BALL, {23: 0x914780})
    census(
        c,
        {
            0x925330: (0x91B9AA, 0x91B9B7),
            0x915C30: (0x9254AE,),
            0x913D80: (0x913C69, 0x913E9B),
            0x915E80: (0x92588D,),
            0x9168D0: (0x9258D6, 0x925999, 0x926F4A),
            0x916A40: (0x97E3DC, 0x981D09, 0x982111),
            0x9257F0: (0x91BB1A,),
            0x9258A0: (0x91BBA8,),
            0x9258E0: (0x91BB61,),
            0x926F20: (),
            0x916930: (),
        },
    )
    require(
        [string(c, p) for p in (0x91BADD, 0x91BB24, 0x91BB6B, 0x915CD4, 0x915D1C)]
        == ['BlockIn', 'CatchIn', 'BallIn', 'BALL', 'BALL'],
        'clear and start',
    )
    require(indexed(c, 0x91E804, 18, 0x91E810) == 0x91E7C5, '1:19')
    instructions(
        c,
        {
            0x9225F9: 'cmp byte ptr [ebp - 0x38], 2',
            0x9225FD: 'je 0x922601',
            0x922604: 'call 0x9251f0',
            0x922612: 'call 0x9164a0',
            0x9164AA: 'mov dword ptr [eax + 0x770], 0',
            0x926C7A: 'cmp dword ptr [eax + 0x1af0], 0',
            0x926C81: 'je 0x926c9b',
            0x926C86: 'call 0x9251f0',
            0x926C8B: 'push 0',
            0x926C96: 'call 0x9163b0',
            0x925214: 'call 0x57f3b0',
            0x92521C: 'mov dword ptr [ecx + 0x1ad8], eax',
            0x925231: 'push eax',
            0x92523B: 'call 0x915bb0',
            0x57F3BA: 'mov eax, dword ptr [eax + 0xb0]',
            0x915BBD: 'mov dword ptr [eax + 0x714], ecx',
            0x9163B7: 'cmp dword ptr [ebp + 8], 1',
            0x9163BB: 'jne 0x9163de',
            0x9163E1: 'mov dword ptr [eax + 0x770], 0',
            0x9224F4: 'cmp byte ptr [ebp - 0x38], 1',
            0x9224FA: 'jmp 0x922512',
            0x9200BB: 'cmp ecx, 0x8f',
            0x9200C1: 'jne 0x9200e1',
            0x920934: 'cmp dword ptr [eax + 0x1ad8], 0',
            0x920942: 'push 0',
            0x920950: 'call 0x915b70',
            0x915B7D: 'mov byte ptr [eax + 0x84c], cl',
            0x91E7A8: 'sub ecx, 1',
            0x91E7B7: 'movzx eax, byte ptr [edx + 0x91e810]',
            0x91E7BE: 'jmp dword ptr [eax*4 + 0x91e804]',
            0x91E7C8: 'call 0x925250',
            0x92525A: 'mov dword ptr [eax + 0x1ad8], 0',
        },
    )
    instructions(
        c,
        {
            0x91B98C: 'cmp dword ptr [edx + 0x1ae0], 0x12',
            0x91B993: 'jne 0x91b9b1',
            0x91B9B7: 'call 0x925330',
            0x92533C: 'cmp dword ptr [eax + 0x1ae0], 0xb',
            0x92534F: 'cmp edx, 0x8f',
            0x925355: 'jne 0x92536f',
            0x92535A: 'call 0x9251f0',
            0x92536A: 'call 0x9163b0',
            0x925372: 'cmp dword ptr [ecx + 0x1ad8], 0',
            0x925379: 'je 0x9254bb',
            0x925388: 'call 0x916390',
            0x925392: 'je 0x9254bb',
            0x91639C: 'cmp dword ptr [eax + 0x770], 0',
            0x9163A3: 'sete cl',
            0x9253A1: 'call 0x915b90',
            0x9253AB: 'jne 0x9254bb',
            0x915B9A: 'mov al, byte ptr [eax + 0x84c]',
            0x92548A: 'mov ecx, dword ptr [eax + 0x1b04]',
            0x925490: 'push ecx',
            0x925494: 'mov eax, dword ptr [edx + 0x1b00]',
            0x92549A: 'push eax',
            0x92549E: 'mov edx, dword ptr [ecx + 0x1afc]',
            0x9254A4: 'push edx',
            0x9254A8: 'mov ecx, dword ptr [eax + 0x1ad8]',
            0x9254AE: 'call 0x915c30',
            0x9254B6: 'call 0x925250',
            0x915C5B: 'movzx ecx, byte ptr [eax + 0x818]',
            0x915C64: 'jne 0x915d86',
            0x915C6D: 'cmp dword ptr [edx + 0x770], 0',
            0x915C74: 'jne 0x915d86',
            0x915C7D: 'mov dword ptr [eax + 0x770], 2',
            0x915C8A: 'fldz',
            0x915C8C: 'fstp dword ptr [ecx + 0x80c]',
            0x915C95: 'fldz',
            0x915C97: 'fstp dword ptr [edx + 0x810]',
            0x915C9D: 'mov eax, dword ptr [ebp + 0x10]',
            0x915CA0: 'push eax',
            0x915CA1: 'mov ecx, dword ptr [ebp + 8]',
            0x915CA4: 'push ecx',
            0x915CA5: 'mov edx, dword ptr [ebp + 0xc]',
            0x915CA8: 'push edx',
            0x915CC6: 'call 0x5542e0',
            0x915CCE: 'mov dword ptr [ecx + 0x77c], eax',
            0x915CFE: 'mov ecx, dword ptr [eax + 0x714]',
            0x915D04: 'call 0xb3ae20',
            0x915D13: 'cmp dword ptr [ecx + 0x77c], 0',
            0x915D1A: 'je 0x915d7b',
            0x915D46: 'mov ecx, dword ptr [eax + 0x714]',
            0x915D4C: 'call 0xb3ae20',
            0x915D58: 'mov dword ptr [ecx], edx',
            0x915D5D: 'mov dword ptr [ecx + 4], edx',
            0x915D63: 'mov dword ptr [ecx + 8], eax',
            0x915D69: 'mov ecx, dword ptr [ecx + 0x77c]',
            0x915D6F: 'call 0x5dde50',
            0x915D80: 'fstp dword ptr [edx + 0x834]',
        },
    )
    instructions(
        c,
        {
            0x913D97: 'mov dword ptr [ecx + 0x714], 0',
            0x913DB1: 'mov dword ptr [eax + 0x770], 3',
            0x913DD4: 'mov dword ptr [eax + 0x77c], 0',
            0x913DE1: 'mov byte ptr [ecx + 0x818], 0',
            0x913E26: 'mov byte ptr [ecx + 0x84c], 0',
            0x91693D: 'mov byte ptr [eax + 0x818], cl',
            0x9257FC: 'cmp dword ptr [eax + 0x1af0], 0',
            0x92588D: 'call 0x915e80',
            0x915E8A: 'mov dword ptr [eax + 0x770], 0',
            0x915EDF: 'mov dword ptr [ecx + 0x77c], 0',
            0x9258AA: 'cmp dword ptr [eax + 0x1af0], 0',
            0x9258CB: 'push 0',
            0x9258D6: 'call 0x9168d0',
            0x9258EC: 'cmp dword ptr [eax + 0x1af0], 0',
            0x92598E: 'push 0',
            0x925999: 'call 0x9168d0',
            0x926F3F: 'push 0',
            0x926F4A: 'call 0x9168d0',
            0x9168DD: 'mov dword ptr [eax + 0x77c], ecx',
            0x916A4A: 'mov dword ptr [eax + 0x770], 3',
            0x916A64: 'fstp dword ptr [edx + 0x810]',
            0x916A6D: 'mov dword ptr [eax + 0x77c], 0',
            0x480A73: 'push 1',
            0x480A78: 'call 0x916950',
            0x91695D: 'mov byte ptr [eax + 0x845], cl',
            0x916976: 'fstp dword ptr [ecx + 0x848]',
            0x914D42: 'fstp dword ptr [ecx + 0x810]',
            0x914D4E: 'cmp dword ptr [edx + 0x77c], 0',
            0x914DB8: 'call 0x5de830',
            0x9154DF: 'cmp dword ptr [edx + 0x4f8], 2',
            0x9154E6: 'jne 0x91553c',
            0x9154EE: 'mov dword ptr [ecx + 0x770], 3',
            0x915521: 'call eax',
            0x915535: 'call eax',
            0x915537: 'jmp 0x915706',
            0x915542: 'cmp dword ptr [ecx + 0x770], 0',
            0x91555A: 'push 0x107ecd0',
            0x91559F: 'call 0xb3ae20',
            0x9155B6: 'call edx',
            0x9155CA: 'cmp dword ptr [eax + 0x770], 2',
            0x9155D9: 'cmp dword ptr [ecx + 0x77c], 0',
            0x9155E0: 'je 0x91563d',
            0x9155F0: 'fld dword ptr [eax + 0x810]',
            0x915605: 'call 0x5de030',
            0x91560F: 'je 0x91562d',
            0x915629: 'call eax',
            0x915633: 'mov dword ptr [ecx + 0x770], 3',
        },
    )
    witnesses(
        c,
        {
            695022: '*(_DWORD *)(this + 1916) = 0;',
            695551: 'if ( *(_DWORD *)(*((_DWORD *)this + 455) + 1272) == 2 )',
            695561: 'if ( *((_DWORD *)this + 479) != 0 )',
            695563: 'D *)this + 479), *((float *)this + 516), (float *)v123) != 0 )',
            695566: '*((_DWORD *)this + 476) = 3;',
            695663: '9), (int)v127, v126, v42, *((float *)this + 516), v129) == 0 )',
            695970: '*(this + 453) = a2;',
            696001: 'if ( *(_BYTE *)(this + 2072) == 0 && *(_DWORD *)(this + 1904) == 0 )',
            696007: '*(_DWORD *)(this + 1916) = sub_5542E0(v5, a3, a2, a4);',
            696010: 'result = sub_B3AE20(*(_DWORD *)(this + 1812), v13, *v8);',
            696017: 'result = (float *)sub_5DDE50(*(_DWORD *)(this + 1916), *v6, v6[1], v6[2]);',
            696070: '*(_DWORD *)(this + 1916) = 0;',
            696458: '*(this + 479) = a2;',
            696477: '*(this + 2072) = a2;',
            696516: '*(_DWORD *)(this + 1916) = 0;',
            700976: 'result = sub_925250((_DWORD *)this);',
            703835: '*(this + 1718) = 0;',
            703893: 'result = sub_916390((_DWORD *)v11[1718]);',
            703896: 'result = sub_915B90((_BYTE *)v11[1718]);',
            703930: 'sub_915C30(v11[1718], v11[1727], v11[1728], v11[1729]);',
            703931: 'return (unsigned __int8)sub_925250(v11);',
            704078: 'return sub_9168D0(*(_DWORD **)(this + 6872), 0);',
            704126: '::ScheduleGroupBase *)sub_9168D0(*((_DWORD **)v10 + 1718), 0);',
            704607: 'return sub_9163B0(*(_DWORD **)(this + 6872), 0);',
        },
    )


def report(c, pool, origin, play, record, check):
    verify(c)
    for args in product(range(2), range(4), range(2), range(2), range(2), (2, 7)):
        q = release(*args)
        record(
            'jumper-render',
            *args,
            q.gate,
            int(q.drop),
            int(q.drop),
            q.mode,
            int(q.start),
            q.solve,
            q.reads,
            q.actor,
        )
    for pc, case, field, site, value in (
        (0x913DD4, '初置', 1916, None, 0),
        (0x915CCE, 'ShootOut', 1916, 0x9254AE, '查解'),
        (0x915EDF, 'BlockIn', 1916, 0x92588D, 0),
        (0x9168DD, 'BallIn', 1916, 0x9258D6, 0),
        (0x9168DD, 'CatchIn', 1916, 0x925999, 0),
        (0x9168DD, '926F20', 1916, 0x926F4A, 0),
        (0x916A6D, '另重置', 1916, None, 0),
        (0x92525A, 'ShootOut尾', 6872, 0x9254B6, 0),
        (0x92525A, '1:19', 6872, 0x91E7C8, 0),
        (0x91695D, '480730標記', 2117, 0x480A78, 1),
    ):
        record('jumper-lifetime', hx(pc), hx(c.fn_at(pc)), case, field, hx(site), value)
    item = lookup(pool, 28, 1, 0)
    times = timing(play['M'], True, DT)
    for old in range(2):
        for row0 in links(old, times.shoot, 9, times.end):
            record('jumper-links', old, *row0)
    for s, m, found, a in product((1, 2, 3), (0, 2, 3), range(2), (0, 1.625, 1.75)):
        v = view(item if found else None, 28, s, m, a)
        record(
            'jumper-view',
            s,
            m,
            found,
            a,
            v.now,
            csv(v.segments),
            csv(v.names),
            csv(v.keys),
            int(v.ok is not None),
            int(v.ok) if v.ok is not None else None,
            v.choice.source,
            hx(v.choice.via),
            v.choice.mode,
        )
    rows = table('D過渡', 'lag', 'V 先', 'D 通知', '首取', '到期', 'GoalIn', '當時球', '原模式', '取位')
    seq = list(path(item, times, 0.5))
    expiry = seq[-1].step
    states = [r.after.state for r in seq] + [2] * 3
    for p, lag, first in product(range(2), repeat=3):
        d = timing(play['M'], p, DT).shoot + lag
        first_v = d + first
        for i, s, m, v in drawing(item, 28, first_v, states, marker(origin)):
            record(
                'jumper-drawing',
                p,
                lag,
                first,
                i,
                s,
                m,
                v.now,
                csv(v.names),
                csv(v.keys),
                v.choice.source,
                hx(v.choice.via),
                show(v.point),
                v.choice.mode,
            )
            if GOAL in v.names:
                line = p, lag, first, d, first_v, expiry, i, s, m, v.choice.source
                record('jumper-offset', *line, v.choice.mode)
                rows.append(row(*line))
    document(
        'view',
        '2 的 ShootOut 為何可能取 7 的 BALL？',
        [
            [
                '## 兩個方向的指標',
                '',
                '1. [第 13 步前](steal-view.md)，D2 的 `22:2` 已經 `922604 → 9251F0` 令 D2+6872 指 V、V+1812 指 D2，模式 +1904 歸 0。第 0 步 [7 舊段](steal-example.md) 的 `StealIn` 若趕上，旗 1 可把 D7+6872 也連 V、**V+1812 改指 D7**。這邊沒有回頭清 D2。',
                '2. 後讀的 `21:5` 不重連，旗 0；`11:3` 本身也不取 V，只在 D2 本來有 V 時清 V+2124。`925330` 只有 `11:143` 在前面另連一次。`jumper-links` 例中 D2 和 D7 可以同時指 V，而 V 只回指一人。',
                '3. `jumper-render` 從 `91B9B7` 起。外面要 D2+6872 非空、`916390` 即 V+1904=0、`915B90` 即 +2124=0，才 `9254AE → 915C30`。裡面還看 V+2072 零且模式仍零；外通內退也會 `9254B6 → 925250` 清掉 **D2+6872**。內外都過才寫模式 2、清 V+2060/+2064、[取解](jumper-shared.md)存 +1916。',
                '4. **取點讀的是 V+1812**。假設指標有效；`915D04` 已問一次 `B3AE20(BALL)`，查得解才用 `915D4C` 第二次回傳交 `5DDE50` 寫解 +88。不是從發通知的 D2 重取。拿不到解仍可能在模式 2。',
            ],
            [
                '## V 的開始步和第一個窗',
                '',
                '固定 C 有過渡、.125、28 success 0，B 先於繪圖，給 D2 [有無過渡與 lag](jumper-notices.md)。`V 先` 指當輪 V.v23 先於 D2.v23，所以要下一步才取第一窗。若是[全新載入](jumper-order.md)的成功例，取 0，1 僅作次序對照。假設 V 查得同一筆、時間不中斷、到期排球 2，後三步保持球 2，無其他覆寫或回合重置。`jumper-drawing` 的 curve 另給 [2 的靜態鍵](jumper-origin.md) 作數值對照，只在 V 真取解位置時列值。',
                *rows,
                '',
                '* `jumper-view` 獨立起點。`914DB8` 的[段界](jumper-edges.md) **在** `9154DF` 取位**前**。球 2 優先，給 B+1212 並轉模式 3。否則模式 2 有解才 `915605`；外推回 0 轉 3，這裡不交新三軸。沒有解就留 2。',
                '* `jumper-lifetime` 的欄 +6872 屬 D，其餘屬 V。兩人無方向、無待辦，假設各在接續片尾讀一筆 `1:19`（7 第 9 步、2 第 12 步）。`v99(1)` 走 `49BBAB`，J+20 留初值 0，故 7 在第 10 步即使收到 M 的 StealIn 也不再連一次。用[延遲站姿](step-render.md)扣 .13 後，`91E7C8` 只清各自 +6872。`480730` [有條件地標記 V](pick-view.md)：表中 `480A78` 限有解、B+1348=0 且（非 air 或 B+1341 非零）等條件成立，寫 +2117=1 也不清解。',
                '* `BlockIn` 經 `9257F0` 到 `915E80`、`BallIn / CatchIn` 經 `9258A0 / 9258E0` 到 `9168D0(0)` 都有清 +1916 的路，要另過 D+6896 等檢查。`916A40` 同清模式相關時間和 +1916，三次直呼不在上述路徑。`926F20` 直呼零。不能把 2 某次見到 `GoalIn` 當作已由 [Host 加分](jumper-score.md)。',
            ],
        ],
        check,
    )
