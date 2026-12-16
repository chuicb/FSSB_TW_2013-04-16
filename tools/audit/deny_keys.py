"""A key can be a lookup parameter without being a gameplay trigger. Check the two animation lists separately."""

from alley_link import notices, step
from alley_probe import GROUPS, MISSING
from assist_probe import display
from block_drive import DRIVE
from block_probe import SHORT
from board_context import Candidate
from board_origin import keyframe
from client import instructions, require, row, single, table
from deny_entry import first
from deny_probe import DT, RECEIVE, TIP, document
from opening_probe import string
from origins import checked_sample, nearest
from passing_probe import hx
from passing_timing import LISTS
from releases import query_time
from steal_probe import number
from step_probe import reals
from step_spatial import fmt

TABLES = {
    'deny-marks': 'group no list clip frames blend PassIn Alleyoop BlockStart Block ShootOut end rawStart rawBlock rawShoot missingTracks',
    'deny-keys': 'group no list marker clip eventOff raw fraction position key bones tracks rootOffset ORIGIN ballOffset BALL',
    'deny-query': 'group no other own fn site marker listC7 listC2 raw7 Q7 raw2 Q2 push2 sameTime',
}
MARKS = ('BlockStart', 'Block', 'ShootOut')
CALLS = {
    RECEIVE: (0x502B03, 'Block'),
    DRIVE: (0x4FFF99, 'Block'),
    SHORT: (0x4F98C2, 'ShootOut'),
    TIP: (0x506F0E, 'ShootOut'),
}


def pushes(q, group, dt=DT, previous=True):
    """Uninterrupted logic playback; group 7 is not pushed on the installation step."""
    return notices(q, dt, previous, transition=0 if group == 11 else 0.1)


def times(q, ticks):
    return tuple(
        step(ticks, label) if q.event_time(label) is not None else None
        for label in ('PassIn', 'Alleyoop', *MARKS)
    )


def capture(sc, q, mark):
    if mark == 'ShootOut':
        return keyframe(q, sc.origins, sc.track_gaps)
    pair = q.source, q.index
    ((i, e),) = [(i, e) for i, e in enumerate(q.events) if e.name == mark]
    offset = q.offset + 411 + i * 69
    pos, key = nearest(q.frames, e.fraction)
    if pair in sc.track_gaps:
        require(
            pair == ('sap8/c_common_3.sap', 52)
            and sc.track_gaps[pair] == (61, 66)
            and pair not in sc.drive_tracks[mark],
            'gap retained',
        )
        return offset, pos, key, 61, 66, None
    s = checked_sample(q, sc.drive_tracks[mark][pair], mark)
    require(s is not None and (offset, pos, key) == (s.event_offset, s.position, s.key), 'key and position')
    return offset, pos, key, 61, 61, s


def verify(c):
    calls = {
        0x502AC4: 'Block',
        0x4FFF58: 'Block',
        0x506600: 'ShootOut',
        0x4F9830: 'BlockIn',
        0x4F9881: 'ShootOut',
        0x506E7C: 'BlockIn',
        0x506ECD: 'ShootOut',
        0x52F983: 'BlockStart',
        0x52F9BF: 'Block',
        0x52F9FB: 'BlockIn',
        0x52FA42: 'BlockOut',
    }
    require(all(string(c, p) == v for p, v in calls.items()), 'timing and notifications')
    instructions(
        c,
        {
            0x52F9A4: 'cmp eax, dword ptr [edx]',
            0x52F9B8: 'je 0x52f9bf',
            0x52F9BA: 'jmp 0x5346b7',
            0x52F9E0: 'cmp ecx, dword ptr [eax]',
            0x52F9F4: 'je 0x52f9fb',
            0x52F9F6: 'jmp 0x5346b7',
            0x52FA38: 'call 0x4f4300',
            0x52FA7F: 'call 0x50dc30',
            0x534D2E: 'call 0x43e550',
            0x534D5B: 'mov edx, dword ptr [ecx + 0x600]',
            0x534D65: 'call 0xb3b450',
            0x534D6A: 'fstp dword ptr [ebp - 0x20]',
            0x534D70: 'fadd qword ptr [0x107dda8]',
            0x534D76: 'fstp dword ptr [ebp - 0x24]',
            0x534E49: 'mov edx, dword ptr [ecx + 0x600]',
            0x534E57: 'call 0xb3b080',
            0x534E8E: 'call 0xb3b810',
            0x502908: 'mov cl, byte ptr [eax + 0x5e5]',
            0x50290E: 'mov byte ptr [ebp - 0xd], cl',
            0x502AF6: 'movzx eax, byte ptr [ebp - 0xd]',
            0x502AFB: 'push 7',
            0x502AFD: 'mov ecx, dword ptr [ebp - 0x2c4]',
            0x502B03: 'call 0x534cf0',
            0x4FFE18: 'mov ecx, dword ptr [eax + 0x5dc]',
            0x4FFE27: 'mov cl, byte ptr [eax + 0x5e5]',
            0x4FFF8A: 'movzx eax, byte ptr [ebp - 0xd]',
            0x4FFF8F: 'mov ecx, dword ptr [ebp - 0x5c]',
            0x4FFF93: 'mov ecx, dword ptr [ebp - 0x3f4]',
            0x4FFF99: 'call 0x534cf0',
            0x4F81FF: 'mov ecx, dword ptr [eax + 0x5dc]',
            0x4F820E: 'mov cl, byte ptr [eax + 0x5e5]',
            0x4F9867: 'push 0x13',
            0x4F9869: 'mov ecx, dword ptr [ebp - 0x8f0]',
            0x4F986F: 'call 0x534cf0',
            0x4F98B3: 'movzx eax, byte ptr [ebp - 0xd]',
            0x4F98B8: 'mov ecx, dword ptr [ebp - 0x44]',
            0x4F98BC: 'mov ecx, dword ptr [ebp - 0x8f0]',
            0x4F98C2: 'call 0x534cf0',
            0x5061D2: 'mov ecx, dword ptr [eax + 0x5dc]',
            0x5061E1: 'mov cl, byte ptr [eax + 0x5e5]',
            0x506632: 'movzx ecx, byte ptr [ebp - 0xd]',
            0x506637: 'mov edx, dword ptr [ebp - 0x48]',
            0x50663B: 'mov ecx, dword ptr [ebp - 0x720]',
            0x506641: 'call 0x534cf0',
            0x506EB3: 'push 0x13',
            0x506EBB: 'call 0x534cf0',
            0x506F0E: 'call 0x534cf0',
        },
    )
    reals(c, {0x534D70: single(0.1)})


def report(c, sc, clips, book, record, check):
    verify(c)
    rows = []
    samples = {}
    for g in (7, 11, 18):
        for n in GROUPS[g]:
            p = first((Candidate(2, g, n, g != 7),), book)
            for other in LISTS:
                key = g, n, other
                q = clips.get(key)
                if q is None:
                    require(key in MISSING, 'unresolved name')
                    continue
                ticks = pushes(q, g)
                at = times(q, ticks)
                raw = [q.event_time(x) for x in MARKS]
                miss = False
                for marker, sec in zip(MARKS, raw, strict=True):
                    if sec is None:
                        continue
                    (e,) = [e for e in q.events if e.name == marker]
                    off, pos, j, bones, tracks, s = capture(sc, q, marker)
                    miss |= s is None
                    if s:
                        samples[*key, marker] = s
                    record(
                        'deny-keys',
                        *key,
                        marker,
                        q.key,
                        off,
                        number(sec),
                        e.fraction,
                        pos,
                        j,
                        bones,
                        tracks,
                        s.origin.offset if s else None,
                        fmt(s.origin.xyz) if s else '',
                        s.ball.offset if s else None,
                        fmt(s.ball.xyz) if s else '',
                    )
                record(
                    'deny-marks',
                    *key,
                    q.key,
                    q.frames,
                    0 if g == 11 else 0.1,
                    *at,
                    len(ticks),
                    *map(number, raw),
                    int(miss),
                )
                side = CALLS.get(p.route.target)
                if side:
                    site, label = side
                    t = q.event_time(label)
                    require(t is not None, 'partner marker')
                    for own in LISTS:
                        a = clips.get((g, n, own))
                        v = a.event_time(label) if a else None
                        require(a is not None or (g, n, own) == (7, 18, 'F'), 'conditional name gap')
                        record(
                            'deny-query',
                            *key,
                            own,
                            hx(p.route.target),
                            hx(site),
                            label,
                            a.key if a else '',
                            q.key,
                            number(v),
                            number(query_time(v)),
                            number(t),
                            number(query_time(t)),
                            step(ticks, label),
                            int(query_time(t) == query_time(v)),
                        )
                if other == 'M' or n in (23, 30, 31):
                    rows.append(
                        row(f'{g}:{n}', other, q.index, *map(display, at), len(ticks), side[1] if side else '—')
                    )
    require(len(samples) == 91, 'retained clip-marker pairs')
    document(
        'keys',
        '哪一份清單的 Block？',
        [
            [
                '## 從第 1 推數，未換段時',
                '',
                '只列組 7、11、18 的[接力號](alley-catalog.md)。dt=1/16，有前段，倍率 1，7／18 過渡 .1f，11 取 0。非空的欄是**第幾推**，不是秒。# 是各來源內的序，完整來源見 `deny-marks`；F 省略的列亦在表內，缺名的三格除外。',
                *table('組:號', '清單', '#', '接', '接力', 'Start', 'Block', '出', '尾', '本支查時'),
                *rows,
                '',
                '`52EF50` 的 BlockStart、Block 命中分別從 `52F9BA / 52F9F6` 跳尾；`BlockIn / BlockOut` 才呼 `4F4300 / 50DC30`。例如 `11:55` 即使兩鍵齊全，**沒有**因此得到判定分支。`7:19/20` 若在接力通知換段，[同推稍後的鍵也可能不交](alley-clock.md)。',
            ],
            [
                '## 7 是防守者的鍵，也碰巧是接球的組號',
                '',
                '* `deny-query` 以 C2 的號、**C7** 作 this。`534CF0` 在 `534D5B` 取 +1536，查到秒存 f，再加 .1f 存 f 才是 Q。7:18/19/20 查 Block，18:22…27 也查 Block。11:142 與 18:28…31 在後段比 `Q(ShootOut)`；後者在 `506641` 已查一次。主門內另查的是防守動作的 `19:號 BlockIn`。',
                '* 7:18 是[旁證號](alley-launch.md)，若 2 用 M、7 用 F 且缺名查無替段，只給 C7 的 Q=.1f，不能拿 C2 的 1.4 左右補。18:31 的 ShootOut 兩邊查得到，M=14/30、F=13/30。清單不同不保證時間不同，也不保證相同。',
                '* `deny-keys` 列出每一個存在的三類事件、檔內位移、最近鍵序和未轉世界的兩軌。`534DC0` **另看這次 this**。18:24 M 有三鍵，61 骨／66 軌，照[前篇](board-origin.md)留空兩軌，不外推。查時和交鍵照算。',
            ],
        ],
        check,
    )
    return samples
