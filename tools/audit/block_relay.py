"""Trace fields to Q and the stack using the PE readers. No network or serialization."""

from itertools import product

import court_queue as cq
import peer
from block_probe import APPLY, HOST, document
from block_vector import proposal
from board_relay import NEGATIVE, vectors
from client import instructions, require, row, table
from creation_ui import witnesses
from jumper_origin import GOAL, reflect
from opening_probe import direct, slot
from passing_probe import hx, indexed
from passing_relay import calls, host_fields, signed
from pick_host import TEAMS
from pick_pop import presence
from step_relay import first
from step_spatial import fmt

TABLES = {
    'block-links': 'target caller callVA',
    'block-who': 'actor M104 M136 C1384 first',
    'block-field': 'short field type source argument gameVA hostReadVA localIn localOut hostWriteVA readerVA storeLine Q stack loadVA',
    'block-shift': 'key reply K L840 phase foundAtPop shiftVA write L356 mirror appendVA visit applyVA remove',
    'block-quant': 'candidate second short no C1212 C1612 C1624 Q12 Q36 Q48 byte Q64',
}
TX, RX = 0xA1D400, 0xA1D820
# Q offsets in field order and corresponding 1-based stack arguments of L.v29, excluding this.
SOURCES = {
    0: (1, '首鍵'),
    8: (2, '次鍵'),
    80: (3, '組'),
    84: (4, '號'),
    88: (5, '第五值'),
    160: (16, '第六欄'),
    164: (17, '背後旗'),
    12: (6, 'X'),
    20: (8, 'Z'),
    36: (9, 'C1612'),
    40: (10, 'C1616'),
    44: (11, 'C1620'),
    48: (12, 'C1624'),
    52: (13, 'C1628'),
    56: (14, 'C1632'),
    64: (15, '有號尾'),
}


def fields(c, short):
    layout, via, put = cq.layout(c, 0xA25300, RX)
    consume, stack = cq.consume(c, 0xA179A0, cq.ACTIONS[1008])
    require((via, put, consume) == (0xA260FF, 0xA26154, 0xA18914), '1008 Game')
    require(set(stack) == (set(SOURCES) | {16}) - {0}, 'stack')
    kinds = 'b' * 7 + ('w' if short else 'f') * 8 + 'b'
    sites = []
    for fn, tags in ((TX, peer.WRITE), (HOST, peer.READ), (HOST, peer.WRITE), (RX, peer.READ)):
        a = calls(c, fn, short, tags)
        require(''.join(tags[t] for _, t in a) == kinds, '1008 kinds')
        sites.append([hx(pc) for pc, _ in a])
    tx = cq.writes(cq.mode_lines(c, TX, short))
    before, after = host_fields(cq.mode_lines(c, HOST, short))
    rx = list(cq.outputs(cq.mode_lines(c, RX, short)))
    for i, (offset, kind, t, b, a, r) in enumerate(
        zip(SOURCES, kinds, tx, before, after, rx[:-1], strict=True), 1
    ):
        arg, label = SOURCES[offset]
        require(
            t[:2] == (kind, f'a{arg + 1}')
            and b.kind == kind == r[0]
            and b.name == a.name
            and layout[r[1]] + r[2] * 4 == offset,
            '1008 source',
        )
        f, g, h, j = (s[i - 1] for s in sites)
        n, _, p = stack.get(offset, (None, None, None))
        yield i, kind, label, arg, f, g, b.name, a.name, h, j, r[4], offset, n, hx(p)
    k, arg, j, _, line = rx[-1]
    require(k == 'zero' and layout[arg] + 4 * j == 16, 'restore y')
    yield None, k, '補零Y', *('',) * 7, line, 16, stack[16][0], hx(stack[16][2])


def shift(key, reply, *, held=False, k=2, before=NEGATIVE):
    """Only the reference-point write, assuming that key is found when read."""
    site = 0xA2613A if reply in (3, 8) else None
    write = bool(site and not held and k)
    return site, write, reflect(GOAL, TEAMS[key]) if write else before


def quantize(shot, short):
    origin, p = vectors(shot.start, shot.position, short)
    _, v = vectors(shot.start, shot.velocity, short)
    return shot._replace(start=origin, position=p, velocity=v)


def verify(c, record):
    slot(c, 'Game', 29, TX)
    direct(
        c,
        'block-links',
        {
            HOST: (0xA4C182,),
            RX: (0x97A8C6, 0x98A90F, 0xA260FF),
            APPLY: (0x52E17E, 0x98E517, 0xA18914, 0xA5FA8F),
        },
        record,
    )
    require(indexed(c, 0xA19D04, 18, 0xA19D94) == 0xA187BA, 'pop 19')
    instructions(
        c,
        {
            0xA1D435: 'push 0x3f0',
            0xA1D47D: 'call 0x57b2b0',
            0xA1D48E: 'movzx eax, byte ptr [edx + 0x88]',
            0xA1D497: 'je 0xa1d4ab',
            0xA1D49F: 'mov edx, dword ptr [ecx + 0x28]',
            0xA1D4A2: 'cmp dword ptr [edx + 0x568], 0',
            0xA1D4A9: 'je 0xa1d4d6',
            0xA1D4CE: 'call 0x5807d0',
            0xA1D4D3: 'mov dword ptr [ebp + 8], eax',
            0xA1D4D6: 'cmp dword ptr [0x11b6a68], 0',
            0x5807DA: 'mov eax, dword ptr [eax + 0x68]',
            0xA1D4F0: 'call 0x9a7f70',
            0xA1D509: 'call 0x9a7f70',
            0xA1D522: 'call 0x9a7f70',
            0xA1D53B: 'call 0x9a7f70',
            0xA1D554: 'call 0x9a7f70',
            0xA1D56D: 'call 0x9a7f70',
            0xA1D586: 'call 0x9a7f70',
            0xA1D59F: 'call 0x9a7f70',
            0xA1D6BE: 'call 0xc6f8c0',
            0xA1D7D3: 'call 0xc6f8c0',
            0xA1D7D8: 'push 1',
            0xA1D7E7: 'call 0xa1a8d0',
            0xA50932: 'call 0xa424b0',
            0xA50A3D: 'call 0xa424b0',
            0xA1D82F: 'cmp dword ptr [0x11b6a68], 0',
            0xA1D912: 'call 0xa424b0',
            0xA1D9CC: 'call 0xa424b0',
            0xA1DAAB: 'movzx eax, byte ptr [ebp - 8]',
            0xA1DAB4: 'movzx edx, byte ptr [ebp - 7]',
            0xA1DABD: 'movzx ecx, byte ptr [ebp - 1]',
            0xA1DAC6: 'movsx eax, byte ptr [ebp - 5]',
            0xA1DACA: 'mov ecx, dword ptr [ebp + 0x2c]',
            0xA1DACD: 'mov dword ptr [ecx], eax',
            0xA1DACF: 'movzx edx, byte ptr [ebp - 4]',
            0xA1DADB: 'mov dl, byte ptr [ebp - 6]',
            0xA1DADE: 'mov byte ptr [ecx], dl',
            0xA1DAE3: 'fldz',
            0xA1DAE5: 'fstp dword ptr [eax + 4]',
            0xA1DAE8: 'movzx ecx, byte ptr [ebp - 2]',
            0xA1DAF1: 'movzx eax, byte ptr [ebp - 3]',
        },
    )
    instructions(
        c,
        {
            0xA260FF: 'call 0xa1d820',
            0xA2610A: 'cmp dword ptr [edx + 0x458], 3',
            0xA26111: 'je 0xa26122',
            0xA26119: 'cmp dword ptr [eax + 0x458], 8',
            0xA26120: 'jne 0xa2613f',
            0xA26122: 'push 0x3f0',
            0xA2612D: 'mov edx, dword ptr [ecx + 0x400]',
            0xA2613A: 'call 0xa17310',
            0xA26145: 'add eax, 0x400',
            0xA26151: 'add ecx, 0x1c',
            0xA26154: 'call 0x549600',
            0xA17344: 'movzx eax, byte ptr [edx + 0x348]',
            0xA17373: 'mov edx, dword ptr [ecx + 0x1298]',
            0xA173E9: 'call 0x57b2b0',
            0xA1741D: 'add ecx, 0x710',
            0xA1743D: 'mov ecx, dword ptr [eax + 0x504]',
            0xA17480: 'call 0x554450',
            0xA1748C: 'call 0x554450',
            0xA17494: 'add ecx, 0x164',
            0xA17B05: 'cmp dword ptr [ecx + 0x80], 2',
            0xA17B14: 'cmp dword ptr [edx + 0x80], 4',
            0xA17B1D: 'jmp 0xa19ceb',
            0xA17CE6: 'cmp dword ptr [eax + 0x2c], 0',
            0xA17D05: 'add ecx, 0x1c',
            0xA17D08: 'call 0x5494f0',
            0xA17D31: 'call 0x57b2b0',
            0xA17D3C: 'cmp dword ptr [ebp - 0x2050], 0',
            0xA17D43: 'jne 0xa17da6',
            0xA17D95: 'call 0x549550',
            0xA17DC4: 'mov edx, dword ptr [eax + 0x50]',
            0xA17DD3: 'sub eax, 1',
            0xA17DDC: 'cmp dword ptr [ebp - 0x2590], 0x36',
            0xA17DEF: 'movzx edx, byte ptr [ecx + 0xa19d94]',
            0xA17DF6: 'jmp dword ptr [edx*4 + 0xa19d04]',
            0xA1886A: 'mov ecx, dword ptr [eax + 0xa4]',
            0xA18877: 'mov eax, dword ptr [edx + 0xa0]',
            0xA18884: 'mov edx, dword ptr [ecx + 0x40]',
            0xA1888E: 'add eax, 0x30',
            0xA188AC: 'add ecx, 0x24',
            0xA188CA: 'add edx, 0xc',
            0xA188E8: 'mov ecx, dword ptr [eax + 0x58]',
            0xA188F2: 'movzx eax, byte ptr [edx + 0x54]',
            0xA188FD: 'mov edx, dword ptr [ecx + 0x50]',
            0xA18907: 'mov ecx, dword ptr [eax + 8]',
            0xA18911: 'mov ecx, dword ptr [edx + 0x28]',
            0xA18914: 'call 0x50cec0',
            0xA18919: 'jmp 0xa19cd1',
            0xA19CD7: 'add ecx, 0x1c',
            0xA19CDA: 'call 0x549550',
        },
    )
    witnesses(
        c,
        {
            821417: 'CPacketComposer::possible_ctor_or_dtor_0(v31, 1008);',
            821420: 'v29 = sub_57B2B0((_DWORD *)v30, a2);',
            821421: ' 136) == 0 || *(_DWORD *)(*(_DWORD *)(v29 + 40) + 1384) != 0 )',
            821424: ':details::UMSFreeVirtualProcessorRoot::GetExecutingProxy(v18);',
            821428: 'v26 = sub_9A7F70(a7);',
            821429: 'v23 = sub_9A7F70(a9);',
            821470: 'sub_C6F8C0((int)v31, a16);',
            821471: 'sub_A1A8D0(this, v31, 1);',
            821528: 'sub_C6F320(a1, &v25);',
            821568: '*a10 = v25;',
            821571: 'a7[1] = 0.0;',
            821572: '*a11 = v28;',
            821574: '*a12 = v27;',
            818714: 'if ( *(_BYTE *)(this + 840) == 0 )',
            818716: '**)(this + 884) + 92))(*(_DWORD *)(this + 884)) + 4760) != 0 )',
            818720: 'v11 = sub_57B2B0(v14, a2);',
            818736: '*(float *)(this + 356) = v16;',
            819118: 'if ( *(_DWORD *)(a1 + 128) != 2 && *(_DWORD *)(a1 + 128) != 4 )',
            1106146: '*a2 = *((_BYTE *)this + (*(this + 4097))++ + 4);',
            1106385: 'e_828((char *)this)[*(unsigned __int16 *)(this + 16388)] = a2;',
        },
    )


def report(c, shooters, clips20, pool, targets, keys, record, check):
    verify(c, record)
    for actor, m, kind in product((7, 8), range(2), range(3)):
        record('block-who', actor, 7, m, kind, first(False, m, kind, actor, 7))
    layout = table('序', '型', '來源', 'L.v29 參', 'Host 讀／寫', 'Q+', '交參／讀處')
    for short in range(2):
        for line in fields(c, short):
            record('block-field', short, *line)
            i, tag, src, arg, _, a, _, _, b, _, _, offset, n, pc = line
            if not short:
                layout.append(
                    row(
                        i or '—',
                        tag,
                        src,
                        arg or '—',
                        f'{a}／{b}' if a else '—',
                        offset,
                        f'{n}／{pc}' if n else '—',
                    )
                )
    for key, reply, k, held, phase, found in product((2, 7), range(9), (0, 2), range(2), (1, 2, 4), range(2)):
        pc, write, goal = shift(key, reply, held=held, k=k)
        visit, remove = presence('Game', phase, 0, found)
        record(
            'block-shift',
            key,
            reply,
            k,
            held,
            phase,
            found,
            hx(pc),
            int(write),
            fmt(goal),
            int(goal[0] < 0),
            'A26154',
            int(visit),
            hx(0xA18914 if visit and found else None),
            int(remove),
        )
    rows = table('候選', '身高', '號', '6A68', 'Q+12', 'Q+36', 'Q+48')
    for n, b, short in product((8, 9, 10, 13, 18, 19), range(2), range(2)):
        if n == 18 and not b:
            continue
        shot = proposal(shooters, clips20, pool, targets, keys, n, second=b)[0]
        q = quantize(shot, short)
        cols = tuple(map(fmt, q[3:]))
        record(
            'block-quant',
            n,
            b if n != 18 else None,
            short,
            shot.code,
            *map(fmt, shot[3:]),
            *cols,
            255,
            signed(255),
        )
        if n in (8, 18):
            rows.append(row(n, b if n != 18 else '略', shot.code, short, *cols))
    document(
        'relay',
        '1008：先查首鍵，只有回 3 或 8 才先問換側',
        [
            [
                '`A1D400` Game.v29。若 M+136 非零且按傳入鍵找到的角色 +1384=0，沿用它；其餘以 `5807D0` 的 M+104 覆首鍵。**次鍵不跟著換**。`block-who` 只給已找到者。下表以 6A68 關列，交參從 1 算、均略 this。',
                '',
                '## 八個座標數，三組三軸',
                '',
                '先七個 b，再八個 f（開則 w），最後一個 b。欄寬合計 40／24 B，不含其他層。末欄 FF 在 `A1DAC6` **有號**擴為 −1。第六、七欄排在 Q+160、164，最後才交給 `50CEC0`。第 7 參（Y）沒交，`A1DAE5` 補零。`block-field` 列兩路及 [Host](block-host.md) 兩端的同名暫存；同名不保證沒改值。',
                *layout,
            ],
            [
                '## 短數會留下差',
                '',
                '短數 `9A7F70` 八次。Host 走到回送時 `A50932` 起的八次 `A424B0` 在八個 w 已經寫完**之後**。Game 讀入才以解回的值存 Q。以[兩向量](block-vector.md)算例、另令額外餘數 1、68A8 關。',
                *rows,
            ],
            [
                '## 取出前就能先改框',
                '',
                '`A260FF` 讀完看第五值。僅 3/8 在 `A2613A` 進 `A17310(首鍵,1008)`；**4 在 Host 也能過節點，但這裡不叫**。L+840=0、K 非零且找到人，先寫首鍵的 C+1808 到 L+356。依[前例](board-relay.md)，2 寫正、7 寫負，已負側的 7 寫了仍負。沒寫 B+1284。',
                '',
                '`A26154` 才排入 L+28；[取出](pick-pop.md)另看 L+128（2/4 留列），按當下名單查 Q+0；找不到也移除。找到後依 Q+80 的 **19** 選 `A187BA`，不是再看 1008。`block-links` 分出 Game 的 `A18914` 與別處直呼。',
            ],
        ],
        check,
    )
