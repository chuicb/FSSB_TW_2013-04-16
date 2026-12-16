"""Separate the receiver's lookup, pending code, elapsed-time check and playback choice."""

from collections import Counter
from itertools import product

from client import instructions, require, row, single, table
from creation_ui import witnesses
from opening_probe import compact, direct, string
from passing_outcomes import OVERRIDES, override
from passing_probe import CHAR, document, hx, indexed, ins, slots
from passing_sender import LONG_RECEIVE, SPECIAL, compares, high, low
from passing_short import EVEN, ODD
from passing_timing import LISTS, candidates, read_time

TABLES = {
    'passing-receiver-calls': 'target caller callVA',
    'passing-lookup': 'motion list selectVA name match clip firstIn rawTime stored1672',
    'passing-receiver': 'id k kind n motion senderIn receiverIn case pending1520 matchSender first540640 set1188620',
    'passing-pending': 'no list clip frames seconds',
    'passing-elapsed': 'armed old1832 dt combined reached end1678 end1832 end1648',
    'passing-play': 'pending v84 local testLocal applied mode sendLocal31',
}
CALLS = {0x51A3E0: (0x4859E7, 0x962AA9, 0x9696B4)}
RUNDIR = (*range(5, 9), *range(12, 16))
INTERCEPT = (10, 11, 25, 26, 27, 28)


def oriented(t, n, m):
    return n > 0 and (t == 3 and m in (*ODD, *EVEN) or t == 7 and m == 88)


def pending(k, t, n, m, case):
    """Restricted to the sender table. For n>5 the final write can undo the bearing write."""
    if n <= 0:
        if m in SPECIAL:
            return 26
        return high(n) if m in EVEN else low(n)
    if override(n):
        return override(n)
    if oriented(t, n, m):
        require(case in (1, 2, 3, 4), 'receiver case')
        return (11 if m in EVEN else 4) + case
    if k == 1 and m == 70:
        return 43
    if m in SPECIAL:
        return LONG_RECEIVE.get(m, 2 if m == 3 else 17)
    return 2 if m in EVEN else 1


def elapsed(armed, old, dt, combined):
    if armed:
        old = single(single(old) + single(dt))
        if old > single(combined):
            return True, 0, 0.0, 0.0
    return False, int(armed), old, combined


def play(no, held, local):
    """51A3E0's branch after expiry. Test of 5813C0 here is distinct from the test inside 49E4B0."""
    if no in RUNDIR:
        if held:
            return False, no, 0
        return (True, 1, 0) if local else (True, None, None)
    if no in (*OVERRIDES, *range(29, 33), *range(34, 38)):
        return (True, no, 0) if local else (True, None, None)
    return False, no, int(no not in INTERCEPT)


def verify(c, events):
    instructions(
        c,
        {
            0x5167B0: 'call 0x57b2b0',
            0x516807: 'mov dword ptr [ecx + 0x590], edx',
            0x516813: 'mov byte ptr [eax + 0x68e], 1',
            0x516820: 'fld dword ptr [ebp + 0x18]',
            0x516823: 'fstp dword ptr [ecx + 0x670]',
            0x51685A: 'mov dword ptr [edx + 0x690], eax',
            0x516869: 'mov dword ptr [ecx + 0x644], edx',
            0x516879: 'call 0x52d1a0',
            0x516884: 'call 0x53a3d0',
            0x516889: 'push 0x107e668',
            0x5168BB: 'movzx eax, byte ptr [ebp + 0xc]',
            0x5168BF: 'push eax',
            0x5168C0: 'push 7',
            0x5168C2: 'mov ecx, dword ptr [ebp - 0x1214c]',
            0x5168C8: 'call 0x534cf0',
            0x5168D3: 'fstp dword ptr [ecx + 0x688]',
            0x516994: 'movzx ecx, byte ptr [ebp + 0xc]',
            0x516BFD: 'cmp ecx, 0x33',
            0x516C2B: 'cmp dword ptr [ebp + 0x1c], 3',
            0x516C3B: 'mov dword ptr [edx + 0x5ec], 7',
            0x516C61: 'call 0x53bca0',
            0x516C90: 'jmp dword ptr [ecx*4 + 0x51879c]',
            0x516CE9: 'mov byte ptr [ecx + 0x5f0], 1',
            0x516D1D: 'jmp dword ptr [ecx*4 + 0x5187ac]',
            0x516D7E: 'mov byte ptr [ebp - 0x25], 0xa',
            0x516DA7: 'call 0x540640',
            0x516E6A: 'mov dword ptr [0x1188620], 0x18',
            0x516E76: 'mov dword ptr [0x1188620], 0x14',
            0x516E89: 'cmp eax, 0x34',
            0x516EB7: 'cmp dword ptr [ebp + 0x1c], 3',
            0x516EED: 'call 0x53bca0',
            0x516F22: 'jmp dword ptr [eax*4 + 0x5187bc]',
            0x516F7B: 'mov byte ptr [eax + 0x5f0], 2',
            0x516FAF: 'jmp dword ptr [eax*4 + 0x5187cc]',
            0x517045: 'mov byte ptr [ebp - 0x2041], 0xb',
            0x517074: 'call 0x540640',
            0x517140: 'mov dword ptr [0x1188620], 0x18',
            0x51714C: 'mov dword ptr [0x1188620], 0x14',
            0x5176D9: 'cmp eax, 3',
            0x517744: 'cmp edx, 0x46',
            0x517832: 'mov dword ptr [edx + 0x5ec], 7',
            0x51784B: 'mov byte ptr [ecx + 0x5f0], 2',
            0x51786F: 'mov byte ptr [ecx + 0x5f0], 0x15',
            0x517893: 'mov byte ptr [ecx + 0x5f0], 0x16',
            0x5178B4: 'mov byte ptr [ecx + 0x5f0], 0x17',
            0x5178D5: 'mov byte ptr [ecx + 0x5f0], 0x18',
            0x5178FC: 'mov byte ptr [ecx + 0x5f0], 0x11',
            0x517930: 'jmp dword ptr [ecx*4 + 0x51882c]',
            0x5179B7: 'cmp dword ptr [ebp - 0x12120], 1',
            0x5179C4: 'cmp eax, 0x46',
            0x5179D9: 'cmp dword ptr [ebp + 0x14], 0',
            0x5179DD: 'jle 0x5179ec',
            0x5179E5: 'mov byte ptr [edx + 0x5f0], 0x2b',
            0x517A18: 'jmp dword ptr [edx*4 + 0x51883c]',
            0x517A3A: 'mov byte ptr [ebp - 0x8089], 0xb',
            0x517A41: 'mov byte ptr [ebp - 0x8089], 0x1a',
            0x517A48: 'mov eax, dword ptr [ebp + 0x14]',
            0x517A4C: 'movzx ecx, byte ptr [ebp - 0x8089]',
            0x517A70: 'call 0x540640',
            0x517B3C: 'mov dword ptr [0x1188620], 0x18',
            0x517B48: 'mov dword ptr [0x1188620], 0x14',
            0x518326: 'cmp dword ptr [ebp + 0x1c], 7',
            0x518362: 'call 0x53bca0',
            0x518397: 'jmp dword ptr [edx*4 + 0x5188ac]',
            0x5183F0: 'mov byte ptr [edx + 0x5f0], 1',
            0x518424: 'jmp dword ptr [edx*4 + 0x5188bc]',
            0x5184E1: 'mov byte ptr [ebp - 0x100e5], 0xa',
            0x5184F9: 'mov byte ptr [ebp - 0x100e5], 0xa',
            0x518528: 'call 0x540640',
            0x53A42F: 'fstp dword ptr [edx + 0x724]',
            0x5406C8: 'push 0x13',
            0x5406CA: 'push 1',
            0x5406CF: 'call 0x52cf00',
            0x5406D4: 'push 1',
            0x5406DE: 'mov eax, dword ptr [edx + 0x18c]',
            0x5406ED: 'call 0x5813c0',
            0x54080A: 'mov dword ptr [edx + 0x5ec], 7',
            0x54081A: 'mov byte ptr [eax + 0x5f0], cl',
        },
    )
    instructions(
        c,
        {
            0x51A414: 'movzx ecx, byte ptr [eax + 0x68e]',
            0x51A41D: 'je 0x51ab9e',
            0x51A429: 'fld dword ptr [edx + 0x728]',
            0x51A438: 'fstp dword ptr [eax + 0x728]',
            0x51A444: 'fld dword ptr [ecx + 0x728]',
            0x51A450: 'fld dword ptr [edx + 0x670]',
            0x51A456: 'fcompp',
            0x51A45A: 'test ah, 5',
            0x51A45D: 'jp 0x51ab9e',
            0x51A4BB: 'mov byte ptr [edx + 0x68e], 0',
            0x51A4CA: 'fstp dword ptr [eax + 0x728]',
            0x51A4D8: 'fstp dword ptr [ecx + 0x670]',
            0x51A5E7: 'call 0x52cf00',
            0x51A5F4: 'call 0x49e4b0',
            0x51A60B: 'cmp eax, 5',
            0x51A6A4: 'mov eax, dword ptr [edx + 0x150]',
            0x51A6D4: 'call 0x52cf00',
            0x51A6E1: 'call 0x49e4b0',
            0x51A716: 'call 0x5813c0',
            0x51A72C: 'call 0x52cf00',
            0x51A739: 'call 0x49e4b0',
            0x51A804: 'call 0x5813c0',
            0x51A831: 'call 0x52cf00',
            0x51A83E: 'call 0x49e4b0',
            0x51A85A: 'cmp edx, 0x26',
            0x51A8C7: 'call 0x5813c0',
            0x51A988: 'call 0x52cf00',
            0x51A995: 'call 0x49e4b0',
            0x51A9B1: 'cmp eax, 0x19',
            0x51AA0B: 'cmp ecx, 0xb',
            0x51AA31: 'call 0x52cf00',
            0x51AA36: 'push 0',
            0x51AA3E: 'call 0x49e4b0',
            0x51AA43: 'jmp 0x51ab9e',
            0x51AAE9: 'cmp edx, 0x2b',
            0x51AB8C: 'call 0x52cf00',
            0x51AB99: 'call 0x49e4b0',
            0x51ABA4: 'movzx eax, byte ptr [edx + 0x68d]',
            0x51ABB5: 'fld dword ptr [ecx + 0x750]',
            0x51ABC4: 'fstp dword ptr [edx + 0x750]',
            0x4D4354: 'call 0x581170',
            0x4D4383: 'push 7',
            0x4D43A2: 'push 8',
            0x4D43C1: 'push 9',
            0x4D43DA: 'push 0xa',
            0x4D43E4: 'mov eax, dword ptr [edx + 0x18]',
            0x4D43F3: 'push 3',
            0x4D440C: 'push 4',
            0x4D4425: 'push 5',
            0x4D443E: 'push 6',
            0x49E58D: 'mov eax, dword ptr [edx + 0x138]',
            0x49E593: 'call eax',
            0x49E5AB: 'call 0x5493e0',
            0x49E5C6: 'call 0x5813c0',
            0x49E639: 'mov eax, dword ptr [edx + 0x7c]',
            0x49E63C: 'call eax',
            0x49E64E: 'call 0x5493e0',
            0x52FE2D: 'fstp dword ptr [edx + 0x688]',
        },
    )
    slots(c, CHAR, {84: 0x4D4320, 124: 0x516750})
    (q,) = [q for q in events if q.fn == 0x516750]
    require(
        (q.va, q.group, q.number, q.event) == (0x5168C8, 7, None, 'PassIn') and string(c, 0x516889) == 'PassIn',
        'receiver time query',
    )
    require(compares(c, 0x516750, 0x5176D9, 0x517768) == sorted(SPECIAL), 'receiver special set')
    for base, values in (
        (0x51879C, range(5, 9)),
        (0x5187BC, range(12, 16)),
        (0x5188AC, range(5, 9)),
        *((va, OVERRIDES) for va in (0x5187AC, 0x5187CC, 0x51882C, 0x5188BC)),
    ):
        for i, value in enumerate(values):
            _, op, a = ins(c, indexed(c, base, i), 1)
            require(
                op == 'mov' and a.endswith('+ 0x5f0], ' + (str(value) if value < 10 else hex(value))), hx(base)
            )
    witnesses(
        c,
        {
            228708: '57B2B0',
            228714: '1678)',
            228715: '1648)',
            228718: '1680)',
            228719: '1604)',
            228724: '7, a3',
            228744: 'switch ( a3 )',
            228805: '540640',
            228825: '53BCA0',
            228849: 'a5 > 5',
            228910: 'a7 == 3',
            228937: 'a5 > 5',
            229159: '26;',
            229160: '26, a5',
            229254: '43;',
            229518: '540640',
            229535: 'a7 == 1',
            229562: 'a5 > 5',
            247594: '52CF00',
            247618: '1520)',
            230478: '1832)',
            230479: '1648)',
            230490: '1648)',
            230593: '49E4B0',
            230601: '7, 1',
            230638: '49E4B0',
            230663: '49E4B0',
            230684: '49E4B0',
            175559: '5813C0',
            175560: '+ 124',
            239997: '1672)',
        },
    )


def lookup(idx, motions, number, g):
    """Return the result under each list hypothesis, including default-name and missing-clip cases."""
    entry = motions.get((7, number), ())
    name = 'NULL'
    va = None
    if entry:
        (a,) = entry
        require(a.condition == 'direct', a.name)
        name, va = a.name, a.va
    clips = idx.get(g, name)
    if not clips:
        yield hx(va), name, '無段' if entry else '預設名', '', '', '', read_time(None)
    for clip in clips:
        first = next((i for i, e in enumerate(clip.events) if e.name == 'PassIn'), None)
        raw = clip.event_time('PassIn') if first is not None else None
        yield (
            hx(va),
            name,
            '命中' if first is not None else '無事件',
            clip.key,
            first,
            '' if raw is None else f'{raw:.9g}',
            read_time(raw),
        )


def report(c, idx, motions, events, launches, record, check):
    verify(c, events)
    direct(c, 'passing-receiver-calls', CALLS, record)
    require({n for g, n in motions if g == 7} == set(range(1, 44)), '7 selector span')
    summary = Counter()
    for m, g in product(sorted({x.choice.motion for x in launches}), LISTS):
        for va, name, why, key, i, raw, t in lookup(idx, motions, m, g):
            record('passing-lookup', m, g, va, name, why, key, i, raw, compact(t))
            summary[why] += 1
    used = set()
    diffs = Counter()
    for id_, (k, t, n, ch) in enumerate(sorted(launches), 1):
        m = ch.motion
        for a in range(1, 5) if oriented(t, n, m) else (None,):
            y = pending(k, t, n, m, a)
            used.add(y)
            diffs[t, y == ch.take] += 1
            record(
                'passing-receiver',
                id_,
                k,
                t,
                n,
                m,
                ch.take,
                m,
                a,
                y,
                int(y == ch.take),
                int(n <= 0),
                (24 if k == 2 else 20) if n == 0 else '',
            )
    for y, g in product(sorted(used), LISTS):
        for _, clip, _, e, z in candidates(idx, motions, 7, y, g):
            record('passing-pending', y, g, z.key, f'{clip.frames * e.fraction:.9g}', f'{z.raw:.9g}')
    for y, held, local in product(sorted(used), (0, 1), (0, 1)):
        test, no, mode = play(y, held, local)
        record('passing-play', y, held, local, int(test), no, mode, int(mode == 0 and local))
    for flag, old, dt, u in product((0, 1), (0.0, 0.125), (0.0, 0.125, 0.25), (-0.125, 0.0, 0.125, 0.25, 0.5)):
        do, arm, left, v = elapsed(flag, old, dt, u)
        record('passing-elapsed', flag, *map(compact, (old, dt, u)), int(do), arm, compact(left), compact(v))
    rows = []
    for t in sorted({x.kind for x in launches}):
        rows.append(row(t, diffs[t, True], diffs[t, False]))
    document(
        'receiver',
        '接球者先查 7:51，之後才決定待播 7:10',
        [
            [
                '## 三個「入」要分開',
                '',
                '1. [傳者](passing-timing.md)查的 `7:號` 用於合成時間 U。目標 v124 收到的是動作號 m，不是查入號。',
                '2. `516750` 在**接者**先存 +1424=傳者鍵、+1678=1、+1648=U、+1680=N、+1604=型。`53A3D0` 清的是 +1828 等欄，不能據此把 +1832 設為零。`5168C8` 拿 m 查 `7:m PassIn`，存 +1672。',
                '3. `516994` 之後才選 +1516/+1520（待播組／號）。即使這兩欄已寫，後面還可能換段或不播放。`PassIn` 通知時另有 `52FE2D` 清 +1672。',
                '',
                f'`passing-lookup.tsv` 逐個檢查[傳入的 27 個號碼](passing-sender.md)，分 M、F。一共 {summary["命中"]} 列命中、{summary["預設名"]} 列選名停在 `NULL`、{summary["無段"]} 列有名字卻在該清單找不到段。這不表示其他載入來源必定沒有。',
                '',
                '例如 `4A85CA`，傳者查 `7:10`，接者先查 **7:51**。第 7 組在這份 `43E550` 只有 1…43；M、F 都沒有 `NULL` 段，照未命中路徑算 +1672 約 0.1，不是 +1648 的 0.466667 或 0.433333。N=0 才經 `540640` 先設 1/19、v99(1) 後寫待播 7/10。N=1 是另一個分支，沒有這次 1/19。',
            ],
            [
                '## 待播和傳者查入號何時不同',
                '',
                '限上表 273 個 id，每個 id 列一次待播決策，不因型 7 有兩個呼叫就加倍。需要接者 `53BCA0` 時展開四個方向（**不是傳者的 case**），哪怕後面還會覆寫。下表是代值列數。',
                *table('實傳型', '相同', '不同'),
                *rows,
                '',
                '* 51、53、55、57 和 52、54、56、58：N≤0 通常為 10、11；N>0 型 2 用 1、2，型 3 按接者方向用 5…8、12…15。型 7 的 88 也取 5…8。N=6…9 另覆寫 40、41、39、38。',
                '* 特定碼的 N≤0，L229143 的 switch 雖有多個值，**`517A41` 重寫 26**，再傳 `540640`。例如型 7 動作 3 或 101，傳者查 11、待播卻是 26。K1 動作 70 且 N>0 用 43。待播共用的 `7:26` 有兩段，`passing-pending.tsv` 都列。',
                '* 這幾支 N=0 還有畫面命令 3 和 `1188620` 寫點，K2 給 24，其他 20；不把值命名成整場規則。',
            ],
            [
                '## 哪一輪才套用',
                '',
                '`51A3E0` 在 +1678 非零時累加 +1832，存回後要 **> +1648** 才清三欄並繼續；相等時不走。不是和 +1672 比，也不是[傳者的 ≥](passing-sender.md)。',
                '',
                '* 5…8、12…15：v84 `4D4320` 先過 `581170` 再依序測 U.v6 的 7…10、3…6；真就套待播，假則只有 `5813C0` 過才套 7/1。38…41 在此也要 `5813C0`。',
                '* 上述套用支及 10、11、25…28 接 `49E4B0(0)`；本表其他待播號接參數 1。兩者都有 C.v78 與 `5493E0`，參數 0 且函式內本機測試過才有 L.v31。`passing-play.tsv` 假定兩次本機判斷相同。',
                '',
                '下一步還要[選段](passing-playback.md)並[推進播放紀錄](passing-notices.md)。[事件時的球權](passing-events.md)不能只靠這兩份排程判斷。',
            ],
        ],
        check,
    )
