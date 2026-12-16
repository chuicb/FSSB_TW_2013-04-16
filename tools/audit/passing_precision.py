"""Numerical witnesses for the short real operands, not a transport or message encoder."""

from struct import pack, unpack

from client import instructions, require, row, single, table
from creation_ui import witnesses
from opening_probe import compact, float32
from passing_flight import seconds, speed
from passing_probe import document
from passing_ranges import SHORT
from passing_receiver import elapsed
from passing_timing import LISTS, adjusted

TABLES = {
    'passing-real': 'sample f exponent word value difference',
    'passing-precision': 'list changed field f word value elapsed atF atWord',
}


def word(x):
    """Low word stored from the 9A7F70 result. There is no saturation step at the top."""
    bits = unpack('<I', pack('<f', x))[0]
    e = ((bits >> 23) & 255) - 127
    if e < -7:
        return 0
    return (((bits >> 31) << 15) | ((e + 7) << 11) | ((bits & 0x7FFFFF) >> 12)) & 65535


def value(w):
    require(0 <= w <= 65535, 'one word')
    if w == 0:
        return 0.0
    bits = ((w >> 15) << 31) | ((((w & 0x7FFF) >> 11) - 7 + 127) << 23) | ((w & 2047) << 12)
    return float32(bits)


def verify(c):
    instructions(
        c,
        {
            0x9A7F7C: 'and eax, 0x80000000',
            0x9A7F81: 'shr eax, 0x1f',
            0x9A7F8A: 'and ecx, 0x7f800000',
            0x9A7F90: 'shr ecx, 0x17',
            0x9A7F93: 'sub ecx, 0x7f',
            0x9A7F9C: 'and edx, 0x7fffff',
            0x9A7FA5: 'mov eax, 1',
            0x9A7FAA: 'shl eax, 1',
            0x9A7FAC: 'shl eax, 1',
            0x9A7FAE: 'lea ecx, [eax + eax - 1]',
            0x9A7FB8: 'neg edx',
            0x9A7FBA: 'cmp dword ptr [ebp - 0xc], edx',
            0x9A7FBD: 'jge 0x9a7fc3',
            0x9A7FBF: 'xor eax, eax',
            0x9A7FC6: 'shl eax, 0xf',
            0x9A7FCC: 'add ecx, dword ptr [ebp - 4]',
            0x9A7FCF: 'shl ecx, 0xb',
            0x9A7FD2: 'or eax, ecx',
            0x9A7FD7: 'sar edx, 0xc',
            0x9A7FDA: 'or eax, edx',
            0xA242C0: 'call 0x9a7f70',
            0xA242C5: 'mov word ptr [ebp - 0x403c], ax',
            0xA424BA: 'mov eax, 1',
            0xA424BF: 'shl eax, 1',
            0xA424C1: 'shl eax, 1',
            0xA424C3: 'lea ecx, [eax + eax - 1]',
            0xA424CE: 'and edx, 0x8000',
            0xA424D4: 'sar edx, 0xf',
            0xA424DE: 'and eax, 0x7fff',
            0xA424E3: 'sar eax, 0xb',
            0xA424E6: 'sub eax, dword ptr [ebp - 4]',
            0xA424F0: 'call 0xa432c0',
            0xA424F5: 'lea ecx, [eax + eax - 1]',
            0xA424F9: 'and esi, ecx',
            0xA42502: 'test edx, edx',
            0xA42504: 'jne 0xa4250a',
            0xA42506: 'fldz',
            0xA4250D: 'shl eax, 0x1f',
            0xA42513: 'add ecx, 0x7f',
            0xA42516: 'shl ecx, 0x17',
            0xA4251E: 'shl edx, 0xc',
            0xA42521: 'or eax, edx',
            0xA42526: 'fld dword ptr [ebp - 0xc]',
            0xA432C3: 'mov eax, 1',
            0xA51F27: 'call 0x9a7f70',
            0xA51F41: 'movzx edx, word ptr [ebp - 0x4040]',
        },
    )
    witnesses(
        c,
        {
            761734: '0x7F800000u',
            761735: '>= 0',
            761736: '>> 12',
            837018: 'A432C0',
            837020: '<< 23',
            837022: '0.0',
            837545: '1024',
        },
    )
    shifts = [(op, arg) for pc, op, arg in c.asm(0xA432C0) if 0xA432C8 <= pc < 0xA432DC]
    require(shifts == [('shl', 'eax, 1')] * 10, 'mantissa mask')
    require(all(word(value(w)) == w for w in range(1 << 16)), 'word identity')


def sample_times(times, changed, g):
    d, take = (4.05, 10) if changed else (6.75, 1)
    t = seconds(d, speed(SHORT, 2, 50, 0, changed))
    (a,), (b,) = times[9, 51, g], times[7, take, g]
    return t, adjusted(t, 0, a.returned, b.returned)


def report(c, times, record, check):
    verify(c)
    rows = []
    examples = []
    for label, x in [
        ('零', 0),
        ('太小', -1 / 256),
        ('正界', 1 / 128),
        ('負界', -1 / 128),
        ('正界下一格', 2049 / 262144),
        ('係數', 0.1),
        ('一', 1),
        ('距離', 4.05),
        ('較大', 511.875),
        ('越界示意', 512),
    ]:
        f = single(x)
        w = word(f)
        v = value(w)
        exp = ((unpack('<I', pack('<f', f))[0] >> 23) & 255) - 127
        record('passing-real', label, compact(f), exp, f'{w:04X}', compact(v), v - f)
        rows.append(row(label, compact(f), f'{w:04X}', compact(v)))
    for changed in (1, 0):
        for g in LISTS:
            for field, f in zip(('T', 'U'), sample_times(times, changed, g), strict=True):
                w = word(f)
                v = value(w)
                full = short = None
                if field == 'U':
                    full = int(elapsed(True, 0, f, f)[0])
                    short = int(elapsed(True, 0, f, v)[0])
                    examples.append(
                        row(g, '換' if changed else '原', compact(f), f'{w:04X}', compact(v), full, short)
                    )
                record(
                    'passing-precision',
                    g,
                    changed,
                    field,
                    compact(f),
                    f'{w:04X}',
                    compact(v),
                    compact(f) if field == 'U' else '',
                    full,
                    short,
                )
    document(
        'precision',
        '同一次代值，兩種實數精度',
        [
            [
                '## `w` 不是 IEEE binary16',
                '',
                '在[三個動作](passing-relay.md)的這些位置，`9A7F70` 先拆 binary32 的符號、指數和尾數。E 是指數欄減 127。E < −7 回 0；其餘把符號移到第 15 位、E+7 左移 11、原尾數右移 12，再做 OR，取低 16 位（`A242C5`）。**不是四捨五入**。',
                '',
                '`A424B0` 把零字當 0；其餘按一個符號位、四個指數位（偏移 7）和十一個尾數位還原。`A432C0` 的十次左移使 L837018 遮罩為 2047。`9A7F70` 沒有在 E=8 以上飽和。下表最後一列只驗算位元，不假定動作會用該值。',
                *table('代值', 'f', 'w hex', '讀回'),
                *rows,
                '',
                '因此 **+1/128 與 0 合併，−1/128 卻保留**。逐一代入全部 65,536 個短值，先讀回再取短值都回到自己；反方向一般不成立。這也說明 `1018` 的兩次轉換，在兩次旗標都開、欄值沒有其他改寫的前提下，數值代式可保留原短值。',
            ],
            [
                '## 對接者嚴格大於的影響',
                '',
                '以[六人例](passing-example.md)的 `1003` 第 9 欄 U 為門檻（第 8、10 欄是 W、T）。只改門檻的表示，**兩邊同樣讓 +1832 從 0 加到原 f**，重算 `51A3E0`。末兩欄 1 代表通過該比較；沒有假設真實幀率或兩台機器時間一致。',
                *table('表', '目標', '原 U', 'w hex', '讀回', '與原值比', '與讀回比'),
                *examples,
                '',
                '`passing-precision.tsv` 另列 T；它不是[接者](passing-receiver.md)這個比較式的右值。以上是兩份確定輸入的靜態反例，不推定本版的旗標值或協商方式。',
            ],
        ],
        check,
    )
