"""Join pass event reads to 5137E0 by reaching definitions, not by occurrence number in the C listing."""

import re
from collections import Counter, defaultdict
from dataclasses import dataclass

from client import instructions, require, row, table
from creation_ui import csv, witnesses
from passing_flight import FRAMES, local
from passing_probe import document, hx, indexed
from passing_ranges import FAR, LONG, MIDDLE, SHORT

TABLES = {
    'passing-switches': 'caller jumpVA tableVA index destVA',
    'passing-pairs': 'caller ordinal launch outCall out inCall in reversed motion status zeroKind delayVA sumVA',
    'passing-defs': 'caller useVA slot setVA source',
    'passing-launches': 'caller eventCalls outgoing incoming shared launches reversed field reset different',
}
EXPECTED = {SHORT: (2, 32, 32), MIDDLE: (9, 12, 12), LONG: (2, 14, 21), FAR: (3, 18, 25)}


@dataclass(frozen=True)
class Pair:
    fn: int
    pc: int
    out: int
    take: int
    read: str
    catch: str
    motion: str
    field: bool
    reset: int | None
    delay: int | None
    total: int
    sources: tuple[frozenset, frozenset, frozenset]


class Flow:
    """Bounded, single-return functions. Include both arms, even if values later rule one out."""

    def __init__(self, c, fn, record, *, frames=FRAMES, expected=EXPECTED):
        raw = c.asm(fn)
        self.fn = fn
        self.sources = {}
        self.frame = frames[fn]
        self.code = raw[: next(i for i, (_, op, _) in enumerate(raw) if op == 'ret') + 1]
        self.by_pc = {pc: i for i, (pc, _, _) in enumerate(self.code)}
        self.before = defaultdict(list)
        tables = 0
        for i, (pc, op, arg) in enumerate(self.code):
            if op not in ('jmp', 'ret'):
                self.before[i + 1].append(i)
            if not op.startswith('j'):
                continue
            if arg.startswith('0x'):
                self.before[self.by_pc[int(arg, 0)]].append(i)
                continue
            m = re.fullmatch(r'dword ptr \[e.x\*4 \+ (0x[0-9a-f]+)\]', arg)
            require(
                op == 'jmp'
                and m
                and self.code[i - 2][1] == 'ja'
                and self.code[i - 3][1] == 'cmp'
                and self.code[i - 3][2].endswith(', 3'),
                hx(pc),
            )
            tables += 1
            base = int(m[1], 0)
            for j in range(4):
                dest = indexed(c, base, j)
                record('passing-switches', hx(fn), hx(pc), hx(base), j, hx(dest))
                self.before[self.by_pc[dest]].append(i)
        require(
            tables == expected[fn][0] and all(p < i for i, parents in self.before.items() for p in parents),
            hx(fn),
        )

    def last(self, i, predicate):
        """First matching instruction on *each* reverse path. Return -1 for function entry."""
        result = set()
        seen = set()
        todo = [i]
        while todo:
            k = todo.pop()
            if k in seen:
                continue
            seen.add(k)
            if not k:
                result.add(-1)
            for prev in self.before[k]:
                if predicate(*self.code[prev]):
                    result.add(prev)
                else:
                    todo.append(prev)
        return sorted(result)

    def number(self, i, group, record):
        pc = self.code[i][0]
        require(
            self.code[i - 1][1:] == ('mov', f'ecx, {local(self.frame.this)}')
            and self.code[i - 2][1:] == ('push', str(group)),
            hx(pc),
        )
        _, op, arg = self.code[i - 3]
        require(op == 'push', hx(pc))
        if arg[0].isdigit():
            self.sources[pc] = frozenset({int(arg, 0)})
            return str(int(arg, 0))
        _, load, src = self.code[i - 4]
        m = re.fullmatch(arg + r', (byte ptr \[ebp - (0x[0-9a-f]+)\])', src)
        require(load == 'movzx' and m, hx(pc))
        name = 'b' + hx(int(m[2], 0))
        sources = set()
        for j in self.last(i - 4, lambda _pc, op, z: op == 'mov' and z.startswith(m[1] + ', ')):
            store, v = ('', '入口') if j < 0 else (hx(self.code[j][0]), self.code[j][2].split(', ')[1])
            value = int(v, 0) if v[0].isdigit() else v
            sources.add(value)
            record('passing-defs', hx(self.fn), hx(pc), name, store, value)
        self.sources[pc] = frozenset(sources)
        return name

    def query(self, i, group, events):
        off = self.frame.out if group == 9 else self.frame.take
        matches = self.last(i, lambda _p, op, arg: op == 'fstp' and arg == local(off))
        require(len(matches) == 1 and matches[0] > 0, hx(self.code[i][0]))
        k = matches[0] - 1
        pc, op, z = self.code[k]
        require((op, z) == ('call', '0x534cf0'), hx(pc))
        site = events[pc][0]
        require(
            site.fn == self.fn
            and site.group == group
            and site.event == ('PassOut' if group == 9 else 'PassIn'),
            hx(pc),
        )
        return pc, events[pc][1]

    def launch(self, i, queries, record):
        code = self.code
        frame = self.frame
        pc = code[i][0]
        motion = self.number(i, 9, record)
        j = i - (4 if motion[0] == 'b' else 3)
        require(
            code[j - 1][1] == 'push' and code[j - 2][1:] == ('mov', f'{code[j - 1][2]}, {local(frame.key)}'),
            hx(pc),
        )
        flag = code[j - 4][2]
        field = flag.endswith('+ 0x690]')
        require(
            code[j - 3][1:] == ('push', flag[:3])
            and code[j - 4][1] == 'mov'
            and (field or flag.endswith(local(frame.status))),
            hx(pc),
        )
        k = j - 32 - int(field)
        require(
            code[k - 1][1:] == ('mov', f'{code[k][2]}, dword ptr [ebp + 0xc]') and code[k][1] == 'push', hx(pc)
        )
        zero = self.last(k - 1, lambda _p, op, z: op == 'mov' and z.startswith('dword ptr [ebp + 0xc], '))
        require(len(zero) == 1 and (zero[0] == -1 or code[zero[0]][2].endswith(', 0')), hx(pc))
        reset = code[zero[0]][0] if zero[0] != -1 else None
        require(code[k + 19][1] == 'add' and code[k + 19][2].endswith(', 0x4bc'), hx(pc))
        for off in (1, 20):
            require(code[k + off][1:] == ('sub', 'esp, 0xc'), hx(pc))
        require(all(code[k + off][1:] == ('fstp', 'dword ptr [esp]') for off in (11, 14, 17)), hx(pc))
        delay = code[k + 16][1] == 'fld'
        for off, d in ((10, frame.flight), (13, frame.combined), (16, frame.delay if delay else None)):
            require(code[k + off][1:] == (('fld', local(d)) if d is not None else ('fldz', '')), hx(pc))
        require([op for _, op, _ in code[k - 7 : k - 1]] == ['fldz', 'fstp'] * 3, hx(pc))
        formula = [('fld', local(frame.flight))]
        if delay:
            formula.append(('fadd', local(frame.delay)))
        formula.extend(
            [('fadd', local(frame.out)), ('fsub', local(frame.take)), ('fstp', local(frame.combined))]
        )
        start = k - 7 - len(formula)
        require([t[1:] for t in code[start : k - 7]] == formula, hx(pc))
        out, take = [self.query(start, g, queries) for g in (9, 7)]
        return Pair(
            self.fn,
            pc,
            out[0],
            take[0],
            out[1],
            take[1],
            motion,
            field,
            reset,
            code[k + 16][0] if delay else None,
            code[k - 8][0],
            (self.sources[out[0]], self.sources[take[0]], self.sources[pc]),
        )


def inspect(c, events, record, *, frames=FRAMES, expected=EXPECTED):
    pairs = {}
    for fn, (_, outs, total) in expected.items():
        flow = Flow(c, fn, record, frames=frames, expected=expected)
        queries = {}
        for e in events:
            if e.fn != fn:
                continue
            name = flow.number(flow.by_pc[e.va], e.group, record)
            require((name[0] == 'b' and e.number is None) or name == str(e.number), hx(e.va))
            queries[e.va] = (e, name)
        group = []
        for i, (va, op, arg) in enumerate(flow.code):
            if (op, arg) != ('call', '0x5137e0'):
                continue
            pair = flow.launch(i, queries, record)
            require(pair.motion == pair.read or (pair.motion.isdigit() and pair.read.isdigit()), hx(va))
            group.append(pair)
            pairs[va] = pair
            record(
                'passing-pairs',
                hx(fn),
                len(group),
                hx(va),
                hx(pair.out),
                pair.read,
                hx(pair.take),
                pair.catch,
                int(pair.out > pair.take),
                pair.motion,
                'C+1680' if pair.field else 'N',
                hx(pair.reset),
                hx(pair.delay),
                hx(pair.total),
            )
        require(
            len(group) == total
            and len({p.take for p in group}) == total
            and len({p.out for p in group}) == outs
            and queries.keys() == {v for p in group for v in (p.out, p.take)},
            hx(fn),
        )
    return pairs


def report(c, events, record, check):
    instructions(
        c,
        {
            0x4A7511: 'fadd qword ptr [0x107e570]',
            0x4A7517: 'fstp dword ptr [ebp - 0x10]',
            0x4A7523: 'fsub dword ptr [ebp - 0x14]',
            0x4A85B8: 'mov ecx, dword ptr [ebp - 0x3c]',
            0x4A85BC: 'mov edx, dword ptr [ebp - 0x2c]',
            0x4A85C0: 'push 0x33',
            0x4A85C2: 'push 9',
            0x4A85CA: 'call 0x5137e0',
            0x4AA614: 'mov dword ptr [ebp + 0xc], 0',
            0x4AA79E: 'mov dword ptr [ebp + 0xc], 0',
            0x4AAB21: 'mov dword ptr [ebp + 0xc], 0',
            0x4AAD5B: 'mov dword ptr [ebp + 0xc], 0',
            0x4AB6A3: 'mov dword ptr [ebp + 0xc], 0',
            0x4ACE96: 'mov dword ptr [ebp + 0xc], 0',
            0x4AD605: 'mov dword ptr [ebp + 0xc], 0',
            0x4ADB96: 'mov dword ptr [ebp + 0xc], 0',
            0x4AA657: 'call 0x534cf0',
            0x4AA738: 'push 0x42',
            0x4AA742: 'call 0x5137e0',
            0x4ACE87: 'call 0x534cf0',
            0x4ACF90: 'mov ecx, dword ptr [eax + 0x690]',
            0x4ACF9B: 'push 0x27',
            0x4ACFA5: 'call 0x5137e0',
        },
    )
    witnesses(
        c,
        {
            179843: 'v180 + 0.3',
            181168: '0x41u',
            181181: '66,',
            182235: '0x29u',
            182250: '39,',
            182252: '1680',
            182262: '0);',
        },
    )
    pairs = inspect(c, events, record)
    stats = []
    for fn in FRAMES:
        group = [p for p in pairs.values() if p.fn == fn]
        counts = Counter(p.out for p in group)
        values = (
            hx(fn),
            len(group) + len(counts),
            len(counts),
            len(group),
            sum(n > 1 for n in counts.values()),
            len(group),
            sum(p.out > p.take for p in group),
            sum(p.field for p in group),
            sum(p.reset is not None for p in group),
            sum(p.read != p.motion for p in group),
        )
        record('passing-launches', *values)
        stats.append(row(*values))
    diff = Counter((p.read, p.motion) for p in pairs.values() if p.read != p.motion)
    document(
        'launch',
        '查時的號碼等於送進去的號碼嗎？',
        [
            [
                '## 先配寫點，再讀號碼',
                '',
                '對每支函式建到 `ret` 為止的反向分支圖。包含條件兩臂、直接跳躍和 16 個四格跳表。從每個 `5137E0` 前的浮點式回找寫入兩個區域槽的最後 `fstp`，各自要求只來自一個 [534CF0](timelines.md)；再核對 ECX、7/9、鍵、`PassIn/PassOut`。**不用反編譯的出現次序硬配 VA**。',
                *table('函式', '查時', 'Out', 'In', '共用 Out', '呼叫', 'In 在前', '欄', '清型', '異號'),
                *stats,
                '',
                '「共用」數的是接到多個呼叫的出手查詢點。`passing-pairs.tsv` 每列一個 `5137E0`，out / in 是兩個查詢的 No，motion 是實傳 a3。十進位數代表常數；`b46` 表讀取 `[EBP−0x46]` 的 byte，**不是 46 號**。`passing-defs.tsv` 列向前找到的直接賦值，可能含暫存器、由條件排除的候選或入口，非執行紀錄。',
            ],
            [
                '## 外層型號、動作號和鍵各走一欄',
                '',
                '- 呼叫者 `a3` 原是傳球類型，實際又從 `[EBP+0xC]` 推成末參數 **a15**，有些分支先清成 0。另有 4 處 a5 直接讀 C+1680，不用[區域 N](passing-outcomes.md)。',
                '- `5137E0` 收到的是 **a2=9、a3=動作、a4=最後的球員鍵、a5=結果值**，不是把 `7:no` 一起推入。a9 是延後量 W 或 0；a10 來源是 `T + W + Out − In`；a11 是 T。W 取區域槽也可能已清成 0。另看 `4A7511` 會改寫 T 再重算。',
                '- 取同一區域槽也核對該臂的選碼，異號則按下表列出直接常數；見[四臂選碼](passing-short.md)。',
                *table('查 9 組', '送 9 組', '點數', '呼叫 VA'),
                *(
                    row(a, b, n, csv(hx(p.pc) for p in pairs.values() if p.read == a and p.motion == b))
                    for (a, b), n in sorted(diff.items())
                ),
            ],
        ],
        check,
    )
    return pairs
