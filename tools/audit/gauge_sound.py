"""Render 1's two commands versus the immediate Game 1045 calls. No playback or random sampling."""

from collections import defaultdict
from itertools import product
from typing import NamedTuple

import audio
from client import instructions, require, row, table
from creation_ui import csv, witnesses
from gauge_probe import document
from jumper_route import follow
from opening_probe import string
from passing_probe import hx, indexed

TABLES = {
    'gauge-albums': 'route arg entryVA pushVA keyLine callVA callLine album node files found tracks missingOrdinals',
    'gauge-sounds': 'route arg flag6C74 busy removed v1 checkBusy album callVA key keyCall initial',
}
# Subset of Render 1 / K=1 entries used in gauge-cues, plus the parallel active labels.
RENDER = (*range(9, 16), 19, 20, *range(24, 33))
KEYS = {0: 54, 2: 56, 10: 54, 15: 59}
ACTIVE = (0xA27939, 0xA27942, 0xA2794F)


class Album(NamedTuple):
    entry: str
    push: str
    key_line: int
    call: str
    line: int
    name: str


class Cue(NamedTuple):
    removed: bool
    render: bool
    check_busy: bool
    album: bool
    key: int | None


def cue(route, arg, flag, busy):
    """Given a queued item at the head, or the Game arm itself. A call is not a playback."""
    if route == 1045:
        require(arg in range(4), 'ordinary 1045 tier')
        return Cue(False, False, False, bool(arg), 58 if arg else None)
    require((route == 3 and arg in KEYS) or (route == 6 and arg in RENDER), 'reviewed Render cue')
    if flag:
        return Cue(True, False, False, False, None)
    if route == 3:
        return Cue(True, True, False, False, KEYS[arg])
    return Cue(True, True, True, not busy, None)


def verify(c):
    # pick_render already verifies both drains, the v1 dispatch, and both audio helpers.
    instructions(
        c,
        {
            0xA17A69: 'cmp dword ptr [0x11b6c74], 0',
            0xA17A70: 'jne 0xa17ae5',
            0xA17AE3: 'call eax',
            0xA17AEE: 'call 0x9a7df0',
            0x5E2591: 'call 0x5e33c0',
            0x5E2622: 'mov edx, dword ptr [ecx + 0x1298]',
            0x5E262B: 'cmp dword ptr [ebp - 0x18], 1',
            0x5E262F: 'je 0x5e263d',
            0x5E2640: 'mov dword ptr [ecx + 0x2c], 0x5e4d40',
            0x5E265C: 'call dword ptr [ebp - 8]',
            0x5E3418: 'cmp dword ptr [ebp - 0x88], 0xf',
            0x5E341F: 'ja 0x5e3888',
            0x5E342B: 'jmp dword ptr [edx*4 + 0x5e389c]',
            0x5E3451: 'mov edx, dword ptr [ecx + 0x1298]',
            0x5E345A: 'cmp dword ptr [ebp - 0x20], 1',
            0x5E345E: 'jne 0x5e3488',
            0x5E354F: 'mov edx, dword ptr [ecx + 0x1298]',
            0x5E3558: 'cmp dword ptr [ebp - 0x30], 1',
            0x5E355C: 'jne 0x5e3586',
            0x5E3769: 'mov edx, dword ptr [ecx + 0x1298]',
            0x5E3772: 'cmp dword ptr [ebp - 0x80], 1',
            0x5E3776: 'jne 0x5e37a0',
            0x5E4DAA: 'call 0x561450',
            0x5E4DB4: 'je 0x5e4dbb',
            0x5E4DB6: 'jmp 0x5e5b8a',
            0x5E4DC4: 'cmp dword ptr [ebp - 0x478], 0x24',
            0x5E4DCB: 'ja 0x5e5b8a',
            0x5E4DD7: 'jmp dword ptr [eax*4 + 0x5e5b9c]',
            0xA278EE: 'je 0xa27919',
            0xA27919: 'cmp dword ptr [ebp - 0x6104], 0',
            0xA27920: 'je 0xa27b2d',
            0xA27932: 'cmp dword ptr [ebp - 0x64bc], 1',
            0xA27939: 'je 0xa2795a',
            0xA2793B: 'cmp dword ptr [ebp - 0x64bc], 2',
            0xA27942: 'je 0xa279f6',
            0xA27948: 'cmp dword ptr [ebp - 0x64bc], 3',
            0xA2794F: 'je 0xa27a94',
            0xA27955: 'jmp 0xa27b2d',
            0x5602B7: 'je 0x56058d',
            0x56038A: 'cmp dword ptr [ebp + 0x24], 0',
            0x56038E: 'jne 0x5603a9',
            0x560399: 'call 0xaeaa00',
            0x5603A0: 'div dword ptr [ebp - 0xdc]',
            0x5603A6: 'mov dword ptr [ebp + 0x24], edx',
            0x5604F5: 'je 0x560575',
            0x5604FA: 'mov ecx, dword ptr [eax + 0x28]',
            0x560506: 'call dword ptr [0x106d97c]',
            0x560530: 'cmp dword ptr [ebp - 0x4c], 0',
            0x560534: 'je 0x560575',
            0x56053C: 'add edx, 0x14',
            0x560570: 'call 0x562cc0',
            0x561459: 'mov byte ptr [ebp - 1], 0',
            0x561476: 'mov edx, dword ptr [ecx + 0x1298]',
            0x56147F: 'cmp dword ptr [ebp - 0x20], 1',
            0x561483: 'jne 0x56153c',
            0x561493: 'mov ecx, dword ptr [eax + 0x14]',
            0x56151C: 'add eax, 8',
            0x561528: 'call dword ptr [0x106d984]',
            0x56152E: 'cmp eax, 3',
            0x561531: 'jne 0x561537',
            0x561533: 'mov byte ptr [ebp - 1], 1',
            0x56153C: 'mov al, byte ptr [ebp - 1]',
        },
    )
    witnesses(
        c,
        {
            263830: 'sub_AEAA00() %',
            263860: 'AIL_quick_play',
            263865: 'this + 20',
            264383: 'AIL_quick_status',
            825663: 'v53 != 0',
        },
    )
    require(indexed(c, 0x5E2668, 3) == 0x5E2585 and indexed(c, 0x5E2668, 6) == 0x5E2609, 'Render 1 entries')


def path(c, route, arg):
    """Read one arm through its common exit. For Render, assume neither gate prevented it."""
    if route == 1045:
        jump = ACTIVE[arg - 1] if arg else 0xA27920
        return tuple(follow(c.asm(0xA25300), 0xA27919, 0xA27B2D, {jump}))
    if route == 3:
        start = indexed(c, 0x5E389C, arg)
        return tuple(follow(c.asm(0x5E33C0), start, 0x5E3888, set()))  # K=1 fallthrough
    start = indexed(c, 0x5E5B9C, arg)
    return tuple(follow(c.asm(0x5E4D40), start, 0x5E5B8A, set()))


def sites(c, sc, route, arg):
    expected = cue(route, arg, False, False)
    arm = path(c, route, arg)
    if route == 1045 and not arg:
        require(not any(op == 'call' for _, op, *_ in arm), '1045 zero')
        return None, None
    pushes = [(pc, int(z, 0)) for pc, op, z, _ in arm if op == 'push']
    calls = [(pc, z) for pc, op, z, _ in arm if op == 'call' and z.startswith('0x')]
    key_call = None
    if expected.key is not None:
        (key_call,) = [pc for pc, z in calls if z == '0x55f230']
        before = [v for pc, v in pushes if pc < key_call]
        require(before[-2:] == [0, expected.key], 'sound handle arguments')
    if not expected.album:
        require(calls == [(key_call, '0x55f230')], 'only integer key')
        return None, key_call
    require(
        [z for _, z in calls]
        == ['0x42ff80', '0x560270'] + (['0x55f230', '0x549d30', '0x5def40'] if route == 1045 else []),
        'album path',
    )
    ctor, dest = calls[0][0], calls[1][0]
    (entry, last), (_, selector), (key, _) = [p for p in pushes if p[0] < dest]
    require(last == selector == 0 and key < ctor < dest, 'selection 0,0')
    name = string(c, key)
    low, high = (825663, 825724) if route == 1045 else (334839, 335129)
    ((line, key_line),) = [(a, b) for a, b, k in sc.album_calls if low <= a < high and k == name]
    witnesses(c, {key_line - 5: f'== {arg} )'} if route == 1045 else {key_line - 4: f'case {arg}:'})
    return Album(hx(entry), hx(key), key_line, hx(dest), line, name), key_call


def report(c, sc, handles, record, check):
    verify(c)
    refs = defaultdict(list)
    for ref in audio.references(sc):
        if ref.source == audio.SOUND:
            refs[ref.album].append(ref)
    albums = {}
    rows = table('路', '值', '560270', 'C 行', 'album', '節點', '有檔／引用', '整數鍵')
    for route, args in ((6, RENDER), (3, KEYS), (1045, range(4))):
        for arg in args:
            album, key_call = sites(c, sc, route, arg)
            hit = cue(route, arg, 0, 0)
            if album:
                name = album.name
                group = refs[name]
                (node,) = {r.node for r in group}
                require([r.ordinal for r in group] == list(range(len(group))), 'DOM order')
                missing = [r.ordinal for r in group if r.target not in sc.audio_files]
                found = len(group) - len(missing)
                require((node, missing) == (840, [4, 5]) if arg == 20 else not missing, 'literal audio hits')
                require(
                    all(
                        sc.audio_files[r.target].container == 'MPEG-1 III'
                        for r in group
                        if r.ordinal not in missing
                    ),
                    'audio format',
                )
                if route == 6:
                    albums[arg] = name
                else:
                    require(
                        name == albums[23 + arg] == f'st_cv_gauge_{arg}_active', 'two distinct paths to active'
                    )
                record(
                    'gauge-albums',
                    route,
                    arg,
                    *album,
                    node,
                    len(group),
                    found,
                    csv(r.track for r in group),
                    csv(missing),
                )
                rows.append(
                    row(route, arg, album.call, album.line, name, node, f'{found}/{len(group)}', hit.key or '—')
                )
            else:
                rows.append(row(route, arg, '—', '—', '—', '—', '—', hit.key or '—'))
            for flag, busy in product(range(2), repeat=2):
                q = cue(route, arg, flag, busy)
                record(
                    'gauge-sounds',
                    route,
                    arg,
                    flag,
                    busy,
                    int(q.removed),
                    int(q.render),
                    int(q.check_busy),
                    album.name if q.album else None,
                    album.call if q.album else None,
                    q.key,
                    hx(key_call) if q.key is not None else None,
                    int(q.key in handles) if q.key is not None else None,
                )
    require(set(handles) == set(range(54)) and albums[19] == 'st_cv_assist', 'integer keys versus album names')
    for j, kind in enumerate(('active', 'shot', 'goal')):
        for i in range(3):
            key = albums[24 + 3 * j + i]
            group = refs[key]
            require(
                key == f'st_cv_gauge_{i + 1}_{kind}'
                and group[0].node == 848 + 3 * j + i
                and len(group) == (6, 4, 5)[j],
                'gauge album',
            )
    require([r.track for r in refs[albums[27]]] == ['1'] * 4, 'repeated track labels')
    require(
        sum(len(refs[k]) for k in set(albums.values())) == 119
        and len({r.target for k in albums.values() for r in refs[k]}) == 114,
        'references vs files',
    )
    document(
        'sound',
        '助攻和啟動音效是同一條路嗎？',
        [
            [
                '## 先看從哪裡來',
                '',
                '路 3 和 6 是 [L+76](pick-render.md) 的命令；路 1045 的值是 Game 在[套用作用](gauge-relay.md)時讀到的第二欄。只取 K=1、Render 1.v1=`5E2520`。表給 6C74=0、`561450` 回 0。逐項從兩張跳表或三個相等跳走到出口，核對 PE 的兩個 0、字串、呼址，再對 [audio-calls](audio.md) 的 C 行。3 只用 `55F230`，末欄非空才有這個呼叫。',
                *rows,
                '',
                '* [到期第一筆](gauge-cues.md)若是 6:19，查的是 `st_cv_assist`，不是作用 1 的 goal；6:30 才是後者。6:24…26 **有處理入口**，不表示 1045 排了這三筆。它在 `A27919` 直接分支，找不到 P 也到此。0 不叫，1…3 各問一次 active，另問 58。',
                '* 3:0 和 3:10 各在 `5E3481 / 5E3799` 問 54，3:2 問 56，3:15 問 59。連同 58，均在 `pick-handles` 所列 0…53 以外，不能接相鄰 .wav。`gauge-sounds.keyCall` 查實際呼址。',
            ],
            [
                '## 已經排入卻沒走到字串',
                '',
                '1. `A179A0` 先取 L+76，再處理 L+28。若 `11B6C74` 非零，3 和 6 都略過 Render，仍移出本筆。不能把後段剛排的命令當作前段已取。',
                '2. 6 才在 `5E4DAA` 問 `561450`。K=1 走音效物件 +20 的列，`AIL_quick_status` 有 3 可回 1，這一筆就不查 album。表中的命令 3 與 1045 都不問這一項。',
                '3. `560270` 內還有 +560 開關、非空表、+500 查找。`560506` 有 `AIL_quick_play` 呼點，`560530` 才檢查交給它的 handle，非零加入 +20 的列。先有 active、後有 shot 時，不能預設第二筆查到的狀態。',
                '',
                '依 `album` 合併 1045 和 6 的三組重複查詢，18 組共有 **119** 筆引用、114 個相異目標，117 筆按小寫路徑找到 MPEG-1 III。節點 840 的序 4、5 找不到。`gauge-albums` 的 `tracks` 是原屬性；節點 851 四筆全寫 1，仍是四個位置。兩個 0 使 a9=0，若進到取餘數，除數是清單筆數，不是 track。要查字面目標，用 `audio-refs` 限 `source=sound/sound.bml`，按 `node + ordinal`，有檔和有呼點都不保證播出。',
            ],
        ],
        check,
    )
