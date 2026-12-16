"""Local evidence for action 1021. Join the four existing endpoints; no packets are constructed."""

from itertools import product
from typing import NamedTuple

import court_queue as cq
import peer
from client import instructions, require, row, single, table
from creation_ui import witnesses
from opening_probe import compact, slot
from passing_filter import enqueue
from passing_probe import hx
from passing_queue import gate
from passing_ranges import neighbor
from passing_relay import calls, host_fields
from step_probe import document, reals

TABLES = {
    'step-throttle': 'sample step no actor dt elapsed before enabled practice ask1021 after last',
    'step-key-source': 'practice M136 C1384 arg local first',
    'step-1021': 'short field type name txArg gameLine gameVA practiceLine practiceVA hostRead hostReadVA hostWrite hostWriteVA rxArg delta rxLine rxVA storeLine Qoff width',
    'step-layers': 'layer v41 v3 v63 readVA testVA insertVA v14',
    'step-local': 'layer flag687C I6744 test581290 bypass insert',
    'step-host': 'fourth nodeFound setNode4 setH128 set65C0',
}
EVENT = cq.Action((4,), 41, 0x49B8CC, 0x4DCCC0)
OFFSETS = (0, 8, 80, 84, 12, 20, 24, 32, 72, 16, 28)
NAMES = ('首鍵', '另一鍵', '組', '號', 'C.x', 'C.z', 'O.x', 'O.z', '角欄', 'C.y', 'O.y')


class Recent(NamedTuple):
    no: int = 0
    seconds: float = 0.0


def advance(r, dt, enabled=True):
    return Recent(r.no, single(r.seconds + single(dt))) if enabled else r


def attempt(r, no, enabled=True, practice=False):
    """At the layer call. The state belongs to L, and not to either character."""
    if practice or not enabled or no not in (25, 30):
        return True, r
    if r.no == no and r.seconds <= single(0.1):
        return False, r
    return True, Recent(no)


def first(practice, manager, kind, actor, local):
    return actor if practice or (manager and kind == 0) else local


def host(no, node):
    if no in (5, 6, 7, 10, 20):
        return (0 if node else None), 0, 2
    return None, None, None


def verify(c):
    for name, entry in zip(cq.LAYERS, (0xA15760, 0x979240, 0x986C80), strict=True):
        slot(c, name, 3, entry)
    instructions(
        c,
        {
            0x49B82B: 'fld dword ptr [ecx + 0x5ac]',
            0x49B83A: 'add edx, 0x598',
            0x49B85B: 'add eax, 0x4bc',
            0x49B87B: 'movzx edx, byte ptr [ecx + 0x5e5]',
            0x49B889: 'mov ecx, dword ptr [eax + 0x5dc]',
            0x49B896: 'mov eax, dword ptr [edx + 0x590]',
            0x49B8A3: 'mov edx, dword ptr [ecx + 0x4e8]',
            0x49B8A9: 'mov eax, dword ptr [edx]',
            0x49B8C6: 'mov eax, dword ptr [edx + 0xa4]',
            0x49B8CC: 'call eax',
            0xA0A83E: 'fldz',
            0xA0A840: 'fstp dword ptr [ecx + 0x4ec]',
            0xA0A84C: 'mov byte ptr [edx + 0x4f0], 0',
            0xA15795: 'cmp dword ptr [0x11b6a8c], 0',
            0xA157A4: 'fld dword ptr [eax + 0x4ec]',
            0xA157AA: 'fadd dword ptr [ebp + 8]',
            0xA157B3: 'fstp dword ptr [ecx + 0x4ec]',
            0x979275: 'cmp dword ptr [0x11b6a8c], 0',
            0x979284: 'fld dword ptr [eax + 0x4ec]',
            0x97928A: 'fadd dword ptr [ebp + 8]',
            0x979293: 'fstp dword ptr [ecx + 0x4ec]',
            0x986CB5: 'cmp dword ptr [0x11b6a8c], 0',
            0x986CC4: 'fld dword ptr [eax + 0x4ec]',
            0x986CCA: 'fadd dword ptr [ebp + 8]',
            0x986CD3: 'fstp dword ptr [ecx + 0x4ec]',
            0xA20795: 'cmp dword ptr [0x11b6a8c], 0',
            0xA2079C: 'je 0xa2082f',
            0xA207A9: 'movzx eax, byte ptr [ebp + 0x14]',
            0xA207AD: 'cmp eax, 0x19',
            0xA207B0: 'je 0xa207bb',
            0xA207B6: 'cmp ecx, 0x1e',
            0xA207B9: 'jne 0xa2081f',
            0xA207C1: 'movzx eax, byte ptr [edx + 0x4f0]',
            0xA207CC: 'cmp eax, ecx',
            0xA207CE: 'je 0xa207ef',
            0xA207D9: 'mov byte ptr [edx + 0x4f0], al',
            0xA207E7: 'fstp dword ptr [ecx + 0x4ec]',
            0xA207F5: 'fld dword ptr [edx + 0x4ec]',
            0xA20803: 'test ah, 0x41',
            0xA20806: 'jne 0xa20818',
            0xA20810: 'fstp dword ptr [eax + 0x4ec]',
            0xA20818: 'mov byte ptr [ebp - 0x4025], 0',
            0xA20828: 'jne 0xa2082f',
            0xA2082A: 'jmp 0xa20ac8',
            0xA2082F: 'push 0x3fd',
            0xA20875: 'call 0x57b2b0',
            0xA20886: 'movzx eax, byte ptr [edx + 0x88]',
            0xA2088F: 'je 0xa208a3',
            0xA20897: 'mov edx, dword ptr [ecx + 0x28]',
            0xA2089A: 'cmp dword ptr [edx + 0x568], 0',
            0xA208A1: 'je 0xa208ce',
            0xA208C6: 'call 0x5807d0',
            0x5807DA: 'mov eax, dword ptr [eax + 0x68]',
            0xA208CB: 'mov dword ptr [ebp + 8], eax',
            0xA208CE: 'movzx ecx, byte ptr [ebp + 8]',
            0xA208DE: 'movzx edx, byte ptr [ebp + 0xc]',
            0xA208EE: 'movzx eax, byte ptr [ebp + 0x10]',
            0xA208FE: 'movzx ecx, byte ptr [ebp + 0x14]',
            0xA2090E: 'cmp dword ptr [0x11b696c], 0',
            0xA20AB1: 'call 0xa1a8d0',
            0x992C45: 'push 0x3fd',
            0x992C9C: 'cmp dword ptr [0x11b696c], 0',
            0x992E3F: 'call 0xa1a8d0',
        },
    )
    instructions(
        c,
        {
            0xA55733: 'lea eax, [ebp - 0x4032]',
            0xA5576C: 'cmp dword ptr [0x11b696c], 0',
            0xA558DE: 'movzx eax, byte ptr [ebp - 0x4031]',
            0xA558E5: 'cmp eax, 5',
            0xA558E8: 'je 0xa5591e',
            0xA558F1: 'cmp ecx, 6',
            0xA558FD: 'cmp edx, 7',
            0xA55909: 'cmp eax, 0xa',
            0xA55915: 'cmp ecx, 0x14',
            0xA55918: 'jne 0xa559b7',
            0xA5591E: 'movzx edx, byte ptr [ebp - 0x4032]',
            0xA5592F: 'call 0xa5b4a0',
            0xA55949: 'cmp dword ptr [ebp - 0x4064], 0',
            0xA5595E: 'cmp edx, dword ptr [ecx + 0x20]',
            0xA55961: 'jb 0xa5596f',
            0xA55987: 'cmp dword ptr [ebp - 0x4060], 0',
            0xA5598E: 'je 0xa5599d',
            0xA55996: 'mov dword ptr [ecx + 4], 0',
            0xA559A3: 'mov dword ptr [edx + 0x80], 0',
            0xA559AD: 'mov dword ptr [0x11b65c0], 2',
            0xA559B7: 'movzx eax, byte ptr [ebp - 0x4032]',
            0xA559ED: 'movzx eax, byte ptr [ebp - 0x4031]',
            0xA55A00: 'cmp dword ptr [0x11b696c], 0',
            0xA55BEE: 'call 0xa57890',
            0xA20B2F: 'cmp dword ptr [0x11b696c], 0',
            0xA20C46: 'movzx eax, byte ptr [ebp - 3]',
            0xA20C4D: 'mov dword ptr [ecx], eax',
            0xA20C4F: 'movzx edx, byte ptr [ebp - 4]',
            0xA20C56: 'mov dword ptr [eax], edx',
            0xA20C58: 'movzx ecx, byte ptr [ebp - 1]',
            0xA20C5F: 'mov dword ptr [edx], ecx',
            0xA20C67: 'mov byte ptr [eax], cl',
            0xA20C6C: 'fldz',
            0xA20C6E: 'fstp dword ptr [edx + 4]',
            0xA20C74: 'fldz',
            0xA20C76: 'fstp dword ptr [eax + 4]',
            0xA26B63: 'fstp dword ptr [edx + 0x410]',
            0xA26B71: 'fstp dword ptr [eax + 0x41c]',
            0x97B29F: 'fstp dword ptr [eax + 0x410]',
            0x97B2AD: 'fstp dword ptr [ecx + 0x41c]',
            0x98B3D9: 'fstp dword ptr [eax + 0x410]',
            0x98B3E7: 'fstp dword ptr [ecx + 0x41c]',
        },
    )
    reals(c, {0xA207FB: single(0.1)})
    witnesses(
        c,
        {
            174512: '164',
            174515: '356',
            174524: '363',
            754162: '1021',
            822857: '25',
            822861: '0.1',
            822875: '1021',
            822879: '1384',
            822965: 'a6[1]',
            822966: 'a7[1]',
            825420: '581290',
            744682: '581290',
            751141: '581290',
        },
    )


def fields(c, offsets, on, record):
    tx, practice, host_fn, rx = 0xA20760, 0x992C10, 0xA556D0, 0xA20AF0
    paths = [cq.mode_lines(c, f, on, '696C') for f in (tx, practice, host_fn, rx)]
    g, p = [list(cq.writes(lines)) for lines in paths[:2]]
    reads, writes = host_fields(paths[2])
    receiver = list(cq.outputs(paths[3], zeros=2))
    require(len(receiver) == 11 and len(g) == len(p) == len(reads) == len(writes) == 9, '1021 arity')
    loads = []
    pattern = 'bbbb' + ('w' if on else 'f') * 5
    for fn, group in (
        (tx, peer.WRITE),
        (practice, peer.WRITE),
        (host_fn, peer.READ),
        (host_fn, peer.WRITE),
        (rx, peer.READ),
    ):
        sites = calls(c, fn, on, group)
        require(''.join(group[dest] for _, dest in sites) == pattern, hx(fn))
        loads.append([hx(pc) for pc, _ in sites])
    rows = []
    for j, (q, name, (kind, arg, delta, rl, store)) in enumerate(zip(OFFSETS, NAMES, receiver, strict=True)):
        require(q == offsets[arg] + 4 * delta, f'field {j}')
        if j < 9:
            k, a, gl = g[j]
            require(
                k == kind == p[j][0] == pattern[j] == reads[j].kind
                and a == p[j][1]
                and int(a[1:]) == (2, 3, 4, 5, 6, 8, 9, 11, 12)[j],
                name,
            )
            sites = [pcs[j] for pcs in loads]
            actual = (a, gl, sites[0], p[j][2], sites[1], reads[j].line, sites[2], writes[j].line, sites[3])
            load = sites[4]
        else:
            require(kind == 'zero' and delta == 1 and not rl, name)
            actual = ('',) * 9
            load = ''
        record('step-1021', on, j + 1, kind, name, *actual, arg, delta, rl, load, store, q, 1 if q == 84 else 4)
        rows.append(row(j + 1 if j < 9 else '—', name, actual[0] or '—', arg, delta, q, store))
    return rows


def sequences(record):
    rows = []
    for name, enabled, practice in (('Game', True, False), ('關', False, False), ('練習', True, True)):
        recent = Recent()
        for i, (n, actor, dt) in enumerate(
            (
                (25, 7, 0),
                (25, 2, 0.1),
                (25, 7, 0.001),
                (30, 7, 0),
                (10, 7, 0.05),
                (30, 7, 0.05),
                (30, 7, 0.001),
                (25, 2, 0),
            ),
            1,
        ):
            r = advance(recent, dt, enabled)
            ok, recent = attempt(r, n, enabled, practice)
            record(
                'step-throttle',
                name,
                i,
                n,
                actor,
                dt,
                compact(r.seconds),
                r.no,
                int(enabled),
                int(practice),
                int(ok),
                compact(recent.seconds),
                recent.no,
            )
            if name == 'Game':
                rows.append(row(i, n, actor, dt, compact(r.seconds), r.no, int(ok), compact(recent.seconds)))
    for no, dt in product((25, 30), (neighbor(0.1, -1), single(0.1), neighbor(0.1, 1))):
        ok, r = attempt(Recent(no, dt), no)
        record('step-throttle', '相鄰', 1, no, 7, '', compact(dt), no, 1, 0, int(ok), compact(r.seconds), r.no)
    return rows


def report(c, rx, tx, record, check):
    verify(c)
    w, p, r, h, shape, layouts = cq.endpoints(c, 1021, EVENT, rx, tx)
    require((w, p, r, h) == (0xA20760, 0x992C10, 0xA20AF0, 0xA556D0), '1021 endpoints')
    layers = []
    for name, (offsets, read, push) in zip(cq.LAYERS, layouts, strict=True):
        selector = c.fn_at(read)
        test = gate(c, selector, read, push)
        vt = c.vt['CLogicLayer_' + name]
        pcs = [c.u32(vt + 4 * i) for i in (41, 3)] + [selector, read, test, push, c.u32(vt + 56)]
        record('step-layers', name, *map(hx, pcs))
        layers.append(row(name, *(hx(pc) for pc in pcs)))
        for args in product(range(2), repeat=3):
            record('step-local', name, *args, *map(int, enqueue(name, *args)))
    for args in product(range(2), range(2), range(3)):
        record('step-key-source', *args, 7, 2, first(*args, 7, 2))
    for n, node in product(range(1, 47), range(2)):
        record('step-host', n, node, *host(n, node))
    fields(c, layouts[0][0], 1, record)
    rows = fields(c, layouts[0][0], 0, record)
    document(
        'relay',
        'L.v41：同號 25 換人，為何這次沒到 1021？',
        [
            [
                '## 比的是上一次 25 或 30，不是每人的最後一筆',
                '',
                '[跑碰](step-contact.md)直接交的 25、30 與 [49B6F0](step-result.md) 可能交的組 4 都能進 L.v41。`A0A840/4C` 將 L+1260、+1264 清零。`11B6A8C` 開才在 v3 加 dt。',
                '',
                '`A20760` 旗開且這次號為 25 或 30 時，和 L+1264 同號且秒數 **≤ float(.1)** 早退；異號或超過才清秒、保留新號。**不比任一球員鍵**。其餘號不改這兩格。旗關直進建立支；`992C10` 另路也沒這道門。下表是函式輸入，兩人交替只用來驗證共用欄，不主張兩人一定能在同一個客戶端觸發。',
                *table('次', '號', '人', 'Δ', '入秒', '舊號', '走到建立', '出秒'),
                *sequences(record),
            ],
            [
                '## 另一個共用值是首鍵',
                '',
                '以 [49B8CC](step-rate.md) 為例，先給 P 起首鍵。Game、GamePlayGround 查人成功後，管理物件 +136 非零且該角色 +1384=0 才沿用；其餘經 `5807D0` 改拿管理物件 +104。Practice 直接取給定鍵。不是換 C+1424 所存的另一鍵。',
                f'對讀 [1021](peer.md) 的 `{shape}`。4 個 byte，5 個數值，欄值合計 24 或 14 B，不含封裝。Host `A556D0` 同序讀寫；短值先經 `A424B0` 又交 `9A7F70`。兩組 Y 都不在這 9 欄，`A20AF0` 補零，三個 v63 還會再清一次。Q 指層內 168 B 紀錄。',
                *table('欄', '意義', '寫方', '讀方', '元素', 'Q+', '寫回 L（長）'),
                *rows,
                '',
                'Host 以第 4 欄判 5、6、7、10、20，按首鍵查到節點才清節點 +4，未命中也清 H+128、置 `11B65C0=2`。這是[傳球](passing-relay.md)也讀寫的全域值，不是球 B+1272。',
            ],
            [
                '## 有讀不等於已處置',
                '',
                *table('層', 'v41', 'v3', 'v63', '讀', '581290', '排', 'v14'),
                *layers,
                '',
                '這三個讀點沿用[本機判斷](passing-filter.md)：非本機才排，Game 另有 v94 旁路。即使排入，仍要看 [v14 的二次分派](step-receive.md)。此表只核對靜態欄位與呼叫點，不代表實際送達。',
            ],
        ],
        check,
    )
