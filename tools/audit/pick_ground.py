"""Ball.v23: total versus previous, copied contact nodes and sound key 3."""

from itertools import product
from typing import NamedTuple

from client import instructions, require, row, single, table
from creation_ui import csv, witnesses
from opening_probe import compact, direct, string
from passing_probe import hx, indexed, slots
from passing_ranges import neighbor
from pick_flight import Flight, flight
from pick_probe import BALL, document
from step_frame import seconds
from step_probe import reals
from step_spatial import fmt

TABLES = {
    'pick-ball-calls': 'target caller callVA',
    'pick-vectors': 'useVA slot fn offset stage',
    'pick-ground': 'ms tick dt previous B1280 B1312 B1212 resultV recalculated newContacts key3',
    'pick-nodes': 'ms tick crossing moment beforeVy storedAt afterVy passTime key3',
    'pick-thumps': 'tag speed new enabled node call55F230 quickPlay',
}
VECTORS = (
    (0x4DE1D5, 56, 0x47CC40, 1072, '4:10 起點'),
    (0x4DE20F, 55, 0x47CC10, 1144, '4:10 初速'),
    (0x48083B, 48, 0x47CA70, 1212, '切換時的位置'),
    (0x480872, 53, 0x47CBB0, 1132, '切換時的速度'),
    (0x480DFD, 48, 0x47CA70, 1212, '本輪結果'),
    (0x480E3A, 58, 0x47CC90, 1176, '+1347 非零'),
    (0x4E19E7, 35, 0x47C800, 1212, '4E1910 查位置'),
)


class Window(NamedTuple):
    previous: float
    total: float
    clock: float
    result: Flight

    @property
    def new(self):
        return tuple(h for h in self.result.crossings if self.previous < h.moment)


def samples(position, velocity, steps, k=2, clock=0.0):
    """Starting with one LOSE request, the state stays 2 and the launch vectors stay unchanged."""
    elapsed = 0.0
    for dt in steps:
        dt = single(dt)
        require(dt >= 0, 'nonnegative dt')
        elapsed = single(elapsed + dt)
        clock += dt
        yield Window(single(elapsed - dt), elapsed, clock, flight(position, velocity, elapsed, k))


def sounds(new, tag, vy, enabled):
    requested = new and tag == 'Coll_Ground' and abs(single(vy)) > 0.5
    return bool(requested), bool(requested and enabled)


def verify(c, record):
    direct(
        c,
        'pick-ball-calls',
        {
            0x480730: (0x480BDF, 0x994E77, 0x997DF4, 0x99C6CE, 0x99D50D),
            0x5CE950: (0x480DC5, 0x48166B),
            0x4815B0: (0x51042F,),
        },
        record,
    )
    slots(c, BALL, {v: fn for _, v, fn, _, _ in VECTORS})
    for pc, v, fn, offset, stage in VECTORS:
        record('pick-vectors', hx(pc), v, hx(fn), offset, stage)
    instructions(
        c,
        {
            0x4DE1D5: 'call eax',
            0x4DE20F: 'call eax',
            0x47CC4A: 'add eax, 0x430',
            0x47CC1A: 'add eax, 0x478',
            0x47CA7A: 'add eax, 0x4bc',
            0x47CBBA: 'add eax, 0x46c',
            0x47CC9A: 'add eax, 0x498',
            0x47CCA2: 'mov dword ptr [eax], ecx',
            0x47CCA7: 'mov dword ptr [eax + 4], edx',
            0x47CCAD: 'mov dword ptr [eax + 8], ecx',
            0x47C80A: 'add eax, 0x4bc',
            0x4E19E1: 'mov eax, dword ptr [edx + 0x8c]',
            0x4E19E7: 'call eax',
            0x4806AC: 'fstp qword ptr [eax + 0x520]',
            0x480771: 'fstp dword ptr [edx + 0x500]',
            0x4807EB: 'mov ecx, dword ptr [eax + 0x4f8]',
            0x4807F1: 'mov dword ptr [edx + 0x4fc], ecx',
            0x4807FD: 'mov dword ptr [edx + 0x4f8], 2',
            0x48080D: 'add eax, 0x430',
            0x480835: 'mov eax, dword ptr [edx + 0xc0]',
            0x48083B: 'call eax',
            0x480843: 'add ecx, 0x478',
            0x48086C: 'mov edx, dword ptr [eax + 0xd4]',
            0x480872: 'call edx',
        },
    )
    instructions(
        c,
        {
            0xA16A70: 'call eax',
            0xA16EEA: 'call eax',
            0x480B66: 'cmp dword ptr [eax + 0x58c], 0',
            0x480B87: 'call 0x481bd0',
            0x480BA0: 'sub edx, 1',
            0x480BA9: 'cmp dword ptr [ebp - 0xb0], 3',
            0x480BB0: 'ja 0x480bf1',
            0x480BB8: 'jmp dword ptr [eax*4 + 0x480ff0]',
            0x480BC5: 'call 0x4806a0',
            0x480BDF: 'call 0x480730',
            0x480BFD: 'call 0x481d90',
            0x480C02: 'jmp 0x480b5e',
            0x480D07: 'cmp dword ptr [eax + 0x4f8], 2',
            0x480D0E: 'jne 0x480fdc',
            0x480D1A: 'fld dword ptr [ecx + 0x500]',
            0x480D20: 'fadd dword ptr [ebp + 8]',
            0x480D29: 'fstp dword ptr [edx + 0x500]',
            0x480D2F: 'fld dword ptr [ebp + 8]',
            0x480D38: 'fadd qword ptr [eax + 0x520]',
            0x480D44: 'fstp qword ptr [ecx + 0x520]',
            0x480D60: 'fld dword ptr [edx + 0x500]',
            0x480D66: 'fstp dword ptr [esp]',
            0x480D6F: 'fld dword ptr [eax + 0x500]',
            0x480D75: 'fsub dword ptr [ebp + 8]',
            0x480D78: 'fstp dword ptr [ebp - 0xb4]',
            0x480D85: 'fstp dword ptr [esp]',
            0x480D8E: 'add ecx, 0x478',
            0x480D94: 'push ecx',
            0x480D9B: 'add edx, 0x430',
            0x480DA1: 'push edx',
            0x480DC1: 'call eax',
            0x480DC5: 'call 0x5ce950',
            0x480DCE: 'call 0x481070',
            0x480DF7: 'mov eax, dword ptr [edx + 0xc0]',
            0x480DFD: 'call eax',
            0x480E05: 'movzx edx, byte ptr [ecx + 0x543]',
            0x480E0E: 'je 0x480e3c',
            0x480E34: 'mov edx, dword ptr [eax + 0xe8]',
            0x480E3A: 'call edx',
            0x4815F6: 'fadd dword ptr [eax + 0x500]',
            0x481615: 'fadd dword ptr [ecx + 0x500]',
            0x48161B: 'fsub qword ptr [0x107e390]',
            0x481637: 'add edx, 0x478',
            0x481644: 'add eax, 0x430',
            0x48166B: 'call 0x5ce950',
            0x51042F: 'call 0x4815b0',
        },
    )
    require(
        [indexed(c, 0x480FF0, i) for i in range(4)] == [0x480BBF, 0x480BD9, 0x480BE6, 0x480BCC],
        'state dispatch',
    )
    instructions(
        c,
        {
            0x4810AE: 'add edx, 0x18',
            0x4810B7: 'add eax, 0x18',
            0x481108: 'call 0x483520',
            0x48114F: 'call 0x483a00',
            0x483A65: 'add ecx, 8',
            0x483A70: 'call 0x483b00',
            0x483B21: 'call 0x483c30',
            0x483C8D: 'add edx, 8',
            0x483C98: 'call 0x483cf0',
            0x483CFE: 'call 0x483d10',
            0x483D54: 'fld dword ptr [eax]',
            0x483D56: 'fstp dword ptr [edx]',
            0x483D5B: 'add ecx, 4',
            0x483D62: 'add ecx, 4',
            0x483D65: 'call 0x445890',
            0x483D70: 'fld dword ptr [eax + 0x10]',
            0x483D73: 'fstp dword ptr [edx + 0x10]',
            0x480E8F: 'mov ecx, dword ptr [ebp - 0x20]',
            0x480EB3: 'mov dword ptr [ebp - 0x14], ecx',
            0x480EDF: 'je 0x480f96',
            0x480EE8: 'add edx, 8',
            0x480EF7: 'add eax, 4',
            0x480F32: 'push 0x107e380',
            0x480F3E: 'call 0xb32bc0',
            0x480F52: 'je 0x480f91',
            0x480F57: 'fld dword ptr [ecx + 0x18]',
            0x480F5A: 'fcomp qword ptr [0x107ab40]',
            0x480F62: 'test ah, 0x41',
            0x480F65: 'jne 0x480f91',
            0x480F67: 'push 0',
            0x480F69: 'push 3',
            0x480F85: 'mov eax, dword ptr [edx + 0x18]',
            0x480F88: 'call eax',
            0x480F8C: 'call 0x55f230',
            0x480F91: 'jmp 0x480ea5',
            0x55F23C: 'movzx ecx, byte ptr [eax + 0x230]',
            0x55F245: 'je 0x55f289',
            0x55F247: 'cmp dword ptr [ebp + 0xc], 0',
            0x55F24B: 'je 0x55f26c',
            0x55F26C: 'push 1',
            0x55F275: 'add ecx, 0x1e4',
            0x55F27B: 'call 0x562340',
            0x55F283: 'call dword ptr [0x106d97c]',
            0x91BE55: 'call 0x55f230',
        },
    )
    require(
        string(c, 0x480F32) == 'Coll_Ground' and string(c, 0x55B6EC) == r'sound\bounce_01.wav',
        'contact and sound',
    )
    reals(c, {0x480F5A: 0.5, 0x48161B: 0.045})
    witnesses(
        c,
        {
            163672: '1312',
            163703: '320)',
            163710: '318)',
            163859: '1280',
            163860: 'double',
            163870: '5CE950',
            163872: '192)',
            163873: '1347',
            163874: '232)',
            163879: 'Coll_Ground',
            163882: '> 0.5',
            163885: '3, 0',
            163935: '483520',
            163936: '483A00',
            164087: '0.045',
            165142: '483B00',
            165197: '483CF0',
            165217: '+ 16)',
            225793: 'TipIn',
            225797: '4815B0',
            263331: 'AIL_quick_play',
        },
    )


def report(c, record, check):
    verify(c, record)
    rows = table('球更新序', '總秒', '末 Y', '末 Vy', '重算過幾次', '這次新增', '可呼音效')
    for ms, count in ((125, 16), (33, 61), (1000, 2), (2000, 1)):
        dt = seconds(ms)
        n = sound = 0
        for tick, w in enumerate(samples((0, 1, 0), (0, -1, 0), [dt] * count), 1):
            r = w.result
            new = []
            play = []
            for i, h in enumerate(r.crossings, 1):
                kept = w.previous < h.moment
                request, _ = sounds(kept, 'Coll_Ground', h.incoming, True)
                if kept:
                    new.append(i)
                if request:
                    play.append(i)
                record(
                    'pick-nodes',
                    ms,
                    tick,
                    i,
                    repr(h.moment),
                    compact(h.incoming),
                    compact(single(h.moment)) if kept else '',
                    compact(h.outgoing),
                    int(kept),
                    int(request),
                )
            require(len(new) == len(w.new), 'contact window')
            n += len(new)
            sound += len(play)
            record(
                'pick-ground',
                ms,
                tick,
                compact(dt),
                compact(w.previous),
                compact(w.total),
                repr(w.clock),
                fmt(r.point),
                fmt(r.velocity),
                len(r.crossings),
                csv(new),
                csv(play),
            )
            if ms == 125 or ms == 2000:
                rows.append(
                    row(
                        tick if ms == 125 else '一次 2 秒',
                        compact(w.total),
                        compact(r.point[1]),
                        compact(r.velocity[1]),
                        len(r.crossings),
                        len(new),
                        len(play),
                    )
                )
        require((n, sound) == (14, 5), 'contact counts in finite probe')
    for tag, vy, new, enabled in product(
        ('Coll_Ground', 'SnBounce'), (neighbor(0.5, -1), 0.5, neighbor(0.5, 1), -1), (0, 1), (0, 1)
    ):
        ask, play = sounds(new, tag, vy, enabled)
        record('pick-thumps', tag, compact(vy), new, enabled, int(new), int(ask), int(play))
    document(
        'ground',
        '同一輪就從 1 掉到 .7984375；撞地不等於停住',
        [
            [
                '## 哪一輪開始計',
                '',
                '沿[外層更新](step-frame.md)，`A16A70` 逐人後才到 `A16EEA`。B.v23 `480B30` 先依 [480FF0](ball-states.md) 排空整數列。若只排了一個 2，`480BDF → 480730` 清 B+1280，備份狀態、寫 2，並抄兩個三軸。`480BFD` 移出後還有 **同一次呼叫** 的 `480D07`。若後面還排 1，要看排空以後的狀態，不能先算一輪 2。',
                '',
                '* `480D29` 存 `T=float(B+1280 + dt)`；`480D44` 另存 `double(B+1312 + dt)`。`4806A0` 會清後者，`480730` 沒有這個清零。`pick-ground` 以兩者都從零開始。',
                '* `480D5F…DC5` 依呼叫棧重建 `5CE950(B+1072, B+1144, float(T−dt), T)`，ECX 是 [W](pick-space.md)。反編譯 L163865–163870 那個像是交給系統 v17 的參數列不能直接照抄。**不是**拿每輪 B+1212 和 B+1132 再飛 dt。',
                '* `481070` 抄 W+40 的結果。`480DFD` 經 B.v48 寫 B+1212。只有 B+1347 非零，`480E3A` 才用 v58 寫 **+1176**；不是切換時 v53 的 +1132。七處交接見 `pick-vectors`。',
                '* `5CE950` 只有兩處 E8。另一個 `48166B` 是 `51042F` 那條 `TipIn` 查詢，取加上預看量的時間與減 .045 的時間，不是球更新又跑一次。`pick-ball-calls` 也列 `480730` 的其他直呼。',
            ],
            [
                '## 碰點、記錄、音效是三個數',
                '',
                '用 [Y=1、Vy=−1](pick-flight.md)；每輪 125 ms，先假定無人取球。末欄只數 `55F230(3,0)`。',
                *rows,
                '',
                '1. `5CEFC8` 比 **前界 < T−餘秒+根**，相等不加。比較之後 `5CEFFA` 才把秒數寫回 float；`5CF026` 存回彈前的速度絕對值。`pick-nodes` 保留比較值，`storedAt` 空表示本輪過濾掉。多個接觸可同輪新增。',
                '2. `483B00 → 483C30 → 483CF0 → 483D10` 在節點 +8 放秒數、+12 起字串、+24 放強度。`481070` 複製時 `483A00` 也從節點 +8 再交 `483B00`。`480F3E` 比 `Coll_Ground`，`480F5A` 要強度 **> .5**，才有 `480F8C`。`pick-thumps` 的異名只測比較，並非另一種實際產生的節點。',
                '3. 音效物件 +560 非零才沿 +484 查鍵 3，呼 `AIL_quick_play`。對照 [步伐與拍球](step-bounce.md)及 `step-samples.tsv`：這個鍵同樣是 `sound/bounce_01.wav`。`91BE55` 也能呼同一組引數，所以即使知道聲音檔也不能反推是 `SnBounce` 還是碰地，更不能反推換鍵。',
            ],
        ],
        check,
    )
