"""Two unrelated float accumulators: one in B.v23, the other inside each eligible C.v62."""

from itertools import product

from client import instructions, require, row, single, table
from creation_ui import witnesses
from opening_pairs import SIX
from opening_probe import compact
from passing_probe import CHAR, hx, slots
from passing_ranges import neighbor
from pick_award import post
from pick_probe import BALL
from steal_probe import document
from step_probe import reals

TABLES = {
    'steal-timer-writes': 'field Cline function storeVA value path',
    'steal-open': 'start dt Bstep before1328 before1343 after1328 after1343 B1320',
    'steal-count': 'flag1336 loaded groupsAt6 pass step key prior1332 alreadyLate add next1332 lateAfter',
    'steal-time-edge': 'field limit ulp sample flag1343 target late',
}
# A review set, not every write by every layer. Each has a corresponding assembly assertion in verify.
WRITES = (
    (1343, 202042, 0x4D6A90, 0, '4D6650授球'),
    (1343, 202077, 0x4D6CB4, 0, '另一路'),
    (1343, 163844, 0x480C52, 1, 'B過2'),
    (1328, 163845, 0x480C61, 0, 'B過2'),
    (1328, 163841, 0x480C2D, '+dt', 'B未開'),
    (1332, 163673, 0x4806B7, 0, 'B切1'),
    (1336, 163678, 0x4806F9, 0, 'B切1'),
    (1332, 163701, 0x480755, 0, 'B切2'),
    (1332, 163787, 0x480ACC, 0, 'B切4'),
    (1336, 207386, 0x4E2FC8, 1, '4E2E80'),
    (1336, 214698, 0x4F494E, 1, '4F4300'),
    (1332, 208911, 0x4E698B, 0, '4E6960'),
    (1336, 208912, 0x4E699A, 0, '4E6960'),
    (1332, 236218, 0x52869F, 0, '528000非6'),
    (1336, 236219, 0x5286B1, 0, '528000非6'),
    (1332, 236286, 0x528B2F, 0, '528000另一支'),
    (1336, 236288, 0x528B41, 0, '528000另一支'),
    (1332, 166073, 0x486125, '+dt', 'C後段'),
    (1332, 232151, 0x51E99A, 0, '接收3'),
    (1336, 232152, 0x51E9AC, 0, '接收3'),
    (1332, 232302, 0x51F174, 0, '接收9且值2…7'),
    (1336, 232303, 0x51F186, 0, '接收9且值2…7'),
)


def opening(start=0.0, dt=0.125, count=18):
    """After 4D6650, always state 1 and no more awards. B+1320 separately initialized to zero."""
    elapsed, flag, held = single(start), 0, 0.0
    for i in range(1, count + 1):
        old = elapsed, flag
        elapsed, flag, held = post(elapsed, dt, flag, held, 1)
        yield i, *old, elapsed, flag, held


def late(value):
    return single(value) > 3


def count(value, dt, marked, pair, loaded=True):
    """Assuming no earlier interruption. pair is the pair at 4860E9, NOT necessarily at 4D18A0."""
    add = bool(loaded and (marked or pair == (31, 6)))
    return add, single(single(value) + (single(dt) if add else 0))


def pass_through(marked, special, active, rounds=5, dt=0.125, keys=SIX, start=0):
    age = single(start)
    for lap in range(1, rounds + 1):
        for step, key in enumerate(keys, 1):
            prior = age
            add, age = count(age, dt, marked, (31, 6) if key in special else (1, 19), key in active)
            yield lap, step, key, prior, int(late(prior)), int(add), age, int(late(age))


def verify(c, record):
    slots(c, CHAR, {62: 0x484EC0})
    slots(c, BALL, {23: 0x480B30})
    instructions(
        c,
        {
            0x4802CC: 'fstp dword ptr [ecx + 0x530]',
            0x480327: 'mov byte ptr [eax + 0x53f], 1',
            0x48034A: 'fstp dword ptr [eax + 0x534]',
            0x48036D: 'mov byte ptr [eax + 0x538], 0',
            0x4D6A90: 'mov byte ptr [eax + 0x53f], 0',
            0x4D6CB4: 'mov byte ptr [ecx + 0x53f], 0',
            0x480BC5: 'call 0x4806a0',
            0x480BDF: 'call 0x480730',
            0x480C0D: 'movzx edx, byte ptr [ecx + 0x53f]',
            0x480C16: 'jne 0x480c67',
            0x480C1E: 'fld dword ptr [eax + 0x530]',
            0x480C24: 'fadd dword ptr [ebp + 8]',
            0x480C2D: 'fstp dword ptr [ecx + 0x530]',
            0x480C39: 'fld dword ptr [edx + 0x530]',
            0x480C3F: 'fcomp qword ptr [0x111e350]',
            0x480C45: 'fnstsw ax',
            0x480C47: 'test ah, 0x41',
            0x480C4A: 'jne 0x480c67',
            0x480C52: 'mov byte ptr [eax + 0x53f], 1',
            0x480C5F: 'fldz',
            0x480C61: 'fstp dword ptr [ecx + 0x530]',
            0x480C7F: 'fadd qword ptr [eax + 0x528]',
            0x480C8B: 'fstp qword ptr [ecx + 0x528]',
            0x4806B7: 'fstp dword ptr [ecx + 0x534]',
            0x4806F9: 'mov byte ptr [edx + 0x538], 0',
            0x480755: 'fstp dword ptr [eax + 0x534]',
            0x480ACC: 'fstp dword ptr [eax + 0x534]',
            0x4E2FC8: 'mov byte ptr [edx + 0x538], 1',
            0x4F494E: 'mov byte ptr [edx + 0x538], 1',
            0x4E698B: 'fstp dword ptr [eax + 0x534]',
            0x4E699A: 'mov byte ptr [edx + 0x538], 0',
            0x52868C: 'cmp ecx, 6',
            0x52868F: 'je 0x5286b8',
            0x52869F: 'fstp dword ptr [eax + 0x534]',
            0x5286B1: 'mov byte ptr [edx + 0x538], 0',
            0x528B2F: 'fstp dword ptr [ecx + 0x534]',
            0x528B41: 'mov byte ptr [eax + 0x538], 0',
            0x51E99A: 'fstp dword ptr [edx + 0x534]',
            0x51E9AC: 'mov byte ptr [ecx + 0x538], 0',
            0x51F174: 'fstp dword ptr [eax + 0x534]',
            0x51F186: 'mov byte ptr [edx + 0x538], 0',
            0x485258: 'cmp dword ptr [ecx + 0x604], 0',
            0x48525F: 'jne 0x485266',
            0x485261: 'jmp 0x486323',
            0x48543F: 'call 0x4d18a0',
            0x4854D1: 'call 0x4d18a0',
            0x4860D8: 'movzx eax, byte ptr [edx + 0x538]',
            0x4860E1: 'jne 0x486104',
            0x4860E9: 'cmp dword ptr [ecx + 0x5dc], 0x1f',
            0x4860F0: 'jne 0x48612b',
            0x4860F8: 'movzx eax, byte ptr [edx + 0x5e5]',
            0x4860FF: 'cmp eax, 6',
            0x486102: 'jne 0x48612b',
            0x486110: 'fld dword ptr [edx + 0x534]',
            0x486116: 'fadd dword ptr [ebp + 8]',
            0x486125: 'fstp dword ptr [ecx + 0x534]',
            0x51B45A: 'mov edx, dword ptr [ecx + 0x5d0]',
            0x51B460: 'movzx eax, byte ptr [edx + 0x53f]',
            0x51B469: 'je 0x51e4b5',
            0x51B499: 'fld dword ptr [edx + 0x534]',
            0x51B49F: 'fcomp qword ptr [0x111e348]',
            0x51B4A5: 'fnstsw ax',
            0x51B4A7: 'test ah, 0x41',
            0x51B4AA: 'jne 0x51b99a',
        },
    )
    reals(c, {0x480C3F: 2, 0x51B49F: 3})
    witnesses(
        c,
        {
            163673: '*(float *)(this + 1332) = 0.0;',
            163678: '*(_BYTE *)(this + 1336) = 0;',
            163701: '*((float *)this + 333) = 0.0;',
            163787: '*(float *)(this + 1332) = 0.0;',
            163823: 'sub_4806A0(this);',
            163839: 'if ( *(_BYTE *)(this + 1343) == 0 )',
            163841: '*(float *)(this + 1328) = *(float *)(this + 1328) + a2;',
            163842: 'if ( *(float *)(this + 1328) > 2.0 )',
            163844: '*(_BYTE *)(this + 1343) = 1;',
            163845: '*(float *)(this + 1328) = 0.0;',
            163851: '*(double *)(this + 1320) = a2 + *(double *)(this + 1320);',
            165737: 'if ( *(_DWORD *)(this + 1540) != 0 )',
            166070: 'if ( *(_BYTE *)(*(_DWORD *)(this + 1488) + 1336) != 0',
            166071: '|| *(_DWORD *)(this + 1500) == 31 && *(_BYTE *)(this + 1509) == 6 )',
            166073: '*(float *)(*(_DWORD *)(this + 1488) + 1332) + *(float *)&a3;',
            202042: '*(_BYTE *)(result + 1343) = 0;',
            202077: '*(_BYTE *)(*(_DWORD *)(this + 1488) + 1343) = 0;',
            207386: '*(_BYTE *)(*(_DWORD *)(this + 1488) + 1336) = 1;',
            208911: '*(float *)(*(_DWORD *)(this + 1488) + 1332) = 0.0;',
            214698: '*(_BYTE *)(*(_DWORD *)(*(_DWORD *)(v18 + 40) + 1488) + 1336) = 1;',
            230972: 'if ( *(_BYTE *)(*(_DWORD *)(a1 + 1488) + 1343) != 0 )',
            230976: 'v2 = *(float *)(*(_DWORD *)(a1 + 1488) + 1332);',
            230977: 'if ( v2 <= 3.0 )',
            232151: '*(float *)(*(_DWORD *)(this + 1488) + 1332) = 0.0;',
            232152: '*(_BYTE *)(*(_DWORD *)(this + 1488) + 1336) = 0;',
            232302: '*(float *)(*(_DWORD *)(this + 1488) + 1332) = 0.0;',
            232303: '*(_BYTE *)(*(_DWORD *)(this + 1488) + 1336) = 0;',
            236215: 'if ( *(_BYTE *)(this + 1509) != 6 )',
            236218: '*(float *)(result + 1332) = 0.0;',
            236286: '*(float *)(*(_DWORD *)(this + 1488) + 1332) = 0.0;',
        },
    )
    for field, n, pc, x, label in WRITES:
        require(c.fn_at(pc) == c.fn(n) and str(field if n != 163701 else 333) in c.lines[n], f'B+{field} L{n}')
        record('steal-timer-writes', field, n, hx(c.fn(n)), hx(pc), x, label)


def report(c, record, check):
    verify(c, record)
    rows = table('已有 +1328', 'dt', '末次仍關 B 步', '該步後', '首次打開 B 步', '其後 +1328', '同序的下一批 C')
    for start, dt in product((0, 0.5, 1.875), (0.125, 0.1, 1 / 60)):
        seq = list(opening(start, dt, 125))
        first = next(i for i, *_, flag, _ in seq if flag)
        for i, a, b, d, e, h in seq[: first + 1]:
            record(
                'steal-open', compact(start), compact(dt), i, compact(a), b, compact(d), e, format(h, '.12g')
            )
        rows.append(
            row(
                compact(start),
                compact(dt),
                first - 1,
                compact(seq[first - 1][1]),
                first,
                compact(seq[first - 1][3]),
                first + 1,
            )
        )
    for marked, active, special in product((0, 1), (SIX, (2, 7)), ((), (2,))):
        for lap, i, k, old, was, incr, new, after in pass_through(marked, special, active):
            record(
                'steal-count',
                marked,
                len(active),
                len(special),
                lap,
                i,
                k,
                compact(old),
                was,
                incr,
                compact(new),
                after,
            )
    for limit, ulp in product((2, 3), (-1, 0, 1)):
        x = neighbor(limit, ulp)
        is_open = post(x, 0, 0, 0, 1)[1] if limit == 2 else 1
        record(
            'steal-time-edge',
            1328 if limit == 2 else 1332,
            limit,
            ulp,
            compact(x),
            is_open,
            '1:6',
            int(late(x)) if limit == 3 else '',
        )
    document(
        'clock',
        '剛撿起就能抄嗎？2 和 3 屬於不同計數器',
        [
            [
                '## B+1343 未開，仍可交動作',
                '',
                '`4D6650` 尾 `4D6A90` 清 +1343；另一支 `4D6AC0` 也有清零，不要把兩個位址合在一起。`51B390` 先換 21、找人，再看這個 byte；零跳 `51E4B5`，仍可送 [1 或 6，值 0](steal-calls.md)。',
                '',
                '先人後球，從授球後第一次 B 更新算 1。B.v23 先消化佇列；`4806A0` 清 +1332、+1336，**不是 +1328**。`480C2D` 跨狀態累加 float，寫回後嚴格 >2 才開 +1343 並清 +1328。依[既有模型](pick-award.md)另從零累加狀態 1 的 double +1320 作對照。',
                *rows,
                '',
                '首列 dt=.125，B 步 16 後恰 2，17 後才打開。若同一序列中不再授球，**下一批角色**才讀到 1。起點非零的列是保留值的條件算例；+1328 不一定每次從頭算。',
            ],
            [
                '## +1332 不是這次持球的秒數',
                '',
                '打開後，另看 `51B499` 的 **B+1332 > 3**。是才換[另一張對象表](steal-targets.md)。剛好 3 還用原表。這不是等 +1328 加到 3。',
                '',
                '* `4E2FC8`、`4F494E` 可置 B+1336，`528000` 的 1/2/6/7 這一支遇號 6 會跳過一對清零。`steal-timer-writes` 分列核對點，不是全域寫入全集。',
                '* 逐員 `484EC0` 先試輸入，**後段** `4860D8` 讀 B+1336；非零或此刻這人 `31:6`，`486125` 加一次 dt。都須過 C+1540。若同一 B、六人都走到、旗一直在、每次 .125，四輪已加到 3；第 5 輪第一人之前仍是 3，第二人之前已 3.125。',
                '* 這不是六倍的實測時間。`steal-count` 另給只有 2 和 7 過載入，或只有 2 是 `31:6` 的軌跡；沒走到的列只是讀值對照。旗為零且無 31:6 時，單等 3 秒並不切支。',
            ],
        ],
        check,
    )
