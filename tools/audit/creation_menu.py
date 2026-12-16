"""Join the popup's mode, the actual comparison, the local command and the two receiving layers."""

import re
from collections import Counter

from client import instructions, publish, require, row, table
from creation_ui import buttons, clicks, controls, csv, registry, witnesses
from ui_calls import literal_lookups, panel_at
from ui_templates import names

SPECIAL = (1, 2, 3, 4, 5, 7, 8, 9, 10, 12)
# The confirm helper's selector is NOT the first DWORD of Channel's command 2.
CONFIRM = {
    2: (8, 3, 1),
    4: (10, None, 1),
    15: (10, None, 1),
    6: (8, 6, 1),
    1: (8, 1, 0),
    3: (10, None, 0),
    5: (8, 5, 0),
}
TABLES = {
    'create-layers': 'layer name vtable compare local setup dispatch',
    'create-menu': 'layer mode id Cline compareVA group groupName levelSource levelVA marker markerVA staging first second page loadVA panel child status',
    'create-bridges': 'selector layer reset mode compareVA setterVA Cline',
}


def destination(group):
    if group in SPECIAL:
        return 10, 11, None
    if group in (0, 6, 11):
        return 8, 9, 5 if group == 11 else 2
    raise ValueError(f'no established creation route for {group}')


def normal_slot(index):
    """79BCA0, both exchanges of i2 undo one another before the next iteration."""
    require(0 <= index < 4, 'four popup choices')
    return (0, 2, 1, 3)[index]


def menu_loads(c):
    # In this build the setup's comparisons are physically ordered, unlike the click switch.
    fn = 0x795440
    mode = None
    out = {}
    for pc, op, arg in c.asm(fn):
        if op == 'cmp' and (m := re.fullmatch(r'dword ptr \[e.x \+ 0x468\], (\w+)', arg)):
            mode = int(m[1], 0)
        if op == 'call' and arg == '0x5e73c0':
            path = panel_at(c, fn, pc)
            if mode not in (0, 13, 14) and path != 'ui_createchar/ui_popup_charadd.bml':
                require(path.startswith('ui_createchar_') and mode not in out, f'popup {mode}')
                out[mode] = pc, path
    require(set(out) == {1, 2, 3, 5, 6, 7, 8, 9, 10, 12}, 'popup subpanels')
    return out


def menu_sites(c):
    code = c.asm(0x79E060)
    arms = {c.u32(0x7A0160 + 4 * key): key for key in (*range(1, 11), 12)}
    ids = [site for site in clicks(c, 30) if 0x79E164 <= site.push < 0x79FE2C]
    require(len(ids) == 38 and len(arms) == 11, 'slot comparisons')
    for k, site in enumerate(ids):
        end = ids[k + 1].push if k + 1 < len(ids) else 0x79FE2C
        mode = arms[max(a for a in arms if a <= site.push)]
        # Compare four independent facts: mode, group, level source and marker in each arm.
        chunk = '\n'.join(c.lines[site.line : site.line + 15]).split('v139 = 1;')[0]
        group = int(re.search(r'v137 = (\d+);', chunk)[1])
        marker = int(re.search(r'(?:6684\)|result\[1671\]) = (\d+);', chunk)[1])
        if mode == 1:
            level = re.search(r'6600\) = (\d+);', chunk)[1]
        else:
            level = '+' + str(4 * int(re.search(r'v\d+ = v13\[(\d+)\];', chunk)[1]))
        found = []
        values = {}
        for pc, op, arg in code:
            if not site.call < pc < end:
                continue
            if op == 'mov' and arg.startswith('dword ptr [ebp - 0x18], '):
                require(int(arg.split(', ')[1], 0) == group, f'{pc:X}: popup group')
                found.append('group')
            if op == 'mov' and (m := re.fullmatch(r'e.x, dword ptr \[e.x \+ (0x\w+)\]', arg)):
                off = int(m[1], 0)
                if 568 <= off <= 820:
                    values['level'] = '+' + str(off)
            if op == 'mov' and (m := re.fullmatch(r'dword ptr \[e.x \+ (0x19c8|0x1a1c)\], (\w+)', arg)):
                if m[1] == '0x19c8':
                    actual = values.get('level') if mode != 1 else str(int(m[2], 0))
                    require(level == actual, f'{pc:X}: popup +6600')
                    lv = pc
                    found.append('level')
                else:
                    require(marker == int(m[2], 0), f'{pc:X}: popup +6684')
                    tag = pc
                    found.append('marker')
            if (op, arg) == ('call', '0x79dd40'):
                found.append('stage')
        require(
            found == ['group', 'level', 'marker'] + ([] if mode == 5 else ['stage']),
            f'{site.name}: click order',
        )
        yield mode, site, group, level, lv, marker, tag, None if mode == 5 else 1 if mode == 1 else 3


def confirmations(c):
    code = c.asm(0x5F57D0)
    start = [
        (pc, int(arg.split(', ')[1], 0))
        for pc, op, arg in code
        if op == 'cmp' and arg.startswith('dword ptr [ebp + 8], ')
    ]
    require([n for _, n in start] == list(CONFIRM), 'confirm selectors')
    for j, (pc, key) in enumerate(start):
        end = start[j + 1][0] if j + 1 < len(start) else 0x5F5D2F
        layer, mode, reset = CONFIRM[key]
        arm = [(va, op, arg) for va, op, arg in code if pc < va < end]
        pushes = [int(z, 0) for _, op, z in arm if op == 'push' and z in ('8', '0xa')]
        setter = '0x6603a0' if layer == 8 else '0x66a2b0'
        (call,) = [va for va, op, z in arm if (op, z) == ('call', setter)]
        dispatches = [va < call for va, op, z in arm if op == 'mov' and '+ 0xa0]' in z]
        require(
            pushes == [layer] and dispatches == [True] * reset + [False] * (mode is not None), f'confirm {key}'
        )
        if mode is not None:
            require(
                any(va > call and op == 'mov' and z.endswith(f'], {mode}') for va, op, z in arm), f'page {key}'
            )
        (line,) = [
            i
            for i in range(343311, 343364)
            if re.search(rf'sub_{setter[2:].upper()}\(v\d+, {key},', c.lines[i])
        ]
        yield key, layer, reset, mode, pc, call, line


def verify(c):
    instructions(
        c,
        {
            0x79E13E: 'mov ecx, dword ptr [eax + 0x468]',
            0x79E15D: 'jmp dword ptr [edx*4 + 0x7a0160]',
            0x7A00AB: 'lea ecx, [ebp - 0x18]',
            0x7A00CF: 'lea ecx, [ebp - 8]',
            0x7A00F3: 'lea ecx, [ebp - 0xc]',
            0x7A012B: 'push 2',
            0x7A0135: 'mov eax, dword ptr [edx + 0xa0]',
            0x7A013B: 'call eax',
            0x618D4D: 'push 0xa',
            0x618D8A: 'push 0xb',
            0x618DE2: 'mov dword ptr [ecx + 0x144], 5',
            0x618EBC: 'call 0x6603a0',
            0x618F64: 'mov dword ptr [ecx + 0x144], 2',
            0x61903E: 'call 0x6603a0',
            0x6190BE: 'mov dword ptr [ecx + 0x144], 2',
            0x6191BD: 'push 2',
            0x6191E4: 'push 4',
            0x61921E: 'push 3',
            0x619246: 'push 3',
            0x61929E: 'push 1',
            0x65F828: 'mov byte ptr [ecx + 0xfc], 0',
            0x66867A: 'mov byte ptr [eax + 0x17c], 0',
            0x79D9F5: 'call 0x5f57d0',
            0x79FEAA: 'call 0x5f57d0',
            0x79FF25: 'push 4',
            0x5F5D35: 'call 0x5e9130',
            0x795A4C: 'cmp dword ptr [0x11b6888], 0',
            0x79634F: 'mov dl, byte ptr [ecx + 0x1a29]',
            0x796391: 'mov dl, byte ptr [ecx + 0x1a20]',
            0x796A45: 'mov eax, dword ptr [edx + 0x24]',
            0x7CDC4F: 'mov dword ptr [ecx + 0x1c4c], 1',
            0x7CDCF1: 'mov eax, dword ptr [edx + 0xa0]',
        },
    )
    witnesses(
        c,
        {
            360152: 'v185 = a3[1]',
            360224: 'v179 = v184',
            360226: 'v180[1] = v185',
            360234: 'v41[81]',
            360237: 'v183',
            527746: 'i2 == 1',
            527750: 'i2 == 2',
            527766: ' + 192) = v19',
            527773: 'i2 == 2',
            527777: 'i2 == 1',
            525146: 'v467 != 0',
            525150: 'button_extraslot_first',
            525153: ', 0);',
            528703: 'v137',
            528704: 'v141',
            528705: 'v140',
            360729: ', 31)',
            360730: '10008',
            548094: '10008',
            548104: 'i < v8',
            548058: '6689',
            548069: '6690',
            548204: '7244',
        },
    )
    actual = [
        int(z.split(', ')[1], 0) for pc, op, z in c.asm(0x618C30) if 0x618CE8 <= pc <= 0x618D1E and op == 'cmp'
    ]
    require(tuple(actual) == SPECIAL, 'Channel group list')
    for i, (pc, reg) in enumerate(((0x796A12, 'eax'), (0x796B30, 'ecx'), (0x796C4E, 'ecx'), (0x796DC3, 'ecx'))):
        instructions(c, {pc: f'cmp dword ptr [{reg} + {552 + 4 * i:#x}], -1'})
        witnesses(
            c,
            {
                (525374, 525391, 525408, 525434)[i]: f'v459[{138 + i}] == ',
                (527265, 527236, 527244, 527252)[i]: f'+ {568 + 4 * i}) = v42',
            },
        )


def report(c, sc, record, check):
    verify(c)
    lines = [
        '# 創角入口｜同一個 5，三個不同的欄位',
        '',
        '[讀法與例子](../creation.md) · [介面載入](ui-calls.md) · [一般兩頁](creation-normal.md) · [特殊清單](creation-list.md)',
        '',
        '工廠序號、v40 本機命令、頁碼、角色群組與主 TCP 編號分開。v10 按字串分派，v40 是虛表 +160，v43 才是各層的收包入口。位址均為十六進位；+位移是十進位 byte。',
    ] + table('工廠', '介面', '虛表', 'v10', 'v40', 'v41', 'v43')
    for key, name, *sites in registry(c):
        data = [key, name, *(f'{va:X}' for va in sites)]
        record('create-layers', *data)
        lines.append(row(*data))
    groups = {int(k): name for name, keys in names(sc, 'Group').items() for k in keys.split(',')}
    loads = menu_loads(c)
    lines += [
        '',
        '## 30 的槽位按鈕 → 1 的本機命令 2',
        '',
        '從 `79E060` 的跳表 `7A0160` 逐臂重讀，依 L528188–528675 排序。P 是 PopupCreate，G 是由 +144 物件的 v23 取得的共用區。組是第一欄；G+6600 / G+6684 是另兩個寫點，不是命令 2 的第二、三欄。',
        'v41 按 P+1128 選檔；只核該分支的子面板，不拿其他檔的同名按鈕頂替。「檔外」只表示另一實檔同名。命中也不保證可見或能按。',
    ] + table(
        '模式', 'ID（省 button_）', 'C 行', '比較 VA', '組', 'G+6600 ←', 'G+6684', '工廠', '+248', '面板或旁證'
    )
    stats = Counter()

    for mode, site, group, level, lv, marker, tag, staging in sorted(menu_sites(c), key=lambda t: t[1].line):
        a, b, page = destination(group)
        load, path = loads.get(mode, (None, 'ui_createchar_kara/ui_popup_charadd_kara.bml'))
        child = controls(sc, path).get(site.name) if path in sc.interfaces else None
        status = (
            ('命中' if load else '檔外')
            if child is not None
            else '無此 ID'
            if path in sc.interfaces
            else '未見檔'
        )
        stats[status] += 1
        record(
            'create-menu',
            30,
            mode,
            site.name,
            site.line,
            f'{site.call:X}',
            group,
            groups.get(group, ''),
            level,
            f'{lv:X}',
            marker,
            f'{tag:X}',
            staging,
            a,
            b,
            page,
            f'{load:X}' if load else '',
            path,
            child,
            status,
        )
        lines.append(
            row(
                mode,
                site.name[7:],
                site.line,
                f'{site.call:X}',
                group,
                ('P' if level.startswith('+') else '') + level,
                marker,
                f'{a}→{b}',
                page or '–',
                status + (f' #{child}' if child is not None else ''),
            )
        )
    require(stats == {'命中': 12, '檔外': 3, '無此 ID': 1, '未見檔': 22}, 'create menu evidence')
    lines += [
        '',
        '38 個比較：12 個在該模式的定名面板，22 個未見該檔。模式 4 在 v10 有四個 KARA 比較，v41 沒有模式 4 子面板載入；另見的 `ui_popup_charadd_kara.bml` 只有前三個。',
        '不是所有組都有 GroupString：1 和 15 同名，3 和 4 也同名。組 6 走一般流程，10、12 雖走特殊流程仍不能從這份表組出名稱。',
        '',
        '### 哪個值控制畫面？',
        '',
        '- 30.v40 命令 0 的分支 0（L527741–527780）把前四列按 '
        + csv(normal_slot(i) for i in range(4))
        + ' 寫到 P+192 起等陣列，迴圈末把序號換回。基本／額外四鍵取 P+192、196、200、204 作第三欄；其餘比較沿用初值 0。第二欄用 P+1025…1028，其他非事件槽用 +1024，非零給 0、零給 −1；事件兩鍵留 0。',
        '- 模式 1 的 `11B6888` 非零分支，P+188 為零時對基本兩鍵呼 +32(0)；G+6697 非零或 G+6688 為零時對額外兩鍵呼 +32(0)，另有 +60(85)（L525126–525159）。別把這條件套到 L525174 的另一版面。',
        '- 模式 10 四鍵各查 P+552/556/560/564 是否 −1，命中對按鈕等呼 +36(0)，後兩鍵另查指標。點選時取的是 P+568/572/576/580。兩組在 L527212–527267 分別接 v21 和 v42。',
        '- `7A00B6/DA/FE` 三次 4 B 複製後交給 Channel。`618C30` L360148–360237：上表特殊組進 10/11；0、11、6 進 8/9。第三欄只有 0、11 在此續讀。兩頁都收命令 3（組低 16 位及第二欄共 6 B，這幾支只取頭 2 B）；若 Channel+324 是 1/3/4/6，另對第一頁發命令 1，清該頁 +252 或 +380 的 byte。',
        '',
        '## 另一條：模式 0 或 13 的確認',
        '',
        'P+1048 起是 `79DD40` 暫存的四值。`79FEAA` 和 `79D9F5` 都有直呼 `5F57D0` 的實體點；不能據此算同一次點擊執行兩次。以下按該函式的 a2 列出，清指命令 1，頁值指命令 2。最後到 `5E9130`，不保證當下切頁。',
    ] + table('a2', '目標', '先清', '頁值', '比較 VA', '四值轉交', 'C 行')
    for key, layer, reset, mode, pc, call, line in confirmations(c):
        record('create-bridges', key, layer, reset, mode, f'{pc:X}', f'{call:X}', line)
        lines.append(row(key, layer, reset, mode or '–', f'{pc:X}', f'{call:X}', line))
    lines += [
        '',
        '例如模式 4 的 KARA 比較可寫**組 5**，Channel 把它交 10；確認函式的 **a2=5** 則找 8；額外鍵的**組 11** 是把 **+248 設 5**。三者不可互換。模式 0/13 的 v10 路徑另有對 10 的命令 4，`66E8A0` 設 +660=1，會影響等級圖層。',
        '',
        '## 工廠 31 的旁路',
        '',
    ]
    paths = [panel_at(c, 0x7CD080, pc) for pc in (0x7CD11A, 0x7CD198)]
    require(
        all(path and path not in sc.entries for path in paths) and paths[1] == loads[9][1], '31 missing panels'
    )
    refs = [key for _, _, key in literal_lookups(c, 0x7CD080) if key.startswith('button_')]
    supply = [v for k, v in buttons(c, 31).items() if k.startswith('button_4')]
    for i, site in enumerate(supply):
        tag = 0x7CD9D0 + 0xBE * i
        instructions(
            c,
            {
                tag: f'mov dword ptr [ecx + 0x1a1c], {389 + i:#x}',
                tag - 0x31: 'mov dword ptr [ecx + 0x19c8], edx',
            },
        )
        witnesses(c, {(548165, 548174, 548183, 548195)[i]: f'+ {8 + 16 * i})'})
        record(
            'create-menu',
            31,
            11,
            site.name,
            site.line,
            f'{site.call:X}',
            10,
            '',
            f'[+1140]+{8 + i * 16}',
            f'{tag - 0x31:X}',
            389 + i,
            f'{tag:X}',
            None,
            10,
            11,
            None,
            '7CD198',
            paths[1],
            None,
            '未見檔',
        )
    require(
        len(refs) == len(supply) == 4 and [i for i, x in enumerate(supply) if refs[i] != x.name] == [0],
        '31 ID spelling',
    )
    lines += [
        f'`8318 → 61B200 → 31.v40(10008)`，`7CD6C0` 頭兩個整數、按第二值讀每列四個整數，設模式 11。v41 呼 `7CD080` 的 `{paths[0]}` 和 `{paths[1]}` 都未見。第一鍵查找 `{refs[0]}`，比較卻是 `{supply[0].name}`。',
        '第三、四鍵另看 G+6689/6690 為零時呼 +32(0)（L548057–548077）。四次比較用各 16 B 列的 +8 寫 G+6600、寫 389…392 到 G+6684，另寫 G+7244=1，給 Channel 的三值是 (10,0,0)。這不同於 30 的模式 9，亦非 30 跳表的模式 11。',
        '',
        '`create-layers.tsv`、`create-menu.tsv`（30 的 38 列與 31 的 4 列）、`create-bridges.tsv`。不把本機名稱、按鈕、欄值或表列推成開放、持有或交易規則。',
    ]
    publish('creation-menu.md', lines, check)
