"""Separate SetCharFeature's cache decision, prefix classifier and requests to the row builder."""

import re
from collections import Counter
from typing import NamedTuple

from client import BASE, instructions, publish, require, row, table
from ui_calls import literal

TABLES = {
    'costume-groups': 'group need thresholdVA prefix selectVA counterVA shopRow name',
    'costume-tests': 'prefix repetitions codes oldVariant firstSpecial variant counters eligible group',
    'actor-tests': 'case oldType oldFace oldArg oldVariant oldGroup oldRows type face arg pairs flag switch reasons rebuilt variant group keptArg rows',
}
# C L691849–691968: follow gotos, not the order of case labels or the spelling of locals.
PREFIXES = {
    1: (211118, 211119, 211165, 211166, 221226, 221227),
    2: (211120, 211167, 221228),
    3: (),
    4: (211245, 221373),
    5: (211246, 221374),
    6: (221375,),
    7: (221563,),
    8: (221564, 251173),
    9: (221594,),
    10: (221593,),
    11: (221623,),
    12: (221759,),
    13: (231527, 241279),
    14: (211530,),
    15: (211559,),
    16: (211565,),
}
GROUP = {p: k for k, values in PREFIXES.items() for p in values}
NEED = {k: 2 if k in (1, 2, 4, 5, 8, 13) else 1 for k in PREFIXES if k != 3}
SPECIAL = (221108, 221109)


class Classification(NamedTuple):
    stop: int | None  # zero-based input index of first variant code, even when its last digit is zero
    variant: int
    counts: Counter
    eligible: tuple[int, ...]

    @property
    def group(self):
        return max(self.eligible, default=0)


def classify(codes, previous=0):
    """90D4D0 positive-code examples. Only this+1824, not the counters, survives an empty walk."""
    variant = previous
    counts = Counter()
    stop = None
    for i, code in enumerate(codes):
        require(0 <= code < 2**31, 'costume example outside nonnegative ID range')
        key, digit = divmod(code, 10)
        if key in SPECIAL:
            variant, stop = digit, i
            break
        variant = 0
        if key in GROUP:
            counts[GROUP[key]] += 1
    return Classification(stop, variant, counts, tuple(k for k, n in NEED.items() if counts[k] == n))


def base(face, variant, enabled=True):
    return f'd{face}{variant}' if enabled and 1 <= variant <= 7 else f'c{face}'


class PartRequest(NamedTuple):
    code: int
    stem: str
    override: int


def item(code, value=0):
    require(0 <= code < 2**31 and 0 <= value < 2**32, 'item request outside example range')
    return PartRequest(code, f'i{code:4d}', value)


def append(rows, request):
    """9041E0 before I/O. Remove the first equal stem, not equal channels or equal numeric IDs."""
    for i, r in enumerate(rows):
        if r.stem == request.stem:
            rows = rows[:i] + rows[i + 1 :]
            break
    return rows + (request,)


def requests(stem, pairs):
    rows = (PartRequest(0, stem, 2),)
    for code, value in pairs:
        rows = append(rows, item(code, value))
    return rows


class Actor(NamedTuple):
    who: int = 0
    face: int = 0
    arg: int = 0  # last input to 904100, NOT its return value
    variant: int = 0
    group: int = 0
    rows: tuple[PartRequest, ...] = ()


def refresh(old, who, face, arg, pairs, flag=1, enabled=True):
    """Requests and integer fields only. Assume valid matching list/count and normal returns, not load success."""
    require(0 <= flag <= 255, 'a6 byte')
    codes = [v[0] for v in pairs]
    reasons = []
    if who != old.who:
        reasons.append('type')
    if face != old.face:
        reasons.append('face')
    if len(pairs) + 1 != len(old.rows):
        reasons.append('count')
    elif any(not any(r.code == code for r in old.rows) for code in codes):
        reasons.append('code')
    variant, group = old.variant, 0
    if flag:
        scan = classify(codes, variant)
        variant, group = scan.variant, scan.group
    if reasons:
        actor = Actor(who, face, arg, variant, group, requests(base(face, variant, enabled), pairs))
    else:
        actor = old._replace(variant=variant, group=group)
    return actor, tuple(reasons)


def verify_actor(c):
    instructions(
        c,
        {
            0x903F0A: 'mov dword ptr [eax + 0x714], 0',
            0x903F17: 'mov dword ptr [ecx + 0x718], 0',
            0x903F24: 'mov dword ptr [edx + 0x720], 0',
            0x903F45: 'mov dword ptr [edx + 0x724], 0',
            0x90CC6C: 'mov edx, dword ptr [ecx + 0x714]',
            0x90CC72: 'cmp edx, dword ptr [ebp + 8]',
            0x90CC77: 'mov byte ptr [ebp - 1], 1',
            0x90CC81: 'mov ecx, dword ptr [eax + 0x718]',
            0x90CC87: 'cmp ecx, dword ptr [ebp + 0x10]',
            0x90CC8C: 'mov byte ptr [ebp - 1], 1',
            0x90CC93: 'mov eax, dword ptr [edx + 4]',
            0x90CCA2: 'mov edx, dword ptr [ecx + 0x748]',
            0x90CCB4: 'add eax, 1',
            0x90CCB7: 'cmp eax, dword ptr [ebp - 0x1b8]',
            0x90CCBD: 'jne 0x90cdcb',
            0x90CD83: 'add ecx, 8',
            0x90CD8F: 'imul edx, edx, 0xa0',
            0x90CD9B: 'mov ecx, dword ptr [eax + 0x744]',
            0x90CDA9: 'cmp eax, dword ptr [edx + ecx]',
            0x90CDAE: 'mov byte ptr [ebp - 0xd], 1',
            0x90CDBE: 'mov byte ptr [ebp - 1], 1',
            0x90CDCB: 'mov byte ptr [ebp - 1], 1',
            0x90CDD5: 'mov dword ptr [edx + 0x724], 0',
            0x90CDDF: 'movzx eax, byte ptr [ebp + 0x18]',
            0x90CDE5: 'je 0x90ce02',
            0x90CDF1: 'call 0x90d4d0',
            0x90CDFC: 'mov dword ptr [edx + 0x724], eax',
            0x90CE02: 'movzx eax, byte ptr [ebp - 1]',
            0x90CE08: 'je 0x90d070',
            0x90CE2C: 'mov edx, dword ptr [ebp + 0xc]',
            0x90CE43: 'call 0x904100',
            0x90411F: 'mov eax, dword ptr [edx + 0x28]',
            0x904127: 'mov dword ptr [ecx + 0x71c], eax',
            0x90CE4E: 'call 0x905640',
            0x90564E: 'add ecx, 0x744',
            0x905654: 'call 0x90e100',
            0x90CE53: 'cmp dword ptr [0x11b69cc], 0',
            0x90CE5A: 'je 0x90cec7',
            0x90CE62: 'cmp dword ptr [edx + 0x720], 0',
            0x90CE69: 'jle 0x90cea7',
            0x90CE71: 'cmp dword ptr [eax + 0x720], 7',
            0x90CE78: 'jg 0x90cea7',
            0x90CEFD: 'push 2',
            0x90CF03: 'push 0',
            0x90CF0B: 'call 0x9041e0',
            0x90CFEB: 'mov edx, dword ptr [ecx + 8]',
            0x90CFFA: 'mov ecx, dword ptr [eax + 0xc]',
            0x90D01B: 'mov ecx, dword ptr [ebp - 0x1a0]',
            0x90D033: 'call 0x9041e0',
            0x90D038: 'jmp 0x90cfa2',
            0x90D04A: 'call 0x905660',
            0x90D04F: 'mov byte ptr [ebp - 0x89], al',
            0x90D083: 'mov al, 1',
            0x904251: 'call 0xb36000',
            0x9042BF: 'call 0xb36110',
            0x90433E: 'imul edx, edx, 0xa0',
            0x90436E: 'call 0xb32bc0',
            0x904384: 'push 1',
            0x904396: 'call 0x90dfd0',
            0x9043B3: 'call 0x90f210',
            0x910267: 'mov dword ptr [ecx + 4], eax',
            0x9043D0: 'call 0x905020',
            0x90441C: 'call 0x9a9850',
            0x90C8BA: 'mov dword ptr [ecx + 0x724], 0',
            0x90C958: 'call 0x9041e0',
            0x90C95D: 'test eax, eax',
            0x90C95F: 'jne 0x90c99a',
            0x90C995: 'call 0x9041e0',
            0x90D110: 'cmp dword ptr [0x11b69cc], 0',
            0x90D123: 'call 0x90d350',
            0x90D31E: 'call 0x906ae0',
            0x90D3D0: 'cmp eax, 0x35fb4',
            0x90D3E2: 'cmp eax, 0x35fb5',
            0x90D3F4: 'mov eax, edx',
            0x90D3FA: 'xor eax, eax',
        },
    )
    for fmt, points in [
        ('d%d%d', (0x90CE94, 0x90D148)),
        ('c%d', (0x90CEB4, 0x90CED4, 0x90C96E)),
        ('i%4d', (0x90D00A,)),
        ('c%d_%d', (0x90C931,)),
    ]:
        for pc in points:
            ((op, z),) = ((o, z) for va, o, z in c.asm(c.fn_at(pc)) if pc == va)
            require(op == 'push' and literal(c, z) == f'customize\\item\\{fmt}.xml', f'{pc:X} format')
    require(not c.xrefs({0x9051F0})[0x9051F0], 'new direct use of channel intersection')


def counter_index(code, i):
    pc, op, load = code[i]
    m = re.fullmatch(r'(e.x), (dword ptr \[ebp - (0x\w+)\])', load)
    require(
        op == 'mov'
        and m
        and code[i + 1][1:] == ('add', m[1] + ', 1')
        and code[i + 2][1:] == ('mov', m[2] + ', ' + m[1]),
        f'{pc:X}: counter increment',
    )
    k, rem = divmod(0x58 - int(m[3], 16), 4)
    require(not rem and 1 <= k <= 16, 'costume counter offset')
    return k


def prefixes(c, code):
    """Decode both sparse tables and the intervening singleton/range branches. Keep the selector PC/byte VA."""
    for origin, span, indexes, targets, n in (
        (211118, 128, 0x90D95C, 0x90D94C, 4),
        (221374, 220, 0x90D9F4, 0x90D9DC, 6),
    ):
        for j in range(span):
            k = c.pe[indexes + j - BASE]
            require(k < n, 'costume table index')
            pc = c.u32(targets + 4 * k)
            if pc != 0x90D840:
                yield origin + j, indexes + j, pc
    for i, (pc, o, s) in enumerate(code):
        if 0x90D5FB <= pc < 0x90D794 and o == 'cmp' and s.startswith('dword ptr [ebp - 0x90], '):
            _, op, z = code[i + 1]
            key = int(s.split(', ')[1], 0)
            if op == 'je':
                yield key, pc, int(z, 0)
            elif op == 'jle':
                require(key == 221227 and code[i - 1][1:] == ('jl', '0x90d840'), 'two-code interval')
                for value in (key - 1, key):
                    yield value, pc, int(z, 0)
            else:
                require(op in ('jg', 'jl', 'ja'), f'{pc:X}: partition branch')


def rules(c):
    instructions(
        c,
        {
            0x90D4E9: 'mov dword ptr [ebp - 8], 0',
            0x90D502: 'cmp dword ptr [ebp - 0x60], 0x11',
            0x90D50B: 'mov dword ptr [ebp + ecx*4 - 0x58], 0',
            0x90D592: 'mov edx, dword ptr [ecx + 8]',
            0x90D59C: 'mov ecx, 0xa',
            0x90D5A1: 'idiv ecx',
            0x90D5A3: 'cmp eax, 0x35fb4',
            0x90D5B5: 'cmp eax, 0x35fb5',
            0x90D5C5: 'idiv ecx',
            0x90D5CD: 'mov dword ptr [eax + 0x720], edx',
            0x90D5D3: 'jmp 0x90d845',
            0x90D5E0: 'mov dword ptr [ecx + 0x720], 0',
            0x90D5F3: 'idiv ecx',
            0x90D63D: 'sub edx, 0x338ae',
            0x90D649: 'cmp dword ptr [ebp - 0x90], 0x7f',
            0x90D65C: 'movzx ecx, byte ptr [eax + 0x90d95c]',
            0x90D663: 'jmp dword ptr [ecx*4 + 0x90d94c]',
            0x90D6AB: 'cmp dword ptr [ebp - 0x90], 0x3602a',
            0x90D702: 'sub edx, 0x360be',
            0x90D70E: 'cmp dword ptr [ebp - 0x90], 0xdb',
            0x90D724: 'movzx ecx, byte ptr [eax + 0x90d9f4]',
            0x90D72B: 'jmp dword ptr [ecx*4 + 0x90d9dc]',
            0x90D845: 'mov dword ptr [ebp - 0x68], 1',
            0x90D857: 'cmp dword ptr [ebp - 0x68], 0x11',
            0x90D870: 'sub ecx, 1',
            0x90D88C: 'jmp dword ptr [edx*4 + 0x90dad0]',
            0x90D91D: 'jmp 0x90d84e',
            0x90D925: 'mov ecx, dword ptr [ebp + eax*4 - 0x58]',
            0x90D929: 'cmp ecx, dword ptr [ebp - 0x6c]',
            0x90D92C: 'jne 0x90d934',
            0x90D931: 'mov dword ptr [ebp - 8], edx',
            0x90D934: 'jmp 0x90d84e',
            0x90D939: 'mov eax, dword ptr [ebp - 8]',
        },
    )
    code = c.asm(0x90D4D0)
    at = {v: i for i, (v, _, _) in enumerate(code)}
    hits = {}
    for key, select, pc in prefixes(c, code):
        k = counter_index(code, at[pc])
        require(key not in hits and GROUP.get(key) == k, f'{pc:X}: unexpected prefix {key} → {k}')
        hits[key] = (select, pc)
    c_keys = set(map(int, re.findall(r'\b(\d{6})\b', ' '.join(c.lines[691849:691969]))))
    require(hits.keys() == GROUP.keys() == c_keys, '90D4D0 prefix coverage')
    limits = {}
    for k in range(1, 17):
        pc = c.u32(0x90DAD0 + 4 * (k - 1))
        i = at[pc]
        if k == 3:
            require(pc == 0x90D91D, 'group 3 default arm')
        else:
            require(
                code[i][1:] == ('mov', f'dword ptr [ebp - 0x6c], {NEED[k]}')
                and code[i + 1][1:] == ('jmp', '0x90d922'),
                f'{pc:X}: group {k} equality',
            )
        limits[k] = pc
    return hits, limits


def transitions():
    a, b, c, d = (2111651, 1), (2212261, 12), (2211082, 28), (2211091, 28)
    new = Actor()
    warm, _ = refresh(new, 3, 1, 50, (a, b))
    special, _ = refresh(new, 3, 1, 50, (c, d))
    same, _ = refresh(new, 3, 1, 50, (a, b, (a[0], 64)))
    for label, old, pairs in [
        ('初次', new, (a, b)),
        ('反序', warm, (b, a)),
        ('同碼兩次', warm, (a, a)),
        ('只改第二值', warm, ((a[0], 64), b)),
        ('換碼', warm, (a, c)),
        ('清單變短', warm, (b,)),
        ('重建含重號', new, (a, b, (a[0], 64))),
        ('重號再來', same, (a, b, (a[0], 64))),
        ('首個特殊', new, (c, d)),
        ('交換特殊', special, (d, c)),
        ('空列', special, ()),
    ]:
        yield label, old, 3, 1, 50, pairs, 1, 1
    yield '改查值', warm, 3, 1, 51, (a, b), 1, 1
    yield '改 type', warm, 2, 1, 50, (a, b), 1, 1
    yield '改 face', warm, 3, 2, 50, (a, b), 1, 1
    yield '不分類', warm, 3, 1, 50, (a, b), 0, 1
    yield '略分類換臉', special, 3, 2, 50, (a, b), 0, 1
    yield '關開關', new, 3, 1, 50, (c, d), 1, 0
    yield '熱時關開關', special, 3, 1, 50, (c, d), 1, 0
    for digit in range(10):
        yield f'尾{digit}', new, 3, 1, 50, ((2211080 + digit, 0),), 1, 1


def csv(items):
    return ','.join(map(str, items))


def examples(record):
    n = 0
    for prefix in sorted(GROUP):
        for repeat in (1, 2, 3):
            codes = [10 * prefix + 1] * repeat
            for seq in (codes, [2211082] + codes, codes + [2211093], codes + [2115651]):
                x = classify(seq, 7)
                record(
                    'costume-tests',
                    prefix,
                    repeat,
                    csv(seq),
                    7,
                    x.stop,
                    x.variant,
                    csv(f'{k}:{v}' for k, v in sorted(x.counts.items())),
                    csv(x.eligible),
                    x.group,
                )
                n += 1
    return n


def describe(rows):
    return csv(f'{s.stem}:{s.override}' for s in rows)


def report(c, sc, record, check):
    verify_actor(c)
    hits, limits = rules(c)
    shop = {
        code: (i, name.strip())
        for i, (code, _, name, _) in enumerate(sc.txt['itemshop.txt'], 2)
        if int(code) // 10 in GROUP
    }
    groups = []
    for k, prefixes_ in PREFIXES.items():
        need = NEED.get(k, '')
        pc = f'{limits[k]:X}'
        names = []
        for key in prefixes_:
            where, count = hits[key]
            line, name = shop.get(str(key) + '1', ('', ''))
            record('costume-groups', k, need, pc, key, f'{where:X}', f'{count:X}', line, name)
            if name and name != '--':
                names.append(name)
        groups.append(row(k, need or '跳過', pc, csv(prefixes_) or '—', '、'.join(dict.fromkeys(names)) or '—'))
    tested = examples(record)
    rows = []
    for name, old, who, face, arg, pairs, flag, switch in transitions():
        result, reasons = refresh(old, who, face, arg, pairs, flag, switch)
        record(
            'actor-tests',
            name,
            *old[:-1],
            describe(old.rows),
            who,
            face,
            arg,
            csv(f'{k}:{v}' for k, v in pairs),
            flag,
            switch,
            csv(reasons),
            int(bool(reasons)),
            result.variant,
            result.group,
            result.arg,
            describe(result.rows),
        )
        if not name.startswith('尾'):
            rows.append(
                row(
                    name,
                    csv(v for v, _ in pairs) or '空',
                    csv(reasons) or '不重建',
                    result.variant,
                    result.group,
                    describe(result.rows),
                )
            )
    out = [
        '# 外觀何時重建？兩個分類欄位各做什麼？',
        '',
        '[判讀](../appearance.md) · [外觀對](wear-lists.md) · [基底和模型](wardrobe.md) · [聲音分支](costume-sound.md) · [逐人核對](appearances.md)',
        '',
        '## 不是逐對比較',
        '',
        '`90CC30` L691665–691730。以下限正常返回，假定清單節點數等於 count。`+1812/1816` 是上次 type/face，`+1860/1864` 是舊列起址／數量，每列 160 B，首 DWORD 是 code。這幾個偏移相對角色物件，不是大廳 U。',
        '',
        '1. type 或 face 不同，或 `新 count+1 != 舊列數`，就設重建。數量相合時，對每個新 code 重頭搜尋所有舊列，任何一個找不到也重建。`90CCB4` 加 **1**；`90CD83–CDB4` 比的是節點 +8，找到後沒有消耗掉舊列。順序、每碼次數、節點 +12、第三參數、開關不是獨立的比較欄。',
        '2. **判斷後、分流前**，`90CDD5` 清 +1828；flag 非零跑 `90D4D0`，回值覆寫 +1828，內部還可能寫 +1824。`90CE08` 才決定是否直接跳到不重建的返回 1。因此分類欄可能更新，列卻不換。',
        '3. 重建才寫 type/face、`904100` 把第三參數傳給虛表 +40（回值進 +1820）、`905640` 清列。`11B69CC` 非零且 +1824 在 1…7 才用 `d{face}{+1824}`，否則用 `c{face}`。先送 `(0, 基底, 2)`，再逐對送 `(code, i%4d, value)`；`%4d` 是最小欄寬。`90D04A` 取 `905660` 回值，不是逐次把 `9041E0` 的回值相與。',
        '4. `9041E0` L687433–687457：按去路徑及副檔名的 stem 比較，遇同名先刪**第一列**（`904396`），再 `90F210 → 9101F0` 加一、`905020` 初始化；存 code 和 stem 後才選包。後一次同 stem 會移到尾端。不能用 `+1864` 證明各列成功；另有 channel 交集函式 `9051F0`，此版未找到直接 E8 呼叫。',
        '',
        '## +1824 是尾數，+1828 是組號',
        '',
        'L687185–687190／`903F0A–45` 兩欄初始為 0。下列只代入非負碼，`90D4D0` 以有號除 10 取商。商是 **221108 或 221109** 時把餘數寫 +1824 並立即跳出（`90D5CD/D3`），只用前面累積的次數。否則每筆清 +1824，再按商加一次；所以**空清單**不會經過這個清零點。flag=0 則整個函式不跑。',
        '',
        f'`costume-groups.tsv` 由 `90D95C/90D9F4` 的兩份 byte 表及其他比較解出 {len(hits)} 個商，按加一的棧偏移回推 k，再以 `90DAD0[k−1]` 查需求。`selectVA` 是索引 byte 位址或比較 VA，`counterVA` 是加一區塊。k=3 在 PE 直接到下一輪，沒有對應商。`90D925–934` 判斷**剛好**幾次，掃完取最後符合的 k；沒有比對來自幾個不同的碼。{tested} 組輸入另列 `costume-tests.tsv`，含重碼、提前跳出和覆蓋。',
        *table('k', '要求次數', '判斷臂', '商（不是 ID）', '尾 1 的表列名稱，略 --、缺列及同組重名'),
        *groups,
        '',
        '例 `2111651,2212261` 各算第 1 組一次；`2111651,2111651` 也算兩次；再加一個同組碼反而不合。另加 `2115651` 會由第 16 組蓋過第 1 組。只是本機比較，不是配裝資格或加成。',
        '',
        '## 保留舊列的反例',
        '',
        '每列獨立。`初次`、`重建含重號`、`首個特殊`、`關開關` 由空物件開始；其餘以初次建立的列為舊值，重號及特殊的延續例各從對應的初始狀態開始。舊值、flag、開關、改動值以 `actor-tests.tsv` 為準。列用 `stem:呼叫參數`，不是最後的 channel。未見檔的示例也只模擬請求。',
        *table('例', '新碼', '重建原因', '+1824', '+1828', '保留／新建的列'),
        *rows,
        '',
        '「交換特殊」的新首碼尾 1，+1824 變 1，基底列仍是 d12。「空列」從同一舊值重建，沒有普通碼清掉 2。重建含重號的例子送出三對卻只留下兩個物品 stem，下一次同樣三對又因數量不同重建。這些是欄位分歧的條件，不保證線上會形成該輸入。',
        '',
        '### 不同入口不可互套',
        '',
        '- `90D0A0` L691747–691774 直接設欄清列，開關開時問 `90D350` 找第一個特殊尾數（找不到回 0），最後走 `906AE0`；count=0 或大於 10 的文字記錄後仍列舉，不能據此定十件上限。',
        '- `A11CB0` L816869–816994 另查 +1828 或另算組號，組基底時直接用 `90D350` 和 1…7 的範圍。這段不等同 `90CC30`；清單非空且含特殊碼也不保證 `d` 的檔案存在。',
        '- `90C710` L691536–691601 先留舊列的非零 code 和 +16，清 +1828，另可送 `c{face}_{參數}`。`90C95D` 檢查失敗再送普通 c；`90CC30` 的 d 並未見這個補送。只在不同函式看到的備援，不能通用。',
    ]
    publish('costumes.md', out, check)
