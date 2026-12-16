"""Local numerical witnesses: 6703, timer slice, 6702, 6603 and the two Game score copies."""

from itertools import product
from typing import NamedTuple

import clocks
import scoring
from client import instructions, require, row, single, table
from creation_ui import csv, witnesses
from jumper_probe import document
from passing_probe import indexed
from passing_ranges import neighbor
from steal_probe import number
from step_probe import reals

TABLES = {
    'jumper-wait': 'H264 G0 H100 H184 before6081 after6081 after184',
    'jumper-second': 'order step operation gameAcc G pending hold endCheck gate home phase',
    'jumper-modifier': 'initialActive code1007 code6702 b2 L868 b3 b4 team delta',
    'jumper-score': 'mode G pending flag65C0 H101 phase b2 same104 gate read pass new65C0 new6081 new184 phaseBeforeEnd set204 H208 H212',
    'jumper-copy': 'team Hbefore b2 b3 Hafter F screen257 Lbefore Lnew L128 UIbefore UInew UI968',
    'jumper-digits': 'old new seconds phase age active indices inAtlas',
}


class Host(NamedTuple):
    mode: int = 0  # H264
    game: int = 40  # H192
    pending: int = 0  # 6081
    hold: int = 0  # H184
    state: int = 3  # 65C0, as after 1007(11:3)
    phase: int = 1  # 6084, not L128
    key: int = 10000  # H104, not the player
    totals: tuple = (8, 7)


def request(h, blocked=False):
    """A47FA0. H100 controls a write to H184, not its replacement by the pending bit."""
    allowed = not blocked and (h.mode != 0 or h.game > 0)
    return h._replace(pending=int(allowed), hold=h.hold if blocked else 1)


def bonus(active, code, points):
    return {1: 1, 2: points, 3: 2}.get(code, 0) if active else 0


class Outcome(NamedTuple):
    gate: str
    read: bool
    ok: bool
    set204: bool
    after: Host


def award(h, b2, value, b3=0, team=0, h101=False):
    """Supplied lookup result P+32. Stop before the H264=1 end decision and its callbacks."""
    if h.state == 2 and not h101:
        return Outcome('未讀', False, False, False, h)
    b2, b3 = b2 & 255, b3 & 255
    reason = next(
        (
            r
            for test, r in (
                (not b2, '零'),
                (value != h.key, 'H104'),
                (h.phase != 1, '階段'),
                (not (h.pending or h.mode == 1 or h.mode == 0 and h.game > 0), '時間'),
            )
            if test
        ),
        '通過',
    )
    ok = reason == '通過'
    totals = tuple(x + (b2 + b3 if ok and i == team else 0) for i, x in enumerate(h.totals))
    after = h._replace(state=2, phase=5 if ok else h.phase, pending=0, hold=0, totals=totals)
    return Outcome(reason, True, ok, ok and bool(h.pending), after)


def closing(order):
    """Two one-second examples, not a transport schedule. Stop at end check if it happens first."""
    h = Host(game=1)
    a = 0.875
    require(order in ('先通知', '先過門'), 'clock order')
    for i, op in enumerate(
        ('6703', '鐘', '鐘', '6702') if order == '先通知' else ('鐘', '鐘', '6703', '6702'), 1
    ):
        end = False
        gate = ''
        if op == '6703':
            h = request(h)
        elif op == '6702':
            result = award(h, 2, h.key)
            gate, h = result.gate, result.after
        else:
            # Ordinary G slice. Embedded ball state 3: no S branch. No 3/8 calls in this sample.
            a, _, g, _, _, _, end = clocks.clocks(
                clocks.Tick(
                    ball=3,
                    hold=h.hold,
                    pending=h.pending,
                    dt=0.125,
                    game=h.game,
                    game_acc=a,
                    shot=24,
                    elapsed=2,
                )
            )
            h = h._replace(game=g)
        yield i, op, a, h, end, gate
        if end:
            return


class Copies(NamedTuple):
    logic: tuple
    phase: int
    ui: tuple
    changed: bool


def copies(totals, f=0, blocked=False, logic=(8, 7), ui=(8, 7)):
    """A35800 if delivered, then screen 5 command 1. L128 initially 1, UI968 initially 0."""
    scores = tuple(v & 255 for v in totals)
    if f & 16:
        return Copies(logic, 1, ui, False)
    return Copies(scores, 5, ui if blocked else scores, not blocked)


def digits(old, new, elapsed):
    t = single(elapsed)
    end = single(0.24)
    use_new = t >= end * 0.5
    values = tuple(d for v in (new if use_new else old) for d in divmod(v, 10))
    return (
        ('完' if t > end else '新' if use_new else '舊'),
        int(t <= end),
        values,
        all(0 <= v <= 9 for v in values),
    )


def verify(c):
    scoring.verify_counters(c)
    require(
        indexed(c, 0x686840, 1, 0x68689C) == 0x686197 and indexed(c, 0x6868F0, 1) == 0x686257, 'screen 5 cmd 1'
    )
    instructions(
        c,
        {
            0x439273: 'mov ecx, dword ptr [eax + 0x54]',
            0x43927C: 'mov eax, dword ptr [edx + 0x3c]',
            0x43927F: 'xor eax, dword ptr [ebp - 8]',
            0x439285: 'cmp dword ptr [ebp - 0x10], 1',
            0x43928B: 'cmp dword ptr [ebp - 0x10], 2',
            0x439291: 'cmp dword ptr [ebp - 0x10], 3',
            0x43929C: 'add ecx, 1',
            0x4392A7: 'shl edx, 1',
            0x4392B1: 'add eax, 2',
            0xA1BEC5: 'sub edx, dword ptr [ebp + 0x34]',
            0xA1BECE: 'mov dword ptr [eax + 0x364], edx',
            0xA3769D: 'mov al, byte ptr [edx + 0x364]',
            0xA376B7: 'mov edx, dword ptr [ecx + 0x54]',
            0xA376C6: 'mov ecx, dword ptr [eax + 0x3c]',
            0xA376C9: 'xor ecx, dword ptr [ebp - 0x402c]',
            0xA376CF: 'mov byte ptr [ebp - 0xd], cl',
            0xA376F7: 'call 0xc6f680',
            0xA3770A: 'call 0xc6f680',
            0xA3771A: 'call 0xc6f680',
            0xA3772A: 'call 0xc6f680',
            0xA37739: 'call 0xc6f780',
            0xA4C02E: 'call 0xa47fa0',
            0xA4C042: 'call 0xa481f0',
            0xA4C0BA: 'call 0xa48700',
            0xA47FEA: 'jne 0xa47fff',
            0xA47FF6: 'jg 0xa47fff',
            0xA48003: 'je 0xa4803a',
            0xA4800E: 'jne 0xa4803a',
            0xA48079: 'mov ecx, dword ptr [0x11b6090]',
            0xA48082: 'mov dword ptr [0x11b6090], ecx',
            0xA4808B: 'movzx eax, byte ptr [edx + 0x64]',
            0xA48091: 'jne 0xa480a0',
            0xA482AC: 'mov dword ptr [eax + 0x80], 0',
            0xA484B6: 'movzx ecx, byte ptr [0x11b6081]',
            0xA484BF: 'je 0xa484d0',
            0xA484C4: 'fld dword ptr [0x107e41c]',
            0xA484CA: 'fstp dword ptr [edx + 0xcc]',
            0xA48574: 'mov dword ptr [0x1188620], 0x18',
            0xA48594: 'jne 0xa485c3',
            0xA485B9: 'je 0xa485c3',
            0xA59492: 'jle 0xa5949c',
            0xA5949A: 'jg 0xa594a3',
            0xA5949C: 'mov dword ptr [ebp - 8], 1',
        },
    )
    instructions(
        c,
        {
            0xA475A7: 'mov dl, byte ptr [ecx + 0xd0]',
            0xA475B9: 'mov cl, byte ptr [eax + 0xd4]',
            0xA35857: 'and eax, 0x10',
            0xA3585C: 'jmp 0xa35dcc',
            0xA35B03: 'mov dword ptr [ecx + 0x2f0], edx',
            0xA35B15: 'mov dword ptr [eax + 0x2f4], ecx',
            0xA35CAC: 'push 1',
            0xA35CBC: 'call edx',
            0xA35DC2: 'mov dword ptr [ecx + 0x80], 5',
            0x685F3C: 'movzx ecx, byte ptr [eax + 0x101]',
            0x685F45: 'je 0x68619c',
            0x685F74: 'movzx ecx, byte ptr [eax + 0x68689c]',
            0x685F7B: 'jmp dword ptr [ecx*4 + 0x686840]',
            0x686197: 'jmp 0x686838',
            0x6861C5: 'jmp dword ptr [eax*4 + 0x6868f0]',
            0x686263: 'call 0x69c910',
            0x69C983: 'mov dword ptr [edx + 0x3cc], ecx',
            0x69C98F: 'mov dword ptr [edx + 0x3d4], eax',
            0x69C9A9: 'mov dword ptr [ecx + 0x3d0], eax',
            0x69C9B5: 'mov dword ptr [ecx + 0x3d8], edx',
            0x69C9C3: 'mov byte ptr [eax + 0x3c8], 1',
            0x69C9CF: 'fstp dword ptr [ecx + 0x3dc]',
            0x69CA49: 'add edx, eax',
            0x69CA5F: 'cmp dword ptr [ebp - 0x30], 0',
            0x69CA70: 'jle 0x69cc37',
            0x69CABB: 'call 0xc407f0',
            0x693561: 'fld dword ptr [eax + 0x3dc]',
            0x693570: 'fstp dword ptr [ecx + 0x3dc]',
            0x69362E: 'fld dword ptr [0x109048c]',
            0x69364E: 'fcompp',
            0x693655: 'jp 0x69375d',
            0x6936BE: 'call 0xc407f0',
            0x693751: 'mov byte ptr [eax + 0x3c8], 0',
            0x693760: 'fmul qword ptr [0x107ab40]',
            0x693772: 'fcompp',
            0x693779: 'jp 0x693925',
            0x693916: 'call 0xc407f0',
            0x693B1B: 'call 0xc407f0',
        },
    )
    witnesses(
        c,
        {
            832020: 'v8 = *(_BYTE *)(this + 868);',
            832022: 'v9 = *(_DWORD *)(v6 + 84) ^ *(_BYTE *)(v6 + 60);',
            839552: 'if ( *(_DWORD *)(this + 264) == 0 && *(int *)(this + 192) <= 0 )',
            839573: '++dword_11B6090;',
            839576: '*(_DWORD *)(this + 184) = 1;',
            839637: 'if ( dword_11B65C0 != 2 || *(_BYTE *)(this + 101) != 0 )',
            839646: '*(_DWORD *)(this + 128) = 0;',
            839666: '|| *(_DWORD *)(this + 264) == 0 && *(int *)(this + 192) > 0) )',
            839672: '*(_DWORD *)(this + 212) += v9 + v6;',
            839676: '*(_DWORD *)(this + 208) += v9 + v6;',
            839696: '*(float *)(this + 204) = 3.0;',
            839697: 'sub_A47360(this, v5, v6, v9, v10);',
            839706: 'byte_11B6081 = 0;',
            839707: '*(_DWORD *)(this + 184) = 0;',
            839712: 'this, *(_DWORD *)(this + 208), *(_DWORD *)(this + 212)) != 0 )',
            839315: 'v17 = *(_BYTE *)(this + 208);',
            839316: 'v19 = *(_BYTE *)(this + 212);',
            831170: 'result = *(_DWORD *)(v14 + 4740) & 0x10;',
            831215: '*(_DWORD *)(this + 752) = v37;',
            831216: '*(_DWORD *)(this + 756) = v24;',
            831228: 'int))(*(_DWORD *)v35 + 160))(v35, 1, v29, v33 - (_BYTE *)v29);',
            831264: '*(_DWORD *)(this + 128) = 5;',
            406406: 'if ( *(_BYTE *)(this + 257) != 0 )',
            406494: 'sub_69C910(this, (int *)Src, (unsigned __int16)a4);',
            416480: '*(_DWORD *)(this + 972) = *(_DWORD *)(this + 980);',
            416491: 'v8 = *(unsigned __int8 *)Srcb + v6;',
            411829: 'v37 = 0.24f;',
            411833: 'if ( *(float *)(this + 988) >= v37 * 0.5 )',
            411847: 'sub_C407F0(*(_DWORD **)(this + 4 * i + 992), v20[i]);',
            411889: 'sub_C407F0(*(_DWORD **)(this + 4 * j + 992), v21[j]);',
            411949: '*(_BYTE *)(this + 968) = 0;',
        },
    )
    reals(c, {0xA484C4: 3.0, 0x69362E: 0.24, 0x693760: 0.5})


def report(c, record, check):
    verify(c)
    for m, g, x, b, p in product(range(2), (-1, 0, 1), range(2), range(2), range(2)):
        q = request(Host(mode=m, game=g, pending=p, hold=b), x)
        record('jumper-wait', m, g, x, b, p, q.pending, q.hold)
    rows = table('先後', '步', '動作', '累加', 'G', '6081', 'H+184', '查結束', '主分', '6084')
    for order in ('先通知', '先過門'):
        for i, op, a, h, end, gate in closing(order):
            record(
                'jumper-second',
                order,
                i,
                op,
                a,
                h.game,
                h.pending,
                h.hold,
                int(end),
                gate,
                h.totals[0],
                h.phase,
            )
            rows.append(row(order, i, op, a, h.game, h.pending, h.hold, int(end), h.totals[0], h.phase))
    for enabled, first, last, points, team in product(range(2), (0, 1, 2, 3, 257), (0, 1, 3), (0, 2), range(2)):
        d = bonus(enabled, first, 2)
        x = Host()
        z = award(x, points, x.key, d, team)
        record(
            'jumper-modifier',
            enabled,
            first,
            last,
            points,
            d,
            d & 255,
            last & 255,
            team,
            z.after.totals[team] - x.totals[team],
        )
    for args in product(range(2), (0, 1), range(2), (2, 3), range(2), (1, 5), (0, 2), range(2)):
        m, g, p, state, a, phase, b2, same = args
        q = award(Host(m, g, p, 1, state, phase), b2, 10000 if same else 0, h101=a)
        h = q.after
        record(
            'jumper-score',
            *args,
            q.gate,
            int(q.read),
            int(q.ok),
            h.state,
            h.pending,
            h.hold,
            h.phase,
            int(q.set204),
            *h.totals,
        )
    for team, pair, b3, f, blocked in product(range(2), ((8, 7), (98, 8), (255, 7)), (0, 2), (0, 16), range(2)):
        h = award(Host(totals=pair), 2, 10000, b3, team).after
        l0, u0 = (1, 0), (4, 5)
        v = copies(h.totals, f, blocked, l0, u0)
        record(
            'jumper-copy',
            team,
            csv(pair),
            2,
            b3,
            csv(h.totals),
            f,
            blocked,
            csv(l0),
            csv(v.logic),
            v.phase,
            csv(u0),
            csv(v.ui),
            int(v.changed),
        )
    for old, new in (((8, 7), (10, 7)), ((8, 7), (8, 11)), ((98, 7), (100, 7))):
        for i, t in enumerate(
            (0, 0.0625, neighbor(0.12, -1), single(0.12), 0.125, single(0.24), neighbor(0.24, 1), 0.25)
        ):
            stage, active, indices, ok = digits(old, new, t)
            record('jumper-digits', csv(old), csv(new), number(t), stage, i, active, csv(indices), int(ok))
    document(
        'score',
        '兩次看時間，兩次抄比分',
        [
            [
                '## 差一個次序，鐘到 0 還能加嗎？',
                '',
                '假設 Host 階段 6084=1，H+264=0，H+100/101=0，65C0=3（[1007](jumper-relay.md) 後）。H+192 是比賽秒 G。**不是**各步都送這些值。本機程式各段若依序走到，且無其他改動：',
                '* [6703](jumper-release.md) 到 `A47FA0`：`H+100=0` 且（H+264 非零或 G>0）才置 6081，否則清。另加一次 6090。只要 H+100=0 就寫 H+184=1，**即使 G 已是 0**。H+100 非零不等於清 H+184。',
                '* `jumper-second` 取[一般計時臂](clocks.md)的 G 分支，累加原 .875、Δ=.125；內嵌球另給 3，不進攻鐘、不觸發其他檢查。這兩次鐘只是獨立邊界例，**不是**說一條解只飛兩步。若先進結束判斷就停，未假設其回值。',
                *rows,
                '',
                '## `A481F0` 的兩個不同門',
                '',
                '1. [6702](jumper-expiry.md) 若到，先清 H+136、132。65C0=2 且 H+101=0 時**未進讀取**，`A48248` 也跳過清 6081 和 H+184。否則讀後寫 65C0=2、清 H+128。',
                '2. 要 b2 非零、i=H+104、6084=1，且 `6081 非零 或 H+264=1 或 (H+264=0 且 G>0)`。故 **G=0 可以過，沒置 6081 也可以過**，要看其餘條件。通過才按 P+32 到 H+208/212 加 **b2+b3**；改階段 5，有 6081 才另寫 +204=3.0，`A484E7` 才交 [6603](scoring.md)。',
                '3. 讀取臂即使沒加分，也走 `A48538` 清 6081、+184，K=2 重寫 24。`jumper-score` 給 H+184 初 1、隊 0、8:7、b3=0；停在 H+264=1 的達標另判前，非 Result。',
                '4. `jumper-modifier` 固定 1007 分值 2。修正開、當時完整碼 1/2/3，L+868 分別給 1/2/2。**257 不是 1**。b3 取 L+868 低 byte；b4 是後一次異或低 byte，不加進比分。即使 b3=2，投失帶 b2=0 也不過。',
            ],
            [
                '## 6603 要經過兩個開關',
                '',
                '* `jumper-copy` 另給 H、L、UI 不同的舊值。H 的兩個總分只交各自低 byte。F & 10h 非零不進 `A35800` 內臂，否則 L+752/756 是**覆寫**，再給畫面 5 命令 1，尾寫 L+128=5。',
                '* `685F30` 畫面 +257 非零，命令 1 經 `686197` 略過；零才從 `686257 → 686263 → 69C910`。UI+980/984 原值成為 +972/976，寫兩個新值，置 +968、清 +988。**原值不是從 L 舊分倒算**。',
                '* `jumper-digits` 只看後續 `693540` 的圖號參數，`age` 是比較例序，不是經過幾幀。令 T=.24f，+988 已加 dt。變動位 `<T/2` 給舊號，`≥T/2` 給新號，嚴格 `>T` 才清 +968。8:7 → 10:7 第一次加 .125 已給 `1,0,0,7`，再加 .125 才結束。100 與 255 是數值邊界，不保證能打到或[十位圖號](scoring.md)可用。',
            ],
        ],
        check,
    )
