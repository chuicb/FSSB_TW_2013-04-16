"""Interleave B and V calls to one solution. +88 and the air-only +76 have distinct writers."""

from itertools import product
from typing import NamedTuple

from client import instructions, require, row, table
from creation_ui import csv, witnesses
from jumper_ball import DT, Clocks, Turn, launch, turn
from jumper_curve import show
from jumper_notices import timing
from jumper_origin import POSES, reflect, world
from jumper_pool import choose, prefer
from jumper_probe import SAMPLE, document
from jumper_release import simulate
from jumper_shared import visible
from jumper_view import View, view
from opening_probe import direct
from steal_probe import number
from step_spatial import fmt

TABLES = {
    'jumper-access': 'target caller site',
    'jumper-joint': 'carry sameNode writeStep Vfirst step C1828 compare B1272 B1280 node88 Bkind B1212 last76 node76 V2064 Vsource Vsites Vkeys Vwrite76 after76',
    'jumper-cache': 'carry sameNode writeStep Vfirst expiry last76 step time node88 node76 B1072 B1144 B1212',
}


class Joint(NamedTuple):
    ball: Turn
    origin: tuple  # B-side +88 at the start of this step
    latest: tuple | None  # last B-visible store (writer, step, time) before any D/V calls this time
    drawing: View | None
    cache: tuple | None  # after V, still B-side


def together(item, sector, times, initial, write, point, *, same=True, first=False, dt=DT, mirror=False):
    """Ordinary successful D release at `write`, or no V solution. Stop after V on C's expiry step.

    Fixed side: point is world XYZ, node +88/+76 are canonical. A separate V node does not affect B.
    `first` = V walked before D (still after B), delaying its first nonempty window.
    """
    state = Clocks(1, initial)
    cache = latest = None
    mode, previous = 2, 0.0
    for frame in simulate(times, item.duration, dt):
        step = frame[0]
        canonical = visible(same, step, write, reflect(point, mirror))
        b = turn(item, state, frame, dt, reflect(canonical, mirror), cache, mirror=mirror)
        state, cache = b.after, b.cache
        if b.source == 'air':
            latest = 'B', step, state.total
        prior = latest
        v = None
        if write is not None and step >= write + int(first):
            v = view(item, sector, state.state, mode, previous, dt, point, mirror=mirror)
            mode, previous = v.choice.mode, v.now
            if same and v.cache76 is not None:
                cache = v.cache76
                latest = 'V', step, v.now
        yield Joint(b, canonical, prior, v, cache)


def verify(c, record):
    direct(
        c,
        'jumper-access',
        {
            0x5DDE50: (
                0x4811F6,
                0x4EA097,
                0x4ED967,
                0x4F0044,
                0x4F2EDB,
                0x4F9ACA,
                0x4FC346,
                0x4FD8D0,
                0x5070DC,
                0x50A14C,
                0x915D6F,
            ),
            SAMPLE: (
                0x480CF7,
                0x4EA0BF,
                0x4ED98C,
                0x4F0069,
                0x4F2F03,
                0x4F5CC8,
                0x4F7D43,
                0x4F9AF2,
                0x4FC36E,
                0x4FD8F8,
                0x507104,
                0x50A171,
                0x50E7D3,
                0x510A92,
                0x511B64,
                0x5120A1,
                0x5127BE,
                0x915605,
                0x973F11,
            ),
        },
        record,
    )
    instructions(
        c,
        {
            0x480CD5: 'add eax, 0x4bc',
            0x480CE2: 'fld dword ptr [ecx + 0x500]',
            0x480CF1: 'mov ecx, dword ptr [edx + 0x518]',
            0x480CF7: 'call 0x5de030',
            0x915D69: 'mov ecx, dword ptr [ecx + 0x77c]',
            0x915D6F: 'call 0x5dde50',
            0x5DDE5A: 'add eax, 0x58',
            0x5DDE60: 'mov dword ptr [eax], ecx',
            0x5DDE65: 'mov dword ptr [eax + 4], edx',
            0x5DDE6B: 'mov dword ptr [eax + 8], ecx',
            0x9155F0: 'fld dword ptr [eax + 0x810]',
            0x9155FF: 'mov ecx, dword ptr [ecx + 0x77c]',
            0x915605: 'call 0x5de030',
            0x5DE49B: 'add eax, 0x4c',
            0x5DE49E: 'mov ecx, dword ptr [edx]',
            0x5DE4A0: 'mov dword ptr [eax], ecx',
            0x5DE4A2: 'mov ecx, dword ptr [edx + 4]',
            0x5DE4A5: 'mov dword ptr [eax + 4], ecx',
            0x5DE4A8: 'mov edx, dword ptr [edx + 8]',
            0x5DE4AB: 'mov dword ptr [eax + 8], edx',
            0x5DE4AE: 'jmp 0x5de5da',
            0x4E5A4D: 'call 0x5ded00',
            0x4E5A57: 'je 0x4e5c35',
            0x4E5A76: 'call 0x5ddea0',
            0x5DDEAA: 'add eax, 0x58',
            0x4E5AB6: 'push 1',
            0x4E5AD1: 'call 0x5de720',
            0x4E5AD6: 'push 1',
            0x4E5AF1: 'call 0x5de720',
            0x5DE746: 'add eax, 0x4c',
            0x5DE79F: 'add edx, 0x4c',
            0x4E5B70: 'call 0x5de810',
            0x4E5B86: 'call 0x4781f0',
            0x4E5BEE: 'call eax',
            0x4E5C31: 'call eax',
        },
    )
    witnesses(
        c,
        {
            163856: 'his + 1304), *(float *)(this + 1280), (float *)(this + 1212));',
            330411: '*(_DWORD *)(this + 88) = a2;',
            330412: '*(_DWORD *)(this + 92) = a3;',
            330413: '*(_DWORD *)(this + 96) = a4;',
            330423: '*a2 = *(this + 22);',
            330424: 'a2[1] = *(this + 23);',
            330425: 'a2[2] = *(this + 24);',
            330581: 'if ( unknown_libname_164((_BYTE *)this) != 0 )',
            330620: '*(float *)(this + 76) = *a3;',
            330621: '*(float *)(this + 80) = a3[1];',
            330622: '*(float *)(this + 84) = a3[2];',
            330731: '*a2 = *(float *)(this + 76);',
            330732: 'a2[1] = *(float *)(this + 80);',
            330733: 'a2[2] = *(float *)(this + 84);',
        },
    )


def report(c, play, pool, origin, record, check):
    verify(c, record)
    times = timing(play['M'], True, DT)
    center, _, size = POSES['同軸']
    point = world(center, 0, size, origin[1].ball.xyz)
    _, air = prefer(8, False, 5, 3)
    item = choose(pool, 20, 0, air, 0)
    require(item.index == 10 and item.air, 'air example')
    rows = table('帶入', '同解', 'D 寫', 'V 先', '最後寫者／步／秒', '到期採用 +76', '新球 2 的 B+1212')
    for initial, same, write, first in product((0.0, 0.5), range(2), (None, 4, 5, 6), range(2)):
        if write is None and (same or first):
            continue
        k = number(initial), same, write, first
        for j in together(item, 20, times, initial, write, point, same=same, first=first):
            b, anchor, last, v, cache = j
            if b.step < 4:
                continue
            record(
                'jumper-joint',
                *k,
                b.step,
                b.elapsed,
                b.probe,
                b.after.state,
                b.after.total,
                fmt(anchor),
                b.source,
                show(b.point),
                csv(last or ()),
                show(b.cache),
                v.now if v else None,
                v.choice.source if v else None,
                csv(v.segments) if v else None,
                csv(v.keys) if v else None,
                show(v.cache76) if v else None,
                show(cache),
            )
            if b.queued:
                q = launch(item, anchor, b.cache)
                record(
                    'jumper-cache',
                    *k,
                    b.step,
                    *(last or (None, None, None)),
                    fmt(anchor),
                    show(b.cache),
                    show(q.position),
                    show(q.velocity),
                    show(b.point),
                )
                if write == 5 or write is None:
                    rows.append(
                        row(
                            k[0],
                            same,
                            write if write is not None else '—',
                            first,
                            '／'.join(map(str, last)) if last else '未知',
                            show(b.cache) or '未知',
                            show(b.point) or '不推',
                        )
                    )
    document(
        'flight',
        'B 四次都超時，誰還能寫 air 的最後位置？',
        [
            [
                '## 只多接一個 V',
                '',
                '沿[同一筆解的充分條件](jumper-shared.md)。[兩個時鐘](jumper-ball.md)取 B 的 +1280 與 V 的 +2064。`jumper-access` 核直接呼叫 `5DDE50` 的 11 處和 `5DE030` 的 19 處；這裡只接 B、D2、V 的各一處，不假設其他角色同時改這筆。',
                '',
                '1. [另給同軸位置](jumper-origin.md)在 sector 20，失敗、無近人、水平距 5、偏好樣本 3，選中唯一一條 air **fail 10**。不沿用「7 距離 1」；這不是把六人例改判 air。C 有過渡，dt=.125，**T=.562996**。解 +88 初零，+76 未知，正側。',
                '2. 第 5 步 C 釋球。若 B 帶入 .5，四次 `480CF7` 問 .625、.75、.875、1，**都外推**。第 9 步 C 已經先到期，`4E5A76` 讀 +88，`4E5AD1 / 4E5AF1` 都讀 +76。到這裡不能用本步的 V 補前面的缺。',
                f'3. 另一條路徑：D2 的通知用 `{fmt(point)}` 作 +88（靜態鍵對照）。`915605` 也可以在 `5DE49B` 寫解 +76。若 D 第 5 步寫、[V 在 D 後](jumper-order.md)，V 在 5…8 各問 .125、.25、.375、.5，**第 8 步 V 最後寫**。第 9 步 B 已改 2，V 仍可報一段、未寫事件名，不再走取解位置的分支。',
            ],
            [
                '## 改一個先後，最後一次就是 .375',
                '',
                '同解 0 給內容相同的不同節點；D 寫空為完全不啟動 V 的解。`V 先=1` 只作次序對照。表中每次到期都排 2 且在這次 B.v23 消化。',
                *rows,
                '',
                '* `jumper-joint`：+76 由 `5DE030` 的 air 修正寫，表列 B 更新後但當輪 D/V 前的**最後有效**資料、V 自己的寫入、兩者走完 B 那筆的值。未寫不等於歸零。步 4 起列，至 C 到期步含。',
                '* `jumper-cache` 把到期實際可讀的兩格接到 [air 的兩個發射量](jumper-ball.md)，再做第一個剛體步。若 B 帶 0，即使 V 較晚進來，同一步兩次成功仍是 **V 後寫**；若根本無可推的 +76，不拿 fin 補。',
            ],
        ],
        check,
    )
