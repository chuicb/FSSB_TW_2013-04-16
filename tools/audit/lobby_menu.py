"""Lobby radio event dispatch and the two small menus resolved by factory 29."""

from client import instructions, require, row, table
from creation_ui import comparisons, witnesses
from lobby_ui import CLASSIC, SHOWTIME, calls, panel, screen
from ui_calls import panel_at
from ui_registry import registry

LIST = 'button_roomlist_radio'
ROOM = 'ui_pop_select/ui_popup_selectlobby3.bml'
TEAM = 'ui_pop_select/ui_popup_sel_lobby_team3.bml'
ATLAS = 'ui_pop_select/etc_ballon.png'
INFO = 'button_roominfo'
ENTER = 'button_enter'
# Message: branch, walk call and target, group and plain widget calls, widget handler, radio slot,
# screen slot and method if a radio follows the successful name dispatch.
EVENTS = {
    0x201: (0x6F7FEC, 0x6F8032, 0xC39F90, 0xC3A109, 0xC3A13B, 0xC3A160, 2, None, None),
    0x202: (0x6F80BF, 0x6F8106, 0xC3A6A0, 0xC3A819, 0xC3A861, 0xC3A8D0, 3, 13, 0x701D30),
    0x203: (0x6F9D76, 0x6F9DBC, 0xC3A360, 0xC3A4D9, 0xC3A50B, 0xC3A550, 4, 6, 0x702B30),
    0x204: (0x6F803C, 0x6F80B5, 0xC3AB10, 0xC3AC89, 0xC3ACBB, 0xC3ACE0, 5, 16, 0x702820),
    0x205: (0x6F813B, 0x6F8181, 0xC3A6A0, 0xC3A819, 0xC3A861, 0xC3A8D0, 3, 13, 0x701D30),
}
RADIO = (0xC47230, 0xC473D0, 0xC47740, 0xC47870)
# Map by radio *purpose*. The ordering of the six local commands in the PE is not numeric.
MENUS = (
    (ROOM, 0x890EEE, 0x890F75, 0x894DC7, 7, 10),
    (TEAM, 0x890F86, 0x891019, 0x894EB8, 8, 11),
    (ROOM, 0x89102A, 0x8910BD, 0x8950F3, 32, 26),
)
# v10 push of command, v40 Lobby branch start, C case, callVA, next.
COMMANDS = {
    7: (0x894E2A, 0x6F1D92, 453204, 0x6F1DD1, 0x71F390),
    8: (0x894F1B, 0x6F1DDB, 453210, 0x6F1E1A, 0x71F390),
    32: (0x895156, 0x6F1E24, 453321, 0x6F1E63, 0x71F390),
    10: (0x894EA1, 0x6F1FD0, 453238, 0x6F200D, 0x706C00),
    11: (0x8950DC, 0x6F2017, 453242, 0x6F2054, 0x706E70),
    26: (0x8951CD, 0x6F205E, 453315, 0x6F209B, 0x7076C0),
}
TABLES = {
    'lobby-events': 'msg branch callVA walk groupVA singleVA test radioSlot radioMethod screenSlot handler compareVA Cline',
    'lobby-menu': 'kind source loadVA child id sourceRect label target compareVA Cline pushVA command lobbyCase caseLine callVA next',
}


def kind(tab):
    require(tab in range(5), 'popup view')
    return 1 if tab in (1, 3, 4) else tab


def popup(tab, g5713, x, y, j):
    """P+192, requested G+4760, and the local payload. Positioning is a separate method."""
    k = kind(tab)
    return k, 2 if k == 1 and g5713 else 0, (x, y, j)


def events(c, sc, record):
    screen(c, 2, 'Lobby', {53: 0x6F7F50, 40: 0x6F1310, **{v[-2]: v[-1] for v in EVENTS.values() if v[-2]}})
    require(all(panel(sc, p)[LIST].kind == 'radio' for p in (CLASSIC, SHOWTIME)), LIST)
    calls(
        c,
        {
            0xC463B0: (0xC21618,),
            0xC46780: (0xC2165B,),
            0xC43960: (0xC46820,),
            0xC43980: (0xC3A98E, 0xC3A604, 0xC3AD68),
            0xC438F0: (0xC3A1F8, 0xC3A927, 0xC3A5FC, 0xC3AD60, 0xC4736E, 0xC4755E, 0xC479D5),
            0xFE0E80: (0xC47377, 0xC47567, 0xC479DE),
            0xC48B10: (0xC4739B, 0xC47592),
            0xC47E50: (0xC475A5, 0xC479F3),
            0xC49590: (0xC47840,),
            0xFE0DC6: (0xC3A978,),
            0x718500: (0x701D7C,),
            0xC47E10: (0x702B55, 0x702859),
            0xC3ADB0: (0x6F81D2,),
        },
    )
    instructions(
        c,
        {
            0x6F7F72: 'cmp dword ptr [ebp - 0x704], 0x200',
            0x6F7FC6: 'sub ecx, 0x201',
            0x6F7FE5: 'jmp dword ptr [edx*4 + 0x6f9ed0]',
            0xC463C2: 'mov dword ptr [eax], 0x10c10ec',
            0xC4681B: 'push 4',
            0xC4396D: 'mov dword ptr [eax + 0x98], ecx',
            0xC4398A: 'mov eax, dword ptr [eax + 0x98]',
            0xC3A08C: 'cmp eax, 0x11',
            0xC3A79C: 'cmp eax, 0x11',
            0xC3A45C: 'cmp eax, 0x11',
            0xC3AC0C: 'cmp eax, 0x11',
            0xC3A1E2: 'mov eax, dword ptr [edx + 8]',
            0xC3A214: 'add ecx, 0x20',
            0xC3A960: 'mov eax, dword ptr [edx + 0xc]',
            0xC3A9B2: 'jmp dword ptr [edx*4 + 0xc3aad8]',
            0xC3AA14: 'mov edx, dword ptr [eax + 0x34]',
            0xC3A5E6: 'mov eax, dword ptr [edx + 0x10]',
            0xC3A63B: 'cmp dword ptr [ebp - 0x48], 4',
            0xC3A653: 'mov edx, dword ptr [eax + 0x18]',
            0xC3AD4E: 'mov eax, dword ptr [edx + 0x14]',
            0xC3AD76: 'cmp dword ptr [ebp - 0x48], 4',
            0xC3AD8E: 'mov edx, dword ptr [eax + 0x40]',
            0xC4738B: 'mov dword ptr [eax + 0xb0], ecx',
            0xC47578: 'mov ecx, dword ptr [eax + 0xb0]',
            0xC48B26: 'and eax, dword ptr [ecx + 0xb4]',
            0xC47834: 'mov eax, dword ptr [edx + 0x10]',
            0xC47845: 'cmp eax, 1',
            0xC479C3: 'mov eax, dword ptr [edx + 0x14]',
            0xC47E5D: 'mov dword ptr [eax + 0xa8], ecx',
            0xC47E1A: 'mov eax, dword ptr [eax + 0xa8]',
        },
    )
    require(c.u32(0xC3AAD8 + 4 * 3) == 0xC3AA04, '4 → v13')
    witnesses(
        c,
        {
            1060171: '"radio"',
            1060231: 'CGUIButtonRadio',
            1081425: 'C43960',
            1074561: 'strcmp',
            1074583: 'case 4:',
            1074448: '== 4',
            1074711: '== 4',
            1081858: '!= 1',
            1081905: 'atoi',
            1082466: '1 <<',
            456188: '513',
            456231: 'C3A6A0',
            456237: 'C3ADB0',
        },
    )
    lines = table('訊息', '分支', '遍歷', '測試', 'Radio 方法', 'Lobby 方法', '名稱比較')
    for msg, (branch, pc, walk, g, single, test, v, slot, fn) in EVENTS.items():
        require(
            c.u32(0x6F9ED0 + 4 * (msg - 0x201)) == branch and c.u32(0x10C10EC + 4 * v) == RADIO[v - 2],
            'widget input path',
        )
        calls(c, {walk: (pc,), test: (g, single)})
        site = line = fnhex = None
        if fn:
            (match,) = [x for x in comparisons(c, 2, fn) if x.name == LIST and not x.prefix]
            site, line, fnhex = f'{match.call:X}', match.line, f'{fn:X}'
        radio = f'{RADIO[v - 2]:X}'
        record(
            'lobby-events',
            f'{msg:X}',
            *(f'{i:X}' for i in (branch, pc, walk, g, single, test)),
            v,
            radio,
            slot,
            fnhex,
            site,
            line,
        )
        lines.append(
            row(
                f'0x{msg:X}',
                f'{branch:X}',
                f'{walk:X}',
                f'{test:X}',
                f'v{v} {radio}',
                f'v{slot} {fnhex}' if fn else '–',
                site or '–',
            )
        )
    return [
        '## #6 是同一個名字，不是同一個動作',
        '',
        '工廠 2 v53 `6F7F50` 的 `6F9ED0` 以訊息減 `0x201` 索引。兩份[台版面板](lobby-panel.md)的 #6 `button_roomlist_radio` 都是 radio。`C200E0` L1060171 起的 radio 臂建 `CGUIButtonRadio`（虛表 `10C10EC`），`C46780 → C43960` 寫類型 4。下表列命中時的候選，`lobby-events.tsv` 分列群組與一般控制項的呼叫點。',
        *lines,
        '',
        '- 左鍵按下 `0x201`：單選方法有寫 +176；容器有留名稱。左鍵放開 `0x202`：`C3A8D0` 還要比名稱才派 v13。命中 #6 時 `701D30` 叫 `718500` 更新選框。`0x205`（右鍵放開）先試**同一支**，失敗才另到 `C3ADB0`。',
        '- 左鍵雙擊 `0x203`：`C47740` 查子項結果及狀態不為 1，未見它像右鍵那樣以數字名稱寫目前值。`702B30` 取 `C47E10` 的 +168。不能單靠雙擊座標推格號。',
        '- 右鍵按下 `0x204`：`C47870` 遇到命中的子項，取名稱轉整數，再經 `C47E50` 寫 +168。`702820` 讀此值為 j，交給選單。左鍵放開的 `C473D0` 也有寫 +168 的分支，要查子項狀態、+176 和 `C48B10` 的遮罩。',
        '',
        '上述 +168、+176 都相對單選控制項。每條路還有命中測試，並不保證對任意座標都有回呼。',
    ]


def check_popup(c):
    # 29 is not a Layer_; resolve it from the full UI registry, not the TCP vtable map.
    p = registry(c)[29]
    require(
        p.vt == 0x10A398C and [c.u32(p.vt + 4 * v) for v in (10, 40, 41)] == [0x893A60, 0x893360, 0x890E20],
        'PopupSelect',
    )
    screen(c, 57, 'ClubLobby', {40: 0x644C40})
    calls(
        c,
        {
            0x596190: (0x7028ED,),
            0x5A79D0: (0x702934, 0x7029E6, 0x702A10, 0x702A5B),
            0xFE0CC4: (0x702A82, 0x702AAF, 0x702AD6, 0x893445, 0x893468, 0x89348B),
        },
    )
    instructions(
        c,
        {
            0x6F803F: 'and ecx, 0xffff',
            0x6F804E: 'mov dword ptr [eax + 0x268], edx',
            0x6F8057: 'shr ecx, 0x10',
            0x6F8069: 'mov dword ptr [eax + 0x26c], edx',
            0x70285E: 'mov dword ptr [ebp - 0x200c], eax',
            0x7028C6: 'push 0x1d',
            0x7028E8: 'push 1',
            0x702907: 'mov dword ptr [eax + 0xc0], 0',
            0x702975: 'mov dword ptr [ecx + 0xc0], 1',
            0x702A2C: 'mov dword ptr [edx + 0xc0], 2',
            0x7029AA: 'mov cl, byte ptr [eax + 0x1651]',
            0x7029C1: 'push 2',
            0x7029ED: 'push 0',
            0x702A6C: 'push 4',
            0x702A74: 'add edx, 0x268',
            0x702A99: 'push 4',
            0x702AA1: 'add edx, 0x26c',
            0x702AC6: 'push 4',
            0x702AC8: 'lea edx, [ebp - 0x200c]',
            0x702B03: 'push 2',
            0x702B13: 'mov edx, dword ptr [eax + 0xa0]',
            0x893427: 'cmp dword ptr [ebp + 8], 2',
            0x893433: 'push 4',
            0x89343F: 'add eax, 0xcc',
            0x893456: 'push 4',
            0x893462: 'add eax, 0xd0',
            0x893479: 'push 4',
            0x893485: 'add eax, 0xd4',
            0x890EC1: 'mov edx, dword ptr [ecx + 0xc0]',
            0x890EE0: 'movzx ecx, byte ptr [eax + 0x893308]',
            0x890EE7: 'jmp dword ptr [ecx*4 + 0x8932e0]',
            0x893283: 'fild dword ptr [ecx + 0xd0]',
            0x893293: 'mov eax, dword ptr [edx + 0xcc]',
            0x893299: 'sub eax, 0x14',
            0x8932BA: 'mov eax, dword ptr [edx + 0x60]',
            0x893B0D: 'mov edx, dword ptr [ecx + 0x164c]',
            0x893B19: 'cmp dword ptr [ebp - 0x443bc], 1',
            0x893B49: 'push 0x39',
            0x893B5E: 'mov dword ptr [ebp - 0x10], eax',
            0x893BC5: 'push 2',
            0x893BDA: 'mov dword ptr [ebp - 0x10], eax',
            0x893C5D: 'mov edx, dword ptr [ecx + 0xc0]',
            0x893C7C: 'jmp dword ptr [eax*4 + 0x8964d0]',
            0x894F76: 'mov ecx, dword ptr [eax + 0x164c]',
            0x894FBA: 'cmp dword ptr [eax + 0x10a0], 0',
            0x6F1395: 'jmp dword ptr [ecx*4 + 0x6f297c]',
        },
    )
    witnesses(
        c,
        {
            461014: ', 29)',
            461018: '== 4',
            461045: '616',
            461046: 'Src',
            461047: ', 2, v13',
            635931: 'case 2:',
            635934: 'a3[2]',
            636301: ', 57)',
            636308: ', 2)',
            636358: '4256',
            636366: 'T_MSG_CLUB_022',
        },
    )


def command(c, op, k):
    push, branch, case, pc, fn = COMMANDS[op]
    require(c.u32(0x6F297C + 4 * op) == branch, 'Lobby command branch')
    # The fourth invocation uses ecx instead of eax for P+212. All reuse the same recipient local.
    reg = 'ecx' if op == 11 else 'eax'
    width = push - (67 if op == 11 else 66)
    instructions(
        c,
        {
            width: 'push 4',
            width + 8: f'add {reg}, 0xd4',
            push - 45: 'call 0xfe0cc4',
            push: f'push {op if op < 10 else hex(op)}',
            push + 7: 'mov ecx, dword ptr [ebp - 0x10]',
            push + 10: 'mov eax, dword ptr [edx + 0xa0]',
            push + 16: 'call eax',
            branch + 9: 'push 4',
            branch + 25: 'call 0xfe0cc4',
            pc: f'call {fn:#x}',
        },
    )
    if fn == 0x71F390:
        instructions(c, {pc - 8: f'push {k}'})
    witnesses(c, {case: f'case {op}:', case + (2 if op == 10 else 4): f'sub_{fn:X}('})
    return f'{push:X}', op, f'{branch:X}', case, f'{pc:X}', f'{fn:X}'


def menus(c, sc, record):
    check_popup(c)
    require(
        sc.digests[ATLAS] == 'befcdc7f512a2bab3f611e29cf20cb4cdcbd303e79d585420048ac630046527a', 'menu captions'
    )
    lines = table('P+192', 't', '載入 VA', '圖文', 'ID', '本機命令', 'Lobby v40 呼叫')
    sites = [s for s in comparisons(c, 29, 0x893A60) if s.line < 636401]
    require(len(sites) == 6, 'six popup comparisons')
    for k, (path, arm, pc, click, info, enter) in enumerate(MENUS):
        require(
            (c.u32(0x893308) >> (k * 8)) & 255 == k
            and c.u32(0x8932E0 + 4 * k) == arm
            and c.u32(0x8964D0 + 4 * k) == click,
            'popup switches',
        )
        require(panel_at(c, 0x890E20, pc) == path, 'popup layout')
        items = panel(sc, path)
        require(list(items) == ['sprite_pop_back', INFO, ENTER], 'menu IDs')
        for i, (name, op) in enumerate(((INFO, info), (ENTER, enter))):
            site = sites[k * 2 + i]
            require(
                site.name == name and not site.prefix and click <= site.call < COMMANDS[op][0],
                'button comparison',
            )
            w = items[name]
            tag, file, rect = w.sources[0]
            expected = (('271 361', '271 380') if k == 1 else ('5 362', '5 380'))[i]
            require(
                tag == 'source/normal'
                and file.removeprefix('./').lower() == ATLAS
                and rect == expected + ' 82 16',
                'popup art',
            )
            caption = '參加' if i else '檢查球隊' if k == 1 else '檢查房間'
            data = command(c, op, k)
            record(
                'lobby-menu',
                k,
                path,
                f'{pc:X}',
                w.index,
                name,
                rect,
                caption,
                w.targets[0][1],
                f'{site.call:X}',
                site.line,
                *data,
            )
            lines.append(row(k, '1,3,4' if k == 1 else k, f'{pc:X}', caption, name, op, data[-1]))
    return [
        '## 右鍵選單收到的是格號',
        '',
        '`6F7F50` 在 `0x204` 把 a5 低、高 16 位分別零擴到 L+616、+620。v16 `702820` 提案開工廠 29（P），依 t=L+644 寫 P+192。若是隊伍頁且 G+5713 非零，另給 G+4760 值 2；其餘列出的頁給 0。接著送的是 **本機** v40 命令 2，`893360` 依序收這兩個座標和 j，存 P+204、+208、+212。',
        '',
        '`890E20` v41 依 P+192 載入。0 與 2 用 `ui_popup_selectLobby3.bml`，1 用 `ui_popup_sel_lobby_team3.bml`。定位臂給 (x−20,y)，例 (410,258,4) 給 (390,258)，留下的格號是 4，還不是鍵 24。圖文直接讀 `etc_ballon.png` 的 normal。',
        *lines,
        '',
        'v10 `893A60` 的這六條路都只把 P+212 的 4 B 交給下一層。**表的末欄限 G+5708 ≠ 1**：此時 `893BC5` 找 2，由 `6F1310` 的 `6F297C` 接手。若 G+5708=1，`893B49` 找的是 57 ClubLobby，不能套用這六個末端；且類型 1 的「參加」在 G+4256 為零時改走 `T_MSG_CLUB_022`。',
    ]
