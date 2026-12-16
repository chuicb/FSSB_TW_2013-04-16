"""The three meanings of the incoming code, for motions 186..193 only."""

from itertools import product

from client import instructions, require, row, single, table
from creation_ui import witnesses
from opening_probe import compact
from passing_events import incoming
from passing_outcomes import OVERRIDES, override
from passing_probe import CHAR, hx, indexed, ins, slots
from passing_receiver import elapsed, lookup, play
from passing_sender import delay
from passing_timing import LISTS, candidates
from pick_finish import MID, NEAR
from pick_pass import STATUS, decision, timing
from pick_probe import document

TABLES = {
    'pick-overrides': 'role table bias index entryVA storeVA offset value',
    'pick-lookup': 'motion list name result plus1672',
    'pick-chain': 'motion kind N C1511 call124 call49DF50 receiverCase pending1520 equalSender K2clock',
    'pick-play': 'pending v84 access testLocal applied mode send31',
    'pick-timers': 'list motion kind nearD targetD T combined dt C1664 C1828 C1660 step before1832 reached',
    'pick-again': 'N flag6858 phase ifPassOut ifPassIn viaVA',
}


def pending(m, kind, n, direction=None):
    require(m in range(186, 194) and kind in (17, 18) and n in STATUS, 'quick subdomain')
    if n <= 0:
        return 10
    if kind == 18:
        require(direction in (1, 2, 3, 4), 'receiver case')
        before = 4 + direction
    else:
        before = 16 if m < 190 else 2
    return override(n) or before


def watches(combined, dt):
    t = 0.0
    for i in range(1, 129):
        ready, _, new, _ = elapsed(True, t, dt, combined)
        yield i, t, ready
        if ready:
            return
        t = new
    raise ValueError('outside bounded watch')


def verify(c, record):
    slots(c, CHAR, {99: 0x49B900, 124: 0x516750})
    instructions(
        c,
        {
            0x51384F: 'mov dword ptr [eax + 0x690], ecx',
            0x51387B: 'fstp dword ptr [ecx + 0x670]',
            0x51388A: 'fstp dword ptr [edx + 0x674]',
            0x513899: 'fstp dword ptr [eax + 0x67c]',
            0x5138A8: 'mov dword ptr [ecx + 0x590], edx',
            0x513A70: 'call 0x52d1a0',
            0x513A7E: 'mov dword ptr [edx + 0x644], eax',
            0x513AAD: 'call 0x57b2b0',
            0x513C61: 'cmp dword ptr [ebp + 0x3c], 0x11',
            0x513C65: 'je 0x513c6d',
            0x513C67: 'cmp dword ptr [ebp + 0x3c], 0x12',
            0x513C6B: 'jne 0x513ce8',
            0x513C73: 'call 0x53a370',
            0x513C7E: 'cmp dword ptr [edx + 0x690], 0',
            0x513C85: 'jne 0x513c96',
            0x513C8D: 'cmp dword ptr [eax + 0x690], 0',
            0x513C94: 'jne 0x513ca3',
            0x513C96: 'mov ecx, dword ptr [ebp - 0x14]',
            0x513C99: 'mov ecx, dword ptr [ecx + 0x28]',
            0x513C9C: 'call 0x53a3a0',
            0x513CA1: 'jmp 0x513ce8',
            0x513CE1: 'call 0x53a3a0',
            0x53A37A: 'mov byte ptr [eax + 0x680], 0',
            0x53A386: 'fstp dword ptr [ecx + 0x724]',
            0x53A391: 'fstp dword ptr [edx + 0x67c]',
            0x53A3AA: 'mov byte ptr [eax + 0x68e], 0',
            0x53A3B6: 'fstp dword ptr [ecx + 0x728]',
            0x53A3C1: 'fstp dword ptr [edx + 0x670]',
            0x515B7C: 'movzx eax, byte ptr [ebp + 0xc]',
            0x515B80: 'cmp eax, 0xba',
            0x515B85: 'jl 0x515d38',
            0x515B8F: 'cmp ecx, 0xbd',
            0x515B95: 'jg 0x515d38',
            0x515BA1: 'cmp dword ptr [edx + 0x690], 0',
            0x515BA8: 'jle 0x515c65',
            0x515BAE: 'cmp dword ptr [ebp + 0x3c], 0x12',
            0x515BB2: 'jne 0x515bc3',
            0x515BBA: 'mov byte ptr [eax + 0x5e7], 5',
            0x515BC9: 'mov byte ptr [ecx + 0x5e7], 0x10',
            0x515BD6: 'cmp dword ptr [edx + 0x690], 5',
            0x515BDD: 'jle 0x515c63',
            0x515BFB: 'sub edx, 6',
            0x515C04: 'cmp dword ptr [ebp - 0x114], 3',
            0x515C13: 'jmp dword ptr [eax*4 + 0x516360]',
            0x515C65: 'cmp dword ptr [ebp + 0x14], -6',
            0x515C69: 'jne 0x515c7a',
            0x515C80: 'mov byte ptr [ecx + 0x5e7], 0xa',
            0x515C87: 'mov edx, dword ptr [ebp + 0x3c]',
            0x515C8C: 'fld dword ptr [ebp + 0x28]',
            0x515C92: 'mov eax, dword ptr [ebp + 0x14]',
            0x515C9C: 'mov edx, dword ptr [ecx + 0x4e8]',
            0x515CA2: 'mov eax, dword ptr [edx]',
            0x515CA5: 'movzx ecx, byte ptr [ebp + 0xc]',
            0x515CAA: 'mov edx, dword ptr [ebp + 8]',
            0x515CB1: 'mov ecx, dword ptr [eax + 0x28]',
            0x515CBE: 'mov eax, dword ptr [edx + 0x1f0]',
            0x515CC4: 'call eax',
            0x515CCC: 'mov byte ptr [ecx + 0x680], 1',
            0x515CDC: 'mov dword ptr [edx + 0x5ec], eax',
            0x515CEB: 'mov byte ptr [ecx + 0x5f0], dl',
            0x515CF7: 'mov dword ptr [eax + 0x5dc], 1',
            0x515D07: 'mov byte ptr [ecx + 0x5e5], 1',
            0x515D0E: 'push 0',
            0x515D1E: 'mov edx, dword ptr [eax + 0x18c]',
            0x515D24: 'call edx',
            0x515D26: 'push 2',
            0x515D2E: 'call 0x49df50',
            0x515D33: 'jmp 0x5162a7',
        },
    )
    instructions(
        c,
        {
            0x515D38: 'movzx eax, byte ptr [ebp + 0xc]',
            0x515D3C: 'cmp eax, 0xbe',
            0x515D41: 'jl 0x515f12',
            0x515D4B: 'cmp ecx, 0xc1',
            0x515D51: 'jg 0x515f12',
            0x515D5D: 'cmp dword ptr [edx + 0x690], 0',
            0x515D64: 'jle 0x515e21',
            0x515D6A: 'cmp dword ptr [ebp + 0x3c], 0x12',
            0x515D6E: 'jne 0x515d7f',
            0x515D76: 'mov byte ptr [eax + 0x5e7], 5',
            0x515D85: 'mov byte ptr [ecx + 0x5e7], 2',
            0x515D92: 'cmp dword ptr [edx + 0x690], 5',
            0x515D99: 'jle 0x515e1f',
            0x515DB7: 'sub edx, 6',
            0x515DC0: 'cmp dword ptr [ebp - 0x118], 3',
            0x515DCF: 'jmp dword ptr [eax*4 + 0x516370]',
            0x515E21: 'cmp dword ptr [ebp + 0x14], -6',
            0x515E25: 'jne 0x515e36',
            0x515E3C: 'mov byte ptr [ecx + 0x5e7], 0xa',
            0x515E43: 'mov edx, dword ptr [ebp + 0x3c]',
            0x515E48: 'fld dword ptr [ebp + 0x28]',
            0x515E4E: 'mov eax, dword ptr [ebp + 0x14]',
            0x515E58: 'mov edx, dword ptr [ecx + 0x4e8]',
            0x515E5E: 'mov eax, dword ptr [edx]',
            0x515E61: 'movzx ecx, byte ptr [ebp + 0xc]',
            0x515E66: 'mov edx, dword ptr [ebp + 8]',
            0x515E6D: 'mov ecx, dword ptr [eax + 0x28]',
            0x515E7A: 'mov eax, dword ptr [edx + 0x1f0]',
            0x515E80: 'call eax',
            0x515E88: 'mov byte ptr [ecx + 0x680], 1',
            0x515E98: 'mov dword ptr [edx + 0x5ec], eax',
            0x515EA7: 'mov byte ptr [ecx + 0x5f0], dl',
            0x515EB3: 'mov dword ptr [eax + 0x5dc], 1',
            0x515EC3: 'mov byte ptr [ecx + 0x5e5], 1',
            0x515ED3: 'mov dword ptr [edx + 0x5ec], eax',
            0x515EE2: 'mov byte ptr [ecx + 0x5f0], dl',
            0x515EE8: 'push 0',
            0x515EF8: 'mov eax, dword ptr [edx + 0x18c]',
            0x515EFE: 'call eax',
            0x515F00: 'push 2',
            0x515F08: 'call 0x49df50',
            0x515F0D: 'jmp 0x5162a7',
            0x516807: 'mov dword ptr [ecx + 0x590], edx',
            0x516813: 'mov byte ptr [eax + 0x68e], 1',
            0x516823: 'fstp dword ptr [ecx + 0x670]',
            0x51685A: 'mov dword ptr [edx + 0x690], eax',
            0x516869: 'mov dword ptr [ecx + 0x644], edx',
            0x516879: 'call 0x52d1a0',
            0x516884: 'call 0x53a3d0',
            0x516889: 'push 0x107e668',
            0x5168BB: 'movzx eax, byte ptr [ebp + 0xc]',
            0x5168C0: 'push 7',
            0x5168C8: 'call 0x534cf0',
            0x5168D3: 'fstp dword ptr [ecx + 0x688]',
            0x517DD2: 'cmp eax, 0xbe',
            0x517DDD: 'cmp ecx, 0xbf',
            0x517DE9: 'cmp edx, 0xc0',
            0x517DF5: 'cmp eax, 0xc1',
            0x517DFA: 'jne 0x518072',
            0x517E00: 'cmp dword ptr [ebp + 0x14], 0',
            0x517E04: 'jle 0x517f57',
            0x517E0A: 'cmp dword ptr [ebp + 0x1c], 0x12',
            0x517E0E: 'jne 0x517eb8',
            0x517E1A: 'mov dword ptr [ecx + 0x5ec], 7',
            0x517E40: 'call 0x53bca0',
            0x517E5D: 'sub edx, 1',
            0x517E66: 'cmp dword ptr [ebp - 0x12194], 3',
            0x517E75: 'jmp dword ptr [eax*4 + 0x51886c]',
            0x517EBE: 'mov dword ptr [edx + 0x5ec], 7',
            0x517ECE: 'mov byte ptr [eax + 0x5f0], 2',
            0x517ED5: 'cmp dword ptr [ebp + 0x14], 5',
            0x517ED9: 'jle 0x517f52',
            0x517EEA: 'sub edx, 6',
            0x517EF3: 'cmp dword ptr [ebp - 0x12198], 3',
            0x517F02: 'jmp dword ptr [eax*4 + 0x51887c]',
            0x517F57: 'cmp dword ptr [ebp + 0x14], -6',
            0x517F66: 'mov byte ptr [ebp - 0xe0c1], 0xa',
            0x517F95: 'call 0x540640',
            0x518057: 'mov dword ptr [0x1188620], 0x18',
            0x518063: 'mov dword ptr [0x1188620], 0x14',
            0x51806D: 'jmp 0x51860a',
        },
    )
    instructions(
        c,
        {
            0x518076: 'cmp eax, 0xba',
            0x518081: 'cmp ecx, 0xbb',
            0x51808D: 'cmp edx, 0xbc',
            0x518099: 'cmp eax, 0xbd',
            0x51809E: 'jne 0x518316',
            0x5180A4: 'cmp dword ptr [ebp + 0x14], 0',
            0x5180A8: 'jle 0x5181fb',
            0x5180AE: 'cmp dword ptr [ebp + 0x1c], 0x12',
            0x5180B2: 'jne 0x51815c',
            0x5180BE: 'mov dword ptr [ecx + 0x5ec], 7',
            0x5180E4: 'call 0x53bca0',
            0x518101: 'sub edx, 1',
            0x51810A: 'cmp dword ptr [ebp - 0x1219c], 3',
            0x518119: 'jmp dword ptr [eax*4 + 0x51888c]',
            0x518162: 'mov dword ptr [edx + 0x5ec], 7',
            0x518172: 'mov byte ptr [eax + 0x5f0], 0x10',
            0x518179: 'cmp dword ptr [ebp + 0x14], 5',
            0x51817D: 'jle 0x5181f6',
            0x51818E: 'sub edx, 6',
            0x518197: 'cmp dword ptr [ebp - 0x121a0], 3',
            0x5181A6: 'jmp dword ptr [eax*4 + 0x51889c]',
            0x5181FB: 'cmp dword ptr [ebp + 0x14], -6',
            0x51820A: 'mov byte ptr [ebp - 0x100d9], 0xa',
            0x518239: 'call 0x540640',
            0x5182FB: 'mov dword ptr [0x1188620], 0x18',
            0x518307: 'mov dword ptr [0x1188620], 0x14',
            0x518311: 'jmp 0x51860a',
            0x5406C8: 'push 0x13',
            0x5406CA: 'push 1',
            0x5406CF: 'call 0x52cf00',
            0x5406D4: 'push 1',
            0x5406E4: 'call eax',
            0x54080A: 'mov dword ptr [edx + 0x5ec], 7',
            0x54081A: 'mov byte ptr [eax + 0x5f0], cl',
            0x4859D5: 'call 0x516390',
            0x4859E7: 'call 0x51a3e0',
            0x5163D5: 'fstp dword ptr [eax + 0x724]',
            0x5163E7: 'fld dword ptr [edx + 0x67c]',
            0x5163F1: 'test ah, 0x41',
            0x5163F4: 'jp 0x51643d',
            0x51642E: 'call 0x52cf00',
            0x516433: 'push 1',
            0x516438: 'call 0x49df50',
            0x51A438: 'fstp dword ptr [eax + 0x728]',
            0x51A450: 'fld dword ptr [edx + 0x670]',
            0x51A45A: 'test ah, 5',
            0x51A45D: 'jp 0x51ab9e',
            0x51A4BB: 'mov byte ptr [edx + 0x68e], 0',
            0x51A4CA: 'fstp dword ptr [eax + 0x728]',
            0x51A4D8: 'fstp dword ptr [ecx + 0x670]',
            0x52FF12: 'call 0x480650',
            0x5198BC: 'call 0x4d6650',
            0x51A0EB: 'call 0x4d6650',
            0x51A11D: 'call 0x4d6650',
            0x51A0D1: 'call 0x480650',
            0x5197D1: 'call 0x480650',
        },
    )
    for base, role, bias, off in (
        (0x516360, '傳', 6, 1511),
        (0x516370, '傳', 6, 1511),
        (0x51886C, '接', 1, 1520),
        (0x51887C, '接', 6, 1520),
        (0x51888C, '接', 1, 1520),
        (0x51889C, '接', 6, 1520),
    ):
        for i, n in enumerate(OVERRIDES if bias == 6 else range(5, 9)):
            entry = indexed(c, base, i)
            pc, op, s = ins(c, entry, 1)
            dest, value = s.split(', ')
            require(op == 'mov' and dest.endswith(f'+ {off:#x}]') and int(value, 0) == n, 'incoming dispatch')
            record('pick-overrides', role, hx(base), bias, i, hx(entry), hx(pc), off, n)
    witnesses(
        c,
        {
            227448: 'a15 == 17',
            227450: '53A370',
            227451: '53A3A0',
            244552: '1664',
            244561: '1678',
            228183: '0xBA',
            228185: '0xBE',
            228298: '= 2',
            228321: '496',
            228337: '49DF50',
            228354: '16',
            228377: '496',
            228390: '396',
            228391: '49DF50',
            228535: '1660',
            228540: '52CF00',
            228541: '49DF50',
            228714: '1678',
            228724: '534CF0',
            229329: 'if ( (unsigned __int8)a3 == 190',
            229340: '540640',
            229357: '53BCA0',
            229379: '= 2',
            229404: 'else if ( (unsigned __int8)a3 == 186',
            229415: '540640',
            229432: '53BCA0',
            229454: '16',
            247594: '1, 19',
            247617: '*(_DWORD *)(this + 1516) = 7;',
            247618: '1520',
        },
    )


def report(c, idx, motions, record, check):
    verify(c, record)
    rows = table('9 的號', '型', 'N', '傳者查／+1511', '交 v124', '接者方向', '接者 +1520')
    values = set()
    for m in range(186, 194):
        fn = NEAR if m < 190 else MID
        for tag in LISTS:
            ((va, name, how, clip, _, _, seconds),) = lookup(idx, motions, m, tag)
            require(not va and name == 'NULL' and not clip and seconds == single(0.1), 'receiver initial 7:m')
            record('pick-lookup', m, tag, name, how, compact(seconds))
        for kind, n in product((17, 18), STATUS):
            p = decision(fn, kind, n, 1 + (m - 186) % 4)
            require(p.no == m, 'motion')
            via, sender = ('515CC4', '515D2E') if m < 190 else ('515E80', '515F08')
            for face in range(1, 5) if kind == 18 and n > 0 else (None,):
                v = pending(m, kind, n, face)
                values.add(v)
                record(
                    'pick-chain',
                    m,
                    kind,
                    n,
                    p.take,
                    via,
                    sender,
                    face,
                    v,
                    int(v == p.take),
                    24 if n <= 0 else None,
                )
                if m in (186, 190) and (
                    n == 1 and face in (None, 1, 4) or n in (0, 8) and kind == 18 and face in (None, 4)
                ):
                    rows.append(row(m, kind, n, p.take, via, face or '—', v))
    for v, h, a in product(sorted(values), range(2), range(2)):
        test, no, mode = play(v, h, a)
        record('pick-play', v, h, a, int(test), no, mode, int(no is not None and mode == 0 and a))
    timers = table('例', '型', 'd', '傳者出／入', 'T', '合成', '傳者第幾次到', '接者第幾次到')
    for tag, d, kind in product(LISTS, (6.75, 12), (17, 18)):
        p = decision(NEAR if d < 8 else MID, kind, 1, 1)
        ((_, _, _, _, out),) = candidates(idx, motions, 9, p.no, tag)
        ((_, _, _, _, take),) = candidates(idx, motions, 7, p.take, tag)
        _, t, u = timing(d, d, 1, out.returned, take.returned)
        for dt in (0.0625, 0.125):
            require(delay(1, 0, dt, 0)[0], 'W=0')
            for i, old, hit in watches(u, dt):
                record(
                    'pick-timers',
                    tag,
                    p.no,
                    kind,
                    d,
                    d,
                    compact(t),
                    compact(u),
                    dt,
                    1,
                    0,
                    0,
                    i,
                    compact(old),
                    int(hit),
                )
            if tag == 'M' and dt == 0.125:
                timers.append(row(tag, kind, d, f'{p.no}／{p.take}', compact(t), compact(u), 1, i))
    for n, flag, phase in product(STATUS, range(2), (1, 2, 4, 7, 9, 15)):
        o = incoming(n, flag, phase)
        record('pick-again', n, flag, phase, 4, o.state, hx(o.via))
    document(
        'chain',
        '同一個撲接快傳，可以查 5、再查 186、最後待播 8',
        [
            [
                '## 傳者清秒，接者不一定用同一個號',
                '',
                '取[撲接快傳](pick-pass.md)型 17／18、最終鍵查到人。`5137E0` 先照[傳者欄位](passing-sender.md)寫入。兩型都進 `513C73 → 53A370` 清自己的 +1664、+1828、+1660；設兩次讀 +1680 不變，零或非零均走 `513C9C → 53A3A0` 清**目標** +1678、+1832、+1648。',
                '',
                '1. 傳者寫 +1511，這個子集與傳者查入號一致。但交 v124 的實參是 **9、動作號 m、傳者鍵、N、合成值、型**。',
                '2. 接者 v124 `516750` 先存 +1678=1、+1648=合成值。`5168C8` 查的是 `7:m PassIn`。m=186…193 的 M、F 都落 `NULL` 且無此段，依查時規則 +1672 仍寫 .1f。',
                '3. 其後才選待播 +1516=7、+1520。N≤0 在本例為 0、−4、−5：`540640` 先設 `1:19`、v99(1)，再寫待播 10，另有命令 3、K2 重設秒 24（其他 20）。正值型 18 要看**接者**方向 1…4；6…9 再覆寫。',
                *rows,
                '',
                '所以型 18、N=1、m=186、接者方向 4，三次是 **5／186／8**。到了[接者計時屆滿](passing-receiver.md)，8 還會按 v84 和本機檢查變成 8、1 或不在此套用。`pick-play` 只覆蓋這些待播碼。',
            ],
            [
                '## W=0 仍有一次檢查',
                '',
                'v124 回來後，傳者設 +1664=1，+1516/+1520 記 9 和 m，現值先為 `1:1`，v99(0)、`49DF50(2)`。`4859D5 → 516390` 達到 `≥` 才換 9、`49DF50(1)`。這筆可以在 `AnimEnd` 那一輪的同一次 C.v62 稍後發生，沒有把新段回送給先前的進度更新。',
                '',
                '沿用上一頁原鍵例 N=1、dt=.125。兩人各從第一次能跑自己的檢查起算，傳者 +1660 和兩人經過秒數都從零開始。接者 `4859E7 → 51A3E0` 要**嚴格大於**合成值；不能用查空的 +1672=.1。',
                *timers,
                '',
                '`pick-timers` 並非同輪到達保證。若 1 已比 2 早更新，2 在該輪才交 1 的 v124，1 的首次檢查就得等下一輪。若後續真的收到組 9 `PassOut`、組 7 `PassIn`，`pick-again` 對照[排球的分支](passing-events.md)；片尾交 v124 本身不是發生這兩個事件，也不是球已到目標。',
            ],
        ],
        check,
    )
