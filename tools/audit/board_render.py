"""J delivery vs D's own TipIn. Probe the V.v23 position selection after each, not motion interpolation."""

from itertools import product
from typing import NamedTuple

from board_probe import NUMBERS, document
from board_touch import timing
from client import instructions, require, row, single, table
from creation_ui import witnesses
from opening_probe import census, string
from passing_probe import hx, indexed, slots
from pick_view import source
from steal_probe import number
from step_render import D
from step_spatial import FILE

TABLES = {
    'board-draw': 'group no list value drawVA first last initVA V1976 TipIn BallIn ShootOut',
    'board-d-event': 'group no atom type D7008 D6896 callVA link reset clear2126 clear1916 tryRelease',
    'board-lag': 'list no previousC previousD lag Vfirst tipC tipD step B1272 J notice prior1904 beforeV source V18 after1904',
}
VIA = {16: (0x919B62, 0x921DC4), 17: (0x919C42, 0x922884), 18: (0x919C62, 0x9229BD)}


class Event(NamedTuple):
    site: int | None = None
    link: bool = False
    reset: bool = False
    clear2126: bool = False
    clear1916: bool = False
    shot: bool = False


def notice(group, no, name, value, kind=True, blocked=False):
    if not kind or blocked:
        return Event()
    if name == 'ShootOut':
        if group == 18:
            return Event(0x91B9AA, shot=True) if value else Event()
        return Event(0x91B9B7, shot=True)
    site = {'TipIn': 0x91BBEF, 'ReboundIn': 0x91BC33, 'BallIn': 0x91BBA8}.get(name)
    if not site or not value:
        return Event(site)
    ball = name == 'BallIn'
    return Event(site, True, True, not ball and group == 17 and no in (6, 7), ball)


def initial(group, value, first):
    if not value:
        return None
    return 1.0 if group != 18 else single(first.event_time('TipIn') or 0.0)


class Picture(NamedTuple):
    step: int
    state: int
    delivered: int
    tip: int
    prior: int
    before: int
    label: str
    site: int | None
    after: int


def series(tip_c, tip_d, lag, first=False, *, value=1):
    """Step 1 = C's first push; D pushes old then takes J. V starts at 3 after a loose pass."""
    require(lag >= 0 and min(tip_c, tip_d) >= 1, 'finite delivery')
    mode = 3
    for step in range(1, max(tip_c, 1 + lag + tip_d) + 2):
        state = 1 if value and step >= tip_c else 2
        give = step == 1 + lag
        tip = step == 1 + lag + tip_d
        reset = value and (give or tip)
        read = 0 if reset and not first else mode
        q = source(state, read, True)
        after = 0 if reset and first else q.mode
        yield Picture(step, state, int(give), int(tip), mode, read, q.source, q.via, after)
        mode = after


def verify(c):
    slots(c, D, {23: 0x919710, 25: 0x91B7D0})
    require([indexed(c, 0x91AC30, i - 1) for i in VIA] == [0x919B5C, 0x919C3C, 0x919C5C], 'D cases')
    census(
        c,
        {
            0x921D20: (0x919B62,),
            0x9166C0: (0x921DC4, 0x922884, 0x9229BD),
            0x926BE0: (0x91BBEF, 0x91BC33),
            0x9258A0: (0x91BBA8,),
        },
    )
    for pc, label in (
        (0x91BB6B, 'BallIn'),
        (0x91BBB2, 'TipIn'),
        (0x91BBF6, 'ReboundIn'),
        (0x91B94F, 'ShootOut'),
        (0x922959, 'TipIn'),
        (0x91555A, 'BALL'),
    ):
        require(string(c, pc) == label, label)
    instructions(
        c,
        {
            0x9198AE: 'call 0xb8ff30',
            0x9199F5: 'add edi, 0x1adc',
            0x9199FB: 'mov ecx, 0x10',
            0x919A00: 'rep movsd dword ptr es:[edi], dword ptr [esi]',
            0x919A40: 'mov eax, dword ptr [edx + 0x1ae0]',
            0x919A52: 'sub ecx, 1',
            0x919A6E: 'jmp dword ptr [edx*4 + 0x91ac30]',
            0x919B62: 'call 0x921d20',
            0x919C42: 'call 0x9227e0',
            0x919C62: 'call 0x9228c0',
            0x921D4D: 'movzx ecx, byte ptr [eax + 0x1ae9]',
            0x921D55: 'push 0x10',
            0x921D5B: 'call 0x43e550',
            0x921D8A: 'fld1',
            0x921D98: 'call 0x926870',
            0x921DA4: 'cmp dword ptr [edx + 0x1af0], 0',
            0x921DAB: 'je 0x921dc9',
            0x921DB0: 'call 0x9251f0',
            0x921DB6: 'fld1',
            0x921DC4: 'call 0x9166c0',
            0x92280D: 'movzx ecx, byte ptr [eax + 0x1ae9]',
            0x922815: 'push 0x11',
            0x92281B: 'call 0x43e550',
            0x92284A: 'fld1',
            0x922858: 'call 0x926870',
            0x922864: 'cmp dword ptr [edx + 0x1af0], 0',
            0x922870: 'call 0x9251f0',
            0x922876: 'fld1',
            0x922884: 'call 0x9166c0',
            0x9228ED: 'movzx ecx, byte ptr [eax + 0x1ae9]',
            0x9228F5: 'push 0x12',
            0x9228FB: 'call 0x43e550',
            0x92292A: 'fld1',
            0x922938: 'call 0x926870',
            0x922944: 'cmp dword ptr [edx + 0x1af0], 0',
            0x922954: 'call 0x9251f0',
            0x922959: 'push 0x107f3a8',
            0x9229A1: 'mov eax, dword ptr [edx + 0x71c]',
            0x9229AB: 'call 0xb3b450',
            0x9229BD: 'call 0x9166c0',
            0x926913: 'fld dword ptr [edx + 0x1b2c]',
            0x92692A: 'mov edx, dword ptr [ecx + 0x71c]',
            0x926936: 'call 0xb40680',
        },
    )
    instructions(
        c,
        {
            0x925214: 'call 0x57f3b0',
            0x57F3BA: 'mov eax, dword ptr [eax + 0xb0]',
            0x92521C: 'mov dword ptr [ecx + 0x1ad8], eax',
            0x925225: 'cmp dword ptr [edx + 0x1ad8], 0',
            0x92523B: 'call 0x915bb0',
            0x915BBD: 'mov dword ptr [eax + 0x714], ecx',
            0x9166CA: 'mov dword ptr [eax + 0x770], 0',
            0x9166D9: 'fstp dword ptr [ecx + 0x80c]',
            0x9166E5: 'mov ecx, dword ptr [eax + 0x714]',
            0x9166EB: 'mov dword ptr [edx + 0x7b4], ecx',
            0x9166F4: 'fld dword ptr [ebp + 8]',
            0x9166F7: 'fstp dword ptr [edx + 0x7b8]',
            0x916700: 'add eax, 0xc',
            0x916706: 'add ecx, 0x7bc',
            0x916719: 'mov dword ptr [ecx + 8], eax',
            0x91B818: 'movzx ecx, byte ptr [eax + 0x1b60]',
            0x91B823: 'jmp 0x91e230',
            0x91B82D: 'cmp edx, dword ptr [0x11ed7b0]',
            0x91B83B: 'je 0x91e230',
            0x91B98C: 'cmp dword ptr [edx + 0x1ae0], 0x12',
            0x91B993: 'jne 0x91b9b1',
            0x91B99B: 'cmp dword ptr [eax + 0x1af0], 0',
            0x91B9A2: 'je 0x91b9af',
            0x91B9AA: 'call 0x925330',
            0x91B9B7: 'call 0x925330',
            0x91BBA8: 'call 0x9258a0',
            0x91BBEF: 'call 0x926be0',
            0x91BC33: 'call 0x926be0',
            0x926BEC: 'cmp dword ptr [eax + 0x1af0], 0',
            0x926BF8: 'cmp dword ptr [ecx + 0x1ae0], 0x11',
            0x926C0B: 'cmp eax, 6',
            0x926C1A: 'cmp edx, 7',
            0x926C22: 'call 0x9251f0',
            0x926C27: 'push 0',
            0x926C32: 'call 0x9163b0',
            0x926C46: 'mov byte ptr [eax + 0x84e], 0',
            0x926C52: 'call 0x9251f0',
            0x926C57: 'push 0',
            0x926C62: 'call 0x9163b0',
            0x9258AA: 'cmp dword ptr [eax + 0x1af0], 0',
            0x9258B6: 'call 0x9251f0',
            0x9258C6: 'call 0x9163b0',
            0x9258CB: 'push 0',
            0x9258D6: 'call 0x9168d0',
            0x9168DD: 'mov dword ptr [eax + 0x77c], ecx',
            0x9163E1: 'mov dword ptr [eax + 0x770], 0',
            0x9154DF: 'cmp dword ptr [edx + 0x4f8], 2',
            0x9154EE: 'mov dword ptr [ecx + 0x770], 3',
            0x915535: 'call eax',
            0x915542: 'cmp dword ptr [ecx + 0x770], 0',
            0x915551: 'cmp dword ptr [edx + 0x714], 0',
            0x915599: 'mov ecx, dword ptr [ecx + 0x714]',
            0x91559F: 'call 0xb3ae20',
            0x9155B6: 'call edx',
        },
    )
    witnesses(
        c,
        {
            702431: 'sub_43E550(v5, 16, *(unsigned __int8 *)(this + 6889), nullptr);',
            702435: 'sub_926870(this, *v2, 1.0);',
            702437: 'if ( *(_DWORD *)(this + 6896) != 0 )',
            702439: 'sub_9251F0(this);',
            702440: 'sub_9166C0(*(_DWORD *)(this + 6872), 1.0);',
            702728: 'if ( *(_DWORD *)(this + 6896) != 0 )',
            702731: 'sub_9166C0(*(_DWORD *)(this + 6872), 1.0);',
            702754: 'sub_43E550(v12, 18, *(unsigned __int8 *)(this + 6889), nullptr);',
            702758: 'sub_926870(this, *v7, 1.0);',
            702760: 'if ( *(_DWORD *)(this + 6896) != 0 )',
            702767: 'v3 = sub_B3B450((_DWORD *)this, *(_DWORD *)(this + 1820), *v5, *v6);',
            702768: 'sub_9166C0(*(_DWORD *)(this + 6872), v3);',
            704510: ')(this + 1820), a2, a3, *(float *)(this + 6956), 0, 0.0, 0.0);',
            703826: '*(_DWORD *)(this + 6872) = result;',
            703828: 'heduleGroupBase *)sub_915BB0(*(_DWORD **)(this + 6872), this);',
            695970: '*(this + 453) = a2;',
            696377: '*(_DWORD *)(this + 1904) = 0;',
            696379: '*(_DWORD *)(this + 1972) = *(_DWORD *)(this + 1812);',
            696380: '*(float *)(this + 1976) = a2;',
            696383: '*(_DWORD *)(this + 1980) = *(_DWORD *)(this + 12);',
            699333: 'sub_9258A0((int)v172);',
            699340: 'sub_926BE0((int)v172);',
            699346: 'sub_926BE0((int)v172);',
            704580: 'if ( *(_DWORD *)(this + 6896) != 0 )',
            704582: '(_BYTE *)(this + 6889) == 6 || *(_BYTE *)(this + 6889) == 7) )',
            704587: '*((_BYTE *)result + 2126) = 0;',
            704592: 'return sub_9163B0(*(_DWORD **)(this + 6872), 0);',
            704077: 'sub_9163B0(*(_DWORD **)(this + 6872), 0);',
            704078: 'return sub_9168D0(*(_DWORD **)(this + 6872), 0);',
            696248: '*(this + 476) = 0;',
            696458: '*(this + 479) = a2;',
        },
    )


def report(c, sc, board_clips, record, check):
    verify(c)
    require(single(sc.game_config[FILE].findtext('blendIn')) == single(0.1), 'D transition input')
    for (g, n, tag), cs in board_clips.items():
        for v in range(2):
            pc, init = VIA[g]
            record(
                'board-draw',
                g,
                n,
                tag,
                v,
                hx(pc),
                cs[0].key,
                cs[-1].key,
                hx(init) if v else '',
                number(initial(g, v, cs[0])),
                *(number(cs[-1].event_time(k)) for k in ('TipIn', 'BallIn', 'ShootOut')),
            )
    for (g, n), atom, k, h, v in product(
        ((16, 1), (17, 1), (17, 6), (17, 7), (18, 9)),
        ('TipIn', 'ReboundIn', 'BallIn', 'ShootOut'),
        range(2),
        range(2),
        range(2),
    ):
        d = notice(g, n, atom, v, k, h)
        record('board-d-event', g, n, atom, k, h, v, hx(d.site), *map(int, d[1:]))
    rows = table('順序', '第幾步', 'B 狀態', 'D', 'V 問前模式', '來源', '兩者更新後模式')
    for tag, n, prev, other, lag, first in product(('M', 'F'), NUMBERS, range(2), range(2), (0, 1), range(2)):
        q = board_clips[16, n, tag][-1]
        a = timing(q, prev)[0]
        b = timing(q, other)[0]
        for x in series(a, b, lag, first):
            record(
                'board-lag',
                tag,
                n,
                prev,
                other,
                lag,
                first,
                a,
                b + lag + 1,
                *x[:6],
                x.label,
                hx(x.site),
                x.after,
            )
            if (tag, n, prev, other, lag) == ('M', 1, 1, 1, 0):
                rows.append(
                    row(
                        'V→D' if first else 'D→V',
                        x.step,
                        x.state,
                        '取 J' if x.delivered else 'TipIn' if x.tip else '—',
                        x.before,
                        x.label,
                        x.after,
                    )
                )
    document(
        'render',
        '已連到 7，這一步卻還沒取他的 BALL',
        [
            [
                '## D 取 J 時已經有一次連結',
                '',
                '只看 Game 內 `919710` 的通常取列支，D+7008/7009 清，V 可得。[D+6876 起的 64 B](step-render.md) 中，組、號、值是 +6880/+6889/+6896 對 J+4/+13/+20。先推舊段才取列。16、17、18 分別落 `921D20 / 9227E0 / 9228C0`，各自選名交 `926870`，實播用 D+1820 組、倍率 1、D+6956 的 blendIn。',
                '* J+20 非零才 `9251F0`，寫 D+6872=V 及 V+1812=D，再 `9166C0` 置 V+1904=0、清 +2060，+1972 抄 +1812、+1980 起抄 +12。16、17 給 +1976=1；18 問 `B3B450` 的 **TipIn 原秒**，沒問到為 0，不是加過 .1 的 Q。`board-draw` 分首末段，特別看 18:9 和 18:16。',
                '* D.v25 類型對、+7008 清，`TipIn` 與 `ReboundIn` 皆到 `926BE0`。仍須當時 +6896 非零才再連、`9163B0(0)` 清模式。17:6/7 另清 +2126，沒有清 +1916。`BallIn` 的 `9258A0` 同樣要非零，還會 `9168D0(0)` 清 +1916。',
                '* `ShootOut` 是 18 才先問 +6896。過就 `91B9AA → 925330`，再過[兩層條件](jumper-view.md)才向 V 交 J 的解欄；不能用 11:3 那一支不問值的結論。`board-d-event` 的 tryRelease 止於入口。',
            ],
            [
                '## 同一張 J，交換 D 和 V',
                '',
                '假設 7 獨得回 1，16:1 M，有舊段可過渡，.125。C 第一次推新段為 1，C 推後跑 B，再給每次 D 和 V 各更新一次，V 在 `9154DF` 位置選擇前，無其他切換。D 在第 1 步取 J，第 2 步才開始推。',
                *rows,
                '',
                '第 1 步球仍 2，V 用 B+1212 並改模式 3。若 **V 先**，D 在 V 後取 J 能把模式收回 0，第 2 步 B 已套 1，V 可問 D 的 BALL。若 **D 先**，模式 3 留到第 2 步，這個分支沒有 v18；第 3 步 D 的 TipIn 才清掉。這不是第 3 步才[授球](board-touch.md)。',
                '`board-lag` 的 tipD 已含先推舊段和 lag；只比較這個位置分支，不把空呼址當球消失，也不把 V+1976 當延遲秒。舊解仍可有[另一套窗](jumper-view.md)。',
            ],
        ],
        check,
    )
