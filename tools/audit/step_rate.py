"""Playback multiplier, local emission tests and the 64 B visual records on three paths."""

from itertools import product

from client import instructions, require, row, single, table
from creation_ui import witnesses
from opening_probe import compact, sites, slot
from passing_probe import CHAR, hx, ins, slots
from passing_records import stores
from step_probe import document, reals

TABLES = {
    'step-rate': 'role K P52 T56 numerator raw clamped C1544',
    'step-history': 'fn initVA offset bytes C loadVA storeVA D',
    'step-enqueue': 'fn arg local slot78 pushVA slotL callVA test1532 stored52',
}
# fn: init, virtual call, conditional logic slot and site, record sites for argument 1 and 0
SITES = {
    0x49B900: (0x49BAF6, 0x49BB93, 24, 0x49BC82, (0x49BBAB, 0x49BC94)),
    0x49B6F0: (0x49B753, 0x49B7E1, 41, 0x49B8CC, (0x49B7F9, 0x49B8DE)),
    0x4A0C20: (0x4A0C69, 0x4A0CEB, 48, 0x4A0D75, (0x4A0D84,)),
}


def playback(role, k, run, accelerated):
    require(role in (1, 2, 3) and isinstance(run, int), 'playback role / P+52')
    base = single(2.51 if role == 1 else 3.11)
    numerator = single((run * single(0.033) + base) * (single(0.92) if k == 1 else 1))
    raw = single(numerator / 4)
    limited = min(single(1.22), max(raw, single(0.85)))
    return numerator, raw, limited, single(limited * single(1.1)) if accelerated else limited


def reset(elapsed, local, mode):
    """In v99 before L.v24 only. Exactly .5 is NOT cleared at this site."""
    value = single(elapsed)
    return 0.0 if local and mode != 1 and value < 0.5 else value


def verify(c):
    slots(c, CHAR, {78: 0x534ED0, 99: 0x49B900})
    for number, fn in ((24, 0xA1B160), (41, 0xA20760), (48, 0xA225E0)):
        slot(c, 'Game', number, fn)
    instructions(
        c,
        {
            0x49B97C: 'mov edx, dword ptr [ecx + 0x1298]',
            0x49B985: 'cmp dword ptr [ebp - 0x68], 1',
            0x49B98B: 'fld dword ptr [0x107e5b8]',
            0x49B99A: 'cmp dword ptr [eax + 0x5a4], 1',
            0x49B9AF: 'fild dword ptr [edx + 0x34]',
            0x49B9B2: 'fmul qword ptr [0x107e5b0]',
            0x49B9B8: 'fadd qword ptr [0x107e5a8]',
            0x49B9BE: 'fmul dword ptr [ebp - 0x54]',
            0x49B9C1: 'fstp dword ptr [ebp - 0x58]',
            0x49B9C7: 'fdiv qword ptr [0x107ab58]',
            0x49B9D3: 'fstp dword ptr [eax + 0x608]',
            0x49B9DF: 'cmp dword ptr [ecx + 0x5a4], 2',
            0x49B9F4: 'fild dword ptr [eax + 0x34]',
            0x49B9F7: 'fmul qword ptr [0x107e5b0]',
            0x49B9FD: 'fadd qword ptr [0x107e5a0]',
            0x49BA03: 'fmul dword ptr [ebp - 0x54]',
            0x49BA06: 'fstp dword ptr [ebp - 0x5c]',
            0x49BA0C: 'fdiv qword ptr [0x107ab58]',
            0x49BA18: 'fstp dword ptr [ecx + 0x608]',
            0x49BA26: 'cmp dword ptr [edx + 0x5a4], 3',
            0x49BA3B: 'fild dword ptr [ecx + 0x34]',
            0x49BA3E: 'fmul qword ptr [0x107e5b0]',
            0x49BA44: 'fadd qword ptr [0x107e5a0]',
            0x49BA4A: 'fmul dword ptr [ebp - 0x54]',
            0x49BA4D: 'fstp dword ptr [ebp - 0x60]',
            0x49BA53: 'fdiv qword ptr [0x107ab58]',
            0x49BA5F: 'fstp dword ptr [edx + 0x608]',
            0x49BA71: 'fcomp qword ptr [0x107e598]',
            0x49BA7C: 'jp 0x49ba92',
            0x49BA8A: 'fstp dword ptr [ecx + 0x608]',
            0x49BA9E: 'fcomp qword ptr [0x107e588]',
            0x49BAA9: 'jne 0x49babd',
            0x49BAB7: 'fstp dword ptr [eax + 0x608]',
            0x49BAC9: 'call 0x47db70',
            0x49BAE1: 'fmul qword ptr [0x107e578]',
            0x49BAED: 'fstp dword ptr [eax + 0x608]',
        },
    )
    instructions(
        c,
        {
            0x49B6C6: 'fld1',
            0x49B6C8: 'fstp dword ptr [ecx + 0x34]',
            0x49B6CE: 'fld dword ptr [0x1079ee4]',
            0x49B6D4: 'fstp dword ptr [edx + 0x38]',
            0x49B6DA: 'mov byte ptr [eax + 0x3c], 0',
            0x49B724: 'mov dword ptr [eax + 0x870], 0',
            0x49B750: 'lea ecx, [ebp - 0x4c]',
            0x49B7A3: 'fld dword ptr [0x1079ee4]',
            0x49B7AD: 'fld1',
            0x49B7E3: 'cmp dword ptr [ebp + 8], 1',
            0x49B7E7: 'jne 0x49b80a',
            0x49B814: 'call 0x5813c0',
            0x49B81E: 'je 0x49b8ce',
            0x49BAF3: 'lea ecx, [ebp - 0x4c]',
            0x49BB55: 'fld dword ptr [0x1079ee4]',
            0x49BB5F: 'fld1',
            0x49BB95: 'cmp dword ptr [ebp + 8], 1',
            0x49BB99: 'jne 0x49bbbc',
            0x49BBC6: 'call 0x5813c0',
            0x49BBD0: 'je 0x49bc84',
            0x49BBDC: 'fld dword ptr [eax + 0x5fc]',
            0x49BBE2: 'fcomp qword ptr [0x107ab40]',
            0x49BBED: 'jp 0x49bbfd',
            0x49BBF7: 'fstp dword ptr [ecx + 0x5fc]',
            0x49BC34: 'mov edx, dword ptr [ecx + 0x63c]',
            0x4A0C66: 'lea ecx, [ebp - 0x4c]',
            0x4A0CF4: 'call 0x5813c0',
            0x549439: 'mov eax, dword ptr [edx + 0xc]',
            0x549442: 'add eax, dword ptr [ecx + 0x10]',
            0x5494CB: 'call 0x54b9d0',
            0x5494D9: 'mov eax, dword ptr [edx + 0x10]',
            0x5494E5: 'mov dword ptr [ecx + 0x10], eax',
            0x54B9ED: 'mov ecx, 0x10',
            0x54B9F5: 'rep movsd dword ptr es:[edi], dword ptr [esi]',
        },
    )
    reals(
        c,
        {
            0x49B98B: 0.92,
            0x49B9B2: single(0.033),
            0x49B9B8: single(2.51),
            0x49B9C7: 4,
            0x49B9F7: single(0.033),
            0x49B9FD: single(3.11),
            0x49BA0C: 4,
            0x49BA3E: single(0.033),
            0x49BA44: single(3.11),
            0x49BA53: 4,
            0x49BA71: single(0.85),
            0x49BA84: 0.85,
            0x49BA9E: single(1.22),
            0x49BAB1: 1.22,
            0x49BAE1: single(1.1),
            0x49B6CE: 0.1,
            0x49BB55: 0.1,
            0x49BBE2: 0.5,
        },
    )
    witnesses(
        c,
        {
            174479: '1.0',
            174480: '0.1',
            174495: '540',
            174512: '164',
            174550: '52',
            174565: '1.22',
            174572: '47DB70',
            174582: '312',
            174591: '0.5',
            174593: '96',
            174604: '5493E0',
            176451: '192',
            252161: '54B9D0',
        },
    )


def history(c, record):
    rows = []
    for fn, (init, actor, number, site, calls) in SITES.items():
        require(sites(c, fn, 0x49B630) == (init,) and sites(c, fn, 0x5493E0) == calls, hx(fn))
        for pc, n in ((site, number), (actor, 78)):
            _, op, reg = ins(c, pc)
            require(
                op == 'call'
                and ins(c, pc, -1)[2].startswith(f'{reg}, dword ptr [')
                and ins(c, pc, -1)[2].endswith(f'+ {4 * n:#x}]'),
                hx(pc),
            )
        expected = {0: 1496, 4: 1500, 12: 1508, 13: 1509, 48: None}
        if number != 41:
            expected[52] = 1544
        direct = stores([r for r in c.asm(fn) if init < r[0] < actor], 0x4C)
        require({k: v[0] for k, v in direct.items()} == expected, 'history offsets')
        for off, (source, width, load, store) in direct.items():
            record('step-history', hx(fn), hx(init), off, width, source, hx(load), hx(store), 6876 + off)
        for i, enqueue in enumerate(calls):
            require(
                ins(c, enqueue, -1)[1:] == ('add', 'ecx, 0x4d0')
                and ins(c, enqueue, -4)[2].endswith('[ebp - 0x4c]'),
                hx(enqueue),
            )
            mode = int(len(calls) == 2 and i == 0)
            for local in (False, True):
                transmit = local and not mode
                record(
                    'step-enqueue',
                    hx(fn),
                    mode,
                    int(local),
                    hx(actor),
                    hx(enqueue),
                    number if transmit else None,
                    hx(site) if transmit else '',
                    int(transmit and number == 24),
                    'C1544' if 52 in direct else '1',
                )
            rows.append(
                row(
                    hx(fn),
                    mode,
                    hx(actor),
                    hx(enqueue),
                    '—' if mode else f'v{number} {site:X}',
                    '+1544' if 52 in direct else 1,
                )
            )
    return rows


def report(c, record, check):
    verify(c)
    routes = history(c, record)
    rows = []
    for role, k, run, boost in product((1, 2, 3), (1, 2), range(101), range(2)):
        values = tuple(map(compact, playback(role, k, run, boost)))
        record('step-rate', role, k, run, boost, *values)
        if role != 3 and k == 2 and run in (10, 50, 100):
            rows.append(row(role, run, boost, *values[1:]))
    document(
        'rate',
        '角色 v99：存進繪圖列的倍率不是位移速度',
        [
            [
                '## 先限幅，再乘 1.1',
                '',
                '`49B900` 看 C+1444。1 用 `2.51 + .033 × P52`，2、3 用 `3.11 + .033 × P52`，K=1 再乘 .92，先存 float 再除 4。下界 .85、上界 1.22，若 `47DB70` 非零再乘 1.1，**不再限幅**。下表 K=2、P+52 是速度欄，代入值不是角色上下限。',
                *table('角色', '速度欄', '加速', '除 4', '限幅', '+1544'),
                *rows,
                '',
                '此處沒有讀運球 P+68，和組 2 更新位置的計算不同。`49BB5F` 交 C.v78 的參數仍是 1，`49BB49` 讀出的 +1544 放在另一個地方。',
            ],
            [
                '## 64 B 列 J 如何到 C+1232',
                '',
                '以 [J 的寫點檢查](passing-records.md) 回查三個函式；下表實際 `5493E0` 呼叫點按 mode 分列。L 欄還要 `5813C0` 通過；不通過也能排 J。',
                *table('入口', 'mode', 'C.v78', '排 J', 'L 條件呼叫', 'J+52'),
                *routes,
                '',
                '先由 `49B630` 將 +52/56/60 設成 1、.1、0，依次為 float、float、byte。`step-history` 只列後來成對的直接寫點（+48 是零）。`49B6F0` 另清 C+2160，沒有像另兩支用 +1544 覆寫 +52。`4A0C20` 取轉向例的引數 0，未見這裡按 mode 分流。',
                '',
                '`49B900` 的 L.v24 路還有 `49BBE2`：僅在 C+1532 **小於 .5** 先清零，和另一個 `≥.5` 測試不相同。`49BC34` 仍讀 +1596，並非從 v108 的未用引數取得。`5494CB` 把 16 個 DWORD 追加到 C+1232；[誰在取這些列](step-render.md)？',
            ],
        ],
        check,
    )
