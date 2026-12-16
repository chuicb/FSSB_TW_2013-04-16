"""A physical 5137E0(9,50,...) site is not a reachable 22:2 exit. Check every predecessor in two bodies."""

import struct
from collections import Counter
from itertools import product

from client import instructions, require, row, single, table
from creation_ui import csv, witnesses
from opening_probe import census
from passing_launch import Flow
from passing_probe import hx, ins
from passing_ranges import neighbor
from steal_probe import document, number
from step_probe import reals

TABLES = {
    'steal-pass': 'time no input12 target clear1868 lookVA guard exitVA consumed launch',
    'steal-edges': 'fn site operation predecessor fromEntry',
    'steal-pass50': 'fn outCall group no inCall inGroup inNo launch fromEntry',
    'steal-pass-sites': 'fn callVA kind groupPushVA noPushVA no',
}
NORMAL = 0x4B14C0
OTHER = 0x9741F0
DIRECT = {NORMAL: (0x4B1AB9, 0x4B1BE5), OTHER: (0x974663, 0x97478F)}
QUEUES = {0x52E66B, 0x98EAA8, 0xA18EA5, 0xA60020}


def special(t, no, held, found):
    """At 4B168A in group 22, with no state mutation from subcalls."""
    if no != 2 or single(t) >= 1:
        return False, None, 0x4B169B if single(t) >= 1 else 0x4B16C4, 0x4B1F4A
    if not held:
        return True, None, 0x4B16FC, 0x4B1BEA
    return True, 0x4B1708, 0x4B1714, 0x4B171B if found else 0x4B1716


def reach(f):
    """Flow has verified that every edge goes forward. Don't seed disconnected regions."""
    live = {0}
    for i in range(1, len(f.code)):
        if any(parent in live for parent in f.before[i]):
            live.add(i)
    return live


def scan(c, record):
    calls = c.xrefs({0x5137E0})[0x5137E0]
    counts = Counter()
    literal = []
    for pc in calls:
        if pc in QUEUES:
            kind = '佇列'
            a = b = v = None
        else:
            a, op, g = ins(c, pc, -2)
            b, cmd, arg = ins(c, pc, -3)
            require((op, g, cmd) == ('push', '9', 'push') and ins(c, pc, -1)[1] == 'mov', 'pass call arguments')
            v = None if arg in ('eax', 'ecx', 'edx') else int(arg, 0)
            kind = '暫存' if v is None else '常數'
            if v == 50:
                literal.append(pc)
        counts[kind] += 1
        record('steal-pass-sites', hx(c.fn_at(pc)), hx(pc), kind, hx(a), hx(b), v)
    require(
        counts == {'佇列': 4, '常數': 70, '暫存': 98} and literal == [*DIRECT[NORMAL], *DIRECT[OTHER]],
        'literal 9:50',
    )


def paths(c, events, record):
    for fn, outgoing in DIRECT.items():
        f = Flow(c, fn, None, frames={fn: None}, expected={fn: (0,)})
        live = reach(f)
        local = [q for q in events if q.fn == fn]
        require(
            [(q.event, q.group, q.number) for q in local]
            == [('PassOut', 9, 50), ('PassIn', 7, 1), ('PassOut', 9, 50), ('PassIn', 7, 10)],
            'both 9:50 query pairs',
        )
        for i, (pc, op, arg) in enumerate(f.code):
            if (
                (
                    fn == NORMAL
                    and pc
                    in (
                        0x4B16D9,
                        0x4B16F5,
                        0x4B1708,
                        0x4B1716,
                        0x4B171B,
                        0x4B1720,
                        0x4B1728,
                        0x4B1BEA,
                        0x4B1BEF,
                        0x4B28AD,
                    )
                )
                or op == 'call'
                and arg in ('0x534cf0', '0x53c7a0', '0x5137e0')
            ):
                record(
                    'steal-edges',
                    hx(fn),
                    hx(pc),
                    f'{op} {arg}',
                    csv(hx(f.code[j][0]) for j in f.before[i]),
                    int(i in live),
                )
        if fn == NORMAL:
            require(
                not f.before[f.by_pc[0x4B1720]] and f.by_pc[0x4B1708] in live and f.by_pc[0x4B1728] not in live,
                'dead 22:2 block',
            )
        for x, y, pc in zip(local[::2], local[1::2], outgoing, strict=True):
            require(
                all((f.by_pc[p] in live) == (fn == OTHER) for p in (x.va, y.va, pc)),
                'intra-procedural reachability',
            )
            record(
                'steal-pass50',
                hx(fn),
                hx(x.va),
                x.group,
                x.number,
                hx(y.va),
                y.group,
                y.number,
                hx(pc),
                int(fn == OTHER),
            )
            yield row(
                hx(fn), hx(x.va), hx(y.va), f'{y.group}:{y.number}', hx(pc), '有' if fn == OTHER else '無'
            )


def verify(c):
    census(c, {NORMAL: (0x4D194A, 0x4D1A59), OTHER: ()})
    require(struct.pack('<I', OTHER) not in c.pe, 'no literal 9741F0 pointer')
    reals(c, {0x4B1690: 1, 0x97424F: 1})
    instructions(
        c,
        {
            0x4D194A: 'call 0x4b14c0',
            0x4D1A59: 'call 0x4b14c0',
            0x4B151D: 'call 0x5813c0',
            0x4B1529: 'jmp 0x4b28ad',
            0x4B1534: 'cmp dword ptr [eax + 0x568], 1',
            0x4B1543: 'mov edx, dword ptr [ecx + 0x578]',
            0x4B1549: 'and edx, 0x10',
            0x4B154E: 'jmp 0x4b28ad',
            0x4B1559: 'cmp dword ptr [eax + 0x5f4], 0xb',
            0x4B156F: 'cmp edx, 0xd',
            0x4B1581: 'cmp ecx, 0xe',
            0x4B1586: 'jmp 0x4b28ad',
            0x4B1591: 'cmp dword ptr [edx + 0x5ec], 9',
            0x4B15AB: 'cmp ecx, 0xba',
            0x4B15C4: 'cmp eax, 0xbb',
            0x4B15D8: 'cmp edx, 0xbc',
            0x4B15ED: 'cmp ecx, 0xbd',
            0x4B1602: 'cmp eax, 0xbe',
            0x4B1616: 'cmp edx, 0xbf',
            0x4B162B: 'cmp ecx, 0xc0',
            0x4B1640: 'cmp eax, 0xc1',
            0x4B1647: 'jmp 0x4b28ad',
            0x4B1652: 'cmp dword ptr [ecx + 0x5dc], 0x17',
            0x4B1659: 'jne 0x4b1684',
            0x4B168A: 'fld dword ptr [eax + 0x74c]',
            0x4B1690: 'fcomp qword ptr [0x111e330]',
            0x4B1698: 'test ah, 5',
            0x4B169B: 'jp 0x4b1bef',
            0x4B16A7: 'cmp dword ptr [ecx + 0x5dc], 0x16',
            0x4B16AE: 'jne 0x4b1bef',
            0x4B16BA: 'movzx eax, byte ptr [edx + 0x5e5]',
            0x4B16C1: 'cmp eax, 2',
            0x4B16C4: 'jne 0x4b1bef',
            0x4B16D7: 'fldz',
            0x4B16D9: 'fstp dword ptr [ecx + 0x74c]',
            0x4B16DF: 'push 0xc',
            0x4B16EF: 'mov edx, dword ptr [eax + 0x154]',
            0x4B16F5: 'call edx',
            0x4B16FC: 'je 0x4b1bea',
            0x4B1708: 'call 0x53dbc0',
            0x4B170D: 'mov dword ptr [ebp - 0x40], eax',
            0x4B1710: 'cmp dword ptr [ebp - 0x40], 0',
            0x4B1714: 'jne 0x4b171b',
            0x4B1716: 'jmp 0x4b28ad',
            0x4B171B: 'jmp 0x4b28ad',
            0x4B1720: 'push 0xc',
            0x4B1722: 'mov ecx, dword ptr [ebp - 0x118]',
            0x4B1728: 'call 0x541b60',
            0x4B17F9: 'call 0x53c7a0',
            0x4B19C9: 'push 0x32',
            0x4B19CB: 'push 9',
            0x4B19D3: 'call 0x534cf0',
            0x4B1A14: 'push 1',
            0x4B1A16: 'push 7',
            0x4B1A1E: 'call 0x534cf0',
            0x4B1AAF: 'push 0x32',
            0x4B1AB1: 'push 9',
            0x4B1AB9: 'call 0x5137e0',
            0x4B1ABE: 'jmp 0x4b1bea',
            0x4B1AF5: 'push 0x32',
            0x4B1AF7: 'push 9',
            0x4B1AFF: 'call 0x534cf0',
            0x4B1B40: 'push 0xa',
            0x4B1B42: 'push 7',
            0x4B1B4A: 'call 0x534cf0',
            0x4B1BDB: 'push 0x32',
            0x4B1BDD: 'push 9',
            0x4B1BE5: 'call 0x5137e0',
            0x4B1BEA: 'jmp 0x4b28ad',
            0x4B1BF5: 'cmp dword ptr [ecx + 0x5dc], 0x21',
            0x4B1C08: 'cmp dword ptr [edx + 0x5dc], 0x1f',
            0x4B1C48: 'cmp dword ptr [edx + 0x5dc], 0x1f',
            0x4B1D21: 'cmp dword ptr [eax + 0x5dc], 1',
            0x4B1E18: 'cmp dword ptr [ecx + 0x5dc], 2',
            0x4B1F43: 'cmp dword ptr [ecx + 0x5dc], 4',
            0x4B1F4A: 'jne 0x4b28ad',
            0x4B2050: 'jne 0x4b28ad',
            0x4B28AD: 'mov ecx, dword ptr [ebp - 0xc]',
            0x4B28BC: 'ret',
            0x974249: 'fld dword ptr [ecx + 0x74c]',
            0x97424F: 'fcomp qword ptr [0x111e330]',
            0x97425A: 'jp 0x974799',
            0x974266: 'cmp dword ptr [edx + 0x5dc], 0x16',
            0x97426D: 'jne 0x974799',
            0x974279: 'movzx ecx, byte ptr [eax + 0x5e5]',
            0x974280: 'cmp ecx, 2',
            0x974283: 'jne 0x974799',
            0x974298: 'fstp dword ptr [edx + 0x74c]',
            0x97429E: 'cmp dword ptr [ebp + 8], 0',
            0x9742A2: 'jne 0x9742b2',
            0x9742AA: 'call 0x978500',
            0x9742B2: 'push 0xc8',
            0x9742BA: 'call 0x57b2b0',
            0x9742C2: 'cmp dword ptr [ebp - 0x40], 0',
            0x9742C6: 'jne 0x9742cd',
            0x9742C8: 'jmp 0x974b7b',
            0x9742CD: 'push 0xc',
            0x9742D5: 'call 0x541b60',
            0x9743A3: 'call 0x53c7a0',
            0x9743AD: 'je 0x97445c',
            0x974450: 'mov dword ptr [ebp - 0x3c], 0',
            0x974457: 'jmp 0x974528',
            0x974521: 'mov dword ptr [ebp - 0x3c], 1',
            0x974531: 'mov dword ptr [ecx + 0x690], edx',
            0x974537: 'cmp dword ptr [ebp - 0x3c], 0',
            0x97453B: 'je 0x97466d',
            0x974573: 'push 0x32',
            0x974575: 'push 9',
            0x97457D: 'call 0x534cf0',
            0x9745BE: 'push 1',
            0x9745C0: 'push 7',
            0x9745C8: 'call 0x534cf0',
            0x974659: 'push 0x32',
            0x97465B: 'push 9',
            0x974663: 'call 0x5137e0',
            0x97469F: 'push 0x32',
            0x9746A1: 'push 9',
            0x9746A9: 'call 0x534cf0',
            0x9746EA: 'push 0xa',
            0x9746EC: 'push 7',
            0x9746F4: 'call 0x534cf0',
            0x974785: 'push 0x32',
            0x974787: 'push 9',
            0x97478F: 'call 0x5137e0',
            0x515529: 'movzx eax, byte ptr [ebp + 0xc]',
            0x51552D: 'cmp eax, 0x32',
            0x515530: 'jne 0x5156d6',
            0x51554A: 'call eax',
            0x515592: 'call 0x51e890',
        },
    )
    witnesses(
        c,
        {
            184232: 'if ( sub_5813C0((int)v33, this)',
            184233: ')(this + 1384) != 1 || (*(_DWORD *)(this + 1400) & 0x10) == 0)',
            184234: '(_BYTE *)(this + 1528) != 13 && *(_BYTE *)(this + 1528) != 14)',
            184235: '&& (*(_DWORD *)(this + 1516) != 9',
            184243: '&& *(unsigned __int8 *)(this + 1520) != 193)',
            184246: 'v1 = *(float *)(this + 1868);',
            184247: '_DWORD *)(this + 1500) == 22 && *(_BYTE *)(this + 1509) == 2 )',
            184250: '*(float *)(this + 1868) = 0.0;',
            184251: 'iscall **)(int, int))(*(_DWORD *)this + 340))(this, 12) != 0 )',
            184252: 'v31 = sub_53DBC0(this);',
            184253: 'return;',
            184255: 'if ( *(_DWORD *)(this + 1500) == 33',
            184256: '|| *(_DWORD *)(this + 1500) == 31 && *(_BYTE *)(this + 1509) == 7',
            184268: '|| *(_DWORD *)(this + 1500) == 1',
            184278: '|| *(_DWORD *)(this + 1500) == 2',
            184289: '|| *(_DWORD *)(this + 1500) == 4',
            184302: '|| *(_BYTE *)(this + 1509) == 17) )',
            199807: 'sub_4B14C0((int)this);',
            199832: 'sub_4B14C0((int)this);',
            228006: 'case 50:',
            228013: 'sub_51E890(*(_DWORD *)(v30 + 40), 21, 4, 0, 0, *v23, v23[1], v23[2]);',
            741990: '_DWORD *)(this + 1500) == 22 && *(_BYTE *)(this + 1509) == 2 )',
            741993: '*(float *)(this + 1868) = 0.0;',
            741996: 'v39 = sub_57B2B0(v51, 200);',
            742038: 'v47 = sub_534CF0((int *)this, 9, 0x32u, *v19);',
            742048: 'sub_5137E0(',
            742051: '50,',
            742069: 'v47 = sub_534CF0((int *)this, 9, 0x32u, *v17);',
            742073: 'v48 = sub_534CF0((int *)this, 7, 0xAu, *v16);',
            742079: 'sub_5137E0(',
            742082: '50,',
        },
    )


def report(c, events, record, check):
    verify(c)
    scan(c, record)
    rows = table('函式', '查 9:50', '查接球', '接球碼', '交 5137E0', '函式內有路')
    rows.extend(paths(c, events, record))
    for t, n, key, target in product((0, neighbor(1, -1), 1), range(1, 4), range(2), range(2)):
        clear, find, guard, pc = special(t, n, key, target)
        record('steal-pass', number(t), n, key, target, int(clear), hx(find), hx(guard), hx(pc), 0, 0)
    document(
        'pass',
        '2 按 S 想解 22:2，旁邊的 9:50 真的接得上嗎？',
        [
            [
                '## `4D194A → 4B14C0`：這兩處接不上',
                '',
                '固定球 1、階段 1、B+1338=0、2 仍角色 1、組 22。假定 `5813C0` 真，kind=1 時 +1400 的 0x10 位未設，+1524/28 非 11:13/14，+1516/20 非 9:186…193。這是[持球人的 S](steal-keys.md)，不是對方按 S。',
                '',
                '1. 到 `4B168A`，號非 2 或 +1868≥1 轉 `4B1BEF`：一般組白名單有 33、31、1、2、4，沒有 22。**專支**則先清 [計時](steal-counter.md)再讀 v85(12)。假走 `4B1BEA` 退出。',
                '2. 真會 `4B1708` 試 `53DBC0`；**查空 `4B1716`、找到 `4B171B` 都無條件跳 `4B28AD`**。後面的 `4B1720` 沒有前驅，`4B1728` 不會消耗 12，更到不了下面兩個傳球呼叫。只限此函式這條檢查。',
            ],
            [
                '## 補查四個立即數 50 的呼叫',
                '',
                '在 PE 全部 172 處直呼 `5137E0` 中，4 處為[佇列](steal-pop.md)模式，168 處末尾直接推 9；其號有 70 個立即數、98 個暫存器。只篩直接推 **50、9** 的四處，不猜暫存值。逐一與[原本的 402 個事件查詢](timelines.md)對上。',
                *rows,
                '',
                '* 重用[前驅圖](passing-launch.md)，從各自入口標記，條件跳轉兩側都算邊。`steal-edges` 包含原始指令的前驅，即使這些前驅本身也不可達。',
                '* `9741F0` 內另有 +1868<1 和 22:2 的比較，查的是 **鍵 200**，找到才走這兩處。分支選接球 7:1 或 7:10。不過此版沒有找到對該入口的直接 E8 或映像內小端絕對位址；**不把它接到 2 的按鍵**。',
                '* 以上既不否定其他來源帶號 50，也不保證 `5137E0` 每次都走到 `51552D`。若真正走到並中 50，仍可到[另一個 21:4](steal-pop.md)；與能從本機 22:2 按出是兩個問題。',
            ],
        ],
        check,
    )
