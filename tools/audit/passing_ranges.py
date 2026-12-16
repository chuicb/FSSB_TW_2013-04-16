"""Join the observed script entry to Game.v1/v13, and check both copies of the four-way distance fork."""

from itertools import product
from math import hypot, isfinite, tau
from struct import pack, unpack

from client import instructions, require, row, single, table
from creation_ui import witnesses
from opening_probe import compact, float32, sites, slot, string
from passing_probe import CHAR, document, hx, ins, literal, slots

TABLES = {
    'passing-config': 'file name pushVA parseVA storeVA L offset type value',
    'passing-routes': 'caller kind K1 rank comparison target callVA',
    'passing-ranges': 'K p length twice t point delta d target',
}
FILE = 'script/logicedit.bml'
STORES = (0x47E299, 0x47E37F, 0x47E48A, 0x47E5A7, 0x47E6CA, 0x47E7ED, 0x47E91B, 0x47EA3E, 0x47EB61)
SHORT, MIDDLE, LONG, FAR = 0x4A6430, 0x4AEA80, 0x4AC950, 0x4A9EF0
# The order is the physical order of E8 sites within each arm, not the comparison order.
ROUTES = (MIDDLE, FAR, SHORT, MIDDLE, LONG, FAR, SHORT)
TESTS = ('2ℓ<d<t', 'd≥t', '餘', '2ℓ<d<12', '12<d<18', 'd>18', '餘')


def horizontal(delta):
    x, _, z = delta
    return hypot(x, z)


def threshold(p):
    """4B28C0; finite examples, including the final binary32 store."""
    return single(max(single(8.2), 11.5 - (100.0 - single(p)) * single(0.05)))


def route(layout, p, d, length):
    require(isfinite(d) and d >= 0 and isfinite(length) and length >= 0, 'pass distance')
    if layout == 1:
        if d >= threshold(p):
            return FAR
        return MIDDLE if d > length * 2 else SHORT
    if d < 12 and d > length * 2:
        return MIDDLE
    if 12 < d < 18:
        return LONG
    if d > 18:
        return FAR
    return SHORT


def neighbor(x, delta):
    require(x > 0 and delta in (-1, 0, 1), 'positive float neighbor')
    return float32(unpack('<I', pack('<f', x))[0] + delta)


def config(c, sc):
    require(
        sc.digests[FILE] == '083e88af50d8ceb1f403e1091c0fcf874269aae06cb598ded9bc08dffb623a3e', 'LogicEdit.bml'
    )
    require((string(c, 0x47E113) + '/' + string(c, 0x47E134)).lower() == FILE, '47E0B0 lookup')
    root = sc.game_config[FILE]
    require(root.tag == 'root', 'LogicEdit root')
    paths = sites(c, 0x47E0B0, 0x47EF40)[:9]
    conversions = sites(c, 0x47E0B0, 0x58DFC0)
    for i, (call, read, store) in enumerate(zip(paths, conversions, STORES, strict=True)):
        name = string(c, call - 5, True)
        key = name.removeprefix('./root/')
        require(key != name and len(root.findall(key)) == 1, name)
        v = single(root.findtext(key))
        _, op, z = ins(c, store)
        require(call < read < store and (i == 8 or store < paths[i + 1]), key)
        if i == 6:
            require(op == 'mov' and z.endswith('+ 0x18], eax') and int(v) == v, key)
        else:
            expected = ' + ' + (str(i * 4) if i < 3 else hex(i * 4)) if i else ''
            require(op == 'fstp' and z.endswith(expected + ']') and z.startswith('dword ptr [e'), key)
        yield key, call - 5, read, store, i * 4, 'i' if i == 6 else 'f', v


def verify(c):
    slot(c, 'Game', 1, 0xA0C6D0)
    slot(c, 'Game', 13, 0xA0B870)
    slots(c, CHAR, {59: 0x483E70, 35: 0x47C800})
    instructions(
        c,
        {
            0xA0C892: 'add ecx, 0x8c',
            0xA0C898: 'call 0x47e030',
            0x47E03A: 'call 0x47e0b0',
            0x47E166: 'cmp dword ptr [0x11b67f0], 1',
            0x47E185: 'call 0x58e1d0',
            0x47E910: 'call 0xfe0cf0',
            0x47E91B: 'mov dword ptr [ecx + 0x18], eax',
            0x47EA3E: 'fstp dword ptr [edx + 0x1c]',
            0x47EB61: 'fstp dword ptr [eax + 0x20]',
            0xA0BF54: 'add ecx, 0x8c',
            0xA0BF5A: 'push ecx',
            0xA0BF7F: 'mov edx, dword ptr [ecx + 0x28]',
            0xA0BF8A: 'mov eax, dword ptr [edx + 0xec]',
            0xA0BF90: 'call eax',
            0x483EA3: 'mov dword ptr [eax + 0x5d4], ecx',
            0x483F75: 'mov eax, dword ptr [edx + 0x5d4]',
            0x483F7B: 'fld dword ptr [eax + 0x10]',
            0x483F7E: 'fdiv qword ptr [0x107e408]',
            0x483F87: 'fstp dword ptr [ecx + 0x678]',
            0x53A524: 'call 0x477f30',
            0x53A529: 'fldz',
            0x53A52B: 'fstp dword ptr [ebp - 8]',
            0x53A531: 'call 0x487d10',
            0x53A539: 'fstp dword ptr [edx]',
            0x53A53E: 'call 0x487d60',
            0x53A574: 'call 0x477f30',
            0x53A579: 'fldz',
            0x53A57B: 'fstp dword ptr [ebp - 8]',
            0x53A581: 'call 0x487d10',
            0x4CDD84: 'call 0x53a510',
            0x4CDE95: 'cmp dword ptr [ebp - 0x68], 1',
            0x4CDEA8: 'fild dword ptr [ecx + 0x40]',
            0x4CDEAF: 'call 0x4b28c0',
            0x4CDEC0: 'fcompp',
            0x4CDEC7: 'jne 0x4cdefa',
            0x4CDED2: 'fld dword ptr [eax + 0x1c]',
            0x4CDED5: 'fadd st(0), st(0)',
            0x4CDEDA: 'fcompp',
            0x4CDEE1: 'jne 0x4cdefa',
            0x4CDF00: 'fcompp',
            0x4CDF04: 'test ah, 0x41',
            0x4CDF07: 'jp 0x4cdf1b',
            0x4CDF33: 'fcomp qword ptr [0x107e660]',
            0x4CDF3E: 'jp 0x4cdf6c',
            0x4CDF49: 'fld dword ptr [edx + 0x1c]',
            0x4CDF4C: 'fadd st(0), st(0)',
            0x4CDF51: 'fcompp',
            0x4CDF58: 'jne 0x4cdf6c',
            0x4CDF6F: 'fcomp qword ptr [0x107e660]',
            0x4CDF7A: 'jne 0x4cdf9e',
            0x4CDF7F: 'fcomp qword ptr [0x107e658]',
            0x4CDF8A: 'jp 0x4cdf9e',
            0x4CDFA1: 'fcomp qword ptr [0x107e658]',
            0x4CDFAC: 'jne 0x4cdfc0',
            0x4CE004: 'cmp dword ptr [ebp - 0x70], 1',
            0x4CE017: 'fild dword ptr [eax + 0x40]',
            0x4CE01E: 'call 0x4b28c0',
            0x4CE041: 'fld dword ptr [edx + 0x1c]',
            0x4CE0A2: 'fcomp qword ptr [0x107e660]',
            0x4CE0B8: 'fld dword ptr [ecx + 0x1c]',
            0x4CE0DE: 'fcomp qword ptr [0x107e660]',
            0x4CE0EE: 'fcomp qword ptr [0x107e658]',
            0x4CE110: 'fcomp qword ptr [0x107e658]',
            0x4B28C7: 'fsubr qword ptr [0x107ddb0]',
            0x4B28CD: 'fmul qword ptr [0x107e6e0]',
            0x4B28D3: 'fsubr qword ptr [0x107e6d8]',
            0x4B28D9: 'fcomp qword ptr [0x107e6d0]',
            0x4B28E4: 'jp 0x4b28f0',
            0x4B28E6: 'fld dword ptr [0x107e6cc]',
            0x4B2905: 'fstp dword ptr [ebp - 4]',
            0x4B25FD: 'call 0x53a510',
            0x4B2756: 'call 0x4b28c0',
        },
    )
    witnesses(
        c,
        {
            813816: 'v47 + 35',
            165255: '373',
            165270: '6.28318',
            162500: 'LogicEdit.bml',
            162696: 'pass_length',
            162718: 'v69[7]',
            162745: 'v69[8]',
            288720: 'atof',
            198212: 'v19 >',
            244629: '0.0',
            244645: '0.0',
        },
    )
    require(
        [
            literal(c, p)[3]
            for p in (
                0x483F7E,
                0x4B28C7,
                0x4B28CD,
                0x4B28D3,
                0x4B28D9,
                0x4B28E6,
                0x4CDF33,
                0x4CDF6F,
                0x4CDF7F,
                0x4CDFA1,
            )
        ]
        == [tau, 100, single(0.05), 11.5, single(8.2), single(8.2), 12, 12, 18, 18],
        'distance thresholds',
    )


def routes(c, record):
    for fn, start, kinds in [(0x4CD8B0, 0x4CDE95, ('3/7', '2')), (0x4B14C0, 0x4B2756, ('0/1',))]:
        calls = [
            (pc, int(z, 0))
            for pc, o, z in c.asm(fn)
            if pc >= start and o == 'call' and z.startswith('0x') and int(z, 0) in ROUTES
        ]
        require(tuple(t for _, t in calls) == ROUTES * len(kinds), hx(fn))
        for i, (pc, t) in enumerate(calls):
            j = i % 7
            k = int(j < 3)
            kind = kinds[i // 7]
            record('passing-routes', hx(fn), kind, k, j + 1 if k else j - 2, TESTS[j], hx(t), hx(pc))
            if fn == 0x4CD8B0 and i < 7:
                yield row('1' if k else '非 1', TESTS[j], hx(t), hx(pc), hx(calls[i + 7][0]))


def report(c, sc, record, check):
    verify(c)
    data = list(config(c, sc))
    config_rows = []
    for key, q, r, w, off, ty, x in data:
        record('passing-config', FILE, key, hx(q), hx(r), hx(w), 140 + off, off, ty, compact(x))
        config_rows.append(row(off, key, compact(x), ty, hx(q), hx(w)))
    length = data[7][-1]
    require(data[7][0] == 'pass/pass_length' and length == 4, 'pass_length')
    samples = []
    for layout, p in product((0, 1, 2), (0, 34, 50, 100)):
        t = threshold(p)
        for label, x in [('2ℓ', length * 2), ('t', t), ('12', 12), ('18', 18)]:
            triplet = []
            for delta in (-1, 0, 1):
                d = neighbor(x, delta)
                result = hx(route(layout, p, d, length))
                record(
                    'passing-ranges',
                    layout,
                    p,
                    compact(length),
                    compact(2 * length),
                    compact(t) if layout == 1 else '',
                    label,
                    delta,
                    compact(d),
                    result,
                )
                triplet.append(result)
            if p == 50 and layout != 0 and (label == '2ℓ' or (label == 't') == (layout == 1)):
                samples.append(row(layout, label, compact(x), *triplet))
    sections = [
        [
            '## 角色 +1492 到底指哪裡？',
            '',
            '`Game.v1 A0C6D0` L814041 以 L+140 呼 `47E030 → 47E0B0`。`Game.v13 A0B870` 在 `A0BF54` 把同一位移的**地址**給 P+40 所指角色 v59。`483EA3` 存在 C+1492。下列位移相對這個地址，不是相對 C。',
            '',
            '`47E113 / 47E134` 指向 script、LogicEdit.bml，讀者另傳 `11B67F0==1`。比對 `script.pak` 的 `logicedit.bml`，不假定包內版本必定生效。以下要求每個 UTF-16 路徑在該檔各命中一次；`58DFC0 → 58E060` 有字串轉數值，i 欄另有 `47E910`。',
            *table('偏移', 'root 下路徑', '包內值', '型', 'XPath VA', '寫入'),
            *config_rows,
            '',
            '`pass_length` 讓兩倍長度 **2ℓ=8**。`pass_velocity` 節點為 20，並不是下文按 P+64 算的分母。`483F7B…87` 還以 +16 除 2π 得 C+1656 初值，會在[部分傳球延後量](passing-short.md)出現。',
        ],
        [
            '## 量的是 XZ，分支是嚴格比較',
            '',
            '`53A510` L244628–244636 是前向量減後向量，第二軸清零，量長寫到最後參數，再正規化。`53A560` 同樣清零，儘管 C 寫 void，長度留在 x87。此表是 `4CD8B0` 的 **d**，不是後面 `53B2E0` 再查的 **D**。',
            '',
            't 僅 K=1 時使用，`4B28C0(p)` 約為 `max(8.2,11.5 − (100−p)×0.05)`，p 從 P+64 整數轉 float。`passing-routes.tsv` 包含 `4B14C0` 的 0/1 臂，以下只列[指定傳球的 2、3、7](passing-skills.md)。',
            *table('K', '有限值', '目標', '3/7 呼叫', '2 呼叫'),
            *routes(c, record),
            '',
            'p=50，x 兩側取相鄰的 binary32，並非任意加減小數。K≠1 的 12、18 **都回到 `4A6430`**；K=1 恰 t 走 `4A9EF0`。',
            *table('K', '切點', 'x', '前一值', '恰 x', '後一值'),
            *samples,
        ],
    ]
    document('ranges', '傳球長度、能力門檻與 12／18 兩個等號', sections, check)
