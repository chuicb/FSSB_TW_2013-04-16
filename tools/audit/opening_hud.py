"""Interface 5's local command 7 and the conditional three-pair Teamwork overlay from 6030."""

from itertools import product

from client import instructions, require, row, table
from creation_ui import csv, witnesses
from lobby_ui import panel, screen
from opening_probe import census, compact, document, float32, sites, string
from room_probe import translated

TABLES = {
    'opening-ui': 'cmd branch257Zero callVA handler branch257Set',
    'opening-ui7': 'flag257 firstByte savedType mode4740 layout4760 allow11B687C field6744 replay11B69A8 Q bytes write256 write264 gate69DE70 set1960 countAudio',
    'opening-cues': 'field widget literalVA keyVA key line text',
    'opening-count': 'album node ordinal track source hz channels frames',
    'opening-team': 'm pair item Ioffset Goffset selectorVA setVA child step source sources target',
    'opening-teamtime': 'm field1956 stage flag1960After requests backIndex iconWrites plusWrites',
}
BASE = 'ui_game/ui_game.bml'
FULL = 'ui_game/ui_game_fullcourt.bml'
CHILDREN = {1: (1,), 2: (3, 4), 3: (0, 1, 2)}
LIMITS = (0x107E4C0, 0x107A8B8, 0x107DDC4, 0x107E480)


def eligible(mode, allow, flag, replay, q):
    """69DE70 with the system and I present; compare the byte with 1, not with nonzero."""
    return mode in (0, 64, 128) and not (allow and flag == 1 or replay and q == 2)


def command(short, start, saved, mode, k, allow, flag, replay, q):
    if short:
        return 0, None, None, None, 0, 0
    if start:
        return 1, 1, 1, None, 0, 0
    require(saved is not None, 'UI5 closing type')
    gate = saved in (0, 1)
    accept = gate and eligible(mode, allow, flag, replay, q)
    return 5, 0, 0, int(gate), int(accept), int(accept and k == 1)


def plus_stage(count, i):
    """The m=1 and 2 arms don't necessarily call C407F0 in their last visibility stage."""
    require(count in CHILDREN and 0 <= i < count, 'teamwork pair')
    return 2 if count == 1 else i + 1


def overlay(m, elapsed, limits):
    """One call with G+1960 set. elapsed is the stored float *after* addition. Assume all controls exist."""
    if m <= 0:
        return None, 1, '', None, '', ''
    stage = sum(elapsed >= limit for limit in limits[:3])
    done = elapsed >= limits[3]
    icons = CHILDREN.get(m, ())
    plus = [child for i, child in enumerate(icons) if stage == plus_stage(m, i)]
    return stage, int(not done), '0,1' if done else '1', m, csv(icons), csv(plus)


def verify(c):
    screen(c, 5, 'Game', {40: 0x685F30, 41: 0x6894B0, 50: 0x68FC20})
    census(
        c,
        {
            0x688850: (0x598B2D, 0x6EA2D1),
            0x69DA50: (0x686329, 0x93400C, 0x93801B, 0x938116),
            0x69DE70: (0x69DD1B, 0x69F03A),
            0x69DF50: (0x691394,),
        },
    )
    instructions(
        c,
        {
            0x598B19: 'push 0',
            0x6EA272: 'cmp dword ptr [eax + 0x1284], 0',
            0x6EA2A0: 'push 5',
            0x6EA2B8: 'push 0',
            0x6EA2CE: 'mov ecx, dword ptr [ebp - 0x44]',
            0x688897: 'mov al, byte ptr [ebp + 0x10]',
            0x68889A: 'mov byte ptr [edx + 0x101], al',
            0x685F3C: 'movzx ecx, byte ptr [eax + 0x101]',
            0x685F45: 'je 0x68619c',
            0x685F67: 'cmp dword ptr [ebp - 0xc], 0x51',
            0x685F74: 'movzx ecx, byte ptr [eax + 0x68689c]',
            0x685F7B: 'jmp dword ptr [ecx*4 + 0x686840]',
            0x686197: 'jmp 0x686838',
            0x6861B8: 'cmp dword ptr [ebp - 0x10], 0x53',
            0x6861C5: 'jmp dword ptr [eax*4 + 0x6868f0]',
            0xA0F64C: 'push 5',
            0xA0F664: 'mov byte ptr [ebp - 0xd], 1',
            0xA0F674: 'push 1',
            0xA0F681: 'call 0xfe0cc4',
            0xA0F6AE: 'push 7',
            0xA0F6B8: 'mov edx, dword ptr [eax + 0xa0]',
            0xA0F6BE: 'call edx',
            0xA34FAE: 'mov byte ptr [ebp - 1], 0',
            0xA34FBE: 'push 1',
            0xA34FCB: 'call 0xfe0cc4',
            0xA34FE2: 'push 4',
            0xA34FE4: 'lea edx, [ebp + 8]',
            0xA34FEF: 'call 0xfe0cc4',
            0xA3501C: 'push 7',
            0xA35026: 'mov edx, dword ptr [eax + 0xa0]',
            0xA3502C: 'call edx',
            0x69DA84: 'push 1',
            0x69DA8E: 'call 0xfe0cc4',
            0x69DA99: 'add eax, 1',
            0x69DAA5: 'je 0x69dcd0',
            0x69DAB1: 'mov byte ptr [edx + 0x100], 1',
            0x69DABE: 'mov byte ptr [eax + 0x108], 1',
            0x69DACD: 'fstp dword ptr [ecx + 0x10c]',
            0x69DB0B: 'cmp dword ptr [ecx + 0x1284], 0x80',
            0x69DCB0: 'mov ecx, dword ptr [eax + 0x3c4]',
            0x69DCB9: 'cmp dword ptr [ebp - 0x64], 0xd',
            0x69DCD6: 'mov byte ptr [edx + 0x100], 0',
            0x69DCE3: 'mov byte ptr [eax + 0x108], 0',
            0x69DCEA: 'push 4',
            0x69DCF4: 'call 0xfe0cc4',
            0x69DD05: 'cmp dword ptr [ebp - 0x18], 0',
            0x69DD0B: 'cmp dword ptr [ebp - 0x18], 1',
            0x69DD0F: 'jne 0x69de48',
            0x69DD25: 'jne 0x69dd2c',
            0x69DD32: 'mov byte ptr [edx + 0x7a8], 1',
            0x69DD42: 'call 0x5def40',
            0x69DD6C: 'mov edx, dword ptr [ecx + 0x1298]',
            0x69DD75: 'cmp dword ptr [ebp - 0x7c], 1',
            0x69DDD6: 'call 0x560270',
            0x69DDDD: 'push 0x36',
            0x69DE00: 'call 0x55f230',
            0x69DE41: 'call 0x917ec0',
            0x69DE48: 'cmp dword ptr [ebp - 0x18], 0xd',
            0x69DE54: 'call 0x68dc70',
            0x69DE7C: 'cmp dword ptr [eax + 0x90], 0',
            0x69DEA8: 'cmp dword ptr [ebp - 4], 0',
            0x69DEB8: 'cmp dword ptr [ecx + 0x1284], 0',
            0x69DEC4: 'cmp dword ptr [edx + 0x1284], 0x40',
            0x69DED0: 'cmp dword ptr [eax + 0x1284], 0x40',
            0x69DEDC: 'cmp dword ptr [ecx + 0x1284], 0x80',
            0x69DEEC: 'cmp dword ptr [0x11b687c], 0',
            0x69DF14: 'mov cl, byte ptr [eax + 0x1a58]',
            0x69DF21: 'cmp edx, 1',
            0x69DF2A: 'cmp dword ptr [0x11b69a8], 0',
            0x69DF38: 'call 0xa01000',
            0x69DF3D: 'cmp eax, 2',
        },
    )
    instructions(
        c,
        {
            0x685B25: 'fld dword ptr [0x107e4c0]',
            0x685B2B: 'fstp dword ptr [eax + 0x790]',
            0x685B34: 'fld dword ptr [0x107a8b8]',
            0x685B3A: 'fstp dword ptr [ecx + 0x794]',
            0x685B43: 'fld dword ptr [0x107ddc4]',
            0x685B49: 'fstp dword ptr [edx + 0x798]',
            0x685B52: 'fld dword ptr [0x107e480]',
            0x685B58: 'fstp dword ptr [eax + 0x79c]',
            0x689A67: 'fstp dword ptr [ecx + 0x7a4]',
            0x689A73: 'mov byte ptr [edx + 0x7a8], 0',
            0x689A90: 'mov dword ptr [ecx + 0x7ac], eax',
            0x689AAC: 'mov dword ptr [edx + 0x7b0], eax',
            0x689AC8: 'mov dword ptr [ecx + 0x7b4], eax',
            0x81721B: 'mov dword ptr [eax + 0x1b10], ecx',
            0x81722D: 'add eax, 0x1b14',
            0x817233: 'call 0xfe0cc4',
            0x817247: 'add edx, 0x1b20',
            0x81724E: 'call 0xfe0cc4',
            0x69DF69: 'movzx ecx, byte ptr [eax + 0x7a8]',
            0x69DF74: 'jmp 0x69f01b',
            0x69DF7E: 'fld dword ptr [edx + 0x7a4]',
            0x69DF8A: 'fstp dword ptr [eax + 0x7a4]',
            0x69DFCF: 'push 4',
            0x69DFD4: 'add ecx, 0x1b10',
            0x69DFDF: 'call 0xfe0cc4',
            0x69DFE7: 'push 0xc',
            0x69DFEC: 'add eax, 0x1b14',
            0x69DFF6: 'call 0xfe0cc4',
            0x69DFFE: 'push 0xc',
            0x69E003: 'add edx, 0x1b20',
            0x69E00E: 'call 0xfe0cc4',
            0x69E01C: 'mov dword ptr [ecx + 0x7a0], edx',
            0x69E022: 'cmp dword ptr [ebp - 0x40], 0',
            0x69E026: 'jg 0x69e02d',
            0x69E028: 'jmp 0x69f01b',
            0x69E040: 'fld dword ptr [ecx + 0x790]',
            0x69E04D: 'jne 0x69e079',
            0x69E0A0: 'fld dword ptr [ecx + 0x794]',
            0x69E0AD: 'jne 0x69e0ed',
            0x69E114: 'fld dword ptr [eax + 0x798]',
            0x69E121: 'jne 0x69e15e',
            0x69E16A: 'fld dword ptr [eax + 0x79c]',
            0x69E174: 'test ah, 0x41',
            0x69E177: 'jp 0x69e1b9',
            0x69E180: 'push 0',
            0x69E18A: 'call 0x5e9630',
            0x69E18F: 'push 0',
            0x69E199: 'call 0x5e9630',
            0x69E19E: 'push 0',
            0x69E1A8: 'call 0x5e9630',
            0x69E1B0: 'mov byte ptr [ecx + 0x7a8], 0',
            0x69E1B7: 'jmp 0x69e1c0',
            0x69E1C0: 'push 1',
            0x69E1CA: 'call 0x5e9630',
            0x69E1CF: 'push 1',
            0x69E1D9: 'call 0x5e9630',
            0x69E1DE: 'push 1',
            0x69E1E8: 'call 0x5e9630',
            0x69E1F0: 'cmp dword ptr [edx + 0x7ac], 0',
            0x69E201: 'cmp dword ptr [eax + 0x7b0], 0',
            0x69E212: 'cmp dword ptr [ecx + 0x7b4], 0',
            0x69E29B: 'mov ecx, dword ptr [ecx + 0x7ac]',
            0x69E2A1: 'call 0xc407f0',
            0x69E2A6: 'cmp dword ptr [ebp - 0x40], 1',
            0x69E4FE: 'cmp dword ptr [ebp - 0x40], 2',
            0x69E98D: 'cmp dword ptr [ebp - 0x40], 3',
        },
    )
    witnesses(
        c,
        {
            407673: '+ 257',
            450473: 'sub_688850',
            406406: '257',
            406512: 'sub_69DA50',
            416991: '*a2',
            417003: '128',
            417046: '*',
            417052: 'sub_68DC70',
            417056: 'sub_69DE70',
            417059: '1960',
            417070: 'st_cv_gamecount',
            417102: '!= 64',
            417105: '== 1',
            417109: '!= 2',
            406300: '0.3f',
            406303: '20.0',
            408252: 'if ( v319 == 2 )',
            408271: 'ui_game.bml',
            408332: 'vartexture_teamwork_back',
            410789: 'sub_69DF50',
            417266: '1956',
            417272: '1732',
            417273: '1733',
            417274: '1736',
            417285: '1948',
            417295: '1960',
            417320: 'sub_5E9630((_DWORD **)this, (size_t *)"vartexture_teamwork_back", 1);',
            417328: '< 5',
            417335: 'sub_C407F0',
            417374: 'v133[0]',
            417389: 'v137[0]',
            417452: 'v133[1]',
            417491: 'v137[1]',
            417595: 'v133[2]',
            417633: 'v137[2]',
            1077850: 'sub_C409F0',
            337098: '+ 32',
            337100: '+ 36',
        },
    )


def inputs(c, sc, record):
    lines = [
        '## 一個命令，兩種寬度',
        '',
        '`UI5 = CInterfaceLayer_Game`。G 表這個畫面。`685F30` 的分流用 G+257，並非命令 7 自己寫的 G+256。兩處 `688850` 直呼給 +257 的參數都為 0，含 [Loading](room-loading.md) 的 `6EA2D1`。',
        *table('命令', '257=0 分支', '呼叫點', '函式', '257≠0 分支'),
    ]
    for cmd, fn in [(2, 0x69D060), (7, 0x69DA50), (8, 0x69F1C0)]:
        arm = c.u32(0x6868F0 + 4 * cmd)
        alt = c.u32(0x686840 + 4 * (c.u32(0x68689C + cmd) & 255))
        (pc,) = sites(c, 0x685F30, fn)
        require(arm + 12 == pc and alt == 0x686197, 'G+257 commands')
        rec = (cmd, *(f'{p:X}' for p in (arm, pc, fn, alt)))
        record('opening-ui', *rec)
        lines.append(row(*rec))
    lines.extend(
        [
            '',
            '`686197` 直接往尾端。PlayGround、Practice 畫面也有直呼 `69DA50`（93400C、93801B、938116），下文只談 UI5 的 +257=0，且系統和 I 存在。`A1A820(5,8,0)` 是 [v3 的另一個排入點](opening-player.md)，僅列命令 8 的分支對照，不以同值推定送達。',
            '- Game.v9 `A0F6BE` 給命令 7 **一個 byte 1**。`69DA8E` 讀後將 +256/+264 都設 1，清 +268。若 I+4740=128 另查這兩個文字；場景型 13 有另一支。',
            *table('控制項', '鍵', '文字表行', '值'),
        ]
    )
    for field, pc, keypc in [(1248, 0x69DB38, 0x69DB9D), (1252, 0x69DB54, 0x69DC23)]:
        name = string(c, pc)
        key, n, value = translated(c, sc, keypc)
        require(name in panel(sc, BASE), 'opening cue widget')
        record('opening-cues', field, name, f'{pc:X}', f'{keypc:X}', key, n, value)
        lines.append(row(name, key, n, value))
    lines.extend(
        [
            '',
            '- Game.v12 `A3502C` 給命令 7 **0 再接 4 B 型別**。+256/+264 清零，`69DCF4` 才讀型。13 另走 `68DC70`，只有 0/1 問 `69DE70`。',
            '- `69DE70` 容許 I+4740 為 0、64 或 128。若 `11B687C` 開且 I+6744 **等於 1**，或 `11B69A8` 開且 Q=2，仍不通過。',
            '- 通過才寫 G+1960=1。再限 I+4760=1 才見 `69DDD6 → 560270` 的播放名和另一個 `55F230(54,0)`。',
            *table('音效節點', 'track', '檔案', 'Hz', '聲道', 'MPEG 幀'),
        ]
    )
    album = string(c, 0x69DD8B)
    [(node, group)] = [
        (i, el) for i, el in enumerate(sc.sound_markup['sound/sound.bml']) if el.get('album') == album
    ]
    require(node == 858 and len(group) == 2, 'gamecount sound tracks')
    for i, child in enumerate(group):
        path = 'sound/' + child.text
        audio = sc.audio_files[path]
        rec = (child.get('track'), path, audio.hz, audio.channels, audio.frames)
        record('opening-count', album, node, i, *rec)
        lines.append(row(node, *rec))
    lines.extend(
        [
            '',
            '兩個候選都在包裡，不據此決定實播哪一軌。命令 2 另見 [比賽鐘](clock-hud.md)，不能把命令 7 的第一個 byte 當秒數。',
        ]
    )
    for m, k, (allow, special, replay, q), (short, first, typ) in product(
        (0, 16, 64, 128),
        range(3),
        ((1, 0, 1, 1), (1, 1, 1, 1), (1, 2, 1, 1), (0, 1, 0, 2), (1, 0, 1, 2)),
        ((0, 1, None), (0, 0, 0), (0, 0, 1), (0, 0, 5), (0, 0, 13), (1, 0, 0)),
    ):
        inp = (short, first, typ, m, k, allow, special, replay, q)
        record('opening-ui7', *inp, *command(*inp))
    return lines


def selections(c):
    """For each array-to-selector expression extract the preceding C41690 child literal and receiver."""
    out = {}
    code = c.asm(0x69DF50)
    for i, (pc, op, a) in enumerate(code):
        if (op, a) != ('call', '0xc407f0') or pc == 0x69E2A1:
            continue
        m = 1 if pc < 0x69E4FE else 2 if pc < 0x69E98D else 3
        require(code[i - 2][1:] == ('call', '0xc41690') and code[i - 5][1] == 'push', 'Teamwork child')
        child = int(code[i - 5][2], 0)
        off = int(code[i - 3][2].split(' + ')[-1][:-1], 0)
        source = 1968 if off == 1968 else 1972
        require(source == off, 'Teamwork group')
        local = int(code[i - 7][2].split('ebp - ')[-1][:-1], 0)
        index = CHILDREN[m].index(child)
        require(local == (92 if off == 1968 else 116) - 4 * index, 'Teamwork local')
        key = (m, index, off)
        require(key not in out, 'Teamwork duplicate selector')
        out[key] = (code[i - 2][0], pc, child)
    require(len(out) == 12, 'Teamwork selectors')
    return out


def pairs(c, sc, record):
    base = panel(sc, BASE)
    full = panel(sc, FULL)
    require('ui_game/' + string(c, 0x6895E9) == FULL and 'ui_game/' + string(c, 0x68969C) == BASE, 'UI5 layout')
    limits = [float32(c.u32(va)) for va in LIMITS]
    require(list(map(compact, limits)) == ['0.3', '0.6', '0.9', '2e+01'], 'teamwork thresholds')
    controls = {}
    for i in range(3):
        name = string(c, 0x689A7A + 28 * i)
        require(
            name == string(c, 0x69E182 + 15 * i) == string(c, 0x69E1C2 + 15 * i) and name not in full,
            'Teamwork paths',
        )
        controls[1964 + 4 * i] = base[name]
    require([len(ctrl.sources) for ctrl in controls.values()] == [4, 13, 10], 'Teamwork source counts')
    lines = [
        '## 6030 尾段在這裡用到',
        '',
        '[Room 的名單](room-roster.md) `81721B/233/24E` 寫到 I+6928、6932、6944。`68FC20 → 69DF50` 在 +1960 開時加 Δ 到 G+1956，從這三處各複製 4、12、12 B。m 寫 G+1952；不是前面的球員數 n。',
        'G+1964 `vartexture_teamwork_back` 用 m 作索引；+1968 `vartexgroup_teamworkup` 取第一陣列，+1972 `vartexgroup_plusstatnum` 取第二陣列。三個都有物件、m=1/2/3 時，以下為 `C41690` 子格與 `C407F0` 設圖號位置。',
        *table('m', '對', 'I+', 'G+', '子格', '設圖', '階段', 'x y w h'),
    ]
    for (m, i, g), (pc, select, child) in sorted(selections(c).items()):
        icon = g == 1968
        ctrl = controls[g]
        off = (6932 if icon else 6944) + 4 * i
        stage = '全部' if icon else plus_stage(m, i)
        name = ctrl.targets[child][1]
        record(
            'opening-team',
            m,
            i,
            'icon' if icon else 'plus',
            off,
            g,
            f'{pc:X}',
            f'{select:X}',
            child,
            stage,
            BASE,
            len(ctrl.sources),
            name,
        )
        lines.append(row(m, i, off, g, child, f'{select:X}', stage, name))
    lines.extend(
        [
            '',
            '`ui_game.bml` 第 90、91、92 控制項各有 4、13、10 個來源。K=2 那支先讀的 `ui_game_fullcourt.bml` 未見這三名；不代表其他畫面也沒有。圖號還要通過 `C407F0` 的範圍檢查。',
            '例如 m=2，第一對去第 3 格，第二對去第 4 格。階段 3 有顯示數字的呼叫，不代表這一輪會重新寫入 3、4 兩格的數字。',
            *table('m', '加後時間', '階段', '+1960 後', '三組各收', '圖號寫哪格', '數字寫哪格'),
        ]
    )
    bounds = [0, 0.25, limits[0], 0.5, limits[1], 0.75, limits[2], 19.75, 20, 21]
    for m, t in product(range(4), bounds):
        out = overlay(m, t, limits)
        shown = compact(t) if t not in (20, 0) else str(t)
        record('opening-teamtime', m, shown, *out)
        if m == 2 or t == 20:
            stage, armed, req, _, icons, plus = out
            lines.append(
                row(m, shown, '—' if stage is None else stage, armed, req or '—', icons or '—', plus or '—')
            )
    lines.extend(
        [
            '',
            '比較的是加後單精度值。前三個界取程式的 0.3f、0.6f、0.9f；第四個 20.0。m≤0 直接離開。m>0 到 20 時先各傳 0、清 +1960，**還會再各傳 1**（`69E1B7 → 69E1C0`）。這是 `5E9630` 的請求序，不把清旗等同畫面消失。',
            '表：`opening-ui`、`opening-ui7`、`opening-cues`、`opening-count`、`opening-team`、`opening-teamtime`。m>0 的例子只查向 UI 寫什麼，不能由圖號推導屬性實際加成。',
        ]
    )
    return lines


def report(c, sc, record, check):
    verify(c)
    document('hud', '從開場的命令 7 到 Teamwork 三對圖號', [inputs(c, sc, record), pairs(c, sc, record)], check)
