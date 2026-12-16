"""16 at AnimEnd, 18 at 1016: the consumers of +1748 and their independent record gates."""

from itertools import product
from typing import NamedTuple

from board_return import check_stats
from board_touch import timing
from client import instructions, publish, require, row, table
from creation_ui import witnesses
from lobby_ui import sends
from opening_control import award
from passing_probe import hx
from play_modes import FS, LAYERS, PRACTICE, size, stage
from retry_award import deliver
from retry_claim import MATCHES

TABLES = {
    'board-account': 'layer group value local kind F count case air B1339 B1340 B1347 B1348 role flag6A24 flag6A6C vSlot callVA op bytes wordOffset counter writeVA clear1347 try7029 try1244',
    'retry-end': 'round key local list no clip first tip end C1748 awardVA B1340 K E v87 try7028 counter ifEnabled',
}


class Readings(NamedTuple):
    air: int | None = 0  # None: no B+1304
    f1339: int = 0
    f1340: int = 1
    f1347: int = 0
    f1348: int = 0
    role: int = 1
    flag6a24: int = 1
    flag6a6c: int = 1


class Result(NamedTuple):
    slot: int | None
    pc: int | None
    op: int | None
    length: int | None
    word: int | None
    counter: int | None
    write: int | None
    clear: int
    primary: int
    peer: int


def account(group, value, b, *, local=True, kind=1, f=0, layer='Game', count=True):
    """Input at 50F9F0 or 512230. No conclusion about who was awarded the ball."""
    require(group in (16, 18) and layer in LAYERS, 'board record path')
    pc = slot = op = width = word = counter = store = None
    other = award(f, b.flag6a6c and value, b.f1347, local, kind)
    if value:
        gate = bool(local and b.air == 0 and (f == 0 or (f & 0x24 or f == 128) and kind == 1))
        if group == 16 and gate and not b.f1339:
            if b.f1340:
                slot, pc = 87, 0x50FBCB if f else 0x50FB81
            elif b.flag6a24 and b.role == 3:
                slot, pc = 91, 0x50FC94 if f else 0x50FC4A
        if group == 18 and gate and not (b.f1347 or b.f1348):
            slot, pc = 87, 0x512532 if f else 0x5124E8
        if slot == 87 and f == 0 and count:
            counter, store = 585, 0x50FB5B if group == 16 else 0x5124C2
    elif count and local and (group == 16 or not b.f1348):
        counter, store = 586, 0x50FDA7 if group == 16 else 0x512883
    if slot:
        if layer == 'GamePractice':
            word = PRACTICE[slot]
        width = size(layer, slot, f)
        if width is not None:
            op = 7028 if slot == 87 else 7032
    if group == 18 and layer == 'Game':
        old = check_stats(value, local, b.air, b.f1347, b.f1348, f, kind, b.flag6a6c)
        require((old.v87, old.try7028, old.clear) == (slot == 87, op == 7028, other[0]), '1016 agreement')
    return Result(slot, pc, op, width, word, counter, store, other[0], other[2], other[3])


def verify(c):
    sends(c, {0xA2C234: (7028, 0), 0xA2C334: (7029, 0), 0xA2C7A4: (7032, 0)})
    instructions(
        c,
        {
            0x5DED0A: 'mov al, byte ptr [eax + 8]',
            0x4F4987: 'mov byte ptr [edx + 0x53c], 1',
            0x49DC4D: 'mov ecx, dword ptr [eax + 0x6d4]',
            0x49DC53: 'mov dword ptr [ebp - 0x38], ecx',
            0x49DC8D: 'lea ecx, [ebp - 0x4c]',
            0x52F5D4: 'call 0x50f9f0',
            0x52FB75: 'cmp dword ptr [eax + 0x6d4], 0',
            0x52FBA1: 'mov byte ptr [ecx + 0x53b], 0',
            0x52FBED: 'mov byte ptr [eax + 0x543], 0',
            0x52FC0D: 'movzx eax, byte ptr [edx + 0x53c]',
            0x52FCCA: 'call 0x5ded00',
            0x52FD45: 'mov eax, dword ptr [edx + 0x16c]',
            0x52FD8F: 'mov eax, dword ptr [edx + 0x16c]',
            0x52FDD1: 'call 0x4d6650',
            0x50FA07: 'fstp dword ptr [eax + 0x71c]',
            0x50FA15: 'fstp dword ptr [ecx + 0x738]',
            0x50FA43: 'cmp dword ptr [ecx + 0x6d4], 0',
            0x50FA4A: 'je 0x50fd48',
            0x50FA5C: 'cmp dword ptr [eax + 0x518], 0',
            0x50FA63: 'je 0x50fca9',
            0x50FA73: 'call 0x5813c0',
            0x50FA7D: 'je 0x50fc96',
            0x50FA95: 'call 0x5ded00',
            0x50FA9F: 'jne 0x50fc96',
            0x50FAB1: 'movzx edx, byte ptr [ecx + 0x53b]',
            0x50FABA: 'jne 0x50fc96',
            0x50FAFA: 'movzx ecx, byte ptr [eax + 0x53c]',
            0x50FB03: 'je 0x50fc05',
            0x50FB0C: 'cmp dword ptr [edx + 0xc], 0',
            0x50FB10: 'jne 0x50fb85',
            0x50FB12: 'cmp dword ptr [0x11b6aec], 0',
            0x50FB19: 'je 0x50fb61',
            0x50FB26: 'mov ecx, dword ptr [eax + 0xe20]',
            0x50FB33: 'je 0x50fb61',
            0x50FB40: 'mov eax, dword ptr [edx + 4]',
            0x50FB4A: 'je 0x50fb61',
            0x50FB55: 'add dl, 1',
            0x50FB5B: 'mov byte ptr [eax + 0x249], dl',
            0x50FB7B: 'mov eax, dword ptr [edx + 0x15c]',
            0x50FB81: 'call eax',
            0x50FB8B: 'and edx, 0x24',
            0x50FB93: 'cmp dword ptr [eax + 0xc], 0x80',
            0x50FBA2: 'cmp dword ptr [ecx + 0x568], 1',
            0x50FBC5: 'mov eax, dword ptr [edx + 0x15c]',
            0x50FBCB: 'call eax',
            0x50FC05: 'cmp dword ptr [0x11b6a24], 0',
            0x50FC18: 'cmp dword ptr [eax + 0x5a4], 3',
            0x50FC24: 'cmp dword ptr [ecx + 0xc], 0',
            0x50FC44: 'mov eax, dword ptr [edx + 0x16c]',
            0x50FC4A: 'call eax',
            0x50FC54: 'and edx, 0x24',
            0x50FC5C: 'cmp dword ptr [eax + 0xc], 0x80',
            0x50FC6B: 'cmp dword ptr [ecx + 0x568], 1',
            0x50FC8E: 'mov eax, dword ptr [edx + 0x16c]',
            0x50FC94: 'call eax',
            0x50FCA9: 'cmp dword ptr [0x11b6a6c], 0',
            0x50FCC2: 'movzx edx, byte ptr [ecx + 0x543]',
            0x50FCFE: 'call 0xa2c280',
            0x50FD2E: 'call 0xa15380',
            0x50FD3F: 'mov byte ptr [eax + 0x543], 0',
            0x50FD48: 'cmp dword ptr [0x11b6aec], 0',
            0x50FD5C: 'mov edx, dword ptr [ecx + 0xe20]',
            0x50FD69: 'je 0x50fdad',
            0x50FD75: 'call 0x5813c0',
            0x50FD7F: 'je 0x50fdad',
            0x50FD8C: 'mov eax, dword ptr [edx + 4]',
            0x50FD96: 'je 0x50fdad',
            0x50FDA1: 'add dl, 1',
            0x50FDA7: 'mov byte ptr [eax + 0x24a], dl',
            0x51233B: 'cmp dword ptr [ebp + 0x10], 0',
            0x51233F: 'je 0x5127f7',
            0x5123C3: 'cmp dword ptr [ecx + 0x518], 0',
            0x5123DA: 'call 0x5813c0',
            0x5123FC: 'call 0x5ded00',
            0x512418: 'movzx eax, byte ptr [edx + 0x543]',
            0x512421: 'jne 0x512567',
            0x512433: 'movzx eax, byte ptr [edx + 0x544]',
            0x51243C: 'jne 0x512567',
            0x512473: 'cmp dword ptr [edx + 0xc], 0',
            0x512477: 'jne 0x5124ec',
            0x512479: 'cmp dword ptr [0x11b6aec], 0',
            0x512480: 'je 0x5124c8',
            0x51248D: 'mov ecx, dword ptr [eax + 0xe20]',
            0x51249A: 'je 0x5124c8',
            0x5124A7: 'mov eax, dword ptr [edx + 4]',
            0x5124B1: 'je 0x5124c8',
            0x5124BC: 'add dl, 1',
            0x5124C2: 'mov byte ptr [eax + 0x249], dl',
            0x5124E2: 'mov eax, dword ptr [edx + 0x15c]',
            0x5124E8: 'call eax',
            0x5124F2: 'and edx, 0x24',
            0x5124FA: 'cmp dword ptr [eax + 0xc], 0x80',
            0x512509: 'cmp dword ptr [ecx + 0x568], 1',
            0x51252C: 'mov eax, dword ptr [edx + 0x15c]',
            0x512532: 'call eax',
            0x5125BC: 'call 0xa2c280',
            0x5125EC: 'call 0xa15380',
            0x5126A9: 'mov dword ptr [edx + 0x6d4], eax',
            0x5127F7: 'cmp dword ptr [0x11b6aec], 0',
            0x512815: 'mov edx, dword ptr [ecx + 0xe20]',
            0x512828: 'je 0x512889',
            0x512834: 'call 0x5813c0',
            0x51283E: 'je 0x512889',
            0x512851: 'mov eax, dword ptr [edx + 4]',
            0x512863: 'movzx eax, byte ptr [edx + 0x544]',
            0x51286C: 'jne 0x512889',
            0x512872: 'je 0x512889',
            0x51287D: 'add dl, 1',
            0x512883: 'mov byte ptr [eax + 0x24a], dl',
            0x51288F: 'mov dword ptr [ecx + 0x6d4], 0',
        },
    )
    witnesses(
        c,
        {
            225494: '1820) = 0.0;',
            225495: '1848) = 0.0;',
            225497: '1748) != 0',
            225499: '1304) == 0',
            225502: '1347) != 0',
            225514: 'unknown_libname_164',
            225515: '1339) != 0',
            225522: '1340) == 0',
            225524: 'dword_11B6A24 != 0',
            225525: '1444) == 3',
            225529: '+ 364))',
            225548: 'sub_549960() + 3616',
            225552: 'v9 + 585',
            225554: '+ 348))',
            225561: 'v8 + 586',
            226706: 'if ( a4 != 0 )',
            226715: '1304) == 0',
            226718: '1347) != 0',
            226719: '1348) != 0',
            226744: '1748) = a4;',
            226784: 'v23 + 585',
            226786: '+ 348))',
            226789: 'dword_11B6AEC != 0',
            226792: '1348) == 0',
            226793: 'v20 + 586',
            226795: '1748) = 0;',
            239948: '1500) == 16',
            239951: '1339) = 0;',
            239955: '1347) = 0;',
            239976: '+ 364))',
        },
    )


EXAMPLES = {
    '基準': Readings(),
    '缺解': Readings(air=None),
    'air': Readings(air=1),
    '有1339': Readings(f1339=1),
    '無1340': Readings(f1340=0),
    '無1340對方': Readings(f1340=0, role=3),
    '關6A24': Readings(f1340=0, role=3, flag6a24=0),
    '有1347': Readings(f1347=1),
    '關6A6C': Readings(f1347=1, flag6a6c=0),
    '有1348': Readings(f1348=1),
}


def examples(record):
    rows = table('組', '讀值', '例', 'v', '呼叫', '主線', '額外 7029/1244', '加 T+')
    for layer, group, value, local, kind, f, count, (name, b) in product(
        LAYERS, (16, 18), range(2), range(2), range(2), FS, range(2), EXAMPLES.items()
    ):
        z = account(group, value, b, layer=layer, local=local, kind=kind, f=f, count=count)
        record(
            'board-account',
            layer,
            group,
            value,
            local,
            kind,
            f,
            count,
            name,
            *b,
            z.slot,
            hx(z.pc),
            z.op,
            z.length,
            z.word,
            z.counter,
            hx(z.write),
            z.clear,
            z.primary,
            z.peer,
        )
        if layer == 'Game' and not f and count and local and kind and (value or name in ('基準', '有1348')):
            rows.append(
                row(
                    group,
                    value,
                    name,
                    z.slot or '—',
                    hx(z.pc) or '—',
                    z.op or '—',
                    f'{z.primary}/{z.peer}',
                    z.counter or '—',
                )
            )
    return rows


def follow(flights, claims, clips, record):
    setup = stage(0, 2, 0, 0, True, True)
    rows = table('試驗', '鍵', '組 16 的號', '首推', 'TipIn', '授球處', '片尾', '+1748', 'v87', '若計次 T+')
    for m in MATCHES:
        group = flights[m.case]
        for y in claims[m.label]:
            tag = m.tag(y.key)
            n = y.attempt.message.no
            clip = clips[16, n, tag][-1]
            tip, end = timing(clip)
            for local in (0, 1):
                v = deliver(y, group[m.step].ball, clip, local=local)
                value = v.change.value
                require(
                    v.tip == v.start + tip - 1 and not v.change.clear, 'same receipt and clip as retry-return'
                )
                tail = v.start + end - 1
                z = account(16, value, Readings(), local=local, count=setup.count)
                other = account(16, value, Readings(), local=local, count=True)
                record(
                    'retry-end',
                    m.label,
                    y.key,
                    local,
                    tag,
                    n,
                    clip.key,
                    v.start,
                    v.tip,
                    tail,
                    value,
                    hx(v.action.award),
                    1,
                    2,
                    int(setup.after),
                    hx(z.pc),
                    int(z.op == 7028),
                    z.counter,
                    other.counter,
                )
                if local and m.label in ('七獨取', '七未清', '二先', '七先', '女失'):
                    rows.append(
                        row(
                            m.label,
                            y.key,
                            n,
                            v.start,
                            v.tip,
                            hx(v.action.award) or '—',
                            tail,
                            value,
                            hx(z.pc) or '—',
                            other.counter,
                        )
                    )
    return rows


def report(c, flights, claims, clips, record, check):
    verify(c)
    publish(
        'board-records.md',
        [
            '# 1011 授球和 7028 並不在同一步',
            '',
            '[跨版判讀](../legacy.md) · [舊欄位](legacy-layout.md) · [三張虛表](play-modes.md) · [通知](board-touch.md) · [回 1016](board-return.md) · [工具](../../tools/audit/board_records.py)',
            '',
            '## 第 16 步以後',
            '',
            '沿用 [23 組 1011 試算](retry-claim.md) 的每一筆回覆，重取實播檔。`retry-end` 另給：從 [1011 套用](retry-award.md) 到片尾不換段，每推 .125 秒、有過渡，值不變，仍有非 air 解，B+1339/1347 零，+1340 保持 1。F=0、K=2、Game、kind=1；下表各看本人。',
            *follow(flights, claims, clips, record),
            '',
            '* 套用時 `50F6AF`／`50F7AE` 寫 +1748，`49DC4D` 讀到 J+20。非零在 `TipIn` 清 +1339、+1347 等，`52FDD1` 授球，**這裡沒有 v87**。`AnimEnd → 50F9F0` 的 `50FA07/15` 清 +1820 和 +1848，`50FA43` 再看 **C+1748**。',
            '* 上表首推算第 1 推；片尾為延伸試算，不是先前球路已推到該步。這裡另給 6AEC 開；K=2，v1 仍清 E。最後一欄是**另給**計次開時會加的 T 位移，不是前面一局已加。回 0 也有 `TipIn` 時刻，沒授球。',
            '',
            '## 兩個入口，兩種非零條件',
            '',
            '`board-account` 取到達時的輸入，**每列獨立**。組 16 在片尾讀 C+1748；組 18 則在 `512230` 套 `1016` 時讀第四值，v87 比 `5126A9` 寫 +1748 更早。以下基準：本人、kind=1、F=0、Game、計次開，舊解在且非 air，角色 1，B+1340、6A24、6A6C 開，+1339/1347/1348 零。',
            *examples(record),
            '',
            '* 兩者要問 v87，皆須值非零、`5813C0` 過、B+1304 在、`5DED00` 讀該解 +8 為零。16 還要 +1339 零且 +1340 非零；18 則查 **+1347 和 +1348 都零**。F=0 走 `50FB81`／`5124E8`；否則要 kind=1 且（F&24h 非零或 F=128）才 `50FBCB`／`512532`。再由[層別](play-modes.md)決定是否真到 `7028`。',
            '* 16 若 +1340 零，另須 6A24、角色 3 和同一模式門才問 v91 (`7032`)。`關6A24` 以「無1340對方」為底。不要把片尾和 `TipIn` 的 `52FD4B/95` 加在一起，這些讀值可能已變，特別是授球改角色。`有1347` 是另給片尾再讀到 1，不是把 TipIn 清旗省掉。',
            '* 非零另可走 [7029／1244](opening-control.md)。`關6A6C` 以「有1347」為底。`A2C280` 是直接呼叫，不是 v87；兩者在 **16 的給定讀值**下可共存。',
            '* 6AEC、E、T 都有才改表。F=0 時可以先加 T+585（`50FB5B`／`5124C2`），再問 v87；值 0 不走 v87，本機則另加 T+586，18 還要求 +1348 零。這兩格在[彙總](play-totals.md)是標記 3、列 0、欄 2/3，都不參與十四格。',
        ],
        check,
    )
