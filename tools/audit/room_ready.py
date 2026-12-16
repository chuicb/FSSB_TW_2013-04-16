"""Ready counts in 829260, local status and the overlay's independent write paths."""

from itertools import product
from typing import NamedTuple

from client import instructions, require, row, table
from creation_ui import csv, witnesses
from lobby_ui import panel
from room_buttons import FIELDS
from room_gates import Gate, project, read_bank
from room_members import Member, chief, count
from room_probe import ENTER, READY, dispatch, document, setter, translated
from room_slots import place
from ui_calls import arguments, literal

TABLES = {
    'room-ready-panel': 'source child id cell image file rect target enterVA clear8012VA',
    'room-ready-local': 'operation flag690C self status704 testVA compareVA write1852 storeVA',
    'room-button-writes': 'function block callVA Cline field id slot arg',
    'room-ready-members': 'sample ordinal name team slot chief status704 marked cell',
    'room-ready': 'sample mode flag690C layout4760 count4752 flag5708 flag6604 local chief ready1852 wait1853 unmarked0 unmarked1 resetCells readyCells count142 showCells start8 start9 writeStart8 after8 after9 writeReady writeCancel extraCells after142',
}
CELLS = (0, 1, 2, 5, 6, 7)
# Direct calls on the five v41 bindings only; exclude 831840 which has its own table.
# Consecutive C lines per group. The decompiler sometimes shares lines across two PE paths.
GROUPS = (
    ('enter6604', 573966, (0x806A46, 0x806A67, 0x806A88, 0x806AA9, 0x806ACA, 0x806AEB)),
    ('4010tail', 578843, (0x8132D6,)),
    ('counter1', 580830, (0x818387,)),
    ('host5708', 580875, (0x817AA5,)),
    ('hostNormal', 580875, (0x817ACB,)),
    ('hostPause', 580878, (0x817AEC, 0x817B0D, 0x817B2E)),
    ('hostCancel', 580888, (0x817C13, 0x817C34, 0x817C55, 0x817C76)),
    ('hostNoCancel', 580895, (0x817CA8,)),
    ('otherF5708', 580922, (0x817D13,)),
    ('other5708', 580914, (0x817D36,)),
    ('otherF', 580922, (0x817D62,)),
    ('secondCancel', 580931, (0x817E81, 0x817EA2, 0x817EC3, 0x817EE4, 0x817F05, 0x817F26)),
    ('secondPause', 580940, (0x817F75, 0x817F96, 0x817FB7, 0x817FD8, 0x817FF9)),
    ('counter6604', 580903, (0x818057, 0x818078)),
    ('host', 589532, (0x82B4E4, 0x82B505, 0x82B526, 0x82B547)),
    ('equal', 589542, (0x82B5BE,)),
    ('ready', 589556, (0x82B60B, 0x82B62C, 0x82B64D, 0x82B66E)),
    ('cancel', 589549, (0x82B694, 0x82B6B5, 0x82B6D6, 0x82B6F7)),
    ('unequal', 589567, (0x82B74C,)),
    ('start', 586323, (0x823E43, 0x823E64, 0x823E85, 0x823EA6)),
    ('pressReady', 586339, (0x823F2D,)),
    ('pressCancel', 586348, (0x823F7C,)),
    ('M4start', 574982, (0x809A2A, 0x809A4B, 0x809A6C, 0x809A8D)),
    ('timerFree', 575120, (0x809F99,)),
    ('timerEven', 575120, (0x809FF2,)),
    ('6047host', 581526, (0x8198F5, 0x819916, 0x819937, 0x819958)),
    ('6047M4', 581531, (0x819988,)),
    ('6047other', 581536, (0x8199B9,)),
    ('6047hide', 581540, (0x8199F6,)),
    ('6047cancelOff', 581548, (0x819AA0, 0x819AC1)),
    ('6047cancelOn', 581553, (0x819AE4, 0x819B05)),
    ('6047second', 581559, (0x819B47,)),
    ('nonzeroHost', 581282, (0x819461, 0x819482, 0x8194A3, 0x8194C4)),
    ('nonzeroM4', 581288, (0x8194F4,)),
    ('nonzeroOther', 581297, (0x819570,)),
    ('nonzeroSecond', 581302, (0x8195B2,)),
    ('nonzeroReady', 581305, (0x8195DC,)),
)


def local_write(flag, same, status):
    return int(status == 1) if flag and same else None


class Draw(NamedTuple):
    clear: tuple
    counted: tuple
    show: tuple
    start: int | None
    ready: int | None
    cancel: int | None
    extra: tuple
    after: int


def redraw(cells, g, ready1852):
    """Requests made in 829260 itself, not the nested 831840. Use the actual places, not just totals."""
    clear = CELLS if g.mode == 0 and g.ready else ()
    eligible = g.ready and g.mode != 5 and g.layout != 2
    counted = tuple(k for k, x in enumerate(cells) if eligible and x.member and x.member.status == 1)
    show = tuple(k for k in counted if g.f5708 != 1 and k in CELLS)
    start = ready = cancel = None
    if g.mode == 0:
        if g.ready:
            if g.chief == 1:
                ready = cancel = 0
                if g.left == g.right and len(counted) == g.left + g.right and not g.wait:
                    start = 1
            elif g.chief == 0:
                ready, cancel = int(not ready1852), int(bool(ready1852))
        elif g.chief == 1 and g.left != g.right:
            start = 0
    tail = CELLS if eligible and g.mode == 4 else ()
    return Draw(
        clear, counted, show, start, ready, cancel, tail if g.f5708 != 1 else (), len(counted) + len(tail)
    )


def clears(c, fn, line):
    code = c.asm(fn)
    out = {}
    for i, (pc, op, arg) in enumerate(code):
        if (op, arg) != ('call', '0x835ec0'):
            continue
        (key,) = arguments(c, code, i, 1)
        if key and 'Ready' in key:
            require(key not in out and code[i - 3][1:] == ('push', '0'), key)
            witnesses(c, {line + len(out): f'"{key}", 0'})
            out[key] = f'{pc:X}'
    return out


def overlay(c, sc, routes, record):
    instructions(
        c,
        {
            0x806B45: 'cmp dword ptr [0x11b690c], 0',
            0x806B4C: 'je 0x806c36',
            0x806B68: 'mov dword ptr [ecx + 0x734], eax',
            0x806B84: 'mov dword ptr [edx + 0x738], eax',
            0x806B90: 'mov byte ptr [eax + 0x73c], 0',
            0x806B9D: 'mov byte ptr [ecx + 0x73d], 0',
            0x806C3C: 'mov byte ptr [edx + 0x73d], 0',
            0x835ED0: 'call 0xc3b7f0',
            0x835EE0: 'call 0xc3b7f0',
            0x835EE8: 'movzx edx, byte ptr [ebp + 0xc]',
            0x835EF5: 'mov eax, dword ptr [edx + 0x20]',
            0x835EF8: 'call eax',
            0x835F01: 'call 0xc3b7f0',
            0x835F11: 'call 0xc3b7f0',
            0x835F19: 'movzx eax, byte ptr [ebp + 0xc]',
            0x835F26: 'mov eax, dword ptr [edx + 0x24]',
            0x835F29: 'call eax',
            0x83B8B3: 'cmp dword ptr [ebp + 8], 3',
            0x83B8B7: 'je 0x83b966',
            0x83B8BD: 'cmp dword ptr [ebp + 8], 4',
            0x83B8C1: 'je 0x83b966',
            0x83B8C7: 'cmp dword ptr [ebp + 8], 8',
            0x83B8CB: 'je 0x83b966',
            0x83B8D1: 'cmp dword ptr [ebp + 8], 9',
            0x83B8D5: 'je 0x83b966',
            0x83B8DB: 'cmp dword ptr [ebp + 8], 3',
            0x83B8DF: 'jge 0x83b901',
            0x83B8E4: 'add eax, 1',
            0x83B8EE: 'push 0x10a0d04',
            0x83B8F7: 'call 0xfe0cb2',
            0x83B901: 'cmp dword ptr [ebp + 8], 3',
            0x83B905: 'jge 0x83b927',
            0x83B92A: 'sub eax, 4',
            0x83B934: 'push 0x10a0cec',
            0x83B93D: 'call 0xfe0cb2',
            0x83B94C: 'call 0xc3b7f0',
            0x83B954: 'movzx ecx, byte ptr [ebp + 0xc]',
            0x83B961: 'mov edx, dword ptr [eax + 0x24]',
            0x83B964: 'call edx',
            0x83695F: 'mov byte ptr [ecx + 0x73d], 0',
            0x836978: 'cmp dword ptr [ebp - 0x5c], 0xa',
            0x836994: 'call 0xc41690',
            0x83699F: 'push 0',
            0x8369AF: 'mov eax, dword ptr [edx + 0x24]',
            0x8369C5: 'call 0x836e80',
            0x8369CA: 'cmp dword ptr [0x11b690c], 0',
            0x8369D1: 'je 0x836a67',
            0x836B04: 'call 0xc538e0',
        },
    )
    witnesses(
        c,
        {
            573984: 'button_Ready',
            573985: 'button_ReadyCancel',
            573986: '1852',
            573987: '1853',
            573999: '1853',
            594124: '0x21u',
            594136: '1853',
            594145: '11B690C',
            594170: 'C538E0',
            596190: 'a2 != 9',
            596193: 'Right0%d',
            596195: 'Left0%d',
        },
    )
    w = panel(sc, READY)
    init = clears(c, ENTER, 573988)
    end = clears(c, 0x836890, 594147)
    require(len(w) == 8 and init.keys() == w.keys() == end.keys(), 'eight Ready controls')
    via, sites = dispatch(c, routes, 8012, 0x836890, (4, 33))
    notes = [translated(c, sc, pc) for pc in (0x836918, 0x836A9D)]
    code = {pc: arg for pc, op, arg in c.asm(0x83B8A0) if op == 'push'}
    left, right = (literal(c, code[v]) for v in (0x83B8EE, 0x83B934))
    by_name = {(left % (k + 1) if k < 3 else right % (k - 4)): k for k in CELLS}
    require('ui_room/ready.png' not in sc.digests, 'ready.png now present')
    lines = table('子號', 'ID', '格', '來源 x y w h', '目標 x y w h', '進房清', '8012 清')
    for key, item in w.items():
        k = by_name.get(key)
        require((k is None) == (item.tag == 'button'), key)
        ((_, target),) = item.targets
        for i, (_, path, rect) in enumerate(item.sources):
            require(path == './ui_room/ready.png', path)
            record('room-ready-panel', READY, item.index, key, k, i, path, rect, target, init[key], end[key])
        lines.append(
            row(
                item.index,
                key,
                k if k is not None else '–',
                ' / '.join(r for _, _, r in item.sources),
                target,
                init[key],
                end[key],
            )
        )
    return [
        '## 六張圖、兩顆鍵',
        '',
        '`11B690C` 稱 **F**。F 非零才載入 `ui_room_ready.bml`。`83B8A0` 排除 3、4、8、9，取左 k+1 或右 k−4 拼 ID，對該件呼 v9。兩顆鍵位置相同。',
        *lines,
        '',
        '這些來源全指 `./ui_room/ready.png`。**這批資源包索引未見此路徑**，只列矩形和 ID，不推測圖字或宣稱看得到。',
        '',
        '- v41：F 開才綁 S+1844、1848，並清 S+1852、1853。F 關只見 `806C3C` 清 S+1853。',
        f'- Room 收 8012 `{via:X} → 836890`，`{sites[0]:X} / {sites[1]:X}` 取 4、33 B，見 {notes[0][0]} L{notes[0][1]}「{notes[0][2]}」、{notes[1][0]} L{notes[1][1]}「{notes[1][2]}」。`83695F` 清 S+1853、逐格清 ping 顯示；不是再清 1852。',
        '- 上表兩種清法都指 F 開時呼 `835EC0(ID,0)`，查得元件則分別要求 v8(0)、v9(0)。沒有據此推定整局狀態歸零。',
    ]


def local(c, record):
    instructions(
        c,
        {
            0x8065D8: 'add ecx, 0xfd9',
            0x8065DF: 'push 0x11b1920',
            0x8065E4: 'call 0xfe0da8',
            0x8156C4: 'cmp dword ptr [0x11b690c], 0',
            0x8156CB: 'je 0x81570d',
            0x8156CD: 'push 0x11b1920',
            0x8156D9: 'call 0xfe0dc6',
            0x8156E3: 'jne 0x81570d',
            0x8156E8: 'cmp dword ptr [ecx + 0x2c0], 1',
            0x8156EF: 'jne 0x815700',
            0x8156F7: 'mov byte ptr [edx + 0x73c], 1',
            0x815706: 'mov byte ptr [eax + 0x73c], 0',
            0x815EAE: 'call 0x831840',
            0x815EB3: 'cmp dword ptr [0x11b690c], 0',
            0x815EBA: 'je 0x815efc',
            0x815EBC: 'push 0x11b1920',
            0x815EC5: 'call 0xfe0dc6',
            0x815ECF: 'jne 0x815efc',
            0x815ED7: 'cmp dword ptr [ecx + 0x2c0], 1',
            0x815EDE: 'jne 0x815eef',
            0x815EE6: 'mov byte ptr [edx + 0x73c], 1',
            0x815EF5: 'mov byte ptr [eax + 0x73c], 0',
        },
    )
    witnesses(
        c,
        {
            579341: '*((_DWORD *)m + 176) = *(_DWORD *)Src;',
            579911: 'byte_11B1920',
            579912: '*((_BYTE *)v89 + 1852) = *((_DWORD *)m + 176) == 1;',
            579938: '*((_DWORD *)v217 + 176) = *(_DWORD *)Src;',
            580104: '831840',
            580105: 'byte_11B1920',
            580106: '*((_BYTE *)v89 + 1852) = *((_DWORD *)v217 + 176) == 1;',
        },
    )
    lines = table('6017 操作', '比 F', '比本機名', '比 R+704', '置 1', '置 0')
    for op, test, match, status, yes, no in (
        (1, 0x8156C4, 0x8156D9, 0x8156E8, 0x8156F7, 0x815706),
        (2, 0x815EB3, 0x815EC5, 0x815ED7, 0x815EE6, 0x815EF5),
    ):
        for flag, same, value in product(range(2), range(2), range(3)):
            result = local_write(flag, same, value)
            record(
                'room-ready-local',
                op,
                flag,
                same,
                value,
                f'{test:X}',
                f'{match:X}',
                result,
                f'{yes if result else no:X}' if result is not None else None,
            )
        lines.append(row(op, *(f'{v:X}' for v in (test, match, status, yes, no))))
    return [
        '## S+1852 是有條件的本機寫入',
        '',
        'F 開、名字與 `11B1920`（進房從 I+4057 複製）相同才有這次寫入。[6017](room-roster.md) 兩支到輸入 +27 才讀 R+704；操作 2 要先查到名字。',
        *lines,
        '',
        '兩支都比 **恰好為 1**；值 2 也會清 1852。沒走到寫點是沿用，不等於清零。操作 2 的 `815EAE → 831840` 在這個名字比較之前。',
    ]


def evidence(c, record):
    instructions(
        c,
        {
            0x806A11: 'mov dl, byte ptr [ecx + 0x19cc]',
            0x806A1E: 'cmp eax, 1',
            0x806A21: 'jne 0x806b37',
            0x81306F: 'call 0x82ba60',
            0x81307A: 'call 0x829260',
            0x81319C: 'call 0x831840',
            0x813292: 'cmp dword ptr [edx + 0x4d0], 5',
            0x813299: 'jne 0x8132d8',
            0x8132A3: 'call 0x834880',
            0x8132AA: 'jne 0x8132d8',
            0x8132AC: 'cmp dword ptr [0x11b690c], 0',
            0x8132B3: 'je 0x8132d8',
        },
    )
    witnesses(c, {578806: '82BA60', 578807: '829260', 578825: '831840', 578839: '1232', 578842: '11B690C'})
    instructions(
        c,
        {
            0x829383: 'cmp dword ptr [eax + 0x4cc], 0',
            0x82938A: 'je 0x82939b',
            0x829392: 'cmp dword ptr [ecx + 0x4cc], 5',
            0x829399: 'jne 0x829407',
            0x82939B: 'cmp dword ptr [0x11b690c], 0',
            0x8293AA: 'cmp dword ptr [edx + 0x4cc], 0',
            0x8293B9: 'cmp dword ptr [eax + 0x4cc], 4',
            0x8293C2: 'cmp dword ptr [ebp - 0x14], 3',
            0x8293C8: 'cmp dword ptr [ebp - 0x14], 4',
            0x8293CE: 'cmp dword ptr [ebp - 0x14], 8',
            0x8293D4: 'cmp dword ptr [ebp - 0x14], 9',
            0x8293DA: 'push 0',
            0x8293E6: 'call 0x83b8a0',
            0x8299FD: 'mov dword ptr [ebp - 0x2c], 0',
            0x829AB8: 'call 0x5a8980',
            0x829ABD: 'mov dword ptr [ebp - 0x24], eax',
            0x829CB9: 'cmp dword ptr [ebp - 0x24], 0',
            0x82AC8F: 'cmp dword ptr [eax + 0x4cc], 5',
            0x82AC96: 'je 0x82b2cd',
            0x82AE2F: 'je 0x82b1e9',
            0x82AE52: 'jne 0x82b1e9',
            0x82B1E9: 'cmp dword ptr [0x11b690c], 0',
            0x82B1F0: 'je 0x82b2cb',
            0x82B1F9: 'cmp dword ptr [ecx + 0x2c0], 1',
            0x82B200: 'jne 0x82b2cb',
            0x82B231: 'mov ecx, dword ptr [eax + 0x1298]',
            0x82B23D: 'cmp dword ptr [ebp - 0x4d8], 2',
            0x82B244: 'je 0x82b2cb',
            0x82B275: 'mov ecx, dword ptr [eax + 0x164c]',
            0x82B281: 'cmp dword ptr [ebp - 0x4e0], 1',
            0x82B288: 'je 0x82b2c2',
            0x82B28A: 'cmp dword ptr [ebp - 0x14c], 3',
            0x82B293: 'cmp dword ptr [ebp - 0x14c], 4',
            0x82B29C: 'cmp dword ptr [ebp - 0x14c], 8',
            0x82B2A5: 'cmp dword ptr [ebp - 0x14c], 9',
            0x82B2AC: 'je 0x82b2c2',
            0x82B2AE: 'push 1',
            0x82B2BD: 'call 0x83b8a0',
            0x82B2C5: 'add eax, 1',
            0x82B2C8: 'mov dword ptr [ebp - 0x2c], eax',
            0x82B48A: 'call 0x831840',
            0x82B495: 'cmp dword ptr [eax + 0x4cc], 0',
            0x82B49C: 'jne 0x82b7be',
            0x82B4A2: 'cmp dword ptr [0x11b690c], 0',
            0x82B4A9: 'je 0x82b6fb',
            0x82B4B7: 'call 0x834880',
            0x82B4BC: 'cmp eax, 1',
            0x82B4BF: 'jne 0x82b5c0',
            0x82B551: 'call 0x834a00',
            0x82B560: 'call 0x834a00',
            0x82B565: 'cmp esi, eax',
            0x82B567: 'jne 0x82b5c0',
            0x82B571: 'call 0x834a00',
            0x82B580: 'call 0x834a00',
            0x82B585: 'add esi, eax',
            0x82B587: 'cmp dword ptr [ebp - 0x2c], esi',
            0x82B58A: 'jne 0x82b5c0',
            0x82B592: 'movzx edx, byte ptr [ecx + 0x73d]',
            0x82B59B: 'jne 0x82b5c0',
            0x82B5C8: 'call 0x834880',
            0x82B5CF: 'jne 0x82b6f9',
            0x82B5DB: 'movzx edx, byte ptr [ecx + 0x73c]',
            0x82B5E4: 'jne 0x82b675',
            0x82B703: 'call 0x834880',
            0x82B715: 'call 0x834a00',
            0x82B724: 'call 0x834a00',
            0x82B72B: 'je 0x82b74e',
            0x82B8B6: 'cmp dword ptr [0x11b690c], 0',
            0x82B8C9: 'cmp dword ptr [eax + 0x4cc], 4',
            0x82B901: 'mov edx, dword ptr [ecx + 0x1298]',
            0x82B90D: 'cmp dword ptr [ebp - 0x4fc], 2',
            0x82B914: 'je 0x82b9ca',
            0x82B935: 'cmp dword ptr [ebp - 0x354], 0xa',
            0x82B942: 'cmp dword ptr [ebp - 0x354], 3',
            0x82B94B: 'cmp dword ptr [ebp - 0x354], 4',
            0x82B954: 'cmp dword ptr [ebp - 0x354], 8',
            0x82B95D: 'cmp dword ptr [ebp - 0x354], 9',
            0x82B993: 'mov edx, dword ptr [ecx + 0x164c]',
            0x82B99F: 'cmp dword ptr [ebp - 0x504], 1',
            0x82B9A6: 'je 0x82b9bc',
            0x82B9A8: 'push 1',
            0x82B9B7: 'call 0x83b8a0',
            0x82B9BF: 'add ecx, 1',
            0x82B9C2: 'mov dword ptr [ebp - 0x2c], ecx',
        },
    )
    witnesses(
        c,
        {
            588824: '307',
            588827: '307',
            588833: '83B8A0',
            588953: 'v142 = 0',
            589465: '176) == 1',
            589469: '!= 2',
            589473: 'v65 != 1',
            589475: '++v142',
            589502: '831840',
            589537: '834A00',
            589541: 'v142 ==',
            589545: '834880',
            589547: '1852',
            589577: '11B690C',
            589590: '83B8A0',
            589591: '++v142',
        },
    )
    require(c.xrefs({0x83B8A0})[0x83B8A0] == [0x8293E6, 0x82B2BD, 0x82B9B7], 'ready sprite callers')
    names = {v: 'button_' + n for n, v in FIELDS.items()}
    for group, start, sites in GROUPS:
        for i, pc in enumerate(sites):
            ref, slot, value = setter(c, pc)
            n = start + i
            stmt = c.lines[n]
            require(c.fn(n) == c.fn_at(pc) and ref in names and value in (0, 1), f'{pc:X}: setter')
            require(
                f'+ {slot * 4}))' in stmt
                and stmt.endswith(f', {value});')
                and (f'[{ref // 4}]' in stmt or f'+ {ref // 4})' in stmt or f'this + {ref})' in stmt),
                f'L{n}: member',
            )
            record('room-button-writes', f'{c.fn(n):X}', group, f'{pc:X}', n, ref, names[ref], slot, value)
    return [
        '## 重畫：先計格，再比人',
        '',
        '1. F 開，`8293E6` 可逐格呼 v9(0)。外層要求 M=0 或 5，內層要 0 或 4；交集只有 **M=0**。',
        '2. `8299FD` 將計數 v142 歸零。每格用名字再查 R，M≠5 且 F 開、R+704=1、I+4760≠2 才加一。I+5708=1 或格為 3、4、8、9 時跳過 `82B2BD` 的 v9(1)，**仍然計數**。',
        '3. `82B48A` 呼 [831840](room-gates.md)。返回後 M=0、F 開、chief=1，兩顆 Ready 都關。若兩隊未標人數相同、v142 等於兩隊未標人數和、S+1853=0，`82B5BE` 再對開始呼 **v8(1)**，沒補 v9。F 關且 chief=1、人數不同，`82B74C` 再呼 v8(0)。',
        '4. M=0、F 開，另一次 `834880(0)` 回 **0** 才按 S+1852 對兩個 Ready 鍵交替要求 v8 和 v9。回 2 未見同樣處理。',
        '5. M=4、F 開、I+4760≠2 時，末段另掃十格、跳過四格。其餘六格不再比 R；I+5708≠1 才有 `82B9B7` 的 v9(1)。六次 `82B9C2` 增量不回頭參加 M=0 判斷。',
    ]


def examples(record, c):
    bank = read_bank(c, lambda *_: None)
    lines = table('例', 'M', '未標 0:1', 'v142', '列要求圖格', '開始：內 → 外', 'Ready / 取消', '尾段加後')
    base = Gate(0, 1, ready=1)
    for sample, g, status, mark in (
        ('all', base, '1111', ''),
        ('off', base._replace(ready=0), '0000', ''),
        ('missing', base, '1011', ''),
        ('two', base, '1112', ''),
        ('noSprites', base._replace(f5708=1), '1111', ''),
        ('wide', base._replace(layout=2), '1111', ''),
        ('waiting', base._replace(wait=1), '1111', ''),
        ('hidden', base._replace(f6604=1), '1111', ''),
        ('marked', base, '1111', 'CD'),
        ('onlyAB', base, '1100', 'CD'),
        ('oneMark', base, '1110', 'D'),
        ('guest', base._replace(chief=0), '0111', ''),
        ('cancel', base._replace(chief=0), '1111', ''),
        ('second', base._replace(chief=2), '1111', ''),
        ('team', base._replace(mode=1), '1111', ''),
        ('force', base._replace(mode=4), '0000', ''),
        ('extra', base._replace(mode=4, f5708=1), '1111', ''),
        ('free', base._replace(mode=5), '1111', ''),
    ):
        members = [
            Member(n, t, k, g.chief if n == 'A' else 0, int(s), n in mark)
            for (n, t, k), s in zip((('A', 0, 1), ('B', 1, 0), ('C', 0, 0), ('D', 1, 1)), status, strict=True)
        ]
        cells = place(members, g.mode, g.layout, 6)
        for i, r in enumerate(members):
            record(
                'room-ready-members',
                sample,
                i,
                r.name,
                r.team,
                r.slot,
                r.chief,
                r.status,
                int(r.marked),
                next(k for k, x in enumerate(cells) if x.member == r),
            )
        g = g._replace(left=count(members, 0), right=count(members, 1), chief=chief(members, 'A'))
        local1852 = local_write(g.ready, True, members[0].status)
        b = project(bank, g)
        d = redraw(cells, g, local1852)
        after = b.start8 if d.start is None else d.start
        record(
            'room-ready',
            sample,
            g.mode,
            g.ready,
            g.layout,
            6,
            g.f5708,
            g.f6604,
            'A',
            g.chief,
            local1852,
            g.wait,
            g.left,
            g.right,
            csv(d.clear),
            csv(d.counted),
            len(d.counted),
            csv(d.show),
            b.start8,
            b.start9,
            d.start,
            after,
            b.start9,
            d.ready,
            d.cancel,
            csv(d.extra),
            d.after,
        )
        ready = '–' if d.ready is None else f'{d.ready} / {d.cancel}'
        lines.append(
            row(
                sample,
                g.mode,
                f'{g.left}:{g.right}',
                len(d.counted),
                csv(d.show) or '–',
                f'{b.start8}/{b.start9} → {after}/{b.start9}',
                ready,
                d.after,
            )
        )
    return [
        '## 同一份四人名單',
        '',
        '[four 排格](room-slots.md)，A 是本機，I+4752=6，已取 A 的名單狀態；開始欄為 v8/v9，內為 831840 返回時，外為 829260 這段之後。圖格只算逐格 v9(1)，不含最後六格；– 表示無這次要求，不代表舊值是 0。',
        *lines,
        '',
        '- `all` 取 F 開、四人都是 1。`missing` 把 B 改 0，`two` 把 D 改 2。`noSprites` 只改 I+5708=1，`wide` 只改 I+4760=2。`waiting` 改 S+1853，`hidden` 改 I+6604=1。最後一例是**啟用 1、顯示 0**。',
        '- `marked` 和 `onlyAB` 都標記 C、D。兩者仍在畫面格中，但[未標人數](room-members.md)只有 1:1。四人都為 1 反而不過；只讓 A、B 為 1 才過。`oneMark` 只標 D 且 D 狀態 0，總數對得上也會因不平手而不過。',
        '- `guest / cancel` 取 chief=0，A 狀態分別為 0、1。`second` 取 2。`force` 取 M=4 四人全 0，末段仍有六個圖格要求；`extra` 同模式四人全 1 但 I+5708=1，最後的計數是 10，並非十人。',
        '',
        '## 返回上一層還有一次寫入',
        '',
        '若從 [4010](room-settings.md) 經 `81306F → 82BA60`、`81307A → 829260` 回來，`81319C` 還要再呼一次 `831840`。同取 `all` 條件不變時，開始的兩值依序是 **0/1 → 1/1 → 0/1**。不能把表中的 1/1 當成整段返回後的值。',
        '',
        '4010 尾端另看 S+1232（**不是 M**）等於 5、chief=0、F 開，`8132D6` 對取消準備呼 v8(0)。`room-button-writes.tsv` 還按分支列出 v41、[按鍵](room-actions.md)、[倒數](room-counter.md)與[結果](room-replies.md)等處對五個指標的寫點，不把各函式合成一次事件。',
    ]


def requested(c, blocks, fields):
    """Last v8/v9 requested per binding, only within the named groups and in that order."""
    groups = {key: sites for key, _, sites in GROUPS}
    writes = {}
    for block in blocks:
        for pc in groups[block]:
            ref, slot, value = setter(c, pc)
            require(value is not None and ref in FIELDS.values(), f'{pc:X}: named button literal')
            writes[ref, slot] = value
    return tuple(writes.get((FIELDS[name], slot)) for name in fields for slot in (8, 9))


def report(c, sc, routes, record, check):
    document(
        'ready',
        '準備狀態｜人數、計數、圖示、按鈕',
        (
            overlay(c, sc, routes, record),
            local(c, record),
            evidence(c, record),
            examples(record, c),
        ),
        check,
    )
