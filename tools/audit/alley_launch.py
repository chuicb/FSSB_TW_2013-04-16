"""Local constant propagation, including both arms of *unrelated* tests. Not a client interpreter."""

from collections import defaultdict
from itertools import product
from typing import NamedTuple

from alley_entry import HOOK, NORMAL, THREE
from alley_guard import draws, site
from alley_probe import PASSES, document
from client import instructions, require, row, single, table
from creation_ui import csv, witnesses
from passing_flight import Frame, local
from passing_launch import Flow
from passing_precision import value, word
from passing_probe import CHAR, hx, ins, slots
from passing_timing import LISTS, adjusted, read_time
from steal_probe import number
from step_probe import reals

TABLES = {
    'alley-branch': 'caller pc test jumpVA eq jumpTo stepTo incoming take skip',
    'alley-reads': 'caller query event group no store Cline types possible',
    'alley-launch': 'caller callVA kind N motion sumVA outCall out allIn possibleIn inNo',
    'alley-delay': 'motion sender d turn P64 T W outFrame inFrame outTime inTime U shortU readU',
}
FRAMES = {
    HOOK: Frame(0xDC, 0x2C, 0x20, 0x28, 0x1C, 0x14, 0x18, 0x10),
    NORMAL: Frame(0x1B0, 0x30, 0x24, 0x2C, 0x20, 0x18, 0x1C, 0x14),
    THREE: Frame(0xBC, None, 0x20, 0x28, 0x1C, 0x14, 0x18, 0x10),
}
KIND = {HOOK: 0x34, NORMAL: 0x5C, THREE: 0x30}
DEAD = (0x4B31DD, 0x4B32EF)
SHORT = (0x4B2E63, 0x4B2FC9, 0x4B4309, 0x4B446F, 0x4B45ED, 0x4B4753)


class State(NamedTuple):
    kind: int | None = None
    n: int | None = None
    out: int | None = None
    take: int | None = None


def propagate(code, mode, status, queries, branch):
    """Track two EBP dwords and two stored event results. No back edges or address-taken locals."""
    at = defaultdict(set)
    at[code[0][0]].add(State())
    fields = {local(mode): 'kind', local(status): 'n'}
    for i, (pc, op, arg) in enumerate(code):
        current = at[pc]
        if op == 'ret':
            break
        nxt = code[i + 1][0]
        if op.startswith('j'):
            dest = int(arg, 0)
            require(dest > pc, f'{pc:X} non-forward edge')
            last, cmp, expr = code[i - 1]
            off, _, literal = expr.partition(', ')
            yes, no = current, current if op != 'jmp' else set()
            if cmp == 'cmp' and off == local(mode):
                require(op in ('je', 'jne') and all(s.kind is not None for s in current), 'branch not resolved')
                test = int(literal, 0)
                yes = {s for s in current if (s.kind == test) == (op == 'je')}
                no = current - yes
                branch(last, test, pc, op, dest, nxt, current, yes, no)
            at[dest].update(yes)
            at[nxt].update(no)
            continue
        off, _, literal = arg.partition(', ')
        if op == 'lea':
            require(not any(k[10:] in arg for k in fields), hx(pc))
        if off in fields and op != 'cmp':
            require(op == 'mov' and literal[0].isdigit(), f'{pc:X} local write')
            current = {s._replace(**{fields[off]: int(literal, 0)}) for s in current}
        if pc in queries:
            field = 'out' if queries[pc].group == 9 else 'take'
            current = {s._replace(**{field: pc}) for s in current}
        at[nxt].update(current)
    return at


def argument(code, i, frame, mode):
    """Right-to-left: type, vector, T/U/W, sender position, N, *P, m, 9."""
    a = [x[1:] for x in code[i - 42 : i]]
    pc = hx(code[i][0])
    f = frame
    require(
        a[:5]
        == [
            ('fld', local(f.flight)),
            ('fadd', local(f.delay)),
            ('fadd', local(f.out)),
            ('fsub', local(f.take)),
            ('fstp', local(f.combined)),
        ],
        pc,
    )
    for j, v in [(-36, mode), (-7, f.status)]:
        op, reg = a[j]
        require(op == 'push' and a[j - 1] == ('mov', f'{reg}, {local(v)}'), pc)
    require(
        a[-35] == a[-16] == ('sub', 'esp, 0xc') and a[-17][0] == 'add' and a[-17][1].endswith(', 0x4bc'), pc
    )
    for j, v in [(-26, f.flight), (-23, f.combined), (-20, f.delay)]:
        require(
            a[j - 1][0] == 'push' and a[j] == ('fld', local(v)) and a[j + 1] == ('fstp', 'dword ptr [esp]'), pc
        )
    key = local(f.key) if f.key else 'dword ptr [ebp + 8]'
    reg = a[-4][1]
    ptr = a[-6][1][:3]
    require(a[-6:-3] == [('mov', f'{ptr}, {key}'), ('mov', f'{reg}, dword ptr [{ptr}]'), ('push', reg)], pc)
    return code[i - 38][0]


def types(states):
    return csv(sorted({v.kind for v in states}))


def decode(c, events, fn, record):
    flow = Flow(c, fn, record, frames=FRAMES, expected={fn: (0,)})
    f = flow.frame
    code = flow.code
    queries = {q.va: q for q in events if q.fn == fn}
    require(
        set(queries) == {p for p, op, arg in code if (op, arg) == ('call', '0x534cf0')}, 'all literal queries'
    )

    def branch(test_pc, test, pc, op, to, nxt, *states):
        record(
            'alley-branch',
            hx(fn),
            hx(test_pc),
            test,
            hx(pc),
            int(op == 'je'),
            hx(to),
            hx(nxt),
            *map(types, states),
        )

    at = propagate(code, KIND[fn], f.status, queries, branch)
    for pc, q in queries.items():
        i = flow.by_pc[pc]
        slot = {9: f.out, 7: f.take}[q.group]
        require(
            q.event == ('PassOut' if q.group == 9 else 'PassIn')
            and int(flow.number(i, q.group, record)) == q.number
            and code[i + 1][1:] == ('fstp', local(slot)),
            hx(pc),
        )
        record(
            'alley-reads',
            hx(fn),
            hx(pc),
            q.event,
            q.group,
            q.number,
            hx(code[i + 1][0]),
            csv(q.lines),
            types(at[pc]),
            int(bool(at[pc])),
        )
    for i, (pc, op, z) in enumerate(code):
        if (op, z) != ('call', '0x5137e0'):
            continue
        m = int(flow.number(i, 9, record))
        total = argument(code, i, f, KIND[fn])

        # Compare the unpruned predecessor set with constants that can actually get to this call.
        def last(n, start=i - 42):
            return [code[j - 1][0] for j in flow.last(start, lambda _p, o, a: o == 'fstp' and a == local(n))]

        (out,) = last(f.out)
        all_in = last(f.take)
        require(queries[out].number == m and all(q in queries for q in all_in), hx(pc))
        possible = at[pc]
        expect = pc not in DEAD
        require(len(possible) == int(expect), hx(pc))
        s = next(iter(possible), State())
        if expect:
            require(s.out == out and s.take in all_in and s.n == (5 if s.kind == 16 else 1), hx(pc))
        receive = queries[s.take].number if expect else None
        record(
            'alley-launch',
            hx(fn),
            hx(pc),
            s.kind,
            s.n,
            m,
            hx(total),
            hx(out),
            queries[out].number,
            csv(map(hx, all_in)),
            hx(s.take),
            receive,
        )
        yield pc, m, s, receive, all_in


def flight(d, p=50):
    return single(single(d) / single(single(p) * single(0.1) + 8.5))


class Timing(NamedTuple):
    t: float
    w: float
    out: float
    take: float
    u: float

    def read(self):
        return self._replace(t=value(word(self.t)), w=value(word(self.w)), u=value(word(self.u)))


def timing(d, raw_out, raw_in, *, p=50, w=0):
    t = flight(d, p)
    out = read_time(raw_out)
    take = read_time(raw_in)
    return Timing(t, single(w), out, take, adjusted(t, w, out, take))


def verify(c):
    slots(c, CHAR, {44: 0x47C9C0})
    instructions(
        c,
        {
            0x4A3E04: 'fld dword ptr [ebp + 8]',
            0x4A3E07: 'fmul qword ptr [0x107dda8]',
            0x4A3E0D: 'fadd qword ptr [0x107e688]',
            0x4A3E13: 'fadd dword ptr [ebp + 0xc]',
            0x4A3E16: 'fstp dword ptr [ebp - 4]',
            0x4B2986: 'call 0x53b2e0',
            0x4B298C: 'fldz',
            0x4B299D: 'fild dword ptr [eax + 0x40]',
            0x4B29A4: 'fstp qword ptr [ebp - 0xe4]',
            0x4B29AA: 'call 0x4a3e00',
            0x4B29B2: 'fdivr qword ptr [ebp - 0xe4]',
            0x4B29B8: 'fstp dword ptr [ebp - 0x14]',
            0x4B29BB: 'fldz',
            0x4B29BD: 'fstp dword ptr [ebp - 0x28]',
            0x4B3B46: 'fld dword ptr [edx + 0x428]',
            0x4B3B4C: 'fstp dword ptr [ecx + 0x42c]',
            0x4B3BA0: 'fstp dword ptr [ecx + 0x428]',
            0x4B3BB2: 'call 0x53b2e0',
            0x4B3BB8: 'fldz',
            0x4B3BC9: 'fild dword ptr [edx + 0x40]',
            0x4B3BD0: 'fstp qword ptr [ebp - 0x1b8]',
            0x4B3BD6: 'call 0x4a3e00',
            0x4B3BDE: 'fdivr qword ptr [ebp - 0x1b8]',
            0x4B3BE4: 'fstp dword ptr [ebp - 0x18]',
            0x4B3BF5: 'mov eax, dword ptr [edx + 0xb0]',
            0x4B3BFB: 'call eax',
            0x4B3C03: 'fmul dword ptr [ecx + 0x678]',
            0x4B3C09: 'fstp dword ptr [ebp - 0x2c]',
            0x4B4D90: 'fld dword ptr [ecx + 0x428]',
            0x4B4D96: 'fstp dword ptr [eax + 0x42c]',
            0x4B4DE9: 'fstp dword ptr [ecx + 0x428]',
            0x4B4DFB: 'call 0x53b2e0',
            0x4B4E01: 'fldz',
            0x4B4E12: 'fild dword ptr [edx + 0x40]',
            0x4B4E19: 'fstp qword ptr [ebp - 0xc4]',
            0x4B4E1F: 'call 0x4a3e00',
            0x4B4E27: 'fdivr qword ptr [ebp - 0xc4]',
            0x4B4E2D: 'fstp dword ptr [ebp - 0x14]',
            0x4B4E3E: 'mov eax, dword ptr [edx + 0xb0]',
            0x4B4E44: 'call eax',
            0x4B4E4C: 'fmul dword ptr [ecx + 0x678]',
            0x4B4E52: 'fstp dword ptr [ebp - 0x28]',
        },
    )
    reals(c, {0x4A3E07: single(0.1), 0x4A3E0D: 8.5})
    witnesses(
        c,
        {
            161577: '267',
            161581: 'fabs',
            184747: '0x12u',
            184812: '== 16',
            185423: '0x12u',
            185457: '5137E0',
            185472: 'v194',
            186240: '4A3E00',
            186278: '0x5Cu',
            186282: '0x2Au',
            186285: '5137E0',
        },
    )


def report(c, events, clips, record, check):
    verify(c)
    picked = {
        site(kind, a, b, wheel=wheel, area=area).pc: (kind, site(kind, a, b, wheel=wheel, area=area))
        for _, kind, wheel, a, b, area in draws()
    }
    calls = c.xrefs({0x5137E0})[0x5137E0]
    literal = {
        pc
        for pc in calls
        if ins(c, pc, -2)[1:] == ('push', '9') and ins(c, pc, -3)[1:] in {('push', hex(n)) for n in PASSES}
    }
    rows = []
    actual = {}
    all_calls = set()
    shorts = []
    for fn in FRAMES:
        for pc, m, s, receive, incoming in decode(c, events, fn, record):
            all_calls.add(pc)
            shorts.extend(q for q in incoming if q in SHORT)
            if s.kind is not None:
                mode, chosen = picked[pc]
                require((m, s.kind, receive) == (chosen.out, mode, chosen.jump), hx(pc))
                actual[m] = receive
            rows.append(
                row(
                    hx(fn),
                    hx(pc),
                    m,
                    csv(map(hx, incoming)),
                    f'{s.kind}/{s.n}' if s.kind else '—',
                    f'{hx(s.take)} → {receive}' if receive else '無',
                )
            )
    require(
        len(calls) == 172 and literal == all_calls == set(picked) | set(DEAD) and tuple(shorts) == SHORT,
        'call domain',
    )
    examples = []
    for (m, j), tag in product(sorted(actual.items()), LISTS):
        a = clips[9, m, tag].event_time('PassOut')
        b = clips[7, j, tag].event_time('PassIn')
        for d, w in product((3, 4.5, 6.75), (0,) if m in (61, 62) else (0, 0.125)):
            t = timing(d, a, b, w=w)
            record(
                'alley-delay',
                m,
                tag,
                d,
                w,
                50,
                number(t.t),
                number(t.w),
                number(a * 30),
                number(b * 30),
                number(t.out),
                number(t.take),
                number(t.u),
                f'{word(t.u):04X}',
                number(t.read().u),
            )
            if d == 4.5 and w == 0:
                examples.append(
                    row(f'9:{m}', tag, j, number(t.out), number(t.take), number(t.u), number(t.read().u))
                )
    document(
        'launch',
        '六處查短跳，為什麼一處都不留？',
        [
            [
                '## 先找前驅，再傳兩個常數',
                '',
                '限定 [4B2910、4B3310、4B4D40](alley-entry.md)。從 172 個 `5137E0` 直接呼點，按呼前倒數第二、三條為 `push 9` 和 `push 59…64 / 92` 取到 14 個。不是掃所有動態實參，也不排除[動作列重入](passing-records.md)。',
                '',
                *table('呼者', '交球 VA', '實號', '僅沿圖回查 PassIn', '型/N', '保留查點 → 7 號'),
                *rows,
                '',
                '1. 用[既有前驅圖](passing-launch.md)找最後兩處存秒，先保留所有條件邊。另從各函式首向後傳「型、N、最後兩次查詢」。只解相鄰 `cmp` 型常數與 `je/jne`；無關分支留兩側、呼叫視為正常返回，假設不改未傳址的局部值。`alley-branch` 列每處到達的型及分走的值。',
                '2. `4B2DAD / 4B3FE4` 都把 12 **覆為 13**。再比 12 時已不會等於。故 6 個 7:18 查點在 `alley-reads` 都是 0。鉤射 `4B30A1` 另比 16 卻無這個值可取，後面兩個交球點亦不保留。其餘 12 點各留一組實參，與[抽數分流](alley-guard.md)互核。**保留不是證明實戰可達。**',
                '3. 每點都驗了型來自哪一槽，接著一組向量、T/U/W、傳者位置、N、目標鍵、號與 9。a3 就是 m，不把傳者查過的 7 號也當作實參。',
            ],
            [
                '## 傳者用自己的兩段時間',
                '',
                'D 為 `53B2E0` 重找目標量到的 XZ 距離。`4A3E00(p,0)` 存 `f(.1f×p+8.5)`，T=f(D/它)。`47C9C0` 取前後角弧度差繞回後的絕對值，乘 C+1656 存 W；鉤射 W=0。`534CF0` 兩次都是以**傳者**為 this。Q 含 .1f，U=f(T+W+Q出−Q接)，沒有夾到零。',
                '',
                '給 D=4.5、p=50、W=0。讀回只展示 [1003 的短值投影](passing-precision.md)，不是第二次查段。',
                '',
                *table('實傳', '傳者', '查 7', 'Q出', 'Q接', 'U', '讀回 U'),
                *examples,
                '',
                '`9:62` 的 M 在第 27 幀傳出、F 約 26；相同的 D 也有不同的 U。三個 9:59 都會查 7:19，不會因距離短改問 18。另查[接者起播](alley-link.md)。',
            ],
        ],
        check,
    )
    return actual
