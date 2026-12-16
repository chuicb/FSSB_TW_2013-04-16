"""Flag provenance, conditional thresholds and guards around the optional a3=7 arm."""

from itertools import product

from client import instructions, require, row, single, table
from creation_ui import witnesses
from opening_probe import compact, string
from passing_probe import CHAR, document, hx, ins, literal, slots

TABLES = {
    'passing-flags': 'array slot mode bit P readVA loadVA setVA shopRow name',
    'passing-upgrades': 'S54 S55 S56 normal testINI index',
    'passing-tests': 'arg1 odd raw x threshold accepted',
    'passing-types': 'S19 C1428 draw global6A30 F74 extra called4CBF20 called4B0AA0 kind',
    'passing-guards': 'distance3 distanceXZ angle radius arc inside',
    'passing-flash': 'd blocked state zone facing test4B0AA0',
}
READS = {
    'S14': 0x4CE3A7,
    'S19': 0x4CDDB5,
    'S24': 0x4CE1A0,
    'S28': 0x4CE389,
    'S32': 0x4B20AD,
    'S37': 0x4864A6,
    'S38': 0x4CE3D9,
    'S47': 0x4B23A2,
    'S48': 0x4B24ED,
    'S49': 0x4B255B,
    'S50': 0x4CE3BB,
    'S54': 0x541902,
    'S55': 0x54191F,
    'S56': 0x541933,
    'S62': 0x4CE400,
    'F74': 0x4CDE44,
}


def upgrade(a, b, c, ini=None):
    if not a:
        return 0
    i = 3 if b and c else 2 if b else 1
    if ini is None:
        return i * 17
    return ini.get(i, ini.get(1, 0))


def draw(raw):
    require(0 <= raw <= 32767, '15-bit draw')
    return single(single(raw / 32767.0) * 100)


def test_limit(value, odd, x, *, floor=True):
    """4CBF20 with its two stored single-precision values; only a nonzero a2 imposes the floor."""
    if value <= 0:
        return None, False
    h = max(single(value), single(4.9)) if floor else single(value)
    if odd:
        t = single(100 - h)
        return t, x >= t
    return h, x < h or h == 100


def choose(s19, position, passed, enabled, f74, extra):
    direct = s19 and position == 5
    if not direct and not passed:
        return True, False, 2
    ask = bool(enabled and f74)
    return not direct, ask, 7 if ask and extra else 3


def covers(distance3, distance_xz, angle, radius, arc):
    # One opposing candidate, the inner radius passed as 1 in both reviewed uses.
    return ((angle < arc * 0.5 and distance3 < radius) or distance3 < 1) and distance_xz < radius


def flash(d, blocked, state, zone, facing, *, access=True, position=5, pending=0, kind=3):
    if not access or position != 5 or pending == 43 or not 5 <= d <= 12 or kind in (4, 5, 6):
        return False
    if blocked or state not in (1, 2, 32, 51):
        return False
    return zone == 12 or (state == 2 and 135 < facing <= 180)


def verify(c):
    slots(c, CHAR, {36: 0x47C830})
    instructions(
        c,
        {
            0x4CDDA4: 'call 0x5417c0',
            0x4CDDB5: 'movzx eax, byte ptr [edx + 0x2b3]',
            0x4CDDC3: 'cmp dword ptr [ecx + 0x594], 5',
            0x4CDDCA: 'je 0x4cdde8',
            0x4CDDD8: 'call 0x4cbf20',
            0x4CDDE2: 'je 0x4cdfd5',
            0x4CDE2B: 'mov dword ptr [ebp - 0x20], 3',
            0x4CDE32: 'cmp dword ptr [0x11b6a30], 0',
            0x4CDE44: 'movzx eax, byte ptr [edx + 0x32a]',
            0x4CDE5A: 'call 0x4b0aa0',
            0x4CDE64: 'je 0x4cde6d',
            0x4CDE66: 'mov dword ptr [ebp - 0x20], 7',
            0x4CDFD5: 'mov dword ptr [ebp - 0x20], 2',
            0x5417FB: 'cmp dword ptr [0x11b6a9c], 0',
            0x541811: 'movzx edx, byte ptr [ecx + 0x2d6]',
            0x54185C: 'movzx ecx, byte ptr [eax + 0x2d7]',
            0x541870: 'movzx ecx, byte ptr [eax + 0x2d8]',
            0x5418B9: 'movzx eax, byte ptr [edx + 0x2d7]',
            0x541902: 'movzx edx, byte ptr [ecx + 0x2d6]',
            0x54190D: 'fld dword ptr [0x107f710]',
            0x54191F: 'movzx edx, byte ptr [ecx + 0x2d7]',
            0x541933: 'movzx edx, byte ptr [ecx + 0x2d8]',
            0x54193E: 'fld dword ptr [0x107f70c]',
            0x541952: 'movzx edx, byte ptr [ecx + 0x2d7]',
            0x54195D: 'fld dword ptr [0x107f708]',
            0xAEAA2A: 'and edx, 0x7fff',
            0xB33C66: 'call 0xaeaa00',
            0xB33C71: 'fdiv qword ptr [0x111e360]',
            0xB33C77: 'fstp dword ptr [ebp - 8]',
            0x49D803: 'fld dword ptr [0x107e5d0]',
            0x4CBF29: 'call 0xb33c60',
            0x4CBF2E: 'fmul qword ptr [0x107ddb0]',
            0x4CBF34: 'fstp dword ptr [ebp - 8]',
            0x4CBF3E: 'fcomp qword ptr [0x111e340]',
            0x4CBF49: 'jp 0x4cbf51',
            0x4CBF51: 'call 0x49d800',
            0x4CBF59: 'fcompp',
            0x4CBF62: 'cmp dword ptr [ebp + 0xc], 0',
            0x4CBF68: 'call 0x49d800',
            0x4CBF86: 'call dword ptr [0x106d110]',
            0x4CBF8E: 'mov ecx, 2',
            0x4CBF93: 'div ecx',
            0x4CBF97: 'je 0x4cbfc2',
            0x4CBF9C: 'fsubr qword ptr [0x107ddb0]',
            0x4CBFAB: 'fcompp',
            0x4CBFAF: 'test ah, 1',
            0x4CBFB2: 'jne 0x4cbfc0',
            0x4CBFC8: 'fcompp',
            0x4CBFCF: 'jnp 0x4cbfe3',
            0x4CBFD4: 'fld qword ptr [0x107ddb0]',
            0x4CBFE1: 'jp 0x4cbfef',
            0x4B0ACE: 'call 0x5813c0',
            0x4B0AE1: 'fld dword ptr [0x107a908]',
            0x4B0AEA: 'fld dword ptr [0x107e6c8]',
            0x4B0B55: 'call 0x53a560',
            0x4B0B5A: 'fstp dword ptr [ebp - 8]',
            0x4B0B60: 'cmp dword ptr [ecx + 0x594], 5',
            0x4B0B6C: 'cmp dword ptr [edx + 0x5f4], 0x2b',
            0x4B0B75: 'fld dword ptr [ebp - 8]',
            0x4B0B78: 'fcomp qword ptr [0x107e660]',
            0x4B0B83: 'je 0x4b0b95',
            0x4B0B88: 'fcomp qword ptr [0x107a3b8]',
            0x4B0B93: 'jp 0x4b0b9c',
            0x4B0BB6: 'fld dword ptr [ebp - 0x20]',
            0x4B0BBD: 'fld1',
            0x4B0BC3: 'fld dword ptr [ebp - 0x18]',
            0x4B0BD0: 'call 0x4cc2f0',
            0x4B0BE8: 'mov eax, dword ptr [edx + 0x5dc]',
            0x4B0BF1: 'cmp dword ptr [ebp - 0x24], 1',
            0x4B0BF7: 'cmp dword ptr [ebp - 0x24], 2',
            0x4B0BFD: 'cmp dword ptr [ebp - 0x24], 0x20',
            0x4B0C03: 'cmp dword ptr [ebp - 0x24], 0x33',
            0x4B0C1F: 'mov eax, dword ptr [edx + 0x90]',
            0x4B0C35: 'cmp dword ptr [edx + 0x62c], 0xc',
            0x4B0C97: 'call 0x4d4080',
            0x4B0C9C: 'cmp eax, 0xf',
            0x4B0CA1: 'cmp dword ptr [ebp - 0x24], 2',
            0x4CC3D1: 'cmp edx, dword ptr [ecx + 0x20]',
            0x4CC424: 'call 0x53a560',
            0x4CC429: 'fstp dword ptr [ebp - 0xc]',
            0x4CC49A: 'call 0x4d3d50',
            0x4CC4AC: 'fcompp',
            0x4CC4B3: 'jne 0x4cc4c3',
            0x4CC547: 'call 0x53a560',
            0x4CC54C: 'fstp dword ptr [ebp - 0x48]',
            0x4CC555: 'fcompp',
            0x4CC55C: 'jne 0x4cc563',
            0x4D3DB9: 'call 0x53de10',
            0x4D3DC4: 'fmul qword ptr [0x107ab40]',
            0x4D3DCD: 'fcompp',
            0x4D3DDC: 'fcompp',
            0x4D3DEB: 'fcompp',
            0x4D416C: 'fcomp qword ptr [0x107ecb0]',
            0x4D417C: 'fcomp qword ptr [0x107ec60]',
            0x4D4189: 'mov eax, 0xf',
        },
    )
    witnesses(
        c,
        {
            183925: '180.0',
            183926: 'v15 < 5.0',
            183930: '4CC2F0',
            197262: '100.0 - a1',
            197266: '100.0 == a1',
            197464: 'a3 >',
            198205: '4B0AA0',
            200863: 'a12 >',
            248105: '51.0',
            950409: '32767.0',
        },
    )
    require(
        [
            literal(c, k)[3]
            for k in (
                0x54190D,
                0x54195D,
                0x54193E,
                0x49D803,
                0xB33C71,
                0x4CBF2E,
                0x4B0AE1,
                0x4B0AEA,
                0x4B0B78,
                0x4B0B88,
                0x4D416C,
                0x4D417C,
            )
        ]
        == [17, 34, 51, single(4.9), 32767, 100, 2, 180, 12, 5, 135, 180],
        'skill thresholds',
    )
    require(string(c, 0x541820) == r'.\FameSkillTest.ini' and string(c, 0x541830) == 'PROB', 'INI branch')
    for i, pc in enumerate((0x541835, 0x5418D9, 0x541890), 1):
        require(string(c, pc) == f'RUNNINGPASS_UPGRADE{i}', hx(pc))


def flags(c, shop, decoded, record):
    for key, pc in READS.items():
        array, n = key[0], int(key[1:])
        fam = array == 'F'
        kind, mode, off = (3, n // 32, 736 + n) if fam else (2, 3 + n // 32, 672 + n)
        f = decoded[mode][n]
        line, name = shop.get((kind, n), (None, ''))
        require(f.bit == n % 32 and ins(c, pc)[2].endswith(f'+ {off:#x}]'), key)
        record('passing-flags', array, n, mode, f.bit, off, hx(pc), hx(f.test), hx(f.op), line, name)
        yield row(key, name or '—', f'{mode}:{f.bit}', off, hx(f.op), hx(pc))


def report(c, shop, decoded, record, check):
    verify(c)
    for a, b, d in product((0, 1), repeat=3):
        value = upgrade(a, b, d)
        record('passing-upgrades', a, b, d, value, upgrade(a, b, d, {1: 11, 2: 22}), value // 17)
    for v, odd, raw in product(
        (-1, 0, 1, 4.9, 17, 34, 50, 51, 100, 101), (0, 1), (0, 1605, 5570, 16383, 16384, 27197, 32767)
    ):
        x = draw(raw)
        t, ok = test_limit(v, odd, x)
        record('passing-tests', v, odd, raw, compact(x), compact(t) if t is not None else '', int(ok))
    for args in product((0, 1), (0, 5), *((0, 1),) * 4):
        record('passing-types', *args, *map(int, choose(*args)))
    for d, angle, radius, arc in product(
        (0.98, 1, 1.8, 2, 2.9), (59, 60, 89, 90, 119, 120, 179), (1.8, 2, 2.5, 3), (120, 180, 240)
    ):
        for xz in (d, d * 0.5):
            record('passing-guards', d, xz, angle, radius, arc, int(covers(d, xz, angle, radius, arc)))
    for args in product((4.99, 5, 8, 12, 12.01), (0, 1), (1, 2, 7, 32, 51), (8, 12), (0, 135, 136, 180)):
        record('passing-flash', *args, int(flash(*args)))
    sections = [
        [
            '## 不是把背包位元當參數',
            '',
            '依[解旗](skill-flags.md)的 `5B9560` 和 `SkillShop.txt` 交叉核對。S/F 分別取 Kind 2/3，— 表此鍵沒有該種商店名。最後一欄各舉一處讀 P 的 VA，不是全體讀點。',
            *table('旗', '名稱', 'mode:bit', 'P+', '解旗寫點', '讀'),
            *flags(c, shop, decoded, record),
            '',
            '`4CD8B0` 先呼 `5417C0(1)`。一般臂：S54 未設得 0；只有 S54 或缺 S55 得 17；有前兩個得 34；三者全有得 51。`11B6A9C` 非零另讀 FameSkillTest.ini 的 `RUNNINGPASS_UPGRADE1/2/3`、PROB；先取 1，再視旗試 3 **或** 2，讀不到 3 不會回頭試 2。`passing-upgrades.tsv` 的 testINI 是僅有 1=11、2=22 的假例，工具不讀該檔。',
            '',
            '若 S19 且 C+1428=5，短路跳過 `4CBF20`；否則要過 `4CBF20(上值,1)`。不成立給 2，成立給 3。僅 3 還會看 `11B6A30`、F74、`4B0AA0` 全過改 7，再按[距離](passing-ranges.md)分流。',
        ],
        [
            '## 兩個比較方向',
            '',
            '`4CBF20` L197246–197270 先取 `B33C60()×100` 記為 x。`AEAA00` 回值 r 在 0…32767；`B33C77` 把 r/32767 存 float，再乘 100 存一次。引數非正即不過，正值在這個第二引數下取下限約 4.9 得 h。',
            '',
            '- `GetTickCount()%2=0` 看 `x<h` 或 `h==100`；奇數看 `x≥100−h`。例如 h=17，r=0 只過偶數，32767 只過奇數。不是在比較傳球距離或按鍵次數。',
            '- 表裡的 r 是邊界輸入，並不假設均勻、獨立或量出成功率。[截取的權重](passing-weights.md)也呼叫這個測試；另一個 `4CC000` 不是同一式。',
        ],
        [
            '## F74 還要量三次不同的距離',
            '',
            '1. `4B0AA0` 過 `5813C0`，C+1428=5、+1524≠43，`4B0B55 → 4B0B5A` 存傳者到原目標的平面距離 **5≤d≤12**。L183925 的 180 不是它；傳入類型不可是 4、5、6。',
            '2. 要 `4CC2F0(目標,2,1,180)` 找不到。它枚舉相對目標異隊者。`4D3D50` 以三軸距離 b 和目標看向 L+356 與該人的平面夾角 a，測 `(a<90° 且 b<2) 或 b<1`。通過者按平面距離從 100 取嚴格最小；鍵查到後**再量平面距離 <2**。同一條件的其他半徑和角度可查 `passing-guards.tsv`，限單一對象且查找成功。',
            '3. 目標狀態只取 1、2、32、51。+1580=12 直接過此項；否則需狀態 2 且 `4D4080`=15，即目標朝向對 L+356 方向 **135°<角≤180°**。這裡的等號和傳者選動作的 `53BCA0` 正好不同。`passing-flash.tsv` 固定外門通過且原類型 3。',
        ],
    ]
    document('skills', '參數 2、3、7：強化、穿越與閃電傳球', sections, check)
