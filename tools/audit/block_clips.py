"""Independently walk C.v78 and D.v23. 19:14 has two C assignments but only the first name in D."""

from itertools import product
from typing import NamedTuple

from block_probe import document
from client import instructions, require, row, single, table
from creation_ui import csv, witnesses
from opening_probe import census, string
from passing_probe import CHAR, hx, indexed, slots
from passing_timing import LISTS
from pick_notices import at, sweep
from releases import query_time
from steal_clips import candidates
from steal_probe import number
from step_probe import reals
from step_render import D
from step_spatial import FILE

TABLES = {
    'block-motion': 'no Cbranch Cfirst Ccall Cname Dbranch Dcall Dname Dplay Da7 Dblend same',
    'block-clips': 'no list Cclip Dclip Cframes Dframes rate Cnames Dnames QIn QCatch',
    'block-atoms': 'clip ordinal offset name fraction raw position seconds',
    'block-time': 'clip previous dt blend BlockIn BlockOut CatchIn BlockOk SnBlock SnCatch AnimEnd',
    'block-ticks': 'clip previous dt step old afterTransition positiveDt probe end notices',
    'block-pair': 'no list previous dt CIn COut CCatch COk Cend DIn DOut DCatch DOk Dend',
}
MARKS = ('BlockIn', 'BlockOut', 'CatchIn', 'BlockOk')


class Clips(NamedTuple):
    logic: dict
    drawing: dict


def method(n):
    return 0x926A40 if n == 2 else 0x926960 if n in (4, 5) else 0x926870


def times(q, previous=True, dt=0.125, blend=0.1):
    _, ticks = sweep(q, previous, dt, blend)
    return tuple(at(ticks, k) for k in (*MARKS, 'AnimEnd'))


def picture(n, q, previous=True, dt=0.125):
    require(n != 2, 'a7 set in 926A40')
    return times(q, previous, dt, 0 if n in (4, 5) else 0.1)


def names(c, motions):
    code = c.asm(0x921E00)
    for n in range(1, 21):
        arm = indexed(c, 0x4455E4, n - 1)
        data = motions[19, n]
        target = data[-1]
        require(data[0].va == arm + 8 and len(data) == (2 if n == 14 else 1), '19 assignments')
        for a in data:
            require(string(c, a.va - 8) == a.name, 'C name')
            instructions(c, {a.va: 'call 0x4459c0'})
            witnesses(c, {a.line: f'"{a.name}"'})
        d = indexed(c, 0x92240C, n - 1)
        if n in (15, 16):
            require(d == 0x92236B, 'D name fallback')
            label = target.name
        else:
            label = string(c, d)
            require(label == data[0].name, 'D direct name')
        path = [(p, op, arg) for p, op, arg in code if p >= d]
        call = next(
            i
            for i, (_, op, arg) in enumerate(path)
            if op == 'call' and arg in ('0x926870', '0x926960', '0x926a40')
        )
        pc, _, arg = path[call]
        api = method(n)
        require(int(arg, 0) == api and sum(op == 'fld1' for _, op, _ in path[:call]) == 1, 'D timing')
        yield n, arm, data[0], target, d, pc, label, api


def verify(c):
    slots(c, CHAR, {11: 0xB40680, 78: 0x534ED0})
    slots(c, D, {23: 0x919710})
    census(c, {0x921E00: (0x919B82,)})
    require(
        (indexed(c, 0x4444A8, 18), indexed(c, 0x539E94, 18, 0x539EDC), indexed(c, 0x91AC30, 18))
        == (0x443613, 0x5353E0, 0x919B7C),
        'group 19',
    )
    instructions(
        c,
        {
            0x443622: 'sub edx, 1',
            0x44362B: 'cmp dword ptr [ebp - 0x1d8], 0x13',
            0x443632: 'ja 0x44378e',
            0x44363E: 'jmp dword ptr [eax*4 + 0x4455e4]',
            0x443729: 'push 0x1073744',
            0x443731: 'call 0x4459c0',
            0x443736: 'push 0x1073734',
            0x44373E: 'call 0x4459c0',
            0x443743: 'jmp 0x44378e',
            0x5353E0: 'push 0',
            0x5353F2: 'call 0x43e550',
            0x535441: 'push 0',
            0x535444: 'fld dword ptr [0x1079ee4]',
            0x53544E: 'fld1',
            0x535462: 'mov ecx, dword ptr [eax + 0x600]',
            0x535469: 'push 0',
            0x535479: 'mov edx, dword ptr [eax + 0x2c]',
            0x53547C: 'call edx',
            0x919B82: 'call 0x921e00',
            0x921E2E: 'movzx ecx, byte ptr [eax + 0x1ae9]',
            0x921E3B: 'sub edx, 1',
            0x921E41: 'cmp dword ptr [ebp - 0x78], 0x13',
            0x921E45: 'ja 0x92236b',
            0x921E4E: 'jmp dword ptr [eax*4 + 0x92240c]',
            0x922236: 'call 0x926870',
            0x922378: 'push 0x13',
            0x92237E: 'call 0x43e550',
            0x9223C7: 'call 0x926870',
            0x9223F3: 'mov byte ptr [eax + 0x1b44], 1',
            0x92690D: 'push 0',
            0x926913: 'fld dword ptr [edx + 0x1b2c]',
            0x926931: 'push 0',
            0x926936: 'call 0xb40680',
            0x9269F5: 'push 0',
            0x9269F8: 'fldz',
            0x926A12: 'push 0',
            0x926A17: 'call 0xb40680',
            0x926ADD: 'push 1',
            0x926AE3: 'fld dword ptr [edx + 0x1b2c]',
            0x926B01: 'push 0',
            0x926B06: 'call 0xb40680',
        },
    )
    reals(c, {0x535444: 0.1})
    witnesses(
        c,
        {
            135680: 'sub_4459C0((int)v5, "N_BLOCK_2");',
            135682: 'sub_4459C0((int)v5, "N_BLOCK_FAIL_1");',
            244111: 'sub_43E550(v464, a2, a3, nullptr);',
            244121: '0.1f,',
            702573: 'v7 = sub_B323E0(&v27, "N_BLOCK_2");',
            702603: 'sub_43E550(v41, 19, *(unsigned __int8 *)(this + 6889), nullptr);',
            702614: '*(_BYTE *)(this + 6980) = 1;',
            704510: ')(this + 1820), a2, a3, *(float *)(this + 6956), 0, 0.0, 0.0);',
            704526: ':sub_B40680(this, 0, *(this + 455), a2, a3, 0.0, 0, 0.0, 0.0);',
            704542: 'return DActor::sub_B40680((int *)this, 0, *(_DWORD *)(this + 1820)',
        },
    )


def markers(q, record):
    for j, e in enumerate(q.events):
        record(
            'block-atoms',
            q.key,
            j,
            q.offset + 65 + 342 + 4 + j * 69,
            e.name,
            number(e.fraction),
            e.raw.hex(),
            number(single(q.frames * e.fraction)),
            repr(q.frames * e.fraction / q.rate),
        )
    for prev, dt in product(range(2), (0.05, 0.125)):
        w, ticks = sweep(q, prev, dt)
        key = q.key, prev, dt
        record(
            'block-time',
            *key,
            number(w.transition),
            *(at(ticks, k) for k in (*MARKS, 'SnBlock', 'SnCatch', 'AnimEnd')),
        )
        for j, t in enumerate(ticks, 1):
            record('block-ticks', *key, j, *map(number, t[:4]), int(t.end), csv(t.notices))


def report(c, sc, idx, motions, record, check):
    verify(c)
    require(single(sc.game_config[FILE].findtext('blendIn')) == single(0.1), 'blendIn')
    clips = Clips({}, {})
    rows = table('號', 'C 名', 'D 名若不同', 'D 路徑', 'C 的 M/F 段', 'C 第幾步（M）', 'D 第幾步（M）')
    seen = set()
    for n, arm, a, z, d, pc, label, api in names(c, motions):
        record(
            'block-motion',
            n,
            hx(arm),
            hx(a.va),
            hx(z.va),
            z.name,
            hx(d),
            hx(pc),
            label,
            hx(api),
            int(n == 2),
            '0' if n in (4, 5) else 'D6956',
            int(z.name == label),
        )
        for tag in LISTS:
            for name, store in zip((z.name, label), clips, strict=True):
                options, q = candidates(idx, tag, name)
                require(len(options) == 1, 'one exact SAP name')
                store[n, tag] = q
                if q.key not in seen:
                    markers(q, record)
                    seen.add(q.key)
            u, v = (store[n, tag] for store in clips)
            record(
                'block-clips',
                n,
                tag,
                u.key,
                v.key,
                u.frames,
                v.frames,
                int(u.rate),
                csv(e.name for e in u.events),
                csv(e.name for e in v.events),
                *(number(query_time(u.event_time(k))) for k in ('BlockIn', 'CatchIn')),
            )
            for prev, dt in product(range(2), (0.05, 0.125)):
                ct = times(u, prev, dt)
                dtimes = picture(n, v, prev, dt) if n != 2 else (None,) * 5
                record('block-pair', n, tag, prev, dt, *ct, *dtimes)
                if tag == 'M' and prev and dt == 0.125:
                    sample = ['/'.join(str(i or '—') for i in seq) for seq in (ct, dtimes)]
        rows.append(
            row(
                n,
                z.name,
                label if label != z.name else '同',
                hx(api),
                '/'.join(str(clips.logic[n, t].index) for t in LISTS),
                *sample,
            )
        )
    require(len(seen) == 36, 'distinct 19 clips')
    require(
        all(clips.logic[n, t] is clips.drawing[n, t] or n == 14 for n, t in clips.logic), 'only 14 diverges'
    )
    for tag in LISTS:
        require(
            {n for (n, t), q in clips.logic.items() if t == tag and q.event_time('CatchIn') is not None}
            == {4, 17},
            'catch keys',
        )
        require(
            {n for (n, t), q in clips.logic.items() if t == tag and all(q.event_time(k) is None for k in MARKS)}
            == {5, 6, 7, 11, 12},
            'empty keys',
        )
    document(
        'clips',
        '組 19：第 14 號，邏輯和畫面連名字都不同',
        [
            [
                '`49DA90 → C.v78` 組 19 取 `5353E0 → 43E550`，從 `4455E4` 逐號查。`443731` 先拷 `N_BLOCK_2`，**沒跳走**，`44373E` 再拷 `N_BLOCK_FAIL_1`。D 收 J 後 `919B82 → 921E00` 自己查 `92240C`，14 直取 `N_BLOCK_2`；15、16 才走共用選名。',
                '',
                '兩表各自每個名字都只找到一段；7/12、9/16 共名，C 的 14/15 也共名。M/F 欄是各段檔內 index，完整鍵在 `block-clips`。末兩欄為**各自首推為 1**、.125 有前段的 In／Out／Catch／Ok／片尾，不是同一輪的時刻。',
                *rows,
            ],
            [
                '## 交的是什麼參數',
                '',
                '* `C.v11` 槽 0、倍率 1、過渡 .1f、不循環。`D` 同槽同倍率，一般 `926870` 給 +6956（此例 .1f），**4、5** 的 `926960` 給 0。2 的 `926A40` 把 a7 設 1，故不填 D 的非循環例。',
                '* `block-atoms` 保留 36 段全部事件的檔序、比例原位移和 bytes。`block-time`/`block-ticks` 按[舊值開、新值閉](passing-notices.md)推各段，假設無回呼改槽、倍率 1、舊段符合時 .1f。`block-pair` 再依物件選段和參數。`AnimEnd` 是槽到門，不是檔內鍵。',
                '* `534CF0` 是查詢不是播放，`block-clips` 比兩個假設查詢：缺鍵也加 .1f，不是 .1 秒會發事件。`4` 和 `17` 有 CatchIn 而沒有 BlockIn；`5/6/7/11/12` 連上述四鍵都沒有。[邏輯通知](block-notices.md)與[畫面連結](block-render.md)各看各的值。',
            ],
        ],
        check,
    )
    return clips
