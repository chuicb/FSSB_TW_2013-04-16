"""Result's two level writers, notification branches and local PopupLevelup projections."""

from itertools import product
from typing import NamedTuple

import result_cursor as cursor
import result_ui
import wire
from client import instructions, publish, require, row, table
from clock_hud import atlas
from clocks import number, primary_reads
from result_values import text_field
from ui_calls import literal, literal_lookups, panel_at

POPUP = 'ui_result/popup_levelup.bml'
TITLE = 'vartexgroup_levelup_title'
VALUE = 'vartexgroup_levelup_value'
TABLES = {
    'level-tests': 'variant A initial new limit flag9FC max upper time readLevel earlyStore atTick noticeBefore inWindow action noticeAfter lateStore final',
    'level-tiles': 'panel pairIndex x y id child destination targetRect request sourceRect',
}


class Level(NamedTuple):
    early: bool
    at_tick: int
    notice: bool
    active: bool
    action: str
    after: bool
    late: bool
    final: int


def project(ex, a, old, new, limit, enabled, maximum, upper, elapsed):
    """Independent examples. T=1, valid manager, first update of this branch, no intervening writes."""
    read = a != 0
    require(read == (new is not None) == (upper is not None) == (limit is not None), 'A fields')
    early = a == 1 and not ex
    at_tick = new if early else old
    notice = bool(read and enabled and new > limit)
    threshold = upper if read else 0  # +1740 cleared before either roster arm
    active = 2.5 <= elapsed < 5 and at_tick < 45 and (threshold >= maximum if ex else threshold > maximum)
    action = '—'
    if active:
        action = '頻道提示' if notice else '79:0' if ex else '本頁'
    late = a == 1
    return Level(
        early, at_tick, notice, active, action, notice and not (active and ex), late, new if late else at_tick
    )


def examples(record):
    shown = []
    fields = [(0, None, None, None)] + [
        (a, new, 43, upper) for a, new, upper in product((1, 2), (44, 45), (100, 150))
    ]
    for ex, (a, new, limit, upper), flag, t in product((False, True), fields, (0, 1), (2, 3, 5)):
        x = project(ex, a, 43, new, limit, flag, 100, upper, t)
        mode = 'Ex' if ex else '一般'
        record(
            'level-tests',
            mode,
            a,
            43,
            new,
            limit,
            flag,
            100,
            upper,
            t,
            int(a != 0),
            *(int(v) if isinstance(v, bool) else v for v in x),
        )
        if t == 3 and (a, new, flag, upper) in {
            (1, 45, 0, 150),
            (1, 44, 0, 100),
            (2, 44, 0, 150),
            (1, 44, 1, 150),
        }:
            shown.append(
                row(
                    mode,
                    a,
                    new,
                    flag,
                    upper,
                    int(x.early),
                    x.at_tick,
                    x.action,
                    int(x.after),
                    int(x.late),
                    x.final,
                )
            )
    require(len(shown) == 8, 'level examples')
    return shown


def requests(popup, i, x, y):
    """C415F0 arguments, not glyphs. x and y have already been sign-extended."""
    require(i >= 0 and all(-32768 <= v < 32768 for v in (x, y)), 'level pair')
    yield TITLE, i, x + 1
    if not popup:
        yield VALUE, 2 * i + 1, y + 1
        return
    n = y + 1
    tens = abs(n) // 10 * (-1 if n < 0 else 1)
    yield VALUE, 2 * i + 1, n - 10 * tens
    if tens > 0:
        yield VALUE, 2 * i, tens + 1


def compare_layouts(c, layouts):
    rows = []
    for fn, index, locals_ in (
        (cursor.PRIMARY, 58, (-241, -268, -264, -272, -260)),
        (cursor.LOCAL, 44, (-61, -76, -72, -80, -68)),
    ):
        reads, graph = layouts[fn]
        block = reads[index : index + 10]
        a, limit, n, x, y = locals_
        offsets = (1724, 1732, 1736, a, 1740, 1620, limit, n, x, y)
        require(
            [v.offset for v in block] == list(offsets)
            and [v.width for v in block] == [4, 4, 4, 1, 4, 4, 4, 4, 2, 2],
            f'growth {fn:X}',
        )
        for gate in range(3):
            case = cursor.Case(1 if fn == cursor.PRIMARY else 9, 1, 1, 0, gate, 2 if gate else 0)
            copies = cursor.path(case, reads, graph)
            require(
                [q for q in copies if q in block] == (block + block[-2:] if gate else block[:4]),
                f'growth gate {gate}',
            )
        rows.append(row(f'{fn:X}', *(f'{v.pc:X}' for v in block)))
    instructions(
        c,
        {
            0x800EDB: 'jge 0x800ef5',
            0x800EEF: 'mov dword ptr [eax + 0x6bc], edx',
            0x7FED7D: 'jge 0x7fed97',
            0x7FED91: 'mov dword ptr [edx + 0x6bc], ecx',
            0x7FF588: 'mov dword ptr [ecx + 0x6cc], 0',
            0x7FE2AD: 'mov dword ptr [ecx + 0x6cc], 0',
            0x800F4C: 'movzx eax, byte ptr [ebp - 0xf1]',
            0x7FEDEB: 'movzx edx, byte ptr [ebp - 0x3d]',
            0x800F59: 'mov dword ptr [ecx + 0x6d4], eax',
            0x7FEDF5: 'mov dword ptr [eax + 0x6d4], edx',
            0x800F65: 'mov byte ptr [edx + 0x6d8], 0',
            0x7FEE01: 'mov byte ptr [ecx + 0x6d8], 0',
            0x800F91: 'mov dword ptr [ecx + 0x6d0], eax',
            0x7FEE2D: 'mov dword ptr [eax + 0x6d0], edx',
            0x800FDF: 'mov dword ptr [ebp - 0x10c], 0x2d',
            0x7FEE7B: 'mov dword ptr [ebp - 0x4c], 0x2d',
            0x801007: 'cmp dword ptr [0x11b69fc], 0',
            0x80100E: 'je 0x801031',
            0x801016: 'mov edx, dword ptr [ecx + 0x654]',
            0x80101C: 'cmp edx, dword ptr [ebp - 0x10c]',
            0x801022: 'jle 0x801031',
            0x80102A: 'mov byte ptr [eax + 0x6d8], 1',
            0x7FEE9D: 'cmp dword ptr [0x11b69fc], 0',
            0x7FEEB2: 'cmp ecx, dword ptr [ebp - 0x4c]',
            0x7FEEB5: 'jle 0x7feec4',
            0x7FEEBD: 'mov byte ptr [edx + 0x6d8], 1',
            0x8010E2: 'movsx ecx, word ptr [ebp - 0x104]',
            0x8010EA: 'movsx edx, word ptr [ebp - 0x110]',
            0x8010F8: 'call 0x7fcea0',
            0x7FEF5E: 'call 0x7fcea0',
            0x7FEF4E: 'movsx eax, word ptr [ebp - 0x44]',
            0x7FEF53: 'movsx ecx, word ptr [ebp - 0x50]',
            0x7FCEB8: 'add edx, 0x738',
            0x7FCEE0: 'call 0x805040',
            0x8050A6: 'add eax, 1',
            0x8050AC: 'mov dword ptr [ecx + 4], eax',
            0x801102: 'cmp dword ptr [0x11b6a90], 0',
            0x801109: 'je 0x8012c6',
            0x801208: 'cmp dword ptr [edx + 0x6f4], 0',
            0x801349: 'mov edx, dword ptr [eax + 0x5c]',
            0x80135A: 'add eax, 0x588',
            0x801371: 'add edx, 0x9c0',
            0x80120F: 'je 0x8012c6',
            0x80128F: 'mov eax, dword ptr [edx + 0x5c]',
            0x8012A0: 'add ecx, 0xfd8',
            0x8012AC: 'je 0x8012c6',
            0x8012BA: 'mov ecx, dword ptr [eax + 0x6f8]',
            0x8012C0: 'mov dword ptr [edx + 0x17c], ecx',
        },
    )
    primary = layouts[cursor.PRIMARY][0]
    require(
        [(v.pc, v.offset) for v in (primary[74], primary[78])] == [(0x801264, 1784), (0x801378, 3912)],
        'Fame/BP',
    )
    return rows


def verify_level(c):
    require(c.xrefs({0x7FCEA0})[0x7FCEA0] == [0x7FD997, 0x7FEF5E, 0x8010F8, 0x9506FD], 'level pair callers')
    for cls, slots in [
        ('Result', {41: 0x7F1EB0, 42: 0x7F43C0, 50: 0x7F9A60}),
        ('PopupLevelup', {40: 0x7AA5E0, 41: 0x7AA6A0, 50: 0x7AA870}),
    ]:
        vt = c.vt['CInterfaceLayer_' + cls]
        require(all(c.u32(vt + 4 * i) == fn for i, fn in slots.items()), cls)
    instructions(
        c,
        {
            0x7F1EE9: 'cmp dword ptr [eax + 0x630], 1',
            0x7F1EF0: 'jne 0x7f1f0f',
            0x7F1EF2: 'cmp dword ptr [0x11b6890], 1',
            0x7F1EF9: 'jne 0x7f1f0f',
            0x7F1F05: 'call 0x8021a0',
            0x7F1F0A: 'jmp 0x7f4333',
            0x7F2087: 'mov dword ptr [edx + 0x72c], 0',
            0x802217: 'mov dword ptr [edx + 0x72c], 0',
            0x7F42C5: 'cmp dword ptr [eax + 0x6d4], 1',
            0x7F42CC: 'jne 0x7f430b',
            0x7F42E8: 'mov eax, dword ptr [edx + 0x5c]',
            0x7F42FF: 'mov eax, dword ptr [edx + 0x654]',
            0x7F4305: 'mov dword ptr [ecx + 0x108c], eax',
            0x7F43CC: 'cmp dword ptr [eax + 0x90], 0',
            0x7F43D3: 'je 0x7f446f',
            0x7F43DC: 'cmp dword ptr [ecx + 0x6d4], 1',
            0x7F43E3: 'jne 0x7f4413',
            0x7F43F9: 'mov edx, dword ptr [eax + 0x5c]',
            0x7F4407: 'mov edx, dword ptr [ecx + 0x654]',
            0x7F440D: 'mov dword ptr [eax + 0x108c], edx',
            0x7F9A75: 'cmp dword ptr [eax + 0x630], 1',
            0x7F9A7E: 'cmp dword ptr [0x11b6890], 1',
            0x7F9AB0: 'mov byte ptr [ebp - 1], 0',
            0x7F9AD9: 'mov edx, dword ptr [ecx + 0x108c]',
            0x7F9AE2: 'cmp dword ptr [ebp - 8], 0x2d',
            0x7F9AE8: 'mov byte ptr [ebp - 1], 1',
            0x7FA217: 'movzx edx, byte ptr [ebp - 1]',
            0x7FA6F7: 'mov byte ptr [ebp - 0xd], 0',
            0x7FA735: 'mov byte ptr [ebp - 0xd], 1',
            0x7FAFF5: 'movzx edx, byte ptr [ebp - 0xd]',
            0x7F9A94: 'call 0x7fa6b0',
            0x7F9AE6: 'jl 0x7f9aec',
            0x7FA726: 'mov edx, dword ptr [ecx + 0x108c]',
            0x7FA72F: 'cmp dword ptr [ebp - 0x14], 0x2d',
            0x7FA733: 'jl 0x7fa739',
            0x7F9EE1: 'fcomp qword ptr [0x107a898]',
            0x7F9EEC: 'jp 0x7fa1dc',
            0x7FA1F3: 'jp 0x7fa6a2',
            0x7FA917: 'jp 0x7fafba',
            0x7FAFD1: 'jp 0x7fba88',
            0x7FA1E8: 'fcomp qword ptr [0x107a3b8]',
            0x7FA205: 'mov ecx, dword ptr [edx + 0x6cc]',
            0x7FA20B: 'cmp ecx, dword ptr [eax + 0x6c8]',
            0x7FA211: 'jle 0x7fa6a2',
            0x7FA21D: 'jne 0x7fa6a2',
            0x7FA90C: 'fcomp qword ptr [0x107a898]',
            0x7FAFC6: 'fcomp qword ptr [0x107a3b8]',
            0x7FAFE3: 'mov ecx, dword ptr [edx + 0x6cc]',
            0x7FAFE9: 'cmp ecx, dword ptr [eax + 0x6c8]',
            0x7FAFEF: 'jl 0x7fb4fc',
            0x7FAFFB: 'jne 0x7fb4fc',
            0x7FA389: 'cmp dword ptr [ecx + 0x72c], 0',
            0x7FA398: 'mov dword ptr [edx + 0x72c], 1',
            0x7FA3FB: 'movzx ecx, byte ptr [eax + 0x6d8]',
            0x7FA404: 'jne 0x7fa500',
            0x7FB18C: 'jne 0x7fb378',
            0x7FB198: 'mov dword ptr [eax + 0x72c], 1',
            0x7FB1B1: 'je 0x7fb20a',
            0x7FB1B9: 'mov byte ptr [eax + 0x6d8], 0',
            0x7FA512: 'fdiv qword ptr [0x109eba0]',
            0x7FA52D: 'sub edx, dword ptr [ecx + 0x6bc]',
            0x7FB3A5: 'sub ecx, dword ptr [eax + 0x6bc]',
            0x7FA5D4: 'jg 0x7fa62d',
            0x7FA5EE: 'jl 0x7fa62d',
            0x7FB44E: 'jg 0x7fb4fc',
            0x7FB46C: 'jl 0x7fb4fc',
            0x7FB38A: 'fdiv qword ptr [0x109eba0]',
            0x7FB3BD: 'fidiv dword ptr [edx + 0x6c0]',
            0x7FA545: 'fidiv dword ptr [eax + 0x6c0]',
            0x7FA628: 'call 0x7fbdd0',
            0x7FB4B3: 'call 0x7fca60',
            0x7FB4F2: 'call 0x7fc770',
        },
    )
    require(
        number(c, 0x107A898) == 2.5
        and number(c, 0x107A3B8) == 5
        and number(c, 0x109EBA0) == 0.9500000476837158
        and number(c, 0x107E468) == 0.15000000596046448,
        'level timing',
    )
    require(not any('0x108c]' in s for _, _, s in c.asm(0x8021A0)), 'recheck Ex level write')


def popup(c, sc, record):
    instructions(
        c,
        {
            0x8023DC: 'movsx ecx, word ptr [eax + 0x4ea]',
            0x8023E5: 'jne 0x802789',
            0x8027AE: 'push 0x4f',
            0x8027C9: 'mov dword ptr [ecx + 0x730], eax',
            0x8027DC: 'push 1',
            0x8027E1: 'call 0x596190',
            0x802804: 'mov dword ptr [eax + 0xcc], ecx',
            0x7FB226: 'mov ecx, dword ptr [eax + 0x73c]',
            0x7FB23E: 'push 4',
            0x7FB24E: 'call 0xfe0cc4',
            0x7FB300: 'mov eax, dword ptr [edx + 8]',
            0x7FB303: 'mov ecx, dword ptr [edx + 0xc]',
            0x7FB312: 'push 8',
            0x7FB322: 'call 0xfe0cc4',
            0x7FB330: 'add ecx, 8',
            0x7FB354: 'push 0',
            0x7FB368: 'mov ecx, dword ptr [ecx + 0x730]',
            0x7FB370: 'mov eax, dword ptr [edx + 0xa0]',
            0x7FB376: 'call eax',
            0x7AA8FF: 'fld dword ptr [eax + 0xc8]',
            0x7AA82E: 'mov dword ptr [edx + 0xd0], 0',
            0x7AA5EC: 'mov dword ptr [eax + 0xd0], 1',
            0x7AA5FF: 'call 0x7aacc0',
            0x7AA68C: 'call 0x7aad50',
            0x7AA87C: 'cmp dword ptr [eax + 0xd0], 0',
            0x7FA42A: 'fdiv qword ptr [0x107e468]',
            0x7AA905: 'fdiv qword ptr [0x107e468]',
            0x7FA4C8: 'add ecx, 1',
            0x7FA4D3: 'call 0xc415f0',
            0x7FA4DE: 'add ecx, 1',
            0x7FA4E5: 'lea eax, [edx + edx + 1]',
            0x7FA4ED: 'call 0xc415f0',
            0x7AA98F: 'add edx, 1',
            0x7AA99A: 'call 0xc415f0',
            0x7AA9AB: 'add eax, 1',
            0x7AA9AF: 'mov ecx, 0xa',
            0x7AA9B4: 'idiv ecx',
            0x7AA9B6: 'push edx',
            0x7AA9BA: 'lea eax, [edx + edx + 1]',
            0x7AA9C2: 'call 0xc415f0',
            0x7AA9D6: 'idiv ecx',
            0x7AA9DF: 'jle 0x7aa9f6',
            0x7AA9E4: 'add edx, 1',
            0x7AA9EB: 'shl eax, 1',
            0x7AA9F1: 'call 0xc415f0',
            0xC4165D: 'call 0xc407f0',
            0xC40810: 'call 0xc409f0',
            0xC4081E: 'jge 0xc40826',
            0xC3B813: 'call 0xc63f20',
            0xC63F37: 'call 0xc691e0',
            0xC6923C: 'call 0xc69420',
            0xC69430: 'call 0xc69ca0',
            0xC694AE: 'call 0x562c00',
            0xC69D08: 'call 0x562c00',
            0x562C76: 'call 0xfe0ee0',
        },
    )
    require(wire.reads(c, 0x7AA5E0, 2) == [(0x7AA61B, '4'), (0x7AA650, '↻8')], 'Popup command')
    require(panel_at(c, 0x7AA6A0, 0x7AA76E) == POPUP, 'PopupLevelup panel')
    for fn, key in [
        (0x7AA6A0, 'button_levelup_OK'),
        (0x7AA870, 'button_levelup_ok'),
        (0x7F9A60, 'vartexture_levelup'),
    ]:
        require({key, TITLE, VALUE} <= {s for _, _, s in literal_lookups(c, fn)}, f'level controls {fn:X}')
    require(sc.interfaces[POPUP][3].findtext('id') == 'button_levelup_ok', 'button case')
    examples = []
    for path in (result_ui.BASE, result_ui.FULL, POPUP):
        items = {}
        for key, sources, targets in ((TITLE, 13, 12), (VALUE, 12, 24)):
            ((j, node),) = ((j, x) for j, x in enumerate(sc.interfaces[path]) if x.findtext('id') == key)
            _, rects, dest = atlas(node, sources, targets)
            items[key] = j, rects, dest
        require(items[VALUE][1] == ['312 322 0 0'] + [f'{x} 322 9 12' for x in range(202, 303, 10)], path)
        for i, x, y in [(0, 0, 2), (1, 3, 9), (2, 11, 10), (11, 7, 12)]:
            shown = []
            for key, slot, tile in requests(path == POPUP, i, x, y):
                child, rects, dest = items[key]
                src = rects[tile] if 0 <= tile < len(rects) else ''
                record('level-tiles', path, i, x, y, key, child, slot, dest[slot], tile, src)
                if key == VALUE:
                    shown.append(f'{slot} → {tile}（{src or "表外"}）')
            if path != result_ui.FULL:
                examples.append(row('79' if path == POPUP else '一般', i, x, y, x + 1, '、'.join(shown)))
    return examples


def messages(c, sc):
    require(primary_reads(c, 6056, 0x5ED4F2, 0x5ECBA0, [4, 4]) == [0x5ECBDA, 0x5ECBF8], '6056')
    instructions(
        c,
        {
            0x5ECBD6: 'lea edx, [ebp - 8]',
            0x5ECBF1: 'lea edx, [ebp - 0x114]',
            0x5ECC09: 'mov ecx, dword ptr [ebp - 0x114]',
            0x5ECC0F: 'push ecx',
            0x5ECC10: 'mov edx, dword ptr [ebp - 8]',
            0x5ECC13: 'push edx',
            0x5ECC34: 'call 0x9b9890',
            0x5ECC6A: 'call 0x5e9920',
            0x7FA3F0: 'call 0x5e9920',
            0x7FB200: 'call 0x5e9920',
        },
    )
    for pc, key in (
        (0x5ECC1F, 'T_MSG_LEVELUP_BONUS'),
        (0x7FA3C1, 'T_MSG_MAXLV_CHL'),
        (0x7FB1D1, 'T_MSG_MAXLV_CHL'),
    ):
        ((op, s),) = ((o, a) for v, o, a in c.asm(c.fn_at(pc)) if v == pc)
        require(op == 'push' and literal(c, s) == key, f'message {pc:X}')
    return (text_field(sc, k) for k in ('T_MSG_LEVELUP_BONUS', 'T_MSG_MAXLV_CHL'))


def report(c, sc, layouts, record, check):
    verify_level(c)
    (bl, bonus), (nl, notice) = messages(c, sc)
    rows = compare_layouts(c, layouts)
    tiles = popup(c, sc, record)
    publish(
        'advancement.md',
        [
            '# Result 的 Exp、等級與升級兩欄',
            '',
            '[判讀](../economy.md) · [兩支讀取器](result-layouts.md) · [條、總值與倒數](result-ui.md) · [大廳回填](balances.md)',
            '',
            '## 讀進來，不代表抄到角色',
            '',
            'Q 是 13.Result，info 是系統 v23 的回傳值。下表與 `result-copies.tsv` 共用複製點，T 非零才讀。前三個值進 Q+1724、1732、1736，欄名見 L571460、570828 的格式字串。Cur 小於 Min 時補到 Min，高於 Max 時此處不改。A 是 byte，`800F4C / 7FEDEB` 零擴展成 DWORD 寫 +1748。',
            *table('讀取器', 'Cur', 'Min', 'Max', 'A', '新上界', '新等級', '頻道比較值', 'n', 'x', 'y'),
            *rows,
            '',
            '- L571449–571492 / 570817–570860：A **非零**才令 Q+1744=Max，另讀新上界 → +1740、新等級 → +1620、頻道比較值、n、n 對。比較值的暫存先放 45，卻在比較之前被新值蓋掉；`11B69FC ≠ 0 且 新等級 > 頻道比較值` 才把剛清掉的 +1752 設 1。',
            '- 兩支均將 x、y 各由有號 word 擴成 DWORD，`8010F8 / 7FEF5E → 7FCEA0 → 805040` 插入 Q+1848，+1852 遞增。另有 `7FD997 / 9506FD` 呼叫此幫手，不能認定清單總是只含這 n 對。',
            '- 主線另有兩個不同時點的寫入：`11B6A90` 與 B 都非零，`801264 → Q+1784`，`info+4056` 非空時 `8012C0 → info+4436`。主線 T 非零讀完兩名與 +1792 後，`801378` **直接**讀 4 B 到 info+3912。不是把 Q+1796 加到餘額；本機那段沒有最後這筆。',
            '',
            '## 兩個寫點、一個顯示窗',
            '',
            '1. 一般 v41 `7F42C5…7F4305`：A **等於 1** 才把 Q+1620 抄到 info+4236；Ex（Q+1584=1 且 `11B6890=1`）`7F1F05 → 8021A0`，回來跳過此處。',
            '2. v50 的非中場分支：取更新後的累加量 `t = Q+1816` 處的值。**2.5 ≤ t < 5** 且當下 info+4236 **小於 45** 才往下看。一般要求 `新上界 > Max`（7FA211 的 `jle` 跳走），Ex 要求 `新上界 ≥ Max`（7FAFEF 的 `jl`）。這裡不再比 A。+1836 控制首次通知；+1752 非零時兩支都可要求頻道提示，Ex 另清 +1752。未設 +1752 時，一般在本頁畫，Ex 第一次可交 UI 79。',
            '3. v42 `7F43C0` L566290–566293：Q+144 非空且 A=1 又有 `7F440D` 的同值寫入，這裡不再分 Ex。若兩次之間有別的寫入，不能只看第一次。',
            '',
            '`level-tests.tsv`：獨立代入 v40 → v41 → v50 → v42，假設 T=1、info+4236 初值 43、頻道比較值 43、Max 100、指標有效、+1836 初值 0、欄位不被外部改寫。列出 t=3 的一部分；A=2 或兩上界相等的例子只供比較，不保證可達。早／晚欄記有無寫入。',
            *table('臂', 'A', '級', '9FC', '上界', '早', '更新時級', '提示臂', '剩 +1752', '晚', '末級'),
            *examples(record),
            '',
            '提示臂也會再算顯示比例。L568988–569007 / 569323–569342：以增量 D=Q+1728 非零為例，取 `min(1, (t−2.5)/約0.95 + (Max−Cur)/D)`，分別乘 D 和 Q+1796 再轉整數。Min ≤ Cur ≤ Max 時才到這幾個顯示呼叫，界值傳 +1744、+1740。**上界相等可進 Ex 不表示條有正常分母**。此處不模擬取整、除零或像素。',
            '',
            '## 一對 4 B，進彈窗卻是 8 B',
            '',
            'Ex T 非零 `8027AE…802804` 取 UI 79 存 Q+1840，請求操作 1，彈窗 +204 指回 Q。`7FB24E / 7FB322` 先抄 4 B 的筆數，再逐筆抄節點 +8、+12 共 8 B，`7FB376` 呼叫 v40 命令 0。`7AA5E0` 也確實讀 4、循環 8；這不是原始輸入寬度。',
            '',
            '一般的列數門檻約為 `(t−2.5)/0.15`，79 的 `7AA870` 則以自己的 +200 累時除約 0.15，另需 +208 非零（v41 清、v40 設）。`ui_result.bml / ui_result_fullcourt.bml / popup_levelup.bml` 三份都有 title 12 格、value 24 格。以下只是 C415F0 的**目標 → 來源索引**，不猜字形。',
            *table('臂', '列', 'x', 'y', 'title 索引', 'value（來源矩形）'),
            *tiles,
            '',
            '- `level-tiles.tsv` 列三份畫面在四組算例中會請求的來源與目標，來源空白代表索引表外。一般只設奇數格 y+1。79 對 y+1 做有號除 10，奇數格放餘數，商正時偶數格另放商+1。`C415F0` 先查目標，`C407F0` 再查來源；**表外、來源零尺寸、根本沒設這一格**要分開。',
            '- 79 的按鈕 #3 為 `button_levelup_ok`。v41 在 `7AA7A9` 推 `button_levelup_OK`，v50 在 `7AA8A9` 才是小寫。`C3B7F0 → C63F20 → C691E0 → C69420` 查鍵有 `562C00` 的 memcmp，不能當作兩次都精確命中，也不據此斷言按鈕不可用。',
            '',
            '## 另兩種文案',
            '',
            f'- `T_MSG_MAXLV_CHL` L{nl}：`{notice}`。來自上面的 +1752 分支，不是無條件到 45 級就出現。',
            f'- Common `6056 → 5ECBA0` 只追到兩個 DWORD，`5ECC09…5ECC13` 逆序推入，對應 `T_MSG_LEVELUP_BONUS` L{bl}「{bonus}」的點數、級。L339102–339108 格式化後交 `5E9920`，不把它當成餘額回填或服務端獎勵表。',
        ],
        check,
    )
