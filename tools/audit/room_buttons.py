"""The concrete normal/anim controls behind Room.v10 and v11, not a click simulator."""

from client import BASE, instructions, require, row, table
from creation_ui import comparisons, witnesses
from lobby_ui import panel, screen
from room_probe import ACTION, BUTTON, ENTER, FREE, MAIN, READY, document
from ui_calls import bound_lookup

TABLES = {
    'room-button-kinds': 'type value constructorVA initVA vtable press release hit enable visible stateField enableXML visibleXML downCase upCase dispatchVA screenSlot handler',
    'room-mouse': 'message caseVA callVA walker groupVA plainVA test slot vcallVA nameVA',
    'room-buttons': 'source child id type normal rectangles storeField lookupVA screenSlot handler compareVA Cline',
}
# Type, constructor call, initialization call, vtable, state, enable, visible, release branch and call.
KINDS = {
    'normal': (1, 0xC24DD1, 0xC24E5D, 0x10C0F5C, 164, 0xC24F87, 0xC2507B, 0xC3A9B9, 0xC3A9CC, 10, BUTTON),
    'anim': (2, 0xC23741, 0xC237AF, 0x10C1C0C, 176, 0xC2392D, 0xC23A75, 0xC3A9D3, 0xC3A9E6, 11, ACTION),
}
FIELDS = {'gamestart': 1784, 'gamepause': 1788, 'cancelteamgame': 1792, 'Ready': 1844, 'ReadyCancel': 1848}
SUBSET = {
    MAIN: (38, 39, 40, 41, 42, 68, 69, 76, 77, 82, 84, 86, 91),
    FREE: (27, 28, 35, 36, 38, 39),
    READY: (8, 9),
}


def kinds(c, record):
    screen(c, 3, 'Room', {10: BUTTON, 11: ACTION, 41: ENTER, 53: 0x8102F0})
    instructions(
        c,
        {
            0xC22DF4: 'push 0x10bf2e8',
            0xC22E00: 'call 0xfe1728',
            0xC22E0A: 'jne 0xc23c5c',
            0xC23741: 'call 0xc64540',
            0xC64578: 'mov dword ptr [eax], 0x10c1c0c',
            0xC237AF: 'call 0xc646b0',
            0xC646E1: 'push 2',
            0xC646E6: 'call 0xc43960',
            0xC24DD1: 'call 0xc44ba0',
            0xC44BD8: 'mov dword ptr [eax], 0x10c0f5c',
            0xC24E5D: 'call 0xc44d60',
            0xC44D91: 'push 1',
            0xC44D96: 'call 0xc43960',
            0xC4396D: 'mov dword ptr [eax + 0x98], ecx',
            0xC4398A: 'mov eax, dword ptr [eax + 0x98]',
            0xC237F0: 'push 0x109e2cc',
            0xC237F5: 'call 0x47ef40',
            0xC238F8: 'call 0x589a20',
            0xC2392A: 'mov eax, dword ptr [edx + 0x20]',
            0xC2392D: 'call eax',
            0xC23938: 'push 0x10bf2d4',
            0xC2393D: 'call 0x47ef40',
            0xC23A40: 'call 0x589a20',
            0xC23A72: 'mov eax, dword ptr [edx + 0x24]',
            0xC23A75: 'call eax',
            0xC24E9E: 'push 0x109e2cc',
            0xC24EA3: 'call 0x47ef40',
            0xC24F54: 'call 0x589a20',
            0xC24F84: 'mov edx, dword ptr [eax + 0x20]',
            0xC24F87: 'call edx',
            0xC24F92: 'push 0x10bf2d4',
            0xC24F97: 'call 0x47ef40',
            0xC25048: 'call 0x589a20',
            0xC25078: 'mov edx, dword ptr [eax + 0x24]',
            0xC2507B: 'call edx',
            0xC4574D: 'mov dword ptr [eax + 0x40], ecx',
            0xC45750: 'cmp dword ptr [ebp + 8], 1',
            0xC45754: 'jne 0xc4576e',
            0xC45759: 'cmp dword ptr [edx + 0xa4], 2',
            0xC4576E: 'push 1',
            0xC45773: 'call 0xc44f40',
            0xC44F4F: 'mov dword ptr [eax + 0xa4], ecx',
            0xC4529A: 'mov eax, dword ptr [eax + 0xa4]',
            0xC6520D: 'mov dword ptr [eax + 0x40], ecx',
            0xC65210: 'cmp dword ptr [ebp + 8], 1',
            0xC65214: 'jne 0xc65222',
            0xC65222: 'push 1',
            0xC65227: 'call 0xc64860',
            0xC648AD: 'jmp dword ptr [ecx*4 + 0xc64ad8]',
            0xC64A52: 'jmp 0xc64aac',
            0xC64AB2: 'mov dword ptr [ecx + 0xb0], edx',
            0xC64AFA: 'mov eax, dword ptr [eax + 0xb0]',
            0xC3CBAD: 'mov dword ptr [eax + 0x44], ecx',
            0xC64E2C: 'mov ecx, dword ptr [eax + 0x44]',
            0xC64E41: 'call 0xc50ac0',
            0xC452BC: 'mov ecx, dword ptr [eax + 0x44]',
            0xC452D1: 'call 0xc50ac0',
        },
    )
    witnesses(
        c,
        {
            1060877: '"anim"',
            1061099: 'CGUIButtonAnim',
            1061143: './enable',
            1061168: '+ 32)',
            1061172: './visible',
            1061196: '+ 36)',
            1061690: 'CGUIButton',
            1061763: './enable',
            1061785: '+ 32)',
            1061789: './visible',
            1061810: '+ 36)',
            1080481: '1);',
            1098812: '2);',
            1080795: '+ 16)',
            1099186: '+ 16)',
            1075788: '+ 17)',
            1098911: '+ 44)',
            1080622: '+ 17)',
            1099021: '+ 17)',
        },
    )
    for va, key in ((0x109E2CC, './enable'), (0x10BF2D4, './visible')):
        require(c.pe.startswith((key + '\0').encode('utf-16le'), va - BASE), key)
    require(c.u32(0xC64AD8 + 4) == 0xC64980, 'anim state 1')
    lines = table('類型', '值', '建構呼叫', '虛表', 'enable → v8', 'visible → v9', '狀態欄', '放開 → Room')
    for kind, (value, ctor, init, vt, off, en, vis, case, call, slot, fn) in KINDS.items():
        press, release, hit, enable, visible = [c.u32(vt + 4 * v) for v in (2, 3, 32, 8, 9)]
        expected = (
            (0xC45430, 0xC45490, 0xC452E0, 0xC45740) if value == 1 else (0xC64FB0, 0xC65010, 0xC64E50, 0xC65200)
        )
        require((press, release, hit, enable) == expected and visible == 0xC3CBA0, kind)
        down = c.u32(0xC3A31C + 4 * (value - 1))
        require(
            down == (0xC3A24E if value == 1 else 0xC3A303) and c.u32(0xC3AAD8 + 4 * (value - 1)) == case, kind
        )
        record(
            'room-button-kinds',
            kind,
            value,
            *(f'{x:X}' for x in (ctor, init, vt, press, release, hit, enable, visible)),
            off,
            *(f'{x:X}' for x in (en, vis, down, case, call)),
            slot,
            f'{fn:X}',
        )
        lines.append(
            row(
                kind,
                value,
                f'{ctor:X}',
                f'{vt:X}',
                f'{en:X} → {enable:X}',
                f'{vis:X} → {visible:X}',
                f'+{off}',
                f'v{slot} {fn:X}',
            )
        )
    return [
        '## 兩種按鈕、兩個不同的開關',
        '',
        '`C200E0` 的 button 讀取段先分 check、radio、anim；本表的 normal 走餘下的 `CGUIButton`。`C43960` 把類型值存到按鈕物件 +152，`C43980` 取值，不是 BML 子號。',
        *lines,
        '',
        '- **v8（虛表 +32）**：讀 BML 的 `./enable` 有值才呼叫。兩種實作都寫物件 +64；傳入非 1 都會要求狀態 1。傳 1 時 anim 要求 0，normal 若原狀態是 2 不在這裡改回 0。',
        '- **v9（+36）**：`./visible` 對應 +68。兩種 v11（`C452B0 / C64E20`）都先看它再呼 `C50AC0`。同樣編號的 **Room.v11** 則是另一個物件的方法。',
        '- 這是用讀取器命名兩個欄，不假定每個 BML 都有 `enable / visible` 節點。後面的表記最後一次要求的值，不能取代當時完整的狀態。',
    ]


def mouse(c, record):
    instructions(
        c,
        {
            0x810368: 'sub ecx, 0x200',
            0x810387: 'jmp dword ptr [edx*4 + 0x8118d4]',
            0x81045E: 'call 0xc39f90',
            0x8104D7: 'call 0xc3a6a0',
            0xC3A074: 'mov ecx, dword ptr [eax + 0x44]',
            0xC3A07E: 'je 0xc3a14b',
            0xC3A0DD: 'mov eax, dword ptr [edx + 0x44]',
            0xC3A109: 'call 0xc3a160',
            0xC3A13B: 'call 0xc3a160',
            0xC3A1E2: 'mov eax, dword ptr [edx + 8]',
            0xC3A1E5: 'call eax',
            0xC3A1F8: 'call 0xc438f0',
            0xC3A214: 'add ecx, 0x20',
            0xC3A218: 'call 0xfe0cc4',
            0xC3A234: 'sub eax, 1',
            0xC3A247: 'jmp dword ptr [ecx*4 + 0xc3a31c]',
            0xC3A25E: 'mov eax, dword ptr [edx + 8]',
            0xC3A261: 'call eax',
            0xC3A784: 'mov ecx, dword ptr [eax + 0x44]',
            0xC3A78E: 'je 0xc3a884',
            0xC3A7ED: 'mov eax, dword ptr [edx + 0x44]',
            0xC3A819: 'call 0xc3a8d0',
            0xC3A861: 'call 0xc3a8d0',
            0xC3A927: 'call 0xc438f0',
            0xC3A960: 'mov eax, dword ptr [edx + 0xc]',
            0xC3A963: 'call eax',
            0xC3A967: 'je 0xc3aa8c',
            0xC3A974: 'add edx, 0x20',
            0xC3A978: 'call 0xfe0dc6',
            0xC3A982: 'je 0xc3a98b',
            0xC3A98E: 'call 0xc43980',
            0xC3A99F: 'sub ecx, 1',
            0xC3A9B2: 'jmp dword ptr [edx*4 + 0xc3aad8]',
            0xC3A9C9: 'mov edx, dword ptr [eax + 0x28]',
            0xC3A9CC: 'call edx',
            0xC3A9E3: 'mov edx, dword ptr [eax + 0x2c]',
            0xC3A9E6: 'call edx',
            0xC454B1: 'call 0xc43710',
            0xC43734: 'mov eax, dword ptr [edx + 0x80]',
            0xC454BD: 'call 0xc45290',
            0xC454C5: 'cmp dword ptr [ebp - 4], 1',
            0xC454C9: 'je 0xc454de',
            0xC454DE: 'xor eax, eax',
            0xC65031: 'call 0xc436d0',
            0xC436F4: 'mov eax, dword ptr [edx + 0x80]',
            0xC6503D: 'call 0xc64af0',
            0xC65045: 'cmp dword ptr [ebp - 4], 1',
            0xC65049: 'je 0xc6505e',
            0xC6505E: 'xor eax, eax',
            0xC452EC: 'add eax, 0x78',
            0xC45310: 'test ah, 1',
            0xC4531F: 'test ah, 0x41',
            0xC4532E: 'test ah, 1',
            0xC4533D: 'test ah, 0x41',
            0xC64E5C: 'add eax, 0x78',
            0xC64E80: 'test ah, 1',
            0xC64E8F: 'test ah, 0x41',
            0xC64E9E: 'test ah, 1',
            0xC64EAD: 'test ah, 0x41',
        },
    )
    witnesses(
        c,
        {
            578222: 'case 0x201u:',
            578225: 'C39F90',
            578228: 'case 0x202u:',
            578231: 'C3A6A0',
            1074309: 'memcpy',
            1074499: '+ 17)',
            1074507: 'C3A8D0',
            1074511: 'C3A8D0',
            1074561: 'strcmp',
            1074566: '+ 40)',
            1074572: '+ 44)',
            1080631: 'a2 >=',
            1080634: 'a3 <=',
            1099030: 'a2 >=',
            1099033: 'a3 <=',
            1080692: '== 1',
            1099090: ')1 )',
        },
    )
    lines = table('Room v53', '分支', '呼叫 → 走訪', '群組 / 單件', '測試', '按鈕方法', '名稱')
    for msg, case, pc, walk, g, p, fn, slot, test, name in (
        (0x201, 0x810418, 0x81045E, 0xC39F90, 0xC3A109, 0xC3A13B, 0xC3A160, 2, 0xC3A1E5, 0xC3A218),
        (0x202, 0x810490, 0x8104D7, 0xC3A6A0, 0xC3A819, 0xC3A861, 0xC3A8D0, 3, 0xC3A963, 0xC3A978),
    ):
        require(c.u32(0x8118D4 + 4 * (msg - 0x200)) == case, 'Room mouse branch')
        record(
            'room-mouse', msg, *(f'{v:X}' for v in (case, pc, walk, g, p, fn)), slot, f'{test:X}', f'{name:X}'
        )
        lines.append(
            row(
                f'0x{msg:X}',
                f'{case:X}',
                f'{pc:X} → {walk:X}',
                f'{g:X} / {p:X}',
                f'{fn:X}',
                f'v{slot}',
                f'{name:X}',
            )
        )
    return [
        '## 左鍵按下和放開',
        *lines,
        '',
        '按下命中時在 S+32 留名字。放開走訪看物件 +68，按鈕 v3 通過才比先前的名字。v3 經基類轉 v32（虛表 +128）：`C452E0 / C64E50` 都比當時 +120 起的四界，**含邊界**。這和[右鍵選人](room-chief.md)不同。另取狀態，等於 1 會回 0。',
        '',
        '名稱相同再由 `C3AAD8` 跳表以類型值減 1 查分支：`C3A9CC` 呼 Room.v10、`C3A9E6` 呼 Room.v11。這不是按下時 `C3A31C` 的跳表，也不是[大廳的 radio](lobby-selection.md)放開時的 v13。',
    ]


def buttons(c, sc, record):
    pairs = {}
    for *_, slot, fn in KINDS.values():
        for site in comparisons(c, 3, fn):
            if not site.prefix:
                pairs.setdefault((slot, site.name), []).append(site)
    lines = table('版面', '子號', 'ID', 'normal 目標 x y w h', 'S+', '比較', 'C 行')
    for path, indices in SUBSET.items():
        w = panel(sc, path)
        children = {v.index: k for k, v in w.items()}
        for i in indices:
            key = children[i]
            item = w[key]
            require(item.tag == 'button' and item.kind in KINDS, key)
            slot, fn = KINDS[item.kind][-2:]
            (test,) = pairs[slot, key]
            name = key.removeprefix('button_')
            field = FIELDS.get(name)
            lookup = f'{bound_lookup(c, ENTER, key, field):X}' if field else None
            (normal,) = [r for loc, r in item.targets if loc.startswith('target/normal/')]
            if path == MAIN and i in (68, 69):
                require(len(item.targets) == 4 and all(r == '0 0 0 0' for _, r in item.targets), key)
            record(
                'room-buttons',
                path,
                i,
                key,
                item.kind,
                normal,
                len(item.targets),
                field,
                lookup,
                slot,
                f'{fn:X}',
                f'{test.call:X}',
                test.line,
            )
            if name.startswith('combo_'):
                continue
            lines.append(
                row(
                    {MAIN: 'TWN', FREE: 'Free', READY: 'Ready'}[path],
                    i,
                    key,
                    normal,
                    field or '–',
                    f'v{slot} {test.call:X}',
                    test.line,
                )
            )
    return [
        '## 同座標不等於相同動作',
        '',
        '用按鈕種類決定要在哪個函式比對**完整** ID。S+ 只列 v41 查名後存指標的五個欄；– 不排除其他查找。',
        *lines,
        '',
        'TWN #84 與 #86 重疊，Ready #8 與 #9 也重疊。TWN #68、69 定義的四個目標都是零矩形，但 Free #27、28 有尺寸。不能由名字比較或矩形單獨推出可以點。',
        '',
        '`room-buttons.tsv` 另列 TWN #38…42 [位置選單](room-dropdown.md)。[面板開關](room-gates.md)、[準備重畫](room-ready.md)、[按鍵動作](room-actions.md)分段核對，箭頭另見[選場與人數](room-options.md)。',
    ]


def report(c, sc, record, check):
    document(
        'buttons',
        '按鈕｜從 enable、visible 到兩個 Room 方法',
        (
            kinds(c, record),
            mouse(c, record),
            buttons(c, sc, record),
        ),
        check,
    )
