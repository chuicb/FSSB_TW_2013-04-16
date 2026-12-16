"""Separate animation notifications from time queries; join court motion choices without picking a file."""

import re
import struct
from collections import Counter, defaultdict
from itertools import product

import origins
import releases
from client import BASE, ROOT, instructions, publish, require, row, single, table
from releases import query_time
from timelines import decimal
from ui_calls import ATOM, arguments

# C literal in 52EF50, PE atom call, conditional effect of a match (not just a time query).
NOTICES = {
    'ShootOut': (239889, 0x52F8EA, '11/12 → 4E6960，18 → 513560；不是加分'),
    'BlockStart': (239910, 0x52F98E, '相等即跳 5346B7'),
    'Block': (239913, 0x52F9CA, '相等即跳 5346B7'),
    'BlockIn': (239916, 0x52FA06, '4F4300；按子碼和 +1744 分支'),
    'BlockOut': (239923, 0x52FA4D, '50DC30；+1744=1 有排入球狀態 2 的路徑'),
    'TipOut': (239930, 0x52FA94, '5118D0；+1748 非零才進入'),
    'TipIn': (239937, 0x52FADB, '16/17 且 +1748 非零 → 4D6650'),
    'BallIn': (240033, 0x52FFA7, '另有狀態 23；18 且 +1748 非零、球 +1348=0 → 4D6650'),
    'BlockOk': (240055, 0x53008D, '看 +1744=3/8/1、5813C0 和 +1384，呼叫層 +356'),
    'CatchIn': (240073, 0x5301D0, '先 4F4300；+1744=3 且查到對象可到 4D6650'),
}
TABLES = {
    **origins.TABLES,
    'court-events': 'group no ordinal condition call name list source index frames order '
    + ' '.join(NOTICES)
    + ' '
    + releases.COLUMNS
    + ' shotClass',
    'hook-times': 'list shot block shotClip blockClip rawOut rawIn queryOut queryIn minOpen maxClosed sampleOffset atMin atMax',
}
HOOKS = (1, 21, 22)
BLOCKS = (8, 9, 10, 13, 15, 16, 18, 19)


def states(source, prefix):
    result = {}
    for n, line in enumerate(source.splitlines(), 1):
        m = re.fullmatch(
            rb'\s*' + prefix + rb'_([A-Z0-9_]+)\s*=\s*(\d+)\s*',
            line.partition(b'--')[0],
        )
        if m:
            key = int(m[2])
            require(key not in result, f'duplicate state L{n}')
            result[key] = (n, m[1].decode('ascii'))
    return result


def verify_notify(c):
    for vt in (0x1082624, 0x108288C, 0x10ACCD4):
        require(c.u32(vt + 100) == 0x52EF50, f'character v25 {vt:X}')
    code = c.asm(0x52EF50)
    for key, (n, pc, _) in NOTICES.items():
        i = code.index((pc, 'call', hex(ATOM)))
        require(
            c.fn(n) == 0x52EF50 and f'"{key}"' in c.lines[n] and arguments(c, code, i, 1) == (key,),
            key,
        )
    require(c.pe.startswith(b'EN_AnimNotify\0', 0x10BA8F4 - BASE), 'event atom')
    instructions(
        c,
        {
            0x105D9B3: 'push 0x10ba8f4',
            0x105D9B8: 'mov ecx, 0x11ed7b0',
            0x105D9BD: 'call 0xb323e0',
            0xB412B5: 'fadd dword ptr [eax + 0x40]',
            0xB412C7: 'test ah, 0x41',
            0xB412FD: 'fld dword ptr [eax + 0x38]',
            0xB41303: 'fadd dword ptr [ecx + 0x40]',
            0xB4130F: 'test ah, 0x41',
            0xB4131E: 'fstp dword ptr [eax + 0x54]',
            0xB4132B: 'add eax, 4',
            0xB4132F: 'mov ecx, dword ptr [0x11ed7b0]',
            0xB41344: 'mov edx, dword ptr [eax + 0x64]',
            0xB41347: 'call edx',
            0x52EF9B: 'cmp eax, dword ptr [0x11ed7b0]',
            0x52F949: 'cmp dword ptr [ebp - 0x657c], 0xb',
            0x52F952: 'cmp dword ptr [ebp - 0x657c], 0xc',
            0x52F95B: 'cmp dword ptr [ebp - 0x657c], 0x12',
            0x52F96C: 'call 0x4e6960',
            0x52F979: 'call 0x513560',
            0x52F9BA: 'jmp 0x5346b7',
            0x52F9F6: 'jmp 0x5346b7',
            0x52FA38: 'call 0x4f4300',
            0x52FA7F: 'call 0x50dc30',
            0x52FAC6: 'call 0x5118d0',
            0x52FB20: 'cmp dword ptr [eax + 0x6d4], 0',
            0x52FB35: 'mov dword ptr [edx + 0x4f8], 1',
            0x52FB52: 'call 0x4d6650',
            0x52FB75: 'cmp dword ptr [eax + 0x6d4], 0',
            0x52FDD1: 'call 0x4d6650',
            0x530078: 'call 0x4d6650',
            0x530206: 'call 0x4f4300',
            0x530282: 'call 0x4d6650',
            0x4F465B: 'call 0x53a3d0',
            0x4F4692: 'call 0x480650',
            0x4F4A62: 'mov dword ptr [eax + 0x55c], 2',
            0x4F4A6C: 'push 1',
            0x4F4A74: 'call 0x49bdc0',
            0x4F4A7F: 'mov byte ptr [eax + 0x6c9], 1',
            0x4F4C31: 'call 0x4d6650',
            0x50DC45: 'cmp dword ptr [eax + 0x6d0], 1',
            0x50DE2E: 'call 0x53a3d0',
            0x50DE4E: 'call 0x480650',
            0x5118DA: 'cmp dword ptr [eax + 0x6d4], 0',
            0x511947: 'call 0x480650',
            0x4D6A2F: 'call 0x480650',
            0x4D6A67: 'mov dword ptr [edx + 0x508], eax',
            0x4D6A7E: 'mov dword ptr [edx + 0x504], ecx',
        },
    )


def verify_queries(c, queries):
    calls = {q.va: (q.event, q.group, q.number, q.lines) for q in queries}
    for va, fields in {
        0x4E9E64: ('BlockIn', 19, None, (210508,)),
        0x4E9EB7: ('ShootOut', None, None, (210512,)),
        0x50E753: ('TipIn', 16, 1, (224977,)),
    }.items():
        require(calls[va] == fields, f'event arguments {va:X}')
    instructions(
        c,
        {
            0x4CC0AA: 'mov al, byte ptr [eax + 0x6c9]',
            0x4CC18A: 'fld dword ptr [eax + 0x724]',
            0x4C6F55: 'cmp dword ptr [ebp - 0x14], 0xc',
            0x4C6F65: 'sub edx, 1',
            0x4C6F6B: 'cmp dword ptr [ebp - 0x58], 0x1a',
            0x4C6F74: 'movzx ecx, byte ptr [eax + 0x4c7188]',
            0x4C6F7B: 'jmp dword ptr [ecx*4 + 0x4c7170]',
            0x4C6F89: 'call 0x4e9590',
            0x4E95BC: 'mov dword ptr [ebp - 0x608], ecx',
            0x4E95EC: 'cmp dword ptr [ecx + 0x568], 1',
            0x4E95F8: 'call 0x5807f0',
            0x4E95FD: 'mov dword ptr [ebp - 0xe8], eax',
            0x4E960B: 'mov eax, dword ptr [edx + 0x4e8]',
            0x4E9611: 'mov dword ptr [ebp - 0xe8], eax',
            0x4E962B: 'mov dword ptr [ecx + 0x5dc], 0x13',
            0x4E9657: 'call 0x4cc180',
            0x4E965C: 'fstp dword ptr [ebp - 0x20]',
            0x4E9676: 'mov ecx, dword ptr [eax + 0x5dc]',
            0x4E967C: 'mov dword ptr [ebp - 0x3c], ecx',
            0x4E9685: 'mov cl, byte ptr [eax + 0x5e5]',
            0x4E968B: 'mov byte ptr [ebp - 0xd], cl',
            0x4E96DB: 'call 0x53a510',
            0x4E9738: 'call 0x53a510',
            0x53A524: 'call 0x477f30',
            0x53A529: 'fldz',
            0x53A531: 'call 0x487d10',
            0x53A53E: 'call 0x487d60',
            0x4E9764: 'fstp dword ptr [ebp - 0x14]',
            0x4E97A3: 'mov edx, dword ptr [ecx + 0x1298]',
            0x4E97AF: 'cmp dword ptr [ebp - 0x3c4], 1',
            0x4E97B8: 'mov dword ptr [ebp - 0x18], 1',
            0x4E97CF: 'mov dword ptr [ebp - 0xf0], 1',
            0x4E97DE: 'fcomp qword ptr [0x111e340]',
            0x4E97E9: 'jne 0x4e97f2',
            0x4E97EB: 'mov dword ptr [ebp - 0x18], 1',
            0x4E97F2: 'push 0',
            0x4E97FB: 'mov ecx, dword ptr [ebp - 0xe8]',
            0x4E9808: 'call 0x546c20',
            0x4E980D: 'mov byte ptr [ebp - 0x25], al',
            0x4E984C: 'call 0x4ebfc0',
            0x4E985A: 'fstp qword ptr [ebp - 0x610]',
            0x4E9865: 'fadd qword ptr [ebp - 0x610]',
            0x4E986B: 'fstp dword ptr [ebp - 0xec]',
            0x4E9860: 'call 0x549020',
            0x549032: 'cmp dword ptr [eax + 0x5a4], 1',
            0x549042: 'cmp dword ptr [ecx + 0x5dc], 2',
            0x5490BC: 'cmp dword ptr [eax + 0x8dc], 1',
            0x5490C8: 'mov dword ptr [ecx + 0x8dc], 2',
            0x5490D7: 'fstp dword ptr [edx + 0x8e0]',
            0x5490DD: 'fld dword ptr [0x107eb40]',
            0x5490EB: 'cmp dword ptr [eax + 0x5dc], 2',
            0x546C97: 'mov byte ptr [ebp - 0x27], 8',
            0x546CA7: 'mov byte ptr [ebp - 0x28], 9',
            0x546CB7: 'mov byte ptr [ebp - 0x29], 0xa',
            0x546CCA: 'movzx ecx, byte ptr [eax + 0x306]',
            0x546CD5: 'mov byte ptr [ebp - 0x2a], 0xd',
            0x546CEE: 'movzx ecx, byte ptr [eax + 0x331]',
            0x546CF9: 'mov byte ptr [ebp - 0x2b], 0x12',
            0x546D46: 'call 0x549e30',
            0x546D4B: 'mov byte ptr [ebp - 0x2c], 0x13',
            0x4E9871: 'fld dword ptr [0x107ef3c]',
            0x4E987A: 'fld dword ptr [0x107a8b4]',
            0x4E9883: 'cmp dword ptr [ebp - 0x3c], 0xc',
            0x4E988D: 'cmp edx, 0x15',
            0x4E9896: 'cmp eax, 0x16',
            0x4E989B: 'fld dword ptr [0x107ddc8]',
            0x4E98A4: 'fld dword ptr [0x107ddc4]',
            0x4E9B71: 'cmp dword ptr [ebp - 0x18], 0',
            0x4E9B75: 'je 0x4ebca6',
            0x4E9B7E: 'fcomp qword ptr [0x107e940]',
            0x4E9B92: 'fld dword ptr [ebp - 0xec]',
            0x4E9B9C: 'test ah, 1',
            0x4E9B9F: 'jne 0x4ebca6',
            0x4E9BA5: 'fld dword ptr [ebp - 0x48]',
            0x4E9BA8: 'fld dword ptr [ebp - 0x20]',
            0x4E9BAF: 'test ah, 0x41',
            0x4E9BB2: 'jne 0x4ebca6',
            0x4E9BBB: 'fld dword ptr [ebp - 0x40]',
            0x4E9BC2: 'test ah, 1',
            0x4E9BC5: 'jne 0x4ebca6',
            0x4E9BCB: 'mov eax, dword ptr [ebp - 0xe8]',
            0x4E9BD4: 'fmul qword ptr [0x111e348]',
            0x4E9BD1: 'fild dword ptr [eax + 0x4c]',
            0x4E9BE0: 'fiadd dword ptr [ecx + 0x38]',
            0x4E9BF2: 'fisub dword ptr [edx + 0x60]',
            0x4E9BE3: 'fdiv qword ptr [0x107ab58]',
            0x4E9BE9: 'fadd qword ptr [0x107ddb0]',
            0x4E9BEF: 'mov edx, dword ptr [ebp + 8]',
            0x4E9BF5: 'fmul qword ptr [0x107ab40]',
            0x4E9BFB: 'fadd qword ptr [0x107eea8]',
            0x4E9C07: 'cmp dword ptr [ebp - 0x3c], 0xc',
            0x4E9C15: 'cmp eax, 0x15',
            0x4E9C1E: 'cmp ecx, 0x16',
            0x4E9C29: 'fmul qword ptr [0x107e940]',
            0x4E9C3B: 'fcomp qword ptr [0x111e370]',
            0x4E9C5C: 'fcomp qword ptr [0x107e4a8]',
            0x4E9C97: 'fmul qword ptr [0x107e940]',
            0x4E9CA9: 'fcomp qword ptr [0x111e370]',
            0x4E9CCA: 'fcomp qword ptr [0x107ea40]',
            0x4E9CFD: 'fld dword ptr [eax + 0xc]',
            0x4E9CF8: 'call 0x545460',
            0x4E9D36: 'fld dword ptr [eax + 0x134]',
            0x4E9D45: 'fld dword ptr [ecx + 0xe4]',
            0x4E9D57: 'fadd dword ptr [ebp - 0x120]',
            0x4E9D5D: 'fadd dword ptr [ebp - 0xfc]',
            0x4E9D63: 'fsub dword ptr [ebp - 0x118]',
            0x4E9D75: 'movzx eax, byte ptr [edx + 0x8c0]',
            0x4E9DA7: 'push 1',
            0x4E9DAA: 'fld dword ptr [ebp - 0x124]',
            0x4E9D86: 'fmul qword ptr [0x107e420]',
            0x4E9DB9: 'call 0x4cbf20',
            0x4E9DCB: 'mov dword ptr [edx + 0x6d0], 1',
            0x4E9DF6: 'mov dword ptr [ecx + 0x6d0], 0',
            0x4E9E00: 'cmp dword ptr [0x11b68a8], 0',
            0x4E9E12: 'mov byte ptr [ebp - 0x25], 0xf',
            0x4E9E21: 'mov byte ptr [ebp - 0x25], 0x10',
            0x4E9E57: 'movzx ecx, byte ptr [ebp - 0x25]',
            0x4E9E5E: 'mov ecx, dword ptr [ebp - 0x608]',
            0x4E9E69: 'fstp dword ptr [ebp - 0x128]',
            0x4E9EA8: 'movzx edx, byte ptr [ebp - 0xd]',
            0x4E9EAD: 'mov eax, dword ptr [ebp - 0x3c]',
            0x4E9EB1: 'mov ecx, dword ptr [ebp - 0x608]',
            0x4E9EBC: 'fstp dword ptr [ebp - 0x11c]',
            0x4E9EC9: 'fld dword ptr [ebp - 0x11c]',
            0x4E9ECF: 'fsub dword ptr [ebp - 0x20]',
            0x4E9ED2: 'fsubr dword ptr [ebp - 0x128]',
            0x4E9ED8: 'fstp dword ptr [ebp - 0xf8]',
            0x4E9EEE: 'jne 0x4ea26c',
            0x4EA097: 'call 0x5dde50',
            0x4EA0A4: 'fld dword ptr [ebp - 0xf8]',
            0x4EA0BF: 'call 0x5de030',
            0x4EA39E: 'mov dword ptr [eax + 0x6d0], 0',
            0xB3B5FD: 'fstp dword ptr [ebp - 0x38]',
            0x534D6A: 'fstp dword ptr [ebp - 0x20]',
            0x534D76: 'fstp dword ptr [ebp - 0x24]',
            0x50E33D: 'call 0x50ecb0',
            0x50E384: 'call 0x50ece0',
            0x50E3BA: 'call 0x5ded00',
            0x50E3D6: 'movzx ecx, byte ptr [eax + 0x53b]',
            0x50E421: 'call 0x50ed10',
            0x50E468: 'call 0x50ed40',
            0x50E545: 'mov dword ptr [ecx + 0x5dc], 0x10',
            0x50E55B: 'movzx ecx, byte ptr [eax + 0x53a]',
            0x50E5FF: 'fstp dword ptr [ebp - 0x40]',
            0x50E66A: 'call 0x53bdf0',
            0x50E758: 'fstp dword ptr [ebp - 0x28]',
            0x50E78D: 'call 0x5de810',
            0x50E7A8: 'fadd qword ptr [ecx + 0x520]',
            0x50E7AE: 'fadd dword ptr [ebp - 0x28]',
            0x50E7D3: 'call 0x5de030',
            0x50E7D8: 'mov byte ptr [ebp - 0x41], al',
            0x50E81D: 'call 0x5ded00',
            0x50EA13: 'call 0x53df30',
            0x50EA73: 'call 0x53a560',
            0x50EA78: 'fstp dword ptr [ebp - 0x54]',
            0x50EA7E: 'fcomp qword ptr [0x111e350]',
            0x50EB12: 'call 0x53a560',
            0x50EB17: 'fstp dword ptr [ebp - 0x48]',
            0x50EB1B: 'fld dword ptr [0x107e90c]',
            0x50EB88: 'call 0x53df30',
            0x50EBB9: 'fcomp qword ptr [0x107ebb0]',
            **dict.fromkeys((0x50EDCB, 0x50F2C1, 0x50F2F0, 0x50F31F), 'movzx ecx, byte ptr [eax + 0x30d]'),
            0x50EDE2: 'mov byte ptr [ebp - 5], 9',
            0x50F2D8: 'mov byte ptr [ebp - 5], 0xa',
            0x50F307: 'mov byte ptr [ebp - 5], 0xb',
            0x50F336: 'mov byte ptr [ebp - 5], 0xc',
            0x50F421: 'push 0x10',
            0x50F44C: 'mov eax, dword ptr [edx + 0x88]',
            0x50F6AF: 'mov dword ptr [edx + 0x6d4], eax',
            0x50F7AE: 'mov dword ptr [ecx + 0x6d4], 0',
        },
    )
    chosen = tuple(i + 1 for i in range(27) if c.u32(0x4C7170 + 4 * c.pe[0x4C7188 - BASE + i]) == 0x4C6F82)
    require(chosen == HOOKS, 'hook cases')
    for va, value in [
        (0x111E348, 3),
        (0x107AB58, 4),
        (0x107DDB0, 100),
        (0x107AB40, 0.5),
        (0x107EEA8, 20.5),
        (0x107E940, single(0.6)),
        (0x111E370, 10),
        (0x107E4A8, 60),
        (0x107EA40, 70),
        (0x107E420, single(0.3)),
    ]:
        require(struct.unpack_from('<d', c.pe, va - BASE)[0] == value, f'block constant {va:X}')
    for addr, n in [
        (0x107EB40, 1.3),
        (0x107EF3C, 0.2),
        (0x107A8B4, 0.4),
        (0x107DDC8, 0.7),
        (0x107DDC4, 0.9),
    ]:
        require(
            struct.unpack_from('<f', c.pe, addr - BASE)[0] == single(n),
            f'window {addr:X}',
        )


def event_cells(clip):
    if clip is None:
        return ('',) * (1 + len(NOTICES))
    by_name = defaultdict(list)
    order = []
    for ev in clip.events:
        if ev.name in NOTICES:
            order.append(ev.name)
            by_name[ev.name].append(decimal(ev.fraction * clip.frames / clip.rate))
    return (','.join(order), *(','.join(by_name[key]) for key in NOTICES))


def candidates(idx, motions, groups):
    for (group, no), assignments in sorted(motions.items()):
        if group not in groups:
            continue
        for i, choice in enumerate(assignments, 1):
            if choice.condition == 'overwritten':
                continue
            for bank in ('M', 'F'):
                for clip in idx.get(bank, choice.name) or [None]:
                    yield group, no, i, choice, bank, clip


def hook_window(no, out, inside):
    require(no in HOOKS, 'not the hook branch')
    lo, hi = (single(n) for n in ((0.2, 0.4) if no == 1 else (0.7, 0.9)))
    qout, qin = query_time(out), query_time(inside)
    delta = qin - qout
    return qout, qin, lo, hi, delta, single(lo + delta), single(hi + delta)


def hook_report(clips, record):
    out = [
        '',
        '## 一條勾射火鍋分支：查詢常數何時抵銷',
        '',
        '`4C6CE0` → `4C6F89` → `4E9590`。按跳表從狀態 12 只收子碼 1、21、22。下表只代入時間，不代入方向、位置、機率或同步條件，不是實測成功窗。',
        '',
        '1. 對方計時 t 取自角色 +1828（`4CC18A`）。先要求 `lo < t ≤ hi`。`4E9E64` 查 `19:b,BlockIn`，`4E9EB7` 查 `12:s,ShootOut`。s 取對方狀態子碼，但兩次 ECX 都是防守者，故各在同一份 M 或 F 清單找段。',
        '2. b 的候選來自 `546C20` L250961–251004（第三參數 0）：8、9、10，另看 +774、+817 加 13、18，還有改用 19 的路徑。失敗臂在 `11B68A8` 非零時可把 8/9 改成 15/16；保留這兩碼，不把失敗臂當成功。',
        '3. `Q = 534CF0`：段內首筆時間轉單精度，加約 0.1 再轉單精度。`4E9EC9–4E9ED8` 算 `u = Q(BlockIn) − (Q(ShootOut) − t)`。若 `Q(ShootOut) ≤ t`，另臂把 +1744 清零。還沒到且有解，才可見 `4EA0BF → 5DE030` 以 u 試取位置。',
        '',
        '水平距離從約 0.6 至 `4EBFC0(P+56, P+76, P+320) + 549020()`，含兩端。`4E962B` 已寫角色狀態 19，不能照搬 `549020` 的狀態 2 分支；但 +1444 與 +2268 都是 1 時還有回約 1.3 的分支，並寫 +2268、+2272（L252036–252065）。',
        '',
        '`4E9B71` 還要過方向條件：`53A510` 兩次取得由目標角色朝籃框、朝防守者的水平單位向量（極短時可為零）。`info+4760` 不為 1 要內積非負；為 1 則允許負值，負值另會改選子碼。L210437–210485 另取 `V`（角色 +1384 為 1 時是 G，否則 P）與對方紀錄 `T`。先算 `((3×V[+76]+V[+56])/4+100−T[+96])×0.5+20.5`，乘約 0.6，再限於 10…60（12:21、22）或 10…70（此處其他）。',
        '',
        '之後才加 `545460` 所回物件 +12 及 V[+308]、減 T[+228]；角色 +2240 非零再乘約 0.3，`4E9DB9` 呼叫 `4CBF20(值,1)`。不能把 60 / 70 當作最後機率上限。各基底見[運算式](shot-inputs.md)。',
        '',
        '單位秒。末欄是在兩端代入的 u 參考值（**左端不含**）；Q 的 0.1 在相減時大致抵銷，在單獨比較時仍在。`hook-times.tsv` 保留兩個原時間、兩個 Q 及差值。',
    ] + table('清單', 's', 'b', 'lo < t ≤ hi', 'Q(ShootOut)', 'Q(BlockIn)', 'u − t', '兩端 u')
    for bank, s, b in product(('M', 'F'), HOOKS, BLOCKS):
        shots, blocks = clips[12, s, bank], clips[19, b, bank]
        require(shots and blocks, f'missing hook clip {bank}/{s}/{b}')
        for shot, block in product(shots, blocks):
            release, meet = shot.event_time('ShootOut'), block.event_time('BlockIn')
            require(release is not None and meet is not None, 'missing hook time')
            values = hook_window(s, release, meet)
            qout, qin, lo, hi, delta, start, end = values
            require(qout > hi, f'window includes release query {bank}/{s}/{b}')
            record(
                'hook-times',
                bank,
                s,
                b,
                shot.key,
                block.key,
                *(decimal(n) for n in (release, meet, *values)),
            )
            out.append(
                row(
                    bank,
                    s,
                    b,
                    f'({lo:.1f}, {hi:.1f}]',
                    f'{qout:.6f}',
                    f'{qin:.6f}',
                    f'{delta:+.6f}',
                    f'{start:.6f} / {end:.6f}',
                )
            )
    out += [
        '',
        '這批候選每一列的 Q(ShootOut) 都高於 hi。不能由此跳過入口的 +1737、`5813C0` 等其他路徑上的條件，也不能推定實際載入的是這些片段。',
    ]
    return out


def report(c, idx, motions, queries, exceptions, samples, record, check):
    verify_notify(c)
    verify_queries(c, queries)
    releases.verify_time(c, queries)
    pairs = releases.mapping(c)
    classes = releases.classes(c, motions)
    release_counts = defaultdict(Counter)
    source = (ROOT / 'work_dreamAI/Script/system_const.lua').read_bytes()
    groups = {n: v for n, v in states(source, b'STATE').items() if 11 <= n <= 20}
    require(sorted(groups) == list(range(11, 21)), 'court state names')
    stats = defaultdict(Counter)
    clips = defaultdict(list)
    unique = defaultdict(set)
    for g, n, i, choice, bank, clip in candidates(idx, motions, groups):
        bucket = stats[g, bank]
        bucket['rows'] += 1
        order, *times = event_cells(clip)
        if g in releases.TIME_CALL:
            kind = 'missing' if clip is None else 'hit' if clip.event_time('ShootOut') is not None else 'absent'
            release_counts[g, n][kind] += 1
        record(
            'court-events',
            g,
            n,
            i,
            choice.condition,
            f'{choice.va:X}',
            choice.name,
            bank,
            clip.source if clip else '',
            clip.index if clip else None,
            clip.frames if clip else None,
            order,
            *times,
            *releases.fields(g, n, clip, pairs, exceptions),
            classes[n] if g == 11 else None,
        )
        if clip is None:
            bucket['missing'] += 1
            continue
        clips[g, n, bank].append(clip)
        unique[g, bank].add(clip.key)
        if not order:
            bucket['none'] += 1
        else:
            bucket.update(order.split(','))
    out = [
        '# 出手、火鍋和爭球：播放通知與事件查詢',
        '',
        '[判讀](../court.md) · [SAP 名單](timelines.md) · [運算式](shot-inputs.md) · [通知與查詢](../../tools/audit/court_events.py) · [出手分支](../../tools/audit/releases.py) · [位置取樣](../../tools/audit/origins.py)',
        '',
        '## 通知不等於查時間',
        '',
        '`B40EC0` L957009、957059–957076：有事件表且啟用的這一段迴圈，跳過 `≤ 舊值+偏移` 的前綴，逐筆處理到 `> 新值+偏移` 才停。偏移在播放紀錄 +64；這不是 `534CF0` 的 0.1。`B4132F…47` 交 `EN_AnimNotify` 和事件鍵給 v25（+100）。`105D9B0` L1964089、`52EF9B` L239591 比對同一全域鍵。',
        '',
        '角色虛表 `1082624 / 108288C / 10ACCD4` 的 v25 都是 `52EF50`。下列是本次追的十個分支；只說該通知在這裡的處理，不代表其他函式不用同名鍵。查詢數是 402 個 `534CF0` 直接呼叫點中的同鍵數。',
    ] + table('鍵', '取鍵 C 行', '取鍵 call', '相等時的路徑', '查詢數')
    freq = Counter(q.event for q in queries)
    for event, (line, pc, note) in NOTICES.items():
        out.append(row(event, line, f'{pc:X}', note, freq[event]))
    out += [
        '',
        '## 哪些段真的含這些鍵',
        '',
        f'`court-events.tsv` 共 {sum(v["rows"] for v in stats.values())} 列。逐一對照 `43E550` 的組 11–20；名稱取 `system_const.lua` 大寫 `STATE_` 作旁證，不用後段混合大小寫的另一套編號。保留條件分支與同名多段；排除 `19:14` 被覆寫的第一筆。',
        '',
        '「列」含未見同名段的佔位列；「異段」按來源和序號去重；「無鍵」指有段但無這十個鍵。其餘按展開列加總事件次數，不是不同片段數或遊戲出現頻率。未列三鍵 BlockStart、Block、BlockOk 仍保留在 TSV。',
    ] + table(
        '組',
        'Lua 名稱 / 行',
        '清單',
        '列',
        '未見',
        '異段',
        '無鍵',
        'ShootOut',
        'BlockIn',
        'BlockOut',
        'CatchIn',
        'TipIn',
        'TipOut',
        'BallIn',
    )
    for g, (line, tag) in sorted(groups.items()):
        for bank in ('M', 'F'):
            counts = stats[g, bank]
            out.append(
                row(
                    g,
                    f'{tag} / {line}',
                    bank,
                    counts['rows'],
                    counts['missing'],
                    len(unique[g, bank]),
                    counts['none'],
                    *(
                        counts[k]
                        for k in (
                            'ShootOut',
                            'BlockIn',
                            'BlockOut',
                            'CatchIn',
                            'TipIn',
                            'TipOut',
                            'BallIn',
                        )
                    ),
                )
            )
    out += [
        '',
        '### 從同一個碼回到 SAP',
        '',
        '以下列檔內時間，秒數取六位小數；全表的 `order` 保留這十鍵在檔案中的先後。查詢只取首筆；不要給播放通知也加 0.1。',
    ] + table('碼', '清單', '名稱', '段', '檔內鍵及時間')
    for key in [
        (11, 1),
        (11, 115),
        (11, 116),
        (11, 117),
        (11, 118),
        (12, 1),
        (12, 21),
        (12, 22),
        (16, 1),
        (16, 9),
        (17, 1),
        (18, 9),
        (18, 14),
        (19, 4),
        (19, 8),
        (19, 14),
        (19, 17),
    ]:
        for bank in ('M', 'F'):
            for clip in clips[*key, bank]:
                seq = ', '.join(
                    f'{ev.name} {ev.fraction * clip.frames / clip.rate:.6f}'
                    for ev in clip.events
                    if ev.name in NOTICES
                )
                out.append(row(f'{key[0]}:{key[1]}', bank, clip.name, clip.key, seq))
    out += releases.moves(c, motions, classes)
    out += releases.comparison(release_counts, pairs, exceptions)
    out += origins.report(c, samples, clips, pairs, record)
    out += hook_report(clips, record)
    out += [
        '',
        '## 籃板的查詢沒有相減',
        '',
        '`50E753` L224975–224986 明推 16 和 1，和稍後 `50ED70` 可能選的子碼不同。此臂用 `time + 球+1312 + Q(16:1,TipIn)` 查 `5DE030`，不扣掉另一個 Q。',
    ] + table('清單', '16:1 候選', 'TipIn 原時間', '查詢 Q', '直接查同鍵同碼的 call')
    pcs = ', '.join(f'{q.va:X}' for q in queries if (q.group, q.number, q.event) == (16, 1, 'TipIn'))
    for bank in ('M', 'F'):
        for clip in clips[16, 1, bank]:
            t = clip.event_time('TipIn')
            require(t is not None, 'rebound event')
            out.append(row(bank, clip.key, decimal(t), decimal(query_time(t)), pcs))
    out += [
        '',
        '`50E3BA` 讀解的 airball；為真或球 +1339 非零，距離與高度改取 `50ED10 / 50ED40`。另有球 +1338=1 用當下球座標的分支。`50ED70` L225165–225182、225279–225316 依方向參數 1…4 預設子碼 1、3、5、7；`P+781`（F45）非零且該次餘數非零時可換 9…12。預測用 16:1 並不保證最後選到 1。',
        '',
        '`50E7D8` 保留取樣回傳值；L224988–224998 的條件可另取當前球座標。若回傳非零，L225015–225022 已帶 0 進 `50ED70` 並返回。`50EA73…7E` 先存 `53A560` 的距離再與 2 比較，不能按 L225045–225048 看成常數 135 與 2 比。`50EB12…C4` 再檢查距離、角度、y 上下界。即使這些都通過也不是直接持球。',
    ]
    publish('court-events.md', out, check)
