"""The two 17/18 pass bodies differ at just five byte writes after relocation and exception metadata."""

from itertools import product
from typing import NamedTuple

import passing_flight as flight
import passing_launch as launch
from client import instructions, require, row, single, table
from creation_ui import witnesses
from opening_probe import compact, sites
from passing_outcomes import OVERRIDES, loss, original, override, pressure_test, states
from passing_probe import CHAR, hx, indexed, slots
from passing_ranges import SHORT
from passing_short import angle
from passing_skills import draw, test_limit
from passing_timing import LISTS, adjusted, candidates
from pick_finish import MID, NEAR, branch
from pick_probe import document
from step_probe import reals

TABLES = {
    'pick-pass-distance': flight.TABLES['passing-distance'],
    **{'pick-pass-' + n: launch.TABLES['passing-' + n] for n in ('defs', 'pairs', 'switches')},
    'pick-comparison': 'nearVA farVA nearArg farArg purpose',
    'pick-direction': 'degrees crossY case nearNo midNo',
    'pick-choice': 'fn kind N case caller m senderIn',
    'pick-pass-clips': 'group no selectVA name list clip atom ordinal offset raw position seconds returned',
    'pick-pass': 'fn kind N case m senderIn list d D p bonus T lookupOut lookupIn combined',
}
# Both frames use the original short-arm stack layout except for ECX's home. No local W is read.
FRAME = flight.FRAMES[SHORT]._replace(this=0xCC, delay=None)
CALLS = {NEAR: (0x4A57F6, 0x4A5941, 0x4A5A78), MID: (0x4A6176, 0x4A62C1, 0x4A63F8)}
BASE = {NEAR: 186, MID: 190}
STATUS = states(SHORT, 2)


class Pass(NamedTuple):
    site: int
    no: int
    take: int


def decision(fn, kind, n, case):
    require(fn in CALLS and kind in (17, 18) and n in STATUS and 1 <= case <= 4, 'quick pass')
    arm = 2 if n <= 0 else 0 if kind == 18 else 1
    take = override(n) or (10 if n <= 0 else 5 if kind == 18 else 16 if fn == NEAR else 2)
    return Pass(CALLS[fn][arm], BASE[fn] + case - 1, take)


def result(changed, enabled, mod, *, raw=0, odd=False, inside=False, flag=False, p=50):
    if changed:
        passed = test_limit(50, odd, draw(raw))[1] if enabled else False
        return loss(SHORT, 2, enabled, passed, mod=mod)
    return original(enabled, inside, pressure_test(17, p), draw(raw), flag, mod)


def timing(d, D, n, out, take, *, p=50, bonus=0):
    require(n in STATUS, 'quick time')
    fn = branch(d)[1]
    t = flight.seconds(D, flight.speed(SHORT, 2, p, bonus, n <= 0))
    return fn, t, adjusted(t, 0, out, take)


def compare(c, record):
    def body(fn):
        seq = c.asm(fn)
        return seq[: next(i for i, item in enumerate(seq) if item[1] == 'ret') + 1]

    offset = MID - NEAR
    changes = {
        0x4A5135: '例外處理',
        0x4A568B: '方向1',
        0x4A5691: '方向2',
        0x4A5697: '方向3',
        0x4A569D: '方向4',
        0x4A5808: '型17入號',
    }
    near, mid = map(body, (NEAR, MID))
    require(len(near) == 649, 'pass bodies')
    for (p, a, x), (q, b, y) in zip(near, mid, strict=True):
        require(q == p + offset and a == b, 'instruction alignment')
        if a.startswith('j'):
            if x.startswith('0x'):
                require(int(x, 16) + offset == int(y, 16), hx(p))
            else:
                require(p in (0x4A55FF, 0x4A5684), 'two remaps')
                base = 0x4A5A90 if p == 0x4A55FF else 0x4A5AA0
                require(x.endswith(f'{base:#x}]') and y.endswith(f'{base + offset:#x}]'), 'four-way table')
                for j in range(4):
                    require(indexed(c, base, j) + offset == indexed(c, base + offset, j), 'same branch')
        elif x != y:
            require(p in changes, 'unexpected pass difference')
            record('pick-comparison', hx(p), hx(q), x, y, changes.pop(p))
    require(not changes, 'all five semantic changes and handler')


def verify(c, events, record):
    compare(c, record)
    slots(c, CHAR, {35: 0x47C800, 70: 0x4CC7D0})
    instructions(
        c,
        {
            0x4A5135: 'push 0xffe282',
            0x4A518C: 'call 0x5813c0',
            0x4A5196: 'jne 0x4a519d',
            0x4A5198: 'jmp 0x4a5a7d',
            0x4A51AF: 'mov eax, dword ptr [edx + 0x8c]',
            0x4A51B5: 'call eax',
            0x4A51B9: 'mov dword ptr [ebp - 0x28], ecx',
            0x4A51BF: 'mov dword ptr [ebp - 0x24], edx',
            0x4A51C5: 'mov dword ptr [ebp - 0x20], eax',
            0x4A5210: 'call 0x53a510',
            0x4A5261: 'lea ecx, [ebp - 0x2c]',
            0x4A526B: 'call 0x53c7a0',
            0x4A5275: 'je 0x4a5330',
            0x4A5287: 'fld dword ptr [ecx + 0x1c]',
            0x4A528A: 'fadd st(0), st(0)',
            0x4A528C: 'fld dword ptr [ebp - 0x1c]',
            0x4A5293: 'test ah, 0x41',
            0x4A5296: 'jne 0x4a52df',
            0x4A5324: 'mov dword ptr [ebp - 0x3c], 0',
            0x4A5330: 'mov edx, dword ptr [ebp + 8]',
            0x4A5333: 'mov eax, dword ptr [edx]',
            0x4A5335: 'mov dword ptr [ebp - 0x2c], eax',
            0x4A5344: 'fld dword ptr [edx + 0x1c]',
            0x4A5347: 'fadd st(0), st(0)',
            0x4A5349: 'fld dword ptr [ebp - 0x1c]',
            0x4A5350: 'test ah, 0x41',
            0x4A5353: 'jne 0x4a53a6',
            0x4A53F5: 'mov dword ptr [ebp - 0x3c], 1',
            0x4A5405: 'mov dword ptr [ecx + 0x690], edx',
            0x4A540B: 'cmp dword ptr [0x11b6858], 0',
            0x4A5412: 'je 0x4a54af',
            0x4A541E: 'cmp dword ptr [eax + 0x690], 0',
            0x4A5425: 'jne 0x4a54af',
            0x4A542B: 'fld dword ptr [0x107e550]',
            0x4A5434: 'call 0x4a3d70',
            0x4A5439: 'fstp dword ptr [ebp - 0x60]',
            0x4A543C: 'push 1',
            0x4A544B: 'call 0x4cbf20',
            0x4A5455: 'je 0x4a54af',
            0x4A5457: 'fld dword ptr [ebp - 0x60]',
            0x4A545A: 'fldz',
            0x4A545C: 'fucompp',
            0x4A5460: 'test ah, 0x44',
            0x4A5463: 'jnp 0x4a5477',
            0x4A546B: 'mov dword ptr [edx + 0x690], 0xfffffffa',
            0x4A5477: 'call 0xaeaa00',
            0x4A547C: 'and eax, 0x80000001',
            0x4A5488: 'add eax, 4',
            0x4A5491: 'imul eax, eax, -1',
            0x4A549A: 'mov dword ptr [ecx + 0x690], eax',
            0x4A54AC: 'mov dword ptr [ebp - 0x3c], eax',
            0x4A54B3: 'cmp dword ptr [0x11b6a2c], 0',
            0x4A54BA: 'je 0x4a5622',
            0x4A54C6: 'cmp dword ptr [ecx + 0x690], 1',
            0x4A54CD: 'jne 0x4a5622',
            0x4A5518: 'mov edx, dword ptr [eax + 0x118]',
            0x4A551E: 'call edx',
            0x4A5525: 'je 0x4a5622',
            0x4A552B: 'cmp dword ptr [ebp + 0xc], 0x2b',
            0x4A553A: 'cmp dword ptr [ebp + 0xc], 6',
            0x4A5549: 'mov dword ptr [ebp - 0x74], 0',
            0x4A5567: 'call 0x4a3d90',
            0x4A557C: 'call 0x5485f0',
            0x4A5591: 'call 0x4cc000',
            0x4A559B: 'jne 0x4a55a5',
            0x4A55A3: 'je 0x4a5622',
            0x4A55A5: 'call 0xaeaa00',
            0x4A55AA: 'and eax, 0x80000003',
            0x4A55B6: 'add eax, 6',
            0x4A55BF: 'mov dword ptr [ecx + 0x690], eax',
            0x4A55D1: 'mov dword ptr [ebp - 0x3c], eax',
            0x4A55D4: 'mov byte ptr [ebp - 0x3d], 1',
            0x4A55E7: 'sub edx, 6',
            0x4A55F0: 'cmp dword ptr [ebp - 0xf0], 3',
            0x4A55FF: 'jmp dword ptr [eax*4 + 0x4a5a90]',
            0x4A5606: 'mov byte ptr [ebp - 0x45], 0x28',
            0x4A560C: 'mov byte ptr [ebp - 0x45], 0x29',
            0x4A5612: 'mov byte ptr [ebp - 0x45], 0x27',
            0x4A5618: 'mov byte ptr [ebp - 0x45], 0x26',
        },
    )
    instructions(
        c,
        {
            0x4A5627: 'mov edx, dword ptr [ebp - 0x28]',
            0x4A562C: 'mov eax, dword ptr [ebp - 0x24]',
            0x4A5632: 'mov edx, dword ptr [ebp - 0x20]',
            0x4A563E: 'call 0x53bca0',
            0x4A5646: 'mov byte ptr [ebp - 0x35], 0xa',
            0x4A5650: 'cmp dword ptr [eax + 0x690], -6',
            0x4A5657: 'jne 0x4a565d',
            0x4A5659: 'mov byte ptr [ebp - 0x35], 0x19',
            0x4A566C: 'sub edx, 1',
            0x4A5675: 'cmp dword ptr [ebp - 0xf4], 3',
            0x4A5684: 'jmp dword ptr [eax*4 + 0x4a5aa0]',
            0x4A568B: 'mov byte ptr [ebp - 0x46], 0xba',
            0x4A5691: 'mov byte ptr [ebp - 0x46], 0xbb',
            0x4A5697: 'mov byte ptr [ebp - 0x46], 0xbc',
            0x4A569D: 'mov byte ptr [ebp - 0x46], 0xbd',
            0x4A56A1: 'cmp dword ptr [ebp - 0x3c], 0',
            0x4A56A5: 'jle 0x4a594b',
            0x4A56AB: 'cmp dword ptr [ebp + 0xc], 0x12',
            0x4A56AF: 'jne 0x4a5800',
            0x4A56B5: 'movzx ecx, byte ptr [ebp - 0x3d]',
            0x4A56BB: 'jne 0x4a56c3',
            0x4A56BD: 'mov byte ptr [ebp - 0x55], 5',
            0x4A56C3: 'mov dl, byte ptr [ebp - 0x45]',
            0x4A56C6: 'mov byte ptr [ebp - 0x55], dl',
            0x4A5806: 'jne 0x4a580e',
            0x4A5808: 'mov byte ptr [ebp - 0x55], 0x10',
            0x4A580E: 'mov cl, byte ptr [ebp - 0x45]',
            0x4A5811: 'mov byte ptr [ebp - 0x55], cl',
            0x4A5A8B: 'ret 8',
            0x4A5AB5: 'push 0xffe2e2',
            0x4A600B: 'mov byte ptr [ebp - 0x46], 0xbe',
            0x4A6011: 'mov byte ptr [ebp - 0x46], 0xbf',
            0x4A6017: 'mov byte ptr [ebp - 0x46], 0xc0',
            0x4A601D: 'mov byte ptr [ebp - 0x46], 0xc1',
            0x4A6188: 'mov byte ptr [ebp - 0x55], 2',
            0x53BCE8: 'call 0x53a510',
            0x53BCFE: 'call 0x4d3ee0',
            0x53BD39: 'call 0x53b6d0',
            0x53BD44: 'fcomp qword ptr [0x111e340]',
            0x53BD54: 'fcomp qword ptr [0x107e910]',
            0x53BD5F: 'jp 0x53bd6a',
            0x53BD6D: 'fcomp qword ptr [0x107ecb0]',
            0x53BD7D: 'fcomp qword ptr [0x107ec60]',
            0x53BD88: 'jp 0x53bd93',
            0x53BD96: 'fcomp qword ptr [0x111e340]',
            0x53BDA1: 'jp 0x53bdac',
            0x4A3D73: 'fldz',
            0x4A3D9F: 'fmul qword ptr [0x107e680]',
            0x4A3DA5: 'fsubr qword ptr [0x111e370]',
            0x4A3E07: 'fmul qword ptr [0x107dda8]',
            0x4A3E0D: 'fadd qword ptr [0x107e688]',
            0x4A3E13: 'fadd dword ptr [ebp + 0xc]',
            0x4A3E16: 'fstp dword ptr [ebp - 4]',
            0x53B350: 'call 0x487d10',
        },
    )
    reals(
        c,
        {
            0x53BD54: 45,
            0x53BD6D: 135,
            0x53BD7D: 180,
            0x4A542B: 50,
            0x4A3E07: single(0.1),
            0x4A3E0D: 8.5,
            0x4A3D9F: single(0.12),
            0x4A3DA5: 10,
        },
    )
    witnesses(
        c,
        {
            178651: '5813C0',
            178658: '53A510',
            178663: '53C7A0',
            178666: '53B2E0',
            178668: '4A3E00',
            178677: '288',
            178690: '420',
            178694: '420',
            178721: '% 4',
            178744: '53BCA0',
            178751: '0xBA',
            178760: '0xBD',
            178776: '5137E0',
            178798: '= 5',
            178811: '5137E0',
            178833: '= 16',
            178846: '5137E0',
            178922: '5813C0',
            178934: '53C7A0',
            178939: '4A3E00',
            178948: '4A3E00',
            179015: '53BCA0',
            179022: '0xBE',
            179031: '0xC1',
            179047: '5137E0',
            179082: '5137E0',
            179104: '= 2',
            179117: '5137E0',
            177978: '0.0',
            178006: '8.5',
            245399: 'v7',
            245404: '135.0',
        },
    )

    def write(name, *fields):
        record(name.replace('passing-', 'pick-pass-'), *fields)

    for fn in CALLS:
        lookups = sites(c, fn, 0x53B2E0)
        for i, (phase, pc) in enumerate(zip(('換>', '換≤', '原>', '原≤'), lookups, strict=True)):
            record('pick-pass-distance', hx(fn), phase, *flight.trace(c, SHORT, i, pc, frame=FRAME))
    pairs = launch.inspect(
        c, events, write, frames=dict.fromkeys(CALLS, FRAME), expected=dict.fromkeys(CALLS, (2, 3, 3))
    )
    for fn, pcs in CALLS.items():
        for i, pc in enumerate(pcs):
            pair = pairs[pc]
            require(
                pair.fn == fn
                and not (pair.field or pair.reset or pair.delay)
                and pair.read == pair.motion == 'b46',
                hx(pc),
            )
            require(
                pair.catch == ('b35' if i == 2 else 'b55')
                and pair.sources[0] == pair.sources[2] == {'入口', *range(BASE[fn], BASE[fn] + 4)},
                'direction writes',
            )
    return pairs


def report(c, idx, motions, events, record, check):
    pairs = verify(c, events, record)
    for deg, y in product((0, 45, 90, 135, 179, 180), (-1, 0, 1)):
        v = angle(deg, y)
        record('pick-direction', deg, y, v, 185 + v, 189 + v)
    require(
        {result(True, 1, m, raw=r) for m, r in product(range(2), (0, 32767))} == {0, -4, -5}
        and {result(False, 1, m, raw=r, inside=True) for m, r in product(range(4), (0, 32767))}
        == {1, 6, 7, 8, 9},
        'status arms',
    )
    clips = {}
    for (g, n), tag in product(
        [*((9, n) for n in range(186, 194)), *((7, n) for n in (2, 5, 10, 16, *OVERRIDES))], LISTS
    ):
        ((s, clip, i, e, t),) = candidates(idx, motions, g, n, tag)
        clips[g, n, tag] = t
        record(
            'pick-pass-clips',
            g,
            n,
            hx(s.va),
            s.name,
            tag,
            clip.key,
            e.name,
            i,
            clip.offset + 411 + 69 * i,
            e.raw.hex(),
            compact(single(e.fraction * clip.frames)),
            repr(t.raw),
            compact(t.returned),
        )
    rows = table('函式', 'N', '型', '9 的號', '7 的號', '查 Out', '查 In', '5137E0')
    cases = table('d', 'D', '型', 'N', 'T', 'Out', 'In', '合成值')
    for fn, kind, n, case in product(CALLS, (17, 18), STATUS, range(1, 5)):
        site, m, take = decision(fn, kind, n, case)
        q = pairs[site]
        record('pick-choice', hx(fn), kind, n, case, hx(site), m, take)
        if case == 1 and (n == 1 or n == 0 and kind == 17):
            rows.append(row(hx(fn), n, kind, m, take, hx(q.out), hx(q.take), hx(site)))
        d = 6.75 if fn == NEAR else 12
        distance = d if n > 0 else 3.0
        for tag in LISTS:
            out = clips[9, m, tag]
            incoming = clips[7, take, tag]
            other = clips[9, 186 + (m - 186) % 4, tag]
            require(out == other, 'same out clip')
            selected, t, u = timing(d, distance, n, out.returned, incoming.returned)
            require(fn == selected, 'distance fork')
            record(
                'pick-pass',
                hx(fn),
                kind,
                n,
                case,
                m,
                take,
                tag,
                d,
                distance,
                50,
                0,
                compact(t),
                compact(out.returned),
                compact(incoming.returned),
                compact(u),
            )
            if tag == 'M' and case == 1 and (n == 1 or n == 0 and kind == 17):
                cases.append(row(d, distance, kind, n, *map(compact, (t, out.returned, incoming.returned, u))))
    document(
        'pass',
        '撲接快傳：方向號差 4，出手段卻是同一段',
        [
            [
                '## 哪一種傳球',
                '',
                '由[片尾](pick-finish.md)進兩支，皆再查一次 `5813C0`。對到 `ret 8` 為止各 649 條指令，位址差 980h。扣掉內部跳轉、表址和開頭例外處理常數，`pick-comparison` 剩 **五處 byte 寫入不同**：四個出號，以及正值型 17 的一個入號。',
                '',
                '1. `53C7A0` 可[另換鍵](passing-intercept.md)。但 `53BCA0` 看的是**原目標**座標、傳者 +1096；相對角 0…45° 給 1，135…未滿 180° 給 2，餘下外積 Y>0 給 4，否則 3。**180° 不給 2**。',
                '2. 順序 1…4，出號分別 186…189 或 190…193（FRONT、BACK、LEFT、RIGHT）。相隔 4 的兩號，M、F 各自都查到同一段，`PassOut` 約第 13 幀。不是 `23:9` 本身在傳。',
                '3. [結果值 N](passing-outcomes.md)：換鍵先為 0，`11B6858` 開再過 50 可給 −4／−5。`4A3D70` 確實 `fldz`，故不把 −6、入號 25 當這裡的實例。原鍵先為 1；`11B6A2C`、v70、`4CC000(10−.12p)` 或 `5485F0` 那支可改 6…9，查入號覆寫為 40、41、39、38。',
                '',
                '下列只看方向 1。沿[前篇的最後寫入配對](passing-launch.md)逐一核六個呼叫點，出號即傳出動作號。`pick-choice` 也列其他方向和 N。',
                *rows,
            ],
            [
                '## 拿哪個距離來除',
                '',
                '`pick-pass-distance` 逐處核實 `53B2E0` 後的 x87 暫存與 `fdivr`：**分子是重新查最後鍵的 XZ 長度 D**，不是反編譯看似兩倍 ℓ，也不一定是選分支時的 d。兩函式都用[短傳時間式](passing-flight.md)：換鍵 `T=D/(8.5+.1p)+.1`；原鍵 `T=D/(8.5+.1p+b)`。',
                '',
                '給 P+64 的 p=50，P+288 的 b=0，清單 M。另給換鍵後 D=3；方向取 1。W=0，合成值是 `float(T+Out−In)`，Out、In 已各加查時常數。',
                *cases,
                '',
                '即使 9:186 和 9:190 的 `PassOut` 相同，17 仍可能查不同的入號。**7 的號不在 `5137E0` 實參中**。再看[傳者、接者和真正的待播號](pick-chain.md)。',
            ],
        ],
        check,
    )
