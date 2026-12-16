"""The immediate requested motion and the state that v109 actually stores can disagree."""

from itertools import product
from typing import NamedTuple

from client import instructions, require, row, table
from creation_ui import witnesses
from passing_inputs import extras
from passing_probe import CHAR, hx, slots
from step_probe import document

TABLES = {
    'step-sides': 'position flag group no selector name side1588',
    'step-start': 'position flag old1588 paired flag1789 role target group no callVA clear1524 next1588',
    'step-stop': 'group no role position flag side1588 accelerated request enters109 assigned nextGroup nextNo call99',
    'step-guards': 'state no locked1664 accelerated v91BlockedBy4 eligible',
}
LOCKED = (5, 6, 7, 10, 33, 34, 37, 38, 39, 20)


class Request(NamedTuple):
    call: int
    no: int | None
    clear: bool = False


class Stop(NamedTuple):
    request: int | None
    enters: bool
    assigned: bool
    state: int
    no: int


def movable(state, no, locked=False, accelerated=False):
    return (
        not locked
        and not accelerated
        and (state in (2, 32) or state == 1 and no != 26 or state == 4 and no not in LOCKED)
    )


def start(position, flag, side, *, paired=False, armed=False, role=1):
    """After the ordinary phase-1 gate. Paired uses 53EC60; output precedes v108 overrides."""
    require(role in (1, 2), 'start: only roles 1/2')
    a, b = extras(position, flag)[2:4]
    if paired:
        if armed:
            return Request(0x4CA2EF, None)
        return Request(0x4CA1CF, a, True) if side == 1 else Request(0x4CA229, b, True)
    if role == 2:
        return Request(0x4CA4D6, 25) if position else Request(0x4CA48B, 33)
    return Request(0x4CA399, b) if side == 2 else Request(0x4CA3F3, a)


def hand(state, no, fields, old=0):
    """4D6190. Zero for an unclassified stand/run, not the fallback used by other states."""
    if state not in (1, 2):
        return old or 2
    options = fields[:2] if state == 1 else fields[2:]
    if no == 4 or no in options[0::2]:
        return 1
    return 2 if no == 5 or no in options[1::2] else 0


def stop(state, no, role, fields, side, accelerated=False):
    """4CA840's 2/32/51 branch only; a true enters also means calling v99(0)."""
    require(state in (2, 32, 51), 'stop gate')
    if accelerated:
        return Stop(None, False, False, state, no)
    proposed = fields[int(state == 2 and no == fields[3])] if role == 1 else 24 if role == 2 else 19
    if state == 51:
        return Stop(proposed, False, False, state, no)
    if role == 1 and side not in (1, 2):
        return Stop(proposed, True, False, state, no)
    return Stop(proposed, True, True, 1, fields[side - 1] if role == 1 else proposed)


def verify(c):
    slots(c, CHAR, {91: 0x4C9010, 99: 0x49B900, 108: 0x4DB330, 109: 0x4DBBF0})
    instructions(
        c,
        {
            0x541D97: 'cmp dword ptr [ebp + 8], 0',
            0x541DA0: 'mov al, byte ptr [eax + 0x81c]',
            0x541DAD: 'mov al, byte ptr [ecx + 0x81d]',
            0x541DC7: 'cmp dword ptr [ebp + 8], 2',
            0x541DD0: 'mov al, byte ptr [eax + 0x81e]',
            0x541DDD: 'mov al, byte ptr [ecx + 0x81f]',
            0x541DF7: 'cmp dword ptr [ebp + 8], 4',
            0x541E00: 'mov al, byte ptr [eax + 0x820]',
            0x541E0D: 'mov al, byte ptr [ecx + 0x821]',
            0x4D619B: 'cmp dword ptr [eax + 0x5dc], 1',
            0x4D61A7: 'cmp dword ptr [ecx + 0x5dc], 2',
            0x4D61CA: 'cmp ecx, 4',
            0x4D61DE: 'call 0x541d90',
            0x4D6200: 'cmp eax, 4',
            0x4D6214: 'call 0x541dc0',
            0x4D622F: 'call 0x541df0',
            0x4D623B: 'mov eax, 1',
            0x4D6260: 'cmp ecx, 5',
            0x4D6274: 'call 0x541d90',
            0x4D6296: 'cmp eax, 5',
            0x4D62AA: 'call 0x541dc0',
            0x4D62C5: 'call 0x541df0',
            0x4D62D1: 'mov eax, 2',
            0x4D62DD: 'cmp dword ptr [edx + 0x634], 0',
            0x4D62E9: 'mov eax, dword ptr [eax + 0x634]',
            0x4D62F3: 'mov eax, 2',
            0x4D62FA: 'xor eax, eax',
        },
    )
    instructions(
        c,
        {
            0x4C901F: 'cmp dword ptr [ebp + 8], 3',
            0x4C9031: 'cmp dword ptr [ebp + 8], 6',
            0x4C9040: 'mov dword ptr [eax + 0x90c], ecx',
            0x4C9092: 'cmp dword ptr [eax + 0x80], 2',
            0x4C90AC: 'cmp dword ptr [edx + 0x80], 5',
            0x4C90CA: 'call 0x544d90',
            0x4C9109: 'cmp dword ptr [ecx + 0x80], 4',
            0x4C912B: 'call 0x544d90',
            0x4C9FB1: 'cmp dword ptr [eax + 0x5dc], 1',
            0x4C9FC0: 'cmp dword ptr [ecx + 0x5dc], 2',
            0x4C9FCF: 'cmp dword ptr [edx + 0x5dc], 0x20',
            0x4C9FDE: 'cmp dword ptr [eax + 0x5dc], 4',
            0x4C9FF1: 'movzx edx, byte ptr [ecx + 0x680]',
            0x4CA00C: 'call 0x47db70',
            0x4CA023: 'cmp dword ptr [ecx + 0x5dc], 4',
            0x4CA0F7: 'cmp dword ptr [ecx + 0x5dc], 1',
            0x4CA10D: 'cmp eax, 0x1a',
            0x4CA11D: 'call 0x53ec60',
            0x4CA127: 'je 0x4ca2f9',
            0x4CA133: 'movzx eax, byte ptr [edx + 0x6fd]',
            0x4CA13C: 'jne 0x4ca24d',
            0x4CA162: 'mov eax, dword ptr [edx + 0x13c]',
            0x4CA170: 'cmp dword ptr [ecx + 0x634], 1',
            0x4CA179: 'push 2',
            0x4CA181: 'call 0x541dc0',
            0x4CA1CF: 'call edx',
            0x4CA1D3: 'push 3',
            0x4CA1DB: 'call 0x541dc0',
            0x4CA229: 'call eax',
            0x4CA231: 'mov dword ptr [ecx + 0x5f4], 0',
            0x4CA241: 'mov byte ptr [edx + 0x5f8], 0',
            0x4CA26D: 'mov eax, dword ptr [edx + 0x13c]',
            0x4CA2EF: 'call 0x52b820',
            0x4CA2FF: 'cmp dword ptr [eax + 0x5a4], 1',
            0x4CA32C: 'mov eax, dword ptr [edx + 0x13c]',
            0x4CA332: 'call eax',
            0x4CA33A: 'cmp dword ptr [ecx + 0x634], 2',
            0x4CA343: 'push 3',
            0x4CA34B: 'call 0x541dc0',
            0x4CA354: 'push 2',
            0x4CA393: 'mov edx, dword ptr [eax + 0x1b0]',
            0x4CA399: 'call edx',
            0x4CA39D: 'push 2',
            0x4CA3A5: 'call 0x541dc0',
            0x4CA3AE: 'push 2',
            0x4CA3ED: 'mov eax, dword ptr [edx + 0x1b0]',
            0x4CA3F3: 'call eax',
            0x4CA400: 'cmp dword ptr [ecx + 0x5a4], 2',
            0x4CA43B: 'cmp dword ptr [eax + 0x594], 0',
            0x4CA444: 'push 0x21',
            0x4CA48B: 'call eax',
            0x4CA48F: 'push 0x19',
            0x4CA4D6: 'call eax',
        },
    )
    instructions(
        c,
        {
            0x4CB0BB: 'cmp dword ptr [eax + 0x5dc], 2',
            0x4CB0CA: 'cmp dword ptr [ecx + 0x5dc], 0x20',
            0x4CB0D9: 'cmp dword ptr [edx + 0x5dc], 0x33',
            0x4CB0F2: 'call 0x47db70',
            0x4CB109: 'cmp dword ptr [ecx + 0x5a4], 1',
            0x4CB11C: 'cmp dword ptr [edx + 0x5dc], 2',
            0x4CB13A: 'call 0x541dc0',
            0x4CB142: 'cmp esi, ecx',
            0x4CB146: 'push 1',
            0x4CB14E: 'call 0x541d90',
            0x4CB159: 'push 0',
            0x4CB189: 'mov eax, dword ptr [edx + 0x1b4]',
            0x4CB193: 'push 0',
            0x4CB19B: 'call 0x541d90',
            0x4CB1D7: 'mov eax, dword ptr [edx + 0x1b4]',
            0x4CB1EA: 'cmp dword ptr [ecx + 0x5a4], 2',
            0x4CB1F3: 'push 0x18',
            0x4CB228: 'mov eax, dword ptr [edx + 0x1b4]',
            0x4CB23B: 'cmp dword ptr [ecx + 0x5a4], 3',
            0x4CB244: 'push 0x13',
            0x4CB279: 'mov eax, dword ptr [edx + 0x1b4]',
            0x4CB283: 'push 0x13',
            0x4CB2B8: 'mov edx, dword ptr [eax + 0x1b4]',
            0x4DBBFC: 'cmp dword ptr [eax + 0x5dc], 7',
            0x4DBC0D: 'cmp dword ptr [ecx + 0x5dc], 2',
            0x4DBC19: 'cmp dword ptr [edx + 0x5dc], 0x1d',
            0x4DBC25: 'cmp dword ptr [eax + 0x5dc], 0x1e',
            0x4DBC31: 'cmp dword ptr [ecx + 0x5dc], 0x1f',
            0x4DBC3D: 'cmp dword ptr [edx + 0x5dc], 0x1c',
            0x4DBC46: 'cmp dword ptr [ebp + 0x18], 1',
            0x4DBC50: 'cmp eax, 0x17',
            0x4DBC59: 'cmp ecx, 0x19',
            0x4DBC61: 'cmp dword ptr [edx + 0x5dc], 0x20',
            0x4DBC6D: 'cmp dword ptr [eax + 0x5dc], 0x34',
            0x4DBC79: 'cmp dword ptr [ecx + 0x5dc], 0x36',
            0x4DBC89: 'add edx, 0x4bc',
            0x4DBCA6: 'mov dword ptr [ecx + 0x63c], edx',
            0x4DBCDF: 'fstp dword ptr [eax + 0x8a0]',
            0x4DBCE8: 'cmp dword ptr [ecx + 0x5a4], 1',
            0x4DBCF4: 'cmp dword ptr [edx + 0x634], 1',
            0x4DBD02: 'call 0x541d90',
            0x4DBD12: 'call 0x52cf00',
            0x4DBD1C: 'cmp dword ptr [edx + 0x634], 2',
            0x4DBD2A: 'call 0x541d90',
            0x4DBD3A: 'call 0x52cf00',
            0x4DBD4D: 'call 0x52cf00',
            0x4DBD52: 'push 0',
            0x4DBD5C: 'mov eax, dword ptr [edx + 0x18c]',
            0x4DBD62: 'call eax',
        },
    )
    require(
        tuple(
            int(z.split(', ')[1], 0)
            for v, op, z in c.asm(0x4C9010)
            if 0x4CA036 <= v <= 0x4CA0E7 and op == 'cmp'
        )
        == LOCKED,
        'blocked subcodes',
    )
    witnesses(
        c,
        {
            196086: '2316',
            196402: '1664',
            196403: '47DB70',
            196421: '316',
            196450: '1524',
            196460: '1588',
            196476: '1428',
            196846: '0x33',
            196853: '541DC0',
            201855: 'return 0',
            201865: 'return 2',
            204233: '23',
            204241: '1596',
            204253: '541D90',
            204261: '396',
            248219: '2076',
            248275: '2078',
            248284: '2080',
        },
    )


def report(c, motions, record, check):
    verify(c)
    rows = []
    for position, flag in product(range(7), range(2)):
        fields = extras(position, flag)
        for group, numbers in ((1, range(1, 20)), (2, range(1, 41))):
            for n in numbers:
                options = motions.get((group, n), ())
                require(len(options) < 2, 'stand/run motion')
                s = options[0] if options else None
                record(
                    'step-sides',
                    position,
                    flag,
                    group,
                    n,
                    hx(s.va) if s else '',
                    s.name if s else '',
                    hand(group, n, fields),
                )
        for old, paired, armed, role in product(range(3), range(2), range(2), (1, 2)):
            out = start(position, flag, old, paired=paired, armed=armed, role=role)
            n = out.no
            new = None if n is None else hand(2, n, fields)
            record(
                'step-start',
                position,
                flag,
                old,
                paired,
                armed,
                role,
                '52B820' if n is None else 'v108',
                None if n is None else 2,
                n,
                hx(out.call),
                int(out.clear),
                new,
            )
            if position == 4 and flag and role == 1 and (not armed or paired and old == 2):
                rows.append(
                    row(
                        old,
                        paired,
                        armed,
                        hx(out.call),
                        f'2:{n}' if n is not None else '52B820',
                        int(out.clear),
                        new if new is not None else '—',
                    )
                )
    stops = []
    for (g, n), r, side, acc in product(
        ((2, 15), (2, 16), (2, 21), (2, 25), (32, 1), (51, 1)), (1, 2, 3), range(3), range(2)
    ):
        result = stop(g, n, r, extras(4, 1), side, acc)
        record(
            'step-stop',
            g,
            n,
            r,
            4,
            1,
            side,
            acc,
            result.request,
            int(result.enters),
            int(result.assigned),
            result.state,
            result.no,
            int(result.enters),
        )
        if not acc and r == 1 and (n == 16 or side == 2):
            stops.append(
                row(
                    f'{g}:{n}',
                    side,
                    f'1:{result.request}',
                    int(result.enters),
                    int(result.assigned),
                    f'{result.state}:{result.no}',
                )
            )
    for g, n, locked, acc in product((1, 2, 4, 32), range(1, 46), range(2), range(2)):
        record('step-guards', g, n, locked, acc, int(g == 4 and n in LOCKED), int(movable(g, n, locked, acc)))
    document(
        'start',
        '按下看兩次側別，放開還可再選一次',
        [
            [
                '## 階段 1 收到方向後',
                '',
                '角色 v91 `4C9010` 在 3…6 另寫 +2316，斜向不寫。下列只看 L196398 起：1、2、32、部分 4，+1664=0、`47DB70` 回零，1 排除 26，4 排除 '
                + '、'.join(map(str, LOCKED))
                + '。其他狀態另有分支。階段 4 持球或 K=1 階段 5 持球走 `544D90`，不能直接套。',
                '',
                '以位置 4、`11B6AA8` 開為例。[+2076…81](passing-inputs.md) 為 13/14、15/16、22/21，依序對站、跑、加速，奇偶不代表方向。`4D6190` 把三對的第一項分為 1，第二項分為 2，固定號 4、5 也分別回 1、2。這裡稱「側別」：和選名字串 LEFT/RIGHT 一致，不是鏡頭左右或球員鍵。',
                *table('原 +1588', '53EC60', '+1789', '呼叫 VA', '要求', '後清 +1524/28', '若普通套用，+1588'),
                *rows,
                '',
                '未配對且 C+1444=1 時，只有 +1588=2 才用 +2079；角色欄 2 則位置 0 叫 33，其餘 25。配對且 +1789=0 時反過來，只有 +1588=1 才用 +2078，交付後再清兩欄。若 +1789 非零則走[另一次轉向](step-turn.md)。',
            ],
            [
                '## 放開最後方向不保證站住',
                '',
                '`4CA840` L196844–196898 的 2、32、51 分支要求未在加速。下列 C+1444=1。只在組 2 且當下號等於 +2079 時提案 +2077，否則提 +2076。`4DBBF0`（v109）還有自己的入口及重選：',
                *table('原', '+1588', '提案', '進處理', '改組型', '交 v99 前'),
                *stops,
                '',
                '「進處理」才抄位置到 +1212、寫 +1596（此處傳 0），K=1 另清 +2208。角色欄 1 只依 +1588 的 1、2 重選站姿，其他值**不寫組型，仍呼 v99(0)**；非 1 才照提案。51 雖會交 v109，卻不符合這組引數的處理條件。',
                '',
                '`step-start` 的末欄假設 [v108](step-apply.md) 普通寫入，並非斷言已落地。`step-sides` 列單次 `4D6190` 計算；單有 `52CF00` 不會自動呼它。',
            ],
        ],
        check,
    )
