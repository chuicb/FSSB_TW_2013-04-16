"""Follow a separate W edge, not a presumed automatic transition out of 29:1."""

from itertools import product
from math import pi

from client import BASE, instructions, require, row, single, table
from creation_ui import witnesses
from opening_probe import compact, slot
from passing_keys import binding
from passing_probe import hx, indexed, slots
from passing_ranges import neighbor
from pick_probe import document
from step_probe import reals
from step_spatial import fmt, plus, scale, unit

TABLES = {
    'pick-w': 'slot I default path pathVA readVA applyVA compareVA U action down up',
    'pick-box': 'group no ball role S18 callVA admitted afterGroup stillEntry',
    'pick-sector': 'degrees crossY result start repeat tick entryVA repeatVA tickVA',
    'pick-box-step': 'no P52 P56 dt rate position after',
    'pick-release': 'group no C1888 direction handler afterGroup afterNo',
}
SPECIAL = (31, 32, 35, 36, 41, 45, 46)
ENTRIES = (22, 21, 24, 23)
MOVING = (21, 22, 24, 23)


def admit(group, no, ball, role, s18):
    if not s18 or role not in (2, 3) or ball not in (2, 3):
        return None, False
    allowed = group in (1, 2, 29) or group == 4 and no in SPECIAL
    return 0x4CCB56 if ball == 2 else 0x4CCB0C, allowed


def sector(degrees, cross_y):
    a = single(degrees)
    if 45 < a <= 135:
        return 16 if single(cross_y) > 0 else 17
    return 15 if 135 < a <= 180 else 14


def step(no, position, direction, dt, run, jump):
    if no == 20:
        return None, position
    rate = single(run * single(0.0077) + jump * single(0.0032) + single(2.51))
    return rate, plus(position, scale(scale(unit(direction), dt), rate))


def release(group, no, enabled, direction):
    require(group in (29, 30), 'W release sample')
    if group == 29 and not enabled:
        return group, no
    return (2, 25) if direction else (1, 19)


def verify(c):
    slots(c, 0x10BA3D8, {4: 0xB2B2E0, 5: 0xB2B330, 9: 0xB2B430})
    slot(c, 'Game', 44, 0xA213A0)
    jumps = (
        (0x550534, 15, 0x55067C, 0x55016B),
        (0xA1A13C, 13, 0xA1A1A4, 0xA1A00F),
        (0xA1A4CC, 13, 0xA1A4EC, 0xA1A4A0),
        (0x4D74E0, 3, 0x4D7568, 0x4D73A6),
        (0x4D78C8, 3, 0x4D78F4, 0x4D7847),
    )
    for base, i, map_va, target in jumps:
        require(indexed(c, base, i, map_va) == target, hx(base))
    instructions(
        c,
        {
            0x5AA853: 'mov dword ptr [edx + 0x1334], 0x11',
            0x55016B: 'mov dword ptr [ebp - 4], 0x1080efc',
            0xB2C058: 'push 0xf',
            0xB2C05A: 'push 0xe',
            0xB2C06C: 'call 0xb2cb60',
            0xB2C095: 'cmp dword ptr [eax + 0x1284], 0x40',
            0xB2C09C: 'jne 0xb2c1b1',
            0xB2C1BE: 'and edx, 0x80',
            0xB2C1C7: 'mov byte ptr [eax + 0x2e], dl',
            0xB2C1D3: 'je 0xb2c1df',
            0xB2C1D8: 'call 0xb2d100',
            0xB2C1E2: 'call 0xb2d120',
            0xB2D107: 'push 0xe',
            0xB2D111: 'mov eax, dword ptr [edx + 0x14]',
            0xB2D114: 'call eax',
            0xB2D127: 'push 0xe',
            0xB2D131: 'mov eax, dword ptr [edx + 0x10]',
            0xB2D134: 'call eax',
            0xA1A00F: 'push 0xe',
            0xA1A01F: 'mov eax, dword ptr [edx + 0x104]',
            0xA1A025: 'call eax',
            0xA1A4A0: 'push 0xe',
            0xA1A4B0: 'mov eax, dword ptr [edx + 0x108]',
            0xA1A4B6: 'call eax',
            0x4D73A9: 'call 0x4cc9e0',
            0x4D785E: 'cmp dword ptr [eax + 0x5dc], 0x1d',
            0x4D786A: 'call 0x5269e0',
            0x4D7872: 'cmp dword ptr [ecx + 0x5dc], 0x1e',
            0x4D787E: 'call 0x5273f0',
        },
    )
    require(c.pe[0x1080EFC - BASE : 0x1080EFE - BASE] == b'W\0', 'W binding')
    instructions(
        c,
        {
            0x4CCAD2: 'cmp dword ptr [ecx + 0x4f8], 3',
            0x4CCAD9: 'jne 0x4ccb13',
            0x4CCADE: 'mov eax, dword ptr [edx + 0x5a4]',
            0x4CCAE7: 'cmp dword ptr [ebp - 0x14], 2',
            0x4CCAEB: 'jl 0x4ccb11',
            0x4CCAED: 'cmp dword ptr [ebp - 0x14], 3',
            0x4CCAF1: 'jle 0x4ccaf5',
            0x4CCAFE: 'movzx eax, byte ptr [edx + 0x2b2]',
            0x4CCB07: 'je 0x4ccb11',
            0x4CCB0C: 'call 0x526ac0',
            0x4CCB1C: 'cmp dword ptr [edx + 0x4f8], 2',
            0x4CCB23: 'jne 0x4ccb5b',
            0x4CCB28: 'mov ecx, dword ptr [eax + 0x5a4]',
            0x4CCB31: 'cmp dword ptr [ebp - 0x18], 2',
            0x4CCB35: 'jl 0x4ccb5b',
            0x4CCB37: 'cmp dword ptr [ebp - 0x18], 3',
            0x4CCB3B: 'jle 0x4ccb3f',
            0x4CCB48: 'movzx ecx, byte ptr [eax + 0x2b2]',
            0x4CCB51: 'je 0x4ccb5b',
            0x4CCB56: 'call 0x526ac0',
            0x526ACC: 'cmp dword ptr [eax + 0x5dc], 0x1d',
            0x526AD3: 'je 0x526b72',
            0x526ADC: 'cmp dword ptr [ecx + 0x5dc], 1',
            0x526AE3: 'je 0x526b72',
            0x526AEC: 'cmp dword ptr [edx + 0x5dc], 2',
            0x526AF3: 'je 0x526b72',
            0x526AF8: 'cmp dword ptr [eax + 0x5dc], 4',
            0x526AFF: 'jne 0x526ccc',
            0x526B0F: 'cmp edx, 0x1f',
            0x526B1E: 'cmp ecx, 0x20',
            0x526B2D: 'cmp eax, 0x24',
            0x526B3C: 'cmp edx, 0x23',
            0x526B4B: 'cmp ecx, 0x29',
            0x526B5A: 'cmp eax, 0x2d',
            0x526B69: 'cmp edx, 0x2e',
            0x526B6C: 'jne 0x526ccc',
            0x526B8A: 'mov eax, dword ptr [edx + 0x14c]',
            0x526B90: 'call eax',
            0x526B97: 'je 0x526c53',
            0x526BB7: 'call edx',
            0x526C14: 'call 0x4d4080',
            0x526C25: 'sub eax, 0xe',
            0x526C2B: 'cmp dword ptr [ebp - 0x24], 3',
            0x526C34: 'jmp dword ptr [ecx*4 + 0x526cd0]',
            0x526C53: 'mov byte ptr [ebp - 1], 0x14',
            0x526C63: 'mov dword ptr [edx + 0x5d8], ecx',
            0x526C75: 'mov byte ptr [edx + 0x5e4], cl',
            0x526C7E: 'mov dword ptr [edx + 0x5dc], 0x1e',
            0x526C8E: 'mov byte ptr [eax + 0x5e5], cl',
            0x526CC7: 'call 0x527170',
        },
    )
    instructions(
        c,
        {
            0x527185: 'mov dword ptr [eax + 0x5d8], edx',
            0x527197: 'mov byte ptr [eax + 0x5e4], dl',
            0x5271A3: 'mov dword ptr [eax + 0x63c], ecx',
            0x5271E6: 'call 0x5813c0',
            0x5271F0: 'jne 0x527251',
            0x527230: 'mov byte ptr [eax + 0x5e5], cl',
            0x527242: 'call 0x4a0370',
            0x527257: 'mov byte ptr [edx + 0x5e5], al',
            0x52726C: 'cmp edx, 0x14',
            0x52726F: 'je 0x52735a',
            0x52728F: 'call eax',
            0x5272EB: 'call 0x4d4080',
            0x5272FC: 'sub ecx, 0xe',
            0x527302: 'cmp dword ptr [ebp - 0x2c], 3',
            0x52730B: 'jmp dword ptr [edx*4 + 0x527380]',
            0x52735D: 'mov dword ptr [eax + 0x5dc], 0x1e',
            0x527373: 'call 0x4a0370',
            0x4A044D: 'mov eax, dword ptr [edx + 0x138]',
            0x4A0453: 'call eax',
            0x4A0455: 'cmp dword ptr [ebp + 0xc], 1',
            0x4A0486: 'call 0x5813c0',
            0x4A0490: 'je 0x4a0508',
            0x4A0500: 'mov eax, dword ptr [edx + 0xb0]',
            0x4A0506: 'call eax',
            0x4A0518: 'call 0x5493e0',
            0xA213D5: 'push 0x400',
            0xA215AE: 'call 0xa1a8d0',
            0x5269EC: 'movzx ecx, byte ptr [eax + 0x760]',
            0x5269F5: 'jne 0x5269fc',
            0x5269F7: 'jmp 0x526ab7',
            0x526A35: 'call edx',
            0x526A3C: 'je 0x526a99',
            0x526A5A: 'push 0x19',
            0x526A5C: 'push 2',
            0x526A8F: 'mov eax, dword ptr [edx + 0x1b0]',
            0x526A95: 'call eax',
            0x526A99: 'push 0x13',
            0x526A9B: 'push 1',
            0x526AA0: 'call 0x52cf00',
            0x526AA5: 'push 0',
            0x526AB5: 'call eax',
            0x527412: 'call eax',
            0x527419: 'je 0x527476',
            0x527437: 'push 0x19',
            0x527439: 'push 2',
            0x52746C: 'mov edx, dword ptr [eax + 0x1b0]',
            0x527472: 'call edx',
            0x527476: 'push 0x13',
            0x52747D: 'call 0x52cf00',
            0x527492: 'call eax',
        },
    )
    instructions(
        c,
        {
            0x4D4094: 'call 0x477f30',
            0x4D409B: 'fstp dword ptr [ebp - 0x10]',
            0x4D40A1: 'call 0x487d60',
            0x4D40A8: 'fstp dword ptr [ebp + 0xc]',
            0x4D40AE: 'call 0x487d60',
            0x4D40BE: 'call 0x4d3ee0',
            0x4D40CA: 'call 0x4cc790',
            0x4D40DB: 'call 0xfe0eb6',
            0x4D40E9: 'fstp dword ptr [ebp - 4]',
            0x4D40EF: 'fmul qword ptr [0x107ec60]',
            0x4D40F5: 'fdiv qword ptr [0x107ec58]',
            0x4D40FB: 'fstp dword ptr [ebp - 4]',
            0x4D4111: 'fcomp qword ptr [0x107e910]',
            0x4D411C: 'jp 0x4d4127',
            0x4D411E: 'mov eax, 0xe',
            0x4D412A: 'fcomp qword ptr [0x107e910]',
            0x4D4135: 'jne 0x4d4169',
            0x4D413A: 'fcomp qword ptr [0x107ecb0]',
            0x4D4145: 'jp 0x4d4169',
            0x4D414A: 'fcomp qword ptr [0x111e340]',
            0x4D4155: 'jp 0x4d4160',
            0x4D4157: 'mov eax, 0x11',
            0x4D4160: 'mov eax, 0x10',
            0x4D416C: 'fcomp qword ptr [0x107ecb0]',
            0x4D4177: 'jne 0x4d4192',
            0x4D417C: 'fcomp qword ptr [0x107ec60]',
            0x4D4187: 'jp 0x4d4192',
            0x4D4189: 'mov eax, 0xf',
            0x4D4192: 'mov eax, 0xe',
            0x526D7E: 'je 0x526fb8',
            0x526D90: 'call 0x487d60',
            0x526DA1: 'fild dword ptr [edx + 0x34]',
            0x526DA4: 'fmul qword ptr [0x107ee08]',
            0x526DB6: 'fild dword ptr [ecx + 0x38]',
            0x526DB9: 'fmul qword ptr [0x107ee00]',
            0x526DC1: 'fadd qword ptr [0x107e5a8]',
            0x526DC7: 'fstp dword ptr [ebp - 0xa0]',
            0x526DF2: 'call 0x4e0eb0',
            0x526DFC: 'call 0x487c60',
            0x526E12: 'call 0x478250',
            0x526E45: 'call 0x5813c0',
            0x526E4F: 'je 0x526fb8',
            0x526E74: 'call eax',
            0x526E7B: 'je 0x526fb8',
            0x526F07: 'call 0x4d4080',
            0x526F1E: 'sub eax, 0xe',
            0x526F27: 'cmp dword ptr [ebp - 0xa4], 3',
            0x526F36: 'jmp dword ptr [ecx*4 + 0x527160]',
            0x526F64: 'cmp edx, ecx',
            0x526F66: 'je 0x526fb8',
            0x526F81: 'mov byte ptr [eax + 0x5e5], cl',
            0x526FB3: 'call 0x4a0370',
            0x526FC4: 'cmp dword ptr [edx + 0x4f8], 2',
        },
    )
    reals(
        c,
        {
            0x4D40EF: 180,
            0x4D40F5: single(pi),
            0x4D4111: 45,
            0x4D412A: 45,
            0x4D413A: 135,
            0x4D414A: 0,
            0x4D416C: 135,
            0x4D417C: 180,
            0x526DA4: single(0.0077),
            0x526DB9: single(0.0032),
            0x526DC1: single(2.51),
        },
    )
    for base, first, values in (
        (0x526CD0, 0x526C3B, ENTRIES),
        (0x527380, 0x527312, ENTRIES),
        (0x527160, 0x526F3D, MOVING),
    ):
        for i, no in enumerate(values):
            repeated = base == 0x527380
            target = indexed(c, base, i)
            require(target == first + i * (12 if repeated else 6), hx(target))
            dest = (
                ['eax', 'ecx', 'edx', 'eax'][i] + ' + 0x5e5'
                if repeated
                else 'ebp - 1'
                if base == 0x526CD0
                else 'ebp - 0x19'
            )
            instructions(c, {target + 3 * repeated: f'mov byte ptr [{dest}], {no:#x}'})
    witnesses(
        c,
        {
            946273: '14, 15',
            946322: '46)',
            946324: 'B2D100',
            946326: 'B2D120',
            946868: ', 14)',
            946874: ', 14)',
            819926: '260)',
            820068: '264)',
            202206: '42',
            202220: '4CC9E0',
            202425: '5269E0',
            202427: '5273F0',
            197635: '690',
            197640: '690',
            235347: '29',
            235357: '46)',
            235393: '= 20',
            235399: '527170',
            235538: '5813C0',
            235542: '20',
            235575: '4A0370',
            176253: '5813C0',
            176255: '176',
            176264: '5493E0',
            823198: '1024',
            200899: 'a3[2]',
            200971: '> 0.0',
            235439: '52)',
            235440: '56)',
            235445: '1212',
            235466: '= 21',
            235469: '= 22',
            235480: '1509',
            235487: '4A0370',
            235492: '1272',
            235309: '1888',
            235325: '25)',
            235623: '19)',
        },
    )


def report(c, record, check):
    verify(c)
    keys = table('格', 'I+', '預設', '設定鍵', '讀入', '確定')
    for i, raw in ((14, 17), (15, 255)):
        dest, name, path, load, ok = binding(c, i, 'skill_w')
        keys.append(row(i, dest, raw, name, hx(load), hx(ok)))
        record('pick-w', i, dest, raw, name, hx(path), hx(load), hx(ok), 'B2C06C', 46, 14, 'B2D100', 'B2D120')
    for (g, n), b, r, skill in product(
        ((1, 19), (2, 25), (29, 1), (30, 20), (4, 10), (4, 31), (54, 1)), (1, 2, 3), (1, 2, 3), range(2)
    ):
        site, ok = admit(g, n, b, r, skill)
        record('pick-box', g, n, b, r, skill, hx(site), int(ok), 30 if ok else '', 20 if ok else '')
    sectors = table('4D4080', '526AC0', '527170 本機', '526CE0 重判')
    for i, no in enumerate(ENTRIES):
        sectors.append(row(i + 14, no, no, MOVING[i]))
    for a, sign in product((0, 45, neighbor(45, 1), 90, 135, neighbor(135, 1), 180), (-1, 0, 1)):
        res = sector(a, sign)
        i = res - 14
        record(
            'pick-sector',
            compact(a),
            sign,
            res,
            ENTRIES[i],
            ENTRIES[i],
            MOVING[i],
            *(hx(indexed(c, t, i)) for t in (0x526CD0, 0x527380, 0x527160)),
        )
    for (g, n), enabled, d in product(((29, 1), (30, 20), (30, 21)), range(2), range(2)):
        record('pick-release', g, n, enabled, d, '5269E0' if g == 29 else '5273F0', *release(g, n, enabled, d))
    for no, dt in product((20, *MOVING), (0.125, 0.25)):
        p = (0.0, 0.0, 6.75)
        v, new = step(no, p, (0, 0, -1), dt, 50, 40)
        record('pick-box-step', no, 50, 40, compact(dt), compact(v) if v is not None else '', fmt(p), fmt(new))
    rate, point = step(22, (0, 0, 6.75), (0, 0, -1), 0.125, 50, 40)
    document(
        'box',
        '原本的 29:1 怎麼到 30:20？一個另給的 W 按下',
        [
            [
                '## 按住不等於新按一次',
                '',
                '限 F≠64、兩格之一是這次在 [U.v9](passing-keys.md) 首個相符的設定。`B2C1C7` 把高位存 U+46，按下 `B2D100 → v5(14)`，放開 `B2D120 → v4(14)`。須有[分派](step-dispatch.md)，不是每輪讀 U+46 就自動重做。F=64 在 `B2C095` 另分。',
                *keys,
                '',
                '看階段 1，本機可操作，未被 C+1524=42/43 截住。`A1A025 → C.v65 → 4D73A9 → 4CC9E0`。球 2／3、角色欄 2／3 且 P+690（S18 籃下卡位）非零才到 `526AC0`。限組 29、1、2，或組 4 號 31/32/35/36/41/45/46。**29:1 有路，4:10 此時沒有**。`pick-box` 的 callVA 只記這兩個球狀態的呼叫，admitted 再查組號。',
            ],
            [
                '## 同一個角度碼，起步和更新可以不同',
                '',
                'v83 無方向就給號 20。有方向用 v79 及 `4D4080`：取朝 L+356 和輸入方向的水平單位向量，夾角 0…45° 回 14，大於 135° 至 180° 回 15，其餘看兩者叉積 Y 正回 16，否則 17。`pick-sector` 直接給比較用的角與符號，含獨立邊界，不是每個組合均代表一組非零向量。',
                *sectors,
                '',
                '`526C7E` 先改組，`527170` **又**抄前值，故前值可以已是 30。過 `5813C0` 且非 20 重算；另支取傳入值。`4A0370` 呼 v78、排 J，這裡第三引數 0，過本機測試可以到 L.v44（1024），不是取球 1013。',
                '',
                f'`526CE0` 處理 20 也轉向，但不推這步。其餘先單位化方向，乘 dt 再乘 `float(P52×.0077f + P56×.0032f + 2.51f)` 加到 C+1212，過本機和方向測試才重判。例：50、40 得 {compact(rate)}，.125 秒沿 −Z，6.75 → {compact(point[2])}。號有變才再交 `4A0370`。兩路都可續到[普通撿球](pick-normal.md)。',
            ],
            [
                '## 放開不是倒著播放',
                '',
                '`A1A4B6 → C.v66`，階段 1 的 14 看當前組。29 交 `5269E0`，須 C+1888 非零；30 交 `5273F0` 無此門。這兩支若有方向交 v108(…,2,25)，無方向交 `52CF00(1,19)` 和 v99(0)。`pick-release` 限 K=2 且無別的更新。站住也不代表[能直接撿](pick-gates.md)。',
            ],
        ],
        check,
    )
