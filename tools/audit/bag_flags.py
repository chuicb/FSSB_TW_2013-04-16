"""PopupSkillBag compares two snapshots, not the five Room words. Cross-reference by Kind and No only."""

from collections import Counter

import dispatch
import shop_fields as sf
import wire
from catalog import skill_pack
from client import instructions, require, row, table
from clocks import number
from ui_calls import literal

TABLES = {
    'bag-masks': 'kind no array shopRow title key file packs hits bagOffset bit readShiftVA compareShiftVA roomMode roomBit testVA match',
}
# Kind, first No, inclusive last No, subtrahend before SHL, starting offset, initial OR, later OR
# (the PCs are the shifts, not the stores).
RANGES = (
    (2, 0, 31, 0, 536, 0x7C6675, 0x7C94EF),
    (2, 32, 63, 32, 540, 0x7C66AC, 0x7C9514),
    (3, 0, 31, 0, 548, 0x7C66F3, 0x7C95AF),
    (3, 32, 63, 32, 552, 0x7C672A, 0x7C95D4),
    (3, 64, 127, 63, 556, 0x7C6761, 0x7C95F9),
)


def bit(kind, no):
    """Offset and effective shift of a one bit. SHL r32,CL uses only the low five count bits."""
    for k, start, end, bias, off, _, _ in RANGES:
        if kind == k and start <= no <= end:
            return off, (no - bias) & 31
    return None


def snapshot(selected):
    masks = [0] * 6
    for kind, no in selected:
        pos = bit(kind, no)
        if pos is not None:
            offset, i = pos
            masks[(offset - 536) // 4] |= 1 << i
    return tuple(masks)


def changes(before, after):
    left, right = snapshot(before), snapshot(after)
    if left[:3] != right[:3]:
        return -1 if left[3:] != right[3:] else 1
    return 2 if left[3:] != right[3:] else 0


def verify_shifts(c):
    instructions(
        c,
        {
            0x7C5DFF: 'push 0xc',
            0x7C5E01: 'push 0',
            0x7C5E09: 'add eax, 0x218',
            0x7C5E0F: 'call 0xfe0cb8',
            0x7C5E17: 'push 0xc',
            0x7C5E19: 'push 0',
            0x7C5E21: 'add ecx, 0x224',
            0x7C5E28: 'call 0xfe0cb8',
            0x7C6641: 'movzx eax, byte ptr [ebp - 0x1b3]',
            0x7C6648: 'cmp eax, 1',
            0x7C664B: 'jne 0x7c677b',
            0x7C6658: 'cmp ecx, 2',
            0x7C6664: 'cmp edx, 0x20',
            0x7C6667: 'jge 0x7c6691',
            0x7C6698: 'cmp eax, 0x3f',
            0x7C669B: 'jg 0x7c66c6',
            0x7C66D2: 'cmp edx, 3',
            0x7C66E2: 'cmp eax, 0x20',
            0x7C66E5: 'jge 0x7c670f',
            0x7C6716: 'cmp edx, 0x3f',
            0x7C6719: 'jg 0x7c6746',
            0x7C674D: 'cmp eax, 0x7f',
            0x7C6750: 'jg 0x7c677b',
            0x7C9441: 'push 0xc',
            0x7C9443: 'push 0',
            0x7C9445: 'lea eax, [ebp - 0x24]',
            0x7C9449: 'call 0xfe0cb8',
            0x7C9451: 'push 0xc',
            0x7C9453: 'push 0',
            0x7C9455: 'lea ecx, [ebp - 0x14]',
            0x7C9459: 'call 0xfe0cb8',
            0x7C94CE: 'movzx ecx, byte ptr [eax + 0x11]',
            0x7C94D2: 'cmp ecx, 1',
            0x7C94D5: 'jne 0x7c951c',
            0x7C94DE: 'cmp eax, 0x20',
            0x7C94E1: 'jge 0x7c94f9',
            0x7C9500: 'cmp ecx, 0x3f',
            0x7C9503: 'jg 0x7c951c',
            0x7C958E: 'movzx eax, byte ptr [edx + 0x11]',
            0x7C9592: 'cmp eax, 1',
            0x7C9595: 'jne 0x7c9601',
            0x7C959E: 'cmp edx, 0x20',
            0x7C95A1: 'jge 0x7c95b9',
            0x7C95C0: 'cmp ecx, 0x3f',
            0x7C95C3: 'jg 0x7c95de',
            0x7C95E5: 'cmp edx, 0x7f',
            0x7C95E8: 'jg 0x7c9601',
            0x7C9634: 'cmp dword ptr [ebp - 0x38], 3',
            0x7C9643: 'mov ecx, dword ptr [edx + ecx*4 + 0x218]',
            0x7C964A: 'cmp ecx, dword ptr [ebp + eax*4 - 0x24]',
            0x7C9650: 'mov dword ptr [ebp - 4], 1',
            0x7C9660: 'mov edx, dword ptr [eax + edx*4 + 0x224]',
            0x7C9667: 'cmp edx, dword ptr [ebp + ecx*4 - 0x14]',
            0x7C966D: 'mov dword ptr [ebp - 0x30], 1',
            0x7C9674: 'jmp 0x7c962b',
            0x7C9676: 'cmp dword ptr [ebp - 4], 0',
            0x7C967A: 'je 0x7c9692',
            0x7C967C: 'cmp dword ptr [ebp - 0x30], 0',
            0x7C9680: 'je 0x7c9689',
            0x7C9682: 'or eax, 0xffffffff',
            0x7C9689: 'mov eax, 1',
            0x7C9692: 'cmp dword ptr [ebp - 0x30], 0',
            0x7C9696: 'je 0x7c969f',
            0x7C9698: 'mov eax, 2',
            0x7C969F: 'xor eax, eax',
        },
    )
    # Extract *both* subtractions and destinations rather than inferring one from the other.
    for fn, column in ((0x7C6430, 5), (0x7C9420, 6)):
        code = c.asm(fn)
        shifts = [(i, pc, a) for i, (pc, o, a) in enumerate(code) if o == 'shl' and a.endswith(', cl')]
        for (i, pc, arg), r in zip(shifts, RANGES, strict=True):
            kind, _, _, bias, off, *_ = r
            reg = arg.split(', ')[0]
            require(pc == r[column] and code[i - 1][1:] == ('mov', reg + ', 1'), f'{pc:X} mask')
            j = i - 2
            if bias:
                require(code[j][1:] == ('sub', f'ecx, {bias:#x}'), f'{pc:X} bit bias')
                j -= 1
            source = code[j][2]
            require(
                code[j][1] == 'movzx'
                and source.startswith('ecx, byte ptr ')
                and source.endswith('0x1b2]' if column == 5 else '0x12]'),
                f'{pc:X} No',
            )
            if column == 5:
                load, store = i + 2, i + 4
                base = f'+ {off:#x}]'
            else:
                load, store = i + 1, i + 2
                base = sf.frame(off - (572 if kind == 2 else 568))
            require(
                code[load][1] == 'or'
                and code[load][2].startswith(reg + ', ')
                and code[load][2].endswith(base)
                and code[store][1] == 'mov'
                and code[store][2].endswith(base + ', ' + reg),
                f'{pc:X} mask storage',
            )


def apply(c):
    require(
        dispatch.factory(c)[3] == 'CInterfaceLayer_Room'
        and c.u32(c.vt[dispatch.factory(c)[3]] + 160) == 0x82DBC0,
        'Room v40',
    )
    calls, _ = dispatch.walk(c, 0x82DBC0, 1 << 25)
    hit = sf.sent(c, 0x82F25A, 6147, 591118, None)
    local = [(pc, w) for pc, w in wire.reads(c, 0x82DBC0, 2) if 0x82EFEF <= pc < hit.va]
    require(local == [(0x82F013, '↻1'), (0x82F041, '↻2'), (0x82F0D3, '↻1')], 'Room:25 copies')
    require(
        (hit.va, wire.SEND, 0) in calls
        and hit.fields == ','.join(w for _, w in local)
        and 'case 25:' in c.lines[591076],
        'Room:25',
    )
    instructions(
        c,
        {
            0x7C975B: 'push 3',
            0x7C976B: 'mov eax, dword ptr [edx + 0x2c]',
            0x7C976E: 'call eax',
            0x7C979B: 'mov ax, word ptr [edx + 0x118]',
            0x7C97AF: 'mov dx, word ptr [ecx + 0x11c]',
            0x7C97C0: 'call 0x7c9420',
            0x7C97CB: 'cmp dword ptr [ebp - 0x2030], 0',
            0x7C97D2: 'jne 0x7c97ec',
            0x7C97DB: 'push 3',
            0x7C97E0: 'call 0x596190',
            0x7C97E5: 'jmp 0x7c9e7d',
            0x7C97EC: 'cmp dword ptr [ebp - 0x2030], 1',
            0x7C97F5: 'or ecx, 0xffffffff',
            0x7C97F8: 'mov word ptr [ebp - 0x20], cx',
            0x7C97FE: 'cmp dword ptr [ebp - 0x2030], 2',
            0x7C9807: 'or edx, 0xffffffff',
            0x7C980A: 'mov word ptr [ebp - 0x202c], dx',
            0x7C982F: 'cmp dword ptr [ebp - 0x18], 2',
            0x7C984A: 'mov byte ptr [ebp - 0x2036], 2',
            0x7C98DB: 'push 1',
            0x7C98EB: 'call 0xfe0cc4',
            0x7C9902: 'push 2',
            0x7C9912: 'call 0xfe0cc4',
            0x7C9943: 'mov byte ptr [ebp - 0x2037], 3',
            0x7C99D4: 'push 1',
            0x7C99E4: 'call 0xfe0cc4',
            0x7C99FB: 'push 2',
            0x7C9A08: 'call 0xfe0cc4',
            0x7C9A27: 'movsx edx, word ptr [ebp - 8]',
            0x7C9A2D: 'je 0x7c9a38',
            0x7C9A33: 'cmp eax, -1',
            0x7C9A38: 'jmp 0x7c9826',
            0x7C9A46: 'jne 0x7c9ad5',
            0x7C9A85: 'je 0x7c9ad5',
            0x7C9ACC: 'jne 0x7c9ad0',
            0x7C9AD5: 'jmp 0x7c9826',
            0x7C9A8A: 'movzx eax, byte ptr [edx + 0x11]',
            0x7C9A8E: 'cmp eax, 1',
            0x7C9A93: 'push 1',
            0x7C9A98: 'add ecx, 0x12',
            0x7C9AA3: 'call 0xfe0cc4',
            0x7C9ABE: 'sub cx, 1',
            0x7C9AF0: 'push 0x19',
            0x7C9AFA: 'mov eax, dword ptr [edx + 0xa0]',
            0x7C9B00: 'call eax',
            0x7C9B09: 'push 3',
            0x7C9B0E: 'call 0x596190',
            0x7C9B34: 'push 3',
            0x7C9B39: 'call 0x596190',
            0x7C9B5F: 'push 3',
            0x7C9B64: 'call 0x596190',
            0x82F0A3: 'movsx ecx, word ptr [ebp + eax*2 - 0xa250]',
            0x82F0AB: 'cmp dword ptr [ebp - 0xa24c], ecx',
            0x82F0B1: 'jge 0x82f0ec',
            0x82F1EA: 'movsx ecx, word ptr [ebp + eax*2 - 0xa250]',
            0x82F1F2: 'cmp dword ptr [ebp - 0xa24c], ecx',
            0x82F1F8: 'jge 0x82f233',
            0x82EFEF: 'cmp dword ptr [ebp - 0xa244], 2',
            0x82F078: 'cmp ecx, -1',
            0x82F136: 'cmp dword ptr [ebp - 0xa244], 2',
            0x82F1BF: 'cmp ecx, -1',
        },
    )


def icons(c):
    for pc, name in ((0x7C81DD, 'skill'), (0x7C8209, 's%d.png'), (0x7C8241, 'skill%d')):
        require(literal(c, sf.at(c, pc, 'push')) == name, 'bag icon lookup')
    instructions(
        c,
        {
            0x7C81F1: 'movzx ecx, byte ptr [eax]',
            0x7C81F4: 'imul ecx, ecx, 0x2710',
            0x7C81FD: 'movzx eax, byte ptr [edx + 2]',
            0x7C8201: 'lea ecx, [ecx + eax + 0x3e8]',
            0x7C821D: 'movzx ecx, byte ptr [eax + 2]',
            0x7C8225: 'movzx eax, byte ptr [edx]',
            0x7C822F: 'call 0x5f6da0',
            0x7C8237: 'cmp dword ptr [ebp - 0x64], 1',
            0x7C841F: 'call 0xc46080',
            0x5F6DA7: 'cmp dword ptr [0x11b6934], 0',
            0x5F6DAE: 'je 0x5f6df2',
            0x5F6DB6: 'cmp dword ptr [ebp + 0xc], 0x34',
            0x5F6DC2: 'cmp dword ptr [ebp + 0xc], 0x4c',
            0x5F6DC8: 'mov eax, 3',
            0x5F6DD7: 'cmp dword ptr [ebp + 0xc], 0x28',
            0x5F6DE3: 'cmp dword ptr [ebp + 0xc], 0x40',
            0x5F6DE9: 'mov eax, 2',
            0x5F6DF8: 'cmp dword ptr [ebp + 0xc], 0x34',
            0x5F6E04: 'cmp dword ptr [ebp + 0xc], 0x4c',
            0x5F6E0A: 'mov eax, 3',
            0x5F6E19: 'cmp dword ptr [ebp + 0xc], 0x29',
            0x5F6E25: 'cmp dword ptr [ebp + 0xc], 0x40',
            0x5F6E2B: 'mov eax, 2',
            0x5F6E32: 'mov eax, 1',
        },
    )


def mask_rows(shop, decoded, available, record):
    counts = Counter()
    missing = []
    rows = []
    for kind, group, count in ((2, 'S', 64), (3, 'F', 84)):
        for no in range(count):
            title_line, title = shop.get((kind, no), (None, ''))
            key = 10000 * kind + no + 1000
            file = f's{key}.png'
            packs = list(dict.fromkeys(skill_pack(kind, no, flag) for flag in (False, True)))
            hits = [p for p in packs if p + '/' + file in available]
            if title_line and len(hits) != len(packs):
                missing.append(group + str(no))
            offset, b = bit(kind, no)
            ((_, _, _, _, _, read, compare),) = (r for r in RANGES if r[4] == offset)
            mode = no // 32 + (3 if kind == 2 else 0)
            room = decoded[mode].get(no)
            match = 'absent' if not room else 'same' if b == room.bit else 'different'
            counts[match] += 1
            test = f'{room.test:X}' if room else ''
            record(
                'bag-masks',
                kind,
                no,
                group,
                title_line,
                title,
                key,
                file,
                ' '.join(packs),
                ' '.join(hits),
                offset,
                b,
                f'{read:X}',
                f'{compare:X}',
                mode,
                room.bit if room else None,
                test,
                match,
            )
            if (kind, no) in (
                (2, 0),
                (2, 24),
                (2, 40),
                (2, 42),
                (2, 46),
                (3, 24),
                (3, 63),
                (3, 64),
                (3, 69),
                (3, 74),
                (3, 83),
            ):
                rows.append(
                    row(
                        group + str(no),
                        title_line or '—',
                        title or '—',
                        file,
                        ' / '.join(hits) or '—',
                        f'+{offset}:{b}',
                        f'{read:X} / {compare:X}',
                        f'{mode}:{room.bit} @ {test}' if room else '—',
                    )
                )
    return rows, counts, missing


def summary(c, sc, shop, decoded, record):
    verify_shifts(c)
    icons(c)
    apply(c)
    rows, counts, missing = mask_rows(shop, decoded, sc.digests, record)
    require(counts == {'same': 126, 'different': 17, 'absent': 5} and len(missing) == 8, 'bag vs Room')
    return [
        '## 套用前的兩份遮罩',
        '',
        '`7C4F70` 清畫面 +536、+548 各 12 B。`7C6430` 只為狀態 1 的記錄以 OR 置位；`7C9420` 另清兩份暫存，由節點 +17=1 的 +18 重建。下表左右分別是**接收時留下的快照**和**按套用時重算**的移位指令。比較中沒有用到名稱或費用。',
        '',
        'Kind 2 用 +536、+540；Kind 3 用 +548、+552、+556。前兩段各看 No 0…31、32…63。Kind 3 的第三段（64…127）在兩支函式都是 **No−63**，不是 No−64：`7C6759 / 7C95F1`。x86 的 `shl r32, cl` 只用位移量低五位，不能把這段當成 64 個獨立的旗標。',
        '',
        f'按[場上展開](skill-flags.md)的 148 個槽取同號對照，{counts["same"]} 個段內 bit 相同，{counts["different"]} 個不同（F64…83 有展開的那些），另 {counts["absent"]} 個在 `5B9560` 沒測。Room 欄是 mode:bit，非畫面位移。**F74** 的背包 bit 11、Room mode 2 bit 10；不能複製這份快照當名單。',
        *table('同號', '商店行', '標題', '+1000 圖', '預測且有檔', '背包:bit', '收 / 重算', 'Room 展開'),
        *rows,
        '',
        f'`bag-masks.tsv` 記錄每槽的預測與命中。`7C8209` 取 `s%d.png`，`7C822F → 5F6DA0` 選包。{len(shop)} 個商店鍵中，{len(shop) - len(missing)} 個在兩種 `11B6934` 取值下都可定位；其餘為 {"、".join(missing)}。S40 的兩個候選包都有此名。表內沒商店行仍可按號試算；有行但名稱空白也不補名。未見此檔不等於執行失敗。',
        '',
        '### button_apply 並不把快照交回 Room',
        '',
        'v10 `7C96B0` L546464–546546。`7C97C0` 取 `7C9420` 的比較結果，按**每組三個 DWORD** 是否有不同分四路。這是變更偵測，不比較清單次序。',
        *table('Kind 2', 'Kind 3', '比較結果', '後續'),
        *[
            row(
                '變' if a else '同',
                '變' if b else '同',
                changes((), [(k, 24) for k, d in ((2, a), (3, b)) if d]),
                desc,
            )
            for a, b, desc in (
                (0, 0, '不走命令 25'),
                (1, 0, 'Kind 3 的數量改 −1'),
                (0, 1, 'Kind 2 的數量改 −1'),
                (1, 1, '兩份都保留'),
            )
        ],
        '',
        '`7C979B / 7C97AF` 先取 +280、+284 的低 WORD；不是又走過一次清單計數。局部命令按 2 再 3，每組一個 Kind、一個有號 WORD；0 和 −1 不取 No，否則有資料時循節點 +17=1 取 +18 的單一 byte，直到計數用完或走到尾。**不是 6 個 DWORD，也不帶加成與技能點。**',
        '',
        '`7C975B` 找工廠 3，`7C9AF0 / 7C9B00` 交 Room v40 本機命令 25。`82DBC0` L591076–591120 以 `82F013 / 82F041 / 82F0D3` 重讀兩組再分別寫入。兩組筆數與節點相符時，讀取進度是 `6 + 兩個正數量之和` B（0、−1 各算 0）。`82F25A` 是主線 `6147` 的一個[送點](primary-send.md)，不是 6146 的解碼器。此處只追這一條 UI 路徑，不推論伺服器回覆。',
        '',
        '不論兩組相同直接離開、交完命令 25、按 #6 取消、或按 #4 退出，四支都會給 `596190` 操作 3（`7C97E0 / 7C9B0E / 7C9B39 / 7C9B64`）。**同一個關閉動作既不證明已儲存，也不證明已恢復先前的技能點。**',
    ]


def pivot_example(c, idx, motions, previews, sites):
    """Cross-reference F74 by slot, then check the other exit of the earlier S24 example.

    This starts on the court side. Do not infer a conversion of the UI's
    snapshot into Room words, or that the caller reaches this branch.
    """
    require('v15 = 180.0;' in c.lines[183925] and 'v15 > 12.0' in c.lines[183926], 'pivot distance in C')
    instructions(
        c,
        {
            0x4CDE39: 'je 0x4cde6d',
            0x4CDE4D: 'je 0x4cde6d',
            0x4CDE64: 'je 0x4cde6d',
            0x4B0ACE: 'call 0x5813c0',
            0x4B0AEA: 'fld dword ptr [0x107e6c8]',
            0x4B0AF0: 'fstp dword ptr [ebp - 0x20]',
            0x4B0B55: 'call 0x53a560',
            0x4B0B5A: 'fstp dword ptr [ebp - 8]',
            0x4B0B60: 'cmp dword ptr [ecx + 0x594], 5',
            0x4B0B67: 'jne 0x4b0b95',
            0x4B0B6C: 'cmp dword ptr [edx + 0x5f4], 0x2b',
            0x4B0B73: 'je 0x4b0b95',
            0x4B0B75: 'fld dword ptr [ebp - 8]',
            0x4B0B78: 'fcomp qword ptr [0x107e660]',
            0x4B0B80: 'test ah, 0x41',
            0x4B0B83: 'je 0x4b0b95',
            0x4B0B85: 'fld dword ptr [ebp - 8]',
            0x4B0B88: 'fcomp qword ptr [0x107a3b8]',
            0x4B0B90: 'test ah, 5',
            0x4B0B93: 'jp 0x4b0b9c',
            0x4B0B95: 'xor al, al',
            0x4B0BB6: 'fld dword ptr [ebp - 0x20]',
            0x4B0BD0: 'call 0x4cc2f0',
            0x4A69B7: 'cmp dword ptr [ebp - 0x3c], 0',
            0x4A69BB: 'jle 0x4a6b94',
            0x4A69C1: 'movzx ecx, byte ptr [ebp - 0x3d]',
            0x4A69C7: 'jne 0x4a69cf',
            0x4A69C9: 'mov byte ptr [ebp - 0x76], 5',
            0x4A69CD: 'jmp 0x4a69d5',
            0x4A69D5: 'mov byte ptr [ebp - 0x75], 0x58',
            0x4A6A0B: 'movzx eax, byte ptr [ebp - 0x76]',
            0x4A6A0F: 'push eax',
            0x4A6A1D: 'fstp dword ptr [ebp - 0x14]',
            0x4A6A59: 'movzx ecx, byte ptr [ebp - 0x75]',
            0x4A6A5D: 'push ecx',
            0x4A6A6B: 'fstp dword ptr [ebp - 0x18]',
            0x4A6AF0: 'fldz',
            0x4A6AF2: 'fstp dword ptr [ebp - 0x44]',
            0x4A6AFB: 'fadd dword ptr [ebp - 0x18]',
            0x4A6AFE: 'fsub dword ptr [ebp - 0x14]',
            0x4A6B8A: 'call 0x5137e0',
            0x4A6BD0: 'mov byte ptr [ebp - 0x77], 1',
            0x4A6BD6: 'mov byte ptr [ebp - 0x77], 2',
            0x4A6C87: 'movzx ecx, byte ptr [ebp - 0x77]',
            0x4A6C8B: 'push ecx',
        },
    )
    require(
        number(c, 0x107E6C8, 'f') == 180 and number(c, 0x107E660) == 12 and number(c, 0x107A3B8) == 5,
        'pivot constants',
    )
    queries = {q.va: q for q in sites if q.fn == 0x4A6430}
    for pc, event, group, line in (
        (0x4A6A18, 'PassIn', 7, 179493),
        (0x4A6A66, 'PassOut', 9, 179497),
        (0x4A6C94, 'PassOut', 9, 179457),
    ):
        q = queries[pc]
        require((q.event, q.group, q.number) == (event, group, None) and line in q.lines, f'{pc:X}: pivot')
    (preview,) = previews['D3', 74]
    (man,) = idx.hits('man', preview.name, False)
    (front,), (right,), (receiver,) = (motions[k] for k in ((9, 88), (9, 90), (7, 5)))
    require(preview.name == right.name != front.name and not man.events, 'F74 preview')
    rows = []
    for group in ('M', 'F'):
        (out,), (other,), (into,) = (idx.get(group, m.name) for m in (front, right, receiver))
        release = out.event_time('PassOut')
        catch = into.event_time('PassIn')
        require(release is not None and release == other.event_time('PassOut') and catch is not None, group)
        rows.append(
            row(
                group, out.key, other.key, f'{release:.6f}', into.key, f'{catch:.6f}', f'{release - catch:+.6f}'
            )
        )
    return [
        '',
        '## 閃電傳球：預覽名和場上查時用的名字',
        '',
        '從另一端查 [S24 傳球實例](../gameplay.md#實例行進間快速傳球) 的分岔。L198204–198206 先設 3，`11B6A30` 非零、場上 F74（`4CDE44`，球員 +810）非零、`4B0AA0` 回真，才在 `4CDE66` 改成 7。這裡沒有直接讀技能背包。',
        '',
        '**L183925 的 `v15 = 180.0` 不能代進下一行。** `4B0B55 → 53A560` 回傳的平面距離才進 EBP−8；180 存在 EBP−20h，稍後用於 `4CC2F0`。對有限值，`4B0B60…4B0B95` 要求角色 +1428 等於 5、+1524 不等於 43、距離在 5…12（含）。之前的 `5813C0` 和之後 L183928–183950 的條件也要另查。',
        '',
        f'再假設走到 `4A6430` 的 a3=7、v169>0、v168=0。`4A6A18` 先查 `7:5` 的 PassIn，`4A6A66` 後查 `9:88` 的 PassOut（`4A69D5` 寫 0x58，即 88）。後者是 `{front.name}`，而 Kind 3、No 74 預覽 D 在 `{preview.va:X}` 選 `{preview.name}`，對到的是 **9:90**。預覽人物段 `{man.key}` 有 {man.frames} 幀、沒有事件。',
        '',
        '`4A6AFB / 4A6AFE` 加出手、減接球。下表以秒計，兩次查詢的共同常數相抵，不含原值和捨入。中間的 9:90 只作同名對照，兩個出手段的時間相同。若 v169≤0 則走 `4A6B94`，`4A6C94` 查的是 `9:1` 或 `9:2`。通用 `event-calls.tsv` 對變數仍留空，不能按預覽補上 90。',
        *table('清單', '9:88', '9:90 對照', '兩者 PassOut', '7:5', 'PassIn', '差'),
        *rows,
    ]
