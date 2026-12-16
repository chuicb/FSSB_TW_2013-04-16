"""Hand-off from the 50 reviewed launch sites. One call to 5137E0 need not mean one v124."""

from collections import Counter
from itertools import product
from typing import NamedTuple

from client import instructions, require, row, single, table
from creation_ui import csv, witnesses
from opening_probe import compact, direct
from passing_outcomes import OVERRIDES, override
from passing_probe import CHAR, document, hx, indexed, ins, slots
from passing_short import ALT, EVEN, ODD

TABLES = {
    'passing-sender-calls': 'target caller callVA',
    'passing-sender': 'id K kind arg5 launch outNo inNo motion Wdiv resetRecipients count immediate last1511',
    'passing-steps': 'id step arm write1511 targetVA current1500 current1509 set1664 v99 VA mode',
    'passing-mode': 'mode local testLocal v30 v78 queue1232',
    'passing-delay': 'armed old1828 dt W reached end1664 end1828 end1660 arg',
}
CALLS = {
    0x516390: (0x4859D5, 0x962A97, 0x9696A2),
    0x49DF50: (
        0x513F4E,
        0x514217,
        0x514509,
        0x514807,
        0x5149EE,
        0x514BC9,
        0x514D17,
        0x515109,
        0x5152E1,
        0x51541E,
        0x51551F,
        0x5156CC,
        0x515B72,
        0x515D2E,
        0x515F08,
        0x51625E,
        0x5162A2,
        0x516438,
    ),
}
SPECIAL = {3, 41, 65, 70, *range(37, 41), *range(66, 70), *ALT}
LONG_RECEIVE = {n: 21 + i for group in (37, 66) for i, n in enumerate(range(group, group + 4))}


class Step(NamedTuple):
    branch: str
    value: int
    target: int
    group: int
    no: int
    arm: int
    idle: int | None
    send: int
    mode: int


def high(n):
    return {-9: 27, -8: 26, -7: 28}.get(n, 11)


def low(n):
    return 25 if n == -6 else 10


def code(m, n):
    return override(n) or ((2 if m in EVEN else 1) if n > 0 else high(n) if m in EVEN else low(n))


def steps(k, t, n, m):
    """Only the subdomain emitted by passing_short / passing_long, assuming no intervening mutations."""
    if t == 7:
        value = (override(n) or 5) if n > 0 else high(n) if m == 3 else low(n)
        yield Step('7先行', value, 0x514147, 1, 1, 1, 0, 0x514217, 2)
    if t == 2 and m != 70:
        require(m in ODD + EVEN, 'type 2 subdomain')
        yield Step('2直接', code(m, n), 0x5144B1, 9, m, 0, None, 0x514509, 0)
    elif m in SPECIAL:
        value = high(n) if n <= 0 else LONG_RECEIVE.get(m, 2 if m == 3 else 17)
        if k == 1 and m == 70:
            value = 26 if n <= 0 else 43
        yield Step('特定碼', value, 0x515A7C, 1, 1, 1, 0, 0x515B72, 2)
    else:
        require(m in (*ODD, *EVEN, 1, 2, 88) and t in (3, 7), 'default subdomain')
        yield Step('其餘', code(1, n), 0x516086, 1, 1, 1, 1, 0x5162A2, 2)


def reset(t, n):
    return ('逐人' if n == 0 else '目標') if t == 7 else '—'


def effect(mode, local):
    require(mode in (0, 1, 2), '49DF50 mode')
    send = (0x49E38F if mode == 0 else 0x49E222) if mode != 1 and local else None
    play, queue = {0: (0x49E431, 0x49E490), 1: (0x49E064, 0x49E0B7), 2: (None, None)}[mode]
    return send, play, queue


def delay(armed, elapsed, dt, w):
    if armed:
        elapsed = single(single(elapsed) + single(dt))
        if elapsed >= single(w):
            return True, 0, 0.0, 0.0
    return False, int(armed), elapsed, w


def compares(c, fn, lo, hi):
    return sorted(int(arg.split(', ')[-1], 0) for pc, op, arg in c.asm(fn) if lo <= pc <= hi and op == 'cmp')


def verify(c):
    instructions(
        c,
        {
            0x5137F5: 'mov byte ptr [eax + 0x778], 0',
            0x513802: 'mov byte ptr [ecx + 0x6c9], 0',
            0x51380F: 'mov byte ptr [edx + 0x6cc], 0',
            0x513828: 'mov dword ptr [eax + 0x5d8], edx',
            0x513840: 'mov byte ptr [eax + 0x5e4], dl',
            0x51384C: 'mov ecx, dword ptr [ebp + 0x14]',
            0x51384F: 'mov dword ptr [eax + 0x690], ecx',
            0x513878: 'fld dword ptr [ebp + 0x28]',
            0x51387B: 'fstp dword ptr [ecx + 0x670]',
            0x513887: 'fld dword ptr [ebp + 0x2c]',
            0x51388A: 'fstp dword ptr [edx + 0x674]',
            0x513896: 'fld dword ptr [ebp + 0x24]',
            0x513899: 'fstp dword ptr [eax + 0x67c]',
            0x5138A8: 'mov dword ptr [ecx + 0x590], edx',
            0x513A70: 'call 0x52d1a0',
            0x513A7E: 'mov dword ptr [edx + 0x644], eax',
            0x513AAD: 'call 0x57b2b0',
            0x52D1AD: 'mov dword ptr [eax + 0x5f4], ecx',
            0x52D1B9: 'mov byte ptr [edx + 0x5f8], al',
            0x513C49: 'cmp dword ptr [ebp + 0x3c], 1',
            0x513C55: 'cmp dword ptr [ebp + 0x3c], 6',
            0x513C67: 'cmp dword ptr [ebp + 0x3c], 0x12',
            0x513C6B: 'jne 0x513ce8',
            0x513C73: 'call 0x53a370',
            0x513C9C: 'call 0x53a3a0',
            0x513F5A: 'cmp dword ptr [ebp + 0x3c], 7',
            0x513F5E: 'jne 0x51421c',
            0x513F6A: 'cmp dword ptr [ecx + 0x690], 0',
            0x513F71: 'je 0x513f80',
            0x513F79: 'call 0x53a3a0',
            0x513F99: 'call 0x57b3c0',
            0x513FAA: 'call 0x57b3e0',
            0x513FBE: 'call 0x53a3a0',
            0x513FDE: 'mov byte ptr [ecx + 0x5e7], 5',
            0x514028: 'jmp dword ptr [eax*4 + 0x5162c0]',
            0x5140DF: 'mov byte ptr [edx + 0x5e7], 0xb',
            0x514103: 'mov byte ptr [ecx + 0x5e7], 0xa',
            0x51410A: 'mov edx, dword ptr [ebp + 0x3c]',
            0x51410F: 'fld dword ptr [ebp + 0x28]',
            0x514115: 'mov eax, dword ptr [ebp + 0x14]',
            0x51411F: 'mov edx, dword ptr [ecx + 0x4e8]',
            0x514128: 'movzx ecx, byte ptr [ebp + 0xc]',
            0x51412D: 'mov edx, dword ptr [ebp + 8]',
            0x514141: 'mov eax, dword ptr [edx + 0x1f0]',
            0x514147: 'call eax',
            0x5141B5: 'mov byte ptr [edx + 0x680], 1',
            0x5141C2: 'mov dword ptr [eax + 0x5dc], 1',
            0x5141D2: 'mov byte ptr [ecx + 0x5e5], 1',
            0x5141E2: 'mov dword ptr [edx + 0x5ec], eax',
            0x5141F1: 'mov byte ptr [ecx + 0x5f0], dl',
            0x5141F7: 'push 0',
            0x514207: 'mov eax, dword ptr [edx + 0x18c]',
            0x51420D: 'call eax',
            0x51420F: 'push 2',
            0x514217: 'call 0x49df50',
            0x51421C: 'cmp dword ptr [ebp + 0x3c], 2',
            0x514220: 'jne 0x514515',
            0x51422A: 'cmp ecx, 0x46',
            0x51422D: 'je 0x514515',
            0x514252: 'cmp edx, 0x3a',
            0x514274: 'mov byte ptr [ecx + 0x5e7], 2',
            0x5142BE: 'jmp dword ptr [eax*4 + 0x5162d0]',
            0x514369: 'mov byte ptr [ecx + 0x5e7], 0xb',
            0x514379: 'cmp edx, 0x33',
            0x5143B6: 'mov byte ptr [ecx + 0x5e7], 1',
            0x514400: 'jmp dword ptr [eax*4 + 0x5162e0]',
            0x51446D: 'mov byte ptr [ecx + 0x5e7], 0xa',
            0x514474: 'mov edx, dword ptr [ebp + 0x3c]',
            0x514479: 'fld dword ptr [ebp + 0x28]',
            0x51447F: 'mov eax, dword ptr [ebp + 0x14]',
            0x514489: 'mov edx, dword ptr [ecx + 0x4e8]',
            0x514492: 'movzx ecx, byte ptr [ebp + 0xc]',
            0x514497: 'mov edx, dword ptr [ebp + 8]',
            0x51449E: 'mov ecx, dword ptr [eax + 0x28]',
            0x5144AB: 'mov eax, dword ptr [edx + 0x1f0]',
            0x5144B1: 'call eax',
            0x5144BC: 'mov dword ptr [ecx + 0x5ec], edx',
            0x5144CB: 'mov byte ptr [eax + 0x5f0], cl',
            0x5144E3: 'mov dword ptr [edx + 0x5dc], ecx',
            0x5144FB: 'mov byte ptr [edx + 0x5e5], cl',
            0x514501: 'push 0',
            0x514509: 'call 0x49df50',
            0x514510: 'jmp 0x5162a9',
            0x514515: 'cmp dword ptr [ebp + 0x3c], 6',
            0x514519: 'jne 0x514813',
            0x514813: 'cmp dword ptr [ebp + 0x3c], 0x10',
            0x514817: 'jne 0x5149f8',
            0x5149F8: 'cmp dword ptr [ebp + 0x3c], 0xd',
            0x5149FC: 'jne 0x514bda',
            0x514BDA: 'cmp dword ptr [ebp + 0x3c], 0xe',
            0x514BDE: 'jne 0x514d23',
            0x514D23: 'movzx eax, byte ptr [ebp + 0xc]',
            0x5156DA: 'cmp eax, 3',
            0x5156DD: 'je 0x515772',
            0x515745: 'cmp edx, 0x46',
            0x515769: 'cmp eax, 0x62',
            0x51576C: 'jne 0x515b7c',
            0x515778: 'cmp dword ptr [ecx + 0x690], 0',
            0x51577F: 'jle 0x5158fd',
            0x515843: 'mov byte ptr [edx + 0x5e7], 2',
            0x515867: 'mov byte ptr [edx + 0x5e7], 0x15',
            0x51588B: 'mov byte ptr [edx + 0x5e7], 0x16',
            0x5158AC: 'mov byte ptr [edx + 0x5e7], 0x17',
            0x5158CD: 'mov byte ptr [edx + 0x5e7], 0x18',
            0x5158F4: 'mov byte ptr [edx + 0x5e7], 0x11',
            0x515956: 'mov byte ptr [ecx + 0x5e7], 0xb',
            0x515988: 'mov ecx, dword ptr [eax + 0x1298]',
            0x515994: 'cmp dword ptr [ebp - 0xc8], 1',
            0x5159A5: 'cmp edx, 0x46',
            0x5159B4: 'cmp dword ptr [eax + 0x690], 0',
            0x5159C3: 'mov byte ptr [ecx + 0x5e7], 0x2b',
            0x515A2D: 'mov byte ptr [edx + 0x5e7], 0xb',
            0x515A3A: 'mov byte ptr [eax + 0x5e7], 0x1a',
            0x515A41: 'mov ecx, dword ptr [ebp + 0x3c]',
            0x515A46: 'fld dword ptr [ebp + 0x28]',
            0x515A4C: 'mov edx, dword ptr [ebp + 0x14]',
            0x515A56: 'mov ecx, dword ptr [eax + 0x4e8]',
            0x515A5F: 'movzx eax, byte ptr [ebp + 0xc]',
            0x515A76: 'mov eax, dword ptr [edx + 0x1f0]',
            0x515A7C: 'call eax',
            0x515B10: 'mov byte ptr [ecx + 0x680], 1',
            0x515B1D: 'mov dword ptr [edx + 0x5dc], 1',
            0x515B2D: 'mov byte ptr [eax + 0x5e5], 1',
            0x515B3D: 'mov dword ptr [ecx + 0x5ec], edx',
            0x515B4C: 'mov byte ptr [eax + 0x5f0], cl',
            0x515B52: 'push 0',
            0x515B62: 'mov edx, dword ptr [eax + 0x18c]',
            0x515B68: 'call edx',
            0x515B6A: 'push 2',
            0x515B72: 'call 0x49df50',
            0x515B77: 'jmp 0x5162a7',
            0x515B80: 'cmp eax, 0xba',
            0x515B85: 'jl 0x515d38',
            0x515D3C: 'cmp eax, 0xbe',
            0x515F18: 'cmp dword ptr [ecx + 0x690], 0',
            0x515F1F: 'jle 0x516027',
            0x515F25: 'cmp dword ptr [ebp + 0x3c], 1',
            0x515F2B: 'cmp dword ptr [ebp + 0x3c], 5',
            0x515F8B: 'mov byte ptr [ecx + 0x5e7], 1',
            0x515FD5: 'jmp dword ptr [eax*4 + 0x516380]',
            0x516042: 'mov byte ptr [ecx + 0x5e7], 0xa',
            0x516049: 'mov edx, dword ptr [ebp + 0x3c]',
            0x51604E: 'fld dword ptr [ebp + 0x28]',
            0x516054: 'mov eax, dword ptr [ebp + 0x14]',
            0x516080: 'mov eax, dword ptr [edx + 0x1f0]',
            0x516086: 'call eax',
            0x5161EC: 'mov byte ptr [ecx + 0x680], 1',
            0x5161FC: 'mov dword ptr [edx + 0x5ec], eax',
            0x51620B: 'mov byte ptr [ecx + 0x5f0], dl',
            0x51621C: 'call 0x498410',
            0x516221: 'cmp eax, 2',
            0x516224: 'jne 0x516265',
            0x51626B: 'mov dword ptr [ecx + 0x5dc], 1',
            0x51627B: 'mov byte ptr [edx + 0x5e5], 1',
            0x516282: 'push 1',
            0x516292: 'mov eax, dword ptr [edx + 0x18c]',
            0x516298: 'call eax',
            0x51629A: 'push 2',
            0x5162A2: 'call 0x49df50',
            0x5162A7: 'mov al, 1',
            0x5162AC: 'ret 0x38',
            0x49841B: 'cmp eax, 0x33',
            0x498462: 'cmp ecx, 0x3a',
            0x4984B8: 'mov eax, 1',
            0x4984CB: 'cmp edx, 0x72',
            0x4988DE: 'mov eax, 2',
        },
    )
    instructions(
        c,
        {
            0x49DFAB: 'cmp dword ptr [ebp - 0x108], 0',
            0x49DFB2: 'je 0x49e229',
            0x49DFB8: 'cmp dword ptr [ebp - 0x108], 1',
            0x49DFBF: 'je 0x49dfd3',
            0x49DFC1: 'cmp dword ptr [ebp - 0x108], 2',
            0x49DFC8: 'je 0x49e0c8',
            0x49E05E: 'mov edx, dword ptr [eax + 0x138]',
            0x49E064: 'call edx',
            0x49E0B7: 'call 0x5493e0',
            0x49E0D2: 'call 0x5813c0',
            0x49E21F: 'mov eax, dword ptr [edx + 0x78]',
            0x49E222: 'call eax',
            0x49E233: 'call 0x5813c0',
            0x49E38C: 'mov eax, dword ptr [edx + 0x78]',
            0x49E38F: 'call eax',
            0x49E42B: 'mov eax, dword ptr [edx + 0x138]',
            0x49E431: 'call eax',
            0x49E490: 'call 0x5493e0',
            0x49BB8D: 'mov edx, dword ptr [eax + 0x138]',
            0x49BB93: 'call edx',
            0x49BB95: 'cmp dword ptr [ebp + 8], 1',
            0x49BBC6: 'call 0x5813c0',
            0x49BC7F: 'mov eax, dword ptr [edx + 0x60]',
            0x49BC82: 'call eax',
            0x49BC94: 'call 0x5493e0',
            0x4859D5: 'call 0x516390',
            0x4859E7: 'call 0x51a3e0',
            0x5163BB: 'movzx ecx, byte ptr [eax + 0x680]',
            0x5163C9: 'fld dword ptr [edx + 0x724]',
            0x5163D5: 'fstp dword ptr [eax + 0x724]',
            0x5163DE: 'fld dword ptr [ecx + 0x724]',
            0x5163E7: 'fld dword ptr [edx + 0x67c]',
            0x5163ED: 'fcompp',
            0x5163F1: 'test ah, 0x41',
            0x5163F4: 'jp 0x51643d',
            0x5163F9: 'mov byte ptr [eax + 0x680], 0',
            0x516405: 'fstp dword ptr [ecx + 0x724]',
            0x516410: 'fstp dword ptr [edx + 0x67c]',
            0x516419: 'movzx ecx, byte ptr [eax + 0x5f0]',
            0x516424: 'mov eax, dword ptr [edx + 0x5ec]',
            0x51642E: 'call 0x52cf00',
            0x516433: 'push 1',
            0x516438: 'call 0x49df50',
            0x52CF50: 'mov dword ptr [eax + 0x5d8], edx',
            0x52CF62: 'mov byte ptr [eax + 0x5e4], dl',
            0x52CF6E: 'mov dword ptr [eax + 0x5dc], ecx',
            0x52CF7A: 'mov byte ptr [edx + 0x5e5], al',
            0x53A3AA: 'mov byte ptr [eax + 0x68e], 0',
            0x53A3B6: 'fstp dword ptr [ecx + 0x728]',
            0x53A3C1: 'fstp dword ptr [edx + 0x670]',
        },
    )
    slots(c, CHAR, {78: 0x534ED0, 99: 0x49B900, 124: 0x516750})
    require(compares(c, 0x5137E0, 0x5156DA, 0x515769) == sorted(SPECIAL), 'special motion list')
    require(
        compares(c, 0x498410, 0, 0x498900) == [*range(51, 59), *range(97, 106), *range(114, 186)],
        '498410 ranges',
    )
    require(ins(c, 0x514217, 1)[0] == 0x51421C, 'type 7 fallthrough')
    for jump in (0x5162C0, 0x5162D0, 0x5162E0, 0x516380):
        for i, no in enumerate(OVERRIDES):
            _, op, arg = ins(c, indexed(c, jump, i), 1)
            require(op == 'mov' and arg.endswith(f'+ 0x5e7], {no:#x}'), hx(jump))
    witnesses(
        c,
        {
            227326: '1912)',
            227331: 'a5;',
            227335: 'a10;',
            227336: 'a11;',
            227337: 'a9;',
            227338: 'a4;',
            227388: '52D1A0',
            227389: '1604)',
            227448: 'a15 == 18',
            227524: 'a15 == 7',
            227535: '57B3C0',
            227536: '53A3A0',
            227592: '+ 496',
            227614: '396',
            227615: '49DF50',
            227617: 'a3 != 70',
            227700: '+ 496',
            227706: 'a10',
            227712: '49DF50',
            227713: 'return 1',
            228048: 'case 3:',
            228157: '1511) = 26',
            228164: '+ 496',
            228230: '+ 496',
            228271: '498410',
            228282: '49DF50',
            228401: '49DF50',
            228535: '1660)',
            228540: '52CF00',
            228541: '49DF50',
            175435: '+ 312',
            175461: '+ 120',
            175491: '+ 120',
            175516: '+ 312',
            175528: '5493E0',
            174589: '5813C0',
            244561: '1678)',
            244562: '1832)',
            244563: '1648)',
        },
    )


def report(c, launches, record, check):
    verify(c)
    direct(c, 'passing-sender-calls', CALLS, record)
    counts = Counter()
    for id_, (k, t, n, ch) in enumerate(sorted(launches), 1):
        plan = list(steps(k, t, n, ch.motion))
        record(
            'passing-sender',
            id_,
            k,
            t,
            n,
            hx(ch.pc),
            *ch[1:],
            reset(t, n),
            len(plan),
            int(not plan[-1].arm),
            plan[-1].value,
        )
        for j, s in enumerate(plan, 1):
            record(
                'passing-steps',
                id_,
                j,
                s.branch,
                s.value,
                hx(s.target),
                s.group,
                s.no,
                s.arm,
                s.idle,
                hx(s.send),
                s.mode,
            )
        counts[t, csv(s.branch for s in plan)] += 1
    require(len(launches) == 273 and sum(v for (t, _), v in counts.items() if t == 7) == 39, 'sender domain')
    for mode, local in product(range(3), (0, 1)):
        record('passing-mode', mode, local, int(mode != 1), *map(hx, effect(mode, local)))
    for flag, old, dt, w in product((0, 1), (0.0, 0.125), (0.0, 0.125, 0.25), (0.0, 0.125, 0.25, 0.5)):
        do, arm, y, z = delay(flag, old, dt, w)
        record(
            'passing-delay',
            flag,
            *map(compact, (old, dt, w)),
            int(do),
            arm,
            compact(y),
            compact(z),
            1 if do else '',
        )
    document(
        'sender',
        '傳者的三個時間、兩個動作欄和一次落入下一段',
        [
            [
                '## `5137E0` 先抄哪幾欄',
                '',
                '限[近端](passing-short.md)與[遠端](passing-long.md)的 516 列代值。以 K、實傳 a15、實傳 a5 和[查詢組](passing-timing.md)去重得 273 組。表中「型」已考慮 a15 被清零，「N」改指 a5。不假設傳接雙方中途另改欄值、換虛表或查人失敗。',
                '',
                '`5137F5` 清 C+1912，保留前狀態。`51384F…A8` 寫 N 到 +1680、三座標到 +1212、合成值到 +1648、T 到 +1652、W 到 +1660，**最後目標鍵**到 +1424。`52D1A0` 清 +1524、+1528，`513A7E` 寫型到 +1604。這幾個型不在 L227448 的 `53A370` 清表。',
                '',
                '目標 P+40 的 v124 取得 `(9, 動作號, 傳者鍵, N, 合成值, 型)`。注意 +1511 是另一個 byte，**不在六個參數中**。',
                *table('型', '處理次序', '組數'),
                *(row(t, s, n) for (t, s), n in sorted(counts.items())),
                '',
                '* **2 直接**：動作號非 70，`5144B1` 先呼目標，+1516/+1520 寫入 9/號並立刻複製到 +1500/+1509，呼 `49DF50(0)` 返回。沒有這一步設 +1664，不能推論舊旗已清。',
                '* **7 先行**：N≠0 對目標、N=0 用 `57B3C0/3E0` 逐人 `53A3A0` 清各 +1678、+1832、+1648。`514147` 呼目標後設 +1664、暫為 1/1、保留 9/號，v99(0) 再 `514217 → 49DF50(2)`。下一指令就是 `51421C`，**沒有 return**。在此子集會再經下列一路，第二次呼目標和 `49DF50(2)`；不能把兩次呼叫當兩次成功送達。',
                '* **特定碼**：3、37…41、65…70、98、101、103、105。`515A7C` 呼目標，設 +1664、暫為 1/1、保留 9/號，v99(0) 和 `49DF50(2)`。**其餘**：`516086` 呼目標；表中 `498410` 皆不回 2，改 v99(1)，仍 `49DF50(2)`。',
            ],
            [
                '## `49DF50` 的三個參數值',
                '',
                '此表只看該函式；v99 `49B900` 自己也有 C.v78 和 `5493E0`，且參數非 1 時另有本機測試及 L.v24。',
                *table('參數', '5813C0 過才呼 L.v30', 'C.v78', '5493E0'),
                *(row(m, *(hx(a) or '—' for a in effect(m, 1))) for m in range(3)),
                '',
                '`516390` 只在 +1664 非零累加 +1828，存回後 **≥ +1660** 就清三欄，用 `52CF00` 套 +1516/+1520，呼 `49DF50(1)`。即使 W=0 也要走到這個檢查。`4859D5` 後面另有 `4859E7` 檢查[接者計時](passing-receiver.md)，不代表兩人一定同輪。L.v30 的資料另查[動作紀錄](passing-relay.md)。',
            ],
        ],
        check,
    )
