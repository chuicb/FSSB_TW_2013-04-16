"""Counters to two tempting generalizations: 43 is not a type, and +.3 is not a time floor."""

from itertools import product

from client import instructions, require, row, single, table
from creation_ui import witnesses
from opening_probe import compact
from passing_outcomes import override
from passing_probe import document, hx, indexed, ins, literal
from passing_ranges import MIDDLE, SHORT
from passing_timing import LISTS, adjusted

TABLES = {
    'passing-43': 'caller cmpVA branch branchVA target jump case writeVA no',
    'passing-adjust': 'list n flag outNo takeNo t w release receive combined extended finalT finalCombined',
}
JUMPS = {0x4AF7BB: (0x4AF7EB, 0x4B0A40), 0x4AFE64: (0x4AFE97, 0x4B0A60), 0x4B0849: (0x4B087C, 0x4B0A90)}


def extend(t, w, out, take, flag):
    current = adjusted(t, w, out, take)
    change = bool(flag and current < single(0.2))
    result = single(single(t) + 0.3) if change else single(t)
    return current, change, result, adjusted(result, w, out, take)


def pending(c, record):
    for fn, count in ((SHORT, 12), (MIDDLE, 9)):
        pcs = [pc for pc, op, arg in c.asm(fn) if op == 'cmp' and arg.endswith('+ 0x5f4], 0x2b')]
        require(len(pcs) == count, '43 count')
        for i, pc in enumerate(pcs):
            branch, op, arg = ins(c, pc, 1)
            target = int(arg, 0)
            if fn == SHORT:
                store, _, _ = ins(c, pc, 2)
                require(op == 'jne' and target == ins(c, pc, 3)[0], hx(pc))
                entries = [(i // 3 + 1, store)]
                jump = None
            elif pc in JUMPS:
                jump, base = JUMPS[pc]
                require(op == 'jne' and ins(c, jump)[2] == f'dword ptr [ecx*4 + {base:#x}]', hx(pc))
                entries = [(j + 1, indexed(c, base, j)) for j in range(4)]
            else:
                require(op == 'je', '43 skip')
                record('passing-43', hx(fn), hx(pc), op, hx(branch), hx(target), '', '', '', '')
                continue
            for case, va in entries:
                _, cmd, a = ins(c, va)
                require(
                    cmd == 'mov' and a.startswith('byte ptr [ebp - ') and int(a.split(', ')[1], 0) == 70 + case,
                    hx(va),
                )
                record(
                    'passing-43', hx(fn), hx(pc), op, hx(branch), hx(target), hx(jump), case, hx(va), 70 + case
                )


def report(c, times, record, check):
    instructions(
        c,
        {
            0x4A67B2: 'mov byte ptr [ebp - 0x3d], 0',
            0x4A67B6: 'cmp dword ptr [0x11b6a2c], 0',
            0x4A68D4: 'mov dword ptr [ebp - 0x3c], eax',
            0x4A68D7: 'mov byte ptr [ebp - 0x3d], 1',
            0x4A6902: 'jmp dword ptr [eax*4 + 0x4a9ed0]',
            0x4A6941: 'call 0x53bca0',
            0x4A6D9E: 'sub edx, 1',
            0x4A6DBA: 'jmp dword ptr [eax*4 + 0x4a9ee0]',
            0x4A6DFB: 'cmp dword ptr [ebp - 0x3c], 0',
            0x4A6DFF: 'jle 0x4a790e',
            0x4A70C9: 'cmp dword ptr [ebp + 0xc], 2',
            0x4A70CF: 'cmp dword ptr [ebp + 0xc], 3',
            0x4A70D3: 'jne 0x4a7227',
            0x4A721D: 'call 0x5137e0',
            0x4A7222: 'jmp 0x4a7909',
            0x4A7227: 'cmp dword ptr [ebp + 0xc], 1',
            0x4A722B: 'jne 0x4a75b9',
            0x4A7231: 'movzx ecx, byte ptr [ebp - 0x3d]',
            0x4A7239: 'mov byte ptr [ebp - 0x55], 5',
            0x4A723F: 'mov dl, byte ptr [ebp - 0x45]',
            0x4A7242: 'mov byte ptr [ebp - 0x55], dl',
            0x4A7317: 'mov byte ptr [ebp - 0x46], 0x63',
            0x4A731D: 'mov byte ptr [ebp - 0x46], 0x64',
            0x4A736F: 'cmp dword ptr [edx + 0x5f4], 0x2b',
            0x4A7378: 'mov byte ptr [ebp - 0x46], 0x47',
            0x4A7380: 'cmp eax, 0x63',
            0x4A7389: 'cmp ecx, 0x64',
            0x4A738E: 'fldz',
            0x4A7390: 'fstp dword ptr [ebp - 0x44]',
            0x4A7448: 'fstp dword ptr [ebp - 0x44]',
            0x4A748A: 'call 0x534cf0',
            0x4A74D8: 'call 0x534cf0',
            0x4A74E7: 'fld dword ptr [ebp - 0x10]',
            0x4A74EA: 'fadd dword ptr [ebp - 0x44]',
            0x4A74ED: 'fadd dword ptr [ebp - 0x18]',
            0x4A74F0: 'fsub dword ptr [ebp - 0x14]',
            0x4A74F3: 'fstp dword ptr [ebp - 0x30]',
            0x4A74F6: 'movzx ecx, byte ptr [ebp - 0x3d]',
            0x4A74FC: 'je 0x4a7529',
            0x4A74FE: 'fld dword ptr [ebp - 0x30]',
            0x4A7501: 'fcomp qword ptr [0x107ddb8]',
            0x4A7509: 'test ah, 5',
            0x4A750C: 'jp 0x4a7529',
            0x4A750E: 'fld dword ptr [ebp - 0x10]',
            0x4A7511: 'fadd qword ptr [0x107e570]',
            0x4A7517: 'fstp dword ptr [ebp - 0x10]',
            0x4A751A: 'fld dword ptr [ebp - 0x10]',
            0x4A751D: 'fadd dword ptr [ebp - 0x44]',
            0x4A7520: 'fadd dword ptr [ebp - 0x18]',
            0x4A7523: 'fsub dword ptr [ebp - 0x14]',
            0x4A7526: 'fstp dword ptr [ebp - 0x30]',
            0x4A7565: 'fld dword ptr [ebp - 0x10]',
            0x4A756C: 'fld dword ptr [ebp - 0x30]',
            0x4A7573: 'fld dword ptr [ebp - 0x44]',
            0x4A75AF: 'call 0x5137e0',
            0x4AF7D3: 'sub eax, 1',
            0x4AF7DC: 'cmp dword ptr [ebp - 0x218], 3',
            0x4AFE7F: 'sub eax, 1',
            0x4AFE88: 'cmp dword ptr [ebp - 0x248], 3',
            0x4B0864: 'sub eax, 1',
            0x4B086D: 'cmp dword ptr [ebp - 0x2ac], 3',
        },
    )
    witnesses(
        c,
        {
            179394: 'a3 == 43',
            179772: 'case 1:',
            179773: 'v168 != 0',
            179812: '43',
            179813: '71',
            179834: '7, v161',
            179838: '9, v165',
            179841: 'v168 != 0',
            179843: 'v180 + 0.3',
            179849: '5137E0',
            183404: '71',
            183577: '71',
            183852: '71',
            184331: '43',
            184347: 'v29 = 1',
        },
    )
    require(
        indexed(c, 0x4A9EE0, 0) == 0x4A6DC1
        and literal(c, 0x4A7501)[3] == single(0.2)
        and literal(c, 0x4A7511)[3] == 0.3,
        'exception constants',
    )
    pending(c, record)
    examples = []
    for g, n, out, t, w in product(LISTS, (1, 6, 7, 8, 9), (1, 2, 71, 99, 100), (0.2, 0.4, 0.5), (0, 0.1)):
        if out in (99, 100) and w:
            continue
        take = override(n) or 5
        (a,), (b,) = times[9, out, g], times[7, take, g]
        value, changed, t2, result = extend(t, w, a.returned, b.returned, n > 5)
        record(
            'passing-adjust',
            g,
            n,
            int(n > 5),
            out,
            take,
            t,
            w,
            compact(a.returned),
            compact(b.returned),
            compact(value),
            int(changed),
            compact(t2),
            compact(result),
        )
        if g == 'M' and out == 1 and n == 6 and not w:
            examples.append(row(t, f'{value:.7f}', int(changed), compact(t2), compact(result)))
    document(
        'adjust',
        '另外兩個條件：待播 43 與傳者加 0.3',
        [
            [
                '## 兩個 43 不是同一欄',
                '',
                '型別 a3=43 在 L179394、183157 是參數比較；而此處的 43 是 `C+1524`。四個[指定鍵入口](passing-inputs.md)會先排除 +1524=43，[12 的路徑](passing-selection.md)則另有 43 的分支，不可合併。',
                '',
                '在 `4A6430` 查出 12 處後者，依 4 個方向每組 3 處，各可寫 `71 / 72 / 73 / 74`。`4AEA80` 有 9 處，6 處等於就跳過一段，3 處等於進四格跳表。`passing-43.tsv` 空 case 表前一種跳過，不代表動作號為零。',
            ],
            [
                '## 只有一處看到這次重算',
                '',
                '限 `4A6DBA` 第 1 格、N>0、型 1，`4A75AF` 那一個終點。按[前一個測試](passing-outcomes.md)的覆寫旗 `ebp−3D`，決定入碼 5 或 40/41/39/38。`4A736F` 待播 43 可把出碼改成 71。出碼 99、100 令 W=0，其餘用轉角。這裡是先 `4A748A` 查入再 `4A74D8` 查出。',
                '',
                '若旗非零且合成後的 float **小於** float(0.2)，`4A7511` 把 T 加 double(0.3)，存回 float 再重算合成。只做一次，不把合成值直接改成 0.2。`4A721D` 型 2/3 已跳開，不能將這個規則套給[六人例](passing-example.md)。',
                '',
                '以下孤立比較：M、N=6、出 1 入 40、W=0，T 直接代入，不代表上游可以產生每一列。',
                *table('給定 T', '初次合成', '加一次', '新 T', '末次合成'),
                *examples,
            ],
        ],
        check,
    )
