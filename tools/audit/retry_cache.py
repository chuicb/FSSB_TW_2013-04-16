"""Bound the lifetime of the retry fields. Compare a new C with 4E306C, not with a second constructor."""

import re
from collections import Counter
from itertools import product
from typing import NamedTuple

from block_retry import Ready, store, take
from client import instructions, require, row, table
from creation_ui import csv, witnesses
from jumper_ball import DT
from jumper_pool import lookup
from jumper_route import follow
from opening_probe import census
from passing_probe import hx, indexed
from retry_clock import lengths, schedule, timeline
from retry_probe import document
from retry_select import offer
from step_spatial import fmt

TABLES = {
    'retry-memory': 'fn pc line C action op operand',
    'retry-access': 'layer phase found fn arm readVA phaseVA findVA storeVA old2024 oldKey new2024 newKey',
    'retry-carry': 'case end2024 end2036 end2048 end2052 end2056 after306C positionIn takenKey selected T remainder',
    'retry-span': 'list no first oldToken oldSector oldIndex window start stop tested inside release dueOld copiedNew actualKey due exit b2 request end2024 remainder',
}

# Only the stated routines, explicit register+displacement and additions of a vector base.
SITES = {
    0x579A00: {0x57A343: 278055, 0x57A35F: 278056, 0x57A37C: 278059, 0x57A38C: 278060, 0x57A39C: 278061},
    0x4E2E80: {0x4E306C: 207396},
    0x50CE50: {
        0x50CE5A: 224289,
        0x50CE67: 224290,
        0x50CE73: 224291,
        0x50CE7C: 224292,
        0x50CE99: 224295,
        0x50CEA5: 224296,
        0x50CEB1: 224297,
    },
    0x4F4300: {
        0x4F4381: 214551,
        0x4F4392: 214554,
        0x4F4920: 214693,
        0x4F4A0E: 214709,
        0x4F4A2C: 214710,
        0x4F4A4A: 214711,
        0x4F4A8C: 214715,
        0x4F4A9C: 214716,
        0x4F4AAC: 214717,
    },
    0x4E6960: {0x4E6A74: 208926},
    0x4E4270: {0x4E4392: 208046, 0x4E43A3: 208048},
}


def fields(code):
    for pc, op, arg in code:
        m = re.search(r'\[e(?:[abcd]x|si|di) \+ (0x[0-9a-f]+)\]', arg)
        if op == 'add':
            m = re.fullmatch(r'e(?:[abcd]x|si|di), (0x[0-9a-f]+)', arg)
        if not m or not 2024 <= int(m[1], 16) < 2060:
            continue
        if op == 'add':
            kind = '向量基址'
        else:
            require(op in ('mov', 'movzx'), 'expected a direct move')
            kind = '寫' if m.start() < arg.index(',') else '讀'
        yield pc, int(m[1], 16), kind, op, arg


def unmark(q):
    """4E306C, not 4F4A8C. This operation alone has not consumed the position or three integers."""
    return q._replace(marked=False)


class Window(NamedTuple):
    name: str
    start: int | None
    stop: int | None
    count: int
    early: bool
    key: tuple
    due: int
    reason: str
    points: int | None
    request: int | None
    saved: Ready


def windows(book, tag, piece, no, first, old, new, last=26):
    """Check every single write on steps 3..last before C. Summarize contiguous runs, including no write."""
    s = schedule(piece, no, first)
    q = unmark(old)
    a = lookup(book, q.sector, q.token, q.index)
    require(a is not None, 'known old entry')
    due = s.release + lengths(a, DT)[0] - 1
    require(3 <= s.guard.inside < s.release < due < last, 'nonempty windows')
    bands = (
        ('先取', 3, s.guard.inside),
        ('已取', s.guard.inside + 1, s.release),
        ('先退', s.release + 1, due),
        ('已判', due + 1, last),
        ('未寫', None, None),
    )
    for name, lo, hi in bands:
        trials = range(lo, hi + 1) if lo is not None else (None,)
        answers = set()
        for j in trials:
            x = timeline(book, tag, piece, new, j, old=q, no=no, first=first, last=last)
            d = x.expiry.decision
            early = name == '先取'
            end = x.frames[-1].saved
            expected = store(q, new) if early else q
            require(x.copied == expected, 'snapshot at BlockIn')
            require(x.expiry.step == due or early, 'late writes cannot change expiry')
            require(
                (d.site is None) == (name == '先退') and (d.request is None) == (name == '先退'), 'predicate'
            )
            after = take(expected)[1]
            if j is not None and not early:
                after = store(after, new)
            require(end == (after if name == '已判' else unmark(after)), 'remaining marker and data')
            answers.add(
                Window(
                    name,
                    lo,
                    hi,
                    len(trials),
                    early,
                    x.copied.key,
                    x.expiry.step,
                    d.reason,
                    d.points,
                    d.request,
                    end,
                )
            )
        require(len(answers) == 1, 'uniform decision and residue within a window')
        (w,) = answers
        yield s, due, w


def access(c, incoming, record):
    # The jump tables have different sizes and remaps. 1242 is the final in-range index for these switches.
    for layer, tbl, idx, head, rd, phase, hit, call, stop in (
        ('Game', 0xA27B78, 0xA27C38, 0xA275E0, 0xA2761B, 0xA2762D, 0xA27650, 0xA276A3, 0xA27B5D),
        ('GamePractice', 0x98BF6C, 0x98C01C, 0x98BCF3, 0x98BD2E, 0x98BD40, 0x98BD63, 0x98BDB6, 0x98BF58),
        ('GamePlayGround', 0x97BF54, 0x97C00C, 0x97BBBA, 0x97BBF5, 0x97BC07, 0x97BC2A, 0x97BC7D, 0x97BF43),
    ):
        fn = c.fn_at(head)
        require(indexed(c, tbl, 1242 - 1001, idx) == head, '1242 dispatch')
        for state, found in product((1, 2, 4), range(2)):
            jumps = set()
            if state == 1:
                jumps.add(phase)
                if found:
                    jumps.add(hit)
            path = tuple(follow(c.asm(fn), head, stop, jumps))
            calls = {int(v, 0): pc for pc, op, v, _ in path if op == 'call'}
            old = Ready()
            q = store(old, incoming, state, found)
            ask = calls.get(0x57B2B0)
            write = calls.get(0x50CE50)
            require(
                calls[0xA1F390] == rd and bool(ask) == (state == 1) and write == (call if q.marked else None),
                'read and store',
            )
            record(
                'retry-access',
                layer,
                state,
                found,
                hx(fn),
                hx(head),
                hx(rd),
                hx(phase),
                hx(ask),
                hx(write),
                int(old.marked),
                csv(old.key),
                int(q.marked),
                csv(q.key),
            )


def verify(c, record):
    census(
        c,
        {
            0x579810: (0x57944E, 0x57AB6F, 0x9688DF, 0xAB6D20),
            0x579A00: (0x57998A, 0x57AA6B),
            0x50CE50: (0x97BC7D, 0x98BDB6, 0xA276A3),
            0xA1F390: (0x97BBF5, 0x98BD2E, 0xA2761B),
        },
    )
    instructions(
        c,
        {
            0x579424: 'cmp dword ptr [ebp + 0x10], 0',
            0x57942A: 'push 0x9b8',
            0x57942F: 'call 0xfe0cd6',
            0x579445: 'je 0x57945b',
            0x57944E: 'call 0x579810',
            0x57947B: 'mov dword ptr [ecx + 0x28], edx',
            0x579484: 'mov dword ptr [ecx + 0x568], 1',
            0x579856: 'mov dword ptr [eax], 0x1082624',
            0x579984: 'mov ecx, dword ptr [ebp - 0xd8]',
            0x57998A: 'call 0x579a00',
            0x579998: 'mov dword ptr [edx + 0x4e8], eax',
            0x57A343: 'mov byte ptr [ecx + 0x7e8], 0',
            0x57A34A: 'fldz',
            0x57A34C: 'fstp dword ptr [ebp - 0x7c]',
            0x57A34F: 'fldz',
            0x57A351: 'fstp dword ptr [ebp - 0x78]',
            0x57A354: 'fldz',
            0x57A356: 'fstp dword ptr [ebp - 0x74]',
            0x57A359: 'mov edx, dword ptr [ebp - 0xb8]',
            0x57A35F: 'add edx, 0x7f4',
            0x57A365: 'mov eax, dword ptr [ebp - 0x7c]',
            0x57A368: 'mov dword ptr [edx], eax',
            0x57A36A: 'mov ecx, dword ptr [ebp - 0x78]',
            0x57A36D: 'mov dword ptr [edx + 4], ecx',
            0x57A370: 'mov eax, dword ptr [ebp - 0x74]',
            0x57A373: 'mov dword ptr [edx + 8], eax',
            0x57A376: 'mov ecx, dword ptr [ebp - 0xb8]',
            0x57A37C: 'mov dword ptr [ecx + 0x800], 0',
            0x57A386: 'mov edx, dword ptr [ebp - 0xb8]',
            0x57A38C: 'mov dword ptr [edx + 0x804], 0',
            0x57A396: 'mov eax, dword ptr [ebp - 0xb8]',
            0x57A39C: 'mov dword ptr [eax + 0x808], 0',
            0x57AA5B: 'mov dword ptr [eax], 0x1082624',
            0x57AA6B: 'call 0x579a00',
            0x4E2EFE: 'mov dword ptr [ecx + 0x5f4], edx',
            0x4E2F0D: 'mov byte ptr [eax + 0x5f8], cl',
            0x4E2F1D: 'call 0x5813c0',
            0x4E2F27: 'jne 0x4e2f7d',
            0x4E306C: 'mov byte ptr [eax + 0x7e8], 0',
            0x50CE5A: 'mov byte ptr [eax + 0x7e8], 1',
            0x50CE61: 'mov ecx, dword ptr [ebp - 4]',
            0x50CE64: 'mov edx, dword ptr [ebp + 8]',
            0x50CE67: 'mov dword ptr [ecx + 0x7ec], edx',
            0x50CE6D: 'mov eax, dword ptr [ebp - 4]',
            0x50CE70: 'mov cl, byte ptr [ebp + 0xc]',
            0x50CE73: 'mov byte ptr [eax + 0x7f0], cl',
            0x50CE79: 'mov edx, dword ptr [ebp - 4]',
            0x50CE7C: 'add edx, 0x7f4',
            0x50CE82: 'mov eax, dword ptr [ebp + 0x10]',
            0x50CE85: 'mov dword ptr [edx], eax',
            0x50CE87: 'mov ecx, dword ptr [ebp + 0x14]',
            0x50CE8A: 'mov dword ptr [edx + 4], ecx',
            0x50CE8D: 'mov eax, dword ptr [ebp + 0x18]',
            0x50CE90: 'mov dword ptr [edx + 8], eax',
            0x50CE93: 'mov ecx, dword ptr [ebp - 4]',
            0x50CE96: 'mov edx, dword ptr [ebp + 0x1c]',
            0x50CE99: 'mov dword ptr [ecx + 0x800], edx',
            0x50CE9F: 'mov eax, dword ptr [ebp - 4]',
            0x50CEA2: 'mov ecx, dword ptr [ebp + 0x20]',
            0x50CEA5: 'mov dword ptr [eax + 0x804], ecx',
            0x50CEAB: 'mov edx, dword ptr [ebp - 4]',
            0x50CEAE: 'mov eax, dword ptr [ebp + 0x24]',
            0x50CEB1: 'mov dword ptr [edx + 0x808], eax',
            0x4F436C: 'cmp dword ptr [ecx + 0x6d0], 7',
            0x4F4373: 'je 0x4f4399',
            0x4F4381: 'movzx ecx, byte ptr [eax + 0x7e8]',
            0x4F4392: 'mov byte ptr [eax + 0x7e8], 0',
            0x4F4920: 'add edx, 0x7f4',
            0x4F4926: 'mov eax, dword ptr [ebp - 0xc]',
            0x4F4929: 'mov ecx, dword ptr [eax + 0x28]',
            0x4F492C: 'add ecx, 0x4bc',
            0x4F4932: 'mov eax, dword ptr [edx]',
            0x4F4934: 'mov dword ptr [ecx], eax',
            0x4F4936: 'mov eax, dword ptr [edx + 4]',
            0x4F4939: 'mov dword ptr [ecx + 4], eax',
            0x4F493C: 'mov edx, dword ptr [edx + 8]',
            0x4F493F: 'mov dword ptr [ecx + 8], edx',
            0x4F4A0E: 'mov ecx, dword ptr [edx + 0x800]',
            0x4F4A14: 'mov dword ptr [eax + 0x550], ecx',
            0x4F4A2C: 'mov edx, dword ptr [eax + 0x804]',
            0x4F4A32: 'mov dword ptr [ecx + 0x554], edx',
            0x4F4A4A: 'mov eax, dword ptr [ecx + 0x808]',
            0x4F4A50: 'mov dword ptr [edx + 0x558], eax',
            0x4F4A8C: 'mov dword ptr [edx + 0x800], 0',
            0x4F4A9C: 'mov dword ptr [ecx + 0x804], 0',
            0x4F4AAC: 'mov dword ptr [eax + 0x808], 0',
            0x4E6A74: 'mov byte ptr [eax + 0x7e8], 0',
            0x4E4392: 'movzx edx, byte ptr [ecx + 0x7e8]',
            0x4E43A3: 'mov byte ptr [eax + 0x7e8], 0',
            0x4E43C2: 'jmp 0x4e64b4',
        },
    )
    instructions(
        c,
        {
            0x979F22: 'sub edx, 0x3e9',
            0x979F2E: 'cmp dword ptr [ebp - 0x7a8], 0xf1',
            0x979F38: 'ja 0x97bf43',
            0x979F44: 'movzx ecx, byte ptr [eax + 0x97c00c]',
            0x979F4B: 'jmp dword ptr [ecx*4 + 0x97bf54]',
            0x97BC00: 'cmp dword ptr [edx + 0x80], 1',
            0x97BC07: 'je 0x97bc0e',
            0x97BC18: 'call 0x57b2b0',
            0x97BC23: 'cmp dword ptr [ebp - 0xb0], 0',
            0x97BC2A: 'jne 0x97bc31',
            0x989E22: 'sub edx, 0x3e9',
            0x989E2E: 'cmp dword ptr [ebp - 0x7a4], 0xf1',
            0x989E38: 'ja 0x98bf58',
            0x989E44: 'movzx ecx, byte ptr [eax + 0x98c01c]',
            0x989E4B: 'jmp dword ptr [ecx*4 + 0x98bf6c]',
            0x98BD39: 'cmp dword ptr [edx + 0x80], 1',
            0x98BD40: 'je 0x98bd47',
            0x98BD51: 'call 0x57b2b0',
            0x98BD5C: 'cmp dword ptr [ebp - 0xac], 0',
            0x98BD63: 'jne 0x98bd6a',
            0xA254D4: 'sub ecx, 0x3e9',
            0xA254E0: 'cmp dword ptr [ebp - 0x64b4], 0xf1',
            0xA254EA: 'ja 0xa27b5d',
            0xA254F6: 'movzx eax, byte ptr [edx + 0xa27c38]',
            0xA254FD: 'jmp dword ptr [eax*4 + 0xa27b78]',
            0xA27626: 'cmp dword ptr [eax + 0x80], 1',
            0xA2762D: 'je 0xa27634',
            0xA2763E: 'call 0x57b2b0',
            0xA27649: 'cmp dword ptr [ebp - 0x60dc], 0',
            0xA27650: 'jne 0xa27657',
        },
    )
    witnesses(
        c,
        {
            277789: 'v22 = (char *)operator new(0x9B8u);',
            277792: 'v13 = CLogicCharacter::possible_ctor_or_dtor(v22, (int)v24);',
            277796: 'v24[10] = v13;',
            277797: '*(_DWORD *)(v24[10] + 1384) = 1;',
            277849: "*(_DWORD *)v6 = &CLogicCharacter::`vftable';",
            277873: 'sub_579A00((int)v6);',
            277874: '*((_DWORD *)v6 + 314) = a2;',
            278055: '*(_BYTE *)(this + 2024) = 0;',
            278056: '*(float *)(this + 2036) = 0.0;',
            278057: '*(float *)(this + 2040) = 0.0;',
            278058: '*(float *)(this + 2044) = 0.0;',
            278059: '*(_DWORD *)(this + 2048) = 0;',
            278060: '*(_DWORD *)(this + 2052) = 0;',
            278061: '*(_DWORD *)(this + 2056) = 0;',
            278448: 'sub_579A00((int)this);',
            207396: '*(_BYTE *)(this + 2024) = 0;',
            208046: 'if ( *((_BYTE *)v61 + 2024) != 0 )',
            208048: '*((_BYTE *)v61 + 2024) = 0;',
            208926: '*(_BYTE *)(this + 2024) = 0;',
            214551: 'if ( *(_BYTE *)(v1 + 2024) != 0 )',
            214554: '*(_BYTE *)(v1 + 2024) = 0;',
            214693: 'v5 = (_DWORD *)(*(_DWORD *)(v18 + 40) + 2036);',
            214695: '*v6 = *v5;',
            214697: 'v6[2] = v5[2];',
            214709: ') + 1488) + 1360) = *(_DWORD *)(*(_DWORD *)(v18 + 40) + 2048);',
            214710: ') + 1488) + 1364) = *(_DWORD *)(*(_DWORD *)(v18 + 40) + 2052);',
            214711: ') + 1488) + 1368) = *(_DWORD *)(*(_DWORD *)(v18 + 40) + 2056);',
            214715: '*(_DWORD *)(*(_DWORD *)(v18 + 40) + 2048) = 0;',
            214716: '*(_DWORD *)(*(_DWORD *)(v18 + 40) + 2052) = 0;',
            214717: '*(_DWORD *)(*(_DWORD *)(v18 + 40) + 2056) = 0;',
            224289: '*(_BYTE *)(this + 2024) = 1;',
            224290: '*(_DWORD *)(this + 2028) = a2;',
            224291: '*(_BYTE *)(this + 2032) = a3;',
            224292: '*(_DWORD *)(this + 2036) = a4;',
            224293: '*(_DWORD *)(this + 2040) = a5;',
            224294: '*(_DWORD *)(this + 2044) = a6;',
            224295: '*(_DWORD *)(this + 2048) = a7;',
            224296: '*(_DWORD *)(this + 2052) = a8;',
            224297: '*(_DWORD *)(this + 2056) = a9;',
            744989: 'case 0x4DAu:',
            744991: 'if ( *(_DWORD *)(this + 128) == 1 )',
            744995: '6, v27[0], v25[0], v25[1], v25[2], *(int *)&v27[1], v24, v28);',
            751429: 'case 0x4DAu:',
            751431: 'if ( *(_DWORD *)(this + 128) == 1 )',
            751435: '6, v17[0], v15[0], v15[1], v15[2], *(int *)&v17[1], v14, v18);',
            825759: 'case 241:',
            825761: 'if ( v33[32] == 1 )',
            825765: '7, v58[0], v56[0], v56[1], v56[2], *(int *)&v58[1], v55, v59);',
        },
    )
    for fn, expected in SITES.items():
        hits = list(fields(c.asm(fn)))
        require([p for p, *_ in hits] == list(expected), 'explicit retry fields')
        for p, offset, kind, op, arg in hits:
            require(f'+ {offset})' in c.lines[expected[p]], 'C field and instruction')
            record('retry-memory', hx(fn), hx(p), expected[p], offset, kind, op, arg)
    for local in (False, True):
        path = tuple(follow(c.asm(0x4E2E80), 0x4E2EFE, 0x4E3073, {0x4E2F27} if local else set()))
        require(path[-1][0] == 0x4E306C, 'both clear the marker')


def report(c, data, pieces, book, record, check):
    verify(c, record)
    access(c, data['先備中'].new, record)
    carried = table('來源例', '末標', '位置', '末三值', '普通出手清標後', '若逕取，解', 'T')
    for name, x in data.items():
        end = x.frames[-1].saved
        q = unmark(end)
        key, left = take(q)
        item = lookup(book, q.sector, q.token, q.index)
        require(item is not None, 'defined isolated reuse')
        record(
            'retry-carry',
            name,
            int(end.marked),
            fmt(end.position),
            *end.key,
            int(q.marked),
            fmt(q.position),
            csv(key),
            item.tag,
            item.duration,
            csv(left.key),
        )
        if name in ('先備中', '換段後', '離手後', '到期後', '未給', '殘中'):
            carried.append(
                row(
                    name,
                    int(end.marked),
                    fmt(end.position),
                    csv(end.key),
                    int(q.marked),
                    item.tag,
                    item.duration,
                )
            )
    stops = table('原值', '區', '序', '2 離手', '未改解的到期', '先退的寫入步', '步數')
    periods = Counter()
    decisions = Counter()
    for tag, no, first in product('MF', (10, 13), (2, 7)):
        p = pieces[tag]
        new = offer(p, book)
        initial = [Ready()] + [offer(p, book, raw, i) for raw, i in product((0, 32767), range(5))]
        for old in initial:
            for s, due, w in windows(book, tag, p, no, first, old, new):
                periods[w.name] += w.count
                decisions[w.reason] += w.count
                record(
                    'retry-span',
                    tag,
                    no,
                    first,
                    *old.key,
                    w.name,
                    w.start,
                    w.stop,
                    w.count,
                    s.guard.inside,
                    s.release,
                    due,
                    int(w.early),
                    csv(w.key),
                    w.due,
                    w.reason,
                    w.points,
                    w.request,
                    int(w.saved.marked),
                    csv(w.saved.key),
                )
                if tag == 'M' and no == 10 and first == 2 and w.name == '先退':
                    stops.append(
                        row(
                            *old.key,
                            s.release,
                            due,
                            str(w.start) if w.count == 1 else f'{w.start}…{w.stop}',
                            w.count,
                        )
                    )
    count = periods.total()
    require(count == decisions.total() == 2 * 2 * 2 * 11 * 25, 'all 24 arrival steps and no arrival')
    require(periods['先退'] == decisions['2024'], 'return exactly within the last marked window')
    document(
        'cache',
        '三個零從哪裡來？清標記之後還能讀什麼？',
        [
            [
                '## 新建和再次出手是兩回事',
                '',
                '* [新建](opening-roster.md)：`57942A` 配置 0x9B8 B 的分支，`57944E → 579810` 寫 C 的虛表；`57998A → 579A00` 在 `57A343` 清 +2024，三個 fldz 經 `57A35F` 指到 +2036 寫位置，`57A37C/8C/9C` 清 +2048/2052/2056（C L278055–278061）。**位置、值、區、序全零有初始化依據**。不把另一處 `57AA6B` 當每次出手重設。',
                '* [普通出手](jumper-route.md)：`4E2E80` 在 `4E2EFE/2F0D` 寫的是預定 +1524/28。本機與否都到 `4E306C`，這一下只清 +2024。`retry-memory` 只查六個指定函式中，以 EAX…EDX、ESI、EDI 加 2024…2059 的明示位移與向量基址，未排除別名、整塊覆寫或中途改物件。',
                '* `retry-access`：三個層已進對應分派時，1242−1001=241，恰為上界。都讀 `A1F390`，層 +128=1 才問 `57B2B0`，人仍在才直接 `50CE50`。found 在未查時只是另給條件。+2028、2032 另寫 11、143，`4F4300` 的改段不靠重讀這兩格。沒由相同讀法推定三層玩法相同。',
            ],
            [
                '## 只比留下的欄，不把兩回合接成一場',
                '',
                '從[逐步例](retry-clock.md)第 26 步末抽出位置、標記與三值。**另給**只做普通出手的清標操作，再給值 7 的 `BlockIn`，中間沒有新寫入。只看會取到哪一條解。',
                *carried,
                '',
                '上例「先備中」的三值已被取走，位置卻沒清。因此「取三個零」仍不能反推位置在原點。若晚備，則即使從未用那三個值出手，離手或到期的清標也不會抹去它們。`retry-carry` 不代表中途一定沒有新寫入、球還屬於 2 或下一次一定會走到這裡。',
            ],
            [
                '## 寫在哪幾步會先退',
                '',
                f'固定新提案為 10000,3,0。兩份清單、兩個防守號、兩種角色順序、11 種舊值，分別試步 3…26 的任一步在兩人前寫入，另試不寫，共 {count:,} 次。每次試算至 26，每個時段都核對實取值、到期、判斷及餘值一致才合併成一行。下表取 M、10、2 先；「先退」指到期後在標記檢查處直接返回，沒報分也沒排掉球。',
                *stops,
                '',
                '令 I 為換段步、R 為離手步、E 為沿用舊解的到期步。`retry-span`：「先取」到 I 含，新解另算到期；「已取」I 後到 R 含，新值來不及取、標記趕上清除；「先退」R 後到 E 含，`4E43C2` 退；「已判」E 後，末標仍為 1；「未寫」另列。按**實際寫入**分組，未給通訊時序。',
                '',
                f'加總 `tested`，五組依序為 {"、".join(map(str, periods.values()))} 次；其中 {decisions["2024"]} 次先退。其餘 {decisions["相等"]} 次相等、{decisions["不等"]} 次不等。即使新舊三值完全相同，仍按寫入與取走的先後分組。這是指定測例數，不是比賽機率。',
            ],
        ],
        check,
    )
