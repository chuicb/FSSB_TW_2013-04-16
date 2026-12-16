"""A56980's gate, the previous 1021 and the separate tail of Host.v3. No delivery or update scheduling."""

from itertools import product
from typing import NamedTuple

from client import instructions, require, row, single, table
from creation_ui import witnesses
from opening_probe import compact, slot
from passing_probe import hx, ins
from passing_ranges import neighbor
from pick_probe import document
from step_probe import reals
from step_relay import host as collision

TABLES = {
    'pick-latch-writes': 'owner offset fn Cline storeVA value fromHostID',
    'pick-host': 'phase K H128 H1712 key old new last reply stageAfter locked H188 clock H204 call6619 flag65C0 setNode clear184',
    'pick-latch': 'example tick before96 before128 event delta after96 after128 fourth after188',
    'pick-expire': 'locked current dt sum after96 after128',
    'pick-host-order': 'example order key input before128 before188 output after128 after188 clockWrite',
}
STORES = (
    (128, 838343, 0xA45046),
    (96, 838453, 0xA4532C),
    (128, 838461, 0xA4537D),
    (128, 839646, 0xA482AC),
    (96, 840520, 0xA4A7CB),
    (128, 840521, 0xA4A7D4),
    (128, 841705, 0xA4D71E),
    (128, 842300, 0xA4F12C),
    (128, 842319, 0xA4F24A),
    (128, 842624, 0xA500E0),
    (128, 842776, 0xA5059A),
    (128, 842798, 0xA50687),
    (128, 842813, 0xA50708),
    (128, 843015, 0xA5107F),
    (128, 843024, 0xA510DA),
    (128, 843320, 0xA51E74),
    (128, 843449, 0xA52595),
    (128, 844679, 0xA559A3),
    (128, 844810, 0xA55F8C),
    (128, 845077, 0xA56BEF),
    (128, 845090, 0xA56CD0),
    (128, 845738, 0xA586A0),
    (96, 845769, 0xA58733),
    (128, 845777, 0xA58784),
)
TEAMS = {1: 0, 2: 0, 3: 0, 6: 1, 7: 1, 8: 1}


class Gate(NamedTuple):
    locked: int = 0
    key: int = 7
    elapsed: float = 0.0
    phase: int = 1


class Reply(NamedTuple):
    fourth: int
    gate: Gate
    clock: int | None = None
    flag: int | None = None
    special: bool = False
    node: bool = False


def resolve(g, key, last, *, k=2, teams=TEAMS, selected=None):
    """At the Host branch. teams maps lookup keys to node+8; missing entries denote a failed lookup."""
    require(k in (0, 1, 2) and 0 <= last <= 255, 'Host sample')
    if g.locked or not last:
        return Reply(0, g)
    if last != 1:
        return Reply(last, g, flag=1)
    if g.phase == 5:
        if k and key != selected:
            return Reply(0, g, flag=2)
        if k != 2:
            return Reply(0, g, flag=1)
        return Reply(1, g._replace(phase=6), flag=1, special=True)
    old = teams.get(g.key, -1)
    new = teams.get(key, -1)
    clock = None if -1 in (old, new) or old == new else 24 if k == 2 else 20
    return Reply(1, g._replace(locked=1, key=key), clock, 1, node=key in teams)


def tick(g, dt):
    """Only the +96/+128 slice, not the Host phase routine or shot clock."""
    if not g.locked:
        return g
    t = single(g.elapsed + single(dt))
    return g._replace(locked=0, elapsed=0.0) if t > 1 else g._replace(elapsed=t)


def drop(g, no=10):
    change = collision(no, True)[1]
    return g._replace(locked=change) if change is not None else g


def verify(c, rx, record):
    slot(c, 'Host', 1, 0xA452F0)
    slot(c, 'Host', 3, 0xA48EB0)
    instructions(
        c,
        {
            0xA4C286: 'call 0xa556d0',
            0xA558E5: 'cmp eax, 5',
            0xA558F1: 'cmp ecx, 6',
            0xA558FD: 'cmp edx, 7',
            0xA55909: 'cmp eax, 0xa',
            0xA5590C: 'je 0xa5591e',
            0xA55915: 'cmp ecx, 0x14',
            0xA5592F: 'call 0xa5b4a0',
            0xA5598E: 'je 0xa5599d',
            0xA55996: 'mov dword ptr [ecx + 4], 0',
            0xA559A3: 'mov dword ptr [edx + 0x80], 0',
            0xA559AD: 'mov dword ptr [0x11b65c0], 2',
            0xA4532A: 'fldz',
            0xA4532C: 'fstp dword ptr [eax + 0x60]',
            0xA4537D: 'mov dword ptr [edx + 0x80], 0',
            0xA4A16A: 'cmp dword ptr [0x11b6084], 1',
            0xA4A180: 'call 0xa4a9b0',
            0xA4A185: 'jmp 0xa4a73b',
            0xA4A78F: 'cmp dword ptr [edx + 0x80], 0',
            0xA4A796: 'je 0xa4a7de',
            0xA4A79E: 'fld dword ptr [eax + 0x60]',
            0xA4A7A1: 'fadd dword ptr [ebp + 8]',
            0xA4A7AA: 'fstp dword ptr [ecx + 0x60]',
            0xA4A7B3: 'fld dword ptr [edx + 0x60]',
            0xA4A7B6: 'fcomp qword ptr [0x111e330]',
            0xA4A7BE: 'test ah, 0x41',
            0xA4A7C1: 'jne 0xa4a7de',
            0xA4A7C9: 'fldz',
            0xA4A7CB: 'fstp dword ptr [eax + 0x60]',
            0xA4A7D4: 'mov dword ptr [ecx + 0x80], 0',
            0xA4A7E4: 'cmp dword ptr [edx + 0x90], 0',
            0xA4A83F: 'cmp dword ptr [0x11b65c0], 2',
        },
    )
    instructions(
        c,
        {
            0xA56AF6: 'mov byte ptr [ecx + 0x6c], 0',
            0xA56B00: 'cmp dword ptr [edx + 0x80], 0',
            0xA56B07: 'je 0xa56b0f',
            0xA56B09: 'mov byte ptr [ebp - 0x11], 0',
            0xA56B0D: 'jmp 0xa56b21',
            0xA56B0F: 'movzx eax, byte ptr [ebp - 0x11]',
            0xA56B15: 'je 0xa56b21',
            0xA56B17: 'mov dword ptr [0x11b65c0], 1',
            0xA56B21: 'movzx ecx, byte ptr [ebp - 0x11]',
            0xA56B25: 'cmp ecx, 1',
            0xA56B28: 'jne 0xa56e7d',
            0xA56B34: 'mov dword ptr [edx + 0xb8], 0',
            0xA56B44: 'mov dword ptr [eax + 0x94], 0',
            0xA56B4E: 'cmp dword ptr [0x11b6084], 5',
            0xA56B55: 'jne 0xa56cb6',
            0xA56BB1: 'mov ecx, dword ptr [eax + 0x1298]',
            0xA56BBD: 'cmp dword ptr [ebp - 0x4090], 0',
            0xA56BC4: 'je 0xa56cad',
            0xA56BCA: 'movzx edx, byte ptr [ebp - 0x4026]',
            0xA56BD7: 'cmp dword ptr [eax + 0x6b0], edx',
            0xA56BDD: 'je 0xa56c02',
            0xA56BDF: 'mov dword ptr [0x11b65c0], 2',
            0xA56BEF: 'mov dword ptr [ecx + 0x80], 0',
            0xA56BF9: 'mov byte ptr [ebp - 0x11], 0',
            0xA56C33: 'cmp dword ptr [ebp - 0x4098], 2',
            0xA56C3A: 'jne 0xa56c6d',
            0xA56C42: 'fld dword ptr [0x107e41c]',
            0xA56C48: 'fstp dword ptr [edx + 0xcc]',
            0xA56C4E: 'mov dword ptr [0x11b6084], 6',
            0xA56C66: 'call 0xa46070',
            0xA56C9E: 'cmp dword ptr [ebp - 0x40a0], 1',
            0xA56CA5: 'jne 0xa56cab',
            0xA56CA7: 'mov byte ptr [ebp - 0x11], 0',
            0xA56CAD: 'mov byte ptr [ebp - 0x11], 0',
            0xA56CB1: 'jmp 0xa56e7d',
            0xA460A5: 'push 0x19db',
            0xA460C6: 'call 0xc6f800',
            0xA460DA: 'call 0xa57890',
        },
    )
    instructions(
        c,
        {
            0xA56CB6: 'mov dword ptr [ebp - 0x4050], 0xffffffff',
            0xA56CC0: 'mov dword ptr [ebp - 0x4058], 0xffffffff',
            0xA56CD0: 'mov dword ptr [eax + 0x80], 1',
            0xA56CE8: 'add ecx, 8',
            0xA56CEB: 'call 0xa5b4a0',
            0xA56D05: 'cmp dword ptr [ebp - 0x4054], 0',
            0xA56D0C: 'je 0xa56d1f',
            0xA56D1A: 'cmp ecx, dword ptr [eax + 0x20]',
            0xA56D1D: 'jb 0xa56d2b',
            0xA56D31: 'mov eax, dword ptr [edx + 0x10]',
            0xA56D43: 'cmp dword ptr [ebp - 0x404c], 0',
            0xA56D4A: 'je 0xa56d68',
            0xA56D52: 'mov dword ptr [eax + 4], 1',
            0xA56D5F: 'mov edx, dword ptr [ecx + 8]',
            0xA56D62: 'mov dword ptr [ebp - 0x4050], edx',
            0xA56D6E: 'mov ecx, dword ptr [eax + 0xbc]',
            0xA56D7A: 'movzx edx, byte ptr [ebp - 0x4026]',
            0xA56D87: 'mov dword ptr [eax + 0xbc], edx',
            0xA56D9A: 'add ecx, 8',
            0xA56D9D: 'call 0xa5b4a0',
            0xA56DB7: 'cmp dword ptr [ebp - 0x4054], 0',
            0xA56DCC: 'cmp ecx, dword ptr [eax + 0x20]',
            0xA56DCF: 'jb 0xa56ddd',
            0xA56DE3: 'mov eax, dword ptr [edx + 0x10]',
            0xA56DEC: 'mov edx, dword ptr [eax + ecx*4]',
            0xA56DF5: 'cmp dword ptr [ebp - 0x404c], 0',
            0xA56DFC: 'je 0xa56e0d',
            0xA56E04: 'mov ecx, dword ptr [eax + 8]',
            0xA56E07: 'mov dword ptr [ebp - 0x4058], ecx',
            0xA56E0D: 'cmp dword ptr [ebp - 0x4058], -1',
            0xA56E14: 'je 0xa56e7d',
            0xA56E16: 'cmp dword ptr [ebp - 0x4050], -1',
            0xA56E1D: 'je 0xa56e7d',
            0xA56E25: 'cmp edx, dword ptr [ebp - 0x4050]',
            0xA56E2B: 'je 0xa56e7d',
            0xA56E5E: 'cmp dword ptr [ebp - 0x40b0], 2',
            0xA56E65: 'jne 0xa56e73',
            0xA56E67: 'mov dword ptr [0x1188620], 0x18',
            0xA56E73: 'mov dword ptr [0x1188620], 0x14',
            0xA56E7D: 'cmp dword ptr [0x11b6a68], 0',
            0xA56FE3: 'call 0xa57890',
            0xA5B4A9: 'cmp dword ptr [ebp + 8], 0',
            0xA5B4B3: 'mov dword ptr [ebp - 4], 1',
            0xA5B4D2: 'cmp edx, dword ptr [ecx + 0x20]',
            0xA5B4D5: 'jae 0xa5b512',
            0xA5B4DD: 'cmp ecx, dword ptr [eax + 0xc]',
            0xA5B4E0: 'jae 0xa5b512',
            0xA5B4EB: 'cmp dword ptr [eax + ecx*4], 0',
            0xA5B4EF: 'je 0xa5b510',
            0xA5B4FD: 'cmp edx, dword ptr [ebp + 8]',
            0xA5B500: 'jne 0xa5b507',
        },
    )
    reals(c, {0xA4A7B6: 1, 0xA56C42: 3})
    witnesses(
        c,
        {
            840400: 'A4A9B0',
            840515: '128',
            840517: '96',
            840518: '> 1.0',
            840533: '132',
            841148: 'A556D0',
            844670: '== 10',
            844678: '+ 4)',
            844680: '= 2',
            845042: '108',
            845043: '128',
            845045: 'v21 = 0',
            845049: '= 1',
            845051: 'v21 == 1',
            845053: '184',
            845054: '148',
            845055: '11B6084',
            845060: '1712',
            845064: '204',
            845065: '= 6',
            845066: 'A46070',
            838863: '6619',
            845076: '= 2',
            845090: '= 1',
            845092: '40)',
            845098: '+ 4)',
            845099: '+ 8)',
            845102: '188',
            845109: '+ 8)',
            845110: 'v5 != v8',
            845113: '24',
            845115: '20',
            845139: 'A57890',
            847145: '== 0',
            847147: '= 1',
            847153: '== a2',
        },
    )
    ids = {f: n for n, layer, f, _ in rx if layer == 'Host'}
    for off, n, pc in STORES:
        v = int(pc == 0xA56CD0)
        f = c.fn_at(pc)
        require(c.line[f] <= n < c.stops[f], hx(pc))
        witnesses(c, {n: f'+ {off if n != 838343 else 32}) = {v}'})
        _, op, z = ins(c, pc)
        require(
            (
                op == 'mov' and z.endswith(f'+ 0x80], {v}')
                if off == 128
                else op == 'fstp' and z.endswith('+ 0x60]') and ins(c, pc, -1)[1] == 'fldz'
            ),
            hx(pc),
        )
        record('pick-latch-writes', 'H', off, hx(f), n, hx(pc), v, ids.get(f, ''))
    for f in (0xA56980, 0xA556D0):
        require(not any(' + 0x60]' in z for _, _, z in c.asm(f)), '+96 independent')


def trials(record):
    for phase, k, locked, key, old, new, last in product(
        (1, 5, 6), (0, 1, 2), range(2), (2, 6), (-1, 0, 1), (-1, 0, 1), (0, 1, 2)
    ):
        g = Gate(locked, phase=phase)
        r = resolve(g, key, last, k=k, teams={i: v for i, v in ((7, old), (key, new)) if v != -1}, selected=2)
        record(
            'pick-host',
            phase,
            k,
            locked,
            2,
            key,
            old,
            new,
            last,
            r.fourth,
            r.gate.phase,
            r.gate.locked,
            r.gate.key,
            r.clock,
            3 if r.special else '',
            int(r.special),
            r.flag,
            int(r.node),
            int(last == 1 and not locked),
        )
    for lock, t, dt in product(
        range(2), (0.0, 0.125, 0.5, 1.0), (0.0, 0.125, 0.5, neighbor(1, -1), 1.0, neighbor(1, 1))
    ):
        g = tick(Gate(lock, elapsed=t), dt)
        record(
            'pick-expire',
            lock,
            compact(t),
            compact(dt),
            compact(single(t + dt)) if lock else '',
            compact(g.elapsed),
            g.locked,
        )
    rows = table('例', '先後', '鍵', '入值', '入 +128', '入 +188', '出值', '出 +128', '出 +188', '重設秒')
    for name, locked, order in (
        ('2 先', 0, ((2, 1), (7, 1))),
        ('7 先', 0, ((7, 1), (2, 1))),
        ('首零', 0, ((2, 0), (7, 1))),
        ('未開', 1, ((2, 1), (7, 1))),
    ):
        g = Gate(locked)
        for i, (key, last) in enumerate(order, 1):
            r = resolve(g, key, last)
            line = (name, i, key, last, g.locked, g.key, r.fourth, r.gate.locked, r.gate.key)
            record('pick-host-order', *line, r.clock)
            rows.append(row(*line, r.clock or '—'))
            g = r.gate
    return rows


def timing(record):
    rows = table('舊秒', '步', '做什麼', '進 +96', '進 +128', '出 +96', '出 +128', '回值')
    for name, t in (('零', 0.0), ('已有', 0.75)):
        g = Gate(1, 7, t)
        for i, event in enumerate(('1021:10', '1013:2', *('加秒',) * 8, '1013:7', '加秒', '再試7'), 1):
            dt, reply = '', ''
            if i == 1:
                next_g = drop(g)
            elif event == '加秒':
                dt = 0.125
                next_g = tick(g, dt)
            else:
                r = resolve(g, 2 if i == 2 else 7, 1)
                reply = r.fourth
                next_g = r.gate
            record(
                'pick-latch',
                name,
                i,
                compact(g.elapsed),
                g.locked,
                event,
                dt,
                compact(next_g.elapsed),
                next_g.locked,
                reply,
                next_g.key,
            )
            if (t == 0 and i in (1, 2, 3, 10, 11, 12, 13)) or t and i <= 5:
                rows.append(
                    row(
                        name,
                        i,
                        event,
                        compact(g.elapsed),
                        g.locked,
                        compact(next_g.elapsed),
                        next_g.locked,
                        reply if reply != '' else '—',
                    )
                )
            g = next_g
    return rows


def report(c, rx, record, check):
    verify(c, rx, record)
    document(
        'host',
        'Host：先處理的 1 可以留下，下一個 1 可以被改成 0',
        [
            [
                '## 人近不近，和第四個值能否留下不同',
                '',
                '只看 `A4BE60 → A56980`。H 是 Host，不是 Game。`A56AF6` 清 H+108。`A56B00` 查 H+128：非零直接把第四欄 v21 改 0；為零且 v21 非零先寫 `11B65C0=1`。**v21 恰為 1** 才清 H+184、+148 再查 Host 階段 `11B6084`。尾端仍交 `A57890`，不等於[已回到 Game](pick-request.md)。',
                '',
                '非階段 5：`A56CD0` 寫 H+128=1，查新鍵、若有節點寫其 +4=1。再取舊 H+188、**不論新節點有無都寫入新鍵**，查舊鍵。`A5B4A0` 以 H+8 為首，從 1 找非空項；找不到記 −1 作比較。兩節點的 +8 都非 −1 且不同，才重設 `1188620`：K=2 給 24，其餘給 20。',
                '',
                '例：階段 1、K=2、H+188=7，兩鍵各有節點，+8 取 2→0、7→1。表中各對都**不穿插其他處理或計時**。只列可見寫點，沒有依 XZ、Y、角色高度或先後距離排序。',
                *trials(record),
                '',
                '階段 5 另路：K=2 且鍵等於 H+1712，H+204=3、階段→6、`A46070` 建 6619；K=0 或 1 清 v21，K 非零而鍵不符還寫 `11B65C0=2`、H+128=0。此路沒有非 5 那組換鍵、鎖和重設。`pick-host` 限 K=0/1/2，另列輸入 2 只檢驗比較，非此處提案。見[發球](restarts.md)。',
            ],
            [
                '## H+128 是鎖，H+96 是另存的秒',
                '',
                '上一輪 [1021](step-relay.md) 若確實進 `A556D0`，第四欄號為 5、6、7、10、20 時 `A559A3` 清 +128，寫 `11B65C0=2`；有首鍵節點才清節點 +4。**沒有在這裡或 `A56980` 一併清 H+96**。',
                '',
                'Host.v1 `A4532C/7D` 兩者置零。v3 在階段分支之後到 `A4A78F`，僅 +128 非零時，+96 加 dt 存回 float，**大於 1** 才兩者歸零。例從鎖開、+96=0 或 .75 給 1021:10，再給鍵 2 的 1013 第四值 1，每次經此時間段取 .125；沒加秒的列不計時。',
                *timing(record),
                '',
                '因此不是「每次改鍵保證鎖足一秒」。這裡只驗算函式片段，沒有推定 Host 與 Game 的相對輪次。`pick-latch-writes` 列所核對的 24 個設值點；其他訊息也可清鎖，非每筆必到。相鄰 +144/+152、+132/+92 是別的配對。',
            ],
        ],
        check,
    )
