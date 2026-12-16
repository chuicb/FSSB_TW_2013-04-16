"""829260: place by team ordinal, team slot, or list ordinal; then fill only the team field."""

from typing import NamedTuple

from client import instructions, require, row, table
from creation_ui import csv, witnesses
from room_members import Member, count
from room_probe import at, document
from ui_calls import literal

TABLES = {
    'room-slot-rules': 'mode layout4760 team slotOrOrdinal cell copyVA teamVA',
    'room-slot-members': 'sample listIndex name team slot chief status marked',
    'room-slots': 'sample mode layout4760 count4752 cell address name memberTeam memberSlot shownTeam fill unmarked0 unmarked1 slotIcon waitIcon sideIcon frameVA x y writeSlot',
    'room-frames': 'cell caseVA xVA yVA x y callVA',
    'room-poses': 'function key caseVA mode pushVA pose',
}


class Cell(NamedTuple):
    member: Member | None = None
    team: int = -1
    filled: bool = False


def cell_index(mode, layout, team, slot, left, right):
    """Return display index and the name-copy and team-store witnesses. Caller keeps the two counters."""
    if mode == 5:
        return left, 0x829619, 0x829633
    if team not in (0, 1):
        return None, None, None
    if mode == 0:
        return (left, 0x82967F, 0x829693) if team == 0 else (7 - right, 0x8296D2, 0x8296EB)
    local = slot if 0 <= slot <= 9 else 0
    if team == 0:
        return local, 0x82977E, 0x82979B
    if layout == 2:
        return 9 - local, 0x829826, 0x829848
    return 7 - local, 0x829874, 0x829896


def place(members, mode, layout, capacity):
    """In-range illustrations only, no claim about attainable combinations. No filtering on R[0]."""
    cells = [Cell() for _ in range(6 if mode == 5 else 10)]
    edge = 9 if mode != 0 and layout == 2 else 7
    require(0 <= capacity <= (10 if edge == 9 and mode != 5 else 6), 'example fill range')
    left = right = 0
    for r in members:
        k, _, _ = cell_index(mode, layout, r.team, r.slot, left, right)
        if k is None:
            continue
        require(0 <= k < len(cells), 'example cell outside the panel')
        cells[k] = Cell(r, r.team)
        if mode == 5 or (mode == 0 and r.team == 0):
            left += 1
        elif mode == 0:
            right += 1
    while left + right < capacity:
        if mode == 5 or left < right:
            k, team = left, 0
            left += 1
        else:
            k, team = edge - right, 1
            right += 1
        require(0 <= k < len(cells), 'example fill outside the panel')
        cells[k] = Cell(cells[k].member, team, True)
    return cells


def frame_args(cells, mode, layout, wide):
    """Inputs to B91380, not the adjusted positions on screen. wide is decoded from the PE."""
    passed = False
    for k, cell in enumerate(cells):
        if cell.team == 1 or (cell.team == -1 and k >= 5):
            passed = True
        if not cell.member:
            yield None, None, None, None
            continue
        write = k if cell.member.slot == -1 else None
        if mode == 5:
            yield 0x82A626, 154 * k - 50, -225, write
        elif mode != 0 and layout == 2:
            yield 0x82A223, *wide[k], None
        else:
            yield 0x829DA4, 144 * (k - 2 * passed) + 64 * passed - 50, -225, write


def icons(cell, mode, layout, local):
    """Requests to slot / slotwait / side. None is no request, distinct from image zero."""
    r = cell.member
    slot = wait = side = None
    if mode in (0, 5) or layout != 2:
        slot = 1 if r and r.name == local else 2 if cell.team == -1 else 0
    if mode == 5:
        if not r:
            side = 0
        elif cell.team in (0, 1):
            side = 1 + cell.team
    elif layout != 2:
        wait = 0 if r or cell.team == -1 else cell.team + 1
    return slot, wait, side


def rules(c, record):
    instructions(
        c,
        {
            0x8292C9: 'cmp dword ptr [ebp - 0x14], 0xa',
            0x8292D3: 'cmp dword ptr [ebp - 0x14], 5',
            0x8292DF: 'cmp dword ptr [edx + 0x4cc], 5',
            0x8292FE: 'lea edx, [ecx + eax + 0x108]',
            0x829306: 'call 0xfe0da8',
            0x82931C: 'mov ecx, dword ptr [ecx + eax + 0x118]',
            0x829323: 'call 0xb93330',
            0x82944D: 'mov dword ptr [eax + edx + 0x11c], 0xffffffff',
            0x8295B7: 'mov dword ptr [ebp - 0x1c], 0',
            0x8295BE: 'mov dword ptr [ebp - 0x10], 0',
            0x8295CC: 'call 0x5a8b70',
            0x8295DD: 'call 0x5a8bc0',
            0x8295F5: 'cmp dword ptr [eax + 0x4cc], 5',
            0x829619: 'call 0xfe0da8',
            0x829630: 'mov ecx, dword ptr [ecx + 0x10]',
            0x829633: 'mov dword ptr [eax + edx + 0x11c], ecx',
            0x829640: 'mov dword ptr [ebp - 0x1c], edx',
            0x82964E: 'cmp dword ptr [eax + 0x4cc], 0',
            0x82965E: 'cmp dword ptr [ecx + 0x10], 0',
            0x82967F: 'call 0xfe0da8',
            0x829693: 'mov dword ptr [ecx + eax + 0x11c], 0',
            0x8296A4: 'mov dword ptr [ebp - 0x1c], edx',
            0x8296AC: 'cmp dword ptr [eax + 0x10], 1',
            0x8296B9: 'mov edx, 7',
            0x8296BE: 'sub edx, dword ptr [ebp - 0x10]',
            0x8296D2: 'call 0xfe0da8',
            0x8296EB: 'mov dword ptr [eax + edx + 0x11c], 1',
            0x8296FC: 'mov dword ptr [ebp - 0x10], ecx',
            0x82972F: 'mov ecx, dword ptr [eax + 0x2b8]',
            0x82973B: 'cmp dword ptr [ebp - 0x148], 0',
            0x829742: 'jl 0x82974d',
            0x829744: 'cmp dword ptr [ebp - 0x148], 9',
            0x82974B: 'jle 0x829757',
            0x82974D: 'mov dword ptr [ebp - 0x148], 0',
            0x82975A: 'cmp dword ptr [edx + 0x10], 0',
            0x82977E: 'call 0xfe0da8',
            0x82979B: 'mov dword ptr [edx + ecx + 0x11c], eax',
            0x8297AA: 'cmp dword ptr [ecx + 0x10], 1',
            0x8297DF: 'mov ecx, dword ptr [eax + 0x1298]',
            0x8297EB: 'cmp dword ptr [ebp - 0x3bc], 2',
            0x8297FA: 'cmp dword ptr [edx + 0x4cc], 0',
            0x82980A: 'mov ecx, 9',
            0x82980F: 'sub ecx, dword ptr [ebp - 0x148]',
            0x829826: 'call 0xfe0da8',
            0x829848: 'mov dword ptr [edx + ecx + 0x11c], eax',
            0x829858: 'mov edx, 7',
            0x82985D: 'sub edx, dword ptr [ebp - 0x148]',
            0x829874: 'call 0xfe0da8',
            0x829896: 'mov dword ptr [eax + edx + 0x11c], ecx',
            0x8298A8: 'cmp dword ptr [edx + 0x4cc], 5',
            0x8298BE: 'cmp eax, dword ptr [ecx + 0x1290]',
            0x8298C4: 'jge 0x8299b2',
            0x8298E8: 'cmp edx, dword ptr [ebp - 0x10]',
            0x8298EB: 'jge 0x829912',
            0x8298F9: 'mov dword ptr [ecx + eax + 0x11c], 0',
            0x82990A: 'mov dword ptr [ebp - 0x1c], edx',
            0x82993D: 'mov edx, dword ptr [ecx + 0x1298]',
            0x829958: 'cmp dword ptr [eax + 0x4cc], 0',
            0x829961: 'mov ecx, 9',
            0x829966: 'sub ecx, dword ptr [ebp - 0x10]',
            0x829972: 'mov dword ptr [edx + ecx + 0x11c], 1',
            0x829983: 'mov dword ptr [ebp - 0x10], eax',
            0x829988: 'mov ecx, 7',
            0x82998D: 'sub ecx, dword ptr [ebp - 0x10]',
            0x829999: 'mov dword ptr [edx + ecx + 0x11c], 1',
            0x8299AA: 'mov dword ptr [ebp - 0x10], eax',
            0x8299AD: 'jmp 0x8298b5',
            0x8299BD: 'cmp ecx, dword ptr [edx + 0x1290]',
            0x8299D1: 'mov dword ptr [ecx + eax + 0x11c], 0',
            0x8299E5: 'jmp 0x8299b4',
            0x829A1F: 'cmp dword ptr [ebp - 0x14c], 0xa',
            0x829A2C: 'cmp dword ptr [ebp - 0x14c], 5',
            0x829A3B: 'cmp dword ptr [ecx + 0x4cc], 5',
            0x829AB8: 'call 0x5a8980',
            0x829B0A: 'cmp dword ptr [ebp - 0x3cc], 2',
            0x829B19: 'cmp dword ptr [eax + 0x4cc], 0',
            0x829B35: 'cmp dword ptr [edx + ecx + 0x11c], -1',
            0x829B57: 'call 0xc407f0',
            0x829B76: 'call 0xc407f0',
            0x829BE8: 'call 0xc407f0',
            0x829C23: 'call 0xc407f0',
            0x829C42: 'call 0xc407f0',
            0x829CB4: 'call 0xc407f0',
            0x82B2DC: 'cmp dword ptr [edx + ecx + 0x11c], 0',
            0x82B2FE: 'call 0xc407f0',
            0x82B314: 'cmp dword ptr [eax + edx + 0x11c], 1',
            0x82B336: 'call 0xc407f0',
            0x82B364: 'call 0xc407f0',
            0x82B3B3: 'cmp dword ptr [ebp - 0x4e8], 2',
            0x82B3BC: 'cmp dword ptr [ebp - 0x24], 0',
            0x82B3D1: 'cmp dword ptr [ecx + eax + 0x11c], -1',
            0x82B3F3: 'call 0xc407f0',
            0x82B410: 'add eax, 1',
            0x82B42A: 'call 0xc407f0',
            0x82B453: 'mov byte ptr [edx + ecx + 0x14c], 0',
            0x82B47A: 'call 0xc415f0',
            0x82B48A: 'call 0x831840',
        },
    )
    witnesses(
        c,
        {
            588815: 'i < 10',
            588869: '5A8B70',
            588873: 'v146',
            588883: '174',
            588894: '9 - v139',
            588899: '7 - v139',
            588914: '7 - v149',
            588926: 'v149 + v146',
            588935: 'v146 >= v149',
            588960: '5A8980',
            589493: '71',
            589502: '831840',
        },
    )
    lines = table('M', 'I+4760', '隊', '輸入 0,1,2', '名字複製', '隊寫入')
    for mode, layout in ((0, 0), (0, 2), (1, 0), (1, 1), (1, 2), (2, 0), (4, 0), (4, 2), (5, 0)):
        for team in (0, 1):
            cells = []
            for value in range(6 if mode == 5 else 5 if mode and layout == 2 else 3):
                k, copy, store = cell_index(mode, layout, team, value, value, value)
                record('room-slot-rules', mode, layout, team, value, k, f'{copy:X}', f'{store:X}')
                cells.append(k)
            if mode in (0, 1, 5) and (mode, layout) not in ((0, 2), (1, 1)):
                lines.append(row(mode, layout, team, csv(cells[:3]), f'{copy:X}', f'{store:X}'))
    return [
        '## S+264+72k：先寫名字和隊，再只補隊',
        '',
        '`829260` 先清名字、框與文字，隊寫 −1，然後 `5A8B70 / 5A8BC0` 走名單。定位時沒有 `834A00` 的首 byte 過濾。下表輸入依模式分別是**隊內序、R+696、全表序**。',
        *lines,
        '',
        '- M=0：兩個計數器從 0 起。隊 0 向右，隊 1 從 7 向左。不以 R+696 定格，即使 I+4760 為 2 也如此。',
        '- M≠0、5：R+696 在 0…9 以外，**定位暫值**先改 0。隊 0 用暫值，隊 1 用 7 或 9 減暫值。這條路沒有增加上述計數器。隊非 0、1 未走兩個名字分支。',
        '- M=5：只走六格，名字依全表序，仍複製原隊。',
        '- 計數和小於 I+4752 時繼續寫 S+284+72k。M=5 只補 0，其他模式左計數小才補左，**平手先補右**。補隊不複製名字。最後按格中名字再查 R。',
        '',
        '這裡不為跨出本例格數的輸入推演畫面，也不把十格當成可參賽人數。',
    ]


def geometry(c, record):
    instructions(
        c,
        {
            0x8299E7: 'mov dword ptr [ebp - 0x18], 0',
            0x829A49: 'cmp dword ptr [ebp - 0x18], 0',
            0x829A5E: 'cmp dword ptr [eax + edx + 0x11c], 1',
            0x829A68: 'mov dword ptr [ebp - 0x18], 1',
            0x829A6F: 'cmp dword ptr [ebp - 0x18], 0',
            0x829A84: 'cmp dword ptr [edx + ecx + 0x11c], -1',
            0x829A8E: 'cmp dword ptr [ebp - 0x14c], 5',
            0x829A97: 'mov dword ptr [ebp - 0x18], 1',
            0x829CC9: 'cmp dword ptr [ecx + 0x4cc], 5',
            0x829CD0: 'je 0x82a5b9',
            0x829D0D: 'cmp dword ptr [ebp - 0x3dc], 2',
            0x829D1C: 'cmp dword ptr [edx + 0x4cc], 0',
            0x829D23: 'jne 0x82a0b8',
            0x829D2C: 'cmp dword ptr [eax + 0x2b8], -1',
            0x829D3E: 'mov dword ptr [ecx + 0x2b8], edx',
            0x829D64: 'call 0xb93330',
            0x829D6B: 'push 0xffffff1f',
            0x829D73: 'shl ecx, 1',
            0x829D7D: 'imul edx, edx, 0x90',
            0x829D86: 'shl eax, 6',
            0x829D89: 'lea ecx, [edx + eax - 0x32]',
            0x829DA4: 'call 0xb91380',
            0x82A0D8: 'call 0xb93330',
            0x82A0FD: 'cmp dword ptr [ebp - 0x530], 9',
            0x82A110: 'jmp dword ptr [edx*4 + 0x82ba08]',
            0x82A1FF: 'mov eax, dword ptr [ebp - 0x19c]',
            0x82A206: 'mov ecx, dword ptr [ebp - 0x1a0]',
            0x82A223: 'call 0xb91380',
            0x82A5BC: 'cmp dword ptr [eax + 0x2b8], -1',
            0x82A5CE: 'mov dword ptr [ecx + 0x2b8], edx',
            0x82A5F4: 'call 0xb93330',
            0x82A5FB: 'push 0xffffff1f',
            0x82A606: 'imul ecx, ecx, 0x9a',
            0x82A60C: 'sub ecx, 0x32',
            0x82A626: 'call 0xb91380',
        },
    )
    witnesses(
        c,
        {
            588957: '71',
            588959: '>= 5',
            588990: '-1',
            588993: '154 * Value',
            589071: '144 *',
            589143: 'switch',
            589188: 'B91380',
            994944: 'a4',
            994949: 'a2 +=',
            994951: 'a3 +=',
        },
    )
    points = []
    lines = table('k', '分支', 'x', 'y')
    for k in range(10):
        pc = c.u32(0x82BA08 + 4 * k)
        code, i = at(c, pc)
        pair = []
        for (v, op, z), slot in zip(code[i : i + 2], ('0x1a0', '0x19c'), strict=True):
            require(op == 'mov' and z.startswith(f'dword ptr [ebp - {slot}], '), f'{v:X}: frame coordinates')
            value = int(z.split(', ')[1], 0)
            pair.append(value - (1 << 32) if value >= 1 << 31 else value)
        points.append(tuple(pair))
        record('room-frames', k, f'{pc:X}', f'{pc:X}', f'{code[i + 1][0]:X}', *pair, '82A223')
        lines.append(row(k, f'{pc:X}', *pair))
    return points, [
        '## 角色畫框不是 BML 的名字矩形',
        '',
        '找到 R 才將 R+720 交給畫框。下列是 `B91380(x,y,1)` 的**呼叫引數**；函式還可依框尺寸加上正差的一半。',
        '',
        '- M=5：`82A626` 取 `(154k−50, −225)`。',
        '- 其他且 I+4760≠2 或 M=0：`829DA4` 取 `(144(k−2h)+64h−50, −225)`。h 起始 0，掃到隊 1，或隊 −1 且 k≥5，便改成 1，後面不再改回。',
        '- 這兩支還會在 R+696 恰為 −1 時回寫 k（`829D3E / 82A5CE`），不是把所有不在 0…9 的值都改回。',
        '- 剩下的寬版用下列跳表 `82BA08`，`82A223` 呼叫。第 3、4、8、9 格另排。',
        *lines,
    ]


def examples(record, wide):
    a, b, c, d = Member('A', 0, 1, 1), Member('B', 1, 0), Member('C', 0, 0), Member('D', 1, 1)
    cases = {
        'four': [a, b, c, d],
        'reverse': [d, c, b, a],
        'mark': [a, b._replace(marked=True)],
        'same': [a, c._replace(slot=1)],
        'unset': [b._replace(slot=-1)],
    }
    lines = table('名單', 'M', 'I+4760', 'I+4752', '各格姓名', '隊欄', '未標 0:1')
    for sample, members in cases.items():
        for i, r in enumerate(members):
            record('room-slot-members', sample, i, *r[:-1], int(r.marked))
        for mode, layout, capacity in ((0, 0, 6), (1, 0, 6), (1, 2, 10), (4, 0, 6), (5, 0, 6)):
            cells = place(members, mode, layout, capacity)
            teams = (count(members, 0), count(members, 1))
            for k, (cell, args) in enumerate(zip(cells, frame_args(cells, mode, layout, wide), strict=True)):
                r = cell.member
                pc, x, y, write = args
                record(
                    'room-slots',
                    sample,
                    mode,
                    layout,
                    capacity,
                    k,
                    264 + 72 * k,
                    r.name if r else None,
                    r.team if r else None,
                    r.slot if r else None,
                    cell.team,
                    int(cell.filled),
                    *teams,
                    *icons(cell, mode, layout, 'A'),
                    f'{pc:X}' if pc else None,
                    x,
                    y,
                    write,
                )
            if sample == 'four' or sample in ('reverse', 'same', 'mark') and mode in (0, 1) and layout == 0:
                names = ' '.join(x.member.name if x.member else '·' for x in cells)
                sides = ' '.join(str(x.team) if x.team != -1 else '·' for x in cells)
                lines.append(row(sample, mode, layout, capacity, names, sides, f'{teams[0]}:{teams[1]}'))
    return [
        '## 四個名字五種條件',
        '',
        '`four` 是 A(0,1) B(1,0) C(0,0) D(1,1)，括號為隊、槽。`reverse` 完全倒序。`same` 只保留 A、C 並讓兩者同槽 1。`mark` 只留 A、B 且 B 有標記。· 表示沒名字或隊欄 −1。',
        *lines,
        '',
        '同一格後寫取代先寫；`same` 的兩個名單節點仍在。`mark` 的 B 可有名字，右隊未標人數卻是 0。`room-slots.tsv` 另有 `unset`：B 隊 1、槽 −1。圖號以 A 為本機名，空欄表示該段沒有這次要求，不是要求 0。',
    ]


def poses(c, record):
    instructions(
        c,
        {
            0x82AE28: 'cmp dword ptr [eax + 0x4cc], 0',
            0x82AE2F: 'je 0x82b1e9',
            0x82AE35: 'push 0',
            0x82AE48: 'call 0x837170',
            0x82AE52: 'jne 0x82b1e9',
            0x82AE72: 'cmp dword ptr [ebp - 0x55c], 9',
            0x82AE85: 'jmp dword ptr [edx*4 + 0x82ba30]',
            0x82AE92: 'cmp dword ptr [eax + 0x4cc], 0',
            0x82AEA1: 'cmp dword ptr [ecx + 0x4cc], 4',
            0x82B187: 'mov dword ptr [eax + 0x76c], ecx',
            0x82B1E0: 'mov eax, dword ptr [edx + 0x2c]',
            0x82B1E3: 'call eax',
            0x8371F5: 'cmp dword ptr [edx + 0x884], 0',
            0x83720C: 'mov ecx, dword ptr [eax + 0x1c]',
            0x837227: 'cmp dword ptr [edx + 0x10], 0',
            0x83722D: 'mov dword ptr [ebp - 0x40], 7',
            0x83724A: 'call 0xb13960',
            0x837251: 'mov dword ptr [ebp - 0x44], 8',
            0x83726E: 'call 0xb13960',
            0x8372B4: 'cmp dword ptr [edx + 0x10], 0',
            0x8372C0: 'cmp dword ptr [eax + 0x4cc], 5',
            0x83730E: 'call 0x83f530',
            0x83735A: 'call 0x83f530',
            0x837365: 'cmp dword ptr [ecx + 0x4cc], 1',
            0x83737C: 'cmp dword ptr [eax + 0x860], 1',
            0x83738B: 'cmp dword ptr [ecx + 0x85c], 0',
            0x8373A8: 'add edx, 0x864',
            0x8373B6: 'call 0xfe0dc6',
            0x8373EA: 'mov byte ptr [ebp + 0x10], 0',
            0x8373F1: 'mov ecx, dword ptr [eax + 0x2b8]',
            0x837410: 'jmp dword ptr [edx*4 + 0x837604]',
            0x837507: 'mov eax, dword ptr [edx + 0x2c]',
            0x83750A: 'call eax',
            0x83756C: 'mov eax, dword ptr [edx + 0x2c]',
            0x83756F: 'call eax',
            0x837589: 'mov dword ptr [eax + 0x76c], ecx',
            0x8375A4: 'mov byte ptr [ecx + 0x76a], 0',
            0x8375B6: 'add edx, 0x864',
            0x8375BD: 'call 0xfe0da8',
            0x8375C5: 'mov al, byte ptr [ebp - 0x35]',
        },
    )
    witnesses(
        c,
        {
            589360: '837170',
            589451: '1900',
            594451: '1228',
            594454: '2148',
            594459: '696',
            594503: '1900',
            594505: '2148',
        },
    )
    lines = table('索引', '837170 用槽', '829260 用 k：M=4', '829260 用 k：其餘可達臂')

    def group(fn, k, base, stop, labels):
        lo = c.u32(base + 4 * k)
        sites = [
            (v, literal(c, z)) for v, op, z in c.asm(fn) if lo <= v < stop and op == 'push' and literal(c, z)
        ]
        for mode, (pc, name) in zip(labels, sites, strict=True):
            require(name.startswith('ROOM_'), f'{pc:X}: room pose')
            record('room-poses', f'{fn:X}', k, f'{lo:X}', mode, f'{pc:X}', name)
        return [name for _, name in sites]

    for k in range(10):
        stop = c.u32(0x82BA30 + 4 * (k + 1)) if k < 9 else 0x82B16C
        other, *four = group(0x829260, k, 0x82BA30, stop, ('非 4', '4') if k < 5 else ('共用',))
        slot = '–'
        if k < 5:
            stop = c.u32(0x837604 + 4 * (k + 1)) if k < 4 else 0x8374B5
            (slot,) = group(0x837170, k, 0x837604, stop, ('條件成立',))
        lines.append(row(k, slot, four[0] if four else other, other))
    return [
        '## 兩張姿勢跳表的索引不同',
        '',
        '只列動作鍵，不推定已播放。`837170` 還看 R+28、隊、S+2180、+2140、+2144 與 +2148 的名字；必要時另查 `83F530`。其一段按 **R+696** 選名。`829260` 在非 FreeCourt 分支還需 **M 非 0**、`837170(R,k,0)` 回 0 才進後備選擇，按 **k** 選名。',
        *lines,
        '',
        '因此後備臂內再比 M=0 或 4，不能當成 M=0 一定會走到。R+720 所指角色 +1900 的寫點有 `837589 / 82B187`。其他 6017 直接呼 `837170` 的參數和路徑不照搬本表。',
    ]


def report(c, sc, record, check):
    wide, frames = geometry(c, record)
    document(
        'slots',
        '隊、槽與畫面格號｜同名單的三種排法',
        (
            rules(c, record),
            examples(record, wide),
            frames,
            poses(c, record),
        ),
        check,
    )
