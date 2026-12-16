"""B3B080 on two hard-coded names. In particular, keep a missing CatchIn distinct from a BallIn."""

from itertools import product
from math import isfinite

import origins
from client import instructions, require, row, single, table
from creation_ui import witnesses
from opening_probe import compact, string
from passing_probe import hx
from passing_timing import LISTS
from pick_normal import distances
from pick_probe import document
from step_spatial import fmt

TABLES = {
    'pick-lookups': 'no C1748 C1764 query originVA ballVA xzVA divideVA storeVA playbackVA',
    'pick-sample': 'list requested name clip tracks frameCount found eventOffset ratio position k bone track keys keyOffset first xyz',
    'pick-ratio': 'label list no player ball distance Oz Bz absSum ratio v11Rate',
}
ARMS = {
    4: (0x535A3F, 0x535AF7, 0x535B6F, 0x535BDE, 0x535C00, 0x535C81),
    9: (0x535D8D, 0x535E45, 0x535EBD, 0x535F2C, 0x535F4E, 0x535FCF),
}


def lookup(n, flag1748):
    if not flag1748:
        return None
    if n in (4, 5, 6):
        return 4
    if n == 9:
        return 9
    return None


def first(idx, tag, name):
    return next(iter(idx.get(tag, name)), None)


def ratio(d, oz, bz):
    d, oz, bz = map(single, (d, oz, bz))
    require(all(map(isfinite, (d, oz, bz))) and d >= 0, 'finite distance')
    total = abs(oz) + abs(bz)
    return total, single(d / total) if total else None


def verify(c):
    for no, pc in ((4, 0x535998), (9, 0x535CE6)):
        for j, bone in enumerate(('ORIGIN', 'BALL')):
            key = pc + j * 0xB8
            require(
                [string(c, key + d) for d in (0, 0x26, 0x4C)]
                == ['CatchIn', origins.DIVE_NAMES[int(no == 9)].decode(), bone],
                'position atoms',
            )
    instructions(
        c,
        {
            0x4E19BF: 'mov dword ptr [eax + 0x6e4], 0',
            0x4E1B8F: 'mov dword ptr [edx + 0x6e4], eax',
            0x4DE244: 'call 0x53a3d0',
            0x53A40F: 'mov byte ptr [edx + 0x6ca], 0',
            0x50F6AC: 'mov eax, dword ptr [ebp + 0x10]',
            0x50F6AF: 'mov dword ptr [edx + 0x6d4], eax',
            0x50F7AE: 'mov dword ptr [ecx + 0x6d4], 0',
            0x511496: 'mov edx, dword ptr [ebp + 0x10]',
            0x511499: 'mov dword ptr [ecx + 0x6d4], edx',
            0x511591: 'mov dword ptr [edx + 0x6d4], 0',
            0x511E48: 'mov dword ptr [eax + 0x6d4], 0',
            0x5126A6: 'mov eax, dword ptr [ebp + 0x10]',
            0x5126A9: 'mov dword ptr [edx + 0x6d4], eax',
            0x51288F: 'mov dword ptr [ecx + 0x6d4], 0',
            0x53598B: 'cmp dword ptr [eax + 0x6d4], 0',
            0x535992: 'je 0x535c06',
            0x535998: 'push 0x107f584',
            0x5359BE: 'push 0x1077ed8',
            0x5359E4: 'push 0x107e5bc',
            0x535A2B: 'mov edx, dword ptr [ecx + 0x600]',
            0x535A32: 'lea eax, [ebp - 0x104]',
            0x535A3F: 'call 0xb3b080',
            0x535A50: 'push 0x107f584',
            0x535A76: 'push 0x1077ed8',
            0x535A9C: 'push 0x107ecd0',
            0x535AE3: 'mov edx, dword ptr [ecx + 0x600]',
            0x535AEA: 'lea eax, [ebp - 0xec]',
            0x535AF7: 'call 0xb3b080',
            0x535B0E: 'add ecx, 0x4bc',
            0x535B36: 'mov ecx, dword ptr [eax + 0x5d0]',
            0x535B4C: 'mov eax, dword ptr [edx + 0x8c]',
            0x535B52: 'call eax',
            0x535B6F: 'call 0x53a560',
            0x535B74: 'fstp dword ptr [ebp - 0xe0]',
            0x535B7A: 'fld dword ptr [ebp - 0xfc]',
            0x535B92: 'call 0xfe0e92',
            0x535B9A: 'fstp dword ptr [ebp - 0xb70]',
            0x535BAC: 'fld dword ptr [ebp - 0xe4]',
            0x535BC4: 'call 0xfe0e92',
            0x535BD8: 'fadd dword ptr [ebp - 0x7b4]',
            0x535BDE: 'fdivr dword ptr [ebp - 0xe0]',
            0x535BE4: 'fstp dword ptr [ebp - 0x7bc]',
            0x535BEA: 'fld1',
            0x535BEC: 'fstp dword ptr [ebp - 0xf8]',
            0x535BF2: 'fld1',
            0x535BF4: 'fstp dword ptr [ebp - 0xf4]',
            0x535BFA: 'fld dword ptr [ebp - 0x7bc]',
            0x535C00: 'fstp dword ptr [ebp - 0xf0]',
            0x535C06: 'mov ecx, dword ptr [ebp - 0xdc]',
            0x535C53: 'fld1',
            0x535C81: 'call edx',
            0x535CD9: 'cmp dword ptr [eax + 0x6d4], 0',
            0x535CE0: 'je 0x535f54',
            0x535CE6: 'push 0x107f584',
            0x535D0C: 'push 0x1077e70',
            0x535D32: 'push 0x107e5bc',
            0x535D79: 'mov edx, dword ptr [ecx + 0x600]',
            0x535D80: 'lea eax, [ebp - 0x138]',
            0x535D8D: 'call 0xb3b080',
            0x535D9E: 'push 0x107f584',
            0x535DC4: 'push 0x1077e70',
            0x535DEA: 'push 0x107ecd0',
            0x535E31: 'mov edx, dword ptr [ecx + 0x600]',
            0x535E38: 'lea eax, [ebp - 0x120]',
            0x535E45: 'call 0xb3b080',
            0x535E5C: 'add ecx, 0x4bc',
            0x535E9A: 'mov eax, dword ptr [edx + 0x8c]',
            0x535EA0: 'call eax',
            0x535EBD: 'call 0x53a560',
            0x535EC2: 'fstp dword ptr [ebp - 0x114]',
            0x535EC8: 'fld dword ptr [ebp - 0x130]',
            0x535EE0: 'call 0xfe0e92',
            0x535EFA: 'fld dword ptr [ebp - 0x118]',
            0x535F12: 'call 0xfe0e92',
            0x535F26: 'fadd dword ptr [ebp - 0x7c8]',
            0x535F2C: 'fdivr dword ptr [ebp - 0x114]',
            0x535F32: 'fstp dword ptr [ebp - 0x7d0]',
            0x535F3A: 'fstp dword ptr [ebp - 0x12c]',
            0x535F42: 'fstp dword ptr [ebp - 0x128]',
            0x535F48: 'fld dword ptr [ebp - 0x7d0]',
            0x535F4E: 'fstp dword ptr [ebp - 0x124]',
            0x535F54: 'mov ecx, dword ptr [ebp - 0x110]',
            0x535FA1: 'fld1',
            0x535FCF: 'call edx',
            0x53A574: 'call 0x477f30',
            0x53A57B: 'fstp dword ptr [ebp - 8]',
            0x53A581: 'call 0x487d10',
            0x53A589: 'ret 0x18',
        },
    )
    instructions(
        c,
        {
            0xB3B0B9: 'imul ecx, ecx, 0x14',
            0xB3B0C8: 'cmp edx, dword ptr [ecx + eax]',
            0xB3B0CB: 'jne 0xb3b0e1',
            0xB3B0DF: 'jmp 0xb3b0e3',
            0xB3B113: 'imul ecx, ecx, 0x44',
            0xB3B12A: 'cmp edx, dword ptr [ecx]',
            0xB3B134: 'je 0xb3b14a',
            0xB3B148: 'jmp 0xb3b14c',
            0xB3B14C: 'cmp dword ptr [ebp - 0x20], 0',
            0xB3B175: 'fld1',
            0xB3B177: 'fstp dword ptr [ebp - 0x10]',
            0xB3B18F: 'mov eax, dword ptr [edx + 0x30]',
            0xB3B19B: 'jge 0xb3b1d4',
            0xB3B1A0: 'mov eax, dword ptr [edx + 0x2c]',
            0xB3B1B4: 'cmp ecx, dword ptr [ebp + 0x18]',
            0xB3B1BF: 'je 0xb3b1d2',
            0xB3B1CA: 'fld dword ptr [edx + eax*8]',
            0xB3B1CD: 'fstp dword ptr [ebp - 0x10]',
            0xB3B1D0: 'jmp 0xb3b1d4',
            0xB3B1D7: 'fild dword ptr [ecx + 0xc]',
            0xB3B1DA: 'fmul dword ptr [ebp - 0x10]',
            0xB3B1DD: 'fstp dword ptr [ebp - 0x18]',
            0xB3B1E3: 'call 0xfe0cf0',
            0xB3B1EE: 'add edx, 1',
            0xB3B243: 'fcomp qword ptr [ebp - 0x5c]',
            0xB3B248: 'test ah, 0x41',
            0xB3B24B: 'jne 0xb3b253',
            0xB3B250: 'mov dword ptr [ebp - 4], ecx',
            0xB3B27C: 'imul eax, eax, 0x34',
            0xB3B290: 'cmp eax, dword ptr [edx]',
            0xB3B29F: 'imul eax, eax, 0xc',
            0xB3B2A5: 'add eax, dword ptr [ecx + 0x38]',
            0xB3B2AE: 'shl edx, 5',
            0xB3B2B6: 'lea edx, [ecx + edx + 4]',
            0xB3B2BF: 'mov dword ptr [eax], ecx',
            0xB3B2C4: 'mov dword ptr [eax + 4], ecx',
            0xB3B2CA: 'mov dword ptr [eax + 8], edx',
        },
    )
    for off, pc in ((0xF0, 0x535C00), (0x124, 0x535F4E)):
        require([a for a, _, arg in c.asm(0x534ED0) if f'[ebp - {off:#x}]' in arg] == [pc], 'local only')
    witnesses(
        c,
        {
            225414: '1748',
            226272: '1748',
            226744: '1748',
            244575: '1738',
            244184: '437',
            244188: 'N_DIVECATCH_DIVE_1',
            244192: 'B3B080',
            244200: 'B3B080',
            244205: '53A560',
            244206: '1.0',
            244209: 'v457 /',
            244212: 'v455[5]',
            244234: '437',
            244238: 'N_DIVECATCH_DIVE_PASS_2',
            244242: 'B3B080',
            244250: 'B3B080',
            244255: '53A560',
            244256: '1.0',
            244259: 'v453 /',
            244262: 'v451[5]',
            954137: '1.0',
            954142: '8 * k',
            954152: 'v8 >',
            954158: '32 * v21',
        },
    )


def report(c, sc, idx, pick_clips, record, check):
    verify(c)
    for n, armed, flag in product(range(1, 11), range(2), range(2)):
        key = lookup(n, armed)
        record('pick-lookups', n, armed, flag, key, *map(hx, ARMS.get(key, (None,) * 6)))
    rows = table('查誰', '表', '首段', '幀數', 'CatchIn', '採用比例', 'k', '兩軌各幾鍵', '兩個 Z')
    points = None
    for n, tag in product(ARMS, LISTS):
        name = origins.DIVE_NAMES[int(n == 9)].decode()
        clip = first(idx, tag, name)
        require(clip is pick_clips[n, tag], 'these lists have one exact clip each')
        layout = sc.dive_tracks[clip.source, clip.index]
        sample = layout.sample
        event = next((e for e in clip.events if e.name == 'CatchIn'), None)
        require(bool(sample) == bool(event) == (n == 4 and tag == 'F'), 'explicit CatchIn')
        r = event.fraction if event else 1.0
        pos, key = origins.nearest(clip.frames, r)
        if sample:
            require(
                (pos, key) == (sample.position, sample.key) and sample.ball and sample.fraction == r,
                'position key',
            )
            points = (sample.origin.xyz[2], sample.ball.xyz[2])
        for bone in ('ORIGIN', 'BALL'):
            track, keys = layout.spans[bone.encode()]
            item = getattr(sample, bone.lower()) if sample else None
            require(
                layout.tracks == 61 and track == (59 if bone == 'ORIGIN' else 60) and keys == clip.frames,
                'track order',
            )
            record(
                'pick-sample',
                tag,
                n,
                name,
                clip.key,
                layout.tracks,
                clip.frames,
                int(bool(sample)),
                sample.event_offset if sample else None,
                compact(r),
                compact(pos),
                key,
                bone,
                track,
                keys,
                item.offset if item else None,
                compact(item.first) if item else '',
                fmt(item.xyz) if item else '',
            )
        rows.append(
            row(
                n,
                tag,
                clip.key,
                clip.frames,
                '有' if sample else '無',
                compact(r),
                key,
                keys,
                fmt(points) if sample else '不取',
            )
        )
    require(points is not None, 'explicit sample')
    ratios = table('例', '查時 C', 'B', '平面 d', '局部比值', 'v11 倍率')
    for label, p, b in (
        ('半格', (0, 0, 0), (0, 1, 0.5)),
        ('近', (0, 0, 6.75), (0, 0.44, 5.950625)),
        ('加高', (0, 0, 6.75), (0, 2, 5.950625)),
        ('遠', (0, 0, 0), (2, 0, 0)),
    ):
        d, _ = distances(p, b)
        total, value = ratio(d, *points)
        z = tuple(map(compact, points))
        for n in (4, 5, 6):
            record('pick-ratio', label, 'F', n, fmt(p), fmt(b), compact(d), *z, repr(total), compact(value), 1)
        ratios.append(row(label, fmt(p), fmt(b), compact(d), compact(value), 1))
    document(
        'sample',
        '查的是 CatchIn 的位置，不是 BallIn 的時刻',
        [
            [
                '## 門是 C+1748，不是 C+1764',
                '',
                '看 [C.v78](pick-clips.md) 號 4…6：`53598B` 比 C+1748，零就跳到 `535C06`；9 是 `535CD9 → 535F54`。非零才各做兩次位置查詢。`50F6AF / 511499 / 5126A9` 可見其他動作寫這一格；`4E19BF / 4E1B8F` 操作的是 **+1764**。本次勝出不能推出 +1748 也非零。`pick-lookups` 兩欄獨立給。',
                '',
                '* 4、5、6 都拿 `N_DIVECATCH_DIVE_1`；9 用 `N_DIVECATCH_DIVE_PASS_2`。C+1536 組內兩次分別查 `ORIGIN` 和 `BALL` 的 **CatchIn**，這兩次不是查實際播放名，也不是[時間查詢](timelines.md)。',
                '* `B3B080` 首個同組、首個同名段、首個同鍵事件；比例預設 **1**。按[首組軌的格式](court-events.md)取 `float(幀數×比例)` 最近整數，正半取大。僅對找到明確事件且有該鍵者，依 SAP 自己的骨序從軌 59、60 取樣。',
                *rows,
                '',
                '三個沒找到的例子，按比例 1 算出的 k 不在檔內該軌的 0…幀數−1 範圍；**不以末鍵、不以 BallIn 代替**，也不推執行時的座標。`pick-sample` 的兩個 offset 是相對 SAP 的比例和 32 B 鍵起點，XYZ 在鍵內 +4 起。',
            ],
            [
                '## 第一個量不是常數 1',
                '',
                '`535B6F / 535EBD` 後的 `fstp` 存的是 `53A560` 回傳的 C 與球的 XZ 距離，非 C L244206、244256 看起來的 1.0。依 `535BD8 / 535F26` 加兩個絕對值，`fdivr` 算 `float(d/(|ORIGIN.z|+|BALL.z|))`。以下用上表唯一有樣本的 F 段，另給當時兩個位置。',
                *ratios,
                '',
                '注意最後的去處。兩次 `fstp` 落在 **EBP−F0h** 或 **EBP−124h**；同一函式未再見這兩個局部位址的直接讀取。接下來傳給 v11 的倍率仍來自 `fld1`。沒有把比值拿來縮放距離門、播放速度或[球的物理](pick-flight.md)。',
            ],
        ],
        check,
    )
