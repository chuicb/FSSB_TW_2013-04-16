"""4C8F20 ≠ 4CBF20. Separate the float threshold, v97 write and the later 53F300 override."""

from itertools import product
from typing import NamedTuple

from client import instructions, require, row, single, table
from creation_ui import witnesses
from jumper_probe import document
from passing_probe import CHAR, slots
from passing_skills import draw
from steal_draw import clock_import
from steal_probe import number
from step_probe import reals

TABLES = {
    'jumper-limits': 'input flag6AF4 L997 adjusted effective',
    'jumper-draw': 'effective odd cut count first last',
    'jumper-cut': 'effective odd raw x cut passed',
    'jumper-again': 'B1376 initialRaw C2412 C2413 retryRaw first1360 recheck after1360 list equal',
}


class Limit(NamedTuple):
    adjusted: float
    effective: float


def limits(value, enabled=False, l997=0):
    """None for a missing L. All inputs finite and in the single-precision range."""
    h = single(value)
    if enabled and l997 == 0:
        h = single(h * 0.7)
    return Limit(h, max(h, single(4.9)))


def compare(effective, odd, raw):
    # No single-precision spill after the subtraction at 4C8FC6.
    h = single(effective)
    x = draw(raw)
    return x >= 100 - h if odd else x < h or h == 100


class Result(NamedTuple):
    first: int
    recheck: str
    final: int

    @property
    def tag(self):
        return 'success' if self.final > 0 else 'fail'


def resolve(token, value, samples, *, again=False, clear=False, enabled=False, l997=0):
    """Game.v97, then 53F300 on the local 11:3 arm. samples yields independent (odd, raw) probes."""

    def apply(h):
        sample = next(samples, None)
        require(sample is not None, 'missing 4C8F20 sample')
        return token if compare(limits(h, enabled, l997).effective, *sample) else 0

    first = apply(value)
    if again:
        return Result(first, '再抽', apply(80))
    return Result(first, '清零', 0) if clear else Result(first, '保留', first)


def verify(c):
    slots(c, CHAR, {97: 0x4CBED0})
    require(clock_import(c) == (0xF636F8, 0xE0D6FA), 'GetTickCount name')
    instructions(
        c,
        {
            0x4C8F29: 'cmp dword ptr [0x11b6af4], 0',
            0x4C8F30: 'je 0x4c8f64',
            0x4C8F35: 'cmp dword ptr [eax + 0x5cc], 0',
            0x4C8F3C: 'je 0x4c8f64',
            0x4C8F47: 'mov al, byte ptr [edx + 0x3e5]',
            0x4C8F56: 'jne 0x4c8f64',
            0x4C8F58: 'fld dword ptr [ebp + 8]',
            0x4C8F5B: 'fmul qword ptr [0x107d9d0]',
            0x4C8F61: 'fstp dword ptr [ebp + 8]',
            0x4C8F64: 'mov ecx, dword ptr [0x11b1234]',
            0x4C8F6A: 'call 0xb0f600',
            0x4C8F72: 'fild dword ptr [ebp - 0x18]',
            0x4C8F75: 'fdiv qword ptr [0x111e360]',
            0x4C8F7B: 'fstp dword ptr [ebp - 0xc]',
            0x4C8F7E: 'fld dword ptr [ebp - 0xc]',
            0x4C8F81: 'fmul qword ptr [0x107ddb0]',
            0x4C8F87: 'fstp dword ptr [ebp - 8]',
            0x4C8F8A: 'call 0x49d800',
            0x4C8F8F: 'fld dword ptr [ebp + 8]',
            0x4C8F92: 'fcompp',
            0x4C8F96: 'test ah, 5',
            0x4C8F99: 'jp 0x4c8fa3',
            0x4C8F9B: 'call 0x49d800',
            0x4C8FA0: 'fstp dword ptr [ebp + 8]',
            0x4C8FA3: 'fld dword ptr [ebp + 8]',
            0x4C8FA6: 'fstp dword ptr [0x11b602c]',
            0x4C8FB0: 'call dword ptr [0x106d110]',
            0x4C8FB8: 'mov ecx, 2',
            0x4C8FBD: 'div ecx',
            0x4C8FC1: 'je 0x4c8fde',
            0x4C8FC3: 'fld dword ptr [ebp + 8]',
            0x4C8FC6: 'fsubr qword ptr [0x107ddb0]',
            0x4C8FCC: 'fld dword ptr [ebp - 8]',
            0x4C8FCF: 'fcompp',
            0x4C8FD3: 'test ah, 1',
            0x4C8FD6: 'jne 0x4c8fdc',
            0x4C8FD8: 'mov byte ptr [ebp - 1], 1',
            0x4C8FDC: 'jmp 0x4c9003',
            0x4C8FDE: 'fld dword ptr [ebp + 8]',
            0x4C8FE1: 'fld dword ptr [ebp - 8]',
            0x4C8FE4: 'fcompp',
            0x4C8FE8: 'test ah, 5',
            0x4C8FEB: 'jnp 0x4c8fff',
            0x4C8FED: 'fld dword ptr [ebp + 8]',
            0x4C8FF0: 'fld qword ptr [0x107ddb0]',
            0x4C8FF6: 'fucompp',
            0x4C8FFA: 'test ah, 0x44',
            0x4C8FFD: 'jp 0x4c9003',
            0x4C8FFF: 'mov byte ptr [ebp - 1], 1',
            0x4C9003: 'mov al, byte ptr [ebp - 1]',
            0x49D803: 'fld dword ptr [0x107e5d0]',
            0xB0F613: 'mov ecx, dword ptr [eax + 4]',
            0xB0F616: 'imul ecx, ecx, 0x343fd',
            0xB0F61C: 'add ecx, 0x269ec3',
            0xB0F628: 'sar edx, 0x10',
            0xB0F631: 'and eax, 0x7fff',
            0xB0F63F: 'mov dword ptr [ecx + 4], edx',
            0x4CBED7: 'movzx eax, byte ptr [ebp + 8]',
            0x4CBEDD: 'je 0x4cbeff',
            0x4CBEF1: 'mov edx, dword ptr [edx + 0x560]',
            0x4CBEF7: 'mov dword ptr [ecx + 0x550], edx',
            0x4CBEFD: 'jmp 0x4cbf12',
            0x4CBF08: 'mov dword ptr [ecx + 0x550], 0',
            0x579ACB: 'mov byte ptr [eax + 0x96c], 0',
            0x579AD8: 'mov byte ptr [ecx + 0x96d], 0',
            0x53F30A: 'movzx ecx, byte ptr [eax + 0x96c]',
            0x53F313: 'je 0x53f33d',
            0x53F316: 'fld dword ptr [0x107e560]',
            0x53F322: 'call 0x4c8f20',
            0x53F333: 'mov eax, dword ptr [edx + 0x184]',
            0x53F339: 'call eax',
            0x53F33B: 'jmp 0x53f35e',
            0x53F340: 'movzx edx, byte ptr [ecx + 0x96d]',
            0x53F349: 'je 0x53f35e',
            0x53F354: 'mov dword ptr [ecx + 0x550], 0',
            0xA47255: 'call 0xaeaa00',
            0xA47269: 'mov dword ptr [ebp - 0x4028], 0x2710',
            0xA4727F: 'mov dword ptr [eax + 0x68], ecx',
            0xA3531D: 'mov dword ptr [eax + 0x560], ecx',
        },
    )
    witnesses(
        c,
        {
            195992: '& *(this + 371) != 0 && *(_BYTE *)(*(this + 371) + 997) == 0 )',
            195993: 'a2 = a2 * 0.7;',
            195994: 'v3 = (double)sub_B0F600(dword_11B1234) / 32767.0;',
            195995: 'v4 = v3 * 100.0;',
            195996: 'if ( a2 < sub_49D800() )',
            195998: 'flt_11B602C = a2;',
            196000: 'if ( GetTickCount() % 2 != 0 )',
            196001: 'return v4 >= 100.0 - a2;',
            196002: 'if ( v4 < (double)a2 || 100.0 == a2 )',
            197232: '*(_DWORD *)(*(this + 372) + 1360) = *(_DWORD *)(*(this + 372) + 1376);',
            197234: '*(_DWORD *)(*(this + 372) + 1360) = 0;',
            246969: 'if ( *(_BYTE *)(this + 2412) != 0 )',
            246971: 'v2 = sub_4C8F20((_DWORD *)this, 80.0);',
            246974: 'else if ( *(_BYTE *)(this + 2413) != 0 )',
            246976: '*(_DWORD *)(*(_DWORD *)(this + 1488) + 1360) = 0;',
            277906: '*(_BYTE *)(this + 2412) = 0;',
            277907: '*(_BYTE *)(this + 2413) = 0;',
            839257: 'v3 = 10000;',
            839258: '*(this + 26) = v3;',
            831020: '*(_DWORD *)(v25[34] + 1376) = v46;',
        },
    )
    reals(
        c,
        {
            0x4C8F5B: 0.7,
            0x4C8F75: 32767,
            0x4C8F81: 100,
            0x4C8FC6: 100,
            0x4C8FF0: 100,
            0x49D803: 4.9,
            0x53F316: 80,
        },
    )


def report(c, record, check):
    verify(c)
    values = set()
    for v, e, l in product((-1, 0, 2, 2.5, 3, 3.5, 4, 4.5, 4.9, 5, 5.5, 80, 100, 101), range(2), (None, 0, 1)):
        adjusted, h = limits(v, e, l)
        record('jumper-limits', number(v), e, l if l is not None else '無', number(adjusted), number(h))
        values.add(h)
    rows = []
    for h, odd in product(sorted(values), range(2)):
        accepted = [r for r in range(32768) if compare(h, odd, r)]
        a, b = accepted[0], accepted[-1]
        require(b - a + 1 == len(accepted), 'contiguous accepted draws')
        cut = 100 - h if odd else h
        details = (number(h), odd, format(cut, '.12g'), len(accepted), a, b)
        record('jumper-draw', *details)
        if h in (single(4.9), 5, 5.5, 56, 80):
            rows.append(row(*details))
        for r in sorted(r for r in {0, a - 1, a, b, b + 1, 32767} if 0 <= r <= 32767):
            record('jumper-cut', *details[:2], r, number(draw(r)), details[2], int(compare(h, odd, r)))
    for k, raw, a, b in product((0, 10000), (0, 32767), range(2), range(2)):
        for r in (0, 32767) if a else (None,):
            x = resolve(k, 5, iter(((0, raw), (0, r))), again=a, clear=b)
            record('jumper-again', k, raw, a, b, r if a else '', *x, x.tag, int(k == x.final))
    document(
        'draw',
        '輸入 2 和輸入 4.5 為何相同？',
        [
            [
                '## 先抽，再補下限',
                '',
                '從[這三處](jumper-attempt.md)進 `4C8F20`。若 `11B6AF4` 開、C+1484 指向 L 且 L+997=0，先乘 double .7 寫回單精度。抽 `11B1234 → B0F600` 的 15 位回值 r，`x=f(f(r/32767)×100)`。**然後**小於 `49D800` 才改為 4.9f，存 `11B602C`。未見上夾，輸入 0 也補。',
                '',
                '* `4C8FB0` 經 PE 匯入表核對 `GetTickCount`。設最後 h。偶數：x<h 或 h=100；奇數：x≥100−h，`4C8FC6` 後直接比，沒看到先存 float。與[4CBF20](steal-draw.md)的非正值和減後存回都不同。只按可見的單精度存點做有限數對照。',
                '* 下表枚舉 r=0…32767。`jumper-limits` 的 80 來自下段，0、負值、100 以上是單測函式的反例。`jumper-cut` 保留邊界內外。**不是**實際權重、互相獨立或均勻抽樣的證明。',
                *table('h', '奇', '比較值', '可過幾個', '首', '末'),
                *rows,
            ],
            [
                '## 先寫一欄，再改一次？',
                '',
                '1. [6602](scoring.md) 的第二欄來自 H+104，第一個 `AEAA00` 回 0 才代 10000；`A3531D` 寫 B+1376=k。這一條正常給正數。**不是**說 k 恆為 10000。`AEAA00` 與上面的 `B0F600` 是兩個位置。',
                '2. Game 的 C.v97 `4CBED0`：真寫 B+1360=k，假寫 0。Practice 不用這張表。`49CF59 → 53F300` 仍可改：C+2412 非零，**用 80 重新做** `4C8F20 → v97`；否則 +2413 非零清 B+1360。前者優先，非兩次取優。`579A00` 兩個 byte 初置 0，不推定誰會開。',
                '3. `jumper-again` 固定偶、輸入 5、不乘 .7。最後正才取 success，角色[到期](jumper-expiry.md)看與 k 相等。k=0 是刻意拆開兩個條件，不是上述 6602 的產出。',
            ],
        ],
        check,
    )
