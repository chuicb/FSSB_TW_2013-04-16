"""Looping slot 0, not the non-looping pass path. The event key is not the audio-map index."""

from itertools import product
from typing import NamedTuple

from client import instructions, require, row, single, table
from creation_ui import csv, witnesses
from opening_probe import compact, string
from passing_notices import advance, window
from passing_probe import hx, ins, slots
from passing_timing import LISTS
from step_probe import document, reals
from step_rate import playback
from step_render import D

TABLES = {
    'step-samples': 'key path Cline pushVA loadVA storeVA selected format Hz channels bits bytes',
    'step-loop': 'group no list P52 T56 speed previous dt transition firstBounce endGate wrap nextBounce',
    'step-cycle': 'group no list P52 T56 previous dt tick pass old positiveDt probe notices nextLeft next',
    'step-replay': 'oldLoop sameAddress incomingLoop speed action progress slope24',
}


class Loop(NamedTuple):
    old: float
    positive: float
    probe: float
    notices: tuple[str, ...]
    left: float
    next: float


def action(old_loop, same, new_loop):
    return '續' if new_loop and old_loop and same else '重設'


def cycle(w, old, dt, events, silent=False):
    """One update with no callback writes. Repeat only on a wrap with positive residual time."""
    for _ in range(32):
        t = advance(w, old, dt, events, silent)
        wrapped = t.probe >= 1
        noted = t.notices
        if t.end and old >= w.threshold and not silent:
            noted = noted[:-1]
        left = single((t.probe - 1) * t.positive_dt / (t.probe - old)) if wrapped else 0.0
        old = 0.0 if wrapped else t.probe
        yield Loop(t.old, t.positive_dt, t.probe, noted, left, old)
        if left <= 0:
            return
        dt = left
    raise ValueError('loop sample exceeded bound')


def verify(c):
    slots(c, D, {23: 0x919710, 25: 0x91B7D0, 26: 0xB40A80})
    instructions(
        c,
        {
            0x9198AE: 'call 0xb8ff30',
            0xB8FF6C: 'call 0xb46ae0',
            0xB46D05: 'call 0xb4b730',
            0xB4B743: 'call 0xb40ec0',
            0xB40AD7: 'fld dword ptr [ebp + 0x20]',
            0xB40ADA: 'fstp dword ptr [eax + 0x40]',
            0xB40ADD: 'movzx ecx, byte ptr [ebp + 0x1c]',
            0xB40AE3: 'je 0xb40b14',
            0xB40AE8: 'movzx eax, byte ptr [edx + 0x10]',
            0xB40AEE: 'je 0xb40b14',
            0xB40AF5: 'cmp edx, dword ptr [ebp + 0x10]',
            0xB40AF8: 'jne 0xb40b14',
            0xB40AFD: 'fild dword ptr [eax + 8]',
            0xB40B03: 'fdivr dword ptr [ecx + 8]',
            0xB40B06: 'fmul dword ptr [ebp + 0x14]',
            0xB40B0C: 'fstp dword ptr [edx + 0x18]',
            0xB40B0F: 'jmp 0xb40eac',
            0xB40C05: 'movzx eax, byte ptr [edx + 0x25]',
            0xB40C23: 'mov byte ptr [ecx + 0x1c], dl',
            0xB40C29: 'mov cl, byte ptr [ebp + 0x1c]',
            0xB40C2C: 'mov byte ptr [eax + 0x10], cl',
            0xB4132B: 'add eax, 4',
            0xB4132F: 'mov ecx, dword ptr [0x11ed7b0]',
            0xB41344: 'mov edx, dword ptr [eax + 0x64]',
            0xB41347: 'call edx',
            0xB4134E: 'fld dword ptr [eax + 0x38]',
            0xB41354: 'fld dword ptr [ecx + 0xc]',
            0xB4135E: 'jne 0xb4136a',
            0xB4136D: 'movzx eax, byte ptr [edx + 0x10]',
            0xB41373: 'je 0xb4140d',
            0xB4137E: 'fstp dword ptr [ecx + 0x40]',
            0xB41387: 'fcomp qword ptr [0x111e330]',
            0xB41392: 'jp 0xb4139b',
            0xB41396: 'fstp dword ptr [ebp - 0x18]',
            0xB413A1: 'fsub qword ptr [0x111e330]',
            0xB413A7: 'fmul dword ptr [ebp - 0x18]',
            0xB413B0: 'fsub dword ptr [ebp - 0x20]',
            0xB413B3: 'fdivp st(1)',
            0xB413B5: 'fstp dword ptr [ebp - 0x18]',
            0xB413BD: 'fstp dword ptr [edx + 0x38]',
            0xB413C0: 'fld dword ptr [ebp - 0x20]',
            0xB413C6: 'fld dword ptr [eax + 0xc]',
            0xB413C9: 'fcompp',
            0xB413D0: 'jne 0xb4140b',
            0xB413D5: 'movzx edx, byte ptr [ecx + 0x25]',
            0xB413DB: 'jne 0xb4140b',
            0xB413EC: 'push 0x11ed788',
            0xB41406: 'mov eax, dword ptr [edx + 0x64]',
            0xB41409: 'call eax',
        },
    )
    instructions(
        c,
        {
            0x91B818: 'movzx ecx, byte ptr [eax + 0x1b60]',
            0x91B823: 'jmp 0x91e230',
            0x91B82D: 'cmp edx, dword ptr [0x11ed7b0]',
            0x91B83B: 'je 0x91e230',
            0x91B84D: 'mov ecx, dword ptr [ebp + 0xc]',
            0x91B850: 'mov edx, dword ptr [ecx]',
            0x91BDF9: 'push 0x10a9e44',
            0x91BE04: 'call 0xb323e0',
            0x91BE1A: 'cmp edx, dword ptr [ecx]',
            0x91BE2E: 'je 0x91be5f',
            0x91BE30: 'push 0',
            0x91BE32: 'push 3',
            0x91BE4E: 'mov eax, dword ptr [edx + 0x18]',
            0x91BE51: 'call eax',
            0x91BE55: 'call 0x55f230',
            0x55F23C: 'movzx ecx, byte ptr [eax + 0x230]',
            0x55F245: 'je 0x55f289',
            0x55F247: 'cmp dword ptr [ebp + 0xc], 0',
            0x55F24B: 'je 0x55f26c',
            0x55F26C: 'push 1',
            0x55F275: 'add ecx, 0x1e4',
            0x55F27B: 'call 0x562340',
            0x55F283: 'call dword ptr [0x106d97c]',
        },
    )
    reals(c, {0xB41387: 1, 0xB413A1: 1})
    require(string(c, 0x91BDF9) == 'SnBounce', 'D event')
    witnesses(
        c,
        {
            994478: 'B46AE0',
            959463: 'B4B730',
            961447: 'B40EC0',
            956809: 'a7',
            956811: '300',
            957081: '16',
            957086: '1.0',
            957093: '37',
            699247: '7008',
            699399: 'SnBounce',
            699405: '3, 0',
            263330: '562340',
            263331: 'AIL_quick_play',
        },
    )


def samples(c, sc, record):
    rows = []
    for i in range(5):
        key = 3 + i
        line = 261689 + i * 3
        push = 0x55B6EC + i * 49
        path = string(c, push).replace('\\', '/')
        expected = f'sound/bounce_{i + 1:02}.wav'
        require(path == expected, 'sound path')
        witnesses(c, {line - 1: f'= {key};', line: path[6:], line + 1: '562290'})
        _, op, arg = ins(c, push, -1)
        require(op == 'mov' and arg == f'dword ptr [ebp - {0x3E4 + i * 4:#x}], {key}', 'sound key')
        instructions(
            c,
            {
                push + 5: 'call dword ptr [0x106d9a0]',
                push + 26: 'add ecx, 0x1e4',
                push + 32: 'call 0x562290',
                push + 37: 'mov dword ptr [eax], esi',
            },
        )
        a = sc.audio_files[path]
        require((a.container, a.hz, a.channels, a.bits) == ('PCM', 44100, 1, 8 if i else 16), 'sample format')
        record(
            'step-samples',
            key,
            path,
            line,
            hx(push),
            hx(push + 5),
            hx(push + 37),
            int(i == 0),
            a.container,
            a.hz,
            a.channels,
            a.bits,
            a.data_bytes,
        )
        rows.append(row(key, path, line, hx(push), a.bits, a.data_bytes))
    return rows


def loops(step_clips, record):
    rows = []
    for (g, n), tag, p, boost, prior, dt in product(
        ((1, 14), (2, 16), (2, 21)), LISTS, (30, 50), (0, 1), (0, 1), (0.0625, 0.125)
    ):
        clip = step_clips[g, n, tag]
        speed = playback(1, 2, p, boost)[3]
        w = window(clip.frames, clip.rate, speed, 0.1, prior, True)
        old = w.start
        end = wrap = None
        bounce = []
        for i in range(1, 65):
            for j, r in enumerate(cycle(w, old, dt, clip.events), 1):
                if 'AnimEnd' in r.notices and end is None:
                    end = i
                if r.probe >= 1 and wrap is None:
                    wrap = i
                if 'SnBounce' in r.notices:
                    bounce.append(i)
                old = r.next
                record(
                    'step-cycle',
                    g,
                    n,
                    tag,
                    p,
                    boost,
                    prior,
                    dt,
                    i,
                    j,
                    compact(r.old),
                    compact(r.positive),
                    compact(r.probe),
                    csv(r.notices),
                    compact(r.left),
                    compact(r.next),
                )
            if len(bounce) >= 2:
                break
        require(len(bounce) == 2 and bounce[0] <= end <= wrap <= bounce[1], 'loop probe order')
        record(
            'step-loop',
            g,
            n,
            tag,
            p,
            boost,
            compact(speed),
            prior,
            dt,
            compact(w.transition),
            bounce[0],
            end,
            wrap,
            bounce[1],
        )
        if tag == 'M' and p == 50 and not boost:
            rows.append(row(f'{g}:{n}', prior, dt, bounce[0], end, wrap, bounce[1]))
    return rows


def report(c, sc, step_clips, record, check):
    verify(c)
    for was, same, new, speed in product((0, 1), (0, 1), (0, 1), (1, 1.25)):
        code = action(was, same, new)
        record(
            'step-replay',
            was,
            same,
            new,
            speed,
            code,
            compact(0.25 if code == '續' else -1 / 21),
            compact(30 / 21 * speed),
        )
    rows = loops(step_clips, record)
    audio = samples(c, sc, record)
    document(
        'bounce',
        '運球的兩個界線：AnimEnd 可以比循環歸零早',
        [
            [
                '## 同號兩筆 J 會從頭再播嗎？',
                '',
                '在 [D.v23 的消費支](step-render.md)，`9198AE → B8FF30 → B46AE0 → B4B730 → B40EC0` **先**更新舊段，後取 J。別把新列算在剛用過的 dt。`B40680` 命中後走 D.v26 `B40A80`；[1、2 組的普通包裝](step-clips.md)循環參數為 1。',
                '',
                '若原槽的循環旗 A+16 非零、傳入循環非零，且段指標**相同**，`B40B0C` 只重算這支的正段斜率 `rate / A8 × 倍率`，`B40B0F` 跳尾，沒有重寫 A+56。前面仍會寫 A+64 偏移。兩次呼叫不保證從頭兩遍。`step-replay` 以舊進度 .25、同樣長度 21、rate 30、有前段、可過渡 .1 作對照。',
                '',
                '以下都是新掛槽 0、非靜音、偏移零且無其他寫入，沿用[過渡與檔序](passing-notices.md)的假設，**不**沿用不循環的片尾處理。`AnimEnd` 的門是 `1−1/f`，舊值必須還小於門；進度到 **1** 才回零，剩餘 dt 依 `B4139B…BD` 回圈。`step-cycle` 每列一個子步，`step-loop` 取第一次過門、回零與前兩次拍球。',
                '',
                f'下表 M、角色 1、K=2、P52=50、T56=0，[倍率](step-rate.md) {compact(playback(1, 2, 50, False)[3])}。掛入時刻另起算；previous=1 假設可保留 .1 過渡。這些是分開代入的槽參數，不宣稱每種動作都可用同一組按鍵觸發。',
                *table('組:號', 'previous', 'dt', '首拍', '片尾門', '回零', '再拍'),
                *rows,
            ],
            [
                '## SnBounce 是走音效的事件',
                '',
                '`B41347` 交 D.v25。`91B7D0` 這支要求 D+7008=0 且事件類等於 `11ED7B0` 的值；`91BDF9` 比對 `SnBounce`，`91BE55` 交 `55F230(3,0)`。若音效物件 +560 開，按 +484 的鍵取 handle，再 `AIL_quick_play(handle,1)`。回查 `5597A0` 的連續載入：',
                *table('鍵', '散檔', 'C 行', '路徑 VA', 'bits', '資料 B'),
                *audio,
                '',
                '五檔皆為 44100 Hz 單聲道 PCM。這一處選鍵 **3**，不是第 3 個 bounce 檔。能連到音效並不證明聽得見，亦不能用此通知替代碰撞、換球權或位移。',
            ],
        ],
        check,
    )
