"""Poll 19 after the early 32 handler. The post-selection predicates do not retry the next player."""

from itertools import product
from typing import NamedTuple

from alley_probe import document
from client import instructions, require, row, single, table
from creation_ui import csv, witnesses
from jumper_origin import GOAL
from opening_probe import census
from passing_probe import CHAR, hx, indexed, ins, slots
from passing_ranges import neighbor
from passing_selection import Pick, candidate, relation, scan
from steal_counter import near
from steal_probe import distance, number
from step_probe import reals
from step_spatial import degrees, diff, fmt

TABLES = {
    'alley-flags': 'flag mode bit P testVA writeVA shopRow name role reads',
    'alley-fork': 'K flag6A44 S28 S14 S50 R early only50 slot target',
    'alley-hook': 'U128 S27 C1480 C1720 notice dispatch call19 entered',
    'alley-target': 'case rank key player group no D7068 same132 same104 angle candidate chosen R side square first second eligible',
}
# Functions 4CE300/4CCCE0 and the three pass constructors; an empty read set is deliberately local.
FLAGS = {
    'S5': ('名稱對照', ()),
    'S14': ('傳者', (0x4CE3A7, 0x4B38E3, 0x4B3B14)),
    'S27': ('傳者', (0x4CCCF0,)),
    'S28': ('傳者', (0x4CE389,)),
    'S50': ('傳者', (0x4CE3BB, 0x4B381B)),
    'F28': ('候選', (0x4B3FFD,)),
}
NORMAL, HOOK, THREE = 0x4B3310, 0x4B2910, 0x4B4D40
HOOK_STATES = (23, 24, 25, 26, 33)
GROUPS = (2, 1, 32, 51)


def early(armed, s27, action, t):
    """B2CC60 and 4CCCE0 given phase 1, no competing action. The code checks != 0, not > 0."""
    return bool(armed and s27 and action in HOOK_STATES and 0 != single(t) <= single(0.2))


def fork(k, enabled, s28, s14, s50, r):
    """Given a valid owner at 1:1, C1912, local, U51, and a nonempty 53DBC0 if requested."""
    if s28:
        return 'S28', 0x4BA640
    if not (s14 or s50):
        return '其他', None
    if k == 1:
        return '反轉', 0xA38D40
    if enabled:
        if s50 and 6.25 <= single(r) <= single(7.1):
            return '三分', THREE
        if not s14:
            return '一般傳', None
    return '框旁', NORMAL


class Player(NamedTuple):
    key: int
    point: tuple
    state: int = 1
    no: int = 19
    visible: bool = True
    team: bool = True  # agrees with M+132, F0, no replay


def select(players, sender, forward, extra=False, me=1):
    choices = []
    rows = []
    for p in players:
        team, self = relation(0, False, p.key < 6, p.team, p.key == 1, p.key == me)
        ok = p.visible and team and not self and candidate(p.state, p.no, extra)
        angle = degrees(diff(p.point, sender), forward) if ok else None
        if ok:
            choices.append(Pick(p.key, distance(p.point, sender), angle, angle, p.state, p.no))
        rows.append((p, angle, ok))
    return scan(choices, extra, False)[0], rows


def eligible(player, path, goal=GOAL):
    r = near(player.point, goal)
    if path != THREE and (r.first or r.second):
        return '4CCD80' if path == HOOK else '近框退'
    return '續量' if player.state in GROUPS else '組退'


def flags(c, shop, decoded, record):
    for key, (role, reads) in FLAGS.items():
        n = int(key[1:])
        is_f = key.startswith('F')
        off = (736 if is_f else 672) + n
        mode = (0 if is_f else 3) + n // 32
        flag = decoded[mode][n]
        line, title = shop[3 if is_f else 2, n]
        require(flag.bit == n % 32, key)
        for pc in reads:
            _, op, arg = ins(c, pc)
            require(op == 'movzx' and 'byte ptr' in arg and arg.endswith(f' + {off:#x}]'), key)
        sites = {
            p
            for fn in (NORMAL, HOOK, THREE, 0x4CE300, 0x4CCCE0)
            for p, op, arg in c.asm(fn)
            if op == 'movzx' and 'byte ptr' in arg and '[ebp' not in arg and arg.endswith(f' + {off:#x}]')
        }
        require(sites == set(reads), f'{key} scoped byte reads')
        detail = csv(map(hx, reads))
        record('alley-flags', key, mode, flag.bit, off, hx(flag.test), hx(flag.op), line, title, role, detail)
        yield row(key, line, title, f'{mode}:{flag.bit}', off, role, detail or '—')


def verify(c):
    slots(c, CHAR, {65: 0x4D6F50, 92: THREE})
    census(c, {NORMAL: (0x4CE3C9,), HOOK: (0x4CCD6A,), 0x4CCCE0: (0x4D722F,)})
    require(
        tuple(indexed(c, 0x4D74E0, n - 11, 0x4D7568) for n in (19, 20, 21, 32))
        == (0x4D71A6, 0x4D71EC, 0x4D7239, 0x4D722C),
        'F/D events',
    )
    reals(c, {0x4CCD44: single(0.2), 0x4B3896: 6.25, 0x4B38A6: single(7.1)})
    instructions(
        c,
        {
            0x4D7106: 'cmp dword ptr [ebp - 8], 2',
            0x4D711D: 'cmp dword ptr [eax + 0x5f4], 0x2a',
            0x4D7129: 'cmp dword ptr [ecx + 0x5f4], 0x2b',
            0x4D7140: 'sub eax, 0xb',
            0x4D7146: 'cmp dword ptr [ebp - 0x28], 0x30',
            0x4D714F: 'movzx edx, byte ptr [ecx + 0x4d7568]',
            0x4D7156: 'jmp dword ptr [edx*4 + 0x4d74e0]',
            0x4D71A9: 'call 0x4a2290',
            0x4D7222: 'call 0x4d1cb0',
            0x4D723C: 'call 0x4d1da0',
            0x4CCCF9: 'jne 0x4cccfd',
            0x4CCD00: 'cmp dword ptr [eax + 0x5c8], 0x17',
            0x4CCD0C: 'cmp dword ptr [ecx + 0x5c8], 0x18',
            0x4CCD18: 'cmp dword ptr [edx + 0x5c8], 0x19',
            0x4CCD24: 'cmp dword ptr [eax + 0x5c8], 0x1a',
            0x4CCD30: 'cmp dword ptr [ecx + 0x5c8], 0x21',
            0x4CCD3E: 'fld dword ptr [edx + 0x6b8]',
            0x4CCD4C: 'test ah, 0x41',
            0x4CCD4F: 'je 0x4ccd65',
            0x4CCD5A: 'fldz',
            0x4CCD5C: 'fucompp',
            0x4CCD63: 'jp 0x4ccd67',
            0x4B293E: 'push 0x13',
            0x4B2946: 'call 0x541b60',
            0x4B2951: 'call 0x53dbc0',
            0x4B29C6: 'call 0x53e090',
            0x4B29D8: 'call 0x53e130',
            0x4B29EA: 'call 0x4ccd80',
            0x4B29F9: 'cmp dword ptr [ebp - 0x24], 2',
            0x4B29FF: 'cmp dword ptr [ebp - 0x24], 1',
            0x4B2A05: 'cmp dword ptr [ebp - 0x24], 0x20',
            0x4B2A0B: 'cmp dword ptr [ebp - 0x24], 0x33',
            0x4CE312: 'cmp dword ptr [ecx + 0x4f8], 1',
            0x4CE322: 'cmp dword ptr [edx + 0x5dc], 9',
            0x4CE332: 'cmp dword ptr [eax + 0x5dc], 0xa',
            0x4CE342: 'mov edx, dword ptr [ecx + 0x5a4]',
            0x4CE34B: 'cmp dword ptr [ebp - 8], 1',
            0x4CE363: 'cmp dword ptr [eax + 0x5f4], 0x2a',
            0x4CE373: 'cmp dword ptr [ecx + 0x5f4], 0x2b',
            0x4CE392: 'je 0x4ce39e',
            0x4CE397: 'call 0x4ba640',
            0x4CE3B0: 'jne 0x4ce3c6',
            0x4CE3C4: 'je 0x4ce3d0',
            0x4B3345: 'movzx ecx, byte ptr [eax + 0x778]',
            0x4B334E: 'jne 0x4b3355',
            0x4B3381: 'call 0x5813c0',
            0x4B338B: 'jne 0x4b3392',
            0x4B3398: 'cmp dword ptr [eax + 0x5dc], 0x21',
            0x4B33C5: 'cmp eax, 1',
            0x4B33C8: 'je 0x4b36e0',
            0x4B36E6: 'cmp dword ptr [edx + 0x5f4], 0x2a',
            0x4B36F4: 'push 0x13',
            0x4B3704: 'mov eax, dword ptr [edx + 0x154]',
            0x4B370A: 'call eax',
            0x4B3711: 'je 0x4b4d2e',
            0x4B3717: 'push 0x13',
            0x4B371F: 'call 0x541b60',
            0x4B3724: 'push 0x20',
            0x4B372C: 'call 0x541b60',
            0x4B375C: 'mov ecx, dword ptr [eax + 0x1298]',
            0x4B3768: 'cmp dword ptr [ebp - 0x19c], 1',
            0x4B376F: 'jne 0x4b37e9',
            0x4B37DF: 'call 0xa38d40',
            0x4B37E4: 'jmp 0x4b4d2e',
            0x4B37EF: 'call 0x53dbc0',
            0x4B37F4: 'mov dword ptr [ebp - 0x30], eax',
            0x4B37FB: 'jne 0x4b3802',
            0x4B3802: 'cmp dword ptr [0x11b6a44], 0',
            0x4B3809: 'je 0x4b3b24',
            0x4B3824: 'je 0x4b3b08',
            0x4B388B: 'call 0x53a560',
            0x4B3890: 'fstp dword ptr [ebp - 0x34]',
            0x4B389E: 'test ah, 1',
            0x4B38A1: 'jne 0x4b38d7',
            0x4B38AE: 'test ah, 0x41',
            0x4B38B1: 'jp 0x4b38d7',
            0x4B38B6: 'push ecx',
            0x4B38C5: 'mov edx, dword ptr [eax + 0x170]',
            0x4B38CB: 'call edx',
            0x4B38CD: 'jmp 0x4b4d2e',
            0x4B38EC: 'jne 0x4b3b08',
            0x4B3A95: 'call 0x4aea80',
            0x4B3ACD: 'call 0x4ac950',
            0x4B3AF0: 'call 0x4a9ef0',
            0x4B3B03: 'call 0x4a6430',
            0x4B3B1D: 'jne 0x4b3b24',
            0x4B3B1F: 'jmp 0x4b4d2e',
            0x4B3C12: 'call 0x53e090',
            0x4B3C1C: 'jne 0x4b3c30',
            0x4B3C24: 'call 0x53e130',
            0x4B3C2E: 'je 0x4b3c3a',
            0x4B3C30: 'jmp 0x4b4d2e',
            0x4B3C3A: 'cmp dword ptr [ebp - 0x28], 2',
            0x4B3C40: 'cmp dword ptr [ebp - 0x28], 1',
            0x4B3C46: 'cmp dword ptr [ebp - 0x28], 0x20',
            0x4B3C4C: 'cmp dword ptr [ebp - 0x28], 0x33',
            0x4B3C50: 'jne 0x4b4d2e',
            0x4B4E55: 'cmp dword ptr [ebp - 0x24], 2',
            0x4B4E5B: 'cmp dword ptr [ebp - 0x24], 1',
            0x4B4E61: 'cmp dword ptr [ebp - 0x24], 0x20',
            0x4B4E67: 'cmp dword ptr [ebp - 0x24], 0x33',
            0x4B4E6B: 'jne 0x4b53e9',
        },
    )
    witnesses(
        c,
        {
            197709: '+ 699',
            197714: '== 33',
            197715: '<= 0.200',
            197716: '0.0 !=',
            198372: '+ 700',
            198376: '+ 686',
            202230: 'case 19',
            202278: 'case 32',
            202279: '4CCCE0',
            185053: '1912',
            185184: '53DBC0',
            186036: '+ 368',
            186162: '686',
            246322: '360.0',
            246328: '7068',
            246335: '1985',
            246355: '53B6D0',
            246356: 'v13 >',
            246364: '57B2B0',
            185238: '51',
            186243: '51',
        },
    )


def report(c, shop, decoded, record, check):
    verify(c)
    labels = list(flags(c, shop, decoded, record))
    rs = (0, 4, *[neighbor(x, d) for x in (6.25, 7.1) for d in (-1, 0, 1)])
    for k, on, s28, s14, s50, r in product((1, 2), range(2), range(2), range(2), range(2), rs):
        name, fn = fork(k, on, s28, s14, s50, r)
        record(
            'alley-fork',
            k,
            on,
            s28,
            s14,
            s50,
            number(r),
            name,
            int(bool(s50 and not s14)),
            92 if fn == THREE else None,
            hx(fn),
        )
    for armed, s27, act, t in product(
        range(2),
        range(2),
        (*HOOK_STATES, 22, 27),
        (-0.05, 0, 0.05, neighbor(0.2, -1), single(0.2), neighbor(0.2, 1)),
    ):
        notice = 32 if armed else 19
        via = indexed(c, 0x4D74E0, notice - 11, 0x4D7568)
        entered = early(armed, s27, act, t)
        record(
            'alley-hook', armed, s27, act, number(t), notice, hx(via), '4B2946' if entered else '', int(entered)
        )
    base = Player(2, (7.5, 0, 0))
    aligned = Player(3, (9, 0, 0))
    sets = {
        '同角': (base, aligned),
        '換序': (aligned, base),
        '先54': (base._replace(state=54), aligned),
        '先4': (base._replace(state=4, no=32), aligned),
        '篩後': (base._replace(visible=False), aligned),
        '無人': (base._replace(team=False),),
        '正框': (base._replace(point=GOAL[:1] + (0, 0)), aligned),
        '已過框': (Player(2, (12.5, 0, 0)), aligned),
        '三軸': (base._replace(point=(7.5, 1, 0)), aligned),
    }
    cases = []
    for label, players in sets.items():
        chosen, rows = select(players, (3, 0, 0), (1, 0, 0))
        why = '鍵 0 未得'
        for i, (p, a, ok) in enumerate(rows):
            r = near(p.point, GOAL)
            picked = chosen == p.key
            if picked:
                why = eligible(p, NORMAL)
            record(
                'alley-target',
                label,
                i,
                p.key,
                fmt(p.point),
                p.state,
                p.no,
                int(p.visible),
                int(p.team),
                int(p.key == 1),
                number(a),
                int(ok),
                int(picked),
                number(r.length),
                int(r.side),
                int(r.square),
                int(r.first),
                int(r.second),
                why if picked else '',
            )
        cases.append(
            row(
                label,
                '；'.join(f'{p.key}={fmt(p.point)} ({p.state}:{p.no})' for p in players),
                csv(number(v) or '—' for _, v, _ in rows),
                chosen or '—',
                why,
            )
        )
    document(
        'entry',
        '同是 F，先交 32 還是稍後問 19？',
        [
            [
                '## 解出的旗，不是商店列號',
                '',
                *table('槽', '列', '商店名', '模式:bit', 'P+', '看誰', '讀點'),
                *labels,
                '',
                '* [技能旗](skill-flags.md) 的 S、F 是兩個陣列。讀點只列 `4CE300 / 4CCCE0` 及三支傳者函式中這些位移的物件 byte `movzx`；S5 沒列，不表示其他地方不用。F28 在 `4B3FFD` 用的是 `53DBC0` 的結果，不是傳者。',
                '* [F](passing-signal.md) 有兩個時點。U+128 非零的按下會排 **32** 並清鍵窗；否則排 19。階段 1 且待辦不是 42/43，v65 的 19 到 `4A2290`、32 到 `4CCCE0`。不是 19 先呼以下兩個傳者。U+51 的實體高位也與通常號共格，不由通知號推定之後 v85 一定回零。',
                '* **32 先看 S27**。C+1480 屬 23…26 或 33，+1720 非零且 ≤.2f，`4CCD6A → 4B2910` 主動清 19。`alley-hook` 另放負數作比較反例，不稱那是自然時鐘值。',
                '* **稍後的輪詢**。`4CE300` 要球 1、組非 9/10、角色 1、待辦非 42/43。先 S28；否則 S14 或 S50 進 `4B3310`。還要 +1912 非零、本人與狀態門（表給 1:1）、v85(19) 有值，才清 19、32。K1 只[反轉](passing-signal.md)；不是直接選 24。',
            ],
            [
                '## 非 K1 先找隊友，再分技能',
                '',
                '給模式 0、非回放。按[兩項關係](passing-selection.md)用 M+132、M+104；不是固定用自鍵和隊號。D+7068 非零且過[候選門](passing-selection.md)，`53DBC0` 看相對 C+1096 的三軸角，從 360 嚴格遞減。沒人也查鍵 0，下表給查無。傳者 1 在 (3,0,0) 朝 +X，鍵 2/3 為同隊，「篩後」首人 D+7068 零，「無人」隊別不合。末欄只列框旁支的後驗。',
                '',
                *table('例', '依序 鍵=XYZ (組:號)', '角度', '選', '再查'),
                *cases,
                '',
                '後面取 R=候選到 L+356 的水平距離，並固定旗和 K。',
                '1. `11B6A44` 零，`4B3809` 直接去框旁，**包括只裝 S50** 的入口。非零、S50 開且 `6.25 ≤ R ≤ 7.1f` 先交 **v92**，`1082624` 的值為 `4B4D40`。呼後直接退，不因未出手回試 S14。',
                '2. 開旗、沒走 v92 時，S14 開才到框旁。只有 S50 且在區間外時，沿原人走一般距離分流。`alley-fork` 只給已找到人，不從名稱推斷旗的初值。',
                '3. 框旁與鉤射先對候選問 [53E090/130](steal-counter.md)，再限組 2、1、32、51；三分只見後一項。框旁近框退是直接退出，鉤射改 `4CCD80`。若先選到 54，不回頭換次佳角度的人。續見[前方與距離](alley-guard.md)。',
            ],
        ],
        check,
    )
