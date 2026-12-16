"""Three independent reads: L868 at 1007/1016, low active byte at 6702, local tier at 6603."""

from itertools import product
from typing import NamedTuple

import peer
import scoring
from client import instructions, require, row, table
from creation_ui import witnesses
from gauge_clock import goal
from gauge_meter import Meter, sample
from gauge_probe import document
from jumper_route import follow
from jumper_score import Host, award, bonus, copies, request
from opening_probe import census, slot
from passing_probe import hx, indexed
from room_probe import at
from steal_probe import number

TABLES = {
    'gauge-fields': 'field6702 write6702 read6702 argH field6603 write6603 read6603 argL localOff size data',
    'gauge-save': 'id enabled D points x branch returned L868',
    'gauge-points': 'id points Dsave Ddue team hit b2 b3 b4 gate home away L752 L756 id6603 sum useExtraArt',
    'gauge-opponent': 'enabled F myTeam scorerTeam defaultTeam b2 b3 L128 before76 newHome newAway index base gain total stock after76',
    'gauge-own': 'enabled F myKey Dhere eighth oldTime read ask afterTime',
}


class Points(NamedTuple):
    base: int
    extra: int
    code: int

    @property
    def total(self):
        return self.base + self.extra


def save(op, points, tier, *, enabled=True):
    require(op in (1007, 1016), 'reviewed writers')
    return bonus(enabled, tier, points if op == 1007 else 2)


def result(points, stored, now):
    """6702 from L. Neither value comes from the A24 keyed list."""
    return Points(points & 255, stored & 255, now & 255)


def their_index(score, me, scorer, *, enabled=True, f=0):
    # Branch after delivery to Game.v96. me: P32 via 5807F0. scorer: P32 via 57B2B0.
    if f & 16 or not enabled or me is None or me == (scorer if scorer is not None else 0):
        return None
    return 31 + score.total if 2 <= score.total <= 6 else None


def field_sites(c, op, reader):
    writer, shape, _ = scoring.SCORE[op]
    return tuple(
        zip(
            scoring.sites(c, writer, peer.WRITE, shape), scoring.sites(c, reader, peer.READ, shape), strict=True
        )
    )


def cross(c, record):
    a = field_sites(c, 6702, 0xA481F0)
    b = field_sites(c, 6603, 0xA35800)
    rows = table('6702', '來源', '寫', 'H 讀', '6603', 'H 寫', 'L 讀', '畫面內位移')
    for n, m, op, src, off, dest, meaning in (
        (2, 2, 0xA484DA, 0xA35C26, 20, 'v15', '相等時分值'),
        (3, 7, 0xA484D5, 0xA35C4D, 21, 'a4', '差額'),
        (4, 8, 0xA484D0, 0xA35C74, 22, 'a5', '另讀作用'),
    ):
        x, y = a[n - 1]
        p, q = b[m - 1]
        code, i = at(c, op)
        arm, j = at(c, src)
        require(
            code[i][1] == 'movzx'
            and code[i][2].endswith('byte ptr ' + y.slot)
            and code[i + 1][1:] == ('push', code[i][2][:3]),
            'byte to A47360',
        )
        require(
            p.argument == dest and arm[j - 1][1:] == ('push', '1') and arm[j][1:] == ('lea', 'edx, ' + q.slot),
            'single byte from 6603',
        )
        record('gauge-fields', n, hx(x.pc), hx(y.pc), hx(op), m, hx(p.pc), hx(q.pc), hx(src), off, 1, meaning)
        rows.append(row(n, meaning, hx(x.pc), hx(y.pc), m, hx(p.pc), hx(q.pc), off))
    return rows


def verify(c):
    for layer in ('Game', 'GamePlayGround'):
        slot(c, layer, 28, 0xA1BDA0)
        slot(c, layer, 36, 0xA1ECE0)
        slot(c, layer, 96, 0xA35800)
    census(c, {0x439260: (0xA1BEB4, 0xA1EDF2)})
    scoring.verify_counters(c)
    instructions(
        c,
        {
            0x49D6B3: 'call 0x5813c0',
            0x49D6E9: 'mov eax, dword ptr [edx + 0x55c]',
            0x49D6EF: 'push eax',
            0x49D7A5: 'mov eax, dword ptr [edx + 0x70]',
            0x49D7A8: 'call eax',
            0xA1BDD5: 'push 0x3ef',
            0xA1BE7C: 'mov dword ptr [ecx + 0x364], 0',
            0xA1BEA7: 'je 0xa1bf1c',
            0xA1BEA9: 'mov ecx, dword ptr [ebp + 0x34]',
            0xA1BEB4: 'call 0x439260',
            0xA1BEC5: 'sub edx, dword ptr [ebp + 0x34]',
            0xA1BECE: 'mov dword ptr [eax + 0x364], edx',
            0xA1C115: 'call 0xa1a8d0',
            0xA1ED15: 'push 0x3f8',
            0xA1EDBC: 'mov dword ptr [ecx + 0x364], 0',
            0xA1EDE7: 'je 0xa1ee12',
            0xA1EDE9: 'push 2',
            0xA1EDF2: 'call 0x439260',
            0xA1EE03: 'sub ecx, 2',
            0xA1EE0C: 'mov dword ptr [edx + 0x364], ecx',
            0xA1EFCB: 'call 0xa1a8d0',
            0x439273: 'mov ecx, dword ptr [eax + 0x54]',
            0x43927C: 'mov eax, dword ptr [edx + 0x3c]',
            0x43927F: 'xor eax, dword ptr [ebp - 8]',
            0x439285: 'cmp dword ptr [ebp - 0x10], 1',
            0x439289: 'je 0x439299',
            0x43928B: 'cmp dword ptr [ebp - 0x10], 2',
            0x43928F: 'je 0x4392a4',
            0x439291: 'cmp dword ptr [ebp - 0x10], 3',
            0x439295: 'je 0x4392ae',
            0x43929C: 'add ecx, 1',
            0x4392A7: 'shl edx, 1',
            0x4392B1: 'add eax, 2',
            0x4392B9: 'mov ecx, dword ptr [ebp + 8]',
            0x4E4DFE: 'mov edx, dword ptr [ecx + 0x55c]',
            0x4E4E20: 'call 0xa37650',
            0x4E579F: 'push 0',
            0x4E57BC: 'call 0xa37650',
            0xA3769D: 'mov al, byte ptr [edx + 0x364]',
            0xA376B7: 'mov edx, dword ptr [ecx + 0x54]',
            0xA376C6: 'mov ecx, dword ptr [eax + 0x3c]',
            0xA376C9: 'xor ecx, dword ptr [ebp - 0x402c]',
            0xA376CF: 'mov byte ptr [ebp - 0xd], cl',
            0xA3770F: 'movzx ecx, byte ptr [ebp - 0xe]',
            0xA3771F: 'movzx edx, byte ptr [ebp - 0xd]',
            0xA3774D: 'call 0xa1a8d0',
            0xA484D0: 'movzx eax, byte ptr [ebp - 1]',
            0xA484D5: 'movzx ecx, byte ptr [ebp - 2]',
            0xA484DA: 'movzx edx, byte ptr [ebp - 0xd]',
            0xA484DF: 'movzx eax, byte ptr [ebp - 0xe]',
            0xA484E7: 'call 0xa47360',
            0xA47598: 'mov al, byte ptr [ebp + 0xc]',
            0xA4759B: 'mov byte ptr [ebp - 0x4025], al',
            0xA4763F: 'movzx edx, byte ptr [ebp + 0x10]',
            0xA4764F: 'movzx eax, byte ptr [ebp + 0x14]',
            0xA35857: 'and eax, 0x10',
            0xA3592D: 'mov dword ptr [ebp - 0x2028], 0',
            0xA35944: 'call 0x57b2b0',
            0xA35956: 'je 0xa35967',
            0xA3595E: 'mov ecx, dword ptr [eax + 0x20]',
            0xA35961: 'mov dword ptr [ebp - 0x2028], ecx',
            0xA35B03: 'mov dword ptr [ecx + 0x2f0], edx',
            0xA35B15: 'mov dword ptr [eax + 0x2f4], ecx',
            0xA35B64: 'push 4',
            0xA35B8B: 'push 4',
            0xA35BAF: 'push 4',
            0xA35BD6: 'push 4',
            0xA35BFD: 'push 4',
            0xA35BFF: 'lea edx, [ebp - 0x2028]',
            0xA35C24: 'push 1',
            0xA35C26: 'lea edx, [ebp - 0x203d]',
            0xA35C4B: 'push 1',
            0xA35C4D: 'lea edx, [ebp - 0x202d]',
            0xA35C72: 'push 1',
            0xA35C74: 'lea edx, [ebp - 9]',
            0xA35C8D: 'add ecx, 1',
            0xA35CAC: 'push 1',
            0xA35CBC: 'call edx',
            0xA35CCF: 'mov ecx, dword ptr [eax + 4]',
            0xA35CDF: 'je 0xa35dbc',
            0xA35D06: 'call 0x5807f0',
            0xA35D18: 'je 0xa35dbc',
            0xA35D24: 'mov edx, dword ptr [ecx + 0x20]',
            0xA35D27: 'cmp edx, dword ptr [ebp - 0x2028]',
            0xA35D2D: 'je 0xa35dbc',
            0xA35D33: 'movzx eax, byte ptr [ebp - 0x203d]',
            0xA35D3A: 'movzx ecx, byte ptr [ebp - 0x202d]',
            0xA35D41: 'add eax, ecx',
            0xA35D4F: 'sub edx, 2',
            0xA35D58: 'cmp dword ptr [ebp - 0x20d0], 4',
            0xA35D5F: 'ja 0xa35dbc',
            0xA35D67: 'jmp dword ptr [eax*4 + 0xa35ddc]',
            0xA35DC2: 'mov dword ptr [ecx + 0x80], 5',
        },
    )
    witnesses(
        c,
        {
            175176: '+ 1372',
            820795: '+ 868) = 0',
            820799: 'a13) - a13',
            822130: '2) - 2',
            832020: '868',
            832022: '84)',
            839672: 'v9 + v6',
            839676: 'v9 + v6',
            839697: 'v5, v6, v9, v10',
            831224: 'v19',
            831225: 'v23',
            831226: 'v36',
            831234: '32) != v25',
            831236: 'v23 + v19',
        },
    )
    for n in range(2, 7):
        dest = indexed(c, 0xA35DDC, n - 2)
        code, i = at(c, dest)
        require(
            [x[1:] for x in code[i : i + 4]]
            == [('push', hex(31 + n)), ('call', '0x549ca0'), ('mov', 'ecx, eax'), ('call', '0x438e30')],
            'opponent bucket',
        )


def savings(c, record):
    for op, enabled, d, p in product((1007, 1016), range(2), range(4), (2, 3)):
        x = p if op == 1007 else 2
        stored = save(op, p, d, enabled=enabled)
        value = branch = None
        if enabled:
            path = follow(
                c.asm(0x439260), 0x439260, 0x4392BF, {(0x439289, 0x43928F, 0x439295)[d - 1]} if d else set()
            )
            pcs = {pc for pc, *_ in path}
            outputs = {0x43929C: x + 1, 0x4392A7: x * 2, 0x4392B1: x + 2, 0x4392B9: x}
            (branch,) = pcs & outputs.keys()
            value = outputs[branch]
        require(stored == (0 if value is None else value - x), '439260 path minus input')
        record('gauge-save', op, enabled, d, p, x, hx(branch), value, stored)


def scoring_rows(record):
    rows = table('分值', '當時', '到期', 'b2', 'b3', 'b4', 'H', '若收到 6603，圖條件')
    for op, p, old, d, team, hit in product((1007, 1016), (2, 3), range(4), range(4), range(2), range(2)):
        if op == 1016 and p != 2:
            continue
        values = result(p if hit else 0, save(op, p, old), d)
        host = Host()
        y = award(
            request(host) if op == 1007 else host, values.base, host.key if hit else 0, values.extra, team
        )
        totals = y.after.totals
        require(
            y.ok == bool(hit) and totals[team] - host.totals[team] == (values.total if hit else 0),
            'H sum before dispatch',
        )
        logic = copies(totals).logic if y.ok else host.totals
        art = int(values.code != 0) if y.ok else None
        record(
            'gauge-points',
            op,
            p,
            old,
            d,
            team,
            hit,
            *values,
            y.gate,
            *totals,
            *logic,
            6603 if y.ok else None,
            values.total if y.ok else None,
            art,
        )
        if (
            op == 1007
            and not team
            and (old == d and hit or p == 2 and (old, d, hit) in ((0, 1, 1), (1, 0, 1), (2, 1, 1), (2, 2, 0)))
        ):
            rows.append(
                row(p, old, d, *values, ':'.join(map(str, totals)), '開' if art else '關' if y.ok else '—')
            )
    return rows


def opponents(book, record):
    rows = table('和', 'H 新比分', '索引', '基值', '當步增量', '當步 +68', '商', '若錯拿新分差算的商')
    for enabled, flag, me, scorer, (p, b3) in product(
        range(2), (0, 16), (0, 1, None), (0, 1, None), ((2, 0), (2, 1), (2, 2), (3, 2), (3, 3), (3, 4))
    ):
        score = Points(p, b3, 0)
        # Piecewise example. Even when me/scorer is absent use an independent H team (here 0 for missing scorer).
        team = scorer or 0
        old = (8, 7)
        first = sample(40, old, me, enabled=enabled)
        totals = tuple(v + (score.total if i == team else 0) for i, v in enumerate(old))
        after = copies(totals, flag)
        last = sample(40, after.logic, me, enabled=enabled, phase=after.phase, prior=first)
        index = their_index(score, me, scorer, enabled=enabled, f=flag)
        m = Meter(84.75)
        base = gain = None
        if index is not None:
            base = book[index]
            gain = first.change(base)
            m = m.credit(book, first, index)
        record(
            'gauge-opponent',
            enabled,
            flag,
            me,
            scorer,
            team,
            p,
            b3,
            after.phase,
            first.gap,
            *after.logic,
            index,
            base,
            number(gain),
            number(m.total),
            m.stock,
            last.gap,
        )
        if enabled and flag == 0 and me == 1 and scorer == 0 and index is not None:
            other = Meter(84.75).credit(book, sample(40, totals, me), index)
            rows.append(
                row(
                    score.total,
                    ':'.join(map(str, totals)),
                    index,
                    base,
                    number(gain),
                    number(m.total),
                    m.stock,
                    other.stock,
                )
            )
    return rows


def report(c, book, record, check):
    verify(c)
    fields = cross(c, record)
    savings(c, record)
    for enabled, flag, local, here, code in product(range(2), (0, 16), range(2), range(4), range(4)):
        after, ask = goal(50, here, local, enabled=enabled) if not flag else (50, False)
        record(
            'gauge-own', enabled, flag, local, here, code, 50, int(not flag), 0 if ask else None, number(after)
        )
    document(
        'points',
        '哪個數加分？哪個數叫出圖？',
        [
            [
                '## 一次記差額，每次都重算',
                '',
                '`49D6E9` 是 B+1372，投者本人在 `49D7A8` 交 L.v28 的 a13。Game / PlayGround 的 `A1BE7C`（1007）和 v36 的 `A1EDBC`（1016）**先清 L+868**。A4 開才寫回 `439260(x)−x`。1007 用 a13，1016 固定 x=2。這在交 `A1A8D0` 以前，不是讀到動作後才算。',
                '',
                '令 D=A84 XOR A60，取 DWORD。D=1、2、3 對 x 的新值是 x+1、2x、x+2，故差額 **1、x、2**。其餘差額 0。`gauge-save` 逐支跟隨；1016 的分值欄 3 是對照輸入，不代表該動作會投三分。兩次 1007 不累加差額，見[同一球的兩次覆寫](gauge-series.md)。',
            ],
            [
                '## 從報分到 Game 畫面命令 1',
                '',
                '投者到期報 [6702](scoring.md) 時，b3 取 L868 **低 byte**，b4 另讀此刻 D 的低 byte；沒有根據 b4 重算 b3。下表重讀 `score-fields` 來源，欄號從一，末欄是**畫面命令**內的 byte 位移。',
                *fields,
                '',
                'H `A481F0` 若過[報分門](jumper-score.md)，對隊 0/1 分別改 H+208/212，兩邊都是 **b2+b3**。`A484E7` 才帶出 6603。`A35800` 按 3…6 欄成對取總分，把兩組隊、分及查出的得分者隊各放一個 DWORD，最後附上 2、7、8 各一 byte。',
                '',
                '例 8:7，H264=0、H+101=0、H+104=10000、65C0=3、6084=1、G=40，1007 例先經 6703，1016 另例不給。相等或不等分別給 10000 或 0。「當時」是最後一次算差額的作用。若有 6603，另給 F=0、畫面不攔、A4 開。',
                *scoring_rows(record),
                '',
                '表中兩次讀到的作用可以不同。b2=0 的投失即使 b3=2 也不加。成功時第 8 欄決定是否另叫[加分圖](gauge-hud.md)，**不是** L 當下的作用；反之本機要不要[問清或推秒](gauge-clock.md)看的是當下作用。`gauge-own` 把同一第 8 欄配四個獨立本機讀值，沒有把問清當成已套用。',
            ],
            [
                '## 對手加量表看的是同一個和',
                '',
                '取 Game 已到 [v96](gauge-start.md)，F & 16=0、A4 開。`A35D06` 能取本機人且隊與得分者不同，看第 2+7 欄。表給隊 0 得分、隊 1 本機，進這一步時比分 8:7、L776=40、階段 1，+68 起 84.75。',
                *opponents(book, record),
                '',
                '分數先被覆寫、命令先交畫面，才 `A35D67` 查 [33…37](gauge-source.md)。但此更新的 [A76](gauge-meter.md) 早就採成 +1。例和 2：商仍 0，**不能先拿 10:7 重算分差**。末尾 L128=5，若下次採樣仍非 1，繼續沿用。',
                '',
                '`gauge-opponent` 另試沒有本機 P（不加）、本端找不到得分者（`A3592D` 隊變數預設 0）與和 7（越表不加）。兩個找人分開給結果；不是假設 H 缺人也能改分。F & 16 非零略過以上整個讀臂。',
            ],
        ],
        check,
    )
