"""FIFO of state numbers, one pair of launch vectors. No dwell step between adjacent requests."""

from itertools import product
from typing import NamedTuple

from block_probe import document
from block_relay import quantize
from block_vector import proposal
from client import instructions, require, row, single, table
from creation_ui import csv, witnesses
from jumper_ball import DT, Clocks, advance, launch
from jumper_curve import sample, show
from jumper_pool import lookup
from passing_probe import hx, indexed, slots
from pick_award import Possession, drain
from pick_flight import flight
from pick_probe import BALL
from steal_probe import number
from step_spatial import fmt

TABLES = {
    'block-queue': 'sequence stage slot request fn before1272 before1276 B1272 B1276 B1280 B1312 B1320 B1212',
    'block-ball': 'sequence pending writer B1072 B1144 B1272 B1276 B1280 B1312 B1320 lastWrite B1212',
    'block-fall': 'candidate second no list short since B1280 B1312 B1072 B1144 B1212 velocity contacts firstAt',
}


class Velocity(NamedTuple):
    writer: str = ''
    point: tuple | None = None
    speed: tuple | None = None


def expiry(item):
    require(not item.air, 'no cache read in these examples')
    q = launch(item, mirror=True)
    return Velocity('到期', q.position, q.velocity)


def knock(shot):
    return Velocity('封阻', shot.position, shot.velocity)


class Change(NamedTuple):
    site: int
    ball: Possession
    time: Clocks
    write: tuple | None


def consume(b, time, origin):
    """Each 2 copies the *current* +1072 into +1212. A 1 does not erase this position."""
    require(time.state == b.state, 'synchronized entry')
    for fn, after in drain(b):
        time = advance(time, 0, after.state)
        write = origin.point if after.state == 2 else None
        require(after.state != 2 or write is not None, 'known launch point')
        yield Change(int(fn, 16), after, time, write)


class Pass(NamedTuple):
    ball: Possession
    time: Clocks
    origin: Velocity
    method: str
    wrote: tuple | None
    velocity: tuple | None = None
    hits: tuple = ()
    stages: tuple = ()


def step(b, time, origin, item, anchor, dt=DT):
    """B.v23 only, fixed negative side. 'wrote' is the last write of this pass, not a fill for B+1212."""
    stages = tuple(consume(b, time, origin))
    write = None
    for s in stages:
        b, time = s.ball, s.time
        if s.write is not None:
            write = s.write
    time = advance(time, dt)
    if b.state == 3:
        w = sample(item, time.total, anchor, True)
        require(w.point is not None, 'known position on shot')
        return Pass(b, time, origin, w.kind, w.point, stages=stages)
    if b.state == 1:
        return Pass(b, time, origin, '切換' if write is not None else '未寫', write, stages=stages)
    require(b.state == 2 and origin.point is not None and origin.speed is not None, 'known launch')
    now = flight(origin.point, origin.speed, time.total)
    hits = tuple(q for q in now.crossings if q.moment > single(time.total - single(dt)))
    return Pass(b, time, origin, '剛體', now.point, now.velocity, hits, stages)


def verify(c):
    slots(c, BALL, {23: 0x480B30, 48: 0x47CA70, 53: 0x47CBB0, 55: 0x47CC10, 56: 0x47CC40})
    require(
        tuple(indexed(c, 0x480FF0, i) for i in range(4)) == (0x480BBF, 0x480BD9, 0x480BE6, 0x480BCC),
        'state codes',
    )
    instructions(
        c,
        {
            0x4D6A2F: 'call 0x480650',
            0x4D6A67: 'mov dword ptr [edx + 0x508], eax',
            0x4D6A7E: 'mov dword ptr [edx + 0x504], ecx',
            0x4E59B8: 'push 2',
            0x4E59C6: 'call 0x480650',
            0x4E59D7: 'cmp dword ptr [edx + 0x518], 0',
            0x4E59FF: 'call 0x5de720',
            0x4E5A33: 'mov eax, dword ptr [edx + 0xe0]',
            0x4E5A39: 'call eax',
            0x4E5A4D: 'call 0x5ded00',
            0x4E5A57: 'je 0x4e5c35',
            0x4E5C4E: 'call 0x5de6a0',
            0x4E5C82: 'mov eax, dword ptr [edx + 0xdc]',
            0x4E5C88: 'call eax',
            0x50DE2E: 'call 0x53a3d0',
            0x50DE3B: 'call 0x53a4a0',
            0x50DE4E: 'call 0x480650',
            0x50DE59: 'add ecx, 0x64c',
            0x50DE8E: 'mov eax, dword ptr [edx + 0xe0]',
            0x50DE94: 'call eax',
            0x50DE9C: 'add ecx, 0x658',
            0x50DED1: 'mov eax, dword ptr [edx + 0xdc]',
            0x50DED7: 'call eax',
            0x480659: 'lea eax, [ebp + 8]',
            0x480660: 'add ecx, 0x57c',
            0x480666: 'call 0x481c60',
            0x481CB3: 'cmp dword ptr [edx + 0xc], 0',
            0x481CBF: 'mov ecx, dword ptr [eax + 0xc]',
            0x481CD0: 'mov eax, dword ptr [edx + 8]',
            0x481CD3: 'shl eax, 2',
            0x481CE8: 'sub edx, 1',
            0x481CF1: 'shr eax, 2',
            0x481D2A: 'mov edx, dword ptr [ebp + 8]',
            0x481D41: 'div esi',
            0x481D57: 'call 0x483630',
            0x481D68: 'mov dword ptr [ecx + 0xc], edx',
            0x481D71: 'mov ecx, dword ptr [eax + 0x10]',
            0x481D74: 'add ecx, 1',
            0x481D7D: 'mov dword ptr [edx + 0x10], ecx',
            0x48364E: 'mov ecx, dword ptr [eax]',
            0x483650: 'mov dword ptr [edx], ecx',
        },
    )
    instructions(
        c,
        {
            0x480B66: 'cmp dword ptr [eax + 0x58c], 0',
            0x480B75: 'jne 0x480c07',
            0x480B81: 'add ecx, 0x57c',
            0x480B87: 'call 0x481bd0',
            0x480B8C: 'mov eax, dword ptr [eax]',
            0x480BA0: 'sub edx, 1',
            0x480BA9: 'cmp dword ptr [ebp - 0xb0], 3',
            0x480BB0: 'ja 0x480bf1',
            0x480BB8: 'jmp dword ptr [eax*4 + 0x480ff0]',
            0x480BC5: 'call 0x4806a0',
            0x480BDF: 'call 0x480730',
            0x480BFD: 'call 0x481d90',
            0x480C02: 'jmp 0x480b5e',
            0x481BFF: 'call 0x482cd0',
            0x481C14: 'push 1',
            0x481C1D: 'call 0x483330',
            0x481C32: 'call 0x4835b0',
            0x482CE3: 'mov ecx, dword ptr [eax + 0xc]',
            0x482CE9: 'add ecx, dword ptr [edx + 0x10]',
            0x483379: 'mov eax, dword ptr [edx + 8]',
            0x48337F: 'mov ecx, dword ptr [ebp + 0xc]',
            0x483382: 'neg ecx',
            0x483384: 'add ecx, dword ptr [ebp - 4]',
            0x4833CB: 'mov dword ptr [eax + 8], ecx',
            0x4835E4: 'shr ecx, 2',
            0x4835F0: 'and eax, 3',
            0x483607: 'sub ecx, dword ptr [eax + 8]',
            0x481DBD: 'lea ecx, [ecx + eax - 1]',
            0x481E07: 'call 0x483670',
            0x481E12: 'mov edx, dword ptr [ecx + 0x10]',
            0x481E15: 'sub edx, 1',
            0x481E21: 'mov dword ptr [eax + 0x10], ecx',
            0x481E2D: 'mov dword ptr [edx + 0xc], 0',
            0x4806AC: 'fstp qword ptr [eax + 0x520]',
            0x4806C3: 'mov ecx, dword ptr [eax + 0x4f8]',
            0x4806C9: 'mov dword ptr [edx + 0x4fc], ecx',
            0x4806D2: 'mov dword ptr [edx + 0x4f8], 1',
            0x480703: 'mov byte ptr [eax + 0x541], 0',
            0x480763: 'fstp qword ptr [ecx + 0x528]',
            0x480771: 'fstp dword ptr [edx + 0x500]',
            0x4807EB: 'mov ecx, dword ptr [eax + 0x4f8]',
            0x4807F1: 'mov dword ptr [edx + 0x4fc], ecx',
            0x4807FD: 'mov dword ptr [edx + 0x4f8], 2',
            0x48083B: 'call eax',
            0x480872: 'call edx',
            0x480A57: 'movzx edx, byte ptr [ecx + 0x53d]',
            0x480A68: 'movzx ecx, byte ptr [eax + 0x544]',
            0x480A78: 'call 0x916950',
            0x480C6D: 'cmp dword ptr [edx + 0x4f8], 1',
            0x480C8B: 'fstp qword ptr [ecx + 0x528]',
            0x480C9C: 'cmp dword ptr [edx + 0x4f8], 3',
            0x480CBA: 'fstp dword ptr [ecx + 0x500]',
            0x480CF7: 'call 0x5de030',
            0x480D07: 'cmp dword ptr [eax + 0x4f8], 2',
            0x480D29: 'fstp dword ptr [edx + 0x500]',
            0x480D44: 'fstp qword ptr [ecx + 0x520]',
            0x480D8E: 'add ecx, 0x478',
            0x480D9B: 'add edx, 0x430',
            0x480DC5: 'call 0x5ce950',
            0x480DFD: 'call eax',
        },
    )
    witnesses(
        c,
        {
            163660: 'return sub_481C60(this + 351, &a2);',
            164270: 'v6 = v3 - 1;',
            164274: 'ORD *)(*(_DWORD *)(*(this + 1) + 4 * v5) + 4 * (v6 % 4)), a2);',
            164275: '*(this + 3) = v6;',
            164276: '++*(this + 4);',
            164964: '*a2 = *a3;',
            164250: 'v2 = sub_482CD0(this, v5);',
            164252: 'v3 = (int **)sub_483330(v2, v4, 1);',
            164254: 'return sub_4835B0(v3);',
            164729: 'v3 = *(this + 4) + *(this + 3);',
            164862: 'v6 = *(this + 2) - a3;',
            164956: 'RD *)(v2 + 4) + 4 * v3) + 4 * ((unsigned int)*(this + 2) & 3);',
            164291: 'v2 = *(this + 4) - 1;',
            164292: '*(this + 4) = v2;',
            163817: 'while ( *(_DWORD *)(this + 1420) != 0 )',
            163819: 'v15 = *(_DWORD *)sub_481BD0((_DWORD *)(this + 1404));',
            163837: 'sub_481D90((_DWORD *)(this + 1404));',
            163672: '*(double *)(this + 1312) = 0.0;',
            163674: '*(_DWORD *)(this + 1276) = *(_DWORD *)(this + 1272);',
            163675: '*(_DWORD *)(this + 1272) = 1;',
            163702: '*(this + 165) = 0.0;',
            163703: '*((float *)this + 320) = 0.0;',
            163709: '*((_DWORD *)this + 319) = *((_DWORD *)this + 318);',
            163710: '*((_DWORD *)this + 318) = 2;',
            163851: '*(double *)(this + 1320) = a2 + *(double *)(this + 1320);',
            163856: 'his + 1304), *(float *)(this + 1280), (float *)(this + 1212));',
            163859: '*(float *)(this + 1280) = *(float *)(this + 1280) + a2;',
            163860: '*(double *)(this + 1312) = a2 + *(double *)(this + 1312);',
            163870: 'v3 = (int **)sub_5CE950(v2, v6, v7, *(float *)&Str1, v9);',
            224708: 'sub_480650(*(int **)(this + 1488), 2);',
            224711: '*(_DWORD *)(this + 1612),',
            224716: '*(_DWORD *)(this + 1624),',
        },
    )


def report(c, shooters, clips20, pool, targets, keys, record, check):
    verify(c)
    item = lookup(pool, 13, True, 0)
    a = targets[1, 'M'].anchor
    args = shooters, clips20, pool, targets, keys
    q = proposal(*args)[0]
    drop = knock(q)
    end = expiry(item)
    rows = table('排入', '最後寫兩向量', '主／備', '1280／1312／1320', '這次最後寫入 +1212')
    options = {
        '空': ((), Velocity()),
        '接': ((1,), Velocity()),
        '到期': ((2,), end),
        '封': ((2,), drop),
        '到期封': ((2, 2), drop),
        '到期接': ((2, 1), end),
        '接再排': ((1, 2), end),
        '重接': ((1, 1), Velocity()),
    }
    for name, (values, original) in options.items():
        b = Possession(2, 7, 3, 1, values)
        time = Clocks(3, 0.875, 0.25, 0.375)
        y = step(b, time, original, item, a)
        for i, s in enumerate(y.stages, 1):
            nxt = s.ball
            record(
                'block-queue',
                name,
                i,
                len(values) - i + 1,
                nxt.state,
                hx(s.site),
                b.state,
                b.backup,
                nxt.state,
                nxt.backup,
                *s.time[1:],
                show(s.write),
            )
            b = nxt
        record(
            'block-ball',
            name,
            csv(values),
            original.writer,
            show(original.point),
            show(original.speed),
            b.state,
            b.backup,
            *y.time[1:],
            y.method,
            show(y.wrote),
        )
        rows.append(
            row(
                name,
                original.writer or '—',
                f'{b.state}/{b.backup}',
                '/'.join(map(number, y.time[1:])),
                f'{y.method} {show(y.wrote)}'.strip(),
            )
        )
    table2 = table('送號', '查表', '短數', '第 1 步位置', '首次落地步', '該次球秒')
    for n, tag, short, second in product((8, 9, 10, 13, 18), 'MF', range(2), range(2)):
        if not second and n == 18:
            continue
        shot = quantize(proposal(*args, n, tag=tag, second=second, swap=True, raw=0)[0], short)
        src = knock(shot)
        state = Possession(2, 7, 3, 1, (2,))
        t = Clocks(3, 0.25)
        start = first = None
        for j in range(1, 17):
            x = step(state, t, src, item, a)
            state, t = x.ball, x.time
            if j == 1:
                start = x.wrote
            if first is None and x.hits:
                first = (j, x.hits[0].moment)
            record(
                'block-fall',
                n,
                second if n != 18 else None,
                shot.code,
                tag,
                short,
                j,
                t.total,
                t.loose,
                fmt(src.point),
                fmt(src.speed),
                fmt(x.wrote),
                fmt(x.velocity),
                len(x.hits),
                repr(x.hits[0].moment) if x.hits else None,
            )
        require(first, 'ground reached')
        if n == 8 or tag == 'M' and second and not short:
            table2.append(row(f'{n}→{shot.code}', tag, short, fmt(start), first[0], number(first[1])))
    document(
        'ball',
        '同一步排兩次 2，球會飛兩步嗎？',
        [
            [
                '## B+1404 放的只有狀態號',
                '',
                '`480650 → 481C60` 從頭部往前一格寫入**一個 DWORD**（`483650`），B+1420 加一。每塊四格，頭已在零則自四倍塊數往前。`480B87 → 481BD0` 經 `482CD0 → 483330(1) → 4835B0` 讀頭加數量減一；`481D90` 減數，回零才把頭也歸零。先插先讀。',
                '',
                '* [到期](jumper-expiry.md)的 `4E59C6` 排 2，本例非 air，之後才由終點和離開速度寫 B+1072、1144。`BlockOut` 的 `50DE4E` 也是排完 2 才把兩向量寫同兩欄。因此兩次都在同一次 B 前，兩次 `480730` 都看**最後那一對**，沒有各留一對。',
                '* `480B30` 先反覆取到空。1 用 `4806A0` 清 +1312，2 用 `480730` 清 +1280、1320，兩者都先備份原 +1272。每次 2 都把 +1072 複到 +1212；1 沒做這次複製。再按**最後的狀態**加一次 dt=.125。球 2 以 +1280 算[剛體](pick-ground.md)，不是 +1312。',
                '',
                '下表只測球，預設 +1272/76=3/1、+1280/1312/1320=.875/.25/.375，刻意留非零。空列取 [11:1](block-start.md) 負側 13:success:0，解 +88 用[出手鍵](block-predict.md)，封用 8→8。接表示只排 1，不另模擬角色。`block-queue` 的 slot 是當時的**邏輯序號**，從頭數，並非實際記憶體位址。',
                *rows,
            ],
            [
                '## 同一個候選，向上或向下',
                '',
                '`block-fall` 另從 +1312=0、剛排 2 開始。用[同一個例子](block-vector.md)，額外餘數 0、前方、68A8 開，給第一判過；用[接收值](block-relay.md)，不再讓人碰球。16 步都從原兩向量按總秒重算，不把上步末速度當下步初速；落地時刻要大於上步時間才列為新接觸。',
                *table2,
                '',
                '`BlockOut` 讀到的是已套用的 C+1612、1624。表中「8→9」是**問過 8 再強換 9**；與直接抽到 9 不同，第一步球位也不同。這個表中的一步從球第一次以 2 更新起，見[兩人並排](block-example.md)。',
            ],
        ],
        check,
    )
