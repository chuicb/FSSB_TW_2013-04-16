"""Lobby buttons that do not consume a selected row. Check the two quick paths separately."""

from typing import NamedTuple

from client import instructions, publish, require, row, table
from creation_ui import comparisons, csv, received, witnesses
from lobby_join import team_sources
from lobby_panel import CAPTIONS
from lobby_ui import CLASSIC, SHOWTIME, calls, panel, screen, sends
from shop_fields import message
from wire import SEND, describe_write

FN = 0x6FA610
# Per-child outgoing edges in the click body. Includes the name comparison and direct caller separately.
SITES = {
    18: ((0x6FABD5, 0x7127C0), (0x6FABFA, 0x7127C0), (0x6FAECC, 0x725840), (0x6FAEDD, 0x712AE0)),
    19: ((0x6FA95C, 0x6F7090), (0x6FA96D, 0x712AE0), (0x6FAA19, 0x6F71D0)),
    20: ((0x6FB8A1, 0x6F6BE0),),
    21: ((0x6FA7D2, 0x847FF0), (0x6FA7F1, 0x847FF0)),
    35: ((0x6FAADE, 0x6F7090), (0x6FAAEF, 0x712AE0), (0x6FAB9B, 0x6F71D0)),
    36: ((0x6FB8C6, 0x6F6BE0),),
    37: ((0x6FB20B, 0x725840), (0x6FB21C, 0x712AE0)),
    38: ((0x6FB572, 0x725840), (0x6FB583, 0x712AE0)),
}
REPLIES = {
    'Lobby': (0x725AF0, 0x725CC9, 476067, '19:33'),
    'Room': (0x843AA0, 0x843C1B, 600237, '+189=1'),
    'VSLobby': (0xAB4D50, 0xAB4FC1, 889278, '+1068=4'),
}
CLUB = 'T_MSG_CLUB_022'
TABLES = {
    'lobby-quick-edges': 'child id label ClassicRect ShowTimeRect Cline compareVA callVA target',
    'lobby-quick': 'child tab G4760 flagA flagB G5708 G4256 oldByte target write6776 inputByte arg mark756 id bytes fieldsG roomG',
    'lobby-create': 'child tab G3888 G5708 G4256 flagC G4760 G4736 target mode188 byte249 byte192',
    'lobby-notices': 'id callVA L756 P148 P1024 flag6974 old224 clear756 clear1028 argument set608 dwordDest byteDest',
    'lobby-7100': 'scope viaVA reader copy0 copy1 first second next pushVA Cline key textLine value',
}


class Quick(NamedTuple):
    target: str
    write: int | None = None
    first: int | None = None
    arg: int | None = None
    mark: int = 0  # presence of a store of 1, not the post-state
    op: int | None = None
    width: int | None = None
    fields: tuple = ()
    room: tuple = ()


def quick(child, t, p, A, B, g5708=0, g4256=0, old=0):
    """Assume G+4760 and the two flags stay fixed while looking at one name match."""
    require(t in range(5) and child in (18, 19, 35, 37, 38) and 0 <= old <= 255, 'quick button example')
    eligible = p in (0, 1)
    if child in (19, 35):
        if t == 2 and eligible and A:
            return Quick('18:12')
        if t != 1:
            return Quick('–')
        if eligible and A:
            return Quick('18:13' if B == 1 else '18:10')
        arg = 0
    elif t in (0, 2):
        if child != 18:
            return Quick('–')
        return Quick('7127C0', mark=int(t == 2 and eligible and bool(A)), op=3007, width=20)
    else:
        if g5708 == 1 and not g4256:
            return Quick(CLUB)
        arg = 1
    changed = {37: 0, 38: 6}.get(child)
    first = old if changed is None else changed
    mark = int(arg == 1 and p == 0 and bool(A))
    if arg == 1 and eligible and B == 1:
        base = team_sources(True, first)
        return Quick('725840', changed, first, arg, mark, 7099, 15, (*base, base[1] - 8), base[1:])
    fields = team_sources(A, first)
    return Quick('712AE0', changed, first if fields else None, arg, mark, 8005, 14 if fields else 4, fields)


def create(child, t, g3888, g5708, g4256, C, p, g4736):
    """Local proposals only. The three arguments of 847FF0 address +188, +249, +192 in that order."""
    require(child in (20, 21, 36) and t in range(5), 'create action')
    if child == 21:
        if t == 0 and g3888 >= 0 and g3888 % 100 == 2:
            return 'T_MSG_MENTOR_007', None, None, None
        return ('18', 1 if t == 0 else 6, 0, 0) if t in (0, 2) else ('18', None, None, None)
    if g5708 and g4256 == 0:
        return CLUB, None, None, None
    if g5708 and g4256 >= 1:
        return '18+cmd2', 4, 1, 0
    return '18', 4, 0, 6 if C and p in (0, 1) and g4736 == 2 else 0


def reply(scope, first, second):
    require(scope in REPLIES, '7100 reader')
    if not first:
        return '+189=0' if scope == 'Room' and second == 0 else '–'
    if not second:
        return REPLIES[scope][3]
    return {-20: 'T_MSG_MATCH_073', -10: 'T_MSG_MATCH_074', -1: 'T_MSG_MATCH_075'}.get(second, '–')


# Already in the *specified* arm looking up factory 19. These IDs do not imply each other.
NOTICES = {3008: (0x708768, 41), 8006: (0x709093, 32), 7100: (0x725BE0, 33)}


class Notice(NamedTuple):
    clear756: int = 0
    clear1028: int = 0
    argument: int | None = None
    set608: int = 0
    dword: int | None = None
    byte: int | None = None


def notice(op, mark, p148, p1024, flag, old):
    """Only a proposed call to 784EB0 and its two conditional argument stores."""
    _, arg = NOTICES[op]
    if op != 7100:
        if p148:
            return Notice(clear1028=int(bool(p1024)))
        if not mark:
            return Notice()
    clear = int(op != 7100)
    if not flag:
        return Notice(clear756=clear, argument=arg, dword=616, byte=644)
    if old in (8, 31):
        return Notice(clear756=clear, argument=arg)
    return Notice(clear756=clear, argument=arg, set608=1, dword=224, byte=220)


def clicks(c, sc, record):
    screen(c, 2, 'Lobby', {10: FN, 40: 0x6F1310, 42: 0x6F09B0})
    w, z = panel(sc, CLASSIC), panel(sc, SHOWTIME)
    lines = table('子項', '圖文', '比較 VA', '分支內的直接呼叫（節錄）')
    seen = set()
    for site in comparisons(c, 2, FN):
        if site.name not in w:
            continue
        child = w[site.name].index
        if child not in SITES:
            continue
        require(not site.prefix and child not in seen and z[site.name].index == child, 'quick child')
        seen.add(child)
        title = CAPTIONS[child][0]
        for pc, fn in SITES[child]:
            require(site.call < pc and c.fn_at(pc) == FN, 'quick body')
            calls(c, {fn: (pc,)})
            record(
                'lobby-quick-edges',
                child,
                site.name,
                title,
                w[site.name].targets[0][1],
                z[site.name].targets[0][1],
                site.line,
                f'{site.call:X}',
                f'{pc:X}',
                f'{fn:X}',
            )
        lines.append(
            row(
                child,
                title,
                f'{site.call:X}',
                csv(f'{fn:X}' for fn in dict.fromkeys(v for _, v in SITES[child])),
            )
        )
    require(seen == SITES.keys(), 'quick buttons')
    return [
        '## 不用目前格號的八個按鈕',
        '',
        '這裡從 `6FA610` 的名稱比較分支讀。是否開啟，另見[按鈕開關](lobby-actions.md)和[兩版面積](lobby-panel.md)。`lobby-quick-edges.tsv` 按 PE 呼叫點列，C 合併的尾段仍拆開。',
        *lines,
        '',
        '後文 t = L+644，p = G+4760；A、B、C 分別是 `11B6A84`、`11B6B20`、`11B6B1C`。A 和 C 測非零，B 需等於 1。與[清單旗標](lobby-updates.md)一樣，初始化寫序不能代替執行期讀值。',
    ]


def create_buttons(c, sc, record):
    instructions(
        c,
        {
            0x847FFD: 'mov dword ptr [eax + 0xbc], ecx',
            0x848009: 'mov byte ptr [edx + 0xf9], al',
            0x848015: 'mov byte ptr [ecx + 0xc0], dl',
            0x6FA69B: 'cmp dword ptr [eax + 0x284], 0',
            0x6FA6D3: 'mov eax, dword ptr [ecx + 0xf30]',
            0x6FA6D9: 'cdq',
            0x6FA6DA: 'mov ecx, 0x64',
            0x6FA6DF: 'idiv ecx',
            0x6FA6E1: 'cmp edx, 2',
            0x6FA794: 'push 0x12',
            0x6FA7CD: 'push 1',
            0x6FA7DF: 'cmp dword ptr [eax + 0x284], 2',
            0x6FA7EC: 'push 6',
            0x6F6C67: 'mov edx, dword ptr [ecx + 0x164c]',
            0x6F6C73: 'cmp dword ptr [ebp - 0x2040], 0',
            0x6F6C7A: 'je 0x6f6f37',
            0x6F6CAB: 'cmp dword ptr [ecx + 0x10a0], 0',
            0x6F6D9C: 'cmp dword ptr [ecx + 0x10a0], 1',
            0x6F6DA3: 'jl 0x6f6f37',
            0x6F6E06: 'add ecx, 0x1658',
            0x6F6E94: 'push 0x12',
            0x6F6EC2: 'push 1',
            0x6F6EC4: 'push 4',
            0x6F6EDD: 'push 0x11',
            0x6F6F1A: 'push 2',
            0x6F6F2A: 'mov eax, dword ptr [edx + 0xa0]',
            0x6F6F5C: 'push 0x12',
            0x6F6F9F: 'add ecx, 0x1278',
            0x6F6FB6: 'cmp dword ptr [0x11b6b1c], 0',
            0x6F6FEE: 'mov edx, dword ptr [ecx + 0x1298]',
            0x6F702E: 'mov edx, dword ptr [ecx + 0x1298]',
            0x6F7046: 'cmp dword ptr [eax + 8], 2',
            0x6F704C: 'push 6',
            0x6F7050: 'push 4',
            0x6F7060: 'push 4',
            0x6F7070: 'push 4',
        },
    )
    calls(
        c,
        {
            0x596190: (0x6FA7B5, 0x6F6EBB, 0x6F6FB1),
            0x847FF0: (0x6F6ECC, 0x6F7055, 0x6F7065, 0x6F7075),
            0xFE0CC4: (0x6F6EED, 0x84B65F),
        },
    )
    witnesses(
        c,
        {
            457387: '% 100',
            457397: 'v158, 6',
            457401: 'v158, 1',
            455548: '5720',
            455555: '4, 1, 0',
            455567: '11B6B1C',
            455572: '4, 0, 6',
            455576: '4, 0, 0',
            602147: '188',
            602148: '249',
            602149: '192',
            603473: 'case 2:',
            603475: '232',
        },
    )
    require(
        message(c, sc, 0x6FA6F7, 457410)[2] == 'MENTOR_007' and message(c, sc, 0x6F6D06, 455529)[0] == CLUB,
        'create prompts',
    )
    for child in (20, 21, 36):
        for args in [
            (0, 102, 0, 0, 0, 0, 0),
            (0, -98, 0, 0, 0, 0, 0),
            (2, 102, 0, 0, 0, 1, 2),
            (1, 0, 0, 0, 1, 1, 2),
            (1, 0, 0, 0, 1, 2, 2),
            (3, 0, 1, 0, 1, 0, 2),
            (4, 0, 2, 7, 0, 1, 0),
            (1, 0, 1, -1, 1, 0, 2),
        ]:
            record('lobby-create', child, *args, *create(child, *args))
    return [
        '## 開設與組隊先到本機視窗',
        '',
        '- #21：t=0 且 G+3888 有號除 100 餘 2 時給 `T_MSG_MENTOR_007`，本版文字僅 `MENTOR_007`。否則提案開 18（RoomJoin），t=0、2 時 `847FF0` 分別給 (1,0,0)、(6,0,0)。',
        '- #20、#36 交 `6F6BE0`。G+5708 **非零**且 G+4256=0 時是 `T_MSG_CLUB_022`；同樣非零且 G+4256≥1 時給 (4,1,0)，另送工廠 18 本機命令 2。該臂有 G+5720 的字串來源，命令 2 複製 17 B 到 +232。',
        '- 其餘組隊支給 (4,0,6) 或 (4,0,0)，最後一值要 C 非零、p=0 或 1 且 G+4736=2 才給 6。括號依次寫 18 的 +188、+249、+192。這些是開窗參數，不是建立成功，也不是直接送出 3005。',
    ]


def settings(c):
    for pc, slot, altreg in [
        (0x6FA904, 0x15C, False),
        (0x6FA9C1, 0x16C, False),
        (0x6FAA86, 0x17C, True),
        (0x6FAB43, 0x18C, False),
        (0x6FAC36, 0x19C, False),
        (0x6FAE72, 0x1DC, False),
        (0x6FB1B1, 0x25C, False),
        (0x6FB518, 0x2D8, False),
    ]:
        load = 'mov ecx, dword ptr [eax + 0x1298]' if altreg else 'mov edx, dword ptr [ecx + 0x1298]'
        instructions(
            c,
            {
                pc - 12: load,
                pc: f'cmp dword ptr [ebp - {slot:#x}], 0',
                pc + 52: load,
                pc + 64: f'cmp dword ptr [ebp - {slot + 8:#x}], 1',
            },
        )
    instructions(
        c,
        {
            0x6FA8C0: 'cmp dword ptr [eax + 0x284], 1',
            0x6FA97D: 'cmp dword ptr [eax + 0x284], 2',
            0x6FAA42: 'cmp dword ptr [ecx + 0x284], 1',
            0x6FAAFF: 'cmp dword ptr [edx + 0x284], 2',
            0x6FA963: 'push 0',
            0x6FA965: 'push -1',
            0x6FAAE5: 'push 0',
            0x6FAAE7: 'push -1',
            0x6F7096: 'mov dword ptr [ebp - 0xc], ecx',
            0x6F70E5: 'push 0x12',
            0x6F7105: 'cmp dword ptr [0x11b6b20], 1',
            0x6F7112: 'push 0xd',
            0x6F7122: 'push 0xa',
            0x6F712F: 'mov eax, dword ptr [ebp - 0xc]',
            0x6F7132: 'mov dword ptr [edx + 0xa4], eax',
            0x6F71D6: 'mov dword ptr [ebp - 0xc], ecx',
            0x6F7225: 'push 0x12',
            0x6F7249: 'push 0xc',
            0x6F7256: 'mov eax, dword ptr [ebp - 0xc]',
            0x6F7259: 'mov dword ptr [edx + 0xa4], eax',
            0x6FABC4: 'cmp dword ptr [ecx + 0x284], 0',
            0x6FABCD: 'push -1',
            0x6FABE5: 'cmp dword ptr [edx + 0x284], 2',
            0x6FABF2: 'push -1',
            0x6FAC8E: 'mov dword ptr [eax + 0x2f4], 1',
            0x6FB128: 'mov byte ptr [ebp - 0x5c], 0',
            0x6FB167: 'add edi, 0x1a78',
            0x6FB16D: 'mov ecx, 0xb',
            0x6FB178: 'rep movsd dword ptr es:[edi], dword ptr [esi]',
            0x6FB489: 'mov byte ptr [ebp - 0x90], 6',
            0x6FB4CE: 'add edi, 0x1a78',
            0x6FB4D4: 'mov ecx, 0xb',
            0x6FB4DF: 'rep movsd dword ptr es:[edi], dword ptr [esi]',
        },
    )
    instructions(
        c, {pc: 'cmp dword ptr [0x11b6a84], 0' for pc in (0x6FA94D, 0x6FAA0A, 0x6FAACF, 0x6FAB8C, 0x6FAC7F)}
    )
    calls(c, {0x847FF0: (0x6F7117, 0x6F7127, 0x6F724E), 0x6FCC70: (0x6FB11C, 0x6FB47D, 0x72589D)})
    witnesses(
        c,
        {
            457434: 'LABEL_17',
            457438: 'LABEL_30',
            457462: 'LABEL_17',
            457464: 'LABEL_30',
            457489: '189',
            457556: '= 0',
            457559: '6776',
            457613: '= 6',
            457616: '6776',
        },
    )


def quick_checks(c, sc):
    settings(c)
    for child, tab, g, club, prompt, n, store, local, slot in [
        (18, 0x6FACA3, 0x6FACF9, 0x6FAD3D, 0x6FADD5, 457528, 0x6FAF31, 0x1EC, 0x1AC),
        (37, 0x6FAF5F, 0x6FAFB5, 0x6FAFF9, 0x6FB091, 457590, 0x6FB270, 0x26C, 0x1F4),
        (38, 0x6FB2A5, 0x6FB2FB, 0x6FB33F, 0x6FB3DD, 457647, 0x6FB5D7, 0x2E8, 0x274),
    ]:
        (first, _), (second, _) = SITES[child][-2:]
        base = 'ecx' if child == 18 else 'edx'
        for off, r, t in zip(
            (0, 15, 30), (base, 'edx', 'eax') if child == 18 else (base, 'eax', 'ecx'), (1, 3, 4), strict=True
        ):
            instructions(c, {tab + off: f'cmp dword ptr [{r} + 0x284], {t}'})
        dst, src = ('edx', 'ecx') if child == 18 else ('ecx', 'eax')
        instructions(
            c,
            {
                g: f'mov {dst}, dword ptr [{src} + 0x164c]',
                g + 12: f'cmp dword ptr [ebp - {slot:#x}], 1',
                club: f'cmp dword ptr [{src} + 0x10a0], 0',
                first - 17: 'cmp dword ptr [0x11b6b20], 1',
                first - 8: 'push 1',
                second - 10: 'push 1',
                second - 8: 'push -1',
                store - 24: f'cmp dword ptr [ebp - {local:#x}], 0',
                store - 15: 'cmp dword ptr [0x11b6a84], 0',
                store: 'mov dword ptr [eax + 0x2f4], 1',
            },
        )
        require(message(c, sc, prompt, n)[0] == CLUB, 'team prompt')
    instructions(
        c,
        {
            0x7258A9: 'mov cx, word ptr [ebp + 8]',
            0x7258AD: 'mov word ptr [ebp - 0x2070], cx',
            0x7258B4: 'mov dl, byte ptr [ebp - 0x205c]',
            0x7258BA: 'mov byte ptr [ebp - 0xd], dl',
            0x7258CF: 'mov dword ptr [ebp - 0x2060], 0',
            0x7258F7: 'cmp edx, 6',
            0x7258FC: 'mov dword ptr [ebp - 0x2060], 1',
            0x72590C: 'mov ecx, dword ptr [ebp + eax*4 - 0x2050]',
            0x72591C: 'mov eax, dword ptr [ebp + edx*4 - 0x2048]',
            0x72592C: 'mov edx, dword ptr [ebp + ecx*4 - 0x2058]',
            0x725939: 'mov dword ptr [ebp - 0x20], 0',
            0x725940: 'mov dword ptr [ebp - 0x1c], 0',
            0x72596E: 'push 3',
            0x725989: 'lea ecx, [ebp - 0x28]',
            0x725993: 'call 0x8438b0',
            0x8438BF: 'mov dword ptr [eax + 0x8b8], edx',
            0x8438CE: 'mov dword ptr [eax + 0x8bc], edx',
            0x8438DD: 'mov dword ptr [eax + 0x8c0], edx',
            0x8438EC: 'mov dword ptr [eax + 0x8c4], edx',
            0x7259BE: 'lea eax, [ebp - 0x2070]',
            0x7259E5: 'lea eax, [ebp - 0xd]',
            0x725A09: 'lea eax, [ebp - 0x28]',
            0x725A2D: 'lea eax, [ebp - 0x24]',
            0x725A51: 'lea eax, [ebp - 0x2068]',
            0x6F222D: 'push 1',
            0x6F2254: 'movzx edx, byte ptr [ebp - 0x21d1]',
            0x6F225C: 'push -1',
            0x6F2264: 'call 0x712ae0',
            0x6F2277: 'push 4',
            0x6F229E: 'movzx ecx, word ptr [ebp - 0x21dc]',
            0x6F22AC: 'call 0x725840',
        },
    )
    require(c.u32(0x6F297C + 4 * 35) == 0x6F221D and c.u32(0x6F297C + 4 * 45) == 0x6F226E, '35/45 commands')
    sends(c, {0x725A95: (7099, 15)})
    require(describe_write(c, 0x725A95, SEND).fields == '2,1,4×3', '7099 widths')
    witnesses(
        c,
        {
            475990: '== 6',
            475991: 'v7 + 12',
            475992: 'v7 + 20',
            475993: 'v7 + 4',
            475998: '8438B0',
            476005: '7099',
            600121: '558',
            600124: '561',
            453334: '712AE0',
            453442: '725840',
        },
    )


def quick_rows(c, sc, record):
    quick_checks(c, sc)
    lines = table('#', 't', 'p', 'A', 'B', '下一支', '寫 +6776', 'ID', '長度', '取 G+', '寫 L+756')
    for child in (18, 19, 35, 37, 38):
        for t in range(5):
            for p in range(3):
                for A, B in ((1, 1), (1, 0), (0, 0), (0, 1)):
                    for g, h in [(0, 0), (1, 0), (1, 7)] if t == 1 else [(0, 0)]:
                        r = quick(child, t, p, A, B, g, h, old=3)
                        record('lobby-quick', child, t, p, A, B, g, h, 3, *r[:-2], csv(r.fields), csv(r.room))
                        if not g and (child, t, p, A, B) in [
                            (18, 0, 0, 1, 1),
                            (18, 2, 0, 1, 1),
                            (18, 1, 2, 1, 1),
                            (19, 1, 0, 1, 1),
                            (19, 1, 2, 1, 1),
                            (35, 2, 1, 1, 0),
                            (37, 1, 0, 1, 1),
                            (38, 1, 0, 1, 1),
                            (38, 1, 1, 1, 1),
                            (38, 1, 0, 1, 0),
                            (38, 1, 0, 0, 0),
                        ]:
                            lines.append(
                                row(
                                    child,
                                    t,
                                    p,
                                    A,
                                    B,
                                    r.target,
                                    r.write if r.write is not None else '–',
                                    r.op or '–',
                                    r.width or '–',
                                    csv(r.fields) or '–',
                                    r.mark,
                                )
                            )
    return [
        '## 同開兩個直接開始，哪裡不同',
        '',
        '表用 G+5708=0、G+6776 原 byte=3，假設途中條件沒有變。取 G+ 按送點順序，只列取自該副本的欄位。末欄 1 是該支有寫 1，0 是未見寫入，**不是清零**。`lobby-quick.tsv` 另試未開的按鈕和球隊條件，不能把列數當作可點次數。',
        *lines,
        '',
        '- #18「立即開戰」：t=0、2 同樣呼叫 `7127C0(−1)`。練習頁 t=2 的第一欄會變成 1，後段 p=0 或 1 且 A 非零才置 L+756。',
        '- #18 的隊伍分支與 #37、#38：t=1、3、4，G+5708=1 且 G+4256=0 時提示 022。否則 #37、#38 先取 `6FCC70` 的 44 B 副本，首 byte 各改 0、6，寫回 G+6776；#18 沒有這一步。',
        '- 接著 p=0 或 1 且 B=1 走 `725840(1)`，否則走 `712AE0(−1,1)`。兩者回來再看 p=0 且 A 非零才置 L+756。p=1 也能走 7099，但這一步不寫 1。',
        '- #19、#35 是設定。p=0 或 1 且 A 非零時，t=1 走 `6F7090`，依 B 是否 1 令 18 的 +188 為 13 或 10；t=2 走 `6F71D0` 給 12。兩個設定函式還把 L 存到 18 的 +164。前提不成立而 t=1 反而走 `712AE0(−1,0)`。t=0 未見這兩鍵的動作。',
        '',
        '### 7099 與 8005 不能只按第一個 byte 合併',
        '',
        '`725840 → 725A95` 為 7099 的 15 B。先是傳入的 2 B 和副本首 1 B。首 byte=6 時 i=1，否則 0。接著三個 4 B 取副本 +12、+20、+4（各加 4i）。同函式在送點前先找工廠 3，`8438B0` 給 Room+2232、+2236 前兩個值，+2240、+2244 給零。**第三個 4 B 不是寫到 Room+2240。**',
        '',
        '相較之下，[8005](lobby-selection.md) 的鍵 −1 走 `712D8E`，A=0 時僅 4 B，A 非零才為 14 B，末 1 B 取呼叫者的參數。L+756 不是這個參數。另外 Lobby v40 命令 35 / 45 也能叫這兩支：35 讀一個 byte 給 `712AE0`，45 讀 4 B 後以低 16 位給 `725840`。',
    ]


def notices(c, record):
    screen(c, 19, 'Popup', {40: 0x782BA0, 41: 0x783950})
    calls(
        c,
        {
            0x784E50: (0x708714, 0x70902D),
            0x784E90: (0x70872D, 0x709052),
            0x847FF0: (0x7086B5, 0x708E95, 0x7090D4, 0x7090F2),
        },
    )
    instructions(
        c,
        {
            0x708698: 'cmp dword ptr [ebp - 0x14], 0',
            0x7086B0: 'push 1',
            0x7086EE: 'push 0x13',
            0x70871C: 'cmp dword ptr [ebp - 0x34], 0',
            0x708720: 'je 0x708734',
            0x708722: 'cmp dword ptr [ebp - 0x2c], 0',
            0x708728: 'push 0',
            0x708732: 'jmp 0x70878a',
            0x708E65: 'mov edx, dword ptr [ecx + 0x164c]',
            0x708E8E: 'push 1',
            0x708E90: 'push 4',
            0x708FBB: 'mov edx, dword ptr [ecx + 0x1298]',
            0x708FFB: 'push 0x13',
            0x709038: 'cmp dword ptr [ebp - 0x2060], 0',
            0x70903F: 'je 0x709059',
            0x709041: 'cmp dword ptr [ebp - 0x2058], 0',
            0x70904A: 'push 0',
            0x709057: 'jmp 0x7090bb',
            0x7090CF: 'push 4',
            0x7090ED: 'push 4',
            0x725B63: 'push 0x13',
            0x784E5A: 'mov eax, dword ptr [eax + 0x400]',
            0x784E9D: 'mov dword ptr [eax + 0x404], ecx',
            0x784EB7: 'cmp dword ptr [0x11b6974], 0',
            0x784EBE: 'je 0x784f01',
            0x784EC3: 'cmp dword ptr [eax + 0xe0], 8',
            0x784ECA: 'je 0x784ed8',
            0x784ECF: 'cmp dword ptr [ecx + 0xe0], 0x1f',
            0x784ED6: 'jne 0x784eda',
            0x784ED8: 'jmp 0x784f19',
            0x784EDD: 'mov dword ptr [edx + 0x260], 1',
            0x784EED: 'mov dword ptr [eax + 0xe0], ecx',
            0x784EF9: 'mov byte ptr [edx + 0xdc], al',
            0x784F07: 'mov dword ptr [ecx + 0x268], edx',
            0x784F13: 'mov byte ptr [eax + 0x284], cl',
        },
    )
    witnesses(
        c,
        {
            463978: 'v40 != 0',
            463981: '784E90',
            464276: 'v68 != 0',
            464279: '784E90',
            517262: '!= 31',
            517264: '608',
            517273: '644',
        },
    )
    for op, (site, _) in NOTICES.items():
        for flag, old in ((0, 8), (1, 8), (1, 31), (1, 0)):
            args = (None,) * 3 if op == 7100 else (1, 0, 0)
            record('lobby-notices', op, f'{site:X}', *args, flag, old, *notice(op, *args, flag, old))
        if op != 7100:
            for args in [(0, 0, 1), (1, 1, 1), (1, 1, 0)]:
                record('lobby-notices', op, f'{site:X}', *args, 1, 0, *notice(op, *args, 1, 0))
    return [
        '## 有提示參數，為何不一定寫入',
        '',
        '`lobby-notices.tsv` 只試上節已找工廠 19 的三支。P 在此表指 **Popup（工廠 19）**。參數欄空白表示沒叫 `784EB0`；兩個 Dest 是存入參數的位置，空白表示沒寫。',
        '',
        '- 上述 3008 與 8006 的分支若 P+148 非零，轉看 `784E50` 取的 P+1024；非零才呼 `784E90(0)` 清 P+1028。這條路跳過清 L+756。7100 的 33 不經這個測試。',
        '- 呼叫 `784EB0(n,1)` 後，`11B6974` 為零時把 n、1 分別存 P+616、P+644。非零時先查 P+224，既有值是 8 或 31 就跳過；其餘置 P+608，n、1 改存 P+224、P+220。',
        '- 例如 3008 的 41：L+756 已清，若 `11B6974` 非零且 P+224=8，這支就沒有寫入 41。不能把呼叫參數當作最後顯示內容。',
    ]


def later(c, routes, sc, record):
    instructions(
        c,
        {
            0x725BBD: 'je 0x725cfd',
            0x725BC9: 'jne 0x725c02',
            0x725BDB: 'push 0x21',
            0x725BE0: 'call 0x784eb0',
            0x725C02: 'movsx eax, word ptr [ebp - 0x14]',
            0x725D37: 'push 3',
            0x843AF1: 'je 0x843c51',
            0x843AFD: 'jne 0x843b54',
            0x843B05: 'mov byte ptr [eax + 0xbc], 0',
            0x843C5F: 'mov byte ptr [ecx + 0xbc], 0',
            0x843B12: 'mov byte ptr [ecx + 0xbd], 1',
            0x843C6C: 'mov byte ptr [edx + 0xbd], 0',
            0x843B4F: 'call 0x831840',
            0x843CA9: 'call 0x831840',
            0x84392B: 'mov byte ptr [eax + 0xbc], 0',
            0x843935: 'mov byte ptr [ecx + 0xbd], 0',
            0xAB4E1D: 'je 0xab4ff5',
            0xAB4E29: 'jne 0xab4efa',
            0xAB4E35: 'mov byte ptr [ecx + 0x85d], 1',
            0xAB4EC0: 'mov dword ptr [ecx + 0x42c], 4',
            0xAB4EDD: 'call 0xa9bc00',
            0xAB4EF5: 'call 0xa9b8a0',
            0x6F13ED: 'cmp dword ptr [ebp - 0x22e8], 0x2717',
            0x6F13F7: 'je 0x6f279e',
            0x6F27A4: 'mov dword ptr [ecx + 0x2f4], 1',
            0x6F09C5: 'mov dword ptr [eax + 0x2f4], 0',
            0x5F7F2A: 'movzx eax, byte ptr [eax + 0x94]',
            0x70860A: 'cmp dword ptr [ebp - 8], 1',
            0x708614: 'cmp dword ptr [ebp - 0xc], -1',
            0x7086BF: 'cmp dword ptr [ebp - 0x14], 1',
            0x708709: 'call 0x5f7f20',
            0x70873A: 'cmp dword ptr [ecx + 0x2f4], 0',
            0x708749: 'mov dword ptr [edx + 0x2f4], 0',
            0x708763: 'push 0x29',
            0x708768: 'call 0x784eb0',
            0x708DAA: 'cmp dword ptr [ebp - 0x18], 1',
            0x708DB4: 'cmp dword ptr [ebp - 0x20], -1',
            0x708E71: 'cmp dword ptr [ebp - 0x20cc], 1',
            0x708F83: 'cmp dword ptr [0x11b6a84], 0',
            0x708FC7: 'cmp dword ptr [ebp - 0x20dc], 0',
            0x70901C: 'call 0x5f7f20',
            0x70905F: 'cmp dword ptr [ecx + 0x2f4], 0',
            0x70906E: 'mov dword ptr [edx + 0x2f4], 0',
            0x70908B: 'push 0x20',
            0x709093: 'call 0x784eb0',
        },
    )
    witnesses(
        c,
        {
            453005: '10007',
            463964: 'v50 == -1',
            463983: '189',
            463987: '41, 1',
            464238: 'v81 == -1',
            464264: '11B6A84',
            464281: '189',
            464285: '32, 1',
            476050: 'v23 != 0',
            600219: 'v20 != 0',
            600265: 'v19 == 0',
            889255: 'v23 != 0',
        },
    )
    for scope, fn in [('Lobby', 0x725D10), ('Room', 0x843900)]:
        received(c, routes, scope, 7101, fn, [])
    lines = table('層', '7100 讀者', '首非零、次 0', '首 0、次 0', '首非零、次 −20 / −10 / −1')
    for scope, (fn, site, n, ok) in REPLIES.items():
        via, pcs = received(c, routes, scope, 7100, fn, ['2', '2'])
        local = '0xa8' if scope == 'Room' else '0xb8'
        labels = {}
        for j, (value, delta) in enumerate(((-20, 0), (-10, 68), (-1, 139))):
            check = (0x725C0C if scope == 'Lobby' else 0x843B5E if scope == 'Room' else 0xAB4F04) + (0, 13, 22)[
                j
            ]
            instructions(c, {check: f'cmp dword ptr [ebp - {local}], {hex(value) if j < 2 else value}'})
            line = n + 10 * j
            pc = site - delta
            key, txt, text = message(c, sc, pc, line)
            require(reply(scope, 1, value) == key, '7100 status')
            labels[key] = (f'{pc:X}', line, key, txt, text)
        for first in (0, 1):
            for second in (0, -20, -10, -1, 1):
                result = reply(scope, first, second)
                record(
                    'lobby-7100',
                    scope,
                    f'{via:X}',
                    f'{fn:X}',
                    *(f'{pc:X}' for pc in pcs),
                    first,
                    second,
                    result,
                    *labels.get(result, (None,) * 5),
                )
        lines.append(row(scope, f'{fn:X}', ok, reply(scope, 0, 0), ' / '.join(z[-1] for z in labels.values())))
    return [
        '## 兩種後續觀察，不假設順序',
        '',
        '**L+756。** 本機命令 10007 也有置 1，v42 可清 0。另找出兩個讀後清零的分支；下列條件只限已到達該分支，另需 `5F7F20` 讀到工廠 19 的 +148=0 且 L+756 非零。',
        '',
        '- `3008` L463964 例：第 3、4 欄為 1、−1，且第 1 欄為 1。`708749` 清 L+756 後給 `784EB0` 參數 41、1。同樣的第 3、4 欄若第 1 欄為 0，另開 18 設 (1,0,0)。',
        '- `8006` L464238 例：第 1、2 欄為 1、−1，另需 G+5708 ≠ 1、A 非零、p=0。`70906E` 清 L+756 後給 32、1。G+5708=1 時另開 18 設 (4,1,0)；不為 1 且（A 為零或 p 非零）的那支給 (4,0,0)。[列表回查](lobby-actions.md)另看 L+667。',
        '',
        '**7100。** 三支各讀兩個有號 2 B。首值非零、次值非零時有相同三個鍵，前兩個只讀到代碼；次值為零時行為不同。',
        *lines,
        '',
        'Lobby 的 19:33 是工廠 19 與 `784EB0` 參數 33；Room 兩個次值 0 的例子都清 +188、呼 `831840`；VSLobby 置 +2141=1、改 +1068 後叫 `A9BC00` 和 `A9B8A0`。另有 `7101`，Lobby `725D10` 查工廠 3，Room `843900` 有清 +188、+189 的指令。兩支未見這裡的兩個短值讀取，不能以此判斷沒有內容。',
    ]


def report(c, sc, routes, record, check):
    lines = [
        '# 不選列也能做什麼｜開設房間和兩個直接開始',
        '',
        '[頻道與大廳](../lobby.md) · [面板](lobby-panel.md) · [按鈕](lobby-actions.md) · [按格加入](lobby-selection.md) · [按號碼](lobby-shortcut.md)',
        '',
    ]
    for section in (
        clicks(c, sc, record),
        create_buttons(c, sc, record),
        quick_rows(c, sc, record),
        later(c, routes, sc, record),
        notices(c, record),
    ):
        lines.extend([*section, ''])
    publish('lobby-quick.md', lines, check)
