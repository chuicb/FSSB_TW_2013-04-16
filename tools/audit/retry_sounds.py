"""V windows vs. B and the Lua observations. None of these functions changes either score."""

from itertools import product
from typing import NamedTuple

from client import instructions, require, row, single, table
from creation_ui import csv, witnesses
from jumper_ball import DT
from jumper_curve import show
from jumper_edges import edge
from jumper_sounds import SOUND, key
from jumper_view import View, view
from opening_probe import string
from passing_probe import hx, slots
from pick_view import RENDER_BALL
from retry_probe import document
from retry_view import drawing, point
from steal_probe import number
from step_probe import reals

TABLES = {
    'retry-sight': 'case step state B1280 B1212 D12 modeIn old V2064 segments names keys status source v18 offered modeOut ground3',
    'retry-window': 'case previous lag Vfirst Dshoot Vstart expiry step state modeIn source V2064 segments names keys',
    'retry-cue': 'case step n sector list index segment end last name delta key call state source report H208 H212',
    'retry-nogoal': 'state hasSolution success B1343 IsNoGoal GetBallState',
    'retry-flags': 'case start1343 start1328 step state success B1337 B1343 B1328 IsNoGoal set2117 V2117 V2120',
}


class Sight(NamedTuple):
    step: int
    mode: int
    old: float
    sample: View
    offered: tuple | None


def see(x, d, piece, group):
    """V exists, no change of segment list or intervening handlers. Only from the first post-release window."""
    mode, t = 2, 0.0
    anchor = point(x, piece)
    for j in range(d.first, x.frames[-1].step + 1):
        b = group[j].ball
        r = view(x.item, x.copied.sector, b.state, mode, t, anchor=anchor, mirror=True)
        offered = b.point if r.choice.source == 'B+1212' else r.point
        yield Sight(j, mode, t, r, offered)
        mode, t = r.choice.mode, r.now


def missed(state, success, flag):
    """None means no solution. The Lua-facing accessor doesn't check +1337, time T or the report."""
    return int(state == 3 and success is not None and not success and flag != 0)


def flagstep(flag, age, dt=DT, *, drawing=False):
    """The two strict 2 s comparisons have opposite polarity, and different stores on expiry."""
    if bool(flag) != drawing:
        return flag, age
    t = single(single(age) + single(dt))
    if t <= 2:
        return flag, t
    return (0, t) if drawing else (1, 0.0)


def flags(group, initial, age):
    """Beginning just before the release B.v23. V updates once per step, B+1348=0, non-air."""
    v, t = 0, 0.0
    for j, w in group.items():
        initial, age = flagstep(initial, age)
        if w.queue == 2:
            v, t = 1, 0.0
        v, t = flagstep(v, t, drawing=True)
        yield j, initial, age, v, t


def verify(c):
    slots(c, RENDER_BALL, {23: 0x914780})
    require(
        [string(c, k) for k in (0x5DEBBB, 0x5DEC08, 0x5DEC4A, 0x5DEC95, 0x5DECB6)]
        == ['DunkGoalIn', 'DunkNoGoal', 'GoalIn', 'CollBoard', 'CollRim'],
        'names of boundaries',
    )
    require([string(c, i) for i in (0x9C4EDD, 0x9C4EE7)] == ['GetBallState', 'IsNoGoal'], 'accessors')
    instructions(
        c,
        {
            0x9147B4: 'movzx ecx, byte ptr [eax + 0x844]',
            0x91483E: 'movzx ecx, byte ptr [eax + 0x828]',
            0x914D27: 'fstp dword ptr [edx + 0x80c]',
            0x914D42: 'fstp dword ptr [ecx + 0x810]',
            0x914D4E: 'cmp dword ptr [edx + 0x77c], 0',
            0x914DB8: 'call 0x5de830',
            0x914F4B: 'push 0x11',
            0x914F6E: 'call 0x55f230',
            0x914F77: 'push 0x12',
            0x914F9A: 'call 0x55f230',
            0x915017: 'push 0',
            0x91503C: 'call 0x55f230',
            0x915045: 'push 1',
            0x915068: 'call 0x55f230',
            0x9150C1: 'push 0xe',
            0x9150E4: 'call 0x55f230',
            0x9154DF: 'cmp dword ptr [edx + 0x4f8], 2',
            0x9154EE: 'mov dword ptr [ecx + 0x770], 3',
            0x915521: 'call eax',
            0x915535: 'call eax',
            0x9155CA: 'cmp dword ptr [eax + 0x770], 2',
            0x9155D9: 'cmp dword ptr [ecx + 0x77c], 0',
            0x915605: 'call 0x5de030',
            0x91560F: 'je 0x91562d',
            0x915629: 'call eax',
            0x915633: 'mov dword ptr [ecx + 0x770], 3',
            0x5DEB91: 'call 0x5ddfb0',
            0x5DEBD3: 'cmp dword ptr [eax + 0xc], 0',
            0x5DEBDF: 'call 0x5ddfb0',
            0x5DEC06: 'jne 0x5dec1a',
            0x5DEC20: 'call 0x5ddfb0',
            0x5DEC48: 'jne 0x5dec59',
            0x5DECAA: 'call 0x5ded00',
            0x5DECB4: 'jne 0x5decc3',
        },
    )
    instructions(
        c,
        {
            0x480A45: 'call 0x5ded00',
            0x480A4F: 'je 0x480a62',
            0x480A68: 'movzx ecx, byte ptr [eax + 0x544]',
            0x480A73: 'push 1',
            0x480A78: 'call 0x916950',
            0x91695D: 'mov byte ptr [eax + 0x845], cl',
            0x916976: 'fstp dword ptr [ecx + 0x848]',
            0x915A10: 'movzx edx, byte ptr [ecx + 0x845]',
            0x915A30: 'fstp dword ptr [ecx + 0x848]',
            0x915A42: 'fcomp qword ptr [0x111e350]',
            0x915A4D: 'jne 0x915a5c',
            0x915A4F: 'push 0',
            0x915A57: 'call 0x916950',
            0x4802CC: 'fstp dword ptr [ecx + 0x530]',
            0x480327: 'mov byte ptr [eax + 0x53f], 1',
            0x4D6A90: 'mov byte ptr [eax + 0x53f], 0',
            0x4D6CB4: 'mov byte ptr [ecx + 0x53f], 0',
            0x480C0D: 'movzx edx, byte ptr [ecx + 0x53f]',
            0x480C16: 'jne 0x480c67',
            0x480C2D: 'fstp dword ptr [ecx + 0x530]',
            0x480C3F: 'fcomp qword ptr [0x111e350]',
            0x480C4A: 'jne 0x480c67',
            0x480C52: 'mov byte ptr [eax + 0x53f], 1',
            0x480C61: 'fstp dword ptr [ecx + 0x530]',
            0x9C4ED8: 'push 0x9ed9d0',
            0x9C4EE2: 'push 0x9ed970',
            0x9ED97D: 'cmp dword ptr [ecx + 0x4f8], 3',
            0x9ED984: 'jne 0x9ed9c8',
            0x9ED98C: 'cmp dword ptr [eax + 0x518], 0',
            0x9ED993: 'je 0x9ed9c8',
            0x9ED9A1: 'call 0x5ddfb0',
            0x9ED9AB: 'jne 0x9ed9c4',
            0x9ED9B3: 'movzx eax, byte ptr [edx + 0x53f]',
            0x9ED9BC: 'je 0x9ed9c4',
            0x9ED9BE: 'mov al, 1',
            0x9ED9DD: 'mov eax, dword ptr [ecx + 0x4f8]',
            0x5DDFBA: 'mov al, byte ptr [eax + 9]',
            0x5DBE32: 'mov dl, byte ptr [ebp + 0xc]',
            0x5DBE35: 'mov byte ptr [ecx + 9], dl',
        },
    )
    reals(c, {0x915A42: 2, 0x480C3F: 2})
    witnesses(
        c,
        {
            695546: '*((float *)this + 515) = *((float *)this + 515) + a2;',
            695547: '*((float *)this + 516) = *((float *)this + 516) + a2;',
            695551: 'if ( *(_DWORD *)(*((_DWORD *)this + 455) + 1272) == 2 )',
            695553: '*((_DWORD *)this + 476) = 3;',
            695563: 'D *)this + 479), *((float *)this + 516), (float *)v123) != 0 )',
            695566: '*((_DWORD *)this + 476) = 3;',
            695663: '9), (int)v127, v126, v42, *((float *)this + 516), v129) == 0 )',
            695683: 'v4 = sub_B32BC0(*(char **)v127, "CollRim");',
            695690: 'v10 = sub_B32BC0(*(char **)v127, "CollBoard");',
            695697: 'v13 = sub_B32BC0(*(char **)v127, "GoalIn");',
            695703: 'sub_55F230(v14, 14, 0);',
            695798: 'sub_55F230(v12, 1, 0);',
            695803: 'sub_55F230(v11, 0, 0);',
            695829: 'sub_55F230(v9, 18, 0);',
            695834: 'sub_55F230(v8, 17, 0);',
            330896: 'sub_4459C0(a2, "DunkGoalIn");',
            330902: 'sub_4459C0(a2, "GoalIn");',
            330911: 'sub_4459C0(a2, "CollRim");',
            330915: 'sub_4459C0(a2, "CollBoard");',
            330921: 'sub_4459C0(a2, "DunkNoGoal");',
            163760: 'return sub_916950(v9, 1);',
            696486: '*(_BYTE *)(this + 2117) = a2;',
            696490: '*(float *)(this + 2120) = 0.0;',
            163531: '*(float *)(this + 1328) = 0.0;',
            163539: '*(_BYTE *)(this + 1343) = 1;',
            163842: 'if ( *(float *)(this + 1328) > 2.0 )',
            163844: '*(_BYTE *)(this + 1343) = 1;',
            163845: '*(float *)(this + 1328) = 0.0;',
            202042: '*(_BYTE *)(result + 1343) = 0;',
            202077: '*(_BYTE *)(*(_DWORD *)(this + 1488) + 1343) = 0;',
            775716: 'v30 = sub_9C7610(v29, "IsNoGoal", (int)sub_9ED970);',
            775717: 'v31 = sub_9C7660(v30, "GetBallState", (int)sub_9ED9D0);',
            798311: 'is + 2) + 1272) != 3 || *(_DWORD *)(*(this + 2) + 1304) == 0 )',
            798313: 'his + 2) + 1304)) == 0 && *(_BYTE *)(*(this + 2) + 1343) != 0;',
            798319: 'return *(_DWORD *)(*(this + 2) + 1272);',
            330475: 'return *(this + 9);',
        },
    )


def report(c, data, pieces, flights, hosts, record, check):
    verify(c)
    for b, s, flag in product((1, 2, 3), (None, 0, 1), range(2)):
        record('retry-nogoal', b, int(s is not None), s, flag, missed(b, s, flag), b)
    brief = table('例', '步', 'V 秒', '事件', '鍵', 'B', '原模式', '取位', '末模式', '本次報', 'H 末分')
    paths = table('D 過渡', 'lag', 'V 先', '首窗', '段界步', 'B', '模式', '取位')
    observations = table('例', '步', 'B', '解+9', '1337', '1343', 'IsNoGoal', 'V+2117', 'V+2120')
    for name, x in data.items():
        p = pieces[x.tag]
        group = flights[name]
        end = x.expiry
        final = hosts[name][-1].state.totals
        goal = int(x.item.tag == 'success')
        for initial, age in ((1, 0.0), (0, 0.0), (0, 1.875)):
            for j, f, a, v, t in flags(group, initial, age):
                w = group[j]
                q = missed(w.ball.state, goal, f)
                record(
                    'retry-flags',
                    name,
                    initial,
                    number(age),
                    j,
                    w.ball.state,
                    goal,
                    int(j >= end.step),
                    f,
                    number(a),
                    q,
                    int(w.queue == 2),
                    v,
                    number(t),
                )
                if initial and (
                    name in ('換段後', '離手後')
                    and j in (11, 12, 13)
                    or name in ('先備失', '殘中退')
                    and j in (16, 17)
                ):
                    observations.append(
                        row(name, j, w.ball.state, goal, int(j >= end.step), f, q, v, number(t))
                    )
        for prev, lag, first in product(range(2), repeat=3):
            d = drawing(p, x.time, prev, lag, first)
            main = prev and not lag and not first
            segments = []
            for snap in see(x, d, p, group):
                j, mode, old, r, target = snap
                w = group[j]
                b = w.ball
                source = r.choice.source
                labels = csv(r.segments), csv(r.names), csv(r.keys)
                if main:
                    record(
                        'retry-sight',
                        name,
                        j,
                        b.state,
                        number(w.after.total),
                        show(b.point),
                        int(j == d.landing),
                        mode,
                        number(old),
                        number(r.now),
                        *labels,
                        None if r.ok is None else int(r.ok),
                        source,
                        hx(r.choice.via),
                        show(target),
                        r.choice.mode,
                        w.thumps,
                    )
                if not r.segments:
                    continue
                segments.extend(r.segments)
                record(
                    'retry-window',
                    name,
                    prev,
                    lag,
                    first,
                    d.shoot,
                    d.first,
                    end.step,
                    j,
                    b.state,
                    mode,
                    source,
                    number(r.now),
                    *labels,
                )
                if name == '先備中':
                    paths.append(row(prev, lag, first, d.first, j, b.state, mode, source))
                if not main:
                    continue
                for n, i in enumerate(r.segments):
                    e = edge(x.copied.sector, x.item, i, True)
                    k = key(e.name, e.norm)
                    call = SOUND[k][2] if k is not None else None
                    record(
                        'retry-cue',
                        name,
                        j,
                        n,
                        x.copied.sector,
                        x.item.tag,
                        x.item.index,
                        i,
                        number(x.item.segments[i].total32),
                        int(i + 1 == len(x.item.segments)),
                        e.name,
                        number(e.norm),
                        k,
                        hx(call),
                        b.state,
                        source,
                        end.decision.points,
                        *final,
                    )
                if name in ('先備中', '先備失', '換段後', '離手後', '殘中退', '殘失退', '失序1', '中序3'):
                    brief.append(
                        row(
                            name,
                            j,
                            number(r.now),
                            labels[1],
                            labels[2] or '—',
                            b.state,
                            mode,
                            source,
                            r.choice.mode,
                            end.decision.points if end.decision.site else '—',
                            ':'.join(map(str, final)),
                        )
                    )
            require(segments == list(range(len(x.item.segments))), 'all segments in order, once in this sample')
    document(
        'sounds',
        '同樣的段界，報 0 和未報能聽出來嗎？',
        [
            [
                '## 先取事件，後選位置',
                '',
                'V+2116、+2088 零，D2 正常起動、解沒再被清，B 先、D2 其次、V 最後。`retry-sight` 自第一個 V 窗起列到 26。D12 表示人物在這步另有落地聲鍵 12，ground3 是 B 這步另有的[碰地鍵 3](retry-ball.md)次數。offered 是這支交給 V.v18 的點，**空白不是原點**。',
                '另接[主例 H 順序](retry-host.md)的最末結果，只作對照，不把回覆套回場上，也不假定 H 在段界步已處理。',
                *brief,
                '',
                '* `914DB8` 按 V+2064 的[段界窗](jumper-edges.md)查名，即使模式已是 3 也查。`retry-cue` 一個段界一列。本表的空白是未命中，不能用數字 0 代替。`DunkNoGoal` 是 `5DEC08` 的名字，沒有命中這裡的[三個比對](jumper-sounds.md)。`CollBoard` 可同窗兩筆。未執行播音。',
                '* `9154DF` 才檢查 **B=2 優先**，寫模式 3，直接交 B+1212。其餘若模式 2 且有解，`915605` 要回值真才交座標。外推回 0 時，`915633` 轉 3，這次不交點。仍留在球 3、模式 3 時，這支不因 B 在外推就把 B+1212 交給 V。',
            ],
            [
                '## 先備中：GoalIn 當步讀到球 3 還是 2？',
                '',
                '你可以只換 D 的過渡、讀 J 的 lag 或 [V 先](retry-view.md)。`retry-window` 只列有段界的窗。這個比較只重取 B 狀態與球 2 的位置，不把舊 D 時點的 +88 當新時點的。',
                *paths,
            ],
            [
                '## 另問 Lua 的 IsNoGoal',
                '',
                '只把 `9C4EE2` 與 C L775716 的名稱接到 `9ED970`，給 this+8 指同一 B，**沒有假設實際呼叫**。`GetBallState` 直讀 B+1272；`IsNoGoal` 要它是 3、有解、解+9 零、B+1343 非零。不是查 +1337、+1345、`DunkNoGoal` 或 6702。表中 B、V 都已更新，+1343 初給 1。',
                *observations,
                '',
                '* `480240` 置 +1343，+1328 零；`4D6A90/4D6CB4` 另有清位。`retry-flags` 從離手步 B 更新前另給位 0、鐘 0 或 1.875。`480C3F` 嚴格 >2 才**置位、清鐘**。`retry-nogoal` 把無解分開。',
                '* `480A78` 取非 air、有 V、B+1348=0 的路，`916950(1)` 置 V+2117、清 +2120，**沒清 V+1916**。V 自己在 `915A42` 累秒嚴格 >2 才 `916950(0)`，和 B 的兩秒不是同一欄。只考察這幾個通知，另給站姿沒有清解。',
            ],
        ],
        check,
    )
