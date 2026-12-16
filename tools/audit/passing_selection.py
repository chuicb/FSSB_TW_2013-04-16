"""Contrast the angle and cone scans in the large 4B14C0 arm with the four-key selection."""

from itertools import product
from typing import NamedTuple

from client import instructions, require, row, single, table
from creation_ui import csv, witnesses
from passing_probe import document, literal

TABLES = {
    'passing-relations': 'F replayQ2 sameTeam same132 sameKey same104 test581610 test581500 for53DBC0 for53C7A0',
    'passing-candidates': 'state sub0to46 plus1985 for53DBC0 for53D3C0',
    'passing-choices': 'case order key state distance facingDeg inputDeg plus1985 byFacing near far',
    'passing-select': 'case S32 test44 pending43 direction method first fallback result',
    'passing-kind': 'S19 pending43 C1428 S47arm six eight base final',
}


def relation(mode, replay_q2, same_team, same132, same_key, same104):
    explicit = bool(mode & 0x27 or mode == 128)
    team = same_team if explicit else same132
    person = False if replay_q2 else same_key if explicit or mode == 16 else same104
    return bool(team), bool(person)


def candidate(state, sub, extra=False):
    return (
        state in (1, 2, 32, 51, 54, 55)
        or state == 4
        and sub in (31, 32, 35, 36, 41, 45, 46)
        or state == 28
        and sub == 7
        or (state == 9 and bool(extra))
    )


class Pick(NamedTuple):
    key: int
    distance: float
    facing: float
    direction: float
    state: int = 1
    sub: int = 1


def scan(items, extra, direction):
    """After D+7068 and relation gates. Angles are 53B6D0 results; ties retain enumeration order."""
    angle, near, far = 360.0, 65535.0, single(0.001)
    a = b = d = None
    for t in items:
        if candidate(t.state, t.sub, extra) and t.facing < angle:
            a, angle = t.key, t.facing
        if not candidate(t.state, t.sub):
            continue
        if (t.direction if direction else t.facing) < 30:
            if near > t.distance:
                b, near = t.key, t.distance
            if far < t.distance:
                d, far = t.key, t.distance
    return a, b, d


def choose(picks, skill, test44, pending):
    a, b, d = picks
    if not skill:
        return '朝向', a, False, a
    far = test44 and not pending
    first = d if far else b
    return '遠' if far else '近', first, first is None, a if first is None else first


def kind(s19, pending, position, s47, six, eight):
    base = int(bool(s19 and (not pending or position == 5)))
    if s47:
        base += 4
    return base, 8 if eight else 6 if six else base


def verify(c):
    instructions(
        c,
        {
            0x4D194A: 'call 0x4b14c0',
            0x4D1A59: 'call 0x4b14c0',
            0x4B16DF: 'push 0xc',
            0x4B1708: 'call 0x53dbc0',
            0x4B2068: 'push 0x2c',
            0x4B208D: 'cmp dword ptr [edx + 0x5f4], 0x2b',
            0x4B20AD: 'movzx edx, byte ptr [ecx + 0x2c0]',
            0x4B20C8: 'call 0x53d3c0',
            0x4B20DC: 'call 0x53dbc0',
            0x4B20EE: 'call 0x53d3c0',
            0x4B2102: 'call 0x53dbc0',
            0x4B2112: 'call 0x53dbc0',
            0x4B2144: 'push 0xc',
            0x4B2169: 'cmp dword ptr [edx + 0x5f4], 0x2b',
            0x4B233E: 'push 0xc',
            0x4B2357: 'movzx ecx, byte ptr [eax + 0x2b3]',
            0x4B2377: 'cmp dword ptr [eax + 0x594], 5',
            0x4B23A2: 'movzx ecx, byte ptr [eax + 0x2cf]',
            0x4B2480: 'cmp dword ptr [0x11b6a28], 0',
            0x4B24ED: 'movzx eax, byte ptr [edx + 0x2d0]',
            0x4B2514: 'movzx eax, byte ptr [edx + 0x7c1]',
            0x4B2546: 'cmp dword ptr [0x11b6a34], 0',
            0x4B255B: 'movzx eax, byte ptr [edx + 0x2d1]',
            0x4B2574: 'call 0x4b0f50',
            0x4B2622: 'fcomp qword ptr [0x107e520]',
            0x4B2668: 'call 0x4a6430',
            0x4B2697: 'call 0x4a2be0',
            0x4B26CA: 'call 0x4a3e20',
            0x4B26F5: 'call 0x4a4810',
            0x58163E: 'and eax, 0x27',
            0x581643: 'cmp dword ptr [ebp - 4], 0x80',
            0x581669: 'mov ecx, dword ptr [edx + 0x84]',
            0x581509: 'cmp dword ptr [0x11b69a8], 0',
            0x58154A: 'and eax, 0x27',
            0x58154F: 'cmp dword ptr [ebp - 4], 0x80',
            0x581558: 'cmp dword ptr [ebp - 4], 0x10',
            0x581579: 'mov ecx, dword ptr [edx + 0x68]',
            0x53DBEE: 'fld dword ptr [0x107f688]',
            0x53DC39: 'mov dl, byte ptr [ecx + 0x1b9c]',
            0x53DC5D: 'call 0x581610',
            0x53DC7A: 'call 0x581500',
            0x53DCAD: 'movzx ecx, byte ptr [eax + 0x7c1]',
            0x53DDD1: 'call 0x53b6d0',
            0x53DDDF: 'fcompp',
            0x53DDE6: 'jne 0x53ddf6',
            0x53DE02: 'call 0x57b2b0',
            0x53D402: 'fld dword ptr [0x107f680]',
            0x53D40D: 'fld dword ptr [0x107f684]',
            0x53D433: 'mov eax, dword ptr [edx + 0x14c]',
            0x53D488: 'mov al, byte ptr [edx + 0x1b9c]',
            0x53D4B5: 'call 0x581610',
            0x53D4D5: 'call 0x581500',
            0x53D5D8: 'call 0x487d10',
            0x53D60E: 'mov edx, dword ptr [eax + 0x13c]',
            0x53D650: 'call 0x53b6d0',
            0x53D65B: 'fcomp qword ptr [0x107e498]',
            0x53D666: 'jp 0x53d685',
            0x53D66E: 'fcompp',
            0x53D675: 'jne 0x53d685',
            0x53D6C4: 'fcomp qword ptr [0x107e498]',
            0x53D6D7: 'fcompp',
            0x53D6DE: 'jp 0x53d6ee',
            0x53D743: 'fcomp qword ptr [0x107e498]',
            0x53D756: 'fcompp',
            0x53D7B7: 'fcomp qword ptr [0x107e498]',
            0x53D7CA: 'fcompp',
            0x53D7F2: 'call 0x53dbc0',
            0x53D800: 'call 0x57b2b0',
            0x53B6DC: 'call 0x487d60',
            0x53B6E4: 'call 0x487d60',
            0x53B6F0: 'call 0x4cc790',
            0x53B701: 'call 0xfe0eb6',
            0x53B715: 'fmul qword ptr [0x107ec60]',
            0x53B71B: 'fdiv qword ptr [0x107ec58]',
        },
    )
    witnesses(
        c,
        {
            184335: '12)',
            184343: '541B60',
            184373: 'v29 = 6',
            184377: '4B0F50',
            246143: 'if ( v11 < 30.0 && v29 > (double)v26 )',
            246171: 'if ( v8 < 30.0 && v29 < (double)v26 )',
            246330: '!sub_581500',
            246355: '1096',
            246356: 'if ( v13 > (double)v18 )',
            281878: 'a2 + 32',
            281841: '*a2 == *a3',
            245239: 'acos',
        },
    )
    require(
        [
            literal(c, p)[3]
            for p in (0x53DBEE, 0x53D402, 0x53D40D, 0x53D65B, 0x53D6C4, 0x53D743, 0x53D7B7, 0x4B2622)
        ]
        == [360, 65535, single(0.001), 30, 30, 30, 30, 6.5],
        'selection limits',
    )


def cases(record):
    for mode in (0, 1, 2, 4, 8, 16, 32, 64, 128, 129):
        for flags in product((0, 1), repeat=5):
            team, same = relation(mode, *flags)
            record(
                'passing-relations',
                mode,
                *flags,
                int(team),
                int(same),
                int(team and not same),
                int(not team and not same),
            )
    for state, sub, extra in product((1, 2, 3, 4, 7, 9, 28, 32, 51, 54, 55), range(47), (0, 1)):
        record(
            'passing-candidates',
            state,
            sub,
            extra,
            int(candidate(state, sub, extra)),
            int(candidate(state, sub)),
        )
    xs = (Pick(2, 6, 5, 10), Pick(3, 3, 15, 9), Pick(4, 9, 30, 29))
    for name, items, extra in [
        ('三人', xs, 0),
        ('同距同角', (Pick(3, 4, 12, 6), Pick(2, 4, 12, 6)), 0),
        ('恰30', (Pick(2, 3, 30, 30),), 0),
        ('九號態', (Pick(2, 5, 1, 1, 9), *xs[1:]), 1),
        ('無人', (Pick(2, 3, 10, 10, 3),), 0),
    ]:
        for i, r in enumerate(items, 1):
            record(
                'passing-choices',
                name,
                i,
                r.key,
                r.state,
                r.distance,
                r.facing,
                r.direction,
                extra,
                *scan(items[:i], extra, True),
            )
        for args in product((0, 1), repeat=4):
            skill, test, pending, direction = args
            mode, k, fallback, result = choose(scan(items, extra, direction), skill, test, pending)
            record('passing-select', name, *args, mode, k, int(fallback), result)
        yield row(
            name,
            csv(r.key for r in items),
            csv(r.distance for r in items),
            csv(r.facing for r in items),
            csv(r.direction for r in items),
            *(k or '—' for k in scan(items, extra, True)),
        )


def report(c, record, check):
    verify(c)
    for flags in product((0, 1), (0, 1), (0, 5), (0, 1), (0, 1), (0, 1)):
        record('passing-kind', *flags, *kind(*flags))
    sections = [
        [
            '## S 那條路先問誰能接',
            '',
            '`4D18A0` L199790–199834 有兩處到 `4B14C0`。以 B+1272=1、L+128≠4、B+1338=0、C+1444=1 為例，`4D194A` 前還有 `11B6A28` 控制的 C.v93。以下只取 `4B14C0` L184255–184464 的大臂，**不是**所有 S、[指定隊友的四格](passing-marks.md)或其他直呼。L184232–184253 還有 `5813C0` 和早退條件。',
            '',
            '- `581610`：F 有 `0x27` 任一位或等於 128，比較兩個 P+32；否則候選和 M+132 比。`581500`：回放旗且 Q=2 固定假；否則上述模式**及 16** 比 P 鍵，其餘比候選鍵和 M+104。這兩個測試不一定都相對於傳球者。',
            '- 兩個選人函式要候選 D+7068 非零、前者真後者假。候選 C+1500 為 1、2、32、51、54、55，或 4 配 31/32/35/36/41/45/46，或 28 配 7。`53DBC0` 還允許傳者 C+1985 非零時的 9。與[截取](passing-intercept.md)的條件不同。',
            '- `53DBC0` 從 360 起選相對 C+1096 的最小角；`53D3C0` 用 v83 有方向時的 v79 結果，沒有才用朝向。只取角度 **<30°**，從 65535 往小或約 0.001 往大。`477F30` 的三軸差接 `487D10` 量長，沒有先清第二軸；`53B6D0` 正規化後內積、acos、轉度。嚴格比較保留同值的第一個。',
            '',
            '下表用已通過身分檢查的候選，距離和角度直接作為比較輸入，不聲稱是同一場的座標。後兩欄用方向角，列的是回退前的鍵。',
            *table('例', '鍵', '三軸長', '朝向角', '方向角', '朝向', '近', '遠'),
            *cases(record),
            '',
            '「九號態」僅首人是 9 且傳者 +1985 非零。「無人」放一個 3，兩路均拒。`53D3C0` 沒有鍵時先在 `53D7F2` 回退 `53DBC0`；有鍵再 `57B2B0`。呼叫者在結果為空時還有 `4B20DC / 4B2102`。表假定已有鍵都查得到，沒有朝向候選時 `57B2B0(0)` 也查不到。',
        ],
        [
            '## 選人之後才測 12',
            '',
            '1. L184307–184327 無 S32 直接 `53DBC0`。有 S32 時，v85(44) 且 C+1524≠43 才試最遠，否則試最近。`passing-select.tsv` 把有無方向、回退與是否按 44 分開。',
            '2. 未找到且 +1524=43 會清該欄；找到才看 v85(12) 或 +1524=43。`541B60(12)` 後 S19 且（非 43 或 C+1428=5）給 1，否則 0。S47 且 31 配 1…5 或 8…11，在此基礎加 4。',
            '3. `11B6A28`、+1985 或 +1984、S19、S24、S48、+1428=5 的合取可改 6；+1985 且 +1996 非零時還會按該鍵**再找人**。再過 `11B6A34`、S49、`4B0F50` 才改 8。`passing-kind.tsv` 的 six / eight 是整個條件的結果，非獨立技能。',
            '4. 4/5 要距離 <6.5 才呼 `4A6430`；6 按 +1984 優先到 `4A2BE0`、其次 +1985 到 `4A3E20`；8 到 `4A4810`。0/1 才繼續一般[量距分支](passing-ranges.md)。',
        ],
    ]
    document('selection', '朝向、最近、最遠，三個答案怎麼來？', sections, check)
