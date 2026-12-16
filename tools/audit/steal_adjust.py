"""Follow the second component of the four-value copy; distinguish skipped lookups from cleared entries."""

from itertools import product
from typing import NamedTuple

from client import instructions, require, row, single, table
from creation_ui import witnesses
from opening_probe import compact, direct
from passing_probe import hx
from steal_probe import document

TABLES = {
    'steal-adjust-sites': 'callee caller callVA',
    'steal-adjust': 'field row col fn loadVA op use',
    'steal-trailing': 'team L752 L756 F L947 enabled I6744 replay flag output consult',
    'steal-rules': 'id kind lowTime highTime minDiff maxDiff field24',
    'steal-extra': 'sequence check applied flagBefore valueBefore I5308 L776 L852 L856 L860 testTime gap row writeVA flagAfter after',
}


class Rule(NamedTuple):
    kind: int
    low: int
    high: int
    first: int
    last: int
    second: float


class Extra(NamedTuple):
    active: int = 0
    value: float = 0.0


def standing(team, a, b):
    return 2 if a == b else int((a > b) if team else (a < b))


def consult(standing, *, mode=0, blocked=False, enabled=True, stop=0, replay=0, table=True):
    return (
        not mode & 16
        and not blocked
        and bool(enabled)
        and stop != 1
        and replay != 2
        and standing == 1
        and bool(table)
    )


def find(rules, code, clock, gap):
    """a2 is a short; the other two comparisons are unsigned 32-bit, both ends inclusive."""
    t = clock & 0xFFFFFFFF
    for i, r in enumerate(rules, 1):
        if code & 65535 == r.kind and r.first <= gap <= r.last and (r.kind or r.low <= t <= r.high):
            return i
    return None


def update(old, check, entries, code, t, gap):
    if not check:
        return None, None, old
    n = find(entries, code, t, gap)
    if n is not None:
        return n, 0xA3D67C, Extra(1, single(entries[n - 1].second))
    if old.active == 1:
        return None, 0xA3D6BB, Extra()
    return None, None, old


def verify(c, rx, record):
    require(
        {r[1] for r in rx if r[0] == 6604 and r[2] == 0xA35DF0} == {'Game', 'GamePlayGround'}, '6604 reader'
    )
    direct(
        c,
        'steal-adjust-sites',
        {
            0xA3D560: (0xA3609F,),
            0x5827B0: (0xA3D67C,),
            0x5827E0: (0x5827D5,),
            0x545430: (0x582800,),
            0x582810: (0xA37603, 0xA3D6BB),
            0x5454A0: (0x582839,),
        },
        record,
    )
    instructions(
        c,
        {
            0xA12C15: 'push 0x230',
            0xA12C1D: 'add ecx, 0x6c',
            0xA12C27: 'add edx, 0x6c',
            0xA12C2B: 'call 0xfe0cc4',
            0xA35B03: 'mov dword ptr [ecx + 0x2f0], edx',
            0xA35B15: 'mov dword ptr [eax + 0x2f4], ecx',
            0xA35E47: 'and eax, 0x10',
            0xA35E4A: 'je 0xa35e51',
            0xA35E4C: 'jmp 0xa360a4',
            0xA35EBC: 'cmp dword ptr [eax + 0x244], 0',
            0xA35EC3: 'jne 0xa3607f',
            0xA35ED2: 'mov dword ptr [ecx + 0x308], edx',
            0xA3607F: 'cmp dword ptr [0x11b6abc], 0',
            0xA36086: 'je 0xa360a4',
            0xA3608E: 'movzx ecx, byte ptr [eax + 0x3b3]',
            0xA36097: 'jne 0xa360a4',
            0xA3D47D: 'mov edx, dword ptr [eax + 0x2f0]',
            0xA3D483: 'sub edx, dword ptr [ecx + 0x2f4]',
            0xA3D48A: 'call 0xfe1118',
            0xA3D4E8: 'mov eax, dword ptr [ecx + 0x2f0]',
            0xA3D4EE: 'cmp eax, dword ptr [edx + 0x2f4]',
            0xA3D4F4: 'jne 0xa3d501',
            0xA3D4F9: 'mov dword ptr [ecx], 2',
            0xA3D504: 'cmp dword ptr [edx + 0x20], 0',
            0xA3D508: 'jne 0xa3d52a',
            0xA3D510: 'mov edx, dword ptr [eax + 0x2f0]',
            0xA3D516: 'sub edx, dword ptr [ecx + 0x2f4]',
            0xA3D520: 'setle al',
            0xA3D530: 'mov ecx, dword ptr [edx + 0x2f0]',
            0xA3D536: 'sub ecx, dword ptr [eax + 0x2f4]',
            0xA3D540: 'setg dl',
            0xA3D588: 'mov dl, byte ptr [ecx + 0x1a58]',
            0xA3D595: 'cmp eax, 1',
            0xA3D598: 'je 0xa3d5a9',
            0xA3D59F: 'call 0xa01000',
            0xA3D5A4: 'cmp eax, 2',
            0xA3D5A7: 'jne 0xa3d5ae',
            0xA3D5A9: 'jmp 0xa3d6ca',
            0xA3D5BC: 'call 0xa3d4a0',
            0xA3D5C1: 'cmp dword ptr [ebp - 4], 1',
            0xA3D5C5: 'jne 0xa3d6ca',
            0xA3D5CE: 'mov eax, dword ptr [edx + 0x3fc]',
            0xA3D5D7: 'cmp dword ptr [ebp - 8], 0',
            0xA3D5DB: 'je 0xa3d6ca',
            0xA3D5E4: 'call 0xa3d470',
            0xA3D607: 'call 0x5bba90',
            0xA3D623: 'lea ecx, [ebp - 0x28]',
            0xA3D626: 'push ecx',
            0xA3D627: 'mov edx, dword ptr [ebp - 0x14]',
            0xA3D62A: 'push edx',
            0xA3D62B: 'mov ecx, dword ptr [ebp - 0x38]',
            0xA3D62E: 'call 0xa3d6d0',
            0xA3D633: 'push eax',
            0xA3D634: 'movzx eax, word ptr [ebp - 0x10]',
            0xA3D63C: 'call 0xb0a970',
            0xA3D64B: 'cmp dword ptr [ebp - 0x18], 1',
            0xA3D64F: 'jne 0xa3d68d',
            0xA3D66D: 'cmp dword ptr [ebp - 0xc], 0',
            0xA3D684: 'mov dword ptr [edx + 4], 1',
            0xA3D690: 'mov ecx, dword ptr [eax + 4]',
            0xA3D696: 'cmp dword ptr [ebp - 0x34], 1',
            0xA3D69A: 'jne 0xa3d6ca',
            0xA3D6C3: 'mov dword ptr [ecx + 4], 0',
            0x5BBA9C: 'add eax, 0x1278',
            0x5BBAAE: 'mov eax, dword ptr [ecx + 0x244]',
            0xA3D6DD: 'mov eax, dword ptr [eax + 0x35c]',
            0xA3D6E3: 'sub eax, dword ptr [ecx + 0x354]',
            0xA3D6EC: 'imul eax, dword ptr [edx + 0x358]',
            0xA3D6F6: 'add eax, dword ptr [ecx + 0x308]',
            0xB0A9F0: 'mov eax, dword ptr [edx + 8]',
            0xB0A9F6: 'cmp dword ptr [ebp - 0xc], 0',
            0xB0A9FA: 'je 0xb0aa2b',
            0xB0AA04: 'movzx eax, word ptr [ebp + 8]',
            0xB0AA0C: 'call 0xb0a2b0',
            0xB0AA14: 'jne 0xb0aa2b',
            0xB0AA1D: 'call 0xb0a320',
            0xB0AA22: 'mov dword ptr [ebp - 0x10], 1',
            0xB0AA29: 'jmp 0xb0aa2d',
            0xB0AA2B: 'jmp 0xb0a9bd',
            0xB0A2B7: 'movsx eax, word ptr [ebp + 8]',
            0xB0A2BE: 'movsx edx, word ptr [ecx]',
            0xB0A2C1: 'cmp eax, edx',
            0xB0A2C3: 'jne 0xb0a30f',
            0xB0A2CB: 'cmp ecx, dword ptr [eax + 0xc]',
            0xB0A2CE: 'jb 0xb0a30f',
            0xB0A2D6: 'cmp eax, dword ptr [edx + 0x10]',
            0xB0A2D9: 'ja 0xb0a30f',
            0xB0A2DE: 'movsx edx, word ptr [ecx]',
            0xB0A2E1: 'test edx, edx',
            0xB0A2E3: 'jne 0xb0a308',
            0xB0A2EB: 'cmp ecx, dword ptr [eax + 4]',
            0xB0A2EE: 'jb 0xb0a304',
            0xB0A2F6: 'cmp eax, dword ptr [edx + 8]',
            0xB0A2F9: 'ja 0xb0a304',
            0xB0A32A: 'add eax, 0x14',
            0xB0A334: 'mov edx, dword ptr [eax + 4]',
            0xB0A337: 'mov dword ptr [ecx + 4], edx',
            0x5807FC: 'mov ecx, dword ptr [eax + 0x68]',
            0x580806: 'call 0x5852e0',
            0x5827BC: 'call 0x5807f0',
            0x5827F0: 'cmp dword ptr [eax + 0x28], 0',
            0x5827FD: 'mov ecx, dword ptr [edx + 0x28]',
            0x58281C: 'call 0x5807f0',
            0x54543D: 'add ecx, 0x878',
            0x545447: 'mov edx, dword ptr [eax + 4]',
            0x54544A: 'mov dword ptr [ecx + 4], edx',
            0x5454AC: 'add eax, 0x878',
            0x5454BE: 'fldz',
            0x5454C0: 'fstp dword ptr [edx + 4]',
            0x54546A: 'add eax, 0x878',
            0x545476: 'mov edx, dword ptr [eax + 4]',
            0x545479: 'mov dword ptr [ecx + 4], edx',
            0x49E6A6: 'fld dword ptr [ecx + 0x1ac]',
            0x51BDDA: 'call 0x545460',
            0x51BDDF: 'fld dword ptr [eax + 4]',
            0x51C933: 'call 0x545460',
            0x51C938: 'fld dword ptr [eax + 4]',
            0x51DC3C: 'call 0x545460',
            0x51DC41: 'fld dword ptr [eax + 4]',
        },
    )
    witnesses(
        c,
        {
            831287: 'result = *(_DWORD *)(v8 + 4740) & 0x10;',
            831296: 'if ( *(_DWORD *)(v12 + 580) == 0 )',
            831298: '*(_DWORD *)(this + 776) = v11;',
            831336: 'if ( dword_11B6ABC != 0 )',
            831339: 'if ( *(_BYTE *)(this + 947) == 0 )',
            831340: 'return (int)sub_A3D560(this);',
            834553: 'return labs(*(this + 188) - *(this + 189));',
            834566: 'if ( *(_DWORD *)(this + 752) == *(_DWORD *)(this + 756) )',
            834568: '*a2 = 2;',
            834572: '*a2 = *(_DWORD *)(this + 752) - *(_DWORD *)(this + 756) > 0;',
            834576: '*a2 = *(_DWORD *)(this + 752) - *(_DWORD *)(this + 756) <= 0;',
            834597: '+ 6744);',
            834601: 'if ( result != (float *)2 )',
            834605: 'if ( v12 == 1 )',
            834607: 'result = *(float **)(this + 1020);',
            834613: 'v9 = sub_5BBA90(v2);',
            834619: 'v3 = sub_A3D6D0((_DWORD *)this);',
            834620: 'v7 = sub_B0A970((_DWORD ***)v11, v9, v3, v4, v6);',
            834628: 'result = (float *)sub_5827B0(v10, v6);',
            834635: 'if ( *((_DWORD *)v11 + 1) == 1 )',
            834638: 'result = sub_582810(v10);',
            834653: 'return *(this + 194) + *(this + 214) * (*(this + 215) - *(this + 213));',
            929687: ' || a4 < *((_DWORD *)this + 3) || a4 > *((_DWORD *)this + 4) )',
            929689: 'if ( *this != 0 )',
            929691: 'return a3 >= *((_DWORD *)this + 1) && a3 <= *((_DWORD *)this + 2);',
            929700: 'a2[1] = *(this + 6);',
            929858: 'if ( v7 != nullptr && sub_B0A2B0(v7, a2, a3, a4) )',
            929860: 'sub_B0A320(v7, a5);',
            282507: 'return sub_5827E0(result, a2);',
            282520: 'return sub_545430(*(_DWORD **)(a1 + 40), a2);',
            250185: 'v2[1] = a2[1];',
            250196: 'a2[1] = *(this + 543);',
            250206: '*(this + 543) = 0.0;',
            282532: 'return sub_5454A0(*((float **)result + 10));',
        },
    )
    for off, title, op in ((420, '自己首值', 'fadd'), (424, '對方首值', 'fsub'), (428, '自己播放', 'fld')):
        f = 0x51B390 if off != 428 else 0x49E670
        loads = [va for va, m, z in c.asm(f) if m == op and z.endswith(f' + {off:#x}]') and 'ebp' not in z]
        require(len(loads) == (1 if off == 428 else 9), f'+{off} loads')
        for pc in loads:
            record('steal-adjust', off, *divmod((off - 108) // 4, 7), hx(f), hx(pc), op, title)


def report(c, rx, record, check):
    verify(c, rx, record)
    for team, a, f, b, e, stop, replay in product(
        range(2), (7, 8, 9), (0, 16), range(2), range(2), range(2), (0, 2)
    ):
        s = standing(team, a, 8)
        ok = consult(s, mode=f, blocked=b, enabled=e, stop=stop, replay=replay)
        record('steal-trailing', team, a, 8, f, b, e, stop, replay, 1, s, int(ok))
    rules = [Rule(0, 10, 12, 3, 6, 2.5), Rule(0, 11, 20, 5, 8, 7), Rule(2, 10, 12, 3, 6, -1.5)]
    for n, r in enumerate(rules, 1):
        record('steal-rules', n, *r)
    rows = table('次', '進查表', 'I+5308', 't', '差', '首列', '呼叫', '標記', '+2172')
    old = Extra()
    for n, (consulted, code, t, d) in enumerate(
        (
            (1, 0, 9, 5),
            (1, 0, 10, 3),
            (1, 0, 12, 6),
            (0, 0, 30, 9),
            (1, 0, 13, 5),
            (1, 0, 13, 9),
            (1, 2, 1, 6),
            (1, 1, 11, 5),
        ),
        1,
    ):
        i, pc, new = update(old, consulted, rules, code, t, d)
        record(
            'steal-extra',
            n,
            consulted,
            int(pc is not None),
            old.active,
            compact(old.value),
            code,
            t,
            1,
            120,
            1,
            t,
            d,
            i,
            hx(pc),
            new.active,
            compact(new.value),
        )
        rows.append(row(n, consulted, code, t, d, i or '—', hx(pc) or '—', new.active, compact(new.value)))
        old = new
    document(
        'adjust',
        '首值限幅前後的加項各從哪裡讀？',
        [
            [
                '## 先加 P，再加 C',
                '',
                '沿 [560 B 矩陣](passing-matrix.md) `A12C2B` 的 R→P 複製：從 +108 起每格 4 B，每列七格。零起列 11 的欄 1、2、3 是 **+420、424、428**。`51B390` 九式加自己 +420、減對方 +424，`49E670` 讀的是自己 +428。`steal-adjust` 保留 19 個讀點。不能僅從教練卡文字反推欄值、來源或加成單位。',
                '',
                '`545460` 另抄 C+2168 起四格，抄出後三處 `fld [eax+4]` 都取 **+2172**。它加在[限幅後](steal-odds.md)。這裡往上找一條設定路，不推本局必有候選表。',
            ],
            [
                '## 6604 的尾端',
                '',
                '1. `A35DF0` 要 F & 16 為零。I+5308 零才把這次的整數給 L+776；**非零仍可到** `A3607F`。要 `11B6ABC` 非零、L+947 零才呼 `A3D560`。另要 I+6744 非 1、`A01000` 非 2、`A3D4A0` 輸出 1 且有 L+1020。',
                '2. `5807F0` 查 M+104。用[兩個總分](scoring.md) L+752、756，比平輸出 2；P+32 為零要前小於後，非零要前大於後才輸出 1。假設合法人員及小整數。',
                '3. `B0A970` 依序測 `B0A2B0`。16 位類別要等於 `5BBA90` 取 I+5308 的低 16 位；分差絕對值要落在記錄 +12…16 給的閉區間。**類別零才再測 t** 是否在 +4…8 的閉區間，兩種範圍都是無號比較。`A3D6D0` 算 t=L+776 加上 L+856 乘 (L+860−L+852)。',
                '4. 首筆過關 `B0A320` 抄記錄 +20 起四格，經 `5827B0 → 5827E0 → 545430` 到本機 C。未中且表物件 +4 標記原為 1 才 `582810 → 5454A0` 清四格；另有 `A37603` 清的呼叫。**根本沒查**與查過而清不同。',
            ],
            [
                '## 三筆純合成記錄',
                '',
                '以下只給 `steal-rules` 中三筆，假設物件、指標、回查均在。L+852=+860=1，t 取當時的 L+776，不保證是該次來值。第 3 次兩筆都合，仍取首筆。',
                *rows,
                '',
                '沒有把 −1.5、2.5、7 當成隨檔加成，也沒有把 `11B6ABC` 當成已開。',
            ],
        ],
        check,
    )
