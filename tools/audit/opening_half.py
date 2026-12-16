"""A468A0's two separate enumerations. Keep the selection, group bit and within-group index distinct."""

from typing import NamedTuple

from client import instructions, require, row, table
from creation_ui import csv, witnesses
from opening_pairs import SIX
from opening_probe import document, sites
from opening_reset import HALF, last

TABLES = {
    'opening-half-pass': 'values64 layout4760 residue key source',
    'opening-half-key': 'case code mode4740 flag252 keys old1564 from580C20 flagged340 first1564 override fallback chosen end1564',
    'opening-half-rows': 'case mode4740 chosen step P P32 same counterA counterB selected group index indexWrite comparison lastVA start rowBytes',
    'opening-half-summary': 'case mode4740 chosen assumedCount group0 group1 selected keysInGroup0 keysInGroup1 totalBytes',
}
TEN = tuple(range(1, 11))
# Constant fixtures, not game logs: only the order/teams, H+1564 candidate and bit 16 matter to the second loop.
EXAMPLES = (
    ('six', 0, 2, SIX),
    ('sixB', 0, 7, SIX),
    ('sixOrder', 0, 2, (3, 1, 8, 7, 6, 2)),
    ('eight', 16, 2, (1, 2, 3, 4, 6, 7, 8, 9)),
    ('ten', 16, 2, TEN),
    ('tenLate', 16, 5, TEN),
)


class Seat(NamedTuple):
    key: int
    team: int
    same: int
    a: int
    b: int
    selected: int
    group: int
    index: int
    write: str


def best(items, layout, residue):
    """Nonempty (key, P+64) candidates after excluding a team. No simulation of AEAA00 retries."""
    require(1 <= len(items) <= 3, '580C20 fixture size')
    if layout != 1:
        require(residue in range(3), 'residue')
        if residue >= len(items):
            return None, 'retry'
        return items[residue][0], 'residue'
    k, high = 0, 0
    for i, (_, value) in enumerate(items):
        if value >= high:
            k, high = i, value
    return items[k][0], 'max' if items[k][1] >= 0 else 'initial'


def selection(code, mode, pending, keys, old, pick, marked):
    before = pick if code in (0, 1, 5) and pick is not None else old
    override = next((k for k in keys if k in marked), None) if mode & 16 else None
    key = override if override is not None else before
    alt = next((k for k in range(1, 7) if k in keys), None) if key not in keys else None
    if alt is not None:
        key = alt
    if key not in keys:
        return before, override, alt, None, None
    return before, override, alt, key, (0 if pending and code in (0, 1, 5) else key)


def rows(mode, leader, people):
    """Given (key, team) in iterator order. leader must have resolved before this slice."""
    roster = dict(people)
    require(len(roster) == len(people) and leader in roster, 'reset people')
    a = b = 0
    indexes = [1, 0]
    for key, team in people:
        same = team == roster[leader]
        chosen = key == leader
        if mode & 16:
            if same:
                a += 1
            else:
                b += 1
        g = int(a > 3 if same else b <= 3)
        if chosen:
            n, pc = 0, 'A46E46'
        else:
            n = indexes[g]
            indexes[g] += 1
            pc = (('A46EC9', 'A46EEC'), ('A46E9D', 'A46E7A'))[same][g]
        yield Seat(key, team, int(same), a, b, int(chosen), g, n, pc)


def sample(mode, key, keys):
    return tuple(rows(mode, key, [(p, int(p > 5)) for p in keys]))


def verify(c):
    require(
        sites(c, HALF, 0x580C20) == (0xA46959, 0xA46991)
        and sites(c, HALF, 0x57B3C0) == (0xA46A8F, 0xA46BEF)
        and sites(c, HALF, 0x57B3E0) == (0xA46AA9, 0xA46C09),
        '6601 loops',
    )
    instructions(
        c,
        {
            0x580C4D: 'cmp dword ptr [ebp - 0x2c], 3',
            0x580C51: 'jge 0x580c60',
            0x580C56: 'mov dword ptr [ebp + ecx*4 - 0xc], 0',
            0x580C60: 'mov dword ptr [ebp - 0x10], 0',
            0x580C67: 'mov dword ptr [ebp - 0x1c], 0',
            0x580C6E: 'mov dword ptr [ebp - 0x18], 0',
            0x580C81: 'call 0x585360',
            0x580C97: 'call 0x5853a0',
            0x580CAB: 'cmp edx, dword ptr [ecx + 0x20]',
            0x580CAE: 'jne 0x580cb2',
            0x580CB8: 'mov dword ptr [ebp + eax*4 - 0xc], ecx',
            0x580CC2: 'cmp eax, dword ptr [edx + 0x40]',
            0x580CC5: 'jg 0x580cd6',
            0x580CCA: 'mov edx, dword ptr [ecx + 0x40]',
            0x580CFA: 'mov ecx, dword ptr [eax + 0x1298]',
            0x580D03: 'cmp dword ptr [ebp - 0x38], 1',
            0x580D07: 'jne 0x580d1e',
            0x580D0C: 'cmp dword ptr [ebp + edx*4 - 0xc], 0',
            0x580D11: 'je 0x580d1c',
            0x580D16: 'mov eax, dword ptr [ebp + eax*4 - 0xc]',
            0x580D27: 'call 0xaeaa00',
            0x580D2D: 'mov ecx, 3',
            0x580D32: 'idiv ecx',
            0x580D3A: 'cmp dword ptr [ebp + edx*4 - 0xc], 0',
            0x580D3F: 'je 0x580d4a',
            0xA46945: 'cmp dword ptr [ebp + 8], 0',
            0xA4694B: 'cmp dword ptr [ebp + 8], 1',
            0xA4694F: 'jne 0xa46983',
            0xA46951: 'push 1',
            0xA46959: 'call 0x580c20',
            0xA46964: 'cmp dword ptr [ebp - 0x4058], 0',
            0xA4696B: 'je 0xa46981',
            0xA4697B: 'mov dword ptr [edx + 0x61c], ecx',
            0xA46983: 'cmp dword ptr [ebp + 8], 5',
            0xA46987: 'jne 0xa469b9',
            0xA46989: 'push 0',
            0xA46991: 'call 0x580c20',
            0xA4699C: 'cmp dword ptr [ebp - 0x405c], 0',
            0xA469A3: 'je 0xa469b9',
            0xA469B3: 'mov dword ptr [edx + 0x61c], ecx',
            0xA46A76: 'mov edx, dword ptr [ecx + 0xc]',
            0xA46A79: 'and edx, 0x10',
            0xA46A7C: 'je 0xa46b60',
            0xA46A8F: 'call 0x57b3c0',
            0xA46AA9: 'call 0x57b3e0',
            0xA46AD3: 'call 0xa5b4a0',
            0xA46B2B: 'cmp dword ptr [ebp - 0x4060], 0',
            0xA46B32: 'je 0xa46b5b',
            0xA46B3A: 'movsx eax, word ptr [edx + 0x154]',
            0xA46B43: 'je 0xa46b5b',
            0xA46B53: 'mov dword ptr [ecx + 0x61c], eax',
            0xA46B59: 'jmp 0xa46b60',
            0xA46B66: 'mov edx, dword ptr [ecx + 0x61c]',
            0xA46B73: 'call 0x57b2b0',
            0xA46B7E: 'cmp dword ptr [ebp - 0x403c], 0',
            0xA46B85: 'jne 0xa46be2',
            0xA46B87: 'mov dword ptr [ebp - 0x4068], 1',
            0xA46B99: 'add eax, 1',
            0xA46BA2: 'cmp dword ptr [ebp - 0x4068], 7',
            0xA46BA9: 'jge 0xa46be2',
            0xA46BB8: 'call 0x57b2b0',
            0xA46BC3: 'cmp dword ptr [ebp - 0x403c], 0',
            0xA46BCA: 'je 0xa46be0',
            0xA46BD8: 'mov dword ptr [edx + 0x61c], eax',
            0xA46BEF: 'call 0x57b3c0',
            0xA46C09: 'call 0x57b3e0',
            0xA46C1B: 'je 0xa47106',
            0xA46C30: 'call 0xc6f800',
            0xA46C41: 'mov ecx, dword ptr [edx + 0x61c]',
            0xA46C47: 'cmp ecx, dword ptr [eax]',
            0xA46C49: 'jne 0xa46cef',
            0xA46C4F: 'mov dword ptr [ebp - 0x10], 1',
            0xA46C68: 'call 0xa5b4a0',
            0xA46CCF: 'mov dword ptr [edx + 4], 1',
            0xA46CE4: 'mov dword ptr [eax + 0xbc], edx',
            0xA46CEF: 'mov dword ptr [ebp - 0x10], 0',
            0xA46D08: 'call 0xa5b4a0',
            0xA46D6F: 'mov dword ptr [eax + 4], 0',
            0xA46D76: 'mov ecx, dword ptr [ebp - 0x10]',
            0xA46D80: 'call 0xc6f780',
            0xA47106: 'cmp dword ptr [ebp + 8], 0',
            0xA4710C: 'cmp dword ptr [ebp + 8], 1',
            0xA47112: 'cmp dword ptr [ebp + 8], 5',
            0xA47116: 'jne 0xa47139',
            0xA4711E: 'movzx eax, byte ptr [edx + 0xfc]',
            0xA47127: 'je 0xa47139',
            0xA4712F: 'mov dword ptr [ecx + 0x61c], 0',
            0xA47148: 'call 0xa57890',
        },
    )
    instructions(
        c,
        {
            0xA46A48: 'mov dword ptr [ebp - 0x4034], 0',
            0xA46A52: 'mov dword ptr [ebp - 0x4028], 1',
            0xA46A5C: 'mov dword ptr [ebp - 0x4030], 0',
            0xA46A66: 'mov dword ptr [ebp - 0x4044], 0',
            0xA46D8B: 'mov eax, dword ptr [edx + 0xc]',
            0xA46D8E: 'and eax, 0x10',
            0xA46D91: 'je 0xa46dc7',
            0xA46D9F: 'mov eax, dword ptr [ecx + 0x20]',
            0xA46DA2: 'cmp eax, dword ptr [edx + 0x20]',
            0xA46DA5: 'jne 0xa46db8',
            0xA46DAD: 'add ecx, 1',
            0xA46DB0: 'mov dword ptr [ebp - 0x4030], ecx',
            0xA46DBE: 'add edx, 1',
            0xA46DC1: 'mov dword ptr [ebp - 0x4044], edx',
            0xA46DD3: 'mov edx, dword ptr [eax + 0x20]',
            0xA46DD6: 'cmp edx, dword ptr [ecx + 0x20]',
            0xA46DD9: 'jne 0xa46dfa',
            0xA46DDB: 'mov dword ptr [ebp - 0x4040], 0',
            0xA46DE5: 'cmp dword ptr [ebp - 0x4030], 3',
            0xA46DEC: 'jle 0xa46df8',
            0xA46DEE: 'mov dword ptr [ebp - 0x4040], 1',
            0xA46DFA: 'mov dword ptr [ebp - 0x4040], 1',
            0xA46E04: 'cmp dword ptr [ebp - 0x4044], 3',
            0xA46E0B: 'jle 0xa46e17',
            0xA46E0D: 'mov dword ptr [ebp - 0x4040], 0',
            0xA46E17: 'mov eax, dword ptr [ebp - 0x4040]',
            0xA46E24: 'call 0xc6f780',
            0xA46E29: 'cmp dword ptr [ebp - 0x10], 0',
            0xA46E2D: 'je 0xa46e50',
            0xA46E2F: 'mov dword ptr [ebp - 0x4048], 0',
            0xA46E39: 'mov ecx, dword ptr [ebp - 0x4048]',
            0xA46E46: 'call 0xc6f780',
            0xA46E4B: 'jmp 0xa46f00',
            0xA46E5C: 'mov ecx, dword ptr [edx + 0x20]',
            0xA46E5F: 'cmp ecx, dword ptr [eax + 0x20]',
            0xA46E62: 'jne 0xa46eb3',
            0xA46E64: 'cmp dword ptr [ebp - 0x4030], 3',
            0xA46E6B: 'jle 0xa46e90',
            0xA46E6D: 'mov edx, dword ptr [ebp - 0x4034]',
            0xA46E7A: 'call 0xc6f780',
            0xA46E85: 'add eax, 1',
            0xA46E88: 'mov dword ptr [ebp - 0x4034], eax',
            0xA46E90: 'mov ecx, dword ptr [ebp - 0x4028]',
            0xA46E9D: 'call 0xc6f780',
            0xA46EA8: 'add edx, 1',
            0xA46EAB: 'mov dword ptr [ebp - 0x4028], edx',
            0xA46EB3: 'cmp dword ptr [ebp - 0x4044], 3',
            0xA46EBA: 'jle 0xa46edf',
            0xA46EBC: 'mov eax, dword ptr [ebp - 0x4028]',
            0xA46EC9: 'call 0xc6f780',
            0xA46ED4: 'add ecx, 1',
            0xA46ED7: 'mov dword ptr [ebp - 0x4028], ecx',
            0xA46EDF: 'mov edx, dword ptr [ebp - 0x4034]',
            0xA46EEC: 'call 0xc6f780',
            0xA46EF7: 'add eax, 1',
            0xA46EFA: 'mov dword ptr [ebp - 0x4034], eax',
        },
    )
    witnesses(
        c,
        {
            281549: '< 3',
            281558: '32',
            281561: '64',
            281569: '4760',
            281579: '% 3',
            281580: 'while ( v11[v4] == 0 );',
            839063: '580C20',
            839065: '1564',
            839070: '580C20',
            839072: '1564',
            839091: '& 0x10',
            839093: '57B3C0',
            839100: '340',
            839102: '1564',
            839107: '57B2B0',
            839110: 'j < 7',
            839115: '1564',
            839120: '57B3C0',
            839123: '1564',
            839132: '+ 4)',
            839133: '188',
            839144: '+ 4)',
            839147: '& 0x10',
            839149: 'i[8]',
            839150: '++v23;',
            839152: '++v18;',
            839155: 'v19 = v23 > 3;',
            839157: 'v19 = v18 <= 3;',
            839162: 'sub_C6F780((int)v28, 0);',
            839167: 'if ( v23 <= 3 )',
            839170: 'else if ( v18 > 3 )',
            839173: 'sub_C6F780((int)v28, v25++);',
            839176: 'sub_C6F780((int)v28, v22++);',
            839224: '252',
            839225: '1564',
        },
    )


def pick(record):
    lines = [
        '## 三次決定 H+1564',
        '',
        'Host `A468A0`。這一頁先看[四個逐人欄位及末值](opening-reset.md)怎麼來，還不選座標。',
        '1. 首碼 0/1 呼 `580C20(1)`，5 呼 `580C20(0)`，有結果才換 H+1564。參數是**排除隊**。其他碼保留原值，例如得分後的 6 可能已經[先選過](restarts.md)。',
        '2. F=I+4740，`F & 16` 非零時另跑一趟列舉。以 P 首鍵經 `A5B4A0` 找到 Host 記錄，+340 的 **WORD** 非零就用該鍵，第一個命中就停。不是 P+340。',
        '3. 此時 `57B2B0` 沒找到，才由鍵 **1…6** 從小到大重查。這裡不是迭代器順序。若都未命中，以下不代算逐人分支。',
        '',
        '例：假設 `580C20` 只剩鍵 1、2、3 三位異隊候選，+64 如下。K=I+4760 等於 1，用初值 0 和索引 0，遇 ≥ 才換；其餘 K 取給定的餘數索引，空則重選。',
        *table('候選 +64', 'K', '餘', '鍵', '依據'),
    ]
    for values in ((40, 60, 60), (-3, -2, -1), (0, -1, 0), (22, 8)):
        for k, r in ((1, None), (0, 0), (0, 1), (0, 2)):
            key, method = best(tuple(enumerate(values, 1)), k, r)
            record('opening-half-pass', csv(values), k, r, key, method)
            if k or values in ((40, 60, 60), (22, 8)):
                lines.append(row(csv(values), k, r, key, method))
    lines += [
        '',
        '接著固定一次 `580C20` 回值，只試後面兩步。未呼叫或查無回值以空白表示。',
        *table('碼', 'F', '252', '列舉', '舊鍵', '回值', '標記鍵', '第一步', '覆寫', '補鍵', '選中', '末 1564'),
    ]
    cases = (
        ('current', 6, 0, 1, SIX, 2, None, (1,)),
        ('changed', 5, 0, 0, SIX, 2, 7, (8,)),
        ('marked', 5, 16, 1, SIX, 2, 7, (8, 3)),
        ('markedB', 6, 16, 1, SIX, 2, None, (8,)),
        ('low', 7, 0, 0, (7, 6, 2), 3, None, ()),
        ('only6', 6, 0, 0, (7, 6), 3, None, ()),
        ('missing', 6, 0, 0, (8, 7), 3, None, ()),
    )
    for name, code, mode, pending, keys, old, got, flags in cases:
        data = (
            code,
            mode,
            pending,
            csv(keys),
            old,
            got,
            csv(flags),
            *selection(code, mode, pending, keys, old, got, flags),
        )
        record('opening-half-key', name, *data)
        lines.append(row(*data))
    lines += [
        '',
        '首碼 0/1/5 且 H+252 非零，`A4712F` 在寫完各筆後清 H+1564。不能看最後的 0 就判定前面沒選中任何人。',
    ]
    return lines


def enumerate_rows(record):
    lines = [
        '## 先算組，再取序',
        '',
        '給每個人寫鍵 `key`、是否等於 H+1564 的 `selected`、`group`、`index` 和[條件式末值](opening-reset.md)。被選中者也改 H+188。另有 Host 記錄時，+4 隨是否選中設 1 或 0。',
        '',
        '- A、B 都從 0 起。只有 `F & 16` 非零，遇同隊就加 A，異隊加 B，**連被選中的人也先數進去**。',
        '- 與選中者同隊時，組 g=`A>3`；異隊 g=`B≤3`。F 的 bit 沒開，A、B 一直是 0。',
        '- 被選中者序 i 固定 0，**不耗計數**。否則 g=0 用從 1 起的序，g=1 用從 0 起的序，都先寫才加一。同一組共用序，並非兩隊各數一份。',
        '',
        '固定鍵 1…5 在隊 0、6…10 在隊 1。假設 H+1564 已選定，末值取 H+208 > H+212。下表依序走六人、十人兩例。',
        *table('例', '鍵', '同隊', 'A', 'B', '選', 'g', 'i', '序的寫點', '起點'),
    ]
    summary = []
    for name, mode, leader, keys in EXAMPLES:
        players = sample(mode, leader, keys)
        start = 12
        groups = [[], []]
        for step, p in enumerate(players, 1):
            groups[p.group].append(p.key)
            v, pc, size = last(p.team, 0)
            record('opening-half-rows', name, mode, leader, step, *p, v, pc, start, size)
            if name in ('six', 'ten'):
                lines.append(row(name, p.key, *p[2:], start))
            start += size
        counts = (
            name,
            mode,
            leader,
            len(keys),
            *(len(g) for g in groups),
            sum(p.selected for p in players),
            *(csv(g) for g in groups),
            start,
        )
        record('opening-half-summary', *counts)
        summary.append(row(*counts))
    lines += [
        '',
        '起點是從這段內文算，不含場上標頭。假設 `580B80` 等於實際筆數，且 P+32 只取 0/1。',
        *table('例', 'F', '選鍵', '人數', 'g0', 'g1', '選中數', 'g0 鍵', 'g1 鍵', 'B'),
        *summary,
        '',
        '六人例中鍵 1 的序反而是 1。把鍵 2 排到最後不影響它自己的 0，卻會讓鍵 3 比鍵 1 先取得序。十人例中，**4、5 和 6、7、8 同組**，並非分隊貼標籤。',
        '這些為條件例，特別是 `tenLate` 指定首鍵 5，不能由此推論實際名單順序、模式或人選限制。接著由 [Game 用這三欄和隊別挑位置](opening-spots.md)。',
        '表：`opening-half-pass`、`opening-half-key`、`opening-half-rows`、`opening-half-summary`。',
    ]
    return lines


def report(c, record, check):
    verify(c)
    document('half', '6601：為何同隊的人不在同一組', [pick(record), enumerate_rows(record)], check)
