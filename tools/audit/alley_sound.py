"""A 6 command is not a D marker. Join both K branches, the old integer keys and rim notices."""

from collections import Counter, defaultdict
from itertools import product
from typing import NamedTuple

import audio
from alley_catalog import events, relevant
from alley_probe import document
from client import instructions, require, row, table
from creation_ui import csv, witnesses
from gauge_sound import RENDER, Album, sites
from jumper_route import follow
from opening_probe import string
from passing_probe import hx, indexed, slots
from step_probe import reals
from step_render import D

TABLES = {
    'alley-sn': 'source index ordinal marker offset name pairs frame next',
    'alley-render': 'K arg flag6C74 busy v1 handler status removed pushVA callVA album',
    'alley-albums': 'K arg entryVA pushVA literalLine callVA callLine album node ordinal track target found codec bytes shared15',
    'alley-keys': 'marker D6908 odd order key callVA target codec Hz bits channels bytes',
    'alley-dunk': 'J20 J32 odd rimOdd signX Vhits D6896 D6908 try925330 Vreads tryEffect keys calls rim playSide try9283C0',
}
NAMES = {14: 'point', 15: 'goodpoint', 17: 'nogoal', 19: 'assist', 20: 'alleyoop'}
SOUND = 'SnAlleyoop'
DUNK = 'SnDunk'
METAL = 'SnParrr'


class Render(NamedTuple):
    handler: int | None
    check: bool
    album: str


def route(k, arg, flag=False, busy=False):
    """One item ready in L+76. Render 1.v1=5E2520. No assertion about AIL accepting the result."""
    if flag:
        return Render(None, False, '')
    voice = 'cv_' + NAMES[arg]
    if k == 1:
        return Render(0x5E4D40, True, '' if busy else 'st_' + voice)
    return Render(0x5E40B0, False, voice)


def album(c, sc, k, arg):
    h, _, name = route(k, arg)
    entry = indexed(c, 0x5E5B9C if k == 1 else 0x5E4900, arg)
    stop = 0x5E5B8A if k == 1 else 0x5E48EC
    code = list(follow(c.asm(h), entry, stop, set()))
    pushes = [(p, a) for p, o, a, _ in code if o == 'push']
    calls = [(p, a) for p, o, a, _ in code if o == 'call' and a.startswith('0x')]
    (first, zero), (_, zero2), (pc, _) = pushes
    (ctor, init), (dest, call) = calls
    require(first == entry and zero == zero2 == '0' and string(c, pc) == name, 'command 6 selector')
    require(pc < ctor < dest and (init, call) == ('0x42ff80', '0x560270'), 'album calls')
    ((line, lit),) = [(l, a) for l, a, n in sc.album_calls if n == name and 334200 < l < 335100]
    witnesses(c, {lit - 4: f'case {arg}:', lit: f'"{name}"', line: '560270'})
    out = Album(hx(entry), hx(pc), lit, hx(dest), line, name)
    if k == 1 and arg in RENDER:
        require(sites(c, sc, 6, arg) == (out, None), 'same K=1 as gauge')
    return out


def keys(marker, odd=False, value=0):
    if marker == SOUND:
        return ((37, 0x91C3EC) if odd else (36, 0x91C3C0),)
    if marker == METAL:
        return ((15, 0x91C452),)
    require(marker == DUNK and -(2**31) <= value < 2**31, 'signed J32')
    start = (26, 0x91BF05) if odd else (11, 0x91BED9)
    return (start, (14, 0x91C037)) if value > 0 else (start, (27, 0x91C243), (15, 0x91C26D))


def rim(value, positive, odd=False):
    """Result name, literal, side lookup, 9283C0 call VA. positive means D+12 > 0."""
    if value <= 0:
        key = 'R_S_DUNK_FAILED'
        p = 0x91C288
    else:
        key = 'R_S_DUNK_S_2' if odd else 'R_S_DUNK_S_1'
        p = 0x91C157 if odd else 0x91C070
    if not positive:
        p += 0x62
    return key, p, 0x581680 if positive else 0x5816A0, p + 0x57


def dunk_cases():
    # Vhits is the number of non-null 57F3B0 returns: stop after the first null.
    for v in (-1, 0, 10000):
        samples = product((0, 1), range(3)) if v > 0 else [(None, None)]
        for ro, hits in samples:
            for fourth, odd, sign in product((0, 1), (0, 1), (-1, 0, 1)):
                yield fourth, v, odd, ro, sign, hits


def check_dunk(c, value, positive, odd, rim_odd, hits):
    take = {0x91BEA4}
    if odd:
        take.add(0x91BEB2)
    if value <= 0:
        take.add(0x91BF3D)
        if not positive:
            take.add(0x91C286)
    else:
        if hits < 2:
            take.add((0x91BF6B, 0x91BF9E)[hits])
        take.add(0x91C046)
        if rim_odd:
            take.add(0x91C054)
        if not positive:
            take.add(0x91C155 if rim_odd else 0x91C06E)
    code = list(follow(c.asm(0x91B7D0), 0x91BE9A, 0x91E218, take))
    calls = [(p, a) for p, o, a, _ in code if o == 'call']
    keylist = keys(DUNK, odd, value)
    require([p for p, a in calls if a == '0x55f230'] == [p for _, p in keylist], 'SnDunk audio order')
    effect, p, side, dest = rim(value, positive, rim_odd)
    require(
        string(c, p) == effect and calls[-2:] == [(dest - 7, hex(side)), (dest, '0x9283c0')], 'D+12 and rim'
    )
    reads = sum(a == '0x57f3b0' for _, a in calls)
    eff = 0x91C00A if (0x91C00A, 'eax') in calls else None
    require(
        reads == (0 if hits is None else min(hits + 1, 2)) and bool(eff) == (hits == 2),
        'read V for optional effect',
    )
    require(sum(a == '0xaeaa00' for _, a in calls) == 1 + (value > 0), 'second draw only with positive value')
    return keylist, effect, side, dest, reads, eff


def verify(c):
    slots(c, D, {23: 0x919710, 25: 0x91B7D0})
    slots(c, 0x1086FF8, {1: 0x5E2520})
    require(indexed(c, 0x5E2668, 6) == 0x5E2609, '6 at Render 1')
    reals(c, {0x91C063: 0, 0x91C14A: 0, 0x91C27B: 0})
    require(string(c, 0x91BFE2) == 'FSB_eff_02' and string(c, 0x91B94F) == 'ShootOut', '18 keys')
    for fourth in (0, 1):
        path = follow(c.asm(0x91B7D0), 0x91B986, 0x91BC38, set() if fourth else {0x91B9A2})
        require(
            [pc for pc, o, _, _ in path if o == 'call'] == ([0x91B9AA] if fourth else []), '18:ShootOut J20'
        )
    for a, lit in [(0x91C34F, SOUND), (0x91BE5F, DUNK), (0x91C3F6, METAL)]:
        require(string(c, a) == lit, lit)
    instructions(
        c,
        {
            0x5201CA: 'push 0x14',
            0x5201CC: 'push 6',
            0x5201D1: 'call 0x49b2a0',
            0x4E4446: 'call 0x49b2a0',
            0x4E47B8: 'call 0x49b2a0',
            0x4E4885: 'call 0x49b2a0',
            0x4E56D3: 'call 0x49b2a0',
            0xA17A69: 'cmp dword ptr [0x11b6c74], 0',
            0xA17A70: 'jne 0xa17ae5',
            0xA17AE3: 'call eax',
            0xA17AEE: 'call 0x9a7df0',
            0x5E2622: 'mov edx, dword ptr [ecx + 0x1298]',
            0x5E262B: 'cmp dword ptr [ebp - 0x18], 1',
            0x5E262F: 'je 0x5e263d',
            0x5E2634: 'mov dword ptr [eax + 0x2c], 0x5e40b0',
            0x5E2640: 'mov dword ptr [ecx + 0x2c], 0x5e4d40',
            0x5E265C: 'call dword ptr [ebp - 8]',
            0x5E4108: 'cmp dword ptr [ebp - 0x294], 0x15',
            0x5E410F: 'ja 0x5e48ec',
            0x5E411B: 'jmp dword ptr [edx*4 + 0x5e4900]',
            0x5E4DAA: 'call 0x561450',
            0x5E4DB4: 'je 0x5e4dbb',
            0x5E4DB6: 'jmp 0x5e5b8a',
            0x5E4DC4: 'cmp dword ptr [ebp - 0x478], 0x24',
            0x5E4DCB: 'ja 0x5e5b8a',
            0x5E4DD7: 'jmp dword ptr [eax*4 + 0x5e5b9c]',
            0x5E484A: 'push 0x1087304',
            0x5E488F: 'call 0x560270',
            0x5E55BF: 'push 0x10875a0',
            0x5E5604: 'call 0x560270',
            0x560399: 'call 0xaeaa00',
            0x5603A0: 'div dword ptr [ebp - 0xdc]',
            0x560506: 'call dword ptr [0x106d97c]',
            0x561528: 'call dword ptr [0x106d984]',
            0x56152E: 'cmp eax, 3',
            0x49D633: 'mov ecx, dword ptr [eax + 0x550]',
            0x49D639: 'mov dword ptr [ebp - 0x7c], ecx',
            0x49D7AA: 'lea ecx, [ebp - 0x9c]',
            0x49D7BD: 'call 0x5493e0',
            0x49DE4D: 'mov ecx, dword ptr [eax + 0x6d4]',
            0x49DE53: 'mov dword ptr [ebp - 0x38], ecx',
            0x49DE5F: 'mov ecx, dword ptr [eax + 0x550]',
            0x49DE65: 'mov dword ptr [ebp - 0x2c], ecx',
            0x49DF22: 'lea ecx, [ebp - 0x4c]',
            0x49DF2F: 'call 0x5493e0',
            0x9199F5: 'add edi, 0x1adc',
            0x9199FB: 'mov ecx, 0x10',
            0x919A00: 'rep movsd dword ptr es:[edi], dword ptr [esi]',
            0x922938: 'call 0x926870',
            0x922944: 'cmp dword ptr [edx + 0x1af0], 0',
            0x92294B: 'je 0x922a22',
            0x91B818: 'movzx ecx, byte ptr [eax + 0x1b60]',
            0x91B821: 'je 0x91b828',
            0x91B82D: 'cmp edx, dword ptr [0x11ed7b0]',
            0x91B83B: 'je 0x91e230',
            0x91B98C: 'cmp dword ptr [edx + 0x1ae0], 0x12',
            0x91B99B: 'cmp dword ptr [eax + 0x1af0], 0',
            0x91B9A2: 'je 0x91b9af',
            0x91B9AA: 'call 0x925330',
            0x91B9B7: 'call 0x925330',
            0x91BE5F: 'push 0x10a9e3c',
            0x91BE94: 'je 0x91c34f',
            0x91BE9A: 'call 0xaeaa00',
            0x91BE9F: 'and eax, 0x80000001',
            0x91BEB6: 'push 0xb',
            0x91BED9: 'call 0x55f230',
            0x91BEE2: 'push 0x1a',
            0x91BF05: 'call 0x55f230',
            0x91BF36: 'cmp dword ptr [ecx + 0x1afc], 0',
            0x91BF3D: 'jle 0x91c21e',
            0x57F3BA: 'mov eax, dword ptr [eax + 0xb0]',
            0x91BF64: 'call 0x57f3b0',
            0x91BF6B: 'je 0x91c012',
            0x91BF92: 'call 0x57f3b0',
            0x91BF9E: 'je 0x91c012',
            0x91BFE2: 'push 0x10a9e30',
            0x91C007: 'mov eax, dword ptr [edx + 0x5c]',
            0x91C00A: 'call eax',
            0x91C012: 'push 0',
            0x91C014: 'push 0xe',
            0x91C037: 'call 0x55f230',
            0x91C03C: 'call 0xaeaa00',
            0x91C050: 'cmp dword ptr [ebp - 0x1c], 0',
            0x91C060: 'fld dword ptr [ecx + 0xc]',
            0x91C147: 'fld dword ptr [ecx + 0xc]',
            0x91C220: 'push 0x1b',
            0x91C243: 'call 0x55f230',
            0x91C24A: 'push 0xf',
            0x91C26D: 'call 0x55f230',
            0x91C278: 'fld dword ptr [ecx + 0xc]',
            0x91C34F: 'push 0x10a9df4',
            0x91C35A: 'call 0xb323e0',
            0x91C370: 'cmp edx, dword ptr [ecx]',
            0x91C384: 'je 0x91c3f6',
            0x91C386: 'call 0xaeaa00',
            0x91C38B: 'and eax, 0x80000001',
            0x91C399: 'jne 0x91c3c7',
            0x91C39B: 'push 0',
            0x91C39D: 'push 0x24',
            0x91C3C0: 'call 0x55f230',
            0x91C3C7: 'push 0',
            0x91C3C9: 'push 0x25',
            0x91C3EC: 'call 0x55f230',
            0x91C3F6: 'push 0x10a9dec',
            0x91C42F: 'push 0xf',
            0x91C452: 'call 0x55f230',
            0x55BA94: 'call dword ptr [0x106d9a0]',
            0x55BAB4: 'mov dword ptr [eax], esi',
            0x55BAC5: 'call dword ptr [0x106d9a0]',
            0x55BAE5: 'mov dword ptr [eax], esi',
            0x55F23C: 'movzx ecx, byte ptr [eax + 0x230]',
            0x55F245: 'je 0x55f289',
            0x55F24B: 'je 0x55f26c',
            0x55F26C: 'push 1',
            0x55F275: 'add ecx, 0x1e4',
            0x55F27B: 'call 0x562340',
            0x55F283: 'call dword ptr [0x106d97c]',
        },
    )
    witnesses(
        c,
        {
            232758: '6, 20',
            208587: '6, 20',
            333097: '4760',
            333098: '5E4D40',
            333100: '5E40B0',
            699409: 'SnDunk',
            699428: '1727',
            699433: '27, 0',
            699437: '15, 0',
            699475: 'FSB_eff_02',
            699491: '55F230',
            699552: 'SnAlleyoop',
            699556: '% 2',
            699560: '37, 0',
            699566: '36, 0',
            699571: 'SnParrr',
            699577: '15, 0',
            261746: 'Cv_alleyoop_01',
            261749: 'Cv_alleyoop_02',
        },
    )


def actors(c, sc, idx, clips, handles, record):
    counts = Counter()
    selected = defaultdict(list)
    rows = []
    for (g, n, tag), q in clips.items():
        selected[q.key].append(f'{tag}{g}:{n}')
    for n, tag in product(range(22, 28), ('M', 'F')):
        seq = [
            (e.name, round(frame))
            for _, _, e, frame, _ in events(clips[18, n, tag])
            if e.name in ('ShootOut', DUNK, METAL)
        ]
        f = seq[0][1]
        require(seq == [('ShootOut', f), (DUNK, f + 1), (METAL, f + 2)], '18 adjacent notices')
    for _, items in sorted(idx.clips.items()):
        for q in items:
            if not relevant(q.name):
                continue
            for i, off, e, frame, _ in events(q):
                if e.name not in (SOUND, DUNK, METAL):
                    continue
                codes = csv(selected[q.key])
                counts[e.name, bool(codes)] += 1
                next_event = q.events[i + 1].name if i + 1 < len(q.events) else ''
                record(
                    'alley-sn',
                    q.source,
                    q.index,
                    i,
                    e.name,
                    off,
                    q.name,
                    codes,
                    format(frame, '.9g'),
                    next_event,
                )
                if e.name == SOUND:
                    (out,) = [j for _, _, v, j, _ in events(q) if v.name == 'PassOut']
                    rows.append(row(q.key, q.name, codes or '—', f'{out:.3g}', f'{frame:.3g}'))
    require(
        counts[SOUND, True] == 8
        and counts[SOUND, False] == 2
        and counts[DUNK, True] == 17
        and counts[METAL, True] == 12,
        'key coverage',
    )
    for marker, values, odds in ((SOUND, (0,), (0, 1)), (DUNK, (-1, 0, 10000), (0, 1)), (METAL, (0,), (0,))):
        for v, odd in product(values, odds):
            for i, (key, pc) in enumerate(keys(marker, odd, v)):
                name = handles[key]
                info = sc.audio_files[name]
                require(info.container == 'PCM', 'direct wav')
                record(
                    'alley-keys',
                    marker,
                    v,
                    odd,
                    i,
                    key,
                    hx(pc),
                    name,
                    info.container,
                    info.hz,
                    info.bits,
                    info.channels,
                    info.data_bytes,
                )
    require(
        [handles[i] for i in (36, 37)] == ['sound/cv_alleyoop_01.wav', 'sound/cv_alleyoop_02.wav'], 'int keys'
    )
    for fourth, v, odd, ro, sgn, hits in dunk_cases():
        calls, name, side, dest, reads, eff = check_dunk(c, v, sgn > 0, odd, ro, hits)
        record(
            'alley-dunk',
            fourth,
            v,
            odd,
            ro,
            sgn,
            hits,
            fourth,
            v,
            fourth,
            reads,
            hx(eff),
            csv(k for k, _ in calls),
            csv(hx(p) for _, p in calls),
            name,
            hx(side),
            hx(dest),
        )
    return rows


def report(c, sc, idx, clips, handles, record, check):
    verify(c)
    sn = actors(c, sc, idx, clips, handles, record)
    groups = defaultdict(list)
    for ref in audio.references(sc):
        if ref.source == audio.SOUND:
            groups[ref.album].append(ref)
    rows = []
    for k, n in product((2, 1), NAMES):
        a = album(c, sc, k, n)
        refs = groups[a.name]
        (node,) = {r.node for r in refs}
        shared = {r.target for r in groups[route(k, 15).album]}
        bad = []
        for i, r in enumerate(refs):
            require(
                r.ordinal == i and r.target not in (handles[36], handles[37]), 'album order and distinct names'
            )
            val = sc.audio_files.get(r.target)
            if not val:
                bad.append(i)
            record(
                'alley-albums',
                k,
                n,
                *a,
                node,
                i,
                r.track,
                r.target,
                int(bool(val)),
                val.container if val else '',
                val.data_bytes if val else None,
                int(r.target in shared),
            )
        if n == 20:
            require(
                (node, bad) == ((840, [4, 5]) if k == 1 else (27, [0]))
                and all('goodpoint' in r.literal for r in refs),
                '20 references',
            )
            require(sum(r.target in shared for r in refs) == (5 if k == 1 else 0), 'shared with 15')
        else:
            require(not bad, 'other reviewed commands present')
        for flag, busy in product((0, 1), repeat=2):
            x = route(k, n, flag, busy)
            record(
                'alley-render',
                k,
                n,
                flag,
                busy,
                int(not flag),
                hx(x.handler),
                int(x.check),
                1,
                a.push if x.album else '',
                a.call if x.album else '',
                x.album,
            )
        rows.append(
            row(k, n, a.call, a.line, a.name, node, f'{len(refs) - len(bad)}/{len(refs)}', csv(bad) or '—')
        )
    document(
        'sound',
        '「Alleyoop」是動作通知、兩支 WAV，還是一個 album？',
        [
            [
                '## 1. C 的 Alleyoop 不帶 Sn',
                '',
                'C.v25 在[接力窗](alley-window.md)讀 +1772，**不是**按檔名出聲。`5201D1` 在 [24 的 PassOut](alley-lob.md) 就已交 `49B2A0(6,20,0)`；`4E47B8` 是另一個呼點，還要到期命中、未給 19、[判號過關](alley-score.md)。',
            ],
            [
                '## 2. D.v25 的 SnAlleyoop 直接查鍵',
                '',
                '只取 D+7008 零、類相合、走到 `91C34F`。`91C386` 抽整數，偶 `91C3C0` 問 **36**，奇 `91C3EC` 問 **37**。查 [pick-handles](pick-render.md) 兩筆 `sound/cv_alleyoop_01.wav`、`_02.wav`（PCM、單聲道、44100 Hz）。`55F230` 的第二值 0，開關過才在 +484 取 handle、`55F283` 交播放參數 1。',
                '',
                '表為**精確事件名**十處，格數用段長乘比率顯示到三位有效數；PassOut 僅對照同一份檔案，不表示 D 和 C 同步。清單前綴按[名字對照](alley-catalog.md)。',
                *table('段', '名', '選號', 'PassOut', 'SnAlleyoop'),
                *sn,
                '',
                '有兩處 HOOKUP 旁名。24:1 與 9:59/63 同名，但本輪 K1 的 **24:7、8 都沒有這聲**，9:92 也沒有。',
            ],
            [
                '## 3. L+76 的 6 要先到 Render',
                '',
                '在[佇列](gauge-sound.md)取到這筆，`11B6C74` 非零略過 Render 仍移出。否則給 Render 1.v1=`5E2520`。K=1 分到 `5E4D40`，還要 `561450` 回零；其他 K 取 `5E40B0`，**沒有這次忙碌檢查**。下表是抵達 `560270` 的情形，15 另列對照。',
                *table('K', '值', '呼點', 'C 行', 'album', '節點', '有檔／引用', '缺序'),
                *rows,
                '',
                '* `cv_alleyoop` 五筆全是 `cv_goodpoint_*.wav`，缺序 0 的 `07`。名稱接近 `cv_goodpoint` 卻**沒有同一路徑**。`st_cv_alleyoop` 七筆全是 `st_cv_goodpoint_*.mp3`，缺序 4、5 的 `7`、`10`。找到的五筆 **全與 15 共用路徑**。',
                '* 這兩個 album 都沒有前段的兩支 WAV。`alley-albums` 以 [sound/sound.bml](audio.md) 的字面檔名、小寫查包，序自零起，不補檔、不代入亂數，也不把查到檔案當成真的播出。',
            ],
            [
                '## 灌籃那一聲另看 J+32',
                '',
                '選中的 51 段另有 17 個 `SnDunk`，其中 18:22…27 的 M、F 各一段。這十二段按最近整幀看，`ShootOut` 下一幀是 `SnDunk`，再下一幀是 `SnParrr`。`alley-dunk` 以組 18 為例：`49DE53` 的 J+20 是 +1748，`49DE65` 的 **J+32 是 B+1360**。D 抄 64 B 後分別在 +6896、+6908。`922938` 先播再查 +6896。[D 的 ShootOut](board-render.md) 在 18 用 +6896 擋，以下卻不看它。',
                '',
                '1. `91BE9A` 偶先 11、奇先 26。`91BF36` 讀 **D+6908 有號 >0** 再問 14，否則 27、15。`SnParrr` 本身又在 `91C452` 問一次 15。這是呼點，不把重複鍵折成一筆。',
                '2. 到 `9283C0` 的字串：正值另抽，偶 `R_S_DUNK_S_1`、奇 `R_S_DUNK_S_2`；非正 `R_S_DUNK_FAILED`。D+12 正取 `581680`，否則 `5816A0`。只追到入口；正值先問 `57F3B0`，首次有 V 才再問，兩次都有才帶 `FSB_eff_02` 到 `91C00A`。兩個空指標分支都跳 `91C012`，仍問鍵 14。',
                '3. 所以[等五灌再擋](alley-follow.md)若保留該 J 到 D 的通知，即使第四值 0 擋離手，本機事前寫好的 B+1360 仍可讓 D 走正值支。別台回 0 時要看自己的舊值，不能假定也已抄了第八值。**音效不證已授球、離手或計分**。',
            ],
        ],
        check,
    )
