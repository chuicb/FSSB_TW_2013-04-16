"""Trace the ordinary 1013 path and the extra full-court queue used after a score."""

from collections import Counter

import peer
import wire
from client import instructions, require, row, single, table
from clocks import number
from periods import refs

TABLES = {
    'loose-ball': 'caller call block group no last name lookup Cline',
}
CATCH = 0x4E1910
DIVES = 0x4C86C0
STEAL_TEST = 0x4C8DF0
BYPASS = 0x4DF450


def dive_flag(fn, y, distance, *, lowered=False, steal=0):
    """Finite values, on the state-2 arms *after* other gates. None = not this call."""
    if fn == STEAL_TEST:
        if single(y) > single(1.8):
            return None
        return int(single(steal * 0.03) > single(distance))
    require(fn == DIVES, 'dive arm')
    return int(single(y) <= single(0.9 if lowered else 1.2) and single(distance) < single(2.4))


def dive_comparisons(c):
    # In particular, the return of 53A560 lives in ST(0) in spite of the C signature.
    instructions(
        c,
        {
            0x4D199A: 'cmp dword ptr [edx + 0x4f8], 2',
            0x4D19A6: 'mov ecx, dword ptr [eax + 0x5a4]',
            0x4D19AF: 'cmp dword ptr [ebp - 0x18], 2',
            0x4D19B5: 'cmp dword ptr [ebp - 0x18], 3',
            0x4D19C6: 'movzx ecx, byte ptr [eax + 0x2a8]',
            0x4D19D4: 'call 0x4c86c0',
            0x4C8811: 'push 0xc',
            0x4C881B: 'mov edx, dword ptr [eax + 0x154]',
            0x4C88C8: 'mov eax, dword ptr [edx + 0x8c]',
            0x4C88D9: 'cmp dword ptr [edx + 0x4f8], 3',
            0x4C89E3: 'cmp dword ptr [ecx + 0x4f8], 2',
            0x4C89F0: 'fld dword ptr [0x107e4a0]',
            0x4C8A02: 'movzx ecx, byte ptr [eax + 0x544]',
            0x4C8A0D: 'fld dword ptr [0x107ddc4]',
            0x4C8A16: 'fld dword ptr [ebp - 0xc]',
            0x4C8A19: 'fld dword ptr [ebp - 0x14]',
            0x4C8A1C: 'fcompp',
            0x4C8A20: 'test ah, 5',
            0x4C8A23: 'jp 0x4c8b1d',
            0x4C8B1D: 'fldz',
            0x4C8B1F: 'fstp dword ptr [ebp - 0xc]',
            0x4C8B3B: 'add ecx, 0x4bc',
            0x4C8B59: 'call 0x53a560',
            0x4C8B5E: 'fstp dword ptr [ebp - 0x18]',
            0x4C8B61: 'fld dword ptr [ebp - 0x18]',
            0x4C8B64: 'fcomp qword ptr [0x107ebe8]',
            0x4C8B6C: 'test ah, 5',
            0x4C8B6F: 'jp 0x4c8c69',
            0x4C8C64: 'jmp 0x4c8d58',
            0x4C8E15: 'push 0xc',
            0x4C8E1F: 'mov edx, dword ptr [eax + 0x154]',
            0x4C8E5F: 'fcomp qword ptr [0x107ebb0]',
            0x4C8E67: 'test ah, 0x41',
            0x4C8E6A: 'jne 0x4c8e79',
            0x4C8E6F: 'call 0x5106b0',
            0x4C8E82: 'cmp dword ptr [edx + 0x4f8], 2',
            0x4C8ECB: 'call 0x53a560',
            0x4C8ED0: 'fstp dword ptr [ebp - 0x10]',
            0x4C8EDC: 'fild dword ptr [ecx + 0x50]',
            0x4C8EDF: 'fmul qword ptr [0x107ebf0]',
            0x4C8EE5: 'fstp dword ptr [ebp - 0x14]',
            0x4C8EE8: 'fld dword ptr [ebp - 0x10]',
            0x4C8EEB: 'fld dword ptr [ebp - 0x14]',
            0x4C8EEE: 'fcompp',
            0x4C8EF2: 'test ah, 0x41',
            0x4C8EF5: 'jne 0x4c8f07',
            0x4DF47F: 'xor eax, eax',
            0x4DF481: 'je 0x4df610',
        },
    )
    require(
        [number(c, a, 'f') for a in (0x107E4A0, 0x107DDC4)] == [single(1.2), single(0.9)]
        and [number(c, a) for a in (0x107EBE8, 0x107EBB0, 0x107EBF0)] == [single(2.4), single(1.8), 0.03],
        'dive thresholds',
    )
    require(
        '0.0 >=' in c.lines[195877] and 'v2 <= (double)(float)0.0' in c.lines[195972], 'two C distance gaps'
    )


def branch(fn, pc):
    if fn == DIVES:
        if pc < 0x4C89E3:
            return '球 3', 0
        if pc < 0x4C8B1D:
            return '球 2、高於門檻', 0
        if pc < 0x4C8C69:
            return '球 2、距離 <2.4f', 1
        return '球 2、距離 ≥2.4f', 0
    if fn == STEAL_TEST:
        return '抄截欄比較', int(pc < 0x4C8F07)
    if fn == BYPASS:
        require(0x4DF481 < pc < 0x4DF610, 'entry jump')
        return '入口常真跳過', 1
    require(fn in (0x4DFC60, 0x526CE0), f'unreviewed pickup call {fn:X}')
    return '另一支', 1


def calls(c, motions, record):
    """Count physical calls, not decompiler lines. Recover arguments and join real selector names."""
    dive_comparisons(c)
    groups = Counter()
    names = {}
    for pc in c.xrefs({CATCH})[CATCH]:
        fn = c.fn_at(pc)
        code = c.asm(fn)
        i = next(i for i, op in enumerate(code) if op == (pc, 'call', hex(CATCH)))
        g, n, flag = map(wire.integer, wire.push_args(code, i, 3))
        desc, expected = branch(fn, pc)
        require(g == 23 and 1 <= n <= 7 and flag == expected, f'pickup arguments {pc:X}')
        (a,) = motions[g, n]
        names[n] = a.name
        groups[fn, desc, flag, n] += 1
        record('loose-ball', f'{fn:X}', f'{pc:X}', desc, g, n, flag, a.name, f'{a.va:X}', a.line)
    require(groups.total() == 49 and set(names) == set(range(1, 8)), 'pickup callers')
    lines = table('4E1910 的呼叫端', '區段', '末參數', '動作碼 23 中的編號 × PE 點數')
    for fn, desc, flag in dict.fromkeys(k[:3] for k in groups):
        counts = {n: k for n in sorted(names) if (k := groups[fn, desc, flag, n])}
        lines.append(row(f'{fn:X}', desc, flag, '、'.join(f'{n} × {v}' for n, v in counts.items())))
    lines += [
        '',
        '動作對照（一般選名，非技能預覽）：' + '、'.join(f'`{n} → {names[n]}`' for n in sorted(names)) + '。',
    ]
    return lines


def verify_queue(c, motions):
    # The nearest player's team is a push at A474D2, not an uninitialised C local.
    instructions(
        c,
        {
            0xA48440: 'call 0x580ba0',
            0xA4847C: 'call 0x580d60',
            0xA48490: 'call 0x580c20',
            0xA484A6: 'mov dword ptr [ecx + 0x61c], eax',
            0xA484AC: 'mov dword ptr [0x11b6084], 5',
            0xA484E7: 'call 0xa47360',
            0x580BF8: 'cmp eax, dword ptr [edx + 0x20]',
            0x580C02: 'movzx edx, byte ptr [ecx + 0x3a9]',
            0x580CC2: 'cmp eax, dword ptr [edx + 0x40]',
            0x580CC5: 'jg 0x580cd6',
            0x580D27: 'call 0xaeaa00',
            0x580EBE: 'call 0x487d10',
            0x580EC9: 'fild dword ptr [ecx + 0x40]',
            0x580ECF: 'fmul qword ptr [0x111e370]',
            0x580ED5: 'fsubp st(1)',
            0x580EE4: 'test ah, 1',
            0x580EE7: 'jne 0x580ef5',
            0xA4747C: 'call 0xa577f0',
            0xA47486: 'je 0xa47578',
            0xA474B1: 'mov edx, dword ptr [ecx + 0x61c]',
            0xA474BE: 'call 0x57b2b0',
            0xA474CF: 'mov ecx, dword ptr [eax + 0x20]',
            0xA474D2: 'push ecx',
            0xA474F2: 'mov eax, dword ptr [edx + 0x8c]',
            0xA474F8: 'call eax',
            0xA47515: 'call 0x5808b0',
            0xA47539: 'fld dword ptr [0x107a8e8]',
            0xA47552: 'add ecx, 0x334',
            0xA47558: 'call 0xa59a60',
            0xA4756B: 'mov dword ptr [edx + 0x6b0], ecx',
            0x5808D1: 'fstp dword ptr [ebp + 0xc]',
            0x580926: 'call 0x53f3e0',
            0x53F3EA: 'mov eax, dword ptr [eax + 0x594]',
            0x580937: 'cmp ecx, dword ptr [eax + 0x20]',
            0x580979: 'call 0x487d10',
            0x58098E: 'jne 0x58099e',
            0x5809BF: 'fstp dword ptr [ebp + 0xc]',
            0x580A10: 'cmp edx, dword ptr [ecx + 0x20]',
            0x580A50: 'call 0x487d10',
            0x580A65: 'jne 0x580a75',
            0xA45D27: 'cmp dword ptr [0x11b6084], 5',
            0xA45DF9: 'movzx ecx, byte ptr [eax + 0x344]',
            0xA45E2D: 'mov ecx, dword ptr [eax + 0x5a8]',
            0xA45E36: 'cmp dword ptr [ebp - 0x30], 1',
            0xA45E4F: 'fld dword ptr [0x107a8e8]',
            0xA45E65: 'call 0xa59a60',
            0xA45FB7: 'fsub dword ptr [ebp + 8]',
            0xA45FC9: 'fcomp qword ptr [0x111e340]',
            0xA45FD4: 'jp 0xa46042',
            0xA45FE2: 'cmp dword ptr [ebp - 0x74], 1',
            0xA45FE6: 'je 0xa45ff6',
            0xA4603B: 'call 0xa59b40',
            0xA4B9C9: 'cmp dword ptr [0x11b6084], 5',
            0xA4BA44: 'mov dword ptr [edx + 0x5a8], 1',
            0xA4BA80: 'push 1',
        },
    )
    require(number(c, 0x107A8E8, 'f') == 0.5 and number(c, 0x111E370) == 10, 'queue tick / weight')
    refs(
        c,
        {
            0xA45CB0: [0xA48EFC],
            0xA45EA0: [0xA48F0E],
            0xA4B9C0: [0xA45FFF],
            0xA4BC00: [0xA4BA8B],
            0xA1A530: [0x986270, 0x99F24B, 0xA0CCA2],
            0xA08AD0: [],
            0xA089D0: [0x97BA1A, 0x98BB46, 0xA2742D],
            0x4DB210: [0x98D844, 0xA17C47],
        },
    )
    instructions(
        c,
        {
            0xA273DB: 'add edx, 0x418',
            0xA273E8: 'add eax, 0x448',
            0xA273F4: 'add ecx, 0x40c',
            0xA27408: 'add eax, 0x400',
            0xA27418: 'call 0xa25270',
            0xA2742A: 'mov ecx, dword ptr [eax + 0x7c]',
            0xA27444: 'mov dword ptr [ecx + 0x44c], edx',
            0xA2745C: 'add ecx, 0x34',
            0xA2745F: 'call 0x549600',
            0xA1A668: 'push 1',
            0xA1A66D: 'call 0xa08cb0',
            0xA1A691: 'mov dword ptr [eax + 0x7c], ecx',
            0xA08CBC: 'call 0xa08e20',
            0xA08E39: 'call 0xa09750',
            0xA09762: 'mov dword ptr [ecx + 8], 0',
            0xA089DC: 'cmp dword ptr [eax + 0x10], 0',
            0xA089F4: 'call 0xa08a40',
            0xA08A5A: 'mov ecx, dword ptr [eax + 8]',
            0xA08A05: 'mov dword ptr [ecx + 0x10], 0',
            0xA17B05: 'cmp dword ptr [ecx + 0x80], 2',
            0xA17B14: 'cmp dword ptr [edx + 0x80], 4',
            0xA17B2A: 'cmp dword ptr [eax + 0x44], 0',
            0xA17B49: 'add ecx, 0x34',
            0xA17B9E: 'mov ecx, dword ptr [eax + 0x4c]',
            0xA17BAE: 'je 0xa17bc2',
            0xA17BB0: 'cmp dword ptr [ebp - 0x258c], 2',
            0xA17CBF: 'call 0x4db1e0',
            0xA17CCD: 'call 0x549550',
            0xA17D05: 'add ecx, 0x1c',
            0x4DB222: 'mov byte ptr [ecx + 0x344], 1',
            0x4DB232: 'mov dword ptr [eax + 0x4f8], 2',
            0x4DB268: 'mov eax, dword ptr [edx + 0xc0]',
            0x4DB278: 'add ecx, 0x4bc',
            0x4DB2F5: 'push 0x19',
            0x4DB2F7: 'push 2',
            0x4DB2FC: 'call 0x52cf00',
        },
    )
    require([m.name for m in motions[2, 25]] == ['N_RUN_1'], 'inbound motion')


def verify_return(c):
    for layer in peer.LAYERS.values():
        if layer != 'Host':
            fn = c.u32(c.vt['CLogicLayer_' + layer] + 104)
            require(fn == (0x9912B0 if layer == 'GamePractice' else 0xA1B740), f'{layer} v26')
    instructions(
        c,
        {
            0x4E193E: 'call 0x5813c0',
            0x4E1946: 'test edx, edx',
            0x4E1948: 'jne 0x4e194f',
            0x4E194A: 'jmp 0x4e1ae3',
            0x4E1958: 'movzx edx, byte ptr [ecx + 0x344]',
            0x4E1978: 'mov dword ptr [edx + 0x5dc], 0x17',
            0x4E199A: 'cmp dword ptr [edx + 0x80], 1',
            0x4E19A1: 'je 0x4e19bc',
            0x4E19AC: 'movzx edx, byte ptr [ecx + 0x344]',
            0x4E19B3: 'test edx, edx',
            0x4E19B5: 'jne 0x4e19bc',
            0x4E19B7: 'jmp 0x4e1ae3',
            0x4E1A5C: 'mov eax, dword ptr [edx + 0x68]',
            0x4E1A5F: 'call eax',
            0xA1B885: 'movzx ecx, byte ptr [ebp + 0x14]',
            0xA1B890: 'call 0xc6f680',
            0xA1B8ED: 'movzx ecx, byte ptr [ebp + 0x14]',
            0xA1B8F8: 'call 0xc6f680',
            0xA56A1A: 'lea eax, [ebp - 0x11]',
            0xA56A21: 'call 0xc6f0e0',
            0xA56ABE: 'lea ecx, [ebp - 0x11]',
            0xA56AC5: 'call 0xc6f0e0',
            0xA56B00: 'cmp dword ptr [edx + 0x80], 0',
            0xA56B09: 'mov byte ptr [ebp - 0x11], 0',
            0xA56B21: 'movzx ecx, byte ptr [ebp - 0x11]',
            0xA56B25: 'cmp ecx, 1',
            0xA56B4E: 'cmp dword ptr [0x11b6084], 5',
            0xA56BD7: 'cmp dword ptr [eax + 0x6b0], edx',
            0xA56BDF: 'mov dword ptr [0x11b65c0], 2',
            0xA56BF9: 'mov byte ptr [ebp - 0x11], 0',
            0xA56C33: 'cmp dword ptr [ebp - 0x4098], 2',
            0xA56C42: 'fld dword ptr [0x107e41c]',
            0xA56C48: 'fstp dword ptr [edx + 0xcc]',
            0xA56C4E: 'mov dword ptr [0x11b6084], 6',
            0xA56C66: 'call 0xa46070',
            0xA25B6B: 'call 0xa1b970',
            0xA25C19: 'push 0x3f5',
            0xA25C31: 'call 0xa17310',
            0xA25C48: 'add ecx, 0x1c',
            0xA25C4B: 'call 0x549600',
            0xA4A359: 'mov dword ptr [0x11b6084], 1',
            0xA4A388: 'mov edx, dword ptr [ecx + 0x6b0]',
            0xA4A3A6: 'mov byte ptr [eax + 0x344], 0',
            0xA4A427: 'call 0x584d80',
            0xA4A43D: 'call 0xa47220',
            0xA4A49B: 'call 0xa48660',
        },
    )
    require(number(c, 0x107E41C, 'f') == 3, 'H+204')
