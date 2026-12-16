"""L+972, +997 and +989 are different v3 tests. Compare only the selected updates and argument sites."""

from itertools import product
from typing import NamedTuple

from client import instructions, require, row, single, table
from clocks import number
from creation_ui import csv, witnesses
from lobby_ui import sends
from opening_probe import census, document, slot

TABLES = {
    'opening-7065': 'armed972 elapsed968 dt rest872 allow687C special6744 after968 limit after972 callVA',
    'opening-side': 'armed840 mode4740 selfTeam team132 otherTeams matchBasis found write997',
    'opening-early': 'flag997 before1000 dt ball1272 after1000 after997 gate6AF4 arg scaled',
    'opening-samples': 'sample step before988 before980 before984 dt after988 after980 after984 rate branch',
    'opening-rate': 'rate select6A58 field7328 info4784 info4780 before1012 after1012 callVA value',
}


def wait(armed, time, dt, rest, allow, special):
    if not armed:
        return time, None, 0, None
    elapsed = single(single(time) + single(dt))
    limit = 60 if rest else 30
    if elapsed <= limit or (allow and special):
        return elapsed, limit, 1, None
    return elapsed, limit, 0, ('A15FAF' if allow else 'A15FCB')


def early(armed, mode, team, stored, others):
    """Only the other P identities. Assumes a valid local reference and a stable mode."""
    if armed:
        return None, None, 1
    direct = mode & 39 or mode == 128
    found = (team if direct else stored) in others
    return ('P+32' if direct else 'M+132'), int(found), int(not found)


def release(flag, time, dt, state):
    if flag:
        return time, flag
    t = single(single(time) + single(dt))
    return t, int(state == 4 or t > 3)


class Sample(NamedTuple):
    warm: int = 0
    count: int = 0
    total: float = 0


def sample(s, dt):
    """A14F50. Only the caller controls +989, and the unsigned count is checked BEFORE incrementing."""
    require(dt > 0 and s.count >= 0, 'A14F50 sample')
    if s.count >= 600:
        return s, None
    t = single(single(s.total) + single(dt))
    n = s.count + 1
    if not s.warm and n == 5:
        return Sample(1), None
    if n != 600:
        return Sample(s.warm, n, t), None
    return Sample(s.warm), single(600 / t)


def update(rate, select, on, setting, other, mark):
    if rate < 24:
        if mark:
            return (0, 'A15056', 3) if select else (0, 'A150CB', 0)
        if on:
            return 0, ('A150AA' if select else 'A15122'), 0
    elif rate > 30:
        if not on:
            return mark, ('A1519A' if select else 'A1527C'), 1
        if not mark:
            if select and setting != 3:
                return 1, 'A15225', setting
            if not select and other:
                return 1, 'A152C7', 1
    return mark, None, None


def verify(c):
    slot(c, 'Game', 3, 0xA15760)
    census(
        c,
        {
            0xA14F50: (0x9792F5, 0x986D5E, 0xA15ED6),
            0xA31450: (0x979354, 0x986DBD, 0x9899C9, 0xA15FAF, 0xA15FCB, 0xA28103),
            0xA3DD80: (0xA35227,),
        },
    )
    require(
        [number(c, a) for a in (0x107D9D0, 0x111E348, 0x10AADF0, 0x10AFD90, 0x107E498)]
        == [0.7, 3, 600, 24, 30],
        'update constants',
    )
    sends(c, {0xA3159E: (7065, 8)})
    instructions(
        c,
        {
            0xA0C725: 'mov byte ptr [edx + 0x3dd], 0',
            0xA0C732: 'mov dword ptr [eax + 0x3d4], 0',
            0xA0C744: 'fstp dword ptr [ecx + 0x3d8]',
            0xA0C750: 'mov byte ptr [edx + 0x3dc], 0',
            0xA0C514: 'mov byte ptr [ecx + 0x3dd], 1',
            0xA0CD55: 'call eax',
            0xA0CDCA: 'fstp dword ptr [edx + 0x3c8]',
            0xA0CDD6: 'mov byte ptr [eax + 0x3cc], 1',
            0xA0CDDD: 'cmp dword ptr [0x11b6a58], 0',
            0xA0CE13: 'cmp dword ptr [ecx + 0x12b0], 3',
            0xA0CE23: 'mov byte ptr [eax + 0x3f4], dl',
            0xA0CE5C: 'mov al, byte ptr [edx + 0x12ac]',
            0xA0CE62: 'mov byte ptr [ecx + 0x3f4], al',
            0xA0CEF1: 'mov byte ptr [ecx + 0x368], 0',
            0xA157D8: 'cmp dword ptr [eax + 0x1c70], 1',
            0xA15EBE: 'movzx edx, byte ptr [ecx + 0x3dd]',
            0xA15EC7: 'je 0xa15edb',
            0xA15ED6: 'call 0xa14f50',
            0xA15EE1: 'movzx ecx, byte ptr [eax + 0x3cc]',
            0xA15EEA: 'je 0xa15fd0',
            0xA15EF6: 'fld dword ptr [edx + 0x3c8]',
            0xA15EFC: 'fadd dword ptr [ebp + 8]',
            0xA15F05: 'fstp dword ptr [eax + 0x3c8]',
            0xA15F0B: 'mov dword ptr [ebp - 0xc094], 0x1e',
            0xA15F1B: 'movzx edx, byte ptr [ecx + 0x368]',
            0xA15F24: 'je 0xa15f30',
            0xA15F26: 'mov dword ptr [ebp - 0xc094], 0x3c',
            0xA15F30: 'fild dword ptr [ebp - 0xc094]',
            0xA15F3C: 'fld dword ptr [eax + 0x3c8]',
            0xA15F42: 'fcompp',
            0xA15F46: 'test ah, 0x41',
            0xA15F49: 'jne 0xa15fd0',
            0xA15F4F: 'cmp dword ptr [0x11b687c], 0',
            0xA15F56: 'je 0xa15fb6',
            0xA15F83: 'mov dl, byte ptr [ecx + 0x1a58]',
            0xA15F98: 'jne 0xa15fb4',
            0xA15FA0: 'mov byte ptr [ecx + 0x3cc], 0',
            0xA15FA7: 'push 1',
            0xA15FBC: 'mov byte ptr [edx + 0x3cc], 0',
            0xA15FC3: 'push 1',
            0xA314D1: 'push 3',
            0xA314F2: 'mov edx, dword ptr [ecx + 0x854]',
            0xA314FE: 'call dword ptr [0x106d800]',
            0xA31504: 'sub eax, dword ptr [ebp - 0x2024]',
            0xA3150A: 'mov dword ptr [ebp - 0x2014], eax',
            0xA31534: 'push 4',
            0xA31536: 'lea ecx, [ebp + 8]',
            0xA31541: 'call 0xfe0cc4',
            0xA31558: 'push 4',
            0xA3155A: 'lea ecx, [ebp - 0x2014]',
            0xA31568: 'call 0xfe0cc4',
            0xA31599: 'push 0x1b99',
            0xA3159E: 'call 0xc6e600',
            0xA315CA: 'call 0xc6e650',
            0x806451: 'mov dword ptr [eax + 0x854], 0',
            0x82F8FE: 'mov dword ptr [edx + 0x854], 0',
        },
    )
    instructions(
        c,
        {
            0xA351C6: 'mov byte ptr [ecx + 0x3dd], 1',
            0xA351D3: 'mov byte ptr [edx + 0x3cc], 0',
            0xA351E2: 'fstp dword ptr [eax + 0x3c8]',
            0xA351EE: 'mov byte ptr [ecx + 0x368], 0',
            0xA351FB: 'mov byte ptr [edx + 0x3e5], 0',
            0xA3520A: 'fstp dword ptr [eax + 0x3e8]',
            0xA35216: 'movzx edx, byte ptr [ecx + 0x348]',
            0xA3521F: 'jne 0xa35233',
            0xA35231: 'jne 0xa35240',
            0xA35239: 'mov byte ptr [ecx + 0x3e5], 1',
            0xA3DDA7: 'cmp dword ptr [ebp - 4], 0',
            0xA3DDB4: 'call 0x5807f0',
            0xA3DDDC: 'call 0x57b3c0',
            0xA3DDED: 'call 0x57b3e0',
            0xA3DDFE: 'cmp eax, dword ptr [ebp - 8]',
            0xA3DE0E: 'call 0x581610',
            0xA3DE1A: 'mov al, 1',
            0xA3DE20: 'xor al, al',
            0x581632: 'mov edx, dword ptr [ecx + 0x1284]',
            0x58163E: 'and eax, 0x27',
            0x581641: 'jne 0x58164c',
            0x581643: 'cmp dword ptr [ebp - 4], 0x80',
            0x58164A: 'jne 0x581663',
            0x581652: 'mov eax, dword ptr [ecx + 0x20]',
            0x581657: 'cmp eax, dword ptr [edx + 0x20]',
            0x581669: 'mov ecx, dword ptr [edx + 0x84]',
            0x581671: 'cmp ecx, dword ptr [eax + 0x20]',
            0xA15FD6: 'movzx ecx, byte ptr [eax + 0x3e5]',
            0xA15FDF: 'jne 0xa16047',
            0xA15FE7: 'fld dword ptr [edx + 0x3e8]',
            0xA15FED: 'fadd dword ptr [ebp + 8]',
            0xA15FF6: 'fstp dword ptr [eax + 0x3e8]',
            0xA16008: 'call 0x4812b0',
            0x4812BA: 'mov eax, dword ptr [eax + 0x4f8]',
            0xA1600D: 'cmp eax, 4',
            0xA16010: 'jne 0xa16021',
            0xA16018: 'mov byte ptr [edx + 0x3e5], 1',
            0xA16027: 'fld dword ptr [eax + 0x3e8]',
            0xA1602D: 'fcomp qword ptr [0x111e348]',
            0xA16035: 'test ah, 0x41',
            0xA16038: 'jne 0xa16047',
            0xA16040: 'mov byte ptr [ecx + 0x3e5], 1',
            0x4C8F29: 'cmp dword ptr [0x11b6af4], 0',
            0x4C8F35: 'cmp dword ptr [eax + 0x5cc], 0',
            0x4C8F47: 'mov al, byte ptr [edx + 0x3e5]',
            0x4C8F56: 'jne 0x4c8f64',
            0x4C8F5B: 'fmul qword ptr [0x107d9d0]',
            0x4C8F61: 'fstp dword ptr [ebp + 8]',
            0x4C8F8A: 'call 0x49d800',
            0x4C8F9B: 'call 0x49d800',
            0x4C8FA6: 'fstp dword ptr [0x11b602c]',
        },
    )
    instructions(
        c,
        {
            0xA14F5C: 'cmp dword ptr [eax + 0x3d4], 0x258',
            0xA14F66: 'jae 0xa152e7',
            0xA14F6F: 'fld dword ptr [ecx + 0x3d8]',
            0xA14F7B: 'fstp dword ptr [edx + 0x3d8]',
            0xA14F90: 'mov dword ptr [edx + 0x3d4], ecx',
            0xA14F99: 'movzx ecx, byte ptr [eax + 0x3dc]',
            0xA14FA2: 'jne 0xa14fd7',
            0xA14FA7: 'cmp dword ptr [edx + 0x3d4], 5',
            0xA14FAE: 'jne 0xa14fd7',
            0xA14FB3: 'mov dword ptr [eax + 0x3d4], 0',
            0xA14FC2: 'fstp dword ptr [ecx + 0x3d8]',
            0xA14FCB: 'mov byte ptr [edx + 0x3dc], 1',
            0xA14FDA: 'cmp dword ptr [eax + 0x3d4], 0x258',
            0xA14FE4: 'jne 0xa152e7',
            0xA14FED: 'fld dword ptr [ecx + 0x3d8]',
            0xA14FF3: 'fld1',
            0xA14FF5: 'fdivrp st(1)',
            0xA14FF7: 'fmul qword ptr [0x10aadf0]',
            0xA14FFD: 'fstp dword ptr [ebp - 4]',
            0xA15003: 'fcomp qword ptr [0x10afd90]',
            0xA1500B: 'test ah, 5',
            0xA1500E: 'jp 0xa1512c',
            0xA15014: 'cmp dword ptr [0x11b6a58], 0',
            0xA15024: 'movzx eax, byte ptr [edx + 0x3f4]',
            0xA15032: 'mov byte ptr [ecx + 0x3f4], 0',
            0xA15039: 'push 3',
            0xA15056: 'call 0x5cbfe0',
            0xA1507C: 'mov dl, byte ptr [ecx + 0x1ca0]',
            0xA1508D: 'push 0',
            0xA150AA: 'call 0x5a0f30',
            0xA150C2: 'mov byte ptr [eax + 0x3f4], 0',
            0xA150C9: 'push 0',
            0xA150CB: 'call 0xb7f960',
            0xA150F4: 'mov dl, byte ptr [ecx + 0x1ca0]',
            0xA15105: 'push 0',
            0xA15122: 'call 0x5a0f30',
            0xA1512F: 'fcomp qword ptr [0x107e498]',
            0xA15137: 'test ah, 0x41',
            0xA1513A: 'jne 0xa152cf',
            0xA15140: 'cmp dword ptr [0x11b6a58], 0',
            0xA1516C: 'mov dl, byte ptr [ecx + 0x1ca0]',
            0xA1517B: 'jne 0xa151a4',
            0xA1517D: 'push 1',
            0xA1519A: 'call 0x5a0f30',
            0xA151C3: 'cmp dword ptr [ecx + 0x12b0], 3',
            0xA151CA: 'je 0xa1522a',
            0xA151D8: 'jne 0xa1522a',
            0xA151DD: 'mov byte ptr [ecx + 0x3f4], 1',
            0xA15203: 'mov ecx, dword ptr [eax + 0x12b0]',
            0xA15225: 'call 0x5cbfe0',
            0xA1524E: 'mov dl, byte ptr [ecx + 0x1ca0]',
            0xA1525D: 'jne 0xa15283',
            0xA1525F: 'push 1',
            0xA1527C: 'call 0x5a0f30',
            0xA152A2: 'movzx edx, byte ptr [ecx + 0x12ac]',
            0xA152AB: 'je 0xa152cf',
            0xA152B9: 'jne 0xa152cf',
            0xA152BE: 'mov byte ptr [edx + 0x3f4], 1',
            0xA152C5: 'push 1',
            0xA152C7: 'call 0xb7f960',
            0xA152D2: 'mov dword ptr [eax + 0x3d4], 0',
            0xA152E1: 'fstp dword ptr [ecx + 0x3d8]',
        },
    )
    witnesses(
        c,
        {
            814020: '989',
            814023: '988',
            813952: '989',
            814133: '972',
            814136: '4784',
            814139: '4780',
            814146: '872',
            818186: '7280',
            818311: '989',
            818312: 'A14F50',
            818316: '30',
            818318: '60',
            818323: '6744',
            818326: 'A31450',
            818332: 'A31450',
            829775: '2132',
            829776: 'timeGetTime',
            829781: '7065',
            573876: '533',
            591236: '2132',
            831000: 'A3DD80',
            834831: '581610',
            281877: '0x27',
            281880: '132',
            818339: '4812B0',
            818343: '3.0',
            195992: '997',
            195993: '0.7',
            817910: '980',
            817920: '600.0',
            817921: '24.0',
            817923: '30.0',
            817928: '7328',
            817931: '4784',
            817965: '5CBFE0',
            817986: '980',
        },
    )


def timers(record):
    lines = [
        '## 等了 30，還是 60？',
        '',
        'Game.v1 清 +989、+980、+984、+988。`A0CD55` 的 v13 返回後，L+968 寫 0、+972 寫 1、+872 清 0。以下只取 v3 未走 I+7280=1 的提早出口、已到 `A15EBE` 的路。',
        '這裡先看 L+989，再看 +972，接著才看 +997。[6602](opening-start.md) 的 Game.v94 會設 +989、清 +972、+968、+872。**30 與 60 不是開始後才啟動的兩次倒數**。',
        *table('972', '舊 968', 'Δ', '872', '687C', '6744', '新 968', '門檻', '新 972', '呼 A31450'),
    ]
    for enabled, t, rest, allow, special in product(
        range(2), (29.5, 30, 59.5, 60), range(2), range(2), range(2)
    ):
        case = (enabled, t, 0.5, rest, allow, special)
        rec = case + wait(*case)
        record('opening-7065', *rec)
        if (enabled and t == (60 if rest else 30) and (allow or not special)) or (
            not allow
            and not special
            and ((not enabled and not rest and t == 30) or (enabled and t == 29.5 + 30 * rest))
        ):
            lines.append(row(*[x if x is not None else '—' for x in rec]))
    lines.extend(
        [
            '',
            '1. +972 非零才把 Δ 加到 +968。+872 非零改用 60（另見 [5011](opening-rest.md)），新值**嚴格大於**門檻。`11B687C` 開又有 I+6744 時，這段不清 +972、也不呼 `A31450`。',
            '2. 其餘達標例清 +972 呼 `A31450(1)`。`A31541 / A31568` 各拷 4 B；第一欄為實參，第二欄是 `timeGetTime()` 減 UI3 Room+2132，`A3159E` 建主線 7065。後者不是把 +968 換算成毫秒。`806451 / 82F8FE` 另有寫 0，未認定其時間原點。',
            '3. `A31450` 共有六個直呼，本表只算 `A15FAF / A15FCB`，不是每個 7065 都從這條路來。',
        ]
    )
    return lines


def sides(record):
    lines = [
        '## 先問另一個人，再看球',
        '',
        'Game.v94 把 +1000 和 +997 清零。L+840 非零直接把 +997 置 1，否則用 `A3DD80`：管理物件 M 存在、`5807F0` 查到本機 P 的例子中，列舉其餘 P，任一 `581610` 命中就保留 0，**全部沒命中才寫 1**。',
        'F=I+4740 的 `F & 0x27` 非零或 F=128，比本機 P+32；否則比 M+132。下表例故意分開兩值，其他 P 只列隊值。',
        *table('840', 'F', '本隊', 'M+132', '他人', '查哪個', '有命中', '新 997'),
    ]
    for armed, mode, stored, others in product(
        range(2), (0, 1, 16, 32, 128), range(2), ((), (0,), (1,), (0, 1))
    ):
        rec = (armed, mode, 0, stored, csv(others), *early(armed, mode, 0, stored, others))
        record('opening-side', *rec)
        if stored and ((not armed and others == (1,)) or mode == 0 and others == (0, 1)):
            lines.append(row(*[v if v is not None else '—' for v in rec]))
    lines.extend(
        [
            '',
            '到了 v3，+997 仍為 0 才累加 +1000。`4812B0` 讀 B+1272，等於 4 即改 1，否則等新時間 **>3**。下表再看若此後 `4C8F20` 查到這個 L，原參數為 50，乘法段後的值。',
            *table('997', '原時間', 'Δ', '球', '後時間', '新 997', '6AF4', '原值', '乘法後'),
        ]
    )
    for flag, t, state, gate in product(range(2), (0, 2.75, 3), (2, 4), range(2)):
        elapsed, new = release(flag, t, 0.25, state)
        rec = (flag, t, 0.25, state, elapsed, new, gate, 50, single(50 * 0.7) if gate and not new else 50)
        record('opening-early', *rec)
        if (not flag and state == 2) or (t == 0 and gate):
            lines.append(row(*rec))
    lines.extend(
        [
            '',
            '`4C8F20` 要 `11B6AF4` 開、C+1484 非空、所指 +997 為零才乘 0.7。後面另查 `49D800` 的下限；表中不是成功率或命中次數。該旗在[直線初始化](opening-wait.md)只見 0。見 [投籃的另外幾個呼叫](shot-inputs.md)。',
        ]
    )
    return lines


def samples(record):
    lines = [
        '## 為什麼第五次就歸零？',
        '',
        'v3 查 L+989 非零才呼 `A14F50`。除了 v94，v13 的 [6744 早返](opening-player.md) 也會寫 1。以 +988、+980、+984 起初都是 0，Δ=1/32 為例。',
        *table('次', '原 988', '原 980', '原 984', '新 988', '新 980', '新 984', '比值'),
    ]
    s = Sample()
    for i in range(1, 606):
        after, rate = sample(s, 1 / 32)
        if i in (1, 4, 5, 6, 600, 604, 605):
            lines.append(row(i, *s, *after, rate or ''))
        if i <= 6 or i >= 598:
            record(
                'opening-samples',
                'run',
                i,
                *s,
                1 / 32,
                *after,
                rate,
                'warm' if i == 5 else 'high' if rate else '',
            )
        s = after
    lines.extend(
        [
            '',
            '入口用無號 +980 < 600；先加時間、加一。+988=0 且恰好第 5 次，把兩個累計清掉、置 +988=1。之後每滿 600 次才取 `600 / +984` 比較，再清兩累計。例中第一次比是在第 605 次。`opening-samples` 的 run 標出本例的更新次序；edge 則是各自從計數 599 開始的邊界對照，不是第 606 次起的續算。',
            '以系統 v7 所指物件 +7328 開為例；+4784、+4780 在 I，+1012 在 L。只算這個分支要求呼哪些函式，不指定實際顯示品質。',
            *table('比值', '6A58', '7328', '4784', '4780', '前 1012', '後 1012', '呼叫點', '參數'),
        ]
    )
    for rate in (20, 24, 25, 30, 32):
        dt = 1 / 32
        total = 600 / rate - dt
        s = Sample(1, 599, total)
        out, r = sample(s, dt)
        require(r == rate, 'exact test rate')
        record(
            'opening-samples', 'edge', None, *s, dt, *out, r, 'low' if r < 24 else 'high' if r > 30 else 'stay'
        )
        for sel, on, setting, other, mark in product(range(2), range(2), (2, 3), range(2), range(2)):
            rec = (rate, sel, on, setting, other, mark, *update(rate, sel, on, setting, other, mark))
            record('opening-rate', *rec)
            if (
                on
                and other
                and setting == 2
                and ((rate in (20, 32) and mark == (rate == 20)) or (rate in (24, 30) and sel and not mark))
            ):
                lines.append(row(*[v if v is not None else '—' for v in rec]))
    lines.extend(
        [
            '',
            '比值在 **[24,30]** 只清累計。小於 24 時，原 +1012 開才關掉並依 `11B6A58` 走 `5CBFE0(3)` 或 `B7F960(0)`；原本就關，+7328 開才呼 `5A0F30(0)`。',
            '大於 30 時，+7328 關先走 `5A0F30(1)`。開且 +1012=0 時，6A58 開要 I+4784≠3，關則要 I+4780 非零，才置 +1012 並分別呼 `5CBFE0(I+4784)`、`B7F960(1)`。',
            '表：`opening-7065`、`opening-side`、`opening-early`、`opening-samples`、`opening-rate`；時間按單精度寫回，範例不代入實際幀率。',
        ]
    )
    return lines


def report(c, record, check):
    verify(c)
    document(
        'after',
        'Game.v3：三十、三和六百，各在等什麼？',
        [timers(record), sides(record), samples(record)],
        check,
    )
