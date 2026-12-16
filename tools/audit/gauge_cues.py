"""C+1256/P key vs this machine's A60. Decode cue tables at every direct 438F80 call."""

from itertools import product
from typing import NamedTuple

from client import instructions, require, row, table
from creation_ui import csv, witnesses
from gauge_probe import document
from jumper_route import follow
from opening_probe import census, string
from passing_probe import hx
from releases import classes
from room_probe import at, immediate
from step_probe import reals

TABLES = {
    'gauge-lookups': 'fn site line key read kind condition zero one two three calls',
    'gauge-first': 'group no class B1372 firstTest zero one two three short',
    'gauge-later': 'enabled points class45 D keyed available op call tags3 check578250 fx bombSite',
}

# Site in the .text, line in the C listing, local condition cue, default sub-code (if a 6 command).
LOOKUPS = {
    0x4B21E6: (184472, '區12', 10),
    0x4B22B3: (184497, '其餘區', 9),
    0x4E3894: (207551, '53EE00 且另測過', 13),
    0x4E3977: (207579, '12:1', 11),
    0x4E3A5A: (207601, '12:2', 12),
    0x4E3BE5: (207632, '末支非 air、3 分', 10),
    0x4E3CB2: (207652, '末支非 air、非 3 分', 9),
    0x4E46F8: (208561, '相等、非窗、前六測至少一真', 15),
    0x4E47FF: (208596, '相等、非窗、八測都假', 14),
    0x4E53EB: (208260, '非零 → 578250，再查 FSB_bomb', None),
    0x512920: (226805, '正 → B93290(1)', None),
    0x51391A: (227347, 'a3=71…74、區12', 10),
    0x5139DB: (227370, 'a3=71…74、其餘區', 9),
    0x91917E: (697853, '非零 → B932B0、雙手', None),
    0x9253F5: (703905, '正 → 另看 I4844、fs_ball', None),
}


def direct(code, pc):
    i = next(i for i, x in enumerate(code) if x[0] == pc)
    args = code[i : i + 5]
    require(
        [op for _, op, _ in args] == ['push', 'push', 'push', 'mov', 'call']
        and args[0][2] == '0'
        and args[2][2] == '6'
        and args[4][2] == '0x49b2a0',
        '6 command frame',
    )
    return int(args[1][2], 0), args[4][0]


def decode(c, site, zero):
    code, i = at(c, site)
    require(
        code[i - 5][2].endswith(' + 0x4e8]')
        and code[i - 4][1] == 'mov'
        and code[i - 3][1] == 'push'
        and code[i - 4][2] == f'{code[i - 3][2]}, dword ptr [{code[i - 5][2][:3]}]'
        and code[i - 2][1:] == ('call', '0x549ca0')
        and code[i - 1][1:] == ('mov', 'ecx, eax'),
        'role: first key through C+1256',
    )
    if zero is None:
        return code[i - 4][0], (), ()
    dst = []
    for n in range(3):
        (_, cmp, test), (_, op, target) = code[i + 4 + n * 2 : i + 6 + n * 2]
        require(
            cmp == 'cmp' and op == 'je' and test == code[i + 3][2].rsplit(', ', 1)[0] + f', {n + 1}',
            'three equality tests',
        )
        dst.append(int(target, 0))
    _, op, arg = code[i + 10]
    require(op == 'jmp', 'default')
    labels, sites = zip(*(direct(code, pc) for pc in [int(arg, 0), *dst]), strict=True)
    require(labels == (zero, *(range(30, 33) if zero in (14, 15) else range(27, 30))), '6 command values')
    return code[i - 4][0], labels, sites


def style(group, no, cls, points):
    """First true of the eight calls at 4E4651..4E47A0 on the non-window branch."""
    tests = (
        group == 11 and cls in (4, 5),
        group == 12 and no == 1,
        group == 12 and no == 2,
        group == 12 and (5 <= no <= 20 or no == 26),
        group == 24,
        group == 11 and (no in (1, 33, 164, 166, 168) or 169 <= no <= 186) and points == 3,
        group == 11 and no in (53, 55, 64),
        group == 11 and no in (54, 56),
    )
    return next((pc for pc, yes in zip(TESTS, tests, strict=True) if yes), None)


TESTS = (0x53EE00, 0x53F1D0, 0x53F250, 0x53E930, 0x53E910, 0x53E870, 0x53ECE0, 0x53ECA0)


def first(test, short, keyed, *, enabled=True):
    if short:
        return 19
    if test in TESTS[-2:]:
        return 20
    if enabled and keyed in (1, 2, 3):
        return 29 + keyed
    return 15 if test else 14


class Later(NamedTuple):
    op: int | None
    tags: tuple
    check: bool
    effect: bool


def later(points, personal, keyed, *, special=False, available=True, enabled=True):
    """F=0, only 4E510F..4E550B. Excludes 4E48F5. Both 57F3B0 results held equal."""
    if not enabled:
        return Later(None, (), False, False)
    require(points in (2, 3) and personal in range(4), 'late indications fixture')
    code = (14 if points == 3 else 10 if special else 6) + personal
    tags = () if not personal else (15, 10) if points == 2 else (10,)
    effect = bool(keyed and available)
    return Later(code, tags + ((15,) if effect else ()), bool(keyed), effect)


def late_walk(c, pts, special, d, keyed, available, enabled, answer):
    take = set()
    if enabled:
        if pts == 2:
            if not special:
                take.add(0x4E5187)
            if d:
                take.add((0x4E51F3, 0x4E51FC, 0x4E5205)[d - 1])
        else:
            take.add(0x4E5149)
            if d:
                take.add((0x4E5327, 0x4E5330, 0x4E5339)[d - 1])
        if not keyed:
            take.add(0x4E53F2)
        elif not available:
            take.add(0x4E5446)
    else:
        take.update((0x4E5130, 0x4E53CF))
    path = list(follow(c.asm(0x4E4270), 0x4E510F, 0x4E550B, take))
    codes = []
    marks = []
    local = {}
    for i, (pc, op, arg, _) in enumerate(path):
        if 0x4E514F <= pc <= 0x4E516D or 0x4E5189 <= pc <= 0x4E51A7:
            dest, imm = arg.split(', ')
            local[dest] = int(imm, 0)
        elif op == 'call' and arg == '0x5def40':
            _, push, src, _ = path[i - 3]
            require(push == 'push', '5DEF40 arg')
            if pts == 2:
                reg, source = path[i - 4][2].split(', ')
                require(src == reg, 'local reference')
                value = local[source]
            else:
                value = int(src, 0)
            codes.append((value, pc))
        elif op == 'call' and arg == '0x49b2a0':
            require(immediate(c, pc, 0x49B2A0) == 3, '3 command')
            marks.append(immediate(c, pc, 0x49B2A0, 2))
    pcs = {pc for pc, *_ in path}
    require(
        ([val for val, _ in codes], tuple(marks), 0x4E5419 in pcs, 0x4E54F2 in pcs)
        == ([] if answer.op is None else [answer.op], answer.tags, answer.check, answer.effect),
        '4E510F lookup and local tags',
    )
    return codes[0][1] if codes else None


def verify(c):
    census(c, {0x438F80: tuple(LOOKUPS)})
    witnesses(c, {n: '438F80' for n, _, _ in LOOKUPS.values()})
    witnesses(
        c,
        {
            174380: '549B00',
            207621: '544300',
            208109: '1320',
            208159: '3, v178',
            208277: 'FSB_bomb',
            246811: '4 || v2 == 5',
            331044: '16) = a2',
        },
    )
    instructions(
        c,
        {
            0x49B2EC: 'mov eax, dword ptr [ebp + 8]',
            0x49B2F2: 'mov ecx, dword ptr [ebp + 0xc]',
            0x49B305: 'add ecx, 0x4c',
            0x49B308: 'call 0x549b00',
            0x4E372A: 'call 0x49bdc0',
            0x4E3819: 'je 0x4e3d3d',
            0x4E3825: 'call 0x53ee00',
            0x4E3847: 'call 0x4cbf20',
            0x4E3851: 'je 0x4e391f',
            0x4E392A: 'call 0x53f1d0',
            0x4E3A0D: 'call 0x53f250',
            0x4E3AF0: 'cmp dword ptr [eax + 0x5dc], 0xb',
            0x4E3B06: 'cmp edx, 1',
            0x4E3B09: 'je 0x4e3b6d',
            0x4E3B5D: 'call 0x544300',
            0x4E3B7F: 'call 0x5ded00',
            0x4E3B89: 'jne 0x4e3d3d',
            0x4E3B9B: 'cmp dword ptr [ecx + 0x55c], 3',
            0x4E3BA2: 'jne 0x4e3c75',
            0x4E4411: 'je 0x4e464b',
            0x4E4423: 'fld qword ptr [0x111e348]',
            0x4E4429: 'fcomp qword ptr [edx + 0x528]',
            0x4E4434: 'jne 0x4e464b',
            0x4E4446: 'call 0x49b2a0',
            0x4E4646: 'jmp 0x4e488a',
            0x4E465B: 'jne 0x4e46bb',
            0x4E466D: 'jne 0x4e46bb',
            0x4E467F: 'jne 0x4e46bb',
            0x4E4691: 'jne 0x4e46bb',
            0x4E46A3: 'jne 0x4e46bb',
            0x4E46B5: 'je 0x4e4788',
            0x4E46DC: 'je 0x4e4772',
            0x4E4798: 'jne 0x4e47ac',
            0x4E47AA: 'je 0x4e47c2',
            0x4E47B8: 'call 0x49b2a0',
            0x4E47E3: 'je 0x4e4879',
            0x4E48F5: 'call 0x49b2a0',
            0x4E492F: 'and edx, 0x27',
            0x4E494F: 'je 0x4e5687',
            0x53EE0C: 'cmp dword ptr [eax + 0x5dc], 0xb',
            0x53EE20: 'call 0x43e000',
            0x53EE2B: 'cmp dword ptr [ebp - 4], 4',
            0x53EE31: 'cmp dword ptr [ebp - 4], 5',
            0x53E8E8: 'call 0x544300',
            0x53E8FD: 'cmp dword ptr [eax + 0x55c], 3',
            0x4E5130: 'je 0x4e53ae',
            0x4E5142: 'cmp dword ptr [edx + 0x55c], 2',
            0x4E517D: 'call 0x53ee00',
            0x4E51C2: 'mov edx, dword ptr [ecx + 0x54]',
            0x4E51D1: 'mov ecx, dword ptr [eax + 0x3c]',
            0x4E51D4: 'xor ecx, dword ptr [ebp - 0x42b0]',
            0x4E52D8: 'cmp dword ptr [edx + 0x55c], 3',
            0x4E52F6: 'mov ecx, dword ptr [eax + 0x54]',
            0x4E5305: 'mov eax, dword ptr [edx + 0x3c]',
            0x4E5308: 'xor eax, dword ptr [ebp - 0x42e0]',
            0x4E53CF: 'je 0x4e550b',
            0x4E53F2: 'je 0x4e550b',
            0x4E5419: 'call 0x578250',
            0x57825A: 'cmp dword ptr [eax + 0x302c], 0',
            0x578264: 'fld dword ptr [0x107ddc8]',
            0x578276: 'call 0x56b8e0',
            0x4E543F: 'call 0x57f3b0',
            0x4E5446: 'je 0x4e550b',
            0x4E546D: 'call 0x57f3b0',
            0x4E547F: 'je 0x4e550b',
            0x57F3BA: 'mov eax, dword ptr [eax + 0xb0]',
            0x4E54CA: 'push 0x107ee58',
            0x4E54EF: 'mov eax, dword ptr [edx + 0x5c]',
            0x4E54F2: 'call eax',
            0x4E5506: 'call 0x49b2a0',
            0x5DEF65: 'call 0x5df9d0',
            0x5DEF95: 'mov byte ptr [eax + 0x18], 1',
            0x5DEF9F: 'mov dword ptr [ecx + 0x10], edx',
            0x512927: 'jle 0x51293f',
            0x512929: 'push 1',
            0x512937: 'mov ecx, dword ptr [eax + 0x2c]',
            0x51293A: 'call 0xb93290',
            0xB9329D: 'mov byte ptr [eax + 0x6b0], cl',
            0x919168: 'mov eax, dword ptr [edx + 0x1ad4]',
            0x91918A: 'jbe 0x919454',
            0x919192: 'push 0xffe60000',
            0x91919D: 'call 0xb932b0',
            0x919255: 'je 0x9192fb',
            0x9193AE: 'je 0x919454',
            0x9253DF: 'mov ecx, dword ptr [eax + 0x1ad4]',
            0x9253FC: 'jle 0x925487',
            0x925421: 'cmp dword ptr [ecx + 0x12ec], 0',
            0x925428: 'jne 0x925487',
        },
    )
    require(
        tuple(
            int(arg, 0)
            for pc, op, arg in c.asm(0x4E4270)
            if 0x4E4651 <= pc <= 0x4E47A0 and op == 'call' and arg.startswith('0x53')
        )
        == TESTS,
        'order of tests',
    )
    for fn, values in {
        0x53E870: (11, 1, 33, 164, 166, 168, 3),
        0x53E910: (24,),
        0x53E930: (12, *range(5, 21), 26),
        0x53F1D0: (12, 1),
        0x53F250: (12, 2),
        0x53ECA0: (11, 54, 56),
        0x53ECE0: (11, 53, 55, 64),
        0x544300: tuple(range(169, 187)),
    }.items():
        require(
            tuple(int(arg.split(', ')[1], 0) for _, op, arg in c.asm(fn) if op == 'cmp') == values,
            'cue selector values',
        )
    require(
        [immediate(c, pc, 0x49B2A0, 2) for pc in (0x4E4446, 0x4E47B8)] == [19, 20], 'exceptions to replacement'
    )
    for site, text in (
        (0x4E54CA, 'FSB_bomb'),
        (0x9191B1, 'FSB_illusionL'),
        (0x919289, 'Bip01 L Hand'),
        (0x91930A, 'FSB_illusionR'),
        (0x9193E2, 'Bip01 R Hand'),
        (0x925466, 'fs_ball'),
    ):
        require(string(c, site) == text, 'actor cue literal')
    reals(c, {0x4E4423: 3, 0x578264: 0.7})


def report(c, record, check):
    verify(c)
    switches = table('函式', '查鍵', 'C 行', '本段條件或去向', '6:原號', '6:替代')
    for pc, (line, when, zero) in LOOKUPS.items():
        read, labels, sites = decode(c, pc, zero)
        record(
            'gauge-lookups',
            hx(c.fn_at(pc)),
            hx(pc),
            line,
            '角色' if pc < 0x910000 else '物件+6868',
            hx(read),
            6 if labels else None,
            when,
            *(labels or (None,) * 4),
            csv(map(hx, sites)),
        )
        switches.append(row(hx(c.fn_at(pc)), hx(pc), line, when, zero or '—', csv(labels[1:]) or '—'))
    cls = classes(c, [(11, i) for i in range(1, 195)])
    for (group, n), points in product(
        [(1, 19), *[(11, i) for i in cls], *[(12, i) for i in range(1, 29)], (18, 9), (24, 1)], (2, 3)
    ):
        value = cls[n] if group == 11 else None
        test = style(group, n, value, points)
        record(
            'gauge-first',
            group,
            n,
            value,
            points,
            hx(test),
            *(first(test, False, keyed) for keyed in range(4)),
            first(test, True, 1),
        )
    rows = table('B1372', '本端', '投者列', '問 5DEF40', '追加 3:', 'FSB_bomb')
    for on, points, special, d, keyed, ok in product(range(2), (2, 3), range(2), range(4), range(4), range(2)):
        z = later(points, d, keyed, special=special, available=ok, enabled=on)
        pc = late_walk(c, points, special, d, keyed, ok, on, z)
        record(
            'gauge-later',
            on,
            points,
            special,
            d,
            keyed,
            ok,
            z.op,
            hx(pc),
            csv(z.tags),
            int(z.check),
            int(z.effect),
            hx(0x4E54F2 if z.effect else None),
        )
        if on and not special and ok and (d, keyed) in ((0, 0), (1, 1), (0, 1), (2, 0), (3, 3)):
            rows.append(row(points, d, keyed, z.op, csv(z.tags) or '—', int(z.effect)))
    document(
        'cues',
        '第一個 6:19 不換，後面卻能有兩個 3:15',
        [
            [
                '## 15 個查鍵點用同一列',
                '',
                '`438F80` 逐次都傳 **C+1256 指向的首鍵**，最後兩處先從物件 +6868 取 C。前提有到達所列分支，不是動作看到就一定會問。取 [A24](gauge-relay.md) 比對，**不是操作者 A60 或另一張 A36**。重新解碼 11 組三個相等跳、預設跳和目的地三個 push；其餘 4 處另核呼點。',
                *switches,
                '',
                '* `4E2E80` 是 `4E372A` 已交[選解](assist-aim.md)後。給 B1304 有解，前面三項都沒中，11:1 且非 air、兩分到 `4E3CB2`，可排 `6:9 / 27 / 28 / 29`。11:2 沒有這一項。`5137E0` 的 a3=51 不走 71…74。',
                '* `512920` 後 `B9329D` 寫 P44 所指物件 +1712 的 byte。`919040` 的兩條資源名是 `FSB_illusionL/R`，另見 `Bip01 L/R Hand`。`925330` 還要 I4844=0 才到 `fs_ball`。只指這些條件呼點，不推出必然繪製。',
            ],
            [
                '## 4E4270 先決定一筆 6',
                '',
                '`49B2A0` 將 0、兩個數交 L+76，不在這裡保證播放。相等臂、未早退。`gauge-first` 給開關開，列組 11 的 194 個比較格（不是都能選），另抽其他組。按以下順序：',
                '',
                '1. `4E4446` 前的 [B1344 且 B1320 < 3](assist-records.md) → **19**，跳過兩個替代點。並不先查本人。',
                '2. `53EE00` 組 11 類 4/5、12:1、12:2、12:5…20 或 26、組 24、組 11 號 1/33/164/166/168/169…186 且三分，任一真 → 15 可換。',
                '3. `53ECE0 / 53ECA0` 組 11 號 53/55/64 或 54/56 → **20** 不換。其餘 → 14 可換。',
                '',
                '1:19 的[窗內](gauge-series.md)仍是 19。恰三、投者列 2 時卻是 **31**。',
            ],
            [
                '## 追加的 3 看兩處',
                '',
                'F=0、A4 開，一般 1:19、P32=0。先有 `4E48F5` 的 `3:0`（非零隊 `3:2`）。下表從 `4E510F` 起，不重列它。`本端` 是這台的 A84 XOR A60，`投者列` 是用投者的鍵問 A24。',
                *rows,
                '',
                '* 二分時 6…9；若 **此刻** `53EE00` 真改 10…13。三分時 14…17。`5DEF40` 查到節點才寫 +24、+16。作用 1…3 在二分另排 `3:15, 3:10`，三分只追加 `3:10`。這段不要求是投者本人。',
                '* `4E53EB` 查投者列非零先問 `578250`；兩次 `57F3B0` 取 +176 都有，再到 `FSB_bomb` 和 `4E5506` 的 `3:15`。所以二分可有**兩筆 15**。表給兩讀都成功，`gauge-later` 另給首讀空。',
                '* 與 [6603 的加分圖](gauge-hud.md)分開。這一段沒讀第八欄，也不是看到特效就已經加分。',
            ],
        ],
        check,
    )
